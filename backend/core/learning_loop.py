# backend/core/learning_loop.py
# H4：以「模型（子模型）」为单位的学习五步循环状态机（纯逻辑 + 可注入 Agent 函数）。
#
# 第 34 章五步循环：描述知识 → 评估学况 → 制定材料 → 继承模型 → 验证模型；
# 第二次及更多次从「评估学况」开始（复诊后回到诊断步而非第一屏）；
# 只有涉及知识拆分（Replanner 判 rebuild_graph）才回到「描述知识」。

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from backend.core.knowledge import extract_knowledge

STAGES: tuple[str, ...] = (
    "describe",
    "evaluate",
    "materials",
    "inherit",
    "verify",
    "replan",
    "done",
)

STAGE_LABELS: dict[str, str] = {
    "describe": "描述知识",
    "evaluate": "评估学况",
    "materials": "制定材料",
    "inherit": "继承模型",
    "verify": "验证模型",
    "replan": "复诊",
    "done": "已完成",
}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def new_session_state(
    knowledge: str,
    *,
    graph: dict[str, Any] | None = None,
    materials: list[dict[str, Any]] | None = None,
    profile: dict[str, Any] | None = None,
    diagnosis: dict[str, Any] | None = None,
    verification: dict[str, Any] | None = None,
    knowledge_kind: str = "knowledge",
    stage: str | None = None,
    failure_history: list[str] | None = None,
    session_id: str | None = None,
) -> dict[str, Any]:
    """构造一份学习会话状态（初始或断点恢复）。"""
    cleaned = extract_knowledge(knowledge)
    if not cleaned:
        raise ValueError("knowledge 不能为空")
    if stage is None:
        stage = "evaluate" if graph else "describe"
    if stage not in STAGES:
        stage = "describe"
    return {
        "session_id": session_id,
        "knowledge": cleaned,
        "knowledge_kind": knowledge_kind or "knowledge",
        "profile": profile,
        "graph": graph,
        "materials": list(materials or []),
        "critic": {},
        "diagnosis": diagnosis,
        "coach_plan": None,
        "verification": verification,
        "failure_history": list(failure_history or []),
        "replan": None,
        "timeline": [],
        "round": 1,
        "stage": stage,
        "cursor": 0,
        "phase": None,
        "current_submodel_id": None,
        "updated_at": _now(),
    }


def normalize_state(state: dict[str, Any]) -> dict[str, Any]:
    """给旧会话状态补默认字段，避免历史数据缺键。"""
    s = dict(state or {})
    s.setdefault("knowledge_kind", "knowledge")
    s.setdefault("profile", None)
    s.setdefault("graph", None)
    s.setdefault("materials", [])
    s.setdefault("critic", {})
    s.setdefault("diagnosis", None)
    s.setdefault("coach_plan", None)
    s.setdefault("verification", None)
    s.setdefault("failure_history", [])
    s.setdefault("replan", None)
    s.setdefault("timeline", [])
    s.setdefault("round", 1)
    s.setdefault("stage", "describe")
    s.setdefault("cursor", 0)
    s.setdefault("phase", None)
    s.setdefault("current_submodel_id", None)
    s.setdefault("updated_at", _now())
    return s


def current_coach_stage(state: dict[str, Any]) -> dict[str, Any] | None:
    """当前「继承模型」阶段的阶段卡片（按子模型 + Coach 五阶段游标）。"""
    plan = state.get("coach_plan") or {}
    stages = plan.get("stages") or []
    if not stages:
        return None
    idx = int(state.get("cursor") or 0)
    if idx < 0 or idx >= len(stages):
        return None
    return stages[idx]


def _submodels(graph: dict[str, Any] | None) -> list[dict[str, Any]]:
    if not isinstance(graph, dict):
        return []
    return [s for s in (graph.get("submodels") or []) if isinstance(s, dict)]


def _sync_cursor_fields(state: dict[str, Any], stages: list[dict[str, Any]]) -> None:
    stage = current_coach_stage({**state, "coach_plan": {**(state.get("coach_plan") or {}), "stages": stages}})
    if stage:
        state["phase"] = stage.get("phase")
        state["current_submodel_id"] = stage.get("submodel_id")
    else:
        state["phase"] = None
        state["current_submodel_id"] = None


def _set_stage(state: dict[str, Any], stage: str) -> None:
    state["stage"] = stage
    state["updated_at"] = _now()


async def execute_step(
    raw_state: dict[str, Any],
    *,
    answers: dict[str, str] | None = None,
    advance: bool = False,
    architect_fn: Any = None,
    diagnostician_fn: Any = None,
    material_smith_fn: Any = None,
    critic_fn: Any = None,
    coach_fn: Any = None,
    examiner_fn: Any = None,
    replanner_fn: Any = None,
) -> dict[str, Any]:
    """执行当前循环阶段的一步，返回 {"session": 新状态, "event": 事件}。

    每个阶段的 Agent 仅在该阶段被调用：
      describe  → run_architect（描述知识，产出初稿靶图）
      evaluate  → run_diagnostician（评估学况七项；带上一轮验证反馈）
      materials → run_material_smith + run_critic（制定材料并六维评审）
      inherit   → run_coach（首次生成阶段化会话；advance=True 推进一阶段）
      verify    → run_examiner（无答案=出题；有答案=判分）
      replan    → run_replanner（失败归类 + 条件回环 → 回到 evaluate / describe）
    """
    state = normalize_state(raw_state)

    if architect_fn is None:
        from backend.agents.architect.graph import run_architect as architect_fn
    if diagnostician_fn is None:
        from backend.agents.diagnostician.graph import run_diagnostician as diagnostician_fn
    if material_smith_fn is None:
        from backend.agents.material_smith.graph import run_material_smith as material_smith_fn
    if critic_fn is None:
        from backend.agents.critic.graph import run_critic as critic_fn
    if coach_fn is None:
        from backend.agents.coach.graph import run_coach as coach_fn
    if examiner_fn is None:
        from backend.agents.examiner.graph import run_examiner as examiner_fn
    if replanner_fn is None:
        from backend.agents.replanner.graph import run_replanner as replanner_fn

    stage = state["stage"]
    event: dict[str, Any] = {"type": stage, "stage": stage}

    if stage == "done":
        return {"session": state, "event": {"type": "done", "stage": "done"}}

    if stage == "describe":
        knowledge = state["knowledge"]
        arch = await architect_fn(knowledge)
        graph = arch.get("graph")
        if not graph or arch.get("status") == "failed":
            state["last_error"] = arch.get("error") or "靶图拆解失败"
            event.update(
                {"type": "describe", "status": arch.get("status", "failed"),
                 "issues": arch.get("issues") or [], "error": state["last_error"]}
            )
            state["updated_at"] = _now()
            return {"session": state, "event": event}
        graph = {**graph, "knowledge": knowledge}
        state["graph"] = graph
        state["materials"] = []
        state["critic"] = {}
        state["diagnosis"] = None
        state["coach_plan"] = None
        state["replan"] = None
        state["cursor"] = 0
        state["phase"] = None
        state["current_submodel_id"] = None
        state["last_error"] = None
        _set_stage(state, "evaluate")
        event.update(
            {"type": "describe", "status": arch.get("status", "ok"),
             "issues": arch.get("issues") or [], "submodel_count": len(_submodels(graph))}
        )
        return {"session": state, "event": event}

    if stage == "evaluate":
        graph = state.get("graph")
        if not graph:
            _set_stage(state, "describe")
            return {"session": state, "event": {"type": "evaluate", "stage": "describe", "error": "缺少靶图，回到描述知识"}}
        diag = await diagnostician_fn(
            graph, profile=state.get("profile"), verification=state.get("verification")
        )
        state["diagnosis"] = diag
        _set_stage(state, "materials")
        event.update(
            {"type": "evaluate", "status": diag.get("status"),
             "recommended_direction": diag.get("recommended_direction"),
             "summary": diag.get("summary")}
        )
        return {"session": state, "event": event}

    if stage == "materials":
        graph = state.get("graph")
        if not graph:
            _set_stage(state, "describe")
            return {"session": state, "event": {"type": "materials", "stage": "describe", "error": "缺少靶图，回到描述知识"}}
        sm = await material_smith_fn(graph)
        materials = sm.get("materials") or []
        critic = await critic_fn(graph, materials)
        state["materials"] = materials
        state["critic"] = {
            "scores": critic.get("scores") or {},
            "issues": critic.get("issues") or [],
            "passed": bool(critic.get("passed")),
        }
        state["coach_plan"] = None
        state["cursor"] = 0
        state["phase"] = None
        state["current_submodel_id"] = None
        _set_stage(state, "inherit")
        event.update(
            {"type": "materials", "materials_count": len(materials),
             "degraded_count": sm.get("degraded_count", 0),
             "critic_passed": bool(critic.get("passed"))}
        )
        return {"session": state, "event": event}

    if stage == "inherit":
        graph = state.get("graph")
        if not graph:
            _set_stage(state, "describe")
            return {"session": state, "event": {"type": "inherit", "stage": "describe", "error": "缺少靶图，回到描述知识"}}
        plan = state.get("coach_plan")
        plan_created = not plan
        if plan and advance:
            stages = plan.get("stages") or []
            idx = int(state.get("cursor") or 0) + 1
            if idx >= len(stages):
                _set_stage(state, "verify")
                state["cursor"] = 0
                state["phase"] = None
                state["current_submodel_id"] = None
                state["updated_at"] = _now()
                event.update({"type": "inherit_done", "stage": "verify"})
                return {"session": state, "event": event}
            state["cursor"] = idx
            _sync_cursor_fields(state, stages)
            state["updated_at"] = _now()
            event.update(
                {"type": "inherit_advance", "stage": "inherit",
                 "current_stage": current_coach_stage(state),
                 "cursor": idx, "total_steps": len(stages)}
            )
            return {"session": state, "event": event}

        if not plan:
            diag = state.get("diagnosis") or {}
            plan = await coach_fn(
                graph,
                state.get("materials") or [],
                direction=diag.get("recommended_direction"),
                diagnosis=state.get("diagnosis"),
            )
            state["coach_plan"] = plan
            state["cursor"] = 0
        stages = (state.get("coach_plan") or {}).get("stages") or []
        if not stages:
            _set_stage(state, "verify")
            state["updated_at"] = _now()
            event.update({"type": "inherit_done", "stage": "verify"})
            return {"session": state, "event": event}
        idx = min(int(state.get("cursor") or 0), len(stages) - 1)
        state["cursor"] = idx
        _sync_cursor_fields(state, stages)
        state["updated_at"] = _now()
        event.update(
            {"type": "inherit_start" if plan_created else "inherit_current",
             "stage": "inherit", "current_stage": current_coach_stage(state),
             "cursor": idx, "total_steps": len(stages)}
        )
        return {"session": state, "event": event}

    if stage == "verify":
        graph = state.get("graph")
        if not graph:
            _set_stage(state, "describe")
            return {"session": state, "event": {"type": "verify", "stage": "describe", "error": "缺少靶图，回到描述知识"}}
        if answers:
            report = await examiner_fn(
                graph, materials=state.get("materials") or [], answers=answers
            )
            state["verification"] = report
            _set_stage(state, "replan")
            event.update(
                {"type": "verify_graded", "stage": "replan",
                 "generalization_level": report.get("generalization_level"),
                 "passed_submodels": report.get("passed_submodels") or [],
                 "failed_submodels": report.get("failed_submodels") or [],
                 "average_score": report.get("average_score")}
            )
            return {"session": state, "event": event}

        existing = state.get("verification")
        pending_items = (
            isinstance(existing, dict)
            and bool(existing.get("items"))
            and all(i.get("score") is None for i in existing.get("items") or [])
        )
        if not pending_items:
            report = await examiner_fn(
                graph, materials=state.get("materials") or [], answers=None
            )
            state["verification"] = report
            state["updated_at"] = _now()
            event.update(
                {"type": "verify_questions", "stage": "verify",
                 "items": report.get("items") or []}
            )
            return {"session": state, "event": event}

        state["updated_at"] = _now()
        event.update(
            {"type": "verify_questions", "stage": "verify", "items": existing.get("items") or []}
        )
        return {"session": state, "event": event}

    if stage == "replan":
        report = state.get("verification") or {}
        decision = await replanner_fn(
            report,
            diagnosis=state.get("diagnosis"),
            failure_history=state.get("failure_history") or [],
        )
        state["replan"] = decision
        dominant = str(decision.get("dominant_failure") or "")
        if dominant:
            state["failure_history"] = [*(state.get("failure_history") or []), dominant]
        timeline = list(state.get("timeline") or [])
        timeline.append(
            {
                "round": int(state.get("round") or 1),
                "generalization_level": report.get("generalization_level"),
                "failed_submodels": report.get("failed_submodels") or [],
                "dominant_failure": dominant,
                "action": decision.get("action"),
                "strategy": decision.get("strategy"),
                "next_step": decision.get("next_step"),
                "reason": decision.get("reason"),
            }
        )
        state["timeline"] = timeline

        action = str(decision.get("action") or "continue")
        next_step = str(decision.get("next_step") or "done")
        if action == "continue" and next_step == "done":
            _set_stage(state, "done")
            event.update({"type": "replan", "stage": "done", "decision": decision})
        elif action == "continue":
            # 仍待验证（pending）→ 回到验证模型
            _set_stage(state, "verify")
            event.update({"type": "replan", "stage": "verify", "decision": decision})
        elif action == "rebuild_graph":
            # 涉及知识拆分 → 从描述知识开始新一轮
            state["round"] = int(state.get("round") or 1) + 1
            state["diagnosis"] = None
            state["coach_plan"] = None
            state["cursor"] = 0
            state["phase"] = None
            state["current_submodel_id"] = None
            _set_stage(state, "describe")
            event.update({"type": "replan", "stage": "describe", "decision": decision})
        else:
            # rematerialize：复诊后回到「评估学况」（诊断步），再重新制定材料
            state["round"] = int(state.get("round") or 1) + 1
            state["coach_plan"] = None
            state["cursor"] = 0
            state["phase"] = None
            state["current_submodel_id"] = None
            _set_stage(state, "evaluate")
            event.update({"type": "replan", "stage": "evaluate", "decision": decision})
        return {"session": state, "event": event}

    _set_stage(state, "done")
    return {"session": state, "event": {"type": "done", "stage": "done"}}
