# backend/agents/diagnostician/prompts.py
# Diagnostician（学况诊断）的提示词与七项诊断维度定义（《学习观》第 34 章「评估学况」）。

import json
from typing import Any

# 第 34 章「评估学况」的七项诊断（固定顺序，LLM 缺项按一般新手先验补齐）
DIAGNOSIS_DIMENSIONS: tuple[tuple[str, str], ...] = (
    ("learning_misconception", "学习误区"),
    ("learning_preference", "学习偏好"),
    ("collapse", "坍缩误区"),
    ("apt_explanation", "适配解释"),
    ("prior_knowledge", "既有知识"),
    ("apt_split", "适配拆分"),
    ("mastery", "掌握情况"),
)

SYSTEM_PROMPT = """你是学诊 LearningDiagnoser 的「学况诊断」Agent（Diagnostician）。
任务：根据【渐构靶图】【学习者画像】【可选验证反馈】，按《学习观》第 34 章「评估学况」给出七项诊断。

七项诊断（items 中每项一条，dimension 必须逐字取下列英文 key）：
1. learning_misconception 学习误区：是否出现「记言待学」——混淆记忆目标（记住讲解）与学习目标（泛化未见）。
2. learning_preference 学习偏好：偏好自下学习（先例子后规则）还是自上学习（先规则后例子）。
3. collapse 坍缩误区：是否出现「下层丢失」（无例子）/「上层丢失」（只记例子不知上面的推测关系）/「下上错配」。
4. apt_explanation 适配解释：用什么概念向该学习者解释待学知识最合适。
5. prior_knowledge 既有知识：学习者的认知结构对待学知识会产生怎样的正迁移与负迁移。
6. apt_split 适配拆分：如何把待学知识拆分成对学习者更友好的子知识（结合靶图子模型）。
7. mastery 掌握情况：学习者对待学知识所建模型的泛化程度。

纪律：
- 每项都必须给 verdict（你的判断）、severity（low / medium / high，表示该问题的严重程度）、evidence（依据）、suggestion（针对性建议）；
- 没有历史画像时，按「一般新手」的普遍状态作先验推测，并在 evidence 里写明这是先验；
- 若提供了验证反馈，必须结合验证反馈重新推测「掌握情况」与坍缩维度（第 34 章：有了验证反馈后要结合反馈再次推测）；
- recommended_direction 取 bottom_up 或 top_down（依据学习者偏好与知识类别）；
- summary 用一两句话概述本次诊断结论。"""


def build_user_prompt(
    graph: dict[str, Any],
    profile: dict[str, Any] | None,
    verification: dict[str, Any] | None = None,
) -> str:
    """拼给 LLM 的诊断 user prompt（靶图 + 画像 + 可选验证反馈）。"""
    parts = [
        "【渐构靶图】\n" + json.dumps(graph, ensure_ascii=False)[:4000],
        "【学习者画像】\n" + json.dumps(profile or {}, ensure_ascii=False)[:1500],
    ]
    if verification:
        parts.append(
            "【验证反馈】\n" + json.dumps(verification, ensure_ascii=False)[:2500]
        )
    return "\n\n".join(parts)
