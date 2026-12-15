# tests/test_examiner.py
# F4 Examiner 验证 Agent 验证：出题（每子模型一题 + 模板补齐）/ 规则判分 / LLM 评分（及回退）/
# 泛化度分级（pending / 只有记忆题 → none / 分档）/ 三层兜底 / 输入校验 / API。
import httpx
import pytest
from fastapi import FastAPI

import backend.core.retry as retry_mod
from backend.agents.examiner.graph import EXAMINER_GRAPH, run_examiner
from backend.agents.examiner.nodes import PASS_THRESHOLD, rule_grade
from backend.core.exceptions import InvalidInputError, LLMAPIError
from backend.dependencies import get_current_user


class FakeExaminerLLM:
    def __init__(self, outputs):
        self._outputs = list(outputs)
        self.calls = 0

    async def ainvoke(self, messages):  # noqa: ANN001
        self.calls += 1
        if not self._outputs:
            raise RuntimeError("FakeExaminerLLM: 输出队列耗尽")
        out = self._outputs.pop(0)
        if isinstance(out, Exception):
            raise out
        return out


def _graph() -> dict:
    return {
        "knowledge_class": "relation_with_context",
        "submodels": [
            {"id": "sm1", "role": "input_concept", "name": "Hybrid 召回", "model_type": "discriminative"},
            {"id": "sm3", "role": "relation", "name": "召回策略 → 召回率", "model_type": "associative",
             "relation_type": "nonlinear", "mediators": ["topK"]},
        ],
        "deps": [{"from": "sm1", "to": "sm3", "kind": "required"}],
        "entry": ["sm1"],
        "exit": ["sm3"],
    }


def _gen_items() -> dict:
    return {
        "items": [
            {
                "submodel_id": "sm1",
                "question": "某新系统同时做 BM25 + 向量 并合并重排，属于哪类召回？为什么？",
                "expected_answer": "Hybrid 召回",
                "reasoning": "看是否两路并存且合并排序",
                "kind": "learn",
            },
            {
                "submodel_id": "sm3",
                "question": "过滤条件收紧时召回率如何变化？为什么？",
                "expected_answer": "召回率下降",
                "reasoning": "召回率与过滤条件负相关",
                "kind": "learn",
            },
        ]
    }


def test_graph_has_expected_nodes():
    assert {"generate", "grade", "summarize"} <= set(
        EXAMINER_GRAPH.get_graph().nodes.keys()
    )


def test_rule_grade():
    assert rule_grade("", "Hybrid 召回") == 0.0
    assert rule_grade("回答", "") == 0.0
    assert rule_grade("Hybrid 召回", "Hybrid 召回") == 1.0
    assert rule_grade("它属于 Hybrid 召回。", "Hybrid 召回") == 1.0  # 包含
    partial = rule_grade("召回率下降", "召回率上升")
    assert 0 < partial < PASS_THRESHOLD  # 半覆盖不过线


async def test_examiner_generates_one_item_per_submodel_and_fills_template():
    # LLM 只给了 sm1 → sm3 由模板补齐
    fake = FakeExaminerLLM([{"items": [_gen_items()["items"][0]]}])
    report = await run_examiner(_graph(), llm=fake)
    assert report["status"] == "ok"
    assert report["generalization_level"] == "pending"  # 未作答
    items = report["items"]
    assert len(items) == 2
    assert [i["submodel_id"] for i in items] == ["sm1", "sm3"]
    assert all(i["score"] is None for i in items)
    assert "模板题" in items[1]["reasoning"]
    assert items[1]["kind"] == "learn"


async def test_examiner_rule_grades_answers():
    fake = FakeExaminerLLM([_gen_items()])
    answers = {"sm1": "Hybrid 召回", "sm3": "不知道"}
    report = await run_examiner(_graph(), answers=answers, llm=fake)
    items = {i["submodel_id"]: i for i in report["items"]}
    assert items["sm1"]["score"] == 1.0
    assert items["sm3"]["score"] == 0.0
    assert report["passed_submodels"] == ["sm1"]
    assert report["failed_submodels"] == ["sm3"]
    assert report["failure_tags"] == ["sm3:failed"]
    assert report["average_score"] == 0.5
    assert report["generalization_level"] == "low"  # 均分 0.5 → low
    assert report["learn_items"] == 2 and report["memory_items"] == 0


async def test_examiner_llm_judge_overrides_rule_and_falls_back():
    # ① judge 成功 → 用 LLM 分数
    fake = FakeExaminerLLM([_gen_items()])
    judge = FakeExaminerLLM([{"score": 0.9, "feedback": "抓住了判别依据"}, {"score": 0.95, "feedback": "ok"}])
    report = await run_examiner(
        _graph(), answers={"sm1": "Hybrid 召回", "sm3": "召回率下降"}, llm=fake, judge_llm=judge
    )
    assert report["items"][0]["score"] == 0.9
    assert report["items"][0]["feedback"] == "抓住了判别依据"
    assert report["generalization_level"] == "high"  # avg 0.925

    # ② judge 抛错 → 保留规则分
    fake2 = FakeExaminerLLM([_gen_items()])
    bad_judge = FakeExaminerLLM([RuntimeError("judge down"), RuntimeError("judge down")])
    report2 = await run_examiner(
        _graph(), answers={"sm1": "Hybrid 召回", "sm3": "召回率下降"}, llm=fake2, judge_llm=bad_judge
    )
    assert report2["items"][0]["score"] == 1.0  # 规则分兜底
    assert "LLM 评分失败" in report2["items"][0]["feedback"]


async def test_examiner_only_memory_items_is_never_learned():
    memory_only = {
        "items": [
            {
                "submodel_id": "sm1",
                "question": "请复述 Hybrid 召回的定义。",
                "expected_answer": "Hybrid 召回",
                "kind": "memory",
            },
            {
                "submodel_id": "sm3",
                "question": "请复述过滤条件与召回率的关系名。",
                "expected_answer": "负相关",
                "kind": "memory",
            },
        ]
    }
    fake = FakeExaminerLLM([memory_only])
    report = await run_examiner(
        _graph(), answers={"sm1": "Hybrid 召回", "sm3": "负相关"}, llm=fake
    )
    assert report["average_score"] == 1.0
    assert report["memory_items"] == 2 and report["learn_items"] == 0
    assert report["generalization_level"] == "none"  # 只有记忆验证 → 不算学会
    assert "no_learn_item" in report["failure_tags"]


async def test_examiner_llm_failure_falls_to_fallback_report(monkeypatch):
    monkeypatch.setattr(retry_mod, "RETRY_DELAYS", [0.0, 0.0])
    fake = FakeExaminerLLM([LLMAPIError("x"), LLMAPIError("x"), LLMAPIError("x")])
    report = await run_examiner(_graph(), llm=fake)
    assert fake.calls == 3
    assert report["status"] == "fallback"
    assert report["fallback_used"] is True
    assert report["items"] == []
    assert report["generalization_level"] == "pending"


async def test_examiner_rejects_invalid_input():
    with pytest.raises(InvalidInputError):
        await run_examiner({})
    with pytest.raises(InvalidInputError):
        await run_examiner(_graph(), answers=["bad"])  # type: ignore[arg-type]


async def test_examiner_api(monkeypatch):
    from backend.api.v1 import learning

    async def _fake_run(graph, *, materials=None, answers=None, llm=None, judge_llm=None):
        return {
            "items": [],
            "generalization_level": "pending",
            "status": "ok",
            "fallback_used": False,
        }

    monkeypatch.setattr(learning, "run_examiner", _fake_run)

    app = FastAPI()
    app.include_router(learning.router, prefix="/api/v1/learning")

    async def _fake_user():
        return {"user_id": "u-4", "role": "learner", "tenant_id": "tenant_default"}

    app.dependency_overrides[get_current_user] = _fake_user

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post("/api/v1/learning/verify", json={"graph": _graph()})
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["learner_id"] == "u-4"
