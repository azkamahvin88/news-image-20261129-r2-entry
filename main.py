#!/usr/bin/env python3
"""THE WORLD IN ONE DAY -- Sunday 29 November 2026.

A single-image newspaper front page: 39 dated stories, 10 regions,
14 fields. Spain votes in a snap election, Iran claims two tankers
struck mines off Hormuz, and Taiwan's final count keeps Taipei blue.

Drawn entirely with the Python 3.13 standard library (zlib + struct).
No Pillow, no third-party packages, no network, no randomness, no
timestamps: run it twice and the bytes are identical.

The picture is rasterised on a 1024x1024 RGB canvas with a hand-written
5x7 bitmap font (glyphs below), then encoded as PNG by hand.
"""
import os
import struct
import sys
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- font
# Each glyph is 7 rows of 5 bits, top row first.  "1" is ink, "0" is
# paper.  Lowercase letters sit on the same 7-row grid; their x-height
# is rows 2..6 and descenders drop to row 6.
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
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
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
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
}

FONT.update({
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
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "·": ("00000", "00000", "00000", "01100", "01100", "00000", "00000"),
    "•": ("00000", "01100", "11100", "11100", "01100", "00000", "00000"),
})

# ---------------------------------------------------------------- canvas
# Colours: warm newsprint paper, deep navy ink, signal red, and a small
# flat palette for the drawn scenes.
PAPER = (247, 242, 231)
CREAM = (250, 246, 238)
NAVY = (20, 38, 74)
NAVY2 = (35, 58, 104)
RED = (176, 30, 36)
RED2 = (203, 51, 44)
INK = (28, 28, 26)
GREY = (110, 108, 100)
LINE = (180, 172, 156)
GOLD = (201, 162, 39)
SKY = (168, 203, 228)
SKY2 = (126, 176, 214)
SEA = (44, 110, 160)
SEA2 = (28, 84, 132)
SAND = (232, 214, 176)
GREEN = (46, 125, 50)
GREEN2 = (106, 176, 76)
BROWN = (122, 82, 52)
ORANGE = (224, 122, 42)
YELLOW = (240, 196, 66)
WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
TAN = (222, 205, 168)
MAPSEA = (214, 228, 235)


class Canvas:
    # The canvas is rasterised at 2x and downsampled, so the hand-written
    # bitmap font and the flat shapes come out smooth instead of blocky.
    SS = 2

    def __init__(self, w=W, h=H, bg=PAPER):
        self.w = w * self.SS
        self.h = h * self.SS
        self.px = bytearray(bg * (self.w * self.h))

    def _px(self, X, Y, c):
        if 0 <= X < self.w and 0 <= Y < self.h:
            i = (Y * self.w + X) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def set(self, x, y, c):
        for dy in range(self.SS):
            for dx in range(self.SS):
                self._px(x * self.SS + dx, y * self.SS + dy, c)

    def fill(self, x, y, w, h, c):
        x0 = max(0, x * self.SS)
        y0 = max(0, y * self.SS)
        x1 = min(self.w, (x + w) * self.SS)
        y1 = min(self.h, (y + h) * self.SS)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def border(self, x, y, w, h, c, t=1):
        self.fill(x, y, w, t, c)
        self.fill(x, y + h - t, w, t, c)
        self.fill(x, y, t, h, c)
        self.fill(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        x0, y0, x1, y1, t = (v * self.SS for v in (x0, y0, x1, y1, t))
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for a in range(t):
                for b in range(t):
                    self._px(x0 + a, y0 + b, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        cx, cy, r = cx * self.SS, cy * self.SS, r * self.SS
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self._px(xx, yy, c)

    def ring(self, cx, cy, r, c, t=2):
        cx, cy, r, t = cx * self.SS, cy * self.SS, r * self.SS, t * self.SS
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if (r - t) ** 2 <= d <= r * r:
                    self._px(xx, yy, c)

    def poly(self, pts, c):
        # Scanline fill of a simple polygon (points in 1024-space).
        pts = [(x * self.SS, y * self.SS) for x, y in pts]
        ys = [p[1] for p in pts]
        for yy in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    xs.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for xx in range(int(xs[k]), int(xs[k + 1]) + 1):
                    self._px(xx, yy, c)

    # ------------------------------------------------------------ text
    def glyph(self, x, y, ch, s, c):
        g = FONT.get(ch)
        if g is None:
            g = FONT["?"]
        for r, row in enumerate(g):
            for col, bit in enumerate(row):
                if bit == "1":
                    self.fill(x + col * s, y + r * s, s, s, c)

    def text(self, x, y, s, c, txt):
        cx = x
        for ch in txt:
            self.glyph(cx, y, ch, s, c)
            cx += 6 * s
        return cx

    def twidth(self, s, txt):
        return len(txt) * 6 * s

    def centre(self, cx, y, s, c, txt):
        self.text(cx - self.twidth(s, txt) // 2, y, s, c, txt)

    def wrap(self, txt, maxw, s):
        """Greedy word wrap; returns a list of lines fitting maxw."""
        words = txt.split(" ")
        lines = []
        cur = ""
        for wd in words:
            trial = wd if not cur else cur + " " + wd
            if self.twidth(s, trial) <= maxw:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, maxw, s, c, txt, lh=None):
        if lh is None:
            lh = 7 * s + 2
        for line in self.wrap(txt, maxw, s):
            self.text(x, y, s, c, line)
            y += lh
        return y

# ------------------------------------------------------------- scenes
# Small flat scenes drawn from rectangles, discs, lines and polygons.
# Each takes the canvas, a bounding box, and draws inside it.

def person(cv, x, base, h, shirt, pants=(40, 40, 40), skin=(232, 190, 150)):
    head = max(3, h // 5)
    cv.disc(x, base - h + head, head, skin)
    cv.fill(x - h // 6, base - h + 2 * head, h // 3, h - 2 * head, shirt)
    cv.fill(x - h // 6, base - h // 5, h // 3, h // 5, pants)


def ballot_box(cv, x, y, w, h, col=NAVY, label=None):
    cv.fill(x, y + h // 5, w, h - h // 5, col)
    cv.fill(x - w // 12, y, w + w // 6, h // 5, col)
    cv.fill(x + w // 4, y + h // 10, w // 2, max(2, h // 14), PAPER)
    cv.fill(x + w // 3, y - h // 4, w // 5, h // 4, WHITE)
    cv.border(x + w // 3, y - h // 4, w // 5, h // 4, NAVY, 1)
    cv.line(x + w // 3 + 2, y - h // 8, x + w // 2, y - h // 20, RED, 2)
    cv.line(x + w // 2, y - h // 20, x + w // 3 + w // 5 - 2, y - h // 4 + 2, RED, 2)
    if label and w >= 50:
        cv.centre(x + w // 2, y + h // 2, 2, WHITE, label)


def check(cv, x, y, s, col):
    cv.line(x, y + s // 2, x + s // 3, y + s, col, 3)
    cv.line(x + s // 3, y + s, x + s, y, col, 3)


def flag_spain(cv, x, y, w, h):
    cv.fill(x, y, w, h // 4, RED2)
    cv.fill(x, y + h // 4, w, h // 2, YELLOW)
    cv.fill(x, y + 3 * h // 4, w, h // 4, RED2)


def tanker(cv, x, y, w, h):
    hull = h * 2 // 3
    cv.poly([(x, y + h - hull), (x + w, y + h - hull),
             (x + w - w // 10, y + h), (x + w // 10, y + h)], RED2)
    cv.fill(x + w // 12, y + h - hull - h // 6, w * 5 // 6, h // 6, (90, 30, 28))
    cv.fill(x + w * 2 // 3, y + h - hull - h // 3, w // 6, h // 3, WHITE)
    cv.fill(x + w * 2 // 3, y + h - hull - h // 3, w // 6, h // 12, NAVY)
    for i in range(4):
        cx = x + w // 8 + i * w // 5
        cv.fill(cx, y + h - hull - h // 4, w // 7, h // 4,
                (GOLD, GREEN2, (70, 130, 180), ORANGE)[i % 4])
    cv.fill(x + w // 8, y + h - hull - h // 5, w // 10, h // 5, (60, 60, 60))


def mine(cv, cx, cy, r):
    for a in range(8):
        import math
        ang = a * 3.14159 / 4
        cv.line(cx, cy, int(cx + (r + 5) * math.cos(ang)),
                int(cy + (r + 5) * math.sin(ang)), BLACK, 2)
    cv.disc(cx, cy, r, BLACK)
    cv.disc(cx - r // 3, cy - r // 3, max(1, r // 4), (90, 90, 90))


def burst(cv, cx, cy, r):
    import math
    pts = []
    for i in range(16):
        ang = i * 3.14159 / 8
        rr = r if i % 2 == 0 else r // 2
        pts.append((int(cx + rr * math.cos(ang)), int(cy + rr * math.sin(ang))))
    cv.poly(pts, ORANGE)
    cv.disc(cx, cy, max(2, r // 3), YELLOW)


def building(cv, x, y, w, h, col, lit=WHITE):
    cv.fill(x, y, w, h, col)
    for wy in range(y + 4, y + h - 4, 8):
        for wx in range(x + 4, x + w - 4, 8):
            cv.fill(wx, wy, 3, 4, lit)


def bars(cv, x, y, w, h, vals, cols):
    n = len(vals)
    bw = w // (n * 2)
    mx = max(vals)
    for i, v in enumerate(vals):
        bh = int(h * v / mx)
        cv.fill(x + i * 2 * bw + bw // 2, y + h - bh, bw, bh, cols[i])


def rocket(cv, x, y, h):
    w = max(8, h // 4)
    cv.poly([(x + w // 2, y), (x + w, y + h // 3), (x + w, y + h),
             (x, y + h), (x, y + h // 3)], WHITE)
    cv.border(x, y, w, h, NAVY, 1)
    cv.poly([(x, y + h), (x - w // 3, y + h + h // 5), (x, y + h - h // 6)], RED2)
    cv.poly([(x + w, y + h), (x + w + w // 3, y + h + h // 5),
             (x + w, y + h - h // 6)], RED2)
    cv.poly([(x + w // 4, y + h + h // 5), (x + w * 3 // 4, y + h + h // 5),
             (x + w // 2, y + h + h // 2)], ORANGE)
    cv.disc(x + w // 2, y + h // 4, max(2, w // 5), SKY2)


def f1car(cv, x, y, w):
    h = w // 4
    cv.fill(x, y + h // 3, w, h // 3, RED2)
    cv.poly([(x + w // 4, y + h // 3), (x + w // 2, y),
             (x + w * 3 // 5, y), (x + w // 2, y + h // 3)], RED2)
    cv.fill(x + w - w // 8, y, w // 10, h, NAVY)
    cv.disc(x + w // 5, y + h, max(3, h // 2), BLACK)
    cv.disc(x + w * 4 // 5, y + h, max(3, h // 2), BLACK)
    cv.disc(x + w // 2, y + h // 6, max(2, h // 4), WHITE)


def crack(cv, x, y, w, col=INK):
    pts = [(x, y), (x + w // 5, y + 5), (x + w * 2 // 5, y - 3),
           (x + w * 3 // 5, y + 6), (x + w * 4 // 5, y - 2), (x + w, y + 4)]
    for i in range(len(pts) - 1):
        cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], col, 2)


def scene_spain(cv, x, y, w, h):
    cv.fill(x, y, w, h, SKY)
    flag_spain(cv, x, y, w, h // 3)
    cv.fill(x, y + h * 3 // 4, w, h // 4, SAND)
    ballot_box(cv, x + w // 12, y + h * 2 // 5, w // 5, h // 2, label="VOTA")
    cols = [RED2, NAVY2, GREEN, GOLD, (120, 60, 120)]
    for i in range(5):
        person(cv, x + w * (45 + i * 10) // 100, y + h * 3 // 4 + 2,
               h // 2, cols[i])
    check(cv, x + w * 3 // 4, y + h // 8, h // 4, GREEN)


def scene_hormuz(cv, x, y, w, h):
    cv.fill(x, y, w, h * 2 // 5, SKY)
    cv.fill(x, y + h * 2 // 5, w, h * 3 // 5, SEA)
    cv.fill(x, y + h * 2 // 5, w, 3, WHITE)
    tanker(cv, x + w // 8, y + h // 4, w * 3 // 5, h // 3)
    mine(cv, x + w * 5 // 6, y + h * 2 // 3, max(6, h // 12))
    burst(cv, x + w * 3 // 4, y + h // 3, max(8, h // 8))
    cv.fill(x + w // 20, y + h * 4 // 5, w // 5, 3, WHITE)
    cv.fill(x + w // 2, y + h * 7 // 8, w // 4, 3, WHITE)


def scene_taiwan(cv, x, y, w, h):
    cv.fill(x, y, w, h, SKY)
    cv.fill(x, y + h * 3 // 4, w, h // 4, SAND)
    # Taipei 101-style tapered tower + blocks
    tx = x + w * 3 // 5
    for i in range(5):
        bw = w // 10 - i * w // 70
        cv.fill(tx - bw // 2, y + h // 5 + i * h // 12, bw, h // 12, NAVY2)
    cv.fill(tx - 2, y + h // 12, 4, h // 10, NAVY2)
    building(cv, x + w // 20, y + h // 2, w // 5, h // 4, (90, 100, 120))
    building(cv, x + w * 4 // 5, y + h * 3 // 5, w // 6, h // 5, (90, 100, 120))
    ballot_box(cv, x + w // 8, y + h * 3 // 5, w // 5, h // 3)
    bars(cv, x + w * 3 // 8, y + h // 3, w // 4, h // 2, (11, 10),
         (NAVY2, GREEN))
    check(cv, x + w * 7 // 8, y + h // 8, h // 5, GREEN)


def scene_melbourne(cv, x, y, w, h):
    cv.fill(x, y, w, h, SKY)
    building(cv, x + w // 10, y + h // 3, w // 5, h * 2 // 3, NAVY2)
    building(cv, x + w * 2 // 5, y + h // 5, w // 4, h * 4 // 5, (90, 100, 120))
    building(cv, x + w * 3 // 4, y + h // 2, w // 6, h // 2, BROWN)
    cv.fill(x, y + h * 5 // 6, w, h // 6, GREEN2)
    cv.fill(x + w // 2, y + 4, w // 3, h // 5, RED2)
    cv.fill(x + w // 2, y + 4 + h // 10, w // 3, h // 10, WHITE)


def scene_jerusalem(cv, x, y, w, h):
    cv.fill(x, y, w, h, SAND)
    building(cv, x + w // 8, y + h // 4, w // 5, h * 3 // 4, (200, 180, 140))
    cv.fill(x + w // 3, y + h * 3 // 5, w // 3, h // 8, BROWN)
    person(cv, x + w * 2 // 5, y + h * 3 // 5, h // 3, NAVY2)
    person(cv, x + w * 3 // 5, y + h * 3 // 5, h // 3, (60, 60, 60))
    cv.fill(x + w // 2 - 2, y + h // 2, 4, 4, (232, 190, 150))


def scene_kunar(cv, x, y, w, h):
    cv.fill(x, y, w, h, SKY)
    cv.fill(x, y + h // 2, w // 2, h // 2, (210, 190, 160))
    cv.fill(x + w // 2, y + h * 3 // 5, w // 3, h * 2 // 5, (180, 160, 130))
    cv.disc(x + w * 3 // 4, y + h // 4, h // 5, (120, 120, 120))
    cv.disc(x + w * 2 // 3, y + h // 3, h // 6, (150, 150, 150))
    cv.fill(x, y + h * 5 // 6, w, h // 6, (140, 120, 100))


def scene_myanmar(cv, x, y, w, h):
    cv.fill(x, y, w, h, SKY)
    cv.fill(x + w // 8, y + h // 2, w // 3, h // 3, BROWN)
    cv.poly([(x + w // 12, y + h // 2), (x + w // 4, y + h // 4),
             (x + w * 5 // 12, y + h // 2)], RED2)
    burst(cv, x + w * 2 // 3, y + h // 3, h // 5)
    cv.disc(x + w * 3 // 4, y + h // 5, h // 7, (120, 120, 120))
    cv.fill(x, y + h * 5 // 6, w, h // 6, GREEN2)


def scene_gaza(cv, x, y, w, h):
    cv.fill(x, y, w, h, (60, 70, 100))
    building(cv, x + w // 10, y + h // 3, w // 4, h * 2 // 3, (40, 45, 70))
    building(cv, x + w // 2, y + h // 2, w // 3, h // 2, (50, 55, 80))
    cv.fill(x + w * 4 // 5, y + h // 4, 3, h // 2, (200, 200, 200))
    cv.fill(x + w * 4 // 5, y + h // 4, w // 8, h // 6, WHITE)
    cv.disc(x + w // 4, y + h // 6, 3, YELLOW)
    cv.disc(x + w * 3 // 5, y + h // 8, 2, YELLOW)


def scene_kyiv(cv, x, y, w, h):
    cv.fill(x, y, w, h, (16, 24, 48))
    for sx, sy in ((w // 6, h // 5), (w // 2, h // 8), (w * 5 // 6, h // 4),
                   (w // 3, h // 3), (w * 2 // 3, h // 6)):
        cv.disc(x + sx, y + sy, 2, WHITE)
    for dx in range(3):
        cx = x + w * (2 + dx * 3) // 10
        cy = y + h // 2 + dx * 4
        cv.line(cx - 4, cy - 4, cx + 4, cy + 4, WHITE, 1)
        cv.line(cx + 4, cy - 4, cx - 4, cy + 4, WHITE, 1)
        cv.line(cx, cy, cx + 10, cy + 6, GOLD, 1)
    burst(cv, x + w * 3 // 4, y + h * 3 // 4, h // 6)
    cv.fill(x, y + h * 5 // 6, w, h // 6, (30, 30, 40))


def scene_la(cv, x, y, w, h):
    cv.fill(x, y, w, h, SKY)
    cv.fill(x + w // 10, y + h // 3, w // 5, h * 2 // 3, (90, 100, 120))
    cv.fill(x + w // 2, y + h // 4, w // 4, h * 3 // 4, NAVY2)
    cv.line(x + w // 2, y + h // 4, x + w // 2 + 8, y + h, NAVY2, 2)
    cv.fill(x, y + h * 3 // 4, w, h // 4, SAND)
    crack(cv, x + w // 10, y + h * 3 // 4 + 4, w * 4 // 5)


def scene_bern(cv, x, y, w, h):
    cv.fill(x, y, w, h, SKY2)
    cv.fill(x, y + h * 3 // 4, w, h // 4, GREEN2)
    ballot_box(cv, x + w // 10, y + h // 3, w // 4, h // 2)
    for i in range(4):
        bx = x + w * (45 + i * 12) // 100
        cv.fill(bx, y + h // 2, w // 10, h // 4, WHITE)
        cv.border(bx, y + h // 2, w // 10, h // 4, NAVY, 1)
        cv.fill(bx + 2, y + h // 2 + 3, w // 10 - 4, 2, RED2 if i % 2 else NAVY2)
    cv.disc(x + w * 5 // 6, y + h // 4, h // 8, RED2)
    cv.fill(x + w * 5 // 6 - 4, y + h // 4 - 2, 8, 3, WHITE)
    cv.fill(x + w * 5 // 6 - 1, y + h // 4 - 5, 3, 8, WHITE)


def scene_tirana(cv, x, y, w, h):
    cv.fill(x, y, w, h, SKY)
    building(cv, x + w // 10, y + h // 3, w // 4, h * 2 // 3, (120, 110, 100))
    building(cv, x + w // 2, y + h // 5, w // 3, h * 4 // 5, BROWN)
    cv.disc(x + w * 3 // 4, y + h // 3, h // 5, (160, 160, 160))
    cv.disc(x + w * 2 // 3, y + h // 2, h // 6, (180, 180, 180))
    for i in range(6):
        person(cv, x + w * (15 + i * 12) // 100, y + h - 2, h // 4,
               (RED2, NAVY2, GREEN, GOLD, (120, 60, 120), (60, 60, 60))[i])


def scene_bologna(cv, x, y, w, h):
    cv.fill(x, y, w, h, (70, 140, 90))
    cv.fill(x, y + h // 2, w, 3, WHITE)
    cv.line(x + w // 2, y + h // 2, x + w // 2, y + h, WHITE, 1)
    person(cv, x + w // 4, y + h * 3 // 4, h // 2, RED2)
    cv.line(x + w // 4, y + h // 3, x + w // 4 + 14, y + h // 4, BROWN, 2)
    cv.disc(x + w * 3 // 4, y + h // 4, 4, YELLOW)
    cv.fill(x, y, w, h // 6, (200, 220, 240))


def scene_lusail(cv, x, y, w, h):
    cv.fill(x, y, w, h, (16, 24, 48))
    for lx in (w // 8, w * 7 // 8):
        cv.fill(x + lx, y + 4, 3, h // 3, (150, 150, 150))
        cv.disc(x + lx + 1, y + 6, 5, YELLOW)
    cv.fill(x, y + h * 2 // 3, w, h // 3, (50, 50, 60))
    f1car(cv, x + w // 4, y + h // 4, w // 3)
    cv.disc(x + w * 3 // 4, y + h // 5, 3, WHITE)
    cv.disc(x + w // 5, y + h // 6, 2, WHITE)

SCENES = {
    "spain": scene_spain, "hormuz": scene_hormuz, "taiwan": scene_taiwan,
    "melbourne": scene_melbourne, "jerusalem": scene_jerusalem,
    "kunar": scene_kunar, "myanmar": scene_myanmar, "gaza": scene_gaza,
    "kyiv": scene_kyiv, "la": scene_la, "bern": scene_bern,
    "tirana": scene_tirana, "bologna": scene_bologna, "lusail": scene_lusail,
}

# ------------------------------------------------------------------ data
# (kicker, tag, tag colour, scene, strip, headline, body, why, source)
HEROES = [
    ("MADRID - ELECTION", "REPORTED", (200, 110, 20), "spain",
     "350 SEATS - POLLS TO 20:00",
     "Spain votes in a snap election",
     "38.7m voters choose 350 seats; 176 is a majority.",
     "WHY IT MATTERS  First far-right Vox in government since Franco "
     "if the right wins.",
     "EL PAIS - REUTERS"),
    ("STRAIT OF HORMUZ - WAR", "CLAIM", RED, "hormuz",
     "TWO TANKERS - CLAIM",
     "Two tankers hit mines off Hormuz",
     "A supertanker hit a mine north of Khasab.",
     "WHY IT MATTERS  The Gulf's oil route is shut by war; every hull "
     "is a rumour until it is named.",
     "IRGC - REUTERS"),
    ("TAIPEI - ELECTION", "CONFIRMED", GREEN, "taiwan",
     "KMT 11 - DPP 10",
     "KMT keeps Taipei; DPP doubles map",
     "KMT 11 of 22, DPP 10; YES votes 7,434,677.",
     "WHY IT MATTERS  The DPP's best local night in a decade; the "
     "nuclear-free policy ends.",
     "CEC FINAL TALLY - TAIPEI TIMES"),
]

# (number, place - field, tag, tag colour, scene, headline, body, source)
PICTURED = [
    (4, "MELBOURNE - ELECTION", "CONFIRMED", GREEN, "melbourne",
     "Coalition wins big in Victoria",
     "Wilson, 36, to be premier.", "ABC - AAP"),
    (5, "JERUSALEM - POLITICS", "REPORTED", (200, 110, 20), "jerusalem",
     "Netanyahu offers Eisenkot first turn",
     "Rotation talks open in Herzliya.", "REUTERS - BBC"),
    (6, "ASADABAD - DISASTER", "CONFIRMED", GREEN, "kunar",
     "School blast toll: 10 dead, 110 hurt",
     "Depot blast blamed on negligence.", "AP - BBC"),
    (7, "MOE BYE - WAR", "REPORTED", (200, 110, 20), "myanmar",
     "Strikes kill 21 at a wedding",
     "60 dead in three days of raids.", "AFP - BBC"),
    (8, "GAZA CITY - WAR", "REPORTED", (200, 110, 20), "gaza",
     "Funerals for two MSF watchmen",
     "MSF's staff toll reaches 17.", "MSF - REUTERS"),
    (9, "KYIV - WAR", "OFFICIAL", NAVY2, "kyiv",
     "Ukraine counts 162 drones overnight",
     "141 downed; 7 killed in Nizhyn.", "AP - UKRAINE AF"),
    (10, "LOS ANGELES - EARTHQUAKE", "CONFIRMED", GREEN, "la",
     "M5.0 quake rattles Los Angeles",
     "40 aftershocks; no major damage.", "USGS - CNN"),
    (11, "BERN - REFERENDUM", "CONFIRMED", GREEN, "bern",
     "Swiss vote on four questions",
     "VAT, fireworks, tax, arms.", "SWI - REUTERS"),
    (12, "TIRANA - UNREST", "REPORTED", (200, 110, 20), "tirana",
     "Tear gas at Tirana protest",
     "Rama quit demanded; 30 hurt.", "REUTERS - AFP"),
    (13, "BOLOGNA - TENNIS", "CONFIRMED", GREEN, "bologna",
     "Spain face Italy in Davis Cup final",
     "Alcaraz led Spain past Britain 2-0.", "ATP - DAVIS CUP"),
    (14, "LUSAIL - MOTOR RACING", "CONFIRMED", GREEN, "lusail",
     "Russell on pole for Qatar Grand Prix",
     "Russell 1:21.695, by 0.128s.", "FIA - FORMULA 1"),
]

ALSO = [
    (15, "Piura: floods hit city; toll 34 (Al Jazeera)"),
    (16, "Geneva: Gukesh-Sindarov game 5; 2-2 (Chess.com)"),
    (17, "Cape Canaveral: Cygnus lifts off for ISS (NASA)"),
    (18, "Kamchatka: M6.7 quake strikes at 01:15 (USGS)"),
    (19, "London: UK net migration lowest since 1997 (ONS)"),
    (20, "Paris: far-right vigilantes inflamed unrest (NYT)"),
    (21, "Sao Paulo: men duped into fighting for Russia (NYT)"),
    (22, "New Delhi: delimitation: 97 seats change (NDTV)"),
    (23, "Beijing: China tests Taiwan landing drills (Wire)"),
    (24, "Krasnodar: Kyiv drones hit a refinery (Reuters)"),
    (25, "Moscow: 1,246 Ukrainian drones downed (Reuters)"),
    (26, "Riyadh: Saudi stops 3 Houthi missiles (SPA)"),
    (27, "Tbilisi: thousands rally for Europe (Euronews)"),
    (28, 'Beijing: "reunification" line (Al Jazeera)'),
    (29, "Bhopal: India women beat China 3-1 (The Hindu)"),
    (30, "Caracas: India's teens take U-20 titles (FIDE)"),
    (31, 'Goa: "Aqui" best film; Shetty best actor (IFFI)'),
    (32, "New Delhi: WHO flags measles gap: 4.6M cases (WHO)"),
    (33, "US East Coast: storm floods homes, 160k dark (AP)"),
    (34, "Manchester: Brentford thrash United 4-0 (BBC)"),
    (35, "Nizhyn: rescue ends - 7 dead, 1 survivor alive (AP)"),
    (36, "New York: Macy's 100th parade sets off (AP)"),
    (37, "Dhaka: Mushfiqur Rahim to retire in Feb (myKhel)"),
    (38, "Lagos: Senator Adebutu dies at 56 (Wire)"),
    (39, "Honduras: bus plunges into ravine, 9 killed (AP)"),
]

STATS = [
    ("38.7M", "Spaniards vote today"),
    ("7,434,677", "yes votes, Taiwan vote"),
    ("11 of 22", "Taiwan posts won by KMT"),
    ("10 - 110", "dead and hurt in Kunar"),
    ("21", "killed at the wedding"),
    ("5.0", "magnitude, LA quake"),
]

CHIPS = [
    ("EUROPE 9", RED2), ("MIDDLE EAST 5", (150, 60, 60)),
    ("E. EUROPE 4", (90, 90, 160)), ("EAST ASIA 4", NAVY2),
    ("S. & C. ASIA 6", (40, 110, 130)), ("SE ASIA 1", (0, 130, 110)),
    ("N. AMERICA 4", (60, 90, 160)), ("LATIN AM. 4", (140, 90, 40)),
    ("AFRICA 1", (120, 90, 30)), ("OCEANIA 1", (40, 120, 80)),
]

UTC_STRIP = ("SUNDAY IN UTC    08:00 Spain polls open    14:00 Davis Cup final"
             "    16:00 Qatar Grand Prix    19:00 Spain polls close"
             "    21:30 Spain results expected")

DATE_CHECK = (
    "CONFIRMED: official count or several outlets. OFFICIAL: an authority's "
    "word. REPORTED: by named outlets. CLAIM: one side's word. Every story "
    "happened or was first reported on Sunday 29 November 2026 (UTC), or was "
    "confirmed overnight into Sunday. Left out: Hormuz claims (24/26 Nov), "
    "Bengal sea-drone strike (22 Nov), US cloud breach (Fri 27), Mackenzie "
    "verdict (Fri 27). Still to come: Spain's result, the Davis Cup, the "
    "Qatar GP. The Hormuz tankers are unnamed - the mine story is the "
    "IRGC's word alone. Scenes are drawings.")

# Rough continent outlines as (lon, lat) points.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-60, 60),
     (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16),
     (-105, 20), (-117, 33), (-125, 40), (-125, 49), (-140, 60),
     (-155, 58), (-165, 60)],
    [(-80, 10), (-60, 8), (-50, 0), (-35, -8), (-40, -20), (-48, -28),
     (-58, -35), (-65, -41), (-70, -52), (-73, -37), (-80, -20), (-81, -5)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (18, 56),
     (21, 55), (28, 60), (30, 70), (40, 68), (45, 60), (40, 50), (30, 46),
     (28, 44), (23, 40), (19, 42), (12, 44), (8, 44), (3, 43), (-2, 37)],
    [(-6, 35), (10, 37), (20, 32), (32, 31), (43, 12), (51, 11), (48, 0),
     (40, -15), (36, -26), (32, -29), (26, -34), (19, -35), (15, -27),
     (12, -18), (9, 4), (-8, 5), (-15, 11), (-17, 15)],
    [(40, 68), (60, 70), (80, 73), (100, 77), (120, 73), (140, 72),
     (160, 70), (178, 66), (170, 60), (162, 56), (158, 52), (142, 50),
     (140, 40), (130, 35), (127, 40), (122, 38), (120, 30), (110, 20),
     (105, 10), (100, 8), (95, 16), (90, 22), (80, 8), (77, 8), (72, 20),
     (66, 25), (60, 25), (56, 26), (52, 28), (48, 30), (43, 35), (40, 42)],
    [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32),
     (137, -35), (140, -38), (147, -39), (150, -37), (153, -27),
     (153, -32), (146, -19), (142, -11), (136, -12), (132, -12),
     (126, -14), (122, -17), (114, -22)],
    [(167, -45), (174, -41), (178, -38), (174, -35), (167, -45)],
]

PINS = [  # (number, lon, lat)
    (1, -3.7, 40.4), (2, 56.5, 26.6), (3, 121.5, 25.0),
    (4, 145.0, -37.8), (5, 35.2, 31.8), (6, 71.1, 34.9),
    (7, 97.1, 19.6), (8, 34.5, 31.5), (9, 30.5, 50.5),
    (10, -118.2, 34.0), (11, 7.4, 46.9), (12, 19.8, 41.3),
    (13, 11.3, 44.5), (14, 51.5, 25.4),
]


def draw_map(cv, x, y, w, h):
    cv.fill(x, y, w, h, MAPSEA)
    cv.border(x, y, w, h, NAVY, 1)
    lon0, lon1, lat0, lat1 = -170.0, 190.0, -56.0, 76.0

    def proj(lon, lat):
        px = x + int((lon - lon0) / (lon1 - lon0) * w)
        py = y + int((lat1 - lat) / (lat1 - lat0) * h)
        return (px, py)

    for cont in CONTINENTS:
        cv.poly([proj(lon, lat) for lon, lat in cont], TAN)
    for num, lon, lat in PINS:
        px, py = proj(lon, lat)
        cv.disc(px, py, 7, RED)
        cv.ring(px, py, 7, WHITE, 1)
        s = str(num)
        cv.text(px - len(s) * 3, py - 3, 1, WHITE, s)

# ---------------------------------------------------------------- layout

def tag(cv, x, y, label, col):
    w = len(label) * 6 + 8
    cv.fill(x, y, w, 11, col)
    cv.text(x + 4, y + 2, 1, WHITE, label)
    return w


def draw_hero(cv, x, y, w, h, hero):
    kicker, tlabel, tcol, scene, strip, headline, body, why, source = hero
    cv.fill(x, y, w, h, CREAM)
    cv.border(x, y, w, h, NAVY, 1)
    SCENES[scene](cv, x + 1, y + 1, w - 2, 110)
    cv.fill(x + 1, y + 111, w - 2, 14, WHITE)
    cv.line(x + 1, y + 111, x + w - 1, y + 111, LINE, 1)
    cv.centre(x + w // 2, y + 115, 1, NAVY, strip)
    cv.text(x + 8, y + 129, 1, RED, kicker)
    tw = len(tlabel) * 6 + 8
    tag(cv, x + w - 8 - tw, y + 128, tlabel, tcol)
    yy = y + 141
    for line in cv.wrap(headline, w - 16, 3)[:2]:
        cv.text(x + 8, yy, 3, INK, line)
        yy += 24
    yy = y + 141 + 48
    for line in cv.wrap(body, w - 16, 2)[:2]:
        cv.text(x + 8, yy, 2, INK, line)
        yy += 16
    yy = y + 141 + 48 + 32
    for line in cv.wrap(why, w - 16, 1)[:2]:
        cv.text(x + 8, yy, 1, INK, line)
        yy += 9
    cv.text(x + 8, y + h - 11, 1, GREY, source)


def draw_card(cv, x, y, w, h, card):
    num, kicker, tlabel, tcol, scene, headline, body, source = card
    cv.fill(x, y, w, h, CREAM)
    cv.border(x, y, w, h, NAVY, 1)
    SCENES[scene](cv, x + 1, y + 1, w - 2, 44)
    cv.disc(x + 11, y + 11, 9, RED)
    cv.ring(x + 11, y + 11, 9, WHITE, 1)
    s = str(num)
    cv.text(x + 11 - len(s) * 3, y + 8, 1, WHITE, s)
    cv.text(x + 6, y + 48, 1, RED, kicker)
    tw = len(tlabel) * 6 + 8
    tag(cv, x + w - 6 - tw, y + 47, tlabel, tcol)
    yy = y + 60
    hlines = cv.wrap(headline, w - 12, 2)[:3]
    for line in hlines:
        cv.text(x + 6, yy, 2, INK, line)
        yy += 16
    max_body = 2 if len(hlines) <= 2 else 1
    for line in cv.wrap(body, w - 12, 2)[:max_body]:
        cv.text(x + 6, yy, 2, INK, line)
        yy += 16
    cv.text(x + 6, y + h - 10, 1, GREY, source)


def build():
    cv = Canvas()
    # ---- top bar
    cv.fill(0, 0, W, 24, NAVY)
    cv.text(16, 8, 1, WHITE, "THE WORLD IN ONE DAY")
    cv.text(16 + cv.twidth(1, "THE WORLD IN ONE DAY") + 24, 8, 1, GOLD,
            "39 DATED STORIES - 10 REGIONS - 14 FIELDS")
    cv.text(W - 16 - cv.twidth(1, "ALL FROM SUNDAY 29 NOVEMBER 2026"), 8, 1,
            WHITE, "ALL FROM SUNDAY 29 NOVEMBER 2026")
    # ---- masthead
    cv.text(16, 32, 6, NAVY, "Sunday 29 November 2026")
    cv.text(16, 82, 2, RED,
            "Spain votes - Iran claims two tankers mined off Hormuz - "
            "Taiwan final count")
    cv.line(16, 108, W - 16, 108, NAVY, 2)
    # ---- stat strip
    bx, bw, gap = 17, 160, 6
    for i, (num, lab) in enumerate(STATS):
        x = bx + i * (bw + gap)
        cv.fill(x, 112, bw, 46, CREAM)
        cv.border(x, 112, bw, 46, NAVY, 1)
        cv.centre(x + bw // 2, 118, 3, RED, num)
        cv.centre(x + bw // 2, 143, 1, INK, lab)
    # ---- region chips
    total = sum(cv.twidth(1, t) + 14 for t, _ in CHIPS) + (len(CHIPS) - 1) * 6
    cx = (W - total) // 2
    for t, col in CHIPS:
        w = cv.twidth(1, t) + 14
        cv.fill(cx, 162, w, 14, col)
        cv.text(cx + 7, 165, 1, WHITE, t)
        cx += w + 6
    # ---- UTC strip
    cv.fill(0, 180, W, 22, NAVY)
    cv.centre(W // 2, 186, 1, WHITE, UTC_STRIP)
    # ---- heroes
    for i, hero in enumerate(HEROES):
        draw_hero(cv, 16 + i * 338, 202, 330, 256, hero)
    # ---- pictured rows 1-2
    for r in range(2):
        for c in range(4):
            draw_card(cv, 16 + c * 252, 458 + r * 140, 244, 140,
                      PICTURED[r * 4 + c])
    # ---- pictured row 3 + map
    for c in range(3):
        draw_card(cv, 16 + c * 252, 738, 244, 140, PICTURED[8 + c])
    mx = 16 + 3 * 252
    cv.fill(mx, 738, 244, 140, CREAM)
    cv.border(mx, 738, 244, 140, NAVY, 1)
    cv.text(mx + 6, 742, 1, NAVY, "WHERE IT HAPPENED")
    cv.text(mx + 6, 752, 1, GREY, "pins = pictured stories 1-14")
    draw_map(cv, mx + 4, 764, 236, 110)
    # ---- ALSO list
    cv.text(16, 880, 1, NAVY,
            "ALSO ON SUNDAY 29 NOVEMBER - 25 MORE DATED STORIES")
    cv.text(W - 16 - cv.twidth(1, "numbers 15-39 - every item names its source"),
            880, 1, GREY, "numbers 15-39 - every item names its source")
    cv.line(16, 890, W - 16, 890, NAVY, 1)
    for col in range(3):
        items = ALSO[col * 9:(col + 1) * 9]
        xx = 16 + col * 334
        yy = 893
        for num, txt in items:
            cv.text(xx, yy, 1, RED, str(num))
            cv.text(xx + 18, yy, 1, INK, txt)
            yy += 8
    # ---- HOW SURE legend
    cv.fill(0, 966, W, 12, CREAM)
    cv.line(0, 966, W, 966, LINE, 1)
    lx = 16
    cv.text(lx, 968, 1, NAVY, "HOW SURE:")
    lx += cv.twidth(1, "HOW SURE:") + 8
    for label, col in (("CONFIRMED", GREEN), ("OFFICIAL", NAVY2),
                       ("REPORTED", (200, 110, 20)), ("CLAIM", RED)):
        cv.fill(lx, 968, 8, 7, col)
        lx += 11
        cv.text(lx, 968, 1, INK, label)
        lx += cv.twidth(1, label) + 10
    # ---- DATE CHECK
    cv.fill(16, 978, 70, 46, RED)
    cv.text(16 + 8, 984, 2, WHITE, "DATE")
    cv.text(16 + 8, 1000, 2, WHITE, "CHECK")
    yy = 982
    for line in cv.wrap(DATE_CHECK, W - 16 - 86 - 16, 1)[:5]:
        cv.text(16 + 86, yy, 1, INK, line)
        yy += 9
    assert yy <= 1024, "DATE CHECK overflow"
    return cv


# ------------------------------------------------------------------- png

def chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def encode_png(cv):
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    raw = bytearray()
    sw = cv.w
    for y in range(H):
        raw.append(0)
        for x in range(W):
            for ch in range(3):
                s = 0
                for dy in range(cv.SS):
                    base = ((y * cv.SS + dy) * sw + x * cv.SS) * 3 + ch
                    for dx in range(cv.SS):
                        s += cv.px[base + dx * 3]
                raw.append(s // (cv.SS * cv.SS))
    idat = zlib.compress(bytes(raw), 9)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", idat) + chunk(b"IEND", b""))


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    data = encode_png(build())
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes, %dx%d)" % (path, len(data), W, H))


if __name__ == "__main__":
    main()
