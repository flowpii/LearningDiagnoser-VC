# tests/test_chat_store.py
# 对话历史落库（D2）验证：写一轮消息 + 会话 UPSERT + 摘要更新 + 查询排序（真实 PostgreSQL）。
import uuid

import pytest

from backend.db.chat_store import (
    get_chat_session,
    list_chat_messages,
    save_chat_summary,
    save_chat_turn,
)
from backend.db.migrations import run_migrations
from backend.dependencies import AsyncSessionLocal, engine


@pytest.fixture(autouse=True)
async def _dispose_engine():
    yield
    await engine.dispose()


@pytest.fixture(autouse=True)
async def _ensure_tables():
    await run_migrations()


def _tid() -> str:
    return f"test_user_u1_session_{uuid.uuid4().hex[:10]}"


async def test_save_turn_and_list_messages():
    tid = _tid()
    async with AsyncSessionLocal() as s:
        turn1 = await save_chat_turn(
            s,
            thread_id=tid,
            session_id="s-1",
            user_message="什么是向量召回",
            assistant_message="已生成靶图与 7 槽位材料，fully_valid=True",
            label="full_pipeline",
        )
        await s.commit()
    assert turn1 == 1

    async with AsyncSessionLocal() as s:
        turn2 = await save_chat_turn(
            s,
            thread_id=tid,
            session_id="s-1",
            user_message="那负例材料再多给一个",
            assistant_message="已补充负例材料",
            label="build_graph",
        )
        await s.commit()
    assert turn2 == 2

    async with AsyncSessionLocal() as s:
        messages = await list_chat_messages(s, tid)
    assert [m["role"] for m in messages] == ["user", "assistant", "user", "assistant"]
    assert messages[0]["content"] == "什么是向量召回"
    assert messages[1]["content"].startswith("已生成靶图")
    assert messages[2]["content"] == "那负例材料再多给一个"
    assert messages[0]["label"] == "full_pipeline"
    assert messages[2]["label"] == "build_graph"


async def test_get_chat_session_after_turns():
    tid = _tid()
    async with AsyncSessionLocal() as s:
        await save_chat_turn(
            s,
            thread_id=tid,
            session_id="s-2",
            user_message="q1",
            assistant_message="a1",
            label="full_pipeline",
        )
        await s.commit()
    async with AsyncSessionLocal() as s:
        await save_chat_turn(
            s,
            thread_id=tid,
            session_id="s-2",
            user_message="q2",
            assistant_message="a2",
            label="build_graph",
        )
        await s.commit()
    async with AsyncSessionLocal() as s:
        session = await get_chat_session(s, tid)
    assert session is not None
    assert session["turn_count"] == 2
    assert session["last_label"] == "build_graph"
    assert session["summary"] is None
    assert session["session_id"] == "s-2"


async def test_save_chat_summary_upsert():
    tid = _tid()
    async with AsyncSessionLocal() as s:
        await save_chat_turn(
            s,
            thread_id=tid,
            session_id="s-3",
            user_message="q",
            assistant_message="a",
            label="full_pipeline",
        )
        await s.commit()

    async with AsyncSessionLocal() as s:
        await save_chat_summary(
            s, thread_id=tid, session_id="s-3", summary="摘要A：用户想学向量召回"
        )
        await s.commit()
    async with AsyncSessionLocal() as s:
        session = await get_chat_session(s, tid)
    assert session is not None and session["summary"] == "摘要A：用户想学向量召回"
    assert session["turn_count"] == 1  # 摘要 UPSERT 不改轮数

    async with AsyncSessionLocal() as s:
        await save_chat_summary(
            s, thread_id=tid, session_id="s-3", summary="摘要B：加了负例薄弱点"
        )
        await s.commit()
    async with AsyncSessionLocal() as s:
        session = await get_chat_session(s, tid)
    assert session is not None and session["summary"] == "摘要B：加了负例薄弱点"


async def test_save_chat_summary_creates_session_when_missing():
    tid = _tid()
    async with AsyncSessionLocal() as s:
        await save_chat_summary(
            s, thread_id=tid, session_id="s-4", summary="直接摘要"
        )
        await s.commit()
    async with AsyncSessionLocal() as s:
        session = await get_chat_session(s, tid)
    assert session is not None
    assert session["summary"] == "直接摘要"
    assert session["turn_count"] == 0


async def test_list_messages_limit_returns_most_recent():
    tid = _tid()
    async with AsyncSessionLocal() as s:
        for i in range(1, 4):
            await save_chat_turn(
                s,
                thread_id=tid,
                session_id="s-5",
                user_message=f"q{i}",
                assistant_message=f"a{i}",
                label="full_pipeline",
            )
        await s.commit()
    async with AsyncSessionLocal() as s:
        messages = await list_chat_messages(s, tid, limit=2)
    assert [m["content"] for m in messages] == ["q3", "a3"]
    assert [m["role"] for m in messages] == ["user", "assistant"]
