# backend/api/v1/learning.py
# 学习闭环接口（学诊 Agent 名册逐个接入）：
#   F1 Intake（学情采集）→ F2 Diagnostician（学况诊断）→ F3 Coach（学习执行）
#   → F4 Examiner（验证）→ F5 Replanner（复诊）

from typing import Any

import json

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sse_starlette.sse import EventSourceResponse

from backend.agents.coach.graph import run_coach
from backend.agents.coach.session import CoachSession
from backend.agents.diagnostician.graph import run_diagnostician
from backend.agents.examiner.graph import run_examiner
from backend.agents.intake.graph import run_intake
from backend.agents.replanner.graph import run_replanner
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


# ── F2 Diagnostician 学况诊断 ───────────────────────────────
class DiagnoseRequest(BaseModel):
    graph: dict[str, Any] = Field(..., description="渐构靶图 TargetGraph")
    profile: dict[str, Any] | None = Field(
        None, description="LearnerProfile（可不传，按一般新手先验）"
    )
    verification: dict[str, Any] | None = Field(
        None, description="验证反馈（有则结合反馈再推测）"
    )


@router.post("/diagnose")
async def diagnose_endpoint(
    req: DiagnoseRequest,
    current_user: dict = Depends(get_current_user),
):
    """F2 Diagnostician：按第 34 章七项诊断给出学况诊断 + 方向建议 + 材料提示。"""
    result = await run_diagnostician(
        req.graph, profile=req.profile, verification=req.verification
    )
    logger.info(
        "learning.diagnose",
        status=result.get("status"),
        direction=result.get("recommended_direction"),
        user_id=current_user.get("user_id"),
    )
    return {**result, "learner_id": current_user.get("user_id")}


# ── F3 Coach 学习执行 ───────────────────────────────────────
class CoachRequest(BaseModel):
    graph: dict[str, Any] = Field(..., description="渐构靶图 TargetGraph")
    materials: list[dict[str, Any]] = Field(
        default_factory=list, description="学习材料集（按 submodel_id 分组编排）"
    )
    direction: str | None = Field(
        None, description="bottom_up（例规）/ top_down（规例）；不传则取 diagnosis 建议或 bottom_up"
    )
    diagnosis: dict[str, Any] | None = Field(
        None, description="Diagnosis（未显式指定方向时取其 recommended_direction）"
    )


def _sse_payload(data: dict[str, Any]) -> dict[str, str]:
    return {"data": json.dumps(data, ensure_ascii=False)}


@router.post("/coach/session")
async def coach_session_endpoint(
    req: CoachRequest,
    current_user: dict = Depends(get_current_user),
):
    """F3 Coach：材料集 → 五阶段阶段化会话计划（定向→示范→练习→变式→反馈）。"""
    plan = await run_coach(
        req.graph, req.materials, direction=req.direction, diagnosis=req.diagnosis
    )
    session = CoachSession(plan)
    logger.info(
        "learning.coach_session",
        direction=plan["direction"],
        total_steps=plan["total_steps"],
        user_id=current_user.get("user_id"),
    )
    return {
        **plan,
        "session": session.to_dict(),
        "current_stage": session.current(),
    }


@router.post("/coach/session/stream")
async def coach_session_stream(
    req: CoachRequest,
    current_user: dict = Depends(get_current_user),
):
    """F3 Coach SSE：先推会话头（session），再逐阶段推 stage 事件，最后 done。"""
    plan = await run_coach(
        req.graph, req.materials, direction=req.direction, diagnosis=req.diagnosis
    )
    session = CoachSession(plan)

    async def event_generator():
        yield _sse_payload(
            {
                "type": "session",
                "direction": plan["direction"],
                "submodels_order": plan["submodels_order"],
                "total_steps": plan["total_steps"],
            }
        )
        index = 0
        while True:
            stage = session.current()
            if stage is None:
                break
            yield _sse_payload({"type": "stage", "index": index, "stage": stage})
            index += 1
            session.advance()
        yield _sse_payload({"type": "done", "total_steps": plan["total_steps"]})

    return EventSourceResponse(event_generator())


# ── F4 Examiner 验证 ─────────────────────────────────────────
class VerifyRequest(BaseModel):
    graph: dict[str, Any] = Field(..., description="渐构靶图 TargetGraph")
    materials: list[dict[str, Any]] | None = Field(
        None, description="已有学习材料（避免出成原题，可不传）"
    )
    answers: dict[str, str] | None = Field(
        None, description="学习者答案（submodel_id → 答案）；不传则只出题不判分"
    )


@router.post("/verify")
async def verify_endpoint(
    req: VerifyRequest,
    current_user: dict = Depends(get_current_user),
):
    """F4 Examiner：生成未见情境题 + 规则判分/LLM 评分 + 泛化度分级。"""
    result = await run_examiner(
        req.graph, materials=req.materials, answers=req.answers
    )
    logger.info(
        "learning.verify",
        status=result.get("status"),
        level=result.get("generalization_level"),
        user_id=current_user.get("user_id"),
    )
    return {**result, "learner_id": current_user.get("user_id")}


# ── F5 Replanner 复诊 ────────────────────────────────────────
class ReplanRequest(BaseModel):
    verification: dict[str, Any] = Field(..., description="VerificationReport（Examiner 产物）")
    diagnosis: dict[str, Any] | None = Field(None, description="Diagnosis（可选）")
    failure_history: list[str] | None = Field(
        None, description="历史失败类型序列（最近在末尾，用于「连续 2 次」触发重拆靶图）"
    )


@router.post("/replan")
async def replan_endpoint(
    req: ReplanRequest,
    current_user: dict = Depends(get_current_user),
):
    """F5 Replanner：失败类型归类 + 条件回环决策（改材料 or 重拆靶图）。"""
    result = await run_replanner(
        req.verification,
        diagnosis=req.diagnosis,
        failure_history=req.failure_history,
    )
    logger.info(
        "learning.replan",
        action=result.get("action"),
        next_step=result.get("next_step"),
        user_id=current_user.get("user_id"),
    )
    return {**result, "learner_id": current_user.get("user_id")}
