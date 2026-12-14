"""抽样集组装的测试：expected_class 以靶图事实为准，legal 实算，缺 run 不许空转。"""
import json
from pathlib import Path
from typing import Any

import pytest

from scripts.build_sample_runs import build

GRAPH_CONCEPT = {"knowledge_class": "concept_only", "submodels": [
    {"id": "sm1", "role": "input_concept", "model_type": "discriminative",
     "output_space": {"concept": "Top-k 检索", "negative": ["全量扫描"]},
     "contrast_set": ["全量扫描"],
     "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"]},
], "entry": ["sm1"], "exit": ["sm1"]}
GRAPH_RELATION = {"knowledge_class": "relation_with_context", "submodels": [
    {"id": "sm1", "role": "input_concept", "model_type": "discriminative",
     "output_space": {"concept": "知识蒸馏", "negative": ["模型压缩"]},
     "contrast_set": ["模型压缩"],
     "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"]},
    {"id": "sm2", "role": "output_concept", "model_type": "discriminative",
     "output_space": {"concept": "学生模型", "negative": ["教师模型"]},
     "contrast_set": ["教师模型"],
     "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"]},
    {"id": "sm3", "role": "relation", "model_type": "associative",
     "output_space": {"concept": "蒸馏 使 学生模型 逼近 教师模型", "negative": []},
     "contrast_set": [], "relation_type": "nonlinear", "mediators": ["软标签"],
     "materials_required": ["upper", "relation", "factor", "verify"]},
], "deps": [
    {"from": "sm1", "to": "sm3", "kind": "required"},
    {"from": "sm2", "to": "sm3", "kind": "required"},
], "entry": ["sm1", "sm2"], "exit": ["sm3"]}


def make_run(runs: Path, case_id: str, graph: dict[str, Any]) -> None:
    target = runs / case_id
    target.mkdir(parents=True)
    (target / "graph.json").write_text(json.dumps(graph, ensure_ascii=False), encoding="utf-8")


def test_build_uses_graph_knowledge_class_and_computes_legal(tmp_path: Path):
    runs = tmp_path / "runs"
    make_run(runs, "sample_01", GRAPH_CONCEPT)
    make_run(runs, "sample_02", GRAPH_RELATION)
    samples = [
        {"case_id": "sample_01", "expected_class": "concept_only", "knowledge": "Top-k 检索"},
        {"case_id": "sample_02", "expected_class": "concept_only", "knowledge": "知识蒸馏"},
    ]

    records = build(samples, runs)

    # sample_02 清单里预期 concept_only，但 Architect 产出的是 relation 靶图：以事实为准
    assert records[0]["expected_class"] == "concept_only"
    assert records[1]["expected_class"] == "relation_with_context"
    assert records[0]["legal"] is True and records[0]["labels_a"] is None
    assert records[1]["legal"] is True and records[1]["labels_b"] is None


def test_build_rejects_missing_run(tmp_path: Path):
    make_run(tmp_path / "runs", "sample_01", GRAPH_CONCEPT)

    with pytest.raises(SystemExit, match="sample_02"):
        build([{"case_id": "sample_01", "expected_class": "concept_only"},
               {"case_id": "sample_02", "expected_class": "concept_only"}],
              tmp_path / "runs")


def test_build_keeps_rejected_classification(tmp_path: Path):
    """清单判 rejected 的样本维持 rejected：它不参与 κ 与合法率统计。"""
    runs = tmp_path / "runs"
    make_run(runs, "gold_08", GRAPH_CONCEPT)

    records = build([{"case_id": "gold_08", "expected_class": "rejected"}], runs)

    assert records[0]["expected_class"] == "rejected"
    assert records[0]["legal"] is True       # Architect 确实生成了合法靶图，如实记录
