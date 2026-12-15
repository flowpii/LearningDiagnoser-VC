"""第二标注者的格式校验：「填完就能算」这件事本身要有测试。"""
import json
from pathlib import Path

from learningdiagnoser.eval.labels import annotation_status, label_problems

TEMPLATE = Path(__file__).parent / "fixtures" / "eval_runs.template.json"


def test_valid_labels_have_no_problems():
    assert label_problems({"D1": 5, "D2": 3, "D3": "n/a", "D4": 1}) == []


def test_missing_dimension_is_reported():
    problems = label_problems({"D1": 5, "D2": 3, "D4": 1})

    assert problems == ["缺 D3"]


def test_out_of_range_and_wrong_type_are_reported():
    problems = label_problems({"D1": 9, "D2": "5", "D3": True, "D4": "n/a"})

    assert any("D1=9" in p for p in problems)
    assert any("D2='5'" in p for p in problems)
    assert any("D3=True" in p for p in problems)      # bool 不能当 1 分
    assert not any("D4" in p for p in problems)       # n/a 合法


def test_non_dict_labels_are_rejected():
    assert label_problems([]) == ["标注必须是对象"]


def test_template_status_waits_for_all_eight():
    records = json.loads(TEMPLATE.read_text(encoding="utf-8"))

    status = annotation_status(records)

    assert len(status.expected) == 8                  # rejected 的 2 条不要求标注
    assert status.missing == status.expected
    assert status.ready is False
    assert "第二标注者完成度 0/8（缺 8，非法 0）" in status.render()
    assert "还不能计算 κ" in status.render()


def test_ready_once_every_case_is_valid():
    records = [
        {"case_id": "s01", "expected_class": "concept_only",
         "labels_b": {"D1": 5, "D2": 4, "D3": "n/a", "D4": 3}},
        {"case_id": "s02", "expected_class": "rejected", "labels_b": None},
    ]

    status = annotation_status(records)

    assert status.expected == ["s01"]                 # rejected 不进分母
    assert status.ready is True
    assert "可以计算 κ" in status.render()


def test_invalid_labels_block_readiness_with_reason():
    records = [
        {"case_id": "s01", "expected_class": "concept_only",
         "labels_b": {"D1": 5, "D2": 4, "D3": "n/a"}},          # 缺 D4
        {"case_id": "s02", "expected_class": "concept_only", "labels_b": None},
    ]

    status = annotation_status(records)

    assert status.ready is False
    assert status.invalid == {"s01": ["缺 D4"]}
    assert status.missing == ["s02"]
    assert "非法：s01 -> 缺 D4" in status.render()
