# backend/agents/diagnostician/local.py
# 本地确定性七项学况诊断：结合学习者历史画像（profile）与验证反馈（verification），
# 不调用大模型。无历史时按「一般新手先验」，有验证反馈时按反馈更新坍缩/掌握度/误区判断。
from __future__ import annotations

from typing import Any

from backend.agents.diagnostician.prompts import DIAGNOSIS_DIMENSIONS

_DIM_NAMES = dict(DIAGNOSIS_DIMENSIONS)


def _names(graph: dict[str, Any]) -> list[str]:
    out = []
    for s in graph.get("submodels") or []:
        if isinstance(s, dict):
            name = str(s.get("name") or s.get("id") or "").strip()
            if name:
                out.append(name)
    return out


def _verification_facts(verification: dict[str, Any] | None) -> dict[str, Any]:
    v = verification if isinstance(verification, dict) else {}
    items = [i for i in v.get("items") or [] if isinstance(i, dict)]
    scored = [i for i in items if isinstance(i.get("score"), (int, float))]
    passed = [str(s) for s in v.get("passed_submodels") or []]
    failed = [str(s) for s in v.get("failed_submodels") or []]
    level = str(v.get("generalization_level") or "pending")
    memory_items = sum(1 for i in items if i.get("kind") == "memory")
    learn_items = sum(1 for i in items if i.get("kind") == "learn")
    return {
        "present": bool(scored) or bool(passed) or bool(failed),
        "scored": scored,
        "passed": passed,
        "failed": failed,
        "level": level,
        "average": v.get("average_score"),
        "memory_items": memory_items,
        "learn_items": learn_items,
        "failure_tags": list(v.get("failure_tags") or []),
        "items": items,
    }


def _item(key: str, verdict: str, severity: str, evidence: str, suggestion: str) -> dict[str, Any]:
    return {
        "dimension": key,
        "name": _DIM_NAMES.get(key, key),
        "verdict": verdict,
        "severity": severity,
        "evidence": evidence,
        "suggestion": suggestion,
        "missing": False,
    }


def local_diagnose(
    graph: dict[str, Any],
    profile: dict[str, Any] | None = None,
    verification: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """按第 34 章七项逐项给出确定性诊断条目（顺序固定）。"""
    p = profile if isinstance(profile, dict) else {}
    facts = _verification_facts(verification)
    names = _names(graph)
    known = [str(x) for x in p.get("known") or [] if str(x).strip()]
    transfer = p.get("transfer") if isinstance(p.get("transfer"), dict) else {}
    pos = [str(x) for x in transfer.get("positive") or [] if str(x).strip()]
    neg = [str(x) for x in transfer.get("negative") or [] if str(x).strip()]
    direction = str(p.get("preferred_direction") or "bottom_up")
    has_history = bool(p) and str(p.get("source") or "") != "default_prior"
    profile_bits = []
    if p.get("goal"):
        profile_bits.append(f"目标：{p.get('goal')}")
    if known:
        profile_bits.append(f"已学：{'、'.join(known[:5])}")
    evidence_profile = "；".join(profile_bits) if profile_bits else "无历史画像（一般新手先验）"

    # 1. 学习误区（记言待学）
    if facts["present"] and (facts["failed"] or facts["memory_items"] > 0 or "no_learn_item" in facts["failure_tags"]):
        if facts["memory_items"] > 0 or "no_learn_item" in facts["failure_tags"]:
            lm_verdict = "检测到记忆/复述型验证：存在记言待学风险，把记忆目标当成了学习目标"
            lm_ev = f"记忆题 {facts['memory_items']} 道、学习题 {facts['learn_items']} 道"
        else:
            lm_verdict = "验证题未通过：存在记言待学风险——可能只记住了讲解表述，未形成可泛化模型"
            lm_ev = f"未通过子模型：{'、'.join(facts['failed'])}（均分 {facts['average']}）"
        lm = _item(
            "learning_misconception",
            lm_verdict,
            "medium",
            lm_ev,
            "用未见验证材料检验泛化，明确学习目标是可泛化的模型而非复述讲解",
        )
    else:
        lm = _item(
            "learning_misconception",
            "暂未发现学习误区（继续用未见情境题复核泛化）"
            if facts["present"]
            else "尚未验证，按一般新手先验：暂未发现学习误区",
            "low",
            "验证反馈" if facts["present"] else evidence_profile,
            "保持用未见情境检测泛化，确认模型可迁移到新情况",
        )

    # 2. 学习偏好
    pref_label = "自上学习（先看规则再配例子）" if direction == "top_down" else "自下学习（先看例子再归纳）"
    if str(direction) == "mixed":
        pref_label = "上下结合（混合编排）"
    lp = _item(
        "learning_preference",
        f"学习者偏好：{pref_label}" if has_history else f"无历史画像，按一般新手先验：{pref_label}",
        "low",
        evidence_profile,
        "按偏好决定 Coach 的例规（自下）/规例（自上）编排顺序",
    )

    # 3. 坍缩误区（下层丢失 / 上层丢失 / 下上错配）
    if facts["present"] and facts["failed"]:
        collapse = _item(
            "collapse",
            "验证未通过：可能下层丢失（例子未支撑起上层规则）或下上错配（上层判据与下层例子未对齐）",
            "medium",
            f"失败子模型：{'、'.join(facts['failed'])}；泛化度 {facts['level']}",
            "补充更低抽象层级的下层例子，并重新核对上料判据与例子的一一对应",
        )
    elif facts["present"] and facts["level"] in ("high", "medium"):
        collapse = _item(
            "collapse",
            "验证通过：上下层对齐，未见明显知识坍缩",
            "low",
            f"泛化度 {facts['level']}，均分 {facts['average']}",
            "继续保持上下层对应，迁移时保留例子细节",
        )
    else:
        collapse = _item(
            "collapse",
            "尚未验证，按一般新手先验：暂未见知识坍缩迹象（待验证反馈确认）",
            "low",
            evidence_profile,
            "验证后若发现坍缩，按其类型补对应材料",
        )

    # 4. 适配解释
    sample = "、".join(names[:3]) or "待学知识"
    apt_explanation = _item(
        "apt_explanation",
        f"用贴近学习者日常经验的具体实例解释 {sample}，再引导归纳上层规则",
        "low",
        evidence_profile,
        "解释口径随学习者背景调整；例子保留具体细节以便抽象",
    )

    # 5. 既有知识（正/负迁移）
    if known or pos or neg:
        pk_verdict = f"既有知识：{'、'.join(known[:4]) or '未记录'}；潜在正迁移：{'、'.join(pos[:3]) or '无'}；潜在负迁移：{'、'.join(neg[:3]) or '无'}"
        pk_sev = "medium" if neg else "low"
        pk_ev = f"来源：{p.get('source') or '学习者历史画像'}"
        pk_sug = "负迁移项配对比例组划清边界；正迁移项可复用来加速"
    else:
        pk_verdict = "无历史画像，按一般新手先验：假定无相关既有知识（零基础）"
        pk_sev = "low"
        pk_ev = evidence_profile
        pk_sug = "从具体例子建立输入/输出概念判别模型，避免预设前置知识"
    pk = _item("prior_knowledge", pk_verdict, pk_sev, pk_ev, pk_sug)

    # 6. 适配拆分
    subs = []
    for s in graph.get("submodels") or []:
        if isinstance(s, dict) and s.get("id"):
            role = s.get("role") or s.get("model_type") or ""
            subs.append(f"{s.get('id')}·{s.get('name') or s.get('id')}（{role}）")
    apt_split = _item(
        "apt_split",
        f"按靶图拆分 {len(subs)} 个子模型分别渐构（一次只学一个子模型）：{'；'.join(subs[:5])}",
        "low",
        "靶图结构",
        "若某子模型仍过难，可按依赖关系继续拆小；已掌握的子知识可作正迁移复用",
    )

    # 7. 掌握情况（泛化程度，由验证材料评估）
    if not facts["present"] or facts["level"] == "pending":
        mastery = _item(
            "mastery",
            "尚未验证：掌握情况（泛化程度）未知",
            "low",
            "无验证反馈",
            "完成验证环节后再评估，不能仅凭三个表述判断掌握",
        )
    else:
        level = facts["level"]
        if level == "high":
            mastery = _item(
                "mastery",
                f"泛化能力达标（high，均分 {facts['average']}）",
                "low",
                f"通过子模型：{'、'.join(facts['passed']) or '无'}",
                "可迁移到新情境或进入下一知识",
            )
        elif level == "medium":
            mastery = _item(
                "mastery",
                f"泛化程度中等（medium，均分 {facts['average']}）：部分子模型未稳",
                "medium",
                f"通过：{'、'.join(facts['passed']) or '无'}；失败：{'、'.join(facts['failed']) or '无'}",
                "针对失败子模型补验证材料并回流复诊",
            )
        else:
            mastery = _item(
                "mastery",
                f"泛化不足（{level}，均分 {facts['average']}）：尚未形成稳定可泛化模型",
                "high",
                f"失败子模型：{'、'.join(facts['failed']) or '无'}",
                "优先补未见验证材料并改材料重学，必要时重拆靶图",
            )

    ordered = [
        lm, lp, collapse, apt_explanation, pk, apt_split, mastery,
    ]
    by_key = {i["dimension"]: i for i in ordered}
    return [by_key[key] for key, _name in DIAGNOSIS_DIMENSIONS]


def local_summary(items: list[dict[str, Any]], facts: dict[str, Any]) -> str:
    lvl = facts.get("level")
    if facts.get("present") and lvl and lvl != "pending":
        return f"本地诊断：结合验证反馈（泛化度 {lvl}）完成七项学况评估"
    return "本地诊断：无验证反馈，按学习者画像/一般新手先验完成七项学况评估"
