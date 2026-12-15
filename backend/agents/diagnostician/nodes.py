# backend/agents/diagnostician/nodes.py
# Diagnostician 图的节点：
#   diagnose（七项诊断：LLM 结构化输出 → 按固定七项规范化，缺项用先验补齐）
#   → advise（纯函数：学习方向建议 + 第 34 章「制定材料」针对性材料提示）

from typing import Any

from pydantic import BaseModel, ConfigDict

from backend.agents.diagnostician.prompts import (
    DIAGNOSIS_DIMENSIONS,
    SYSTEM_PROMPT,
    build_user_prompt,
)
from backend.agents.diagnostician.state import DiagnosticianState
from backend.core.exceptions import AgentExecutionError
from backend.core.llm_factory import get_structured_llm

ALLOWED_SEVERITIES = ("low", "medium", "high")
ALLOWED_DIRECTIONS = ("bottom_up", "top_down")
_DIM_NAMES = dict(DIAGNOSIS_DIMENSIONS)


# ── 结构化输出 Schema（LLM 直接返回该结构的对象）────────────────
class DiagnosisItemOutput(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    dimension: str
    verdict: str = ""
    severity: str = "low"
    evidence: str = ""
    suggestion: str = ""


class DiagnosticianOutput(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    items: list[DiagnosisItemOutput] = []
    recommended_direction: str = ""
    summary: str = ""


def _to_dict(out: Any) -> dict[str, Any]:
    if isinstance(out, dict):
        return out
    if hasattr(out, "model_dump"):
        return dict(out.model_dump())
    raise AgentExecutionError(
        f"模型输出无法解析为诊断结果：{type(out).__name__}", agent_type="diagnostician"
    )


def _dedup(items: list[str]) -> list[str]:
    out: list[str] = []
    for s in items:
        if s and s not in out:
            out.append(s)
    return out


def prior_item(
    key: str,
    graph: dict[str, Any],
    profile: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """某一维度的一般新手先验条目（LLM 漏项或三层兜底时使用）。

    第 34 章：没有知识结构（历史信息）时，以一般人在学习该知识时的普遍状态作先验。
    """
    p = profile or {}
    has_history = bool(p)
    direction = str(p.get("preferred_direction") or "bottom_up")
    transfer = p.get("transfer") if isinstance(p.get("transfer"), dict) else {}
    known = list(p.get("known") or [])
    pos = list(transfer.get("positive") or [])
    neg = list(transfer.get("negative") or [])

    if key == "learning_misconception":
        verdict = (
            "按一般学习者先验：暂未见明显记言待学迹象（待验证反馈复核）"
            if has_history
            else "无历史画像，按一般新手先验：暂未见记言待学迹象"
        )
        suggestion = "用验证材料测未见情况，避免停留在复述讲解"
    elif key == "learning_preference":
        label = (
            "自上学习（先看规则再配例子）"
            if direction == "top_down"
            else "自下学习（先看例子再归纳）"
        )
        verdict = (
            f"按学习者偏好：{label}"
            if has_history
            else f"无历史画像，按一般新手先验：{label}"
        )
        suggestion = "按偏好决定 Coach 的例规 / 规例编排顺序"
    elif key == "collapse":
        verdict = "按一般新手先验：暂未见下层丢失 / 上层丢失 / 下上错配（待验证反馈确认）"
        suggestion = "验证后若发现坍缩，按其类型补对应材料"
    elif key == "apt_explanation":
        verdict = "按一般新手先验：用待学知识最贴近的具体实例作解释"
        suggestion = "解释口径随学习者背景调整"
    elif key == "prior_knowledge":
        if known or pos or neg:
            verdict = f"既有知识 {known}；潜在正迁移 {pos}；潜在负迁移 {neg}"
        else:
            verdict = "无历史画像，按一般新手先验：假定无相关既有知识（零基础）"
        suggestion = "负迁移项配对比例组划清边界；正迁移项可复用来加速"
    elif key == "apt_split":
        subs = [
            str(s.get("id"))
            for s in (graph.get("submodels") or [])
            if isinstance(s, dict) and s.get("id")
        ]
        verdict = f"按靶图给定拆分 {subs} 分别渐构（一次只学一个子模型）"
        suggestion = "若学习者基础薄弱，可按依赖顺序拆成更小单元"
    else:  # mastery
        verdict = "尚未验证，按一般新手先验：掌握情况（泛化程度）未知"
        suggestion = "学习后必须经验证材料评估掌握情况，不能凭三个表述判断"

    return {
        "dimension": key,
        "name": _DIM_NAMES.get(key, key),
        "verdict": verdict,
        "severity": "low",
        "evidence": "一般新手先验",
        "suggestion": suggestion,
        "missing": True,
    }


async def diagnose_node(state: DiagnosticianState) -> dict[str, Any]:
    """节点一：调用结构化 LLM 做七项诊断，并按固定七项规范化（乱序重排、未知丢弃、缺项先验补齐）。"""
    llm = state.get("llm") or get_structured_llm("diagnostician", DiagnosticianOutput)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": build_user_prompt(
                state["graph"], state.get("profile") or {}, state.get("verification")
            ),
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
        key = str(raw.get("dimension") or "").strip()
        if key not in _DIM_NAMES or key in got:
            continue  # 未知维度丢弃；重复维度取首个
        sev = str(raw.get("severity") or "low").strip().lower()
        if sev not in ALLOWED_SEVERITIES:
            sev = "low"
        fallback = prior_item(key, state["graph"], state.get("profile"))
        got[key] = {
            "dimension": key,
            "name": _DIM_NAMES[key],
            "verdict": str(raw.get("verdict") or "").strip() or fallback["verdict"],
            "severity": sev,
            "evidence": str(raw.get("evidence") or "").strip(),
            "suggestion": str(raw.get("suggestion") or "").strip(),
            "missing": False,
        }

    items: list[dict[str, Any]] = []
    missing: list[str] = []
    for key, _name in DIAGNOSIS_DIMENSIONS:
        if key in got:
            items.append(got[key])
        else:
            items.append(prior_item(key, state["graph"], state.get("profile")))
            missing.append(key)

    direction = str(data.get("recommended_direction") or "").strip()
    if direction not in ALLOWED_DIRECTIONS:
        direction = ""
    return {
        "items": items,
        "missing_dimensions": missing,
        "llm_direction": direction,
        "llm_summary": str(data.get("summary") or "").strip(),
    }


def advise_node(state: DiagnosticianState) -> dict[str, Any]:
    """节点二（纯函数）：依据七项诊断产出推荐学习方向 + 第 34 章「制定材料」针对性提示。"""
    items = state.get("items") or []
    profile = state.get("profile") or {}
    by_key = {i["dimension"]: i for i in items if isinstance(i, dict)}

    # 学习方向：LLM 建议 > 画像偏好 > bottom_up
    direction = state.get("llm_direction") or ""
    if direction not in ALLOWED_DIRECTIONS:
        pref = str(profile.get("preferred_direction") or "bottom_up")
        direction = "top_down" if pref == "top_down" else "bottom_up"

    def _text(key: str) -> str:
        item = by_key.get(key) or {}
        if item.get("missing"):
            # 先验补齐的条目（LLM 未给出该维度）不触发材料提示，避免「未见下层丢失」被关键词误命中
            return ""
        return " ".join(
            str(item.get(k) or "") for k in ("verdict", "evidence", "suggestion")
        )

    hints: list[str] = []
    collapse_text = _text("collapse")
    if "下层丢失" in collapse_text:
        hints.append("下层丢失 → 补充下层例子与对比例组，降低例子抽象层级")
    if "上层丢失" in collapse_text:
        hints.append(
            "上层丢失 → 提供验证材料让学习者意识到目标不是记住例子，并引导接触上层材料"
        )
    if "下上错配" in collapse_text:
        hints.append("下上错配 → 重新核对上料判据与其下层例子的对应关系")
    if "混淆" in collapse_text:
        hints.append("概念混淆 → 增加对比例组、外延对比、特征对比")

    misconception_text = _text("learning_misconception")
    if any(k in misconception_text for k in ("记言", "记忆", "复述", "背诵")):
        hints.append("记言待学 → 用验证材料测未见情况，明确目标不是记住讲解")

    prior_text = _text("prior_knowledge")
    if "负迁移" in prior_text and not any("对比例组" in h for h in hints):
        hints.append("负迁移 → 为易混旧知识配对比例组划清边界")

    if str((by_key.get("mastery") or {}).get("severity") or "") in ("medium", "high"):
        hints.append("掌握度不足 → 优先补验证材料，并在验证后回流复诊")

    return {
        "recommended_direction": direction,
        "material_hints": _dedup(hints),
        "summary": state.get("llm_summary")
        or "七项诊断完成（缺项按一般新手先验补齐）",
        "status": "ok",
    }
