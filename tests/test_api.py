# tests/test_api.py
# FastAPI 接口层端到端验证：health / 鉴权 / pipeline/run 落库 / pipeline/runs 列表。
# 不联网：pipeline 里的 run_pipeline 用 monkeypatch 替换为 Fake 返回。
from httpx import ASGITransport, AsyncClient

from backend.api.v1 import pipeline as pipeline_api
from backend.db.seed import seed_users
from backend.dependencies import engine
from backend.main import app
import pytest


@pytest.fixture(autouse=True)
async def _dispose_engine():
    yield
    await engine.dispose()


def _fake_result(knowledge: str) -> dict:
    return {
        "knowledge": knowledge,
        "status": "ok",
        "fully_valid": True,
        "target_graph": {
            "knowledge_class": "concept_only",
            "submodels": [
                {
                    "id": "sm1",
                    "role": "input_concept",
                    "model_type": "discriminative",
                    "materials_required": ["upper", "positive", "negative", "verify"],
                }
            ],
            "deps": [],
            "entry": ["sm1"],
            "exit": ["sm1"],
        },
        "target_graph_status": "ok",
        "architect_issues": [],
        "materials": [
            {
                "material_id": "mat_sm1_positive_1",
                "submodel_id": "sm1",
                "type": "positive",
                "title": "正例",
                "content": "x",
                "source": "generated",
            }
        ],
        "material_issues": [],
        "slot_count": 1,
        "degraded_count": 0,
        "critic": {
            "scores": {"alignment": 4.0},
            "issues": [],
            "passed": True,
        },
        "duration_ms": 12,
        "error": None,
    }


async def _fake_run_pipeline(knowledge: str, *, knowledge_class="auto", max_repair=2):
    return _fake_result(knowledge)


def _client() -> AsyncClient:
    transport = ASGITransport(app=app)
    return AsyncClient(transport=transport, base_url="http://test")


async def _login(client: AsyncClient) -> str:
    await seed_users()
    r = await client.post(
        "/api/v1/auth/login",
        json={"username": "learner@example.com", "password": "Learner@123456"},
    )
    assert r.status_code == 200
    return str(r.json()["access_token"])


async def test_health():
    async with _client() as client:
        r = await client.get("/health")
        assert r.status_code == 200
        assert r.json()["status"] == "ok"


async def test_run_requires_auth():
    async with _client() as client:
        r = await client.post("/api/v1/pipeline/run", json={"knowledge": "向量召回"})
        assert r.status_code in (401, 403)


async def test_pipeline_run_persists_and_lists(monkeypatch):
    monkeypatch.setattr(pipeline_api, "run_pipeline", _fake_run_pipeline)
    async with _client() as client:
        token = await _login(client)
        headers = {"Authorization": f"Bearer {token}"}

        r = await client.post(
            "/api/v1/pipeline/run",
            json={"knowledge": "向量召回"},
            headers=headers,
        )
        assert r.status_code == 200, r.text
        body = r.json()
        assert body["fully_valid"] is True
        assert body["run_id"]
        assert body["target_graph_id"]
        assert body["material_set_id"]

        listed = await client.get("/api/v1/pipeline/runs", headers=headers)
        assert listed.status_code == 200
        run_ids = [item["run_id"] for item in listed.json()]
        assert body["run_id"] in run_ids
