# tests/test_chat_flow.py
# 对话式学习链路：材料 → 待学知识候选 → 对话确认 → 五步循环推进（离线 Fake Agent）。
from backend.api.v1 import chat_flow_api
from backend.core.chat_flow import (
    apply_candidates,
    apply_material,
    flow_snapshot,
    interpret_selection_reply,
    iter_flow,
    new_flow_state,
    next_in_queue,
    normalize_flow,
    reset_flow_for_new_material,
    resolve_selection,
    start_learning_queue,
)
from backend.core.learning_loop import new_session_state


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


class FakeAgents:
    def __init__(self):
        self.calls: list[str] = []

    async def architect(self, knowledge):
        self.calls.append("architect")
        return {"status": "ok", "graph": _graph(), "issues": []}

    async def diagnose(self, graph, profile=None, verification=None):
        self.calls.append("diagnostician")
        return {
            "status": "ok",
            "recommended_direction": "bottom_up",
            "summary": "首次接触，按一般新手先验",
            "items": [{"dimension": "learning_misconception", "summary": "未见记言待学"}],
            "material_hints": ["补下层例子"],
        }

    async def smith(self, graph):
        self.calls.append("material_smith")
        return {
            "materials": [
                {"material_id": "m1", "submodel_id": "sm1", "type": "upper", "title": "导数定义", "content": "导数是瞬时变化率"},
                {"material_id": "m2", "submodel_id": "sm1", "type": "verify", "title": "未见情境", "content": "求 x^2 在 x=1 处的变化率"},
            ],
            "degraded_count": 0,
            "slot_count": 2,
            "issues": [],
        }

    async def critic(self, graph, materials):
        self.calls.append("critic")
        return {"scores": {"alignment": 4, "causal": 4, "contrast": 4, "abstraction": 4, "anti_rote": 4, "verify_unseen": 4}, "issues": [], "passed": True}

    async def coach(self, graph, materials, direction=None, diagnosis=None):
        self.calls.append("coach")
        stages = [
            {
                "phase": "orient",
                "phase_label": "定向",
                "submodel_id": "sm1",
                "submodel_name": "导数定义",
                "title": "定向：导数定义",
                "instruction": "先明确要学什么",
                "materials": [],
            },
            {
                "phase": "demonstrate",
                "phase_label": "示范",
                "submodel_id": "sm1",
                "submodel_name": "导数定义",
                "title": "示范：导数定义",
                "instruction": "看例子从上料归纳",
                "materials": [],
            },
        ]
        return {"direction": direction or "bottom_up", "stages": stages, "total_steps": len(stages)}

    async def examiner(self, graph, materials=None, answers=None):
        self.calls.append("examiner")
        if not answers:
            return {
                "items": [
                    {"submodel_id": "sm1", "submodel_name": "导数定义", "score": None, "kind": "learn", "question": "未见题"},
                    {"submodel_id": "sm2", "submodel_name": "求导法则", "score": None, "kind": "learn", "question": "未见题2"},
                ],
                "generalization_level": "pending",
            }
        good = str((answers or {}).get("sm1", "")).strip().lower() == "good"
        if good:
            return {
                "items": [
                    {"submodel_id": "sm1", "score": 0.95, "kind": "learn", "feedback": "能泛化到未见情况"},
                    {"submodel_id": "sm2", "score": 0.95, "kind": "learn", "feedback": "能泛化到未见情况"},
                ],
                "passed_submodels": ["sm1", "sm2"],
                "failed_submodels": [],
                "average_score": 0.95,
                "generalization_level": "high",
                "failure_tags": [],
            }
        return {
            "items": [
                {"submodel_id": "sm1", "score": 0.2, "kind": "learn", "feedback": "只会复述"},
                {"submodel_id": "sm2", "score": 0.2, "kind": "learn", "feedback": "只会复述"},
            ],
            "passed_submodels": [],
            "failed_submodels": ["sm1", "sm2"],
            "average_score": 0.2,
            "generalization_level": "low",
            "failure_tags": ["sm1:failed", "sm2:failed"],
        }

    async def replanner(self, report, diagnosis=None, failure_history=None):
        self.calls.append("replanner")
        if (report or {}).get("generalization_level") == "high":
            return {"action": "continue", "next_step": "done", "dominant_failure": "", "reason": "泛化能力达标"}
        return {
            "action": "rematerialize",
            "next_step": "evaluate",
            "dominant_failure": "下层丢失",
            "reason": "缺具体例子，改材料后回到评估学况",
            "material_hints": ["补充下层例说"],
        }

    def fns(self) -> dict:
        return {
            "architect_fn": self.architect,
            "diagnostician_fn": self.diagnose,
            "material_smith_fn": self.smith,
            "critic_fn": self.critic,
            "coach_fn": self.coach,
            "examiner_fn": self.examiner,
            "replanner_fn": self.replanner,
        }


def _material() -> dict:
    return {
        "title": "导数讲义.md",
        "filename": "导数讲义.md",
        "kind": "markdown",
        "chars": 120,
        "stored_chars": 120,
        "truncated": False,
        "sections": [{"title": "导数", "chars": 60}],
        "text": "# 导数\n导数描述瞬时变化率。\n# 求导法则\n和差积商运算法则。",
        "preview": "# 导数\n导数描述瞬时变化率。",
        "warnings": [],
    }


def _candidates() -> list[dict]:
    return [
        {"knowledge": "导数", "kind": "knowledge", "model_hint": "concept_only", "reason": "概念", "evidence": "导数描述瞬时变化率"},
        {"knowledge": "求导法则", "kind": "knowledge", "model_hint": "relation_with_context", "reason": "映射规律", "evidence": "和差积商运算法则"},
        {"knowledge": "第 3 页数据", "kind": "information", "model_hint": "concept_only", "reason": "需原样记住的数据", "evidence": "数据"},
    ]


# ── flow_state 纯逻辑 ───────────────────────────────────────
def test_apply_material_and_candidates_default_selection():
    flow = new_flow_state()
    flow = apply_material(flow, _material())
    assert flow["phase"] == "material_ready"
    assert flow["material"]["title"] == "导数讲义.md"

    flow = apply_candidates(flow, _candidates())
    assert flow["phase"] == "selecting"
    assert [c["id"] for c in flow["candidates"]] == ["c1", "c2", "c3"]
    # 只默认勾选知识，信息不勾选
    assert flow["selected"] == ["c1", "c2"]
    assert flow["candidates"][2]["selected"] is False


def test_resolve_selection_skips_information_and_dedupes_custom():
    flow = normalize_flow(
        start_learning_queue(apply_candidates(apply_material(new_flow_state(), _material()), _candidates()), [])
    )
    out = resolve_selection(flow, ["c1", "c3", "c1"], ["求导法则", "极限"])
    names = [q["knowledge"] for q in out["queue"]]
    assert names == ["导数", "求导法则", "极限"]
    assert out["queue"][0]["model_hint"] == "concept_only"
    assert out["queue"][2]["origin"] == "custom"
    # 信息类被跳过并给出学习观原词说明
    assert out["skipped"][0]["knowledge"] == "第 3 页数据"
    assert "记忆" in out["reply"]


def test_next_in_queue_and_reset():
    flow = start_learning_queue(new_flow_state(), [{"knowledge": "导数"}, {"knowledge": "极限"}])
    flow["current"] = "导数"
    flow = next_in_queue(flow, {"knowledge": "导数", "generalization_level": "high"})
    assert flow["current"] == "极限"
    assert flow["phase"] == "learning"
    assert flow["completed"][0]["knowledge"] == "导数"
    flow = next_in_queue(flow, {"knowledge": "极限", "generalization_level": "high"})
    assert flow["phase"] == "done" and flow["current"] is None and flow["queue"] == []

    reset = reset_flow_for_new_material(flow)
    assert reset["phase"] == "idle" and reset["material"] is None and reset["candidates"] == []


def test_flow_snapshot_light_fields():
    flow = start_learning_queue(apply_candidates(apply_material(new_flow_state(), _material()), _candidates()), [{"knowledge": "导数"}])
    snap = flow_snapshot(flow, {"stage": "evaluate", "round": 2, "failure_history": ["lower_lost"]})
    assert snap["phase"] == "learning"
    assert snap["material"]["title"] == "导数讲义.md"
    assert snap["current"] == "导数"
    assert snap["stage"] == "evaluate" and snap["round"] == 2
    assert snap["failure_history"] == ["lower_lost"]


# ── 对话式选择意图 ──────────────────────────────────────────
async def test_selection_reply_rules_confirm_select_add_cancel():
    flow = apply_candidates(apply_material(new_flow_state(), _material()), _candidates())

    d = await interpret_selection_reply("确认，开始学习", flow)
    assert d["action"] == "confirm"
    assert d["selected_ids"] == ["c1", "c2"]

    d = await interpret_selection_reply("只学第2个", flow)
    assert d["action"] == "select"
    assert d["selected_ids"] == ["c2"]

    d = await interpret_selection_reply("只学第1和第2个并开始", flow)
    assert d["action"] == "confirm"
    assert d["selected_ids"] == ["c1", "c2"]

    d = await interpret_selection_reply("再加上极限", flow)
    assert d["action"] == "select"
    assert d["custom"] == ["极限"]

    d = await interpret_selection_reply("取消", flow)
    assert d["action"] == "cancel"


async def test_selection_reply_falls_back_to_llm_and_then_chat():
    class _Out:
        def model_dump(self):
            return {"action": "select", "selected_ids": ["c2"], "custom": [], "reply": "只保留第二个"}

    class FakeLLM:
        async def ainvoke(self, messages):
            return _Out()

    flow = apply_candidates(apply_material(new_flow_state(), _material()), _candidates())
    d = await interpret_selection_reply("那就先看后面那个吧", flow, llm=FakeLLM())
    assert d["action"] == "select"
    assert d["selected_ids"] == ["c2"]

    class BadLLM:
        async def ainvoke(self, messages):
            raise RuntimeError("down")

    d2 = await interpret_selection_reply("那就先看后面那个吧", flow, llm=BadLLM())
    assert d2["action"] == "chat"


# ── 五步循环对话式推进（boundary：inherit / verify / done / error）──
async def _collect(state, action, fakes, **kw):
    items = []
    async for item in iter_flow(state, action, agent_fns=fakes.fns(), **kw):
        items.append(item)
    return items


async def test_iter_flow_runs_describe_evaluate_materials_and_stops_at_inherit():
    fakes = FakeAgents()
    state = new_session_state("求导法则")
    events = await _collect(state, "continue", fakes)
    flow_events = [e["event"]["type"] for e in events if e["type"] == "flow_event"]
    assert flow_events == ["describe", "evaluate", "materials", "inherit_start"]
    boundary = events[-1]
    assert boundary["type"] == "flow_boundary" and boundary["boundary"] == "inherit"
    assert boundary["current_stage"]["phase"] == "orient"
    assert state["stage"] == "inherit"
    assert state["graph"]["knowledge"] == "求导法则"
    assert state["diagnosis"]["recommended_direction"] == "bottom_up"
    assert len(state["materials"]) == 2
    assert state["critic"]["passed"] is True
    assert state["coach_plan"]["total_steps"] == 2
    assert fakes.calls == ["architect", "diagnostician", "material_smith", "critic", "coach"]


async def test_iter_flow_advance_inherit_then_generate_verify_questions():
    fakes = FakeAgents()
    state = new_session_state("求导法则")
    await _collect(state, "continue", fakes)
    assert state["phase"] == "orient"

    events = await _collect(state, "advance_inherit", fakes)
    types = [e["event"]["type"] for e in events if e["type"] == "flow_event"]
    assert types[0] == "inherit_advance"
    assert events[-1]["boundary"] == "inherit"
    assert state["current_submodel_id"] == "sm1"

    events = await _collect(state, "advance_inherit", fakes)
    types = [e["event"]["type"] for e in events if e["type"] == "flow_event"]
    assert types == ["inherit_done", "verify_questions"]
    assert events[-1]["boundary"] == "verify"
    assert state["stage"] == "verify"
    assert state["verification"]["generalization_level"] == "pending"


async def test_iter_flow_submit_answers_fail_then_rematerialize_until_done():
    fakes = FakeAgents()
    state = new_session_state("求导法则")
    await _collect(state, "continue", fakes)  # → inherit boundary
    await _collect(state, "advance_inherit", fakes)
    await _collect(state, "advance_inherit", fakes)  # → verify boundary

    # 第一次作答失败 → verify_graded → replan(rematerialize) → evaluate → materials → inherit（第 2 轮）
    events = await _collect(state, "submit_answers", fakes, answers={"sm1": "bad", "sm2": "bad"})
    types = [e["event"]["type"] for e in events if e["type"] == "flow_event"]
    assert types == ["verify_graded", "replan", "evaluate", "materials", "inherit_start"]
    boundary = events[-1]
    assert boundary["boundary"] == "inherit"
    assert state["round"] == 2
    assert state["stage"] == "inherit"
    assert state["failure_history"] == ["下层丢失"]
    assert state["timeline"] and state["timeline"][0]["action"] == "rematerialize"

    # 第 2 轮走完继承 → 验证
    await _collect(state, "advance_inherit", fakes)
    await _collect(state, "advance_inherit", fakes)
    # 第二次作答达标 → 复诊 continue/done → 边界 done
    events = await _collect(state, "submit_answers", fakes, answers={"sm1": "good", "sm2": "good"})
    types = [e["event"]["type"] for e in events if e["type"] == "flow_event"]
    assert types == ["verify_graded", "replan"]
    assert events[-1]["boundary"] == "done"
    assert state["stage"] == "done"
    assert state["verification"]["generalization_level"] == "high"


async def test_iter_flow_describe_failure_returns_error_boundary():
    fakes = FakeAgents()

    async def failing_arch(knowledge):
        return {"status": "failed", "graph": None, "issues": [{"rule": "R1"}], "error": "拆解失败"}

    state = new_session_state("求导法则")
    items = [x async for x in iter_flow(state, "continue", agent_fns={"architect_fn": failing_arch})]
    assert items[-1]["boundary"] == "error"
    assert items[-1]["error"] == "拆解失败"
    assert state["stage"] == "describe"


async def test_iter_flow_rejects_unknown_action_and_wrong_stage():
    fakes = FakeAgents()
    state = new_session_state("求导法则")
    items = [x async for x in iter_flow(state, "bogus", agent_fns=fakes.fns())]
    assert items[0]["type"] == "flow_error"
    items = [x async for x in iter_flow(state, "advance_inherit", agent_fns=fakes.fns())]
    assert items[0]["type"] == "flow_error"


# ── 材料分析事件流（Fake 抽候选 + 无 DB 持久化）────────────────
async def test_stream_material_analysis_emits_candidates_and_snapshot(monkeypatch):
    async def no_persist(*args, **kwargs):
        return None

    async def fake_extract(material):
        return {
            "candidates": [
                {"id": "c1", "knowledge": "导数", "kind": "knowledge", "model_hint": "concept_only", "reason": "概念", "evidence": "导数描述瞬时变化率", "selected": True, "source": "llm"},
                {"id": "c2", "knowledge": "第 3 页数据", "kind": "information", "model_hint": "concept_only", "reason": "数据", "evidence": "数据", "selected": False, "source": "llm"},
            ],
            "count": 2,
            "status": "ok",
            "warnings": [],
            "material_title": "导数讲义.md",
        }

    monkeypatch.setattr(chat_flow_api, "persist_flow", no_persist)
    monkeypatch.setattr(chat_flow_api, "extract_candidates", fake_extract)

    turn: dict = {"summary": ""}
    events = []
    async for ev in chat_flow_api.stream_material_analysis(
        {"user_id": "u1", "tenant_id": "t1"}, "s1", _material(), turn, flow=new_flow_state()
    ):
        events.append(ev)
    types = [e["type"] for e in events]
    assert "routing_decision" in types
    assert types.count("knowledge_candidates") == 1
    cand_event = next(e for e in events if e["type"] == "knowledge_candidates")
    assert [c["knowledge"] for c in cand_event["candidates"]] == ["导数", "第 3 页数据"]
    assert cand_event["selected"] == ["c1"]
    token = "".join(e.get("content", "") for e in events if e["type"] == "token")
    assert "知识" in token and "信息" in token
    assert "导数" in token
    assert events[-1]["type"] == "flow_snapshot"
    assert events[-1]["snapshot"]["phase"] == "selecting"
    assert turn["label"] == "extract_knowledge" and turn["summary"]


# ── 统一入口接口：材料上传 + 显式动作 SSE（Fake 持久化/抽取）──────────
import json  # noqa: E402

import httpx  # noqa: E402
from fastapi import FastAPI  # noqa: E402

from backend.api.v1 import unified_chat  # noqa: E402
from backend.dependencies import get_current_user  # noqa: E402


def _app() -> FastAPI:
    app = FastAPI()
    app.include_router(unified_chat.router, prefix="/api/v1/chat")
    app.dependency_overrides[get_current_user] = lambda: {
        "user_id": "u-1",
        "role": "learner",
        "tenant_id": "t-1",
    }
    return app


def _parse_sse(text: str) -> list[dict]:
    out = []
    for line in text.splitlines():
        if line.startswith("data:"):
            raw = line[len("data:") :].strip()
            if raw:
                out.append(json.loads(raw))
    return out


async def test_upload_material_endpoint_parses_md_and_stores_flow(monkeypatch):
    captured: dict = {}
    current_flow = {"phase": "idle"}

    async def fake_load(uid, tid, sid):  # noqa: ANN001
        return new_flow_state()

    async def fake_persist(user, sid, flow):  # noqa: ANN001
        captured["flow"] = flow

    monkeypatch.setattr(unified_chat, "load_flow", fake_load)
    monkeypatch.setattr(unified_chat, "persist_flow", fake_persist)

    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post(
            "/api/v1/chat/materials/upload",
            data={"session_id": "s-upload"},
            files={"file": ("导数讲义.md", "# 导数\n导数描述瞬时变化率。\n# 求导法则\n和差积商运算法则。".encode("utf-8"), "text/markdown")},
        )
    assert r.status_code == 200
    body = r.json()
    assert body["material"]["kind"] == "markdown"
    assert body["material"]["title"] == "导数讲义.md"
    assert body["material"]["sections"][0]["title"] == "导数"
    assert captured["flow"]["phase"] == "material_ready"
    assert captured["flow"]["material"]["text"].startswith("# 导数")
    assert current_flow["phase"] == "idle"


async def test_upload_material_endpoint_rejects_unsupported_file(monkeypatch):
    async def fake_load(uid, tid, sid):  # noqa: ANN001
        return new_flow_state()

    async def fake_persist(user, sid, flow):  # noqa: ANN001
        return None

    monkeypatch.setattr(unified_chat, "load_flow", fake_load)
    monkeypatch.setattr(unified_chat, "persist_flow", fake_persist)
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post(
            "/api/v1/chat/materials/upload",
            data={"session_id": "s-bad"},
            files={"file": ("photo.png", b"\x89PNG123456", "image/png")},
        )
    assert r.status_code == 422
    assert "不支持" in r.json()["detail"]


async def test_stream_ingest_material_action_emits_candidates(monkeypatch):
    async def fake_load(uid, tid, sid):  # noqa: ANN001
        return new_flow_state()

    async def no_persist(*args, **kwargs):  # noqa: ANN001
        return None

    async def no_history(*args, **kwargs):  # noqa: ANN001
        return {"messages": [], "summary": "", "turn_count": 0}

    async def no_record(*args, **kwargs):  # noqa: ANN001
        return None

    async def fake_extract(material):  # noqa: ANN001
        return {
            "candidates": [
                {"id": "c1", "knowledge": "导数", "kind": "knowledge", "model_hint": "concept_only", "reason": "概念", "evidence": "导数描述瞬时变化率", "selected": True, "source": "llm"},
            ],
            "count": 1,
            "status": "ok",
            "warnings": [],
            "material_title": "",
        }

    monkeypatch.setattr(unified_chat, "load_flow", fake_load)
    monkeypatch.setattr(unified_chat, "persist_flow", no_persist)
    monkeypatch.setattr(unified_chat, "_load_history", no_history)
    monkeypatch.setattr(unified_chat, "_record_turn", no_record)
    monkeypatch.setattr(chat_flow_api, "persist_flow", no_persist)
    monkeypatch.setattr(chat_flow_api, "extract_candidates", fake_extract)

    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post(
            "/api/v1/chat/stream",
            json={
                "session_id": "s-ingest",
                "message": "请分析这份导数讲义",
                "action": "ingest_material",
                "payload": {"text": "# 导数\n导数描述瞬时变化率，是函数在某点的变化快慢。", "title": "导数讲义"},
            },
        )
    assert r.status_code == 200
    events = _parse_sse(r.text)
    types = [e["type"] for e in events]
    assert "material" in types
    assert "knowledge_candidates" in types
    assert types[-1] == "done"
    cand_ev = next(e for e in events if e["type"] == "knowledge_candidates")
    assert cand_ev["candidates"][0]["knowledge"] == "导数"
    assert next(e for e in events if e["type"] == "routing_decision")["label"] == "extract_knowledge"
