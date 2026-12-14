"""组装抽样标注集（候选 A 的数据底座）：m0_samples 清单 + runs/ 里已落盘的 Architect 靶图。

κ(D1) 在金标集上因入选门槛（D1 ≥ 4）零方差、无解释力，必须在未筛选的抽样集上测。
labels_a / labels_b 初始为 null，等两遍独立标注（打第二遍前不要回看第一遍）。

用法：python scripts/build_sample_runs.py [--samples tests/fixtures/m0_samples.json] [--out runs]
输出：tests/fixtures/sample_runs.json；legal 由 validate_target_graph 实算。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from learningdiagnoser.eval.backfill import GRAPH_FILE, load_graph
from learningdiagnoser.validators.target_graph_rules import validate_target_graph

ROOT = Path(__file__).parent.parent
OUTPUT = ROOT / "tests" / "fixtures" / "sample_runs.json"
REJECTED = "rejected"


def build(samples: list[dict[str, Any]], runs_dir: str | Path) -> list[dict[str, Any]]:
    """组装抽样记录：expected_class 取靶图实际 knowledge_class（Architect 产出的事实），
    legal 实算；缺 run 直接报错——抽样集必须是完整测量，不许空转。"""
    records: list[dict[str, Any]] = []
    for sample in samples:
        item = dict(sample)
        case_id = str(sample["case_id"])
        graph = load_graph(runs_dir, case_id)
        if graph is None:
            raise SystemExit(f"{case_id} 没有 {runs_dir}/{case_id}/{GRAPH_FILE}，先跑 sample_m0.py")
        if item.get("expected_class") != REJECTED:
            # D3 能否记 n/a 取决于靶图真实的 knowledge_class，不是清单的预期分类
            item["expected_class"] = str(graph.get("knowledge_class") or item["expected_class"])
        issues = validate_target_graph(graph)
        item["architect_graph"] = graph
        item["rule_issues"] = [
            {"rule": i.rule, "code": i.code, "path": i.path, "message": i.message} for i in issues]
        item["legal"] = not issues
        item["labels_a"] = None
        item["labels_b"] = None
        records.append(item)
    return records


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="build_sample_runs", description="组装抽样标注集")
    parser.add_argument("--samples", default=str(ROOT / "tests" / "fixtures" / "m0_samples.json"))
    parser.add_argument("--runs", default="runs", help="run 目录根（含各 case 的 graph.json）")
    parser.add_argument("--out", default=str(OUTPUT))
    args = parser.parse_args(argv)

    raw = json.loads(Path(args.samples).read_text(encoding="utf-8"))
    records = build([r for r in raw if isinstance(r, dict)], args.runs)
    Path(args.out).write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")

    measured = [r for r in records if r["expected_class"] != REJECTED]
    legal = sum(1 for r in measured if r["legal"])
    print(f"已写出 {args.out}（{len(records)} 条，可测 {len(measured)}，实算合法 {legal}）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
