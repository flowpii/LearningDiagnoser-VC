"""命令行入口：读一份靶图 JSON，跑 R0–R7，逐条打印 Issue。

它是唯一允许 `if __name__ == "__main__"` 的模块（见 tests/test_architecture.py）。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Sequence

from learningdiagnoser.schema.issue import Issue
from learningdiagnoser.validators.target_graph_rules import validate_target_graph

EXIT_OK = 0
EXIT_ISSUES = 1
EXIT_UNREADABLE = 2


def format_issue(issue: Issue) -> str:
    """一行一条："R2:negative_empty /path 说明"。"""
    return f"{issue.rule}:{issue.code} {issue.path} {issue.message}"


def load_graph(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("靶图 JSON 的顶层必须是对象")
    return data


def check(path: Path) -> list[Issue]:
    return validate_target_graph(load_graph(path))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="learningdiagnoser", description="学诊 M0 命令行")
    sub = parser.add_subparsers(dest="command", required=True)

    check_cmd = sub.add_parser("check", help="按 R0–R7 校验一份靶图 JSON")
    check_cmd.add_argument("graph", type=Path, help="靶图 JSON 路径")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        issues = check(args.graph)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"无法读取靶图：{exc}", file=sys.stderr)
        return EXIT_UNREADABLE

    for issue in issues:
        print(format_issue(issue))
    return EXIT_ISSUES if issues else EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
