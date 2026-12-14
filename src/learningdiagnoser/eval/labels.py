"""第二标注者的格式校验：真人填完之后，先确认「能算」再谈「算得对」。

不产生任何分数，只回答三个问题：谁还没填、谁填了但格式非法、还差几条才能算 κ。
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

DIMENSIONS = ("D1", "D2", "D3", "D4")
VALID_SCORES = frozenset({1, 2, 3, 4, 5})
NOT_APPLICABLE = "n/a"
REJECTED = "rejected"


def label_problems(labels: object) -> list[str]:
    """校验一份标注：四个维度齐全，取值只能是 1–5 或 n/a。"""
    if not isinstance(labels, dict):
        return ["标注必须是对象"]
    problems = [f"缺 {dim}" for dim in DIMENSIONS if dim not in labels]
    for dim in DIMENSIONS:
        if dim not in labels:
            continue
        value: object = labels[dim]
        if value == NOT_APPLICABLE:
            continue
        # bool 是 int 子类，True 会被当成 1 分，必须排除
        if isinstance(value, bool) or not isinstance(value, int) or value not in VALID_SCORES:
            problems.append(f"{dim}={value!r} 非法（应为 1–5 或 n/a）")
    return problems


@dataclass
class AnnotationStatus:
    expected: list[str] = field(default_factory=list)          # 需要第二标注的样本
    annotated: list[str] = field(default_factory=list)         # 已填且格式合法
    missing: list[str] = field(default_factory=list)           # 还没填 labels_b
    invalid: dict[str, list[str]] = field(default_factory=dict)  # edge: case_id -> 问题

    @property
    def ready(self) -> bool:
        """只有「该填的全填了、且全合法」才算能算 κ。"""
        return bool(self.expected) and not self.missing and not self.invalid

    def render(self) -> str:
        done = len(self.annotated)
        total = len(self.expected)
        lines = [f"第二标注者完成度 {done}/{total}"
                 f"（缺 {len(self.missing)}，非法 {len(self.invalid)}）"]
        if self.missing:
            lines.append("待填：" + "、".join(self.missing))
        for case_id, problems in self.invalid.items():
            lines.append(f"非法：{case_id} -> " + "；".join(problems))
        lines.append("结论：" + ("可以计算 κ" if self.ready else "还不能计算 κ，先把上面的补齐"))
        return "\n".join(lines)


def annotation_status(records: list[dict[str, Any]], *, column: str = "labels_b") -> AnnotationStatus:
    """rejected 样本没有靶图，不参与一致性统计，也不要求标注。

    column 用于分别统计两遍标注的完成度：第一遍 labels_a、第二遍 labels_b——
    两列都填满且合法，metrics 才能算 κ。
    """
    status = AnnotationStatus()
    for record in records:
        case_id = str(record.get("case_id") or "?")
        if record.get("expected_class") == REJECTED:
            continue
        status.expected.append(case_id)
        labels = record.get(column)
        if not labels:
            status.missing.append(case_id)
            continue
        problems = label_problems(labels)
        if problems:
            status.invalid[case_id] = problems
            continue
        status.annotated.append(case_id)
    return status
