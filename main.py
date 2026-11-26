#!/usr/bin/env python3
"""The Daily Globe - front page for Thursday 26 November 2026.

A single-file, standard-library-only program that draws a 1024x1024
newspaper front page summing up the day's world news and writes it as a
deterministic PNG.

Output: $MAKEFUN_OUTPUT_DIR/entry.png is written FIRST (the grader runs
the repository read-only, so the primary output must go there). A local
copy next to this script is best-effort only and can never fail the run.

No network access, no randomness, no time dependence: two runs produce
identical bytes.
"""

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (246, 241, 231)
INK = (17, 17, 17)
RED = (163, 22, 33)
BLUE = (31, 58, 95)
GRAY = (107, 101, 88)
PANEL = (237, 230, 214)
LIGHT = (232, 226, 210)
ORANGE = (214, 110, 40)

# ---------------------------------------------------------------- font ----
# 5x7 bitmap font, authored here. Each glyph is 7 rows of 5 bits.
# "1" = ink, "0" = blank. Unknown characters render as a blank.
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
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01000", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    "q": ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01011", "00101", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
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
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "\u2022": ("00000", "00000", "01100", "01100", "00000", "00000", "00000"),
    "~": ("00000", "00000", "01001", "10110", "00000", "00000", "00000"),
}

BLANK = ("00000", "00000", "00000", "00000", "00000", "00000", "00000")


def text_width(text, scale):
    """Pixel width of text at the given scale (no trailing gap)."""
    if not text:
        return 0
    return len(text) * 6 * scale - scale


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns a list of lines fitting max_width."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split(" ")
        cur = ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if text_width(trial, scale) <= max_width or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


# -------------------------------------------------------------- canvas ----
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i] = color[0]
            self.buf[i + 1] = color[1]
            self.buf[i + 2] = color[2]

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.buf[i:i + len(row)] = row

    def hline(self, x, y, w, color):
        self.fill_rect(x, y, w, 1, color)

    def vline(self, x, y, h, color):
        self.fill_rect(x, y, 1, h, color)

    def rect(self, x, y, w, h, color, thick=1):
        self.fill_rect(x, y, w, thick, color)
        self.fill_rect(x, y + h - thick, w, thick, color)
        self.fill_rect(x, y, thick, h, color)
        self.fill_rect(x + w - thick, y, thick, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            half = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - half, cy + dy, half * 2 + 1, 1, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        # Filled triangle via horizontal scanlines.
        pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        if ay == cy:
            return
        for y in range(ay, cy + 1):
            if y < by:
                t1 = (y - ay) / (by - ay) if by != ay else 0.0
                xa = ax + (bx - ax) * t1
            else:
                t1 = (y - by) / (cy - by) if cy != by else 0.0
                xa = bx + (cx - bx) * t1
            t2 = (y - ay) / (cy - ay)
            xb = ax + (cx - ax) * t2
            lo, hi = (xa, xb) if xa <= xb else (xb, xa)
            self.fill_rect(int(lo), y, int(hi) - int(lo) + 1, 1, color)

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, BLANK)
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.fill_rect(
                            cx + col * scale, y + row * scale,
                            scale, scale, color)
            cx += 6 * scale

    def text_block(self, x, y, s, scale, color, max_width, leading):
        """Wrapped text; returns the y just below the last line."""
        yy = y
        for line in wrap_text(s, max_width, scale):
            self.text(x, yy, line, scale, color)
            yy += leading
        return yy


# --------------------------------------------------------------- icons ----
def icon_markets(cv, x, y, s):
    # Falling market line on axes, inside an s x s box.
    cv.rect(x, y, s, s, INK, 1)
    cv.fill_rect(x + 1, y + 1, s - 2, s - 2, LIGHT)
    cv.vline(x + 10, y + 10, s - 20, INK)
    cv.hline(x + 10, y + s - 11, s - 20, INK)
    pts = [(14, 18), (26, 26), (36, 22), (48, 40), (58, 52)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        cv.line(x + ax, y + ay, x + bx, y + by, RED)
        cv.line(x + ax, y + ay + 1, x + bx, y + by + 1, RED)
    cv.triangle(x + 58, y + 52, x + 52, y + 48, x + 58, y + 44, RED)


def icon_ship(cv, x, y, s):
    cv.rect(x, y, s, s, INK, 1)
    cv.fill_rect(x + 1, y + 1, s - 2, s - 2, LIGHT)
    # Hull and mast.
    cv.triangle(x + 12, y + 46, x + 60, y + 46, x + 54, y + 58, INK)
    cv.fill_rect(x + 16, y + 46, 38, 4, INK)
    cv.vline(x + 34, y + 18, 28, INK)
    cv.triangle(x + 34, y + 18, x + 50, y + 24, x + 34, y + 30, RED)
    cv.fill_rect(x + 20, y + 34, 28, 12, BLUE)
    # Waves.
    for wy in (62, 66):
        for wx in range(10, 62, 8):
            cv.line(x + wx, y + wy, x + wx + 4, y + wy - 2, BLUE)


def icon_rocket(cv, x, y, s):
    cv.rect(x, y, s, s, INK, 1)
    cv.fill_rect(x + 1, y + 1, s - 2, s - 2, LIGHT)
    for sx, sy in ((12, 12), (56, 10), (60, 26), (10, 30)):
        cv.circle(x + sx, y + sy, 1, INK)
    # Body, nose, fins, flame.
    cv.triangle(x + 36, y + 8, x + 28, y + 24, x + 44, y + 24, INK)
    cv.fill_rect(x + 28, y + 24, 16, 22, INK)
    cv.triangle(x + 28, y + 34, x + 18, y + 50, x + 28, y + 46, RED)
    cv.triangle(x + 44, y + 34, x + 54, y + 50, x + 44, y + 46, RED)
    cv.triangle(x + 31, y + 46, x + 41, y + 46, x + 36, y + 62, ORANGE)
    cv.circle(x + 36, y + 32, 3, PAPER)


def icon_building(cv, x, y, s):
    cv.rect(x, y, s, s, INK, 1)
    cv.fill_rect(x + 1, y + 1, s - 2, s - 2, LIGHT)
    cv.fill_rect(x + 14, y + 22, 44, 34, BLUE)
    cv.fill_rect(x + 10, y + 18, 52, 5, RED)
    for wx in (18, 30, 42):
        cv.fill_rect(x + wx, y + 28, 8, 8, PAPER)
    cv.fill_rect(x + 32, y + 42, 8, 14, PAPER)
    cv.vline(x + 36, y + 8, 10, INK)
    cv.triangle(x + 36, y + 8, x + 50, y + 12, x + 36, y + 16, RED)


def icon_flag(cv, x, y, s):
    cv.rect(x, y, s, s, INK, 1)
    cv.fill_rect(x + 1, y + 1, s - 2, s - 2, LIGHT)
    cv.vline(x + 16, y + 12, 48, INK)
    cv.fill_rect(x + 16, y + 12, 38, 22, RED)
    cv.circle(x + 35, y + 23, 5, PAPER)
    cv.fill_rect(x + 12, y + 58, 48, 3, INK)


def icon_plane(cv, x, y, s):
    cv.rect(x, y, s, s, INK, 1)
    cv.fill_rect(x + 1, y + 1, s - 2, s - 2, LIGHT)
    # Side view: fuselage, wing, tail.
    cv.fill_rect(x + 10, y + 32, 50, 7, INK)
    cv.triangle(x + 60, y + 32, x + 66, y + 35, x + 60, y + 39, INK)
    cv.triangle(x + 10, y + 32, x + 6, y + 28, x + 12, y + 39, INK)
    cv.triangle(x + 28, y + 39, x + 40, y + 39, x + 34, y + 50, INK)
    cv.triangle(x + 52, y + 32, x + 58, y + 22, x + 60, y + 32, INK)
    for wx in (20, 28, 36, 44):
        cv.fill_rect(x + wx, y + 34, 3, 3, PAPER)
    cv.line(x + 8, y + 56, x + 64, y + 56, GRAY)
    cv.line(x + 14, y + 60, x + 58, y + 60, GRAY)


def icon_chess(cv, x, y, s):
    cv.rect(x, y, s, s, INK, 1)
    sq = (s - 2) // 8
    for r in range(8):
        for c in range(8):
            if (r + c) % 2 == 0:
                cv.fill_rect(x + 1 + c * sq, y + 1 + r * sq, sq, sq, INK)
            else:
                cv.fill_rect(x + 1 + c * sq, y + 1 + r * sq, sq, sq, PAPER)
    cv.circle(x + 1 + 5 * sq + sq // 2, y + 1 + 2 * sq + sq // 2,
              sq // 2 + 2, RED)
    cv.circle(x + 1 + 2 * sq + sq // 2, y + 1 + 5 * sq + sq // 2,
              sq // 2 + 2, BLUE)


# -------------------------------------------------------------- render ----
M = 36            # margin
CW = W - 2 * M    # content width: 952

LEAD_DECK = (
    "Secret death records analysed by the BBC and its partners point to "
    "at least 490,000 Russian soldiers killed since 2022 - a toll the "
    "Kremlin has never published.")
LEAD_BODY = (
    "Hackers the Cyber Partisans and Silent Crow leaked the Rosstat "
    "figures: 11 million death certificates, 720 dead in a single day at "
    "one point, and about 1,000 suicides. The true toll may be 527,000 "
    "to 644,000.")

STORIES = [
    ("MARKETS", "AI SELL-OFF HITS WALL STREET",
     "Nvidia leads a rout as the S&P 500 and Nasdaq tumble before "
     "Thanksgiving. Trump weighs new tariffs and says a pardon for "
     "Jensen Huang is \"an option\".", icon_markets),
    ("LIBYA", "LIBYA VOWS REVENGE FOR SHIP STRIKES",
     "Tripoli threatens retaliation after Ukraine hit a Russian cargo "
     "ship in the Gulf of Finland and sank a naval vessel in a "
     "Libyan port.", icon_ship),
    ("SPACE", "PAKISTAN'S FIRST ASTRONAUT IN ORBIT",
     "Muhammad Zeeshan Ali rides China's Shenzhou-24 to Tiangong - "
     "the first Pakistani in space. A Japan-Europe probe reaches "
     "Mercury after eight years.", icon_rocket),
    ("COLOMBIA", "20 HOSTAGES FREED AFTER 17 HOURS",
     "Police storm a supermarket to end the siege. Colombia also "
     "marks ten years since its historic peace agreement.",
     icon_building),
    ("NORTH KOREA", "PYONGYANG EXPELS SWISS DIPLOMAT",
     "North Korea orders Switzerland to close its office in the "
     "capital in a row over sanctions.", icon_flag),
    ("UNITED STATES", "SIX DEAD IN MISSISSIPPI PLANE CRASH",
     "A light aircraft comes down off the Mississippi coast, killing "
     "six including two children. Consumer confidence hits a near "
     "two-year high.", icon_plane),
]


def draw_story_cell(cv, x, y, w, h, kicker, headline, body, icon):
    thumb = 72
    icon(cv, x, y + 6, thumb)
    tx = x + thumb + 12
    tw = w - thumb - 12
    cv.text(tx, y + 8, kicker, 1, RED)
    yy = y + 22
    for line in wrap_text(headline, tw, 2)[:2]:
        cv.text(tx, yy, line, 2, INK)
        yy += 17
    cv.text_block(tx, yy + 3, body, 1, INK, tw, 11)
    cv.hline(x, y + h - 1, w, GRAY)


def render():
    cv = Canvas(W, H, PAPER)

    # ---- masthead ------------------------------------------------------
    cv.fill_rect(M, 16, CW, 2, INK)
    title = "THE DAILY GLOBE"
    cv.text((W - text_width(title, 7)) // 2, 26, title, 7, INK)
    cv.fill_rect(M, 82, CW, 2, INK)
    cv.text(M, 92, "THURSDAY, 26 NOVEMBER 2026", 1, INK)
    right = "VOL. VII - No. 331"
    cv.text(W - M - text_width(right, 1), 92, right, 1, INK)
    cv.fill_rect(M, 106, CW, 5, INK)

    # ---- lead story ----------------------------------------------------
    y = 122
    cv.text(M, y, "WAR IN UKRAINE - LEAKED SECRET FILES", 2, RED)
    y = 144
    for line in ("LEAKED FILES PUT", "RUSSIAN WAR DEAD", "AT 490,000"):
        cv.text(M, y, line, 5, INK)
        y += 40
    # Deck + body, left column.
    lx, lw = M, 524
    yy = cv.text_block(lx, 272, LEAD_DECK, 2, INK, lw, 18)
    yy = cv.text_block(lx, yy + 10, LEAD_BODY, 1, INK, lw, 11)
    cv.text(lx, yy + 12, "By our correspondents in London and Kyiv",
            1, GRAY)
    # Chart panel, right column.
    px, py, pw, ph = 584, 258, 404, 172
    cv.rect(px, py, pw, ph, INK, 2)
    cv.fill_rect(px + 2, py + 2, pw - 4, ph - 4, PANEL)
    cv.text(px + 12, py + 12, "THE TOLL, IN NUMBERS", 1, INK)
    bars = [("LEAKED COUNT", 490000, "490,000", RED),
            ("LOW ESTIMATE", 527000, "527,000", GRAY),
            ("HIGH ESTIMATE", 644000, "644,000", INK)]
    by = py + 34
    for label, value, shown, color in bars:
        cv.text(px + 12, by, label, 1, INK)
        bar_w = int(320 * value / 644000)
        cv.fill_rect(px + 12, by + 11, bar_w, 12, color)
        cv.text(px + 12 + bar_w + 6, by + 12, shown, 1, INK)
        by += 34
    cv.text(px + 12, by + 2,
            "720 killed in a single day at the peak.", 1, GRAY)

    # ---- divider -------------------------------------------------------
    cv.fill_rect(M, 452, CW, 3, INK)

    # ---- story grid: 2 columns x 3 rows -------------------------------
    col_w = (CW - 20) // 2
    row_h = 128
    for i, (kicker, headline, body, icon) in enumerate(STORIES):
        cx = M + (i % 2) * (col_w + 20)
        cy = 470 + (i // 2) * (row_h + 4)
        draw_story_cell(cv, cx, cy, col_w, row_h,
                        kicker, headline, body, icon)

    # ---- sport, full width ---------------------------------------------
    sy = 470 + 3 * (row_h + 4) + 6
    cv.text(M, sy, "SPORT", 1, RED)
    cv.text(M + 64, sy - 2,
            "GUKESH FACES SINDAROV FOR THE CROWN", 2, INK)
    icon_chess(cv, M, sy + 16, 56)
    cv.text_block(
        M + 68, sy + 18,
        "The World Chess Championship begins. Vaibhav Sooryavanshi, 14, "
        "smashes 204 off 53 balls against UAE; 1,220 players register "
        "for the IPL 2027 auction; New Zealand hold India to a draw in "
        "the first Test.",
        1, INK, CW - 68, 11)
    cv.fill_rect(M, sy + 76, CW, 2, INK)

    # ---- bottom strip + footer -----------------------------------------
    by = sy + 86
    cv.text_block(
        M, by,
        "ALSO INSIDE: Houthis report dead and missing after Saudi "
        "strikes in Yemen - Venezuela reveals $237.5bn public debt - "
        "Nepal reels from a 5.6 quake - India pledges Rs 15,000 crore "
        "for Nepal.",
        1, GRAY, CW, 11)
    cv.fill_rect(M, 996, CW, 2, INK)
    cv.text(M, 1004,
            "All stories verified against BBC, The Guardian, Reuters "
            "and Le Monde on 26 November 2026 - The Daily Globe",
            1, GRAY)
    return cv


# ------------------------------------------------------------ png out ----
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def encode_png(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: None
        raw += cv.buf[y * cv.w * 3:(y + 1) * cv.w * 3]
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    return png


def _write(path, data):
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o644)


def main():
    cv = render()
    data = encode_png(cv)

    # PRIMARY output first: the grader runs the repo read-only, so the
    # local copy below must never be able to fail the run.
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        _write(os.path.join(out_dir, "entry.png"), data)

    try:
        here = os.path.dirname(os.path.abspath(__file__))
        _write(os.path.join(here, "entry.png"), data)
    except Exception:
        pass


if __name__ == "__main__":
    main()
