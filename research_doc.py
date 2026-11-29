"""
The Research tab: RESEARCH.md as text for the app, and the same document as a PDF
(no Streamlit imports, so it can be tested on its own).

The PDF is built with reportlab from the markdown in RESEARCH.md. Only the markdown the document uses is
understood: headings (#, ##, ###), paragraphs, bullet and numbered lists, tables, horizontal rules,
**bold**, *italic*, `code` and [links](url).

Run on its own to write the PDF to a file:  python research_doc.py out.pdf
"""

from __future__ import annotations

import io
import re
import sys
from datetime import datetime
from pathlib import Path

RESEARCH_PATH = Path(__file__).with_name("RESEARCH.md")
PDF_NAME = "Abu_Abdullah_research.pdf"

# characters the PDF's built-in fonts cannot draw, and what to print instead
_PDF_CHARS = {"−": "-", "≥": ">=", "≤": "<=", "→": "->", "←": "<-", "₹": "Rs ", "≈": "~", "✓": "yes", "✗": "no",
              " ": " ", " ": " "}


def research_for_app() -> str:
    """RESEARCH.md as the Research tab shows it."""
    try:
        return RESEARCH_PATH.read_text(encoding="utf-8")
    except OSError:
        return "# Research notes\n\nRESEARCH.md is missing from the app folder."


def _clean(s: str) -> str:
    for a, b in _PDF_CHARS.items():
        s = s.replace(a, b)
    return s


def _inline(s: str) -> str:
    """Markdown inline marks to reportlab's paragraph markup."""
    s = _clean(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    s = re.sub(r"`([^`]+)`", r'<font face="Courier">\1</font>', s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![*\w])\*([^*]+)\*(?!\w)", r"<i>\1</i>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<link href="\2" color="#1f5fa8">\1</link>', s)
    return s


def _blocks(md: str):
    """Split the markdown into (kind, payload) blocks."""
    lines = md.splitlines()
    i, out, para = 0, [], []

    def flush():
        if para:
            out.append(("p", " ".join(x.strip() for x in para)))
            para.clear()

    while i < len(lines):
        ln = lines[i]
        st = ln.strip()
        if not st:
            flush(); i += 1; continue
        m = re.match(r"^(#{1,3})\s+(.*)$", st)
        if m:
            flush(); out.append((f"h{len(m.group(1))}", m.group(2))); i += 1; continue
        if re.match(r"^-{3,}$", st):
            flush(); out.append(("hr", None)); i += 1; continue
        if st.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.match(r"^:?-{2,}:?$", c) for c in cells):
                    rows.append(cells)
                i += 1
            out.append(("table", rows)); continue
        m = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)$", ln)
        if m:
            flush()
            items = []
            while i < len(lines):
                m2 = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)$", lines[i])
                if m2:
                    items.append([len(m2.group(1)) // 2, m2.group(2), m2.group(3)])
                elif lines[i].strip() and items and lines[i].startswith("  "):
                    items[-1][2] += " " + lines[i].strip()          # continuation line of an item
                else:
                    break
                i += 1
            out.append(("list", items)); continue
        para.append(ln); i += 1
    flush()
    return out


def research_pdf(md: str | None = None) -> bytes:
    """RESEARCH.md as a PDF (A4), with a running footer and page numbers."""
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import (HRFlowable, KeepTogether, ListFlowable, ListItem, Paragraph, SimpleDocTemplate,
                                    Spacer, Table, TableStyle)

    md = md if md is not None else research_for_app()
    ink, muted, rule, head_bg = colors.HexColor("#1d2330"), colors.HexColor("#5b6472"), colors.HexColor("#c9ced6"), colors.HexColor("#eef1f5")
    ss = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=9.2, leading=12.6, textColor=ink, spaceAfter=5)
    h1 = ParagraphStyle("h1", parent=body, fontName="Helvetica-Bold", fontSize=20, leading=24, spaceAfter=8)
    h2 = ParagraphStyle("h2", parent=body, fontName="Helvetica-Bold", fontSize=13.5, leading=17, spaceBefore=12, spaceAfter=6)
    h3 = ParagraphStyle("h3", parent=body, fontName="Helvetica-Bold", fontSize=10.5, leading=14, spaceBefore=10, spaceAfter=4,
                        textColor=colors.HexColor("#153a6b"))
    cell = ParagraphStyle("cell", parent=body, fontSize=7.6, leading=9.4, spaceAfter=0, alignment=TA_LEFT)
    cell_h = ParagraphStyle("cellh", parent=cell, fontName="Helvetica-Bold")

    page_w = A4[0] - 36 * mm
    story = []
    pending_h3 = None
    for kind, val in _blocks(md):
        if kind == "h1":
            story.append(Paragraph(_inline(val), h1))
        elif kind == "h2":
            story.append(Paragraph(_inline(val), h2))
        elif kind == "h3":
            pending_h3 = Paragraph(_inline(val), h3)              # keep a question with what follows it
            continue
        elif kind == "hr":
            story.append(HRFlowable(width="100%", thickness=0.6, color=rule, spaceBefore=6, spaceAfter=6))
        elif kind == "p":
            fl = Paragraph(_inline(val), body)
            story.append(KeepTogether([pending_h3, fl]) if pending_h3 else fl)
        elif kind == "list":
            items = [ListItem(Paragraph(_inline(t), body), leftIndent=12 + 12 * lvl) for lvl, mark, t in val]
            numbered = val and val[0][1][0].isdigit()
            fl = ListFlowable(items, bulletType="1" if numbered else "bullet", start="1" if numbered else None,
                              bulletFontSize=7 if not numbered else 9, leftIndent=12, bulletColor=muted)
            story.append(KeepTogether([pending_h3, fl]) if pending_h3 else fl)
        elif kind == "table":
            rows = val
            ncol = max(len(r) for r in rows)
            rows = [r + [""] * (ncol - len(r)) for r in rows]
            data = [[Paragraph(_inline(c), cell_h if ri == 0 else cell) for c in r] for ri, r in enumerate(rows)]
            # first column wider: it usually holds the label
            lens = [max(len(_clean(r[c])) for r in rows) for c in range(ncol)]
            weights = [max(6, min(l, 60)) for l in lens]
            weights[0] *= 1.3
            tot = sum(weights)
            t = Table(data, colWidths=[page_w * w / tot for w in weights], repeatRows=1, hAlign="LEFT")
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), head_bg),
                ("LINEBELOW", (0, 0), (-1, 0), 0.6, rule),
                ("LINEBELOW", (0, 1), (-1, -1), 0.3, colors.HexColor("#e3e6eb")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
            ]))
            story.append(KeepTogether([pending_h3, t]) if pending_h3 else t)
            story.append(Spacer(1, 6))
        pending_h3 = None
    if pending_h3:
        story.append(pending_h3)

    stamp = datetime.now().strftime("%d %b %Y")

    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(muted)
        canvas.drawString(18 * mm, 10 * mm, f"Abu Abdullah RS Leaderboard - research notes - made {stamp}")
        canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, f"Page {doc.page}")
        canvas.restoreState()

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=18 * mm,
                            title="Research notes - Abu Abdullah RS Leaderboard", author="Abu Abdullah RS Leaderboard")
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return buf.getvalue()


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else PDF_NAME)
    out.write_bytes(research_pdf())
    print(f"wrote {out} ({out.stat().st_size // 1024} KB)")
