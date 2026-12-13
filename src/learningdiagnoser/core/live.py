"""真实 LLM 客户端：DeepSeek 的 OpenAI 兼容 chat/completions。

只用标准库（urllib + asyncio.to_thread），不引第三方依赖；
凭据从环境变量读（core.config.api_key），源码与仓库里不留 key。
transport 可注入，因此测试能在不联网的前提下验证请求形状与错误映射。
"""
from __future__ import annotations

import asyncio
import json
import socket
import urllib.error
import urllib.request
from collections.abc import Callable, Mapping
from typing import Any

from learningdiagnoser.core.config import (
    DEEPSEEK_BASE_URL,
    DEEPSEEK_MODEL_CHAT,
    api_key,
)
from learningdiagnoser.core.exceptions import LlmError, RetryableLlmError

# 这些状态码重发有意义（限流/网关/容量），其余 4xx 重发只会白烧配额
RETRYABLE_STATUS = frozenset({408, 409, 425, 429, 500, 502, 503, 504})

# (url, headers, body, timeout) -> (status, text)
Transport = Callable[[str, Mapping[str, str], bytes, float], tuple[int, str]]


def urllib_post(url: str, headers: Mapping[str, str], body: bytes, timeout: float) -> tuple[int, str]:
    """默认传输层：HTTP 错误码也当正常返回（交给上层判），超时/连接失败才抛。"""
    request = urllib.request.Request(url, data=body, headers=dict(headers), method="POST")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return int(response.status), response.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:      # 401/429/500 也带响应体，别丢掉诊断信息
        return int(exc.code), exc.read().decode("utf-8", "replace")


class DeepSeekLlm:
    """把 (system, user, schema_hint) 变成一次 JSON 模式对话，返回 content 字符串。"""

    def __init__(
        self,
        *,
        model: str | None = None,
        base_url: str | None = None,
        timeout_s: float = 60.0,
        transport: Transport | None = None,
        key: str | None = None,
    ) -> None:
        # 缺 key 就在构造时报错：宁可启动失败，也不要跑到一半才发现
        self._key = key if key is not None else api_key()
        self._model = model or DEEPSEEK_MODEL_CHAT
        self._base_url = (base_url or DEEPSEEK_BASE_URL).rstrip("/")
        self._timeout_s = timeout_s
        self._transport = transport or urllib_post

    async def complete_json(self, *, system: str, user: str, schema_hint: str) -> str:
        payload: dict[str, Any] = {
            "model": self._model,
            "messages": [
                {"role": "system", "content": f"{system}\n\n只输出 JSON，形状：{schema_hint}"},
                {"role": "user", "content": user},
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.2,
        }
        headers = {
            "Authorization": f"Bearer {self._key}",
            "Content-Type": "application/json",
        }
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")

        try:
            status, text = await asyncio.to_thread(
                self._transport, f"{self._base_url}/chat/completions", headers, body, self._timeout_s
            )
        except (TimeoutError, socket.timeout) as exc:
            # 交给 Architect 的传输重试：TimeoutError 是它显式重试的异常
            raise TimeoutError(f"DeepSeek 超时（{self._timeout_s}s）") from exc
        except urllib.error.URLError as exc:
            # 连接被重置、DNS 抖动：属于可重试范畴，交给退避重试
            raise RetryableLlmError(f"DeepSeek 连接失败：{exc.reason}") from exc

        if status in RETRYABLE_STATUS:
            raise RetryableLlmError(f"DeepSeek 返回 HTTP {status}（可重试）：{text[:200]}")
        if status != 200:
            # 认证/参数错误：重试无意义，直接失败
            raise LlmError(f"DeepSeek 返回 HTTP {status}：{text[:200]}")
        return extract_content(text)


def extract_content(raw: str) -> str:
    """从 chat/completions 响应里取 message.content；形状不对就报错，不猜。"""
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise LlmError(f"DeepSeek 响应不是 JSON：{exc}") from exc
    choices = data.get("choices") if isinstance(data, dict) else None
    if not isinstance(choices, list) or not choices:
        raise LlmError("DeepSeek 响应缺少 choices")
    first = choices[0]
    message = first.get("message") if isinstance(first, dict) else None
    content = message.get("content") if isinstance(message, dict) else None
    if not isinstance(content, str):
        raise LlmError("DeepSeek 响应缺少 message.content")
    return content
