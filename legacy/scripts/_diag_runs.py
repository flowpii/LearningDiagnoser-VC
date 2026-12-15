"""临时：汇总 runs/ 里 8 条金标全链路落盘的 Critic 状态（看完删除）。"""
import json
from pathlib import Path

GOLD = ["gold_01", "gold_02", "gold_03", "gold_04", "gold_06", "gold_07", "gold_09", "gold_10"]
print(f"{'case':<9}{'fully_valid':<14}{'材料条数':<10}critic issues")
for cid in GOLD:
    d = Path("runs") / cid
    critic = json.loads((d / "critic.json").read_text(encoding="utf-8"))
    materials = json.loads((d / "materials.json").read_text(encoding="utf-8"))
    issues = critic.get("issues", [])
    rules = [f"{i.get('rule')}:{i.get('code')}" for i in issues] or "-"
    print(f"{cid:<9}{str(critic.get('fully_valid')):<14}{len(materials):<10}{rules}")
