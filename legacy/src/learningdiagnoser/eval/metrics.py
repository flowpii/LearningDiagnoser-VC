"""M0 评测：结构合法率、D1/D3 一致率、Cohen's κ。"""
from __future__ import annotations

import json
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Sequence

DIMS = ("D1", "D2", "D3", "D4")
LEGAL_RATE_TARGET = 0.95
KAPPA_TARGET = 0.60
D1D3_AGREEMENT_TARGET = 0.80


def to_level(score: int | str | None) -> str:
    """分数折成三档再算 κ：避免 1–5 分被当成连续量虚抬一致性。"""
    if score is None or score == "n/a":
        return "na"
    s = int(score)
    return "low" if s <= 2 else ("mid" if s == 3 else "high")


def cohen_kappa(a: list[str], b: list[str]) -> float | None:
    n = len(a)
    if n == 0 or n != len(b):
        return None
    if len(set(a)) == 1 or len(set(b)) == 1:
        return None          # 单列零方差：p_e ≡ p_o 恒成立，κ 恒为 0 且无解释力，不能报 0 误导
    labels = sorted(set(a) | set(b))
    po = sum(1 for x, y in zip(a, b) if x == y) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[l] * cb[l] for l in labels) / (n * n)
    if pe == 1.0:
        return None          # 全部落在同一档，κ 无定义，不能报 1.0
    return (po - pe) / (1 - pe)


def scored_records(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """剔除 rejected：它们没有靶图，不进合法率分母，也不参与一致性统计。"""
    return [r for r in records if r.get("expected_class") != "rejected"]


def unannotated_cases(records: list[dict[str, Any]]) -> list[str]:
    """scored 里缺 labels_b 的样本：κ 与一致率算不出的直接原因，得点名才能补。"""
    return [str(r.get("case_id") or "?") for r in scored_records(records) if not r.get("labels_b")]


def legal_rate(records: list[dict[str, Any]]) -> float | None:
    """只统计真正测过的样本：legal 为 None 表示没跑过，既不算合法也不算非法。"""
    scored = [r for r in scored_records(records) if r.get("legal") is not None]
    if not scored:
        return None
    return sum(1 for r in scored if r.get("legal")) / len(scored)


def agreement_rate(records: list[dict[str, Any]], dims: tuple[str, ...] = ("D1", "D3"),
                   tol: int = 1) -> float | None:
    scored = scored_records(records)
    if not scored:
        return None
    if not all(r.get("labels_a") and r.get("labels_b") for r in scored):
        return None      # 缺第二标注者就整体不给数，绝不拿子集凑一个好看的百分比
    pairs = []
    for r in scored:
        a, b = r["labels_a"], r["labels_b"]
        for d in dims:
            x, y = a.get(d), b.get(d)
            if x == "n/a" and y == "n/a":
                pairs.append(True)
            elif isinstance(x, int) and isinstance(y, int):
                pairs.append(abs(x - y) <= tol)
    return sum(pairs) / len(pairs) if pairs else None


@dataclass
class Report:
    n_records: int
    n_rejected: int
    legal: float | None
    agreement: float | None
    kappa: dict[str, float | None]
    unannotated: list[str] = field(default_factory=list)
    n_unmeasured: int = 0
    zero_variance: set[str] = field(default_factory=set)   # κ 无法计算的单列零方差维度

    def passed(self) -> bool:
        return (
            self.legal is not None and self.legal >= LEGAL_RATE_TARGET
            and self.agreement is not None and self.agreement >= D1D3_AGREEMENT_TARGET
            and all((v is None) or v >= KAPPA_TARGET for v in self.kappa.values())
        )

    def render(self) -> str:
        lines = [
            f"样本数 {self.n_records}（rejected {self.n_rejected}，不计入合法率分母）",
            f"结构合法率 {self.legal:.2%}  目标 ≥{LEGAL_RATE_TARGET:.0%}" if self.legal is not None
            else "结构合法率 无法计算",
            f"D1/D3 一致率 {self.agreement:.2%}  目标 ≥{D1D3_AGREEMENT_TARGET:.0%}" if self.agreement is not None
            else "D1/D3 一致率 无法计算（缺第二标注者）",
        ]
        if self.unannotated:
            shown = "、".join(self.unannotated[:5])
            more = " 等" if len(self.unannotated) > 5 else ""
            lines.append(f"待补第二标注者：{len(self.unannotated)} 条（{shown}{more}）")
        if self.n_unmeasured:
            lines.append(f"未测量 {self.n_unmeasured} 条（legal 为 null，不计入合法率分母）")
        for dim, v in self.kappa.items():
            if v is None:
                reason = "零方差列，无解释力" if dim in self.zero_variance else "缺第二标注者"
                lines.append(f"κ({dim}) 无法计算（{reason}）")
            else:
                lines.append(f"κ({dim}) {v:.3f}")
        if self.zero_variance:
            dims = "、".join(sorted(self.zero_variance))
            lines.append(f"注：κ({dims}) 需在未筛选样本集上另行测量（本集的入选门槛已使该维度零方差）")
        lines.append("结论：" + ("通过" if self.passed() else "未通过或数据不足"))
        return "\n".join(lines)


def evaluate(path: str | Path) -> Report:
    records = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(records, list):
        raise ValueError("eval_runs 的顶层必须是数组")
    items: list[dict[str, Any]] = [r for r in records if isinstance(r, dict)]
    scored = scored_records(items)
    kappa: dict[str, float | None] = {}
    zero_variance: set[str] = set()
    has_second_annotator = bool(scored) and all(
        r.get("labels_a") and r.get("labels_b") for r in scored
    )
    for d in ("D1", "D3"):
        if not has_second_annotator:
            kappa[d] = None      # 缺第二标注者：κ 无定义，不得回退成 1.0 / 0
            continue
        ka = [to_level(r["labels_a"].get(d)) for r in scored]
        kb = [to_level(r["labels_b"].get(d)) for r in scored]
        if len(set(ka)) == 1 or len(set(kb)) == 1:
            zero_variance.add(d)
        kappa[d] = cohen_kappa(ka, kb)   # 零方差时内部也返回 None，两条路都不得报 0
    return Report(
        n_records=len(items),
        n_rejected=len(items) - len(scored),
        legal=legal_rate(items),
        agreement=agreement_rate(items),
        kappa=kappa,
        unannotated=unannotated_cases(items),
        n_unmeasured=sum(1 for r in scored if r.get("legal") is None),
        zero_variance=zero_variance,
    )


def main(argv: Sequence[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("用法：python -m learningdiagnoser.eval.metrics <eval_runs.json>", file=sys.stderr)
        return 2
    print(evaluate(args[0]).render())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
