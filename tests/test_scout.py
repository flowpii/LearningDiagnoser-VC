# tests/test_scout.py
# Scout：「描述知识」前置——从材料抽取待学知识候选（知识/信息判别 + 模型类型预判），离线 Fake LLM。
import pytest

from backend.agents.scout.graph import (
    CandidateItem,
    CandidateList,
    extract_candidates,
    heuristic_candidates,
)
from backend.core.exceptions import InvalidInputError


class FakeStructuredLLM:
    def __init__(self, payload=None, *, exc: Exception | None = None):
        self.payload = payload
        self.exc = exc
        self.calls = []

    async def ainvoke(self, messages):
        self.calls.append(messages)
        if self.exc:
            raise self.exc
        return self.payload


def test_extract_candidates_normalizes_and_dedupes():
    llm = FakeStructuredLLM(
        CandidateList(
            candidates=[
                CandidateItem(
                    knowledge="偶数",
                    kind="knowledge",
                    model_hint="concept_only",
                    reason="可按判别模型表达",
                    evidence="偶数是能被2整除的整数",
                ),
                CandidateItem(
                    knowledge="偶数",
                    kind="knowledge",
                    model_hint="concept_only",
                ),
                CandidateItem(
                    knowledge="某书第 3 页数据",
                    kind="information",
                    model_hint="relation_with_context",
                    reason="需要原样记住的数据",
                ),
                CandidateItem(
                    knowledge="求导法则",
                    kind="knowledge",
                    model_hint="relation_with_context",
                    reason="输入→输出映射规律",
                ),
            ]
        )
    )
    out = __import__("asyncio").run(
        extract_candidates({"title": "讲义", "kind": "markdown", "text": "偶数是能被2整除的整数。求导法则。"}, llm=llm)
    )
    assert out["status"] == "ok"
    assert out["count"] == 3
    names = [c["knowledge"] for c in out["candidates"]]
    assert names == ["偶数", "某书第 3 页数据", "求导法则"]
    assert [c["id"] for c in out["candidates"]] == ["c1", "c2", "c3"]
    # 信息类：不勾选、模型类型回落 concept_only
    assert out["candidates"][1]["kind"] == "information"
    assert out["candidates"][1]["selected"] is False
    assert out["candidates"][1]["model_hint"] == "concept_only"
    # 知识类：默认勾选
    assert out["candidates"][0]["selected"] is True
    assert out["candidates"][2]["model_hint"] == "relation_with_context"
    # 提示词包含材料正文与知识/信息判别要求
    prompt_text = str(llm.calls[0][0]["content"]) + str(llm.calls[0][1]["content"])
    assert "知识" in prompt_text and "信息" in prompt_text
    assert "偶数是能被2整除的整数" in prompt_text


def test_extract_candidates_llm_failure_falls_back_to_heuristic():
    class Boom(Exception):
        pass

    llm = FakeStructuredLLM(exc=Boom("network down"))

    async def _run():
        return await extract_candidates(
            {"title": "教材", "kind": "text", "text": "# 奇数\n奇数不能被2整除。\n## 质数\n质数只有1和它本身两个因数。"},
            llm=llm,
        )

    out = __import__("asyncio").run(_run())
    assert out["status"] == "fallback"
    assert out["warnings"]
    names = [c["knowledge"] for c in out["candidates"]]
    assert "奇数" in names
    assert "质数" in names
    assert all(c["source"] == "fallback" for c in out["candidates"])


def test_extract_candidates_llm_empty_result_falls_back():
    llm = FakeStructuredLLM(CandidateList(candidates=[]))
    out = __import__("asyncio").run(
        extract_candidates({"text": "1. 任意角的三角函数\n三角函数描述角与比值的关系。", "kind": "text"}, llm=llm)
    )
    assert out["status"] == "fallback"
    assert out["candidates"]


def test_extract_candidates_rejects_short_material():
    with pytest.raises(InvalidInputError):
        __import__("asyncio").run(extract_candidates({"text": "太短"}, llm=FakeStructuredLLM()))


def test_heuristic_candidates_definition_sentence():
    items = heuristic_candidates("导数是函数在某一点的瞬时变化率。\n函数的极限描述自变量趋近某值时的变化趋势。")
    names = [c["knowledge"] for c in items]
    assert "导数" in names
    assert len(items) <= 8
    assert all(c["evidence"] for c in items)


def test_extract_candidates_accepts_dict_payload_with_functions_calling_shape():
    llm = FakeStructuredLLM(
        {"candidates": [{"knowledge": "正外部性", "kind": "knowledge", "model_hint": "concept_only"}]}
    )
    out = __import__("asyncio").run(
        extract_candidates("正外部性是指个体的行为给第三方带来未补偿的收益。", llm=llm)
    )
    assert out["candidates"][0]["knowledge"] == "正外部性"
    assert out["material_title"] == "粘贴文本"


def test_clean_name_keeps_terms_with_chinese_numerals():
    from backend.agents.scout.graph import _clean_name

    assert _clean_name("一元一次方程") == "一元一次方程"
    assert _clean_name("单元测试") == "单元测试"
    assert _clean_name("第一章 导数") == "导数"
    assert _clean_name("1. 任意角的三角函数") == "任意角的三角函数"
    assert _clean_name("一、质数") == "质数"
    assert _clean_name("某书第 3 页数据") == "某书第 3 页数据"


def test_prompt_grounds_candidates_to_material_wording():
    llm = FakeStructuredLLM(
        CandidateList(
            candidates=[
                CandidateItem(
                    knowledge="一元一次方程",
                    kind="knowledge",
                    model_hint="concept_only",
                    reason="原文术语",
                    evidence="一元一次方程是指只含有一个未知数",
                )
            ]
        )
    )
    out = __import__("asyncio").run(
        extract_candidates(
            {
                "title": "一元一次方程",
                "kind": "text",
                "text": "一元一次方程是指只含有一个未知数，并且未知数的次数都是 1 的整式方程。",
            },
            llm=llm,
        )
    )
    assert out["status"] == "ok"
    assert out["warnings"] == []
    system = str(llm.calls[0][0]["content"])
    user = str(llm.calls[0][1]["content"])
    assert "贴合材料原文" in system
    assert "保留原文的全部限定语" in system
    assert "禁止截断、缩写、改名或泛化" in system
    assert "材料正文没有讲到" in system
    assert "evidence" in system and "逐字" in system
    assert "自检" in system
    assert "核心主题" in user
    assert "不得截断、改名或泛化" in user


def test_truncated_fragment_candidate_is_dropped_with_warning():
    text = (
        "一元一次方程是指只含有一个未知数，并且未知数的次数都是 1 的整式方程，一般形式为 ax + b = 0（a ≠ 0）。\n"
        "解一元一次方程的一般步骤是：去分母、去括号、移项、合并同类项、系数化为 1。"
    )
    llm = FakeStructuredLLM(
        CandidateList(
            candidates=[
                CandidateItem(
                    knowledge="次方程",
                    kind="knowledge",
                    model_hint="concept_only",
                    reason="从原文截断的片段",
                    evidence="一元一次方程是指只含有一个未知数",
                ),
                CandidateItem(
                    knowledge="一元一次方程",
                    kind="knowledge",
                    model_hint="concept_only",
                    reason="原文术语",
                    evidence="一元一次方程是指只含有一个未知数",
                ),
            ]
        )
    )
    out = __import__("asyncio").run(
        extract_candidates({"title": "一元一次方程", "kind": "text", "text": text}, llm=llm)
    )
    names = [c["knowledge"] for c in out["candidates"]]
    assert names == ["一元一次方程"]
    assert out["status"] == "ok"
    assert out["candidates"][0]["id"] == "c1"
    assert any("剔除" in w and "次方程" in w for w in out["warnings"])


def test_standalone_terms_and_summarized_names_are_kept():
    text = "导数是函数在某一点的瞬时变化率。\n求导法则：和差积商运算法则。"
    llm = FakeStructuredLLM(
        {
            "candidates": [
                {
                    "knowledge": "导数",
                    "kind": "knowledge",
                    "model_hint": "concept_only",
                    "evidence": "导数是函数在某一点的瞬时变化率",
                },
                {
                    "knowledge": "求导法则",
                    "kind": "knowledge",
                    "model_hint": "relation_with_context",
                    "evidence": "求导法则：和差积商运算法则",
                },
                {
                    "knowledge": "求导运算法则",
                    "kind": "knowledge",
                    "model_hint": "relation_with_context",
                    "evidence": "求导法则：和差积商运算法则",
                },
            ]
        }
    )
    out = __import__("asyncio").run(
        extract_candidates({"title": "导数", "kind": "text", "text": text}, llm=llm)
    )
    names = [c["knowledge"] for c in out["candidates"]]
    assert names == ["导数", "求导法则", "求导运算法则"]
    assert out["warnings"] == []


def test_all_truncated_candidates_fall_back_to_heuristic():
    text = "一元一次方程是指只含有一个未知数，并且未知数的次数都是 1 的整式方程。"
    llm = FakeStructuredLLM(
        CandidateList(
            candidates=[
                CandidateItem(
                    knowledge="次方程",
                    kind="knowledge",
                    model_hint="concept_only",
                    reason="截断片段",
                    evidence="一元一次方程是指只含有一个未知数",
                )
            ]
        )
    )
    out = __import__("asyncio").run(
        extract_candidates({"title": "一元一次方程", "kind": "text", "text": text}, llm=llm)
    )
    assert out["status"] == "fallback"
    assert any(c["knowledge"] == "一元一次方程" for c in out["candidates"])
