# tests/test_chat_memory.py
# 会话记忆图（D3）验证：Checkpointer 累加 / thread 隔离 / 摘要压缩落库 / DB 回退。
import uuid

import pytest
from langchain_core.messages import AIMessage, HumanMessage

from backend.agents.chat_memory import nodes as chat_memory_nodes
from backend.agents.chat_memory.graph import (
    CHAT_MEMORY_GRAPH,
    load_chat_history,
    record_chat_turn,
)
from backend.core.memory import build_thread_id
from backend.db.chat_store import (
    get_chat_session,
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


def _uid() -> str:
    return str(uuid.uuid4())


def _sid() -> str:
    return f"s-{uuid.uuid4().hex[:8]}"


def test_graph_nodes_compiled():
    nodes = set(CHAT_MEMORY_GRAPH.nodes.keys())
    assert {"load_memory", "save_memory"} <= nodes


async def test_record_and_load_two_turns():
    uid, sid = _uid(), _sid()
    r1 = await record_chat_turn(
        uid, sid, "什么是向量召回", "已生成靶图", label="full_pipeline"
    )
    assert r1["turn_count"] == 1
    assert r1["should_summarize"] is False

    r2 = await record_chat_turn(
        uid, sid, "那负例材料呢", "已补充负例材料", label="full_pipeline"
    )
    assert r2["turn_count"] == 2

    hist = await load_chat_history(uid, sid)
    assert hist["turn_count"] == 2
    assert len(hist["messages"]) == 4
    assert hist["messages"][0].content == "什么是向量召回"
    assert isinstance(hist["messages"][0], HumanMessage)
    assert isinstance(hist["messages"][1], AIMessage)


async def test_thread_isolation():
    uid, sid = _uid(), _sid()
    await record_chat_turn(uid, sid, "会话A第一轮", "A1", label="full_pipeline")
    await record_chat_turn(uid, sid, "会话A第二轮", "A2", label="full_pipeline")
    # 同一用户不同会话互不影响
    other = await load_chat_history(uid, "another-" + sid)
    assert other["turn_count"] == 0
    assert other["messages"] == []
    # 不同用户同 session_id 互不影响
    await record_chat_turn(_uid(), sid, "别的用户的对话", "B1", label="full_pipeline")
    hist = await load_chat_history(uid, sid)
    assert hist["turn_count"] == 2
    assert all("别的用户" not in m.content for m in hist["messages"])


async def test_window_trimmed_on_load():
    uid, sid = _uid(), _sid()
    for i in range(1, 4):
        await record_chat_turn(uid, sid, f"q{i}", f"a{i}", label="build_graph")
    hist = await load_chat_history(uid, sid, window_size=2)
    assert len(hist["messages"]) == 4
    assert hist["messages"][0].content == "q2"
    assert hist["turn_count"] == 3


async def test_summary_trigger_at_tenth_turn(monkeypatch):
    uid, sid = _uid(), _sid()
    calls: list[tuple[int, str]] = []

    async def fake_compress(messages, existing_summary=None, *, llm=None):
        calls.append((len(messages), existing_summary or ""))
        return "压缩摘要：用户想学向量召回，薄弱点在负例"

    monkeypatch.setattr(chat_memory_nodes, "compress_to_summary", fake_compress)

    for i in range(1, 10):
        r = await record_chat_turn(uid, sid, f"q{i}", f"a{i}", label="full_pipeline")
        assert r["should_summarize"] is False
    assert calls == []

    r10 = await record_chat_turn(uid, sid, "q10", "a10", label="full_pipeline")
    assert r10["should_summarize"] is True
    assert r10["summary"] == "压缩摘要：用户想学向量召回，薄弱点在负例"
    assert len(calls) == 1
    assert calls[0][0] == 20  # 10 轮 = 20 条消息
    assert calls[0][1] == ""  # 首次压缩无旧摘要

    # 摘要已 UPSERT 到 chat_sessions
    thread_id = build_thread_id(uid, sid)
    async with AsyncSessionLocal() as s:
        sess = await get_chat_session(s, thread_id)
    assert sess is not None
    assert sess["summary"] == "压缩摘要：用户想学向量召回，薄弱点在负例"


async def test_load_falls_back_to_db_when_checkpointer_empty():
    # 模拟进程重启：只有 DB 持久化历史、Checkpointer 里没有该 thread
    uid, sid = str(uuid.uuid4()), _sid()
    thread_id = build_thread_id(uid, sid)
    async with AsyncSessionLocal() as s:
        await save_chat_turn(
            s,
            thread_id=thread_id,
            session_id=sid,
            user_message="什么是向量召回",
            assistant_message="已生成靶图",
            label="full_pipeline",
        )
        await save_chat_summary(
            s,
            thread_id=thread_id,
            session_id=sid,
            summary="DB 里的学习画像摘要",
        )
        await s.commit()

    hist = await load_chat_history(uid, sid)
    assert hist["turn_count"] == 1
    assert hist["summary"] == "DB 里的学习画像摘要"
    assert len(hist["messages"]) == 2
    assert hist["messages"][0].content == "什么是向量召回"
    assert hist["messages"][1].content == "已生成靶图"
