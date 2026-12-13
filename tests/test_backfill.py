"""回填的诚实性测试：没跑过 ≠ 不合法，跑过就必须按规则实算。"""
import copy
import json
from pathlib import Path
from typing import Any

from learningdiagnoser.eval.backfill import backfill, load_graph
from learningdiagnoser.schema.issue import Issue

GRAPH = {"knowledge_class": "concept_only", "submodels": [
    {"id": "sm1", "role": "input_concept", "model_type": "discriminative",
     "output_space": {"concept": "Hybrid 召回", "negative": ["单路向量召回"]},
     "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"]},
]}


def all_legal(_graph: dict[str, Any]) -> list[Issue]:
    return []


def never_legal(_graph: dict[str, Any]) -> list[Issue]:
    return [Issue("R2", "negative_empty", "/submodels/0/output_space/negative", "判别模型必须有负概念")]


def make_runs(tmp_path: Path, case_id: str, graph: dict[str, Any] | None = None) -> Path:
    target = tmp_path / "runs" / case_id
    target.mkdir(parents=True)
    (target / "graph.json").write_text(json.dumps(graph or GRAPH, ensure_ascii=False), encoding="utf-8")
    return tmp_path / "runs"


def record(case_id: str, **extra: Any) -> dict[str, Any]:
    base = {"case_id": case_id, "expected_class": "concept_only", "architect_graph": None,
            "rule_issues": [], "legal": True, "labels_a": {"D1": 5}, "labels_b": None}
    base.update(extra)
    return base


def test_fills_graph_and_computes_legal(tmp_path):
    runs = make_runs(tmp_path, "gold_01")

    result = backfill([record("gold_01")], runs, validate=all_legal)

    assert result.filled == ["gold_01"]
    assert result.n_legal == 1
    assert result.legal_rate == 1.0
    filled = result.records[0]
    assert filled["architect_graph"] == GRAPH
    assert filled["rule_issues"] == []
    assert filled["legal"] is True


def test_illegal_run_records_issue_evidence(tmp_path):
    """legal 必须是校验器算出来的，并且把四条证据一起落下，方便归因到具体 R 规则。"""
    runs = make_runs(tmp_path, "gold_02")

    result = backfill([record("gold_02")], runs, validate=never_legal)

    assert result.legal_rate == 0.0
    filled = result.records[0]
    assert filled["legal"] is False
    assert filled["rule_issues"] == [{
        "rule": "R2", "code": "negative_empty",
        "path": "/submodels/0/output_space/negative", "message": "判别模型必须有负概念",
    }]


def test_unmeasured_case_stays_null_not_false(tmp_path):
    """没跑过的样本如果把 legal 写成 False，合法率会被凭空拉低。"""
    runs = make_runs(tmp_path, "gold_01")

    result = backfill([record("gold_01"), record("gold_03")], runs, validate=all_legal)

    assert result.unmeasured == ["gold_03"]
    unmeasured = result.records[1]
    assert unmeasured["architect_graph"] is None
    assert unmeasured["legal"] is None
    assert result.legal_rate == 1.0        # 分母只算测过的 1 条


def test_rejected_cases_are_skipped(tmp_path):
    runs = make_runs(tmp_path, "gold_08")

    result = backfill([record("gold_08", expected_class="rejected", legal=False)],
                      runs, validate=all_legal)

    assert result.skipped_rejected == ["gold_08"]
    assert result.filled == []
    assert result.records[0]["legal"] is False      # rejected 的 legal 语义由人工定义，不回填


def test_backfill_does_not_mutate_input(tmp_path):
    runs = make_runs(tmp_path, "gold_01")
    records = [record("gold_01"), record("gold_03")]
    snapshot = copy.deepcopy(records)

    backfill(records, runs, validate=all_legal)

    assert records == snapshot


def test_unmatched_run_directory_is_reported(tmp_path):
    runs = make_runs(tmp_path, "gold_01")
    make_runs(tmp_path, "leftover_case")

    result = backfill([record("gold_01")], runs, validate=all_legal)

    assert result.unmatched_runs == ["leftover_case"]
    assert "无对应记录的 run：leftover_case" in result.render()


def test_missing_runs_dir_measures_nothing(tmp_path):
    result = backfill([record("gold_01")], tmp_path / "nope", validate=all_legal)

    assert result.filled == []
    assert result.legal_rate is None
    assert "无法计算" in result.render()


def test_load_graph_rejects_non_object(tmp_path):
    runs = make_runs(tmp_path, "gold_01")
    (runs / "gold_01" / "graph.json").write_text("[1, 2]", encoding="utf-8")

    try:
        load_graph(runs, "gold_01")
    except ValueError as exc:
        assert "顶层必须是对象" in str(exc)
    else:
        raise AssertionError("非对象顶层必须抛 ValueError")
