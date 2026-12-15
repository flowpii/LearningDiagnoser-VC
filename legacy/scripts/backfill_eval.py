"""把 runs/<case_id>/graph.json 回填进评测数据，legal 由 validate_target_graph 实算。

用法：
    python scripts/backfill_eval.py [--runs runs] [--in 模板] [--out tests/fixtures/eval_runs.real.json]

退出码：0 至少回填了一条；1 一个 run 都没有；2 输入文件读不了。
"""
import argparse
import json
import sys
from pathlib import Path

from learningdiagnoser.eval.backfill import backfill
from learningdiagnoser.validators.target_graph_rules import validate_target_graph

ROOT = Path(__file__).parent.parent
TEMPLATE = ROOT / "tests" / "fixtures" / "eval_runs.template.json"
OUTPUT = ROOT / "tests" / "fixtures" / "eval_runs.real.json"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="backfill_eval", description="回填真实跑结果到 eval_runs")
    parser.add_argument("--runs", default=str(ROOT / "runs"), help="run 目录根")
    parser.add_argument("--in", dest="source", default=str(TEMPLATE), help="源 eval_runs（默认模板）")
    parser.add_argument("--out", default=str(OUTPUT), help="输出路径")
    return parser


def main(argv: list[str]) -> int:
    args = build_parser().parse_args(argv)
    source = Path(args.source)
    if not source.is_file():
        print(f"找不到 {source}", file=sys.stderr)
        return 2

    raw = json.loads(source.read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        print("eval_runs 的顶层必须是数组", file=sys.stderr)
        return 2
    records = [r for r in raw if isinstance(r, dict)]

    # 校验器由脚本注入：eval 层不能直接依赖 validators
    result = backfill(records, args.runs, validate=validate_target_graph)
    Path(args.out).write_text(
        json.dumps(result.records, ensure_ascii=False, indent=2), encoding="utf-8")

    print(result.render())
    print(f"已写出 {args.out}")
    return 0 if result.filled else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
