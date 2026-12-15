"""M0 靶图校验器：R0–R7 纯函数，无 IO、无 LLM、无全局状态。"""
from __future__ import annotations

from typing import Any, Callable

# Issue / issue 定义在 schema 层，此处 re-export，从本模块导入 Issue 的旧用法保持不变
from learningdiagnoser.schema.issue import Issue, issue as _issue

KNOWLEDGE_CLASSES = {"concept_only", "relation_with_context"}
ROLES = {"input_concept", "output_concept", "relation"}
MODEL_TYPES = {"discriminative", "associative"}
RELATION_TYPES = {
    "constant", "positive", "negative", "linear",
    "nonlinear", "proportional", "inverse",
}
MATERIAL_TYPES = {
    "upper", "lower", "positive", "negative", "contrast",
    "factor", "relation", "property", "verify",
}
REQUIRED_BY_MODEL = {
    "discriminative": {"upper", "positive", "negative", "verify"},
    "associative": {"upper", "factor", "relation", "verify"},
}
MAX_SUBMODELS = 7


def _submodels(g: dict[str, Any]) -> list[dict[str, Any]]:
    subs = g.get("submodels")
    return [s for s in subs if isinstance(s, dict)] if isinstance(subs, list) else []


def _deps(g: dict[str, Any]) -> list[dict[str, Any]]:
    deps = g.get("deps")
    return [d for d in deps if isinstance(d, dict)] if isinstance(deps, list) else []


def _by_id(g: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {s["id"]: s for s in _submodels(g) if isinstance(s.get("id"), str)}


def r0_knowledge_class(g: dict[str, Any]) -> list[Issue]:
    kc = g.get("knowledge_class")
    if kc not in KNOWLEDGE_CLASSES:
        return [_issue("R0", "knowledge_class_invalid", "/knowledge_class",
                      f"knowledge_class 必须是 {sorted(KNOWLEDGE_CLASSES)} 之一，当前为 {kc!r}")]
    return []


def r1_topology(g: dict[str, Any]) -> list[Issue]:
    out: list[Issue] = []
    subs = _submodels(g)
    if not subs:
        return [_issue("R1", "no_submodels", "/submodels", "靶图至少需要一个子模型")]

    seen: set[str] = set()
    for i, s in enumerate(subs):
        p = f"/submodels/{i}"
        sid, role, mt = s.get("id"), s.get("role"), s.get("model_type")
        if not isinstance(sid, str) or not sid:
            out.append(_issue("R1", "missing_id", p + "/id", "子模型缺少 id"))
            continue
        if sid in seen:
            out.append(_issue("R1", "duplicate_id", p + "/id", f"id 重复：{sid}"))
        seen.add(sid)
        if role not in ROLES:
            out.append(_issue("R1", "role_invalid", p + "/role", f"role 非法：{role!r}"))
        if mt not in MODEL_TYPES:
            out.append(_issue("R1", "model_type_invalid", p + "/model_type", f"model_type 非法：{mt!r}"))
        if role == "relation" and mt != "associative":
            out.append(_issue("R1", "relation_must_be_associative", p, "relation 子模型必须是 associative"))
        if role in {"input_concept", "output_concept"} and mt != "discriminative":
            out.append(_issue("R1", "concept_must_be_discriminative", p, "概念子模型必须是 discriminative"))

    ids = _by_id(g)
    edges: list[tuple[str, str]] = []
    for i, d in enumerate(_deps(g)):
        a, b = d.get("from"), d.get("to")
        if isinstance(a, str) and isinstance(b, str) and a in ids and b in ids:
            edges.append((a, b))
        else:
            out.append(_issue("R1", "dep_endpoint_missing", f"/deps/{i}",
                             f"依赖端点不存在：{a!r} -> {b!r}"))
        if d.get("kind") not in {"required", "soft"}:
            out.append(_issue("R1", "dep_kind_invalid", f"/deps/{i}/kind", "kind 必须是 required 或 soft"))

    kc = g.get("knowledge_class")
    if kc == "concept_only":
        if any(s.get("model_type") == "associative" or s.get("role") == "relation" for s in subs):
            out.append(_issue("R1", "concept_only_has_relation", "/submodels", "concept_only 靶图不得包含联结模型"))
        if edges:
            out.append(_issue("R1", "concept_only_has_deps", "/deps", "concept_only 靶图不应有依赖边"))
        expected = {s["id"] for s in subs if s.get("id")}
        if set(g.get("entry") or []) != expected or set(g.get("exit") or []) != expected:
            out.append(_issue("R1", "entry_exit_mismatch", "/entry",
                             f"concept_only 的 entry/exit 必须等于全部判别模型 {sorted(expected)}"))
    elif kc == "relation_with_context":
        for s in subs:
            if s.get("role") != "relation":
                continue
            rid = s.get("id")
            srcs = [a for a, b in edges if b == rid]
            if not any(ids[a].get("role") == "input_concept" for a in srcs):
                out.append(_issue("R1", "relation_missing_input", f"/submodels/{rid}",
                                 "relation 必须被至少一个 input_concept 指向"))
            if not any(ids[a].get("role") == "output_concept" for a in srcs):
                out.append(_issue("R1", "relation_missing_output", f"/submodels/{rid}",
                                 "relation 必须被至少一个 output_concept 指向"))
        indeg = {sid: 0 for sid in ids}
        outdeg = {sid: 0 for sid in ids}
        for a, b in edges:
            outdeg[a] += 1
            indeg[b] += 1
        entry_exp = {k for k, v in indeg.items() if v == 0}
        exit_exp = {k for k, v in outdeg.items() if v == 0}
        if set(g.get("entry") or []) != entry_exp:
            out.append(_issue("R1", "entry_mismatch", "/entry", f"entry 应为 {sorted(entry_exp)}"))
        if set(g.get("exit") or []) != exit_exp:
            out.append(_issue("R1", "exit_mismatch", "/exit", f"exit 应为 {sorted(exit_exp)}"))
    return out


def r2_negative(g: dict[str, Any]) -> list[Issue]:
    out: list[Issue] = []
    for i, s in enumerate(_submodels(g)):
        if s.get("model_type") != "discriminative":
            continue
        p = f"/submodels/{i}/output_space/negative"
        space = s.get("output_space") or {}
        concept = (space.get("concept") or "").strip()
        negs = [n.strip() for n in (space.get("negative") or []) if isinstance(n, str) and n.strip()]
        if not negs:
            out.append(_issue("R2", "negative_empty", p, "判别模型必须有负概念"))
        elif any(n == concept for n in negs):
            out.append(_issue("R2", "negative_is_self", p, "负概念不能与正概念同名"))
    return out


def r3_relation_type(g: dict[str, Any]) -> list[Issue]:
    out: list[Issue] = []
    for i, s in enumerate(_submodels(g)):
        if s.get("model_type") != "associative":
            continue
        rt = s.get("relation_type")
        if rt not in RELATION_TYPES:
            out.append(_issue("R3", "relation_type_invalid", f"/submodels/{i}/relation_type",
                             f"relation_type 必须取自 {sorted(RELATION_TYPES)}，当前为 {rt!r}"))
    return out


def r4_mediators(g: dict[str, Any]) -> list[Issue]:
    out: list[Issue] = []
    for i, s in enumerate(_submodels(g)):
        if s.get("model_type") != "associative":
            continue
        p = f"/submodels/{i}/mediators"
        if "mediators" not in s:
            out.append(_issue("R4", "mediators_missing", p, "associative 必须显式给出 mediators（可为空数组）"))
        elif not isinstance(s.get("mediators"), list):
            out.append(_issue("R4", "mediators_not_list", p, "mediators 必须是数组"))
    return out


def r5_contrast(g: dict[str, Any]) -> list[Issue]:
    out: list[Issue] = []
    kc = g.get("knowledge_class")
    for i, s in enumerate(_submodels(g)):
        if s.get("model_type") != "discriminative":
            continue
        cs = s.get("contrast_set") or []
        p = f"/submodels/{i}/contrast_set"
        if kc == "concept_only" and not cs:
            out.append(_issue("R5", "contrast_empty", p, "concept_only 必须给出 contrast_set"))
        elif not cs:
            notes = (s.get("notes") or (s.get("input_space") or {}).get("notes") or "").strip()
            if not notes:
                out.append(_issue("R5", "contrast_empty_without_reason", p,
                                 "contrast_set 为空时必须在 notes 写明理由"))
    return out


def r6_acyclic_and_size(g: dict[str, Any]) -> list[Issue]:
    out: list[Issue] = []
    subs = _submodels(g)
    if len(subs) > MAX_SUBMODELS:
        out.append(_issue("R6", "too_many_submodels", "/submodels",
                         f"子模型数 {len(subs)} 超过上限 {MAX_SUBMODELS}，需先做层次拆分"))
    ids = {s["id"] for s in subs if isinstance(s.get("id"), str)}
    graph: dict[str, list[str]] = {sid: [] for sid in ids}
    for d in _deps(g):
        a, b = d.get("from"), d.get("to")
        if isinstance(a, str) and isinstance(b, str) and a in ids and b in ids:
            graph[a].append(b)

    WHITE, GRAY, BLACK = 0, 1, 2
    color = {sid: WHITE for sid in ids}
    stack: list[str] = []

    def dfs(u: str) -> bool:
        color[u] = GRAY
        stack.append(u)
        for v in graph[u]:
            if color[v] == GRAY:
                cycle = stack[stack.index(v):] + [v]
                out.append(_issue("R6", "cycle", "/deps", "依赖成环：" + " -> ".join(cycle)))
                return True
            if color[v] == WHITE and dfs(v):
                return True
        stack.pop()
        color[u] = BLACK
        return False

    for sid in ids:
        if color[sid] == WHITE and dfs(sid):
            break
    return out


def r7_materials(g: dict[str, Any]) -> list[Issue]:
    out: list[Issue] = []
    for i, s in enumerate(_submodels(g)):
        p = f"/submodels/{i}/materials_required"
        mats = s.get("materials_required")
        if not isinstance(mats, list):
            out.append(_issue("R7", "materials_missing", p, "materials_required 必须是数组"))
            continue
        unknown = set(mats) - MATERIAL_TYPES
        if unknown:
            out.append(_issue("R7", "material_type_unknown", p, f"未知材料类型：{sorted(unknown)}"))
        if "verify" not in mats:
            out.append(_issue("R7", "verify_required", p, "任何子模型都必须包含 verify"))
        mt = s.get("model_type")
        missing = REQUIRED_BY_MODEL.get(mt if isinstance(mt, str) else "", set()) - set(mats)
        if missing:
            out.append(_issue("R7", "material_required_missing", p,
                             f"{s.get('model_type')} 缺少必备材料：{sorted(missing)}"))
    return out


RULES: tuple[Callable[[dict[str, Any]], list[Issue]], ...] = (
    r0_knowledge_class, r1_topology, r2_negative, r3_relation_type,
    r4_mediators, r5_contrast, r6_acyclic_and_size, r7_materials,
)


def validate_target_graph(g: dict[str, Any]) -> list[Issue]:
    issues: list[Issue] = []
    for rule in RULES:
        issues.extend(rule(g))
    return issues


def is_valid(g: dict[str, Any]) -> bool:
    return not validate_target_graph(g)


def rules_hit(g: dict[str, Any]) -> list[str]:
    return sorted({i.rule for i in validate_target_graph(g)})


def check_factor_binding(g: dict[str, Any], material: dict[str, Any]) -> list[Issue]:
    """R4 跨材料部分：factor 材料的变量必须落在对应 relation 的 mediators 内。"""
    if material.get("type") != "factor":
        return []
    sid = material.get("submodel_id")
    sub = _by_id(g).get(sid) if isinstance(sid, str) else None
    if sub is None or sub.get("model_type") != "associative":
        return [_issue("R4", "factor_submodel_missing", "/materials",
                      "factor 材料找不到对应的联结模型")]
    allowed = set(sub.get("mediators") or [])
    bad = [v for v in (material.get("variables") or []) if v not in allowed]
    if bad:
        return [_issue("R4", "factor_mediator_mismatch", "/materials",
                      f"因素材料变量不在 mediators 内：{bad}")]
    return []
