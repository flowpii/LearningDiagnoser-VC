# tests/test_integration_chat.py
# C3 集成验证：统一入口挂到 /api/v1/chat/stream、CORS 中间件生效、走真实 JWT 的 SSE 流。
import json

import pytest
from httpx import ASGITransport, AsyncClient
from sse_starlette.sse import AppStatus

from backend.db.seed import seed_users
from backend.dependencies import engine
from backend.main import app


@pytest.fixture(autouse=True)
def _fake_chat_memory(monkeypatch):
    """多轮记忆调用 fake 化：本文件聚焦路由挂载/CORS/JWT，不写真实对话历史。"""
    from backend.api.v1 import unified_chat

    async def _fake_load(user_id, session_id, *, window_size=10, db=None):
        return {"messages": [], "summary": "", "turn_count": 0}

    async def _fake_record(user_id, session_id, user_message, assistant_message, **kwargs):
        return {"turn_count": 1, "summary": "", "should_summarize": False}

    async def _fake_save(db, **kwargs):
        return 1

    monkeypatch.setattr(unified_chat, "load_chat_history", _fake_load)
    monkeypatch.setattr(unified_chat, "record_chat_turn", _fake_record)
    monkeypatch.setattr(unified_chat, "save_chat_turn", _fake_save)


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


def test_chat_route_is_mounted():
    paths = {getattr(r, "path", "") for r in app.routes}
    assert "/api/v1/chat/stream" in paths
    assert "/api/v1/pipeline/run" in paths
    assert "/api/v1/auth/login" in paths


def test_cors_middleware_installed():
    names = [getattr(m, "cls", type(m)).__name__ for m in app.user_middleware]
    assert "CORSMiddleware" in names


async def test_chat_stream_requires_auth():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post(
            "/api/v1/chat/stream",
            json={"session_id": "s1", "message": "你好"},
        )
        assert r.status_code in (401, 403)


async def test_chat_stream_end_to_end_with_real_token():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        await seed_users()
        r = await client.post(
            "/api/v1/auth/login",
            json={"username": "learner@example.com", "password": "Learner@123456"},
        )
        assert r.status_code == 200
        token = r.json()["access_token"]

        events = []
        async with client.stream(
            "POST",
            "/api/v1/chat/stream",
            json={"session_id": "e2e-1", "message": "你好"},
            headers={"Authorization": f"Bearer {token}"},
        ) as resp:
            assert resp.status_code == 200
            assert resp.headers["content-type"].startswith("text/event-stream")
            async for line in resp.aiter_lines():
                if line.startswith("data:"):
                    events.append(json.loads(line[5:].strip()))

        assert [e["type"] for e in events] == ["token", "done"]
        assert "学诊" in events[0]["content"]
