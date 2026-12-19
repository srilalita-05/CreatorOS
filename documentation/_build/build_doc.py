"""Build the final CreatorOS documentation deliverables (MD, HTML->PDF, DOCX).

Reads the numbered canonical Markdown chapters in documentation/_build/src/,
injects the TOC and Mermaid sources, and writes:
  documentation/Complete_Project_Understanding_and_Technical_Documentation.md
  documentation/Complete_Project_Understanding_and_Technical_Documentation.pdf
  documentation/Complete_Project_Understanding_and_Technical_Documentation.docx
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

BUILD = Path(__file__).resolve().parent
DOC_DIR = BUILD.parent
SRC = BUILD / "src"
DIAGRAMS = DOC_DIR / "diagrams"
sys.path.insert(0, str(BUILD / "pylibs"))

import markdown  # noqa: E402
from bs4 import BeautifulSoup, NavigableString, Tag  # noqa: E402
from docx import Document  # noqa: E402
from docx.enum.section import WD_SECTION  # noqa: E402
from docx.enum.table import WD_TABLE_ALIGNMENT  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Inches, Pt, RGBColor  # noqa: E402

DOC_TITLE = "Complete Project Understanding and Technical Documentation"
PROJECT = "CreatorOS AI — memory-powered multi-agent operating system for content creators"
VERSION = "1.0"
DATE = "19 December 2026"
CODE_BASIS = (
    "Current working tree after commit 1255401 (`changed pexels to coverr`), "
    "with uncommitted Coverr backend/frontend/config changes at inspection time "
    "(Edge TTS + Coverr + FFmpeg assembly)"
)
OUT_BASE = DOC_DIR / "Complete_Project_Understanding_and_Technical_Documentation"

DIAGRAM_TITLES = {
    "d01_system_architecture": "System architecture",
    "d02_user_journey": "End-to-end user journey and state",
    "d03_auth_lifecycle": "Authentication lifecycle",
    "d04_onboarding": "Onboarding flow",
    "d05_content_learning_loop": "Content generation and feedback-learning loop",
    "d06_orchestrator_states": "Agent-run states and side effects",
    "d07_video_pipeline": "Video repurposing pipeline",
    "d08_er_core": "Core entity-relationship diagram",
    "d09_er_ops": "Operations and media entity-relationship diagram",
    "d10_request_data_flow": "Authenticated request data flow",
    "d11_startup_sequence": "Startup sequence",
    "d12_security_layers": "Security layers",
    "d13_media_production": "Edge TTS, Coverr, and AI Video Producer assembly",
}


def mermaid_sources_md() -> str:
    parts = []
    mmd_files = sorted(DIAGRAMS.glob("*.mmd"))
    for idx, path in enumerate(mmd_files, start=1):
        key = path.stem
        title = DIAGRAM_TITLES.get(key, key)
        code = path.read_text(encoding="utf-8").strip()
        parts.append(f"### A.{idx} {key.split('_')[0].upper()} — {title}\n\n```mermaid\n{code}\n```\n")
    return "\n".join(parts)


def title_page_html() -> str:
    return f"""
<div class="title-page">
  <div class="tp-kicker">Technical Documentation</div>
  <h1 class="tp-title">{DOC_TITLE}</h1>
  <div class="tp-subtitle">{PROJECT}</div>
  <div class="tp-rule"></div>
  <table class="tp-meta">
    <tr><td>Version</td><td>{VERSION}</td></tr>
    <tr><td>Date</td><td>{DATE}</td></tr>
    <tr><td>Project</td><td>CreatorOS AI</td></tr>
    <tr><td>Code basis</td><td>Working tree after commit 1255401 + Coverr working-tree changes</td></tr>
    <tr><td>Deliverables</td><td>DOCX, PDF, and canonical Markdown in <code>documentation/</code></td></tr>
  </table>
  <div class="tp-scope">Covers architecture, all 29 features, 6 user flows, all 71 API endpoints, 21 application tables, setup, errors, security, limitations, glossary, quick reference, Mermaid sources, and verification traceability.</div>
</div>
"""


CSS = """
body { font-family: 'Segoe UI', Arial, sans-serif; font-size: 10pt; line-height: 1.45; color: #1c2430; margin: 0; }
.title-page { min-height: 250mm; display: flex; flex-direction: column; justify-content: center; page-break-after: always; padding: 0 6mm; }
.tp-kicker { text-transform: uppercase; letter-spacing: 2px; font-size: 10pt; color: #2563eb; font-weight: 700; margin-bottom: 10px; }
.tp-title { font-size: 31pt; line-height: 1.16; color: #0f2a52; margin: 0 0 12px 0; border: none; page-break-before: avoid; }
.tp-subtitle { font-size: 13pt; color: #334155; line-height: 1.4; max-width: 150mm; }
.tp-rule { width: 55mm; height: 4px; background: #2563eb; margin: 22px 0 20px 0; }
.tp-meta { border-collapse: collapse; width: 100%; max-width: 165mm; font-size: 9.5pt; margin-bottom: 18px; }
.tp-meta td { border: none; padding: 4px 10px 4px 0; vertical-align: top; }
.tp-meta td:first-child { width: 32mm; font-weight: 700; color: #475569; }
.tp-scope { font-size: 9.5pt; color: #475569; max-width: 160mm; border-top: 1px solid #cbd5e1; padding-top: 12px; }
h1 { font-size: 20pt; color: #0f2a52; margin: 0 0 12px 0; padding-bottom: 6px; border-bottom: 2px solid #2563eb; page-break-before: always; page-break-after: avoid; }
h2 { font-size: 14pt; color: #173f73; margin: 18px 0 7px 0; page-break-after: avoid; }
h3 { font-size: 11.5pt; color: #1e293b; margin: 13px 0 5px 0; page-break-after: avoid; }
h4 { font-size: 10.5pt; color: #334155; margin: 10px 0 4px 0; page-break-after: avoid; }
p { margin: 0 0 7px 0; orphans: 2; widows: 2; }
ul, ol { margin: 3px 0 8px 0; padding-left: 20px; }
li { margin-bottom: 2px; }
a { color: #1d4ed8; text-decoration: none; }
code { font-family: Consolas, 'Courier New', monospace; font-size: 8.6pt; background: #eef2f7; padding: 1px 3px; border-radius: 2px; }
pre { background: #f4f6fa; border: 1px solid #d7dee8; border-left: 3px solid #2563eb; padding: 8px 10px; font-family: Consolas, 'Courier New', monospace; font-size: 7.9pt; line-height: 1.35; white-space: pre-wrap; word-break: break-word; page-break-inside: auto; margin: 6px 0 10px 0; }
pre code { background: transparent; padding: 0; font-size: inherit; }
table { border-collapse: collapse; width: 100%; margin: 7px 0 11px 0; font-size: 8.2pt; line-height: 1.35; page-break-inside: auto; }
thead { display: table-header-group; }
tr { page-break-inside: avoid; }
th { background: #e3ebf6; color: #0f2a52; font-weight: 700; text-align: left; border: 1px solid #b9c6d8; padding: 4px 5px; vertical-align: top; }
td { border: 1px solid #c9d3e0; padding: 4px 5px; vertical-align: top; word-break: break-word; }
th:first-child, td:first-child { min-width: 14%; }
blockquote { margin: 8px 0 10px 0; padding: 7px 10px; background: #f6f8fc; border-left: 3px solid #64748b; color: #334155; }
img { display: block; max-width: 100%; max-height: 215mm; width: auto; height: auto; margin: 10px auto 4px auto; }
p:has(> img) { page-break-inside: avoid; }
hr { border: none; border-top: 1px solid #cbd5e1; margin: 14px 0; }
.page-break { page-break-after: always; height: 0; }
.toc { margin: 4px 0 12px 0; font-size: 9.2pt; line-height: 1.35; }
.toc > ul { list-style: none; padding-left: 0; margin-left: 0; }
.toc ul { list-style: none; padding-left: 14px; margin: 1px 0; }
.toc li { margin: 1px 0; }
.toc > ul > li { margin-top: 3px; }
.toc > ul > li > a { font-weight: 700; color: #0f2a52; }
.toc a { color: #1f2937; }
"""


def build_combined() -> str:
    parts = []
    for path in sorted(SRC.glob("[0-9][0-9]_*.md")):
        parts.append(path.read_text(encoding="utf-8").strip())
    combined = "\n\n".join(parts) + "\n"
    combined = combined.replace("{{TOC}}", "[TOC]")
    combined = combined.replace("{{MERMAID_SOURCES}}", mermaid_sources_md())
    return combined


def toc_to_markdown(toc_div: Tag) -> str:
    lines: list[str] = []

    def walk(ul: Tag, depth: int) -> None:
        for li in ul.find_all("li", recursive=False):
            a = li.find("a", recursive=False)
            if not a:
                continue
            text = a.get_text(" ", strip=True)
            if depth == 0 and text == "Contents":
                # still descend into its children if any
                sub = li.find("ul", recursive=False)
                if sub:
                    walk(sub, depth + 1)
                continue
            lines.append("  " * depth + f"- [{text}](#{a.get('href', '').lstrip('#')})")
            sub = li.find("ul", recursive=False)
            if sub:
                walk(sub, depth + 1)

    top = toc_div.find("ul")
    if top:
        walk(top, 0)
    return "\n".join(lines)


def build_html_and_md(combined: str) -> tuple[str, BeautifulSoup, str]:
    md = markdown.Markdown(
        extensions=["extra", "toc", "sane_lists", "attr_list", "md_in_html"],
        extension_configs={"toc": {"toc_depth": "1-2"}},
    )
    body_html = md.convert(combined)
    # md.toc is a div.toc; parse and clean "Contents" top-level item
    soup = BeautifulSoup(body_html, "lxml")
    toc_div = soup.find("div", class_="toc")
    if toc_div and toc_div.find("ul"):
        for li in list(toc_div.find("ul").find_all("li", recursive=False)):
            a = li.find("a", recursive=False)
            if a and a.get_text(" ", strip=True) == "Contents":
                li.decompose()
    # fix image paths for HTML rendered from documentation/_build/render.html
    for img in soup.find_all("img"):
        src = img.get("src", "")
        if src.startswith("diagrams/"):
            img["src"] = "../" + src
        if not img.get("alt"):
            img["alt"] = "Diagram"

    md_toc = toc_to_markdown(toc_div) if toc_div else ""
    # Build canonical Markdown with a plain title block and stable TOC.
    body_md = combined
    pattern = re.compile(r"## Contents\s*\n\s*\[TOC\]\s*\n\s*<div class=\"page-break\"></div>")
    body_md = pattern.sub(lambda _: "## Contents\n\n" + md_toc + "\n\n---", body_md, count=1)
    front_md = (
        f"# {DOC_TITLE}\n\n"
        f"**{PROJECT}**\n\n"
        f"Version {VERSION} — {DATE}\n\n"
        f"**Code basis:** {CODE_BASIS}\n\n"
        "**Deliverables:** `Complete_Project_Understanding_and_Technical_Documentation.docx`, "
        "`.pdf`, and `.md` in `documentation/`\n\n"
        "---\n\n"
    )
    final_md = front_md + body_md
    if "{{" in final_md:
        leftover = re.findall(r"\{\{[^}]+\}\}", final_md)
        raise RuntimeError(f"Unresolved placeholders in Markdown: {leftover}")

    body_inner = "".join(str(child) for child in soup.body.children) if soup.body else str(soup)
    html = (
        "<!doctype html>\n<html lang='en'><head><meta charset='utf-8'>"
        f"<title>{DOC_TITLE}</title><style>{CSS}</style></head><body>"
        + title_page_html()
        + body_inner
        + "</body></html>"
    )
    return html, soup, final_md


# ----------------------------- DOCX helpers -----------------------------

def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_para_shading(paragraph, fill: str) -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    p_pr.append(shd)


def set_para_border_left(paragraph, color: str = "64748B", sz: str = "18") -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    left = OxmlElement("w:left")
    left.set(qn("w:val"), "single")
    left.set(qn("w:sz"), sz)
    left.set(qn("w:space"), "6")
    left.set(qn("w:color"), color)
    borders.append(left)
    p_pr.append(borders)


def repeat_header_row(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def add_page_number_footer(section) -> None:
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("CreatorOS AI — Complete Project Understanding and Technical Documentation  |  Page ")
    run.font.size = Pt(8)
    run.font.color.rgb = RGBColor(0x5B, 0x64, 0x72)

    def add_field(par, instr: str) -> None:
        r1 = par.add_run()
        fld_begin = OxmlElement("w:fldChar")
        fld_begin.set(qn("w:fldCharType"), "begin")
        r1._r.append(fld_begin)
        r2 = par.add_run()
        it = OxmlElement("w:instrText")
        it.set(qn("xml:space"), "preserve")
        it.text = instr
        r2._r.append(it)
        r3 = par.add_run()
        fld_sep = OxmlElement("w:fldChar")
        fld_sep.set(qn("w:fldCharType"), "separate")
        r3._r.append(fld_sep)
        r4 = par.add_run("1")
        r4.font.size = Pt(8)
        r4.font.color.rgb = RGBColor(0x5B, 0x64, 0x72)
        r5 = par.add_run()
        fld_end = OxmlElement("w:fldChar")
        fld_end.set(qn("w:fldCharType"), "end")
        r5._r.append(fld_end)

    add_field(p, "PAGE")
    r = p.add_run(" of ")
    r.font.size = Pt(8)
    r.font.color.rgb = RGBColor(0x5B, 0x64, 0x72)
    add_field(p, "NUMPAGES")


def add_inline(paragraph, node, bold=False, italic=False, underline=False) -> None:
    if isinstance(node, NavigableString):
        text = str(node).replace("\n", " ")
        if not text:
            return
        run = paragraph.add_run(text)
        run.bold = bold or None
        run.italic = italic or None
        run.underline = underline or None
        return
    if not isinstance(node, Tag):
        return
    name = node.name.lower()
    if name in ("strong", "b"):
        for child in node.children:
            add_inline(paragraph, child, True, italic, underline)
    elif name in ("em", "i"):
        for child in node.children:
            add_inline(paragraph, child, bold, True, underline)
    elif name == "code":
        text = node.get_text()
        run = paragraph.add_run(text)
        run.font.name = "Consolas"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
        run.font.size = Pt(8.5)
        run.bold = bold or None
        run.italic = italic or None
        run.underline = underline or None
    elif name == "a":
        href = node.get("href", "")
        text = node.get_text()
        if href.startswith("#"):
            # internal links are left as plain readable text in DOCX body
            for child in node.children:
                add_inline(paragraph, child, bold, italic, True)
        else:
            for child in node.children:
                add_inline(paragraph, child, bold, italic, underline)
    elif name == "br":
        paragraph.add_run().add_break()
    elif name == "img":
        return
    else:
        for child in node.children:
            add_inline(paragraph, child, bold, italic, underline)


def add_table(doc, table_tag: Tag) -> None:
    rows = table_tag.find_all("tr")
    if not rows:
        return
    max_cols = 0
    grid = []
    for tr in rows:
        cells = tr.find_all(["th", "td"], recursive=False)
        grid.append(cells)
        max_cols = max(max_cols, len(cells))
    if max_cols == 0:
        return
    table = doc.add_table(rows=len(grid), cols=max_cols)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    for r_idx, cells in enumerate(grid):
        row = table.rows[r_idx]
        if r_idx == 0:
            repeat_header_row(row)
        for c_idx in range(max_cols):
            cell = row.cells[c_idx]
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.05
            src_cell = cells[c_idx] if c_idx < len(cells) else None
            if src_cell is not None:
                is_header = src_cell.name.lower() == "th"
                for child in src_cell.children:
                    add_inline(p, child, bold=is_header or None)
                if is_header:
                    set_cell_shading(cell, "E3EBF6")
                    for run in p.runs:
                        run.bold = True
                        run.font.size = Pt(8.2)
                else:
                    for run in p.runs:
                        run.font.size = Pt(8.2)
    # small spacer paragraph
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


def add_code_block(doc, pre_tag: Tag) -> None:
    code = pre_tag.get_text()
    lines = code.rstrip("\n").split("\n")
    for i, line in enumerate(lines):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.space_before = Pt(1 if i == 0 else 0)
        pf.space_after = Pt(4 if i == len(lines) - 1 else 0)
        pf.left_indent = Inches(0.08)
        pf.line_spacing = 1.0
        pf.keep_together = True
        if i < len(lines) - 1:
            pf.keep_with_next = True
        set_para_shading(p, "F1F4F8")
        run = p.add_run(line if line else " ")
        run.font.name = "Consolas"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
        run.font.size = Pt(7.6)
        run.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)


def add_list(doc, list_tag: Tag, level: int = 0) -> None:
    ordered = list_tag.name.lower() == "ol"
    items = list_tag.find_all("li", recursive=False)
    for idx, li in enumerate(items, start=1):
        prefix = f"{idx}. " if ordered else "• "
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.left_indent = Inches(0.28 * (level + 1))
        pf.first_line_indent = Inches(-0.18)
        pf.space_before = Pt(0)
        pf.space_after = Pt(2)
        pf.line_spacing = 1.25
        r = p.add_run(prefix)
        r.font.size = Pt(9.5)
        # direct inline content before nested lists
        nested = []
        for child in li.children:
            if isinstance(child, Tag) and child.name.lower() in ("ul", "ol"):
                nested.append(child)
            else:
                add_inline(p, child)
        for sub in nested:
            add_list(doc, sub, level + 1)


def add_blockquote(doc, bq: Tag) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.15)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(7)
    p.paragraph_format.keep_together = True
    set_para_border_left(p)
    set_para_shading(p, "F6F8FC")
    # force italic base; nested strong stays readable
    for child in bq.children:
        if isinstance(child, Tag) and child.name == "p":
            for c in child.children:
                add_inline(p, c, italic=True)
        else:
            add_inline(p, child, italic=True)


def add_toc_docx(doc, toc_entries: list[tuple[int, str]]) -> None:
    # Insert a real TOC field whose cached result is the static list.
    first = doc.add_paragraph()
    first.paragraph_format.space_after = Pt(2)
    r = first.add_run()
    fld = OxmlElement("w:fldChar")
    fld.set(qn("w:fldCharType"), "begin")
    r._r.append(fld)
    r2 = first.add_run()
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = 'TOC \\o "1-2" \\h \\z \\u'
    r2._r.append(it)
    r3 = first.add_run()
    sep = OxmlElement("w:fldChar")
    sep.set(qn("w:fldCharType"), "separate")
    r3._r.append(sep)
    first.add_run("Right-click and choose Update Field in Word to refresh page numbers.")

    for level, text in toc_entries:
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.left_indent = Inches(0.0 if level == 1 else 0.25)
        pf.space_before = Pt(2 if level == 1 else 0)
        pf.space_after = Pt(0)
        pf.line_spacing = 1.05
        run = p.add_run(text)
        run.font.size = Pt(9.5 if level == 1 else 9)
        if level == 1:
            run.bold = True
            run.font.color.rgb = RGBColor(0x0F, 0x2A, 0x52)
        else:
            run.font.color.rgb = RGBColor(0x33, 0x41, 0x55)

    last = doc.add_paragraph()
    r4 = last.add_run()
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    r4._r.append(end)


def add_title_page_docx(doc) -> None:
    for _ in range(5):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run("TECHNICAL DOCUMENTATION")
    r.font.size = Pt(10.5)
    r.bold = True
    r.font.color.rgb = RGBColor(0x25, 0x63, 0xEB)

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(12)
    r = p.add_run(DOC_TITLE)
    r.font.size = Pt(30)
    r.bold = True
    r.font.color.rgb = RGBColor(0x0F, 0x2A, 0x52)

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(18)
    r = p.add_run(PROJECT)
    r.font.size = Pt(13)
    r.font.color.rgb = RGBColor(0x33, 0x41, 0x55)

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(18)
    # blue rule as paragraph bottom border
    p_pr = p._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "24")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "2563EB")
    borders.append(bottom)
    p_pr.append(borders)

    meta = [
        ("Version", VERSION),
        ("Date", DATE),
        ("Project", "CreatorOS AI"),
        ("Code basis", "Working tree after commit 1255401 + Coverr working-tree changes"),
        ("Deliverables", "DOCX, PDF, and canonical Markdown in documentation/"),
    ]
    t = doc.add_table(rows=len(meta), cols=2)
    t.autofit = False
    for i, (k, v) in enumerate(meta):
        c0, c1 = t.rows[i].cells
        c0.width = Inches(1.4)
        c1.width = Inches(5.0)
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_after = Pt(2)
        r0 = p0.add_run(k)
        r0.bold = True
        r0.font.size = Pt(9.5)
        r0.font.color.rgb = RGBColor(0x47, 0x55, 0x69)
        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_after = Pt(2)
        r1 = p1.add_run(v)
        r1.font.size = Pt(9.5)

    doc.add_paragraph()
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    r = p.add_run(
        "Covers architecture, all 29 features, 6 user flows, all 71 API endpoints, 21 application tables, "
        "setup, errors, security, limitations, glossary, quick reference, Mermaid sources, and verification traceability."
    )
    r.font.size = Pt(9.5)
    r.font.color.rgb = RGBColor(0x47, 0x55, 0x69)
    doc.add_page_break()


def build_docx(soup: BeautifulSoup, toc_entries: list[tuple[int, str]]) -> Path:
    doc = Document()
    # page setup A4 with margins
    sec = doc.sections[0]
    sec.page_width = Inches(8.27)
    sec.page_height = Inches(11.69)
    sec.left_margin = Inches(0.8)
    sec.right_margin = Inches(0.8)
    sec.top_margin = Inches(0.75)
    sec.bottom_margin = Inches(0.75)
    add_page_number_footer(sec)

    props = doc.core_properties
    props.title = DOC_TITLE
    props.subject = PROJECT
    props.author = "CreatorOS Documentation"
    props.keywords = "CreatorOS AI, architecture, API reference, features, security, Mermaid"

    # Normal style font
    normal = doc.styles["Normal"]
    normal.font.name = "Segoe UI"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Segoe UI")
    normal.font.size = Pt(9.8)
    normal.paragraph_format.space_after = Pt(5)
    normal.paragraph_format.line_spacing = 1.2

    for lvl, size, color in [(1, 19, "0F2A52"), (2, 13.5, "173F73"), (3, 11.5, "1E293B"), (4, 10.5, "334155")]:
        st = doc.styles[f"Heading {lvl}"]
        st.font.name = "Segoe UI"
        st._element.rPr.rFonts.set(qn("w:eastAsia"), "Segoe UI")
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = RGBColor.from_string(color)
        st.paragraph_format.keep_with_next = True
        st.paragraph_format.space_before = Pt(12 if lvl == 1 else 9)
        st.paragraph_format.space_after = Pt(5)

    add_title_page_docx(doc)

    body = soup.body if soup.body else soup
    headings_added = False
    pending_page_break = False
    for child in body.children:
        if isinstance(child, NavigableString):
            continue
        if not isinstance(child, Tag):
            continue
        name = child.name.lower()
        classes = child.get("class", []) if hasattr(child, "get") else []

        if name == "div" and "toc" in classes:
            continue
        if name == "div" and "page-break" in classes:
            if not headings_added:
                # TOC page break is added right below after TOC contents
                pending_page_break = True
            else:
                doc.add_page_break()
            continue
        if name == "h2" and child.get_text(strip=True) == "Contents" and not headings_added:
            doc.add_heading("Contents", level=1)
            add_toc_docx(doc, toc_entries)
            doc.add_page_break()
            headings_added = True
            pending_page_break = False
            continue

        if name in ("h1", "h2", "h3", "h4"):
            level = int(name[1])
            text = child.get_text(" ", strip=True)
            h = doc.add_heading(level=level)
            if level == 1:
                h.paragraph_format.page_break_before = True
            add_inline(h, child)
            # force heading color/size for inline text (python-docx applies style)
            continue

        if name == "p":
            img = child.find("img")
            if img is not None:
                src = img.get("src", "")
                rel = src.replace("../", "")
                img_path = (DOC_DIR / rel).resolve()
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before = Pt(6)
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.keep_with_next = True
                if img_path.exists():
                    p.add_run().add_picture(str(img_path), width=Inches(6.35))
                else:
                    p.add_run(f"[Missing image: {rel}]")
                # caption text in same paragraph, if any
                txt = child.get_text(" ", strip=True)
                if txt:
                    cp = doc.add_paragraph()
                    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    r = cp.add_run(txt)
                    r.italic = True
                    r.font.size = Pt(8.5)
                    r.font.color.rgb = RGBColor(0x47, 0x55, 0x69)
                continue
            # figure captions are italic markdown paragraphs starting with *Figure
            if child.get_text(strip=True).startswith("Figure "):
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_after = Pt(8)
                add_inline(p, child, italic=True)
                for r in p.runs:
                    r.font.size = Pt(8.5)
                    r.font.color.rgb = RGBColor(0x47, 0x55, 0x69)
                continue
            p = doc.add_paragraph()
            add_inline(p, child)
            continue

        if name == "table":
            add_table(doc, child)
            continue
        if name == "pre":
            add_code_block(doc, child)
            continue
        if name in ("ul", "ol"):
            add_list(doc, child, 0)
            continue
        if name == "blockquote":
            add_blockquote(doc, child)
            continue
        if name == "hr":
            p = doc.add_paragraph()
            p_pr = p._p.get_or_add_pPr()
            borders = OxmlElement("w:pBdr")
            bottom = OxmlElement("w:bottom")
            bottom.set(qn("w:val"), "single")
            bottom.set(qn("w:sz"), "6")
            bottom.set(qn("w:space"), "1")
            bottom.set(qn("w:color"), "CBD5E1")
            borders.append(bottom)
            p_pr.append(borders)
            continue

    out = OUT_BASE.with_suffix(".docx")
    doc.save(out)
    return out


def main() -> None:
    combined = build_combined()
    html, soup, final_md = build_html_and_md(combined)

    # canonical Markdown
    md_path = OUT_BASE.with_suffix(".md")
    md_path.write_text(final_md, encoding="utf-8")
    print("MD written:", md_path, f"({len(final_md.splitlines())} lines)")

    # HTML temp for PDF
    html_path = BUILD / "render.html"
    html_path.write_text(html, encoding="utf-8")
    pdf_path = OUT_BASE.with_suffix(".pdf")
    node = "node"
    proc = subprocess.run(
        [node, str(BUILD / "render_pdf.js"), str(html_path), str(pdf_path)],
        cwd=str(BUILD),
        capture_output=True,
        text=True,
        timeout=600,
    )
    print(proc.stdout.strip())
    if proc.returncode != 0:
        print(proc.stderr.strip())
        raise SystemExit(f"PDF render failed with exit {proc.returncode}")
    print("PDF written:", pdf_path)

    # TOC entries from cleaned TOC div (chapter + section headings)
    toc_div = soup.find("div", class_="toc")
    toc_entries: list[tuple[int, str]] = []

    def walk_ul(ul: Tag, level: int) -> None:
        for li in ul.find_all("li", recursive=False):
            a = li.find("a", recursive=False)
            if not a:
                continue
            text = a.get_text(" ", strip=True)
            if level == 1 and text == "Contents":
                sub = li.find("ul", recursive=False)
                if sub:
                    walk_ul(sub, level + 1)
                continue
            toc_entries.append((level, text))
            sub = li.find("ul", recursive=False)
            if sub and level < 2:
                walk_ul(sub, level + 1)

    top_ul = toc_div.find("ul") if toc_div else None
    if top_ul:
        walk_ul(top_ul, 1)

    docx_path = build_docx(soup, toc_entries)
    print("DOCX written:", docx_path)
    for p in (md_path, pdf_path, docx_path):
        if not p.exists() or p.stat().st_size == 0:
            raise SystemExit(f"Output missing or empty: {p}")
        print(f"  {p.name}: {p.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
