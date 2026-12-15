# backend/core/knowledge.py
# 知识点清洗：从用户口语（如「我想学求导法则」）中提取待学知识点本体（纯函数，无 IO）。

import re

# 请求前缀（长前缀在前，避免「我想学习」只去掉「我想学」后残留「习」）
_REQUEST_PREFIXES: tuple[str, ...] = (
    "我想学习一下", "我想了解一下", "我想学习", "我想学一下", "我想学",
    "我要学习一下", "我要学习", "我要学",
    "想学习一下", "想学习", "想学一下", "想学",
    "帮我学习一下", "帮我学习", "帮我学一下", "帮我学",
    "请帮我学习一下", "请帮我学习", "请帮我学一下", "请帮我学",
    "请教我一下", "请教我", "教我",
    "请讲解一下", "请讲解", "讲解一下", "讲解",
    "请介绍一下", "介绍一下",
    "我想知道", "想知道", "请告诉我", "告诉我",
    "请问", "关于",
    "怎么学", "如何学", "怎样学",
)

_TRAILING_PUNCT_RE = re.compile(r"[\s。！？!?~～,，.、;；:：]+$")
_QUOTE_PAIRS: tuple[tuple[str, str], ...] = (
    ("「", "」"),
    ("『", "』"),
    ("“", "”"),
    ('"', '"'),
    ("'", "'"),
    ("《", "》"),
    ("【", "】"),
)


def _strip_quotes(text: str) -> str:
    """去掉整句外层成对引号（只剥一层）。"""
    for left, right in _QUOTE_PAIRS:
        if len(text) >= 2 and text.startswith(left) and text.endswith(right):
            return text[len(left):-len(right)].strip()
    return text


def extract_knowledge(message: str) -> str:
    """从用户消息中提取知识点本体。

    规则：去首尾空白与句尾标点 → 去外层引号 → 去请求前缀（只剥一层，避免误伤
    「学习观」这类本体）→ 去前缀后的「一下」→ 再去句尾标点与引号。
    若清洗后为空（如用户只说了「我想学」），回退为原始 strip 结果，保证非空。
    """
    original = message.strip() if isinstance(message, str) else ""
    if not original:
        return ""

    text = _TRAILING_PUNCT_RE.sub("", original)
    text = _strip_quotes(text)

    for prefix in _REQUEST_PREFIXES:
        if text.startswith(prefix):
            candidate = text[len(prefix):].strip()
            if candidate.startswith("一下") and len(candidate) > 2:
                candidate = candidate[2:].strip()
            text = _strip_quotes(candidate)
            break

    text = _TRAILING_PUNCT_RE.sub("", text).strip()
    return text or original
