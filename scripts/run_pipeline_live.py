"""用真实 DeepSeek 跑完整材料链路：Architect → MaterialSmith → Critic。

用法：
    python scripts/run_pipeline_live.py ["知识点描述"]

会消耗真实配额：一张靶图通常展开 20+ 个槽位，每个槽位至少一次请求。
退出码：0 fully_valid（材料规则全过 + 语义评审通过）；1 有缺口；2 凭据或连接失败。
"""
import asyncio
import sys
import time
from pathlib import Path

from learningdiagnoser.agents.architect import Architect, Request
from learningdiagnoser.agents.material_smith import MaterialSmith
from learningdiagnoser.core.env import load_dotenv
from learningdiagnoser.core.exceptions import LlmError
from learningdiagnoser.core.live import DeepSeekLlm

ROOT = Path(__file__).parent.parent


async def main(argv: list[str]) -> int:
    added = load_dotenv(ROOT / ".env")
    if added:
        print(f"已从 .env 读取：{', '.join(sorted(added))}")

    try:
        llm = DeepSeekLlm()
    except RuntimeError as exc:
        print(f"无法启动：{exc}（.env 里那一行不能带 #）", file=sys.stderr)
        return 2

    knowledge = argv[0] if argv else "Hybrid 召回与单路向量召回的区别"
    started = time.monotonic()

    try:
        arch = await Architect(llm).build(
            Request(knowledge=knowledge, learner_profile={"level": "初学"})
        )
        print(f"[Architect] status={arch.status} semantic={arch.semantic_attempts}"
              f" transport={arch.transport_attempts} submodels={len(arch.graph.get('submodels') or [])}")
        for issue in arch.issues:
            print(f"  {issue.rule}:{issue.code} {issue.path} {issue.message}")

        result = await MaterialSmith(llm).build(arch.graph, {"knowledge": knowledge})
    except LlmError as exc:
        print(f"调用失败：{exc}", file=sys.stderr)
        return 2

    print(f"[MaterialSmith] 槽位={len(result.expected_slots)} 材料={len(result.materials)}"
          f" degraded={len(result.degraded)} missing={len(result.missing_slots)}")
    for slot in result.missing_slots:
        print(f"  缺槽位 {slot}")
    for detail in result.degraded[:8]:
        print(f"  降级 {detail}")
    for issue in result.issues:
        print(f"  {issue.rule}:{issue.code} {issue.path} {issue.message}")

    critic = result.critic
    if critic is not None:
        scores = " ".join(f"{name}={score:.1f}" for name, score in critic.scores.items())
        print(f"[Critic] passed={critic.passed} {scores}")
        for issue in critic.issues:
            print(f"  {issue.rule}:{issue.code} {issue.path} {issue.message}")

    print(f"[结果] fully_valid={result.fully_valid}"
          f" 耗时={time.monotonic() - started:.1f}s")
    return 0 if result.fully_valid else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main(sys.argv[1:])))
