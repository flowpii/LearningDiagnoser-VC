"""M0 验收第 1 条：20 条抽样，靶图结构合法率 ≥ 95%。

清单 = 金标 10 条 + 新增 10 条（tests/fixtures/m0_samples.json）。
金标里已落盘的 run 直接复用（runs/<case_id>/graph.json），没落盘的与新增的一起
只跑 Architect——抽样测的是「靶图合法率」，不需要展开材料，省配额。

用法：
    python scripts/sample_m0.py [--samples tests/fixtures/m0_samples.json] [--out runs]

退出码：0 至少测了 1 条且无生成失败；1 有 case 生成失败；2 凭据或连接失败。
"""
import argparse
import asyncio
import json
import sys
from pathlib import Path
from typing import Any, Callable

from learningdiagnoser.agents.architect import Architect, Request
from learningdiagnoser.core.env import load_dotenv
from learningdiagnoser.core.exceptions import LlmError
from learningdiagnoser.core.live import DeepSeekLlm
from learningdiagnoser.validators.target_graph_rules import validate_target_graph

ROOT = Path(__file__).parent.parent
GRAPH_FILE = "graph.json"
REJECTED = "rejected"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="sample_m0", description="M0 20 条抽样合法率")
    parser.add_argument("--samples", default=str(ROOT / "tests" / "fixtures" / "m0_samples.json"))
    parser.add_argument("--out", default="runs", help="run 目录根，默认 runs/")
    return parser


def summarize(
    records: list[dict[str, Any]],
    graphs: dict[str, dict[str, Any] | None],
    *,
    validate: Callable[[dict[str, Any]], list[Any]],
) -> str:
    """合法率只数真正测过的（rejected 与没跑成的不进分母），失败逐条归因到 R 规则。"""
    measured = 0
    legal = 0
    unmeasured: list[str] = []
    rejected: list[str] = []
    failures: list[str] = []
    for record in records:
        case_id = str(record.get("case_id") or "?")
        if record.get("expected_class") == REJECTED:
            rejected.append(case_id)
            continue
        graph = graphs.get(case_id)
        if graph is None:
            unmeasured.append(case_id)
            continue
        issues = validate(graph)
        measured += 1
        if issues:
            failures.append(f"  {case_id}: " + "；".join(f"{i.rule}:{i.code}" for i in issues))
        else:
            legal += 1
    lines = [f"样本 {len(records)} 条（rejected {len(rejected)}）",
             f"结构合法率 {legal}/{measured}"
             + (f" = {legal / measured:.2%}" if measured else "（无可统计样本）")]
    if failures:
        lines.append("非法：")
        lines.extend(failures)
    if unmeasured:
        lines.append("未测：" + "、".join(unmeasured))
    return "\n".join(lines)


async def run_missing(todo: list[dict[str, Any]], out_root: str) -> tuple[dict[str, dict[str, Any] | None], list[str]]:
    """只对没有 run 的 case 调 Architect，成功就落盘 graph.json。"""
    graphs: dict[str, dict[str, Any] | None] = {}
    failed: list[str] = []
    added = load_dotenv(ROOT / ".env")
    if added:
        print(f"已从 .env 读取：{', '.join(sorted(added))}")
    try:
        llm = DeepSeekLlm()
    except RuntimeError as exc:
        print(f"无法启动：{exc}（.env 里那一行不能带 #，当前值必须是真实 key）", file=sys.stderr)
        raise SystemExit(2) from exc

    for sample in todo:
        case_id = str(sample["case_id"])
        print(f"=== {case_id} ===", flush=True)
        try:
            result = await Architect(llm).build(
                Request(knowledge=str(sample["knowledge"]), learner_profile={"level": "初学"}))
        except LlmError as exc:
            print(f"  生成失败：{exc}", file=sys.stderr)
            failed.append(case_id)
            graphs[case_id] = None
            continue
        if result.ok and result.graph is not None:
            target = Path(out_root) / case_id
            target.mkdir(parents=True, exist_ok=True)
            (target / GRAPH_FILE).write_text(
                json.dumps(result.graph, ensure_ascii=False, indent=2), encoding="utf-8")
            graphs[case_id] = result.graph
            print(f"  status=ok 落盘 {target / GRAPH_FILE}", flush=True)
        else:
            detail = "；".join(f"{i.rule}:{i.code}" for i in result.issues) or result.status
            print(f"  生成未过校验：{detail}")
            failed.append(case_id)
            graphs[case_id] = None
    return graphs, failed


async def main(argv: list[str]) -> int:
    args = build_parser().parse_args(argv)
    raw = json.loads(Path(args.samples).read_text(encoding="utf-8"))
    records = [r for r in raw if isinstance(r, dict)]
    root = Path(args.out)

    graphs: dict[str, dict[str, Any] | None] = {}
    todo: list[dict[str, Any]] = []
    for record in records:
        path = root / str(record.get("case_id")) / GRAPH_FILE
        if path.is_file():
            graphs[str(record["case_id"])] = json.loads(path.read_text(encoding="utf-8"))
        else:
            todo.append(record)

    failed: list[str] = []
    if todo:
        print(f"已有 run {len(graphs)} 条，待生成 {len(todo)} 条")
        graphs_new, failed = await run_missing(todo, args.out)
        graphs.update(graphs_new)
    else:
        print(f"全部 {len(graphs)} 条都有落盘的 run，直接复用")

    print()
    print(summarize(records, graphs, validate=validate_target_graph))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main(sys.argv[1:])))
