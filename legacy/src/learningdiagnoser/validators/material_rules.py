"""材料校验器：M1–M8。单条材料用 validate_material，整组用 validate_materials。"""
from __future__ import annotations

from typing import Any

from learningdiagnoser.schema.issue import Issue, issue as _issue
from learningdiagnoser.validators.target_graph_rules import check_factor_binding

POSITIVE_MIN = 3
NEGATIVE_MIN = 2
SIMILARITY_THRESHOLD = 0.8
CAUSAL_REQUIRED = {"positive", "negative", "contrast", "lower", "relation"}
RELATION_KEYWORDS = {
    "constant": ("不变", "恒定", "constant"),
    "positive": ("正相关", "上升", "增加"),
    "negative": ("负相关", "下降", "减少"),
    "linear": ("线性",),
    "nonlinear": ("非线性", "边际递减", "饱和"),
    "proportional": ("正比",),
    "inverse": ("反比",),
}


def _norm(text: str) -> str:
    return "".join(ch for ch in (text or "") if not ch.isspace())


def _bigrams(text: str) -> set[str]:
    t = _norm(text)
    return {t[i:i + 2] for i in range(len(t) - 1)}


def _jaccard(a: str, b: str) -> float:
    x, y = _bigrams(a), _bigrams(b)
    if not x or not y:
        return 0.0
    return len(x & y) / len(x | y)


def _submodel(graph: dict[str, Any], submodel_id: str) -> dict[str, Any] | None:
    for s in graph.get("submodels") or []:
        if isinstance(s, dict) and s.get("id") == submodel_id:
            return s
    return None


# ---------------- 单条材料 ----------------
def validate_material(graph: dict[str, Any], material: Any) -> list[Issue]:
    """逐片校验：M2b / M3 / M4 / M5 / M7。material 可以是 dataclass 或 dict。"""
    m = material.__dict__ if hasattr(material, "__dict__") else material
    out: list[Issue] = []
    sub = _submodel(graph, m.get("submodel_id", ""))
    if sub is None:
        return [_issue("M1", "submodel_not_found", "/submodel_id",
                      f"材料指向的子模型不存在：{m.get('submodel_id')!r}")]

    mtype = m.get("type")
    content = m.get("content") or ""
    space = sub.get("output_space") or {}
    concept = (space.get("concept") or "").strip()
    negatives = [n for n in (space.get("negative") or []) if isinstance(n, str)]

    if mtype == "positive" and concept and concept not in content:
        out.append(_issue("M2b", "positive_missing_concept", "/content",
                         f"正例未点明它属于「{concept}」"))

    if mtype == "negative":
        if "不是" not in content and "不属于" not in content:
            out.append(_issue("M2b", "negative_missing_negation", "/content",
                             "负例须写成「现象 b 不是概念 A」的形式"))
        if negatives and not any(n in content for n in negatives):
            out.append(_issue("M3", "negative_not_from_graph", "/content",
                             f"负例未引用靶图负概念 {negatives}"))

    if mtype == "contrast":
        refs = (m.get("align") or {}).get("lower_refs") or []
        if len(refs) != 2:
            out.append(_issue("M4", "contrast_needs_two_examples", "/align/lower_refs",
                             f"对比例组必须恰含两个特定例子，当前 {len(refs)} 个"))

    if mtype in CAUSAL_REQUIRED:
        causal = m.get("causal") or {}
        if not (causal.get("cause") and causal.get("effect")):
            out.append(_issue("M5", "causal_missing", "/causal",
                             "该类型材料必须交代 cause 与 effect"))

    if mtype == "relation":
        rt = sub.get("relation_type")
        declared = m.get("relation_type") or rt
        if declared != rt:
            out.append(_issue("M7", "relation_type_mismatch", "/relation_type",
                             f"材料关系类型 {declared!r} 与靶图 {rt!r} 不一致"))
        keywords = RELATION_KEYWORDS.get(rt or "", ())
        if keywords and not any(k in content for k in keywords):
            out.append(_issue("M7", "relation_direction_missing", "/content",
                             f"关系材料未写出方向/类型关键词 {keywords}"))

    return out


# ---------------- 整组材料 ----------------
def validate_materials(graph: dict[str, Any], materials: list[Any]) -> list[Issue]:
    """整组校验：M1 类型齐全 / M2 数量下限 / M6 因素变量 / M8 验证去重 + 每条单条规则。"""
    items = [m.__dict__ if hasattr(m, "__dict__") else m for m in materials]
    out: list[Issue] = []

    for sub in graph.get("submodels") or []:
        sid = sub.get("id")
        owned = [m for m in items if m.get("submodel_id") == sid]
        have = {m.get("type") for m in owned}

        for required in sub.get("materials_required") or []:
            if required not in have:
                out.append(_issue("M1", "material_type_missing", f"/{sid}",
                                 f"缺少必备材料类型：{required}"))

        if sub.get("model_type") == "discriminative":
            n_pos = sum(1 for m in owned if m.get("type") == "positive")
            n_neg = sum(1 for m in owned if m.get("type") == "negative")
            if n_pos < POSITIVE_MIN:
                out.append(_issue("M2", "positive_too_few", f"/{sid}",
                                 f"正例需 ≥{POSITIVE_MIN}，当前 {n_pos}"))
            if n_neg < NEGATIVE_MIN:
                out.append(_issue("M2", "negative_too_few", f"/{sid}",
                                 f"负例需 ≥{NEGATIVE_MIN}，当前 {n_neg}"))

        for m in owned:
            out.extend(validate_material(graph, m))
            if m.get("type") == "factor":
                out.extend(check_factor_binding(graph, m))

        verifies = [m for m in owned if m.get("type") == "verify"]
        examples = [m for m in owned if m.get("type") != "verify"]
        for v in verifies:
            for e in examples:
                sim = _jaccard(v.get("content", ""), e.get("content", ""))
                if sim >= SIMILARITY_THRESHOLD:
                    out.append(_issue("M8", "verify_duplicates_example", "/content",
                                     f"验证材料与 {e.get('type')}「{e.get('title')}」高度相似（{sim:.2f}）"))
                    break

    return out


def is_clean(graph: dict[str, Any], materials: list[Any]) -> bool:
    return not validate_materials(graph, materials)
