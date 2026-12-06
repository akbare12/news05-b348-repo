#!/usr/bin/env python3
"""Render the 5 December 2026 world-news page (1024x1024) with Pillow."""
from PIL import Image, ImageDraw, ImageFont
import math, os

W = H = 1024
PLUM = (61, 18, 48); PLUM2 = (92, 28, 72); GOLD = (217, 164, 65)
CREAM = (246, 239, 227); PAPER = (255, 252, 245); INK = (32, 26, 34)
MUT = (104, 92, 104); RED = (178, 44, 52); TEAL = (20, 110, 108)
BLUE = (38, 84, 140); GREEN = (62, 122, 66); ORANGE = (214, 110, 40)
FD = "/usr/share/fonts/truetype/dejavu/"
def F(name, size): return ImageFont.truetype(FD + name, size)
SERIF = "DejaVuSerif-Bold.ttf"; SANS = "DejaVuSans.ttf"; BOLD = "DejaVuSans-Bold.ttf"
img = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(img)

def wrap(text, font, width):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=font) <= width: cur = trial
        else:
            if cur: lines.append(cur)
            cur = word
    if cur: lines.append(cur)
    return lines

def text(x, y, s, font, fill=INK, anchor="la"):
    d.text((x, y), s, font=font, fill=fill, anchor=anchor)

def block(x, y, s, font, width, fill=INK, leading=None, max_lines=9):
    leading = leading or int(font.size * 1.18)
    for i, line in enumerate(wrap(s, font, width)[:max_lines]):
        text(x, y + i * leading, line, font, fill)
    return y + min(len(wrap(s, font, width)), max_lines) * leading

def pill(x, y, label, color):
    f = F(BOLD, 9); w = d.textlength(label, font=f) + 14
    d.rounded_rectangle([x, y, x + w, y + 16], 8, fill=color)
    text(x + w / 2, y + 8, label, f, (255, 255, 255), "mm")
    return x + w

def num_badge(x, y, n, color=PLUM2):
    d.ellipse([x, y, x + 24, y + 24], fill=color)
    text(x + 12, y + 12, str(n), F(BOLD, 12), (255, 255, 255), "mm")

STATUS = {"CONFIRMED": GREEN, "REPORTED": BLUE, "CLAIM": RED,
          "SCHEDULED": ORANGE, "DETAIL": TEAL}

def scene(x, y, w, h, kind, sky):
    d.rounded_rectangle([x, y, x + w, y + h], 6, fill=sky)
    d.rectangle([x, y + h - max(10, h // 6), x + w, y + h], fill=(0, 0, 0))
    # darken ground strip by overlaying a translucent-feel solid band
    d.rectangle([x, y + h - max(10, h // 6), x + w, y + h], fill=(52, 44, 52))
    cx, cy = x + w // 2, y + h // 2
    s = min(w, h) / 100.0
    r = int(h * 0.44)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 255, 255), width=2)
    d.ellipse([x + 14, y + 8, x + 14 + h // 5, y + 8 + h // 5], fill=GOLD)
    if kind == "ballot":  # marble jar + queue silhouettes
        d.rounded_rectangle([cx - 26*s, cy - 26*s, cx + 26*s, cy + 30*s], 8, outline=(255,255,255), width=3)
        for i, c in enumerate([GOLD, TEAL, RED, GOLD, TEAL, RED]):
            d.ellipse([cx - 18*s + (i % 3) * 15*s, cy + 8*s + (i // 3) * 13*s,
                       cx - 7*s + (i % 3) * 15*s, cy + 19*s + (i // 3) * 13*s], fill=c)
        d.ellipse([cx - 6*s, cy - 44*s, cx + 6*s, cy - 32*s], fill=GOLD)
        for dx in (-w//3, w//3):
            d.ellipse([cx + dx - 7*s, cy - 8*s, cx + dx + 7*s, cy + 6*s], fill=(30,30,40))
            d.rectangle([cx + dx - 8*s, cy + 6*s, cx + dx + 8*s, cy + 32*s], fill=(30,30,40))
    elif kind == "fort":  # fort wall, flag, bars
        d.rectangle([x + 18*s, cy - 6*s, x + w - 18*s, cy + 32*s], fill=(196, 168, 128))
        for i in range(6):
            bx = x + 22*s + i * (w - 50*s) / 5
            d.rectangle([bx, cy - 20*s, bx + 12*s, cy - 6*s], fill=(196, 168, 128))
        d.line([cx, cy - 20*s, cx, cy - 52*s], fill=(255,255,255), width=3)
        d.polygon([(cx, cy - 52*s), (cx + 34*s, cy - 44*s), (cx, cy - 36*s)], fill=RED)
        for i in range(5):
            bx = cx - 24*s + i * 12*s
            d.line([bx, cy + 2*s, bx, cy + 30*s], fill=(40,40,50), width=3)
    elif kind == "city":  # skyline, drones, blast glow
        for i, bh in enumerate([38, 58, 44, 66, 50, 34]):
            bx = x + 14*s + i * (w - 28*s) / 6
            d.rectangle([bx, cy + 32*s - bh*s, bx + (w-40*s)/6, cy + 32*s], fill=(44, 42, 66))
            for r in range(3):
                d.rectangle([bx + 5*s, cy + 24*s - bh*s + r * 13*s, bx + 11*s, cy + 30*s - bh*s + r * 13*s], fill=GOLD)
        for dx, dy in [(-70, -42), (-24, -54), (30, -46), (74, -36)]:
            px, py = cx + dx*s, cy + dy*s
            d.line([px - 9*s, py, px + 9*s, py], fill=(255,255,255), width=2)
            d.ellipse([px - 3*s, py - 3*s, px + 3*s, py + 3*s], fill=RED)
        d.ellipse([cx + 40*s, cy - 18*s, cx + 78*s, cy + 20*s], fill=ORANGE)
        d.ellipse([cx + 50*s, cy - 8*s, cx + 68*s, cy + 10*s], fill=GOLD)
    elif kind == "jet":
        d.polygon([(cx - 52*s, cy + 8*s), (cx + 30*s, cy - 16*s), (cx + 58*s, cy - 4*s),
                   (cx + 18*s, cy + 6*s), (cx + 26*s, cy + 24*s), (cx - 6*s, cy + 12*s),
                   (cx - 34*s, cy + 26*s)], fill=(235, 238, 245))
        d.polygon([(cx + 8*s, cy - 12*s), (cx + 34*s, cy - 10*s), (cx + 20*s, cy - 2*s)], fill=BLUE)
        d.arc([cx - 70*s, cy - 44*s, cx + 10*s, cy + 30*s], 200, 330, fill=(255,255,255), width=3)
        d.ellipse([cx - 62*s, cy + 22*s, cx - 48*s, cy + 36*s], fill=GOLD)  # drone boat light
    elif kind == "shield":
        d.polygon([(cx, cy - 46*s), (cx + 36*s, cy - 32*s), (cx + 32*s, cy + 16*s),
                   (cx, cy + 40*s), (cx - 32*s, cy + 16*s), (cx - 36*s, cy - 32*s)], fill=TEAL)
        d.line([cx - 18*s, cy, cx - 4*s, cy + 16*s, cx + 22*s, cy - 20*s], fill=(255,255,255), width=5)
        d.line([x + 16*s, cy - 40*s, cx - 44*s, cy - 12*s], fill=RED, width=4)
        d.ellipse([cx - 52*s, cy - 20*s, cx - 36*s, cy - 4*s], fill=ORANGE)
    elif kind == "tunnel":
        d.pieslice([cx - 58*s, cy - 40*s, cx + 58*s, cy + 44*s], 180, 360, fill=(70, 62, 70))
        d.pieslice([cx - 40*s, cy - 24*s, cx + 40*s, cy + 44*s], 180, 360, fill=(24, 20, 26))
        for dx in (-22, 0, 22):
            d.polygon([(cx + dx*s, cy + 26*s), (cx + (dx+9)*s, cy - 6*s), (cx + (dx+18)*s, cy + 26*s)], fill=ORANGE)
            d.polygon([(cx + (dx+4)*s, cy + 26*s), (cx + (dx+9)*s, cy + 6*s), (cx + (dx+14)*s, cy + 26*s)], fill=GOLD)
    elif kind == "mine":
        d.polygon([(x + 12*s, cy + 32*s), (cx - 18*s, cy - 38*s), (cx + 8*s, cy + 32*s)], fill=(120, 96, 78))
        d.polygon([(cx - 6*s, cy + 32*s), (cx + 34*s, cy - 26*s), (x + w - 12*s, cy + 32*s)], fill=(96, 76, 64))
        d.rectangle([cx - 14*s, cy + 6*s, cx + 14*s, cy + 32*s], fill=(26, 22, 26))
        d.line([cx - 30*s, cy - 44*s, cx + 30*s, cy - 44*s], fill=GOLD, width=3)
        d.line([cx, cy - 44*s, cx, cy - 18*s], fill=GOLD, width=3)
    elif kind == "coin":
        pts = [(x + 16*s + i * (w - 32*s) / 6, cy - 26*s + i * 9*s + (12*s if i % 2 else 0)) for i in range(7)]
        d.line(pts, fill=RED, width=4)
        d.ellipse([cx - 30*s, cy - 34*s, cx + 30*s, cy + 26*s], fill=GOLD, outline=(150, 104, 20), width=3)
        text(cx, cy - 4*s, "B", F(BOLD, int(38*s)), (120, 80, 10), "ma")
    elif kind == "pylon":
        d.line([cx, cy - 46*s, cx - 30*s, cy + 34*s], fill=(230,230,235), width=4)
        d.line([cx, cy - 46*s, cx + 30*s, cy + 34*s], fill=(230,230,235), width=4)
        d.line([cx - 44*s, cy - 34*s, cx + 44*s, cy - 34*s], fill=(230,230,235), width=4)
        d.line([cx - 34*s, cy - 12*s, cx + 34*s, cy - 12*s], fill=(230,230,235), width=3)
        d.line([cx - 20*s, cy + 12*s, cx + 20*s, cy + 12*s], fill=(230,230,235), width=3)
        text(cx + 52*s, cy - 40*s, "OFF", F(BOLD, int(15*s)), GOLD, "ma")
    elif kind == "dome":
        d.pieslice([cx - 44*s, cy - 46*s, cx + 44*s, cy + 22*s], 180, 360, fill=(238, 226, 200))
        d.rectangle([cx - 52*s, cy - 12*s, cx + 52*s, cy + 30*s], fill=(220, 204, 172))
        for i in range(5):
            bx = cx - 40*s + i * 20*s
            d.rectangle([bx, cy - 4*s, bx + 8*s, cy + 28*s], fill=PLUM2)
        d.ellipse([cx - 5*s, cy - 56*s, cx + 5*s, cy - 46*s], fill=GOLD)
    elif kind == "ship":
        d.polygon([(x + 18*s, cy + 14*s), (x + w - 18*s, cy + 14*s), (x + w - 36*s, cy + 34*s), (x + 36*s, cy + 34*s)], fill=(40, 48, 66))
        d.rectangle([cx - 44*s, cy - 8*s, cx + 30*s, cy + 14*s], fill=RED)
        d.rectangle([cx + 34*s, cy - 24*s, cx + 52*s, cy + 14*s], fill=(235,235,240))
        for dx in (-30, -6, 18):
            d.polygon([(cx + dx*s, cy - 8*s), (cx + (dx+8)*s, cy - 34*s), (cx + (dx+16)*s, cy - 8*s)], fill=ORANGE)
    elif kind == "plant":
        d.rectangle([cx - 50*s, cy + 2*s, cx + 50*s, cy + 32*s], fill=(90, 96, 110))
        d.rectangle([cx + 18*s, cy - 42*s, cx + 34*s, cy + 4*s], fill=(120, 126, 140))
        d.ellipse([cx - 42*s, cy - 46*s, cx + 6*s, cy + 2*s], fill=(200, 200, 205))
        d.ellipse([cx - 26*s, cy - 58*s, cx + 14*s, cy - 18*s], fill=(225, 225, 230))
        text(cx - 58*s, cy - 44*s, "5", F(BOLD, int(26*s)), (255,255,255), "ma")
    elif kind == "podium":
        d.polygon([(cx - 34*s, cy + 34*s), (cx + 34*s, cy + 34*s), (cx + 24*s, cy - 6*s), (cx - 24*s, cy - 6*s)], fill=PLUM2)
        d.ellipse([cx - 13*s, cy - 40*s, cx + 13*s, cy - 14*s], fill=(238, 204, 170))
        d.line([cx + 22*s, cy - 4*s, cx + 40*s, cy - 34*s], fill=(30,30,40), width=3)
        d.ellipse([cx + 34*s, cy - 44*s, cx + 48*s, cy - 30*s], fill=(30,30,40))
        d.ellipse([cx - 11*s, cy + 6*s, cx + 11*s, cy + 28*s], fill=GOLD)

# ---- masthead (plum) + ticker (gold) ----
d.rectangle([0, 0, W, 96], fill=PLUM)
d.rectangle([0, 92, W, 96], fill=GOLD)
text(16, 10, "THE WORLD IN ONE PAGE", F(BOLD, 13), GOLD)
text(16, 28, "Saturday 5 December 2026", F(SERIF, 44), (255, 248, 235))
text(1008, 14, "31 STORIES", F(BOLD, 17), (255, 255, 255), "ra")
text(1008, 38, "13 PICTURED", F(BOLD, 13), GOLD, "ra")
text(1008, 58, "ONE DAY · CHECKED", F(BOLD, 11), (232, 214, 232), "ra")
d.rectangle([0, 96, W, 120], fill=GOLD)
ticker = ("GAMBIA VOTES ◆ FORT HOOD 1PM CST ◆ KYIV+KANIV BARRAGE ◆ "
          "F-16 HORMUZ CLAIM ◆ RIYADH 3RD NIGHT ◆ BTC $41–45K")
text(512, 101, ticker, F(BOLD, 12), (52, 30, 8), "ma")

# ---- KPI strip: 7 exact numbers from the pool ----
kpis = [("1.15M", "Gambia voters"), ("4", "killed Kyiv/Kaniv"),
        ("123", "drones overnight"), ("26", "Fujian tunnel dead"),
        ("5 + ~30", "Reko Diq dead/hostages"), ("1961", "last US military execution"),
        ("3rd", "night over Riyadh")]
kx = 12
for ki, (val, lab) in enumerate(kpis):
    kw = 1000 / 7
    fill = PLUM2 if ki % 2 == 0 else (240, 214, 150)
    d.rounded_rectangle([kx, 126, kx + kw - 6, 166], 6, fill=fill)
    text(kx + (kw - 6) / 2, 130, val, F(BOLD, 19),
         (255, 244, 220) if ki % 2 == 0 else PLUM, "ma")
    block(kx + 6, 152, lab, F(SANS, 9), kw - 18,
          (232, 214, 232) if ki % 2 == 0 else (92, 64, 30), 10, 1)
    kx += kw

# ---- 3 heroes ----
heroes = [
    (1, "AFRICA · ELECTION", "Gambia votes: Barrow seeks a third term",
     "1.15M voters, 7 candidates, marbles in drums test whether "
     "incumbency can be beaten at the ballot box.",
     "WHY: the marble count is hard to rig quietly.",
     "WIRE REPORTS", "CONFIRMED", "ballot", (128, 186, 174)),
    (2, "UNITED STATES · MILITARY JUSTICE", "Fort Hood: firing squad set for 1pm CST",
     "Scheduled today: first US military execution since 1961; "
     "13 killed in 2009. Not yet carried out.",
     "WHY: a 65-year pause ends, if it proceeds.",
     "OFFICIALS", "SCHEDULED", "fort", (196, 206, 224)),
    (3, "EUROPE · WAR", "Russian barrage hits Kyiv and Kaniv overnight",
     "123 drones, 25 cruise missiles, 4 killed; all-day power "
     "cuts. A hit on the Kaniv dam is claimed.",
     "WHY: grid strikes turn winter into a weapon.",
     "WIRE REPORTS", "CONFIRMED", "city", (40, 44, 84)),
]
hx = 12
for n, kick, head, deck, why, src, status, kind, sky in heroes:
    hw = 328
    d.rounded_rectangle([hx, 172, hx + hw, 386], 8, fill=PAPER, outline=(214, 198, 178))
    scene(hx + 6, 178, hw - 12, 72, kind, sky)
    num_badge(hx + 10, 254, n)
    text(hx + 40, 260, kick, F(BOLD, 10), RED)
    y = block(hx + 10, 282, head, F(BOLD, 17), hw - 20, INK, 20, 2)
    y = block(hx + 10, 324, deck, F(SANS, 11), hw - 20, (58, 50, 60), 14, 2)
    text(hx + 10, 354, why, F(BOLD, 9), TEAL)
    text(hx + 10, 368, src, F(BOLD, 9), MUT)
    pill(hx + hw - 92, 366, status, STATUS[status])
    hx += hw + 8

# ---- 10 pictured cards (stories 4-13; 13 pictured in all) ----
cards = [
    (4, "MIDDLE EAST · AIR", "US F-16 down near Hormuz",
     "Pilot ejected off Oman, rescued by drone boat. Cause disputed.",
     "WIRE", "CLAIM", "jet", (52, 96, 140)),
    (5, "MIDDLE EAST · MISSILES", "Houthi missile downed over Riyadh",
     "Third night of attacks; Farasan pier hit, limited damage.",
     "WIRE", "REPORTED", "shield", (70, 90, 110)),
    (6, "ASIA · DISASTER", "Fujian tunnel truck fire kills 26",
     "A truck fire inside a tunnel in Fujian province leaves 26 dead.",
     "WIRE", "CONFIRMED", "tunnel", (84, 70, 76)),
    (7, "ASIA · ATTACK", "Reko Diq mine attack: 5 killed",
     "About 24–30 hostages incl. foreigners; 950+ people secured.",
     "WIRE", "REPORTED", "mine", (128, 104, 76)),
    (8, "MARKETS · CRYPTO", "Bitcoin below $50k",
     "Traded $41–45k intraday on quantum/AI fears.",
     "MARKET DATA", "REPORTED", "coin", (52, 52, 78)),
    (9, "EUROPE · ENERGY", "Ukraine: all-day power cuts",
     "Grid strikes force all-day cuts across Ukraine after the barrage.",
     "OFFICIALS", "CONFIRMED", "pylon", (44, 52, 74)),
    (10, "MIDDLE EAST · DIPLOMACY", "Doha Forum opens",
     "Iran/US stalemate in focus as Araghchi attends the forum.",
     "WIRE", "REPORTED", "dome", (150, 120, 84)),
    (11, "MIDDLE EAST · SHIPPING", "Tankers hit off Fujairah",
     "Tankers hit and on fire off Fujairah/UAE, near the Hormuz route.",
     "WIRE", "REPORTED", "ship", (46, 84, 110)),
    (12, "EUROPE · EXPLOSION", "Sarov explosion: 5 dead",
     "Five dead in the Sarov explosion; radiation reported normal.",
     "WIRE", "REPORTED", "plant", (96, 104, 118)),
    (13, "UNITED STATES · WHITE HOUSE", "Waltz named press secretary",
     "Waltz is reported named White House press secretary.",
     "WIRE", "REPORTED", "podium", (92, 64, 96)),
]
for i, (n, kick, head, deck, src, status, kind, sky) in enumerate(cards):
    col, row = i % 5, i // 5
    cx0 = 12 + col * 201; cy0 = 392 + row * 134; cw, ch = 193, 130
    d.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + ch], 7, fill=PAPER, outline=(214, 198, 178))
    scene(cx0 + 5, cy0 + 5, cw - 10, 34, kind, sky)
    d.ellipse([cx0 + 8, cy0 + 42, cx0 + 28, cy0 + 62], fill=PLUM2)
    text(cx0 + 18, cy0 + 52, str(n), F(BOLD, 11), (255, 255, 255), "mm")
    text(cx0 + 32, cy0 + 46, kick, F(BOLD, 8), RED)
    y = block(cx0 + 8, cy0 + 64, head, F(BOLD, 12), cw - 16, INK, 13, 2)
    block(cx0 + 8, cy0 + 90, deck, F(SANS, 10), cw - 16, (58, 50, 60), 11, 2)
    text(cx0 + 8, cy0 + ch - 15, src, F(BOLD, 8), MUT)
    pill(cx0 + cw - 76, cy0 + ch - 18, status, STATUS[status])

# ---- ALSO (dark, bottom-left): stories 14-31 ----
also = [
    (14, "Gambia: marbles, not paper ballots", "WIRE", "DETAIL"),
    (15, "Gambia: 7 candidates chase Barrow", "WIRE", "DETAIL"),
    (16, "Farasan pier: limited damage", "WIRE", "REPORTED"),
    (17, "Kaniv dam hit claimed; traffic closed", "WIRE", "CLAIM"),
    (18, "Hormuz cause: friendly-fire vs SAM", "WIRE", "CLAIM"),
    (19, "Pilot rescued by drone boat", "WIRE", "DETAIL"),
    (20, "Reko Diq: 950+ people secured", "WIRE", "REPORTED"),
    (21, "Hostages incl. foreigners, ~24–30", "WIRE", "REPORTED"),
    (22, "Bitcoin under $50k all day", "MARKETS", "DETAIL"),
    (23, "Quantum/AI fears hit crypto", "MARKETS", "REPORTED"),
    (24, "Araghchi at Doha; stalemate holds", "WIRE", "REPORTED"),
    (25, "Hezbollah: Qassem protest campaign", "WIRE", "REPORTED"),
    (26, "Artex hack claim; China denies", "WIRE", "CLAIM"),
    (27, "123 drones + 25 cruise missiles", "WIRE", "DETAIL"),
    (28, "Grid strikes drive Ukraine cuts", "OFFICIALS", "DETAIL"),
    (29, "Tanker fires near Hormuz route", "WIRE", "REPORTED"),
    (30, "Sarov: radiation reported normal", "WIRE", "REPORTED"),
    (31, "Fort Hood: 13 killed in 2009", "OFFICIALS", "DETAIL"),
]
d.rounded_rectangle([12, 660, 506, 946], 8, fill=(74, 36, 84))
text(24, 668, "ALSO TODAY — 14–31", F(BOLD, 14), GOLD)
text(494, 670, "detail + developing", F(SANS, 10), (214, 196, 220), "ra")
for i, (n, head, src, status) in enumerate(also):
    col, row = i // 9, i % 9
    ax = 24 + col * 242; ay = 694 + row * 27
    d.ellipse([ax, ay, ax + 20, ay + 20], fill=GOLD)
    text(ax + 10, ay + 10, str(n), F(BOLD, 10), (52, 30, 8), "mm")
    block(ax + 25, ay - 1, head, F(BOLD, 9), 208, (246, 240, 248), 11, 1)
    text(ax + 25, ay + 15, src + " · " + status, F(BOLD, 7),
         (240, 170, 170) if status == "CLAIM" else (190, 200, 220))

# ---- world map with numbered pins (bottom-right) ----
mx, my, mw, mh = 514, 660, 498, 286
d.rounded_rectangle([mx, my, mx + mw, my + mh], 8, fill=(168, 200, 214), outline=(140, 170, 186))
text(mx + 12, my + 8, "WHERE IT HAPPENED — pins = story numbers", F(BOLD, 12), PLUM)
# rough continents as polygons in a 470x210 box
ox, oy, ow, oh = mx + 14, my + 34, 470, 208
def P(points): return [(ox + px * ow, oy + py * oh) for px, py in points]
LAND = (104, 146, 104)
d.polygon(P([(0.02,0.30),(0.08,0.16),(0.20,0.10),(0.27,0.16),(0.26,0.30),(0.20,0.38),(0.16,0.46),(0.11,0.42),(0.05,0.40)]), fill=LAND)  # N America
d.polygon(P([(0.17,0.52),(0.24,0.50),(0.27,0.62),(0.23,0.82),(0.19,0.92),(0.17,0.70)]), fill=LAND)  # S America
d.polygon(P([(0.44,0.22),(0.52,0.16),(0.56,0.24),(0.52,0.34),(0.46,0.34),(0.43,0.28)]), fill=LAND)  # Europe
d.polygon(P([(0.45,0.38),(0.55,0.36),(0.60,0.48),(0.56,0.72),(0.51,0.80),(0.47,0.62),(0.44,0.48)]), fill=LAND)  # Africa
d.polygon(P([(0.56,0.20),(0.74,0.12),(0.88,0.18),(0.90,0.34),(0.82,0.46),(0.76,0.40),(0.72,0.56),(0.67,0.44),(0.60,0.40),(0.56,0.30)]), fill=LAND)  # Asia
d.polygon(P([(0.80,0.62),(0.90,0.60),(0.92,0.74),(0.83,0.78)]), fill=LAND)  # Australia
pins = [(1,0.45,0.46),(2,0.17,0.38),(3,0.545,0.24),(4,0.64,0.40),(5,0.585,0.44),
        (6,0.815,0.42),(7,0.69,0.42),(8,0.33,0.34),(9,0.565,0.31),(10,0.615,0.47),
        (11,0.66,0.47),(12,0.61,0.20),(13,0.235,0.32)]
for n, px, py in pins:
    cxp, cyp = ox + px * ow, oy + py * oh
    d.ellipse([cxp - 10, cyp - 10, cxp + 10, cyp + 10], fill=RED, outline=(255,255,255), width=2)
    text(cxp, cyp, str(n), F(BOLD, 10), (255, 255, 255), "mm")
text(mx + 12, my + mh - 22, "1 Gambia · 2 Fort Hood · 3 Kyiv/Kaniv · 4 Hormuz · 5 Riyadh · 6 Fujian · 7 Reko Diq",
     F(BOLD, 9), (70, 80, 96))
text(mx + 12, my + mh - 11, "8 Bitcoin (global) · 9 Ukraine · 10 Doha · 11 Fujairah · 12 Sarov · 13 Washington",
     F(BOLD, 9), (70, 80, 96))

# ---- DATE CHECK (2 lines) + footer ----
d.rounded_rectangle([12, 952, 1012, 986], 6, fill=(44, 26, 54), outline=GOLD)
text(24, 956, "DATE CHECK:", F(BOLD, 11), GOLD)
text(24, 970, "Bolton's 6 months, US jobs −6,000 and Tunisia's 23 migrant deaths were 4 Dec finals — left out of today's leads.",
     F(SANS, 11), (246, 240, 248))
text(1000, 956, "5 DEC ONLY", F(BOLD, 11), GOLD, "ra")
text(1000, 970, "Hormuz cause + Kaniv dam = CLAIM.", F(BOLD, 11), (255, 170, 170), "ra")
d.rectangle([0, 992, W, H], fill=PLUM)
text(16, 1000, "Sources: wire reports · officials · market data  |  Pills: CONFIRMED / REPORTED / CLAIM / SCHEDULED",
     F(BOLD, 11), (246, 238, 248))
text(1008, 1000, "Saturday 5 Dec 2026", F(BOLD, 11), GOLD, "ra")

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
img.save(out)
print(out, img.size)
