#!/usr/bin/env python3
"""Draw the 3 December 2026 world-news front page (1024x1024 PNG).

Deterministic: no clock, no network, no randomness. Rendered at 2x and
downscaled, so repeated runs write byte-identical files.
Run:  python3 draw.py            -> writes entry.png beside this file.
"""
import os
from PIL import Image, ImageDraw, ImageFont

S = 2                      # supersample factor
W, H = 1024 * S, 1024 * S
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

PAPER = (248, 242, 228)
CARD = (255, 253, 246)
NAVY = (22, 35, 63)
RED = (166, 30, 30)
GOLD = (185, 138, 31)
INK = (28, 32, 40)
GREY = (96, 96, 92)
RULE = (180, 168, 140)
SKY = (146, 178, 205)
SEA = (38, 84, 124)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, int(size * S))


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap to pixel width; returns list of lines."""
    words, lines, cur = text.split(), [], ""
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


def text_block(draw, x, y, lines, fnt, fill, leading=None, align="left", max_w=None):
    """Draw wrapped lines; returns y after the last line."""
    lh = leading or int(fnt.size * 1.18)
    for ln in lines:
        w = draw.textlength(ln, font=fnt)
        xx = x if align == "left" else x + (max_w - w) / 2 if align == "center" else x + max_w - w
        draw.text((xx, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def hline(draw, x0, x1, y, fill=RULE, w=2):
    draw.line([(x0, y), (x1, y)], fill=fill, width=int(w * S))


def card(draw, x, y, w, h, fill=CARD, outline=(200, 188, 158)):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=6 * S,
                           fill=fill, outline=outline, width=int(S))
    return draw


def kicker(draw, x, y, label, num=None):
    """Red kicker with optional numbered disc."""
    if num is not None:
        r = 13 * S
        cx, cy = x + r, y + r
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED)
        t = str(num)
        f = font(SANS_B, 15)
        tw = draw.textlength(t, font=f)
        draw.text((cx - tw / 2, cy - 11 * S), t, font=f, fill=(255, 255, 255))
        x += 30 * S
    f = font(SANS_B, 13)
    draw.text((x, y + 2 * S), label, font=f, fill=RED)
    return x

# ---------------------------------------------------------------- scenes
def scene_hormuz(d, x, y, w, h):
    """Oil tanker, sea mine and explosion in the Strait of Hormuz."""
    d.rectangle([x, y, x + w, y + h], fill=(214, 176, 120))          # dusk sky
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=SEA)           # sea
    d.ellipse([x + w * 0.03, y + h * 0.08, x + w * 0.22, y + h * 0.38],
              fill=(255, 214, 130))                                  # low sun
    # tanker hull + containers
    hx, hy, hw, hh = x + w * 0.10, y + h * 0.52, w * 0.62, h * 0.16
    d.rectangle([hx, hy, hx + hw, hy + hh], fill=(38, 38, 44))
    d.rectangle([hx + hw * 0.08, hy - h * 0.13, hx + hw * 0.30, hy], fill=(166, 30, 30))
    d.rectangle([hx + hw * 0.34, hy - h * 0.13, hx + hw * 0.56, hy], fill=(185, 138, 31))
    d.rectangle([hx + hw * 0.60, hy - h * 0.13, hx + hw * 0.82, hy], fill=(38, 84, 124))
    d.rectangle([hx + hw * 0.84, hy - h * 0.20, hx + hw * 0.94, hy], fill=(240, 240, 235))
    # explosion burst above the bow
    ex, ey = x + w * 0.78, y + h * 0.34
    for r, col in ((h * 0.20, (255, 122, 26)), (h * 0.14, (255, 190, 60)),
                   (h * 0.08, (255, 236, 160))):
        d.ellipse([ex - r, ey - r, ex + r, ey + r], fill=col)
    # smoke plume
    for cx, cy, r in ((0.70, 0.16, 0.07), (0.76, 0.10, 0.08), (0.83, 0.15, 0.06)):
        d.ellipse([x + w * cx - r * h, y + h * cy - r * h,
                   x + w * cx + r * h, y + h * cy + r * h], fill=(70, 70, 74))
    # sea mine, spiked, in the foreground water
    mx, my, mr = x + w * 0.16, y + h * 0.82, h * 0.055
    for ang in range(0, 360, 45):
        import math
        a = math.radians(ang)
        d.line([(mx + math.cos(a) * mr, my + math.sin(a) * mr),
                (mx + math.cos(a) * mr * 2.1, my + math.sin(a) * mr * 2.1)],
               fill=(20, 20, 22), width=int(2 * S))
    d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(20, 20, 22))
    d.ellipse([mx - mr * 0.4, my - mr * 0.55, mx + mr * 0.1, my - mr * 0.1],
              fill=(90, 90, 96))


def scene_kyiv(d, x, y, w, h):
    """Shopping centre at dusk, smoke rising from a struck roof."""
    d.rectangle([x, y, x + w, y + h], fill=(58, 74, 102))             # dusk sky
    d.rectangle([x, y + h * 0.72, x + w, y + h], fill=(52, 52, 56))   # street
    # shopping centre block
    bx, by, bw, bh = x + w * 0.12, y + h * 0.34, w * 0.76, h * 0.40
    d.rectangle([bx, by, bx + bw, by + bh], fill=(196, 190, 178))
    d.rectangle([bx, by, bx + bw, by + h * 0.07], fill=(120, 40, 40))  # roof band
    for i in range(6):                                                # glass front
        gx = bx + bw * (0.06 + i * 0.16)
        d.rectangle([gx, by + h * 0.12, gx + bw * 0.11, by + bh * 0.86],
                    fill=(146, 178, 205))
    # struck roof: dark hole + flame + smoke
    fx = bx + bw * 0.62
    d.ellipse([fx - h * 0.10, by - h * 0.06, fx + h * 0.10, by + h * 0.10],
              fill=(30, 30, 34))
    for r, col in ((h * 0.13, (255, 122, 26)), (h * 0.08, (255, 200, 80))):
        d.ellipse([fx - r, by - h * 0.14 - r, fx + r, by - h * 0.14 + r], fill=col)
    for cx, cy, r in ((0.60, 0.10, 0.07), (0.66, 0.04, 0.08), (0.72, 0.09, 0.06)):
        d.ellipse([x + w * cx - r * h, y + h * cy - r * h,
                   x + w * cx + r * h, y + h * cy + r * h], fill=(88, 88, 92))
    # small figures / debris line on the street
    d.rectangle([x + w * 0.20, y + h * 0.86, x + w * 0.80, y + h * 0.88],
                fill=(220, 200, 120))


def scene_nepal(d, x, y, w, h):
    """Himalayan peaks above flood water."""
    d.rectangle([x, y, x + w, y + h], fill=(178, 205, 226))           # pale sky
    # mountains
    for px, pw, ph, col in ((0.00, 0.55, 0.62, (96, 116, 140)),
                            (0.38, 0.62, 0.78, (70, 92, 122)),
                            (0.68, 0.45, 0.55, (110, 130, 152))):
        d.polygon([(x + w * px, y + h), (x + w * (px + pw / 2), y + h * (1 - ph)),
                   (x + w * (px + pw), y + h)], fill=col)
        # snow cap
        d.polygon([(x + w * (px + pw / 2 - pw * 0.10), y + h * (1 - ph * 0.82)),
                   (x + w * (px + pw / 2), y + h * (1 - ph)),
                   (x + w * (px + pw / 2 + pw * 0.10), y + h * (1 - ph * 0.82)),
                   (x + w * (px + pw / 2 + pw * 0.05), y + h * (1 - ph * 0.68)),
                   (x + w * (px + pw / 2 - pw * 0.05), y + h * (1 - ph * 0.68))],
                  fill=(245, 247, 250))
    # flood water
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(64, 110, 138))
    for i in range(4):
        wy = y + h * (0.82 + i * 0.045)
        d.line([(x + w * 0.05, wy), (x + w * 0.95, wy)], fill=(200, 225, 235),
               width=int(1.5 * S))
    # a small house roof above the water
    d.polygon([(x + w * 0.42, y + h * 0.74), (x + w * 0.50, y + h * 0.66),
               (x + w * 0.58, y + h * 0.74)], fill=(166, 30, 30))


def scene_israel(d, x, y, w, h):
    """Parliament building with columns under a clear sky."""
    d.rectangle([x, y, x + w, y + h], fill=(196, 214, 232))
    d.ellipse([x + w * 0.72, y + h * 0.08, x + w * 0.94, y + h * 0.36],
              fill=(255, 226, 140))
    # Knesset-like block: base, columns, roof
    bx, by, bw, bh = x + w * 0.14, y + h * 0.42, w * 0.72, h * 0.38
    d.rectangle([bx, by, bx + bw, by + bh], fill=(232, 224, 200))
    d.rectangle([bx - w * 0.03, by - h * 0.10, bx + bw + w * 0.03, by],
                fill=(196, 184, 150))
    for i in range(5):
        cx = bx + bw * (0.10 + i * 0.20)
        d.rectangle([cx, by + h * 0.02, cx + w * 0.035, by + bh * 0.92],
                    fill=(248, 244, 230))
    d.rectangle([bx, by + bh, bx + bw, by + bh + h * 0.06], fill=(120, 110, 90))
    # two flags
    for fx, col in ((0.20, (0, 56, 184)), (0.80, (0, 56, 184))):
        d.line([(x + w * fx, y + h * 0.30), (x + w * fx, y + h * 0.44)],
               fill=(60, 60, 60), width=int(2 * S))
        d.rectangle([x + w * fx, y + h * 0.30, x + w * (fx + 0.10), y + h * 0.38],
                    fill=(255, 255, 255), outline=col, width=int(S))


def scene_chip(d, x, y, w, h):
    """AI chip before a capitol dome: Senate hearing on China chips."""
    d.rectangle([x, y, x + w, y + h], fill=(24, 40, 66))              # navy backdrop
    # capitol dome silhouette
    dx = x + w * 0.68
    d.rectangle([dx - w * 0.10, y + h * 0.55, dx + w * 0.10, y + h * 0.86],
                fill=(70, 92, 122))
    d.ellipse([dx - w * 0.075, y + h * 0.38, dx + w * 0.075, y + h * 0.58],
              fill=(70, 92, 122))
    d.rectangle([dx - w * 0.14, y + h * 0.86, dx + w * 0.14, y + h * 0.92],
                fill=(70, 92, 122))
    # chip
    cx, cy, cw, ch = x + w * 0.10, y + h * 0.22, w * 0.46, h * 0.56
    for i in range(5):
        px = cx + cw * (0.12 + i * 0.19)
        d.line([(px, cy - h * 0.10), (px, cy)], fill=(185, 138, 31), width=int(3 * S))
        d.line([(px, cy + ch), (px, cy + ch + h * 0.10)], fill=(185, 138, 31),
               width=int(3 * S))
    d.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=8 * S, fill=(16, 24, 40),
                        outline=(185, 138, 31), width=int(3 * S))
    d.rounded_rectangle([cx + cw * 0.28, cy + ch * 0.28, cx + cw * 0.72,
                         cy + ch * 0.72], radius=6 * S, fill=(185, 138, 31))
    f = font(SANS_B, 20)
    t = "AI"
    tw = d.textlength(t, font=f)
    d.text((cx + cw / 2 - tw / 2, cy + ch * 0.33), t, font=f, fill=(16, 24, 40))


def scene_thermo(d, x, y, w, h):
    """Globe and a rising red thermometer: record November heat."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 220, 196))
    # globe
    gx, gy, gr = x + w * 0.34, y + h * 0.52, h * 0.34
    d.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=(64, 110, 138))
    d.ellipse([gx - gr * 0.55, gy - gr * 0.75, gx + gr * 0.15, gy - gr * 0.10],
              fill=(96, 158, 92))
    d.ellipse([gx - gr * 0.15, gy + gr * 0.05, gx + gr * 0.65, gy + gr * 0.60],
              fill=(96, 158, 92))
    # thermometer
    tx = x + w * 0.74
    d.rounded_rectangle([tx - w * 0.035, y + h * 0.14, tx + w * 0.035, y + h * 0.78],
                        radius=6 * S, fill=(255, 255, 255), outline=(120, 120, 116),
                        width=int(2 * S))
    d.ellipse([tx - w * 0.075, y + h * 0.72, tx + w * 0.075, y + h * 0.90],
              fill=(255, 255, 255), outline=(120, 120, 116), width=int(2 * S))
    d.rectangle([tx - w * 0.018, y + h * 0.30, tx + w * 0.018, y + h * 0.76],
                fill=RED)
    d.ellipse([tx - w * 0.045, y + h * 0.74, tx + w * 0.045, y + h * 0.86], fill=RED)
    # rising arrow
    ax = x + w * 0.88
    d.line([(ax, y + h * 0.78), (ax, y + h * 0.22)], fill=RED, width=int(4 * S))
    d.polygon([(ax - w * 0.05, y + h * 0.30), (ax + w * 0.05, y + h * 0.30),
               (ax, y + h * 0.14)], fill=RED)


def scene_india(d, x, y, w, h):
    """Parliament dome with flag: India's vote to expand the legislature."""
    d.rectangle([x, y, x + w, y + h], fill=(226, 196, 150))
    # dome building
    bx, by, bw, bh = x + w * 0.16, y + h * 0.40, w * 0.68, h * 0.40
    d.rectangle([bx, by, bx + bw, by + bh], fill=(238, 228, 205))
    d.ellipse([bx + bw * 0.32, by - h * 0.28, bx + bw * 0.68, by + h * 0.06],
              fill=(196, 120, 60))
    d.rectangle([bx + bw * 0.47, by - h * 0.38, bx + bw * 0.53, by - h * 0.26],
                fill=(196, 120, 60))
    for i in range(4):
        cx = bx + bw * (0.12 + i * 0.25)
        d.rectangle([cx, by + h * 0.04, cx + w * 0.04, by + bh * 0.9],
                    fill=(250, 246, 232))
    # ballot box in front
    d.rectangle([x + w * 0.42, y + h * 0.82, x + w * 0.58, y + h * 0.95],
                fill=(38, 84, 124))
    d.rectangle([x + w * 0.46, y + h * 0.78, x + w * 0.54, y + h * 0.82],
                fill=(255, 255, 255))


def scene_gaza(d, x, y, w, h):
    """Desert base at dusk: tents and a watchtower for the Gaza deployment."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 200, 150))           # dusk sand
    d.ellipse([x + w * 0.68, y + h * 0.06, x + w * 0.92, y + h * 0.34],
              fill=(255, 226, 140))
    d.rectangle([x, y + h * 0.70, x + w, y + h], fill=(196, 156, 96))  # ground
    # tents
    for tx, twd in ((0.08, 0.30), (0.42, 0.34)):
        d.polygon([(x + w * tx, y + h * 0.72),
                   (x + w * (tx + twd / 2), y + h * 0.44),
                   (x + w * (tx + twd), y + h * 0.72)], fill=(248, 244, 230))
    # watchtower
    d.rectangle([x + w * 0.80, y + h * 0.34, x + w * 0.86, y + h * 0.72],
                fill=(90, 80, 64))
    d.rectangle([x + w * 0.76, y + h * 0.28, x + w * 0.90, y + h * 0.36],
                fill=(70, 62, 50))

# ---------------------------------------------------------------- layout
def hero(d, x, y, w, h, num, place, source, scene, headline, dek):
    card(d, x, y, w, h)
    scene(d, x + 6 * S, y + 6 * S, w - 12 * S, int(h * 0.40))
    ty = y + int(h * 0.40) + 16 * S
    kicker(d, x + 14 * S, ty, place, num)
    f = font(SANS, 11)
    sw = d.textlength(source, font=f)
    d.text((x + w - 14 * S - sw, ty + 2 * S), source, font=f, fill=GREY)
    ty += 30 * S
    hf = font(SERIF_B, 23)
    lines = wrap(d, headline, hf, w - 28 * S)
    ty = text_block(d, x + 14 * S, ty, lines[:2], hf, NAVY)
    ty += 4 * S
    df = font(SANS, 14)
    lines = wrap(d, dek, df, w - 28 * S)
    text_block(d, x + 14 * S, ty, lines[:3], df, INK)
    return y + h


def mid(d, x, y, w, h, num, place, source, scene, headline, dek):
    card(d, x, y, w, h)
    scene(d, x + 6 * S, y + 6 * S, w - 12 * S, int(h * 0.38))
    ty = y + int(h * 0.38) + 14 * S
    kicker(d, x + 12 * S, ty, place, num)
    f = font(SANS, 10)
    sw = d.textlength(source, font=f)
    d.text((x + w - 12 * S - sw, ty + 2 * S), source, font=f, fill=GREY)
    ty += 28 * S
    hf = font(SERIF_B, 19)
    lines = wrap(d, headline, hf, w - 24 * S)
    ty = text_block(d, x + 12 * S, ty, lines[:2], hf, NAVY)
    ty += 3 * S
    df = font(SANS, 13)
    lines = wrap(d, dek, df, w - 24 * S)
    text_block(d, x + 12 * S, ty, lines[:2], df, INK)
    return y + h


def small(d, x, y, w, h, num, place, scene, headline, dek):
    card(d, x, y, w, h)
    sw = int(w * 0.30)
    scene(d, x + 5 * S, y + 5 * S, sw, h - 10 * S)
    tx = x + sw + 14 * S
    tw = w - sw - 26 * S
    kicker(d, tx, y + 10 * S, place, num)
    ty = y + 38 * S
    hf = font(SERIF_B, 16)
    lines = wrap(d, headline, hf, tw)
    ty = text_block(d, tx, ty, lines[:2], hf, NAVY)
    ty += 3 * S
    df = font(SANS, 12)
    lines = wrap(d, dek, df, tw)
    text_block(d, tx, ty, lines[:2], df, INK)
    return y + h


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 26 * S                      # margin
    CW = W - 2 * M                  # content width

    # ---- top bar
    f = font(SANS_B, 13)
    d.text((M, 14 * S), "THE WORLD IN ONE DAY", font=f, fill=NAVY)
    r = "make.fun  ·  WORLD NEWS"
    tw = d.textlength(r, font=f)
    d.text((W - M - tw, 14 * S), r, font=f, fill=GREY)
    hline(d, M, W - M, 34 * S, NAVY, 3)

    # ---- masthead: the date, huge and unmissable
    t = "THURSDAY 3 DECEMBER 2026"
    size = 58
    while True:
        f = font(SERIF_B, size)
        if d.textlength(t, font=f) <= CW or size <= 30:
            break
        size -= 2
    tw = d.textlength(t, font=f)
    d.text(((W - tw) / 2, 44 * S), t, font=f, fill=NAVY)
    f = font(SERIF, 19)
    deck = ("Tanker mined in Hormuz  ·  Kyiv mall hit  ·  3,915 Nepal flood dead  ·  "
            "Eisenkot nears power")
    lines = wrap(d, deck, f, CW)
    text_block(d, M, 116 * S, lines, f, RED, align="center", max_w=CW)
    hline(d, M, W - M, 152 * S, NAVY, 3)
    hline(d, M, W - M, 157 * S, RULE, 1)

    # ---- stat strip: six convergent figures
    stats = [("1", "tanker mined in the Strait of Hormuz"),
             ("4", "killed in the Kyiv shopping-centre strike"),
             ("3,915", "flood missing declared dead in Nepal"),
             ("2.05°C", "November heat above pre-industrial: a record"),
             ("177–65", "India votes to expand its parliament"),
             ("500", "troops may deploy to Gaza in 60 days")]
    y0, y1 = 166 * S, 228 * S
    cell = CW // 6
    for i, (num, lab) in enumerate(stats):
        x = M + i * cell
        if i:
            d.line([(x, y0 + 4 * S), (x, y1 - 4 * S)], fill=RULE, width=int(S))
        nf = font(SERIF_B, 26)
        nw = d.textlength(num, font=nf)
        d.text((x + (cell - nw) / 2, y0 + 2 * S), num, font=nf, fill=RED)
        lf = font(SANS, 11)
        lines = wrap(d, lab, lf, cell - 16 * S)
        text_block(d, x + 8 * S, y0 + 34 * S, lines[:2], lf, INK,
                   align="center", max_w=cell - 16 * S)
    hline(d, M, W - M, 234 * S, NAVY, 2)

    # ---- heroes
    y = 244 * S
    hw = 500 * S
    hero(d, M, y, hw, 254 * S, 1, "STRAIT OF HORMUZ · WAR", "REUTERS",
         scene_hormuz, "TANKER MINED IN THE STRAIT OF HORMUZ",
         "The IRGC navy says the vessel hit a sea mine leaving the strait "
         "and caught fire. Iran also struck ships and U.S. drones as "
         "Trump weighs his next move.")
    hero(d, M + hw + 20 * S, y, CW - hw - 20 * S, 254 * S, 2,
         "KYIV · UKRAINE", "AP · REUTERS", scene_kyiv,
         "KYIV MALL STRUCK — 4 DEAD",
         "A Russian strike hit a shopping centre in Obolon; 25 were killed "
         "across Ukraine in a day of attacks. The German embassy was "
         "damaged and Berlin summoned Russia's envoy.")
    y += 254 * S + 12 * S

    # ---- mid row
    mw = 314 * S
    mid(d, M, y, mw, 208 * S, 3, "NEPAL · DISASTER", "AP", scene_nepal,
        "NEPAL DECLARES 3,915 FLOOD MISSING DEAD",
        "Nearly 4,000 missing since August's floods are now legally dead.")
    mid(d, M + mw + 15 * S, y, mw, 208 * S, 4, "ISRAEL · POLITICS", "REUTERS",
        scene_israel, "EISENKOT BACK ON TRACK TO UNSEAT NETANYAHU",
        "His coalition bid revives as allies break ranks over a pact "
        "relying on Arab factions.")
    mid(d, M + 2 * (mw + 15 * S), y, mw, 208 * S, 5, "WASHINGTON · TECH",
        "CNBC · REUTERS", scene_chip, "HUANG FACES SENATE OVER CHINA CHIPS",
        "Nvidia's chief testifies to the Senate; its chips are tied to an "
        "Iran-linked satellite AI.")
    y += 208 * S + 12 * S

    # ---- small row
    small(d, M, y, mw, 124 * S, 6, "CLIMATE · RECORD", scene_thermo,
          "NOVEMBER 2.05°C: A HEAT RECORD",
          "Copernicus: last month's global heat hit a monthly record.")
    small(d, M + mw + 15 * S, y, mw, 124 * S, 7, "NEW DELHI · INDIA",
          scene_india, "INDIA TO EXPAND PARLIAMENT",
          "Rajya Sabha votes 177–65 to enlarge the legislature.")
    small(d, M + 2 * (mw + 15 * S), y, mw, 124 * S, 8, "GAZA · DEPLOYMENT",
          scene_gaza, "500 TROOPS TO DEPLOY IN 60 DAYS",
          "Force commander: troops would be based in Rafah.")
    y += 124 * S + 12 * S

    # ---- more from the day: two columns of one-line briefs
    hline(d, M, W - M, y, NAVY, 2)
    f = font(SANS_B, 13)
    d.text((M, y + 6 * S), "MORE FROM THE DAY", font=f, fill=NAVY)
    briefs = [
        ("U.S. SENATE", "Senate approves release of more Epstein files."),
        ("BRITAIN", "UK to ban hospitals and schools paying hacker ransoms."),
        ("RIYADH", "Houthi missile debris hits an office tower; 4 hurt."),
        ("SPACE", "NASA's Europa Clipper slingshots past Earth for Jupiter."),
        ("CHINA", "AVIC unveils a light stealth fighter, crewed and uncrewed."),
        ("EUROPE", "Denmark and France to sign a nuclear-deterrence pact."),
        ("SAUDI ARABIA", "Houthi strike kills Syria's navy chief and 3 officers."),
        ("CULTURE", "Bad Bunny tops Spotify Wrapped a record fifth time."),
    ]
    bf = font(SANS_B, 12)
    tf = font(SANS, 12)
    by = y + 26 * S
    colw = CW // 2
    for i, (k, t) in enumerate(briefs):
        cx = M + (i // 4) * colw
        cy = by + (i % 4) * 20 * S
        d.text((cx, cy), "• " + k + " — ", font=bf, fill=RED)
        kw = d.textlength("• " + k + " — ", font=bf)
        d.text((cx + kw, cy), t, font=tf, fill=INK)
    y = by + 4 * 20 * S + 8 * S

    # ---- footer: date check + sources
    hline(d, M, W - M, y, RULE, 1)
    f = font(SANS_B, 12)
    d.text((M, y + 8 * S), "DATE CHECK", font=f, fill=RED)
    f = font(SANS, 12)
    d.text((M + 92 * S, y + 8 * S),
           "Every story above was reported on Thursday 3 December 2026.",
           font=f, fill=INK)
    f = font(SANS, 11)
    src = "Sources: Reuters · AP · BBC · Al Jazeera · CNBC · Copernicus. Figures as reported; nothing speculative shown as fact."
    sw = d.textlength(src, font=f)
    d.text((W - M - sw, y + 26 * S), src, font=f, fill=GREY)

    img = img.resize((1024, 1024), Image.LANCZOS)
    img.save(OUT, optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
