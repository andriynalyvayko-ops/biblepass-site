#!/usr/bin/env python3
"""Makes the printable Bible in a Year PDF into static/.

Needs reportlab (pip install reportlab). The site build itself does not: the PDF is committed.
Run:  python3 scripts/make_plan_pdf.py 2027
"""
import sys
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import plan  # noqa: E402

YEAR = int(sys.argv[1]) if len(sys.argv) > 1 else 2027
OUT = ROOT / "static" / f"bible-in-a-year-reading-plan-{YEAR}.pdf"

INK = HexColor("#17142E")
GOLD = HexColor("#D99E26")
GOLDTEXT = HexColor("#8A5E0A")
MUTED = HexColor("#6b6656")
LINE = HexColor("#e6dcc3")

W, H = letter
M = 40            # page margin
GAP = 24          # gap between the two month columns
COL = (W - 2 * M - GAP) / 2
ROW = 17


def header(c):
    c.setFillColor(INK)
    c.setFont("Times-Bold", 26)
    c.drawString(M, H - M - 22, f"Bible in a Year Reading Plan {YEAR}")
    c.setFont("Helvetica", 10.5)
    c.setFillColor(MUTED)
    lines = [
        "Genesis to Revelation in order: all 1,189 chapters in 365 days, 3 or 4 chapters a day.",
        "Tick the box when you read. Missed a day? No guilt. Pick up where you stopped.",
    ]
    for i, t in enumerate(lines):
        c.drawString(M, H - M - 44 - i * 14, t)
    c.setStrokeColor(GOLD)
    c.setLineWidth(1.5)
    c.line(M, H - M - 82, W - M, H - M - 82)
    return H - M - 104


def footer(c, page_no):
    c.setFont("Helvetica", 8.5)
    c.setFillColor(MUTED)
    c.drawString(M, M - 14, "Free printable plan from biblepass.app")
    c.drawRightString(W - M, M - 14, f"Page {page_no}")


def month(c, x, top, rows):
    c.setFillColor(INK)
    c.setFont("Times-Bold", 15)
    c.drawString(x, top, rows[0][0].strftime("%B"))
    y = top - 20
    for d, text, _ in rows:
        c.setStrokeColor(GOLD)
        c.setLineWidth(0.9)
        c.rect(x, y - 2.5, 9, 9)
        c.setFillColor(GOLDTEXT)
        c.setFont("Helvetica-Bold", 8.5)
        c.drawString(x + 15, y, d.strftime("%a %b %-d"))
        c.setFillColor(INK)
        c.setFont("Helvetica", 9.5)
        c.drawString(x + 70, y, text)
        c.setStrokeColor(LINE)
        c.setLineWidth(0.5)
        c.line(x + 15, y - 5, x + COL, y - 5)
        y -= ROW


def main():
    by_month = plan.months(YEAR)
    c = canvas.Canvas(str(OUT), pagesize=letter)
    c.setTitle(f"Bible in a Year Reading Plan {YEAR}")
    c.setAuthor("BiblePass")
    c.setSubject("Read the whole Bible in a year: Genesis to Revelation, 3 or 4 chapters a day")
    for page_no, first in enumerate(range(1, 13, 2), start=1):
        top = header(c) if page_no == 1 else H - M - 12
        month(c, M, top, by_month[first])
        month(c, M + COL + GAP, top, by_month[first + 1])
        footer(c, page_no)
        c.showPage()
    c.save()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
