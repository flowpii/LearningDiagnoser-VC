# backend/agents/critic/graph.py
# Critic Agent 的 LangGraph 装配：score → judge，外层套三层兜底 with_retry。

from typing import Any

from langgraph.graph import END, START, StateGraph

from backend.agents.critic.nodes import judge_node, score_node
from backend.agents.critic.prompts import DEFAULT_THRESHOLD
from backend.agents.critic.state import CriticState
from backend.core.exceptions import InvalidInputError
from backend.core.retry import with_retry


def build_critic_graph():
    """装配语义评审图：
    START → score（六维打分）→ judge（阈值判定 C1–C6）→ END
    """
    builder = StateGraph(CriticState)
    builder.add_node("score", score_node)
    builder.add_node("judge", judge_node)
    builder.add_edge(START, "score")
    builder.add_edge("score", "judge")
    builder.add_edge("judge", END)
    return builder.compile()


# 模块级编译一次，后续调用复用
CRITIC_GRAPH = build_critic_graph()


async def run_critic(
    graph: dict[str, Any],
    materials: list[dict[str, Any]],
    *,
    llm: Any = None,
    threshold: float = DEFAULT_THRESHOLD,
) -> dict[str, Any]:
    """执行六维语义评审（带三层兜底）。

    返回统一结构：
      {"scores": {...}, "issues": [C1–C6...], "passed": bool}
      极端情况下（评审服务不可用）返回 passed=False + fallback_used=True。
    """
    if not isinstance(graph, dict) or not isinstance(materials, list):
        raise InvalidInputError(
            "graph 必须是 dict、materials 必须是 list", agent_type="critic"
        )

    @with_retry(agent_type="critic")
    async def _invoke() -> dict[str, Any]:
        initial: CriticState = {
            "graph": graph,
            "materials": materials,
            "threshold": threshold,
            "scores": {},
            "comments": {},
            "missing": [],
            "issues": [],
            "passed": False,
        }
        if llm is not None:
            initial["llm"] = llm
        return await CRITIC_GRAPH.ainvoke(initial)

    result = await _invoke()
    if result.get("fallback_used") and "critic_report" in result:
        report = dict(result["critic_report"])
        report["fallback_used"] = True
        return report
    return {
        "scores": result.get("scores") or {},
        "issues": result.get("issues") or [],
        "passed": bool(result.get("passed")),
    }
