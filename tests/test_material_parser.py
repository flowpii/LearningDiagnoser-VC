# tests/test_material_parser.py
# 学习材料解析（md / pdf / 纯文本 / 粘贴）：规整、章节抽取、截断与非法输入。
import pytest

from backend.core.exceptions import InvalidInputError
from backend.core.material_parser import (
    MAX_MATERIAL_CHARS,
    extract_sections,
    parse_material_bytes,
    parse_material_text,
)


def test_parse_markdown_text_detects_sections():
    raw = "# 导数\n导数描述瞬时变化率。\n\n## 求导法则\n导数的和差积商运算法则。\n\n## 验证\n练习题。"
    m = parse_material_text(raw, title="讲义.md", kind="markdown")
    assert m["title"] == "讲义.md"
    assert m["kind"] == "markdown"
    assert m["chars"] == len(raw.strip())
    assert m["truncated"] is False
    titles = [s["title"] for s in m["sections"]]
    assert titles == ["导数", "求导法则", "验证"]
    assert "导数描述瞬时变化率" in m["text"]
    assert m["preview"].startswith("# 导数")


def test_parse_pasted_text_auto_detects_markdown_and_chinese_headings():
    pasted = "# 牛顿第一定律\n合外力为零时速度不变。\n"
    m = parse_material_text(pasted, kind="paste")
    assert m["kind"] == "markdown"
    assert m["sections"][0]["title"] == "牛顿第一定律"

    cn = "第一章 函数\n函数是一种对应关系。\n第二章 极限\n极限描述趋近过程。"
    m2 = parse_material_text(cn, kind="text", title="数学教材")
    assert [s["title"] for s in m2["sections"]] == ["第一章 函数", "第二章 极限"]


def test_parse_material_text_truncates_long_book_and_warns():
    long_text = "知识" * (MAX_MATERIAL_CHARS // 2 + 100)
    m = parse_material_text(long_text, title="长教材")
    assert m["chars"] == len(long_text)
    assert m["truncated"] is True
    assert m["stored_chars"] == MAX_MATERIAL_CHARS
    assert len(m["text"]) == MAX_MATERIAL_CHARS
    assert any("截取" in w for w in m["warnings"])


def test_parse_material_text_rejects_empty():
    with pytest.raises(InvalidInputError):
        parse_material_text("   \n\t\n")


def test_parse_material_bytes_md_and_txt_and_gb18030():
    md = parse_material_bytes("笔记.md", "# 偶数\n偶数是能被 2 整除的整数。".encode("utf-8"))
    assert md["kind"] == "markdown"
    assert md["filename"] == "笔记.md"
    assert md["title"] == "笔记.md"
    assert md["sections"][0]["title"] == "偶数"

    txt = parse_material_bytes("教材.txt", "导数运算法则（含和差积商）。".encode("gb18030"))
    assert txt["kind"] == "text"
    assert "导数运算法则" in txt["text"]


def test_parse_material_bytes_rejects_unsupported_and_empty():
    with pytest.raises(InvalidInputError):
        parse_material_bytes("image.png", b"\x89PNG....")
    with pytest.raises(InvalidInputError):
        parse_material_bytes("empty.txt", b"")
    with pytest.raises(InvalidInputError):
        parse_material_bytes("", b"abc")


def test_parse_pdf_extracts_text_and_sections():
    fitz = pytest.importorskip("fitz")
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), "Chapter 1\nDerivative is instantaneous rate of change.\nMore text here.")
    data = doc.tobytes()
    doc.close()

    parsed = parse_material_bytes("book.pdf", data)
    assert parsed["kind"] == "pdf"
    assert parsed["filename"] == "book.pdf"
    assert "Derivative" in parsed["text"]
    assert parsed["chars"] > 20


def test_extract_sections_ignores_long_lines_and_limits():
    lines = ["# A", "x", "# B", "y", "# C", "z"]
    secs = extract_sections("\n".join(lines), kind="markdown", limit=2)
    assert [s["title"] for s in secs] == ["A", "B"]
    assert all(s["chars"] >= 0 for s in secs)


def _make_docx_bytes(paragraphs: list[str]) -> bytes:
    import io
    import zipfile

    body = "".join(f"<w:p><w:r><w:t>{p}</w:t></w:r></w:p>" for p in paragraphs)
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f"<w:body>{body}</w:body></w:document>"
    )
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("word/document.xml", xml)
    return buf.getvalue()


def _make_epub_bytes(chapters: list[tuple[str, str]]) -> bytes:
    import io
    import zipfile

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(
            "META-INF/container.xml",
            '<?xml version="1.0"?><container xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
            '<rootfiles><rootfile full-path="OEBPS/content.xhtml"/></rootfiles></container>',
        )
        for name, html in chapters:
            zf.writestr(name, html)
    return buf.getvalue()


def test_parse_docx_extracts_paragraphs_and_sections():
    data = _make_docx_bytes(
        ["第一章 导数", "导数是函数在某点的瞬时变化率，描述变化快慢。", "第二章 求导法则", "和差积商各有对应的求导法则。"]
    )
    parsed = parse_material_bytes("讲义.docx", data)
    assert parsed["kind"] == "docx"
    assert parsed["title"] == "讲义.docx"
    assert "瞬时变化率" in parsed["text"]
    assert "求导法则" in parsed["text"]
    assert [s["title"] for s in parsed["sections"]] == ["第一章 导数", "第二章 求导法则"]


def test_parse_epub_extracts_chapters_in_spine_order():
    data = _make_epub_bytes(
        [
            (
                "OEBPS/content.xhtml",
                "<html><body><h1>第一章 极限</h1><p>极限描述变量趋近某个值的过程与趋势。</p></body></html>",
            ),
            (
                "OEBPS/ch2.xhtml",
                "<html><body><h1>第二章 导数</h1><p>导数是瞬时变化率，与极限密切相关。</p></body></html>",
            ),
        ]
    )
    parsed = parse_material_bytes("微积分.epub", data)
    assert parsed["kind"] == "epub"
    assert parsed["title"] == "微积分.epub"
    assert "极限描述" in parsed["text"]
    assert "瞬时变化率" in parsed["text"]
    assert parsed["chars"] > 20


def test_parse_docx_and_epub_invalid_archives_raise():
    with pytest.raises(InvalidInputError):
        parse_material_bytes("broken.docx", b"not a zip at all")
    with pytest.raises(InvalidInputError):
        parse_material_bytes("broken.epub", b"not a zip at all")


def test_parse_epub_follows_opf_spine_order():
    import io
    import zipfile

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(
            "META-INF/container.xml",
            '<?xml version="1.0"?><container xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
            '<rootfiles><rootfile full-path="OEBPS/content.opf"/></rootfiles></container>',
        )
        zf.writestr(
            "OEBPS/content.opf",
            '<?xml version="1.0"?><package xmlns="http://www.idpf.org/2007/opf">'
            '<manifest><item id="c2" href="ch2.xhtml"/><item id="c1" href="ch1.xhtml"/></manifest>'
            '<spine><itemref idref="c1"/><itemref idref="c2"/></spine></package>',
        )
        zf.writestr(
            "OEBPS/ch1.xhtml",
            "<html><body><h1>第一章 极限</h1><p>极限描述变量趋近某个值的过程与趋势。</p></body></html>",
        )
        zf.writestr(
            "OEBPS/ch2.xhtml",
            "<html><body><h1>第二章 导数</h1><p>导数是瞬时变化率，与极限密切相关。</p></body></html>",
        )
    parsed = parse_material_bytes("book.epub", buf.getvalue())
    assert parsed["kind"] == "epub"
    text = parsed["text"]
    assert "content.opf" not in text
    assert text.index("极限描述") < text.index("瞬时变化率")
