# backend/agents/examiner/state.py
# Examiner（验证器）的 LangGraph State。

from typing import Any, TypedDict


class ExaminerState(TypedDict, total=False):
    # ── 输入 ──
    graph: dict[str, Any]                        # 渐构靶图
    materials: list[dict[str, Any]]              # 已有学习材料（避免出成原题）
    answers: dict[str, str] | None               # 学习者答案（submodel_id → 答案，可为空=只出题）
    llm: Any                                     # 可选：出题用结构化 LLM（测试用）
    judge_llm: Any                               # 可选：开放题 LLM 评分器（测试用）

    # ── 中间结果 ──
    items: list[dict[str, Any]]                  # 生成的验证题
    graded_items: list[dict[str, Any]]           # 判分后的题（含 answer/score/feedback）

    # ── 输出 ──
    passed_submodels: list[str]
    failed_submodels: list[str]
    failure_tags: list[str]
    average_score: float | None
    generalization_level: str                    # pending | none | low | medium | high
    memory_items: int
    learn_items: int
    status: str                                  # ok | fallback
