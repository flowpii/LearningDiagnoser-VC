# backend/core/retry.py
# 三层兜底机制：自动重试 → Agent 级降级 → 系统级兜底
# 用法：给任意异步函数套 @with_retry(agent_type="architect") 即获得三层保护。

import asyncio
from functools import wraps
from typing import Any, Callable, Optional

from backend.core.exceptions import (
    AuthenticationError,
    DatabaseError,
    InvalidInputError,
    LLMAPIError,
)
from backend.core.logger import get_logger

logger = get_logger(__name__)

# ── 异常分类 ───────────────────────────────────────────────
# 可重试：多半是短暂故障（网络抖动、超时），重试一下可能就好
RETRYABLE_ERRORS = (
    LLMAPIError,
    DatabaseError,
    TimeoutError,
    ConnectionError,
)
# 不可重试：重试也没用（输入非法、认证失败），应立即抛出
NON_RETRYABLE_ERRORS = (
    InvalidInputError,
    AuthenticationError,
)

MAX_RETRIES = 2                  # 最多重试 2 次（加上首次 = 共 3 次尝试）
RETRY_DELAYS = [1.0, 3.0]        # 第 1 次重试前等 1 秒，第 2 次前等 3 秒
TIMEOUT_PER_ATTEMPT = 30.0       # 单次调用最多等 30 秒，超时算失败


def with_retry(agent_type: str = ""):
    """三层兜底装饰器工厂。给异步函数套上「重试 → 降级 → 系统兜底」三层保护。

    用法：
        @with_retry(agent_type="architect")
        async def _invoke():
            return await graph.ainvoke(initial_state, config=config)
    """

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            # ── 第一层：自动重试 ──────────────────────────
            last_error: Optional[Exception] = None
            for attempt in range(MAX_RETRIES + 1):
                try:
                    result = await asyncio.wait_for(
                        func(*args, **kwargs),
                        timeout=TIMEOUT_PER_ATTEMPT,
                    )
                    if attempt > 0:
                        logger.info(
                            "retry.succeeded",
                            agent_type=agent_type,
                            attempt=attempt + 1,
                        )
                    return result
                except NON_RETRYABLE_ERRORS as e:
                    logger.warning(
                        "retry.non_retryable_error",
                        agent_type=agent_type,
                        error=str(e),
                    )
                    raise
                except Exception as e:  # noqa: BLE001 - 除不可重试外统一进入重试/降级
                    last_error = e
                    if attempt < MAX_RETRIES:
                        delay = RETRY_DELAYS[attempt]
                        logger.warning(
                            "retry.attempt_failed",
                            agent_type=agent_type,
                            attempt=attempt + 1,
                            max_retries=MAX_RETRIES,
                            delay=delay,
                            error=str(e),
                        )
                        await asyncio.sleep(delay)
                    else:
                        logger.error(
                            "retry.all_attempts_failed",
                            agent_type=agent_type,
                            error=str(e),
                        )

            # ── 第二层：Agent 级降级 ──────────────────────
            try:
                fallback_result = await AgentFallbackHandler.handle(
                    agent_type=agent_type,
                    original_error=last_error,
                )
                logger.info("retry.fallback_succeeded", agent_type=agent_type)
                return fallback_result
            except Exception as fallback_error:  # noqa: BLE001
                logger.error(
                    "retry.fallback_failed",
                    agent_type=agent_type,
                    error=str(fallback_error),
                )

            # ── 第三层：系统级兜底 ────────────────────────
            logger.error(
                "retry.system_fallback",
                agent_type=agent_type,
                original_error=str(last_error),
            )
            return _system_fallback_response(agent_type)

        return wrapper

    return decorator


class AgentFallbackHandler:
    """第二层降级：各 Agent 的专项降级策略（尽量保留核心功能，退化为更简单的实现）。"""

    @classmethod
    async def handle(cls, agent_type: str, original_error: Optional[Exception]) -> Any:
        """根据 agent_type 选择对应的降级策略。"""
        fallback_map = {
            "architect": cls._architect_fallback,
            "material_smith": cls._material_smith_fallback,
            "critic": cls._critic_fallback,
            "intent": cls._intent_fallback,
            "intake": cls._intake_fallback,
            "diagnostician": cls._diagnostician_fallback,
            "examiner": cls._examiner_fallback,
            "replanner": cls._replanner_fallback,
        }
        handler = fallback_map.get(agent_type)
        if handler:
            return await handler()
        raise original_error if original_error is not None else RuntimeError("unknown error")

    @classmethod
    async def _architect_fallback(cls) -> dict:
        """拆靶图降级：模型不可用，返回空靶图 + 明确标记（由上层决定是否入库）。"""
        logger.info("fallback.architect_service_unavailable")
        return {
            "fallback_used": True,
            "graph": None,
            "status": "failed",
            "error": "⚠️ 靶图生成服务暂时不可用，请稍后重试。",
        }

    @classmethod
    async def _material_smith_fallback(cls) -> dict:
        """产材料降级：模型不可用，返回空材料列表 + 明确标记。"""
        logger.info("fallback.material_smith_service_unavailable")
        return {
            "fallback_used": True,
            "materials": [],
            "degraded_count": 0,
            "error": "⚠️ 材料生成服务暂时不可用，请稍后重试。",
        }

    @classmethod
    async def _critic_fallback(cls) -> dict:
        """语义评审降级：评审不可用，一律判不通过（宁可不交付，不可误放行）。"""
        logger.info("fallback.critic_service_unavailable")
        return {
            "fallback_used": True,
            "critic_report": {
                "scores": {},
                "issues": [{"rule": "C0", "code": "critic_unavailable", "message": "评审服务不可用"}],
                "passed": False,
            },
        }

    @classmethod
    async def _intent_fallback(cls) -> dict:
        """意图识别降级：无法判断意图时默认走全链路 pipeline。"""
        logger.info("fallback.intent_default_pipeline")
        return {
            "fallback_used": True,
            "intent": "full_pipeline",
        }

    @classmethod
    async def _intake_fallback(cls) -> dict:
        """学情采集降级：抽取不可用，回落一般新手先验画像（由 run_intake 组装 profile）。"""
        logger.info("fallback.intake_default_prior")
        return {
            "fallback_used": True,
            "profile": None,
            "status": "fallback",
        }

    @classmethod
    async def _diagnostician_fallback(cls) -> dict:
        """学况诊断降级：诊断不可用，七项诊断回落一般新手先验（由 run_diagnostician 组装）。"""
        logger.info("fallback.diagnostician_default_prior")
        return {
            "fallback_used": True,
            "items": [],
            "status": "fallback",
        }

    @classmethod
    async def _examiner_fallback(cls) -> dict:
        """验证降级：出题/判分不可用，返回 pending 报告（不能把未验证当学会）。"""
        logger.info("fallback.examiner_pending_report")
        return {
            "fallback_used": True,
            "items": [],
            "status": "fallback",
        }

    @classmethod
    async def _replanner_fallback(cls) -> dict:
        """复诊降级：失败归类不可用，由 run_replanner 走规则兜底分类（默认记言当学）。"""
        logger.info("fallback.replanner_rule_classify")
        return {
            "fallback_used": True,
            "failure_items": [],
            "status": "fallback",
        }


def _system_fallback_response(agent_type: str) -> dict:
    """第三层系统级兜底：友好提示，保证调用方始终收到响应结构。"""
    return {
        "fallback_used": True,
        "system_fallback": True,
        "agent_type": agent_type,
        "error": "系统暂时繁忙，请稍后重试。",
    }
