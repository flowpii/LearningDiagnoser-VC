# backend/db/chat_store.py
# 对话历史落库（D2）：chat_messages 逐条消息 + chat_sessions 会话元数据/摘要 UPSERT。

import json
from typing import Any

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.logger import get_logger

logger = get_logger(__name__)


async def save_chat_turn(
    db: AsyncSession,
    *,
    thread_id: str,
    session_id: str,
    user_message: str,
    assistant_message: str,
    tenant_id: str = "tenant_default",
    user_id: str | None = None,
    label: str | None = None,
    metadata: dict[str, Any] | None = None,
) -> int:
    """写入一轮对话（user + assistant 两条消息）并 UPSERT chat_sessions，返回最新 turn_count。

    用 clock_timestamp() 作为 created_at：同一事务内两条消息也有先后之分，排序可靠。
    """
    meta_json = json.dumps(metadata, ensure_ascii=False) if metadata else None
    for role, content in (("user", user_message), ("assistant", assistant_message)):
        await db.execute(
            text(
                "INSERT INTO chat_messages "
                "(tenant_id, thread_id, role, content, label, metadata, created_at) "
                "VALUES (:tenant_id, :thread_id, :role, :content, :label, "
                " CAST(:metadata AS JSONB), clock_timestamp())"
            ),
            {
                "tenant_id": tenant_id,
                "thread_id": thread_id,
                "role": role,
                "content": content,
                "label": label,
                "metadata": meta_json,
            },
        )

    row = (
        await db.execute(
            text(
                "INSERT INTO chat_sessions "
                "(tenant_id, user_id, session_id, thread_id, turn_count, last_label) "
                "VALUES (:tenant_id, CAST(:user_id AS UUID), :session_id, :thread_id, 1, :last_label) "
                "ON CONFLICT (thread_id) DO UPDATE "
                "SET turn_count = chat_sessions.turn_count + 1, "
                "    last_label = EXCLUDED.last_label, "
                "    updated_at = NOW() "
                "RETURNING turn_count"
            ),
            {
                "tenant_id": tenant_id,
                "user_id": user_id,
                "session_id": session_id,
                "thread_id": thread_id,
                "last_label": label,
            },
        )
    ).fetchone()
    turn_count = int(row.turn_count) if row is not None else 0
    logger.info(
        "chat_store.turn_saved", thread_id=thread_id, turn_count=turn_count, label=label
    )
    return turn_count


async def save_chat_summary(
    db: AsyncSession,
    *,
    thread_id: str,
    session_id: str,
    summary: str,
    tenant_id: str = "tenant_default",
    user_id: str | None = None,
) -> None:
    """UPSERT 会话摘要（摘要压缩产生的新摘要，会话不存在时补建一行）。"""
    await db.execute(
        text(
            "INSERT INTO chat_sessions "
            "(tenant_id, user_id, session_id, thread_id, summary) "
            "VALUES (:tenant_id, CAST(:user_id AS UUID), :session_id, :thread_id, :summary) "
            "ON CONFLICT (thread_id) DO UPDATE "
            "SET summary = EXCLUDED.summary, updated_at = NOW()"
        ),
        {
            "tenant_id": tenant_id,
            "user_id": user_id,
            "session_id": session_id,
            "thread_id": thread_id,
            "summary": summary,
        },
    )
    logger.info("chat_store.summary_saved", thread_id=thread_id, length=len(summary))


def _iso(value: Any) -> str:
    return value.isoformat() if hasattr(value, "isoformat") else str(value)


async def list_chat_messages(
    db: AsyncSession, thread_id: str, *, limit: int = 50
) -> list[dict[str, Any]]:
    """按时间正序返回某会话最近 limit 条消息（user 在前、assistant 在后）。"""
    rows = (
        await db.execute(
            text(
                "SELECT role, content, label, metadata, created_at FROM ("
                "  SELECT role, content, label, metadata, created_at,"
                "         CASE WHEN role = 'user' THEN 0 ELSE 1 END AS role_order"
                "  FROM chat_messages WHERE thread_id = :thread_id"
                "  ORDER BY created_at DESC,"
                "           CASE WHEN role = 'user' THEN 1 ELSE 0 END DESC, id DESC"
                "  LIMIT :limit"
                ") AS recent ORDER BY created_at ASC, role_order ASC"
            ),
            {"thread_id": thread_id, "limit": limit},
        )
    ).fetchall()
    items: list[dict[str, Any]] = []
    for row in rows:
        meta = row.metadata
        if isinstance(meta, str):
            try:
                meta = json.loads(meta)
            except json.JSONDecodeError:
                meta = None
        items.append(
            {
                "role": row.role,
                "content": row.content,
                "label": row.label,
                "metadata": meta,
                "created_at": _iso(row.created_at),
            }
        )
    return items


async def get_chat_flow_state(db: AsyncSession, thread_id: str) -> dict[str, Any] | None:
    """读取对话式学习链路状态（chat_sessions.flow_state）；无记录或为空返回 None。"""
    row = (
        await db.execute(
            text("SELECT flow_state FROM chat_sessions WHERE thread_id = :thread_id"),
            {"thread_id": thread_id},
        )
    ).fetchone()
    if row is None or row.flow_state is None:
        return None
    state = row.flow_state
    if isinstance(state, str):
        try:
            state = json.loads(state)
        except json.JSONDecodeError:
            return None
    return state if isinstance(state, dict) else None


async def save_chat_flow_state(
    db: AsyncSession,
    *,
    thread_id: str,
    session_id: str,
    flow_state: dict[str, Any],
    tenant_id: str = "tenant_default",
    user_id: str | None = None,
) -> None:
    """UPSERT 对话式学习链路状态（会话不存在时补建一行，不覆盖摘要/轮数）。"""
    await db.execute(
        text(
            "INSERT INTO chat_sessions "
            "(tenant_id, user_id, session_id, thread_id, flow_state) "
            "VALUES (:tenant_id, CAST(:user_id AS UUID), :session_id, :thread_id, "
            " CAST(:flow_state AS JSONB)) "
            "ON CONFLICT (thread_id) DO UPDATE "
            "SET flow_state = EXCLUDED.flow_state, updated_at = NOW()"
        ),
        {
            "tenant_id": tenant_id,
            "user_id": user_id,
            "session_id": session_id,
            "thread_id": thread_id,
            "flow_state": json.dumps(flow_state or {}, ensure_ascii=False, default=str),
        },
    )
    logger.info("chat_store.flow_state_saved", thread_id=thread_id)


async def get_chat_session(db: AsyncSession, thread_id: str) -> dict[str, Any] | None:
    """按 thread_id 读取会话元数据（摘要 / 轮数 / 最近路由 label）。"""
    row = (
        await db.execute(
            text(
                "SELECT session_id, thread_id, summary, turn_count, last_label, "
                "       created_at, updated_at "
                "FROM chat_sessions WHERE thread_id = :thread_id"
            ),
            {"thread_id": thread_id},
        )
    ).fetchone()
    if row is None:
        return None
    return {
        "session_id": row.session_id,
        "thread_id": row.thread_id,
        "summary": row.summary,
        "turn_count": int(row.turn_count or 0),
        "last_label": row.last_label,
        "created_at": _iso(row.created_at),
        "updated_at": _iso(row.updated_at),
    }
