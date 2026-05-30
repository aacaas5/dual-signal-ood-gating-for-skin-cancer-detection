"""Generate the master technical documentation PDF with ReportLab.

Usage from repository root:
    python docs/generate_pdf.py
"""

from __future__ import annotations

import re
import textwrap
from datetime import date
from html import escape
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    KeepTogether,
    PageBreak,
    PageTemplate,
    Paragraph,
    Preformatted,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "PROJECT_DOCUMENTATION.md"
OUTPUT = ROOT / "docs" / "PROJECT_DOCUMENTATION.pdf"


def inline_markup(text: str) -> str:
    text = escape(text.strip())
    text = re.sub(r"\[([^]]+)\]\(([^)]+)\)", r'<link href="\2" color="#1f5f8b">\1</link>', text)
    text = re.sub(r"`([^`]+)`", r'<font name="Courier">\1</font>', text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", text)
    return text


class TechnicalDocTemplate(BaseDocTemplate):
    def __init__(self, filename: str, **kwargs):
        super().__init__(filename, **kwargs)
        frame = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="body")
        self.addPageTemplates(PageTemplate(id="technical", frames=frame, onPage=self._decorate))

    def _decorate(self, canvas, doc):
        canvas.saveState()
        page = canvas.getPageNumber()
        if page > 1:
            canvas.setStrokeColor(colors.HexColor("#CAD5DF"))
            canvas.line(self.leftMargin, A4[1] - 16 * mm, A4[0] - self.rightMargin, A4[1] - 16 * mm)
            canvas.setFont("Helvetica", 8)
            canvas.setFillColor(colors.HexColor("#52616B"))
            canvas.drawString(self.leftMargin, A4[1] - 12.5 * mm, "VLM Gated Open-Set Control - Technical Documentation")
            canvas.drawRightString(A4[0] - self.rightMargin, 10 * mm, f"Page {page}")
        canvas.restoreState()

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph):
            level = getattr(flowable, "toc_level", None)
            if level is not None:
                key = f"h-{self.seq.nextf('heading')}"
                self.canv.bookmarkPage(key)
                self.canv.addOutlineEntry(flowable.getPlainText(), key, level=level, closed=False)
                self.notify("TOCEntry", (level, flowable.getPlainText(), self.page, key))


def styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle("TitleCustom", parent=base["Title"], fontName="Helvetica-Bold", fontSize=26, leading=32, textColor=colors.HexColor("#17324D"), alignment=TA_CENTER, spaceAfter=14),
        "subtitle": ParagraphStyle("Subtitle", parent=base["Normal"], fontSize=12, leading=18, textColor=colors.HexColor("#52616B"), alignment=TA_CENTER),
        "h1": ParagraphStyle("H1", parent=base["Heading1"], fontName="Helvetica-Bold", fontSize=18, leading=22, textColor=colors.HexColor("#17324D"), spaceBefore=8, spaceAfter=9, keepWithNext=True),
        "h2": ParagraphStyle("H2", parent=base["Heading2"], fontName="Helvetica-Bold", fontSize=14, leading=18, textColor=colors.HexColor("#1F5F8B"), spaceBefore=12, spaceAfter=6, keepWithNext=True),
        "h3": ParagraphStyle("H3", parent=base["Heading3"], fontName="Helvetica-Bold", fontSize=11.5, leading=15, textColor=colors.HexColor("#2E6F95"), spaceBefore=9, spaceAfter=4, keepWithNext=True),
        "body": ParagraphStyle("Body", parent=base["BodyText"], fontName="Helvetica", fontSize=9.2, leading=13.2, textColor=colors.HexColor("#202A32"), alignment=TA_LEFT, spaceAfter=6),
        "bullet": ParagraphStyle("Bullet", parent=base["BodyText"], fontName="Helvetica", fontSize=9, leading=12.5, leftIndent=13, firstLineIndent=-7, bulletIndent=5, spaceAfter=3),
        "check": ParagraphStyle("Check", parent=base["BodyText"], fontName="Helvetica", fontSize=8.4, leading=10, leftIndent=13, firstLineIndent=-9, spaceAfter=1),
        "code": ParagraphStyle("Code", parent=base["Code"], fontName="Courier", fontSize=7.2, leading=9.2, leftIndent=5, rightIndent=5, textColor=colors.HexColor("#17212B"), backColor=colors.HexColor("#EEF2F5"), borderPadding=5),
        "caption": ParagraphStyle("Caption", parent=base["BodyText"], fontSize=8, leading=10, textColor=colors.HexColor("#667784"), alignment=TA_CENTER),
    }


def table_flow(rows, doc_width, sty):
    cols = max(len(r) for r in rows)
    normalized = [r + [""] * (cols - len(r)) for r in rows]
    cell_style = ParagraphStyle("Cell", parent=sty["body"], fontSize=7.1, leading=9, spaceAfter=0)
    header_style = ParagraphStyle("HeaderCell", parent=cell_style, fontName="Helvetica-Bold", textColor=colors.white)
    data = [
        [Paragraph(inline_markup(cell), header_style if row_index == 0 else cell_style) for cell in row]
        for row_index, row in enumerate(normalized)
    ]
    widths = [doc_width / cols] * cols
    table = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17324D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#AEBCC8")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F3F6F8")]),
    ]))
    return table


def parse_markdown(text: str, doc_width: float, sty):
    lines = text.splitlines()
    story = []
    paragraph = []
    code = []
    in_code = False
    table_rows = []
    first_h1 = True

    def flush_paragraph():
        if paragraph:
            joined = " ".join(part.strip() for part in paragraph)
            story.append(Paragraph(inline_markup(joined), sty["body"]))
            paragraph.clear()

    def flush_table():
        if table_rows:
            rows = [r for i, r in enumerate(table_rows) if not (i == 1 and all(re.fullmatch(r"\s*:?-{3,}:?\s*", c) for c in r))]
            story.append(table_flow(rows, doc_width, sty))
            story.append(Spacer(1, 6))
            table_rows.clear()

    for raw in lines:
        line = raw.rstrip()
        if line.startswith("```"):
            flush_paragraph()
            flush_table()
            if in_code:
                wrapped = []
                for item in code:
                    wrapped.extend(textwrap.wrap(item, width=103, replace_whitespace=False, drop_whitespace=False) or [""])
                story.extend([Preformatted("\n".join(wrapped), sty["code"]), Spacer(1, 6)])
                code.clear()
            in_code = not in_code
            continue
        if in_code:
            code.append(line)
            continue
        if line.startswith("|") and line.endswith("|"):
            flush_paragraph()
            table_rows.append([c.strip() for c in line.strip("|").split("|")])
            continue
        flush_table()
        if not line.strip():
            flush_paragraph()
            continue
        heading = re.match(r"^(#{1,3})\s+(.+)$", line)
        if heading:
            flush_paragraph()
            level = len(heading.group(1))
            if level == 1 and first_h1:
                first_h1 = False
                continue
            p = Paragraph(inline_markup(heading.group(2)), sty[f"h{level}"])
            # The Markdown title is represented by the dedicated title page, so
            # level-two sections become top-level PDF outline/TOC entries.
            p.toc_level = max(0, level - 2)
            story.append(p)
            continue
        bullet = re.match(r"^\s*[-*]\s+(.+)$", line)
        numbered = re.match(r"^\s*(\d+)\.\s+(.+)$", line)
        checkbox = re.match(r"^\s*-\s+\[x\]\s+(.+)$", line, re.I)
        if checkbox:
            flush_paragraph()
            story.append(Paragraph("[x] " + inline_markup(checkbox.group(1)), sty["check"]))
        elif bullet:
            flush_paragraph()
            story.append(Paragraph("- " + inline_markup(bullet.group(1)), sty["bullet"]))
        elif numbered:
            flush_paragraph()
            story.append(Paragraph(numbered.group(1) + ". " + inline_markup(numbered.group(2)), sty["bullet"]))
        elif line.startswith("> "):
            flush_paragraph()
            story.append(Paragraph(inline_markup(line[2:]), ParagraphStyle("Quote", parent=sty["body"], leftIndent=12, borderColor=colors.HexColor("#1F5F8B"), borderWidth=0, borderPadding=5, backColor=colors.HexColor("#EEF6FA"))))
        else:
            paragraph.append(line)
    flush_paragraph()
    flush_table()
    return story


def build():
    sty = styles()
    doc = TechnicalDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=21 * mm,
        bottomMargin=17 * mm,
        title="VLM Gated Open-Set Control - Project Documentation",
        author="Repository Technical Audit",
        subject="Architecture, features, API, data, security, setup, and deployment",
    )
    story = [
        Spacer(1, 42 * mm),
        Paragraph("VLM - Gated Open-Set Control", sty["title"]),
        Paragraph("for CNN-Based Skin Cancer Classification", sty["title"]),
        Spacer(1, 8 * mm),
        Paragraph("Verified Project Documentation and Technical Audit", sty["subtitle"]),
        Spacer(1, 28 * mm),
        Paragraph("Repository documentation generated from source code, notebook cells and outputs, model artifacts, templates, configuration, packaged files, and the existing thesis report.", sty["subtitle"]),
        Spacer(1, 18 * mm),
        Paragraph(f"Generation date: {date(2026, 8, 29).isoformat()}", sty["subtitle"]),
        Spacer(1, 8 * mm),
        Paragraph("Research use only - not a validated medical device", ParagraphStyle("Warning", parent=sty["subtitle"], textColor=colors.HexColor("#A33A2B"), fontName="Helvetica-Bold")),
        PageBreak(),
        Paragraph("Table of Contents", sty["h1"]),
    ]
    toc = TableOfContents()
    toc.levelStyles = [
        ParagraphStyle("TOC1", fontName="Helvetica-Bold", fontSize=9.5, leading=13, leftIndent=0, firstLineIndent=0, textColor=colors.HexColor("#17324D")),
        ParagraphStyle("TOC2", fontName="Helvetica", fontSize=8.5, leading=11, leftIndent=12, firstLineIndent=0, textColor=colors.HexColor("#334955")),
        ParagraphStyle("TOC3", fontName="Helvetica", fontSize=8, leading=10, leftIndent=24, firstLineIndent=0, textColor=colors.HexColor("#52616B")),
    ]
    story.extend([toc, PageBreak()])
    story.extend(parse_markdown(SOURCE.read_text(encoding="utf-8"), doc.width, sty))
    doc.multiBuild(story)
    print(f"Created {OUTPUT}")


if __name__ == "__main__":
    build()
