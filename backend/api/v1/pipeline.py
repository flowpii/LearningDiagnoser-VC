# backend/api/v1/pipeline.py
# 学诊全链路接口：POST /run 跑 Architect→MaterialSmith→Critic 并落库；GET /runs 查历史。

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.logger import get_logger
from backend.core.orchestrator import run_pipeline
from backend.db.pipeline_store import save_pipeline_result
from backend.dependencies import get_current_user, get_db

router = APIRouter()
logger = get_logger(__name__)


class PipelineRunRequest(BaseModel):
    knowledge: str = Field(..., min_length=1, max_length=200, description="待学知识点")
    knowledge_class: str = Field(
        "auto", description="auto / concept_only / relation_with_context"
    )
    max_repair: int = Field(2, ge=0, le=3)


@router.post("/run")
async def run_pipeline_endpoint(
    req: PipelineRunRequest,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """跑一次全链路并把结果写入 target_graphs / material_sets / pipeline_runs。"""
    result = await run_pipeline(
        req.knowledge,
        knowledge_class=req.knowledge_class,
        max_repair=req.max_repair,
    )
    ids = await save_pipeline_result(
        db,
        result,
        created_by=current_user.get("user_id"),
        tenant_id=current_user.get("tenant_id", "tenant_default"),
    )
    logger.info(
        "pipeline.api_saved",
        run_id=ids["run_id"],
        fully_valid=result.get("fully_valid"),
    )
    return {**result, **ids}


@router.get("/runs")
async def list_runs(
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
    limit: int = 20,
):
    """查询当前租户的全链路运行历史（最新在前）。"""
    rows = (
        await db.execute(
            text(
                "SELECT id, knowledge, status, fully_valid, duration_ms, created_at "
                "FROM pipeline_runs WHERE tenant_id = :tid "
                "ORDER BY created_at DESC LIMIT :limit"
            ),
            {
                "tid": current_user.get("tenant_id", "tenant_default"),
                "limit": max(1, min(limit, 100)),
            },
        )
    ).fetchall()
    return [
        {
            "run_id": str(r.id),
            "knowledge": r.knowledge,
            "status": r.status,
            "fully_valid": r.fully_valid,
            "duration_ms": r.duration_ms,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        }
        for r in rows
    ]
