#!/usr/bin/env python3
"""Makes the printable reading plan PDFs (static/downloads/) and the plan tables that
articles pull in with {{include file="..."}} (content/includes/).

Needs reportlab (pip install reportlab). The site build itself does not: the output is committed.
Run from the repository root:  python3 scripts/make_plans.py
"""
import html
import sys
from datetime import date, timedelta
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import plan  # noqa: E402

DOWNLOADS = ROOT / "static" / "downloads"
INCLUDES = ROOT / "content" / "includes"

INK, GOLD, GOLDTEXT = HexColor("#17142E"), HexColor("#D99E26"), HexColor("#8A5E0A")
MUTED, LINE = HexColor("#6b6656"), HexColor("#e6dcc3")
W, H = letter
M, GAP, ROW = 40, 24, 17
COL = (W - 2 * M - GAP) / 2


# ------------------------------------------------------------------- PDF
def pdf(name, title, lines, groups, left_width=56, columns=2):
    """groups: [(heading, [(left, text), ...]), ...] flowing down two columns, page after page."""
    path = DOWNLOADS / f"{name}.pdf"
    c = canvas.Canvas(str(path), pagesize=letter)
    c.setTitle(title)
    c.setAuthor("BiblePass")
    c.setSubject(lines[0])
    page = [1]

    def footer():
        c.setFont("Helvetica", 8.5)
        c.setFillColor(MUTED)
        c.drawString(M, M - 14, "Free printable plan from biblepass.app")
        c.drawRightString(W - M, M - 14, f"Page {page[0]}")

    c.setFillColor(INK)
    size = 26
    while stringWidth(title, "Times-Bold", size) > W - 2 * M:
        size -= 1
    c.setFont("Times-Bold", size)
    c.drawString(M, H - M - 22, title)
    c.setFont("Helvetica", 10.5)
    c.setFillColor(MUTED)
    for i, t in enumerate(lines):
        c.drawString(M, H - M - 44 - i * 14, t)
    rule = H - M - 58 - (len(lines) - 1) * 14 - 10
    c.setStrokeColor(GOLD)
    c.setLineWidth(1.5)
    c.line(M, rule, W - M, rule)
    top = rule - 24
    col, y = 0, top
    colw = COL if columns == 2 else W - 2 * M

    def next_column():
        nonlocal col, y, top
        if col == 0 and columns == 2:
            col, y = 1, top
        else:
            footer()
            c.showPage()
            page[0] += 1
            top = H - M - 12
            col, y = 0, top

    for heading, rows in groups:
        if y - 20 - ROW < M + 6:
            next_column()
        x = M + col * (colw + GAP)
        c.setFillColor(INK)
        c.setFont("Times-Bold", 15)
        c.drawString(x, y, heading)
        y -= 20
        for left, text in rows:
            if y < M + 6:
                next_column()
                x = M + col * (colw + GAP)
            c.setStrokeColor(GOLD)
            c.setLineWidth(0.9)
            c.rect(x, y - 2.5, 9, 9)
            c.setFillColor(GOLDTEXT)
            c.setFont("Helvetica-Bold", 8.5)
            c.drawString(x + 15, y, left)
            room = colw - (15 + left_width)
            fs = 9.5
            while stringWidth(text, "Helvetica", fs) > room and fs > 7:
                fs -= 0.25
            c.setFillColor(INK)
            c.setFont("Helvetica", fs)
            c.drawString(x + 15 + left_width, y, text)
            c.setStrokeColor(LINE)
            c.setLineWidth(0.5)
            c.line(x + 15, y - 5, x + colw, y - 5)
            y -= ROW
        y -= 10
    footer()
    c.save()
    return path


# ------------------------------------------------------------------ HTML
TABLE = "width: 100%; border-collapse: collapse; font-size: 16px"
TH = "padding: 10px 8px; font-size: 14px; font-weight: 800; color: #17142E; text-align: left; border-bottom: 2px solid #17142E"
TD = "padding: 10px 8px; border-bottom: 1px solid #E6DCC3; vertical-align: top"
TDL = TD + "; white-space: nowrap; color: #8A5E0A; font-weight: 700; width: 8.5em"


def table(rows, head=("Date", "Reading")):
    body = "".join(f'<tr><td style="{TDL}">{html.escape(a)}</td><td style="{TD}">{html.escape(b)}</td></tr>' for a, b in rows)
    return (f'<table style="{TABLE}"><thead><tr><th scope="col" style="{TH}">{head[0]}</th>'
            f'<th scope="col" style="{TH}">{head[1]}</th></tr></thead><tbody>{body}</tbody></table>')


def boxed(inner):
    return f'<div style="margin: 0 0 30px; background: #FFFFFF; border: 1px solid #E6DCC3; border-radius: 22px; padding: 22px 24px; overflow-x: auto">{inner}</div>'


def folds(groups, head=("Date", "Reading"), open_first=True):
    out = []
    for i, (heading, note, rows) in enumerate(groups):
        out.append(
            f'<details{" open" if open_first and i == 0 else ""} style="margin: 0 0 12px; background: #FFFFFF; border: 1px solid #E6DCC3; border-radius: 18px; padding: 0 22px">'
            f'<summary style="padding: 16px 0; font-weight: 800; font-size: 18px">{html.escape(heading)}'
            f'{f" <span style=\"font-weight: 500; color: #625C70\">{html.escape(note)}</span>" if note else ""}</summary>'
            f'<div style="overflow-x: auto; padding-bottom: 12px">{table(rows, head)}</div></details>'
        )
    return '<div style="margin: 0 0 30px">' + "".join(out) + "</div>"


def write_include(name, text):
    (INCLUDES / f"{name}.html").write_text(text + "\n")


# ----------------------------------------------------------------- plans
def short(d):
    return d.strftime("%a %b ") + str(d.day)


def long_(d):
    return d.strftime("%a, %b ") + str(d.day)


def dated_plan(name, chapters, year, title, lines):
    rows = plan.dated(chapters, year)
    months = plan.by_month(rows)
    spans = plan.spans(chapters, year)
    pdf(name, title, lines, [(rows_[0][0].strftime("%B"), [(short(d), t) for d, t in rows_]) for rows_ in months.values()])
    write_include(f"{name}-overview", boxed(table([(months[m][0][0].strftime("%B"), spans[m]) for m in sorted(months)], ("Month", "Reading"))))
    write_include(f"{name}-days", folds([(rows_[0][0].strftime("%B"), spans[m], [(long_(d), t) for d, t in rows_]) for m, rows_ in sorted(months.items())]))
    return rows


def numbered(name, chapters, count, unit, title, lines, per_group, columns=2):
    texts = plan.split(chapters, count)
    rows = [(f"{unit} {i + 1}", t) for i, t in enumerate(texts)]
    groups = [(f"{unit}s {i + 1}-{min(i + per_group, count)}", rows[i:i + per_group]) for i in range(0, count, per_group)]
    pdf(name, title, lines, groups, columns=columns)
    return rows


def main():
    DOWNLOADS.mkdir(parents=True, exist_ok=True)
    INCLUDES.mkdir(parents=True, exist_ok=True)
    Y = 2027

    dated_plan("bible-in-a-year-reading-plan-2027", plan.CHAPTERS, Y, f"Bible in a Year Reading Plan {Y}", [
        "Genesis to Revelation in order: all 1,189 chapters in 365 days, 3 or 4 chapters a day.",
        "Tick the box when you read. Missed a day? No guilt. Pick up where you stopped."])

    dated_plan("chronological-bible-reading-plan-2027", plan.CHRONOLOGICAL, Y, f"Chronological Bible Reading Plan {Y}", [
        "The whole Bible in about the order events happened: 1,189 chapters, 3 or 4 a day.",
        "Some books are dated differently by scholars; the Gospels are read one after another."])

    # New Testament, one chapter each weekday
    days = [date(Y, 1, 1) + timedelta(days=i) for i in range(365)]
    weekdays = [d for d in days if d.weekday() < 5][:len(plan.NEW_TESTAMENT)]
    nt = [(d, plan.label([c])) for d, c in zip(weekdays, plan.NEW_TESTAMENT)]
    nt_months = plan.by_month(nt)
    pdf(f"new-testament-reading-plan-{Y}", f"New Testament Reading Plan {Y}", [
        "All 260 chapters of the New Testament, one chapter each weekday, Matthew to Revelation.",
        "Weekends are free: rest, reread, or catch up."],
        [(r[0][0].strftime("%B"), [(short(d), t) for d, t in r]) for r in nt_months.values()])
    write_include(f"new-testament-reading-plan-{Y}-days", folds(
        [(r[0][0].strftime("%B"), f"{r[0][1]} to {r[-1][1]}", [(long_(d), t) for d, t in r]) for m, r in sorted(nt_months.items())],
        open_first=False))

    # Plans by length (undated)
    g30 = numbered("gospels-30-day-reading-plan", plan.GOSPELS, 30, "Day", "The Gospels in 30 Days", [
        "Matthew, Mark, Luke and John: all 89 chapters in 30 days, 3 chapters a day.",
        "Start any day. Tick the box when you read."], 30)
    write_include("gospels-30-day-plan", boxed(table(g30, ("Day", "Reading"))))
    numbered("bible-in-90-days-reading-plan", plan.CHAPTERS, 90, "Day", "The Bible in 90 Days", [
        "The whole Bible, Genesis to Revelation, in 90 days: about 13 chapters a day (around an hour).",
        "Start any day. Tick the box when you read."], 30)
    numbered("bible-in-6-months-reading-plan", plan.CHAPTERS, 182, "Day", "The Bible in 6 Months", [
        "The whole Bible, Genesis to Revelation, in 182 days: 6 or 7 chapters a day.",
        "Start any day. Tick the box when you read."], 30)
    numbered("bible-in-52-weeks-reading-plan", plan.CHAPTERS, 52, "Week", "The Bible in 52 Weeks", [
        "The whole Bible in 52 weekly readings of about 23 chapters. Read them on any days you like.",
        "Start any week. Tick the box when the week's reading is done."], 26, columns=1)
    numbered("bible-in-2-years-reading-plan", plan.CHAPTERS, 104, "Week", "The Bible in 2 Years", [
        "The whole Bible in 104 weekly readings of 11 or 12 chapters, about 2 a day.",
        "Start any week. Tick the box when the week's reading is done."], 26, columns=1)
    numbered("bible-in-3-years-reading-plan", plan.CHAPTERS, 156, "Week", "The Bible in 3 Years", [
        "The whole Bible in 156 weekly readings of 7 or 8 chapters, about 1 a day.",
        "Start any week. Tick the box when the week's reading is done."], 26, columns=1)

    # Advent 2026 and Lent 2027
    advent = ["Genesis 3", "Genesis 12", "2 Samuel 7", "Isaiah 7", "Isaiah 9", "Isaiah 11", "Isaiah 35", "Isaiah 40",
              "Isaiah 42", "Isaiah 52", "Isaiah 53", "Isaiah 60", "Isaiah 61", "Jeremiah 23", "Micah 5", "Zechariah 9",
              "Malachi 3", "Malachi 4", "Luke 1", "Matthew 1", "Psalm 2", "Psalm 98", "Galatians 4", "John 1", "Luke 2"]
    adv = [(date(2026, 12, 1) + timedelta(days=i), t) for i, t in enumerate(advent)]
    lent_texts = ["Psalm 51"] + [f"Luke {i}" for i in range(1, 25)] + [f"John {i}" for i in range(1, 18)] + \
        ["Isaiah 53", "Psalm 22", "John 18-19", "Psalm 16", "John 20"]
    start = date(2027, 2, 10)
    lent = [(start + timedelta(days=i), t) for i, t in enumerate(lent_texts)]
    assert lent[-1][0] == date(2027, 3, 28) and lent[-4][0] == date(2027, 3, 25) and lent[-3][0] == date(2027, 3, 26)
    pdf("advent-and-lent-reading-plans", "Advent 2026 and Lent 2027 Reading Plans", [
        "Advent: from the first promise to the manger, one chapter a day, December 1 to 25.",
        "Lent: Ash Wednesday, February 10, to Easter Sunday, March 28, 2027, through Luke and John."],
        [("Advent 2026", [(short(d), t) for d, t in adv]),
         ("Lent 2027", [(short(d), t) for d, t in lent])])
    write_include("advent-2026-plan", boxed(table([(long_(d), t) for d, t in adv])))
    write_include("lent-2027-plan", boxed(table([(long_(d), t) for d, t in lent])))

    # Bible stories for kids and families
    stories = [
        ("God makes the world", "Genesis 1"), ("The first sin", "Genesis 3"), ("Noah and the flood", "Genesis 6-9"),
        ("The tower of Babel", "Genesis 11"), ("God's promise to Abraham", "Genesis 12; 15"), ("Isaac is born", "Genesis 21"),
        ("Jacob and Esau", "Genesis 25; 27"), ("Joseph and his brothers", "Genesis 37"), ("Joseph forgives", "Genesis 45"),
        ("Baby Moses", "Exodus 2"), ("The burning bush", "Exodus 3"), ("The Passover", "Exodus 12"),
        ("Crossing the Red Sea", "Exodus 14"), ("Bread from heaven", "Exodus 16"), ("The Ten Commandments", "Exodus 20"),
        ("Rahab and the spies", "Joshua 2"), ("The walls of Jericho", "Joshua 6"), ("Gideon", "Judges 6-7"),
        ("Samson", "Judges 16"), ("Ruth and Naomi", "Ruth 1-2"), ("God calls Samuel", "1 Samuel 3"),
        ("David and Goliath", "1 Samuel 17"), ("David and Jonathan", "1 Samuel 20"), ("Solomon asks for wisdom", "1 Kings 3"),
        ("Elijah on Mount Carmel", "1 Kings 18"), ("Naaman is healed", "2 Kings 5"), ("Brave Queen Esther", "Esther 4-5"),
        ("The fiery furnace", "Daniel 3"), ("Daniel and the lions", "Daniel 6"), ("Jonah", "Jonah 1-4"),
        ("The Lord is my shepherd", "Psalm 23"), ("Jesus is born", "Luke 2"), ("The wise men", "Matthew 2"),
        ("Jesus is baptized", "Matthew 3"), ("Jesus calls fishermen", "Luke 5"), ("Water into wine", "John 2"),
        ("Jesus teaches on the mountain", "Matthew 5"), ("Jesus calms the storm", "Mark 4"), ("Five loaves and two fish", "John 6"),
        ("The good Samaritan", "Luke 10"), ("The lost sheep and the lost son", "Luke 15"), ("Jesus welcomes children", "Mark 10"),
        ("Zacchaeus", "Luke 19"), ("Lazarus lives", "John 11"), ("Palm Sunday", "Matthew 21"), ("The Last Supper", "Luke 22"),
        ("The cross", "Luke 23"), ("He is risen", "Matthew 28"), ("Breakfast by the sea", "John 21"),
        ("The Holy Spirit comes", "Acts 2"), ("Paul and Silas sing in prison", "Acts 16"), ("A new heaven and earth", "Revelation 21"),
    ]
    assert len(stories) == 52
    rows = [(f"Week {i + 1}", f"{s}: {r}") for i, (s, r) in enumerate(stories)]
    pdf("bible-stories-for-kids-52-weeks", "52 Bible Stories for Kids and Families", [
        "One story a week for a year, from creation to the new creation.",
        "Read it together, ask one question, and tick the box."], [("Weeks 1-26", rows[:26]), ("Weeks 27-52", rows[26:])])
    write_include("kids-52-weeks-plan", boxed(table([(f"Week {i + 1}", f"{s} ({r})") for i, (s, r) in enumerate(stories)], ("Week", "Story"))))
    print(sorted(p.name for p in DOWNLOADS.iterdir()))
    print(sorted(p.name for p in INCLUDES.iterdir()))


if __name__ == "__main__":
    main()
