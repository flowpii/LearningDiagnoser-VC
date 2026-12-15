"""共享夹具：金标数据的定位与加载。"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

DATA = Path(__file__).parent / "fixtures" / "gold"

GOLD_FILES = {
    "gold_01": "gold_01_hybrid_recall.json",
    "gold_02": "gold_02_recall_vs_precision.json",
    "gold_03": "gold_03_recall_strategy.json",
    "gold_04": "gold_04_reranker.json",
    "gold_05": "gold_05_function.json",
    "gold_06": "gold_06_even_number.json",
    "gold_07": "gold_07_cephalosporin_alcohol.json",
    "gold_08": "gold_08_tcp_handshake.json",
    "gold_09": "gold_09_learning_rate.json",
    "gold_10": "gold_10_routing_design.json",
}


def load_graph(key: str) -> dict:
    return json.loads((DATA / GOLD_FILES[key]).read_text(encoding="utf-8"))


@pytest.fixture
def gold_01() -> dict:
    return load_graph("gold_01")


@pytest.fixture
def gold_03() -> dict:
    return load_graph("gold_03")
