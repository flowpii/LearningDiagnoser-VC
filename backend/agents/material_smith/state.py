# backend/agents/material_smith/state.py
# MaterialSmith（材料生成器）的 LangGraph State。

from typing import Any, TypedDict


class MaterialSmithState(TypedDict, total=False):
    # ── 输入 ──
    graph: dict[str, Any]                                        # 靶图
    concurrency: int                                             # 并行度（默认 6）
    llm: Any                                                     # 可选注入的结构化 LLM（测试用）
    hints: list[str]                                             # 学况/复诊材料提示（第 34 章「制定材料」）
    diagnosis: dict[str, Any]                                    # 学况诊断结果（可选）
    previous_materials: list[dict[str, Any]]                     # 上一轮材料（复诊重制参考）

    # ── 中间结果 ──
    slots: list[dict[str, Any]]                                  # 必填槽位（子模型 × 类型 × 数量）
    materials: list[dict[str, Any]]                              # 已生成材料（generated + template）

    # ── 输出 ──
    issues: list[dict[str, Any]]                                 # M1–M8 整组校验 Issue 列表
    degraded_count: int                                          # 模板兜底槽位数
    slot_count: int                                              # 必填槽位总数
    status: str                                                  # ok | degraded
