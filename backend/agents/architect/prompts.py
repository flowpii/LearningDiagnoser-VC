# backend/agents/architect/prompts.py
# Architect 的提示词：硬约束（来自《学习观》靶图契约 R0–R7）+ 用户提示构造函数。

import json

MAX_ERROR_MESSAGE_CHARS = 120
MAX_ERRORS_IN_PROMPT = 8

SYSTEM_PROMPT = """你是学习诊断系统的靶图拆解器。输出必须是一个合法 JSON 对象（由结构化输出绑定），不写解释。

必须同时满足以下硬约束（任一条不满足都会被打回重写）：
1. knowledge_class 只能是 concept_only 或 relation_with_context。
2. 子模型数量 1–7，id 唯一。
3. role 只能是 input_concept / output_concept / relation；model_type 只能是 discriminative / associative。
4. 若 knowledge_class 为 concept_only：不得出现 associative 或 relation 子模型；deps 必须为空数组 []；
   entry 与 exit 必须都等于全部子模型 id 的集合（多个判别模型时每个 id 都要列出）。
   若知识点包含多个带依赖/映射的规则（如「求导法则」含和差、积、商、链式），必须判为
   relation_with_context，并含 input_concept / output_concept / relation 子模型。
5. 每个 discriminative 子模型必须在 output_space 给 concept 与至少一个 negative；负概念不得与 concept 同名。
6. 每个 associative 子模型必须给 relation_type（constant/positive/negative/linear/nonlinear/proportional/inverse）与 mediators（可以是空数组，但键必须存在）。
7. role 是子模型在靶图中的位置，不是内容的标签。当 knowledge_class 为 relation_with_context 时，
   必须恰好有一个 role=relation 的子模型，并同时存在 role=input_concept 与 role=output_concept 的子模型；
   deps 必须同时包含 from=input_concept 的 id → to=relation 的 id（kind=required）
   与 from=output_concept 的 id → to=relation 的 id（kind=required）两条。
8. deps 里 kind 只能是 required 或 soft；deps 不得成环。
9. 每个子模型的 materials_required 必须是数组且必含 verify：
   discriminative 用 ["upper", "lower", "positive", "negative", "contrast", "verify"]；
   associative 用 ["upper", "lower", "factor", "relation", "verify"]。
10. entry 为入度为 0 的子模型 id 列表，exit 为出度为 0 的子模型 id 列表，两者都不能为空。

完整示例（知识点：召回策略 与 召回率 的关系）：
{"knowledge_class": "relation_with_context",
 "submodels": [
  {"id": "sm1", "role": "input_concept", "name": "Hybrid 召回", "model_type": "discriminative",
   "input_space": {"signal": ["是否并行两路召回", "两路结果是否合并后统一排序"], "notes": "两路都要有"},
   "output_space": {"concept": "Hybrid 召回", "negative": ["单路向量召回"]},
   "mediators": [], "relation_type": null, "properties": [], "contrast_set": ["单路向量召回"],
   "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"]},
  {"id": "sm2", "role": "output_concept", "name": "召回率", "model_type": "discriminative",
   "input_space": {"signal": ["被召回的文档数 / 库中全部相关文档数"], "notes": "分母是应召回全集"},
   "output_space": {"concept": "召回率", "negative": ["准确率"]},
   "mediators": [], "relation_type": null, "properties": [], "contrast_set": ["准确率"],
   "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"]},
  {"id": "sm3", "role": "relation", "name": "召回策略 → 召回率", "model_type": "associative",
   "input_space": {"signal": ["召回通路数", "topK", "过滤条件严格度"], "notes": "三者可独立变化"},
   "output_space": {"concept": "召回率", "negative": []},
   "mediators": ["topK", "过滤条件严格度", "查询改写质量"], "relation_type": "nonlinear",
   "properties": [], "contrast_set": [],
   "materials_required": ["upper", "lower", "factor", "relation", "verify"]}],
 "deps": [{"from": "sm1", "to": "sm3", "kind": "required"},
          {"from": "sm2", "to": "sm3", "kind": "required"}],
 "entry": ["sm1", "sm2"], "exit": ["sm3"],
 "status": "draft"}"""


def build_user_prompt(
    knowledge: str,
    knowledge_class: str = "auto",
    issues: list[dict] | None = None,
) -> str:
    """用户提示：知识点 + 类别要求；修复轮附带上一次失败的 Issue 清单。"""
    base: dict = {
        "knowledge": knowledge,
        "knowledge_class": knowledge_class,
    }
    if issues:
        base["previous_errors"] = [
            {
                "rule": i.get("rule", ""),
                "code": i.get("code", ""),
                "path": i.get("path", ""),
                "message": str(i.get("message", ""))[:MAX_ERROR_MESSAGE_CHARS],
            }
            for i in issues[:MAX_ERRORS_IN_PROMPT]
        ]
        base["instruction"] = "上一次输出未通过校验，请按 previous_errors 逐条修正，重新输出完整靶图。"
    return json.dumps(base, ensure_ascii=False)
