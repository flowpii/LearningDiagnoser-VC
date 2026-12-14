"""评测脚本的诚实性测试：宁可报「无法计算」，也不报一个好看的假指标。"""
import json
from pathlib import Path

from learningdiagnoser.eval.metrics import (
    Report,
    agreement_rate,
    cohen_kappa,
    evaluate,
    legal_rate,
    to_level,
)

TEMPLATE = Path(__file__).parent / "fixtures" / "eval_runs.template.json"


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


def test_kappa_none_when_one_column_zero_variance():
    """P14 的结构性问题：单列零方差时 p_e ≡ p_o，κ 恒为 0——0 是合法值但无解释力，
    必须报无法计算，否则会被读成「机遇级一致」。"""
    assert cohen_kappa(["high"] * 5, ["high"] * 4 + ["mid"]) is None
    assert cohen_kappa(["high"] * 4 + ["mid"], ["high"] * 5) is None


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


def test_legal_rate_ignores_unmeasured():
    """legal 为 None 表示没跑过：既不算合法也不算非法，不能拉低分母。"""
    records = [
        {"expected_class": "concept_only", "legal": True},
        {"expected_class": "concept_only", "legal": False},
        {"expected_class": "concept_only", "legal": None},
    ]

    assert legal_rate(records) == 0.5
    assert legal_rate([{"expected_class": "concept_only", "legal": None}]) is None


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


# ---------- 模板与「算不出」的程序行为 ----------
def test_template_without_second_annotator_reports_unknown():
    """labels_b 全为 null：κ 与 D1/D3 一致率都必须是 None，文案要说「缺第二标注者」。"""
    report = evaluate(TEMPLATE)

    assert report.kappa == {"D1": None, "D3": None}
    assert report.agreement is None

    text = report.render()
    assert "D1/D3 一致率 无法计算（缺第二标注者）" in text
    assert "κ(D1) 无法计算" in text
    assert "κ(D3) 无法计算" in text
    assert "未通过或数据不足" in text


def test_single_annotator_still_gets_legal_rate():
    """只有一位标注者时，合法率照样可算（rejected 不计入分母）。"""
    report = evaluate(TEMPLATE)

    assert report.n_records == 10
    assert report.n_rejected == 2
    assert report.legal == 1.0          # 8 条非 rejected 全部结构合法
    assert report.agreement is None


def test_same_bucket_everywhere_kappa_is_none_not_one(tmp_path):
    """两位标注者都在同一档时 pe == 1.0，κ 无定义——必须 None，不能报 1.0。"""
    records = [
        {"case_id": "s01", "expected_class": "concept_only", "legal": True,
         "labels_a": {"D1": 5, "D3": "n/a"}, "labels_b": {"D1": 5, "D3": "n/a"}},
        {"case_id": "s02", "expected_class": "concept_only", "legal": True,
         "labels_a": {"D1": 4, "D3": "n/a"}, "labels_b": {"D1": 4, "D3": "n/a"}},
    ]
    path = tmp_path / "eval_runs.json"
    path.write_text(json.dumps(records, ensure_ascii=False), encoding="utf-8")

    report = evaluate(path)

    assert report.kappa["D1"] is None
    assert report.kappa["D1"] != 1.0
    assert report.agreement == 1.0      # 一致率可算（两份标注都在），κ 不可算


def test_zero_variance_column_rendered_distinctly(tmp_path):
    """P14 真实场景：a 列全 high（金标入选门槛 D1≥4 所致），κ 必须报零方差而不是 0.000。"""
    records = [
        {"case_id": f"s0{i}", "expected_class": "concept_only", "legal": True,
         "labels_a": {"D1": 5, "D3": "n/a"}, "labels_b": {"D1": 4, "D3": "n/a"}}
        for i in range(1, 5)
    ] + [{"case_id": "s05", "expected_class": "concept_only", "legal": True,
          "labels_a": {"D1": 5, "D3": "n/a"}, "labels_b": {"D1": 3, "D3": "n/a"}}]
    path = tmp_path / "eval_runs.json"
    path.write_text(json.dumps(records, ensure_ascii=False), encoding="utf-8")

    report = evaluate(path)
    text = report.render()

    assert report.kappa["D1"] is None
    assert report.zero_variance == {"D1", "D3"}   # 夹具里 D3 两列也全是 n/a → 同样零方差
    assert "κ(D1) 无法计算（零方差列，无解释力）" in text
    # 防误导：κ 行不得出现 0.000（合法值但无解释力，与「无法计算」含义不同）
    kappa_lines = [line for line in text.splitlines() if line.startswith("κ")]
    assert kappa_lines == ["κ(D1) 无法计算（零方差列，无解释力）", "κ(D3) 无法计算（零方差列，无解释力）"]
    assert "需在未筛选样本集上另行测量" in text


# ---------- 「算不出」要能指出缺哪几条 ----------
def test_partial_second_annotator_never_yields_metrics(tmp_path):
    """只有一半记录有第二标注者：不得拿子集凑 κ / 一致率，且要点名缺的那条。"""
    records = [
        {"case_id": "s01", "expected_class": "concept_only", "legal": True,
         "labels_a": {"D1": 5, "D3": "n/a"}, "labels_b": {"D1": 4, "D3": "n/a"}},
        {"case_id": "s02", "expected_class": "concept_only", "legal": True,
         "labels_a": {"D1": 3, "D3": "n/a"}, "labels_b": None},
    ]
    path = tmp_path / "eval_runs.json"
    path.write_text(json.dumps(records, ensure_ascii=False), encoding="utf-8")

    report = evaluate(path)

    assert report.agreement is None
    assert report.kappa == {"D1": None, "D3": None}
    assert report.unannotated == ["s02"]
    assert "待补第二标注者：1 条（s02）" in report.render()


def test_template_names_every_missing_annotator():
    """模板里 8 条非 rejected 全缺第二标注者：报告得把数量和样例名字都摆出来。"""
    report = evaluate(TEMPLATE)

    assert len(report.unannotated) == 8
    assert "待补第二标注者：8 条（gold_01、gold_02、gold_03、gold_04、gold_06 等）" in report.render()
