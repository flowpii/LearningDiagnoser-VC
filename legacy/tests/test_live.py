"""真实客户端的离线测试：只验请求形状与错误映射，测试里绝不联网。

真实调用放在 scripts/run_architect_live.py，那里才需要真凭据。
"""
import json
import os
import urllib.error
from collections.abc import Callable, Mapping
from typing import Any

import pytest

from learningdiagnoser.core.env import load_dotenv, parse_dotenv
from learningdiagnoser.core.exceptions import LlmError, RetryableLlmError
from learningdiagnoser.core.live import RETRYABLE_STATUS, DeepSeekLlm, extract_content

Call = dict[str, Any]


def recording_transport(
    calls: list[Call],
    *,
    status: int = 200,
    body: str | None = None,
    raises: BaseException | None = None,
) -> Callable[[str, Mapping[str, str], bytes, float], tuple[int, str]]:
    """假传输层：记录请求，按设定返回或抛异常。"""
    def transport(url: str, headers: Mapping[str, str], payload: bytes, timeout: float) -> tuple[int, str]:
        calls.append({"url": url, "headers": dict(headers),
                      "body": json.loads(payload.decode("utf-8")), "timeout": timeout})
        if raises is not None:
            raise raises
        if body is not None:
            return status, body
        return status, json.dumps({"choices": [{"message": {"content": '{"ok": 1}'}}]})
    return transport


# ---------------- 请求形状 ----------------
async def test_request_shape_is_openai_compatible():
    calls: list[Call] = []
    llm = DeepSeekLlm(key="placeholder", base_url="https://example.test/v1/",
                      transport=recording_transport(calls), timeout_s=7.5)

    raw = await llm.complete_json(system="S", user="U", schema_hint='{"a": 1}')

    assert raw == '{"ok": 1}'
    call = calls[0]
    assert call["url"] == "https://example.test/v1/chat/completions"   # 结尾斜杠被规整
    assert call["headers"]["Authorization"] == "Bearer placeholder"
    assert call["body"]["response_format"] == {"type": "json_object"}
    assert [m["role"] for m in call["body"]["messages"]] == ["system", "user"]
    assert '{"a": 1}' in call["body"]["messages"][0]["content"]
    assert call["timeout"] == 7.5


async def test_http_error_becomes_llm_error_and_hides_key():
    calls: list[Call] = []
    llm = DeepSeekLlm(key="placeholder", transport=recording_transport(
        calls, status=401, body='{"error":"invalid api key"}'))

    with pytest.raises(LlmError) as exc:
        await llm.complete_json(system="S", user="U", schema_hint="{}")

    text = str(exc.value)
    assert "401" in text and "invalid api key" in text
    assert "placeholder" not in text          # headers 里的 key 绝不能进异常文本


async def test_rate_limit_is_retryable_but_auth_is_not():
    """429/5xx 要能被退避重试捕获；401 重发一万次也是错的，必须是不可重试的 LlmError。"""
    throttled = DeepSeekLlm(key="placeholder", transport=recording_transport(
        [], status=429, body='{"error":"rate limited"}'))
    with pytest.raises(RetryableLlmError):
        await throttled.complete_json(system="S", user="U", schema_hint="{}")

    unauthorized = DeepSeekLlm(key="placeholder", transport=recording_transport(
        [], status=401, body='{"error":"invalid api key"}'))
    with pytest.raises(LlmError) as exc:
        await unauthorized.complete_json(system="S", user="U", schema_hint="{}")
    assert not isinstance(exc.value, RetryableLlmError)


@pytest.mark.parametrize("status", sorted(RETRYABLE_STATUS))
async def test_every_declared_status_is_retryable(status: int):
    llm = DeepSeekLlm(key="placeholder", transport=recording_transport(
        [], status=status, body="{}"))

    with pytest.raises(RetryableLlmError):
        await llm.complete_json(system="S", user="U", schema_hint="{}")


async def test_connection_error_is_retryable():
    llm = DeepSeekLlm(key="placeholder", transport=recording_transport(
        [], raises=urllib.error.URLError("connection reset")))

    with pytest.raises(RetryableLlmError):
        await llm.complete_json(system="S", user="U", schema_hint="{}")


async def test_timeout_is_reraised_for_transport_retry():
    """Architect 的传输重试只认 TimeoutError / 可重试错误，超时不能包成最终失败。"""
    calls: list[Call] = []
    llm = DeepSeekLlm(key="placeholder", transport=recording_transport(
        calls, raises=TimeoutError("read timed out")))

    with pytest.raises(TimeoutError):
        await llm.complete_json(system="S", user="U", schema_hint="{}")


def test_missing_key_fails_at_construction(monkeypatch):
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)

    with pytest.raises(RuntimeError, match="DEEPSEEK_API_KEY"):
        DeepSeekLlm()


# ---------------- 响应解析 ----------------
@pytest.mark.parametrize(("raw", "hint"), [
    ("not json", "不是 JSON"),
    ('{"choices": []}', "缺少 choices"),
    ('{"choices": [{}]}', "message.content"),
    ('{"choices": [{"message": {"content": 42}}]}', "message.content"),
])
def test_extract_content_rejects_bad_shapes(raw: str, hint: str):
    with pytest.raises(LlmError, match=hint):
        extract_content(raw)


# ---------------- .env 解析 ----------------
def test_parse_dotenv_skips_comments_and_strips_quotes():
    text = '# 注释\n\nA=1\nB="two words"\n非法行\nC= x \n'
    assert parse_dotenv(text) == {"A": "1", "B": "two words", "C": "x"}


def test_load_dotenv_does_not_override_existing(tmp_path, monkeypatch):
    monkeypatch.setenv("A", "from-env")
    monkeypatch.delenv("B", raising=False)
    path = tmp_path / ".env"
    path.write_text("A=from-file\nB=from-file\n", encoding="utf-8")

    added = load_dotenv(path)

    assert added == {"B": "from-file"}
    assert os.environ["A"] == "from-env"


def test_load_dotenv_is_noop_without_file(tmp_path):
    assert load_dotenv(tmp_path / "missing.env") == {}
