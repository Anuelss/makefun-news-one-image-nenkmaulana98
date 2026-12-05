#!/usr/bin/env python3
"""news-image-20261206 — Sum up Sunday 6 December 2026's world news in one image.

Pure Python 3.13 standard library only. Draws a 1024x1024 PNG with a small
built-in 5x7 bitmap font and simple vector pictograms, then writes it to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

Layout: masthead, one full-width lead story, four smaller stories in a 2x2
grid, an "in brief" strip for Saturday's news (clearly dated 5 Dec), footer.

Stories (all reported on Sunday 6 December 2026 — see README.md for sources):
  LEAD. Trump names UN Ambassador Mike Waltz White House press secretary,
        starting 1 January 2027. (New York Times / The Daily Jagran, 6 Dec)
  1. US F-16 pilot rescued off Oman after a crash near the Strait of Hormuz.
     (AP / Paris Times, 6 Dec)
  2. Russian overnight strikes on Kyiv kill at least two, injure 17.
     (Paris Times, 6 Dec)
  3. UNESCO recognises henna as Intangible Cultural Heritage; India's
     total listings reach 17. (The Daily Jagran, 6 Dec)
  4. Indonesia showcases a $194-billion investment pipeline at the New
     Asia Forum in Bali. (The Daily Jagran, 6 Dec)
  5. World champion D Gukesh draws game 8 vs Javokhir Sindarov at the
     World Chess Championship. (The Daily Jagran, 6 Dec)
  IN BRIEF (Saturday 5 Dec, clearly labelled): China tunnel fire kills 26;
  ex-Trump adviser John Bolton jailed 6 months; The Gambia votes with
  marbles in its presidential election.

Deterministic: fixed palette, fixed layout, no randomness, no timestamps,
no network. Two runs produce byte-identical output.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
NAVY = (13, 27, 42)
NAVY2 = (20, 42, 66)
GOLD = (201, 162, 39)
CREAM = (247, 243, 234)
INK = (26, 26, 26)
MUTED = (96, 96, 96)
WHITE = (255, 255, 255)
SKY = (176, 216, 240)
SEA = (38, 110, 160)

TAG_COLORS = [
    (31, 78, 140),     # USA — blue (lead)
    (178, 34, 34),     # Middle East — brick red
    (46, 125, 50),     # Europe — green
    (204, 85, 0),      # Culture — orange
    (106, 27, 154),    # Asia — purple
    (0, 121, 107),     # Sport — teal
]

# ------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits ("1" = on). Written from scratch for this entry.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    ">": ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    "<": ("00001", "00010", "00100", "01000", "00100", "00010", "00001"),
    "*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
}


class Canvas:
    """An RGB pixel buffer with simple drawing primitives."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def fill_rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        r, g, b = color
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = r, g, b

    def line(self, x0, y0, x1, y1, color, thick=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            for a in range(thick):
                for b in range(thick):
                    self.set(x0 + a, y0 + b, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def fill_circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def circle(self, cx, cy, r, color, thick=2):
        for a in range(0, 360, 2):
            t = math.radians(a)
            self.fill_circle(cx + int(r * math.cos(t)), cy + int(r * math.sin(t)),
                             thick, color)

    def ellipse(self, cx, cy, rx, ry, color, rot_deg=0, thick=2):
        rot = math.radians(rot_deg)
        for a in range(0, 360, 2):
            t = math.radians(a)
            ex = rx * math.cos(t)
            ey = ry * math.sin(t)
            x = cx + int(ex * math.cos(rot) - ey * math.sin(rot))
            y = cy + int(ex * math.sin(rot) + ey * math.cos(rot))
            self.fill_circle(x, y, thick, color)

    def fill_tri(self, p0, p1, p2, color):
        pts = sorted([p0, p1, p2], key=lambda p: p[1])
        (x0, y0), (x1, y1), (x2, y2) = pts
        if y0 == y2:
            return
        for y in range(y0, y2 + 1):
            if y < y1:
                t1 = (y - y0) / max(1, y1 - y0)
                xa = x0 + (x1 - x0) * t1
            else:
                t1 = (y - y1) / max(1, y2 - y1)
                xa = x1 + (x2 - x1) * t1
            t2 = (y - y0) / max(1, y2 - y0)
            xb = x0 + (x2 - x0) * t2
            lo, hi = sorted((int(xa), int(xb)))
            self.fill_rect(lo, y, hi - lo + 1, 1, color)

    # ------------------------------------------------------------ text
    def text(self, x, y, s, scale, color):
        s = s.upper()  # the built-in 5x7 font covers A-Z, 0-9, punctuation
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, color)
            cx += 6 * scale
        return cx

    def text_width(self, s, scale):
        return len(s) * 6 * scale

    def text_centered(self, y, s, scale, color):
        x = (self.w - self.text_width(s, scale)) // 2
        self.text(x, y, s, scale, color)

    def wrap(self, s, max_chars):
        lines, cur = [], ""
        for word in s.split(" "):
            if cur and len(cur) + 1 + len(word) > max_chars:
                lines.append(cur)
                cur = word
            else:
                cur = (cur + " " + word) if cur else word
        if cur:
            lines.append(cur)
        return lines


# -------------------------------------------------------------- pictograms
# Card pictograms draw a small scene inside a 120x120 box at (x0, y0).

def pic_jet(c, x0, y0):
    c.fill_rect(x0, y0, 120, 120, SKY)
    c.fill_circle(x0 + 92, y0 + 22, 12, (255, 214, 64))          # sun
    c.fill_rect(x0 + 22, y0 + 52, 62, 10, (60, 60, 60))          # fuselage
    c.fill_tri((x0 + 84, y0 + 52), (x0 + 84, y0 + 62),
               (x0 + 104, y0 + 57), (60, 60, 60))                # nose
    c.fill_tri((x0 + 38, y0 + 52), (x0 + 58, y0 + 52),
               (x0 + 46, y0 + 30), (90, 90, 90))                 # top wing
    c.fill_tri((x0 + 38, y0 + 62), (x0 + 58, y0 + 62),
               (x0 + 46, y0 + 84), (90, 90, 90))                 # bottom wing
    c.fill_tri((x0 + 22, y0 + 52), (x0 + 30, y0 + 52),
               (x0 + 24, y0 + 36), (90, 90, 90))                 # tail fin
    c.fill_rect(x0 + 16, y0 + 54, 8, 6, (220, 60, 40))           # exhaust
    c.fill_rect(x0, y0 + 96, 120, 24, SEA)                       # sea
    for wx in range(0, 120, 24):
        c.line(x0 + wx, y0 + 102, x0 + wx + 12, y0 + 98, WHITE, 2)
        c.line(x0 + wx + 12, y0 + 98, x0 + wx + 24, y0 + 102, WHITE, 2)
    c.fill_rect(x0 + 46, y0 + 104, 28, 8, (220, 60, 40))         # rescue boat


def pic_city_fire(c, x0, y0):
    c.fill_rect(x0, y0, 120, 120, (40, 40, 44))                  # night sky
    c.fill_rect(x0 + 8, y0 + 66, 30, 54, (90, 90, 96))           # buildings
    c.fill_rect(x0 + 46, y0 + 78, 28, 42, (110, 110, 116))
    c.fill_rect(x0 + 82, y0 + 58, 30, 62, (90, 90, 96))
    for wy in (76, 92):
        for wx in (14, 26, 52, 64, 88, 100):
            c.fill_rect(x0 + wx, y0 + wy, 6, 6, (255, 214, 64))
    c.fill_tri((x0 + 52, y0 + 14), (x0 + 68, y0 + 14),
               (x0 + 60, y0 + 52), (240, 120, 20))               # flame
    c.fill_circle(x0 + 60, y0 + 48, 14, (240, 120, 20))
    c.fill_circle(x0 + 60, y0 + 54, 8, (255, 214, 64))
    c.fill_rect(x0, y0 + 112, 120, 8, (70, 70, 76))


def pic_henna(c, x0, y0):
    c.fill_rect(x0, y0, 120, 120, (250, 232, 205))               # warm sand
    # henna hand: palm + fingers in deep red-brown
    henna = (139, 47, 26)
    c.fill_rect(x0 + 42, y0 + 34, 36, 62, henna)                 # palm
    for fx in (42, 54, 66, 78):
        c.fill_rect(x0 + fx, y0 + 12, 10, 26, henna)             # fingers
    c.fill_tri((x0 + 78, y0 + 52), (x0 + 92, y0 + 44),
               (x0 + 92, y0 + 62), henna)                        # thumb
    # paisley dots and swirls on the palm
    c.fill_circle(x0 + 60, y0 + 58, 10, GOLD)
    c.fill_circle(x0 + 60, y0 + 58, 5, (250, 232, 205))
    c.fill_circle(x0 + 48, y0 + 78, 4, GOLD)
    c.fill_circle(x0 + 72, y0 + 78, 4, GOLD)
    c.fill_circle(x0 + 60, y0 + 90, 4, GOLD)
    # cuff of bangles
    c.fill_rect(x0 + 38, y0 + 98, 44, 6, GOLD)
    c.fill_rect(x0 + 38, y0 + 106, 44, 6, (178, 34, 34))


def pic_chart(c, x0, y0):
    c.fill_rect(x0, y0, 120, 120, (232, 236, 240))
    # rising bars
    heights = [26, 40, 34, 56, 48, 72]
    for i, hh in enumerate(heights):
        bx = x0 + 10 + i * 18
        c.fill_rect(bx, y0 + 100 - hh, 13, hh, (31, 78, 140))
    c.fill_rect(x0 + 8, y0 + 100, 106, 4, (60, 60, 66))          # axis
    # trend arrow
    c.line(x0 + 12, y0 + 66, x0 + 108, y0 + 20, (204, 85, 0), 3)
    c.fill_tri((x0 + 96, y0 + 20), (x0 + 110, y0 + 20),
               (x0 + 108, y0 + 34), (204, 85, 0))
    c.fill_circle(x0 + 108, y0 + 20, 5, (204, 85, 0))


def pic_chess(c, x0, y0):
    # 8x8 board, 15px squares
    for r in range(8):
        for col in range(8):
            light = (r + col) % 2 == 0
            c.fill_rect(x0 + col * 15, y0 + r * 15, 15, 15,
                        (240, 217, 181) if light else (181, 136, 99))
    # two kings facing off: white king left, black king right
    c.fill_circle(x0 + 30, y0 + 52, 11, WHITE)
    c.fill_rect(x0 + 22, y0 + 62, 16, 12, WHITE)
    c.fill_rect(x0 + 27, y0 + 38, 6, 12, WHITE)
    c.fill_rect(x0 + 24, y0 + 41, 12, 6, WHITE)
    c.fill_circle(x0 + 90, y0 + 52, 11, (40, 40, 40))
    c.fill_rect(x0 + 82, y0 + 62, 16, 12, (40, 40, 40))
    c.fill_rect(x0 + 87, y0 + 38, 6, 12, (40, 40, 40))
    c.fill_rect(x0 + 84, y0 + 41, 12, 6, (40, 40, 40))
    # draw marker between them
    c.fill_rect(x0 + 52, y0 + 54, 16, 4, GOLD)


def pic_podium(c, x0, y0, s):
    """Lead-scene podium in an s x s box: flags, podium, microphones."""
    c.fill_rect(x0, y0, s, s, NAVY2)
    # backdrop flags: USA stripes + blue field
    fx = x0 + 18
    for i in range(7):
        c.fill_rect(fx, y0 + 22 + i * 12, 64, 12,
                    (178, 34, 52) if i % 2 == 0 else WHITE)
    c.fill_rect(fx, y0 + 22, 28, 36, (31, 78, 140))
    # second flag: plain gold-blue banner
    fx = x0 + s - 82
    c.fill_rect(fx, y0 + 22, 64, 42, (31, 78, 140))
    c.fill_rect(fx, y0 + 64, 64, 42, GOLD)
    # seal circle
    c.fill_circle(x0 + s // 2, y0 + 66, 30, GOLD)
    c.fill_circle(x0 + s // 2, y0 + 66, 22, NAVY)
    c.fill_circle(x0 + s // 2, y0 + 66, 10, WHITE)
    # podium
    c.fill_rect(x0 + s // 2 - 90, y0 + 150, 180, 90, (60, 60, 66))
    c.fill_rect(x0 + s // 2 - 90, y0 + 150, 180, 10, GOLD)
    # microphones
    c.line(x0 + s // 2 - 34, y0 + 150, x0 + s // 2 - 52, y0 + 108,
           (200, 200, 200), 4)
    c.line(x0 + s // 2 + 34, y0 + 150, x0 + s // 2 + 52, y0 + 108,
           (200, 200, 200), 4)
    c.fill_circle(x0 + s // 2 - 54, y0 + 106, 8, (40, 40, 40))
    c.fill_circle(x0 + s // 2 + 54, y0 + 106, 8, (40, 40, 40))
    # speaker silhouette behind the podium
    c.fill_circle(x0 + s // 2, y0 + 118, 22, (200, 170, 120))
    c.fill_tri((x0 + s // 2 - 34, y0 + 150), (x0 + s // 2 + 34, y0 + 150),
               (x0 + s // 2, y0 + 132), (30, 40, 60))


PICTOGRAMS = {
    "jet": pic_jet,
    "fire": pic_city_fire,
    "henna": pic_henna,
    "chart": pic_chart,
    "chess": pic_chess,
}

# --------------------------------------------------------------- stories
LEAD = {
    "tag": "USA — WHITE HOUSE",
    "headline": "WALTZ TO BE PRESS SECRETARY",
    "body": "President Donald Trump has named UN Ambassador Mike Waltz as the "
            "next White House press secretary from 1 January 2027. "
            "Waltz, the former national security adviser, was once at the "
            "centre of the Signal chat row.",
    "source": "SOURCE: NEW YORK TIMES, 6 DEC 2026",
}

STORIES = [
    {
        "tag": "MIDDLE EAST",
        "pic": "jet",
        "headline": "F-16 PILOT RESCUED",
        "body": "A US F-16 jet went down near the Strait of Hormuz and its "
                "pilot was rescued off Oman in good health, US Central "
                "Command said. The cause is under investigation.",
        "source": "AP, 6 DEC 2026",
    },
    {
        "tag": "EUROPE",
        "pic": "fire",
        "headline": "KYIV STRIKES KILL 2",
        "body": "Russian overnight missile and drone attacks on Kyiv killed "
                "at least two people and injured 17, Ukrainian officials "
                "said. Poland scrambled jets to guard its airspace.",
        "source": "PARIS TIMES, 6 DEC 2026",
    },
    {
        "tag": "CULTURE",
        "pic": "henna",
        "headline": "HENNA JOINS UNESCO LIST",
        "body": "UNESCO has recognised henna as Intangible Cultural "
                "Heritage, taking India's total listings to 17. The art "
                "adorns hands at weddings across South Asia and the "
                "Middle East.",
        "source": "THE DAILY JAGRAN, 6 DEC 2026",
    },
    {
        "tag": "ASIA",
        "pic": "chart",
        "headline": "INDONESIA'S $194BN PITCH",
        "body": "Indonesia showcased a $194-billion investment pipeline at "
                "the first New Asia Forum in Bali, courting global "
                "investors with projects in energy, minerals and industry.",
        "source": "THE DAILY JAGRAN, 6 DEC 2026",
    },
]

# Fifth story as a full-width strip under the 2x2 grid.
GUKESH = {
    "tag": "SPORT",
    "headline": "GUKESH DRAWS GAME 8",
    "body": "World champion D Gukesh drew the eighth game against Uzbekistan's "
            "Javokhir Sindarov at the World Chess Championship, keeping the "
            "match level.",
    "source": "THE DAILY JAGRAN, 6 DEC 2026",
}

# Saturday's news, clearly dated, in the footer line.
FOOTER_BRIEF = ("ALSO SAT 5 DEC: CHINA TUNNEL FIRE KILLS 26 - BOLTON JAILED "
                "6 MONTHS - GAMBIA VOTES WITH MARBLES")


def build():
    c = Canvas(W, H, NAVY)

    # ---- masthead
    c.fill_rect(0, 0, W, 150, NAVY)
    c.fill_rect(0, 146, W, 4, GOLD)
    c.text_centered(24, "SUNDAY 6 DECEMBER 2026", 4, WHITE)
    c.text_centered(96, "THE WORLD IN ONE IMAGE", 2, GOLD)

    # ---- lead story: full-width panel
    lx, ly, lw, lh = 14, 162, 996, 250
    c.fill_rect(lx, ly, lw, lh, CREAM)
    c.fill_rect(lx, ly, lw, 34, TAG_COLORS[0])
    c.text(lx + 12, ly + 13, LEAD["tag"], 1, WHITE)
    c.text(lx + lw - 118, ly + 13, "LEAD STORY", 1, GOLD)
    pic_podium(c, lx + 16, ly + 42, 200)
    tx = lx + 232
    for j, line in enumerate(c.wrap(LEAD["headline"], 26)):
        c.text(tx, ly + 50 + j * 32, line, 3, INK)
    c.fill_rect(tx, ly + 122, 728, 3, GOLD)
    body_lines = c.wrap(LEAD["body"], 56)
    for j, line in enumerate(body_lines[:4]):
        c.text(tx, ly + 138 + j * 22, line, 2, INK)
    c.text(tx, ly + 138 + 4 * 22, LEAD["source"], 1, MUTED)

    # ---- four smaller stories: 2 columns x 2 rows
    px0, py0 = 14, 424
    pw, ph, gap = 492, 190, 12
    for i, s in enumerate(STORIES):
        x = px0 + (i % 2) * (pw + gap)
        y = py0 + (i // 2) * (ph + gap)
        c.fill_rect(x, y, pw, ph, CREAM)
        c.fill_rect(x, y, pw, 30, TAG_COLORS[i + 1])
        c.text(x + 12, y + 11, s["tag"], 1, WHITE)
        PICTOGRAMS[s["pic"]](c, x + 14, y + 44)
        tx = x + 148
        c.text(tx, y + 46, s["headline"], 2, INK)
        c.fill_rect(tx, y + 68, 330, 2, GOLD)
        body_lines = c.wrap(s["body"], 54)
        for j, line in enumerate(body_lines[:6]):
            c.text(tx, y + 80 + j * 11, line, 1, INK)
        c.text(tx, y + 80 + 6 * 11, "SOURCE: " + s["source"], 1, MUTED)

    # ---- fifth story: full-width strip under the grid
    x, y = px0, py0 + 2 * (ph + gap)
    pw2, ph2 = 996, 92
    s = GUKESH
    c.fill_rect(x, y, pw2, ph2, CREAM)
    c.fill_rect(x, y, pw2, 30, TAG_COLORS[5])
    c.text(x + 12, y + 11, s["tag"], 1, WHITE)
    c.text(x + 148, y + 11, s["headline"], 2, INK)
    body_lines = c.wrap(s["body"], 130)
    for j, line in enumerate(body_lines[:2]):
        c.text(x + 148, y + 44 + j * 13, line, 1, INK)
    c.text(x + 148, y + 44 + 2 * 13, "SOURCE: " + s["source"], 1, MUTED)

    # ---- footer (with Saturday's news, clearly dated)
    c.fill_rect(0, 958, W, 66, NAVY)
    c.fill_rect(0, 958, W, 3, GOLD)
    c.text_centered(968, FOOTER_BRIEF, 1, GOLD)
    c.text_centered(990, "MAKE.FUN | SUNDAY 6 DECEMBER 2026", 2, WHITE)
    return c


def write_png(c, path):
    raw = b"".join(b"\x00" + bytes(c.px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))
    comp = zlib.compress(raw, 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def verify_png(path):
    """Read the file back and check it is a whole, in-limits PNG."""
    with open(path, "rb") as f:
        data = f.read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "bad PNG signature"
    assert len(data) <= 1048576, "over 1 MiB: %d bytes" % len(data)
    w, h = struct.unpack(">II", data[16:24])
    assert (w, h) == (W, H), "wrong dimensions: %dx%d" % (w, h)
    assert data[-12:] == struct.pack(">I", 0) + b"IEND" + struct.pack(
        ">I", zlib.crc32(b"IEND") & 0xFFFFFFFF), "missing IEND"
    return len(data)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    canvas = build()
    size = write_png(canvas, path)
    checked = verify_png(path)
    assert checked == size, "read-back size mismatch"
    print("WROTE %s %d bytes (verified: PNG %dx%d, under 1 MiB)"
          % (path, size, W, H))


if __name__ == "__main__":
    main()
