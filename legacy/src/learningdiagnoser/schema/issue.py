"""Issue：校验问题的统一数据结构，靶图侧（R0–R7）与材料侧（M1–M8）共用。"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Issue:
    rule: str
    code: str
    path: str
    message: str


def issue(rule: str, code: str, path: str, message: str) -> Issue:
    return Issue(rule=rule, code=code, path=path, message=message)
