# backend/agents/critic/prompts.py
# Critic 的提示词与维度契约：六维固定键 → C1..C6，改顺序等于改契约。

import json
from typing import Any

DEFAULT_THRESHOLD = 3.0

# 维度 → 规则号固定映射；顺序即 C1..C6
DIMENSIONS: tuple[tuple[str, str], ...] = (
    ("alignment", "C1"),       # 下上对齐
    ("causal", "C2"),          # 因果交代
    ("contrast", "C3"),        # 对比例组是否两个特定例子
    ("abstraction", "C4"),     # 抽象层级匹配
    ("anti_rote", "C5"),       # 是否诱导记言
    ("verify_unseen", "C6"),   # 验证是否测未见
)
DIMENSION_KEYS: tuple[str, ...] = tuple(name for name, _ in DIMENSIONS)

SYSTEM_PROMPT = """你是学习材料质检员。对六个维度各打 1–5 分（整数或一位小数），低于 3 分的维度必须在 issues 里说明材料哪里不满足要求。
维度含义：
- alignment 下上对齐：材料与靶图的学习路径方向一致
- causal 因果交代：材料是否交代了 cause 与 effect
- contrast 对比例组是否两个特定例子
- abstraction 抽象层级匹配：不过度抽象也不过度贴地
- anti_rote 是否诱导记言：材料是否促使死记硬背而不是判别
- verify_unseen 验证是否测未见：验证材料是否面向未见情况"""


def build_critic_prompt(
    graph: dict[str, Any], materials: list[dict[str, Any]]
) -> str:
    """用户提示：靶图摘要 + 维度清单 + 材料副本（只读，不改输入对象）。"""
    payload = {
        "knowledge_class": graph.get("knowledge_class"),
        "dimensions": list(DIMENSION_KEYS),
        "submodels": [
            {
                "id": sub.get("id"),
                "role": sub.get("role"),
                "model_type": sub.get("model_type"),
                "materials_required": sub.get("materials_required"),
            }
            for sub in graph.get("submodels") or []
            if isinstance(sub, dict)
        ],
        "materials": materials,
    }
    return json.dumps(payload, ensure_ascii=False)
