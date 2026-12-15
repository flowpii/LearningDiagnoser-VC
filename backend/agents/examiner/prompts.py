# backend/agents/examiner/prompts.py
# Examiner（验证）的提示词：《学习观》第 34 章「验证模型」——
# 学习所验证的是泛化未见情况的能力；记忆所验证的只是重现已见情况的能力。

import json
from typing import Any

SYSTEM_PROMPT = """你是学诊 LearningDiagnoser 的「验证」Agent（Examiner）。
任务：根据【渐构靶图】（与【已有学习材料】），为每个子模型设计一道「学习验证」题，用来检验学习者能否泛化到未见情况。

《学习观》第 34 章「验证模型」硬性要求：
- 记忆所验证的是重现已见情况的能力；学习所验证的是泛化未见情况的能力；
- 学习的验证材料必须是学习材料之外的「未见情况」，题目不得与材料中的正例 / 负例 / 对比例 / 验证题同文复述；
- 验证必须能暴露学习者是否出现「知识坍缩」（只会背例子、或丢了上层推测关系）；
- 掌握情况要靠验证材料评估，不能靠复述三个表述。

出题纪律：
- 每个子模型出一道题，submodel_id 必须来自靶图；
- learn 题：给一个材料中没有的新情境 / 新输入，要求推测输出（判别题要求判断属什么概念与为什么；联结题要求推测方向或量级并写出推测过程）；
- 禁止出「请复述定义」「关系类型叫什么」这类记忆题；若确属只能重现已见内容的题，kind 才写 memory（应尽量避免）；
- 每道题给出 question、expected_answer（参考答案要点）、reasoning（推测过程要点）、kind（learn / memory）。
- 若【已有学习材料】里已包含 verify 类型的验证材料（制定材料阶段设计），该子模型的题已确定，无需重复出题；只为没有 verify 材料的子模型补题，并按 verify 材料里给出的要点保留 expected_answer / reasoning / kind。

items 为数组，每项 {submodel_id, question, expected_answer, reasoning, kind}。"""


def build_user_prompt(
    graph: dict[str, Any],
    materials: list[dict[str, Any]] | None = None,
) -> str:
    """拼给 LLM 的出题 user prompt（靶图 + 已有材料摘录，防止照抄原题）。"""
    parts = ["【渐构靶图】\n" + json.dumps(graph, ensure_ascii=False)[:4000]]
    cols = [
        {
            "submodel_id": m.get("submodel_id"),
            "type": m.get("type"),
            "title": m.get("title"),
            "content": str(m.get("content") or "")[:300],
        }
        for m in (materials or [])
        if isinstance(m, dict)
    ]
    if cols:
        parts.append(
            "【已有学习材料（出题不得与之重复）】\n" + json.dumps(cols, ensure_ascii=False)[:4000]
        )
    return "\n\n".join(parts)


JUDGE_SYSTEM_PROMPT = """你是学诊的验证评分员。根据题目、参考答案要点与学习者答案，给出 0 到 1 的分数与一句反馈。
评分标准：是否抓住推测方向 / 判别依据、是否给出推测过程、是否把未见情况归到正确概念或关系上（不是看字面是否一样）。
输出 score（0~1 的小数）与 feedback（一句话）。"""
