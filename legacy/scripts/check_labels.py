"""检查第二标注者填得对不对，填齐了就能直接算 κ。

用法：
    python scripts/check_labels.py [eval_runs.json]
    默认读 tests/fixtures/eval_runs.json；不存在时提示从模板复制一份。

退出码：0 可以算 κ；1 还有缺/非法；2 文件读不了。
"""
import json
import sys
from pathlib import Path

from learningdiagnoser.eval.labels import annotation_status

ROOT = Path(__file__).parent.parent
DEFAULT = ROOT / "tests" / "fixtures" / "eval_runs.json"
TEMPLATE = ROOT / "tests" / "fixtures" / "eval_runs.template.json"


def main(argv: list[str]) -> int:
    path = Path(argv[0]) if argv else DEFAULT
    if not path.is_file():
        print(f"找不到 {path}\n先把模板复制过去：copy \"{TEMPLATE}\" \"{path}\"",
              file=sys.stderr)
        return 2

    records = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(records, list):
        print("eval_runs 的顶层必须是数组", file=sys.stderr)
        return 2

    status = annotation_status([r for r in records if isinstance(r, dict)])
    print(status.render())
    return 0 if status.ready else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
