"""最小验证脚本：gold_03 靶图 + FakeLlm，检查整套槽位是否全部拿到 generated 材料。

用法：python scripts/demo_fully_valid.py
"""
import asyncio
import json
from pathlib import Path

from learningdiagnoser.agents.material_smith import MaterialSmith
from learningdiagnoser.core.llm import FakeLlm

GOLD = (Path(__file__).parent.parent / "tests" / "fixtures" / "gold"
        / "gold_03_recall_strategy.json")


async def main() -> int:
    graph = json.loads(GOLD.read_text(encoding="utf-8"))
    result = await MaterialSmith(FakeLlm()).build(graph, {})

    generated = sum(1 for m in result.materials if m.source == "generated")
    print(f"必填槽位 {len(result.expected_slots)} 个，generated 材料 {generated} 条")
    print(f"缺槽位 {result.missing_slots}")
    print(f"整组 Issue {[f'{i.rule}:{i.code}' for i in result.issues]}")
    critic = result.critic
    print(f"Critic passed={critic.passed if critic else None}")
    print(f"fully_valid={result.fully_valid}")
    return 0 if result.fully_valid else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
