# backend/db/learning_store.py
# H3/H4 持久层：
#   learner_knowledge —— 跨会话「知识结构库」（子模型 mastery、系统初稿/学习者表述、验证历史）
#   learning_sessions —— 学习会话（断点续学：子模型/阶段游标、五步循环状态、failure_history）

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _valid_uuid(value: Any) -> str | None:
    try:
        return str(uuid.UUID(str(value)))
    except Exception:  # noqa: BLE001
        return None


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, default=str)


def _system_draft(sub: dict[str, Any]) -> dict[str, str]:
    """由 Architect 靶图子模型派生「系统初稿」三表述（仅脚手架，学习者表述由学习者自己写）。"""
    in_space = sub.get("input_space") or {}
    out_space = sub.get("output_space") or {}
    concept = str(out_space.get("concept") or sub.get("name") or sub.get("id") or "").strip()
    signals = [s for s in (in_space.get("signal") or []) if isinstance(s, str) and s.strip()]
    negatives = [n for n in (out_space.get("negative") or []) if isinstance(n, str) and n.strip()]
    input_intro = str(in_space.get("notes") or "").strip() or "；".join(signals)
    output_intro = concept
    if negatives:
        output_intro = f"{concept}（区别于：{'、'.join(negatives)}）"
    if sub.get("model_type") == "associative":
        mapping_rule = f"关系类型：{sub.get('relation_type') or '未指定'}"
        mediators = [m for m in (sub.get("mediators") or []) if isinstance(m, str) and m.strip()]
        if mediators:
            mapping_rule += f"；中介变量：{'、'.join(mediators)}"
    else:
        mapping_rule = (
            f"判别固定格式：满足共有属性则归为 {concept}，否则归为非 {concept}"
        )
        contrast = [c for c in (sub.get("contrast_set") or []) if isinstance(c, str) and c.strip()]
        if contrast:
            mapping_rule += f"；对比例：{'、'.join(contrast)}"
    return {
        "input_intro": input_intro,
        "output_intro": output_intro,
        "mapping_rule": mapping_rule,
    }


def _knowledge_row(row: Any) -> dict[str, Any]:
    f = row.formulations if isinstance(row.formulations, dict) else {}
    f = dict(f)
    f.setdefault("system_draft", {})
    f.setdefault("learner", {})
    return {
        "id": str(row.id),
        "knowledge": row.knowledge,
        "knowledge_kind": row.knowledge_kind,
        "submodel_id": row.submodel_id,
        "submodel_name": row.submodel_name,
        "model_type": row.model_type,
        "mastery_level": round(float(row.mastery_level or 0.0), 4),
        "mastery_evidence": row.mastery_evidence or [],
        "formulations": f,
        "source_graph": row.source_graph,
        "history": row.history or [],
        "updated_at": row.updated_at.isoformat() if row.updated_at else None,
    }


async def sync_knowledge_from_graph(
    db: AsyncSession,
    *,
    user_id: str,
    tenant_id: str,
    knowledge: str,
    graph: dict[str, Any],
    knowledge_kind: str = "knowledge",
) -> int:
    """把 Architect 靶图逐子模型写入知识结构库（系统初稿脚手架；保留已有学习者表述）。"""
    uid = _valid_uuid(user_id)
    knowledge = str(knowledge or "").strip()
    if not uid or not knowledge or not isinstance(graph, dict):
        return 0
    subs = [s for s in (graph.get("submodels") or []) if isinstance(s, dict) and s.get("id")]
    count = 0
    for sub in subs:
        sid = str(sub["id"])
        draft = _system_draft(sub)
        formulations = {"system_draft": draft, "learner": {}}
        await db.execute(
            text(
                "INSERT INTO learner_knowledge "
                "(tenant_id, user_id, knowledge, knowledge_kind, submodel_id, submodel_name, "
                " model_type, formulations, source_graph, updated_at) "
                "VALUES (:tid, CAST(:uid AS UUID), :knowledge, :kind, :sid, :name, :mtype, "
                " CAST(:formulations AS JSONB), CAST(:graph AS JSONB), NOW()) "
                "ON CONFLICT (tenant_id, user_id, knowledge, submodel_id) DO UPDATE SET "
                " knowledge_kind = EXCLUDED.knowledge_kind, "
                " submodel_name = EXCLUDED.submodel_name, "
                " model_type = EXCLUDED.model_type, "
                " formulations = jsonb_set(EXCLUDED.formulations, '{learner}', "
                "   COALESCE(learner_knowledge.formulations->'learner', '{}'::jsonb), true), "
                " source_graph = EXCLUDED.source_graph, "
                " updated_at = NOW()"
            ),
            {
                "tid": tenant_id,
                "uid": uid,
                "knowledge": knowledge,
                "kind": knowledge_kind or "knowledge",
                "sid": sid,
                "name": sub.get("name"),
                "mtype": sub.get("model_type"),
                "formulations": _json(formulations),
                "graph": _json(graph),
            },
        )
        count += 1
    return count


async def record_verification_mastery(
    db: AsyncSession,
    *,
    user_id: str,
    tenant_id: str,
    knowledge: str,
    graph: dict[str, Any],
    verification: dict[str, Any],
    round_no: int | None = None,
) -> int:
    """把验证结果写回知识结构库的 mastery 字段（真正用上 mastery）与历史。"""
    uid = _valid_uuid(user_id)
    knowledge = str(knowledge or "").strip()
    if not uid or not knowledge or not isinstance(graph, dict):
        return 0
    await sync_knowledge_from_graph(
        db,
        user_id=uid,
        tenant_id=tenant_id,
        knowledge=knowledge,
        graph=graph,
        knowledge_kind=str((verification or {}).get("knowledge_kind") or "knowledge"),
    )
    items = {
        str(i.get("submodel_id")): i
        for i in (verification or {}).get("items") or []
        if isinstance(i, dict)
    }
    passed = {str(s) for s in (verification or {}).get("passed_submodels") or []}
    level = (verification or {}).get("generalization_level") or "pending"
    failure_tags = (verification or {}).get("failure_tags") or []
    updated = 0
    for sub in graph.get("submodels") or []:
        if not isinstance(sub, dict) or not sub.get("id"):
            continue
        sid = str(sub["id"])
        item = items.get(sid) or {}
        score = item.get("score")
        if isinstance(score, bool) or not isinstance(score, (int, float)):
            continue  # 未判分不动 mastery（不把未验证当学会）
        mastery = max(0.0, min(1.0, float(score)))
        ev = [
            {
                "type": "verification",
                "round": round_no,
                "score": mastery,
                "passed": sid in passed,
                "kind": item.get("kind"),
                "generalization_level": level,
                "failure_tags": failure_tags,
                "at": _now(),
            }
        ]
        await db.execute(
            text(
                "UPDATE learner_knowledge SET "
                " mastery_level = :mastery, "
                " mastery_evidence = COALESCE(mastery_evidence, '[]'::jsonb) || CAST(:ev AS JSONB), "
                " history = COALESCE(history, '[]'::jsonb) || CAST(:ev AS JSONB), "
                " updated_at = NOW() "
                "WHERE tenant_id = :tid AND user_id = CAST(:uid AS UUID) "
                " AND knowledge = :knowledge AND submodel_id = :sid"
            ),
            {
                "mastery": mastery,
                "ev": _json(ev),
                "tid": tenant_id,
                "uid": uid,
                "knowledge": knowledge,
                "sid": sid,
            },
        )
        updated += 1
    return updated


async def save_learner_formulation(
    db: AsyncSession,
    *,
    user_id: str,
    tenant_id: str,
    knowledge: str,
    submodel_id: str,
    input_intro: str = "",
    output_intro: str = "",
    mapping_rule: str = "",
    submodel_name: str | None = None,
    model_type: str | None = None,
) -> dict[str, Any] | None:
    """保存学习者自己总结的靶图三表述（与系统初稿分开存放）。"""
    uid = _valid_uuid(user_id)
    knowledge = str(knowledge or "").strip()
    sid = str(submodel_id or "").strip()
    if not uid or not knowledge or not sid:
        return None
    row = (
        await db.execute(
            text(
                "SELECT formulations FROM learner_knowledge "
                "WHERE tenant_id = :tid AND user_id = CAST(:uid AS UUID) "
                " AND knowledge = :knowledge AND submodel_id = :sid"
            ),
            {"tid": tenant_id, "uid": uid, "knowledge": knowledge, "sid": sid},
        )
    ).fetchone()
    existing = row.formulations if row is not None and isinstance(row.formulations, dict) else {}
    formulations = dict(existing or {})
    formulations.setdefault("system_draft", {})
    formulations["learner"] = {
        "input_intro": str(input_intro or ""),
        "output_intro": str(output_intro or ""),
        "mapping_rule": str(mapping_rule or ""),
        "updated_at": _now(),
    }
    res = (
        await db.execute(
            text(
                "INSERT INTO learner_knowledge "
                "(tenant_id, user_id, knowledge, knowledge_kind, submodel_id, submodel_name, "
                " model_type, formulations, updated_at) "
                "VALUES (:tid, CAST(:uid AS UUID), :knowledge, 'knowledge', :sid, :name, :mtype, "
                " CAST(:formulations AS JSONB), NOW()) "
                "ON CONFLICT (tenant_id, user_id, knowledge, submodel_id) DO UPDATE SET "
                " formulations = EXCLUDED.formulations, "
                " submodel_name = COALESCE(EXCLUDED.submodel_name, learner_knowledge.submodel_name), "
                " model_type = COALESCE(EXCLUDED.model_type, learner_knowledge.model_type), "
                " updated_at = NOW() "
                "RETURNING *"
            ),
            {
                "tid": tenant_id,
                "uid": uid,
                "knowledge": knowledge,
                "sid": sid,
                "name": submodel_name,
                "mtype": model_type,
                "formulations": _json(formulations),
            },
        )
    ).fetchone()
    return _knowledge_row(res) if res is not None else None


async def list_knowledge_structure(
    db: AsyncSession,
    *,
    user_id: str,
    tenant_id: str,
    knowledge: str | None = None,
) -> list[dict[str, Any]]:
    uid = _valid_uuid(user_id)
    if not uid:
        return []
    sql = (
        "SELECT * FROM learner_knowledge "
        "WHERE tenant_id = :tid AND user_id = CAST(:uid AS UUID) "
    )
    params: dict[str, Any] = {"tid": tenant_id, "uid": uid}
    if knowledge:
        sql += "AND knowledge = :knowledge "
        params["knowledge"] = knowledge
    sql += "ORDER BY knowledge, submodel_id"
    rows = (await db.execute(text(sql), params)).fetchall()
    return [_knowledge_row(r) for r in rows]


async def upsert_learning_session(
    db: AsyncSession,
    *,
    user_id: str,
    tenant_id: str,
    session_id: str,
    state: dict[str, Any],
) -> dict[str, Any]:
    """保存/更新学习会话状态（断点续学）。"""
    uid = _valid_uuid(user_id)
    if not uid:
        return {**state, "session_id": session_id, "updated_at": _now()}
    row = (
        await db.execute(
            text(
                "INSERT INTO learning_sessions "
                "(tenant_id, user_id, session_id, knowledge, knowledge_kind, stage, phase, "
                " current_submodel_id, cursor, round_no, state, updated_at) "
                "VALUES (:tid, CAST(:uid AS UUID), :sid, :knowledge, :kind, :stage, :phase, "
                " :cid, :cursor, :round_no, CAST(:state AS JSONB), NOW()) "
                "ON CONFLICT (tenant_id, user_id, session_id) DO UPDATE SET "
                " knowledge = EXCLUDED.knowledge, knowledge_kind = EXCLUDED.knowledge_kind, "
                " stage = EXCLUDED.stage, phase = EXCLUDED.phase, "
                " current_submodel_id = EXCLUDED.current_submodel_id, cursor = EXCLUDED.cursor, "
                " round_no = EXCLUDED.round_no, state = EXCLUDED.state, updated_at = NOW() "
                "RETURNING created_at, updated_at"
            ),
            {
                "tid": tenant_id,
                "uid": uid,
                "sid": session_id,
                "knowledge": str(state.get("knowledge") or ""),
                "kind": str(state.get("knowledge_kind") or "knowledge"),
                "stage": str(state.get("stage") or "describe"),
                "phase": state.get("phase"),
                "cid": state.get("current_submodel_id"),
                "cursor": int(state.get("cursor") or 0),
                "round_no": int(state.get("round") or 1),
                "state": _json(state),
            },
        )
    ).fetchone()
    if row is None:
        return {**state, "session_id": session_id}
    return {
        **state,
        "session_id": session_id,
        "created_at": row.created_at.isoformat() if row.created_at else None,
        "updated_at": row.updated_at.isoformat() if row.updated_at else None,
    }


def _session_row(row: Any) -> dict[str, Any]:
    state = row.state if isinstance(row.state, dict) else {}
    return {
        **state,
        "session_id": row.session_id,
        "knowledge": row.knowledge,
        "knowledge_kind": row.knowledge_kind,
        "stage": row.stage,
        "phase": row.phase,
        "current_submodel_id": row.current_submodel_id,
        "cursor": int(row.cursor or 0),
        "round": int(row.round_no or 1),
        "created_at": row.created_at.isoformat() if row.created_at else None,
        "updated_at": row.updated_at.isoformat() if row.updated_at else None,
    }


async def fetch_learning_session(
    db: AsyncSession, *, user_id: str, tenant_id: str, session_id: str
) -> dict[str, Any] | None:
    uid = _valid_uuid(user_id)
    if not uid:
        return None
    row = (
        await db.execute(
            text(
                "SELECT * FROM learning_sessions "
                "WHERE tenant_id = :tid AND user_id = CAST(:uid AS UUID) AND session_id = :sid"
            ),
            {"tid": tenant_id, "uid": uid, "sid": session_id},
        )
    ).fetchone()
    return _session_row(row) if row is not None else None


async def list_learning_sessions(
    db: AsyncSession, *, user_id: str, tenant_id: str, limit: int = 20
) -> list[dict[str, Any]]:
    uid = _valid_uuid(user_id)
    if not uid:
        return []
    rows = (
        await db.execute(
            text(
                "SELECT session_id, knowledge, stage, round_no, updated_at "
                "FROM learning_sessions "
                "WHERE tenant_id = :tid AND user_id = CAST(:uid AS UUID) "
                "ORDER BY updated_at DESC LIMIT :limit"
            ),
            {"tid": tenant_id, "uid": uid, "limit": max(1, min(int(limit), 100))},
        )
    ).fetchall()
    return [
        {
            "session_id": r.session_id,
            "knowledge": r.knowledge,
            "stage": r.stage,
            "round": int(r.round_no or 1),
            "updated_at": r.updated_at.isoformat() if r.updated_at else None,
        }
        for r in rows
    ]


async def fetch_pipeline_artifact(
    db: AsyncSession, *, target_graph_id: str, tenant_id: str = "tenant_default"
) -> dict[str, Any] | None:
    """由全链路产物 target_graph_id 取回靶图与最新材料集（供 /sessions/start 复用）。"""
    gid = _valid_uuid(target_graph_id)
    if not gid:
        return None
    g_row = (
        await db.execute(
            text(
                "SELECT id, knowledge, graph FROM target_graphs "
                "WHERE id = CAST(:gid AS UUID) AND tenant_id = :tid"
            ),
            {"gid": gid, "tid": tenant_id},
        )
    ).fetchone()
    if g_row is None:
        return None
    graph = g_row.graph
    if isinstance(graph, str):
        graph = json.loads(graph or "{}")
    m_row = (
        await db.execute(
            text(
                "SELECT materials, critic_report FROM material_sets "
                "WHERE target_graph_id = CAST(:gid AS UUID) AND tenant_id = :tid "
                "ORDER BY created_at DESC LIMIT 1"
            ),
            {"gid": gid, "tid": tenant_id},
        )
    ).fetchone()
    materials: Any = []
    critic: Any = {}
    if m_row is not None:
        materials = m_row.materials
        critic = m_row.critic_report
        if isinstance(materials, str):
            materials = json.loads(materials or "[]")
        if isinstance(critic, str):
            critic = json.loads(critic or "{}")
    return {
        "target_graph_id": gid,
        "knowledge": str(g_row.knowledge or ""),
        "graph": graph if isinstance(graph, dict) else {},
        "materials": materials if isinstance(materials, list) else [],
        "critic": critic if isinstance(critic, dict) else {},
    }
