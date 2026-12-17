# backend/agents/diagnostician/graph.py
# Diagnostician Agent 的 LangGraph 装配：diagnose（七项诊断）→ advise（方向 + 材料提示），外层套三层兜底。

from typing import Any

from langgraph.graph import END, START, StateGraph

from backend.agents.diagnostician.local import (
    _verification_facts,
    local_diagnose,
    local_summary,
)
from backend.agents.diagnostician.nodes import advise_node, diagnose_node, prior_item
from backend.agents.diagnostician.prompts import DIAGNOSIS_DIMENSIONS
from backend.agents.diagnostician.state import DiagnosticianState
from backend.agents.intake.nodes import default_profile
from backend.core.exceptions import InvalidInputError
from backend.core.llm_factory import is_local_llm_mode
from backend.core.retry import with_retry


def build_diagnostician_graph():
    """装配学况诊断图：START → diagnose → advise → END"""
    builder = StateGraph(DiagnosticianState)
    builder.add_node("diagnose", diagnose_node)
    builder.add_node("advise", advise_node)
    builder.add_edge(START, "diagnose")
    builder.add_edge("diagnose", "advise")
    builder.add_edge("advise", END)
    return builder.compile()


# 模块级编译一次，后续调用复用
DIAGNOSTICIAN_GRAPH = build_diagnostician_graph()


async def run_diagnostician(
    graph: dict[str, Any],
    *,
    profile: dict[str, Any] | None = None,
    verification: dict[str, Any] | None = None,
    llm: Any = None,
) -> dict[str, Any]:
    """执行学况诊断（第 34 章七项；带三层兜底）。

    返回统一结构：
      {"items": [7 项诊断], "missing_dimensions": [...], "recommended_direction": "bottom_up|top_down",
       "material_hints": [...], "summary": str, "status": "ok"|"fallback", "fallback_used": bool}
    每项 item：{dimension, name, verdict, severity(low|medium|high), evidence, suggestion, missing}
    """
    if not isinstance(graph, dict) or not graph:
        raise InvalidInputError("graph 必须是非空 dict", agent_type="diagnostician")

    # 无历史画像：按「一般新手」先验画像（零基础、偏好自下学习）
    prof = profile if isinstance(profile, dict) and profile else default_profile()

    # 本地确定性诊断：未注入 llm 且处于离线/占位 Key 模式时。
    if llm is None and is_local_llm_mode():
        items = local_diagnose(graph, prof, verification)
        facts = _verification_facts(verification)
        advice = advise_node(
            {
                "items": items,
                "profile": prof,
                "llm_direction": "",
                "llm_summary": local_summary(items, facts),
            }
        )
        return {
            "items": items,
            "missing_dimensions": [],
            "recommended_direction": advice["recommended_direction"],
            "material_hints": advice["material_hints"],
            "summary": advice["summary"],
            "status": "ok",
            "fallback_used": False,
            "source": "local",
        }

    @with_retry(agent_type="diagnostician")
    async def _invoke() -> dict[str, Any]:
        initial: DiagnosticianState = {
            "graph": graph,
            "profile": prof,
            "verification": verification,
            "items": [],
            "missing_dimensions": [],
            "llm_direction": "",
            "llm_summary": "",
            "recommended_direction": "",
            "material_hints": [],
            "summary": "",
            "status": "",
        }
        if llm is not None:
            initial["llm"] = llm
        return await DIAGNOSTICIAN_GRAPH.ainvoke(initial)

    result = await _invoke()
    if result.get("fallback_used") or not result.get("items"):
        # 三层兜底：七项诊断全部回落「一般新手先验」，再走同一套 advise 规则出一致结构
        items = [prior_item(key, graph, prof) for key, _name in DIAGNOSIS_DIMENSIONS]
        advice = advise_node(
            {
                "items": items,
                "profile": prof,
                "llm_direction": "",
                "llm_summary": "三层兜底：七项诊断全部回落一般新手先验",
            }
        )
        return {
            "items": items,
            "missing_dimensions": [key for key, _name in DIAGNOSIS_DIMENSIONS],
            "recommended_direction": advice["recommended_direction"],
            "material_hints": advice["material_hints"],
            "summary": advice["summary"],
            "status": "fallback",
            "fallback_used": True,
        }

    return {
        "items": result["items"],
        "missing_dimensions": result.get("missing_dimensions") or [],
        "recommended_direction": result.get("recommended_direction") or "bottom_up",
        "material_hints": result.get("material_hints") or [],
        "summary": result.get("summary") or "",
        "status": "ok",
        "fallback_used": False,
    }
