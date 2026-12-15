# backend/agents/replanner/state.py
# Replanner（复诊器）的 LangGraph State。

from typing import Any, TypedDict


class ReplannerState(TypedDict, total=False):
    # ── 输入 ──
    verification: dict[str, Any]                # VerificationReport
    diagnosis: dict[str, Any] | None            # 可选：Diagnosis
    failure_history: list[str] | None           # 历史失败类型序列（最近在末尾，用于「连续 2 次」判定）
    llm: Any                                    # 可选注入的结构化 LLM（测试用）

    # ── 中间结果 ──
    failure_items: list[dict[str, Any]]         # [{submodel_id, failure_type, failure_label, reason}]

    # ── 输出（ReplanAction）──
    dominant_failure: str                       # 主导失败类型 key（无失败为空串）
    action: str                                 # continue | rematerialize | rebuild_graph
    strategy: str                               # 保持 | 先完成验证 | 改材料 | 重拆靶图
    next_step: str                              # done | examiner | material_smith | architect
    material_hints: list[str]                   # 改材料时的针对性提示
    reason: str
    status: str                                 # ok | fallback
