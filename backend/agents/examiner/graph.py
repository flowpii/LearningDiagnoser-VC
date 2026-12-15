# backend/agents/examiner/graph.py
# Examiner Agent 的 LangGraph 装配：generate（出题）→ grade（判分）→ summarize（泛化度分级），
# 外层套三层兜底 with_retry。

from typing import Any

from langgraph.graph import END, START, StateGraph

from backend.agents.examiner.nodes import generate_node, grade_node, summarize_node
from backend.agents.examiner.state import ExaminerState
from backend.core.exceptions import InvalidInputError
from backend.core.retry import with_retry


def build_examiner_graph():
    """装配验证图：START → generate → grade → summarize → END"""
    builder = StateGraph(ExaminerState)
    builder.add_node("generate", generate_node)
    builder.add_node("grade", grade_node)
    builder.add_node("summarize", summarize_node)
    builder.add_edge(START, "generate")
    builder.add_edge("generate", "grade")
    builder.add_edge("grade", "summarize")
    builder.add_edge("summarize", END)
    return builder.compile()


# 模块级编译一次，后续调用复用
EXAMINER_GRAPH = build_examiner_graph()


def _fallback_report() -> dict[str, Any]:
    return {
        "items": [],
        "memory_items": 0,
        "learn_items": 0,
        "passed_submodels": [],
        "failed_submodels": [],
        "failure_tags": [],
        "average_score": None,
        "generalization_level": "pending",
        "status": "fallback",
        "fallback_used": True,
    }


async def run_examiner(
    graph: dict[str, Any],
    *,
    materials: list[dict[str, Any]] | None = None,
    answers: dict[str, str] | None = None,
    llm: Any = None,
    judge_llm: Any = None,
) -> dict[str, Any]:
    """执行验证（带三层兜底）。

    - answers 为空：只出题，不判分，generalization_level="pending"；
    - answers 给出：规则判分（+ learn 题可选 LLM 评分）→ 泛化度分级。

    返回统一结构（VerificationReport）：
      {"items", "memory_items", "learn_items", "passed_submodels", "failed_submodels",
       "failure_tags", "average_score", "generalization_level", "status", "fallback_used"}
    """
    if not isinstance(graph, dict) or not graph:
        raise InvalidInputError("graph 必须是非空 dict", agent_type="examiner")
    if answers is not None and not isinstance(answers, dict):
        raise InvalidInputError("answers 必须是 dict（submodel_id → 答案）", agent_type="examiner")

    @with_retry(agent_type="examiner")
    async def _invoke() -> dict[str, Any]:
        initial: ExaminerState = {
            "graph": graph,
            "materials": materials if isinstance(materials, list) else [],
            "answers": answers,
            "items": [],
            "graded_items": [],
            "passed_submodels": [],
            "failed_submodels": [],
            "failure_tags": [],
            "average_score": None,
            "generalization_level": "",
            "memory_items": 0,
            "learn_items": 0,
            "status": "",
        }
        if llm is not None:
            initial["llm"] = llm
        if judge_llm is not None:
            initial["judge_llm"] = judge_llm
        return await EXAMINER_GRAPH.ainvoke(initial)

    result = await _invoke()
    if result.get("fallback_used") or result.get("status") != "ok":
        return _fallback_report()

    return {
        "items": result.get("graded_items") or [],
        "memory_items": int(result.get("memory_items") or 0),
        "learn_items": int(result.get("learn_items") or 0),
        "passed_submodels": result.get("passed_submodels") or [],
        "failed_submodels": result.get("failed_submodels") or [],
        "failure_tags": result.get("failure_tags") or [],
        "average_score": result.get("average_score"),
        "generalization_level": result.get("generalization_level") or "pending",
        "status": "ok",
        "fallback_used": False,
    }
