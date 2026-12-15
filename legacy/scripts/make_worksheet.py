"""生成第二标注者的打分工作单。

κ 的有效性取决于独立性：工作单只放靶图结构材料（打分要看的一切），
绝不放 labels_a 的分数，也不放任何机器建议分——否则第二标注就不独立了。

用法：python scripts/make_worksheet.py [--in tests/fixtures/eval_runs.json]
输出：docs/annotation_worksheet.md
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).parent.parent
WORKSHEET = ROOT / "docs" / "annotation_worksheet.md"
REJECTED = "rejected"


def fmt_list(values: object) -> str:
    if not isinstance(values, list) or not values:
        return "—"
    return "、".join(str(v) for v in values)


def submodel_row(sub: dict[str, Any]) -> str:
    output = sub.get("output_space") or {}
    cells = [
        str(sub.get("id") or "?"),
        str(sub.get("role") or "?"),
        str(sub.get("name") or "?"),
        str(sub.get("model_type") or "?"),
        fmt_list(output.get("negative")),
        fmt_list(sub.get("contrast_set")),
        str(sub.get("relation_type") or "—"),
        fmt_list(sub.get("mediators")),
    ]
    return "| " + " | ".join(cells) + " |"


def render_case(record: dict[str, Any]) -> str:
    graph = record.get("architect_graph") or {}
    knowledge_class = str(record.get("expected_class") or "?")
    d3_hint = "记 n/a" if knowledge_class == "concept_only" else "1–5"
    lines = [
        f"## {record.get('case_id')} · {record.get('knowledge')}（{knowledge_class}）",
        "",
        "| 子模型 | role | 名称 | 类型 | 负概念 | contrast_set | relation_type | mediators |",
        "| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |",
    ]
    submodels = graph.get("submodels") if isinstance(graph, dict) else None
    if isinstance(submodels, list) and submodels:
        lines.extend(submodel_row(s) for s in submodels if isinstance(s, dict))
    else:
        lines.append("| （无靶图结构） | | | | | | | |")
    deps = graph.get("deps") if isinstance(graph, dict) else None
    if isinstance(deps, list) and deps:
        arrows = "；".join(
            f"{d.get('from')} → {d.get('to')}（{d.get('kind')}）"
            for d in deps if isinstance(d, dict))
        lines += ["", f"依赖：{arrows}"]
    lines += [
        "",
        f"### 打分（D3 {d3_hint}）",
        "",
        f"- D1 模型拆全：____　D2 概念边界：____　D3 关系正确性：____　D4 可教学性：____",
        "- 评语（可选）：",
        "",
    ]
    return "\n".join(lines)


def render_worksheet(records: list[dict[str, Any]]) -> str:
    parts = [
        "# 第二标注者工作单",
        "",
        "打分口径见主文档「评分维度与量表」：D1 模型拆全 / D2 概念边界 / D3 关系正确性 / D4 可教学性，各 1–5 分。",
        "打分前不要看 labels_a 的分数；rejected 样本不参与标注。",
        "",
    ]
    parts.extend(render_case(r) for r in records if r.get("expected_class") != REJECTED)
    return "\n".join(parts)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="make_worksheet", description="生成第二标注工作单")
    parser.add_argument("--in", dest="source", default=str(ROOT / "tests" / "fixtures" / "eval_runs.json"))
    parser.add_argument("--out", default=str(WORKSHEET), help="输出路径（默认金标集工作单）")
    args = parser.parse_args(argv)
    source = Path(args.source)
    if not source.is_file():
        print(f"找不到 {source}", file=sys.stderr)
        return 2
    records = [r for r in json.loads(source.read_text(encoding="utf-8")) if isinstance(r, dict)]
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render_worksheet(records), encoding="utf-8")
    print(f"已生成 {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
