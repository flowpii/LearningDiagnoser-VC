"""核心异常：全系统共用的错误类型，不依赖任何上层模块。"""
from __future__ import annotations

from typing import Sequence


class EduError(Exception):
    """本系统所有业务异常的基类。"""


class LlmError(EduError):
    """LLM 调用失败：传输重试耗尽、输出无法解析等。"""


class RetryableLlmError(LlmError):
    """可重试的传输层错误：限流、网关错误、连接被重置。

    单独成类是为了让 call_with_backoff 的 retry_on 能只重试「重发有意义」的失败：
    401/403 这类认证错误重试一万次也是错的，不该被吞进去。
    """


class ValidationFailed(EduError):
    """结构化校验未通过，携带 Issue 列表供上层回灌修复或打回重生成。

    issues 的元素由上层（schema.Issue）提供；core 不导入 schema，避免反向依赖。
    """

    def __init__(self, issues: Sequence[object]) -> None:
        self.issues = list(issues)
        super().__init__(f"校验未通过：{len(self.issues)} 条问题")
