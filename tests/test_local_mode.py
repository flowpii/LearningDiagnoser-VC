# tests/test_local_mode.py
# 本地确定性引擎（无远程大模型 / 占位 Key）：
#   《学习观》五步循环全链路、材料提示→改材料、未见案例累加、对话入口「我想学 X」。
from types import SimpleNamespace

import httpx
from fastapi import FastAPI
from langchain_core.messages import AIMessage, HumanMessage

from backend.agents.architect.graph import run_architect
from backend.agents.critic.graph import run_critic
from backend.agents.diagnostician.graph import run_diagnostician
from backend.agents.examiner.graph import run_examiner
from backend.agents.intake.graph import run_intake
from backend.agents.intake.nodes import default_profile
from backend.agents.material_smith.graph import run_material_smith
from backend.agents.material_smith.nodes import plan_slots
from backend.agents.replanner.graph import run_replanner
from backend.agents.scout.graph import extract_candidates
from backend.api.v1 import chat_flow_api, unified_chat
from backend.api.v1.unified_chat import _explicit_learning_request, _local_route
from backend.core.chat_flow import (
    apply_candidates,
    apply_material,
    interpret_selection_reply,
    new_flow_state,
)
from backend.core.learning_loop import _build_verified_cases, _call_material_smith
from backend.core.llm_factory import is_local_llm_mode
from backend.core.memory import compress_to_summary
from backend.core.orchestrator import recognize_intent
from backend.dependencies import get_current_user
from backend.rules.target_graph_rules import validate_target_graph
import json


def test_is_local_llm_mode_detection():
    assert is_local_llm_mode(SimpleNamespace(llm_mode="local", deepseek_api_key="sk-real-key")) is True
    assert is_local_llm_mode(SimpleNamespace(llm_mode="offline", deepseek_api_key="sk-real-key")) is True
    assert is_local_llm_mode(SimpleNamespace(llm_mode="llm", deepseek_api_key="sk-local-test-placeholder-not-used")) is False
    assert is_local_llm_mode(SimpleNamespace(llm_mode="auto", deepseek_api_key="")) is True
    assert is_local_llm_mode(SimpleNamespace(llm_mode="auto", deepseek_api_key="sk-local-test-placeholder-not-used")) is True
    assert is_local_llm_mode(SimpleNamespace(llm_mode="auto", deepseek_api_key="sk-abcdef123456")) is False


async def test_local_scout_distinguishes_knowledge_and_information():
    text = (
        "# 求导法则\n"
        "求导法则是指函数的和差积商求导规律。\n"
        "## 历史背景\n"
        "牛顿和莱布尼茨分别创立了微积分。\n"
        "## 对比例组\n"
        "乘积求导与和求导的对比。\n"
    )
    out = await extract_candidates({"title": "讲义.md", "kind": "markdown", "text": text})
    assert out["status"] == "ok"
    assert out.get("source") == "local"
    kinds = {c["knowledge"]: c["kind"] for c in out["candidates"]}
    assert kinds.get("求导法则") == "knowledge"
    assert kinds.get("历史背景") == "information"
    # 结构性标题（对比例组）不作为待学知识候选
    assert "对比例组" not in kinds
    by_name = {c["knowledge"]: c for c in out["candidates"]}
    assert by_name["求导法则"]["selected"] is True
    assert by_name["历史背景"]["selected"] is False


async def test_local_architect_satisfies_rules():
    rel = await run_architect("求导法则")
    assert rel["status"] == "ok" and rel["source"] == "local"
    graph = rel["graph"]
    assert graph["knowledge_class"] == "relation_with_context"
    assert validate_target_graph(graph) == []
    assert {s["role"] for s in graph["submodels"]} >= {"input_concept", "output_concept", "relation"}

    concept = await run_architect("偶数（能被 2 整除的整数）")
    assert concept["status"] == "ok" and concept["source"] == "local"
    assert concept["graph"]["knowledge_class"] == "concept_only"
    assert validate_target_graph(concept["graph"]) == []


async def test_local_five_step_chain_pass_and_replan():
    arch = await run_architect("求导法则")
    graph = arch["graph"]

    diag = await run_diagnostician(graph)
    assert diag["status"] == "ok" and diag["source"] == "local"
    assert len(diag["items"]) == 7
    assert diag["material_hints"] == []

    smith = await run_material_smith(graph, hints=diag["material_hints"])
    assert smith["status"] == "ok" and smith["source"] == "local"
    assert smith["issues"] == []
    assert len(smith["materials"]) == smith["slot_count"]

    critic = await run_critic(graph, smith["materials"])
    assert critic["source"] == "local" and critic["passed"] is True
    assert critic["issues"] == []

    pending = await run_examiner(graph, materials=smith["materials"])
    assert pending["generalization_level"] == "pending"
    assert len(pending["items"]) == len(graph["submodels"])

    answers = {i["submodel_id"]: i["expected_answer"] for i in pending["items"]}
    passed = await run_examiner(graph, materials=smith["materials"], answers=answers)
    assert passed["generalization_level"] == "high"
    assert passed["failed_submodels"] == []
    replan_pass = await run_replanner(passed)
    assert replan_pass["action"] == "continue"
    assert replan_pass["next_step"] == "done"
    assert replan_pass["source"] == "local"

    failed = await run_examiner(
        graph,
        materials=smith["materials"],
        answers={i["submodel_id"]: "完全不会" for i in pending["items"]},
    )
    assert failed["failed_submodels"]
    assert failed["generalization_level"] == "none"
    replan_fail = await run_replanner(failed)
    assert replan_fail["action"] == "rematerialize"
    assert replan_fail["next_step"] == "material_smith"
    assert replan_fail["material_hints"]

    diag_fail = await run_diagnostician(graph, profile=default_profile("求导法则"), verification=failed)
    hints = diag_fail["material_hints"]
    assert any("下层丢失" in h for h in hints)
    assert any("掌握度不足" in h for h in hints)

    # 学况提示 → 材料槽位增加（对治）+ 复诊重制材料
    base_slots = plan_slots(graph)
    hinted_slots = plan_slots(graph, hints=hints)
    assert len(hinted_slots) > len(base_slots)
    hinted = await run_material_smith(
        graph, hints=hints, previous_materials=smith["materials"]
    )
    assert hinted["status"] == "ok" and hinted["issues"] == []
    assert len(hinted["materials"]) > len(smith["materials"])
    assert any("复诊重制" in str(m) for m in hinted["materials"])


async def test_selection_names_and_local_no_llm_fallback():
    flow = apply_candidates(
        apply_material(new_flow_state(), {"title": "讲义"}),
        [
            {"id": "c1", "knowledge": "求导法则", "kind": "knowledge", "selected": True},
            {"id": "c2", "knowledge": "历史背景", "kind": "information", "selected": False},
            {"id": "c3", "knowledge": "导数", "kind": "knowledge", "selected": True},
        ],
    )
    d = await interpret_selection_reply("只学求导法则", flow)
    assert d["action"] == "select" and d["selected_ids"] == ["c1"]
    d = await interpret_selection_reply("不要历史背景", flow)
    assert d["action"] == "select" and "c2" not in d["selected_ids"]
    d = await interpret_selection_reply("学求导法则并开始", flow)
    assert d["action"] == "confirm" and d["selected_ids"] == ["c1"]
    # 本地模式且未显式注入 llm：规则未命中不访问网络，回落 chat
    d = await interpret_selection_reply("那就先看后面那个吧", flow)
    assert d["action"] == "chat"


def test_local_routes_and_explicit_learning_request():
    assert _local_route("只帮我拆个靶图：向量召回").label == "build_graph"
    assert _local_route("帮我生成材料").label == "materials"
    assert _local_route("做一下语义评审").label == "review"
    assert _local_route("嗯").label == "clarify"
    assert _local_route("什么是向量召回").label == "full_pipeline"

    assert _explicit_learning_request("我想学求导法则") == "求导法则"
    assert _explicit_learning_request("帮我学一下「求导法则」") == "求导法则"
    assert _explicit_learning_request("教我求导法则") == "求导法则"
    assert _explicit_learning_request("我想学") is None
    assert _explicit_learning_request("只帮我拆靶图：求导法则") is None
    assert _explicit_learning_request("怎么学求导法则") is None


async def test_local_intent_memory_and_intake(monkeypatch):
    assert await recognize_intent("只帮我拆个靶图") == "build_graph"
    assert await recognize_intent("帮我学向量召回") == "full_pipeline"

    summary = await compress_to_summary(
        [HumanMessage(content="我想学求导法则"), AIMessage(content="已拆解靶图")],
        existing_summary="旧摘要：学过BM25",
    )
    assert "旧摘要：学过BM25" in summary
    assert "用户：我想学求导法则" in summary
    assert "助手：已拆解靶图" in summary

    out = await run_intake("我想学求导法则，我学过导数和极限")
    assert out["status"] == "ok"
    assert out["profile"]["goal"] == "求导法则"
    assert "导数" in out["profile"]["known"]
    assert out["profile"]["source"] == "conversation"


def test_build_verified_cases_accumulates_and_dedupes():
    graph = {
        "submodels": [
            {"id": "sm1", "name": "导数", "mastery": {"level": 0.0, "evidence": []}},
            {"id": "sm2", "name": "求导法则", "mastery": {"level": 0.0, "evidence": []}},
        ]
    }
    report = {
        "items": [
            {
                "submodel_id": "sm1",
                "submodel_name": "导数",
                "question": "未见新情境题",
                "answer": "我的推测",
                "expected_answer": "参考",
                "reasoning": "因为…",
                "score": 0.9,
                "feedback": "规则判分",
            }
        ],
        "generalization_level": "high",
        "average_score": 0.9,
        "passed_submodels": ["sm1"],
        "failed_submodels": [],
    }
    g2, added = _build_verified_cases(graph, report, round_no=1)
    assert len(added) == 1
    assert g2["verified_cases"][0]["question"] == "未见新情境题"
    assert g2["verified_cases"][0]["round"] == 1
    assert g2["submodels"][0]["mastery"]["level"] == 0.9
    assert g2["submodels"][1]["mastery"]["level"] == 0.0

    g3, added2 = _build_verified_cases(g2, report, round_no=2)
    assert added2 == []
    assert len(g3["verified_cases"]) == 1


async def test_call_material_smith_supports_legacy_signature():
    seen: dict = {}

    async def legacy(graph):  # 只接受 graph 的旧 Fake
        seen["graph"] = graph
        return {"materials": []}

    out = await _call_material_smith(
        legacy, {"knowledge": "x"}, hints=["h"], previous_materials=[], diagnosis={}
    )
    assert out["materials"] == [] and seen["graph"] == {"knowledge": "x"}


def _parse_sse(text: str) -> list[dict]:
    out = []
    for line in text.splitlines():
        if line.startswith("data:"):
            raw = line[len("data:") :].strip()
            if raw:
                out.append(json.loads(raw))
    return out


async def test_unified_chat_explicit_learning_starts_local_flow(monkeypatch):
    async def fake_load_flow(uid, tid, sid):  # noqa: ANN001
        return new_flow_state()

    async def no_persist(*args, **kwargs):  # noqa: ANN001
        return None

    async def no_history(*args, **kwargs):  # noqa: ANN001
        return {"messages": [], "summary": "", "turn_count": 0}

    async def no_record(*args, **kwargs):  # noqa: ANN001
        return None

    async def fake_profile(user, knowledge):  # noqa: ANN001
        return default_profile(knowledge)

    monkeypatch.setattr(unified_chat, "load_flow", fake_load_flow)
    monkeypatch.setattr(unified_chat, "persist_flow", no_persist)
    monkeypatch.setattr(unified_chat, "_load_history", no_history)
    monkeypatch.setattr(unified_chat, "_record_turn", no_record)
    monkeypatch.setattr(chat_flow_api, "persist_flow", no_persist)
    monkeypatch.setattr(chat_flow_api, "_persist_learning_state", no_persist)
    monkeypatch.setattr(chat_flow_api, "_load_learner_profile", fake_profile)

    app = FastAPI()
    app.include_router(unified_chat.router, prefix="/api/v1/chat")

    async def _user():
        return {"user_id": "u-local", "role": "learner", "tenant_id": "t-local"}

    app.dependency_overrides[get_current_user] = _user
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post(
            "/api/v1/chat/stream",
            json={"session_id": "s-local-flow", "message": "我想学求导法则"},
        )
    assert r.status_code == 200
    events = _parse_sse(r.text)
    types = [e["type"] for e in events]
    assert types[-1] == "done"
    route = next(e for e in events if e["type"] == "routing_decision")
    assert route["label"] == "learning_flow"
    card_types = [e.get("card_type") for e in events if e["type"] == "card"]
    assert "graph" in card_types
    assert "diagnosis" in card_types
    assert "materials" in card_types
    assert "coach" in card_types
