"""只测编排逻辑：切分、并发上限、重写次数、兜底、阶段二依赖。"""
import json

import pytest

from learningdiagnoser.agents import material_smith as ms
from learningdiagnoser.agents.critic import DIMENSION_KEYS, Critic
from learningdiagnoser.agents.material_smith import (
    Material,
    MaterialSmith,
    plan_explain_shards,
    plan_verify_shards,
)
from learningdiagnoser.core.config import settings
from learningdiagnoser.core.exceptions import RetryableLlmError
from learningdiagnoser.core.llm import FakeLlm

GRAPH = {
    "knowledge_class": "relation_with_context",
    "submodels": [
        {"id": "sm1", "role": "input_concept", "model_type": "discriminative",
         "materials_required": ["upper", "positive", "negative", "contrast", "verify"]},
        {"id": "sm3", "role": "relation", "model_type": "associative", "mediators": ["topK"],
         "materials_required": ["upper", "factor", "relation", "verify"]},
    ],
}


def silence_rules(monkeypatch) -> None:
    """编排测试不受语义规则影响：单条与整组规则一起置空。"""
    monkeypatch.setattr(ms, "validate_material", lambda g, m: [])
    monkeypatch.setattr(ms, "validate_materials", lambda g, mats: [])


def test_explain_shards_exclude_verify():
    shards = plan_explain_shards(GRAPH)
    assert all(s.type != "verify" for s in shards)
    assert len(shards) == 10      # sm1: 1+3+2+1 ; sm3: 1+1+1


def test_verify_shards_are_second_stage_only():
    assert {s.submodel_id for s in plan_verify_shards(GRAPH)} == {"sm1", "sm3"}


@pytest.mark.asyncio
async def test_concurrency_is_capped(monkeypatch):
    silence_rules(monkeypatch)
    fake = FakeLlm()
    smith = MaterialSmith(fake)
    result = await smith.build(GRAPH, {})
    assert fake.peak <= settings.max_concurrency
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
    verify_calls = [c for c in fake.calls if c.get("material_type") == "verify"]
    assert verify_calls
    assert all("existing_examples" in c for c in verify_calls)
    assert all("instruction" in c for c in verify_calls)


@pytest.mark.asyncio
async def test_one_shard_failure_does_not_kill_batch(monkeypatch):
    silence_rules(monkeypatch)
    fake = FakeLlm(fail_on={"sm3/factor"})
    result = await MaterialSmith(fake).build(GRAPH, {})
    assert len(result.materials) == 11     # 12 槽位 - 1 失败
    assert any("sm3/factor" in d for d in result.degraded)


@pytest.mark.asyncio
async def test_set_level_gaps_are_reported_not_silently_passed(monkeypatch):
    """只跑单片规则时，整组缺口会被静默放行；整组规则必须在 build 里补一次。"""
    monkeypatch.setattr(ms, "validate_material", lambda g, m: [])
    graph = {"knowledge_class": "concept_only", "submodels": [
        {"id": "sm1", "role": "input_concept", "model_type": "discriminative",
         "output_space": {"concept": "Hybrid 召回", "negative": ["单路向量召回"]},
         "materials_required": ["positive", "verify"]},
    ]}
    result = await MaterialSmith(FakeLlm()).build(graph, {})

    assert result.ok                          # 每片都合法
    assert not result.fully_valid             # 但整套缺负例（M2 要求 ≥ 2）
    assert "negative_too_few" in {i.code for i in result.issues}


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


# ---------- 槽位拆分：凑满 M2 的正例 3 / 负例 2 ----------
def test_discriminative_model_expands_into_m2_slots():
    shards = plan_explain_shards(GRAPH)

    positives = [s for s in shards if s.submodel_id == "sm1" and s.type == "positive"]
    negatives = [s for s in shards if s.submodel_id == "sm1" and s.type == "negative"]

    assert len(positives) == 3 and len(negatives) == 2
    assert [s.slot for s in positives] == [0, 1, 2]
    assert [s.material_id for s in positives] == [
        "mat_sm1_positive_1", "mat_sm1_positive_2", "mat_sm1_positive_3",
    ]
    # 不在 MIN_COUNT 里的类型默认 1 槽（两个子模型各一条 upper）
    assert len([s for s in shards if s.type == "upper"]) == 2


@pytest.mark.asyncio
async def test_fully_valid_when_every_slot_is_generated(monkeypatch):
    silence_rules(monkeypatch)

    result = await MaterialSmith(FakeLlm()).build(GRAPH, {})

    assert len(result.expected_slots) == 12          # 10 explain + 2 verify
    assert result.missing_slots == []
    assert all(m.source == "generated" for m in result.materials)
    assert result.fully_valid is True


@pytest.mark.asyncio
async def test_bad_slot_falls_back_to_template_without_touching_others(monkeypatch):
    """单槽位连续重写仍不合法 → 只该槽位落 template，其余槽位照常产出。"""
    def only_second_positive_is_bad(graph, material):
        if material.material_id == "mat_sm1_positive_2":
            return [ms.Issue("M5", "causal_missing", "/causal", "缺因果")]
        return []

    monkeypatch.setattr(ms, "validate_material", only_second_positive_is_bad)
    monkeypatch.setattr(ms, "validate_materials", lambda g, mats: [])

    result = await MaterialSmith(FakeLlm()).build(GRAPH, {})

    templates = [m for m in result.materials if m.source == "template"]
    assert [m.material_id for m in templates] == ["tpl_sm1_positive_2"]
    assert result.missing_slots == ["mat_sm1_positive_2"]
    assert result.fully_valid is False
    assert len([m for m in result.materials if m.source == "generated"]) == 11


# ---------- Critic 接入：结构全过不等于可以交付 ----------
@pytest.mark.asyncio
async def test_critic_is_wired_and_blocks_fully_valid(monkeypatch):
    """单维低分的评审必须能把整套从「fully_valid」拉下来，而 M 规则依旧全过。"""
    silence_rules(monkeypatch)
    failing = Critic(FakeLlm(review_scores={"alignment": 2.0}))

    result = await MaterialSmith(FakeLlm(), critic=failing).build(GRAPH, {})

    assert result.issues == []                                    # M1–M8 全过
    assert result.missing_slots == []
    assert result.critic is not None and result.critic.passed is False
    assert [i.rule for i in result.critic.issues] == ["C1"]
    assert result.fully_valid is False


@pytest.mark.asyncio
async def test_critic_scores_are_part_of_the_result(monkeypatch):
    """默认评审走同一个 client：六维全过时 fully_valid 仍为 True，且分数六键齐备。"""
    silence_rules(monkeypatch)

    result = await MaterialSmith(FakeLlm()).build(GRAPH, {})

    assert result.critic is not None
    assert set(result.critic.scores) == set(DIMENSION_KEYS)
    assert result.critic.passed is True
    assert result.fully_valid is True


@pytest.mark.asyncio
async def test_transient_rate_limit_is_retried_at_shard_level(monkeypatch):
    """分片撞到 429 应该原地重发，而不是直接把该槽位降级成模板。"""
    silence_rules(monkeypatch)
    fake = FakeLlm()
    real = fake.complete_json
    failures = {"left": 1}

    async def flaky(*, system: str, user: str, schema_hint: str) -> str:
        if failures["left"] > 0:
            failures["left"] -= 1
            raise RetryableLlmError("DeepSeek 返回 HTTP 429（可重试）")
        return await real(system=system, user=user, schema_hint=schema_hint)

    monkeypatch.setattr(fake, "complete_json", flaky)

    result = await MaterialSmith(fake).build(GRAPH, {})

    assert result.degraded == []                    # 没有槽位落模板
    assert result.missing_slots == []
    assert failures["left"] == 0                    # 重发确实发生了一次
