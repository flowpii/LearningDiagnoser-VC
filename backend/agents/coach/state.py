# backend/agents/coach/state.py
# Coach（学习执行）的 LangGraph State（状态机 + 游标推进）。

from typing import Any, TypedDict


class CoachState(TypedDict, total=False):
    # ── 输入 ──
    graph: dict[str, Any]                      # 渐构靶图
    materials: list[dict[str, Any]]            # 学习材料集
    direction: str                             # bottom_up（例规）| top_down（规例）
    diagnosis: dict[str, Any] | None           # 可选：Diagnosis（未显式给方向时取其推荐）

    # ── 中间结果 ──
    submodels_order: list[str]                 # 依赖拓扑序
    grouped: dict[str, list[dict[str, Any]]]   # submodel_id → 该模型的材料（按模型分开）
    stages: list[dict[str, Any]]               # 全部阶段（子模型 × 五阶段）
    total_steps: int                           # 总步数
    cursor: int                                # 状态机游标
    current_stage: dict[str, Any] | None       # 游标当前阶段（走完为 None）

    # ── 输出 ──
    finished: bool                             # 状态机是否推演完毕
    status: str
