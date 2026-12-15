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
    normalize_concept_only_graph,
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


# ── G2：concept_only 一致性约束 ────────────────────────────────
def _disc(sid: str, role: str, concept: str) -> dict:
    return {
        "id": sid,
        "role": role,
        "name": concept,
        "model_type": "discriminative",
        "input_space": {"signal": ["识别信号"], "notes": ""},
        "output_space": {"concept": concept, "negative": [concept + "反例"]},
        "mediators": [],
        "relation_type": None,
        "properties": [],
        "contrast_set": [concept + "反例"],
        "materials_required": ["upper", "positive", "negative", "verify"],
    }


def _rel(sid: str) -> dict:
    return {
        "id": sid,
        "role": "relation",
        "name": "联结关系",
        "model_type": "associative",
        "input_space": {"signal": ["关系信号"], "notes": ""},
        "output_space": {"concept": "联结关系", "negative": []},
        "mediators": [],
        "relation_type": "positive",
        "properties": [],
        "contrast_set": [],
        "materials_required": ["upper", "lower", "factor", "relation", "verify"],
    }


async def test_concept_only_deps_and_entry_exit_normalized():
    raw = {
        "knowledge_class": "concept_only",
        "submodels": [_disc("sm1", "input_concept", "和差法则"), _disc("sm2", "output_concept", "积法则")],
        "deps": [{"from": "sm1", "to": "sm2", "kind": "required"}],
        "entry": ["sm1"],
        "exit": ["sm2"],
        "status": "draft",
    }
    fake = FakeStructuredLLM([raw])
    result = await run_architect("求导法则", llm=fake)
    assert result["status"] == "ok"
    assert result["issues"] == []
    assert result["attempt"] == 1
    assert fake.calls == 1
    graph = result["graph"]
    assert graph["deps"] == []
    assert graph["entry"] == ["sm1", "sm2"]
    assert graph["exit"] == ["sm1", "sm2"]


async def test_concept_only_drops_relation_submodels():
    raw = {
        "knowledge_class": "concept_only",
        "submodels": [
            _disc("sm1", "input_concept", "和差法则"),
            _disc("sm2", "output_concept", "积法则"),
            _rel("sm3"),
        ],
        "deps": [
            {"from": "sm1", "to": "sm3", "kind": "required"},
            {"from": "sm2", "to": "sm3", "kind": "required"},
        ],
        "entry": ["sm1", "sm2"],
        "exit": ["sm3"],
        "status": "draft",
    }
    fake = FakeStructuredLLM([raw])
    result = await run_architect("求导法则", llm=fake)
    assert result["status"] == "ok"
    graph = result["graph"]
    assert [s["id"] for s in graph["submodels"]] == ["sm1", "sm2"]
    assert graph["deps"] == []
    assert graph["entry"] == graph["exit"] == ["sm1", "sm2"]


def test_normalize_relation_with_context_untouched():
    raw = {
        "knowledge_class": "relation_with_context",
        "submodels": [_disc("sm1", "input_concept", "A"), _disc("sm2", "output_concept", "B"), _rel("sm3")],
        "deps": [{"from": "sm1", "to": "sm3", "kind": "required"}],
        "entry": ["sm1", "sm2"],
        "exit": ["sm3"],
        "status": "draft",
    }
    assert normalize_concept_only_graph(raw) == raw


def test_normalize_concept_only_no_discriminative_unchanged():
    raw = {
        "knowledge_class": "concept_only",
        "submodels": [_rel("sm3")],
        "deps": [],
        "entry": ["sm3"],
        "exit": ["sm3"],
    }
    assert normalize_concept_only_graph(raw) == raw


def test_prompt_has_concept_only_constraint():
    from backend.agents.architect.prompts import SYSTEM_PROMPT

    assert "deps 必须为空数组" in SYSTEM_PROMPT
    assert "entry 与 exit 必须都等于全部子模型 id 的集合" in SYSTEM_PROMPT


# ── G3：降级后重跑校验覆盖 rule_issues ───────────────────────────
async def test_degrade_revalidates_clean_issues():
    """R6 子模型过多（8 个）降级为 3 个后图已合法 → issues 应为空，不再保留过期 Issue。"""
    extras = [_disc(f"ex{i}", "input_concept", f"补充{i}") for i in range(1, 6)]
    raw = {
        "knowledge_class": "relation_with_context",
        "submodels": [
            _disc("sm_in", "input_concept", "条件"),
            _disc("sm_out", "output_concept", "结果"),
            _rel("sm_rel"),
            *extras,
        ],
        "deps": [
            {"from": "sm_in", "to": "sm_rel", "kind": "required"},
            {"from": "sm_out", "to": "sm_rel", "kind": "required"},
        ],
        "entry": ["sm_in", "sm_out", *[s["id"] for s in extras]],
        "exit": ["sm_rel", *[s["id"] for s in extras]],
        "status": "draft",
    }
    fake = FakeStructuredLLM([raw, raw, raw])
    result = await run_architect("求导法则", llm=fake)
    assert result["status"] == "degraded"
    assert result["attempt"] == 3
    assert [s["id"] for s in result["graph"]["submodels"]] == ["sm_in", "sm_out", "sm_rel"]
    assert result["issues"] == []
    assert any("R6" in w for w in result["warnings"])


async def test_degrade_revalidation_keeps_real_remaining_issues():
    """降级后图仍不合法（R2 负概念为空）→ issues 保留降级后的真实问题。"""
    fake = FakeStructuredLLM([_invalid_graph(), _invalid_graph(), _invalid_graph()])
    result = await run_architect("向量召回", llm=fake)
    assert result["status"] == "degraded"
    assert result["issues"]
    assert [i["code"] for i in result["issues"]] == ["negative_empty"]
