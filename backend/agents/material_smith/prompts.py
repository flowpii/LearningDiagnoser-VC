# backend/agents/material_smith/prompts.py
# MaterialSmith 的提示词：材料硬约束（M1–M8 的结构要求）+ 用户提示构造函数。

import json
from typing import Any

SYSTEM_PROMPT = """你是学习诊断系统的学习材料生成器。按给定「槽位」（材料类型 + 所属子模型）生成一条学习材料，输出结构化对象。

硬约束（任一条不满足都会被打回重写）：
1. positive 正例：content 必须原词点出它属于子模型的 output_space.concept；必须给 causal.cause 与 causal.effect。
2. negative 负例：content 必须写成「现象 b 不是概念 A」的句式（含「不是」或「不属于」），并引用子模型 output_space.negative 中的至少一个负概念；必须给 causal.cause 与 causal.effect。
3. contrast 对比例组：align.lower_refs 必须恰好两个特定例子的引用；必须给 causal.cause 与 causal.effect。
4. lower 与 relation 材料必须给 causal.cause 与 causal.effect。
5. factor 因素材料：variables 必须是子模型 mediators 的子集。
6. relation 关系材料：relation_type 必须与子模型的 relation_type 一致；content 必须写出该关系的方向/类型关键词
   （恒定/正相关/负相关/线性/非线性/正比/反比 之一）。
7. verify 验证材料：在「制定材料」阶段就针对该子模型设计学习验证（未见情况）——
   content 为未见情境题（不要与已有材料句子重复）；必须给 expected_answer（参考答案要点）、
   reasoning（推测过程要点）、kind（learn/memory，默认 learn；禁止只能复述定义的记忆题）。
8. title 简短；content 具体可读，不要写空话。"""


def build_material_prompt(
    graph: dict[str, Any],
    slot: dict[str, Any],
    issues: list[str] | None = None,
    existing_materials: list[dict[str, Any]] | None = None,
    hints: list[str] | None = None,
    previous_materials: list[dict[str, Any]] | None = None,
) -> str:
    """用户提示：子模型信息 + 槽位 + 修复 Issue +（verify 阶段）已有材料摘要
    + 学况提示（第 34 章：根据评估学况有针对性制定材料）。"""
    sub = None
    for s in graph.get("submodels") or []:
        if isinstance(s, dict) and s.get("id") == slot.get("submodel_id"):
            sub = s
            break

    payload: dict[str, Any] = {
        "knowledge_class": graph.get("knowledge_class"),
        "submodel": sub,
        "slot": {
            "submodel_id": slot.get("submodel_id"),
            "type": slot.get("type"),
            "index": slot.get("index"),
        },
    }
    if issues:
        payload["previous_errors"] = issues[:8]
        payload["instruction"] = "上一次生成未通过校验，请按 previous_errors 修正后重新生成该材料。"
    if existing_materials:
        payload["existing_materials_summary"] = [
            {
                "type": m.get("type"),
                "title": m.get("title"),
                "content": str(m.get("content", ""))[:120],
            }
            for m in existing_materials[:8]
        ]
    if hints:
        payload["diagnosis_hints"] = [str(h) for h in hints if h][:8]
        payload.setdefault(
            "instruction",
            "请结合 diagnosis_hints 调整本条材料：命中什么学况就补什么材料（如概念混淆补对比例组/特征对比，"
            "下层丢失降低例子抽象层级，上层丢失强化上料与验证材料）。",
        )
    if previous_materials:
        payload["previous_round_types"] = sorted(
            {str(m.get("type")) for m in previous_materials if isinstance(m, dict)}
        )
        payload["instruction"] = (
            "这是复诊后的重新制定材料：请针对学况提示改进内容，不要原样重复上一轮材料。"
        )
    return json.dumps(payload, ensure_ascii=False)
