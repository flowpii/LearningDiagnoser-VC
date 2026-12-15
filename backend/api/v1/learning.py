# backend/api/v1/learning.py
# 学习闭环接口（学诊 Agent 名册逐个接入）：
#   F1 Intake（学情采集）→ F2 Diagnostician（学况诊断）→ F3 Coach（学习执行）
#   → F4 Examiner（验证）→ F5 Replanner（复诊）

from typing import Any

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from backend.agents.intake.graph import run_intake
from backend.core.logger import get_logger
from backend.dependencies import get_current_user

router = APIRouter()
logger = get_logger(__name__)


# ── F1 Intake 学情采集 ────────────────────────────────────────
class IntakeRequest(BaseModel):
    conversation: str | list[dict[str, str]] = Field(
        ..., description="学习对话：单条消息字符串，或消息列表 [{'role','content'}]"
    )
    existing_profile: dict[str, Any] | None = Field(
        None, description="既有 LearnerProfile（跨会话合并用，可不传）"
    )
    goal_hint: str = Field("", description="学习者自述目标（可选）")


@router.post("/intake")
async def intake_endpoint(
    req: IntakeRequest,
    current_user: dict = Depends(get_current_user),
):
    """F1 Intake：从对话采集 LearnerProfile（带一般新手先验兜底）。"""
    result = await run_intake(
        req.conversation,
        existing_profile=req.existing_profile,
        goal_hint=req.goal_hint,
    )
    logger.info(
        "learning.intake",
        status=result.get("status"),
        user_id=current_user.get("user_id"),
    )
    return {**result, "learner_id": current_user.get("user_id")}
