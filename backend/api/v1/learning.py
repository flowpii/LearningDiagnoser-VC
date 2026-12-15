# backend/api/v1/learning.py
# 学习闭环接口（学诊 Agent 名册逐个接入）：
#   F1 Intake（学情采集）→ F2 Diagnostician（学况诊断）→ F3 Coach（学习执行）
#   → F4 Examiner（验证）→ F5 Replanner（复诊）

from typing import Any

import json
import uuid

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from sse_starlette.sse import EventSourceResponse

from backend.agents.coach.graph import run_coach
from backend.agents.coach.session import CoachSession
from backend.agents.diagnostician.graph import run_diagnostician
from backend.agents.examiner.graph import run_examiner
from backend.agents.intake.graph import run_intake
from backend.agents.replanner.graph import run_replanner
from backend.core.learning_loop import (
    STAGE_LABELS,
    current_coach_stage,
    execute_step,
    new_session_state,
)
from backend.core.logger import get_logger
from backend.db.learning_store import (
    fetch_learning_session,
    fetch_pipeline_artifact,
    list_knowledge_structure,
    list_learning_sessions,
    record_verification_mastery,
    save_learner_formulation,
    sync_knowledge_from_graph,
    upsert_learning_session,
)
from backend.dependencies import get_current_user, get_db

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
    db: AsyncSession = Depends(get_db),
):
    """F4 Examiner：生成未见情境题 + 规则判分/LLM 评分 + 泛化度分级。"""
    result = await run_examiner(
        req.graph, materials=req.materials, answers=req.answers
    )
    knowledge = str(req.graph.get("knowledge") or "").strip()
    if knowledge and result.get("items"):
        try:
            await record_verification_mastery(
                db,
                user_id=str(current_user.get("user_id") or ""),
                tenant_id=current_user.get("tenant_id") or "tenant_default",
                knowledge=knowledge,
                graph=req.graph,
                verification=result,
            )
        except Exception as e:  # noqa: BLE001 - 知识结构写入失败不阻断验证响应
            logger.warning("learning.verify_mastery_sync_failed", error=str(e))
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


# ── H3 知识结构库（跨会话持久层）────────────────────────────────
class FormulationRequest(BaseModel):
    knowledge: str = Field(..., min_length=1)
    submodel_id: str = Field(..., min_length=1)
    input_intro: str = Field("", description="学习者总结的输入内涵表述")
    output_intro: str = Field("", description="学习者总结的输出内涵表述")
    mapping_rule: str = Field("", description="学习者总结的映射规律表述（判别模型可写固定格式）")
    submodel_name: str | None = None
    model_type: str | None = None


class KnowledgeSyncRequest(BaseModel):
    graph: dict[str, Any] = Field(..., description="渐构靶图（含子模型）")
    knowledge: str = Field("", description="待学知识（默认取 graph.knowledge）")
    knowledge_kind: str = Field("knowledge", description="knowledge | info")
    verification: dict[str, Any] | None = Field(
        None, description="验证报告（有则同时写回 mastery）"
    )


def _group_knowledge_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    groups: dict[str, dict[str, Any]] = {}
    for row in rows:
        k = row["knowledge"]
        g = groups.setdefault(
            k,
            {
                "knowledge": k,
                "knowledge_kind": row.get("knowledge_kind"),
                "submodels": [],
                "source_graph": row.get("source_graph"),
                "updated_at": row.get("updated_at"),
            },
        )
        if not g.get("source_graph") and row.get("source_graph"):
            g["source_graph"] = row["source_graph"]
        g["submodels"].append(
            {
                key: row.get(key)
                for key in (
                    "submodel_id",
                    "submodel_name",
                    "model_type",
                    "mastery_level",
                    "mastery_evidence",
                    "formulations",
                    "history",
                    "updated_at",
                )
            }
        )
        if row.get("updated_at") and (not g["updated_at"] or row["updated_at"] > g["updated_at"]):
            g["updated_at"] = row["updated_at"]
    return list(groups.values())


@router.get("/knowledge-structure")
async def get_knowledge_structure(
    knowledge: str | None = None,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """知识结构档案：跨会话返回学习者的各知识 → 子模型 mastery / 三表述 / 历史。"""
    rows = await list_knowledge_structure(
        db,
        user_id=str(current_user.get("user_id") or ""),
        tenant_id=current_user.get("tenant_id") or "tenant_default",
        knowledge=knowledge,
    )
    return {
        "items": _group_knowledge_rows(rows),
        "count": len(rows),
        "learner_id": current_user.get("user_id"),
    }


@router.post("/knowledge-structure/sync")
async def sync_knowledge_structure(
    req: KnowledgeSyncRequest,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """把靶图子模型写入知识结构库（系统初稿脚手架）；带 verification 时写回 mastery。"""
    knowledge = str(req.knowledge or req.graph.get("knowledge") or "").strip()
    if not knowledge:
        raise HTTPException(status_code=422, detail="knowledge 不能为空")
    uid = str(current_user.get("user_id") or "")
    tid = current_user.get("tenant_id") or "tenant_default"
    synced = await sync_knowledge_from_graph(
        db,
        user_id=uid,
        tenant_id=tid,
        knowledge=knowledge,
        graph=req.graph,
        knowledge_kind=req.knowledge_kind,
    )
    mastery_updated = 0
    if req.verification:
        mastery_updated = await record_verification_mastery(
            db,
            user_id=uid,
            tenant_id=tid,
            knowledge=knowledge,
            graph=req.graph,
            verification=req.verification,
        )
    return {
        "knowledge": knowledge,
        "synced": synced,
        "mastery_updated": mastery_updated,
        "learner_id": current_user.get("user_id"),
    }


@router.put("/knowledge-structure/formulation")
async def put_knowledge_formulation(
    req: FormulationRequest,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """保存学习者自己总结的靶图三表述（与系统初稿分开存放）。"""
    row = await save_learner_formulation(
        db,
        user_id=str(current_user.get("user_id") or ""),
        tenant_id=current_user.get("tenant_id") or "tenant_default",
        knowledge=req.knowledge,
        submodel_id=req.submodel_id,
        input_intro=req.input_intro,
        output_intro=req.output_intro,
        mapping_rule=req.mapping_rule,
        submodel_name=req.submodel_name,
        model_type=req.model_type,
    )
    if row is None:
        raise HTTPException(status_code=422, detail="knowledge 或 submodel_id 非法")
    return {"item": row, "learner_id": current_user.get("user_id")}


# ── H4 学习会话与五步循环编排（以子模型为单位 + 断点续学）──────
class SessionStartRequest(BaseModel):
    session_id: str | None = Field(None, max_length=128)
    knowledge: str = Field(..., min_length=1, max_length=300)
    graph: dict[str, Any] | None = None
    materials: list[dict[str, Any]] | None = None
    target_graph_id: str | None = Field(
        None, description="全链路产物 target_graph_id：从中复用靶图与材料集启动会话"
    )
    profile: dict[str, Any] | None = None
    knowledge_kind: str = Field("knowledge", description="knowledge | info")
    stage: str | None = Field(None, description="可选：手动指定起始阶段")


class SessionStepRequest(BaseModel):
    answers: dict[str, str] | None = Field(
        None, description="验证阶段提交答案（submodel_id → 答案）；不传则只出题"
    )
    advance: bool = Field(False, description="继承模型阶段：True 推进到下一阶段")
    failure_history: list[str] | None = Field(
        None, description="前端本地 store 累积的失败历史，增量并入会话状态并随请求携带"
    )


def _session_payload(session: dict[str, Any], *, resumed: bool | None = None) -> dict[str, Any]:
    stage_card = current_coach_stage(session)
    submodel_id = session.get("current_submodel_id") or (
        stage_card.get("submodel_id") if isinstance(stage_card, dict) else None
    )
    payload: dict[str, Any] = {
        "session": session,
        "current_stage": stage_card,
        "stage": session.get("stage"),
        "stage_label": STAGE_LABELS.get(str(session.get("stage") or ""), ""),
        "current_submodel_id": submodel_id,
        "round": session.get("round", 1),
    }
    if resumed is not None:
        payload["resumed"] = resumed
    return payload


@router.post("/sessions/start")
async def start_learning_session(
    req: SessionStartRequest,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """开始或恢复学习会话；有 graph 时从评估学况开始，否则从描述知识开始。"""
    uid = str(current_user.get("user_id") or "")
    tid = current_user.get("tenant_id") or "tenant_default"
    sid = (req.session_id or f"s-{uuid.uuid4().hex[:12]}").strip()
    existing = await fetch_learning_session(db, user_id=uid, tenant_id=tid, session_id=sid)
    if existing is not None:
        return {**_session_payload(existing, resumed=True), "learner_id": current_user.get("user_id")}
    knowledge = req.knowledge
    graph = req.graph
    materials = req.materials
    critic: dict[str, Any] = {}
    if req.target_graph_id:
        # /chat 全链路产物 → /learning：携带 target_graph_id 复用靶图与材料集
        artifact = await fetch_pipeline_artifact(
            db, target_graph_id=req.target_graph_id, tenant_id=tid
        )
        if artifact is None:
            raise HTTPException(status_code=404, detail="靶图/材料产物不存在或无权访问")
        knowledge = str(artifact.get("knowledge") or knowledge)
        graph = graph or artifact.get("graph")
        if materials is None:
            materials = artifact.get("materials") or []
        critic = artifact.get("critic") or {}
    try:
        state = new_session_state(
            knowledge,
            graph=graph,
            materials=materials,
            profile=req.profile,
            knowledge_kind=req.knowledge_kind,
            stage=req.stage,
            session_id=sid,
        )
        if critic:
            state["critic"] = critic
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    saved = await upsert_learning_session(db, user_id=uid, tenant_id=tid, session_id=sid, state=state)
    if saved.get("graph"):
        await sync_knowledge_from_graph(
            db,
            user_id=uid,
            tenant_id=tid,
            knowledge=str(saved.get("knowledge") or ""),
            graph=saved["graph"],
            knowledge_kind=str(saved.get("knowledge_kind") or "knowledge"),
        )
    logger.info("learning.session_start", session_id=sid, user_id=current_user.get("user_id"))
    return {**_session_payload(saved, resumed=False), "learner_id": current_user.get("user_id")}


@router.get("/sessions")
async def get_learning_sessions(
    limit: int = 20,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    items = await list_learning_sessions(
        db,
        user_id=str(current_user.get("user_id") or ""),
        tenant_id=current_user.get("tenant_id") or "tenant_default",
        limit=limit,
    )
    return {"items": items, "count": len(items)}


@router.get("/sessions/{session_id}")
async def get_learning_session(
    session_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """断点续学：按 session_id 恢复会话（子模型 + Coach 阶段游标 + 轮次）。"""
    session = await fetch_learning_session(
        db,
        user_id=str(current_user.get("user_id") or ""),
        tenant_id=current_user.get("tenant_id") or "tenant_default",
        session_id=session_id,
    )
    if session is None:
        raise HTTPException(status_code=404, detail="学习会话不存在")
    return {**_session_payload(session), "learner_id": current_user.get("user_id")}


@router.post("/sessions/{session_id}/step")
async def step_learning_session(
    session_id: str,
    req: SessionStepRequest,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """服务端编排五步循环：每次执行当前阶段的一步并落库。

    - describe/evaluate/materials/inherit/verify/replan 顺序由 learning_loop 决定；
    - inherit 传 advance=True 推进到下一 Coach 阶段（按子模型推进）；
    - verify 不传 answers 只出题，传 answers 判分并进入 replan；
    - replan 后 rematerialize → 回到 evaluate（诊断步）；rebuild_graph → describe。
    """
    uid = str(current_user.get("user_id") or "")
    tid = current_user.get("tenant_id") or "tenant_default"
    state = await fetch_learning_session(db, user_id=uid, tenant_id=tid, session_id=session_id)
    if state is None:
        raise HTTPException(status_code=404, detail="学习会话不存在")
    if req.failure_history:
        # 断点续学闭环：把前端本地 store 累积的 failure_history 增量并入会话状态
        merged_history = [str(x).strip() for x in (state.get("failure_history") or []) if str(x).strip()]
        for item in req.failure_history:
            val = str(item or "").strip()
            if val and val not in merged_history:
                merged_history.append(val)
        state = {**state, "failure_history": merged_history}
    out = await execute_step(state, answers=req.answers, advance=req.advance)
    new_state: dict[str, Any] = out["session"]
    event: dict[str, Any] = out["event"]
    saved = await upsert_learning_session(
        db, user_id=uid, tenant_id=tid, session_id=session_id, state=new_state
    )
    if event.get("type") == "describe" and saved.get("graph") and event.get("status") != "failed":
        await sync_knowledge_from_graph(
            db,
            user_id=uid,
            tenant_id=tid,
            knowledge=str(saved.get("knowledge") or ""),
            graph=saved["graph"],
            knowledge_kind=str(saved.get("knowledge_kind") or "knowledge"),
        )
    if event.get("type") == "verify_graded" and saved.get("verification"):
        await record_verification_mastery(
            db,
            user_id=uid,
            tenant_id=tid,
            knowledge=str(saved.get("knowledge") or ""),
            graph=saved.get("graph") or {},
            verification=saved["verification"],
            round_no=int(saved.get("round") or 1),
        )
    payload = _session_payload(saved)
    payload["event"] = event
    payload["next_stage"] = saved.get("stage")
    payload["learner_id"] = current_user.get("user_id")
    return payload
