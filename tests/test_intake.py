# tests/test_intake.py
# F1 Intake 学情采集 Agent 验证：图装配 / 抽取与合并 / 既有画像合并 / 先验回退 / 三层兜底 / API。
import httpx
import pytest
from fastapi import FastAPI

import backend.core.retry as retry_mod
from backend.agents.intake.graph import INTAKE_GRAPH, run_intake
from backend.core.exceptions import InvalidInputError, LLMAPIError
from backend.dependencies import get_current_user


class FakeIntakeLLM:
    def __init__(self, outputs):
        self._outputs = list(outputs)
        self.calls = 0

    async def ainvoke(self, messages):  # noqa: ANN001
        self.calls += 1
        if not self._outputs:
            raise RuntimeError("FakeIntakeLLM: 输出队列耗尽")
        out = self._outputs.pop(0)
        if isinstance(out, Exception):
            raise out
        return out


def test_graph_has_expected_nodes():
    assert {"extract", "merge"} <= set(INTAKE_GRAPH.get_graph().nodes.keys())


async def test_run_intake_extracts_profile():
    fake = FakeIntakeLLM(
        [
            {
                "goal": "RAG 召回率优化",
                "known": ["BM25", "向量检索"],
                "preferred_direction": "top_down",
                "positive_transfer": ["信息检索基础"],
                "negative_transfer": ["准确率"],
                "notes": "做过搜索业务",
            }
        ]
    )
    out = await run_intake("我想学 RAG 召回率优化，我学过 BM25 和向量检索", llm=fake)
    assert out["status"] == "ok"
    assert out["fallback_used"] is False
    p = out["profile"]
    assert p["goal"] == "RAG 召回率优化"
    assert p["known"] == ["BM25", "向量检索"]
    assert p["preferred_direction"] == "top_down"
    assert p["transfer"] == {"positive": ["信息检索基础"], "negative": ["准确率"]}
    assert p["source"] == "conversation"
    assert fake.calls == 1


async def test_run_intake_merges_existing_profile():
    existing = {
        "goal": "旧目标",
        "known": ["线性代数"],
        "preferred_direction": "top_down",
        "transfer": {"positive": ["矩阵"], "negative": []},
        "notes": "旧备注",
        "source": "conversation",
    }
    fake = FakeIntakeLLM(
        [
            {
                "goal": "",
                "known": ["概率论", "线性代数"],
                "preferred_direction": "",
                "positive_transfer": ["统计"],
                "negative_transfer": [],
                "notes": "",
            }
        ]
    )
    out = await run_intake(
        "继续学", existing_profile=existing, goal_hint="新目标", llm=fake
    )
    p = out["profile"]
    assert p["goal"] == "旧目标"  # 抽取 goal 空 → 沿用既有目标（goal_hint 仅当两者都空时兑底）
    assert p["known"] == ["线性代数", "概率论"]  # 合并保序去重
    assert p["preferred_direction"] == "top_down"  # 抽取空 → 沿用既有
    assert p["transfer"]["positive"] == ["矩阵", "统计"]


async def test_run_intake_invalid_direction_falls_back_bottom_up():
    fake = FakeIntakeLLM(
        [{"goal": "x", "known": [], "preferred_direction": "random"}]
    )
    out = await run_intake("随便学点", llm=fake)
    assert out["profile"]["preferred_direction"] == "bottom_up"


async def test_run_intake_accepts_message_list():
    fake = FakeIntakeLLM(
        [{"goal": "函数", "known": [], "preferred_direction": "mixed"}]
    )
    msgs = [
        {"role": "assistant", "content": "你好，想学什么？"},
        {"role": "user", "content": "我想学函数"},
    ]
    out = await run_intake(msgs, llm=fake)
    assert out["status"] == "ok"
    assert out["profile"]["goal"] == "函数"
    assert out["profile"]["preferred_direction"] == "mixed"


async def test_run_intake_rejects_empty_input():
    with pytest.raises(InvalidInputError):
        await run_intake("   ")
    with pytest.raises(InvalidInputError):
        await run_intake([])


async def test_run_intake_llm_failure_falls_to_prior(monkeypatch):
    monkeypatch.setattr(retry_mod, "RETRY_DELAYS", [0.0, 0.0])
    fake = FakeIntakeLLM([LLMAPIError("x"), LLMAPIError("x"), LLMAPIError("x")])
    out = await run_intake("我想学函数", llm=fake)
    assert fake.calls == 3  # 首次 + 2 次重试
    assert out["status"] == "fallback"
    assert out["fallback_used"] is True
    p = out["profile"]
    assert p["source"] == "default_prior"
    assert p["preferred_direction"] == "bottom_up"
    assert p["goal"] == "我想学函数"


async def test_intake_api(monkeypatch):
    from backend.api.v1 import learning

    async def _fake_run(conversation, *, existing_profile=None, goal_hint="", llm=None):
        return {
            "profile": {"goal": "函数", "known": []},
            "status": "ok",
            "fallback_used": False,
        }

    monkeypatch.setattr(learning, "run_intake", _fake_run)

    app = FastAPI()
    app.include_router(learning.router, prefix="/api/v1/learning")

    async def _fake_user():
        return {"user_id": "u-1", "role": "learner", "tenant_id": "tenant_default"}

    app.dependency_overrides[get_current_user] = _fake_user

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post("/api/v1/learning/intake", json={"conversation": "我想学函数"})
    assert r.status_code == 200
    body = r.json()
    assert body["profile"]["goal"] == "函数"
    assert body["learner_id"] == "u-1"
