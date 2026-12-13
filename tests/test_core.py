"""core 四件套 + schema 的契约测试：默认值只此一处、日志字段固定、退避与替身行为可断言。"""
import asyncio
import json
from dataclasses import FrozenInstanceError

import pytest

from learningdiagnoser.core.config import Settings, settings
from learningdiagnoser.core.exceptions import EduError, LlmError, ValidationFailed
from learningdiagnoser.core.llm import FakeLlm, LlmClient
from learningdiagnoser.core.logging import get_logger
from learningdiagnoser.core.retry import call_with_backoff
from learningdiagnoser.schema.issue import Issue
from learningdiagnoser.schema.material import Material


# ---------------- config ----------------
def test_settings_defaults():
    s = Settings()
    assert s.model == "deepseek-v3"
    assert s.max_concurrency == 6
    assert s.shard_timeout_s == 30.0
    assert s.semantic_retries == 2
    assert s.transport_attempts == 3


def test_settings_is_frozen():
    with pytest.raises(FrozenInstanceError):
        setattr(settings, "model", "别的模型")


def test_settings_from_env_overrides():
    s = Settings.from_env({
        "LD_MODEL": "m2",
        "LD_MAX_CONCURRENCY": "2",
        "LD_SHARD_TIMEOUT_S": "1.5",
        "LD_SEMANTIC_RETRIES": "0",
        "LD_TRANSPORT_ATTEMPTS": "5",
    })
    assert s == Settings(model="m2", max_concurrency=2, shard_timeout_s=1.5,
                         semantic_retries=0, transport_attempts=5)


# ---------------- exceptions ----------------
def test_exception_hierarchy_and_issues():
    issue = Issue("R2", "negative_empty", "/submodels/0/output_space/negative", "判别模型必须有负概念")
    err = ValidationFailed([issue])
    assert isinstance(err, EduError)
    assert err.issues == [issue]
    assert issubclass(LlmError, EduError)
    assert "1 条问题" in str(err)


# ---------------- logging ----------------
def test_json_logger_emits_fixed_fields(capsys):
    logger = get_logger("core.unit")
    logger.info("材料已生成", extra={"extra_fields": {"submodel_id": "sm1"}})

    line = capsys.readouterr().err.strip().splitlines()[-1]
    payload = json.loads(line)

    assert payload["level"] == "INFO"
    assert payload["logger"] == "learningdiagnoser.core.unit"
    assert payload["msg"] == "材料已生成"
    assert payload["extra_fields"] == {"submodel_id": "sm1"}


# ---------------- retry ----------------
@pytest.mark.asyncio
async def test_call_with_backoff_retries_then_succeeds():
    calls = {"n": 0}
    waits: list[float] = []

    async def fn():
        calls["n"] += 1
        if calls["n"] < 3:
            raise TimeoutError("慢")
        return "ok"

    async def fake_sleep(seconds: float) -> None:
        waits.append(seconds)

    assert await call_with_backoff(fn, attempts=4, base=0.5, sleep=fake_sleep) == "ok"
    assert calls["n"] == 3
    assert waits == [0.5, 1.0]


@pytest.mark.asyncio
async def test_call_with_backoff_exhausts_and_raises_last():
    async def fn():
        raise TimeoutError("还是慢")

    async def fake_sleep(_seconds: float) -> None:
        return None

    with pytest.raises(TimeoutError):
        await call_with_backoff(fn, attempts=3, base=0.5, sleep=fake_sleep)


@pytest.mark.asyncio
async def test_call_with_backoff_does_not_swallow_other_errors():
    async def fn():
        raise ValueError("配置错")

    with pytest.raises(ValueError):
        await call_with_backoff(fn, attempts=3, retry_on=(TimeoutError,))


# ---------------- llm ----------------
@pytest.mark.asyncio
async def test_fake_llm_queue_mode_and_exhaustion():
    fake = FakeLlm(["a", "b"], delay=0)
    assert await fake.complete_json(system="s", user='{"knowledge": "k"}', schema_hint="h") == "a"
    assert await fake.complete_json(system="s", user="{}", schema_hint="h") == "b"
    with pytest.raises(AssertionError):
        await fake.complete_json(system="s", user="{}", schema_hint="h")

    assert len(fake.calls) == 3
    assert fake.calls[0]["user"] == '{"knowledge": "k"}'
    assert fake.calls[0]["knowledge"] == "k"
    assert fake.inflight == 0


@pytest.mark.asyncio
async def test_fake_llm_echo_mode_builds_material():
    fake = FakeLlm(delay=0)
    user = json.dumps({"submodel": {"id": "sm1"}, "material_type": "positive"})

    body = json.loads(await fake.complete_json(system="s", user=user, schema_hint="h"))

    assert body["submodel_id"] == "sm1"
    assert body["type"] == "positive"
    assert fake.calls[0]["material_type"] == "positive"


@pytest.mark.asyncio
async def test_fake_llm_tracks_peak_and_injects_failures():
    fake = FakeLlm(delay=0.01, fail_on={"sm3/factor"})
    ok_user = json.dumps({"submodel": {"id": "sm1"}, "material_type": "upper"})
    bad_user = json.dumps({"submodel": {"id": "sm3"}, "material_type": "factor"})

    await asyncio.gather(*[fake.complete_json(system="s", user=ok_user, schema_hint="h") for _ in range(4)])
    assert fake.peak == 4

    with pytest.raises(RuntimeError):
        await fake.complete_json(system="s", user=bad_user, schema_hint="h")
    assert fake.inflight == 0


# ---------------- schema ----------------
def test_material_defaults_live_in_schema():
    m = Material("m1", "sm1", "factor", "t", "c")
    assert m.source == "generated"
    assert m.warnings == []
    assert m.variables == []
    assert m.relation_type is None


def test_agents_reuse_core_and_schema_definitions():
    from learningdiagnoser.agents import architect, material_smith

    assert material_smith.Material is Material          # 不再各写一份
    assert architect.LlmClient is LlmClient
    assert material_smith.LlmClient is LlmClient
    assert architect.LlmError is LlmError
