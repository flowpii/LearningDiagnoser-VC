# backend/api/v1/pipeline.py
# 学诊全链路接口：POST /run 跑 Architect→MaterialSmith→Critic 并落库；
# POST /stream 同链路 SSE（progress → result → done，供教师/调试视图）；GET /runs 查历史。

import asyncio
import json

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from sse_starlette.sse import EventSourceResponse

from backend.core.logger import get_logger
from backend.core.orchestrator import iter_pipeline, run_pipeline
from backend.db.learning_store import sync_knowledge_from_graph
from backend.db.pipeline_store import save_pipeline_result
from backend.dependencies import AsyncSessionLocal, get_current_user, get_db

router = APIRouter()
logger = get_logger(__name__)

_PROGRESS_LABELS = {
    "architect": "正在拆解渐构靶图...",
    "material_smith": "正在生成学习材料...",
    "critic": "正在做六维语义评审...",
}


def _sse_payload(data: dict) -> dict[str, str]:
    return {"data": json.dumps(data, ensure_ascii=False, default=str)}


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
    # H3：全链路产物顺手写入学习者知识结构库（跨会话持久层，失败不阻断主流程）
    try:
        graph = result.get("target_graph") or result.get("graph")
        if isinstance(graph, dict):
            async with db.begin_nested():
                await sync_knowledge_from_graph(
                    db,
                    user_id=str(current_user.get("user_id") or ""),
                    tenant_id=current_user.get("tenant_id") or "tenant_default",
                    knowledge=str(result.get("knowledge") or req.knowledge),
                    graph=graph,
                )
    except Exception as e:  # noqa: BLE001 - 知识结构写入失败不影响全链路返回
        logger.warning("pipeline.knowledge_sync_failed", error=str(e))
    logger.info(
        "pipeline.api_saved",
        run_id=ids["run_id"],
        fully_valid=result.get("fully_valid"),
    )
    return {**result, **ids}


@router.post("/stream")
async def stream_pipeline_endpoint(
    req: PipelineRunRequest,
    current_user: dict = Depends(get_current_user),
):
    """教师/调试视图：与 /run 同链路，但用 SSE 陆续推 progress → result → done（可取消）。"""

    async def event_generator():
        result = None
        try:
            async for kind, payload in iter_pipeline(
                req.knowledge,
                knowledge_class=req.knowledge_class,
                max_repair=req.max_repair,
            ):
                if kind == "progress":
                    yield _sse_payload(
                        {
                            "type": "progress",
                            "stage": payload,
                            "label": _PROGRESS_LABELS.get(payload, payload),
                        }
                    )
                elif kind == "result":
                    result = payload
            if result is None:
                yield _sse_payload({"type": "error", "message": "全链路异常结束，请稍后重试"})
                return
            try:
                async with AsyncSessionLocal() as s:
                    ids = await save_pipeline_result(
                        s,
                        result,
                        created_by=current_user.get("user_id"),
                        tenant_id=current_user.get("tenant_id") or "tenant_default",
                    )
                    try:
                        graph = result.get("target_graph") or result.get("graph")
                        if isinstance(graph, dict):
                            async with s.begin_nested():
                                await sync_knowledge_from_graph(
                                    s,
                                    user_id=str(current_user.get("user_id") or ""),
                                    tenant_id=current_user.get("tenant_id") or "tenant_default",
                                    knowledge=str(result.get("knowledge") or req.knowledge),
                                    graph=graph,
                                )
                    except Exception as e:  # noqa: BLE001
                        logger.warning("pipeline.stream_knowledge_sync_failed", error=str(e))
                    await s.commit()
                result = {**result, **ids}
            except Exception as e:  # noqa: BLE001 - 落库失败仍返回结果
                logger.warning("pipeline.stream_save_failed", error=str(e))
            yield _sse_payload({"type": "result", "result": result})
            yield _sse_payload({"type": "done"})
        except asyncio.CancelledError:
            # 前端取消/断开：停止后续阶段，不返回错误事件
            logger.info("pipeline.stream_cancelled", knowledge=req.knowledge)
            raise
        except Exception as e:  # noqa: BLE001
            logger.error("pipeline.stream_error", error=str(e), exc_info=True)
            yield _sse_payload({"type": "error", "message": "全链路执行异常，请稍后重试"})

    return EventSourceResponse(event_generator())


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
