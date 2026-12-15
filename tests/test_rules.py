# tests/test_rules.py
# 规则层（R0–R7 / M1–M8）纯函数验证：金标回放 + 最小构造用例。
import json
from pathlib import Path

from backend.rules.material_rules import validate_material, validate_materials
from backend.rules.target_graph_rules import (
    is_valid,
    r0_knowledge_class,
    validate_target_graph,
)

GOLD_DIR = Path(__file__).resolve().parent / "fixtures" / "gold"


def _load_gold(name: str) -> dict:
    return json.loads((GOLD_DIR / name).read_text(encoding="utf-8"))


def _simple_graph() -> dict:
    return {
        "knowledge_class": "concept_only",
        "submodels": [
            {
                "id": "sm1",
                "role": "input_concept",
                "model_type": "discriminative",
                "output_space": {"concept": "向量召回", "negative": ["关键词召回"]},
                "contrast_set": ["关键词召回"],
                "materials_required": ["upper", "positive", "negative", "verify"],
            }
        ],
        "deps": [],
        "entry": ["sm1"],
        "exit": ["sm1"],
    }


def test_gold_01_is_valid():
    assert is_valid(_load_gold("gold_01_hybrid_recall.json"))


def test_simple_graph_valid():
    assert validate_target_graph(_simple_graph()) == []


def test_r0_missing_knowledge_class():
    issues = r0_knowledge_class({})
    assert len(issues) == 1 and issues[0].rule == "R0"


def test_r2_negative_empty():
    g = _simple_graph()
    g["submodels"][0]["output_space"]["negative"] = []
    issues = validate_target_graph(g)
    assert any(i.rule == "R2" and i.code == "negative_empty" for i in issues)


def test_m2b_positive_missing_concept():
    g = _simple_graph()
    m = {
        "material_id": "mat_sm1_positive_1",
        "submodel_id": "sm1",
        "type": "positive",
        "title": "正例",
        "content": "一个泛泛的例子",
        "align": {},
        "causal": {"cause": "c", "effect": "e"},
    }
    issues = validate_material(g, m)
    assert any(i.rule == "M2b" for i in issues)


def test_validate_materials_min_counts():
    g = _simple_graph()
    mats = [
        {
            "material_id": "mat_sm1_positive_1",
            "submodel_id": "sm1",
            "type": "positive",
            "title": "正例",
            "content": "向量召回 的一个例子",
            "align": {},
            "causal": {"cause": "c", "effect": "e"},
        }
    ]
    issues = validate_materials(g, mats)
    assert any(i.rule == "M2" and i.code == "positive_too_few" for i in issues)
    assert any(i.rule == "M2" and i.code == "negative_too_few" for i in issues)
