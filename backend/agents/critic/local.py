# backend/agents/critic/local.py
# 本地确定性六维评审：不调用大模型，仅依据材料结构与 M1–M8 校验结果打分。
from __future__ import annotations

from typing import Any

from backend.rules.material_rules import CAUSAL_REQUIRED, validate_materials

DIMENSIONS_LOCAL: tuple[tuple[str, str], ...] = (
    ("alignment", "C1"),
    ("causal", "C2"),
    ("contrast", "C3"),
    ("abstraction", "C4"),
    ("anti_rote", "C5"),
    ("verify_unseen", "C6"),
)


def _clamp(score: float) -> float:
    return max(1.0, min(5.0, round(score, 1)))


def score_local(graph: dict[str, Any], materials: list[dict[str, Any]]) -> dict[str, Any]:
    """按结构可检查的维度给六维分数（1–5），并给出低分理由。"""
    mats = [m for m in materials if isinstance(m, dict)]
    issues = validate_materials(graph, mats)
    codes = {i.code for i in issues}
    rules = {i.rule for i in issues}
    subs = [s for s in (graph.get("submodels") or []) if isinstance(s, dict)]

    comments: dict[str, str] = {}

    alignment = 5.0
    if "positive_missing_concept" in codes:
        alignment -= 1.0
        comments["alignment"] = "有正例未点明它属于目标概念"
    if "negative_missing_negation" in codes or "negative_not_from_graph" in codes:
        alignment -= 1.5
        comments["alignment"] = "负例未写成「现象不是概念」或未引用靶图负概念"
    if "material_type_missing" in codes or "positive_too_few" in codes or "negative_too_few" in codes:
        alignment -= 1.5
        comments["alignment"] = "材料类型或数量不满足必备要求"
    if "relation_type_mismatch" in codes or "relation_direction_missing" in codes:
        alignment -= 1.0
        comments["alignment"] = "关系材料未与靶图关系类型/方向对齐"
    if "factor_mediator_mismatch" in codes or "factor_submodel_missing" in codes:
        alignment -= 1.0
        comments["alignment"] = "因素材料变量未落在靶图中介变量内"

    causal_req = [m for m in mats if m.get("type") in CAUSAL_REQUIRED]
    if causal_req:
        with_causal = sum(
            1
            for m in causal_req
            if isinstance(m.get("causal"), dict)
            and m["causal"].get("cause")
            and m["causal"].get("effect")
        )
        causal = _clamp(1.0 + 4.0 * with_causal / len(causal_req))
        if causal < 3.0:
            comments["causal"] = "部分例子/关系材料未交代因果（cause/effect）"
    else:
        causal = 5.0 if "causal_missing" not in codes else 2.0
        if causal < 3.0:
            comments["causal"] = "缺少交代因果的材料"

    contrast = 5.0
    if "contrast_needs_two_examples" in codes:
        contrast = 2.0
        comments["contrast"] = "对比例组未恰含两个特定例子"
    else:
        has_contrast = any(m.get("type") == "contrast" for m in mats)
        disc_subs = [s for s in subs if s.get("model_type") == "discriminative"]
        if disc_subs and not has_contrast:
            contrast = 3.5
            comments["contrast"] = "判别模型尚未提供对比例组"
    if "concept_only_has_relation" in rules:
        contrast = min(contrast, 2.0)

    abstraction = 5.0
    for sub in subs:
        sid = sub.get("id")
        types = {m.get("type") for m in mats if m.get("submodel_id") == sid}
        if not {"upper", "lower"} & types:
            abstraction = min(abstraction, 2.0)
            comments["abstraction"] = "存在子模型缺少上层或下层材料"
        elif "lower" not in types and sub.get("model_type") == "discriminative":
            abstraction = min(abstraction, 3.0)
            comments["abstraction"] = "判别模型缺少可降低抽象层级的下层材料"
        elif "upper" not in types:
            abstraction = min(abstraction, 3.0)
            comments["abstraction"] = "缺少上层规述材料，存在上层丢失风险"

    anti_rote = 5.0
    verifies = [m for m in mats if m.get("type") == "verify"]
    if any(str(m.get("kind") or "learn") == "memory" for m in verifies):
        anti_rote = 2.0
        comments["anti_rote"] = "验证材料退化为记忆重现已见内容"
    elif any(
        ("复述" in str(m.get("content") or "") or "背诵" in str(m.get("content") or ""))
        and "未见" not in str(m.get("content") or "")
        for m in verifies
    ):
        anti_rote = 2.5
        comments["anti_rote"] = "验证材料诱导复述/背诵而非泛化"

    verify_unseen = 5.0
    if not verifies:
        verify_unseen = 1.0
        comments["verify_unseen"] = "缺少未见情况验证材料"
    elif "verify_duplicates_example" in codes:
        verify_unseen = 2.0
        comments["verify_unseen"] = "验证材料与已有学习材料高度相似，未测未见情况"

    return {
        "scores": {
            "alignment": _clamp(alignment),
            "causal": _clamp(causal),
            "contrast": _clamp(contrast),
            "abstraction": _clamp(abstraction),
            "anti_rote": _clamp(anti_rote),
            "verify_unseen": _clamp(verify_unseen),
        },
        "comments": comments,
        "missing": [],
    }
