# backend/agents/architect/local.py
# 本地确定性靶图拆解引擎：不调用大模型，按《学习观》第 34 章「描述知识」规则
# 把待学知识拆成判别模型 / 联结模型（输出 R0–R7 合法结构），用于离线演示与测试。
from __future__ import annotations

import re
from typing import Any

# 一些常见知识的最小语义词典：让离线模式下的概念名与关系类型更贴合直觉。
_LEXICON: dict[str, dict[str, Any]] = {
    "求导法则": {
        "input": "函数表达式",
        "output": "导函数",
        "relation_type": "linear",
        "mediators": ["函数结构（和差积商）"],
        "input_signal": ["给出一个可求导的函数表达式"],
        "output_signal": ["表示瞬时变化率的新函数"],
    },
    "牛顿第一定律": {
        "input": "合外力与初始速度",
        "output": "后续运动状态",
        "relation_type": "constant",
        "mediators": [],
        "input_signal": ["物体所受合外力是否为零", "物体当前速度"],
        "output_signal": ["物体之后保持的运动状态"],
    },
    "欧姆定律": {
        "input": "电压与电阻",
        "output": "电流",
        "relation_type": "inverse",
        "mediators": ["导体电阻"],
        "input_signal": ["导体两端的电压", "导体电阻大小"],
        "output_signal": ["通过导体的电流"],
    },
    "勾股定理": {
        "input": "直角三角形的两条直角边",
        "output": "斜边长度",
        "relation_type": "nonlinear",
        "mediators": ["两条直角边长度"],
        "input_signal": ["是否为直角三角形", "两条直角边的长度"],
        "output_signal": ["斜边的长度"],
    },
    "学习率对训练的影响": {
        "input": "学习率",
        "output": "训练效果",
        "relation_type": "nonlinear",
        "mediators": ["批量大小", "优化器类型"],
        "input_signal": ["每次参数更新的步长大小"],
        "output_signal": ["损失下降速度与训练稳定性"],
    },
}

_RELATION_HINTS = (
    "定律", "法则", "定理", "公式", "原理", "规律", "方程", "效应", "机制",
    "影响", "决定", "关系", "映射", "函数关系", "求导", "变化率", "正相关",
    "负相关", "正比", "反比", "相互影响", "随",
)

_OPPOSITES = {
    "偶数": "奇数",
    "奇数": "偶数",
    "质数": "合数",
    "合数": "质数",
    "正数": "负数",
    "负数": "正数",
    "整数": "非整数",
    "实数": "虚数",
    "匀速运动": "变速运动",
    "平衡状态": "非平衡状态",
    "正外部性": "负外部性",
    "负外部性": "正外部性",
    "导体": "绝缘体",
    "绝缘体": "导体",
}

_LEAD_RE = re.compile(
    r"^(?:请|帮我|我想|我要|想要|需要)?(?:学习|学|了解|理解|掌握|认识|搞懂|弄懂|区分|解释|分析|拆解)?"
    r"\s*[「『\"“']?"
)
_QUESTION_PREFIX_RE = re.compile(
    r"^(?:什么是|什么叫做|什么叫|啥是|何谓|解释一下|解释|理解一下|如何理解|怎么理解)"
)
_QUESTION_SUFFIX_RE = re.compile(
    r"(?:是什么|是啥|什么意思|的含义是什么|的定义是什么|的定义|的含义|怎么理解|如何理解|怎么学|如何学习|"
    r"该怎么学|怎么用|如何应用|是什么东西)[？?。.!！\s]*$"
)
_BRACKET_RE = re.compile(r"^(.*?)[（(]([^（()）]+)[）)]\s*$")

_RELATION_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"^(.+?)(?:对|对于|给)(.+?)(?:的)?(?:影响|作用|效果|意义|效应)$"), "effect"),
    (re.compile(r"^(.+?)(?:与|和|跟)(.+?)(?:的)?(?:关系|联系|区别|对比|比较|差异)$"), "pair"),
    (re.compile(r"^(.+?)(?:随|随着)(.+?)(?:的)?(?:变化|改变)$"), "with"),
    (re.compile(r"^(.+?)(?:决定|影响|导致|引起|产生|改变)(.+)$"), "effect"),
    (re.compile(r"^(.+?)\s*(?:->|→|=>|—>)\s*(.+)$"), "arrow"),
]


def _clean_knowledge(knowledge: str) -> str:
    text = (knowledge or "").strip()
    text = _LEAD_RE.sub("", text, count=1).strip()
    text = text.strip("「」『』\"“”'‘’ ")
    previous = None
    while previous != text:
        previous = text
        text = _QUESTION_PREFIX_RE.sub("", text).strip()
        text = _QUESTION_SUFFIX_RE.sub("", text).strip()
    return text or (knowledge or "").strip()


def _split_concept_criteria(cleaned: str) -> tuple[str, str]:
    m = _BRACKET_RE.match(cleaned)
    if m:
        concept = m.group(1).strip() or cleaned
        criteria = m.group(2).strip()
        return concept, criteria
    # 「X 是指 / 指的是 / 是 Y」形式
    m2 = re.match(r"^(.{1,16}?)(?:是指|指的是|被定义为|定义为|就是|是)(.+)$", cleaned)
    if m2 and not any(k in cleaned for k in ("定律", "法则", "定理")):
        return m2.group(1).strip(), m2.group(2).strip()
    return cleaned, ""


def _looks_relation(cleaned: str, raw: str) -> bool:
    if any(hint in cleaned for hint in _RELATION_HINTS):
        return True
    # 「A与B的区别」也按联结模型（输入 A、输出 B 的对比）处理
    return bool(re.search(r"(?:与|和|跟).+(?:区别|关系|联系)", cleaned))


def _has_result_noun(word: str) -> bool:
    suffixes = (
        "效果", "速度", "程度", "结果", "状态", "大小", "变化", "值", "率", "量",
        "表现", "能力", "水平", "性能", "稳定性", "方向", "范围", "长度",
    )
    return word.endswith(suffixes)


def _relation_parts(cleaned: str, raw: str) -> tuple[str, str]:
    for pattern, kind in _RELATION_PATTERNS:
        m = pattern.match(cleaned)
        if not m:
            continue
        a, b = m.group(1).strip(" 的"), m.group(2).strip(" 的")
        if not a or not b:
            continue
        if kind == "effect":
            return a, b if _has_result_noun(b) else f"{b}表现"
        if kind == "pair":
            return a, b
        if kind == "with":
            return a, b if _has_result_noun(b) else f"{b}变化"
        return a, b
    return "", ""


def _relation_type_from_text(text: str) -> str:
    if any(k in text for k in ("不变", "恒定", "保持不变", "常量", "静止", "匀速")):
        return "constant"
    if "反比" in text or "倒数" in text:
        return "inverse"
    if "正比" in text:
        return "proportional"
    if any(k in text for k in ("非线性", "边际递减", "饱和", "先增后减", "先升后降")):
        return "nonlinear"
    if any(k in text for k in ("负相关", "反向", "减少", "下降", "抑制")):
        return "negative"
    if "线性" in text:
        return "linear"
    if any(k in text for k in ("正相关", "增加", "上升")):
        return "positive"
    return "positive"


def _negative_for(concept: str, criteria: str) -> str:
    if concept in _OPPOSITES:
        return _OPPOSITES[concept]
    if criteria:
        return f"不满足「{criteria[:16]}」的对象"
    return f"非{concept}"


def _signals(concept: str, criteria: str) -> list[str]:
    if criteria:
        parts = [p.strip() for p in re.split(r"[，,；;、]", criteria) if p.strip()]
        return [f"满足判据：{p}" for p in parts[:3]] or [f"满足判据：{criteria}"]
    return [f"具有「{concept}」概念内涵所要求的共同属性"]


def _discriminative_submodel(
    sid: str,
    role: str,
    name: str,
    concept: str,
    *,
    signals: list[str] | None = None,
    negative: str | None = None,
    contrast: list[str] | None = None,
    notes: str = "",
    materials_required: list[str] | None = None,
    mastery: dict[str, Any] | None = None,
) -> dict[str, Any]:
    neg = negative or _negative_for(concept, "")
    contrast_set = contrast or [neg]
    return {
        "id": sid,
        "role": role,
        "name": name,
        "model_type": "discriminative",
        "input_space": {
            "signal": signals or _signals(concept, ""),
            "notes": notes,
        },
        "output_space": {
            "concept": concept,
            "negative": [neg],
        },
        "mediators": [],
        "relation_type": None,
        "properties": [],
        "contrast_set": contrast_set,
        "materials_required": materials_required
        or ["upper", "lower", "positive", "negative", "contrast", "verify"],
        "mastery": mastery or {"level": 0, "evidence": []},
    }


def build_local_graph(
    knowledge: str,
    *,
    knowledge_class: str = "auto",
) -> dict[str, Any]:
    """按待学知识文本生成一张 R0–R7 合法的渐构靶图（本地确定性版本）。"""
    raw = (knowledge or "").strip()
    cleaned = _clean_knowledge(raw)
    concept, criteria = _split_concept_criteria(cleaned)
    concept = concept.strip() or cleaned or raw
    is_relation = (
        knowledge_class == "relation_with_context"
        or (knowledge_class == "auto" and _looks_relation(cleaned, raw))
    )

    lexicon = _LEXICON.get(cleaned) or _LEXICON.get(concept)
    if lexicon and knowledge_class != "concept_only":
        is_relation = True

    if not is_relation:
        signal = _signals(concept, criteria)
        negative = _negative_for(concept, criteria)
        contrast = [negative]
        if criteria:
            contrast.append(f"与{concept}相近但不满足判据的对象")
        sub = _discriminative_submodel(
            "sm1",
            "input_concept",
            concept,
            concept,
            signals=signal,
            negative=negative,
            contrast=contrast,
            notes=(f"判据：{criteria}" if criteria else "按概念内涵的共有属性做判别"),
        )
        return {
            "knowledge_class": "concept_only",
            "knowledge": raw,
            "submodels": [sub],
            "deps": [],
            "entry": ["sm1"],
            "exit": ["sm1"],
            "four_dim": {"origin": "inherit", "direction": "bottom_up", "agent": "ai", "reuse": None},
            "status": "draft",
            "source": "local",
        }

    # 联结模型：输入概念判别模型 + 输出概念判别模型 + 输入→输出联结模型
    if lexicon:
        inp = lexicon["input"]
        outp = lexicon["output"]
        rt = lexicon["relation_type"]
        mediators = list(lexicon.get("mediators") or [])
        inp_signal = list(lexicon.get("input_signal") or _signals(inp, ""))
        outp_signal = list(lexicon.get("output_signal") or _signals(outp, ""))
        relation_name = cleaned
    else:
        inp, outp = _relation_parts(cleaned, raw)
        if not inp or not outp:
            base = re.sub(
                r"(?:定律|法则|定理|公式|原理|规律|效应|机制|关系|模型)$", "", concept
            ) or concept
            inp = f"{base}的输入条件"
            outp = f"{base}的输出结果"
            inp_signal = [f"属于「{inp}」的具体条件"]
            outp_signal = [f"由「{base}」映射得到的输出结果"]
            mediators = []
            rt = _relation_type_from_text(cleaned)
            relation_name = f"{inp} → {outp}（{base}）"
        else:
            inp_signal = _signals(inp, "")
            outp_signal = _signals(outp, "")
            mediators = []
            rt = _relation_type_from_text(cleaned)
            relation_name = f"{inp} → {outp}"

    inp_neg = _negative_for(inp, "")
    outp_neg = _negative_for(outp, "")
    inp_sub = _discriminative_submodel(
        "sm1",
        "input_concept",
        inp,
        inp,
        signals=inp_signal,
        negative=inp_neg,
        notes=f"识别关系「{cleaned}」中的输入概念；与「{inp_neg}」划清边界",
    )
    out_sub = _discriminative_submodel(
        "sm2",
        "output_concept",
        outp,
        outp,
        signals=outp_signal,
        negative=outp_neg,
        notes=f"识别关系「{cleaned}」中的输出概念；与「{outp_neg}」划清边界",
    )
    rel_sub = {
        "id": "sm3",
        "role": "relation",
        "name": relation_name,
        "model_type": "associative",
        "input_space": {"signal": [inp], "notes": f"输入概念：{inp}"},
        "output_space": {"concept": outp, "negative": []},
        "mediators": mediators,
        "relation_type": rt,
        "properties": [],
        "contrast_set": [],
        "materials_required": ["upper", "lower", "factor", "relation", "contrast", "verify"],
        "mastery": {"level": 0, "evidence": []},
    }
    return {
        "knowledge_class": "relation_with_context",
        "knowledge": raw,
        "submodels": [inp_sub, out_sub, rel_sub],
        "deps": [
            {"from": "sm1", "to": "sm3", "kind": "required"},
            {"from": "sm2", "to": "sm3", "kind": "required"},
        ],
        "entry": ["sm1", "sm2"],
        "exit": ["sm3"],
        "four_dim": {"origin": "inherit", "direction": "bottom_up", "agent": "ai", "reuse": None},
        "status": "draft",
        "source": "local",
    }
