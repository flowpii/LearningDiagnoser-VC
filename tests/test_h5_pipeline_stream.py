# tests/test_h5_pipeline_stream.py
# H5：全链路 SSE（教师/调试视图）progress → result → done，与 /run 同链路并落库。
import json

import httpx
from fastapi import FastAPI

import backend.api.v1.pipeline as pipeline_api
from backend.dependencies import get_current_user

UID = "59f80507-4782-4d94-8e55-1ba11c53a334"


class _NullCtx:
    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False


class FakeSession:
    def __init__(self):
        self.committed = False

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False

    def begin_nested(self):
        return _NullCtx()

    async def commit(self):
        self.committed = True


def _app():
    from sse_starlette.sse import AppStatus

    AppStatus.should_exit = False
    AppStatus.should_exit_event = None
    app = FastAPI()
    app.include_router(pipeline_api.router, prefix="/api/v1/pipeline")

    async def _fake_user():
        return {"user_id": UID, "role": "learner", "tenant_id": "tenant_default"}

    app.dependency_overrides[get_current_user] = _fake_user
    return app


def _fake_result() -> dict:
    return {
        "knowledge": "求导法则",
        "status": "ok",
        "fully_valid": True,
        "target_graph": {
            "knowledge_class": "concept_only",
            "submodels": [{"id": "sm1", "role": "input_concept", "model_type": "discriminative"}],
            "deps": [],
            "entry": ["sm1"],
            "exit": ["sm1"],
        },
        "materials": [],
    }


async def test_pipeline_stream_emits_progress_result_done(monkeypatch):
    session = FakeSession()
    saved: dict = {}

    async def fake_iter(knowledge, *, knowledge_class="auto", max_repair=2):
        yield ("progress", "architect")
        yield ("progress", "material_smith")
        yield ("progress", "critic")
        yield ("result", _fake_result())

    async def fake_save(s, result, **kwargs):  # noqa: ANN001
        saved["committed_before"] = s.committed
        return {"run_id": "run-1", "target_graph_id": "g-1", "material_set_id": "m-1"}

    async def fake_sync(s, **kwargs):  # noqa: ANN001
        saved["synced"] = kwargs["knowledge"]
        return 1

    monkeypatch.setattr(pipeline_api, "iter_pipeline", fake_iter)
    monkeypatch.setattr(pipeline_api, "AsyncSessionLocal", lambda: session)
    monkeypatch.setattr(pipeline_api, "save_pipeline_result", fake_save)
    monkeypatch.setattr(pipeline_api, "sync_knowledge_from_graph", fake_sync)

    events: list[dict] = []
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        async with client.stream(
            "POST", "/api/v1/pipeline/stream", json={"knowledge": "求导法则"}
        ) as resp:
            assert resp.status_code == 200
            async for line in resp.aiter_lines():
                if line.startswith("data:"):
                    events.append(json.loads(line[5:].strip()))

    assert [e["type"] for e in events] == ["progress", "progress", "progress", "result", "done"]
    assert [e["stage"] for e in events[:3]] == ["architect", "material_smith", "critic"]
    assert events[0]["label"] == "正在拆解渐构靶图..."
    result = events[3]["result"]
    assert result["run_id"] == "run-1" and result["fully_valid"] is True
    assert saved["committed_before"] is False
    assert saved["synced"] == "求导法则"
    assert session.committed is True


async def test_pipeline_stream_emits_error_on_exception(monkeypatch):
    session = FakeSession()

    async def failing_iter(knowledge, **kwargs):
        yield ("progress", "architect")
        raise RuntimeError("boom")

    monkeypatch.setattr(pipeline_api, "iter_pipeline", failing_iter)
    monkeypatch.setattr(pipeline_api, "AsyncSessionLocal", lambda: session)

    events: list[dict] = []
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        async with client.stream(
            "POST", "/api/v1/pipeline/stream", json={"knowledge": "求导法则"}
        ) as resp:
            assert resp.status_code == 200
            async for line in resp.aiter_lines():
                if line.startswith("data:"):
                    events.append(json.loads(line[5:].strip()))

    assert [e["type"] for e in events] == ["progress", "error"]
    assert "异常" in events[1]["message"]


async def test_pipeline_stream_requires_knowledge(monkeypatch):
    events: list[dict] = []
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post("/api/v1/pipeline/stream", json={"knowledge": ""})
    assert resp.status_code == 422 and events == []
