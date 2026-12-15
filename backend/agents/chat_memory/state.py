# backend/agents/chat_memory/state.py
# 会话记忆图 State：messages 用 add_messages reducer，同 thread_id 跨轮自动累加。

from typing import Annotated, TypedDict

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class ChatMemoryState(TypedDict, total=False):
    messages: Annotated[list[BaseMessage], add_messages]  # 会话全量消息（reducer 累加）
    window_messages: list[BaseMessage]  # 滑动窗口裁剪后的最近 N 轮（展示/上下文用）
    summary: str                        # 学习画像摘要（每 10 轮压缩一次）
    turn_count: int                     # 累计对话轮数
    should_summarize: bool              # 本轮是否触发摘要压缩
    summarized: bool                    # 本轮是否真的产出了新摘要
    user_id: str
    session_id: str
    tenant_id: str
    last_label: str
