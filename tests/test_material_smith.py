# tests/test_material_smith.py
# MaterialSmith Agent（LangGraph 图）验证：槽位规划、两阶段 fan-out、模板兜底、三层兜底。
import json

import pytest

import backend.core.retry as retry_mod
from backend.agents.material_smith.graph import MATERIAL_SMITH_GRAPH, run_material_smith
from backend.agents.material_smith.nodes import plan_slots
from backend.core.exceptions import InvalidInputError, LLMAPIError
from backend.rules.material_rules import RELATION_KEYWORDS


def _simple_graph() -> dict:
    return {
        "knowledge_class": "concept_only",
        "submodels": [
            {
                "id": "sm1",
                "role": "input_concept",
                "name": "向量召回",
                "model_type": "discriminative",
                "output_space": {"concept": "向量召回", "negative": ["关键词召回"]},
                "contrast_set": ["关键词召回"],
                "materials_required": ["upper", "positive", "negative", "verify"],
            }
        ],
        "deps": [],
        "entry": ["sm1"],
        "exit": ["sm1"],
    }


class FakeMaterialLLM:
    """按 prompt 中的槽位类型造合法材料；bad_types 里的类型一律给坏输出。"""

    def __init__(self, *, bad_types: set[str] | None = None, record: list | None = None):
        self.bad_types = bad_types or set()
        self.calls = 0
        self.record = record if record is not None else []

    async def ainvoke(self, messages):  # noqa: ANN001
        self.calls += 1
        payload = json.loads(messages[1]["content"])
        self.record.append(payload)
        slot = payload["slot"]
        sub = payload["submodel"]
        mtype = slot["type"]
        if mtype in self.bad_types:
            return {"title": "bad", "content": "什么都不对", "align": {}, "causal": None}
        space = sub.get("output_space") or {}
        concept = space.get("concept") or "概念"
        negative = (space.get("negative") or ["其他"])[0]
        rt = sub.get("relation_type") or "positive"
        if mtype == "positive":
            return {
                "title": "正例",
                "content": f"场景中出现了 {concept} 的典型表现",
                "align": {},
                "causal": {"cause": "c", "effect": "e"},
            }
        if mtype == "negative":
            return {
                "title": "负例",
                "content": f"该现象 {negative} 不是 {concept}",
                "align": {},
                "causal": {"cause": "c", "effect": "e"},
            }
        if mtype == "contrast":
            return {
                "title": "对比",
                "content": f"{concept} 的对比例子",
                "align": {"lower_refs": ["例A", "例B"]},
                "causal": {"cause": "c", "effect": "e"},
            }
        if mtype == "lower":
            return {
                "title": "下料",
                "content": f"{concept} 的下料例子",
                "align": {},
                "causal": {"cause": "c", "effect": "e"},
            }
        if mtype == "relation":
            kw = RELATION_KEYWORDS.get(rt, ("正相关",))[0]
            return {
                "title": "关系",
                "content": f"{concept} 呈{kw}关系",
                "align": {},
                "causal": {"cause": "c", "effect": "e"},
                "relation_type": rt,
            }
        if mtype == "factor":
            return {
                "title": "因素",
                "content": f"{concept} 的因素材料",
                "align": {},
                "causal": {"cause": "c", "effect": "e"},
                "variables": sub.get("mediators") or [],
            }
        if mtype == "verify":
            return {
                "title": "验证",
                "content": f"请判断未见的场景 X 是否属于 {concept}",
                "align": {},
                "causal": {"cause": "c", "effect": "e"},
            }
        return {
            "title": mtype,
            "content": f"{concept} 的 {mtype} 材料",
            "align": {},
            "causal": {"cause": "c", "effect": "e"},
        }


def test_plan_slots_min_count():
    slots = plan_slots(_simple_graph())
    counts: dict[str, int] = {}
    for s in slots:
        counts[s["type"]] = counts.get(s["type"], 0) + 1
    assert counts == {"upper": 1, "positive": 3, "negative": 2, "verify": 1}
    assert all(s["material_id"].startswith("mat_sm1_") for s in slots)


def test_graph_has_expected_nodes():
    names = set(MATERIAL_SMITH_GRAPH.get_graph().nodes.keys())
    assert {"plan", "generate_explain", "generate_verify", "validate"} <= names


async def test_all_generated_ok():
    fake = FakeMaterialLLM()
    result = await run_material_smith(_simple_graph(), llm=fake)
    assert result["status"] == "ok"
    assert result["issues"] == []
    assert result["degraded_count"] == 0
    assert result["slot_count"] == 7
    assert len(result["materials"]) == 7
    assert all(m["source"] == "generated" for m in result["materials"])
    types = [m["type"] for m in result["materials"]]
    assert types.count("positive") == 3
    assert types.count("negative") == 2
    assert types.count("verify") == 1


async def test_bad_slot_falls_to_template():
    fake = FakeMaterialLLM(bad_types={"positive"})
    result = await run_material_smith(_simple_graph(), llm=fake)
    # 三个 positive 槽位都落模板，其余槽位不受影响
    bad = [m for m in result["materials"] if m["type"] == "positive"]
    assert len(bad) == 3
    assert all(m["source"] == "template" for m in bad)
    others = [m for m in result["materials"] if m["type"] != "positive"]
    assert all(m["source"] == "generated" for m in others)
    assert result["degraded_count"] == 3
    assert result["issues"] == []  # 模板本身结构合法


async def test_verify_stage_sees_existing_materials():
    record: list = []
    fake = FakeMaterialLLM(record=record)
    await run_material_smith(_simple_graph(), llm=fake)
    verify_calls = [p for p in record if p["slot"]["type"] == "verify"]
    assert len(verify_calls) == 1
    assert "existing_materials_summary" in verify_calls[0]
    assert len(verify_calls[0]["existing_materials_summary"]) > 0


async def test_llm_failure_falls_to_fallback(monkeypatch):
    monkeypatch.setattr(retry_mod, "RETRY_DELAYS", [0.0, 0.0])

    class FailLLM:
        calls = 0

        async def ainvoke(self, messages):  # noqa: ANN001
            FailLLM.calls += 1
            raise LLMAPIError("boom")

    result = await run_material_smith(_simple_graph(), llm=FailLLM())
    assert result["fallback_used"] is True
    assert result["materials"] == []
    # 每次尝试内部按槽位并行调用，至少跑满 3 次尝试
    assert FailLLM.calls >= 3


async def test_invalid_graph_raises():
    with pytest.raises(InvalidInputError):
        await run_material_smith({})
