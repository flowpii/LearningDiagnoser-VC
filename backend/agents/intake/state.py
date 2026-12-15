# backend/agents/intake/state.py
# Intake（学情采集器）的 LangGraph State。

from typing import Any, TypedDict


class IntakeState(TypedDict, total=False):
    # ── 输入 ──
    conversation: list[dict[str, str]]              # 学习对话消息 [{"role","content"}]
    existing_profile: dict[str, Any] | None         # 既有画像（跨会话带回，用于合并）
    goal_hint: str                                  # 目标提示（用户自述目标）
    llm: Any                                        # 可选注入的结构化 LLM（测试用）

    # ── 中间结果 ──
    extracted: dict[str, Any] | None                # LLM 抽取的原始字段

    # ── 输出 ──
    profile: dict[str, Any] | None                  # 合并后的 LearnerProfile
    status: str                                     # ok | fallback
