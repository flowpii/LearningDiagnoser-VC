"""把第二标注者的分数写进 eval_runs.json 的 labels_b。

用法（每条一条命令，打分依据见 docs/annotation_worksheet.md）：
    python scripts/fill_labels.py gold_01 --D1 5 --D2 4 --D3 n/a --D4 5

规则：分数只能是 1–5；n/a 只允许给 D3（且仅限 concept_only）；
rejected 样本不参与标注，写它会报错。写完自动打印格式校验结论。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from learningdiagnoser.eval.labels import DIMENSIONS, NOT_APPLICABLE, annotation_status, label_problems

ROOT = Path(__file__).parent.parent
DEFAULT_PATH = ROOT / "tests" / "fixtures" / "eval_runs.json"
REJECTED = "rejected"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="fill_labels", description="写入 labels_b 的一条标注")
    parser.add_argument("case_id")
    parser.add_argument("--in", dest="source", default=str(DEFAULT_PATH))
    for dim in DIMENSIONS:
        parser.add_argument(f"--{dim.lower()}", dest=dim, required=True, help="1–5，D3 可 n/a")
    return parser


def collect_scores(args: argparse.Namespace, knowledge_class: str) -> dict[str, Any]:
    scores: dict[str, Any] = {}
    problems: list[str] = []
    for dim in DIMENSIONS:
        raw = str(getattr(args, dim))
        if raw == NOT_APPLICABLE:
            if dim != "D3":
                problems.append(f"{dim} 不允许 n/a（只有 D3 可以）")
                continue
            if knowledge_class != "concept_only":
                problems.append("该样本不是 concept_only，D3 必须打 1–5 分")
                continue
            scores[dim] = NOT_APPLICABLE
            continue
        if not raw.isdigit() or int(raw) not in (1, 2, 3, 4, 5):
            problems.append(f"{dim}={raw!r} 非法（应为 1–5 或 n/a）")
            continue
        scores[dim] = int(raw)
    if problems:
        raise SystemExit("分数非法：" + "；".join(problems))
    return scores


def main(argv: list[str]) -> int:
    args = build_parser().parse_args(argv)
    source = Path(args.source)
    if not source.is_file():
        raise SystemExit(f"找不到 {source}")
    records: list[dict[str, Any]] = [
        r for r in json.loads(source.read_text(encoding="utf-8")) if isinstance(r, dict)]

    target = next((r for r in records if r.get("case_id") == args.case_id), None)
    if target is None:
        raise SystemExit(f"{args.case_id} 不在 {source.name} 里")
    if target.get("expected_class") == REJECTED:
        raise SystemExit("rejected 样本不参与第二标注，拒绝写入")

    target["labels_b"] = collect_scores(args, str(target.get("expected_class")))
    source.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")

    status = annotation_status(records)
    print(f"已写入 {args.case_id}: {target['labels_b']}")
    print(status.render())
    problems = label_problems(target["labels_b"])
    return 1 if problems or not status.ready else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
