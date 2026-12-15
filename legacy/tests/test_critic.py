"""Critic 六维评审骨架：六维各一条反例 + 一条全过 + 一条「不改输入」。"""
import copy
import json

import pytest

from learningdiagnoser.agents.critic import DIMENSION_KEYS, Critic, CriticReport
from learningdiagnoser.core.llm import FakeLlm
from learningdiagnoser.schema.material import Material

GRAPH = {
    "knowledge_class": "relation_with_context",
    "submodels": [
        {"id": "sm1", "role": "input_concept", "model_type": "discriminative",
         "materials_required": ["upper", "positive", "negative", "contrast", "verify"]},
    ],
}

CAUSAL = {"cause": "两路合并后统一排序", "effect": "归入 Hybrid 召回"}


def materials() -> list[Material]:
    return [
        Material("mat_sm1_upper_1", "sm1", "upper", "判据",
                 "若并行两路召回且合并后统一排序，属 Hybrid 召回"),
        Material("mat_sm1_positive_1", "sm1", "positive", "正例",
                 "现象 a 是 Hybrid 召回", causal=CAUSAL),
        Material("mat_sm1_contrast_1", "sm1", "contrast", "对比例组",
                 "长尾查询下的两路对比", causal=CAUSAL,
                 align={"lower_refs": ["mat_sm1_positive_1", "mat_sm1_negative_1"]}),
        Material("mat_sm1_verify_1", "sm1", "verify", "未见场景",
                 "新场景：已有三路召回，再增加一路会怎样"),
    ]


def scores(**overrides: float) -> str:
    """把 FakeLlm 的评审结果做成 payload：默认六维全部 4 分。"""
    base: dict[str, float] = {key: 4.0 for key in DIMENSION_KEYS}
    base.update(overrides)
    return json.dumps({"scores": base}, ensure_ascii=False)


async def review(payload: str) -> CriticReport:
    return await Critic(FakeLlm([payload])).review(GRAPH, materials())


@pytest.mark.parametrize(("dimension", "rule"), [
    ("alignment", "C1"),
    ("causal", "C2"),
    ("contrast", "C3"),
    ("abstraction", "C4"),
    ("anti_rote", "C5"),
    ("verify_unseen", "C6"),
])
@pytest.mark.asyncio
async def test_each_dimension_failure_hits_its_rule(dimension: str, rule: str):
    report = await review(scores(**{dimension: 2.0}))

    assert [i.rule for i in report.issues] == [rule]
    assert report.issues[0].code == "below_threshold"
    assert report.issues[0].path == f"/scores/{dimension}"
    assert report.passed is False


@pytest.mark.asyncio
async def test_all_dimensions_above_threshold_passes():
    report = await review(scores())

    assert report.issues == []
    assert report.passed is True
    assert set(report.scores) == set(DIMENSION_KEYS)
    assert all(score >= 3.0 for score in report.scores.values())


@pytest.mark.asyncio
async def test_review_does_not_mutate_inputs():
    graph = copy.deepcopy(GRAPH)
    given = materials()
    graph_snapshot = copy.deepcopy(graph)
    materials_snapshot = copy.deepcopy(given)

    await Critic(FakeLlm([scores()])).review(graph, given)

    assert given == materials_snapshot          # 深比较：材料一字未改
    assert graph == graph_snapshot
