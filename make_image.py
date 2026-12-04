#!/usr/bin/env python3
"""Broadsheet generator for the make.fun news-image-20261203 entry.

Draws one dense newspaper front page that sums up Thursday 3 December 2026:
a masthead naming the day, one lead story, a day-at-a-glance strip, and the
day's stories grouped by region across three columns. The story slate lives
in stories.json beside this file (plain data gathered from the day's wire
reporting); everything drawn here is laid out from that data with PIL.

The page auto-fits: font sizes scale down in small steps until the tallest
column fits the space under the lead block, so no story can overflow the
page. Output is a 1024x1024 PNG, well under the 1 MiB gate cap.
"""

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
W = H = 1024
PAPER = (247, 242, 231)
INK = (20, 18, 14)
MUTED = (92, 84, 70)
ACCENT = (163, 22, 33)
RULE = (20, 18, 14)

SERIF_BLACK = "/usr/share/fonts/truetype/noto/NotoSerif-Black.ttf"
SERIF_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"


def font(path, size):
    return ImageFont.truetype(path, max(6, int(size)))


def wrap(draw, text, fnt, width):
    """Greedy word wrap measured in pixels against the given font."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_size(draw, text, path, start, width, minimum=10):
    """Largest font size (<= start) at which text fits on one line."""
    size = start
    while size > minimum and draw.textlength(text, font=font(path, size)) > width:
        size -= 1
    return size


def story_block(draw, story, x, y, width, scale, draw_it=True):
    """Height of one story; draws it when draw_it is set. Returns new y."""
    hf = font(SERIF_BOLD, 15.5 * scale)
    sf = font(SANS, 12.3 * scale)
    head_lines = wrap(draw, story["headline"], hf, width)
    body_lines = wrap(draw, story["summary"], sf, width)
    if draw_it:
        for line in head_lines:
            draw.text((x, y), line, font=hf, fill=INK)
            y += 16.8 * scale
        for line in body_lines:
            draw.text((x, y), line, font=sf, fill=(46, 42, 34))
            y += 14.2 * scale
    else:
        y += 16.8 * scale * len(head_lines) + 14.2 * scale * len(body_lines)
    return y + 6.5 * scale


def section_block(draw, section, x, y, width, scale, draw_it=True):
    """Height of a section header plus its stories. Returns new y."""
    bar_h = 21 * scale
    if draw_it:
        draw.rectangle([x, y, x + width, y + bar_h], fill=INK)
        draw.text((x + 6, y + 3.2 * scale), section["name"],
                  font=font(SANS_BOLD, 13 * scale), fill=PAPER)
    y += bar_h + 6 * scale
    for story in section["stories"]:
        y = story_block(draw, story, x, y, width, scale, draw_it)
    return y + 4 * scale


def split_columns(draw, sections, width, scale):
    """Greedy balanced split of the section list into three columns."""
    heights = [section_block(draw, s, 0, 0, width, scale, draw_it=False)
               for s in sections]
    target = sum(heights) / 3.0
    columns, cur, cur_h = [], [], 0.0
    for section, h in zip(sections, heights):
        if cur and cur_h + h > target and len(columns) < 2:
            columns.append(cur)
            cur, cur_h = [], 0.0
        cur.append(section)
        cur_h += h
    columns.append(cur)
    return columns


def render(scale):
    data = json.loads((HERE / "stories.json").read_text(encoding="utf-8"))
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    margin = 30
    inner = W - 2 * margin

    # ---- masthead ----
    draw.line([margin, 18, W - margin, 18], fill=RULE, width=3)
    small = font(SANS_BOLD, 12.5)
    left = "GLOBAL NEWS BROADSHEET"
    right = "ALL THE DAY'S NEWS ON ONE PAGE"
    draw.text((margin, 26), left, font=small, fill=MUTED)
    draw.text((W - margin - draw.textlength(right, font=small), 26),
              right, font=small, fill=MUTED)
    title = "THE WORLD IN ONE DAY"
    ts = fit_size(draw, title, SERIF_BLACK, 92, inner)
    draw.text((margin, 44), title, font=font(SERIF_BLACK, ts), fill=INK)
    y = 44 + ts + 8
    draw.line([margin, y, W - margin, y], fill=RULE, width=2)
    y += 7
    date_f = font(SERIF_BOLD, 25)
    draw.text((margin, y), data["date_line"], font=date_f, fill=ACCENT)
    meta = "Compiled from Reuters, AP, BBC, Al Jazeera and agency reports"
    mf = font(SANS, 12.5)
    draw.text((W - margin - draw.textlength(meta, font=mf), y + 9),
              meta, font=mf, fill=MUTED)
    y += 36
    draw.line([margin, y, W - margin, y], fill=RULE, width=3)
    y += 12

    # ---- lead story ----
    lead = data["lead"]
    draw.text((margin, y), lead["kicker"], font=font(SANS_BOLD, 14), fill=ACCENT)
    y += 21
    lf = font(SERIF_BOLD, 37)
    for line in wrap(draw, lead["headline"], lf, inner):
        draw.text((margin, y), line, font=lf, fill=INK)
        y += 41
    y += 2
    sf = font(SERIF, 14.5)
    for line in wrap(draw, lead["summary"], sf, inner):
        draw.text((margin, y), line, font=sf, fill=(40, 36, 28))
        y += 18
    y += 8

    # ---- day at a glance strip ----
    draw.rectangle([margin, y, W - margin, y + 1.5], fill=RULE)
    y += 7
    draw.text((margin, y), "THE DAY AT A GLANCE",
              font=font(SANS_BOLD, 12.5), fill=ACCENT)
    y += 17
    gf = font(SANS, 12.3)
    glance = "  ·  ".join(data["glance"])
    for line in wrap(draw, glance, gf, inner):
        draw.text((margin, y), line, font=gf, fill=(46, 42, 34))
        y += 15.5
    y += 6
    draw.rectangle([margin, y, W - margin, y + 1.5], fill=RULE)
    y += 12

    # ---- three columns of sections ----
    gutter = 22
    col_w = (inner - 2 * gutter) / 3.0
    columns = split_columns(draw, data["sections"], col_w, scale)
    bottom = H - 26
    deepest = y
    for idx, column in enumerate(columns):
        x = margin + idx * (col_w + gutter)
        if idx:
            draw.line([x - gutter / 2, y, x - gutter / 2, bottom],
                      fill=(196, 188, 168), width=1)
        cy = y
        for section in column:
            cy = section_block(draw, section, x, cy, col_w, scale)
        deepest = max(deepest, cy)
    return img, deepest


def main():
    # Render at shrinking scales and keep the first whose deepest column
    # still ends above the footer margin.
    scale = 1.02
    while scale > 0.60:
        img, deepest = render(scale)
        if deepest <= H - 24:
            img.save(HERE / "entry.png", optimize=True)
            print(f"scale {scale:.2f} fits (deepest column ends at "
                  f"{deepest:.0f}px); wrote entry.png")
            return
        scale -= 0.02
    raise SystemExit("slate does not fit even at minimum scale")


if __name__ == "__main__":
    main()
