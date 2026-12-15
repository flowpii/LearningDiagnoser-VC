# tests/test_llm_factory.py
import pytest
from langchain_core.language_models import BaseChatModel
from langchain_core.runnables import Runnable
from pydantic import BaseModel

from backend.core.llm_factory import LLMFactory


class Demo(BaseModel):
    name: str


def test_get_llm_returns_chat_model():
    LLMFactory.clear_cache()
    llm = LLMFactory.get_llm("architect")
    assert isinstance(llm, BaseChatModel)


def test_get_llm_same_params_cached():
    LLMFactory.clear_cache()
    llm = LLMFactory.get_llm("critic")
    assert LLMFactory.get_llm("critic") is llm


def test_unknown_agent_type_raises():
    with pytest.raises(ValueError):
        LLMFactory.get_llm("not_exist")


def test_structured_llm_is_runnable():
    LLMFactory.clear_cache()
    r = LLMFactory.get_structured_llm("architect", Demo)
    assert isinstance(r, Runnable)


def test_clear_cache_empties_instances():
    LLMFactory.clear_cache()
    LLMFactory.get_llm("intent")
    assert len(LLMFactory._instances) > 0
    LLMFactory.clear_cache()
    assert len(LLMFactory._instances) == 0
