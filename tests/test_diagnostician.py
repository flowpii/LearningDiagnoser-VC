# tests/test_diagnostician.py
# F2 Diagnostician 学况诊断 Agent 验证：七项规范化（乱序重排/缺项先验补齐/非法 severity）/ 材料提示 /
# 验证反馈进 prompt / 三层兜底回落先验 / 默认先验画像 / 非法输入 / API。
import httpx
import pytest
from fastapi import FastAPI

import backend.core.retry as retry_mod
from backend.agents.diagnostician.graph import DIAGNOSTICIAN_GRAPH, run_diagnostician
from backend.agents.diagnostician.prompts import DIAGNOSIS_DIMENSIONS
from backend.core.exceptions import InvalidInputError, LLMAPIError
from backend.dependencies import get_current_user

_ALL_KEYS = [k for k, _ in DIAGNOSIS_DIMENSIONS]


class FakeDiagLLM:
    def __init__(self, outputs):
        self._outputs = list(outputs)
        self.calls = 0
        self.last_messages = None

    async def ainvoke(self, messages):  # noqa: ANN001
        self.calls += 1
        self.last_messages = messages
        if not self._outputs:
            raise RuntimeError("FakeDiagLLM: 输出队列耗尽")
        out = self._outputs.pop(0)
        if isinstance(out, Exception):
            raise out
        return out


def _graph() -> dict:
    return {
        "knowledge_class": "relation_with_context",
        "knowledge": "召回策略 与 召回率 的关系",
        "submodels": [
            {
                "id": "sm1",
                "role": "input_concept",
                "model_type": "discriminative",
                "materials_required": ["upper", "positive", "negative", "verify"],
            },
            {
                "id": "sm3",
                "role": "relation",
                "model_type": "associative",
                "materials_required": ["upper", "factor", "relation", "verify"],
            },
        ],
        "deps": [{"from": "sm1", "to": "sm3", "kind": "required"}],
        "entry": ["sm1"],
        "exit": ["sm3"],
    }


def test_graph_has_expected_nodes():
    assert {"diagnose", "advise"} <= set(DIAGNOSTICIAN_GRAPH.get_graph().nodes.keys())


async def test_diagnose_normalizes_seven_items():
    # 乱序 + 缺 mastery + 含一个未知维度 + severity 非法
    raw = {
        "items": [
            {
                "dimension": "collapse",
                "verdict": "下层丢失：只能复述上层规则，辨认不出具体现象",
                "severity": "high",
                "evidence": "对话中无例子",
                "suggestion": "补下层例子",
            },
            {
                "dimension": "learning_misconception",
                "verdict": "记言待学：把例子当背诵材料",
                "severity": "VERY_HIGH",
                "evidence": "要求背定义",
                "suggestion": "改用未见情境验证",
            },
            {
                "dimension": "prior_knowledge",
                "verdict": "存在负迁移：把准确率当召回率",
                "severity": "medium",
                "evidence": "画像 negative_transfer 含准确率",
                "suggestion": "配负例",
            },
            {"dimension": "unknown_dim", "verdict": "应被丢弃"},
            {"dimension": "apt_explanation", "verdict": "用检索系统举例", "severity": "low"},
        ],
        "recommended_direction": "top_down",
        "summary": "存在下层丢失与记言待学",
    }
    fake = FakeDiagLLM([raw])
    result = await run_diagnostician(_graph(), llm=fake)

    assert result["status"] == "ok"
    assert result["fallback_used"] is False
    items = result["items"]
    assert [i["dimension"] for i in items] == _ALL_KEYS  # 固定七项顺序
    by_key = {i["dimension"]: i for i in items}
    assert by_key["learning_misconception"]["severity"] == "low"  # 非法 severity 归 low
    assert [i["dimension"] for i in items if i["missing"]] == [
        "learning_preference",
        "apt_split",
        "mastery",
    ]
    assert "先验" in by_key["mastery"]["verdict"]
    assert result["missing_dimensions"] == [
        "learning_preference",
        "apt_split",
        "mastery",
    ]
    assert result["recommended_direction"] == "top_down"
    assert result["summary"] == "存在下层丢失与记言待学"
    # 材料提示：下层丢失 + 记言 + 负迁移 + 高严重度无关（mastery 是先验 low）
    hints = result["material_hints"]
    assert any("下层丢失" in h for h in hints)
    assert any("记言待学" in h for h in hints)
    # 记言规则已加对比例组相关前，负迁移 hint 不重复的对比例组；下层丢失已含对比例组，
    # 因此负迁移分支因去重不追加（由 collapse 提示覆盖对比例组）— 断言至少含下层提示
    assert len(hints) >= 2


async def test_diagnose_uses_verification_feedback_in_prompt():
    raw = {
        "items": [{"dimension": k, "verdict": "ok", "severity": "low"} for k in _ALL_KEYS],
        "recommended_direction": "bottom_up",
        "summary": "ok",
    }
    fake = FakeDiagLLM([raw])
    verification = {"generalization_level": "low", "failed_submodels": ["sm3"]}
    await run_diagnostician(_graph(), verification=verification, llm=fake)
    user_prompt = fake.last_messages[1]["content"]
    assert "【验证反馈】" in user_prompt
    assert "failed_submodels" in user_prompt


async def test_diagnose_default_prior_profile():
    raw = {
        "items": [{"dimension": k, "verdict": "ok", "severity": "low"} for k in _ALL_KEYS],
        "recommended_direction": "",
        "summary": "s",
    }
    fake = FakeDiagLLM([raw])
    result = await run_diagnostician(_graph(), llm=fake)  # 不传 profile
    assert result["recommended_direction"] == "bottom_up"  # 一般新手先验偏好
    assert result["status"] == "ok"


async def test_diagnose_profile_direction_preferred():
    raw = {
        "items": [{"dimension": k, "verdict": "ok", "severity": "low"} for k in _ALL_KEYS],
        "recommended_direction": "",  # LLM 未给 → 沿用画像偏好
        "summary": "s",
    }
    fake = FakeDiagLLM([raw])
    profile = {"preferred_direction": "top_down", "known": ["线性代数"]}
    result = await run_diagnostician(_graph(), profile=profile, llm=fake)
    assert result["recommended_direction"] == "top_down"


async def test_diagnose_llm_failure_falls_to_prior(monkeypatch):
    monkeypatch.setattr(retry_mod, "RETRY_DELAYS", [0.0, 0.0])
    fake = FakeDiagLLM([LLMAPIError("x"), LLMAPIError("x"), LLMAPIError("x")])
    profile = {"preferred_direction": "top_down"}
    result = await run_diagnostician(_graph(), profile=profile, llm=fake)
    assert fake.calls == 3
    assert result["status"] == "fallback"
    assert result["fallback_used"] is True
    assert len(result["items"]) == 7
    assert all(i["missing"] is True for i in result["items"])
    assert result["recommended_direction"] == "top_down"
    assert result["material_hints"] == []


async def test_diagnose_rejects_invalid_graph():
    with pytest.raises(InvalidInputError):
        await run_diagnostician({})


async def test_diagnose_api(monkeypatch):
    from backend.api.v1 import learning

    async def _fake_run(graph, *, profile=None, verification=None, llm=None):
        return {
            "items": [{"dimension": "mastery", "verdict": "先验"}],
            "recommended_direction": "bottom_up",
            "material_hints": [],
            "summary": "ok",
            "missing_dimensions": [],
            "status": "ok",
            "fallback_used": False,
        }

    monkeypatch.setattr(learning, "run_diagnostician", _fake_run)

    app = FastAPI()
    app.include_router(learning.router, prefix="/api/v1/learning")

    async def _fake_user():
        return {"user_id": "u-2", "role": "learner", "tenant_id": "tenant_default"}

    app.dependency_overrides[get_current_user] = _fake_user

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post("/api/v1/learning/diagnose", json={"graph": _graph()})
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["recommended_direction"] == "bottom_up"
    assert body["learner_id"] == "u-2"
