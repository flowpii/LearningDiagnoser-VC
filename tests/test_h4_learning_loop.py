# tests/test_h4_learning_loop.py
# H4 学习五步循环状态机（以子模型为单位、复诊回到评估学况）与学习会话接口（断点续学）。
import httpx
import pytest
from fastapi import FastAPI

import backend.api.v1.learning as learning_mod
from backend.core.learning_loop import (
    STAGES,
    current_coach_stage,
    execute_step,
    new_session_state,
    normalize_state,
)
from backend.dependencies import get_current_user, get_db

UID = "59f80507-4782-4d94-8e55-1ba11c53a334"


def _graph() -> dict:
    return {
        "knowledge_class": "relation_with_context",
        "submodels": [
            {"id": "sm1", "role": "input_concept", "name": "导数定义", "model_type": "discriminative"},
            {"id": "sm2", "role": "relation", "name": "求导法则", "model_type": "associative"},
        ],
        "deps": [{"from": "sm1", "to": "sm2", "kind": "required"}],
        "entry": ["sm1"],
        "exit": ["sm2"],
    }


class Fakes:
    """记录调用参数的一套假 Agent 函数。"""

    def __init__(self, *, stages: int = 2, coach_empty: bool = False):
        self.calls: list[tuple[str, dict]] = []
        self.stages = stages
        self.coach_empty = coach_empty

    async def architect(self, knowledge):
        self.calls.append(("architect", {"knowledge": knowledge}))
        return {"status": "ok", "graph": _graph(), "issues": []}

    async def diagnose(self, graph, profile=None, verification=None):
        self.calls.append(
            ("diagnostician", {"profile": profile, "verification": verification})
        )
        return {
            "status": "ok",
            "recommended_direction": "bottom_up",
            "summary": "零基础",
            "items": [],
        }

    async def smith(self, graph):
        self.calls.append(("material_smith", {}))
        return {"materials": [{"material_id": "m1", "submodel_id": "sm1", "type": "upper"}], "degraded_count": 0}

    async def critic(self, graph, materials):
        self.calls.append(("critic", {"materials_count": len(materials)}))
        return {"scores": {"C1": 5}, "issues": [], "passed": True}

    async def coach(self, graph, materials, direction=None, diagnosis=None):
        self.calls.append(("coach", {"direction": direction, "has_diagnosis": diagnosis is not None}))
        if self.coach_empty:
            return {"direction": direction or "bottom_up", "stages": [], "total_steps": 0}
        stages = [
            {
                "phase": "orient" if i == 0 else "demo",
                "phase_label": "定向" if i == 0 else "示范",
                "submodel_id": "sm1",
                "submodel_name": "导数定义",
                "title": f"阶段 {i}",
            }
            for i in range(self.stages)
        ]
        return {"direction": direction or "bottom_up", "stages": stages, "total_steps": len(stages)}

    async def examiner(self, graph, materials=None, answers=None):
        self.calls.append(("examiner", {"answers": answers}))
        if not answers:
            return {
                "items": [
                    {"submodel_id": "sm1", "score": None, "kind": "learn", "question": "未见题"},
                    {"submodel_id": "sm2", "score": None, "kind": "learn", "question": "未见题2"},
                ],
                "generalization_level": "pending",
            }
        return {
            "items": [
                {"submodel_id": "sm1", "score": 0.9, "kind": "learn"},
                {"submodel_id": "sm2", "score": 0.4, "kind": "learn"},
            ],
            "passed_submodels": ["sm1"],
            "failed_submodels": ["sm2"],
            "average_score": 0.65,
            "generalization_level": "low",
        }

    async def replanner(self, report, diagnosis=None, failure_history=None):
        self.calls.append(("replanner", {"failure_history": list(failure_history or [])}))
        if report.get("generalization_level") == "high":
            return {"action": "continue", "next_step": "done", "dominant_failure": "", "reason": "达标"}
        return {
            "action": "rematerialize",
            "next_step": "evaluate",
            "dominant_failure": "下层丢失",
            "reason": "缺少下层例述",
        }


def _kwargs(fakes: Fakes) -> dict:
    return {
        "architect_fn": fakes.architect,
        "diagnostician_fn": fakes.diagnose,
        "material_smith_fn": fakes.smith,
        "critic_fn": fakes.critic,
        "coach_fn": fakes.coach,
        "examiner_fn": fakes.examiner,
        "replanner_fn": fakes.replanner,
    }


# ── 状态构造 ────────────────────────────────────────────────
def test_new_session_state_cleans_knowledge_and_defaults():
    st = new_session_state("我想学求导法则")
    assert st["knowledge"] == "求导法则"
    assert st["stage"] == "describe"
    assert st["round"] == 1 and st["timeline"] == [] and st["materials"] == []


def test_new_session_state_starts_from_evaluate_when_graph_given():
    st = new_session_state("求导法则", graph=_graph())
    assert st["stage"] == "evaluate"
    assert st["graph"]["submodels"][0]["id"] == "sm1"


def test_new_session_state_rejects_empty_and_bad_stage():
    with pytest.raises(ValueError):
        new_session_state("   ")
    assert new_session_state("求导法则", stage="bogus")["stage"] == "describe"
    assert set(STAGES) >= {"describe", "evaluate", "materials", "inherit", "verify", "replan", "done"}


def test_normalize_state_fills_missing_fields():
    st = normalize_state({"knowledge": "求导法则", "stage": "evaluate"})
    assert st["materials"] == [] and st["round"] == 1
    assert st["current_submodel_id"] is None and st["failure_history"] == []


# ── 五步循环单步推进 ────────────────────────────────────────
async def test_describe_step_calls_architect_and_moves_to_evaluate():
    fakes = Fakes()
    st = new_session_state("我想学求导法则")
    out = await execute_step(st, **_kwargs(fakes))
    s, ev = out["session"], out["event"]
    assert fakes.calls[0] == ("architect", {"knowledge": "求导法则"})
    assert ev["type"] == "describe" and ev["submodel_count"] == 2
    assert s["stage"] == "evaluate"
    assert s["graph"]["knowledge"] == "求导法则"


async def test_describe_failure_stays_on_describe():
    fakes = Fakes()

    async def failing_arch(knowledge):
        return {"status": "failed", "graph": None, "issues": [{"rule": "R1"}], "error": "拆解失败"}

    st = new_session_state("求导法则")
    out = await execute_step(st, **{**_kwargs(fakes), "architect_fn": failing_arch})
    s, ev = out["session"], out["event"]
    assert ev["type"] == "describe" and ev["status"] == "failed"
    assert s["stage"] == "describe" and s["last_error"] == "拆解失败"
    assert s["graph"] is None


async def test_evaluate_step_passes_profile_and_verification_feedback():
    fakes = Fakes()
    st = new_session_state(
        "求导法则", graph=_graph(), profile={"goal": "求导"}, verification={"generalization_level": "low"}
    )
    out = await execute_step(st, **_kwargs(fakes))
    s, ev = out["session"], out["event"]
    assert fakes.calls[0][0] == "diagnostician"
    assert fakes.calls[0][1]["profile"] == {"goal": "求导"}
    assert fakes.calls[0][1]["verification"] == {"generalization_level": "low"}
    assert ev["type"] == "evaluate" and ev["recommended_direction"] == "bottom_up"
    assert s["stage"] == "materials" and s["diagnosis"]["summary"] == "零基础"


async def test_materials_step_runs_smith_and_critic():
    fakes = Fakes()
    st = new_session_state("求导法则", graph=_graph())
    st["stage"] = "materials"
    out = await execute_step(st, **_kwargs(fakes))
    s, ev = out["session"], out["event"]
    assert [c[0] for c in fakes.calls] == ["material_smith", "critic"]
    assert s["materials"] == [{"material_id": "m1", "submodel_id": "sm1", "type": "upper"}]
    assert s["critic"]["passed"] is True
    assert ev["type"] == "materials" and ev["materials_count"] == 1
    assert s["stage"] == "inherit"


async def test_inherit_step_advances_by_submodel_and_finishes_into_verify():
    fakes = Fakes(stages=2)
    st = new_session_state("求导法则", graph=_graph())
    st["stage"] = "inherit"

    first = await execute_step(st, **_kwargs(fakes))
    s, ev = first["session"], first["event"]
    assert fakes.calls[0][0] == "coach"
    assert fakes.calls[0][1]["direction"] is None
    assert ev["type"] == "inherit_start"
    assert s["stage"] == "inherit" and s["cursor"] == 0
    assert s["phase"] == "orient" and s["current_submodel_id"] == "sm1"
    assert current_coach_stage(s)["phase"] == "orient"

    second = await execute_step(s, advance=True, **_kwargs(fakes))
    s2, ev2 = second["session"], second["event"]
    assert ev2["type"] == "inherit_advance" and ev2["cursor"] == 1
    assert s2["phase"] == "demo" and s2["stage"] == "inherit"

    third = await execute_step(s2, advance=True, **_kwargs(fakes))
    s3, ev3 = third["session"], third["event"]
    assert ev3["type"] == "inherit_done" and ev3["stage"] == "verify"
    assert s3["stage"] == "verify" and s3["cursor"] == 0 and s3["phase"] is None


async def test_inherit_without_stages_goes_to_verify():
    fakes = Fakes(coach_empty=True)
    st = new_session_state("求导法则", graph=_graph())
    st["stage"] = "inherit"
    out = await execute_step(st, **_kwargs(fakes))
    assert out["session"]["stage"] == "verify"
    assert out["event"]["type"] == "inherit_done"


async def test_verify_step_questions_then_grade_then_replan():
    fakes = Fakes()
    st = new_session_state("求导法则", graph=_graph())
    st["stage"] = "verify"
    out = await execute_step(st, **_kwargs(fakes))
    s, ev = out["session"], out["event"]
    assert ev["type"] == "verify_questions" and len(ev["items"]) == 2
    assert s["stage"] == "verify" and s["verification"]["generalization_level"] == "pending"

    # 待验证（pending）期间重复进入不重复调用 LLM 出题
    again = await execute_step(s, **_kwargs(fakes))
    assert again["event"]["type"] == "verify_questions"
    assert [c[0] for c in fakes.calls].count("examiner") == 1

    graded = await execute_step(s, answers={"sm1": "答案1", "sm2": "答案2"}, **_kwargs(fakes))
    s2, ev2 = graded["session"], graded["event"]
    assert ev2["type"] == "verify_graded" and ev2["stage"] == "replan"
    assert ev2["passed_submodels"] == ["sm1"] and ev2["failed_submodels"] == ["sm2"]
    assert s2["stage"] == "replan" and s2["verification"]["generalization_level"] == "low"


async def test_replan_rematerialize_returns_to_evaluate_not_first_screen():
    fakes = Fakes()
    st = new_session_state("求导法则", graph=_graph())
    st["stage"] = "verify"
    graded = await execute_step(st, answers={"sm1": "a", "sm2": "b"}, **_kwargs(fakes))
    s = graded["session"]

    out = await execute_step(s, **_kwargs(fakes))
    s2, ev = out["session"], out["event"]
    assert ev["type"] == "replan" and ev["stage"] == "evaluate"
    assert s2["stage"] == "evaluate"  # 复诊后回到诊断步，而非描述知识第一屏
    assert s2["round"] == 2
    assert s2["failure_history"] == ["下层丢失"]
    assert s2["timeline"][0]["round"] == 1
    assert s2["timeline"][0]["dominant_failure"] == "下层丢失"
    assert s2["timeline"][0]["action"] == "rematerialize"
    assert s2["coach_plan"] is None and s2["cursor"] == 0
    assert fakes.calls[-1] == ("replanner", {"failure_history": []})


async def test_replan_rebuild_graph_returns_to_describe():
    fakes = Fakes()

    async def rebuild(report, diagnosis=None, failure_history=None):
        return {"action": "rebuild_graph", "next_step": "describe", "dominant_failure": "下上错配", "reason": "需重拆"}

    st = new_session_state("求导法则", graph=_graph())
    st["stage"] = "replan"
    st["verification"] = {"generalization_level": "none", "failed_submodels": ["sm1"]}
    out = await execute_step(st, **{**_kwargs(fakes), "replanner_fn": rebuild})
    s, ev = out["session"], out["event"]
    assert ev["stage"] == "describe"
    assert s["stage"] == "describe" and s["round"] == 2
    assert s["failure_history"] == ["下上错配"]


async def test_replan_continue_done_and_pending():
    fakes = Fakes()

    async def done_replan(report, diagnosis=None, failure_history=None):
        return {"action": "continue", "next_step": "done", "dominant_failure": "", "reason": "泛化达标"}

    st = new_session_state("求导法则", graph=_graph())
    st["stage"] = "replan"
    st["verification"] = {"generalization_level": "high"}
    out = await execute_step(st, **{**_kwargs(fakes), "replanner_fn": done_replan})
    assert out["session"]["stage"] == "done" and out["event"]["stage"] == "done"

    async def pending_replan(report, diagnosis=None, failure_history=None):
        return {"action": "continue", "next_step": "verify", "dominant_failure": "", "reason": "仍待验证"}

    st2 = new_session_state("求导法则", graph=_graph())
    st2["stage"] = "replan"
    st2["verification"] = {"generalization_level": "pending"}
    out2 = await execute_step(st2, **{**_kwargs(fakes), "replanner_fn": pending_replan})
    assert out2["session"]["stage"] == "verify" and out2["event"]["stage"] == "verify"


@pytest.mark.parametrize("stage", ["evaluate", "materials", "inherit", "verify"])
async def test_missing_graph_redirects_back_to_describe(stage):
    fakes = Fakes()
    st = new_session_state("求导法则")
    st["stage"] = stage
    out = await execute_step(st, **_kwargs(fakes))
    assert out["session"]["stage"] == "describe"
    assert out["event"]["stage"] == "describe" and out["event"]["error"]


async def test_done_stage_is_noop():
    fakes = Fakes()
    st = new_session_state("求导法则", graph=_graph(), stage="done")
    out = await execute_step(st, **_kwargs(fakes))
    assert out["event"] == {"type": "done", "stage": "done"} and fakes.calls == []


# ── 学习会话 API（断点续学 / 五步编排落库）──────────────────
def _app(db=None):
    app = FastAPI()
    app.include_router(learning_mod.router, prefix="/api/v1/learning")

    async def _fake_user():
        return {"user_id": UID, "role": "learner", "tenant_id": "tenant_default"}

    class _FakeDB:
        pass

    async def _fake_db():
        yield db or _FakeDB()

    app.dependency_overrides[get_current_user] = _fake_user
    app.dependency_overrides[get_db] = _fake_db
    return app


async def test_start_session_cleans_knowledge_and_skips_sync_without_graph(monkeypatch):
    captured: dict = {}

    async def fake_fetch(db, **kwargs):  # noqa: ANN001
        return None

    async def fake_upsert(db, **kwargs):  # noqa: ANN001
        captured["state"] = kwargs["state"]
        return {**kwargs["state"], "session_id": kwargs["session_id"]}

    async def fake_sync(db, **kwargs):  # noqa: ANN001
        captured["synced"] = True
        return 1

    monkeypatch.setattr(learning_mod, "fetch_learning_session", fake_fetch)
    monkeypatch.setattr(learning_mod, "upsert_learning_session", fake_upsert)
    monkeypatch.setattr(learning_mod, "sync_knowledge_from_graph", fake_sync)
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post(
            "/api/v1/learning/sessions/start",
            json={"session_id": "s-h4-1", "knowledge": "我想学求导法则"},
        )
    assert r.status_code == 200
    body = r.json()
    assert body["resumed"] is False
    assert body["session"]["knowledge"] == "求导法则"
    assert body["stage"] == "describe" and body["current_stage"] is None
    assert captured["state"]["stage"] == "describe"
    assert "synced" not in captured  # 无 graph 不写知识结构


async def test_start_session_with_graph_starts_at_evaluate_and_syncs(monkeypatch):
    captured: dict = {}

    async def fake_fetch(db, **kwargs):  # noqa: ANN001
        return None

    async def fake_upsert(db, **kwargs):  # noqa: ANN001
        return {**kwargs["state"], "session_id": kwargs["session_id"]}

    async def fake_sync(db, **kwargs):  # noqa: ANN001
        captured["sync_kwargs"] = kwargs
        return 2

    monkeypatch.setattr(learning_mod, "fetch_learning_session", fake_fetch)
    monkeypatch.setattr(learning_mod, "upsert_learning_session", fake_upsert)
    monkeypatch.setattr(learning_mod, "sync_knowledge_from_graph", fake_sync)
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post(
            "/api/v1/learning/sessions/start",
            json={"session_id": "s-h4-2", "knowledge": "求导法则", "graph": _graph()},
        )
    assert r.status_code == 200
    assert r.json()["stage"] == "evaluate"
    assert captured["sync_kwargs"]["knowledge"] == "求导法则"


async def test_start_session_from_target_graph_artifact(monkeypatch):
    captured: dict = {}

    async def fake_fetch(db, **kwargs):  # noqa: ANN001
        return None

    async def fake_artifact(db, **kwargs):  # noqa: ANN001
        captured["artifact_kwargs"] = kwargs
        return {
            "target_graph_id": "00000000-0000-0000-0000-000000000001",
            "knowledge": "求导法则",
            "graph": _graph(),
            "materials": [{"material_id": "m1", "submodel_id": "sm1", "type": "upper"}],
            "critic": {"passed": True, "scores": {}, "issues": []},
        }

    async def fake_upsert(db, **kwargs):  # noqa: ANN001
        captured["state"] = kwargs["state"]
        return {**kwargs["state"], "session_id": kwargs["session_id"]}

    async def fake_sync(db, **kwargs):  # noqa: ANN001
        captured["synced"] = True
        return 1

    monkeypatch.setattr(learning_mod, "fetch_learning_session", fake_fetch)
    monkeypatch.setattr(learning_mod, "fetch_pipeline_artifact", fake_artifact)
    monkeypatch.setattr(learning_mod, "upsert_learning_session", fake_upsert)
    monkeypatch.setattr(learning_mod, "sync_knowledge_from_graph", fake_sync)
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post(
            "/api/v1/learning/sessions/start",
            json={
                "session_id": "s-from-chat",
                "knowledge": "求导法则",
                "target_graph_id": "00000000-0000-0000-0000-000000000001",
            },
        )
    assert r.status_code == 200
    body = r.json()
    assert body["stage"] == "evaluate"
    assert body["session"]["graph"] is not None
    assert len(body["session"]["materials"]) == 1
    assert body["session"]["critic"]["passed"] is True
    assert captured["artifact_kwargs"]["target_graph_id"] == "00000000-0000-0000-0000-000000000001"
    assert captured["synced"] is True


async def test_start_session_target_graph_not_found(monkeypatch):
    async def fake_fetch(db, **kwargs):  # noqa: ANN001
        return None

    async def fake_artifact(db, **kwargs):  # noqa: ANN001
        return None

    async def forbidden_upsert(db, **kwargs):  # noqa: ANN001
        raise AssertionError("产物不存在时不应创建会话")

    monkeypatch.setattr(learning_mod, "fetch_learning_session", fake_fetch)
    monkeypatch.setattr(learning_mod, "fetch_pipeline_artifact", fake_artifact)
    monkeypatch.setattr(learning_mod, "upsert_learning_session", forbidden_upsert)
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post(
            "/api/v1/learning/sessions/start",
            json={"session_id": "s-missing-artifact", "knowledge": "求导法则", "target_graph_id": "missing"},
        )
    assert r.status_code == 404


async def test_start_session_resumes_existing(monkeypatch):
    existing = new_session_state("求导法则", graph=_graph(), session_id="s-old")
    existing["stage"] = "verify"
    existing["cursor"] = 2

    async def fake_fetch(db, **kwargs):  # noqa: ANN001
        return existing

    async def forbidden_upsert(db, **kwargs):  # noqa: ANN001
        raise AssertionError("恢复已有会话不应重新 upsert")

    monkeypatch.setattr(learning_mod, "fetch_learning_session", fake_fetch)
    monkeypatch.setattr(learning_mod, "upsert_learning_session", forbidden_upsert)
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post(
            "/api/v1/learning/sessions/start",
            json={"session_id": "s-old", "knowledge": "求导法则"},
        )
    assert r.status_code == 200
    body = r.json()
    assert body["resumed"] is True
    assert body["stage"] == "verify" and body["session"]["cursor"] == 2


async def test_get_session_404_and_restore(monkeypatch):
    state = new_session_state("求导法则", graph=_graph(), session_id="s-h4")
    state["stage"] = "inherit"
    state["coach_plan"] = {"stages": [{"phase": "orient", "submodel_id": "sm1", "title": "定向"}]}
    state["cursor"] = 0

    async def none_fetch(db, **kwargs):  # noqa: ANN001
        return None

    monkeypatch.setattr(learning_mod, "fetch_learning_session", none_fetch)
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.get("/api/v1/learning/sessions/missing")
    assert r.status_code == 404

    async def some_fetch(db, **kwargs):  # noqa: ANN001
        return state

    monkeypatch.setattr(learning_mod, "fetch_learning_session", some_fetch)
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.get("/api/v1/learning/sessions/s-h4")
    assert r.status_code == 200
    body = r.json()
    assert body["stage"] == "inherit"
    assert body["current_stage"]["phase"] == "orient"
    assert body["current_submodel_id"] == "sm1"


async def test_step_endpoint_persists_and_hooks_sync_and_mastery(monkeypatch):
    captured: dict = {"sync": 0, "mastery": 0}
    state = new_session_state("求导法则", graph=_graph(), session_id="s-step")
    state["stage"] = "verify"

    async def fake_fetch(db, **kwargs):  # noqa: ANN001
        return state

    async def fake_upsert(db, **kwargs):  # noqa: ANN001
        captured["saved"] = kwargs["state"]
        return {**kwargs["state"], "session_id": kwargs["session_id"]}

    async def fake_sync(db, **kwargs):  # noqa: ANN001
        captured["sync"] += 1
        return 1

    async def fake_record(db, **kwargs):  # noqa: ANN001
        captured["mastery"] += 1
        captured["round"] = kwargs.get("round_no")
        return 1

    async def fake_execute(raw, *, answers=None, advance=False):  # noqa: ANN001
        s = dict(raw)
        if answers:
            s["stage"] = "replan"
            s["verification"] = {"items": [{"submodel_id": "sm1", "score": 0.8}], "passed_submodels": ["sm1"]}
            return {"session": s, "event": {"type": "verify_graded", "stage": "replan"}}
        s["stage"] = "describe"
        s["graph"] = {**_graph(), "knowledge": "求导法则"}
        return {"session": s, "event": {"type": "describe", "status": "ok", "stage": "evaluate"}}

    monkeypatch.setattr(learning_mod, "fetch_learning_session", fake_fetch)
    monkeypatch.setattr(learning_mod, "upsert_learning_session", fake_upsert)
    monkeypatch.setattr(learning_mod, "sync_knowledge_from_graph", fake_sync)
    monkeypatch.setattr(learning_mod, "record_verification_mastery", fake_record)
    monkeypatch.setattr(learning_mod, "execute_step", fake_execute)

    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r1 = await client.post("/api/v1/learning/sessions/s-step/step", json={})
        r2 = await client.post(
            "/api/v1/learning/sessions/s-step/step", json={"answers": {"sm1": "答案"}}
        )
    assert r1.status_code == 200
    b1 = r1.json()
    assert b1["event"]["type"] == "describe" and b1["next_stage"] == "describe"
    assert captured["sync"] == 1
    assert r2.status_code == 200
    b2 = r2.json()
    assert b2["event"]["type"] == "verify_graded" and b2["next_stage"] == "replan"
    assert captured["mastery"] == 1 and captured["round"] == 1


async def test_step_endpoint_404_for_missing_session(monkeypatch):
    async def fake_fetch(db, **kwargs):  # noqa: ANN001
        return None

    monkeypatch.setattr(learning_mod, "fetch_learning_session", fake_fetch)
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post("/api/v1/learning/sessions/nope/step", json={})
    assert r.status_code == 404


async def test_list_sessions_endpoint(monkeypatch):
    async def fake_list(db, **kwargs):  # noqa: ANN001
        return [
            {"session_id": "s-1", "knowledge": "求导法则", "stage": "verify", "round": 2, "updated_at": None}
        ]

    monkeypatch.setattr(learning_mod, "list_learning_sessions", fake_list)
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.get("/api/v1/learning/sessions")
    assert r.status_code == 200
    body = r.json()
    assert body["count"] == 1 and body["items"][0]["session_id"] == "s-1"


async def test_start_session_rejects_blank_knowledge(monkeypatch):
    async def fake_fetch(db, **kwargs):  # noqa: ANN001
        return None

    monkeypatch.setattr(learning_mod, "fetch_learning_session", fake_fetch)
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post(
            "/api/v1/learning/sessions/start",
            json={"session_id": "s-blank", "knowledge": "   "},
        )
    assert r.status_code == 422
