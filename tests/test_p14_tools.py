"""工作单与分数写回的测试：独立性的红线是工作单里绝不出现任何已有分数。"""
import json
from pathlib import Path
from typing import Any

import pytest

from scripts.fill_labels import collect_scores
from scripts.make_worksheet import render_worksheet

RECORD_A = {
    "case_id": "gold_01", "expected_class": "concept_only",
    "knowledge": "Hybrid 召回 与 单路向量召回", "labels_a": {"D1": 5, "D2": 5, "D3": "n/a", "D4": 5},
    "labels_b": None,
    "architect_graph": {"submodels": [
        {"id": "sm1", "role": "input_concept", "name": "Hybrid 召回", "model_type": "discriminative",
         "output_space": {"concept": "Hybrid 召回", "negative": ["单路向量召回"]},
         "contrast_set": ["单路向量召回"], "relation_type": None, "mediators": []}],
        "deps": []},
}
RECORD_REL = {
    "case_id": "gold_03", "expected_class": "relation_with_context",
    "knowledge": "召回策略 与 召回率 的关系", "labels_a": {"D1": 4, "D2": 4, "D3": 4, "D4": 4},
    "architect_graph": {"submodels": [], "deps": [
        {"from": "sm1", "to": "sm3", "kind": "required"}]},
}


def test_worksheet_shows_structure_but_never_scores():
    """独立性红线：工作单必须包含打分要看的结构，也绝不能泄露 labels_a。"""
    text = render_worksheet([RECORD_A, RECORD_REL])

    assert "gold_01" in text and "Hybrid 召回" in text
    assert "| sm1 |" in text and "单路向量召回" in text       # 负概念可见
    assert "sm1 → sm3（required）" in text                    # 依赖可见
    # 独立性红线：labels_a 的分数值绝不能出现在工作单里（提示语里提到这个词没关系）
    assert '"D1": 5' not in text and '"D2": 5' not in text and '"D3": "n/a"' not in text
    assert "D3 记 n/a" in text and "D3 1–5" in text           # 两种口径都提示


def test_collect_scores_rejects_na_on_relation_case():
    args = type("Args", (), {"D1": "4", "D2": "4", "D3": "n/a", "D4": "4"})()
    with pytest.raises(SystemExit, match="concept_only"):
        collect_scores(args, "relation_with_context")


def test_collect_scores_accepts_na_only_on_d3():
    args = type("Args", (), {"D1": "5", "D2": "4", "D3": "n/a", "D4": "5"})()
    assert collect_scores(args, "concept_only") == {"D1": 5, "D2": 4, "D3": "n/a", "D4": 5}

    bad = type("Args", (), {"D1": "n/a", "D2": "4", "D3": "4", "D4": "5"})()
    with pytest.raises(SystemExit, match="D1 不允许"):
        collect_scores(bad, "concept_only")

    six = type("Args", (), {"D1": "6", "D2": "4", "D3": "4", "D4": "5"})()
    with pytest.raises(SystemExit, match="D1='6'"):
        collect_scores(six, "concept_only")


def test_fill_labels_roundtrip(tmp_path: Path):
    """写回后 labels_b 落盘、其它字段不动、rejected 拒绝写入。"""
    import scripts.fill_labels as fill

    path = tmp_path / "eval_runs.json"
    records = [dict(RECORD_A), dict(RECORD_REL),
               {"case_id": "gold_08", "expected_class": "rejected", "labels_b": None}]
    path.write_text(json.dumps(records, ensure_ascii=False), encoding="utf-8")

    code = fill.main(["gold_03", "--in", str(path), "--d1", "4", "--d2", "4", "--d3", "5", "--d4", "4"])
    assert code == 1        # 还有 1 条未填（gold_01），ready=False → 退出码 1

    saved: list[dict[str, Any]] = json.loads(path.read_text(encoding="utf-8"))
    assert saved[1]["labels_b"] == {"D1": 4, "D2": 4, "D3": 5, "D4": 4}
    assert saved[0]["labels_b"] == RECORD_A["labels_b"]      # 没动的记录原样
    assert saved[0]["labels_a"] == RECORD_A["labels_a"]

    with pytest.raises(SystemExit, match="rejected"):
        fill.main(["gold_08", "--in", str(path), "--d1", "3", "--d2", "3", "--d3", "3", "--d4", "3"])


def test_annotation_status_counts_by_column():
    """两遍标注分别统计：labels_a 填满而 labels_b 未动时，两列的 ready 必须各自独立。"""
    from learningdiagnoser.eval.labels import annotation_status

    records = [dict(RECORD_A), dict(RECORD_REL)]
    a_status = annotation_status(records, column="labels_a")
    b_status = annotation_status(records, column="labels_b")

    assert a_status.ready and a_status.annotated == ["gold_01", "gold_03"]
    assert not b_status.ready and len(b_status.missing) == 2


def test_fill_labels_column_a_roundtrip(tmp_path: Path):
    """抽样集第一遍：--column a 写 labels_a，labels_b 原样不动，完成度按 a 列报。"""
    import scripts.fill_labels as fill

    path = tmp_path / "sample_runs.json"
    record = dict(RECORD_REL)
    record["labels_a"] = None
    record["labels_b"] = None     # 真实 sample_runs.json 里两列都存在且初始为 null
    path.write_text(json.dumps([record], ensure_ascii=False), encoding="utf-8")

    code = fill.main(["gold_03", "--in", str(path), "--column", "a",
                      "--d1", "5", "--d2", "4", "--d3", "5", "--d4", "4"])
    assert code == 0        # a 列全满 → ready

    saved = json.loads(path.read_text(encoding="utf-8"))
    assert saved[0]["labels_a"] == {"D1": 5, "D2": 4, "D3": 5, "D4": 4}
    assert saved[0]["labels_b"] is None     # 第二遍还没打，不得被动过
