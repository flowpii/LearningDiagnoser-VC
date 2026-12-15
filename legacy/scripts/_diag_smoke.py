"""临时：冒烟产物材料侧检查——真实字段结构 + 分布 + 样例（看完删除）。"""
import json
from collections import Counter
from pathlib import Path

materials = json.loads((Path("runs/smoke_01") / "materials.json").read_text(encoding="utf-8"))

print("材料条数:", len(materials))
print("第一条材料的全部字段:", sorted(materials[0].keys()))
print()
print("第一条材料全文:")
print(json.dumps(materials[0], ensure_ascii=False, indent=2)[:600])
print()

# 用真实字段名统计分布
keys = materials[0].keys()
type_key = next((k for k in ("type", "material_type", "kind", "slot") if k in keys), None)
group_key = next((k for k in ("submodel_id", "submodel", "sm_id") if k in keys), None)
print(f"分组字段 = {group_key}，类型字段 = {type_key}")
if type_key and group_key:
    combo = Counter((m.get(group_key), m.get(type_key)) for m in materials)
    for (sid, t), n in sorted(combo.items(), key=str):
        print(f"  {sid} / {t}: {n}")
