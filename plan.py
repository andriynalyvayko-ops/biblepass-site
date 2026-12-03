"""Bible in a Year reading plan: all 1,189 chapters, Genesis to Revelation, over the 365 days of a year.

Pure Python, no dependencies: build.py uses it for the web page, scripts/make_plan_pdf.py for the PDF.
"""
from datetime import date, timedelta

BOOKS = [
    ("Genesis", 50), ("Exodus", 40), ("Leviticus", 27), ("Numbers", 36), ("Deuteronomy", 34),
    ("Joshua", 24), ("Judges", 21), ("Ruth", 4), ("1 Samuel", 31), ("2 Samuel", 24),
    ("1 Kings", 22), ("2 Kings", 25), ("1 Chronicles", 29), ("2 Chronicles", 36), ("Ezra", 10),
    ("Nehemiah", 13), ("Esther", 10), ("Job", 42), ("Psalms", 150), ("Proverbs", 31),
    ("Ecclesiastes", 12), ("Song of Solomon", 8), ("Isaiah", 66), ("Jeremiah", 52), ("Lamentations", 5),
    ("Ezekiel", 48), ("Daniel", 12), ("Hosea", 14), ("Joel", 3), ("Amos", 9),
    ("Obadiah", 1), ("Jonah", 4), ("Micah", 7), ("Nahum", 3), ("Habakkuk", 3),
    ("Zephaniah", 3), ("Haggai", 2), ("Zechariah", 14), ("Malachi", 4),
    ("Matthew", 28), ("Mark", 16), ("Luke", 24), ("John", 21), ("Acts", 28),
    ("Romans", 16), ("1 Corinthians", 16), ("2 Corinthians", 13), ("Galatians", 6), ("Ephesians", 6),
    ("Philippians", 4), ("Colossians", 4), ("1 Thessalonians", 5), ("2 Thessalonians", 3), ("1 Timothy", 6),
    ("2 Timothy", 4), ("Titus", 3), ("Philemon", 1), ("Hebrews", 13), ("James", 5),
    ("1 Peter", 5), ("2 Peter", 3), ("1 John", 5), ("2 John", 1), ("3 John", 1),
    ("Jude", 1), ("Revelation", 22),
]
CHAPTERS = [(book, ch) for book, n in BOOKS for ch in range(1, n + 1)]
SIZES = dict(BOOKS)
assert len(BOOKS) == 66 and len(CHAPTERS) == 1189


def label(chapters):
    """[("Genesis", 50), ("Exodus", 1), ("Exodus", 2)] -> "Genesis 50; Exodus 1-2"."""
    parts, i = [], 0
    while i < len(chapters):
        book, first = chapters[i]
        last = first
        while i + 1 < len(chapters) and chapters[i + 1][0] == book:
            i += 1
            last = chapters[i][1]
        if SIZES[book] == 1:
            parts.append(book)
        elif first == last:
            parts.append(f"{'Psalm' if book == 'Psalms' else book} {first}")
        else:
            parts.append(f"{book} {first}-{last}")
        i += 1
    return "; ".join(parts)


def plan(year):
    """365 daily readings starting January 1. Returns a list of (date, label, number_of_chapters)."""
    start = date(year, 1, 1)
    days = 365
    total = len(CHAPTERS)
    out = []
    for d in range(days):
        a = round(d * total / days)
        b = round((d + 1) * total / days)
        part = CHAPTERS[a:b]
        out.append((start + timedelta(days=d), label(part), len(part)))
    return out


def month_spans(year):
    """{month number: "Genesis 1 to Leviticus 11"}: where each month starts and ends."""
    start = date(year, 1, 1)
    total, spans = len(CHAPTERS), {}
    for d in range(365):
        m = (start + timedelta(days=d)).month
        a, b = round(d * total / 365), round((d + 1) * total / 365)
        first, last = spans.get(m, (CHAPTERS[a], None))[0], CHAPTERS[b - 1]
        spans[m] = (first, last)

    def one(c):
        book, ch = c
        return book if SIZES[book] == 1 else f"{'Psalm' if book == 'Psalms' else book} {ch}"
    return {m: f"{one(f)} to {one(l)}" for m, (f, l) in spans.items()}


def months(year):
    """{month number: [(date, label, n), ...]}"""
    res = {}
    for row in plan(year):
        res.setdefault(row[0].month, []).append(row)
    return res


if __name__ == "__main__":
    p = plan(2027)
    print(len(p), sum(r[2] for r in p), min(r[2] for r in p), max(r[2] for r in p))
    for m, rows in months(2027).items():
        print(rows[0][0].strftime("%B"), "|", rows[0][1], "...", rows[-1][1])


# ------------------------------------------------------------ other orders and lengths
def seq(*parts):
    """seq(("Genesis", 1, 11), ("Job",), ...) -> list of (book, chapter). A part with only a book means the whole book."""
    out = []
    for part in parts:
        book = part[0]
        a, b = (part[1], part[2]) if len(part) == 3 else (1, SIZES[book])
        assert book in SIZES and 1 <= a <= b <= SIZES[book], part
        out += [(book, c) for c in range(a, b + 1)]
    return out


CHRONOLOGICAL = seq(
    ("Genesis", 1, 11), ("Job",), ("Genesis", 12, 50), ("Exodus",), ("Leviticus",), ("Numbers",), ("Deuteronomy",),
    ("Joshua",), ("Judges",), ("Ruth",), ("1 Samuel",), ("1 Chronicles", 1, 10), ("2 Samuel",), ("1 Chronicles", 11, 29),
    ("Psalms",), ("1 Kings", 1, 4), ("Proverbs",), ("Song of Solomon",), ("1 Kings", 5, 11), ("2 Chronicles", 1, 9),
    ("Ecclesiastes",), ("1 Kings", 12, 22), ("2 Chronicles", 10, 20), ("Obadiah",), ("2 Kings", 1, 8),
    ("2 Chronicles", 21, 22), ("2 Kings", 9, 14), ("2 Chronicles", 23, 25), ("Joel",), ("Jonah",), ("Amos",), ("Hosea",),
    ("2 Kings", 15, 16), ("2 Chronicles", 26, 28), ("Isaiah", 1, 39), ("Micah",), ("2 Kings", 17, 20),
    ("2 Chronicles", 29, 32), ("Isaiah", 40, 66), ("2 Kings", 21, 21), ("2 Chronicles", 33, 33), ("Nahum",),
    ("2 Kings", 22, 23), ("2 Chronicles", 34, 35), ("Zephaniah",), ("Habakkuk",), ("Jeremiah",), ("2 Kings", 24, 25),
    ("2 Chronicles", 36, 36), ("Lamentations",), ("Ezekiel",), ("Daniel",), ("Ezra", 1, 6), ("Haggai",), ("Zechariah",),
    ("Esther",), ("Ezra", 7, 10), ("Nehemiah",), ("Malachi",),
    ("Matthew",), ("Mark",), ("Luke",), ("John",), ("Acts", 1, 14), ("James",), ("Galatians",), ("Acts", 15, 18),
    ("1 Thessalonians",), ("2 Thessalonians",), ("Acts", 19, 20), ("1 Corinthians",), ("2 Corinthians",), ("Romans",),
    ("Acts", 21, 28), ("Ephesians",), ("Philippians",), ("Colossians",), ("Philemon",), ("1 Timothy",), ("Titus",),
    ("1 Peter",), ("2 Timothy",), ("2 Peter",), ("Hebrews",), ("Jude",), ("1 John",), ("2 John",), ("3 John",),
    ("Revelation",),
)
assert sorted(CHRONOLOGICAL) == sorted(CHAPTERS) and len(CHRONOLOGICAL) == 1189

NEW_TESTAMENT = CHAPTERS[CHAPTERS.index(("Matthew", 1)):]
GOSPELS = seq(("Matthew",), ("Mark",), ("Luke",), ("John",))


def split(chapters, parts):
    """Spread the chapters evenly over `parts` readings; returns [label, ...]."""
    total = len(chapters)
    return [label(chapters[round(i * total / parts):round((i + 1) * total / parts)]) for i in range(parts)]


def dated(chapters, year):
    start = date(year, 1, 1)
    return [(start + timedelta(days=i), text) for i, text in enumerate(split(chapters, 365))]


def by_month(rows):
    res = {}
    for d, text in rows:
        res.setdefault(d.month, []).append((d, text))
    return res


def spans(chapters, year):
    """{month: "Genesis 1 to Leviticus 11"} for a dated plan of 365 readings."""
    start, total, res = date(year, 1, 1), len(chapters), {}
    for i in range(365):
        m = (start + timedelta(days=i)).month
        a, b = round(i * total / 365), round((i + 1) * total / 365)
        first = res.get(m, (chapters[a], None))[0]
        res[m] = (first, chapters[b - 1])

    def one(c):
        book, ch = c
        return book if SIZES[book] == 1 else f"{'Psalm' if book == 'Psalms' else book} {ch}"
    return {m: f"{one(f)} to {one(l)}" for m, (f, l) in res.items()}
