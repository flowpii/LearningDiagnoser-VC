"""只测编排逻辑：切分、并发上限、重写次数、兜底、阶段二依赖。"""
import asyncio
import json

import pytest

from m0 import material_smith as ms
from m0.material_smith import Material, MaterialSmith, plan_explain_shards, plan_verify_shards

GRAPH = {
    "knowledge_class": "relation_with_context",
    "submodels": [
        {"id": "sm1", "role": "input_concept", "model_type": "discriminative",
         "materials_required": ["upper", "positive", "negative", "contrast", "verify"]},
        {"id": "sm3", "role": "relation", "model_type": "associative", "mediators": ["topK"],
         "materials_required": ["upper", "factor", "relation", "verify"]},
    ],
}


def payload(submodel_id: str, type_: str) -> str:
    return json.dumps({
        "material_id": f"mat_{submodel_id}_{type_}",
        "submodel_id": submodel_id,
        "type": type_,
        "title": f"{submodel_id}-{type_}",
        "content": "内容",
        "align": {"upper_ref": "", "lower_refs": []},
        "causal": {"cause": "c", "effect": "e"},
    })


class FakeLlm:
    def __init__(self, *, fail_on=None):
        self.inflight = 0
        self.peak = 0
        self.calls: list[dict] = []
        self.fail_on = fail_on or set()

    async def complete_json(self, *, system, user, schema_hint):
        self.inflight += 1
        self.peak = max(self.peak, self.inflight)
        body = json.loads(user)
        self.calls.append(body)
        try:
            await asyncio.sleep(0.01)
            shard = f"{body['submodel']['id']}/{body['material_type']}"
            if shard in self.fail_on:
                raise RuntimeError("模型超时")
            return payload(body["submodel"]["id"], body["material_type"])
        finally:
            self.inflight -= 1


def silence_rules(monkeypatch) -> None:
    """编排测试不受语义规则影响：单条与整组规则一起置空。"""
    monkeypatch.setattr(ms, "validate_material", lambda g, m: [])
    monkeypatch.setattr(ms, "validate_materials", lambda g, mats: [])


def test_explain_shards_exclude_verify():
    shards = plan_explain_shards(GRAPH)
    assert all(s.type != "verify" for s in shards)
    assert len(shards) == 7


def test_verify_shards_are_second_stage_only():
    assert {s.submodel_id for s in plan_verify_shards(GRAPH)} == {"sm1", "sm3"}


@pytest.mark.asyncio
async def test_concurrency_is_capped(monkeypatch):
    silence_rules(monkeypatch)
    fake = FakeLlm()
    smith = MaterialSmith(fake)
    result = await smith.build(GRAPH, {})
    assert fake.peak <= ms.MAX_CONCURRENCY
    assert result.ok and result.fully_valid


@pytest.mark.asyncio
async def test_rewrite_injects_previous_errors(monkeypatch):
    """重写时必须把上一轮 Issue 回灌，否则重写只是一次重掷骰子。"""
    calls = {"n": 0}

    def flaky(graph, material):
        calls["n"] += 1
        return [] if calls["n"] > 1 else [ms.Issue("M5", "causal_missing", "/causal", "缺因果")]

    monkeypatch.setattr(ms, "validate_material", flaky)
    monkeypatch.setattr(ms, "validate_materials", lambda g, mats: [])
    fake = FakeLlm()

    result = await MaterialSmith(fake).build(GRAPH, {})

    assert result.ok
    retried = [c for c in fake.calls if "previous_errors" in c]
    assert len(retried) == 1
    assert retried[0]["previous_errors"][0]["rule"] == "M5"
    assert set(retried[0]["previous_errors"][0]) == {"rule", "code", "path", "message"}


@pytest.mark.asyncio
async def test_template_fallback_after_two_rewrites(monkeypatch):
    monkeypatch.setattr(
        ms, "validate_material",
        lambda g, m: [ms.Issue("M5", "causal_missing", "/causal", "缺因果")],
    )
    monkeypatch.setattr(ms, "validate_materials", lambda g, mats: [])
    result = await MaterialSmith(FakeLlm()).build(GRAPH, {})

    assert not result.ok
    assert all(m.source == "template" for m in result.materials)
    assert len(result.degraded) == len(result.materials)


@pytest.mark.asyncio
async def test_verify_prompt_carries_existing_titles(monkeypatch):
    silence_rules(monkeypatch)
    fake = FakeLlm()
    await MaterialSmith(fake).build(GRAPH, {})
    verify_calls = [c for c in fake.calls if c["material_type"] == "verify"]
    assert verify_calls
    assert all("existing_examples" in c for c in verify_calls)
    assert all("instruction" in c for c in verify_calls)


@pytest.mark.asyncio
async def test_one_shard_failure_does_not_kill_batch(monkeypatch):
    silence_rules(monkeypatch)
    fake = FakeLlm(fail_on={"sm3/factor"})
    result = await MaterialSmith(fake).build(GRAPH, {})
    assert len(result.materials) == 8      # 9 片 - 1 失败
    assert any("sm3/factor" in d for d in result.degraded)


@pytest.mark.asyncio
async def test_set_level_gaps_are_reported_not_silently_passed(monkeypatch):
    """只跑单条规则时，整套缺正例会被静默放行；整组规则必须在 build 里补一次。"""
    monkeypatch.setattr(ms, "validate_material", lambda g, m: [])
    graph = {"knowledge_class": "concept_only", "submodels": [
        {"id": "sm1", "role": "input_concept", "model_type": "discriminative",
         "output_space": {"concept": "Hybrid 召回", "negative": ["单路向量召回"]},
         "materials_required": ["positive", "verify"]},
    ]}
    result = await MaterialSmith(FakeLlm()).build(graph, {})

    assert result.ok                          # 每片都合法
    assert not result.fully_valid             # 但整套缺正例数量
    assert "positive_too_few" in {i.code for i in result.issues}


def test_summarize_only_titles():
    materials = [
        Material("m1", "sm1", "positive", "正例A", "很长的正文" * 50),
        Material("m2", "sm1", "negative", "负例B", "很长的正文" * 50),
    ]
    hints = ms.summarize_for_verify(materials)
    assert hints == {"sm1": ["positive:正例A", "negative:负例B"]}


def test_unknown_payload_keys_are_dropped():
    """模型多给一个键不该让整片崩成异常：schema 外的字段直接丢弃。"""
    raw = json.dumps({
        "material_id": "m", "submodel_id": "sm1", "type": "factor",
        "title": "t", "content": "c", "variables": ["topK"], "extra_note": "多余",
    })
    material = ms.parse_material(raw)
    assert material.variables == ["topK"]
    assert not hasattr(material, "extra_note")
