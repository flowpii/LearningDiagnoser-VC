# tests/test_orchestrator.py
# Orchestrator 验证：意图路由 + 全链路串联 + fully_valid 三条件（agent 函数注入 Fake）。
import pytest

from backend.agents.critic.prompts import DIMENSION_KEYS
from backend.core.exceptions import InvalidInputError
from backend.core.orchestrator import iter_pipeline, recognize_intent, run_pipeline


def _graph() -> dict:
    return {
        "knowledge_class": "concept_only",
        "submodels": [
            {
                "id": "sm1",
                "role": "input_concept",
                "model_type": "discriminative",
                "materials_required": ["upper", "positive", "negative", "verify"],
            }
        ],
        "deps": [],
        "entry": ["sm1"],
        "exit": ["sm1"],
    }


def _materials() -> list[dict]:
    return [
        {
            "material_id": "mat_sm1_positive_1",
            "submodel_id": "sm1",
            "type": "positive",
            "title": "正例",
            "content": "x",
            "source": "generated",
        }
    ]


async def _ok_architect(knowledge, *, knowledge_class="auto", max_repair=2):
    return {"graph": _graph(), "status": "ok", "issues": [], "warnings": [], "attempt": 1}


async def _ok_smith(graph):
    return {
        "materials": _materials(),
        "issues": [],
        "degraded_count": 0,
        "slot_count": 1,
        "status": "ok",
    }


async def _ok_critic(graph, materials):
    return {"scores": {k: 4.0 for k in DIMENSION_KEYS}, "issues": [], "passed": True}


async def test_pipeline_fully_valid():
    result = await run_pipeline(
        "向量召回",
        architect_fn=_ok_architect,
        material_smith_fn=_ok_smith,
        critic_fn=_ok_critic,
    )
    assert result["fully_valid"] is True
    assert result["status"] == "ok"
    assert result["slot_count"] == 1
    assert result["critic"]["passed"] is True
    assert result["duration_ms"] >= 0


async def test_pipeline_critic_fail_blocks_fully_valid():
    async def bad_critic(graph, materials):
        return {
            "scores": {},
            "issues": [
                {
                    "rule": "C5",
                    "code": "below_threshold",
                    "path": "/scores/anti_rote",
                    "message": "x",
                }
            ],
            "passed": False,
        }

    result = await run_pipeline(
        "向量召回",
        architect_fn=_ok_architect,
        material_smith_fn=_ok_smith,
        critic_fn=bad_critic,
    )
    assert result["fully_valid"] is False
    assert result["status"] == "degraded"
    assert result["critic"]["passed"] is False


async def test_pipeline_degraded_material_blocks_fully_valid():
    async def degraded_smith(graph):
        return {
            "materials": _materials(),
            "issues": [],
            "degraded_count": 1,
            "slot_count": 1,
            "status": "ok",
        }

    result = await run_pipeline(
        "向量召回",
        architect_fn=_ok_architect,
        material_smith_fn=degraded_smith,
        critic_fn=_ok_critic,
    )
    assert result["fully_valid"] is False
    assert result["status"] == "degraded"


async def test_pipeline_architect_failed_short_circuits():
    async def failed_architect(knowledge, *, knowledge_class="auto", max_repair=2):
        return {"fallback_used": True, "graph": None, "status": "failed", "error": "boom"}

    result = await run_pipeline(
        "向量召回",
        architect_fn=failed_architect,
        material_smith_fn=_ok_smith,
        critic_fn=_ok_critic,
    )
    assert result["status"] == "failed"
    assert result["fully_valid"] is False
    assert result["materials"] == []
    assert result["error"] == "boom"


async def test_recognize_intent_routes_build_graph():
    class FakeIntentLLM:
        async def ainvoke(self, messages):  # noqa: ANN001
            return {"intent": "build_graph", "reason": "只要求靶图"}

    assert await recognize_intent("只帮我拆个靶图", llm=FakeIntentLLM()) == "build_graph"


async def test_recognize_intent_invalid_falls_back_to_pipeline():
    class WeirdLLM:
        async def ainvoke(self, messages):  # noqa: ANN001
            return {"intent": "unknown_intent"}

    assert await recognize_intent("帮我学向量召回", llm=WeirdLLM()) == "full_pipeline"


async def test_recognize_intent_empty_message_raises():
    with pytest.raises(InvalidInputError):
        await recognize_intent("  ")


# ── C2：iter_pipeline 流式版全链路（SSE 进度来源）──
async def test_iter_pipeline_emits_progress_then_result():
    events = [
        (kind, payload)
        async for kind, payload in iter_pipeline(
            "向量召回",
            architect_fn=_ok_architect,
            material_smith_fn=_ok_smith,
            critic_fn=_ok_critic,
        )
    ]
    assert [(k, v) for k, v in events[:-1]] == [
        ("progress", "architect"),
        ("progress", "material_smith"),
        ("progress", "critic"),
    ]
    kind, result = events[-1]
    assert kind == "result"
    assert result["fully_valid"] is True
    assert result["status"] == "ok"


async def test_iter_pipeline_architect_failed_short_circuits():
    async def failed_architect(knowledge, *, knowledge_class="auto", max_repair=2):
        return {"fallback_used": True, "graph": None, "status": "failed", "error": "boom"}

    events = [
        (kind, payload)
        async for kind, payload in iter_pipeline(
            "向量召回",
            architect_fn=failed_architect,
            material_smith_fn=_ok_smith,
            critic_fn=_ok_critic,
        )
    ]
    assert len(events) == 2
    assert events[0] == ("progress", "architect")
    assert events[1][0] == "result"
    assert events[1][1]["status"] == "failed"


async def test_iter_pipeline_empty_knowledge_raises():
    with pytest.raises(InvalidInputError):
        async for _ in iter_pipeline("  "):
            pass

