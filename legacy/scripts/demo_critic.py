"""最小演示：全过案例下的 CriticReport。

用法：python scripts/demo_critic.py
"""
import asyncio
import json

from learningdiagnoser.agents.critic import DIMENSION_KEYS, Critic
from learningdiagnoser.core.llm import FakeLlm
from learningdiagnoser.schema.material import Material

GRAPH = {
    "knowledge_class": "relation_with_context",
    "submodels": [
        {"id": "sm1", "role": "input_concept", "model_type": "discriminative",
         "materials_required": ["upper", "positive", "negative", "contrast", "verify"]},
    ],
}

CAUSAL = {"cause": "两路合并后统一排序", "effect": "归入 Hybrid 召回"}
MATERIALS = [
    Material("mat_sm1_upper_1", "sm1", "upper", "判据",
             "若并行两路召回且合并后统一排序，属 Hybrid 召回"),
    Material("mat_sm1_positive_1", "sm1", "positive", "正例",
             "现象 a 是 Hybrid 召回", causal=CAUSAL),
    Material("mat_sm1_contrast_1", "sm1", "contrast", "对比例组",
             "长尾查询下的两路对比", causal=CAUSAL,
             align={"lower_refs": ["mat_sm1_positive_1", "mat_sm1_negative_1"]}),
    Material("mat_sm1_verify_1", "sm1", "verify", "未见场景",
             "新场景：已有三路召回，再增加一路会怎样"),
]


async def main() -> int:
    payload = json.dumps({"scores": {key: 4.0 for key in DIMENSION_KEYS}}, ensure_ascii=False)
    report = await Critic(FakeLlm([payload])).review(GRAPH, MATERIALS)

    print("scores =", report.scores)
    print("passed =", report.passed)
    print("--- render ---")
    print(report.render())
    return 0 if report.passed else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
