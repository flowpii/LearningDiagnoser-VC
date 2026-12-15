# tests/test_h1_knowledge_info.py
# H1 知识 vs 信息前置判别：路由 prompt 区分知识/信息；label=info 走记忆流程引导。
from backend.api.v1.unified_chat import (
    _LABEL_DISPLAY,
    _LABEL_TO_MODE,
    _ROUTE_PROMPT,
    _RouteResult,
    _llm_route,
)


class _Resp:
    def __init__(self, content: str):
        self.content = content


class _FakeRouteLLM:
    def __init__(self, content: str):
        self._content = content
        self.calls = 0

    async def ainvoke(self, prompt):  # noqa: ANN001
        self.calls += 1
        return _Resp(self._content)


def test_route_prompt_defines_knowledge_vs_info():
    assert "知识" in _ROUTE_PROMPT and "信息" in _ROUTE_PROMPT
    assert "- info" in _ROUTE_PROMPT
    assert "记忆流程" in _ROUTE_PROMPT


async def test_llm_route_accepts_info_label():
    llm = _FakeRouteLLM('{"label": "info", "reason": "这是一条需要记忆的事实信息"}')
    result = await _llm_route("秦始皇死于公元前210年", llm=llm)
    assert result.label == "info"
    assert result.execution_mode == "guidance"


def test_info_label_mapping_and_display():
    assert _LABEL_TO_MODE["info"] == "guidance"
    assert "信息" in _LABEL_DISPLAY["info"]
    assert _RouteResult(label="info", execution_mode="guidance", confidence=0.85, reason="x")


async def test_info_guidance_message():
    from backend.api.v1.unified_chat import _GUIDANCE

    g = _GUIDANCE["info"]
    assert "记忆" in g["message"] and "知识" in g["message"]
    assert g["action_url"] == ""
