# backend/agents/architect/state.py
# Architect（靶图拆解器）的 LangGraph State：所有节点共享的一份数据。

from typing import Any, TypedDict


class ArchitectState(TypedDict, total=False):
    # ── 输入 ──
    knowledge: str                                            # 待学知识点
    knowledge_class: str                                      # "auto" 或指定类别
    max_repair: int                                           # 最大修复次数（默认 2）
    llm: Any                                                  # 可选注入的结构化 LLM（测试用）

    # ── 中间结果 ──
    attempt: int                                              # 已生成次数
    graph: dict[str, Any] | None                              # 当前靶图
    issues: list[dict[str, Any]]                              # R0–R7 校验 Issue 列表

    # ── 输出 ──
    status: str                                               # ok | degraded | failed
    warnings: list[str]
