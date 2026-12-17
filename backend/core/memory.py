# backend/core/memory.py
# 记忆管理（课件 5.9 学诊版）：
#   - Checkpointer 管理：每个 Agent 独立的 MemorySaver 单例，thread_id 隔离多轮会话
#   - 记忆控制两策略：滑动窗口裁剪（确定性，不调 LLM）+ 摘要压缩（LLM 语义保留）

from typing import Any, Optional

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langgraph.checkpoint.memory import MemorySaver

from backend.core.llm_factory import get_llm, is_local_llm_mode
from backend.core.logger import get_logger

logger = get_logger(__name__)

DEFAULT_WINDOW_SIZE = 10
DEFAULT_SUMMARY_THRESHOLD = 10

# 每个 Agent 独立的 MemorySaver 实例：不同 Agent 的 State schema 不同，
# 共用同一个 MemorySaver 会导致 msgpack 序列化时字段冲突，必须隔离。
_memory_savers: dict[str, MemorySaver] = {}


def get_memory_saver(agent_type: str = "default") -> MemorySaver:
    """获取指定 Agent 类型的 MemorySaver 单例（进程内内存，重启后历史清空）。

    生产阶段可替换为 AsyncPostgresSaver 持久化，业务代码无需修改。
    """
    if agent_type not in _memory_savers:
        _memory_savers[agent_type] = MemorySaver()
        logger.info("memory.saver_initialized", agent=agent_type)
    return _memory_savers[agent_type]


def build_thread_id(user_id: str, session_id: str) -> str:
    """构建 LangGraph Checkpointer 使用的 thread_id。

    格式：user_{user_id}_session_{session_id}（同一用户不同会话互不干扰）。
    """
    return f"user_{user_id}_session_{session_id}"


def build_config(user_id: str, session_id: str) -> dict[str, Any]:
    """构建 LangGraph 调用所需的 config 字典。

    用法：result = await graph.ainvoke(state, config=build_config(user_id, session_id))
    """
    return {
        "configurable": {
            "thread_id": build_thread_id(user_id, session_id),
        }
    }


def msg_text(msg: BaseMessage) -> str:
    """安全提取消息文本，兼容 content 为 str 或多模态片段 list。"""
    content = msg.content
    if isinstance(content, list):
        return "".join(
            p.get("text", "") if isinstance(p, dict) else str(p) for p in content
        )
    return str(content)


# ── 策略一：滑动窗口裁剪（确定性，不调 LLM）──────────────────────
def trim_messages_to_window(
    messages: list[BaseMessage],
    window_size: int = DEFAULT_WINDOW_SIZE,
) -> list[BaseMessage]:
    """滑动窗口裁剪：保留最近 window_size 轮对话（1 轮 = 1 Human + 1 AI）。

    SystemMessage 始终保留在最前，不计入轮数窗口。
    """
    system_messages = [m for m in messages if isinstance(m, SystemMessage)]
    dialogue_messages = [m for m in messages if not isinstance(m, SystemMessage)]

    max_dialogue_messages = window_size * 2
    if len(dialogue_messages) <= max_dialogue_messages:
        return list(messages)

    trimmed = dialogue_messages[-max_dialogue_messages:]
    logger.info(
        "memory.window_trimmed",
        original=len(dialogue_messages),
        kept=len(trimmed),
        window_size=window_size,
    )
    return system_messages + trimmed


# ── 策略二：摘要压缩（语义保留，调 LLM）──────────────────────────
def should_trigger_summary(
    messages: list[BaseMessage],
    threshold: int = DEFAULT_SUMMARY_THRESHOLD,
) -> bool:
    """对话轮数到达阈值整数倍时触发摘要压缩（10 轮 → 20 轮 → 30 轮…）。"""
    dialogue_count = sum(
        1 for m in messages if isinstance(m, (HumanMessage, AIMessage))
    )
    rounds = dialogue_count // 2
    return rounds >= threshold and rounds % threshold == 0


_SUMMARY_PROMPT = """请将以下学诊对话压缩为结构化的学习画像摘要。

【压缩规则】
必须保留：用户明确想学的知识点 / 反复出现的薄弱点 / 已生成的靶图与材料槽位情况
选择性保留：已完成的诊断结论与可交付判定 / 学习进度信息
可以丢弃：已在上次摘要记录的内容 / 闲聊寒暄 / 已解决且理解的问题

【上一次摘要】
{previous_summary}

【本次新增对话】
{new_conversations}

请直接输出摘要文本，不要加任何前缀。"""


async def compress_to_summary(
    messages: list[BaseMessage],
    existing_summary: Optional[str] = None,
    *,
    llm: Any = None,
) -> str:
    """把历史对话压缩为结构化学习画像摘要。

    增量压缩：传入 existing_summary 防止已记录内容被重复写入。
    """
    conversation_text = "\n".join(
        f"{'用户' if isinstance(m, HumanMessage) else '助手'}：{msg_text(m)}"
        for m in messages
        if isinstance(m, (HumanMessage, AIMessage))
    )
    prompt_text = _SUMMARY_PROMPT.format(
        previous_summary=existing_summary or "（无上次摘要）",
        new_conversations=conversation_text,
    )
    # 本地确定性摘要：不调用外部模型，按轮次截取用户诉求与助手结论。
    if llm is None and is_local_llm_mode():
        turn_lines: list[str] = []
        for m in messages:
            if isinstance(m, HumanMessage):
                turn_lines.append(f"用户：{msg_text(m)[:80]}")
            elif isinstance(m, AIMessage):
                turn_lines.append(f"助手：{msg_text(m)[:80]}")
        prev = (existing_summary or "").strip()
        body = "\n".join(turn_lines[-8:])
        summary = f"{prev}\n{body}".strip() if prev else body
        logger.info(
            "memory.summary_generated_local",
            input_messages=len(messages),
            summary_length=len(summary),
        )
        return summary or "（暂无对话内容）"
    _llm = llm if llm is not None else get_llm("summarize")
    response = await _llm.ainvoke([HumanMessage(content=prompt_text)])
    raw = getattr(response, "content", None)
    if raw is None:
        raw = getattr(response, "text", None)
    if raw is None:
        raw = str(response)
    summary = str(raw).strip()

    logger.info(
        "memory.summary_generated",
        input_messages=len(messages),
        summary_length=len(summary),
    )
    return summary
