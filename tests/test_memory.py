# tests/test_memory.py
# 记忆管理底座（D1）离线验证：thread_id / MemorySaver 隔离 / 滑动窗口 / 摘要触发 / 摘要压缩。
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage

from backend.core.memory import (
    build_config,
    build_thread_id,
    compress_to_summary,
    get_memory_saver,
    msg_text,
    should_trigger_summary,
    trim_messages_to_window,
)


class _Resp:
    def __init__(self, content: str):
        self.content = content


class FakeSummaryLLM:
    def __init__(self, reply: str):
        self.reply = reply
        self.prompts: list[str] = []

    async def ainvoke(self, messages):  # noqa: ANN001
        self.prompts.append(messages[0].content)
        return _Resp(self.reply)


def _dialogue(rounds: int) -> list[BaseMessage]:
    msgs: list[BaseMessage] = []
    for i in range(1, rounds + 1):
        msgs.append(HumanMessage(content=f"问题{i}"))
        msgs.append(AIMessage(content=f"回答{i}"))
    return msgs


def test_thread_id_and_config():
    tid = build_thread_id("u-001", "s-abc")
    assert tid == "user_u-001_session_s-abc"
    cfg = build_config("u-001", "s-abc")
    assert cfg == {"configurable": {"thread_id": tid}}


def test_memory_saver_singleton_and_isolation():
    assert get_memory_saver("chat") is get_memory_saver("chat")
    assert get_memory_saver("chat") is not get_memory_saver("other")


def test_trim_window_keeps_recent_rounds_and_system():
    messages = [SystemMessage(content="你是学诊助手")] + _dialogue(6)
    trimmed = trim_messages_to_window(messages, window_size=3)
    dialogue = [m for m in trimmed if not isinstance(m, SystemMessage)]
    assert len(dialogue) == 6
    assert isinstance(trimmed[0], SystemMessage)
    assert trimmed[1].content == "问题4"


def test_trim_window_noop_when_within_window():
    messages = _dialogue(2)
    assert trim_messages_to_window(messages, window_size=3) == messages


def test_should_trigger_summary_threshold():
    assert not should_trigger_summary(_dialogue(9), threshold=10)
    assert should_trigger_summary(_dialogue(10), threshold=10)
    assert should_trigger_summary(_dialogue(20), threshold=10)


async def test_compress_to_summary_uses_llm_and_prev():
    llm = FakeSummaryLLM("  用户想学向量召回；薄弱点：负例混淆  ")
    summary = await compress_to_summary(
        _dialogue(2), existing_summary="旧摘要：学过BM25", llm=llm
    )
    assert summary == "用户想学向量召回；薄弱点：负例混淆"
    prompt = llm.prompts[0]
    assert "旧摘要：学过BM25" in prompt
    assert "用户：问题1" in prompt
    assert "助手：回答1" in prompt


def test_msg_text_handles_list_content():
    m = AIMessage(
        content=[{"type": "text", "text": "你"}, {"type": "text", "text": "好"}]
    )
    assert msg_text(m) == "你好"
