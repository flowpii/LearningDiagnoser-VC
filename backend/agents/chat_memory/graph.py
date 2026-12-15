# backend/agents/chat_memory/graph.py
# 会话记忆图（LangGraph + MemorySaver）：
#   START → load_memory → save_memory → END
# compile(checkpointer=get_memory_saver("chat")) 后，同一 thread_id 的 messages 由
# Checkpointer 自动恢复 + add_messages 累加（多轮记忆）；进程重启后回退 DB 持久化历史。

from typing import Any

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from langgraph.graph import END, START, StateGraph

from backend.agents.chat_memory.nodes import load_memory_node, save_memory_node
from backend.agents.chat_memory.state import ChatMemoryState
from backend.core.logger import get_logger
from backend.core.memory import (
    DEFAULT_WINDOW_SIZE,
    build_config,
    build_thread_id,
    get_memory_saver,
    trim_messages_to_window,
)

logger = get_logger(__name__)


def build_chat_memory_graph():
    """装配会话记忆图并绑定 chat 专属 MemorySaver。"""
    builder = StateGraph(ChatMemoryState)
    builder.add_node("load_memory", load_memory_node)
    builder.add_node("save_memory", save_memory_node)
    builder.add_edge(START, "load_memory")
    builder.add_edge("load_memory", "save_memory")
    builder.add_edge("save_memory", END)
    return builder.compile(checkpointer=get_memory_saver("chat"))


# 模块级编译一次，所有会话共用同一图实例（thread_id 隔离）
CHAT_MEMORY_GRAPH = build_chat_memory_graph()


async def record_chat_turn(
    user_id: str,
    session_id: str,
    user_message: str,
    assistant_message: str,
    *,
    label: str | None = None,
    tenant_id: str = "tenant_default",
) -> dict[str, Any]:
    """记录一轮对话进会话记忆图（同 thread_id 的 messages 由 Checkpointer 自动续接）。"""
    if not user_id or not session_id:
        return {"turn_count": 0, "summary": "", "should_summarize": False}
    state: ChatMemoryState = {
        "messages": [
            HumanMessage(content=user_message),
            AIMessage(content=assistant_message),
        ],
        "user_id": user_id,
        "session_id": session_id,
        "tenant_id": tenant_id,
        "last_label": label or "",
    }
    result = await CHAT_MEMORY_GRAPH.ainvoke(state, config=build_config(user_id, session_id))
    turn_count = int(result.get("turn_count") or 0)
    logger.info(
        "chat_memory.turn_recorded",
        thread_id=build_thread_id(user_id, session_id),
        turn_count=turn_count,
        should_summarize=bool(result.get("should_summarize")),
        summarized=bool(result.get("summarized")),
    )
    return {
        "turn_count": turn_count,
        "summary": str(result.get("summary") or ""),
        "should_summarize": bool(result.get("should_summarize")),
    }


async def load_chat_history(
    user_id: str,
    session_id: str,
    *,
    window_size: int = DEFAULT_WINDOW_SIZE,
    db: Any = None,
) -> dict[str, Any]:
    """读取会话记忆：优先 Checkpointer（进程内热状态），缺失时回退 DB 持久化历史。"""
    if not user_id or not session_id:
        return {"messages": [], "summary": "", "turn_count": 0}

    messages: list[BaseMessage] = []
    summary = ""
    turn_count = 0
    try:
        snapshot = await CHAT_MEMORY_GRAPH.aget_state(build_config(user_id, session_id))
        values = getattr(snapshot, "values", None) or {}
        messages = list(values.get("messages") or [])
        summary = str(values.get("summary") or "")
        turn_count = int(values.get("turn_count") or 0)
    except Exception as e:  # noqa: BLE001 - Checkpointer 不可用则回退 DB
        logger.warning("chat_memory.load_checkpoint_failed", error=str(e))

    if messages:
        return {
            "messages": trim_messages_to_window(messages, window_size=window_size),
            "summary": summary,
            "turn_count": turn_count,
        }

    # ── 进程重启后 MemorySaver 为空 → 回退 DB 持久化历史 ──
    thread_id = build_thread_id(user_id, session_id)
    try:
        from backend.db.chat_store import get_chat_session, list_chat_messages

        if db is not None:
            rows = await list_chat_messages(db, thread_id, limit=window_size * 2)
            sess = await get_chat_session(db, thread_id)
        else:
            from backend.dependencies import AsyncSessionLocal

            async with AsyncSessionLocal() as s:
                rows = await list_chat_messages(s, thread_id, limit=window_size * 2)
                sess = await get_chat_session(s, thread_id)
        hist: list[BaseMessage] = [
            HumanMessage(content=r["content"])
            if r["role"] == "user"
            else AIMessage(content=r["content"])
            for r in rows
        ]
        return {
            "messages": hist,
            "summary": str((sess or {}).get("summary") or summary),
            "turn_count": int((sess or {}).get("turn_count") or (len(hist) // 2)),
        }
    except Exception as e:  # noqa: BLE001 - DB 也失败则返回空历史
        logger.warning("chat_memory.load_db_failed", error=str(e))
        return {"messages": [], "summary": summary, "turn_count": turn_count}
