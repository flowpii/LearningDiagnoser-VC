# backend/core/material_parser.py
# 学习材料接入（《学习观》第 34 章「描述知识」前置）：
#   支持 md / pdf / 纯文本 / 粘贴文本 / 书籍教材片段；
#   统一规整为 {title, kind, chars, truncated, sections, text, preview, warnings}。
#   只做解析与裁剪，不触碰模型与数据库（零 Token、可离线测试）。

from __future__ import annotations

import io
import os
import re
import zipfile
from html.parser import HTMLParser
from typing import Any
from xml.etree import ElementTree

from backend.core.exceptions import InvalidInputError

# 送给模型的最大字符数（超长书籍/教材按顺序截断，并提示可分段导入）
MAX_MATERIAL_CHARS = 30000
# 单文件上传大小上限（15 MB，教材 PDF 足够）
MAX_UPLOAD_BYTES = 15 * 1024 * 1024

_ALLOWED_EXTS = {".md", ".markdown", ".txt", ".text", ".pdf", ".docx", ".epub"}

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
        if kind in ("text", "pdf", "paste", "docx", "epub") and _CN_HEADING_RE.match(line):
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


def _parse_docx(data: bytes) -> tuple[str, list[str]]:
    """解析 Word .docx（Office Open XML）：提取段落与换行文本，零外部依赖。"""
    warnings: list[str] = []
    try:
        zf = zipfile.ZipFile(io.BytesIO(data))
    except Exception as e:  # noqa: BLE001
        raise InvalidInputError(f"Word 文件无法打开：{e}", agent_type="material_parser") from e
    with zf:
        try:
            xml_bytes = zf.read("word/document.xml")
        except KeyError as e:
            raise InvalidInputError(
                "Word 文件缺少 word/document.xml，可能不是有效的 .docx", agent_type="material_parser"
            ) from e
    try:
        root = ElementTree.fromstring(xml_bytes)
    except ElementTree.ParseError as e:
        raise InvalidInputError(f"Word 文档 XML 解析失败：{e}", agent_type="material_parser") from e
    ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    paragraphs: list[str] = []
    for p in root.iter(f"{ns}p"):
        parts: list[str] = []
        for node in p.iter():
            if node.tag == f"{ns}t" and node.text:
                parts.append(node.text)
            elif node.tag == f"{ns}tab":
                parts.append("\t")
            elif node.tag == f"{ns}br":
                parts.append("\n")
        line = "".join(parts).strip()
        if line:
            paragraphs.append(line)
    text = "\n".join(paragraphs)
    if len(text.strip()) < 20:
        warnings.append("Word 文档中可提取文本很少，请确认正文是否为图片或已粘贴完整内容。")
    return text, warnings


class _HtmlTextParser(HTMLParser):
    """从 EPUB 的 XHTML 中提取正文文本（跳过脚本/样式）。"""

    _BLOCK_TAGS = {
        "p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6",
        "section", "article", "blockquote", "pre", "table",
    }

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag: str, attrs: Any) -> None:  # noqa: ANN401
        tag = tag.lower()
        if tag in ("script", "style"):
            self._skip += 1
        elif tag in self._BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in ("script", "style") and self._skip:
            self._skip -= 1
        elif tag in self._BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if not self._skip:
            self.parts.append(data)

    def text(self) -> str:
        return "".join(self.parts)


def _epub_spine_files(zf: zipfile.ZipFile, names: list[str]) -> list[str]:
    """按 container.xml → OPF manifest/spine 解析 EPUB 章节阅读顺序；失败则回退文件名顺序。"""
    import posixpath

    name_set = set(names)
    html_files = sorted(
        n for n in names if n.lower().endswith((".xhtml", ".html", ".htm"))
    )
    ordered: list[str] = []

    def _add(path: str) -> None:
        if path in name_set and path not in ordered and path.lower().endswith((".xhtml", ".html", ".htm")):
            ordered.append(path)

    rootfiles: list[str] = []
    if "META-INF/container.xml" in name_set:
        try:
            container = ElementTree.fromstring(zf.read("META-INF/container.xml"))
            for node in container.iter():
                if node.tag.endswith("rootfile"):
                    fp = node.attrib.get("full-path")
                    if fp and fp in name_set:
                        rootfiles.append(fp)
        except ElementTree.ParseError:
            pass

    for rf in rootfiles:
        low = rf.lower()
        if low.endswith((".xhtml", ".html", ".htm")):
            _add(rf)
            continue
        if not low.endswith(".opf"):
            continue
        try:
            opf = ElementTree.fromstring(zf.read(rf))
        except ElementTree.ParseError:
            continue
        base = posixpath.dirname(rf)
        manifest: dict[str, str] = {}
        spine: list[str] = []
        for node in opf.iter():
            tag = node.tag.rsplit("}", 1)[-1]
            if tag == "item":
                item_id = node.attrib.get("id")
                href = node.attrib.get("href")
                if item_id and href:
                    manifest[item_id] = href
            elif tag == "itemref":
                idref = node.attrib.get("idref")
                if idref:
                    spine.append(idref)
        for idref in spine:
            href = manifest.get(idref)
            if not href:
                continue
            path = posixpath.normpath(posixpath.join(base, href)) if base else posixpath.normpath(href)
            _add(path)

    # 未在 spine 中列出的 HTML 章节也按文件名顺序补入（如直接指向 XHTML 的容器）。
    for path in html_files:
        _add(path)
    return ordered


def _parse_epub(data: bytes) -> tuple[str, list[str]]:
    """解析 EPUB 电子书：按 container.xml → OPF spine 顺序拼接 XHTML 正文。"""
    warnings: list[str] = []
    try:
        zf = zipfile.ZipFile(io.BytesIO(data))
    except Exception as e:  # noqa: BLE001
        raise InvalidInputError(f"EPUB 文件无法打开：{e}", agent_type="material_parser") from e
    chapters: list[str] = []
    with zf:
        names = zf.namelist()
        files = _epub_spine_files(zf, names)
        if not files:
            raise InvalidInputError(
                "EPUB 中没有可读取的章节文件", agent_type="material_parser"
            )
        for path in files:
            try:
                raw_html = zf.read(path).decode("utf-8", errors="ignore")
            except Exception:  # noqa: BLE001 - 单章读取失败继续其他章节
                continue
            parser = _HtmlTextParser()
            try:
                parser.feed(raw_html)
                parser.close()
                chapter = _clean_text(parser.text())
            except Exception:  # noqa: BLE001
                continue
            if chapter:
                chapters.append(chapter)
    text = "\n\n".join(chapters)
    if len(text.strip()) < 20:
        warnings.append("EPUB 中可提取文本很少，可能是图片型电子书，建议改用文字版或粘贴正文。")
    return text, warnings


def parse_material_bytes(filename: str, data: bytes) -> dict[str, Any]:
    """按扩展名解析上传文件（.md / .markdown / .txt / .pdf / .docx / .epub）。"""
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
            f"暂不支持的文件类型：{ext or '(无扩展名)'}；支持 .md / .pdf / .txt / .docx / .epub 或直接粘贴文本",
            agent_type="material_parser",
        )
    warnings: list[str] = []
    if ext == ".pdf":
        raw, warnings = _parse_pdf(data)
        kind = "pdf"
    elif ext == ".docx":
        raw, warnings = _parse_docx(data)
        kind = "docx"
    elif ext == ".epub":
        raw, warnings = _parse_epub(data)
        kind = "epub"
    else:
        raw, warnings = _decode_bytes(data)
        kind = "markdown" if ext in (".md", ".markdown") else "text"
    return parse_material_text(
        raw, title=name, filename=name, kind=kind, warnings=warnings
    )
