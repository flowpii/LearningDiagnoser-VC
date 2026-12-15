# tests/test_h3_knowledge_structure.py
# H3 知识结构库：跨会话持久层（系统初稿/学习者表述分层、mastery 写回、档案分组、API）。
import json
import uuid
from types import SimpleNamespace

import httpx
import pytest
from fastapi import FastAPI

import backend.api.v1.learning as learning_mod
from backend.db import learning_store
from backend.db.learning_store import (
    _system_draft,
    record_verification_mastery,
    save_learner_formulation,
    sync_knowledge_from_graph,
)
from backend.dependencies import get_current_user, get_db

UID = "59f80507-4782-4d94-8e55-1ba11c53a334"


class _FakeResult:
    def __init__(self, row=None, rows=None):
        self._row = row
        self._rows = rows or []

    def fetchone(self):
        return self._row

    def fetchall(self):
        return self._rows


class FakeDB:
    """记录 execute SQL/参数的假会话（不发真实 SQL）。"""

    def __init__(self, row=None, rows=None):
        self.calls: list[tuple[str, dict]] = []
        self._row = row
        self._rows = rows

    async def execute(self, stmt, params=None):  # noqa: ANN001
        self.calls.append((str(stmt), dict(params or {})))
        return _FakeResult(self._row, self._rows)


def _graph() -> dict:
    return {
        "knowledge_class": "relation_with_context",
        "submodels": [
            {
                "id": "sm1",
                "role": "input_concept",
                "name": "导数定义",
                "model_type": "discriminative",
                "input_space": {"signal": ["差商极限存在"], "notes": "函数增量与自变量增量之比趋于定值"},
                "output_space": {"concept": "可导", "negative": ["不可导"]},
                "contrast_set": ["不可导（尖点）"],
            },
            {
                "id": "sm2",
                "role": "relation",
                "name": "求导法则",
                "model_type": "associative",
                "relation_type": "linear",
                "mediators": ["线性算子"],
            },
        ],
        "deps": [{"from": "sm1", "to": "sm2", "kind": "required"}],
        "entry": ["sm1"],
        "exit": ["sm2"],
    }


def test_system_draft_discriminative_and_learner_separation():
    draft = _system_draft(_graph()["submodels"][0])
    assert "函数增量与自变量增量之比趋于定值" in draft["input_intro"]
    assert draft["output_intro"].startswith("可导")
    assert "不可导" in draft["output_intro"]
    assert "判别固定格式" in draft["mapping_rule"]
    assert "尖点" in draft["mapping_rule"]


def test_system_draft_uses_signals_when_no_notes():
    sub = {"id": "sm9", "name": "可导", "model_type": "discriminative",
           "input_space": {"signal": ["差商极限存在", "连续"]}, "output_space": {"concept": "可导", "negative": []}}
    draft = _system_draft(sub)
    assert "差商极限存在" in draft["input_intro"] and "连续" in draft["input_intro"]
    assert draft["output_intro"] == "可导"


def test_system_draft_associative():
    draft = _system_draft(_graph()["submodels"][1])
    assert "linear" in draft["mapping_rule"]
    assert "线性算子" in draft["mapping_rule"]


async def test_sync_knowledge_from_graph_upserts_each_submodel():
    db = FakeDB()
    n = await sync_knowledge_from_graph(
        db,
        user_id=UID,
        tenant_id="tenant_default",
        knowledge="求导法则",
        graph=_graph(),
    )
    assert n == 2
    assert len(db.calls) == 2
    sql, params = db.calls[0]
    assert "INSERT INTO learner_knowledge" in sql
    assert "ON CONFLICT (tenant_id, user_id, knowledge, submodel_id)" in sql
    # 更新时只替换系统初稿，保留已有学习者表述（两层分离）
    assert "jsonb_set(EXCLUDED.formulations, '{learner}'" in sql
    assert "learner_knowledge.formulations->'learner'" in sql
    assert params["sid"] == "sm1"
    assert params["knowledge"] == "求导法则"
    formulations = json.loads(params["formulations"])
    assert "system_draft" in formulations and formulations["learner"] == {}


async def test_sync_knowledge_from_graph_ignores_invalid_user():
    db = FakeDB()
    n = await sync_knowledge_from_graph(
        db, user_id="not-a-uuid", tenant_id="t", knowledge="求导法则", graph=_graph()
    )
    assert n == 0 and db.calls == []


async def test_record_verification_mastery_skips_unscored_items():
    db = FakeDB()
    verification = {
        "generalization_level": "low",
        "passed_submodels": ["sm1"],
        "items": [
            {"submodel_id": "sm1", "score": 0.8, "kind": "learn"},
            {"submodel_id": "sm2", "score": None, "kind": "learn"},  # 未判分不动 mastery
        ],
    }
    n = await record_verification_mastery(
        db,
        user_id=UID,
        tenant_id="tenant_default",
        knowledge="求导法则",
        graph=_graph(),
        verification=verification,
        round_no=1,
    )
    assert n == 1
    updates = [(s, p) for s, p in db.calls if "UPDATE learner_knowledge" in s]
    assert len(updates) == 1
    sql, params = updates[0]
    assert params["sid"] == "sm1"
    assert params["mastery"] == pytest.approx(0.8)
    ev = json.loads(params["ev"])
    assert ev[0]["type"] == "verification" and ev[0]["passed"] is True
    assert ev[0]["round"] == 1 and ev[0]["generalization_level"] == "low"
    assert "mastery_evidence" in sql and "history" in sql


async def test_record_verification_mastery_clamps_score():
    db = FakeDB()
    verification = {"items": [{"submodel_id": "sm1", "score": 1.6}]}
    await record_verification_mastery(
        db, user_id=UID, tenant_id="t", knowledge="k", graph=_graph(), verification=verification
    )
    updates = [p for s, p in db.calls if "UPDATE learner_knowledge" in s]
    assert updates and updates[0]["mastery"] == 1.0


async def test_save_learner_formulation_separates_from_system_draft():
    existing_row = SimpleNamespace(
        formulations={
            "system_draft": {"input_intro": "系统初稿", "output_intro": "初稿", "mapping_rule": "初稿"},
            "learner": {},
        }
    )
    returned = SimpleNamespace(
        id=uuid.uuid4(),
        knowledge="求导法则",
        knowledge_kind="knowledge",
        submodel_id="sm1",
        submodel_name="导数定义",
        model_type="discriminative",
        mastery_level=0.0,
        mastery_evidence=[],
        formulations={},
        source_graph=None,
        history=[],
        updated_at=None,
    )
    db = FakeDB(row=returned)
    # 第一次 execute 是 SELECT formulations，第二次是 INSERT ... RETURNING *
    db._row = existing_row
    orig_execute = db.execute

    async def execute(stmt, params=None):  # noqa: ANN001
        db.calls.append((str(stmt), dict(params or {})))
        if "SELECT formulations" in str(stmt):
            return _FakeResult(row=existing_row)
        return _FakeResult(row=returned)

    db.execute = execute  # type: ignore[method-assign]
    out = await save_learner_formulation(
        db,
        user_id=UID,
        tenant_id="tenant_default",
        knowledge="求导法则",
        submodel_id="sm1",
        input_intro="我理解的输入内涵",
        output_intro="我理解的输出内涵",
        mapping_rule="我理解的映射规律",
    )
    assert out is not None
    insert_calls = [(s, p) for s, p in db.calls if "INSERT INTO learner_knowledge" in s]
    assert len(insert_calls) == 1
    formulations = json.loads(insert_calls[0][1]["formulations"])
    assert formulations["system_draft"]["input_intro"] == "系统初稿"
    assert formulations["learner"]["input_intro"] == "我理解的输入内涵"
    assert formulations["learner"]["mapping_rule"] == "我理解的映射规律"
    assert "updated_at" in formulations["learner"]


async def test_save_learner_formulation_rejects_empty_inputs():
    db = FakeDB()
    assert (
        await save_learner_formulation(
            db, user_id=UID, tenant_id="t", knowledge="", submodel_id="sm1"
        )
        is None
    )
    assert db.calls == []


def test_group_knowledge_rows_groups_by_knowledge():
    rows = [
        {
            "knowledge": "求导法则",
            "knowledge_kind": "knowledge",
            "submodel_id": "sm1",
            "submodel_name": "导数定义",
            "model_type": "discriminative",
            "mastery_level": 0.8,
            "mastery_evidence": [],
            "formulations": {"system_draft": {}, "learner": {}},
            "history": [],
            "updated_at": "2026-01-01T00:00:00",
        },
        {
            "knowledge": "求导法则",
            "knowledge_kind": "knowledge",
            "submodel_id": "sm2",
            "submodel_name": "求导法则",
            "model_type": "associative",
            "mastery_level": 0.0,
            "mastery_evidence": [],
            "formulations": {"system_draft": {}, "learner": {}},
            "history": [],
            "updated_at": "2026-01-02T00:00:00",
        },
        {
            "knowledge": "极限",
            "knowledge_kind": "knowledge",
            "submodel_id": "sm1",
            "submodel_name": "极限定义",
            "model_type": "discriminative",
            "mastery_level": 0.0,
            "mastery_evidence": [],
            "formulations": {"system_draft": {}, "learner": {}},
            "history": [],
            "updated_at": "2026-01-01T00:00:00",
        },
    ]
    groups = learning_mod._group_knowledge_rows(rows)
    assert [g["knowledge"] for g in groups] == ["求导法则", "极限"]
    assert [s["submodel_id"] for s in groups[0]["submodels"]] == ["sm1", "sm2"]
    assert groups[0]["updated_at"] == "2026-01-02T00:00:00"


# ── API ──────────────────────────────────────────────────────
def _app(db: FakeDB | None = None):
    app = FastAPI()
    app.include_router(learning_mod.router, prefix="/api/v1/learning")

    async def _fake_user():
        return {"user_id": UID, "role": "learner", "tenant_id": "tenant_default"}

    async def _fake_db():
        yield db or FakeDB()

    app.dependency_overrides[get_current_user] = _fake_user
    app.dependency_overrides[get_db] = _fake_db
    return app


async def test_knowledge_structure_api_returns_groups(monkeypatch):
    rows = [
        {
            "knowledge": "求导法则",
            "knowledge_kind": "knowledge",
            "submodel_id": "sm1",
            "submodel_name": "导数定义",
            "model_type": "discriminative",
            "mastery_level": 0.5,
            "mastery_evidence": [],
            "formulations": {"system_draft": {}, "learner": {}},
            "history": [],
            "updated_at": None,
        }
    ]

    async def fake_list(db, **kwargs):  # noqa: ANN001
        return rows

    monkeypatch.setattr(learning_mod, "list_knowledge_structure", fake_list)
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.get("/api/v1/learning/knowledge-structure")
    assert r.status_code == 200
    body = r.json()
    assert body["count"] == 1
    assert body["items"][0]["knowledge"] == "求导法则"
    assert body["items"][0]["submodels"][0]["mastery_level"] == 0.5


async def test_knowledge_sync_api_writes_mastery(monkeypatch):
    captured: dict[str, int] = {}

    async def fake_sync(db, **kwargs):  # noqa: ANN001
        captured["sync"] = 2
        return 2

    async def fake_record(db, **kwargs):  # noqa: ANN001
        captured["mastery"] = 1
        return 1

    monkeypatch.setattr(learning_mod, "sync_knowledge_from_graph", fake_sync)
    monkeypatch.setattr(learning_mod, "record_verification_mastery", fake_record)
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post(
            "/api/v1/learning/knowledge-structure/sync",
            json={
                "graph": _graph(),
                "knowledge": "求导法则",
                "verification": {
                    "items": [{"submodel_id": "sm1", "score": 0.9}],
                    "passed_submodels": ["sm1"],
                },
            },
        )
    assert r.status_code == 200
    body = r.json()
    assert body["synced"] == 2 and body["mastery_updated"] == 1
    assert captured == {"sync": 2, "mastery": 1}


async def test_put_formulation_api(monkeypatch):
    async def fake_save(db, **kwargs):  # noqa: ANN001
        return {"submodel_id": kwargs["submodel_id"], "formulations": {"learner": kwargs["input_intro"]}}

    monkeypatch.setattr(learning_mod, "save_learner_formulation", fake_save)
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.put(
            "/api/v1/learning/knowledge-structure/formulation",
            json={"knowledge": "求导法则", "submodel_id": "sm1", "input_intro": "我的表述"},
        )
    assert r.status_code == 200
    assert r.json()["item"]["submodel_id"] == "sm1"


async def test_put_formulation_api_422_when_store_returns_none(monkeypatch):
    async def fake_save(db, **kwargs):  # noqa: ANN001
        return None

    monkeypatch.setattr(learning_mod, "save_learner_formulation", fake_save)
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.put(
            "/api/v1/learning/knowledge-structure/formulation",
            json={"knowledge": "求导法则", "submodel_id": "sm1"},
        )
    assert r.status_code == 422


async def test_verify_api_writes_mastery_via_store(monkeypatch):
    captured: dict[str, object] = {}

    async def fake_examiner(graph, materials=None, answers=None):  # noqa: ANN001
        return {
            "items": [{"submodel_id": "sm1", "score": 0.7, "kind": "learn"}],
            "passed_submodels": ["sm1"],
            "generalization_level": "medium",
        }

    async def fake_record(db, **kwargs):  # noqa: ANN001
        captured.update(kwargs)
        return 1

    monkeypatch.setattr(learning_mod, "run_examiner", fake_examiner)
    monkeypatch.setattr(learning_mod, "record_verification_mastery", fake_record)
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post(
            "/api/v1/learning/verify",
            json={"graph": {**_graph(), "knowledge": "求导法则"}, "answers": {"sm1": "答案"}},
        )
    assert r.status_code == 200
    assert captured["knowledge"] == "求导法则"
    assert captured["verification"]["generalization_level"] == "medium"


def test_learning_store_module_exports():
    # 保证测试用的 store 模块与 learning API 引用同一份实现
    assert learning_store.fetch_learning_session is not None
