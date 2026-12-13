"""评测脚本的诚实性测试：宁可报「无法计算」，也不报一个好看的假指标。"""
import json

from m0.eval.metrics import (
    Report,
    agreement_rate,
    cohen_kappa,
    evaluate,
    legal_rate,
    to_level,
)


def test_to_level_buckets():
    assert to_level(None) == "na"
    assert to_level("n/a") == "na"
    assert to_level(1) == "low"
    assert to_level(3) == "mid"
    assert to_level(5) == "high"


def test_kappa_perfect_agreement():
    a = ["high", "low", "mid", "high"]
    assert cohen_kappa(a, list(a)) == 1.0


def test_kappa_is_none_when_everything_in_one_bucket():
    """全部同一档时 κ 数学上无定义，报 1.0 就是造假。"""
    assert cohen_kappa(["high"] * 5, ["high"] * 5) is None


def test_kappa_rejects_length_mismatch():
    assert cohen_kappa(["high"], ["high", "low"]) is None


def test_legal_rate_excludes_rejected():
    records = [
        {"expected_class": "concept_only", "legal": True},
        {"expected_class": "concept_only", "legal": False},
        {"expected_class": "rejected", "legal": False},
    ]
    assert legal_rate(records) == 0.5


def test_legal_rate_none_when_only_rejected():
    assert legal_rate([{"expected_class": "rejected"}]) is None


def test_agreement_counts_paired_na_as_agreement():
    records = [{
        "labels_a": {"D1": 5, "D3": "n/a"},
        "labels_b": {"D1": 4, "D3": "n/a"},
    }]
    assert agreement_rate(records) == 1.0


def test_agreement_needs_second_annotator():
    assert agreement_rate([{"labels_a": {"D1": 5}}]) is None


def test_report_passed_thresholds():
    ok = Report(20, 2, legal=0.95, agreement=0.8, kappa={"D1": 0.6, "D3": 0.7})
    assert ok.passed()
    weak = Report(20, 2, legal=0.94, agreement=0.9, kappa={"D1": 0.9, "D3": 0.9})
    assert not weak.passed()


def test_report_render_says_unknown_when_missing(tmp_path):
    path = tmp_path / "eval_runs.json"
    path.write_text(json.dumps([
        {"case_id": "s01", "expected_class": "concept_only", "legal": True,
         "labels_a": {"D1": 5, "D2": 5, "D3": "n/a", "D4": 5}},
        {"case_id": "s02", "expected_class": "rejected", "legal": False},
    ], ensure_ascii=False), encoding="utf-8")

    report = evaluate(path)
    text = report.render()

    assert report.n_records == 2 and report.n_rejected == 1
    assert report.legal == 1.0
    assert report.agreement is None and report.kappa["D1"] is None
    assert "无法计算（缺第二标注者）" in text
    assert "未通过或数据不足" in text
