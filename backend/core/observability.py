# backend/core/observability.py
# 阶段 E3：可观测性（Langfuse）适配层（课件 Langfuse 指南学诊版）
#   - 配置驱动：settings.langfuse_enabled 且 public/secret key 非空才启用
#   - 未启用 / SDK 不可用：全部退化为 Noop（不 import langfuse、不触网、零开销）
#   - 启用：Langfuse v5（OTEL 风格）SDK 手动 trace：
#       with turn_trace(name="chat-stream", user_id=..., session_id=..., tags=[...]) as trace:
#           with trace.span("routing"): ...
#           trace.update(output=...)
#           trace.score("fully_valid", 1.0)
#     每轮 /chat/stream 一条 trace：propagate_attributes 带 user/session/tags，
#     observation(chain) 包住整轮，子 span 记各阶段，score 回写质量信号（fully_valid）。

from __future__ import annotations

from contextlib import ExitStack, nullcontext
from typing import Any

from backend.config import get_settings
from backend.core.logger import get_logger

logger = get_logger(__name__)

# 懒加载的 Langfuse client 单例（未启用或初始化失败时为 None）
_client: Any | None = None
_client_initialized: bool = False


def is_observability_enabled() -> bool:
    """是否启用 Langfuse 可观测性（配置开关 + 双密钥齐全）。"""
    s = get_settings()
    return bool(s.langfuse_enabled and s.langfuse_public_key and s.langfuse_secret_key)


def get_langfuse_client() -> Any | None:
    """获取 Langfuse client 单例；未启用 / SDK 不可用时返回 None。"""
    global _client, _client_initialized
    if _client_initialized:
        return _client
    _client_initialized = True
    if not is_observability_enabled():
        return None
    try:
        from langfuse import Langfuse

        s = get_settings()
        _client = Langfuse(
            public_key=s.langfuse_public_key,
            secret_key=s.langfuse_secret_key,
            host=s.langfuse_host,
        )
        logger.info("observability.langfuse_initialized", host=s.langfuse_host)
    except Exception as e:  # noqa: BLE001 - 可观测性失败不阻断业务
        logger.warning("observability.langfuse_init_failed", error=str(e))
        _client = None
    return _client


def reset_observability() -> None:
    """重置 client 缓存（测试用）。"""
    global _client, _client_initialized
    _client = None
    _client_initialized = False


class TurnTrace:
    """一次请求的 trace 句柄（with 上下文）；未启用时所有方法都是 Noop。"""

    def __init__(
        self,
        *,
        name: str = "chat-turn",
        user_id: str | None = None,
        session_id: str | None = None,
        tags: list[str] | None = None,
        input: Any = None,
        client: Any | None = None,
    ):
        self.name = name
        self.user_id = user_id
        self.session_id = session_id
        self.tags = tags or []
        self.input = input
        self._client = client
        self._stack: ExitStack | None = None
        self.trace_id: str | None = None

    @property
    def enabled(self) -> bool:
        return self._client is not None

    def __enter__(self) -> "TurnTrace":
        if self._client is None:
            return self
        stack = ExitStack()
        # ① 传播 trace 级属性（user/session/tags/trace_name）——独立 try，失败不影响 trace 本体
        try:
            import langfuse as lf

            stack.enter_context(
                lf.propagate_attributes(
                    user_id=self.user_id,
                    session_id=self.session_id,
                    tags=self.tags or None,
                    trace_name=self.name,
                )
            )
        except Exception as e:  # noqa: BLE001
            logger.warning("observability.propagate_attributes_failed", error=str(e))
        # ② 打开根 observation（chain 类型包住整轮请求）
        try:
            stack.enter_context(
                self._client.start_as_current_observation(
                    name=self.name,
                    as_type="chain",
                    input=self.input,
                )
            )
            try:
                self.trace_id = self._client.get_current_trace_id()
            except Exception:  # noqa: BLE001
                self.trace_id = None
            self._stack = stack
        except Exception as e:  # noqa: BLE001 - 观测异常不影响主流程
            logger.warning("observability.trace_enter_failed", error=str(e))
            stack.close()
            self._stack = None
        return self

    def __exit__(self, exc_type, exc, tb) -> bool:
        if self._stack is not None:
            try:
                self._stack.close()
            except Exception as e:  # noqa: BLE001
                logger.warning("observability.trace_exit_failed", error=str(e))
            self._stack = None
        self.flush()
        return False

    def span(self, name: str, *, input: Any = None) -> Any:
        """子阶段 span 上下文（Noop 时返回 nullcontext）。"""
        if self._client is None:
            return nullcontext()
        return self._client.start_as_current_observation(
            name=name, as_type="span", input=input
        )

    def update(
        self, *, output: Any = None, metadata: Any = None, level: str | None = None
    ) -> None:
        if self._client is None:
            return
        try:
            self._client.update_current_span(
                output=output, metadata=metadata, level=level
            )
        except Exception as e:  # noqa: BLE001
            logger.warning("observability.update_failed", error=str(e))

    def score(self, name: str, value: float, *, comment: str | None = None) -> None:
        """回写 trace 级 score（如 fully_valid → 1.0/0.0）。"""
        if self._client is None:
            return
        try:
            self._client.score_current_trace(name=name, value=value, comment=comment)
        except Exception as e:  # noqa: BLE001
            logger.warning("observability.score_failed", error=str(e))

    def flush(self) -> None:
        if self._client is None:
            return
        try:
            self._client.flush()
        except Exception as e:  # noqa: BLE001
            logger.warning("observability.flush_failed", error=str(e))


def turn_trace(
    *,
    name: str = "chat-turn",
    user_id: str | None = None,
    session_id: str | None = None,
    tags: list[str] | None = None,
    input: Any = None,
    client: Any | None = None,
) -> TurnTrace:
    """创建一次请求的 trace 句柄；client 可注入（测试用），默认懒加载 Langfuse client。"""
    _client = client if client is not None else get_langfuse_client()
    return TurnTrace(
        name=name,
        user_id=user_id,
        session_id=session_id,
        tags=tags,
        input=input,
        client=_client,
    )
