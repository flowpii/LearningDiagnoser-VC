# tests/test_exceptions.py
import pytest

from backend.core.exceptions import (
    AgentExecutionError,
    AuthenticationError,
    DatabaseError,
    InvalidInputError,
    LearningDiagnoserError,
    LLMAPIError,
    PipelineError,
    RetryableLlmError,
    RuleValidationError,
)


def test_hierarchy():
    assert issubclass(LLMAPIError, LearningDiagnoserError)
    assert issubclass(RetryableLlmError, LLMAPIError)
    assert issubclass(AgentExecutionError, LearningDiagnoserError)
    assert issubclass(PipelineError, LearningDiagnoserError)
    assert issubclass(RuleValidationError, LearningDiagnoserError)
    assert issubclass(DatabaseError, LearningDiagnoserError)
    assert issubclass(InvalidInputError, LearningDiagnoserError)
    assert issubclass(AuthenticationError, LearningDiagnoserError)


def test_context_attributes():
    e = LLMAPIError("超时", agent_type="architect", details={"timeout": 30})
    assert e.agent_type == "architect"
    assert e.details == {"timeout": 30}
    assert str(e) == "超时"


def test_retryable_llm_error_carries_status_code():
    e = RetryableLlmError("429 限流", status_code=429, agent_type="architect")
    assert e.status_code == 429
    assert e.details["status_code"] == 429


def test_catch_all_with_base():
    with pytest.raises(LearningDiagnoserError) as ei:
        raise InvalidInputError("bad input")
    assert ei.value.details == {}


def test_auth_error_is_non_retryable_marker_only():
    # 认证错与可重试的 LLM 错误不属于同一分支（retry.py 里按类型分流）
    assert not issubclass(AuthenticationError, LLMAPIError)
