# backend/agents/coach/nodes.py
# Coach 图的节点：
#   organize（拓扑排序 + 按模型分组材料）→ schedule（逐子模型展开五阶段）
#   → step / advance（游标逐阶段推进，条件路由直到走完）

from collections import deque
from typing import Any

from backend.agents.coach.prompts import (
    LOWER_TYPES,
    PHASE_LABELS,
    UPPER_TYPES,
    VERIFY_TYPES,
    feedback_instruction,
    orient_instruction,
    practice_instruction,
    variant_instruction,
)
from backend.agents.coach.state import CoachState


def order_submodels(graph: dict[str, Any]) -> list[str]:
    """按 deps 做拓扑排序（Kahn 算法；同层保持子模型声明顺序；有环兜底按原序补尾）。"""
    subs = [
        s
        for s in (graph.get("submodels") or [])
        if isinstance(s, dict) and s.get("id")
    ]
    order_ids = [str(s["id"]) for s in subs]
    idx = {sid: i for i, sid in enumerate(order_ids)}
    indeg = {sid: 0 for sid in order_ids}
    adj: dict[str, list[str]] = {sid: [] for sid in order_ids}
    for d in graph.get("deps") or []:
        if not isinstance(d, dict):
            continue
        a, b = str(d.get("from") or ""), str(d.get("to") or "")
        if a in indeg and b in indeg and a != b:
            adj[a].append(b)
            indeg[b] += 1

    ready = deque(sorted((sid for sid in order_ids if indeg[sid] == 0), key=lambda x: idx[x]))
    out: list[str] = []
    while ready:
        cur = ready.popleft()
        out.append(cur)
        for nxt in adj[cur]:
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                ready.append(nxt)
        if len(ready) > 1:
            ready = deque(sorted(ready, key=lambda x: idx[x]))
    for sid in order_ids:  # 有环兜底：剩余节点按原序追加，不丢子模型
        if sid not in out:
            out.append(sid)
    return out


def organize_node(state: CoachState) -> dict[str, Any]:
    """节点一：拓扑排序子模型 + 按 submodel_id 分组材料。

    第 34 章「组织材料」：若一份材料中有 A、B、C 三个模型，要把它们的材料分开，
    避免 A 的例子和 B 的例子混在一起导致建模偏差。未知子模型的材料直接忽略。
    """
    graph = state["graph"]
    materials = state.get("materials") or []
    order = order_submodels(graph)
    grouped: dict[str, list[dict[str, Any]]] = {sid: [] for sid in order}
    for m in materials:
        if not isinstance(m, dict):
            continue
        sid = str(m.get("submodel_id") or "")
        if sid in grouped:
            grouped[sid].append(m)
    return {"submodels_order": order, "grouped": grouped}


def _split(
    mats: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    upper = [m for m in mats if m.get("type") in UPPER_TYPES]
    lower = [m for m in mats if m.get("type") in LOWER_TYPES]
    verify = [m for m in mats if m.get("type") in VERIFY_TYPES]
    return upper, lower, verify


def _stage(
    submodel_id: str,
    submodel_name: str,
    phase: str,
    title: str,
    instruction: str,
    mats: list[dict[str, Any]],
) -> dict[str, Any]:
    return {
        "phase": phase,
        "phase_label": PHASE_LABELS[phase],
        "submodel_id": submodel_id,
        "submodel_name": submodel_name,
        "title": title,
        "instruction": instruction,
        "kind": "material" if mats else "prompt",
        "materials": mats,
        "material_ids": [
            str(m.get("material_id")) for m in mats if m.get("material_id")
        ],
    }


def schedule_node(state: CoachState) -> dict[str, Any]:
    """节点二：每个子模型展开五阶段；direction 决定示范阶段「例/规」先后顺序。

    阶段与材料映射：
      orient      无材料（定向提示；bottom_up 先例后规 / top_down 先规后例）
      demonstrate 例+规（bottom_up：lower 在前；top_down：upper 在前）
      practice    verify 材料（独立练习）
      variant     contrast 对比例组优先，无则用 lower
      feedback    upper 材料（回看三个表述）
    """
    graph = state["graph"]
    direction = state.get("direction") or "bottom_up"
    if direction not in ("bottom_up", "top_down"):
        direction = "bottom_up"

    subs = {
        str(s["id"]): s
        for s in (graph.get("submodels") or [])
        if isinstance(s, dict) and s.get("id")
    }
    order = state.get("submodels_order") or []
    grouped = state.get("grouped") or {}

    stages: list[dict[str, Any]] = []
    for sid in order:
        sub = subs.get(sid, {})
        name = str(sub.get("name") or sid)
        upper, lower, verify = _split(grouped.get(sid) or [])
        demo = (lower + upper) if direction == "bottom_up" else (upper + lower)
        contrast = [m for m in lower if m.get("type") == "contrast"]
        variant_mats = contrast or lower
        stages.extend(
            [
                _stage(
                    sid,
                    name,
                    "orient",
                    f"定向 · {name}",
                    orient_instruction(sub, direction),
                    [],
                ),
                _stage(
                    sid,
                    name,
                    "demonstrate",
                    f"示范 · {name}",
                    "对照材料逐条看，关注「这个例子在证明什么」，不要抄写句子。",
                    demo,
                ),
                _stage(
                    sid,
                    name,
                    "practice",
                    f"练习 · {name}",
                    practice_instruction(),
                    verify,
                ),
                _stage(
                    sid,
                    name,
                    "variant",
                    f"变式 · {name}",
                    variant_instruction(),
                    variant_mats,
                ),
                _stage(
                    sid,
                    name,
                    "feedback",
                    f"反馈 · {name}",
                    feedback_instruction(sub),
                    upper,
                ),
            ]
        )
    return {"stages": stages, "total_steps": len(stages)}


def step_node(state: CoachState) -> dict[str, Any]:
    """节点三：按游标取当前阶段；游标越界即状态机完成。"""
    stages = state.get("stages") or []
    cursor = int(state.get("cursor") or 0)
    if cursor >= len(stages):
        return {"current_stage": None, "finished": True}
    return {"current_stage": stages[cursor], "finished": False}


def advance_node(state: CoachState) -> dict[str, Any]:
    """节点四：游标 +1（条件路由回到 step 取下一阶段）。"""
    return {"cursor": int(state.get("cursor") or 0) + 1}


def route_after_step(state: CoachState) -> str:
    """条件边：还没走完 → advance 继续；走完 → done。"""
    return "done" if state.get("finished") else "advance"
