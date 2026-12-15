"""sample_m0.summarize 的诚实性测试：分母只算测过的，失败要能归因到 R 规则。"""
from typing import Any

from learningdiagnoser.schema.issue import Issue
from scripts.sample_m0 import summarize


def never_legal(_graph: dict[str, Any]) -> list[Issue]:
    return [Issue("R2", "negative_empty", "/submodels/0/output_space/negative", "判别模型必须有负概念")]


def all_legal(_graph: dict[str, Any]) -> list[Issue]:
    return []


def rec(case_id: str, expected: str = "concept_only") -> dict[str, Any]:
    return {"case_id": case_id, "expected_class": expected}


def test_rate_counts_only_measured():
    graphs = {"gold_01": {"submodels": []}, "gold_02": None}
    text = summarize([rec("gold_01"), rec("gold_02"), rec("gold_03")], graphs, validate=all_legal)

    assert "结构合法率 1/1 = 100.00%" in text
    assert "未测：gold_02、gold_03" in text


def test_failures_carry_rule_evidence():
    graphs = {"gold_01": {"submodels": []}, "gold_02": {"submodels": []}}
    text = summarize([rec("gold_01"), rec("gold_02")], graphs, validate=never_legal)

    assert "结构合法率 0/2 = 0.00%" in text
    assert "gold_01: R2:negative_empty" in text


def test_rejected_never_enters_denominator():
    graphs = {"gold_08": None, "gold_01": {"submodels": []}}
    text = summarize(
        [rec("gold_01"), rec("gold_08", "rejected"), rec("extra_memory_options", "rejected")],
        graphs, validate=never_legal)

    assert "样本 3 条（rejected 2）" in text
    assert "结构合法率 0/1 = 0.00%" in text


def test_no_measured_sample_says_so():
    text = summarize([rec("gold_01")], {"gold_01": None}, validate=all_legal)

    assert "结构合法率 0/0（无可统计样本）" in text
