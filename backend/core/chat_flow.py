# backend/core/chat_flow.py
# 对话式学习链路（《学习观》第 34 章五步循环 × 统一入口 AI 诊学助手）：
#   材料导入 → 待学知识候选（知识/信息判别）→ 对话确认要构建哪些知识
#   → 以模型（待学知识）为单位推进：描述知识 → 评估学况 → 制定材料 → 继承模型 → 验证模型 → 复诊回环。
# 本模块只含纯逻辑与可注入 Agent 的编排（不触碰数据库、不发网络请求），便于离线单测。

from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any, AsyncIterator

from backend.core.knowledge import extract_knowledge
from backend.core.llm_factory import is_local_llm_mode
from backend.core.learning_loop import (
    current_coach_stage,
    execute_step,
    normalize_state,
)

FLOW_PHASES = ("idle", "material_ready", "selecting", "learning", "done")

_CONFIRM_WORDS = (
    "确认", "确定", "就这样", "就这些", "都学", "全学", "全选", "没问题",
    "开始学习", "开始", "生成材料", "生成学习材料", "继续", "下一步", "好的", "好",
)
_CANCEL_WORDS = ("取消", "算了", "不学了", "都不要", "清空", "重新来", "重选")
_ADD_PREFIX_RE = re.compile(r"^(?:再加上|再加|还有|另外还有|补充|添加|再学|加上)\s*[：:，,]?\s*(.+)$")
_INDEX_REF_RE = re.compile(r"第?\s*(\d+)\s*个?|[①②③④⑤⑥⑦⑧⑨]")
_CIRCLED = {"①": 1, "②": 2, "③": 3, "④": 4, "⑤": 5, "⑥": 6, "⑦": 7, "⑧": 8, "⑨": 9}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def new_flow_state() -> dict[str, Any]:
    return {
        "phase": "idle",
        "material": None,
        "candidates": [],
        "selected": [],
        "queue": [],
        "current": None,
        "learning_session_id": None,
        "completed": [],
        "updated_at": _now(),
    }


def normalize_flow(raw: Any) -> dict[str, Any]:
    base = new_flow_state()
    if isinstance(raw, dict):
        for k in base:
            if k in raw and raw[k] is not None:
                base[k] = raw[k]
    if base["phase"] not in FLOW_PHASES:
        base["phase"] = "idle"
    for k in ("candidates", "selected", "queue", "completed"):
        if not isinstance(base[k], list):
            base[k] = []
    return base


def apply_material(flow: dict[str, Any], material: dict[str, Any]) -> dict[str, Any]:
    """把解析好的材料写入对话状态：重置候选与当前学习（保留已完成记录）。"""
    out = normalize_flow(flow)
    out["material"] = material
    out["candidates"] = []
    out["selected"] = []
    out["queue"] = []
    out["current"] = None
    out["learning_session_id"] = None
    out["phase"] = "material_ready"
    out["updated_at"] = _now()
    return out


def apply_candidates(flow: dict[str, Any], candidates: list[dict[str, Any]]) -> dict[str, Any]:
    """写入候选待学知识；默认只勾选 kind=knowledge 的候选（信息走记忆流程）。"""
    out = normalize_flow(flow)
    items: list[dict[str, Any]] = []
    for i, c in enumerate(candidates or []):
        if not isinstance(c, dict):
            continue
        kind = "information" if str(c.get("kind") or "").lower() == "information" else "knowledge"
        items.append(
            {
                "id": str(c.get("id") or f"c{i + 1}"),
                "knowledge": str(c.get("knowledge") or "").strip(),
                "kind": kind,
                "model_hint": str(c.get("model_hint") or "relation_with_context"),
                "reason": str(c.get("reason") or ""),
                "evidence": str(c.get("evidence") or ""),
                "selected": kind == "knowledge" and bool(c.get("selected", True)),
                "source": str(c.get("source") or "llm"),
            }
        )
    out["candidates"] = [it for it in items if it["knowledge"]]
    out["selected"] = [it["id"] for it in out["candidates"] if it["selected"]]
    if out["candidates"]:
        out["phase"] = "selecting"
    out["updated_at"] = _now()
    return out


def resolve_selection(
    flow: dict[str, Any],
    selected_ids: list[str] | None = None,
    custom: list[str] | None = None,
) -> dict[str, Any]:
    """按候选 id + 自定义补充解析出要构建的待学知识队列。

    返回 {"queue": [...], "skipped": [信息候选...], "reply": 提示语}。
    """
    f = normalize_flow(flow)
    candidates = {c["id"]: c for c in f["candidates"]}
    ids = [str(i) for i in (selected_ids if selected_ids is not None else f["selected"])]
    queue: list[dict[str, Any]] = []
    skipped: list[dict[str, Any]] = []
    seen: set[str] = set()
    for cid in ids:
        c = candidates.get(cid)
        if not c:
            continue
        name = extract_knowledge(c["knowledge"])
        if not name:
            continue
        if c["kind"] == "information":
            skipped.append(
                {
                    "id": c["id"],
                    "knowledge": name,
                    "reason": "属于信息，走记忆流程（原样记住即可），不进入渐构靶图",
                }
            )
            continue
        if name in seen:
            continue
        seen.add(name)
        queue.append(
            {
                "knowledge": name,
                "model_hint": c.get("model_hint") or "relation_with_context",
                "source_candidate_id": c["id"],
                "origin": "material",
            }
        )
    for raw in custom or []:
        text = str(raw or "").strip()
        if not text:
            continue
        for piece in re.split(r"[、,，;；\n]+", text):
            name = extract_knowledge(piece)
            if not name or name in seen:
                continue
            seen.add(name)
            queue.append(
                {
                    "knowledge": name,
                    "model_hint": _guess_model_hint(name),
                    "source_candidate_id": None,
                    "origin": "custom",
                }
            )
    reply = ""
    if skipped:
        names = "、".join(s["knowledge"] for s in skipped)
        reply = f"已跳过信息类内容（{names}）：信息只需记忆，不适用渐构靶图与泛化验证。"
    return {"queue": queue, "skipped": skipped, "reply": reply}


def _guess_model_hint(name: str) -> str:
    for h in ("定律", "法则", "定理", "公式", "原理", "规律", "方程", "关系", "效应", "机制"):
        if h in name:
            return "relation_with_context"
    return "concept_only"


def start_learning_queue(flow: dict[str, Any], queue: list[dict[str, Any]]) -> dict[str, Any]:
    """把确认后的知识队列写入对话状态，准备逐条进入五步循环。"""
    out = normalize_flow(flow)
    out["queue"] = list(queue)
    out["current"] = queue[0]["knowledge"] if queue else None
    out["learning_session_id"] = None
    out["phase"] = "learning" if queue else out["phase"]
    out["updated_at"] = _now()
    return out


def next_in_queue(flow: dict[str, Any], finished: dict[str, Any] | None = None) -> dict[str, Any]:
    """一条待学知识完成后：记录 completed 并切到下一条；队列空则 phase=done。"""
    out = normalize_flow(flow)
    completed = list(out.get("completed") or [])
    if finished:
        completed.append(finished)
    out["completed"] = completed
    queue = list(out.get("queue") or [])
    if queue:
        queue.pop(0)
    out["queue"] = queue
    if queue:
        out["current"] = queue[0]["knowledge"]
        out["learning_session_id"] = None
    else:
        out["current"] = None
        out["learning_session_id"] = None
        out["phase"] = "done"
    out["updated_at"] = _now()
    return out


def reset_flow_for_new_material(flow: dict[str, Any]) -> dict[str, Any]:
    out = normalize_flow(flow)
    out.update(
        {
            "phase": "idle",
            "material": None,
            "candidates": [],
            "selected": [],
            "queue": [],
            "current": None,
            "learning_session_id": None,
        }
    )
    out["updated_at"] = _now()
    return out


# ── 对话式选择意图解析（「只学第 1 个」「确认」「再加上 xxx」）──────────
def _candidate_index_map(flow: dict[str, Any]) -> dict[int, dict[str, Any]]:
    return {i + 1: c for i, c in enumerate(flow.get("candidates") or []) if isinstance(c, dict)}


def _parse_selection_regex(message: str, flow: dict[str, Any]) -> dict[str, Any] | None:
    text = str(message or "").strip()
    if not text:
        return None
    candidates = flow.get("candidates") or []
    knowledge_ids = [c["id"] for c in candidates if c.get("kind") != "information"]
    low = text.lower().replace(" ", "")

    if any(w in low for w in _CANCEL_WORDS):
        return {"action": "cancel", "selected_ids": [], "custom": [], "reply": "好的，已取消本次选择。你可以重新上传材料，或直接告诉我你想学的知识点。"}

    m_add = _ADD_PREFIX_RE.match(text)
    if m_add:
        current = list(flow.get("selected") or knowledge_ids)
        return {
            "action": "select",
            "selected_ids": current,
            "custom": [m_add.group(1).strip()],
            "reply": "",
        }

    # 序号指代：「只学第1个和第3个」「选 1、3」「前两个」
    if candidates and any(k in low for k in ("只学", "选", "第", "前两", "前三", "全部", "所有")):
        idxs: list[int] = []
        for ch, num in _CIRCLED.items():
            if ch in text:
                idxs.append(num)
        for m in re.finditer(r"(\d+)", text):
            try:
                idxs.append(int(m.group(1)))
            except ValueError:
                continue
        if "前两" in low or "前二" in low:
            idxs.extend([1, 2])
        elif "前三" in low:
            idxs.extend([1, 2, 3])
        idx_map = _candidate_index_map(flow)
        picked = [idx_map[i]["id"] for i in dict.fromkeys(idxs) if i in idx_map]
        if picked:
            wants_go = any(w in low for w in ("并开始", "并生成", "然后开始", "然后生成", "直接开始", "并学习"))
            return {
                "action": "confirm" if wants_go else "select",
                "selected_ids": picked,
                "custom": [],
                "reply": "",
            }

    # 顺序很重要：先判断「确认/开始」
    if any(w in low for w in ("全部", "所有", "都学", "全学", "全选")) and candidates:
        return {"action": "confirm", "selected_ids": knowledge_ids, "custom": [], "reply": ""}
    if any(w in low for w in _CONFIRM_WORDS):
        selected = list(flow.get("selected") or knowledge_ids)
        # 「学求导法则并开始」：提到具体候选名时，以提到的为准，而不是确认全部已选。
        mentioned = _mentioned_candidate_ids(text, candidates)
        if mentioned:
            selected = mentioned
        return {"action": "confirm", "selected_ids": selected, "custom": [], "reply": ""}
    return None


def _mentioned_candidate_ids(text: str, candidates: list[dict[str, Any]]) -> list[str]:
    mentioned: list[str] = []
    for c in candidates:
        if not isinstance(c, dict):
            continue
        name = str(c.get("knowledge") or "").strip()
        if len(name) >= 2 and name in text and c.get("id") not in mentioned:
            mentioned.append(str(c.get("id")))
    return mentioned


_EXCLUDE_WORDS = ("不要", "除了", "去掉", "不学", "删掉", "排除", "别学", "除去")
_GO_WORDS = ("并开始", "开始学习", "直接开始", "就学这些", "开始吧", "立即开始", "然后开始")


def _parse_selection_names(message: str, flow: dict[str, Any]) -> dict[str, Any] | None:
    """规则：直接按候选名称匹配（如「学偶数和求导法则」「不要历史背景」），零 Token。"""
    text = str(message or "").strip()
    if not text:
        return None
    candidates = [c for c in flow.get("candidates") or [] if isinstance(c, dict)]
    if not candidates:
        return None
    mentioned = _mentioned_candidate_ids(text, candidates)
    if not mentioned:
        return None
    knowledge_ids = [c["id"] for c in candidates if c.get("kind") != "information"]
    low = text.lower()
    if any(w in low for w in _EXCLUDE_WORDS):
        base = list(flow.get("selected") or knowledge_ids)
        remaining = [i for i in base if i not in mentioned]
        if not remaining:
            remaining = [i for i in knowledge_ids if i not in mentioned]
        return {"action": "select", "selected_ids": remaining, "custom": [], "reply": ""}
    wants_go = any(w in low for w in _GO_WORDS + _CONFIRM_WORDS)
    return {
        "action": "confirm" if wants_go else "select",
        "selected_ids": mentioned,
        "custom": [],
        "reply": "",
    }


async def interpret_selection_reply(
    message: str,
    flow: dict[str, Any],
    *,
    llm: Any = None,
) -> dict[str, Any]:
    """在候选待学知识待确认阶段，理解用户的自然语言回复。

    返回 {"action": "confirm"|"select"|"cancel"|"chat", "selected_ids": [...], "custom": [...], "reply": str}
    - 规则优先（零 Token）：确认 / 取消 / 序号选择 / 加上补充 / 名称匹配；
    - 规则未命中时再交给结构化 LLM 辅助判断；失败或不像选择指令则回落 chat（走原有意图路由）。
    - 本地确定性模式（无 llm 且未配置远程 Key）不调用 LLM，未命中规则直接回落 chat。
    """
    hit = _parse_selection_regex(message, flow)
    if hit is not None:
        return hit
    hit = _parse_selection_names(message, flow)
    if hit is not None:
        return hit
    candidates = flow.get("candidates") or []
    if not candidates or not str(message or "").strip():
        return {"action": "chat", "selected_ids": [], "custom": [], "reply": ""}
    if llm is None and is_local_llm_mode():
        return {"action": "chat", "selected_ids": [], "custom": [], "reply": ""}
    try:
        from pydantic import BaseModel, Field

        class SelectionDirective(BaseModel):
            action: str = Field("chat", description="confirm 确认并开始 / select 仅修改选择 / cancel 取消 / chat 其他对话")
            selected_ids: list[str] = Field(default_factory=list, description="选中的候选 id，如 c1、c3")
            custom: list[str] = Field(default_factory=list, description="用户额外补充的待学知识")
            reply: str = Field("", description="一句话回应")

        if llm is None:
            from backend.core.llm_factory import get_structured_llm

            llm = get_structured_llm("scout", SelectionDirective)
        listing = "\n".join(
            f"- {c['id']}: {c['knowledge']}（{'信息' if c.get('kind') == 'information' else '知识'}）"
            for c in candidates
        )
        out = await llm.ainvoke(
            [
                {
                    "role": "system",
                    "content": (
                        "你是学习诊断助手的对话理解器。学习者刚看到材料中抽取出的待学知识候选，"
                        "正在用自然语言确认要构建哪些知识。根据学习者的话判断意图："
                        "confirm=确认并开始生成学习材料；select=只修改勾选；cancel=取消；"
                        "chat=与选择无关的其他请求。selected_ids 只能从候选 id 里选。只输出结构化结果。"
                    ),
                },
                {
                    "role": "user",
                    "content": f"候选待学知识：\n{listing}\n当前已选：{flow.get('selected') or []}\n学习者说：{message}",
                },
            ]
        )
        data = out.model_dump() if hasattr(out, "model_dump") else (out if isinstance(out, dict) else {})
        action = str(data.get("action") or "chat").lower()
        if action not in ("confirm", "select", "cancel", "chat"):
            action = "chat"
        ids = [str(i) for i in (data.get("selected_ids") or []) if str(i) in {c["id"] for c in candidates}]
        custom = [str(x).strip() for x in (data.get("custom") or []) if str(x).strip()]
        if action in ("confirm", "select") and not ids and not custom and action == "confirm":
            ids = list(flow.get("selected") or [c["id"] for c in candidates if c.get("kind") != "information"])
        return {
            "action": action,
            "selected_ids": ids,
            "custom": custom,
            "reply": str(data.get("reply") or ""),
        }
    except Exception:  # noqa: BLE001 - 理解失败回落常规对话
        return {"action": "chat", "selected_ids": [], "custom": [], "reply": ""}


# ── 五步循环的对话式推进（以模型为单位、停在需要用户参与的边界）──────────
def _mutate(target: dict[str, Any], new_state: dict[str, Any]) -> None:
    target.clear()
    target.update(new_state)


async def _locked_step(state: dict[str, Any], agent_fns: dict[str, Any], **kw: Any) -> dict[str, Any]:
    out = await execute_step(state, **agent_fns, **kw)
    _mutate(state, out["session"])
    return out["event"]


async def iter_flow(
    state: dict[str, Any],
    action: str = "continue",
    *,
    answers: dict[str, str] | None = None,
    agent_fns: dict[str, Any] | None = None,
    max_steps: int = 8,
) -> AsyncIterator[dict[str, Any]]:
    """推进一个待学知识的五步循环，产出事件流，直到需要用户参与的边界：

    边界：
      - "inherit" : 到达某个 Coach 阶段卡（定向/示范/练习/变式/反馈），等用户点「下一阶段」；
      - "verify"  : 已出新情境验证题，等用户作答；
      - "done"    : 复诊判定泛化能力达标；
      - "error"   : 描述知识失败等异常。

    action：
      - "continue"：从当前阶段一路自动推进到下一个边界；
      - "advance_inherit"：完成当前 Coach 阶段并推进（全部阶段完成则自动出验证题）；
      - "submit_answers"：提交验证答案 → 判分 → 复诊 → 自动按复诊改方继续下一轮。

    传入的 state 会被原地更新为最新学习会话状态，调用方负责落库。
    """
    fns = dict(agent_fns or {})
    state.update(normalize_state(state))

    async def emit_boundary(kind: str, **extra: Any) -> dict[str, Any]:
        card = current_coach_stage(state) if kind == "inherit" else None
        return {
            "type": "flow_boundary",
            "boundary": kind,
            "stage": state.get("stage"),
            "knowledge": state.get("knowledge"),
            "round": state.get("round", 1),
            "current_stage": card,
            "current_submodel_id": state.get("current_submodel_id"),
            "failure_history": state.get("failure_history") or [],
            **extra,
        }

    if action == "advance_inherit":
        if state.get("stage") != "inherit":
            yield {"type": "flow_error", "message": f"当前阶段是 {state.get('stage')}，不在继承模型阶段"}
            return
        ev = await _locked_step(state, fns, advance=True)
        yield {"type": "flow_event", "event": ev}
        if ev.get("type") != "inherit_done":
            yield await emit_boundary("inherit")
            return
        # 所有 Coach 阶段完成 → 继续循环去出验证题
    elif action == "submit_answers":
        if state.get("stage") != "verify" or not answers:
            yield {"type": "flow_error", "message": "当前不在验证模型阶段或未提交答案"}
            return
        ev = await _locked_step(state, fns, answers=answers)
        yield {"type": "flow_event", "event": ev}
        # 进入复诊阶段 → 继续循环
    elif action not in ("continue", "run", "retry"):
        yield {"type": "flow_error", "message": f"未知的推进动作：{action}"}
        return

    for _ in range(max_steps):
        stage = state.get("stage")
        if stage == "done":
            yield await emit_boundary("done")
            return
        # 已经停在某个 Coach 阶段卡（如恢复会话后直接继续）
        if stage == "inherit" and state.get("coach_plan") and state.get("phase"):
            yield await emit_boundary("inherit", cursor=state.get("cursor", 0))
            return
        ev = await _locked_step(state, fns)
        yield {"type": "flow_event", "event": ev}
        etype = str(ev.get("type") or "")
        if etype == "describe" and ev.get("status") == "failed":
            yield await emit_boundary("error", error=ev.get("error") or "靶图拆解失败")
            return
        if etype in ("inherit_start", "inherit_current", "inherit_advance"):
            yield await emit_boundary("inherit", cursor=state.get("cursor", 0))
            return
        if etype == "verify_questions":
            yield await emit_boundary("verify")
            return
        if etype == "replan":
            nxt = str(ev.get("stage") or state.get("stage") or "")
            if nxt == "done":
                yield await emit_boundary("done", decision=ev.get("decision"))
                return
            continue
        if etype == "inherit_done":
            continue
        # describe / evaluate / materials / verify_graded：继续下一步
    yield {"type": "flow_error", "message": "五步循环单轮推进步数超限，请重试"}


def flow_snapshot(flow: dict[str, Any], state: dict[str, Any] | None = None) -> dict[str, Any]:
    """给前端侧栏的轻量快照：队列、当前知识、阶段与失败历史。"""
    f = normalize_flow(flow)
    st = state or {}
    return {
        "phase": f["phase"],
        "material": {
            k: f["material"].get(k)
            for k in ("title", "filename", "kind", "chars", "truncated", "sections")
        }
        if isinstance(f["material"], dict)
        else None,
        "candidates_count": len(f.get("candidates") or []),
        "selected": f.get("selected") or [],
        "current": f.get("current"),
        "queue": [
            {"knowledge": q.get("knowledge"), "model_hint": q.get("model_hint")}
            for q in f.get("queue") or []
            if isinstance(q, dict)
        ],
        "completed": f.get("completed") or [],
        "learning_session_id": f.get("learning_session_id"),
        "stage": st.get("stage"),
        "round": st.get("round", 1),
        "current_submodel_id": st.get("current_submodel_id"),
        "failure_history": st.get("failure_history") or [],
        "timeline": st.get("timeline") or [],
    }
