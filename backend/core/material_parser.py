# backend/core/material_parser.py
# 学习材料接入（《学习观》第 34 章「描述知识」前置）：
#   支持 md / pdf / 纯文本 / 粘贴文本 / 书籍教材片段；
#   统一规整为 {title, kind, chars, truncated, sections, text, preview, warnings}。
#   只做解析与裁剪，不触碰模型与数据库（零 Token、可离线测试）。

from __future__ import annotations

import os
import re
from typing import Any

from backend.core.exceptions import InvalidInputError

# 送给模型的最大字符数（超长书籍/教材按顺序截断，并提示可分段导入）
MAX_MATERIAL_CHARS = 30000
# 单文件上传大小上限（15 MB，教材 PDF 足够）
MAX_UPLOAD_BYTES = 15 * 1024 * 1024

_ALLOWED_EXTS = {".md", ".markdown", ".txt", ".text", ".pdf"}

_MD_HEADING_RE = re.compile(r"^\s{0,3}(#{1,4})\s+(.+?)\s*#*\s*$", re.M)
_CN_HEADING_RE = re.compile(
    r"^\s*(第[一二三四五六七八九十百千0-9]+[章节讲单元部分篇]|"
    r"[一二三四五六七八九十]+、|[0-9]+(\.[0-9]+)*[、.]?\s+\S)"
)


def _clean_text(text: str) -> str:
    """规整换行、去掉 NUL 与行尾空白，压缩连续空行。"""
    s = str(text or "").replace("\r\n", "\n").replace("\r", "\n").replace("\x00", "")
    lines = [ln.rstrip() for ln in s.split("\n")]
    out: list[str] = []
    blank = 0
    for ln in lines:
        if not ln.strip():
            blank += 1
            if blank > 2:
                continue
        else:
            blank = 0
        out.append(ln)
    return "\n".join(out).strip()


def extract_sections(text: str, kind: str = "text", limit: int = 16) -> list[dict[str, Any]]:
    """抽取材料中的章节/小节标题（用于材料卡预览，也作为候选知识兜底切分的依据）。"""
    sections: list[dict[str, Any]] = []
    lines = text.split("\n")
    heading_idx: list[tuple[int, str]] = []
    for i, line in enumerate(lines):
        stripped = line.strip()
        if not stripped or len(stripped) > 80:
            continue
        m = _MD_HEADING_RE.match(line)
        if m:
            title = m.group(2).strip()
            if title and len(title) <= 60:
                heading_idx.append((i, title))
            continue
        if kind in ("text", "pdf", "paste") and _CN_HEADING_RE.match(line):
            title = stripped
            if len(title) <= 60:
                heading_idx.append((i, title))
    for n, (idx, title) in enumerate(heading_idx[:limit]):
        end = heading_idx[n + 1][0] if n + 1 < len(heading_idx) else len(lines)
        chunk = "\n".join(lines[idx + 1 : end]).strip()
        sections.append({"title": title[:60], "chars": len(chunk)})
    return sections


def parse_material_text(
    raw: str,
    *,
    title: str = "",
    kind: str = "paste",
    filename: str = "",
    warnings: list[str] | None = None,
) -> dict[str, Any]:
    """解析粘贴文本/已解码文本，返回统一材料结构（text 截断至 MAX_MATERIAL_CHARS）。"""
    text = _clean_text(raw)
    if not text:
        raise InvalidInputError("材料内容为空，请粘贴文本或上传有效文件", agent_type="material_parser")
    full_chars = len(text)
    truncated = full_chars > MAX_MATERIAL_CHARS
    stored = text[:MAX_MATERIAL_CHARS]
    warn = list(warnings or [])
    if truncated:
        warn.append(
            f"材料共 {full_chars} 字，已截取前 {MAX_MATERIAL_CHARS} 字送模型分析；可分段导入其余章节。"
        )
    if kind == "markdown" or _MD_HEADING_RE.search(text[:2000]):
        detected = "markdown"
    else:
        detected = kind
    sections = extract_sections(stored, detected)
    return {
        "title": (title or filename or "未命名材料").strip()[:120],
        "filename": filename or "",
        "kind": detected,
        "chars": full_chars,
        "stored_chars": len(stored),
        "truncated": truncated,
        "sections": sections,
        "text": stored,
        "preview": stored[:260],
        "warnings": warn,
    }


def _decode_bytes(data: bytes) -> tuple[str, list[str]]:
    warnings: list[str] = []
    for enc in ("utf-8-sig", "utf-8", "gb18030"):
        try:
            return data.decode(enc), warnings
        except UnicodeDecodeError:
            continue
    warnings.append("文件编码无法自动识别，已按 UTF-8 忽略非法字节解码。")
    return data.decode("utf-8", errors="ignore"), warnings


def _parse_pdf(data: bytes) -> tuple[str, list[str]]:
    warnings: list[str] = []
    try:
        import fitz  # PyMuPDF
    except Exception as e:  # noqa: BLE001
        raise InvalidInputError("未安装 PDF 解析依赖 PyMuPDF，无法解析 PDF", agent_type="material_parser") from e
    try:
        doc = fitz.open(stream=data, filetype="pdf")
    except Exception as e:  # noqa: BLE001
        raise InvalidInputError(f"PDF 文件无法打开：{e}", agent_type="material_parser") from e
    try:
        if getattr(doc, "needs_pass", False):
            raise InvalidInputError("PDF 已加密，无法读取，请先解密或粘贴文本", agent_type="material_parser")
        pages: list[str] = []
        for page in doc:
            pages.append(page.get_text("text") or "")
        text = "\n".join(pages)
    finally:
        doc.close()
    if len(text.strip()) < 20:
        warnings.append("PDF 中几乎没有可提取文本（可能是扫描件/图片），建议改用粘贴文本或文字版 PDF。")
    return text, warnings


def parse_material_bytes(filename: str, data: bytes) -> dict[str, Any]:
    """按扩展名解析上传文件（.md / .markdown / .txt / .pdf）。"""
    name = os.path.basename(str(filename or "")).strip()
    if not name:
        raise InvalidInputError("缺少文件名", agent_type="material_parser")
    if not data:
        raise InvalidInputError("文件内容为空", agent_type="material_parser")
    if len(data) > MAX_UPLOAD_BYTES:
        raise InvalidInputError(
            f"文件过大（>{MAX_UPLOAD_BYTES // (1024 * 1024)}MB），请拆分后上传或直接粘贴文本",
            agent_type="material_parser",
        )
    ext = os.path.splitext(name)[1].lower()
    if ext not in _ALLOWED_EXTS:
        raise InvalidInputError(
            f"暂不支持的文件类型：{ext or '(无扩展名)'}；支持 .md / .pdf / .txt 或直接粘贴文本",
            agent_type="material_parser",
        )
    warnings: list[str] = []
    if ext == ".pdf":
        raw, warnings = _parse_pdf(data)
        kind = "pdf"
    else:
        raw, warnings = _decode_bytes(data)
        kind = "markdown" if ext in (".md", ".markdown") else "text"
    return parse_material_text(
        raw, title=name, filename=name, kind=kind, warnings=warnings
    )
