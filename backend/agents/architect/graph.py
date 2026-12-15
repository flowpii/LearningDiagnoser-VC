# backend/agents/architect/graph.py
# Architect Agent 的 LangGraph 装配：生成 → 校验 → 修复/降级，外层套三层兜底 with_retry。

from typing import Any

from langgraph.graph import END, START, StateGraph

from backend.agents.architect.nodes import (
    degrade_node,
    generate_node,
    repair_node,
    route_after_validate,
    validate_node,
)
from backend.agents.architect.state import ArchitectState
from backend.core.exceptions import InvalidInputError
from backend.core.retry import with_retry


def build_architect_graph():
    """装配靶图拆解图：
    START → generate → validate ─(ok)→ END
                          ├─(repair)→ repair → validate
                          └─(degrade)→ degrade → END
    """
    builder = StateGraph(ArchitectState)
    builder.add_node("generate", generate_node)
    builder.add_node("validate", validate_node)
    builder.add_node("repair", repair_node)
    builder.add_node("degrade", degrade_node)

    builder.add_edge(START, "generate")
    builder.add_edge("generate", "validate")
    builder.add_conditional_edges(
        "validate",
        route_after_validate,
        {"ok": END, "repair": "repair", "degrade": "degrade"},
    )
    builder.add_edge("repair", "validate")
    builder.add_edge("degrade", END)
    return builder.compile()


# 模块级编译一次，后续调用复用
ARCHITECT_GRAPH = build_architect_graph()


async def run_architect(
    knowledge: str,
    *,
    knowledge_class: str = "auto",
    max_repair: int = 2,
    llm: Any = None,
) -> dict[str, Any]:
    """执行靶图拆解（带三层兜底）。

    返回统一结构：
      {"graph", "status"(ok|degraded|failed), "issues", "warnings", "attempt"}
      极端情况下（重试耗尽且降级失败）为 fallback 字典：{"fallback_used": True, ...}
    """
    if not isinstance(knowledge, str) or not knowledge.strip():
        raise InvalidInputError("knowledge 不能为空", agent_type="architect")

    @with_retry(agent_type="architect")
    async def _invoke() -> dict[str, Any]:
        initial: ArchitectState = {
            "knowledge": knowledge.strip(),
            "knowledge_class": knowledge_class,
            "max_repair": max_repair,
            "attempt": 0,
            "graph": None,
            "issues": [],
            "status": "",
            "warnings": [],
        }
        if llm is not None:
            initial["llm"] = llm
        return await ARCHITECT_GRAPH.ainvoke(initial)

    result = await _invoke()
    return dict(result)
