# backend/agents/chat_memory/nodes.py
# 会话记忆图的两个节点：
#   load_memory_node → 裁剪滑动窗口、算轮数、判定是否触发摘要压缩
#   save_memory_node → 到压缩点时调 LLM 生成新摘要并 UPSERT 到 chat_sessions

from typing import Any

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage

from backend.agents.chat_memory.state import ChatMemoryState
from backend.core.logger import get_logger
from backend.core.memory import (
    DEFAULT_WINDOW_SIZE,
    build_thread_id,
    compress_to_summary,
    should_trigger_summary,
    trim_messages_to_window,
)
from backend.db.chat_store import save_chat_summary
from backend.dependencies import AsyncSessionLocal

logger = get_logger(__name__)

SUMMARY_TRIGGER_EVERY = DEFAULT_WINDOW_SIZE  # 每 10 轮触发一次摘要压缩


async def load_memory_node(state: ChatMemoryState) -> dict[str, Any]:
    """每轮第一个节点：裁剪滑动窗口、重算轮数、判定本轮是否到达摘要压缩点。"""
    messages: list[BaseMessage] = list(state.get("messages") or [])
    window = trim_messages_to_window(messages, window_size=DEFAULT_WINDOW_SIZE)
    dialogue_count = sum(
        1 for m in messages if isinstance(m, (HumanMessage, AIMessage))
    )
    return {
        "window_messages": window,
        "turn_count": dialogue_count // 2,
        "should_summarize": should_trigger_summary(
            messages, threshold=SUMMARY_TRIGGER_EVERY
        ),
    }


async def save_memory_node(state: ChatMemoryState) -> dict[str, Any]:
    """最后一个节点：到压缩点时压缩摘要并 UPSERT 到 chat_sessions（失败不阻断）。"""
    if not state.get("should_summarize"):
        return {"summarized": False}

    messages: list[BaseMessage] = list(state.get("messages") or [])
    existing = state.get("summary") or ""
    try:
        new_summary = await compress_to_summary(messages, existing_summary=existing)
    except Exception as e:  # noqa: BLE001 - 摘要失败不影响本轮对话
        logger.warning("chat_memory.summary_compress_failed", error=str(e))
        return {"summarized": False}

    user_id = state.get("user_id") or ""
    session_id = state.get("session_id") or ""
    try:
        async with AsyncSessionLocal() as db:
            await save_chat_summary(
                db,
                thread_id=build_thread_id(user_id, session_id),
                session_id=session_id,
                summary=new_summary,
                tenant_id=state.get("tenant_id") or "tenant_default",
                user_id=user_id or None,
            )
            await db.commit()
    except Exception as e:  # noqa: BLE001 - 落库失败不阻断
        logger.warning("chat_memory.summary_persist_failed", error=str(e))

    return {"summary": new_summary, "summarized": True}
