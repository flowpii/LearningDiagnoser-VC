# tests/test_unified_chat_stream.py
# C2 SSE 分发端点离线验证：前置拦截 / full_pipeline / build_graph / guidance / clarify / 异常。
import json

import httpx
import pytest
from fastapi import FastAPI

from backend.api.v1 import unified_chat
from backend.dependencies import get_current_user, get_db

_FAKE_RESULT = {
    "knowledge": "什么是向量召回",
    "status": "ok",
    "fully_valid": True,
    "target_graph": {"knowledge": "什么是向量召回"},
    "target_graph_status": "ok",
    "architect_issues": [],
    "materials": [{"material_id": "mat_sm1_positive_1"}],
    "material_issues": [],
    "slot_count": 7,
    "degraded_count": 0,
    "critic": {"scores": {"alignment": 4}, "issues": [], "passed": True},
    "duration_ms": 12,
    "error": None,
}


@pytest.fixture(autouse=True)
def _fake_chat_memory(monkeypatch):
    """多轮记忆调用 fake 化：本文件保持离线/无 DB 写入（多轮真实链路见 test_unified_chat_history.py）。"""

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
    """sse-starlette 的 AppStatus.should_exit_event 是跨测试共用的 anyio.Event，
    会在首个测试的事件循环里创建；pytest-asyncio 每测试一个 loop，必须重置。"""
    from sse_starlette.sse import AppStatus

    AppStatus.should_exit = False
    AppStatus.should_exit_event = None
    yield
    AppStatus.should_exit = False
    AppStatus.should_exit_event = None


@pytest.fixture
def app():
    test_app = FastAPI()
    test_app.include_router(unified_chat.router, prefix="/api/v1/chat")

    async def _fake_user():
        return {
            "user_id": "00000000-0000-0000-0000-000000000001",
            "role": "learner",
            "tenant_id": "tenant_default",
        }

    async def _fake_db():
        yield None

    test_app.dependency_overrides[get_current_user] = _fake_user
    test_app.dependency_overrides[get_db] = _fake_db
    return test_app


async def _collect(app, payload):
    """调 SSE 端点并收集所有 data: 事件的 JSON 列表。"""
    transport = httpx.ASGITransport(app=app)
    events = []
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        async with client.stream("POST", "/api/v1/chat/stream", json=payload) as resp:
            assert resp.status_code == 200
            async for line in resp.aiter_lines():
                if line.startswith("data:"):
                    events.append(json.loads(line[5:].strip()))
    return events


def _route(label: str):
    from backend.api.v1.unified_chat import _LABEL_TO_MODE, _RouteResult

    async def _fake_route(message, *, llm=None, history=None):
        return _RouteResult(
            label=label,
            execution_mode=_LABEL_TO_MODE[label],
            confidence=0.85,
            reason="测试路由",
        )

    return _fake_route


async def test_pre_filter_branch_zero_llm(app, monkeypatch):
    async def _boom(message, *, llm=None, history=None):
        raise AssertionError("前置拦截命中时不应调用 LLM 路由")

    monkeypatch.setattr(unified_chat, "_llm_route", _boom)
    events = await _collect(app, {"session_id": "s1", "message": "你好"})
    assert [e["type"] for e in events] == ["token", "done"]
    assert "学诊" in events[0]["content"]


async def test_full_pipeline_stream(app, monkeypatch):
    monkeypatch.setattr(unified_chat, "_llm_route", _route("full_pipeline"))

    async def _fake_iter(knowledge, **kwargs):
        yield ("progress", "architect")
        yield ("progress", "material_smith")
        yield ("progress", "critic")
        yield ("result", dict(_FAKE_RESULT))

    saved: dict = {}

    async def _fake_save(db, result, *, created_by=None, tenant_id="tenant_default"):
        saved["by"] = created_by
        saved["tenant"] = tenant_id
        return {
            "run_id": "00000000-0000-0000-0000-0000000000aa",
            "target_graph_id": "00000000-0000-0000-0000-0000000000bb",
            "material_set_id": "00000000-0000-0000-0000-0000000000cc",
        }

    monkeypatch.setattr(unified_chat, "iter_pipeline", _fake_iter)
    monkeypatch.setattr(unified_chat, "save_pipeline_result", _fake_save)

    events = await _collect(app, {"session_id": "s2", "message": "什么是向量召回"})
    assert [e["type"] for e in events] == [
        "routing_decision",
        "pipeline_plan",
        "progress",
        "progress",
        "progress",
        "result",
        "done",
    ]

    decision = events[0]
    assert decision["label"] == "full_pipeline"
    assert decision["execution_mode"] == "pipeline"
    assert decision["display"] == "学诊全链路"
    assert decision["confidence"] == 0.85

    plan = events[1]
    assert plan["title"] == "学诊全链路"
    assert [s["agent_type"] for s in plan["steps"]] == [
        "architect",
        "material_smith",
        "critic",
    ]

    assert [e["stage"] for e in events[2:5]] == [
        "architect",
        "material_smith",
        "critic",
    ]
    assert events[2]["label"] == "正在拆解渐构靶图..."

    result = events[5]["result"]
    assert result["fully_valid"] is True
    assert result["run_id"] == "00000000-0000-0000-0000-0000000000aa"
    assert result["target_graph_id"] == "00000000-0000-0000-0000-0000000000bb"
    assert saved == {
        "by": "00000000-0000-0000-0000-000000000001",
        "tenant": "tenant_default",
    }


async def test_build_graph_stream(app, monkeypatch):
    monkeypatch.setattr(unified_chat, "_llm_route", _route("build_graph"))

    async def _fake_architect(knowledge, **kwargs):
        return {
            "graph": {"knowledge": knowledge},
            "status": "ok",
            "issues": [],
            "attempt": 1,
        }

    monkeypatch.setattr(unified_chat, "run_architect", _fake_architect)

    events = await _collect(
        app, {"session_id": "s3", "message": "只帮我拆靶图：什么是向量召回"}
    )
    assert [e["type"] for e in events] == [
        "routing_decision",
        "progress",
        "result",
        "done",
    ]
    assert events[0]["label"] == "build_graph"
    assert events[0]["execution_mode"] == "single"
    result = events[2]["result"]
    assert result["mode"] == "build_graph"
    assert result["status"] == "ok"
    assert result["target_graph"]["knowledge"] == "只帮我拆靶图：什么是向量召回"


async def test_guidance_for_materials(app, monkeypatch):
    monkeypatch.setattr(unified_chat, "_llm_route", _route("materials"))
    events = await _collect(app, {"session_id": "s4", "message": "帮我生成材料"})
    assert [e["type"] for e in events] == ["routing_decision", "guidance", "done"]
    assert events[1]["action_url"] == "/api/v1/pipeline/run"
    assert "靶图" in events[1]["message"]


async def test_clarify_guidance(app, monkeypatch):
    monkeypatch.setattr(unified_chat, "_llm_route", _route("clarify"))
    events = await _collect(app, {"session_id": "s5", "message": "嗯"})
    assert [e["type"] for e in events] == ["routing_decision", "guidance", "done"]
    assert events[1]["action_url"] == ""
    assert "更具体" in events[1]["message"]


async def test_pipeline_error_emits_error_event(app, monkeypatch):
    monkeypatch.setattr(unified_chat, "_llm_route", _route("full_pipeline"))

    async def _boom_iter(knowledge, **kwargs):
        yield ("progress", "architect")
        raise RuntimeError("llm exploded")

    monkeypatch.setattr(unified_chat, "iter_pipeline", _boom_iter)
    monkeypatch.setattr(
        unified_chat, "save_pipeline_result", lambda *a, **k: _fail("不应落库")
    )
    events = await _collect(app, {"session_id": "s6", "message": "什么是向量召回"})
    assert [e["type"] for e in events] == [
        "routing_decision",
        "pipeline_plan",
        "progress",
        "error",
        "done",
    ]
    assert "异常" in events[3]["message"]


async def _fail(msg: str):
    raise AssertionError(msg)
