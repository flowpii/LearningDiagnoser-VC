# backend/agents/critic/state.py
# Critic（六维语义评审员）的 LangGraph State。

from typing import Any, TypedDict


class CriticState(TypedDict, total=False):
    # ── 输入 ──
    graph: dict[str, Any]                                      # 靶图（只读）
    materials: list[dict[str, Any]]                            # 材料列表（只读）
    threshold: float                                           # 通过阈值（默认 3.0）
    llm: Any                                                   # 可选注入的结构化 LLM（测试用）

    # ── 中间结果 ──
    scores: dict[str, float]                                   # 六维分数
    comments: dict[str, str]                                   # 各维度评语（低于阈值的理由）
    missing: list[str]                                         # 缺失/非法分数的维度

    # ── 输出 ──
    issues: list[dict[str, str]]                               # C1–C6 Issue 列表
    passed: bool
