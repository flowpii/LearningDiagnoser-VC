# backend/agents/material_smith/nodes.py
# MaterialSmith 图的节点：
#   plan（槽位规划）→ generate_explain（非 verify 并行生成）→ generate_verify（verify 第二阶段）
#   → validate（M1–M8 整组校验）
# 单槽位生成内部：重写 ≤2 次，仍不合法落模板兜底（source=template）。

import asyncio
from typing import Any

from pydantic import BaseModel

from backend.agents.material_smith.prompts import (
    SYSTEM_PROMPT,
    build_material_prompt,
)
from backend.agents.material_smith.state import MaterialSmithState
from backend.core.exceptions import AgentExecutionError
from backend.core.llm_factory import get_structured_llm
from backend.rules.material_rules import (
    RELATION_KEYWORDS,
    validate_material,
    validate_materials,
)

VERIFY = "verify"
MIN_COUNT = {"positive": 3, "negative": 2}
DEFAULT_MIN_COUNT = 1
DEFAULT_CONCURRENCY = 6
MAX_REWRITES = 2


class MaterialOutput(BaseModel):
    """LLM 结构化输出：只描述材料内容，元数据由代码补齐。

    verify 验证材料在「制定材料」阶段就要有针对性地设计，除 question 正文外
    还需给出 expected_answer（参考答案要点）、reasoning（推测过程要点）、
    kind（learn / memory，默认 learn；禁止只能复述定义的记忆题）。
    """

    title: str
    content: str
    align: dict[str, Any] = {}
    causal: dict[str, str] | None = None
    variables: list[str] = []
    relation_type: str | None = None
    expected_answer: str = ""
    reasoning: str = ""
    kind: str | None = None


def min_count(material_type: str) -> int:
    return MIN_COUNT.get(material_type, DEFAULT_MIN_COUNT)


def _hinted_extra_types(sub: dict[str, Any], hints: list[str]) -> list[str]:
    """根据《学习观》「制定材料」学况提示，为子模型追加针对性材料槽位。

    仅在提示命中时追加，默认（无提示）调用与旧行为完全一致。
    """
    blob = " ".join(str(h) for h in hints if h)
    if not blob:
        return []
    have = set(sub.get("materials_required") or [])
    extra: list[str] = []
    is_disc = sub.get("model_type") == "discriminative"
    if is_disc and any(k in blob for k in ("对比例组", "概念混淆", "负迁移", "对比例")):
        if "contrast" not in have and "contrast" not in extra:
            extra.append("contrast")
    if is_disc and any(k in blob for k in ("下层丢失", "降低例子", "下层例子", "具体情境")):
        if "lower" not in have and "lower" not in extra:
            extra.append("lower")
    if any(k in blob for k in ("上层丢失", "上层材料", "先看上层")):
        if "upper" not in have and "upper" not in extra:
            extra.append("upper")
    if is_disc and any(k in blob for k in ("记言待学", "验证材料", "掌握度")):
        # verify 必填；提示命中时再加一道未见验证题，强化「学习测泛化」。
        extra.append("verify")
    return extra


def plan_slots(graph: dict[str, Any], hints: list[str] | None = None) -> list[dict[str, Any]]:
    """按「子模型 × materials_required × MIN_COUNT」展开必填槽位。

    hints（学况/复诊材料提示）命中时追加针对性槽位（对比例组、降低抽象层级的下料、
    额外验证材料等），体现「根据学况制定材料」而非千篇一律同一套材料。
    """
    slots: list[dict[str, Any]] = []
    hint_list = [str(h) for h in (hints or []) if h]
    for sub in graph.get("submodels") or []:
        if not isinstance(sub, dict):
            continue
        sid = sub.get("id")
        if not isinstance(sid, str) or not sid:
            continue
        required = sub.get("materials_required")
        if not isinstance(required, list):
            continue
        for mtype in required:
            if not isinstance(mtype, str):
                continue
            n = min_count(mtype)
            for idx in range(1, n + 1):
                slots.append(
                    {
                        "submodel_id": sid,
                        "type": mtype,
                        "index": idx,
                        "material_id": f"mat_{sid}_{mtype}_{idx}",
                    }
                )
        # 提示追加槽位：编号接在已有同类型槽位之后，保证 material_id 唯一
        for extra_type in _hinted_extra_types(sub, hint_list):
            existing_same = sum(
                1
                for s in slots
                if s["submodel_id"] == sid and s["type"] == extra_type
            )
            base_n = max(existing_same, min_count(extra_type) if extra_type in required else 1)
            for offset in range(1, 1 + (2 if extra_type == "verify" else 1)):
                idx = base_n + offset
                slots.append(
                    {
                        "submodel_id": sid,
                        "type": extra_type,
                        "index": idx,
                        "material_id": f"mat_{sid}_{extra_type}_{idx}",
                    }
                )
    return slots


def _material_dict(
    out: Any, slot: dict[str, Any], graph: dict[str, Any]
) -> dict[str, Any]:
    """把 LLM 输出（Pydantic / dict）规整成完整 Material dict，元数据由代码强制写入。"""
    if isinstance(out, dict):
        data = out
    elif hasattr(out, "model_dump"):
        data = out.model_dump()
    else:
        raise AgentExecutionError(
            f"模型输出无法解析为材料：{type(out).__name__}", agent_type="material_smith"
        )
    kind = str(data.get("kind") or "learn").strip().lower()
    if kind not in ("learn", "memory"):
        kind = "learn"
    return {
        "material_id": slot["material_id"],
        "submodel_id": slot["submodel_id"],
        "type": slot["type"],
        "title": str(data.get("title") or f"{slot['type']} 材料"),
        "content": str(data.get("content") or ""),
        "align": data.get("align") or {},
        "causal": data.get("causal"),
        "variables": data.get("variables") or [],
        "relation_type": data.get("relation_type"),
        # 仅 verify 材料携带验证要素（与 Examiner 共用，保证验证材料在制定材料阶段就设计好）
        "expected_answer": str(data.get("expected_answer") or ""),
        "reasoning": str(data.get("reasoning") or ""),
        "kind": kind if slot["type"] == VERIFY else None,
        "source": "generated",
        "warnings": [],
    }


async def _generate_slot(
    llm: Any,
    graph: dict[str, Any],
    slot: dict[str, Any],
    existing_materials: list[dict[str, Any]] | None = None,
    hints: list[str] | None = None,
    previous_materials: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """单槽位生成：重写 ≤MAX_REWRITES 次，仍不合法落模板兜底。"""
    errors: list[str] = []
    for attempt in range(MAX_REWRITES + 1):
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": build_material_prompt(
                    graph,
                    slot,
                    issues=errors or None,
                    existing_materials=existing_materials,
                    hints=hints,
                    previous_materials=previous_materials,
                ),
            },
        ]
        out = await llm.ainvoke(messages)
        material = _material_dict(out, slot, graph)
        check = validate_material(graph, material)
        if not check:
            if attempt > 0:
                material["warnings"].append("重写后通过校验")
            return material
        errors = [f"{i.rule}:{i.code} {i.message}" for i in check]

    fallback = template_fallback(graph, slot)
    fallback["warnings"].append("连续生成不合法，已使用模板兜底")
    return fallback


async def _run_slots(
    llm: Any,
    graph: dict[str, Any],
    slots: list[dict[str, Any]],
    *,
    existing_materials: list[dict[str, Any]] | None = None,
    hints: list[str] | None = None,
    previous_materials: list[dict[str, Any]] | None = None,
    concurrency: int = DEFAULT_CONCURRENCY,
) -> list[dict[str, Any]]:
    """槽位并行生成（Semaphore 控制并发）。"""
    if not slots:
        return []
    sem = asyncio.Semaphore(max(1, concurrency))

    async def one(slot: dict[str, Any]) -> dict[str, Any]:
        async with sem:
            return await _generate_slot(
                llm,
                graph,
                slot,
                existing_materials=existing_materials,
                hints=hints,
                previous_materials=previous_materials,
            )

    return list(await asyncio.gather(*(one(s) for s in slots)))


def template_fallback(graph: dict[str, Any], slot: dict[str, Any]) -> dict[str, Any]:
    """模板兜底：构造一条结构上满足全部 M 规则的材料，source 标记为 template。"""
    sid = slot["submodel_id"]
    mtype = slot["type"]
    sub = next(
        (
            s
            for s in graph.get("submodels") or []
            if isinstance(s, dict) and s.get("id") == sid
        ),
        None,
    ) or {}
    space = sub.get("output_space") or {}
    concept = str(space.get("concept") or sub.get("name") or sid)
    negatives = [n for n in (space.get("negative") or []) if isinstance(n, str) and n]
    first_neg = negatives[0] if negatives else f"{concept}的近似概念"
    rt = str(sub.get("relation_type") or "positive")
    keywords = RELATION_KEYWORDS.get(rt, ("正相关",))
    causal = {
        "cause": f"前提条件与因素变化（围绕 {concept}）",
        "effect": f"{concept} 呈现可判别变化",
    }
    align: dict[str, Any] = {}
    variables: list[str] = []

    if mtype == "positive":
        content = f"例：某个具体场景中，观测现象符合 {concept} 的判别条件，因此它属于 {concept}。"
    elif mtype == "negative":
        content = f"现象：{first_neg} 不是 {concept}——它的关键特征与 {concept} 的判别条件不符。"
    elif mtype == "contrast":
        contrast = [c for c in (sub.get("contrast_set") or []) if isinstance(c, str)]
        c1 = contrast[0] if contrast else first_neg
        c2 = contrast[1] if len(contrast) > 1 else f"{concept}的另一个近邻"
        align = {"lower_refs": [c1, c2]}
        content = f"对比例组：例子 A（{c1}）与例子 B（{c2}）在 {concept} 判别边界上形成对照。"
    elif mtype == "upper":
        content = f"上料：{concept} 的整体背景、用途与它在知识体系中的位置。"
    elif mtype == "lower":
        content = f"下料：{concept} 的一个具体场景示例，交代输入信号与输出结果。"
    elif mtype == "factor":
        variables = [v for v in (sub.get("mediators") or []) if isinstance(v, str)]
        shown = variables if variables else "（无显式中介变量）"
        content = f"因素材料：影响 {concept} 的相关变量包括 {shown}。"
    elif mtype == "relation":
        kw_str = "/".join(keywords)
        content = f"关系材料：{concept} 呈现 {rt} 关系（关键词：{kw_str}），输入变化会按该方向改变输出。"
    elif mtype == "property":
        content = f"性质材料：{concept} 的典型性质与边界特征。"
    elif mtype == "verify":
        content = (
            f"验证材料（泛化检验）：请在一个未见过的场景中判断某现象是否属于 {concept}，"
            "并说明判别依据。"
        )
    else:
        content = f"{mtype} 材料：围绕 {concept} 的补充说明。"

    return {
        "material_id": slot["material_id"],
        "submodel_id": sid,
        "type": mtype,
        "title": f"{mtype}·{concept}",
        "content": content,
        "align": align,
        "causal": causal,
        "variables": variables,
        "relation_type": rt if mtype == "relation" else None,
        "expected_answer": f"能在未见情境中按 {concept} 的判据完成判别并写出推测过程" if mtype == "verify" else "",
        "reasoning": "按输入内涵 / 输出内涵 / 映射规律写出具体推测过程" if mtype == "verify" else "",
        "kind": "learn" if mtype == "verify" else None,
        "source": "template",
        "warnings": [],
    }


# ── 图节点 ──────────────────────────────────────────────────────

def plan_node(state: MaterialSmithState) -> dict[str, Any]:
    slots = plan_slots(state["graph"], hints=state.get("hints"))
    return {
        "slots": slots,
        "materials": [],
        "issues": [],
        "degraded_count": 0,
        "status": "",
    }


async def generate_explain_node(state: MaterialSmithState) -> dict[str, Any]:
    """第一阶段：非 verify 槽位并行生成（explain 材料）。"""
    llm = state.get("llm") or get_structured_llm("material_smith", MaterialOutput)
    graph = state["graph"]
    slots = [s for s in state.get("slots") or [] if s["type"] != VERIFY]
    mats = await _run_slots(
        llm,
        graph,
        slots,
        hints=state.get("hints"),
        previous_materials=state.get("previous_materials"),
        concurrency=state.get("concurrency", DEFAULT_CONCURRENCY),
    )
    return {"materials": mats}


async def generate_verify_node(state: MaterialSmithState) -> dict[str, Any]:
    """第二阶段：verify 槽位在已有材料（explain）之后生成。"""
    llm = state.get("llm") or get_structured_llm("material_smith", MaterialOutput)
    graph = state["graph"]
    slots = [s for s in state.get("slots") or [] if s["type"] == VERIFY]
    existing = list(state.get("materials") or [])
    mats = await _run_slots(
        llm,
        graph,
        slots,
        existing_materials=existing,
        hints=state.get("hints"),
        previous_materials=state.get("previous_materials"),
        concurrency=state.get("concurrency", DEFAULT_CONCURRENCY),
    )
    return {"materials": existing + mats}


def validate_node(state: MaterialSmithState) -> dict[str, Any]:
    """整组校验 M1–M8（纯函数，零 Token），统计降级槽位数。"""
    graph = state["graph"]
    materials = state.get("materials") or []
    issues = validate_materials(graph, materials)
    degraded = sum(1 for m in materials if m.get("source") == "template")
    return {
        "issues": [
            {
                "rule": i.rule,
                "code": i.code,
                "path": i.path,
                "message": i.message[:200],
            }
            for i in issues
        ],
        "degraded_count": degraded,
        "slot_count": len(state.get("slots") or []),
        "status": "ok" if not issues else "degraded",
    }
