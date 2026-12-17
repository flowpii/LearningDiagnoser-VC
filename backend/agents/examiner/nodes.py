# backend/agents/examiner/nodes.py
# Examiner 图的节点：
#   generate（为每个子模型出一道未见情境题，漏项用模板题补齐）
#   → grade（规则判分 + 可选 LLM 评分）→ summarize（泛化度分级 + 失败标签）

import re
from typing import Any

from pydantic import BaseModel, ConfigDict

from backend.agents.examiner.prompts import (
    JUDGE_SYSTEM_PROMPT,
    SYSTEM_PROMPT,
    build_user_prompt,
)
from backend.agents.examiner.state import ExaminerState
from backend.core.exceptions import AgentExecutionError
from backend.core.llm_factory import get_structured_llm, is_local_llm_mode
from backend.core.logger import get_logger

logger = get_logger(__name__)

PASS_THRESHOLD = 0.6
ALLOWED_KINDS = ("learn", "memory")


# ── 结构化输出 Schema（LLM 直接返回该结构的对象）────────────────
class VerificationItemOutput(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    submodel_id: str
    question: str
    expected_answer: str = ""
    reasoning: str = ""
    kind: str = "learn"


class VerificationGenerateOutput(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    items: list[VerificationItemOutput] = []


class JudgeOutput(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    score: float = 0.0
    feedback: str = ""


def _to_dict(out: Any, agent_type: str = "examiner") -> dict[str, Any]:
    if isinstance(out, dict):
        return out
    if hasattr(out, "model_dump"):
        return dict(out.model_dump())
    raise AgentExecutionError(
        f"模型输出无法解析：{type(out).__name__}", agent_type=agent_type
    )


# ── 规则判分（纯函数，零 Token）───────────────────────────────
def _norm(text: str) -> str:
    return "".join(
        ch.lower() for ch in (text or "") if ch.isalnum() or "\u4e00" <= ch <= "\u9fff"
    )


def _bigrams(text: str) -> set[str]:
    if len(text) >= 2:
        return {text[i : i + 2] for i in range(len(text) - 1)}
    return {text} if text else set()


def rule_grade(answer: str, expected: str) -> float:
    """规则判分：规范化后 完全一致/互相包含 → 1.0；否则按期望答案 bigram 召回率给分。"""
    a, e = _norm(answer), _norm(expected)
    if not a or not e:
        return 0.0
    if a == e or e in a or a in e:
        return 1.0
    be, ba = _bigrams(e), _bigrams(a)
    if not be:
        return 0.0
    return round(len(be & ba) / len(be), 4)


def template_item(sid: str, name: str) -> dict[str, Any]:
    """兜底模板题：LLM 漏掉某子模型时使用（仍是未见情境题）。"""
    return {
        "submodel_id": sid,
        "submodel_name": name,
        "question": (
            f"请举一个学习材料中没有出现过的新情境，说明「{name}」在这个新情境下如何表现，"
            "并写出你的推测过程。"
        ),
        "expected_answer": f"给出未见新情境，并按「{name}」的判据或映射规律完成推测。",
        "reasoning": "模板题（LLM 未覆盖该子模型）",
        "kind": "learn",
    }


def _verify_materials_by_sid(materials: Any) -> dict[str, dict[str, Any]]:
    """从已有材料中取「制定材料」阶段设计好的 verify 材料（每个子模型取第一条）。"""
    out: dict[str, dict[str, Any]] = {}
    if not isinstance(materials, list):
        return out
    for m in materials:
        if not isinstance(m, dict) or m.get("type") != "verify":
            continue
        sid = str(m.get("submodel_id") or "").strip()
        content = str(m.get("content") or "").strip()
        if sid and content and sid not in out:
            out[sid] = m
    return out


def _item_from_verify_material(sid: str, name: str, material: dict[str, Any]) -> dict[str, Any]:
    kind = str(material.get("kind") or "learn").strip().lower()
    if kind not in ALLOWED_KINDS:
        kind = "learn"
    return {
        "submodel_id": sid,
        "submodel_name": name,
        "question": str(material.get("content") or material.get("title") or "").strip(),
        "expected_answer": str(material.get("expected_answer") or "").strip(),
        "reasoning": str(material.get("reasoning") or "").strip(),
        "kind": kind,
        "source": "material_smith",
    }


async def generate_node(state: ExaminerState) -> dict[str, Any]:
    """节点一：为每个子模型出验证题。

    验证材料在「制定材料」阶段已由 MaterialSmith 的 verify 槽位针对性设计好，
    Examiner 优先直接承接这些 verify 材料（不重复出题）；只为缺失 verify 材料的
    子模型调用 LLM 补题，漏项用模板题补齐。
    """
    graph = state["graph"]
    verify_by_sid = _verify_materials_by_sid(state.get("materials") or [])
    subs = [
        s
        for s in graph.get("submodels") or []
        if isinstance(s, dict) and s.get("id")
    ]
    missing = [s for s in subs if str(s["id"]) not in verify_by_sid]

    by_sid: dict[str, dict[str, Any]] = {}
    local_skip = state.get("llm") is None and is_local_llm_mode()
    if missing and not local_skip:
        llm = state.get("llm") or get_structured_llm("examiner", VerificationGenerateOutput)
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": build_user_prompt(graph, state.get("materials") or []),
            },
        ]
        out = await llm.ainvoke(messages)
        data = _to_dict(out)

        raw_items = data.get("items") if isinstance(data.get("items"), list) else []
        for raw in raw_items:
            if hasattr(raw, "model_dump") and not isinstance(raw, dict):
                raw = raw.model_dump()
            if not isinstance(raw, dict):
                continue
            sid = str(raw.get("submodel_id") or "").strip()
            if not sid or sid in by_sid:
                continue  # 每个子模型取第一题
            kind = str(raw.get("kind") or "learn").strip().lower()
            if kind not in ALLOWED_KINDS:
                kind = "learn"
            question = str(raw.get("question") or "").strip()
            if not question:
                continue
            by_sid[sid] = {
                "submodel_id": sid,
                "question": question,
                "expected_answer": str(raw.get("expected_answer") or "").strip(),
                "reasoning": str(raw.get("reasoning") or "").strip(),
                "kind": kind,
            }

    items: list[dict[str, Any]] = []
    for sub in subs:
        sid = str(sub["id"])
        name = str(sub.get("name") or sid)
        if sid in verify_by_sid:
            items.append(_item_from_verify_material(sid, name, verify_by_sid[sid]))
        elif sid in by_sid:
            items.append({**by_sid[sid], "submodel_name": name})
        else:
            items.append(template_item(sid, name))
    return {"items": items}


async def grade_node(state: ExaminerState) -> dict[str, Any]:
    """节点二：判分——有答案时先规则判分；learn 题若提供 judge_llm 则用 LLM 评分（失败退回规则分）。"""
    answers = state.get("answers") or {}
    judge_llm = state.get("judge_llm")
    graded: list[dict[str, Any]] = []

    for item in state.get("items") or []:
        sid = str(item.get("submodel_id") or "")
        raw_ans = answers.get(sid) if isinstance(answers, dict) else None
        answer = raw_ans.strip() if isinstance(raw_ans, str) and raw_ans.strip() else None
        score: float | None = None
        feedback = ""

        if answer:
            score = rule_grade(answer, str(item.get("expected_answer") or ""))
            feedback = f"规则判分：覆盖期望答案要点 {score:.2f}"
            if judge_llm is not None and item.get("kind") == "learn":
                try:
                    out = await judge_llm.ainvoke(
                        [
                            {"role": "system", "content": JUDGE_SYSTEM_PROMPT},
                            {
                                "role": "user",
                                "content": (
                                    f"题目：{item.get('question')}\n"
                                    f"参考答案要点：{item.get('expected_answer')}\n"
                                    f"学习者答案：{answer}"
                                ),
                            },
                        ]
                    )
                    data = _to_dict(out, agent_type="examiner")
                    js = data.get("score")
                    # bool 是 int 的子类，必须先排除
                    if isinstance(js, bool) or not isinstance(js, (int, float)):
                        raise ValueError("judge score invalid")
                    score = max(0.0, min(1.0, float(js)))
                    feedback = str(data.get("feedback") or feedback)
                except Exception as e:  # noqa: BLE001 - LLM 评分失败退回规则分
                    logger.warning("examiner.judge_failed", submodel_id=sid, error=str(e))
                    feedback = f"{feedback}（LLM 评分失败，保留规则分）"

        graded.append({**item, "answer": answer, "score": score, "feedback": feedback})
    return {"graded_items": graded}


def summarize_node(state: ExaminerState) -> dict[str, Any]:
    """节点三（纯函数）：汇总通过/失败子模型、均分、泛化度分级、失败标签。"""
    items = state.get("graded_items") or []
    memory_items = sum(1 for i in items if i.get("kind") == "memory")
    learn_items = sum(1 for i in items if i.get("kind") == "learn")

    scored = [i for i in items if isinstance(i.get("score"), (int, float))]
    average_score: float | None = None
    if scored:
        average_score = round(sum(float(i["score"]) for i in scored) / len(scored), 4)

    passed = sorted(
        {
            str(i["submodel_id"])
            for i in items
            if i.get("score") is not None and float(i["score"]) >= PASS_THRESHOLD
        }
    )
    failed = sorted(
        {
            str(i["submodel_id"])
            for i in items
            if i.get("score") is not None and float(i["score"]) < PASS_THRESHOLD
        }
    )

    # 泛化度分级：没有作答 → pending；只有记忆题 → none（重现 ≠ 学会，第 34 章）；
    # 其余按均分：≥0.85 high / ≥0.6 medium / ≥0.3 low / 否则 none
    if not scored:
        level = "pending"
    elif learn_items == 0:
        level = "none"
    elif average_score is not None and average_score >= 0.85:
        level = "high"
    elif average_score is not None and average_score >= 0.6:
        level = "medium"
    elif average_score is not None and average_score >= 0.3:
        level = "low"
    else:
        level = "none"

    failure_tags = [f"{sid}:failed" for sid in failed]
    if items and learn_items == 0:
        failure_tags.append("no_learn_item")

    return {
        "passed_submodels": passed,
        "failed_submodels": failed,
        "failure_tags": failure_tags,
        "average_score": average_score,
        "generalization_level": level,
        "memory_items": memory_items,
        "learn_items": learn_items,
        "status": "ok",
    }
