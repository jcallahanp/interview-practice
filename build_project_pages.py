"""Build project-pages.pdf from project-pages/NN-*.md. Run: python3 build_project_pages.py
Format rules: project-pages/WRITER.md. The "Sources" section is not printed."""
import glob
import html
import re
import sys

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from reportlab.platypus.flowables import HRFlowable

INK, RULE = HexColor("#1a1a1a"), HexColor("#c9ccd1")
title = ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=17, leading=21, textColor=INK)
sub = ParagraphStyle("s", fontName="Helvetica", fontSize=10.5, leading=14, textColor=INK)
head = ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=11.5, leading=14, textColor=INK, spaceBefore=10, spaceAfter=3)
head3 = ParagraphStyle("h3", fontName="Helvetica-Bold", fontSize=10.5, leading=13, textColor=INK, spaceBefore=6, spaceAfter=1)
body = ParagraphStyle("b", fontName="Helvetica", fontSize=10, leading=13.2, textColor=INK, spaceAfter=3)
mark = ParagraphStyle("m", parent=body, alignment=2)
MARK_W = 0.28 * inch


def inline(text):
    t = html.escape(text, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"`(.+?)`", r'<font face="Courier">\1</font>', t)
    return t


def row(marker, text, width):
    t = Table([[Paragraph(marker, mark), Paragraph(inline(text), body)]], colWidths=[MARK_W, width - MARK_W])
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (0, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 1.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5),
    ]))
    return t


def page(path, width):
    out, lines = [], open(path, encoding="utf-8").read().splitlines()
    skip, first_line_after_title = False, False
    for raw in lines:
        line = raw.rstrip()
        if not line:
            continue
        if line.startswith("# "):
            out += [Paragraph(inline(line[2:]), title), Spacer(1, 3)]
            first_line_after_title = True
            continue
        if line.startswith("## "):
            name = line[3:].strip()
            skip = name.lower() == "sources"
            if not skip:
                out += [KeepTogether([Paragraph(inline(name), head),
                                      HRFlowable(width="100%", thickness=0.6, color=RULE, spaceBefore=0, spaceAfter=4)])]
            continue
        if skip:
            continue
        if line.startswith("### "):
            out.append(Paragraph(inline(line[4:]), head3))
        elif line.startswith("- "):
            out.append(row("•", line[2:], width))
        elif re.match(r"^\d+\. ", line):
            n, txt = line.split(". ", 1)
            out.append(row(f"<b>{n}.</b>", txt, width))
        else:
            out.append(Paragraph(inline(line), sub if first_line_after_title else body))
        first_line_after_title = False
    return out


def build(out_path="project-pages.pdf"):
    files = sorted(glob.glob("project-pages/[0-9][0-9]-*.md"))
    if not files:
        sys.exit("no project pages")
    doc = SimpleDocTemplate(out_path, pagesize=letter, leftMargin=0.75 * inch, rightMargin=0.75 * inch,
                            topMargin=0.65 * inch, bottomMargin=0.65 * inch,
                            title="Portfolio Projects: Technical Study Pages", author="John Callahan")
    story = []
    for i, f in enumerate(files):
        if i:
            story.append(PageBreak())
        story += page(f, doc.width)
    doc.build(story)
    return files


if __name__ == "__main__":
    print("\n".join(build()))
