"""草案 4–10 的结构体检：先把「草案本身没有结构错误」这件事固化成回归。"""
import json
from pathlib import Path

import pytest

from learningdiagnoser.validators.target_graph_rules import validate_target_graph

DATA = Path(__file__).parent / "fixtures" / "gold"

STRUCTURED_DRAFTS = {
    "gold_04": "gold_04_reranker.json",
    "gold_05": "gold_05_function.json",
    "gold_06": "gold_06_even_number.json",
    "gold_07": "gold_07_cephalosporin_alcohol.json",
    "gold_09": "gold_09_learning_rate.json",
    "gold_10": "gold_10_routing_design.json",
}


def load(name: str) -> dict:
    return json.loads((DATA / name).read_text(encoding="utf-8"))


@pytest.mark.parametrize("key", list(STRUCTURED_DRAFTS))
def test_draft_is_structurally_legal(key):
    issues = validate_target_graph(load(STRUCTURED_DRAFTS[key]))
    assert issues == [], [f"{i.rule}:{i.code}:{i.path}" for i in issues]


def test_gold_08_is_rejected_not_scored():
    """否决样例不能喂给校验器：它没有 submodels，结构合法率的分母必须把它剔掉。"""
    rejected = load("gold_08_tcp_handshake.json")
    assert rejected["status"] == "rejected"
    assert "submodels" not in rejected
    assert {i.rule for i in validate_target_graph(rejected)} >= {"R0", "R1"}


def test_gold_05_wrong_negative_slips_through_rule_layer():
    """草案 5 故意把「多对一关系」写进负概念，规则层抓不到——这是 D2 的活。"""
    g = load("gold_05_function.json")
    assert "多对一关系" in g["submodels"][0]["output_space"]["negative"]
    assert validate_target_graph(g) == []


def test_gold_10_create_origin_has_no_book_materials():
    """创验学习分支：结构合法，但 origin=create 意味着材料没有可检索的下层例子。"""
    g = load("gold_10_routing_design.json")
    assert g["four_dim"]["origin"] == "create"
    assert validate_target_graph(g) == []
