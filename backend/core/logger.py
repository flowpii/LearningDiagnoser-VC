# backend/core/logger.py
# 全项目的日志工具：在标准库 logging 之上做一层轻量包装，
# 支持「事件名 + 键值对」的结构化日志写法：logger.info("agent.done", slots=27)

import logging
import sys
from typing import Any

from backend.config import get_settings


class _Logger:
    """日志包装类：logger.info("事件名", key=value) 结构化写法，内部委托标准库 logging。"""

    def __init__(self, name: str):
        self._log = logging.getLogger(name)

    def _fmt(self, event: str, **kw: Any) -> str:
        if kw:
            return event + " | " + " ".join(f"{k}={v!r}" for k, v in kw.items())
        return event

    def debug(self, event: str, **kw: Any) -> None:
        self._log.debug(self._fmt(event, **kw))

    def info(self, event: str, *args: Any, **kw: Any) -> None:
        # 兼容两种写法：① logger.info("事件", key=value)；② logger.info("模板 %s", 值)
        if args:
            self._log.info(event, *args)
        else:
            self._log.info(self._fmt(event, **kw))

    def warning(self, event: str, *args: Any, **kw: Any) -> None:
        if args:
            self._log.warning(event, *args)
        else:
            self._log.warning(self._fmt(event, **kw))

    def error(self, event: str, **kw: Any) -> None:
        exc_info = kw.pop("exc_info", False)
        self._log.error(self._fmt(event, **kw), exc_info=exc_info)

    def critical(self, event: str, **kw: Any) -> None:
        self._log.critical(self._fmt(event, **kw))


def configure_logging() -> None:
    """全局日志配置：应用启动时只调一次，设定格式/级别并压低第三方噪音。"""
    settings = get_settings()
    level = getattr(logging, settings.log_level.upper(), logging.INFO)
    logging.basicConfig(
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        stream=sys.stdout,
        level=level,
        force=True,
    )
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.pool").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)


def get_logger(name: str) -> _Logger:
    """每个模块用 get_logger(__name__) 拿到自己的日志器。"""
    return _Logger(name)
