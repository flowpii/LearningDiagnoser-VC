# tests/test_unified_chat_route.py
# 统一入口路由层（C1）离线验证：前置拦截五类 + 精确匹配不等于包含 + LLM 路由降级。
from backend.api.v1.unified_chat import (
    _LABEL_TO_MODE,
    _build_route_prompt,
    _extract_json,
    _llm_route,
    _pre_filter,
)


class _Resp:
    def __init__(self, content: str):
        self.content = content


class FakeRouteLLM:
    def __init__(self, outputs):
        self._outputs = list(outputs)
        self.calls = 0

    async def ainvoke(self, prompt):  # noqa: ANN001
        self.calls += 1
        out = self._outputs.pop(0)
        if isinstance(out, Exception):
            raise out
        return _Resp(out)


def test_pre_filter_greeting():
    assert _pre_filter("你好") is not None
    assert _pre_filter("hello") is not None
    assert _pre_filter("在吗") is not None


def test_pre_filter_thanks():
    assert _pre_filter("谢谢") is not None
    assert _pre_filter("非常感谢") is not None


def test_pre_filter_bye():
    assert _pre_filter("再见") is not None
    assert _pre_filter("拜拜") is not None


def test_pre_filter_identity_regex():
    assert _pre_filter("你是谁") is not None
    assert _pre_filter("介绍一下你自己") is not None


def test_pre_filter_capability_regex():
    assert _pre_filter("你能做什么") is not None
    assert _pre_filter("怎么使用你") is not None


def test_exact_match_not_contains():
    # 精确匹配 = 整句相等：'谢谢你' 带了额外内容应放行给路由
    assert _pre_filter("谢谢") is not None
    assert _pre_filter("谢谢你") is None
    assert _pre_filter("你好啊") is None


def test_real_question_passes_through():
    assert _pre_filter("什么是向量召回") is None
    assert _pre_filter("帮我拆个靶图：向量召回与关键词召回的区别") is None


async def test_llm_route_valid_label():
    llm = FakeRouteLLM(['{"label": "build_graph", "reason": "只要求靶图"}'])
    result = await _llm_route("只帮我拆个靶图", llm=llm)
    assert result.label == "build_graph"
    assert result.execution_mode == "single"
    assert result.confidence == 0.85
    assert "靶图" in result.reason


async def test_llm_route_invalid_label_falls_back():
    llm = FakeRouteLLM(['{"label": "unknown_thing", "reason": "x"}'])
    result = await _llm_route("随便问问", llm=llm)
    assert result.label == "full_pipeline"
    assert result.execution_mode == "pipeline"


async def test_llm_route_exception_falls_back():
    llm = FakeRouteLLM([RuntimeError("network down")])
    result = await _llm_route("什么是向量召回", llm=llm)
    assert result.label == "full_pipeline"
    assert result.execution_mode == "pipeline"


async def test_llm_route_fenced_json():
    llm = FakeRouteLLM(['```json\n{"label": "clarify", "reason": "不明确"}\n```'])
    result = await _llm_route("嗯……", llm=llm)
    assert result.label == "clarify"
    assert result.execution_mode == "clarify"


def test_extract_json_variants():
    assert _extract_json('{"label": "full_pipeline"}') == {"label": "full_pipeline"}
    assert _extract_json('```json\n{"label": "build_graph"}\n```') == {
        "label": "build_graph"
    }
    assert _extract_json('前缀 {"label": "clarify"} 后缀') == {"label": "clarify"}
    assert _extract_json("不是 JSON") == {}


def test_label_to_mode_mapping():
    assert _LABEL_TO_MODE == {
        "full_pipeline": "pipeline",
        "build_graph": "single",
        "materials": "guidance",
        "review": "guidance",
        "info": "guidance",
        "clarify": "clarify",
        "extract_knowledge": "flow",
    }


def test_build_route_prompt_with_history():
    from langchain_core.messages import AIMessage, HumanMessage

    base = _build_route_prompt("只拆靶图")
    assert "用户输入：只拆靶图" in base
    assert "会话历史" not in base

    hist = {
        "summary": "用户想学向量召回",
        "messages": [
            HumanMessage(content="什么是向量召回"),
            AIMessage(content="已拆解靶图"),
        ],
    }
    prompt = _build_route_prompt("那它的负例材料呢", hist)
    assert "会话历史" in prompt
    assert "摘要：用户想学向量召回" in prompt
    assert "用户：什么是向量召回" in prompt
    assert "助手：已拆解靶图" in prompt
