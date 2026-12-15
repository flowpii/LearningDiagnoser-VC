# tests/test_unified_chat_history.py
# D3 统一入口多轮记忆/对话历史 e2e：真实会话记忆图 + 真实 DB，路由与链路用 fake。
import json
import uuid

import httpx
import pytest
from fastapi import FastAPI
from sse_starlette.sse import AppStatus

from backend.api.v1 import unified_chat
from backend.api.v1.unified_chat import _LABEL_TO_MODE, _RouteResult
from backend.db.migrations import run_migrations
from backend.dependencies import AsyncSessionLocal, engine, get_current_user, get_db
from backend.main import app as main_app


@pytest.fixture(autouse=True)
def _reset_sse_app_status():
    AppStatus.should_exit = False
    AppStatus.should_exit_event = None
    yield
    AppStatus.should_exit = False
    AppStatus.should_exit_event = None


@pytest.fixture(autouse=True)
async def _dispose_engine():
    yield
    await engine.dispose()


@pytest.fixture(autouse=True)
async def _ensure_tables():
    await run_migrations()


class _Ctx:
    def __init__(self):
        self.user_id = str(uuid.uuid4())
        self.session_id = f"s-{uuid.uuid4().hex[:8]}"
        self.route_calls: list = []


@pytest.fixture
def ctx():
    return _Ctx()


@pytest.fixture
def app(ctx):
    test_app = FastAPI()
    test_app.include_router(unified_chat.router, prefix="/api/v1/chat")

    async def _fake_user():
        return {
            "user_id": ctx.user_id,
            "role": "learner",
            "tenant_id": "tenant_default",
        }

    async def _real_db():
        async with AsyncSessionLocal() as s:
            try:
                yield s
                await s.commit()
            except Exception:
                await s.rollback()
                raise

    test_app.dependency_overrides[get_current_user] = _fake_user
    test_app.dependency_overrides[get_db] = _real_db
    return test_app


async def _collect(app, payload):
    transport = httpx.ASGITransport(app=app)
    events = []
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        async with client.stream("POST", "/api/v1/chat/stream", json=payload) as resp:
            assert resp.status_code == 200
            async for line in resp.aiter_lines():
                if line.startswith("data:"):
                    events.append(json.loads(line[5:].strip()))
    return events


def _fake_route(ctx):
    async def _route(message, *, llm=None, history=None):
        ctx.route_calls.append(history)
        return _RouteResult(
            label="build_graph",
            execution_mode=_LABEL_TO_MODE["build_graph"],
            confidence=0.85,
            reason="测试路由",
        )

    return _route


async def test_multi_turn_history_flow(app, ctx, monkeypatch):
    monkeypatch.setattr(unified_chat, "_llm_route", _fake_route(ctx))

    async def _fake_architect(knowledge, **kwargs):
        return {"graph": {"knowledge": knowledge}, "status": "ok", "issues": []}

    monkeypatch.setattr(unified_chat, "run_architect", _fake_architect)

    # ── 第 1 轮：新会话无 history 事件，路由无上下文 ──
    ev1 = await _collect(
        app, {"session_id": ctx.session_id, "message": "只帮我拆靶图：向量召回"}
    )
    assert [e["type"] for e in ev1] == ["routing_decision", "progress", "result", "done"]
    assert ctx.route_calls[0] is None

    # ── 第 2 轮：带 history 事件 + 路由收到多轮上下文 ──
    ev2 = await _collect(
        app, {"session_id": ctx.session_id, "message": "那它的负例材料呢"}
    )
    assert [e["type"] for e in ev2] == [
        "history",
        "routing_decision",
        "progress",
        "result",
        "done",
    ]
    history = ev2[0]
    assert history["turn_count"] == 1
    assert len(history["recent"]) == 2
    assert history["recent"][0] == {
        "role": "user",
        "content": "只帮我拆靶图：向量召回",
    }
    assert history["recent"][1]["role"] == "assistant"
    assert "已拆解靶图" in history["recent"][1]["content"]
    assert ctx.route_calls[1] is not None
    assert ctx.route_calls[1]["turn_count"] == 1

    # ── 历史查询接口（真实 DB） ──
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.get(f"/api/v1/chat/history/{ctx.session_id}")
        assert r.status_code == 200
        body = r.json()
    assert body["turn_count"] == 2
    assert body["last_label"] == "build_graph"
    assert [m["role"] for m in body["messages"]] == [
        "user",
        "assistant",
        "user",
        "assistant",
    ]
    assert body["messages"][0]["content"] == "只帮我拆靶图：向量召回"
    assert body["messages"][1]["content"].startswith("已拆解靶图")
    assert body["messages"][2]["content"] == "那它的负例材料呢"


async def test_pre_filter_turn_recorded(app, ctx):
    ev = await _collect(app, {"session_id": ctx.session_id, "message": "你好"})
    assert [e["type"] for e in ev] == ["token", "done"]

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.get(f"/api/v1/chat/history/{ctx.session_id}")
        assert r.status_code == 200
        body = r.json()
    assert body["turn_count"] == 1
    assert body["last_label"] == "pre_filter"
    assert [m["role"] for m in body["messages"]] == ["user", "assistant"]
    assert body["messages"][0]["content"] == "你好"


async def test_history_endpoint_mounted_and_requires_auth():
    paths = {getattr(r, "path", "") for r in main_app.routes}
    assert "/api/v1/chat/history/{session_id}" in paths

    transport = httpx.ASGITransport(app=main_app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.get("/api/v1/chat/history/s-1")
        assert r.status_code in (401, 403)
