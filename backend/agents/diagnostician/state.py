# backend/agents/diagnostician/state.py
# Diagnostician（学况诊断器）的 LangGraph State。

from typing import Any, TypedDict


class DiagnosticianState(TypedDict, total=False):
    # ── 输入 ──
    graph: dict[str, Any]                        # 渐构靶图（TargetGraph）
    profile: dict[str, Any]                      # LearnerProfile（无历史时由一般新手先验填入）
    verification: dict[str, Any] | None          # 可选：验证报告（有反馈时结合反馈再推测）
    llm: Any                                     # 可选注入的结构化 LLM（测试用）

    # ── 中间结果 ──
    items: list[dict[str, Any]]                  # 七项诊断条目（固定顺序）
    missing_dimensions: list[str]                # LLM 未给出、按先验补齐的维度 key
    llm_direction: str                           # LLM 建议的学习方向（bottom_up / top_down / ""）
    llm_summary: str

    # ── 输出 ──
    recommended_direction: str                   # bottom_up | top_down
    material_hints: list[str]                    # 给材料侧的针对性提示（第 34 章「制定材料」）
    summary: str
    status: str                                  # ok | fallback
