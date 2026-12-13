"""用真实 DeepSeek 跑完整材料链路：Architect → MaterialSmith → Critic。

用法：
    python scripts/run_pipeline_live.py ["知识点描述"]

会消耗真实配额：一张靶图通常展开 20+ 个槽位，每个槽位至少一次请求。
退出码：0 fully_valid（材料规则全过 + 语义评审通过）；1 有缺口；2 凭据或连接失败。
"""
import argparse
import asyncio
import json
import sys
import time
from dataclasses import asdict
from pathlib import Path

from learningdiagnoser.agents.architect import Architect, ArchitectResult, Request
from learningdiagnoser.agents.material_smith import MaterialResult, MaterialSmith
from learningdiagnoser.core.env import load_dotenv
from learningdiagnoser.core.exceptions import LlmError
from learningdiagnoser.core.live import DeepSeekLlm

ROOT = Path(__file__).parent.parent
DEFAULT_KNOWLEDGE = "Hybrid 召回与单路向量召回的区别"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="run_pipeline_live", description="真实模型跑 Architect→MaterialSmith→Critic")
    parser.add_argument("knowledge", nargs="?", default=DEFAULT_KNOWLEDGE, help="知识点描述")
    parser.add_argument("--case-id", help="落盘目录名，需与 eval_runs 的 case_id 一致（如 gold_01）")
    parser.add_argument("--out", default="runs", help="run 目录根，默认 runs/")
    return parser


def write_run(out_root: str, case_id: str, arch: ArchitectResult,
              result: MaterialResult) -> Path:
    """把一次真实跑落盘：靶图、材料全集、Critic 报告。评测回填只读 graph.json。"""
    target = Path(out_root) / case_id
    target.mkdir(parents=True, exist_ok=True)
    (target / "graph.json").write_text(
        json.dumps(arch.graph, ensure_ascii=False, indent=2), encoding="utf-8")
    (target / "materials.json").write_text(
        json.dumps([asdict(item) for item in result.materials], ensure_ascii=False, indent=2),
        encoding="utf-8")
    critic = result.critic
    (target / "critic.json").write_text(
        json.dumps({
            "passed": bool(critic and critic.passed),
            "scores": dict(critic.scores) if critic else {},
            "issues": [asdict(issue) for issue in (critic.issues if critic else [])],
            "fully_valid": result.fully_valid,
            "degraded": result.degraded,
            "missing_slots": result.missing_slots,
        }, ensure_ascii=False, indent=2),
        encoding="utf-8")
    return target


async def main(argv: list[str]) -> int:
    args = build_parser().parse_args(argv)
    added = load_dotenv(ROOT / ".env")
    if added:
        print(f"已从 .env 读取：{', '.join(sorted(added))}")

    try:
        llm = DeepSeekLlm()
    except RuntimeError as exc:
        print(f"无法启动：{exc}（.env 里那一行不能带 #）", file=sys.stderr)
        return 2

    knowledge = args.knowledge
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
    if args.case_id:
        target = write_run(args.out, args.case_id, arch, result)
        print(f"[落盘] {target}（graph.json / materials.json / critic.json）")
    return 0 if result.fully_valid else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main(sys.argv[1:])))
