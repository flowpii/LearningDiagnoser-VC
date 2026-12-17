# backend/agents/replanner/graph.py
# Replanner Agent 的 LangGraph 装配：classify（失败归类）→ decide（条件回环决策），外层套三层兜底。

from typing import Any

from langgraph.graph import END, START, StateGraph

from backend.agents.replanner.nodes import classify_node, decide_node, rule_classify
from backend.agents.replanner.state import ReplannerState
from backend.core.exceptions import InvalidInputError
from backend.core.llm_factory import is_local_llm_mode
from backend.core.retry import with_retry


def build_replanner_graph():
    """装配复诊图：START → classify → decide → END"""
    builder = StateGraph(ReplannerState)
    builder.add_node("classify", classify_node)
    builder.add_node("decide", decide_node)
    builder.add_edge(START, "classify")
    builder.add_edge("classify", "decide")
    builder.add_edge("decide", END)
    return builder.compile()


# 模块级编译一次，后续调用复用
REPLANNER_GRAPH = build_replanner_graph()


async def run_replanner(
    verification: dict[str, Any],
    *,
    diagnosis: dict[str, Any] | None = None,
    failure_history: list[str] | None = None,
    llm: Any = None,
) -> dict[str, Any]:
    """执行复诊（带三层兜底）。

    返回统一结构（ReplanAction）：
      {"action": "continue|rematerialize|rebuild_graph", "strategy": "保持|先完成验证|改材料|重拆靶图",
       "next_step": "done|examiner|material_smith|architect", "failure_items": [...],
       "dominant_failure": str, "material_hints": [...], "reason": str,
       "status": "ok|fallback", "fallback_used": bool}
    """
    if not isinstance(verification, dict) or not verification:
        raise InvalidInputError("verification 必须是非空 dict", agent_type="replanner")
    if failure_history is not None and not isinstance(failure_history, list):
        raise InvalidInputError("failure_history 必须是 list", agent_type="replanner")

    # 本地确定性复诊：未注入 llm 且处于离线/占位 Key 模式时。
    if llm is None and is_local_llm_mode():
        items = rule_classify(verification)
        decision = decide_node(
            {
                "verification": verification,
                "failure_items": items,
                "failure_history": failure_history or [],
            }
        )
        return {
            "action": decision["action"],
            "strategy": decision["strategy"],
            "next_step": decision["next_step"],
            "failure_items": items,
            "dominant_failure": decision["dominant_failure"],
            "material_hints": decision["material_hints"],
            "reason": decision["reason"],
            "status": "ok",
            "fallback_used": False,
            "source": "local",
        }

    @with_retry(agent_type="replanner")
    async def _invoke() -> dict[str, Any]:
        initial: ReplannerState = {
            "verification": verification,
            "diagnosis": diagnosis,
            "failure_history": failure_history or [],
            "failure_items": [],
            "dominant_failure": "",
            "action": "",
            "strategy": "",
            "next_step": "",
            "material_hints": [],
            "reason": "",
            "status": "",
        }
        if llm is not None:
            initial["llm"] = llm
        return await REPLANNER_GRAPH.ainvoke(initial)

    result = await _invoke()
    if result.get("fallback_used") or result.get("status") == "fallback" or not result.get("action"):
        # 三层兜底：LLM 归类不可用 → 规则兜底分类（默认记言待学）后走同一 decide 规则
        items = rule_classify(verification)
        decision = decide_node(
            {
                "verification": verification,
                "failure_items": items,
                "failure_history": failure_history or [],
            }
        )
        return {
            "action": decision["action"],
            "strategy": decision["strategy"],
            "next_step": decision["next_step"],
            "failure_items": items,
            "dominant_failure": decision["dominant_failure"],
            "material_hints": decision["material_hints"],
            "reason": decision["reason"],
            "status": "fallback",
            "fallback_used": True,
        }

    return {
        "action": result.get("action") or "continue",
        "strategy": result.get("strategy") or "保持",
        "next_step": result.get("next_step") or "done",
        "failure_items": result.get("failure_items") or [],
        "dominant_failure": result.get("dominant_failure") or "",
        "material_hints": result.get("material_hints") or [],
        "reason": result.get("reason") or "",
        "status": "ok",
        "fallback_used": False,
    }
