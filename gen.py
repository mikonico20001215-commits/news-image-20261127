#!/usr/bin/env python3
"""Generate the 27 November 2026 newspaper front page (1024x1024 PNG).

Fresh build for make.fun news-image-20261127. All six stories were
fact-checked against AP / Reuters / CNN / Bloomberg reporting on
27 November 2026. Run: python3 gen.py  ->  writes entry.png next to itself.
"""
import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (248, 244, 233)
INK = (22, 22, 22)
RED = (178, 34, 34)
GREY = (90, 86, 76)
RULE = (60, 58, 50)
TICKER_BG = (26, 26, 26)
TICKER_FG = (245, 242, 232)
ACCENT = (34, 68, 120)

SERIF_B = "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf"
SERIF_I = "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf"
SANS_B = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap using real pixel widths."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        cur = ""
        for w in words:
            trial = (cur + " " + w).strip()
            if draw.textlength(trial, font=fnt) <= width:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


def draw_panel(draw, x, y, w, h, kicker, headline, body, source,
               head_size, body_size, inline_kicker=False):
    draw.rectangle([x, y, x + w, y + h], outline=RULE, width=2)
    pad = 16
    cx = x + pad
    cw = w - 2 * pad
    yy = y + 12
    hf = font(SERIF_B, head_size)
    if inline_kicker:
        # kicker and headline share one line: red tag, then headline
        kf = font(SANS_B, 15)
        kw = draw.textlength(kicker, font=kf)
        draw.text((cx, yy + 5), kicker, font=kf, fill=RED)
        for line in wrap(draw, headline, hf, cw - kw - 14):
            draw.text((cx + kw + 14, yy), line, font=hf, fill=INK)
            yy += head_size + 6
        yy += 4
    else:
        # kicker
        kf = font(SANS_B, 15)
        draw.text((cx, yy), kicker, font=kf, fill=RED)
        yy += 24
        # headline
        for line in wrap(draw, headline, hf, cw):
            draw.text((cx, yy), line, font=hf, fill=INK)
            yy += head_size + 6
        yy += 4
    # body
    bf = font(SERIF, body_size)
    for line in wrap(draw, body, bf, cw):
        draw.text((cx, yy), line, font=bf, fill=INK)
        yy += body_size + 6
    assert yy <= y + h - 28, f"panel overflow: {kicker} body ends at {yy}, panel ends {y + h}"
    # source, pinned to bottom
    sf = font(SANS, 13)
    draw.text((cx, y + h - 24), "Source: " + source, font=sf, fill=GREY)
    return yy


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # outer border
    d.rectangle([10, 10, W - 11, H - 11], outline=INK, width=3)
    d.rectangle([16, 16, W - 17, H - 17], outline=RULE, width=1)

    # ---- masthead ----
    cx = W // 2
    title_f = font(SERIF_B, 74)
    d.text((cx, 30), "THE WORLD TODAY", font=title_f, fill=INK, anchor="ma")
    d.line([(40, 122), (W - 40, 122)], fill=INK, width=3)
    d.line([(40, 127), (W - 40, 127)], fill=INK, width=1)
    date_f = font(SANS_B, 24)
    d.text((cx, 136), "FRIDAY, 27 NOVEMBER 2026", font=date_f, fill=INK, anchor="ma")
    sub_f = font(SERIF_I, 17)
    d.text((cx, 170), "Six stories that shaped the day  •  One page, the whole world",
           font=sub_f, fill=GREY, anchor="ma")
    d.line([(40, 200), (W - 40, 200)], fill=INK, width=2)

    # ---- lead story ----
    lead = draw_panel(
        d, 40, 212, W - 80, 156,
        "UNITED STATES  •  LEAD STORY",
        "Storms darken Thanksgiving across America",
        "Fierce storms cut power to more than 900,000 homes and businesses on "
        "Thanksgiving Day, flooding East Coast towns and forcing the first-ever "
        "postponement of New York's 100th Macy's parade.",
        "Associated Press / Reuters", 33, 17)

    # ---- 2x2 grid, stories 2-5 ----
    gy, gh = 380, 196
    gw = (W - 80 - 16) // 2
    draw_panel(d, 40, gy, gw, gh,
               "KUWAIT  •  GULF TENSIONS",
               "Two Italians killed in Kuwait drone strike",
               "Two Rheinmetall Italia technicians died when drones hit a Kuwaiti "
               "air-defence station. Kuwait and Italy blame Iran; Tehran denies any role.",
               "Reuters", 24, 15)
    draw_panel(d, 40 + gw + 16, gy, gw, gh,
               "SAUDI ARABIA  •  ENERGY",
               "Houthi strike hits Saudi refinery; worker killed",
               "A projectile hit Aramco's Jazan refinery on the Red Sea coast, killing "
               "a Nepali worker and halting some operations. The coalition blamed the Houthis.",
               "Reuters / Saudi Energy Ministry", 24, 15)
    gy2 = gy + gh + 12
    draw_panel(d, 40, gy2, gw, gh,
               "EUROPE  •  BRUSSELS",
               "EU summit ends with no budget deal",
               "After 12 hours of talks, EU leaders failed to agree the 2028-2034 budget. "
               "Twenty-four states backed a €45bn Ukraine loan for 2027; a decision is due in December.",
               "Reuters", 24, 15)
    draw_panel(d, 40 + gw + 16, gy2, gw, gh,
               "CONGO  •  HEALTH",
               "Ebola outbreak passes 12,000 cases",
               "Eastern Congo's Ebola outbreak has topped 12,021 cases — nearly half "
               "fatal — the fastest-growing on record, as fighting forces some responders to evacuate.",
               "Associated Press", 24, 15)

    # ---- story 6, full width ----
    y6 = gy2 + gh + 12
    draw_panel(d, 40, y6, W - 80, 124,
               "MARKETS  •  CHINA",
               "China stocks post best day in two years",
               "Shanghai jumped 4.2% and the CSI 300 rose 3.7% after Beijing pledged "
               "stronger state support for markets; the tech-heavy STAR 50 surged 15%.",
               "Reuters", 25, 16, inline_kicker=True)

    # ---- ticker ----
    ty = y6 + 124 + 12
    th = H - 40 - ty
    d.rectangle([40, ty, W - 40, ty + th], fill=TICKER_BG)
    tf = font(SANS_B, 14)
    ticker = ("GAZA — Israeli strikes kill 8  •  NEW ZEALAND — Parliament deadlocked 65–65  •  "
              "BRITAIN — Net migration 77,000, lowest since 1997")
    lines = wrap(d, ticker, tf, W - 80 - 24)
    yy = ty + (th - len(lines) * 20) // 2 + 2
    for line in lines:
        d.text((52, yy), line, font=tf, fill=TICKER_FG)
        yy += 20

    img.save("entry.png", optimize=True)
    print("saved entry.png", img.size)


if __name__ == "__main__":
    main()
