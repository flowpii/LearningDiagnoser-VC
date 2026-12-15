# backend/agents/coach/graph.py
# Coach Agent 的 LangGraph 装配（状态机）：
#   START → organize（分组+拓扑序）→ schedule（五阶段展开）→ step ─(done)→ END
#                                                              └─(advance)→ advance → step

from typing import Any

from langgraph.graph import END, START, StateGraph

from backend.agents.coach.nodes import (
    advance_node,
    organize_node,
    route_after_step,
    schedule_node,
    step_node,
)
from backend.agents.coach.state import CoachState
from backend.core.exceptions import InvalidInputError


def build_coach_graph():
    """装配学习执行状态机。"""
    builder = StateGraph(CoachState)
    builder.add_node("organize", organize_node)
    builder.add_node("schedule", schedule_node)
    builder.add_node("step", step_node)
    builder.add_node("advance", advance_node)

    builder.add_edge(START, "organize")
    builder.add_edge("organize", "schedule")
    builder.add_edge("schedule", "step")
    builder.add_conditional_edges(
        "step",
        route_after_step,
        {"advance": "advance", "done": END},
    )
    builder.add_edge("advance", "step")
    return builder.compile()


# 模块级编译一次，后续调用复用
COACH_GRAPH = build_coach_graph()


async def run_coach(
    graph: dict[str, Any],
    materials: list[dict[str, Any]],
    *,
    direction: str | None = None,
    diagnosis: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """执行学习执行编排（状态机推演完一遍）：材料集 → 阶段化会话计划。

    direction 优先级：显式传入（bottom_up / top_down）> diagnosis.recommended_direction > bottom_up。
    返回统一结构：
      {"direction", "submodels_order", "stages", "total_steps", "finished": True, "status": "ok"}
    """
    if not isinstance(graph, dict) or not graph:
        raise InvalidInputError("graph 必须是非空 dict", agent_type="coach")
    if not isinstance(materials, list):
        raise InvalidInputError("materials 必须是 list", agent_type="coach")

    dir_ = direction
    if dir_ not in ("bottom_up", "top_down"):
        rec = (diagnosis or {}).get("recommended_direction")
        dir_ = rec if rec in ("bottom_up", "top_down") else "bottom_up"

    initial: CoachState = {
        "graph": graph,
        "materials": materials,
        "direction": dir_,
        "diagnosis": diagnosis,
        "submodels_order": [],
        "grouped": {},
        "stages": [],
        "total_steps": 0,
        "cursor": 0,
        "current_stage": None,
        "finished": False,
        "status": "",
    }
    result = await COACH_GRAPH.ainvoke(initial)
    return {
        "direction": dir_,
        "submodels_order": result.get("submodels_order") or [],
        "stages": result.get("stages") or [],
        "total_steps": int(result.get("total_steps") or 0),
        "finished": bool(result.get("finished")),
        "status": "ok",
    }
