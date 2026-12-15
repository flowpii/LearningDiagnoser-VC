# backend/agents/intake/graph.py
# Intake Agent 的 LangGraph 装配：extract（抽取）→ merge（合并画像），外层套三层兜底 with_retry。

from typing import Any

from langgraph.graph import END, START, StateGraph

from backend.agents.intake.nodes import default_profile, extract_node, merge_node
from backend.agents.intake.state import IntakeState
from backend.core.exceptions import InvalidInputError
from backend.core.retry import with_retry


def build_intake_graph():
    """装配学情采集图：START → extract → merge → END"""
    builder = StateGraph(IntakeState)
    builder.add_node("extract", extract_node)
    builder.add_node("merge", merge_node)
    builder.add_edge(START, "extract")
    builder.add_edge("extract", "merge")
    builder.add_edge("merge", END)
    return builder.compile()


# 模块级编译一次，后续调用复用
INTAKE_GRAPH = build_intake_graph()


def _normalize_conversation(conversation: Any) -> list[dict[str, str]]:
    """接受字符串（单条用户消息）或消息列表，统一成 [{"role","content"}]。"""
    if isinstance(conversation, str) and conversation.strip():
        return [{"role": "user", "content": conversation.strip()}]
    if isinstance(conversation, list):
        msgs: list[dict[str, str]] = []
        for m in conversation:
            if isinstance(m, dict) and str(m.get("content") or "").strip():
                msgs.append(
                    {
                        "role": str(m.get("role") or "user"),
                        "content": str(m["content"]).strip(),
                    }
                )
        if msgs:
            return msgs
    raise InvalidInputError(
        "conversation 必须是非空字符串或非空消息列表", agent_type="intake"
    )


async def run_intake(
    conversation: str | list[dict[str, str]],
    *,
    existing_profile: dict[str, Any] | None = None,
    goal_hint: str = "",
    llm: Any = None,
) -> dict[str, Any]:
    """执行学情采集（带三层兜底）。

    返回统一结构：
      {"profile": LearnerProfile, "status": "ok"(正常) | "fallback"(三层兜底), "fallback_used": bool}
    LearnerProfile 字段：goal / known / preferred_direction / transfer{positive,negative} / notes / source
    """
    messages = _normalize_conversation(conversation)

    @with_retry(agent_type="intake")
    async def _invoke() -> dict[str, Any]:
        initial: IntakeState = {
            "conversation": messages,
            "existing_profile": existing_profile,
            "goal_hint": goal_hint,
            "extracted": None,
            "profile": None,
            "status": "",
        }
        if llm is not None:
            initial["llm"] = llm
        return await INTAKE_GRAPH.ainvoke(initial)

    result = await _invoke()
    if result.get("fallback_used") or not result.get("profile"):
        # 三层兜底触发：回落「一般新手」先验画像，保留既有画像中已有的历史事实
        profile = default_profile(goal_hint or messages[-1]["content"])
        if existing_profile:
            profile["goal"] = existing_profile.get("goal") or profile["goal"]
            profile["known"] = list(existing_profile.get("known") or [])
            profile["preferred_direction"] = (
                existing_profile.get("preferred_direction") or "bottom_up"
            )
            profile["transfer"] = dict(
                existing_profile.get("transfer") or {"positive": [], "negative": []}
            )
        return {"profile": profile, "status": "fallback", "fallback_used": True}
    return {
        "profile": result["profile"],
        "status": "ok",
        "fallback_used": False,
    }
