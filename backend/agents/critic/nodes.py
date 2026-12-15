# backend/agents/critic/nodes.py
# Critic 图的节点：score（六维打分，固定键，缺失按 0 分）→ judge（阈值判定，出 C1–C6 Issue）

from typing import Any

from pydantic import BaseModel

from backend.agents.critic.prompts import (
    DEFAULT_THRESHOLD,
    DIMENSIONS,
    DIMENSION_KEYS,
    SYSTEM_PROMPT,
    build_critic_prompt,
)
from backend.agents.critic.state import CriticState
from backend.core.exceptions import AgentExecutionError
from backend.core.llm_factory import get_structured_llm


class CriticDimensionIssue(BaseModel):
    dimension: str
    message: str = ""


class CriticScoresOutput(BaseModel):
    """LLM 结构化输出：六维固定键 + 低分理由。"""

    alignment: float
    causal: float
    contrast: float
    abstraction: float
    anti_rote: float
    verify_unseen: float
    issues: list[CriticDimensionIssue] = []


def _to_dict(out: Any) -> dict[str, Any]:
    if isinstance(out, dict):
        return out
    if hasattr(out, "model_dump"):
        return dict(out.model_dump())
    raise AgentExecutionError(
        f"模型输出无法解析为评审分数：{type(out).__name__}", agent_type="critic"
    )


async def score_node(state: CriticState) -> dict[str, Any]:
    """节点一：调用结构化 LLM 拿到六维分数；只认固定键，bool/缺省按缺失处理。"""
    llm = state.get("llm") or get_structured_llm("critic", CriticScoresOutput)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": build_critic_prompt(
                state["graph"], state.get("materials") or []
            ),
        },
    ]
    out = await llm.ainvoke(messages)
    data = _to_dict(out)

    raw_scores: dict[str, Any] = (
        data["scores"] if isinstance(data.get("scores"), dict) else data
    )
    comments: dict[str, str] = {}
    for item in data.get("issues") or []:
        if isinstance(item, dict) and item.get("dimension"):
            comments[str(item["dimension"])] = str(item.get("message", ""))

    scores: dict[str, float] = {}
    missing: list[str] = []
    for name in DIMENSION_KEYS:
        raw = raw_scores.get(name)
        # bool 是 int 的子类，必须先排除，否则 True 会被当成 1 分
        if isinstance(raw, bool) or not isinstance(raw, (int, float)):
            scores[name] = 0.0
            missing.append(name)
            continue
        scores[name] = float(raw)
    return {"scores": scores, "comments": comments, "missing": missing}


def judge_node(state: CriticState) -> dict[str, Any]:
    """节点二：按阈值判定六维，低于阈值或缺失的维度产出 C1–C6 Issue。"""
    threshold = float(state.get("threshold", DEFAULT_THRESHOLD))
    scores = state.get("scores") or {}
    comments = state.get("comments") or {}
    missing = set(state.get("missing") or [])
    issues: list[dict[str, str]] = []

    for name, rule in DIMENSIONS:
        if name in missing:
            issues.append(
                {
                    "rule": rule,
                    "code": "score_missing",
                    "path": f"/scores/{name}",
                    "message": f"{name} 未给出可用分数，按 0 分计（阈 {threshold:.1f}）",
                }
            )
            continue
        score = float(scores.get(name, 0.0))
        if score < threshold:
            detail = f"：{comments[name]}" if comments.get(name) else ""
            issues.append(
                {
                    "rule": rule,
                    "code": "below_threshold",
                    "path": f"/scores/{name}",
                    "message": f"{name} 得分 {score:.1f} 低于阈值 {threshold:.1f}{detail}",
                }
            )
    return {"issues": issues, "passed": not issues}
