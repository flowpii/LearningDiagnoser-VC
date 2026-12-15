# tests/test_replanner.py
# F5 Replanner 复诊 Agent 验证：失败类型归类与规范化 / 条件回环决策（达标保持、pending 先验证、
# 改材料、错配重拆、连续 2 次触发重拆）/ 规则兜底 / 输入校验 / API。
import httpx
import pytest
from fastapi import FastAPI

import backend.core.retry as retry_mod
from backend.agents.replanner.graph import REPLANNER_GRAPH, run_replanner
from backend.core.exceptions import InvalidInputError, LLMAPIError
from backend.dependencies import get_current_user


class FakeReplannerLLM:
    def __init__(self, outputs):
        self._outputs = list(outputs)
        self.calls = 0

    async def ainvoke(self, messages):  # noqa: ANN001
        self.calls += 1
        if not self._outputs:
            raise RuntimeError("FakeReplannerLLM: 输出队列耗尽")
        out = self._outputs.pop(0)
        if isinstance(out, Exception):
            raise out
        return out


def _report(failed=None, level="low", items=None) -> dict:
    return {
        "items": items
        or [
            {"submodel_id": "sm1", "kind": "learn", "score": 0.2, "feedback": ""},
            {"submodel_id": "sm3", "kind": "learn", "score": 0.1, "feedback": ""},
        ],
        "failed_submodels": failed if failed is not None else ["sm1", "sm3"],
        "passed_submodels": [],
        "failure_tags": [f"{s}:failed" for s in (failed if failed is not None else ["sm1", "sm3"])],
        "average_score": 0.15,
        "generalization_level": level,
        "memory_items": 0,
        "learn_items": 2,
        "status": "ok",
        "fallback_used": False,
    }


def test_graph_has_expected_nodes():
    assert {"classify", "decide"} <= set(REPLANNER_GRAPH.get_graph().nodes.keys())


async def test_high_level_continues_without_calling_llm():
    fake = FakeReplannerLLM([])  # 若被调用会抛异常
    report = _report(failed=[], level="high", items=[])
    result = await run_replanner(report, llm=fake)
    assert fake.calls == 0
    assert result["action"] == "continue"
    assert result["next_step"] == "done"
    assert result["strategy"] == "保持"
    assert result["dominant_failure"] == ""
    assert result["fallback_used"] is False


async def test_pending_level_asks_for_verification():
    fake = FakeReplannerLLM([])
    report = {
        "items": [],
        "failed_submodels": [],
        "passed_submodels": [],
        "failure_tags": [],
        "average_score": None,
        "generalization_level": "pending",
        "memory_items": 0,
        "learn_items": 0,
        "status": "ok",
    }
    result = await run_replanner(report, llm=fake)
    assert result["action"] == "continue"
    assert result["next_step"] == "examiner"
    assert "验证" in result["reason"]
    assert fake.calls == 0


async def test_rote_memory_rematerialize():
    fake = FakeReplannerLLM(
        [
            {
                "items": [
                    {"submodel_id": "sm1", "failure_type": "rote_memory", "reason": "复述定义"},
                    {"submodel_id": "sm3", "failure_type": "rote_memory", "reason": "背关系名"},
                ]
            }
        ]
    )
    result = await run_replanner(_report(), llm=fake)
    assert result["action"] == "rematerialize"
    assert result["strategy"] == "改材料"
    assert result["next_step"] == "material_smith"
    assert result["dominant_failure"] == "rote_memory"
    assert result["failure_items"][0]["failure_label"] == "记言当学"
    assert any("记言" in h or "背诵" in h or "未见" in h for h in result["material_hints"])
    assert result["status"] == "ok"


async def test_mismatch_rebuilds_graph():
    fake = FakeReplannerLLM(
        [
            {
                "items": [
                    {"submodel_id": "sm1", "failure_type": "lower_lost", "reason": "无例子"},
                    {"submodel_id": "sm3", "failure_type": "mismatch_judge_relation", "reason": "方向写反"},
                ]
            }
        ]
    )
    result = await run_replanner(_report(), llm=fake)
    assert result["dominant_failure"] == "mismatch_judge_relation"
    assert result["action"] == "rebuild_graph"
    assert result["strategy"] == "重拆靶图"
    assert result["next_step"] == "architect"


async def test_repeat_same_failure_triggers_rebuild():
    fake = FakeReplannerLLM(
        [
            {
                "items": [
                    {"submodel_id": "sm1", "failure_type": "rote_memory", "reason": "又背"},
                    {"submodel_id": "sm3", "failure_type": "rote_memory", "reason": "又背"},
                ]
            }
        ]
    )
    # 历史最后一次也是 rote_memory → 本次 + 历史 = 连续 2 次
    result = await run_replanner(
        _report(), failure_history=["rote_memory"], llm=fake
    )
    assert result["action"] == "rebuild_graph"
    assert result["next_step"] == "architect"
    assert "连续" in result["reason"]


async def test_invalid_failure_type_normalized_and_missing_filled():
    fake = FakeReplannerLLM(
        [
            {
                "items": [
                    {"submodel_id": "sm1", "failure_type": "unknown_type", "reason": "?"},
                    # sm3 缺失 → 自动兜底 rote_memory
                ]
            }
        ]
    )
    result = await run_replanner(_report(), llm=fake)
    by_sid = {i["submodel_id"]: i for i in result["failure_items"]}
    assert by_sid["sm1"]["failure_type"] == "rote_memory"
    assert by_sid["sm1"]["failure_label"] == "记言当学"
    assert by_sid["sm3"]["failure_type"] == "rote_memory"
    assert "兜底" in by_sid["sm3"]["reason"]
    assert len(result["failure_items"]) == 2


async def test_llm_failure_falls_back_to_rule_classify(monkeypatch):
    monkeypatch.setattr(retry_mod, "RETRY_DELAYS", [0.0, 0.0])
    fake = FakeReplannerLLM([LLMAPIError("x"), LLMAPIError("x"), LLMAPIError("x")])
    result = await run_replanner(_report(), llm=fake)
    assert fake.calls == 3
    assert result["status"] == "fallback"
    assert result["fallback_used"] is True
    assert result["action"] == "rematerialize"
    assert all(i["failure_type"] == "rote_memory" for i in result["failure_items"])
    assert len(result["failure_items"]) == 2


async def test_replanner_rejects_invalid_input():
    with pytest.raises(InvalidInputError):
        await run_replanner({})
    with pytest.raises(InvalidInputError):
        await run_replanner(_report(), failure_history="rote_memory")  # type: ignore[arg-type]


async def test_replanner_api(monkeypatch):
    from backend.api.v1 import learning

    async def _fake_run(verification, *, diagnosis=None, failure_history=None, llm=None):
        return {
            "action": "rematerialize",
            "strategy": "改材料",
            "next_step": "material_smith",
            "failure_items": [],
            "dominant_failure": "rote_memory",
            "material_hints": [],
            "reason": "r",
            "status": "ok",
            "fallback_used": False,
        }

    monkeypatch.setattr(learning, "run_replanner", _fake_run)

    app = FastAPI()
    app.include_router(learning.router, prefix="/api/v1/learning")

    async def _fake_user():
        return {"user_id": "u-5", "role": "learner", "tenant_id": "tenant_default"}

    app.dependency_overrides[get_current_user] = _fake_user

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post("/api/v1/learning/replan", json={"verification": _report()})
    assert r.status_code == 200
    body = r.json()
    assert body["action"] == "rematerialize"
    assert body["learner_id"] == "u-5"
