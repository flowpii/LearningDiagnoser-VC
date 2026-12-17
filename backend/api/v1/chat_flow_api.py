# backend/api/v1/chat_flow_api.py
# 统一入口（AI 诊学助手）的「材料 → 待学知识确认 → 五步循环」服务端编排。
# 这里只生产业务事件字典（dict），由 unified_chat 包成 SSE；DB 失败一律降级为告警不阻断流。

from __future__ import annotations

import uuid
from typing import Any, AsyncIterator

from backend.agents.scout.graph import extract_candidates
from backend.core.chat_flow import (
    apply_candidates,
    apply_material,
    flow_snapshot,
    iter_flow,
    next_in_queue,
    normalize_flow,
    resolve_selection,
    start_learning_queue,
)
from backend.core.learning_loop import (
    current_coach_stage,
    new_session_state,
    normalize_state,
)
from backend.core.logger import get_logger
from backend.core.memory import build_thread_id
from backend.db.chat_store import get_chat_flow_state, save_chat_flow_state
from backend.db.learning_store import (
    fetch_learning_session,
    list_knowledge_structure,
    record_verification_mastery,
    sync_knowledge_from_graph,
    upsert_learning_session,
)
from backend.agents.intake.nodes import default_profile
from backend.dependencies import AsyncSessionLocal

logger = get_logger(__name__)

MATERIAL_KINDS = {"markdown", "pdf", "text", "paste"}

# 五步循环阶段 → 进度文案
STAGE_PROGRESS_LABELS = {
    "describe": "描述知识：拆解渐构靶图（输入判别 / 输出判别 / 联结）",
    "evaluate": "评估学况：七项诊断（误区 / 偏好 / 坍缩 / 解释 / 既有知识 / 拆分 / 掌握）",
    "materials": "制定材料：按模型槽位配齐上料、下例、对比与验证材料",
    "inherit": "继承模型：按 Coach 五阶段用材料重建模型",
    "verify": "验证模型：用未见情况检验泛化能力",
    "replan": "复诊：失败归类并决定改材料或重拆靶图",
}


# ── flow_state 读写（DB 异常降级）────────────────────────────────
async def load_flow(user_id: str, tenant_id: str, session_id: str) -> dict[str, Any]:
    thread_id = build_thread_id(user_id, session_id)
    try:
        async with AsyncSessionLocal() as s:
            raw = await get_chat_flow_state(s, thread_id)
        return normalize_flow(raw)
    except Exception as e:  # noqa: BLE001
        logger.warning("chat_flow.load_state_failed", error=str(e))
        return normalize_flow(None)


async def persist_flow(user: dict[str, Any], session_id: str, flow: dict[str, Any]) -> None:
    uid = str(user.get("user_id") or "")
    tid = user.get("tenant_id") or "tenant_default"
    thread_id = build_thread_id(uid, session_id)
    try:
        async with AsyncSessionLocal() as s:
            await save_chat_flow_state(
                s,
                thread_id=thread_id,
                session_id=session_id,
                flow_state=flow,
                tenant_id=tid,
                user_id=uid or None,
            )
            await s.commit()
    except Exception as e:  # noqa: BLE001 - 落库失败不阻断对话流
        logger.warning("chat_flow.persist_state_failed", error=str(e))


async def _load_learning_state(user: dict[str, Any], session_id: str) -> dict[str, Any] | None:
    uid = str(user.get("user_id") or "")
    tid = user.get("tenant_id") or "tenant_default"
    try:
        async with AsyncSessionLocal() as s:
            state = await fetch_learning_session(
                s, user_id=uid, tenant_id=tid, session_id=session_id
            )
        return normalize_state(state) if state else None
    except Exception as e:  # noqa: BLE001
        logger.warning("chat_flow.load_session_failed", error=str(e))
        return None


async def load_learning_state(user: dict[str, Any], session_id: str) -> dict[str, Any] | None:
    """对外暴露的当前学习会话状态读取（供恢复待办卡片 / 对话快捷推进用）。"""
    return await _load_learning_state(user, session_id)


async def _load_learner_profile(user: dict[str, Any], knowledge: str) -> dict[str, Any]:
    """从跨会话知识结构库构建学习者画像（第 34 章「评估学况」的既有知识/历史信息）。

    没有任何历史记录时回落到一般新手先验（default_profile）。
    """
    uid = str(user.get("user_id") or "")
    tid = user.get("tenant_id") or "tenant_default"
    rows: list[dict[str, Any]] = []
    try:
        async with AsyncSessionLocal() as s:
            rows = await list_knowledge_structure(s, user_id=uid, tenant_id=tid)
    except Exception as e:  # noqa: BLE001
        logger.warning("chat_flow.load_profile_failed", error=str(e))
        return default_profile(goal=knowledge)
    if not rows:
        return default_profile(goal=knowledge)

    known: list[str] = []
    positive: list[str] = []
    for r in rows:
        try:
            mastery = float(r.get("mastery_level") or 0.0)
        except (TypeError, ValueError):
            mastery = 0.0
        if mastery < 0.6:
            continue
        name = str(r.get("submodel_name") or r.get("knowledge") or "").strip()
        if name and name not in known:
            known.append(name)
        kn = str(r.get("knowledge") or "").strip()
        if kn and kn != knowledge and mastery >= 0.6 and kn not in positive and len(positive) < 4:
            positive.append(kn)

    same = [r for r in rows if str(r.get("knowledge") or "") == knowledge]
    notes_bits = [f"来自知识结构库（{len(rows)} 条子模型记录）"]
    if known:
        notes_bits.append("已掌握：" + "、".join(known[:5]))
    if same:
        notes_bits.append(f"当前知识已有 {len(same)} 个子模型历史记录，按复学处理")
    return {
        "goal": knowledge,
        "known": known[:8],
        "preferred_direction": "bottom_up",
        "transfer": {"positive": positive, "negative": []},
        "notes": "；".join(notes_bits),
        "source": "learner_knowledge",
    }


async def _persist_learning_state(user: dict[str, Any], state: dict[str, Any]) -> None:
    uid = str(user.get("user_id") or "")
    tid = user.get("tenant_id") or "tenant_default"
    sid = str(state.get("session_id") or "")
    if not sid:
        return
    try:
        async with AsyncSessionLocal() as s:
            saved = await upsert_learning_session(
                s, user_id=uid, tenant_id=tid, session_id=sid, state=state
            )
            graph = saved.get("graph")
            if isinstance(graph, dict) and graph.get("submodels"):
                try:
                    await sync_knowledge_from_graph(
                        s,
                        user_id=uid,
                        tenant_id=tid,
                        knowledge=str(saved.get("knowledge") or ""),
                        graph=graph,
                        knowledge_kind=str(saved.get("knowledge_kind") or "knowledge"),
                    )
                except Exception as e:  # noqa: BLE001
                    logger.warning("chat_flow.knowledge_sync_failed", error=str(e))
            verification = saved.get("verification")
            if isinstance(verification, dict) and graph:
                items = verification.get("items") or []
                graded = any(
                    isinstance(i, dict)
                    and isinstance(i.get("score"), (int, float))
                    and not isinstance(i.get("score"), bool)
                    for i in items
                )
                if graded:
                    try:
                        await record_verification_mastery(
                            s,
                            user_id=uid,
                            tenant_id=tid,
                            knowledge=str(saved.get("knowledge") or ""),
                            graph=graph,
                            verification=verification,
                            round_no=int(saved.get("round") or 1),
                        )
                    except Exception as e:  # noqa: BLE001
                        logger.warning("chat_flow.mastery_sync_failed", error=str(e))
            await s.commit()
    except Exception as e:  # noqa: BLE001
        logger.warning("chat_flow.persist_session_failed", error=str(e))


# ── 材料摘要 / 候选卡片文案 ────────────────────────────────────
def material_summary(material: dict[str, Any]) -> dict[str, Any]:
    """SSE 用的材料摘要（不带超长正文）。"""
    return {
        "title": material.get("title") or "",
        "filename": material.get("filename") or "",
        "kind": material.get("kind") or "paste",
        "chars": int(material.get("chars") or 0),
        "stored_chars": int(material.get("stored_chars") or 0),
        "truncated": bool(material.get("truncated")),
        "sections": material.get("sections") or [],
        "preview": material.get("preview") or "",
        "warnings": material.get("warnings") or [],
    }


def candidates_narrative(
    material: dict[str, Any],
    candidates: list[dict[str, Any]],
    *,
    status: str = "ok",
    warnings: list[str] | None = None,
) -> str:
    """把候选待学知识组织成一段助手回复（Markdown）。"""
    title = material.get("title") or "未命名材料"
    chars = int(material.get("chars") or 0)
    knowledge = [c for c in candidates if c.get("kind") != "information"]
    infos = [c for c in candidates if c.get("kind") == "information"]
    lines: list[str] = []
    lines.append(
        f"我已读完《{title}》（{chars} 字），按《学习观》第 34 章「描述知识」先做了**知识 / 信息**判别，"
        f"共找到 **{len(knowledge)} 条可渐构的待学知识**。"
    )
    if status == "fallback":
        lines.append("\n> 材料分析模型暂不可用，已用启发式规则提取候选，可在下方勾选或直接补充。")
    elif warnings:
        lines.append("\n> " + " ".join(str(w) for w in warnings[:3]))
    lines.append("\n**候选待学知识（按材料出现顺序）**")
    for idx, c in enumerate(knowledge, start=1):
        hint = "联结模型" if c.get("model_hint") == "relation_with_context" else "判别模型"
        reason = f"——{c['reason']}" if c.get("reason") else ""
        lines.append(f"{idx}. **{c['knowledge']}**（知识 · {hint}）{reason}")
    if infos:
        names = "、".join(str(c["knowledge"]) for c in infos)
        lines.append(
            f"\n**未纳入渐构的候选（信息类）**：{names}。"
            "《学习观》：信息只需原样记住，走记忆流程，不进入渐构靶图与泛化验证。"
        )
    lines.append(
        "\n请在下方卡片里勾选你**需要构建的知识**（可多选），然后点「确认并生成学习材料」；"
        "也可以直接用对话告诉我，比如「只学第 1、3 个」「再加上 xxx」，或「取消」。"
    )
    return "\n".join(lines)


async def stream_material_analysis(
    user: dict[str, Any],
    session_id: str,
    material: dict[str, Any],
    turn: dict[str, Any],
    *,
    flow: dict[str, Any] | None = None,
    source: str = "upload",
) -> AsyncIterator[dict[str, Any]]:
    """解析材料 → 抽取候选择待学知识 → 推候选卡（停在「待确认」阶段）。"""
    flow = flow or await load_flow(str(user.get("user_id") or ""), user.get("tenant_id") or "tenant_default", session_id)
    summary = material_summary(material)
    yield {
        "type": "routing_decision",
        "label": "extract_knowledge",
        "display": "材料分析 · 确定待学知识",
        "confidence": 1.0,
        "reason": f"读到学习材料《{summary['title']}》（{summary['chars']} 字），按「描述知识」先分析其中的待学知识",
        "execution_mode": "flow",
    }
    yield {"type": "material", "material": summary}
    yield {
        "type": "progress",
        "stage": "scout",
        "label": "正在阅读材料并分析待学知识（知识 / 信息判别）...",
    }
    flow = apply_material(flow, material)
    try:
        result = await extract_candidates(material)
    except Exception as e:  # noqa: BLE001
        logger.warning("chat_flow.extract_candidates_failed", error=str(e))
        turn["summary"] = f"未能从《{summary['title']}》中分析出待学知识：{e}"
        yield {"type": "guidance", "message": turn["summary"], "action_label": "", "action_url": ""}
        return
    candidates = result.get("candidates") or []
    flow = apply_candidates(flow, candidates)
    await persist_flow(user, session_id, flow)
    narrative = candidates_narrative(
        material, candidates, status=str(result.get("status") or "ok"), warnings=result.get("warnings")
    )
    yield {"type": "token", "content": narrative}
    yield {
        "type": "knowledge_candidates",
        "candidates": flow["candidates"],
        "material": summary,
        "status": result.get("status") or "ok",
        "warnings": result.get("warnings") or [],
        "selected": flow["selected"],
    }
    yield {
        "type": "actions",
        "actions": [
            {"action": "confirm_knowledge", "label": "确认并生成学习材料"},
        ],
    }
    yield {"type": "flow_snapshot", "snapshot": flow_snapshot(flow)}
    turn["summary"] = narrative
    turn["label"] = "extract_knowledge"


# ── 五步循环推进（事件 → 卡片）─────────────────────────────────
def _cards_for_event(state: dict[str, Any], ev: dict[str, Any]) -> list[dict[str, Any]]:
    """把一个 learning_loop 阶段事件翻译成前端卡片事件。"""
    typ = str(ev.get("type") or "")
    knowledge = state.get("knowledge") or ""
    if typ == "describe" and ev.get("status") != "failed":
        return [
            {
                "type": "card",
                "card_type": "graph",
                "data": {
                    "knowledge": knowledge,
                    "graph": state.get("graph"),
                    "status": ev.get("status") or "ok",
                    "issues": ev.get("issues") or [],
                    "submodel_count": ev.get("submodel_count")
                    if ev.get("submodel_count") is not None
                    else len((state.get("graph") or {}).get("submodels") or []),
                },
            }
        ]
    if typ == "evaluate":
        return [
            {
                "type": "card",
                "card_type": "diagnosis",
                "data": {
                    "knowledge": knowledge,
                    "diagnosis": state.get("diagnosis"),
                    "recommended_direction": ev.get("recommended_direction"),
                    "summary": ev.get("summary"),
                    "profile": state.get("profile"),
                },
            }
        ]
    if typ == "materials":
        return [
            {
                "type": "card",
                "card_type": "materials",
                "data": {
                    "knowledge": knowledge,
                    "materials": state.get("materials") or [],
                    "critic": state.get("critic") or {},
                    "graph": state.get("graph"),
                    "degraded_count": ev.get("degraded_count", 0),
                    "critic_passed": bool(ev.get("critic_passed")),
                    "material_hints": ev.get("material_hints") or [],
                },
            }
        ]
    if typ == "verify_graded":
        return [
            {
                "type": "card",
                "card_type": "verify_result",
                "data": {
                    "knowledge": knowledge,
                    "verification": state.get("verification") or {},
                    "generalization_level": ev.get("generalization_level"),
                    "passed_submodels": ev.get("passed_submodels") or [],
                    "failed_submodels": ev.get("failed_submodels") or [],
                    "average_score": ev.get("average_score"),
                    "verified_cases_added": ev.get("verified_cases_added", 0),
                    "graph": state.get("graph"),
                },
            }
        ]
    if typ == "replan":
        return [
            {
                "type": "card",
                "card_type": "replan",
                "data": {
                    "knowledge": knowledge,
                    "decision": ev.get("decision") or state.get("replan") or {},
                    "round": state.get("round", 1),
                    "timeline": state.get("timeline") or [],
                    "failure_history": state.get("failure_history") or [],
                    "next_stage": ev.get("stage"),
                },
            }
        ]
    return []


def _new_learning_session_id(chat_session_id: str, flow: dict[str, Any]) -> str:
    n = len(flow.get("completed") or []) + 1
    base = chat_session_id[:88]
    return f"{base}-k{n}-{uuid.uuid4().hex[:6]}"


def _coach_card_data(state: dict[str, Any], boundary: dict[str, Any] | None = None) -> dict[str, Any]:
    plan = state.get("coach_plan") or {}
    stages = plan.get("stages") or []
    card = (boundary or {}).get("current_stage") or current_coach_stage(state)
    return {
        "knowledge": state.get("knowledge") or "",
        "current_stage": card,
        "direction": plan.get("direction") or "bottom_up",
        "cursor": int(state.get("cursor") or 0),
        "total_steps": len(stages),
        "submodel_id": state.get("current_submodel_id") or (card or {}).get("submodel_id"),
        "round": state.get("round", 1),
        "failure_history": state.get("failure_history") or [],
    }


def _verify_card_data(state: dict[str, Any]) -> dict[str, Any]:
    verification = state.get("verification") or {}
    return {
        "knowledge": state.get("knowledge") or "",
        "items": verification.get("items") or [],
        "round": state.get("round", 1),
        "generalization_level": verification.get("generalization_level") or "pending",
    }


async def stream_learning(
    user: dict[str, Any],
    session_id: str,
    flow: dict[str, Any],
    *,
    action: str,
    answers: dict[str, str] | None = None,
    turn: dict[str, Any],
    agent_fns: dict[str, Any] | None = None,
) -> AsyncIterator[dict[str, Any]]:
    """驱动一个或多个待学知识的五步循环，直到停在需要用户参与的边界。"""
    flow = normalize_flow(flow)
    narrative: list[str] = []

    if not flow.get("current") and not flow.get("queue"):
        msg = "还没有确认要构建的待学知识。请先导入材料并选择待学知识，或直接告诉我你想学的知识点。"
        turn["summary"] = msg
        yield {"type": "token", "content": msg}
        return

    narrative.append(
        f"已确认待学知识：**{'、'.join(q['knowledge'] for q in (flow.get('queue') or [{'knowledge': flow.get('current') or ''}]))}**。"
        "我按《学习观》第 34 章五步循环逐个推进：**描述知识 → 评估学况 → 制定材料 → 继承模型 → 验证模型**（失败时进入复诊回环）。"
    )

    steps = 0
    last_state: dict[str, Any] | None = None
    while steps < 12:
        steps += 1
        current = str(flow.get("current") or "").strip()
        if not current:
            flow["phase"] = "done"
            await persist_flow(user, session_id, flow)
            break
        lid = str(flow.get("learning_session_id") or "").strip()
        is_new_session = False
        if not lid:
            lid = _new_learning_session_id(session_id, flow)
            flow["learning_session_id"] = lid
            profile = await _load_learner_profile(user, current)
            state = new_session_state(
                current,
                stage="describe",
                session_id=lid,
                knowledge_kind="knowledge",
                profile=profile,
            )
            state["session_id"] = lid
            is_new_session = True
            await persist_flow(user, session_id, flow)
        else:
            loaded = await _load_learning_state(user, lid)
            state = loaded or new_session_state(current, stage="describe", session_id=lid)
            if not state.get("profile"):
                state["profile"] = await _load_learner_profile(user, current)
            state["session_id"] = lid

        run_action = action if (steps == 1 and action) else "continue"
        if is_new_session:
            run_action = "continue"
        run_answers = answers if run_action == "submit_answers" else None
        last_state = state

        yield {"type": "flow_active", "knowledge": current, "learning_session_id": lid, "round": state.get("round", 1)}
        yield {
            "type": "progress",
            "stage": "flow",
            "label": f"正在学习「{current}」：{STAGE_PROGRESS_LABELS.get(str(state.get('stage') or ''), state.get('stage') or '')}",
        }

        boundary: dict[str, Any] | None = None
        errored = False
        async for item in iter_flow(
            state, run_action, answers=run_answers, agent_fns=agent_fns
        ):
            kind = item.get("type")
            if kind == "flow_event":
                ev = item.get("event") or {}
                yield {"type": "flow_event", "event": ev, "knowledge": current}
                stage_now = str(ev.get("type") or "")
                if stage_now in ("describe", "evaluate", "materials", "verify_graded", "replan", "inherit_start", "inherit_advance"):
                    label = STAGE_PROGRESS_LABELS.get(
                        {"verify_graded": "verify", "inherit_start": "inherit", "inherit_advance": "inherit"}.get(
                            stage_now, stage_now
                        ),
                        stage_now,
                    )
                    yield {"type": "progress", "stage": stage_now, "label": label}
                for card in _cards_for_event(state, ev):
                    yield card
                await _persist_learning_state(user, state)
            elif kind == "flow_boundary":
                boundary = item
            elif kind == "flow_error":
                errored = True
                narrative.append(f"\n> {item.get('message') or '推进失败'}")
                yield {
                    "type": "card",
                    "card_type": "flow_error",
                    "data": {"message": item.get("message") or "推进失败", "knowledge": current},
                }

        await _persist_learning_state(user, state)
        last_state = state

        if errored or boundary is None:
            break

        bkind = str(boundary.get("boundary") or "")
        if bkind == "error":
            narrative.append(
                f"\n「{current}」在**描述知识**环节未能拆出合法靶图：{boundary.get('error') or '靶图拆解失败'}。"
                "可以回复「重试」让我重新拆解。"
            )
            await persist_flow(user, session_id, flow)
            yield {
                "type": "card",
                "card_type": "flow_error",
                "data": {"message": boundary.get("error") or "靶图拆解失败", "knowledge": current},
            }
            yield {"type": "actions", "actions": [{"action": "continue_learning", "label": "重试描述知识"}]}
            break
        if bkind == "inherit":
            data = _coach_card_data(state, boundary)
            narrative.append(
                f"\n「{current}」已进入**继承模型**（{_direction_label(data['direction'])}）："
                f"当前第 {data['cursor'] + 1} / {max(data['total_steps'], 1)} 段 · "
                f"{(data.get('current_stage') or {}).get('phase_label') or (data.get('current_stage') or {}).get('phase') or '定向'}。"
                "请按卡片上的引导正确使用材料，完成本段后点「完成本段，推进下一段」。"
            )
            yield {"type": "card", "card_type": "coach", "data": data}
            yield {
                "type": "actions",
                "actions": [{"action": "advance_inherit", "label": "完成本段，推进下一段"}],
            }
            break
        if bkind == "verify":
            data = _verify_card_data(state)
            narrative.append(
                f"\n「{current}」进入**验证模型**：下面是用**未见情况**出的验证题。"
                "《学习观》：记忆验证的是重现已见情况，学习验证的是泛化未见情况；请写下你的推测过程而不是复述讲解。"
            )
            hints_used = _collect_hints_for_display(state)
            if hints_used and state.get("round", 1) > 1:
                narrative.append("\n> 本轮已按学况调整材料：" + "；".join(hints_used[:3]))
            yield {"type": "card", "card_type": "verify", "data": data}
            yield {
                "type": "actions",
                "actions": [{"action": "submit_answers", "label": "提交答案并判分"}],
            }
            break
        if bkind == "done":
            verification = state.get("verification") or {}
            level = verification.get("generalization_level") or "high"
            finished = {
                "knowledge": current,
                "generalization_level": level,
                "average_score": verification.get("average_score"),
                "round": state.get("round", 1),
            }
            flow = next_in_queue(flow, finished)
            await persist_flow(user, session_id, flow)
            last_state = {"stage": "done"} if not flow.get("queue") else None
            narrative.append(
                f"\n「{current}」的验证达标（泛化程度：{_level_label(level)}，第 {state.get('round', 1)} 轮），"
                "已记入**知识档案**。"
            )
            yield {"type": "card", "card_type": "knowledge_done", "data": finished}
            if flow.get("queue"):
                narrative.append(f"继续下一个待学知识：**{flow.get('current')}**。")
                action = "continue"
                continue
            narrative.append("\n本批材料中你选择的待学知识已全部完成五步循环。你可以继续导入新材料，或输入新的知识目标。")
            yield {
                "type": "card",
                "card_type": "flow_complete",
                "data": {"completed": flow.get("completed") or []},
            }
            break

    await persist_flow(user, session_id, flow)
    text = "\n".join(x for x in narrative if x)
    if text:
        yield {"type": "token", "content": text}
    yield {"type": "flow_snapshot", "snapshot": flow_snapshot(flow, last_state)}
    turn["summary"] = text or "已推进学习循环"
    turn["label"] = "learning_flow"


def _collect_hints_for_display(state: dict[str, Any]) -> list[str]:
    hints: list[str] = []
    for src in (
        (state.get("diagnosis") or {}).get("material_hints") if isinstance(state.get("diagnosis"), dict) else None,
        (state.get("replan") or {}).get("material_hints") if isinstance(state.get("replan"), dict) else None,
    ):
        for h in src or []:
            text = str(h).strip()
            if text and text not in hints:
                hints.append(text)
    return hints


def _direction_label(direction: str) -> str:
    return "自下学习 · 例规编排（先看例子再归纳上层）" if direction == "bottom_up" else "自上学习 · 规例编排（先看规则再用例子核对）"


def _level_label(level: str) -> str:
    return {
        "high": "高（泛化达标）",
        "medium": "中（部分泛化）",
        "low": "低（仅限已见情况）",
        "none": "无（只是重现，不是学会）",
        "pending": "待验证",
    }.get(str(level), str(level))


async def stream_confirm_and_start(
    user: dict[str, Any],
    session_id: str,
    flow: dict[str, Any],
    *,
    selected_ids: list[str] | None,
    custom: list[str] | None,
    turn: dict[str, Any],
) -> AsyncIterator[dict[str, Any]]:
    """确认待学知识 → 建立队列 → 进入第一个知识的五步循环。"""
    flow = normalize_flow(flow)
    resolved = resolve_selection(flow, selected_ids, custom)
    queue = resolved["queue"]
    if not queue:
        msg = "还没有选中要构建的知识：请至少勾选一个「知识」类候选，或在对话里补充你想学的知识点。"
        if resolved["skipped"]:
            msg = resolved["reply"] + " " + msg
        turn["summary"] = msg
        yield {"type": "token", "content": msg}
        yield {"type": "actions", "actions": [{"action": "confirm_knowledge", "label": "重新确认"}]}
        return
    flow["selected"] = [str(i) for i in (selected_ids if selected_ids is not None else flow.get("selected") or [])]
    flow = start_learning_queue(flow, queue)
    await persist_flow(user, session_id, flow)
    yield {
        "type": "routing_decision",
        "label": "learning_flow",
        "display": "对话式五步循环",
        "confidence": 1.0,
        "reason": "已通过对话确认待学知识："
        + "、".join(q["knowledge"] for q in queue)
        + "；按《学习观》第 34 章五步循环逐个构建",
        "execution_mode": "flow",
    }
    if resolved["reply"]:
        yield {"type": "token", "content": resolved["reply"] + "\n\n"}
    yield {
        "type": "queue",
        "queue": [{"knowledge": q["knowledge"], "model_hint": q.get("model_hint")} for q in queue],
        "current": flow.get("current"),
        "completed": flow.get("completed") or [],
    }
    async for ev in stream_learning(user, session_id, flow, action="continue", turn=turn):
        yield ev


async def stream_selection_only(
    user: dict[str, Any],
    session_id: str,
    flow: dict[str, Any],
    *,
    selected_ids: list[str],
    custom: list[str],
    reply: str,
    turn: dict[str, Any],
) -> AsyncIterator[dict[str, Any]]:
    """仅更新勾选（不开始）：回写 flow.selected 并刷新候选卡片；对话补充的知识追加为自定义候选。"""
    flow = normalize_flow(flow)
    candidates = list(flow.get("candidates") or [])
    valid_ids = {c["id"] for c in candidates}
    picked = [i for i in selected_ids if i in valid_ids] or list(selected_ids)
    existing_names = {str(c.get("knowledge") or "") for c in candidates}
    added: list[str] = []
    for raw in custom or []:
        text = str(raw or "").strip()
        if not text:
            continue
        from backend.core.chat_flow import _guess_model_hint
        from backend.core.knowledge import extract_knowledge

        for piece in text.replace("、", ",").replace("与", ",").replace("和", ",").split(","):
            name = extract_knowledge(piece)
            if not name or name in existing_names or name in added:
                continue
            new_id = f"c{len(candidates) + 1}"
            candidates.append(
                {
                    "id": new_id,
                    "knowledge": name,
                    "kind": "knowledge",
                    "model_hint": _guess_model_hint(name),
                    "reason": "你在对话中补充的待学知识",
                    "evidence": "",
                    "selected": True,
                    "source": "custom",
                }
            )
            existing_names.add(name)
            added.append(name)
            picked.append(new_id)
    flow["candidates"] = candidates
    flow["selected"] = picked
    await persist_flow(user, session_id, flow)
    names = [c["knowledge"] for c in candidates if c["id"] in picked]
    msg = reply or (
        "已更新你要构建的待学知识：**" + ("、".join(names) if names else "（未选中）") + "**。"
        "确认无误后点「确认并生成学习材料」，或直接回复「确认」。"
    )
    if added:
        msg += f"\n已补充为候选并勾选：**{'、'.join(added)}**。"
    yield {"type": "routing_decision", "label": "select_knowledge", "display": "调整待学知识选择", "confidence": 1.0, "reason": "对话中调整了要构建的知识", "execution_mode": "flow"}
    yield {"type": "token", "content": msg}
    yield {
        "type": "knowledge_candidates",
        "candidates": [
            {**c, "selected": c["id"] in picked} for c in candidates
        ],
        "material": material_summary(flow.get("material") or {}),
        "status": "update",
    }
    yield {"type": "actions", "actions": [{"action": "confirm_knowledge", "label": "确认并生成学习材料"}]}
    yield {"type": "flow_snapshot", "snapshot": flow_snapshot(flow)}
    turn["summary"] = msg
    turn["label"] = "select_knowledge"


async def stream_learning_action(
    user: dict[str, Any],
    session_id: str,
    flow: dict[str, Any],
    *,
    action: str,
    answers: dict[str, str] | None,
    turn: dict[str, Any],
) -> AsyncIterator[dict[str, Any]]:
    """继续/推进/提交答案：从当前学习会话状态恢复并推进。"""
    flow = normalize_flow(flow)
    lid = str(flow.get("learning_session_id") or "").strip()
    current = str(flow.get("current") or "").strip()
    if not lid or not current:
        msg = "当前没有进行中的学习循环。请先导入材料、确认待学知识后再开始。"
        turn["summary"] = msg
        yield {"type": "token", "content": msg}
        return
    state = await _load_learning_state(user, lid)
    if state is None:
        msg = "找不到对应的学习会话（可能已过期），请重新选择待学知识开始。"
        turn["summary"] = msg
        yield {"type": "token", "content": msg}
        yield {"type": "actions", "actions": [{"action": "confirm_knowledge", "label": "重新开始"}]}
        return
    yield {
        "type": "routing_decision",
        "label": "learning_flow",
        "display": "对话式五步循环",
        "confidence": 1.0,
        "reason": f"推进「{current}」的五步循环（{action}）",
        "execution_mode": "flow",
    }
    async for ev in stream_learning(
        user, session_id, flow, action=action, answers=answers, turn=turn
    ):
        yield ev


def pending_flow_payload(flow: dict[str, Any], state: dict[str, Any] | None) -> dict[str, Any]:
    """恢复会话时给前端的待办信息（待确认候选 / 待推进的边界）。"""
    flow = normalize_flow(flow)
    payload: dict[str, Any] = {
        "snapshot": flow_snapshot(flow, state),
        "material": material_summary(flow["material"]) if isinstance(flow.get("material"), dict) else None,
        "candidates": flow.get("candidates") or [],
        "selected": flow.get("selected") or [],
        "pending": None,
    }
    if state is None:
        return payload
    stage = state.get("stage")
    if stage == "inherit" and state.get("phase"):
        payload["pending"] = {
            "type": "card",
            "card_type": "coach",
            "data": _coach_card_data(state),
            "actions": [{"action": "advance_inherit", "label": "完成本段，推进下一段"}],
        }
    elif stage == "verify":
        payload["pending"] = {
            "type": "card",
            "card_type": "verify",
            "data": _verify_card_data(state),
            "actions": [{"action": "submit_answers", "label": "提交答案并判分"}],
        }
    return payload
