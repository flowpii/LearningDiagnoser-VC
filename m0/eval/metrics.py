"""M0 评测：结构合法率、D1/D3 一致率、Cohen's κ。"""
from __future__ import annotations

import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

DIMS = ("D1", "D2", "D3", "D4")
LEGAL_RATE_TARGET = 0.95
KAPPA_TARGET = 0.60
D1D3_AGREEMENT_TARGET = 0.80


def to_level(score) -> str:
    """分数折成三档再算 κ：避免 1–5 分被当成连续量虚抬一致性。"""
    if score is None or score == "n/a":
        return "na"
    s = int(score)
    return "low" if s <= 2 else ("mid" if s == 3 else "high")


def cohen_kappa(a: list[str], b: list[str]) -> float | None:
    n = len(a)
    if n == 0 or n != len(b):
        return None
    labels = sorted(set(a) | set(b))
    po = sum(1 for x, y in zip(a, b) if x == y) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[l] * cb[l] for l in labels) / (n * n)
    if pe == 1.0:
        return None          # 全部落在同一档，κ 无定义，不能报 1.0
    return (po - pe) / (1 - pe)


def legal_rate(records: list[dict]) -> float | None:
    scored = [r for r in records if r.get("expected_class") != "rejected"]
    if not scored:
        return None
    return sum(1 for r in scored if r.get("legal")) / len(scored)


def agreement_rate(records: list[dict], dims=("D1", "D3"), tol: int = 1) -> float | None:
    pairs = []
    for r in records:
        a, b = r.get("labels_a") or {}, r.get("labels_b") or {}
        if not a or not b:
            continue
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
        for dim, v in self.kappa.items():
            lines.append(f"κ({dim}) {v:.3f}" if v is not None else f"κ({dim}) 无法计算")
        lines.append("结论：" + ("通过" if self.passed() else "未通过或数据不足"))
        return "\n".join(lines)


def evaluate(path: str | Path) -> Report:
    records = json.loads(Path(path).read_text(encoding="utf-8"))
    rejected = sum(1 for r in records if r.get("expected_class") == "rejected")
    kappa: dict[str, float | None] = {}
    for d in ("D1", "D3"):
        a = [to_level((r.get("labels_a") or {}).get(d)) for r in records]
        b = [to_level((r.get("labels_b") or {}).get(d)) for r in records]
        kappa[d] = cohen_kappa(a, b) if all((r.get("labels_a") and r.get("labels_b")) for r in records) else None
    return Report(
        n_records=len(records),
        n_rejected=rejected,
        legal=legal_rate(records),
        agreement=agreement_rate(records),
        kappa=kappa,
    )


if __name__ == "__main__":
    import sys
    print(evaluate(sys.argv[1]).render())
