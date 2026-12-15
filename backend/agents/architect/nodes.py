# backend/agents/architect/nodes.py
# Architect 图的节点：generate（生成）→ validate（规则校验 R0–R7）→ repair（带 Issue 修复）/ degrade（降级）

from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from backend.agents.architect.prompts import SYSTEM_PROMPT, build_user_prompt
from backend.agents.architect.state import ArchitectState
from backend.core.exceptions import AgentExecutionError
from backend.core.llm_factory import get_structured_llm
from backend.rules.target_graph_rules import validate_target_graph


# ── 结构化输出 Schema（LLM 直接返回该结构的对象）────────────────
class SubModelOutput(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    role: str
    name: str | None = None
    model_type: str
    input_space: dict[str, Any] | None = None
    output_space: dict[str, Any] | None = None
    mediators: list[str] | None = None
    relation_type: str | None = None
    properties: list[str] | None = None
    contrast_set: list[str] | None = None
    materials_required: list[str]
    notes: str | None = None
    mastery: dict[str, Any] | None = None


class DepOutput(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    from_: str = Field(alias="from")
    to: str
    kind: str = "required"


class TargetGraphOutput(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    knowledge_class: str
    submodels: list[SubModelOutput]
    deps: list[DepOutput] = []
    entry: list[str] = []
    exit: list[str] = []
    four_dim: dict[str, Any] | None = None
    status: str = "draft"


def _to_graph_dict(result: Any) -> dict[str, Any]:
    """结构化输出对象 / dict 统一转成靶图 dict。"""
    if isinstance(result, dict):
        return result
    if hasattr(result, "model_dump"):
        data = result.model_dump(by_alias=True, exclude_none=True)
        return dict(data)
    raise AgentExecutionError(
        f"模型输出无法解析为靶图：{type(result).__name__}", agent_type="architect"
    )


def _issue_to_dict(issue: Any) -> dict[str, str]:
    return {
        "rule": issue.rule,
        "code": issue.code,
        "path": issue.path,
        "message": issue.message[:200],
    }


def normalize_concept_only_graph(graph: dict[str, Any]) -> dict[str, Any]:
    """concept_only 一致性确定性规范化（在规则校验前纠偏）。

    concept_only 语义要求（R1）：不得含 associative/relation 子模型、deps 为空、
    entry/exit 等于全部判别模型 id。LLM 输出若被判 concept_only 却仍带依赖边或
    错误 entry/exit，在此直接修正；没有可保留的判别模型时原样返回交给规则闸报错。
    """
    if not isinstance(graph, dict) or graph.get("knowledge_class") != "concept_only":
        return graph
    subs = graph.get("submodels")
    if not isinstance(subs, list):
        return graph
    kept = [
        s
        for s in subs
        if isinstance(s, dict)
        and s.get("model_type") == "discriminative"
        and s.get("role") != "relation"
    ]
    if not kept:
        return graph
    ids = [s["id"] for s in kept if isinstance(s.get("id"), str) and s.get("id")]
    return {
        **graph,
        "submodels": kept,
        "deps": [],
        "entry": list(ids),
        "exit": list(ids),
    }


async def _call_llm(state: ArchitectState) -> dict[str, Any]:
    """调用结构化 LLM 生成（或带 Issue 修复）一张靶图。"""
    llm = state.get("llm") or get_structured_llm("architect", TargetGraphOutput)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": build_user_prompt(
                state["knowledge"],
                state.get("knowledge_class", "auto"),
                state.get("issues") or None,
            ),
        },
    ]
    result = await llm.ainvoke(messages)
    graph = _to_graph_dict(result)
    graph = normalize_concept_only_graph(graph)
    graph.setdefault("status", "draft")
    return graph


async def generate_node(state: ArchitectState) -> dict[str, Any]:
    """节点一：首次生成靶图。"""
    graph = await _call_llm(state)
    return {"graph": graph, "attempt": state.get("attempt", 0) + 1}


async def repair_node(state: ArchitectState) -> dict[str, Any]:
    """节点三：带着校验 Issue 重写靶图（修复轮）。"""
    graph = await _call_llm(state)
    return {"graph": graph, "attempt": state.get("attempt", 0) + 1}


def validate_node(state: ArchitectState) -> dict[str, Any]:
    """节点二：规则闸校验（R0–R7 纯函数，零 Token）。"""
    issues = validate_target_graph(state.get("graph") or {})
    if not issues:
        return {"issues": [], "status": "ok"}
    return {"issues": [_issue_to_dict(i) for i in issues]}


def route_after_validate(state: ArchitectState) -> str:
    """条件边路由：无 Issue → ok；还有修复额度 → repair；额度耗尽 → degrade。"""
    if not state.get("issues"):
        return "ok"
    if state.get("attempt", 0) <= state.get("max_repair", 2):
        return "repair"
    return "degrade"


def degrade_node(state: ArchitectState) -> dict[str, Any]:
    """节点四：降级——按 knowledge_class 降到最小可用靶图，产物 status 必须是 draft。

    降级后对新靶图重跑 R0–R7 校验并覆盖 issues（不再保留降级前的过期 Issue）；
    降级前的 Issue 摘要保留在 warnings 里供排查。
    """
    graph = state.get("graph") or {}
    issues = state.get("issues") or []
    warnings = [f"本次拆分未通过完整性校验：{i.get('rule')}:{i.get('code')}" for i in issues[:5]]
    subs = [s for s in graph.get("submodels") or [] if isinstance(s, dict)]
    kc = graph.get("knowledge_class")

    def _revalidate(g: dict[str, Any]) -> list[dict[str, str]]:
        return [_issue_to_dict(i) for i in validate_target_graph(g)]

    if kc == "concept_only":
        keep = [s for s in subs if s.get("model_type") == "discriminative"][:1]
        if not keep or not isinstance(keep[0].get("id"), str):
            return {
                "graph": graph or None,
                "status": "failed",
                "warnings": warnings + ["无可降级的判别模型，需人工介入"],
            }
        sid = keep[0]["id"]
        degraded = {
            **graph,
            "submodels": keep,
            "deps": [],
            "entry": [sid],
            "exit": [sid],
            "status": "draft",
        }
        return {
            "graph": degraded,
            "status": "degraded",
            "issues": _revalidate(degraded),
            "warnings": warnings + ["已降级为单判别模型靶图"],
        }

    rel = next((s for s in subs if s.get("role") == "relation"), None)
    ins = [s for s in subs if s.get("role") == "input_concept"][:1]
    outs = [s for s in subs if s.get("role") == "output_concept"][:1]
    if rel is None or not ins or not outs:
        return {
            "graph": graph or None,
            "status": "failed",
            "warnings": warnings + ["两端判别模型或联结模型缺失，无法降级"],
        }
    deps = [
        {"from": s["id"], "to": rel["id"], "kind": "required"} for s in ins + outs
    ]
    degraded = {
        **graph,
        "submodels": ins + outs + [rel],
        "deps": deps,
        "entry": [s["id"] for s in ins + outs],
        "exit": [rel["id"]],
        "status": "draft",
    }
    return {
        "graph": degraded,
        "status": "degraded",
        "issues": _revalidate(degraded),
        "warnings": warnings + ["已降级为单联结模型靶图（含两端判别模型）"],
    }
