# tests/test_observability.py
# 可观测性（E3）验证：默认 Noop / 注入 fake client 的 trace 调用序列 /
# 观测异常不阻断业务 / unified_chat SSE 接入 trace（span + fully_valid score）。
import json
from contextlib import nullcontext

import httpx
import pytest

from backend.core import observability
from backend.core.observability import (
    is_observability_enabled,
    reset_observability,
    turn_trace,
)


# ── fake Langfuse client（验证 TurnTrace 对 SDK 的调用序列）─────────
class FakeSpanCM:
    def __init__(self, client, kwargs):
        self.client = client
        self.kwargs = kwargs

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class FakeLangfuseClient:
    def __init__(self):
        self.span_calls: list[dict] = []
        self.updates: list[dict] = []
        self.scores: list[dict] = []
        self.flushed = 0
        self.trace_id = "trace-123"

    def start_as_current_observation(self, **kwargs):
        self.span_calls.append(kwargs)
        return FakeSpanCM(self, kwargs)

    def get_current_trace_id(self):
        return self.trace_id

    def update_current_span(self, **kwargs):
        self.updates.append(kwargs)

    def score_current_trace(self, **kwargs):
        self.scores.append(kwargs)

    def flush(self):
        self.flushed += 1


def test_disabled_by_default():
    reset_observability()
    assert is_observability_enabled() is False
    assert observability.get_langfuse_client() is None

    trace = turn_trace(name="t", user_id="u1", session_id="s1")
    assert trace.enabled is False
    with trace:
        with trace.span("routing"):
            pass
        trace.update(output={"x": 1})
        trace.score("fully_valid", 1.0)
    assert trace.trace_id is None


def test_enabled_turn_trace_calls_client_sequence():
    fake = FakeLangfuseClient()
    trace = turn_trace(
        name="chat-stream",
        user_id="u1",
        session_id="s1",
        tags=["chat", "stream"],
        input={"message": "hi"},
        client=fake,
    )
    assert trace.enabled is True
    with trace:
        assert trace.trace_id == "trace-123"
        with trace.span("routing"):
            pass
        trace.update(output={"label": "build_graph"})
        trace.score("fully_valid", 1.0, comment="ok")

    assert [c["name"] for c in fake.span_calls] == ["chat-stream", "routing"]
    assert fake.span_calls[0]["as_type"] == "chain"
    assert fake.span_calls[0]["input"] == {"message": "hi"}
    assert fake.span_calls[1]["as_type"] == "span"
    assert fake.updates == [
        {"output": {"label": "build_graph"}, "metadata": None, "level": None}
    ]
    assert fake.scores == [{"name": "fully_valid", "value": 1.0, "comment": "ok"}]
    assert fake.flushed == 1


def test_observability_error_never_breaks_call():
    class BoomClient(FakeLangfuseClient):
        def update_current_span(self, **kwargs):
            raise RuntimeError("boom update")

        def score_current_trace(self, **kwargs):
            raise RuntimeError("boom score")

        def flush(self):
            raise RuntimeError("boom flush")

    fake = BoomClient()
    with turn_trace(name="t", client=fake) as trace:
        trace.update(output=1)
        trace.score("x", 1.0)
    # 不抛异常即通过

    class BadEnterClient(FakeLangfuseClient):
        def start_as_current_observation(self, **kwargs):
            raise RuntimeError("boom enter")

    with turn_trace(name="t", client=BadEnterClient()) as trace2:
        trace2.update(output=1)
    assert trace2.trace_id is None


# ── unified_chat SSE 接入 trace（e2e，依赖全 fake 化）────────────
class FakeTrace:
    def __init__(self):
        self.spans: list[str] = []
        self.updates: list[dict] = []
        self.scores: list[tuple] = []
        self.flush_count = 0
        self.trace_id = "trace-test"
        self.entered = False
        self.exited = False

    def __enter__(self):
        self.entered = True
        return self

    def __exit__(self, *exc):
        self.exited = True
        self.flush_count += 1
        return False

    def span(self, name, *, input=None):
        self.spans.append(name)
        return nullcontext()

    def update(self, **kwargs):
        self.updates.append(kwargs)

    def score(self, name, value, **kwargs):
        self.scores.append((name, value))

    def flush(self):
        self.flush_count += 1


@pytest.fixture(autouse=True)
def _reset_sse_app_status():
    from sse_starlette.sse import AppStatus

    AppStatus.should_exit = False
    AppStatus.should_exit_event = None
    yield
    AppStatus.should_exit = False
    AppStatus.should_exit_event = None


def _build_app():
    from fastapi import FastAPI

    from backend.api.v1 import unified_chat
    from backend.dependencies import get_current_user, get_db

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
    transport = httpx.ASGITransport(app=app)
    events = []
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        async with client.stream("POST", "/api/v1/chat/stream", json=payload) as resp:
            assert resp.status_code == 200
            async for line in resp.aiter_lines():
                if line.startswith("data:"):
                    events.append(json.loads(line[5:].strip()))
    return events


@pytest.fixture
def _patch_chat(monkeypatch):
    from backend.api.v1 import unified_chat

    async def _fake_load(user_id, session_id, *, window_size=10, db=None):
        return {"messages": [], "summary": "", "turn_count": 0}

    async def _fake_record(*args, **kwargs):
        return {"turn_count": 1, "summary": "", "should_summarize": False}

    async def _fake_save(db, **kwargs):
        return 1

    async def _fake_save_pipeline(db, result, *, created_by=None, tenant_id="tenant_default"):
        return {"run_id": "r1", "target_graph_id": "g1", "material_set_id": "m1"}

    monkeypatch.setattr(unified_chat, "load_chat_history", _fake_load)
    monkeypatch.setattr(unified_chat, "record_chat_turn", _fake_record)
    monkeypatch.setattr(unified_chat, "save_chat_turn", _fake_save)
    monkeypatch.setattr(unified_chat, "save_pipeline_result", _fake_save_pipeline)
    return unified_chat


async def test_chat_stream_wires_trace(_patch_chat, monkeypatch):
    from backend.api.v1.unified_chat import _RouteResult

    unified_chat = _patch_chat

    fake_trace = FakeTrace()
    created: dict = {}

    def _fake_turn_trace(**kwargs):
        created.update(kwargs)
        return fake_trace

    async def _fake_route(message, *, llm=None, history=None):
        return _RouteResult(
            label="full_pipeline",
            execution_mode="pipeline",
            confidence=0.85,
            reason="测试",
        )

    async def _fake_iter(knowledge, **kwargs):
        yield ("progress", "architect")
        yield ("result", {
            "knowledge": knowledge,
            "status": "ok",
            "fully_valid": True,
            "target_graph": {},
            "target_graph_status": "ok",
            "architect_issues": [],
            "materials": [],
            "material_issues": [],
            "slot_count": 7,
            "degraded_count": 0,
            "critic": {"scores": {}, "issues": [], "passed": True},
            "duration_ms": 1,
            "error": None,
        })

    monkeypatch.setattr(unified_chat, "turn_trace", _fake_turn_trace)
    monkeypatch.setattr(unified_chat, "_llm_route", _fake_route)
    monkeypatch.setattr(unified_chat, "iter_pipeline", _fake_iter)

    app = _build_app()
    events = await _collect(app, {"session_id": "s-obs", "message": "什么是向量召回"})
    assert events[-1]["type"] == "done"

    # trace 创建参数
    assert created["name"] == "chat-stream"
    assert created["session_id"] == "s-obs"
    assert created["user_id"] == "00000000-0000-0000-0000-000000000001"
    assert "chat" in created["tags"]
    assert created["input"] == {"message": "什么是向量召回"}
    # span / score / output
    assert fake_trace.entered and fake_trace.exited
    assert fake_trace.spans == ["routing", "pipeline"]
    assert fake_trace.scores == [("fully_valid", 1.0)]
    assert fake_trace.updates[-1]["output"]["label"] == "full_pipeline"
    assert fake_trace.flush_count >= 1


async def test_chat_stream_pre_filter_trace(_patch_chat, monkeypatch):
    unified_chat = _patch_chat
    fake_trace = FakeTrace()
    monkeypatch.setattr(unified_chat, "turn_trace", lambda **kw: fake_trace)

    async def _boom(message, *, llm=None, history=None):
        raise AssertionError("前置拦截不应调路由")

    monkeypatch.setattr(unified_chat, "_llm_route", _boom)

    app = _build_app()
    events = await _collect(app, {"session_id": "s-pre", "message": "你好"})
    assert [e["type"] for e in events] == ["token", "done"]
    assert fake_trace.spans == []
    assert fake_trace.scores == []
    assert fake_trace.updates[-1]["output"]["label"] == "pre_filter"
    assert fake_trace.exited
