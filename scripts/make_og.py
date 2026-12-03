#!/usr/bin/env python3
"""Makes the 1200x630 social images in static/og/ for the home page, the blog, and every
article and page. Run from the repository root:  python3 scripts/make_og.py
"""
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "static" / "og"
BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
REGULAR = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
NAVY, NAVY2, GOLD, CREAM = (23, 20, 46), (46, 40, 96), (217, 158, 38), (237, 230, 211)


def wrap(draw, text, font, width):
    lines, line = [], ""
    for word in text.split():
        test = f"{line} {word}".strip()
        if draw.textlength(test, font=font) <= width:
            line = test
        else:
            lines.append(line)
            line = word
    return lines + [line]


def image(name, kicker, title, screen):
    W, H = 1200, 630
    img = Image.new("RGB", (W, H), NAVY)
    grad = Image.linear_gradient("L").rotate(-60, expand=True).resize((W, H))
    img = Image.composite(Image.new("RGB", (W, H), NAVY2), img, grad)
    d = ImageDraw.Draw(img)
    icon = Image.open(ROOT / "static" / "logo-512.png").convert("RGB").resize((64, 64))
    mask = Image.new("L", (64, 64), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, 63, 63), 15, fill=255)
    img.paste(icon, (64, 60), mask)
    d.text((146, 74), "BiblePass", font=ImageFont.truetype(BOLD, 34), fill="white")
    text_w = 660
    d.text((64, 176), kicker.upper(), font=ImageFont.truetype(BOLD, 22), fill=GOLD)
    size = 60
    while True:
        font = ImageFont.truetype(BOLD, size)
        lines = wrap(d, title, font, text_w)
        if len(lines) * size * 1.15 <= 300 or size <= 36:
            break
        size -= 2
    y = 218
    for line in lines:
        d.text((64, y), line, font=font, fill="white")
        y += int(size * 1.15)
    d.text((64, 556), "biblepass.app", font=ImageFont.truetype(REGULAR, 24), fill=CREAM)
    # phone
    shot = Image.open(ROOT / "static" / "images" / f"{screen}.webp").convert("RGB")
    pw = 300
    ph = int(shot.height * pw / shot.width)
    shot = shot.resize((pw, ph))
    frame = Image.new("RGB", (pw + 20, ph + 20), (13, 11, 26))
    fm = Image.new("L", frame.size, 0)
    ImageDraw.Draw(fm).rounded_rectangle((0, 0, frame.width - 1, frame.height - 1), 44, fill=255)
    sm = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(sm).rounded_rectangle((0, 0, pw - 1, ph - 1), 36, fill=255)
    frame.paste(shot, (10, 10), sm)
    img.paste(frame, (W - pw - 90, 70), fm)
    img.save(OUT / f"{name}.png", optimize=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    image("home", "Screen time app for iPhone", "Read what matters first, scroll after", "home")
    image("blog", "Free Bible reading plans", "Plans, habits and less time on your phone", "reading")
    screens = {"Reading plans": "reading", "Reading habit": "home", "Screen time": "pick-apps", "Using the app": "books"}
    for folder in ("articles", "pages"):
        for f in sorted((ROOT / "content" / folder).glob("*.md")):
            head = f.read_text().split("---")[1]
            field = lambda k: (re.search(rf'^{k}:\s*"(.*)"\s*$', head, re.M) or [None, ""])[1]
            title = field("card_title") or field("title")
            topic = field("topic")
            image(f.stem, topic if folder == "articles" else "BiblePass", title, screens.get(topic, "reading"))
    print(sorted(p.name for p in OUT.iterdir()))


if __name__ == "__main__":
    main()
