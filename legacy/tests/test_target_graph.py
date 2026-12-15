"""三条金标当正向用例，每个 R 规则配一条变异测试当反向用例。"""
import copy
import json
from pathlib import Path

import pytest

from learningdiagnoser.validators.target_graph_rules import (
    check_factor_binding,
    is_valid,
    rules_hit,
    validate_target_graph,
)

DATA = Path(__file__).parent / "fixtures" / "gold"
GOLD = {
    "gold_01": "gold_01_hybrid_recall.json",
    "gold_02": "gold_02_recall_vs_precision.json",
    "gold_03": "gold_03_recall_strategy.json",
}


def load(key: str) -> dict:
    return json.loads((DATA / GOLD[key]).read_text(encoding="utf-8"))


def codes(g: dict) -> set[str]:
    return {i.code for i in validate_target_graph(g)}


# ---------- 正向：三条金标必须零 Issue ----------
@pytest.mark.parametrize("key", list(GOLD))
def test_gold_passes_all_rules(key):
    issues = validate_target_graph(load(key))
    assert issues == [], [f"{i.rule}:{i.code}:{i.path}" for i in issues]
    assert is_valid(load(key))


# ---------- R0 ----------
def test_r0_missing_knowledge_class():
    g = load("gold_01")
    del g["knowledge_class"]
    assert "knowledge_class_invalid" in codes(g)


def test_r0_unknown_knowledge_class():
    g = load("gold_03")
    g["knowledge_class"] = "procedural"
    assert "knowledge_class_invalid" in codes(g)


# ---------- R1 ----------
def test_r1_concept_only_rejects_relation():
    g = load("gold_01")
    g["submodels"].append({
        "id": "sm9", "role": "relation", "name": "无意义联结",
        "model_type": "associative", "mediators": [],
        "relation_type": "linear", "materials_required": ["verify"],
    })
    assert "concept_only_has_relation" in codes(g)


def test_r1_entry_mismatch():
    g = load("gold_03")
    g["entry"] = ["sm3"]
    assert "entry_mismatch" in codes(g)


def test_r1_concept_only_entry_exit_must_cover_all():
    g = load("gold_02")
    g["exit"] = ["sm1"]
    assert "entry_exit_mismatch" in codes(g)


# ---------- R2 ----------
def test_r2_empty_negative():
    g = load("gold_01")
    g["submodels"][0]["output_space"]["negative"] = []
    assert "negative_empty" in codes(g)


@pytest.mark.xfail(
    reason="同义改写属语义判断，规则层刻意不抓；该项由 D2 人工评分拦截",
    strict=True,
)
def test_r2_synonym_is_not_detected_by_rule_layer():
    g = load("gold_01")
    g["submodels"][0]["output_space"]["negative"] = ["不是 Hybrid 召回"]
    assert "negative_is_self" in codes(g)


# ---------- R3 ----------
def test_r3_missing_relation_type():
    g = load("gold_03")
    g["submodels"][2]["relation_type"] = None
    assert "relation_type_invalid" in codes(g)


# ---------- R4 ----------
def test_r4_mediators_key_missing():
    g = load("gold_03")
    del g["submodels"][2]["mediators"]
    assert "mediators_missing" in codes(g)


def test_r4_factor_binding_mismatch():
    g = load("gold_03")
    material = {
        "submodel_id": "sm3",
        "type": "factor",
        "variables": ["召回通路数", "topK", "过滤条件严格度", "查询改写质量"],
    }
    g["submodels"][2]["mediators"] = ["topK", "查询改写质量"]
    issues = check_factor_binding(g, material)
    assert [i.code for i in issues] == ["factor_mediator_mismatch"]


def test_r4_factor_binding_ok_on_gold():
    g = load("gold_03")
    material = {
        "submodel_id": "sm3",
        "type": "factor",
        "variables": ["topK", "过滤条件严格度", "查询改写质量"],
    }
    assert check_factor_binding(g, material) == []


# ---------- R5 ----------
def test_r5_concept_only_requires_contrast():
    g = load("gold_01")
    g["submodels"][0]["contrast_set"] = []
    assert "contrast_empty" in codes(g)


def test_r5_empty_contrast_needs_reason():
    g = load("gold_03")
    g["submodels"][0]["contrast_set"] = []
    g["submodels"][0]["notes"] = "无易混近邻（构造用例）"
    assert "contrast_empty_without_reason" not in codes(g)


# ---------- R6 ----------
def test_r6_cycle():
    g = load("gold_03")
    g["deps"].append({"from": "sm3", "to": "sm1", "kind": "soft"})
    assert "cycle" in codes(g)


def test_r6_too_many_submodels():
    g = load("gold_01")
    base = g["submodels"][0]
    for i in range(7):
        clone = copy.deepcopy(base)
        clone["id"] = f"sm_extra_{i}"
        g["submodels"].append(clone)
    assert "too_many_submodels" in codes(g)


# ---------- R7 ----------
def test_r7_associative_needs_factor_and_relation():
    g = load("gold_03")
    g["submodels"][2]["materials_required"] = ["upper", "verify"]
    found = codes(g)
    assert "material_required_missing" in found


def test_r7_verify_is_mandatory():
    g = load("gold_01")
    g["submodels"][0]["materials_required"] = ["upper", "positive", "negative"]
    assert "verify_required" in codes(g)


# ---------- 返回约定 ----------
def test_rules_hit_is_sorted_and_unique():
    g = load("gold_03")
    g["submodels"][2]["relation_type"] = None
    g["entry"] = ["sm3"]
    hits = rules_hit(g)
    assert hits == sorted(set(hits))
    assert hits == ["R1", "R3"]
