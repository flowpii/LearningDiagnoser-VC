# backend/agents/material_smith/graph.py
# MaterialSmith Agent 的 LangGraph 装配：两阶段 fan-out（verify 必须在第二阶段）+ 三层兜底。

from typing import Any

from langgraph.graph import END, START, StateGraph

from backend.agents.material_smith.local import build_local_materials
from backend.agents.material_smith.nodes import (
    DEFAULT_CONCURRENCY,
    generate_explain_node,
    generate_verify_node,
    plan_node,
    plan_slots,
    template_fallback,
    validate_node,
)
from backend.agents.material_smith.state import MaterialSmithState
from backend.core.exceptions import InvalidInputError
from backend.core.llm_factory import is_local_llm_mode
from backend.core.retry import with_retry
from backend.rules.material_rules import validate_material, validate_materials


def build_material_smith_graph():
    """装配材料生成图（两阶段 fan-out）：
    START → plan → generate_explain → generate_verify → validate → END
    """
    builder = StateGraph(MaterialSmithState)
    builder.add_node("plan", plan_node)
    builder.add_node("generate_explain", generate_explain_node)
    builder.add_node("generate_verify", generate_verify_node)
    builder.add_node("validate", validate_node)

    builder.add_edge(START, "plan")
    builder.add_edge("plan", "generate_explain")
    builder.add_edge("generate_explain", "generate_verify")
    builder.add_edge("generate_verify", "validate")
    builder.add_edge("validate", END)
    return builder.compile()


# 模块级编译一次，后续调用复用
MATERIAL_SMITH_GRAPH = build_material_smith_graph()


async def run_material_smith(
    graph: dict[str, Any],
    *,
    llm: Any = None,
    concurrency: int = DEFAULT_CONCURRENCY,
    hints: list[str] | None = None,
    diagnosis: dict[str, Any] | None = None,
    previous_materials: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """执行材料生成（带三层兜底）。

    返回统一结构：
      {"materials", "issues", "degraded_count", "slot_count", "status"(ok|degraded)}
      极端情况下（重试耗尽且降级失败）为 fallback 字典：{"fallback_used": True, "materials": [], ...}
    """
    if (
        not isinstance(graph, dict)
        or not isinstance(graph.get("submodels"), list)
        or not graph["submodels"]
    ):
        raise InvalidInputError(
            "graph 必须包含非空 submodels", agent_type="material_smith"
        )

    # 本地确定性引擎：未注入 llm 且处于离线/占位 Key 模式时，不访问外部模型。
    if llm is None and is_local_llm_mode():
        slots = plan_slots(graph, hints=hints)
        materials = build_local_materials(
            graph, slots, hints=hints, previous_materials=previous_materials
        )
        # 逐条兜底：若某条本地材料违反单条规则，退回结构合法的模板材料
        fixed: list[dict[str, Any]] = []
        for slot, mat in zip(slots, materials):
            if validate_material(graph, mat):
                fb = template_fallback(graph, slot)
                fb["source"] = "local"
                fixed.append(fb)
            else:
                fixed.append(mat)
        issues = validate_materials(graph, fixed)
        return {
            "materials": fixed,
            "issues": [
                {
                    "rule": i.rule,
                    "code": i.code,
                    "path": i.path,
                    "message": i.message[:200],
                }
                for i in issues
            ],
            "degraded_count": 0,
            "slot_count": len(slots),
            "status": "ok" if not issues else "degraded",
            "source": "local",
        }

    @with_retry(agent_type="material_smith")
    async def _invoke() -> dict[str, Any]:
        initial: MaterialSmithState = {
            "graph": graph,
            "concurrency": concurrency,
            "slots": [],
            "materials": [],
            "issues": [],
            "degraded_count": 0,
            "slot_count": 0,
            "status": "",
            "hints": [str(h) for h in (hints or []) if h],
            "previous_materials": list(previous_materials or []),
        }
        if diagnosis:
            initial["diagnosis"] = diagnosis
        if llm is not None:
            initial["llm"] = llm
        return await MATERIAL_SMITH_GRAPH.ainvoke(initial)

    result = await _invoke()
    return dict(result)
