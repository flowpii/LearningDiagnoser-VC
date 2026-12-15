# backend/agents/replanner/prompts.py
# Replanner（复诊）的提示词与失败类型枚举。
# 《学习观》第 34 章：获得验证反馈后，流程回到「评估学况」重新进入循环，直至泛化能力达标。

import json
from typing import Any

# 名册规定的六种失败类型
FAILURE_TYPES: tuple[tuple[str, str], ...] = (
    ("rote_memory", "记言待学"),
    ("lower_lost", "下层丢失"),
    ("upper_lost", "上层丢失"),
    ("mismatch_lower_upper", "下上错配"),
    ("mismatch_judge_relation", "判联错配"),
    ("encoding_burden", "编码繁重"),
)
FAILURE_LABELS = dict(FAILURE_TYPES)

SYSTEM_PROMPT = """你是学诊 LearningDiagnoser 的「复诊」Agent（Replanner）。
任务：根据【验证报告】（可选【诊断】），判断每个「验证未通过的子模型」属于哪种失败类型，作为改方依据。

失败类型枚举（failure_type 必须逐字取下列英文 key）：
- rote_memory              记言待学：把学习目标当成记忆目标，只会复述讲解或背例子
- lower_lost               下层丢失：缺具体例子 / 下层材料，遇到具体现象辨认不出
- upper_lost               上层丢失：只记住例子，不知道例子要说明的上层判据 / 映射规律
- mismatch_lower_upper     下上错配：上料判据与其下层例子不对应（例子证明的不是判据说的）
- mismatch_judge_relation  判联错配：联结模型的关系类型 / 方向与两端判别模型或材料对不上
- encoding_burden          编码繁重：要记的符号 / 术语 / 步骤负担压过了理解（拆分过细或表述难记）

纪律：
- 只为验证报告 failed_submodels 里的子模型分类；
- 每个失败子模型给出 {submodel_id, failure_type, reason}，reason 一句话说明依据；
- 不要在这里提出改材料或重拆的决定（由系统规则决定）。"""


def build_user_prompt(
    verification: dict[str, Any],
    diagnosis: dict[str, Any] | None = None,
) -> str:
    """拼给 LLM 的复诊 user prompt（验证报告 + 可选诊断）。"""
    parts = ["【验证报告】\n" + json.dumps(verification, ensure_ascii=False)[:4000]]
    if diagnosis:
        parts.append("【学况诊断】\n" + json.dumps(diagnosis, ensure_ascii=False)[:2000])
    return "\n\n".join(parts)
