# tests/test_logger.py
import logging

from backend.core.logger import get_logger


def test_fmt_event_only():
    log = get_logger("test.fmt")
    assert log._fmt("agent.started") == "agent.started"


def test_fmt_with_kwargs():
    log = get_logger("test.fmt")
    assert log._fmt("agent.started", agent_type="architect", slots=27) == (
        "agent.started | agent_type='architect' slots=27"
    )


def test_info_writes_structured_message(caplog):
    log = get_logger("test.info")
    with caplog.at_level(logging.INFO, logger="test.info"):
        log.info("pipeline.done", fully_valid=True)
    assert any("pipeline.done | fully_valid=True" in r.message for r in caplog.records)


def test_error_with_exc_info_does_not_drop_context(caplog):
    log = get_logger("test.error")
    with caplog.at_level(logging.ERROR, logger="test.error"):
        log.error("agent.failed", agent_type="critic")
    assert any("agent_type='critic'" in r.message for r in caplog.records)
