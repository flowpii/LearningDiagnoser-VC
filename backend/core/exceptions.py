# backend/core/exceptions.py
# 学诊统一异常体系：所有自定义异常继承同一基类，便于统一捕获，
# 并按「可重试 / 不可重试」分类（三层兜底机制据此决定是否重试）。


class LearningDiagnoserError(Exception):
    """所有学诊自定义异常的基类：带 agent_type（哪个 Agent）与 details（细节字典）。"""

    def __init__(
        self, message: str, agent_type: str = "", details: dict | None = None
    ):
        super().__init__(message)
        self.agent_type = agent_type
        self.details = details or {}


class LLMAPIError(LearningDiagnoserError):
    """大模型 API 调用失败（超时 / 限流 / 网络错误）。属于【可重试】异常。"""


class RetryableLlmError(LLMAPIError):
    """可重试口径内的模型错误：408/409/425/429/500/502/503/504 或连接重置。"""

    def __init__(
        self,
        message: str,
        status_code: int | None = None,
        agent_type: str = "",
        details: dict | None = None,
    ):
        merged = dict(details or {})
        if status_code is not None:
            merged["status_code"] = status_code
        self.status_code = status_code
        super().__init__(message, agent_type=agent_type, details=merged)


class AgentExecutionError(LearningDiagnoserError):
    """Agent 业务逻辑执行失败。"""


class PipelineError(LearningDiagnoserError):
    """多 Agent Pipeline（流水线编排）失败。"""


class IntentRouteError(LearningDiagnoserError):
    """意图识别路由失败（没判断出该交给哪个 Agent）。"""


class RuleValidationError(LearningDiagnoserError):
    """规则闸（R0–R7 / M1–M8）校验未通过。"""


class DatabaseError(LearningDiagnoserError):
    """数据库操作失败。属于【可重试】异常（连接类问题可能自愈）。"""


class InvalidInputError(LearningDiagnoserError):
    """用户输入不合法。属于【不可重试】异常（重试也不会变合法）。"""


class AuthenticationError(LearningDiagnoserError):
    """认证失败。属于【不可重试】异常。"""
