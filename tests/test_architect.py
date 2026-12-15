# tests/test_architect.py
# Architect Agent（LangGraph 图）验证：生成 → 校验 → 修复/降级，全部用注入的 Fake LLM 离线跑。
import pytest

import backend.core.retry as retry_mod
from backend.agents.architect.graph import ARCHITECT_GRAPH, run_architect
from backend.agents.architect.nodes import (
    DepOutput,
    SubModelOutput,
    TargetGraphOutput,
    _to_graph_dict,
)
from backend.core.exceptions import InvalidInputError, LLMAPIError


class FakeStructuredLLM:
    """按顺序吐出预设输出的结构化 LLM 替身；输出可以是 dict / Pydantic / 异常。"""

    def __init__(self, outputs):
        self._outputs = list(outputs)
        self.calls = 0

    async def ainvoke(self, messages):  # noqa: ANN001
        self.calls += 1
        if not self._outputs:
            raise RuntimeError("FakeStructuredLLM: 输出队列耗尽")
        out = self._outputs.pop(0)
        if isinstance(out, Exception):
            raise out
        return out


def _valid_graph() -> dict:
    return {
        "knowledge_class": "concept_only",
        "submodels": [
            {
                "id": "sm1",
                "role": "input_concept",
                "name": "向量召回",
                "model_type": "discriminative",
                "input_space": {"signal": ["查询与文档的向量相似度"], "notes": ""},
                "output_space": {"concept": "向量召回", "negative": ["关键词召回"]},
                "mediators": [],
                "relation_type": None,
                "properties": [],
                "contrast_set": ["关键词召回"],
                "materials_required": ["upper", "positive", "negative", "verify"],
                "mastery": {"level": 0, "evidence": []},
            }
        ],
        "deps": [],
        "entry": ["sm1"],
        "exit": ["sm1"],
        "status": "draft",
    }


def _invalid_graph() -> dict:
    """R2 不通过：负概念为空。"""
    g = _valid_graph()
    g["submodels"][0]["output_space"]["negative"] = []
    return g


def test_graph_has_expected_nodes():
    node_names = set(ARCHITECT_GRAPH.get_graph().nodes.keys())
    assert {"generate", "validate", "repair", "degrade"} <= node_names


async def test_first_try_valid():
    fake = FakeStructuredLLM([_valid_graph()])
    result = await run_architect("向量召回", llm=fake)
    assert result["status"] == "ok"
    assert result["issues"] == []
    assert result["attempt"] == 1
    assert fake.calls == 1


async def test_repair_then_valid():
    fake = FakeStructuredLLM([_invalid_graph(), _valid_graph()])
    result = await run_architect("向量召回", llm=fake)
    assert result["status"] == "ok"
    assert result["attempt"] == 2
    assert fake.calls == 2


async def test_degrade_after_repairs_exhausted():
    fake = FakeStructuredLLM([_invalid_graph(), _invalid_graph(), _invalid_graph()])
    result = await run_architect("向量召回", llm=fake)
    assert result["status"] == "degraded"
    assert result["attempt"] == 3  # 1 次生成 + 2 次修复
    assert fake.calls == 3
    assert result["issues"]  # 残留 Issue 保留
    assert result["graph"]["status"] == "draft"
    assert len(result["graph"]["submodels"]) == 1


async def test_empty_knowledge_raises():
    with pytest.raises(InvalidInputError):
        await run_architect("   ")


async def test_llm_failure_falls_to_fallback(monkeypatch):
    monkeypatch.setattr(retry_mod, "RETRY_DELAYS", [0.0, 0.0])
    fake = FakeStructuredLLM([LLMAPIError("boom"), LLMAPIError("boom"), LLMAPIError("boom")])
    result = await run_architect("向量召回", llm=fake)
    assert result["fallback_used"] is True
    assert result["status"] == "failed"
    assert result["graph"] is None
    assert fake.calls == 3


def test_to_graph_dict_preserves_from_alias():
    model = TargetGraphOutput(
        knowledge_class="relation_with_context",
        submodels=[
            SubModelOutput(
                id="sm1",
                role="input_concept",
                model_type="discriminative",
                materials_required=["upper", "positive", "negative", "verify"],
            )
        ],
        deps=[DepOutput.model_validate({"from": "sm1", "to": "sm3", "kind": "required"})],
        entry=["sm1"],
        exit=["sm3"],
    )
    d = _to_graph_dict(model)
    assert d["deps"][0]["from"] == "sm1"
    assert d["deps"][0]["to"] == "sm3"
