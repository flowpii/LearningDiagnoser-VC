# backend/agents/material_smith/local.py
# 本地确定性材料生成器：不调用大模型，按《学习观》材料规则（M1–M8）为每个槽位
# 生成具体可读的学习材料。验证材料在「制定材料」阶段一并设计，参考答案简洁以便自动批改。
from __future__ import annotations

from typing import Any

from backend.rules.material_rules import RELATION_KEYWORDS

_RELATION_LABELS = {
    "constant": "常量映射（保持不变）",
    "positive": "正相关",
    "negative": "负相关",
    "linear": "线性",
    "nonlinear": "非线性",
    "proportional": "正比",
    "inverse": "反比",
}


def _submodel(graph: dict[str, Any], sid: str) -> dict[str, Any]:
    for s in graph.get("submodels") or []:
        if isinstance(s, dict) and s.get("id") == sid:
            return s
    return {}


def _concept(sub: dict[str, Any]) -> str:
    space = sub.get("output_space") or {}
    return str(space.get("concept") or sub.get("name") or sub.get("id") or "该概念").strip()


def _negatives(sub: dict[str, Any], concept: str) -> list[str]:
    negs = [
        str(n).strip()
        for n in (sub.get("output_space") or {}).get("negative") or []
        if isinstance(n, str) and str(n).strip() and str(n).strip() != concept
    ]
    return negs or [f"非{concept}"]


def _signals(sub: dict[str, Any], concept: str) -> list[str]:
    sigs = [
        str(x).strip()
        for x in (sub.get("input_space") or {}).get("signal") or []
        if isinstance(x, str) and str(x).strip()
    ]
    return sigs or [f"具有「{concept}」的典型共同属性"]


def _assoc_parts(sub: dict[str, Any], graph: dict[str, Any]) -> tuple[str, str, str, list[str], str]:
    """返回 (输入概念, 输出概念, relation_type, mediators, 方向关键词)。"""
    rt = str(sub.get("relation_type") or "positive")
    if rt not in _RELATION_LABELS:
        rt = "positive"
    outp = _concept(sub)
    inp = ""
    sigs = (sub.get("input_space") or {}).get("signal") or []
    if sigs and isinstance(sigs[0], str) and sigs[0].strip():
        inp = sigs[0].strip()
    if not inp:
        # 从依赖里找输入概念
        for dep in graph.get("deps") or []:
            if isinstance(dep, dict) and dep.get("to") == sub.get("id"):
                src = _submodel(graph, str(dep.get("from") or ""))
                if src.get("role") == "input_concept":
                    inp = _concept(src)
                    break
    inp = inp or "输入条件"
    mediators = [m for m in (sub.get("mediators") or []) if isinstance(m, str) and m.strip()]
    keywords = RELATION_KEYWORDS.get(rt, ("正相关",))
    return inp, outp, rt, mediators, keywords[0]


def _tone(hints: list[str] | None, *keys: str) -> bool:
    blob = " ".join(hints or [])
    return any(k in blob for k in keys)


def build_local_material(
    graph: dict[str, Any],
    slot: dict[str, Any],
    *,
    hints: list[str] | None = None,
    previous_materials: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """生成单条本地材料（结构满足 validate_material 的单条规则）。"""
    sid = str(slot.get("submodel_id") or "")
    mtype = str(slot.get("type") or "")
    idx = int(slot.get("index") or 1)
    sub = _submodel(graph, sid)
    concept = _concept(sub)
    is_assoc = sub.get("model_type") == "associative"
    round_tag = "复诊重制·" if previous_materials else ""
    strengthen_contrast = _tone(hints, "对比例组", "概念混淆", "负迁移")
    strengthen_lower = _tone(hints, "下层", "降低例子", "具体")
    strengthen_upper = _tone(hints, "上层")
    strengthen_verify = _tone(hints, "记言", "验证", "掌握度")

    base: dict[str, Any] = {
        "material_id": slot.get("material_id"),
        "submodel_id": sid,
        "type": mtype,
        "title": "",
        "content": "",
        "align": {},
        "causal": None,
        "variables": [],
        "relation_type": None,
        "expected_answer": "",
        "reasoning": "",
        "kind": None,
        "source": "local",
        "warnings": [],
    }

    if is_assoc:
        inp, outp, rt, mediators, kw = _assoc_parts(sub, graph)
        rt_label = _RELATION_LABELS.get(rt, rt)
        med_text = "、".join(mediators) if mediators else "其他条件不变"
        if mtype == "upper":
            label = "【先看上层规则】" if strengthen_upper else ""
            base["title"] = f"上层规述·{outp}随{inp}变化"
            base["content"] = (
                f"{round_tag}{label}上层规述：在「{med_text}」条件下，{inp} 与 {outp} 之间是"
                f"{rt_label}关系（关键词：{kw}）。判断时先识别 {inp} 的变化方向，"
                f"再按映射规律推测 {outp} 的变化；例子只是用来归纳这条规律的，不是学习目标。"
            )
            base["causal"] = {
                "cause": f"{inp}发生改变（{med_text}保持可控）",
                "effect": f"{outp}按{rt_label}方向改变",
            }
        elif mtype == "lower":
            label = "【具体情境】" if strengthen_lower else ""
            base["title"] = f"联结下料·{inp}与{outp}"
            base["content"] = (
                f"{round_tag}{label}联结下料：设想一个贴近日常的具体场景——当 {inp} 出现明显变化时，"
                f"可以直接观察到 {outp} 随之呈现{rt_label}变化。这个具体场景帮助我们归纳 "
                f"{inp} → {outp} 的映射规律，而不是要背下场景本身。"
            )
            base["causal"] = {
                "cause": f"场景中 {inp} 发生变化",
                "effect": f"观察到 {outp} 随之呈现{rt_label}变化",
            }
        elif mtype == "factor":
            base["title"] = f"因素材料·影响{outp}的变量"
            base["variables"] = list(mediators)
            if mediators:
                base["content"] = (
                    f"{round_tag}因素材料：影响「{inp} → {outp}」映射的中介变量包括："
                    f"{'、'.join(mediators)}。这些因素变化时，同一输入可能得到不同的输出，"
                    "因此使用规律前要先确认它们。"
                )
                base["causal"] = {
                    "cause": f"中介变量（{'、'.join(mediators)}）发生变化",
                    "effect": f"{inp} 到 {outp} 的映射结果随之调整",
                }
            else:
                base["content"] = (
                    f"{round_tag}因素材料：本关系暂不设显式中介变量，认为 {inp} 直接作用于 {outp}；"
                    "使用规律时默认其他条件保持不变。"
                )
                base["causal"] = {
                    "cause": f"其他条件不变、仅 {inp} 变化",
                    "effect": f"{outp} 按{rt_label}方向变化",
                }
        elif mtype == "relation":
            base["title"] = f"关系材料·{inp}→{outp}"
            base["relation_type"] = rt
            base["content"] = (
                f"{round_tag}关系材料：{inp} 与 {outp} 呈{rt_label}关系（关键词：{kw}）。"
                f"当 {inp} 朝某一方向变化时，依据这条映射规律可推测 {outp} 的变化方向；"
                f"当前考虑的中介变量为：{med_text}。"
            )
            base["causal"] = {
                "cause": f"{inp} 变化",
                "effect": f"{outp} 呈{rt_label}变化（{kw}）",
            }
        elif mtype == "contrast":
            base["title"] = f"对比例组·{inp}→{outp}的不同关系"
            base["align"] = {
                "lower_refs": [
                    f"{inp} 增大时 {outp} 按{rt_label}变化的实例",
                    f"{inp} 增大时 {outp} 呈相反方向变化的近似实例",
                ]
            }
            base["content"] = (
                f"{round_tag}{'【对比加强】' if strengthen_contrast else ''}对比例组：把「{inp} 增大时 {outp} "
                f"呈{rt_label}变化」的实例，与「{inp} 增大时 {outp} 反而朝相反方向变化」的近似实例并排对比，"
                f"用两者在 {outp} 变化方向上的差异划清{rt_label}与相反关系的边界。"
            )
            base["causal"] = {
                "cause": f"输入 {inp} 朝同一方向变化的两类情境",
                "effect": f"{outp} 分别呈现{rt_label}与相反方向两种结果",
            }
        elif mtype == "property":
            base["title"] = f"性质材料·{outp}"
            base["content"] = (
                f"{round_tag}性质材料：凡是与 {inp} 构成{rt_label}关系的 {outp}，"
                f"都必然可按映射规律由 {inp} 的变化方向推出其变化方向（{kw}）。"
            )
        elif mtype == "verify":
            base["title"] = f"验证题·未见情境（{outp}）"
            base["content"] = (
                f"{round_tag}{'【未见新情境】' if strengthen_verify else ''}未见情境：在一个新的具体场景里，"
                f"{inp} 出现了学习材料中没有出现过的变化。请推测 {outp} 会怎样变化，"
                "并写出「先判断输入属于什么概念 → 再依据哪条映射规律 → 得到什么输出」的推测过程。"
            )
            base["expected_answer"] = kw
            base["reasoning"] = (
                f"先把情境中的对象归入「{inp}」，再依据 {inp}→{outp} 的{rt_label}映射规律，"
                f"推出 {outp} 会呈{kw}方向变化。"
            )
            base["kind"] = "learn"
        else:
            base["title"] = f"{mtype}材料·{outp}"
            base["content"] = f"{round_tag}{mtype} 材料：围绕 {inp} → {outp} 的{rt_label}关系展开的补充材料。"
        return base

    # ── 判别模型 ──
    negs = _negatives(sub, concept)
    neg = negs[0]
    sigs = _signals(sub, concept)
    sig = sigs[0]
    contrast_set = [c for c in (sub.get("contrast_set") or []) if isinstance(c, str) and c.strip()]
    c1 = contrast_set[0] if contrast_set else neg
    c2 = contrast_set[1] if len(contrast_set) > 1 else f"与 {concept} 相近但判据不同的对象"

    if mtype == "upper":
        label = "【先看上层规则】" if strengthen_upper else ""
        base["title"] = f"判别上料·{concept}的定义判据"
        base["content"] = (
            f"{round_tag}{label}上层规述：判断一个现象是否属于「{concept}」，要检查它是否满足：{sig}。"
            f"满足这些共同属性的现象归入「{concept}」，不满足的归入「{neg}」。"
            "记住：例子只是用来归纳判据的材料，学习目标是这条判别规则。"
        )
        base["causal"] = {
            "cause": f"检查现象是否满足判据：{sig}",
            "effect": f"满足则归为「{concept}」，否则归为「{neg}」",
        }
    elif mtype == "lower":
        label = "【具体情境】" if strengthen_lower else ""
        base["title"] = f"判别下料·一个具体{concept}情境"
        base["content"] = (
            f"{round_tag}{label}下层例述：在一个具体情境中，我们观察到一个对象满足：{sig}。"
            f"由这个具体信号出发，可以判断它属于「{concept}」，而不是「{neg}」。"
        )
        base["causal"] = {
            "cause": f"观察到该对象满足：{sig}",
            "effect": f"依据判据把它归为「{concept}」",
        }
    elif mtype == "positive":
        variants = [
            (
                f"正例：某个具体现象中，对象明显满足「{concept}」的判据（{sig}），"
                f"因此它属于「{concept}」，而不是「{neg}」。",
                f"该现象满足 {sig}",
                f"判定它属于「{concept}」",
            ),
            (
                f"正例：在另一个全新的情境里，对象依然满足 {sig} 这一关键特征，"
                f"按判别规则应归为「{concept}」。",
                f"新情境中的对象满足 {sig}",
                f"按判据归为「{concept}」",
            ),
            (
                f"正例：某实例展现出「{concept}」定义所要求的共同属性（{sig}），"
                f"所以它属于「{concept}」，可以与「{neg}」区分开。",
                f"实例具备共同属性：{sig}",
                f"得出它属于「{concept}」的结论",
            ),
        ]
        title, cause, effect = variants[(idx - 1) % len(variants)]
        base["title"] = f"正例 {idx}·{concept}"
        base["content"] = f"{round_tag}{title}"
        base["causal"] = {"cause": cause, "effect": effect}
    elif mtype == "negative":
        variants = [
            (
                f"负例：某现象看起来和「{concept}」有些相似，但它并不满足判据（{sig}），"
                f"所以该现象不是 {concept}，而应归为「{neg}」。",
                f"该现象不满足判据：{sig}",
                f"判定它不是 {concept}，而属于「{neg}」",
            ),
            (
                f"负例：另一个近似情境中，对象缺少「{concept}」所需的共同属性，"
                f"因此它不属于「{concept}」，更符合「{neg}」的边界。",
                f"对象缺少共同属性：{sig}",
                f"排除 {concept}，归入「{neg}」",
            ),
        ]
        title, cause, effect = variants[(idx - 1) % len(variants)]
        base["title"] = f"负例 {idx}·{neg}"
        base["content"] = f"{round_tag}{title}"
        base["causal"] = {"cause": cause, "effect": effect}
    elif mtype == "contrast":
        base["title"] = f"对比例组·{concept} vs {neg}"
        base["align"] = {"lower_refs": [f"{concept} 的典型正例", f"{neg} 的近似负例"]}
        base["content"] = (
            f"{round_tag}{'【对比加强】' if strengthen_contrast else ''}对比例组：把「属于 {concept} 的典型例子」"
            f"与「{c1}（近似但不同的对象）」并排对比：前者满足 {sig}，后者不满足；"
            f"借助这一组对比划清 {concept} 与 {neg} 的边界，避免概念混淆。"
        )
        base["causal"] = {
            "cause": f"把两个近似例子放在一起，对照它们是否满足 {sig}",
            "effect": f"明确「{concept}」与「{neg}」的判别边界",
        }
    elif mtype == "property":
        base["title"] = f"性质材料·{concept}的必然结论"
        base["content"] = (
            f"{round_tag}性质材料：凡属于「{concept}」的对象，都必然具有共同属性 {sig}；"
            f"因此只要某对象被归为「{concept}」，就能直接推出这一结论。"
        )
    elif mtype == "verify":
        base["title"] = f"验证题·未见情境（{concept}）"
        base["content"] = (
            f"{round_tag}{'【未见新情境】' if strengthen_verify else ''}未见情境：设想一个学习材料里"
            f"没有出现过的新对象，它满足判据（{sig}）。请判断它是否属于「{concept}」，"
            "并写出「看哪些输入信号 → 依据什么判别规则 → 归为哪个概念」的判断过程。"
        )
        base["expected_answer"] = f"属于{concept}"
        base["reasoning"] = (
            f"先提取输入信号（{sig}），再按判别规则归为「{concept}」，而不是「{neg}」。"
        )
        base["kind"] = "learn"
    else:
        base["title"] = f"{mtype}材料·{concept}"
        base["content"] = f"{round_tag}{mtype} 材料：围绕「{concept}」的补充学习材料。"
    return base


def build_local_materials(
    graph: dict[str, Any],
    slots: list[dict[str, Any]],
    *,
    hints: list[str] | None = None,
    previous_materials: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    return [
        build_local_material(
            graph, slot, hints=hints, previous_materials=previous_materials
        )
        for slot in slots
    ]
