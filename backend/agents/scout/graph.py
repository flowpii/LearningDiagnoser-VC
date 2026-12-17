# backend/agents/scout/graph.py
# Scout：从学习材料中抽取「待学知识」候选（知识/信息 + 判别模型/联结模型预判）。
# 流程：结构化 LLM 抽取 → 规范化（去重/限量/合法枚举）→ 失败或为空时启发式兜底（零 Token）。

from __future__ import annotations

import re
from typing import Any, Literal

from pydantic import BaseModel, Field

from backend.agents.scout.prompts import SYSTEM_PROMPT, build_user_prompt
from backend.core.exceptions import InvalidInputError
from backend.core.llm_factory import get_structured_llm, is_local_llm_mode
from backend.core.logger import get_logger

logger = get_logger(__name__)

MAX_CANDIDATES = 8
MIN_MATERIAL_CHARS = 10


class CandidateItem(BaseModel):
    knowledge: str = Field(..., description="简洁的待学知识名称")
    kind: Literal["knowledge", "information"] = Field("knowledge")
    model_hint: Literal["concept_only", "relation_with_context"] = Field(
        "relation_with_context"
    )
    reason: str = Field("", description="为什么是知识/信息与该模型类型")
    evidence: str = Field("", description="材料原文摘句")


class CandidateList(BaseModel):
    candidates: list[CandidateItem] = Field(default_factory=list)


_RELATION_HINTS = (
    "定律", "法则", "定理", "公式", "原理", "规律", "方程", "函数关系",
    "效应", "机制", "模型", "映射", "关系", "决定", "影响", "随", "越",
    "正比", "反比", "正相关", "负相关", "等于", "求解", "计算", "求导",
)

_MD_HEADING_RE = re.compile(r"^\s{0,3}(#{1,3})\s+(.+?)\s*#*\s*$")
_CN_HEADING_RE = re.compile(
    r"^\s*(第[一二三四五六七八九十百千0-9]+[章节讲单元部分篇]\s*.*|"
    r"[一二三四五六七八九十]+、\s*.+|[0-9]+\.[0-9]*\s*[^\d\s].{1,30})$"
)
_DEF_PATTERNS = (
    re.compile(r"^([\u4e00-\u9fa5A-Za-z0-9·]{2,14})(?:是指|指的是|称为|叫做|定义为|是)(.{6,})"),
    re.compile(r"^(.{2,24}?)(?:被称为|称为|叫做|叫作)([\u4e00-\u9fa5A-Za-z0-9·]{2,14})"),
    re.compile(r"^([\u4e00-\u9fa5A-Za-z0-9·]{2,14})(定律|法则|定理|公式|原理|效应|关系|性质)"),
)
_LEAD_NOISE_RE = re.compile(
    r"^(?:"
    r"第[一二三四五六七八九十百千0-9]+(?:章|节|讲|单元|部分|篇)\s*[、.．:：]?\s*"  # 第一章 / 第 3 节 / 第二单元
    r"|[一二三四五六七八九十]+[、.．]\s*"  # 一、 / 二.
    r"|[0-9]+[.．、)]\s*"  # 1. / 2、 / 3)
    r"|[\s()（）【】\[\]:：,，、]+"  # 空白与括号标点
    r")+"
)
_PUNCT_TAIL_RE = re.compile(r"[\s。.；;：:，,、!！?？\"'“”‘’]+$")
_WORD_CHAR_RE = re.compile(r"[\u4e00-\u9fa5A-Za-z0-9]")


def _clean_name(name: str) -> str:
    s = _LEAD_NOISE_RE.sub("", str(name or "").strip())
    s = _PUNCT_TAIL_RE.sub("", s)
    return s[:24].strip()


def _is_natural_boundary(text: str, idx: int) -> bool:
    """位置 idx 是否为词的自然边界（超出首尾或不是汉字/字母/数字）。"""
    if idx < 0 or idx >= len(text):
        return True
    return _WORD_CHAR_RE.match(text[idx]) is None


def _is_truncated_inside_term(name: str, material_text: str) -> bool:
    """候选名是原文更长术语内部的截断片段时返回 True（零 Token 校验）。

    例：材料讲「一元一次方程」，候选写成「次方程」——它在原文中的每次出现都被汉字/
    字母数字包住（左右都非自然边界），判定为截断/改名片段；而「一元一次方程」「导数」
    （原文「导数是…」行首出现）至少有自然边界侧，不判定。名字不是材料子串时不判定。
    """
    if not name or len(name) < 2 or not material_text:
        return False
    if not all(_WORD_CHAR_RE.match(ch) for ch in name):
        return False
    if name not in material_text:
        return False
    start = 0
    while True:
        i = material_text.find(name, start)
        if i < 0:
            break
        j = i + len(name)
        if _is_natural_boundary(material_text, i - 1) or _is_natural_boundary(material_text, j):
            return False
        start = i + 1
    return True


def _guess_model_hint(name: str, context: str = "") -> str:
    blob = f"{name} {context[:80]}"
    if any(h in blob for h in _RELATION_HINTS):
        return "relation_with_context"
    return "concept_only"


def _normalize_candidates(
    raw_items: list[dict[str, Any]],
    *,
    max_candidates: int = MAX_CANDIDATES,
    source: str = "llm",
    material_text: str = "",
    dropped: list[str] | None = None,
) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    seen: set[str] = set()
    for item in raw_items or []:
        if not isinstance(item, dict):
            continue
        name = _clean_name(item.get("knowledge") or item.get("name") or "")
        if not name or name in seen:
            continue
        if source == "llm" and _is_truncated_inside_term(name, material_text):
            logger.info("scout.drop_truncated_fragment", name=name)
            if dropped is not None:
                dropped.append(name)
            continue
        kind = str(item.get("kind") or "knowledge").lower()
        if kind not in ("knowledge", "information"):
            kind = "knowledge"
        hint = str(item.get("model_hint") or "").lower()
        if hint not in ("concept_only", "relation_with_context"):
            hint = _guess_model_hint(name, str(item.get("evidence") or ""))
        if kind == "information":
            hint = "concept_only"
        seen.add(name)
        idx = len(out) + 1
        out.append(
            {
                "id": f"c{idx}",
                "knowledge": name,
                "kind": kind,
                "model_hint": hint,
                "reason": str(item.get("reason") or "").strip()[:200],
                "evidence": str(item.get("evidence") or "").strip()[:160],
                "selected": kind == "knowledge",
                "source": source,
            }
        )
        if len(out) >= max_candidates:
            break
    return out


def heuristic_candidates(text: str, *, max_candidates: int = MAX_CANDIDATES) -> list[dict[str, Any]]:
    """零 Token 启发式兜底：从标题/编号行/定义句里找候选待学知识。"""
    lines = [ln.strip() for ln in str(text or "").replace("\r\n", "\n").split("\n")]
    found: list[dict[str, Any]] = []
    for ln in lines:
        if not ln or len(ln) > 120 or len(found) >= max_candidates:
            continue
        m = _MD_HEADING_RE.match(ln)
        if m:
            title = _clean_name(m.group(2))
            if title and len(title) >= 2:
                found.append(
                    {
                        "knowledge": title,
                        "kind": "knowledge",
                        "model_hint": _guess_model_hint(title, ln),
                        "reason": "材料章节标题，通常是可建构模型的待学知识",
                        "evidence": ln[:80],
                    }
                )
            continue
        m = _CN_HEADING_RE.match(ln)
        if m and len(ln) <= 40:
            title = _clean_name(ln)
            if title and len(title) >= 2:
                found.append(
                    {
                        "knowledge": title,
                        "kind": "knowledge",
                        "model_hint": _guess_model_hint(title, ln),
                        "reason": "材料章节/编号标题，提示一个待学知识",
                        "evidence": ln[:80],
                    }
                )
            continue
        for pat in _DEF_PATTERNS:
            dm = pat.match(ln)
            if not dm:
                continue
            if pat is _DEF_PATTERNS[1]:
                name = _clean_name(dm.group(2))
            else:
                name = _clean_name(dm.group(1))
            if name and len(name) >= 2:
                found.append(
                    {
                        "knowledge": name,
                        "kind": "knowledge",
                        "model_hint": _guess_model_hint(name, ln),
                        "reason": "材料中的定义/规律句式，可按模型形式表达",
                        "evidence": ln[:80],
                    }
                )
            break
    normalized = _normalize_candidates(found, max_candidates=max_candidates, source="fallback")
    if normalized:
        return normalized
    # 最后兜底：用首个非空短句/前 16 字作为候选
    for ln in lines:
        if len(ln) >= 4:
            name = _clean_name(ln[:16])
            if len(name) >= 2:
                return _normalize_candidates(
                    [
                        {
                            "knowledge": name,
                            "kind": "knowledge",
                            "model_hint": _guess_model_hint(name, ln),
                            "reason": "材料核心主题（启发式兜底，可修改）",
                            "evidence": ln[:80],
                        }
                    ],
                    max_candidates=max_candidates,
                    source="fallback",
                )
    return []


# 信息性章节标题：按《学习观》区分「信息（记住即可）」与「知识（可建构模型）」。
_INFO_HEADING_WORDS = (
    "简介", "背景", "历史", "目录", "参考文献", "附录", "数据", "统计",
    "新闻", "前言", "序言", "致谢", "大事记", "年表", "注释",
)
_INFO_LINE_HINTS = (
    "据统计", "数据显示", "据报道", "发生于", "成立于", "位于", "发布于",
)
# 结构性标题（不是待学知识本体，也不属于信息）
_SKIP_HEADING_WORDS = (
    "对比例组", "验证材料", "验证题", "练习题", "练习", "习题", "思考题",
    "总结", "小结", "作业", "测试", "答案", "参考答案", "学习目标", "导读",
)


def _is_information_title(title: str) -> bool:
    return any(w in title for w in _INFO_HEADING_WORDS)


def _is_skip_title(title: str) -> bool:
    return any(w in title for w in _SKIP_HEADING_WORDS)


def local_candidates(text: str, *, max_candidates: int = MAX_CANDIDATES) -> list[dict[str, Any]]:
    """本地确定性候选抽取：章节标题 + 定义句，并区分知识/信息（不调用大模型）。

    信息性章节（背景/历史/数据/参考文献等）标记为 kind=information 且默认不勾选；
    知识性标题/定义句标记为 knowledge。正文处于信息章节内时不再抽取定义句。
    """
    lines = [ln.strip() for ln in str(text or "").replace("\r\n", "\n").split("\n")]
    found: list[dict[str, Any]] = []
    in_info = False

    def _add(title: str, ln: str, *, info: bool, reason: str) -> None:
        if not title or len(title) < 2 or len(found) >= max_candidates:
            return
        found.append(
            {
                "knowledge": title,
                "kind": "information" if info else "knowledge",
                "model_hint": "concept_only" if info else _guess_model_hint(title, ln),
                "reason": reason,
                "evidence": ln[:80],
            }
        )

    for ln in lines:
        if not ln or len(ln) > 120:
            continue
        m = _MD_HEADING_RE.match(ln)
        if m:
            title = _clean_name(m.group(2))
            raw_title = str(m.group(2) or "")
            in_info = _is_information_title(title)
            if _is_skip_title(raw_title) or _is_skip_title(title):
                in_info = False
                continue
            _add(
                title,
                ln,
                info=in_info,
                reason=(
                    "信息性章节：按《学习观》只需记忆，不进入渐构靶图"
                    if in_info
                    else "材料章节标题，通常是可建构模型的待学知识"
                ),
            )
            continue
        m = _CN_HEADING_RE.match(ln)
        if m and len(ln) <= 40:
            title = _clean_name(ln)
            in_info = _is_information_title(title)
            if _is_skip_title(title):
                in_info = False
                continue
            _add(
                title,
                ln,
                info=in_info,
                reason=(
                    "信息性章节：按《学习观》只需记忆，不进入渐构靶图"
                    if in_info
                    else "材料章节/编号标题，提示一个待学知识"
                ),
            )
            continue
        if in_info:
            continue
        if any(h in ln for h in _INFO_LINE_HINTS) and len(ln) <= 60:
            _add(
                _clean_name(ln[:16]),
                ln,
                info=True,
                reason="信息性陈述（事实/数据），只需记忆",
            )
            continue
        for pat in _DEF_PATTERNS:
            dm = pat.match(ln)
            if not dm:
                continue
            name = _clean_name(dm.group(2) if pat is _DEF_PATTERNS[1] else dm.group(1))
            _add(name, ln, info=False, reason="材料中的定义/规律句式，可按模型形式表达")
            break

    if not any(item["kind"] == "knowledge" for item in found):
        # 最后兜底：用首个非空短句/前 16 字作为知识候选（可修改）
        for ln in lines:
            if len(ln) >= 4:
                found.append(
                    {
                        "knowledge": _clean_name(ln[:16]),
                        "kind": "knowledge",
                        "model_hint": _guess_model_hint(_clean_name(ln[:16]), ln),
                        "reason": "材料核心主题（本地规则抽取，可修改）",
                        "evidence": ln[:80],
                    }
                )
                break

    return _normalize_candidates(found, max_candidates=max_candidates, source="local")


async def _llm_candidates(
    material: dict[str, Any], llm: Any, max_candidates: int
) -> tuple[list[dict[str, Any]], list[str]]:
    if llm is None:
        llm = get_structured_llm("scout", CandidateList)
    prompt = build_user_prompt(material, max_candidates=max_candidates)
    out = await llm.ainvoke(
        [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ]
    )
    if isinstance(out, CandidateList):
        data = [c.model_dump() for c in out.candidates]
    elif isinstance(out, dict):
        items = out.get("candidates") or []
        data = [c.model_dump() if hasattr(c, "model_dump") else c for c in items]
    elif hasattr(out, "model_dump"):
        dumped = out.model_dump()
        items = dumped.get("candidates") or []
        data = [c.model_dump() if hasattr(c, "model_dump") else c for c in items]
    elif hasattr(out, "content"):
        # 兼容普通 LLM 返回 JSON 字符串
        raw = str(out.content)
        m = re.search(r"\{.*\}", raw, re.S)
        data = []
        if m:
            import json

            try:
                parsed = json.loads(m.group(0))
                data = parsed.get("candidates") or []
            except json.JSONDecodeError:
                data = []
    else:
        data = []
    dropped: list[str] = []
    normalized = _normalize_candidates(
        data,
        max_candidates=max_candidates,
        source="llm",
        material_text=str(material.get("text") or ""),
        dropped=dropped,
    )
    return normalized, dropped


async def extract_candidates(
    material: dict[str, Any] | str,
    *,
    llm: Any = None,
    max_candidates: int = MAX_CANDIDATES,
) -> dict[str, Any]:
    """从材料抽取待学知识候选；LLM 失败/为空时回落启发式兜底（不抛错、不阻断对话）。"""
    if isinstance(material, str):
        material = {"title": "粘贴文本", "kind": "paste", "text": material}
    if not isinstance(material, dict):
        raise InvalidInputError("material 必须是材料字典或文本", agent_type="scout")
    text = str(material.get("text") or "").strip()
    if len(text) < MIN_MATERIAL_CHARS:
        raise InvalidInputError("材料正文太短，无法分析待学知识", agent_type="scout")

    # 本地确定性模式：不访问外部大模型，仍区分知识/信息并给出候选。
    if llm is None and is_local_llm_mode():
        candidates = local_candidates(text, max_candidates=max_candidates)
        if not candidates:
            raise InvalidInputError(
                "未能从材料中识别出待学知识，请粘贴更完整的正文或换个标题重试",
                agent_type="scout",
            )
        return {
            "candidates": candidates,
            "count": len(candidates),
            "status": "ok",
            "warnings": [],
            "material_title": str(material.get("title") or ""),
            "source": "local",
        }

    status = "ok"
    warnings: list[str] = []
    candidates: list[dict[str, Any]] = []
    try:
        candidates, dropped = await _llm_candidates(material, llm, max_candidates)
        if not candidates:
            raise ValueError("LLM 未返回候选")
        if dropped:
            warnings.append(
                f"已剔除 {len(dropped)} 条与原文术语不符的候选（疑似截断/改名）："
                f"{'、'.join(dropped[:3])}，请以材料原文术语为准。"
            )
    except Exception as e:  # noqa: BLE001 - 抽取失败回落启发式
        logger.warning("scout.llm_failed", error=str(e), fallback="heuristic")
        status = "fallback"
        warnings.append("材料分析模型暂不可用，已用启发式规则提取候选待学知识，可在对话中修改。")
        candidates = heuristic_candidates(text, max_candidates=max_candidates)

    if not candidates:
        raise InvalidInputError(
            "未能从材料中识别出待学知识，请粘贴更完整的正文或换个标题重试",
            agent_type="scout",
        )
    return {
        "candidates": candidates,
        "count": len(candidates),
        "status": status,
        "warnings": warnings,
        "material_title": str(material.get("title") or ""),
    }
