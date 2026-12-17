# backend/agents/intake/nodes.py
# Intake 图的节点：extract（LLM 结构化抽取）→ merge（合并既有画像 + 一般新手先验）。

from typing import Any

from pydantic import BaseModel, ConfigDict

from backend.agents.intake.prompts import SYSTEM_PROMPT, build_user_prompt
from backend.agents.intake.state import IntakeState
from backend.core.exceptions import AgentExecutionError
from backend.core.knowledge import extract_knowledge
from backend.core.llm_factory import get_structured_llm, is_local_llm_mode

ALLOWED_DIRECTIONS = ("bottom_up", "top_down", "mixed")


# ── 结构化输出 Schema（LLM 直接返回该结构的对象）────────────────
class IntakeOutput(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    goal: str = ""
    known: list[str] = []
    preferred_direction: str = "bottom_up"
    positive_transfer: list[str] = []
    negative_transfer: list[str] = []
    notes: str = ""


def _to_dict(out: Any) -> dict[str, Any]:
    if isinstance(out, dict):
        return out
    if hasattr(out, "model_dump"):
        return dict(out.model_dump())
    raise AgentExecutionError(
        f"模型输出无法解析为学习画像：{type(out).__name__}", agent_type="intake"
    )


def _clean_list(value: Any) -> list[str]:
    """规整字符串数组：去空白、去空串、保序去重。"""
    if not isinstance(value, list):
        return []
    out: list[str] = []
    for item in value:
        s = str(item).strip() if item is not None else ""
        if s and s not in out:
            out.append(s)
    return out


def _dedup(items: list[str]) -> list[str]:
    out: list[str] = []
    for s in items:
        if s not in out:
            out.append(s)
    return out


def default_profile(goal: str = "") -> dict[str, Any]:
    """无任何历史信息时的一般新手先验画像。

    第 34 章：连学习者的知识结构（历史信息）也没有，就只能把一般人学习该知识时的
    普遍状态作为先验信息来实施推测。
    """
    return {
        "goal": goal,
        "known": [],
        "preferred_direction": "bottom_up",
        "transfer": {"positive": [], "negative": []},
        "notes": "无历史画像，采用一般新手先验（零基础、偏好自下学习）",
        "source": "default_prior",
    }


def _local_extract(conversation: list[dict[str, str]], goal_hint: str) -> dict[str, Any]:
    """本地规则抽取画像：目标 / 已学 / 偏好方向（零 Token）。"""
    user_texts = [
        str(m.get("content") or "").strip()
        for m in conversation
        if str(m.get("role") or "user") == "user" and str(m.get("content") or "").strip()
    ]
    last = user_texts[-1] if user_texts else ""
    goal = goal_hint.strip()
    if not goal and last:
        raw = extract_knowledge(last)
        segs = [s.strip() for s in __import__("re").split(r"[，,。；;！!？?\n]+", raw) if s.strip()]
        segs = [
            s
            for s in segs
            if not __import__("re").search(r"学过|先看|先给|先讲|偏好|自上|自下|混合|交替", s)
        ]
        goal = segs[0] if segs else ""
    known: list[str] = []
    for t in user_texts:
        for m in __import__("re").finditer(r"学过(.+?)(?:[，,。；;]|$)", t):
            for piece in __import__("re").split(r"[、,，和及\s]+", m.group(1)):
                s = piece.strip()
                if s and s not in known:
                    known.append(s)
    direction = "bottom_up"
    joined = " ".join(user_texts)
    if any(w in joined for w in ("先看规则", "先给规则", "自上", "先讲原理", "规例")):
        direction = "top_down"
    elif any(w in joined for w in ("混合", "都行", "交替")):
        direction = "mixed"
    return {
        "goal": goal,
        "known": known,
        "preferred_direction": direction,
        "positive_transfer": [],
        "negative_transfer": [],
        "notes": "本地规则抽取的学习画像（无大模型模式）",
    }


async def extract_node(state: IntakeState) -> dict[str, Any]:
    """节点一：调用结构化 LLM 从对话中抽取画像原始字段（失败由外层三层兜底接管）。"""
    if state.get("llm") is None and is_local_llm_mode():
        return {
            "extracted": _local_extract(
                state.get("conversation") or [], state.get("goal_hint") or ""
            )
        }
    llm = state.get("llm") or get_structured_llm("intake", IntakeOutput)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": build_user_prompt(
                state.get("conversation") or [], state.get("goal_hint") or ""
            ),
        },
    ]
    out = await llm.ainvoke(messages)
    return {"extracted": _to_dict(out)}


def merge_node(state: IntakeState) -> dict[str, Any]:
    """节点二：把抽取结果与既有画像合并；方向非法回退 bottom_up，缺省字段用先验补齐。

    合并规则：
      - goal：抽取的新目标 > 既有目标 > goal_hint
      - known / transfer：既有 + 抽取 合并保序去重（不丢旧历史）
      - preferred_direction：抽取 > 既有 > bottom_up；非枚举值回退 bottom_up
    """
    extracted = state.get("extracted") or {}
    existing = state.get("existing_profile") or {}
    goal_hint = (state.get("goal_hint") or "").strip()

    existing_transfer = (
        existing.get("transfer") if isinstance(existing.get("transfer"), dict) else {}
    )
    direction = str(
        extracted.get("preferred_direction")
        or existing.get("preferred_direction")
        or "bottom_up"
    )
    if direction not in ALLOWED_DIRECTIONS:
        direction = "bottom_up"

    goal = str(extracted.get("goal") or existing.get("goal") or goal_hint).strip()
    profile = {
        "goal": goal,
        "known": _dedup(_clean_list(existing.get("known")) + _clean_list(extracted.get("known"))),
        "preferred_direction": direction,
        "transfer": {
            "positive": _dedup(
                _clean_list(existing_transfer.get("positive"))
                + _clean_list(extracted.get("positive_transfer"))
            ),
            "negative": _dedup(
                _clean_list(existing_transfer.get("negative"))
                + _clean_list(extracted.get("negative_transfer"))
            ),
        },
        "notes": str(extracted.get("notes") or existing.get("notes") or ""),
        "source": "conversation",
    }
    return {"profile": profile, "status": "ok"}
