# tests/test_critic.py
# Critic Agent（LangGraph 图）验证：六维打分、阈值判定 C1–C6、缺失/bool 处理、不改输入、三层兜底。
import copy

import pytest

import backend.core.retry as retry_mod
from backend.agents.critic.graph import CRITIC_GRAPH, run_critic
from backend.core.exceptions import LLMAPIError


class FakeCriticLLM:
    def __init__(self, outputs):
        self._outputs = list(outputs)
        self.calls = 0

    async def ainvoke(self, messages):  # noqa: ANN001
        self.calls += 1
        if not self._outputs:
            raise RuntimeError("FakeCriticLLM: 输出队列耗尽")
        out = self._outputs.pop(0)
        if isinstance(out, Exception):
            raise out
        return out


def _all_good():
    return {
        "alignment": 4,
        "causal": 4,
        "contrast": 4,
        "abstraction": 4,
        "anti_rote": 4,
        "verify_unseen": 4,
        "issues": [],
    }


def _graph_and_materials():
    graph = {
        "knowledge_class": "concept_only",
        "submodels": [
            {
                "id": "sm1",
                "role": "input_concept",
                "model_type": "discriminative",
                "materials_required": ["upper", "positive", "negative", "verify"],
            }
        ],
    }
    materials = [
        {
            "material_id": "mat_sm1_positive_1",
            "submodel_id": "sm1",
            "type": "positive",
            "title": "正例",
            "content": "例子内容",
        }
    ]
    return graph, materials


def test_graph_has_expected_nodes():
    names = set(CRITIC_GRAPH.get_graph().nodes.keys())
    assert {"score", "judge"} <= names


async def test_all_pass():
    graph, materials = _graph_and_materials()
    result = await run_critic(graph, materials, llm=FakeCriticLLM([_all_good()]))
    assert result["passed"] is True
    assert result["issues"] == []
    assert result["scores"]["alignment"] == 4.0


async def test_below_threshold_produces_c_rule():
    data = _all_good()
    data["anti_rote"] = 2
    data["issues"] = [{"dimension": "anti_rote", "message": "正例诱导死记硬背"}]
    graph, materials = _graph_and_materials()
    result = await run_critic(graph, materials, llm=FakeCriticLLM([data]))
    assert result["passed"] is False
    assert any(
        i["rule"] == "C5" and i["code"] == "below_threshold" for i in result["issues"]
    )
    assert any("正例诱导死记硬背" in i["message"] for i in result["issues"])


async def test_missing_dimension_scores_zero():
    data = _all_good()
    del data["verify_unseen"]
    graph, materials = _graph_and_materials()
    result = await run_critic(graph, materials, llm=FakeCriticLLM([data]))
    assert result["passed"] is False
    assert result["scores"]["verify_unseen"] == 0.0
    assert any(
        i["rule"] == "C6" and i["code"] == "score_missing" for i in result["issues"]
    )


async def test_bool_score_not_accepted():
    data = _all_good()
    data["anti_rote"] = True  # bool 是 int 子类，必须被排除
    graph, materials = _graph_and_materials()
    result = await run_critic(graph, materials, llm=FakeCriticLLM([data]))
    assert result["scores"]["anti_rote"] == 0.0
    assert any(
        i["rule"] == "C5" and i["code"] == "score_missing" for i in result["issues"]
    )


async def test_inputs_not_mutated():
    graph, materials = _graph_and_materials()
    graph_before = copy.deepcopy(graph)
    materials_before = copy.deepcopy(materials)
    await run_critic(graph, materials, llm=FakeCriticLLM([_all_good()]))
    assert graph == graph_before
    assert materials == materials_before


async def test_llm_failure_falls_to_fallback(monkeypatch):
    monkeypatch.setattr(retry_mod, "RETRY_DELAYS", [0.0, 0.0])
    fake = FakeCriticLLM([LLMAPIError("x"), LLMAPIError("x"), LLMAPIError("x")])
    graph, materials = _graph_and_materials()
    result = await run_critic(graph, materials, llm=fake)
    assert result["passed"] is False
    assert result["fallback_used"] is True
    assert fake.calls == 3
