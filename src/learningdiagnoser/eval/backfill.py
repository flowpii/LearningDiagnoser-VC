"""把真实跑出来的靶图回填进 eval_runs，并把 legal 从手填常量变成实算值。

纯函数：不读配置、不联网、不改输入 records。校验器由调用方注入——
eval 层只允许依赖 core/schema，不能直接 import validators。
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from learningdiagnoser.schema.issue import Issue

# (graph) -> Issue 列表；实际调用时传 validators.target_graph_rules.validate_target_graph
Validator = Callable[[dict[str, Any]], list[Issue]]

GRAPH_FILE = "graph.json"
REJECTED = "rejected"
UNMEASURED = None


@dataclass
class BackfillResult:
    records: list[dict[str, Any]] = field(default_factory=list)
    filled: list[str] = field(default_factory=list)          # 回填并实算了 legal
    unmeasured: list[str] = field(default_factory=list)      # 没跑过，legal 置 null
    skipped_rejected: list[str] = field(default_factory=list)
    unmatched_runs: list[str] = field(default_factory=list)  # 有 runs 目录但记录里没有
    n_legal: int = 0

    @property
    def legal_rate(self) -> float | None:
        return self.n_legal / len(self.filled) if self.filled else None

    def render(self) -> str:
        lines = [
            f"回填 {len(self.filled)} 条，未测量 {len(self.unmeasured)} 条，"
            f"rejected 跳过 {len(self.skipped_rejected)} 条",
        ]
        if self.legal_rate is not None:
            lines.append(f"实测结构合法率 {self.legal_rate:.2%}（{self.n_legal}/{len(self.filled)}）")
        else:
            lines.append("实测结构合法率 无法计算（没有任何 run 目录）")
        if self.unmeasured:
            lines.append("未测量：" + "、".join(self.unmeasured))
        if self.unmatched_runs:
            lines.append("无对应记录的 run：" + "、".join(self.unmatched_runs))
        return "\n".join(lines)


def load_graph(runs_dir: str | Path, case_id: str) -> dict[str, Any] | None:
    path = Path(runs_dir) / case_id / GRAPH_FILE
    if not path.is_file():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path} 的顶层必须是对象")
    return data


def _issue_payload(issue: Issue) -> dict[str, str]:
    return {"rule": issue.rule, "code": issue.code, "path": issue.path, "message": issue.message}


def backfill(
    records: list[dict[str, Any]],
    runs_dir: str | Path,
    *,
    validate: Validator,
) -> BackfillResult:
    """按 case_id 回填 architect_graph / rule_issues / legal。

    没跑过的 case：architect_graph 与 legal 都置 null——「没测」和「不合法」必须能区分开，
    否则 legal_rate 会把没跑过的样本当成失败样本压低。
    """
    result = BackfillResult()
    root = Path(runs_dir)
    present = {p.name for p in root.iterdir() if (p / GRAPH_FILE).is_file()} if root.is_dir() else set()
    seen: set[str] = set()

    for record in records:
        item = dict(record)          # 只替换顶层字段，嵌套的 labels_a/labels_b 共享引用且不被修改
        result.records.append(item)
        case_id = str(item.get("case_id") or "")
        seen.add(case_id)

        if item.get("expected_class") == REJECTED:
            result.skipped_rejected.append(case_id)
            continue

        graph = load_graph(root, case_id)
        if graph is None:
            item["architect_graph"] = None
            item["rule_issues"] = None
            item["legal"] = UNMEASURED
            result.unmeasured.append(case_id)
            continue

        issues = validate(graph)
        item["architect_graph"] = graph
        item["rule_issues"] = [_issue_payload(issue) for issue in issues]
        item["legal"] = not issues
        result.filled.append(case_id)
        result.n_legal += 1 if not issues else 0

    result.unmatched_runs = sorted(present - seen)
    return result
