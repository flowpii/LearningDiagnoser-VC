# tests/test_knowledge.py
# 知识点清洗（G1）：extract_knowledge 纯函数 + 统一入口 build_graph/full_pipeline 接线。
import pytest

from backend.api.v1 import unified_chat
from backend.api.v1.unified_chat import UnifiedChatRequest
from backend.core.knowledge import extract_knowledge
from backend.core.orchestrator import run_pipeline


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("我想学求导法则", "求导法则"),
        ("我想学求导法则。", "求导法则"),
        ("我想学习一下求导法则！", "求导法则"),
        ("我要学习 导数的定义", "导数的定义"),
        ("帮我学一下「求导法则」", "求导法则"),
        ("怎么学求导法则？", "求导法则"),
        ("请问什么是向量召回", "什么是向量召回"),
        (" 求导法则 ", "求导法则"),
        ("学习观", "学习观"),
        ("求导法则", "求导法则"),
        ("我想学", "我想学"),
        ("", ""),
    ],
)
def test_extract_knowledge(raw, expected):
    assert extract_knowledge(raw) == expected


async def test_run_pipeline_cleans_knowledge():
    received: dict = {}

    async def _architect(knowledge, *, knowledge_class="auto", max_repair=2):
        received["knowledge"] = knowledge
        return {
            "graph": {"knowledge_class": "concept_only", "submodels": []},
            "status": "ok",
            "issues": [],
            "attempt": 1,
        }

    async def _smith(graph):
        return {"materials": [], "issues": [], "degraded_count": 0, "slot_count": 0}

    async def _critic(graph, materials):
        return {"scores": {}, "issues": [], "passed": True}

    result = await run_pipeline(
        "我想学求导法则",
        architect_fn=_architect,
        material_smith_fn=_smith,
        critic_fn=_critic,
    )
    assert received["knowledge"] == "求导法则"
    assert result["knowledge"] == "求导法则"


async def test_unified_chat_build_graph_passes_cleaned_knowledge(monkeypatch):
    captured: dict = {}

    async def _fake_architect(knowledge, **kwargs):
        captured["knowledge"] = knowledge
        return {"graph": {"knowledge": knowledge}, "status": "ok", "issues": [], "attempt": 1}

    monkeypatch.setattr(unified_chat, "run_architect", _fake_architect)
    req = UnifiedChatRequest(session_id="s1", message="我想学求导法则")
    events = [ev async for ev in unified_chat._stream_build_graph(req)]
    assert captured["knowledge"] == "求导法则"
    assert "求导法则" in events[-1]["data"]


async def test_unified_chat_pipeline_passes_cleaned_knowledge(monkeypatch):
    captured: dict = {}

    async def _fake_iter(knowledge, **kwargs):
        captured["knowledge"] = knowledge
        yield ("progress", "architect")
        raise RuntimeError("stop here")

    monkeypatch.setattr(unified_chat, "iter_pipeline", _fake_iter)
    monkeypatch.setattr(
        unified_chat, "AsyncSessionLocal", lambda: None
    )  # 不会走到落库（fake iter 抛错）
    req = UnifiedChatRequest(session_id="s1", message="我想学求导法则")
    events = [ev async for ev in unified_chat._stream_pipeline(req, {"user_id": "u1"})]
    assert captured["knowledge"] == "求导法则"
    assert any("error" in ev["data"] for ev in events)
