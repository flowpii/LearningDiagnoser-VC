# backend/db/pipeline_store.py
# 把全链路结果落库：target_graphs / material_sets / pipeline_runs 三张表。

import json
from typing import Any

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

_RUN_STATUS_MAP = {
    "ok": "succeeded",
    "degraded": "degraded",
    "failed": "failed",
}


async def save_pipeline_result(
    db: AsyncSession,
    result: dict[str, Any],
    *,
    created_by: str | None = None,
    tenant_id: str = "tenant_default",
) -> dict[str, str | None]:
    """写入一条全链路结果，返回 {run_id, target_graph_id, material_set_id}。"""
    target_graph_id: str | None = None
    material_set_id: str | None = None

    graph = result.get("target_graph")
    if graph and result.get("target_graph_status") in ("ok", "degraded"):
        kc = graph.get("knowledge_class")
        if kc not in ("concept_only", "relation_with_context"):
            kc = None
        row = (
            await db.execute(
                text(
                    "INSERT INTO target_graphs "
                    "(tenant_id, knowledge, knowledge_class, status, graph, rule_issues, created_by) "
                    "VALUES (:tenant_id, :knowledge, :knowledge_class, 'draft', "
                    " CAST(:graph AS JSONB), CAST(:rule_issues AS JSONB), CAST(:created_by AS UUID)) "
                    "RETURNING id"
                ),
                {
                    "tenant_id": tenant_id,
                    "knowledge": result.get("knowledge") or "",
                    "knowledge_class": kc,
                    "graph": json.dumps(graph, ensure_ascii=False),
                    "rule_issues": json.dumps(
                        result.get("architect_issues") or [], ensure_ascii=False
                    ),
                    "created_by": created_by,
                },
            )
        ).fetchone()
        if row is not None:
            target_graph_id = str(row.id)

    materials = result.get("materials") or []
    if materials:
        row = (
            await db.execute(
                text(
                    "INSERT INTO material_sets "
                    "(tenant_id, target_graph_id, materials, critic_report, slot_count, "
                    " degraded_count, fully_valid, created_by) "
                    "VALUES (:tenant_id, CAST(:target_graph_id AS UUID), CAST(:materials AS JSONB), "
                    " CAST(:critic_report AS JSONB), :slot_count, :degraded_count, :fully_valid, "
                    " CAST(:created_by AS UUID)) "
                    "RETURNING id"
                ),
                {
                    "tenant_id": tenant_id,
                    "target_graph_id": target_graph_id,
                    "materials": json.dumps(materials, ensure_ascii=False),
                    "critic_report": json.dumps(
                        result.get("critic") or {}, ensure_ascii=False
                    ),
                    "slot_count": int(result.get("slot_count") or 0),
                    "degraded_count": int(result.get("degraded_count") or 0),
                    "fully_valid": bool(result.get("fully_valid")),
                    "created_by": created_by,
                },
            )
        ).fetchone()
        if row is not None:
            material_set_id = str(row.id)

    status = _RUN_STATUS_MAP.get(str(result.get("status")), "failed")
    run_row = (
        await db.execute(
            text(
                "INSERT INTO pipeline_runs "
                "(tenant_id, knowledge, target_graph_id, material_set_id, status, fully_valid, "
                " duration_ms, error, created_by, finished_at) "
                "VALUES (:tenant_id, :knowledge, CAST(:target_graph_id AS UUID), "
                " CAST(:material_set_id AS UUID), :status, :fully_valid, :duration_ms, "
                " :error, CAST(:created_by AS UUID), NOW()) "
                "RETURNING id"
            ),
            {
                "tenant_id": tenant_id,
                "knowledge": result.get("knowledge") or "",
                "target_graph_id": target_graph_id,
                "material_set_id": material_set_id,
                "status": status,
                "fully_valid": bool(result.get("fully_valid")),
                "duration_ms": int(result.get("duration_ms") or 0),
                "error": result.get("error"),
                "created_by": created_by,
            },
        )
    ).fetchone()
    if run_row is None:
        raise RuntimeError("pipeline_runs 写入失败")
    return {
        "run_id": str(run_row.id),
        "target_graph_id": target_graph_id,
        "material_set_id": material_set_id,
    }
