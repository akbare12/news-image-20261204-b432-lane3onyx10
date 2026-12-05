#!/usr/bin/env python3
"""Render the Friday 4 December 2026 world-news edition (1024x1536)."""
import math
import os
import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1536
BG = (13, 22, 15)
DARK = (6, 20, 11)
CREAM = (255, 246, 216)
YELLOW = (255, 210, 31)
GREEN = (20, 184, 106)
DGREEN = (10, 110, 58)
INK = (14, 18, 14)
WHITE = (255, 255, 255)
RED = (214, 40, 40)
SKY = (126, 200, 227)
FONT_DIRS = ["/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/"]


def font(size, bold=True):
    names = ["DejaVuSans-Bold.ttf", "DejaVuSans.ttf"] if bold else ["DejaVuSans.ttf"]
    for d in FONT_DIRS:
        for n in names:
            p = d + n
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def wrap(draw, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, xy, text, size, width, fill=INK, leading=1.08, bold=True, max_lines=4):
    fnt = font(size, bold)
    x, y = xy
    for line in wrap(draw, text, fnt, width)[:max_lines]:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += size * leading
    return y


def chip(draw, x, y, label, fill=YELLOW, fg=INK, size=13):
    fnt = font(size)
    w = draw.textlength(label, font=fnt) + 16
    draw.rounded_rectangle([x, y, x + w, y + size + 10], 6, fill=fill)
    draw.text((x + 8, y + 4), label, font=fnt, fill=fg)
    return x + w + 8


def scene(draw, box, kind, seed):
    """Big flat illustration panel; each kind is a simple readable pictogram."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    skies = [(18, 58, 86), (255, 176, 66), (24, 92, 60), (72, 52, 120),
             (150, 30, 40), (16, 90, 110), (240, 220, 130), (30, 70, 50)]
    draw.rectangle(box, fill=skies[seed % len(skies)])
    draw.ellipse([x1 - 58, y0 + 10, x1 - 18, y0 + 50], fill=YELLOW)
    ground = y1 - max(14, h // 6)
    draw.rectangle([x0, ground, x1, y1], fill=(24, 96, 52) if seed % 2 else (90, 62, 32))
    cx, cy = (x0 + x1) // 2, (y0 + ground) // 2
    u = max(8, min(w // 26, h // 6))
    if kind in ("flood", "tent"):
        for i in range(5):
            yy = ground - 6 - i * 9
            pts = [(x0 + j * w // 8, yy + (6 if j % 2 else -4)) for j in range(9)]
            draw.line(pts, fill=SKY, width=5)
        draw.polygon([(cx - 2*u, ground), (cx, ground - 3*u), (cx + 2*u, ground)], fill=CREAM, outline=INK)
        draw.polygon([(cx - u//2, ground), (cx, ground - 2*u), (cx + u//2, ground)], fill=RED)
    elif kind in ("tanker", "sub"):
        draw.rectangle([x0, ground - u, x1, y1], fill=(16, 80, 120))
        draw.polygon([(cx - 3*u, ground - u), (cx + 3*u, ground - u), (cx + 2*u, ground + u//2), (cx - 2*u, ground + u//2)], fill=(40, 40, 46), outline=WHITE)
        draw.rectangle([cx - 2*u, ground - 2*u, cx + u, ground - u], fill=RED)
        draw.rectangle([cx + u, ground - 3*u, cx + 2*u, ground - u], fill=WHITE)
        for dx in (-2*u, 0, 2*u):
            draw.polygon([(cx + dx, ground - 3*u), (cx + dx + u//2, ground - 5*u), (cx + dx + u, ground - 3*u)], fill=(255, 120, 20))
    elif kind in ("chart", "coin", "bank"):
        draw.line([(x0 + u, y0 + u), (x0 + u, ground), (x1 - u, ground)], fill=WHITE, width=4)
        pts = [(x0 + u + i * (w - 2*u) // 5, y0 + u + i * (ground - y0 - 2*u) // 6) for i in range(6)]
        draw.line(pts, fill=YELLOW, width=7)
        for px, py in pts:
            draw.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED, outline=WHITE)
        if kind == "coin":
            draw.ellipse([cx - u, cy - u, cx + u, cy + u], fill=YELLOW, outline=INK, width=4)
            draw.text((cx - u//3, cy - u//2), "B", font=font(u), fill=INK)
    elif kind in ("factory", "drone", "missile"):
        draw.rectangle([cx - 3*u, ground - 2*u, cx + 3*u, ground], fill=(210, 210, 200), outline=INK, width=3)
        for dx in (-2*u, 0, 2*u):
            draw.rectangle([cx + dx - u//3, ground - 4*u, cx + dx + u//3, ground - 2*u], fill=(90, 90, 96))
            draw.ellipse([cx + dx - u//2, ground - 5*u, cx + dx + u//2, ground - 4*u], fill=(220, 220, 220))
        draw.line([(x0 + u, y0 + u), (cx, cy)], fill=YELLOW, width=5)
        draw.polygon([(cx, cy), (cx - u, cy - u//2), (cx - u//3, cy + u//2)], fill=RED)
        draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=YELLOW, outline=RED, width=3)
    elif kind in ("court", "transcript"):
        draw.polygon([(cx - 3*u, cy - u), (cx, cy - 3*u), (cx + 3*u, cy - u)], fill=CREAM, outline=INK)
        for dx in (-2*u, -u, 0, u, 2*u):
            draw.rectangle([cx + dx - 5, cy - u, cx + dx + 5, ground], fill=WHITE, outline=INK)
        draw.rectangle([cx - 3*u, ground, cx + 3*u, ground + 8], fill=CREAM)
        draw.line([(cx - 2*u, cy - 2*u), (cx + 2*u, cy - 2*u)], fill=RED, width=6)
    elif kind == "chip":
        draw.rounded_rectangle([cx - 2*u, cy - 2*u, cx + 2*u, cy + 2*u], 10, fill=(18, 60, 44), outline=YELLOW, width=4)
        for i in range(-2, 3):
            draw.line([(cx + i*u, cy - 2*u), (cx + i*u, cy - 3*u)], fill=YELLOW, width=4)
            draw.line([(cx + i*u, cy + 2*u), (cx + i*u, cy + 3*u)], fill=YELLOW, width=4)
        draw.ellipse([cx - u//2, cy - u//2, cx + u//2, cy + u//2], fill=GREEN)
    else:  # mountain / generic land
        draw.polygon([(x0, ground), (cx - u, y0 + u), (cx + u, ground)], fill=(70, 120, 80), outline=WHITE)
        draw.polygon([(cx - u, ground), (cx + 2*u, y0 + 2*u), (x1, ground)], fill=(46, 92, 60), outline=WHITE)
        draw.polygon([(cx - u - 12, y0 + u + 22), (cx - u, y0 + u), (cx - u + 12, y0 + u + 22)], fill=WHITE)


# num, tag, headline, deck, source/status, scene-kind
HEROES = [
    (1, "INDONESIA · PAPUA", "62 DEAD IN PAPUA, 2 IN KENDARI",
     "Police said Friday: 69 injured, 11,111 displaced; Wamena 39 dead. Main unrest was 1–2 Dec.",
     "Reuters · AP — OFFICIAL", "flood"),
    (5, "IRAN · HORMUZ — CLAIM", "IRGC CLAIMS 3 TANKERS HIT MINES",
     "Burned overnight: 2 north of Khasab, 1 near Musandam. Unverified.",
     "AP · Arab News — CLAIM", "tanker"),
    (7, "UNITED STATES · JOBS", "US PAYROLLS FALL 6,000 IN NOVEMBER",
     "Vs +90,000 forecast; jobless 4.1% → 4.0%. October revised +144,000.",
     "Reuters · BLS — OFFICIAL", "chart"),
]
CARDS = [
    (9, "MARKETS · CRYPTO", "BITCOIN TESTS $50,000",
     "~$51,100 Friday snapshot, lowest since Aug 2024; ETFs −$715.6m Thu.", "CoinDesk · Reuters — TODAY", "coin"),
    (4, "GAZA · AID", "GAZA CAMPS: “DISASTER ZONES”",
     "Committee Friday urged higher ground; 22,500 tents hit (Thu figure).", "Anadolu · ANTARA — REPORTED", "tent"),
    (11, "SOUTH KOREA · COURTS", "YOON SENTENCE CUT 30 → 23 YEARS",
     "Seoul court Friday; Kim 23 years, Yeo 10.", "Reuters · Yonhap — CONFIRMED", "court"),
    (2, "RUSSIA · NUCLEAR", "5 KILLED AT SAROV ARMS CENTRE",
     "Thu-night blast disclosed Friday; radiation normal, no public threat.", "Reuters · AP — OFFICIAL", "factory"),
    (13, "SAUDI ARABIA · HOUTHI", "SAUDI INTERCEPTS HOUTHI MISSILE",
     "Missile to Riyadh stopped Friday, 2nd night.", "Al Jazeera · Gulf News/SPA — REPORTED", "missile"),
    (10, "TECH · OPENAI", "OPENAI REVENUE FLAT NEAR $50BN",
     "WSJ: flat ~2 months, ~20% under Q4 target.", "WSJ · Investopedia — REPORTED", "chip"),
    (3, "UKRAINE · WAR", "UKRAINE HITS EXPLOSIVES PLANT",
     "Sverdlov plant, Dzerzhinsk, hit overnight; 2 industrial sites damaged.", "Reuters · Ukraine General Staff — REPORTED", "drone"),
    (8, "INDIA · RATES", "RBI RAISES REPO RATE TO 6.00%",
     "+50bp from 5.50% Friday, MPC 5–1; October inflation 6.09%, above 6% tolerance cap.", "RBI · Reuters — OFFICIAL", "bank"),
    (12, "NORTH KOREA · SUBMARINE", "N. KOREA NUCLEAR SUB “NEARLY BUILT”",
     "S.Korean intel: 8,700-ton hull, final stage.", "Reuters · Yonhap — REPORTED", "sub"),
    (6, "RUSSIA · UK / FRANCE", "TRANSCRIPT ROW ESCALATES",
     "UK envoy Casey called transcript fake Friday; France summoned envoy.", "Reuters · AP — CONFIRMED", "transcript"),
]
ALSO = [
    "Verstappen fastest Abu Dhabi FP1, 1:26.381 — BBC · F1i",
    "OECD lifts world growth to 3.2% in 2026 — OECD · Reuters",
    "Kyiv mourning; power 700MW vs 1,600MW need — Reuters · SRN",
    "EU duties on China tyres 23.89–24.01% — Reuters · MLex",
    "Japan weighs ¥70tn defence plan ($439bn) — Reuters",
    "Abby Choi ex-husband, in-laws get life terms — AP · BBC",
    "Sensex closes +429.57 (0.52%) at 83,796.94 — BusinessLine",
    "Mercosur leaders meet in Montevideo — Reuters · CNA",
    "Estonia warns it could close Baltic to Russia — DW",
    "Kioxia files US listing, ¥2.2tn buyback — Reuters",
    "Trump: Putin not expected at Florida G20 — AP",
    "Ethiopia amended constitution effective 8 Dec — Fana",
    "Brent ~$93, gold ~$3,735 Friday snapshot — Moneycontrol",
    "Paris talks on Russia “shadow fleet”, ~40 states — Reuters",
    "Bolton sentencing Friday; 5 years sought — Reuters · AP",
    "EU public banks plan €500m defence funds — Reuters",
]


def hero(draw, box, story, seed):
    x0, y0, x1, y1 = box
    num, tag, head, deck, src, kind = story
    draw.rectangle(box, fill=WHITE)
    scene_h = int((y1 - y0) * 0.40)
    scene(draw, (x0, y0, x1, y0 + scene_h), kind, seed)
    draw.ellipse([x0 + 10, y0 + 10, x0 + 52, y0 + 52], fill=YELLOW, outline=INK, width=3)
    draw.text((x0 + 31, y0 + 31), str(num), font=font(24), fill=INK, anchor="mm")
    if "CLAIM" in tag:
        chip(draw, x1 - 118, y0 + 12, "⚠ CLAIM", fill=RED, fg=WHITE, size=16)
    y = y0 + scene_h + 8
    draw.text((x0 + 14, y), tag, font=font(15), fill=DGREEN)
    y = text_block(draw, (x0 + 14, y + 20), head, 26, x1 - x0 - 28, max_lines=2, leading=1.02)
    y = text_block(draw, (x0 + 14, y + 2), deck, 15, x1 - x0 - 28, fill=(40, 44, 40), bold=False, max_lines=3, leading=1.05)
    draw.text((x0 + 14, y1 - 21), src, font=font(13), fill=(90, 90, 90))


def card(draw, box, story, seed):
    x0, y0, x1, y1 = box
    num, tag, head, deck, src, kind = story
    fills = [WHITE, (234, 247, 217), (255, 243, 176), (224, 242, 235)]
    draw.rectangle(box, fill=fills[seed % len(fills)])
    scene(draw, (x0, y0, x0 + 104, y1), kind, seed + 2)
    draw.ellipse([x0 + 6, y0 + 6, x0 + 40, y0 + 40], fill=YELLOW, outline=INK, width=2)
    draw.text((x0 + 23, y0 + 23), str(num), font=font(19), fill=INK, anchor="mm")
    tx = x0 + 114
    draw.text((tx, y0 + 5), tag, font=font(12), fill=DGREEN)
    y = text_block(draw, (tx, y0 + 21), head, 20, x1 - tx - 10, max_lines=2, leading=1.0)
    y = text_block(draw, (tx, y + 2), deck, 13, x1 - tx - 10,
                   fill=(42, 46, 42), bold=False, max_lines=2, leading=1.05)
    draw.text((tx, y1 - 17), src, font=font(11), fill=(95, 95, 95))


def world_map(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(10, 42, 66))
    draw.rectangle([x0, y0, x1, y0 + 30], fill=DARK)
    draw.text((x0 + 14, y0 + 6), "WORLD MAP — 13 MAIN STORIES, NUMBERED PINS",
              font=font(17), fill=YELLOW)
    mx0, my0, mx1, my1 = x0 + 18, y0 + 38, x1 - 18, y1 - 34
    land = (52, 160, 90)
    # Simplified continent silhouettes in lon/lat.
    continents = [
        [(-168, 66), (-140, 70), (-110, 68), (-85, 66), (-75, 58), (-65, 45), (-75, 38), (-80, 26), (-90, 20), (-105, 20), (-117, 33), (-125, 48), (-150, 60)],
        [(-80, 9), (-62, 10), (-50, 0), (-35, -8), (-40, -22), (-58, -35), (-70, -50), (-74, -40), (-70, -18), (-78, -5)],
        [(-10, 36), (0, 46), (-5, 50), (8, 55), (18, 56), (30, 60), (45, 68), (70, 70), (110, 72), (150, 70), (178, 66), (160, 55), (140, 48), (128, 38), (122, 30), (108, 16), (100, 8), (92, 16), (80, 13), (72, 20), (60, 25), (48, 28), (35, 36), (22, 37), (10, 44), (0, 38)],
        [(-17, 15), (-10, 31), (10, 34), (32, 31), (43, 12), (51, 11), (40, -6), (36, -20), (26, -34), (17, -32), (12, -18), (9, -2), (-8, 5)],
        [(113, -22), (122, -17), (136, -12), (142, -11), (150, -22), (153, -28), (147, -38), (140, -38), (129, -32), (115, -34)],
        [(130, -2), (141, -3), (147, -8), (141, -9), (132, -8)],
    ]

    def proj(lon, lat):
        return (mx0 + (lon + 180) / 360 * (mx1 - mx0),
                my0 + (76 - lat) / 114 * (my1 - my0))

    for poly in continents:
        draw.polygon([proj(lon, lat) for lon, lat in poly], fill=land, outline=(190, 240, 200))
    pins = [(1, 138, -4), (2, 43, 56), (3, 44, 57), (4, 34, 31), (5, 56, 26),
            (6, 18, 52), (7, -98, 39), (8, 78, 21), (9, -35, 18), (10, -122, 37),
            (11, 128, 36), (12, 129, 40), (13, 47, 24)]
    for num, lon, lat in pins:
        px, py = proj(lon, lat)
        draw.ellipse([px - 13, py - 13, px + 13, py + 13], fill=YELLOW, outline=INK, width=2)
        draw.text((px, py), str(num), font=font(14), fill=INK, anchor="mm")
    legend = "1 Papua  2 Sarov  3 Dzerzhinsk  4 Gaza  5 Hormuz  6 Moscow/Paris  7 USA  8 India  9 Crypto  10 OpenAI  11 Seoul  12 N.Korea  13 Riyadh"
    draw.text((x0 + 12, y1 - 25), legend, font=font(12), fill=WHITE)


def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    # Top strip
    d.rectangle([0, 0, W, 34], fill=DGREEN)
    d.text((14, 7), "FRIDAY EDITION  •  29 STORIES  •  13 SCENES  •  16 ALSO  •  WORLD WIRE",
           font=font(17), fill=YELLOW)
    # Hero left + dark masthead right
    hero(d, (0, 34, 624, 324), HEROES[0], 1)
    d.rectangle([624, 34, W, 324], fill=DARK)
    d.rectangle([624, 34, 636, 324], fill=GREEN)
    d.text((656, 52), "THE WORLD", font=font(46), fill=WHITE)
    d.text((656, 104), "IN ONE DAY", font=font(46), fill=YELLOW)
    d.rectangle([656, 162, 992, 168], fill=GREEN)
    text_block(d, (656, 180), "FRIDAY 4 DECEMBER 2026", 30, 336, fill=WHITE, max_lines=2)
    d.text((656, 252), "29 STORIES · 13 SCENES", font=font(18), fill=GREEN)
    d.text((656, 280), "Every number as reported.", font=font(15), fill=CREAM)
    # Two heroes
    hero(d, (0, 324, 512, 548), HEROES[1], 4)
    hero(d, (512, 324, W, 548), HEROES[2], 6)
    # Intact map in the middle
    world_map(d, (0, 548, W, 728))
    # Ten big cards, shuffled order, two columns
    card_y, card_h = 728, 104
    for i, story in enumerate(CARDS):
        col, row = i % 2, i // 2
        x0 = col * 512
        card(d, (x0, card_y + row * card_h, x0 + 512, card_y + (row + 1) * card_h), story, i)
    # ALSO, shuffled, two columns
    ay = card_y + 5 * card_h  # 1248
    d.rectangle([0, ay, W, ay + 28], fill=DGREEN)
    d.text((14, ay + 5), "ALSO TODAY — 16 MORE, EACH WITH ITS SOURCE", font=font(16), fill=WHITE)
    for i, line in enumerate(ALSO):
        col, row = i % 2, i // 2
        x0 = col * 512
        yy = ay + 30 + row * 19
        d.rectangle([x0, yy, x0 + 512, yy + 19], fill=(16, 44, 26) if row % 2 == 0 else (8, 28, 16))
        d.ellipse([x0 + 8, yy + 4, x0 + 20, yy + 16], fill=YELLOW)
        d.text((x0 + 26, yy + 2), line, font=font(13, bold=False), fill=CREAM)
    # Date check
    dy = ay + 30 + 8 * 19 + 4  # 1434
    d.rectangle([0, dy, W, dy + 62], fill=(120, 16, 20))
    d.rectangle([0, dy, 10, dy + 62], fill=YELLOW)
    d.text((18, dy + 6), "DATE CHECK — NOT FRIDAY NEWS, EXCLUDED:", font=font(16), fill=YELLOW)
    d.text((18, dy + 32),
           "Thu 3 Dec: González return · Kyiv mall attack · Hormuz 1-tanker claim · Gaza tent figure.  Older items keep their own dates above.",
           font=font(13, bold=False), fill=CREAM)
    # Bottom ticker
    ty = H - 40
    d.rectangle([0, ty, W, H], fill=YELLOW)
    d.text((12, ty + 10),
           "TICKER  BTC ~$51,100  •  RBI 6.00%  •  US payrolls −6,000  •  Brent ~$93  •  Gold ~$3,735",
           font=font(16), fill=INK)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, optimize=True)
    print(out, img.size, os.path.getsize(out))


if __name__ == "__main__":
    main()
