#!/usr/bin/env python3
"""Draw the 29 November 2026 world-news front page (1024x1024 PNG).

Deterministic: fixed strings, fixed geometry, no randomness, no network,
no system time. Run: python3 draw.py  ->  writes entry.png next to itself.

Stories (all reported on 29 November 2026, events of 28-29 November):
- Spain: snap general election on Sunday 29 November; 38.6m eligible;
  Sanchez fights to stay PM as polls favour the conservative People's Party.
- Los Angeles: magnitude 5.0 quake off Manhattan Beach; Delta flight aborts
  landing at LAX; refinery near the airport in a safety burn-off.
- Afghanistan: explosion near a school in Kunar kills at least 10, injures 110.
- Also: Taiwan local elections, Israel unity talks, Ukraine drone strikes,
  Strait of Hormuz, Argentina's Sea Lion tribunal loss, SpaceX approval.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
PAPER = (248, 244, 233)
INK = (17, 17, 17)
RED = (163, 22, 33)
NAVY = (31, 78, 121)
GOLD = (201, 162, 39)
SLATE = (51, 65, 85)
GREY = (90, 90, 90)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill=INK, leading=None):
    if leading is None:
        leading = int(fnt.size * 1.28)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def centered(draw, text, cx, y, fnt, fill=INK):
    w = draw.textlength(text, font=fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # Outer frame: double rule.
    d.rectangle([10, 10, W - 11, H - 11], outline=INK, width=3)
    d.rectangle([20, 20, W - 21, H - 21], outline=INK, width=1)

    # ---- Masthead ----
    f_kick = font(SANS_B, 20)
    f_name = font(SERIF_B, 64)
    f_date = font(SANS_B, 26)
    centered(d, "ONE IMAGE  •  THE DAY'S NEWS FROM EVERY CONTINENT", W // 2, 36, f_kick, RED)
    centered(d, "THE WORLD TODAY", W // 2, 62, f_name, INK)
    centered(d, "SUNDAY  29  NOVEMBER  2026", W // 2, 138, f_date, INK)
    d.line([(36, 176), (W - 36, 176)], fill=INK, width=3)
    d.line([(36, 182), (W - 36, 182)], fill=INK, width=1)

    # ---- Lead story: Spain votes ----
    f_h1 = font(SERIF_B, 44)
    f_sub = font(SANS, 23)
    y = 198
    centered(d, "SPAIN VOTES TODAY", W // 2, y, f_h1, INK)
    centered(d, "38.6 MILLION TO DECIDE", W // 2, y + 52, f_h1, RED)
    sub = "Snap general election: Pedro Sanchez fights to stay prime minister"
    sub2 = "as the polls favour the conservative People's Party."
    centered(d, sub, W // 2, y + 108, f_sub, INK)
    centered(d, sub2, W // 2, y + 136, f_sub, INK)

    # Ballot-box pictogram, centred below the sub-head.
    bx, by = 437, 398
    d.rectangle([bx + 43, by - 34, bx + 107, by + 2], fill=(255, 255, 255), outline=INK, width=2)
    d.line([(bx + 53, by - 14), (bx + 68, by + 1)], fill=RED, width=4)
    d.line([(bx + 68, by + 1), (bx + 97, by - 28)], fill=RED, width=4)
    d.line([(bx + 53, by - 26), (bx + 97, by - 26)], fill=(150, 150, 150), width=2)
    d.rectangle([bx, by, bx + 150, by + 68], fill=NAVY, outline=INK, width=2)
    d.rectangle([bx + 30, by + 8, bx + 120, by + 16], fill=(255, 255, 255))
    d.text((bx + 48, by + 28), "VOTE", font=font(SANS_B, 22), fill=(255, 255, 255))
    f_chip = font(SANS_B, 17)
    centered(d, "38.6 MILLION ELIGIBLE  •  POLLS FAVOUR THE PEOPLE'S PARTY",
             W // 2, 476, f_chip, INK)
    d.line([(36, 500), (W - 36, 500)], fill=INK, width=2)

    # ---- Two middle columns: LA quake (left) and Kunar blast (right) ----
    col_y = 516
    mid_x = W // 2
    d.line([(mid_x, col_y), (mid_x, col_y + 244)], fill=INK, width=1)

    f_h2 = font(SERIF_B, 27)
    f_body = font(SANS, 18)

    # Left: Los Angeles earthquake.
    lx = 36
    lw = mid_x - lx - 24
    d.text((lx, col_y), "QUAKE SHAKES", font=f_h2, fill=NAVY)
    d.text((lx, col_y + 34), "LOS ANGELES", font=f_h2, fill=NAVY)
    body = ("A magnitude 5.0 tremor off Manhattan Beach shakes Southern "
            "California. A Delta flight aborts its landing at LAX as a "
            "refinery near the airport vents gas in a safety burn-off.")
    draw_lines(d, wrap(d, body, f_body, lw), lx, col_y + 76, f_body, leading=23)
    # Seismograph zigzag below the text.
    sx, sy = lx + 10, col_y + 186
    pts = [(sx, sy), (sx + 30, sy), (sx + 42, sy - 26), (sx + 56, sy + 12),
           (sx + 68, sy - 34), (sx + 82, sy + 16), (sx + 96, sy - 10),
           (sx + 110, sy), (sx + 150, sy), (sx + 162, sy - 20),
           (sx + 176, sy + 8), (sx + 190, sy), (sx + 230, sy),
           (sx + 244, sy - 14), (sx + 258, sy + 6), (sx + 290, sy),
           (sx + 330, sy), (sx + 344, sy - 18), (sx + 358, sy + 10),
           (sx + 372, sy), (sx + 420, sy)]
    d.line(pts, fill=RED, width=3)
    d.line([(sx, sy + 26), (sx + 420, sy + 26)], fill=SLATE, width=1)

    # Right: Kunar school blast.
    rx = mid_x + 24
    rw = W - 36 - rx
    d.text((rx, col_y), "SCHOOL BLAST", font=f_h2, fill=RED)
    d.text((rx, col_y + 34), "KILLS 10 IN KUNAR", font=f_h2, fill=RED)
    body2 = ("An explosion near a school in Afghanistan's Kunar province "
             "kills at least 10 people and injures 110, most of them "
             "children, officials say.")
    draw_lines(d, wrap(d, body2, f_body, rw), rx, col_y + 76, f_body, leading=23)
    # Stat boxes below the text.
    sy2 = col_y + 172
    d.rectangle([rx, sy2, rx + 200, sy2 + 52], fill=RED)
    d.rectangle([rx + 212, sy2, rx + 440, sy2 + 52], fill=NAVY)
    d.text((rx + 14, sy2 + 13), "10 KILLED", font=font(SANS_B, 22), fill=(255, 255, 255))
    d.text((rx + 226, sy2 + 13), "110 INJURED", font=font(SANS_B, 22), fill=(255, 255, 255))

    d.line([(36, 772), (W - 36, 772)], fill=INK, width=2)

    # ---- Also today strip ----
    ay = 784
    f_h3 = font(SANS_B, 22)
    d.text((36, ay), "ALSO ON 29 NOVEMBER", font=f_h3, fill=RED)
    d.line([(36, ay + 30), (W - 36, ay + 30)], fill=INK, width=1)
    items = [
        ("TAIWAN", "DPP gains six mayor and county chiefs in local polls; KMT holds Taipei."),
        ("ISRAEL", "Netanyahu offers rival Eisenkot first turn as PM; unity talks open today."),
        ("UKRAINE", "Russian drones kill 10 civilians, seven in Nizhyn; Moscow claims 1,246 downed."),
        ("HORMUZ", "Iran army chief: strait \u201cremains closed\u201d until its terms are met."),
        ("ARGENTINA", "Tribunal rejects bid to halt Sea Lion oil drilling off the Falklands."),
        ("SPACEX", "US clears SpaceX to launch up to 1m satellites for orbital AI data centres."),
    ]
    iy = ay + 42
    f_item = font(SANS, 18)
    f_item_b = font(SANS_B, 18)
    for lead, text in items:
        d.rectangle([36, iy + 3, 48, iy + 15], fill=NAVY)
        d.text((56, iy), lead, font=f_item_b, fill=INK)
        lead_w = d.textlength(lead + "  ", font=f_item_b)
        draw_lines(d, wrap(d, text, f_item, W - 36 - 56 - lead_w),
                   56 + lead_w, iy, f_item, leading=22)
        iy += 24

    # ---- Footer ----
    d.line([(36, 972), (W - 36, 972)], fill=INK, width=1)
    f_foot = font(SANS, 15)
    centered(d, "Sources: Reuters, Associated Press, Agence France-Presse, The Hindu, The Manila Times.",
             W // 2, 980, f_foot, GREY)

    img.save(OUT, format="PNG", optimize=True)


if __name__ == "__main__":
    main()
    print("wrote", OUT)
