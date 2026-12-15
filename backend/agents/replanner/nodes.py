# backend/agents/replanner/nodes.py
# Replanner 图的节点：
#   classify（LLM 给失败子模型归类失败类型；无失败不调 LLM；未知类型/漏项用规则兜底）
#   → decide（纯函数条件回环：continue / rematerialize（改材料）/ rebuild_graph（重拆靶图））

from typing import Any

from pydantic import BaseModel, ConfigDict

from backend.agents.replanner.prompts import (
    FAILURE_LABELS,
    SYSTEM_PROMPT,
    build_user_prompt,
)
from backend.agents.replanner.state import ReplannerState
from backend.core.exceptions import AgentExecutionError
from backend.core.llm_factory import get_structured_llm

# 属于「靶图拆分层面」的失败类型 → 直接重拆靶图
REBUILD_TYPES = frozenset(
    {"mismatch_lower_upper", "mismatch_judge_relation", "encoding_burden"}
)

# 改材料时的针对性提示（第 34 章「制定材料」）
MATERIAL_HINTS: dict[str, str] = {
    "rote_memory": "用验证材料测未见情况，明确目标不是记住讲解；删减诱导背诵的表述",
    "lower_lost": "补充下层例子与对比例组，降低例子抽象层级",
    "upper_lost": "补上层材料（判据 / 映射规律）并用验证材料引导从例子回到上层",
    "mismatch_lower_upper": "重新核对上料判据与其下层例子的对应关系（需重拆靶图）",
    "mismatch_judge_relation": "重新核对联结模型与两端判别模型的对应关系（需重拆靶图）",
    "encoding_burden": "拆分过细导致编码繁重：合并或简化子模型，并换更直观的例子",
}


# ── 结构化输出 Schema（LLM 直接返回该结构的对象）────────────────
class FailureItemOutput(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    submodel_id: str
    failure_type: str
    reason: str = ""


class ReplannerOutput(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    items: list[FailureItemOutput] = []


def _to_dict(out: Any) -> dict[str, Any]:
    if isinstance(out, dict):
        return out
    if hasattr(out, "model_dump"):
        return dict(out.model_dump())
    raise AgentExecutionError(
        f"模型输出无法解析为复诊结果：{type(out).__name__}", agent_type="replanner"
    )


def _failure_item(sid: str, ftype: str, reason: str) -> dict[str, Any]:
    if ftype not in FAILURE_LABELS:
        ftype = "rote_memory"
    return {
        "submodel_id": sid,
        "failure_type": ftype,
        "failure_label": FAILURE_LABELS[ftype],
        "reason": reason,
    }


def rule_classify(verification: dict[str, Any]) -> list[dict[str, Any]]:
    """规则兜底分类（LLM 不可用 / LLM 漏项时）：失败题按记言待学处理。"""
    failed = [str(s) for s in (verification.get("failed_submodels") or [])]
    items = {
        str(i.get("submodel_id")): i
        for i in verification.get("items") or []
        if isinstance(i, dict)
    }
    out: list[dict[str, Any]] = []
    for sid in failed:
        item = items.get(sid) or {}
        if item.get("kind") == "memory":
            reason = "失败题为记忆复述题：按记言待学处理"
        else:
            reason = "规则兜底：无法判断具体失败类型，默认按记言待学处理"
        out.append(_failure_item(sid, "rote_memory", reason))
    return out


async def classify_node(state: ReplannerState) -> dict[str, Any]:
    """节点一：为失败子模型归类失败类型；没有失败子模型则不调用 LLM。"""
    report = state["verification"]
    failed = [str(s) for s in (report.get("failed_submodels") or [])]
    if not failed:
        return {"failure_items": []}

    llm = state.get("llm") or get_structured_llm("replanner", ReplannerOutput)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": build_user_prompt(report, state.get("diagnosis")),
        },
    ]
    out = await llm.ainvoke(messages)
    data = _to_dict(out)

    got: dict[str, dict[str, Any]] = {}
    raw_items = data.get("items") if isinstance(data.get("items"), list) else []
    for raw in raw_items:
        if hasattr(raw, "model_dump") and not isinstance(raw, dict):
            raw = raw.model_dump()
        if not isinstance(raw, dict):
            continue
        sid = str(raw.get("submodel_id") or "").strip()
        if not sid or sid not in failed or sid in got:
            continue
        got[sid] = _failure_item(
            sid,
            str(raw.get("failure_type") or "").strip(),
            str(raw.get("reason") or "").strip(),
        )

    items: list[dict[str, Any]] = []
    for sid in failed:
        items.append(
            got.get(sid)
            or _failure_item(sid, "rote_memory", "LLM 未分类该子模型，按记言待学兜底")
        )
    return {"failure_items": items}


def decide_node(state: ReplannerState) -> dict[str, Any]:
    """节点二（纯函数）：条件回环决策。

    规则：
      1. 无失败子模型：pending → 先完成验证（next_step=examiner）；否则达标保持（next_step=done）。
      2. 主导失败类型 ∈ {下上错配, 判联错配, 编码繁重} → 重拆靶图（next_step=architect）。
      3. 同一失败类型历史连续出现（本次 + 历史 ≥2 次）→ 重拆靶图（材料反复不过说明拆错了）。
      4. 其余 → 改材料（next_step=material_smith），附针对性 material_hints。
    """
    report = state.get("verification") or {}
    items = state.get("failure_items") or []
    history = [str(h) for h in (state.get("failure_history") or [])]
    level = str(report.get("generalization_level") or "pending")
    failed = list(report.get("failed_submodels") or [])

    if not failed:
        if level == "pending":
            return {
                "action": "continue",
                "strategy": "先完成验证",
                "next_step": "examiner",
                "dominant_failure": "",
                "material_hints": [],
                "reason": "验证尚未判分（pending），需先完成验证再复诊",
            }
        return {
            "action": "continue",
            "strategy": "保持",
            "next_step": "done",
            "dominant_failure": "",
            "material_hints": [],
            "reason": f"验证通过（泛化度 {level}），保持当前材料与靶图",
        }

    counts: dict[str, int] = {}
    order: list[str] = []
    for it in items:
        t = str(it.get("failure_type") or "rote_memory")
        if t not in counts:
            counts[t] = 0
            order.append(t)
        counts[t] += 1

    # 靶图错配类一旦出现就重拆（哪怕不是多数：说明拆分本身错了）；否则取出现最多的
    rebuild_hits = [t for t in order if t in REBUILD_TYPES]
    dominant = (
        rebuild_hits[0]
        if rebuild_hits
        else (max(order, key=lambda t: counts[t]) if order else "")
    )

    # 历史连续出现次数（最近在末尾）
    streak = 0
    for h in reversed(history):
        if h == dominant:
            streak += 1
        else:
            break
    repeat_trigger = bool(dominant) and streak >= 1  # 本次 + 历史 ≥ 2 次

    hints: list[str] = []
    for t in order:
        h = MATERIAL_HINTS.get(t)
        if h and h not in hints:
            hints.append(h)

    label = FAILURE_LABELS.get(dominant, dominant)
    if rebuild_hits:
        action, strategy, next_step = "rebuild_graph", "重拆靶图", "architect"
        reason = f"主导失败类型为「{label}」，属靶图层面的错配 / 过细，需重拆靶图"
    elif repeat_trigger:
        action, strategy, next_step = "rebuild_graph", "重拆靶图", "architect"
        reason = f"同一失败类型「{label}」连续出现 ≥2 次：材料反复不过说明拆错了，触发重拆靶图"
    else:
        action, strategy, next_step = "rematerialize", "改材料", "material_smith"
        reason = f"主导失败类型为「{label}」，属材料可对治问题，改材料后重走 Coach → Examiner"

    return {
        "action": action,
        "strategy": strategy,
        "next_step": next_step,
        "dominant_failure": dominant,
        "material_hints": hints,
        "reason": reason,
    }
