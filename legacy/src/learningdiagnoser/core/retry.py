"""指数退避重试：只管「重试几次、间隔多久」，不做任何业务判断。"""
from __future__ import annotations

import asyncio
from typing import Awaitable, Callable, TypeVar, Union

T = TypeVar("T")
ExceptionTypes = Union[type[BaseException], tuple[type[BaseException], ...]]


async def call_with_backoff(
    fn: Callable[[], Awaitable[T]],
    *,
    attempts: int,
    base: float = 0.5,
    retry_on: ExceptionTypes = Exception,
    sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
) -> T:
    """最多调 attempts 次；命中 retry_on 就等待 base * 2**(n-1) 后重试。

    重试耗尽时抛出最后一个异常，由调用方决定包成哪种业务错误。
    """
    retryable = retry_on if isinstance(retry_on, tuple) else (retry_on,)
    last: BaseException | None = None
    for attempt in range(1, attempts + 1):
        try:
            return await fn()
        except BaseException as exc:  # noqa: BLE001 — 是否重试由 retry_on 决定
            if not isinstance(exc, retryable):
                raise
            last = exc
            if attempt < attempts:
                await sleep(base * 2 ** (attempt - 1))
    assert last is not None, "attempts 必须为正整数"
    raise last
