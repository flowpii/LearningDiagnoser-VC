"""JSON 结构化日志：每条日志固定 level / logger / msg / extra_fields 四个字段。"""
from __future__ import annotations

import json
import logging
import sys

LOGGER_NAMESPACE = "learningdiagnoser"
_HANDLER_MARK = "_learningdiagnoser_json_handler"


class JsonFormatter(logging.Formatter):
    """把 LogRecord 压成单行 JSON，便于后续直接入库或喂给 trace。"""

    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
            "extra_fields": getattr(record, "extra_fields", {}),
        }
        if record.exc_info:
            payload["exc_info"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False, default=str)


def _ensure_handler(logger: logging.Logger) -> None:
    for handler in logger.handlers:
        if getattr(handler, _HANDLER_MARK, False):
            return
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(JsonFormatter())
    setattr(handler, _HANDLER_MARK, True)
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    logger.propagate = False


def get_logger(name: str) -> logging.Logger:
    """取带 JSON handler 的 logger；name 自动挂在 learningdiagnoser 命名空间下。"""
    full_name = name if name.startswith(LOGGER_NAMESPACE) else f"{LOGGER_NAMESPACE}.{name}"
    logger = logging.getLogger(full_name)
    _ensure_handler(logger)
    return logger
