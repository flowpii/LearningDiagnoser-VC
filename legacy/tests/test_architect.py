"""用假 LLM 覆盖四条分支：一次过、语义重试、传输重试、降级。"""
import json
from pathlib import Path

import pytest

from learningdiagnoser.agents.architect import Architect, LlmError, Request, degrade, request_hash
from learningdiagnoser.core.exceptions import RetryableLlmError
from learningdiagnoser.core.llm import FakeLlm
from learningdiagnoser.schema.issue import Issue

DATA = Path(__file__).parent / "fixtures" / "gold"


class FlakyLlm:
    """前 failures 次丢可重试错误（429/5xx），之后交回正常载荷。"""

    def __init__(self, failures: int, payload: str) -> None:
        self.failures = failures
        self.payload = payload
        self.calls = 0

    async def complete_json(self, *, system: str, user: str, schema_hint: str) -> str:
        self.calls += 1
        if self.calls <= self.failures:
            raise RetryableLlmError("DeepSeek 返回 HTTP 429（可重试）")
        return self.payload


def gold(name: str) -> str:
    return (DATA / name).read_text(encoding="utf-8")


async def no_sleep(_seconds: float) -> None:
    return None


def make_architect(payloads: list[str]) -> tuple[Architect, FakeLlm]:
    fake = FakeLlm(payloads)
    return Architect(fake, sleep=no_sleep), fake


@pytest.mark.asyncio
async def test_first_attempt_ok():
    arch, fake = make_architect([gold("gold_01_hybrid_recall.json")])
    result = await arch.build(Request(knowledge="Hybrid 召回", learner_profile={}))
    assert result.ok and result.semantic_attempts == 1
    assert len(fake.calls) == 1
    assert "previous_errors" not in fake.calls[0]["user"]


@pytest.mark.asyncio
async def test_semantic_retry_injects_errors_only():
    bad = json.loads(gold("gold_01_hybrid_recall.json"))
    bad["submodels"][0]["output_space"]["negative"] = []
    arch, fake = make_architect([json.dumps(bad), gold("gold_01_hybrid_recall.json")])

    result = await arch.build(Request(knowledge="Hybrid 召回", learner_profile={}))

    assert result.ok and result.semantic_attempts == 2
    second = json.loads(fake.calls[1]["user"])
    assert second["previous_errors"][0]["rule"] == "R2"
    assert set(second["previous_errors"][0]) == {"rule", "code", "path", "message"}


@pytest.mark.asyncio
async def test_semantic_errors_are_capped():
    """errors 回灌要截断到 20 条，避免一次挂 80 条时 token 爆炸。"""
    bad = json.loads(gold("gold_01_hybrid_recall.json"))
    bad["submodels"][0]["materials_required"] = ["upper"]
    bad["deps"] = [{"from": f"sm_ghost_{i}", "to": "sm1", "kind": "bad"} for i in range(40)]
    arch, fake = make_architect([json.dumps(bad), gold("gold_01_hybrid_recall.json")])

    result = await arch.build(Request(knowledge="Hybrid 召回", learner_profile={}))

    assert result.ok
    errors = json.loads(fake.calls[1]["user"])["previous_errors"]
    assert len(errors) == 20


def test_error_message_is_truncated():
    arch = Architect(FakeLlm([]))
    prompt = json.loads(arch._user_prompt(
        Request(knowledge="k", learner_profile={}),
        [Issue("R0", "knowledge_class_invalid", "/knowledge_class", "字" * 500)],
    ))
    assert len(prompt["previous_errors"][0]["message"]) == 120


@pytest.mark.asyncio
async def test_transport_retry_on_broken_json():
    arch, fake = make_architect(["这不是 JSON", gold("gold_01_hybrid_recall.json")])
    result = await arch.build(Request(knowledge="Hybrid 召回", learner_profile={}))
    assert result.ok and result.transport_attempts == 2
    assert "previous_errors" not in fake.calls[1]["user"]


@pytest.mark.asyncio
async def test_transport_exhausted_raises():
    arch, _ = make_architect(["坏", "坏", "坏"])
    with pytest.raises(LlmError):
        await arch.build(Request(knowledge="Hybrid 召回", learner_profile={}))


@pytest.mark.asyncio
async def test_rate_limit_is_retried_not_semantic_retried():
    """429 应该走传输重试（同一个 prompt 重发），而不是走语义重试（换 prompt 重写）。"""
    fake = FlakyLlm(failures=2, payload=gold("gold_01_hybrid_recall.json"))

    result = await Architect(fake, sleep=no_sleep).build(
        Request(knowledge="Hybrid 召回", learner_profile={})
    )

    assert result.ok
    assert result.transport_attempts == 3      # 2 次 429 + 1 次成功
    assert result.semantic_attempts == 1       # 靶图一次就合法，没触发语义重试


@pytest.mark.asyncio
async def test_rate_limit_exhausted_becomes_llm_error():
    fake = FlakyLlm(failures=99, payload=gold("gold_01_hybrid_recall.json"))

    with pytest.raises(LlmError, match="传输层重试耗尽"):
        await Architect(fake, sleep=no_sleep).build(
            Request(knowledge="Hybrid 召回", learner_profile={})
        )
    assert fake.calls == 3                     # 受 settings.transport_attempts 控制，不无限重试


@pytest.mark.asyncio
async def test_degrade_to_concept_only_after_exhausted_retries():
    bad = json.loads(gold("gold_03_recall_strategy.json"))
    bad["submodels"][2]["relation_type"] = None          # 每次都会挂 R3
    payloads = [json.dumps(bad)] * 3
    arch, _ = make_architect(payloads)

    result = await arch.build(Request(knowledge="召回策略", learner_profile={}))

    assert result.status == "degraded"
    assert result.semantic_attempts == 3
    assert result.warnings
    assert result.graph["exit"] and len(result.graph["submodels"]) == 3


@pytest.mark.asyncio
async def test_degraded_graph_is_draft_never_confirmed():
    """降级图没经过人确认，status 只能是 draft，否则「人工确认率」统计会失真。"""
    bad = json.loads(gold("gold_02_recall_vs_precision.json"))
    bad["submodels"][0]["contrast_set"] = []
    arch, _ = make_architect([json.dumps(bad)] * 3)

    result = await arch.build(Request(knowledge="召回率", learner_profile={}))

    assert result.status == "degraded"
    assert result.graph["status"] == "draft"


def test_degrade_without_relation_requires_human():
    g = {"knowledge_class": "relation_with_context",
         "submodels": [{"id": "sm1", "role": "input_concept",
                        "model_type": "discriminative"}]}
    graph, warnings, need_human = degrade(g, [])
    assert graph == {} and need_human is True and warnings


def test_degrade_concept_only_keeps_entry_exit_consistent():
    g = json.loads(gold("gold_02_recall_vs_precision.json"))
    graph, warnings, need_human = degrade(g, [])
    assert need_human is False
    assert graph["entry"] == graph["exit"] == [graph["submodels"][0]["id"]]


def test_request_hash_is_stable_and_sensitive():
    a = Request(knowledge="Hybrid 召回", learner_profile={"level": 0})
    b = Request(knowledge="Hybrid 召回", learner_profile={"level": 0})
    c = Request(knowledge="Hybrid 召回", learner_profile={"level": 3})
    assert request_hash(a) == request_hash(b)
    assert request_hash(a) != request_hash(c)
