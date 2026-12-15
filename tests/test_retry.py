# tests/test_retry.py
# 三层兜底验证：重试 → Agent 级降级 → 系统级兜底（离线，无网络）。
import asyncio

import pytest

import backend.core.retry as retry_mod
from backend.core.exceptions import (
    InvalidInputError,
    LLMAPIError,
    RetryableLlmError,
)
from backend.core.retry import with_retry


@pytest.fixture(autouse=True)
def _fast_retry(monkeypatch):
    monkeypatch.setattr(retry_mod, "RETRY_DELAYS", [0.0, 0.0])
    monkeypatch.setattr(retry_mod, "TIMEOUT_PER_ATTEMPT", 5.0)


async def test_success_returns_immediately():
    calls = []

    @with_retry(agent_type="architect")
    async def ok():
        calls.append(1)
        return {"graph": {"id": "tg1"}}

    assert await ok() == {"graph": {"id": "tg1"}}
    assert len(calls) == 1


async def test_retryable_error_retries_then_succeeds():
    calls = []

    @with_retry(agent_type="architect")
    async def flaky():
        calls.append(1)
        if len(calls) < 3:
            raise LLMAPIError("429")
        return {"ok": True}

    assert await flaky() == {"ok": True}
    assert len(calls) == 3


async def test_non_retryable_error_raises_without_retry():
    calls = []

    @with_retry(agent_type="architect")
    async def bad():
        calls.append(1)
        raise InvalidInputError("empty knowledge")

    with pytest.raises(InvalidInputError):
        await bad()
    assert len(calls) == 1


async def test_exhausted_retries_fall_into_agent_fallback():
    calls = []

    @with_retry(agent_type="architect")
    async def always_fail():
        calls.append(1)
        raise RetryableLlmError("503", status_code=503)

    result = await always_fail()
    assert len(calls) == 3  # MAX_RETRIES + 1
    assert result["fallback_used"] is True
    assert result["graph"] is None
    assert result["status"] == "failed"


async def test_unknown_agent_type_falls_to_system_fallback():
    @with_retry(agent_type="not_an_agent")
    async def always_fail():
        raise LLMAPIError("boom")

    result = await always_fail()
    assert result["system_fallback"] is True
    assert result["agent_type"] == "not_an_agent"


async def test_timeout_triggers_retry_then_fallback(monkeypatch):
    monkeypatch.setattr(retry_mod, "TIMEOUT_PER_ATTEMPT", 0.01)
    calls = []

    @with_retry(agent_type="critic")
    async def slow():
        calls.append(1)
        await asyncio.sleep(1)
        return {"late": True}

    result = await slow()
    assert len(calls) == 3
    assert result["fallback_used"] is True
    assert result["critic_report"]["passed"] is False
