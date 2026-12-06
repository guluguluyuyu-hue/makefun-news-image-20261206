#!/usr/bin/env python3
"""Draw the 'world news of Sunday 6 December 2026 in one image' entry picture.

Flat, vector-style scenes + bold newspaper typography, rendered with PIL at 2x
and downscaled to 1024x1024 for clean edges. Fully offline and deterministic:
the same bytes come out of every run (no randomness, no timestamps in the PNG).

    python3 tools/make_image.py            # writes ../entry.png
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

S = 2  # supersampling factor
W = H = 1024

PAPER = (246, 241, 231)
INK = (20, 28, 46)
RED = (178, 34, 43)
CARD = (255, 253, 247)
CARD_LINE = (203, 192, 165)
GREY = (74, 78, 88)
WHITE = (255, 255, 255)

FONT_DIR = "/usr/share/fonts/truetype/liberation"
SERIF_B = f"{FONT_DIR}/LiberationSerif-Bold.ttf"
SANS = f"{FONT_DIR}/LiberationSans-Regular.ttf"
SANS_B = f"{FONT_DIR}/LiberationSans-Bold.ttf"

_cache = {}
def font(path, size):
    key = (path, size * S)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, size * S)
    return _cache[key]

img = Image.new("RGB", (W * S, H * S), PAPER)
d = ImageDraw.Draw(img, "RGBA")

def rect(draw, box, **kw):
    draw.rectangle([v * S for v in box], **kw)

def ellipse(draw, box, **kw):
    draw.ellipse([v * S for v in box], **kw)

def poly(draw, pts, **kw):
    draw.polygon([(x * S, y * S) for x, y in pts], **kw)

def line(draw, pts, **kw):
    if "width" in kw:
        kw["width"] = kw["width"] * S
    draw.line([(x * S, y * S) for x, y in pts], **kw)

def text(draw, pos, s, fnt, fill=INK, anchor="la"):
    draw.text((pos[0] * S, pos[1] * S), s, font=fnt, fill=fill, anchor=anchor)

def textw(s, fnt):
    return d.textlength(s, font=fnt) / S

def wrap(s, fnt, maxw):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        t = f"{cur} {w_}".strip()
        if textw(t, fnt) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines

def burst(draw, cx, cy, r1, r2, fill):
    pts = []
    for i in range(16):
        ang = math.pi * i / 8
        rad = r1 if i % 2 == 0 else r2
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    poly(draw, pts, fill=fill)

# ---------------------------------------------------------------- scenes
# Each scene draws on its own draw object inside a band (0, 0, w, h=64).

def scene_gaza(d, w, h):
    # Night over Gaza City: a residential tower, a flash at its top, smoke.
    rect(d, (0, 0, w, h), fill=(16, 20, 36))
    for sx, sy in [(28, 12), (90, 8), (330, 10), (400, 18), (440, 8), (250, 14)]:
        ellipse(d, (sx - 1, sy - 1, sx + 1, sy + 1), fill=WHITE)
    # Low rooftops on the left.
    for bx, bw, bh in [(0, 70, 22), (76, 56, 30), (380, 60, 26)]:
        rect(d, (bx, h - bh, bx + bw, h), fill=(10, 13, 26))
    # The residential tower, centre.
    tx, tw = 168, 96
    rect(d, (tx, 10, tx + tw, h), fill=(52, 58, 74))
    for r in range(4):
        for c in range(4):
            lit = (r + c) % 3 != 0
            rect(d, (tx + 10 + c * 22, 16 + r * 12, tx + 20 + c * 22, 24 + r * 12),
                 fill=(255, 196, 84) if lit else (24, 28, 40))
    # Flash burst at the tower's top corner.
    burst(d, tx + tw - 6, 12, 20, 9, (255, 122, 40))
    ellipse(d, (tx + tw - 13, 5, tx + tw + 1, 19), fill=(255, 214, 120))
    # Smoke drifting right from the flash.
    for dx, dy, r in [(tx + tw + 24, 8, 7), (tx + tw + 40, 4, 10), (tx + tw + 58, 10, 8)]:
        ellipse(d, (dx - r, dy - r, dx + r, dy + r), fill=(120, 124, 140, 190))
    # Ground line.
    rect(d, (0, h - 4, w, h), fill=(8, 10, 20))

def scene_ukraine(d, w, h):
    # Night sky over a city: drones with red lights, air-defence bursts.
    rect(d, (0, 0, w, h), fill=(18, 28, 56))
    for sx, sy in [(20, 8), (120, 14), (210, 6), (330, 12), (430, 8)]:
        ellipse(d, (sx - 1, sy - 1, sx + 1, sy + 1), fill=WHITE)
    # Apartment block along the bottom, some windows dark.
    rect(d, (0, 40, w, h), fill=(12, 15, 30))
    for i in range(14):
        lit = i % 4 != 1
        rect(d, (10 + i * 32, 46, 26 + i * 32, 56),
             fill=(255, 196, 84) if lit else (30, 34, 48))
    # Three drones: small dark crosses with a red navigation light.
    for dx, dy in [(90, 16), (200, 10), (330, 20)]:
        poly(d, [(dx - 16, dy), (dx + 16, dy), (dx + 20, dy + 3), (dx - 20, dy + 3)], fill=(70, 74, 86))
        poly(d, [(dx - 4, dy - 8), (dx + 4, dy - 8), (dx, dy + 4)], fill=(70, 74, 86))
        ellipse(d, (dx + 12, dy - 2, dx + 16, dy + 2), fill=(214, 40, 32))
    # Interception bursts.
    burst(d, 150, 26, 13, 6, (255, 214, 120))
    burst(d, 380, 12, 15, 7, (255, 196, 84))

def scene_rekodiq(d, w, h):
    # Desert dusk at the halted mine: headframe, dark huts, a CLOSED sign.
    rect(d, (0, 0, w, h), fill=(232, 190, 130))
    ellipse(d, (w - 70, 4, w - 34, 36), fill=(255, 214, 120))
    poly(d, [(0, h), (140, 16), (280, h)], fill=(170, 120, 70))
    poly(d, [(200, h), (340, 10), (w, h)], fill=(140, 96, 56))
    rect(d, (0, h - 16, w, h), fill=(120, 84, 52))
    # Headframe tower, left.
    hx = 60
    line(d, [(hx, h - 16), (hx + 14, 6)], fill=(40, 34, 28), width=4)
    line(d, [(hx + 34, h - 16), (hx + 20, 6)], fill=(40, 34, 28), width=4)
    line(d, [(hx, h - 16), (hx + 34, h - 16)], fill=(40, 34, 28), width=4)
    line(d, [(hx + 4, 32), (hx + 30, 32)], fill=(40, 34, 28), width=3)
    rect(d, (hx + 8, 6, hx + 26, 14), fill=(40, 34, 28))
    # Camp huts, windows dark: work has stopped.
    for bx in (180, 244):
        rect(d, (bx, h - 32, bx + 48, h - 16), fill=(90, 62, 40))
        poly(d, [(bx - 4, h - 32), (bx + 52, h - 32), (bx + 24, h - 42)], fill=(64, 44, 28))
        rect(d, (bx + 18, h - 26, bx + 30, h - 16), fill=(40, 34, 28))
    # A red CLOSED sign on a post, right.
    line(d, [(396, h - 16), (396, 18)], fill=(40, 34, 28), width=4)
    rect(d, (356, 8, 436, 32), fill=RED)
    text(d, (396, 20), "CLOSED", font(SANS_B, 14), fill=WHITE, anchor="mm")

def scene_gambia(d, w, h):
    # A bright day: ballot drum on the left, a results bar chart on the right.
    rect(d, (0, 0, w, h), fill=(196, 226, 188))
    ellipse(d, (w - 60, 4, w - 30, 30), fill=(255, 214, 90))
    poly(d, [(0, h), (90, 24), (180, h)], fill=(74, 128, 74))
    # The ballot drum in Gambian colours.
    dx, dy = 18, 12
    rect(d, (dx, dy, dx + 84, dy + 13), fill=(206, 44, 52))
    rect(d, (dx, dy + 13, dx + 84, dy + 24), fill=(255, 255, 255))
    rect(d, (dx, dy + 24, dx + 84, dy + 35), fill=(38, 84, 160))
    rect(d, (dx, dy + 35, dx + 84, dy + 46), fill=(255, 255, 255))
    rect(d, (dx, dy + 46, dx + 84, dy + 59), fill=(0, 120, 60))
    ellipse(d, (dx, dy - 6, dx + 84, dy + 7), fill=(230, 60, 40))
    ellipse(d, (dx + 35, dy - 16, dx + 49, dy - 2), fill=(255, 255, 255))
    # Three result bars with labels.
    bars = [("BARROW 50%", 186, (206, 44, 52)), ("DARBOE 28%", 104, (38, 84, 160)),
            ("BENS. 10%", 37, (0, 120, 60))]
    for i, (label, bw, col) in enumerate(bars):
        by = 8 + i * 18
        rect(d, (130, by, 130 + bw, by + 12), fill=col)
        text(d, (136 + bw, by + 6), label, font(SANS_B, 13), fill=INK, anchor="lm")

def scene_tankers(d, w, h):
    # Dusk in the Gulf: two tankers at anchor, one burning, a streak above.
    rect(d, (0, 0, w, 34), fill=(238, 150, 92))
    rect(d, (0, 34, w, h), fill=(22, 62, 92))
    ellipse(d, (w / 2 - 14, 8, w / 2 + 14, 34), fill=(255, 214, 120))
    # Tanker on the left, intact.
    tx, ty = 30, 44
    poly(d, [(tx, ty), (tx + 130, ty), (tx + 118, ty + 12), (tx + 12, ty + 12)], fill=(24, 28, 36))
    rect(d, (tx + 92, ty - 12, tx + 118, ty), fill=(220, 224, 230))
    rect(d, (tx + 14, ty - 8, tx + 26, ty), fill=(178, 34, 43))
    # Tanker on the right, on fire.
    ux, uy = 260, 44
    poly(d, [(ux, uy), (ux + 150, uy), (ux + 138, uy + 12), (ux + 12, uy + 12)], fill=(24, 28, 36))
    rect(d, (ux + 112, uy - 12, ux + 138, uy), fill=(220, 224, 230))
    rect(d, (ux + 16, uy - 8, ux + 28, uy), fill=(178, 34, 43))
    poly(d, [(ux + 44, uy), (ux + 58, uy - 22), (ux + 70, uy - 6), (ux + 84, uy - 26),
             (ux + 98, uy - 8), (ux + 112, uy)], fill=(255, 122, 40))
    poly(d, [(ux + 60, uy), (ux + 70, uy - 14), (ux + 82, uy - 4), (ux + 92, uy)], fill=(255, 196, 84))
    for sx, sy, r in [(ux + 78, 8, 7), (ux + 92, 2, 10), (ux + 108, 8, 8)]:
        ellipse(d, (sx - r, sy - r, sx + r, sy + r), fill=(120, 124, 140, 200))
    # A projectile streak crossing the sky.
    line(d, [(w - 150, 4), (w - 110, 18)], fill=(255, 255, 255), width=2)
    ellipse(d, (w - 108, 16, w - 104, 20), fill=(255, 214, 120))

def scene_nuclear(d, w, h):
    # A pale hearing room: the Capitol dome and an atom, seven days on the clock.
    rect(d, (0, 0, w, h), fill=(232, 236, 240))
    # Capitol dome silhouette, left.
    rect(d, (24, 48, 156, h), fill=(30, 42, 66))
    poly(d, [(24, 48), (156, 48), (146, 38), (34, 38)], fill=(30, 42, 66))
    ellipse(d, (64, 12, 116, 48), fill=(30, 42, 66))
    rect(d, (86, 2, 94, 14), fill=(30, 42, 66))
    for cx in (44, 66, 88, 110, 132):
        rect(d, (cx - 3, 52, cx + 3, h), fill=(232, 236, 240))
    # An atom, centre-right.
    ax, ay = 300, 32
    ellipse(d, (ax - 42, ay - 18, ax + 42, ay + 18), outline=(178, 34, 43), width=3)
    ellipse(d, (ax - 16, ay - 26, ax + 16, ay + 26), outline=(38, 84, 160), width=3)
    ellipse(d, (ax - 5, ay - 5, ax + 5, ay + 5), fill=(20, 28, 46))
    ellipse(d, (ax + 34, ay - 12, ax + 40, ay - 6), fill=(178, 34, 43))
    ellipse(d, (ax - 12, ay + 20, ax - 6, ay + 26), fill=(38, 84, 160))
    # The deadline.
    text(d, (w - 12, 10), "7 DAYS", font(SANS_B, 20), fill=RED, anchor="ra")
    text(d, (w - 12, 34), "TO DEC 13", font(SANS_B, 13), fill=GREY, anchor="ra")

def scene_crypto(d, w, h):
    # Dark control room: a padlock with a red crack, circuit traces, 0s and 1s.
    rect(d, (0, 0, w, h), fill=(14, 18, 34))
    # Circuit traces.
    line(d, [(0, 12), (60, 12), (60, 40), (120, 40)], fill=(40, 180, 120), width=2)
    line(d, [(w, 52), (400, 52), (400, 20), (340, 20)], fill=(40, 180, 120), width=2)
    for cx, cy in [(60, 12), (120, 40), (400, 52), (340, 20)]:
        ellipse(d, (cx - 3, cy - 3, cx + 3, cy + 3), fill=(40, 180, 120))
    # Scattered binary digits.
    for tx, ty, s in [(180, 8, "0"), (210, 16, "1"), (240, 6, "0"), (380, 40, "1"),
                      (420, 48, "0"), (160, 44, "1"), (300, 52, "0")]:
        text(d, (tx, ty), s, font(SANS_B, 13), fill=(40, 180, 120))
    # The padlock, centre-left.
    px, py = 96, 34
    d.arc([ (px - 16) * S, (py - 26) * S, (px + 16) * S, (py + 2) * S ], 180, 360,
          fill=(200, 204, 210), width=5 * S)
    rect(d, (px - 24, py - 8, px + 24, py + 24), fill=(200, 204, 210))
    ellipse(d, (px - 5, py - 2, px + 5, py + 8), fill=(20, 28, 46))
    poly(d, [(px - 4, py + 6), (px + 4, py + 6), (px + 8, py + 18), (px - 8, py + 18)], fill=(20, 28, 46))
    # The crack, in red.
    line(d, [(px - 24, py - 4), (px - 8, py + 4), (px - 14, py + 12), (px + 2, py + 18), (px + 24, py + 10)],
         fill=(214, 40, 32), width=3)
    text(d, (w - 12, 6), "PQC 2027", font(SANS_B, 13), fill=(40, 180, 120), anchor="ra")

def scene_dubai(d, w, h):
    # Homecoming: a plane coming in over a house with a Christmas tree.
    rect(d, (0, 0, w, h), fill=(168, 205, 224))
    ellipse(d, (w - 66, 6, w - 34, 34), fill=(255, 214, 90))
    # The plane, upper left.
    jx, jy = 120, 22
    poly(d, [(jx - 44, jy), (jx + 40, jy - 6), (jx + 58, jy), (jx + 40, jy + 6)], fill=(255, 255, 255))
    poly(d, [(jx - 8, jy - 2), (jx + 8, jy - 16), (jx + 18, jy - 2)], fill=(230, 234, 240))
    poly(d, [(jx - 12, jy + 2), (jx + 2, jy + 14), (jx + 12, jy + 2)], fill=(230, 234, 240))
    # Runway strip.
    rect(d, (0, h - 12, w, h), fill=(90, 94, 104))
    for i in range(8):
        rect(d, (16 + i * 56, h - 8, 40 + i * 56, h - 4), fill=(255, 255, 255))
    # The house, right.
    hx, hy = 330, 26
    rect(d, (hx, hy + 10, hx + 76, h - 12), fill=(240, 220, 180))
    poly(d, [(hx - 6, hy + 12), (hx + 38, hy - 8), (hx + 82, hy + 12)], fill=(178, 34, 43))
    rect(d, (hx + 30, hy + 16, hx + 46, h - 12), fill=(122, 84, 50))
    rect(d, (hx + 8, hy + 14, hx + 22, hy + 24), fill=(255, 196, 84))
    rect(d, (hx + 54, hy + 14, hx + 68, hy + 24), fill=(255, 196, 84))
    # A small Christmas tree beside the house.
    tx = 300
    poly(d, [(tx - 12, h - 12), (tx, h - 34), (tx + 12, h - 12)], fill=(0, 120, 60))
    poly(d, [(tx - 9, h - 24), (tx, h - 40), (tx + 9, h - 24)], fill=(0, 140, 70))
    rect(d, (tx - 3, h - 16, tx + 3, h - 12), fill=(122, 84, 50))
    ellipse(d, (tx - 2, h - 42, tx + 2, h - 38), fill=(255, 214, 90))

SCENES = [scene_gaza, scene_ukraine, scene_rekodiq, scene_gambia,
          scene_tankers, scene_nuclear, scene_crypto, scene_dubai]

STORIES = [
    ("GAZA · MIDEAST", "Israel says it killed Hamas military chief in Gaza",
     "IDF names Nafez Sabih, fifth wing chief killed since 2023; Hamas has not confirmed it."),
    ("UKRAINE · WAR", "Russia's overnight barrage wounds 24 in Zaporizhzhia",
     "Ukraine says 117 of 127 drones were downed; 24 hurt in Zaporizhzhia, four of them children."),
    ("PAKISTAN · ATTACK", "Barrick halts Reko Diq mine after 8 hostages killed",
     "Barrick suspends all work at the copper-gold site; US embassy says an American was saved."),
    ("THE GAMBIA · AFRICA", "Barrow leads Gambia count as results roll in",
     "With 64% counted, Barrow is on about 50%; the electoral commission is due to declare Sunday."),
    ("GULF · SHIPPING", "Four tankers hit off Fujairah as Gulf attacks spread",
     "India names the Desh Viraat among the stricken ships; Iran claims five tankers are on fire."),
    ("UNITED STATES · POLITICS", "Congress has 7 days to block Trump's Saudi nuclear deal",
     "The 30-year pact could take effect on 13 December unless both chambers vote it down."),
    ("TECH · AI", "AI models found flaws in the maths of internet encryption",
     "OpenAI and Anthropic say the flaws are old, no immediate threat; post-quantum shift sped up."),
    ("UNITED KINGDOM · JUSTICE", "Two Britons home after 18 years in a Dubai jail",
     "Ryan Cornelius, 72, and Charles Ridley land at Heathrow — home for Christmas at last."),
]

# ---------------------------------------------------------------- header
rect(d, (26, 24, W - 26, H - 24), outline=INK, width=2)
rect(d, (40, 36, W - 40, 64), fill=RED)
text(d, (W / 2, 50), "W O R L D   N E W S   ·   O N E   D A Y   ·   O N E   P I C T U R E",
     font(SANS_B, 20), fill=WHITE, anchor="mm")
text(d, (W / 2, 102), "THE WORLD IN A DAY", font(SERIF_B, 58), fill=INK, anchor="mm")
line(d, [(64, 144), (236, 144)], fill=RED, width=3)
line(d, [(W - 236, 144), (W - 64, 144)], fill=RED, width=3)
text(d, (W / 2, 144), "SUNDAY · 6 DECEMBER 2026", font(SANS_B, 31), fill=RED, anchor="mm")

# ---------------------------------------------------------------- panels
MX, GAP, TOP = 40, 14, 160
PW = (W - 2 * MX - GAP) // 2          # 465
PH, RGAP, SCENE_H = 188, 10, 64
for i, (tag, head, cap) in enumerate(STORIES):
    col, row = i % 2, i // 2
    px, py = MX + col * (PW + GAP), TOP + row * (PH + RGAP)
    rect(d, (px, py, px + PW, py + PH), fill=CARD, outline=CARD_LINE, width=2)
    band = Image.new("RGB", (PW * S, SCENE_H * S), PAPER)
    bd = ImageDraw.Draw(band, "RGBA")
    SCENES[i](bd, PW, SCENE_H)
    img.paste(band, (px * S, py * S))
    line(d, [(px, py + SCENE_H), (px + PW, py + SCENE_H)], fill=CARD_LINE, width=2)
    tx = px + 14
    text(d, (tx, py + SCENE_H + 6), tag, font(SANS_B, 15), fill=RED)
    yy = py + SCENE_H + 26
    for ln in wrap(head, font(SANS_B, 24), PW - 28):
        text(d, (tx, yy), ln, font(SANS_B, 24), fill=INK)
        yy += 27
    for ln in wrap(cap, font(SANS, 17), PW - 28):
        text(d, (tx, yy + 3), ln, font(SANS, 17), fill=GREY)
        yy += 20

# ---------------------------------------------------------------- footer line
text(d, (W / 2, 950),
     "ALSO IN THE DAY'S NEWS — US: Tornadoes sweep Texas to Arkansas; homes wrecked, no deaths reported",
     font(SANS_B, 16), fill=INK, anchor="ma")
text(d, (W / 2, 974),
     "Australia: surfer killed in shark attack · Azores floods injure 5 · Sources: Reuters · BBC · AP · CNN · UKMTO",
     font(SANS, 14), fill=GREY, anchor="ma")

img = img.resize((W, H), Image.LANCZOS)
out = Path(__file__).resolve().parent.parent / "entry.png"
img.save(out, format="PNG", optimize=True)
print(f"wrote {out} ({out.stat().st_size} bytes, {img.size[0]}x{img.size[1]})")
