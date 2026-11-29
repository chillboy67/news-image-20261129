#!/usr/bin/env python3
"""Render the 29 November 2026 world-news front page as a 1024x1024 PNG.

The picture is a newspaper front page: a masthead, a lead story on
Spain's snap election, two columns on the Los Angeles quake and the
Kunar school blast, then a strip of six shorter briefs and a sources
footer at the bottom.

Everything here is fixed: the same strings, the same geometry, no
clock, no randomness, no network. Running this file writes entry.png
beside it, and running it again writes the identical bytes.

Facts shown (all first reported on 29 November 2026):
  * Spain holds a snap general election; 38.6 million people can vote,
    and Pedro Sanchez is fighting to stay prime minister while the
    polls favour the conservative People's Party.
  * A magnitude 5.0 quake off Manhattan Beach shakes Los Angeles; a
    Delta flight aborts its landing at LAX and a refinery near the
    airport vents gas in a safety burn-off.
  * An explosion near a school in Kunar, Afghanistan, kills at least
    10 people and injures 110, most of them children.
  * Plus six briefs: Taiwan local polls, Israel unity talks, Ukraine
    drone strikes, the Strait of Hormuz, Argentina's Sea Lion tribunal
    loss and a SpaceX satellite approval.
"""

import os

from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
TARGET = os.path.join(BASE, "entry.png")

PAGE_W, PAGE_H = 1024, 1024
MARGIN = 34
CENTRE_X = PAGE_W // 2

PALETTE = {
    "paper": (248, 244, 233),
    "ink": (17, 17, 17),
    "red": (163, 22, 33),
    "navy": (31, 78, 121),
    "gold": (201, 162, 39),
    "slate": (51, 65, 85),
    "grey": (90, 90, 90),
    "white": (255, 255, 255),
    "pale_grey": (150, 150, 150),
}

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
FACES = {
    ("serif", True): "DejaVuSerif-Bold.ttf",
    ("serif", False): "DejaVuSerif.ttf",
    ("sans", True): "DejaVuSans-Bold.ttf",
    ("sans", False): "DejaVuSans.ttf",
}

# Vertical positions for each band of the page, in pixels from the top.
LAYOUT = {
    "kicker_y": 34,
    "name_y": 60,
    "date_y": 134,
    "masthead_rules": (172, 178),
    "lead_y": 192,
    "ballot_top": 396,
    "chip_y": 474,
    "lead_rule_y": 498,
    "columns_y": 510,
    "briefs_y": 780,
    "footer_rule_y": 972,
    "footer_y": 980,
}

MASTHEAD = {
    "kicker": "ONE IMAGE  •  THE DAY'S NEWS FROM EVERY CONTINENT",
    "name": "THE WORLD TODAY",
    "date": "SUNDAY  29  NOVEMBER  2026",
}

LEAD = {
    "headline": ["SPAIN VOTES TODAY", "38.6 MILLION TO DECIDE"],
    "standfirst": (
        "Snap general election: Pedro Sanchez fights to stay prime minister "
        "as the polls favour the conservative People's Party."
    ),
    "chip": "38.6 MILLION ELIGIBLE  •  POLLS FAVOUR THE PEOPLE'S PARTY",
}

COLUMNS = [
    {
        "headline": ["QUAKE SHAKES", "LOS ANGELES"],
        "colour": "navy",
        "body": (
            "A magnitude 5.0 tremor off Manhattan Beach shakes Southern "
            "California. A Delta flight aborts its landing at LAX while a "
            "refinery near the airport vents gas in a safety burn-off."
        ),
        "art": "seismograph",
        "stats": None,
    },
    {
        "headline": ["SCHOOL BLAST", "KILLS 10 IN KUNAR"],
        "colour": "red",
        "body": (
            "An explosion near a school in Afghanistan's Kunar province "
            "kills at least 10 people and injures 110, most of them "
            "children, officials say."
        ),
        "art": "stats",
        "stats": [("10 KILLED", "red", 200), ("110 INJURED", "navy", 228)],
    },
]

BRIEFS = [
    {
        "tag": "TAIWAN",
        "text": "DPP gains six mayor and county chiefs in local polls; KMT holds Taipei.",
    },
    {
        "tag": "ISRAEL",
        "text": "Netanyahu offers rival Eisenkot first turn as PM; unity talks open today.",
    },
    {
        "tag": "UKRAINE",
        "text": "Russian drones kill 10 civilians, seven in Nizhyn; Moscow claims 1,246 downed.",
    },
    {
        "tag": "HORMUZ",
        "text": "Iran army chief: strait \u201cremains closed\u201d until its terms are met.",
    },
    {
        "tag": "ARGENTINA",
        "text": "Tribunal rejects bid to halt Sea Lion oil drilling off the Falklands.",
    },
    {
        "tag": "SPACEX",
        "text": "US clears SpaceX to launch up to 1m satellites for orbital AI data centres.",
    },
]

FOOTER = (
    "Sources: Reuters, Associated Press, Agence France-Presse, "
    "The Hindu, The Manila Times."
)

# Seismograph trace, as (horizontal offset, vertical offset) pairs from
# the start of the baseline. The trace runs left to right with a few
# sharp spikes, then settles back to flat.
SPIKES = [
    (30, 0), (42, -18), (56, 8), (68, -20), (82, 12), (96, -8),
    (110, 0), (150, 0), (162, -14), (176, 6), (190, 0), (230, 0),
    (244, -10), (258, 5), (290, 0), (330, 0), (344, -12),
    (358, 7), (372, 0), (420, 0),
]


def typeface(kind, size, bold=False):
    """Load a DejaVu face: kind is 'serif' or 'sans'."""
    name = FACES[(kind, bold)]
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def split_lines(canvas, text, face, width):
    """Greedy word wrap: break text into lines no wider than width."""
    rows = []
    current = ""
    for word in text.split():
        trial = f"{current} {word}".strip()
        if canvas.textlength(trial, font=face) <= width:
            current = trial
        else:
            if current:
                rows.append(current)
            current = word
    if current:
        rows.append(current)
    return rows


def paint_paragraph(canvas, rows, x, y, face, colour, gap=None):
    """Paint lines top to bottom; return the y just past the last line."""
    step = gap if gap is not None else int(face.size * 1.28)
    for row in rows:
        canvas.text((x, y), row, font=face, fill=colour)
        y += step
    return y


def paint_centred(canvas, text, centre_x, y, face, colour):
    """Paint one line centred on centre_x."""
    width = canvas.textlength(text, font=face)
    canvas.text((centre_x - width / 2, y), text, font=face, fill=colour)


def paint_rule(canvas, y, weight=1, colour="ink"):
    """A horizontal rule across the text area."""
    canvas.line(
        [(MARGIN, y), (PAGE_W - MARGIN, y)],
        fill=PALETTE[colour],
        width=weight,
    )


def paint_frame(canvas):
    """The double border around the whole page."""
    for inset, weight in ((10, 3), (20, 1)):
        canvas.rectangle(
            [inset, inset, PAGE_W - inset - 1, PAGE_H - inset - 1],
            outline=PALETTE["ink"],
            width=weight,
        )


def paint_masthead(canvas):
    """Kicker, paper name, date and the double rule underneath."""
    kicker = typeface("sans", 20, bold=True)
    paint_centred(
        canvas, MASTHEAD["kicker"], CENTRE_X, LAYOUT["kicker_y"],
        kicker, PALETTE["red"],
    )
    name = typeface("serif", 64, bold=True)
    paint_centred(
        canvas, MASTHEAD["name"], CENTRE_X, LAYOUT["name_y"],
        name, PALETTE["ink"],
    )
    date = typeface("sans", 26, bold=True)
    paint_centred(
        canvas, MASTHEAD["date"], CENTRE_X, LAYOUT["date_y"],
        date, PALETTE["ink"],
    )
    paint_rule(canvas, LAYOUT["masthead_rules"][0], weight=3)
    paint_rule(canvas, LAYOUT["masthead_rules"][1], weight=1)


def paint_ballot(canvas, cx, top):
    """A ballot box with a ticked slip of paper poking out of its slot."""
    ink = PALETTE["ink"]
    red = PALETTE["red"]
    navy = PALETTE["navy"]
    white = PALETTE["white"]
    # The slip of paper, with a red tick on it.
    canvas.rectangle(
        [cx - 32, top - 34, cx + 32, top + 2],
        fill=white, outline=ink, width=2,
    )
    canvas.line([(cx - 22, top - 14), (cx - 7, top + 1)], fill=red, width=4)
    canvas.line([(cx - 7, top + 1), (cx + 22, top - 28)], fill=red, width=4)
    canvas.line(
        [(cx - 22, top - 26), (cx + 22, top - 26)],
        fill=PALETTE["pale_grey"], width=2,
    )
    # The box itself, with its slot and a VOTE label.
    canvas.rectangle(
        [cx - 75, top, cx + 75, top + 68],
        fill=navy, outline=ink, width=2,
    )
    canvas.rectangle([cx - 45, top + 8, cx + 45, top + 16], fill=white)
    label_face = typeface("sans", 22, bold=True)
    label = "VOTE"
    label_w = canvas.textlength(label, font=label_face)
    canvas.text(
        (cx - label_w / 2, top + 28), label,
        font=label_face, fill=white,
    )


def paint_lead(canvas):
    """The Spain election story: headline, standfirst, ballot art, chip."""
    top = LAYOUT["lead_y"]
    big = typeface("serif", 44, bold=True)
    paint_centred(
        canvas, LEAD["headline"][0], CENTRE_X, top,
        big, PALETTE["ink"],
    )
    paint_centred(
        canvas, LEAD["headline"][1], CENTRE_X, top + 52,
        big, PALETTE["red"],
    )
    stand = typeface("sans", 23)
    rows = split_lines(canvas, LEAD["standfirst"], stand, 920)
    y = top + 108
    for row in rows:
        paint_centred(canvas, row, CENTRE_X, y, stand, PALETTE["ink"])
        y += 30
    paint_ballot(canvas, CENTRE_X, LAYOUT["ballot_top"])
    chip = typeface("sans", 17, bold=True)
    paint_centred(
        canvas, LEAD["chip"], CENTRE_X, LAYOUT["chip_y"],
        chip, PALETTE["ink"],
    )
    paint_rule(canvas, LAYOUT["lead_rule_y"], weight=2)


def paint_seismograph(canvas, x, baseline):
    """A red zigzag trace above a thin slate baseline."""
    points = [(x, baseline)]
    for dx, dy in SPIKES:
        points.append((x + dx, baseline + dy))
    canvas.line(points, fill=PALETTE["red"], width=3)
    canvas.line(
        [(x, baseline + 26), (x + 420, baseline + 26)],
        fill=PALETTE["slate"], width=1,
    )


def paint_stats(canvas, x, y, chips):
    """A row of solid colour chips, each carrying a white number label."""
    face = typeface("sans", 22, bold=True)
    cursor = x
    for label, colour, width in chips:
        canvas.rectangle(
            [cursor, y, cursor + width, y + 50],
            fill=PALETTE[colour],
        )
        canvas.text(
            (cursor + 14, y + 13), label,
            font=face, fill=PALETTE["white"],
        )
        cursor += width + 12


def paint_columns(canvas):
    """Two stories side by side, split by a vertical rule."""
    top = LAYOUT["columns_y"]
    mid = PAGE_W // 2
    canvas.line(
        [(mid, top), (mid, top + 242)],
        fill=PALETTE["ink"], width=1,
    )
    head_face = typeface("serif", 27, bold=True)
    body_face = typeface("sans", 18)
    for index, column in enumerate(COLUMNS):
        if index == 0:
            x = MARGIN
            width = mid - MARGIN - 24
        else:
            x = mid + 24
            width = PAGE_W - MARGIN - x
        colour = PALETTE[column["colour"]]
        y = top
        for line in column["headline"]:
            canvas.text((x, y), line, font=head_face, fill=colour)
            y += 34
        rows = split_lines(canvas, column["body"], body_face, width)
        paint_paragraph(
            canvas, rows, x, y + 42, body_face, PALETTE["ink"], gap=22,
        )
        if column["art"] == "seismograph":
            # Baseline sits below the fourth body line, with the spikes
            # kept short so they clear the text above them.
            paint_seismograph(canvas, x + 10, top + 224)
        else:
            paint_stats(canvas, x, top + 176, column["stats"])
    paint_rule(canvas, top + 258, weight=2)


def paint_briefs(canvas):
    """The 'also today' strip: six one-line briefs with square bullets."""
    y = LAYOUT["briefs_y"]
    head = typeface("sans", 22, bold=True)
    canvas.text(
        (MARGIN, y), "ALSO ON 29 NOVEMBER",
        font=head, fill=PALETTE["red"],
    )
    paint_rule(canvas, y + 30, weight=1)
    tag_face = typeface("sans", 18, bold=True)
    text_face = typeface("sans", 18)
    y += 42
    for brief in BRIEFS:
        canvas.rectangle(
            [MARGIN, y + 3, MARGIN + 12, y + 15],
            fill=PALETTE["navy"],
        )
        tag = brief["tag"] + "  "
        canvas.text(
            (MARGIN + 22, y), brief["tag"],
            font=tag_face, fill=PALETTE["ink"],
        )
        lead_w = canvas.textlength(tag, font=tag_face)
        text_x = MARGIN + 22 + lead_w
        rows = split_lines(
            canvas, brief["text"], text_face,
            PAGE_W - MARGIN - text_x,
        )
        end = paint_paragraph(
            canvas, rows, text_x, y, text_face, PALETTE["ink"], gap=22,
        )
        y = max(y + 24, end + 2)


def paint_footer(canvas):
    """Rule plus the sources line at the bottom of the page."""
    paint_rule(canvas, LAYOUT["footer_rule_y"], weight=1)
    foot = typeface("sans", 15)
    paint_centred(
        canvas, FOOTER, CENTRE_X, LAYOUT["footer_y"],
        foot, PALETTE["grey"],
    )


def build():
    """Draw every band in order and save the finished front page."""
    sheet = Image.new("RGB", (PAGE_W, PAGE_H), PALETTE["paper"])
    canvas = ImageDraw.Draw(sheet)
    paint_frame(canvas)
    paint_masthead(canvas)
    paint_lead(canvas)
    paint_columns(canvas)
    paint_briefs(canvas)
    paint_footer(canvas)
    sheet.save(TARGET, format="PNG", optimize=True)


if __name__ == "__main__":
    build()
    print("wrote", TARGET)
