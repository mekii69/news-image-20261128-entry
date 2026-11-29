#!/usr/bin/env python3
"""The World in One Image: Saturday 28 November 2026.

Stdlib-only program. Draws a dense 1024x1024 newspaper front page
(13 illustrated stories, 28 numbered briefs, a schematic world map
with numbered pins, a source line) and writes /output/entry.png.
Every story traces to a real headline reported on 28 November 2026;
see research-notes.md beside the kit for the sources.
"""
import math
import os
import struct
import zlib

W = 1024
H = 1024

# ---- palette ------------------------------------------------------------
INK = (22, 22, 26)
PAPER = (247, 243, 232)
NAVY = (18, 38, 76)
NAVY2 = (28, 58, 110)
RED = (178, 34, 34)
GOLD = (212, 160, 32)
TEAL = (18, 110, 105)
SKY = (135, 190, 220)
SAND = (226, 205, 160)
GREY = (96, 100, 108)
LIGHT = (232, 230, 222)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (46, 125, 50)


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        for yy in range(max(0, y), min(self.h, y + h)):
            for xx in range(max(0, x), min(self.w, x + w)):
                i = (yy * self.w + xx) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = color

    def hline(self, x, y, w, color):
        self.rect(x, y, w, 1, color)

    def vline(self, x, y, h, color):
        self.rect(x, y, 1, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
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
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def disc(self, cx, cy, r, color):
        self.circle(cx, cy, r, color)

    def ring(self, cx, cy, r, color):
        for a in range(360):
            self.set(round(cx + r * math.cos(math.radians(a))),
                     round(cy + r * math.sin(math.radians(a))), color)

    def poly(self, pts, color):
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(int(x0 + (y - y0) * (x1 - x0) / (y1 - y0)))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.hline(xs[i], y, xs[i + 1] - xs[i], color)

    def outline(self, x, y, w, h, color):
        self.hline(x, y, w, color)
        self.hline(x, y + h - 1, w, color)
        self.vline(x, y, h, color)
        self.vline(x + w - 1, y, h, color)


def write_png(path, canvas):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]
    data = zlib.compress(bytes(raw), 9)

    def chunk(kind, payload):
        c = struct.pack(">I", len(payload)) + kind + payload
        return c + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", data)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---- 5x7 bitmap font ----------------------------------------------------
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
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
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
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
}


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(cv, x, y, s, scale, color):
    cx = x
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    cv.rect(cx + col * scale, y + row * scale, scale, scale, color)
        cx += 6 * scale
    return cx


def wrap(s, width):
    words = s.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if len(trial) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_para(cv, x, y, s, scale, color, width, leading):
    lines = wrap(s, width)
    for i, line in enumerate(lines):
        draw_text(cv, x, y + i * leading, line, scale, color)
    return y + len(lines) * leading


# ---- panels ---------------------------------------------------------------
def badge(cv, x, y, num, color=RED):
    cv.circle(x + 11, y + 11, 12, WHITE)
    cv.circle(x + 11, y + 11, 10, color)
    s = str(num)
    draw_text(cv, x + 12 - text_w(s, 2) // 2, y + 5, s, 2, WHITE)


def panel(cv, x, y, w, h, scene, num, kicker, head, body):
    cv.rect(x, y, w, h, INK)
    cv.rect(x + 1, y + 1, w - 2, h - 2, WHITE)
    scene_h = h - 52
    scene(cv, x + 1, y + 1, w - 2, scene_h)
    badge(cv, x + 4, y + 4, num)
    draw_text(cv, x + 6, y + scene_h + 4, kicker, 1, RED)
    draw_text(cv, x + 6, y + scene_h + 13, head, 1, INK)
    draw_para(cv, x + 6, y + scene_h + 22, body, 1, GREY,
              (w - 12) // 6, 8)


def hero_panel(cv, x, y, w, h, scene, num, kicker, head, body):
    cv.rect(x, y, w, h, INK)
    cv.rect(x + 1, y + 1, w - 2, h - 2, WHITE)
    scene_h = h - 62
    scene(cv, x + 1, y + 1, w - 2, scene_h)
    badge(cv, x + 5, y + 5, num)
    draw_text(cv, x + 8, y + scene_h + 6, kicker, 1, RED)
    draw_text(cv, x + 8, y + scene_h + 15, head, 1, INK)
    draw_para(cv, x + 8, y + scene_h + 24, body, 1, GREY,
              (w - 16) // 6, 8)


def person(cv, x, y, shirt, skin=(230, 190, 150)):
    cv.circle(x + 10, y + 8, 8, skin)
    cv.rect(x + 2, y + 17, 16, 20, shirt)


# ---- illustrated scenes (flat pictograms, one per story) ------------------
def scene_ballot(cv, x, y, w, h):
    cv.rect(x, y, w, h, (222, 232, 240))
    cv.rect(x + 30, y + 56, 120, 70, NAVY2)
    cv.rect(x + 30, y + 56, 120, 70, INK)
    cv.rect(x + 31, y + 57, 118, 68, NAVY2)
    cv.rect(x + 80, y + 44, 20, 14, WHITE)
    cv.line(x + 84, y + 58, x + 90, y + 66, RED)
    cv.line(x + 90, y + 66, x + 98, y + 50, RED)
    draw_text(cv, x + 40, y + 76, "53.7%", 3, WHITE)
    draw_text(cv, x + 40, y + 100, "KMT HOLDS", 1, WHITE)
    cv.rect(x + 190, y + 40, 90, 26, WHITE)
    cv.rect(x + 190, y + 40, 90, 26, INK)
    cv.rect(x + 191, y + 41, 88, 24, WHITE)
    draw_text(cv, x + 198, y + 48, "DPP 10/22", 1, INK)
    cv.rect(x + 190, y + 74, 90, 26, WHITE)
    cv.rect(x + 190, y + 74, 90, 26, INK)
    cv.rect(x + 191, y + 75, 88, 24, WHITE)
    draw_text(cv, x + 198, y + 82, "KMT 11/22", 1, INK)
    for px in range(x + 16, x + w - 8, 34):
        cv.circle(px, y + h - 12, 5, RED)
        cv.circle(px, y + h - 12, 5, INK)


def scene_quake(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.rect(x + 24, y + 30, 60, 96, (200, 200, 205))
    cv.rect(x + 24, y + 30, 60, 96, INK)
    cv.rect(x + 25, y + 31, 58, 94, (200, 200, 205))
    cv.line(x + 54, y + 30, x + 48, y + 62, INK)
    cv.line(x + 48, y + 62, x + 60, y + 92, INK)
    cv.line(x + 60, y + 92, x + 54, y + 126, INK)
    for wy in (44, 66, 88, 110):
        cv.rect(x + 32, y + wy, 12, 10, SKY)
        cv.rect(x + 64, y + wy, 12, 10, SKY)
    cv.rect(x + 120, y + 58, 70, 68, (180, 182, 188))
    cv.rect(x + 120, y + 58, 70, 68, INK)
    cv.rect(x + 121, y + 59, 68, 66, (180, 182, 188))
    cv.line(x + 155, y + 58, x + 150, y + 90, INK)
    cv.line(x + 150, y + 90, x + 158, y + 126, INK)
    cv.line(x + 220, y + 20, x + 246, y + 34, INK)
    cv.line(x + 246, y + 34, x + 232, y + 48, INK)
    cv.line(x + 232, y + 48, x + 254, y + 60, INK)
    cv.rect(x, y + h - 16, w, 16, (90, 84, 76))
    draw_text(cv, x + 210, y + 80, "5.0", 3, RED)
    draw_text(cv, x + 210, y + 104, "90+ SHOCKS", 1, INK)


def scene_falklands(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + h - 30, w, 30, (36, 102, 158))
    cv.rect(x, y + h - 26, w, 4, (70, 150, 200))
    cv.rect(x + 40, y + 44, 8, 72, INK)
    cv.rect(x + 200, y + 44, 8, 72, INK)
    cv.rect(x + 28, y + 34, 192, 14, RED)
    cv.rect(x + 60, y + 48, 120, 10, GOLD)
    cv.poly([(x + 124, y + 34), (x + 132, y + 8), (x + 140, y + 34)], INK)
    cv.circle(x + 136, y + 6, 4, GOLD)
    for wx in range(x + 10, x + w - 10, 30):
        cv.line(wx, y + h - 22, wx + 12, y + h - 14, WHITE)
    draw_text(cv, x + 16, y + 96, "18-3", 3, RED)
    draw_text(cv, x + 240, y + 12, "SEA LION", 1, INK)
    draw_text(cv, x + 240, y + 22, "OIL", 1, INK)


def scene_tirana(cv, x, y, w, h):
    cv.rect(x, y, w, h, (232, 220, 200))
    cv.circle(x + 46, y + 30, 22, (200, 205, 212))
    cv.circle(x + 96, y + 22, 28, (215, 220, 226))
    cv.circle(x + 150, y + 30, 22, (200, 205, 212))
    cv.rect(x, y + h - 34, w, 34, (120, 118, 110))
    for i, cx in enumerate(range(x + 14, x + w - 10, 26)):
        person(cv, cx, y + h - 62, RED if i % 3 == 0 else NAVY2)
    cv.rect(x + 30, y + 44, 34, 22, RED)
    cv.line(x + 30, y + 44, x + 64, y + 44, INK)
    cv.line(x + 47, y + 44, x + 47, y + 78, INK)
    draw_text(cv, x + w - 74, y + 8, "RAMA OUT", 1, RED)
    draw_text(cv, x + w - 74, y + 18, "30 HURT", 1, INK)


def scene_clinic(cv, x, y, w, h):
    cv.rect(x, y, w, h, (210, 224, 210))
    cv.rect(x + 20, y + 30, 130, h - 30, WHITE)
    cv.rect(x + 20, y + 30, 130, h - 30, INK)
    cv.rect(x + 21, y + 31, 128, h - 32, WHITE)
    cv.rect(x + 68, y + 40, 34, 10, RED)
    cv.rect(x + 80, y + 28, 10, 34, RED)
    draw_text(cv, x + 34, y + 76, "MSF", 3, RED)
    cv.rect(x + 34, y + 100, 102, 8, GREY)
    cv.poly([(x + 160, y + 20), (x + 172, y + 44), (x + 160, y + 68),
             (x + 148, y + 44)], GOLD)
    cv.circle(x + 160, y + 84, 12, GREY)


def scene_drones(cv, x, y, w, h):
    cv.rect(x, y, w, h, (20, 26, 40))
    for dx, dy in ((30, 24), (80, 44), (130, 20), (60, 70), (150, 66)):
        cv.line(x + dx, y + dy, x + dx + 16, y + dy + 12, WHITE)
        cv.line(x + dx + 16, y + dy, x + dx, y + dy + 12, WHITE)
        cv.circle(x + dx + 8, y + dy + 6, 3, RED)
    cv.poly([(x + 30, y + h - 20), (x + 70, y + h - 44),
             (x + 110, y + h - 20)], (60, 60, 70))
    cv.circle(x + 70, y + h - 34, 6, GOLD)
    draw_text(cv, x + 8, y + h - 18, "162 DRONES", 2, GOLD)
    draw_text(cv, x + 118, y + 8, "141 DOWN", 1, WHITE)


def scene_unity(cv, x, y, w, h):
    cv.rect(x, y, w, h, (232, 226, 210))
    cv.rect(x + 10, y + 12, w - 20, 34, WHITE)
    cv.rect(x + 10, y + 12, w - 20, 34, INK)
    cv.rect(x + 11, y + 13, w - 22, 32, WHITE)
    draw_text(cv, x + 16, y + 22, "YOU GO FIRST", 1, RED)
    person(cv, x + 36, y + 58, NAVY2)
    person(cv, x + 120, y + 58, RED)
    cv.line(x + 56, y + 74, x + 120, y + 74, INK)
    cv.circle(x + 88, y + 74, 6, GOLD)
    cv.rect(x + 20, y + h - 14, w - 40, 6, (120, 90, 50))
    draw_text(cv, x + 8, y + 48, "ROTATION?", 1, INK)


def scene_school(cv, x, y, w, h):
    cv.rect(x, y, w, h, SAND)
    cv.rect(x + 20, y + 52, 110, h - 52, WHITE)
    cv.rect(x + 20, y + 52, 110, h - 52, INK)
    cv.rect(x + 21, y + 53, 108, h - 54, WHITE)
    cv.poly([(x + 12, y + 52), (x + 75, y + 22), (x + 138, y + 52)], RED)
    cv.rect(x + 60, y + 80, 30, h - 80, NAVY2)
    for wx in (34, 96):
        cv.rect(x + wx, y + 66, 20, 16, SKY)
    cv.poly([(x + 150, y + 14), (x + 158, y + 34), (x + 178, y + 34),
             (x + 162, y + 48), (x + 168, y + 68), (x + 150, y + 56),
             (x + 132, y + 68), (x + 138, y + 48), (x + 122, y + 34),
             (x + 142, y + 34)], GOLD)
    draw_text(cv, x + 34, y + 6, "10 DEAD, 110 HURT", 1, INK)


def scene_parade(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + h - 22, w, 22, GREY)
    cv.circle(x + 36, y + 34, 18, RED)
    cv.circle(x + 36, y + 34, 18, INK)
    cv.circle(x + 37, y + 35, 16, RED)
    cv.circle(x + 90, y + 26, 15, GOLD)
    cv.circle(x + 140, y + 36, 17, TEAL)
    cv.circle(x + 172, y + 24, 12, WHITE)
    for cx in (36, 90, 140, 172):
        cv.line(cx, y + 52, cx, y + 78, INK)
    cv.rect(x + 20, y + h - 40, 30, 18, NAVY2)
    cv.rect(x + 60, y + h - 40, 30, 18, RED)
    cv.rect(x + 100, y + h - 40, 30, 18, GOLD)
    cv.rect(x + 140, y + h - 40, 30, 18, TEAL)
    draw_text(cv, x + 8, y + 6, "100 BALLOONS", 1, INK)
    draw_text(cv, x + 8, y + h - 56, "100TH PARADE", 1, INK)


def scene_dwp(cv, x, y, w, h):
    cv.rect(x, y, w, h, (222, 228, 238))
    cv.rect(x + 30, y + 22, 134, 76, WHITE)
    cv.rect(x + 30, y + 22, 134, 76, INK)
    cv.rect(x + 31, y + 23, 132, 74, WHITE)
    cv.rect(x + 30, y + 22, 134, 16, NAVY2)
    draw_text(cv, x + 38, y + 27, "GOV.UK", 1, WHITE)
    cv.circle(x + 97, y + 62, 14, GOLD)
    cv.circle(x + 97, y + 62, 14, INK)
    cv.circle(x + 98, y + 63, 12, GOLD)
    cv.rect(x + 90, y + 62, 14, 18, GOLD)
    cv.rect(x + 90, y + 62, 14, 18, INK)
    cv.rect(x + 91, y + 63, 12, 16, GOLD)
    draw_text(cv, x + 40, y + 84, "OFFLINE", 2, RED)
    cv.rect(x + 60, y + h - 12, 74, 6, INK)


def scene_shopping(cv, x, y, w, h):
    cv.rect(x, y, w, h, (240, 230, 200))
    cv.rect(x + 16, y + 62, 46, 52, RED)
    cv.rect(x + 28, y + 54, 22, 10, GOLD)
    cv.rect(x + 76, y + 72, 46, 42, TEAL)
    cv.rect(x + 88, y + 64, 22, 10, GOLD)
    cv.rect(x + 132, y + 82, 46, 32, NAVY2)
    cv.rect(x + 144, y + 74, 22, 10, GOLD)
    cv.rect(x + 20, y + 14, 12, 34, INK)
    cv.rect(x + 44, y + 24, 12, 24, INK)
    cv.rect(x + 68, y + 8, 12, 40, RED)
    draw_text(cv, x + 104, y + 14, "$13.1B", 2, RED)
    draw_text(cv, x + 110, y + 32, "ONLINE", 1, INK)
    draw_text(cv, x + 10, y + h - 16, "SALE +11%", 1, INK)


def scene_football(cv, x, y, w, h):
    cv.rect(x, y, w, h, GREEN)
    cv.rect(x, y, w, h, INK)
    cv.rect(x + 1, y + 1, w - 2, h - 2, GREEN)
    cv.hline(x, y + h // 2, w, WHITE)
    cv.circle(x + w // 2, y + h // 2, 18, WHITE)
    cv.circle(x + w // 2, y + h // 2, 18, GREEN)
    cv.circle(x + w // 2, y + h // 2, 16, WHITE)
    cv.circle(x + w // 2, y + h // 2, 16, GREEN)
    cv.circle(x + 40, y + h - 30, 10, WHITE)
    cv.circle(x + 40, y + h - 30, 10, INK)
    cv.circle(x + 41, y + h - 29, 8, WHITE)
    cv.poly([(x + 36, y + h - 34), (x + 44, y + h - 34), (x + 40, y + h - 26)],
            INK)
    draw_text(cv, x + 136, y + 10, "0-4", 3, WHITE)
    draw_text(cv, x + 8, y + 44, "WILSON X2", 1, WHITE)
    draw_text(cv, x + 8, y + 54, "BRENTFORD", 1, WHITE)


def scene_asteroid(cv, x, y, w, h):
    cv.rect(x, y, w, h, BLACK)
    for sx, sy in ((16, 14), (60, 30), (150, 12), (180, 40), (30, 80),
                   (170, 84), (120, 8)):
        cv.circle(x + sx, y + sy, 2, WHITE)
    cv.circle(x + 100, y + 58, 34, (150, 140, 130))
    cv.circle(x + 100, y + 58, 34, INK)
    cv.circle(x + 101, y + 59, 32, (150, 140, 130))
    cv.circle(x + 88, y + 50, 14, (110, 100, 90))
    cv.circle(x + 126, y + 70, 8, (110, 100, 90))
    cv.circle(x + 118, y + 40, 5, (110, 100, 90))
    for bx, by in ((150, 92), (162, 78), (46, 92), (58, 26), (140, 20)):
        cv.circle(x + bx, y + by, 4, (180, 172, 160))
    draw_text(cv, x + 8, y + h - 16, "STADIUM CRATER", 1, WHITE)
    draw_text(cv, x + 116, y + 4, "HERA / DART", 1, GOLD)


# ---- briefs ---------------------------------------------------------------
BRIEFS_A = [
    (14, "IRAN VOWS TO BREAK U.S. BLOCKADE"),
    (15, "SPAIN: REFLECTION DAY BEFORE VOTE"),
    (16, "ZELENSKYY MARKS HOLODOMOR VICTIMS"),
    (17, "S&P KEEPS FRANCE A+, OUTLOOK DOWN"),
    (18, "LEBANON: KEEP UNIFIL PAST MANDATE"),
    (19, "ALBANESE IN MEXICO AFTER COSTA RICA BAR"),
    (20, "NIGERIA: GUNMEN KILL 17 IN PLATEAU"),
    (21, "GERMAN BSW REJECTS AFD DISTANCING"),
    (22, "SANAA DRONE STRIKE HURTS 15, SABA SAYS"),
    (23, "LIBYA SHIP SINKING UNCOORDINATED: KYIV"),
    (24, "WORLD LIBERTY TOKEN FALLS ABOUT 50%"),
    (25, "KATE TELLS CANCER STORY IN FILM HEAL"),
    (26, "1,200 MIGRANTS REACH CRETE, 2 DEAD"),
    (27, "CHINA DRILLS AROUND TAIWAN, REPORTS SAY"),
]

BRIEFS_B = [
    (28, "PAKISTAN TROOPS TO SAUDI ARABIA"),
    (29, "IOWA WATER TESTS SHOW NO LEAD: EPA"),
    (30, "RUSSIA SAYS 1,246 DRONES DOWNED"),
    (31, "460+ DRONES AT MOSCOW, MAYOR SAYS"),
    (32, "WEST BANK: 4 WORKERS BEATEN, 1 GRAVE"),
    (33, "GERMANY HOLDS 2 IRAQIS OVER IRAN LINKS"),
    (34, "FRANCE LAUNCHES SUBMARINE DE GRASSE"),
    (35, "SINGAPORE EYES U.S. CHIP CURBS TALKS"),
    (36, "IRAQ FOILS 36,000-LITRE OIL SMUGGLING"),
    (37, "CHINA BUDGET JACKETS UNDER 500 YUAN SELL"),
    (38, "RUSSIAN AI FINISHES GOGOL NOVEL"),
    (39, "LEEDS BEAT COVENTRY 3-0, LONGSTAFF 2"),
    (40, "VICTORIA VOTES OUT LABOR AFTER 12 YEARS"),
    (41, "SWISS LIKELY BACK LOOSER ARMS EXPORTS"),
]


def brief_column(cv, x, y, w, items):
    draw_text(cv, x, y, "MORE OF THE DAY", 1, RED)
    cv.hline(x, y + 10, w, INK)
    yy = y + 18
    for num, line in items:
        draw_text(cv, x, yy, "%02d" % num, 1, RED)
        for j, part in enumerate(wrap(line, (w - 26) // 6)):
            draw_text(cv, x + 24, yy + j * 8, part, 1, INK)
            if j:
                yy += 8
        yy += 19


# ---- schematic world map --------------------------------------------------
LAND = [
    [(0.03, 0.18), (0.16, 0.10), (0.26, 0.16), (0.24, 0.30), (0.18, 0.44),
     (0.12, 0.52), (0.07, 0.40), (0.02, 0.30)],
    [(0.10, 0.56), (0.20, 0.54), (0.24, 0.64), (0.18, 0.80), (0.12, 0.74)],
    [(0.44, 0.14), (0.56, 0.10), (0.60, 0.22), (0.52, 0.30), (0.45, 0.26)],
    [(0.44, 0.34), (0.56, 0.32), (0.60, 0.48), (0.54, 0.66), (0.48, 0.60),
     (0.44, 0.46)],
    [(0.58, 0.12), (0.86, 0.10), (0.92, 0.26), (0.84, 0.44), (0.78, 0.58),
     (0.70, 0.52), (0.62, 0.36), (0.56, 0.24)],
    [(0.84, 0.66), (0.95, 0.64), (0.96, 0.78), (0.88, 0.82), (0.82, 0.74)],
    [(0.76, 0.56), (0.82, 0.54), (0.84, 0.62), (0.78, 0.64)],
]

# (number, fx, fy, badge dx, badge dy)
PINS = [
    (1, 0.80, 0.30, 14, -14),
    (2, 0.10, 0.30, 12, -14),
    (3, 0.22, 0.72, -24, -10),
    (4, 0.50, 0.20, 12, -12),
    (5, 0.555, 0.32, 14, 10),
    (6, 0.52, 0.24, -22, -12),
    (7, 0.545, 0.35, -24, 10),
    (8, 0.68, 0.36, 12, -12),
    (9, 0.24, 0.32, 12, 10),
    (10, 0.465, 0.20, -20, -12),
    (11, 0.16, 0.36, -18, 10),
    (12, 0.475, 0.16, 12, -10),
    (13, 0.50, 0.50, 14, 10),
]


def draw_map(cv, x, y, w, h):
    cv.rect(x, y, w, h, (168, 205, 230))
    for poly in LAND:
        pts = [(x + int(fx * w), y + int(fy * h)) for fx, fy in poly]
        cv.poly(pts, (196, 214, 150))
    cv.rect(x, y, w, h, INK)
    cv.rect(x + 1, y + 1, w - 2, h - 2, (168, 205, 230))
    for poly in LAND:
        pts = [(x + int(fx * w), y + int(fy * h)) for fx, fy in poly]
        cv.poly(pts, (196, 214, 150))
    draw_text(cv, x + 8, y + 6, "WHERE IT HAPPENED", 1, INK)
    draw_text(cv, x + 8, y + 16, "SCHEMATIC MAP - SPACE = 13", 1, GREY)
    for num, fx, fy, dx, dy in PINS:
        px = x + int(fx * w)
        py = y + int(fy * h)
        bx, by = px + dx, py + dy
        cv.line(px, py, bx + 8, by + 8, RED)
        cv.circle(px, py, 3, RED)
        cv.circle(bx + 8, by + 8, 9, WHITE)
        cv.circle(bx + 8, by + 8, 7, RED)
        s = str(num)
        draw_text(cv, bx + 9 - text_w(s, 1) // 2, by + 5, s, 1, WHITE)
    draw_text(cv, x + 8, y + h - 14, "PINS 1-13 = ILLUSTRATED STORIES", 1, INK)


# ---- assembly ---------------------------------------------------------------
HERO = [
    (1, scene_ballot, "TAIWAN", "KMT HOLDS TAIPEI",
     "Chiang re-elected with 53.7%; DPP doubles its posts to 10 of 22; nuclear vote passes."),
    (2, scene_quake, "LOS ANGELES", "5.0 QUAKE RATTLES L.A.",
     "Off Manhattan Beach at 9:30 a.m.; 90+ aftershocks; glass falls at LAX, no major damage."),
    (3, scene_falklands, "FALKLANDS", "OIL BID REJECTED 18-3",
     "Tribunal says sovereignty is outside its remit; Sea Lion drilling can go ahead."),
]

GRID = [
    (4, scene_tirana, "ALBANIA", "RAMA MUST GO",
     "Thousands clash in Tirana; 30 hurt."),
    (5, scene_clinic, "GAZA", "MSF CLINIC HIT",
     "2 watchmen killed; MSF toll 17. IDF: Hamas men."),
    (6, scene_drones, "UKRAINE", "NIGHT OF DRONES",
     "162 launched, 141 downed, Kyiv says; 10 killed."),
    (7, scene_unity, "ISRAEL", "UNITY OFFER",
     "Netanyahu: Eisenkot may serve first."),
    (8, scene_school, "AFGHANISTAN", "SCHOOL BLAST",
     "Depot blast kills 10, hurts 110 children."),
    (9, scene_parade, "NEW YORK", "PARADE AT LAST",
     "100th Macy's march, 2 days late; 100 balloons."),
    (10, scene_dwp, "BRITAIN", "WELFARE HACKED",
     "Cyberattack takes DWP systems offline."),
    (11, scene_shopping, "U.S. SHOPPING", "RECORD $13.1B",
     "Black Friday online sales up 11.1%."),
    (12, scene_football, "MANCHESTER", "UNITED 0 BRENTFORD 4",
     "Wilson scores twice; Pochettino humbled."),
    (13, scene_asteroid, "SPACE", "CRATER REVEALED",
     "Hera shows DART's stadium-sized crater."),
]


def build():
    cv = Canvas(W, H, PAPER)
    # masthead
    cv.rect(0, 0, W, 78, NAVY)
    cv.rect(0, 74, W, 4, GOLD)
    draw_text(cv, 14, 10, "THE WORLD IN ONE IMAGE", 3, WHITE)
    draw_text(cv, 14, 44, "SATURDAY 28 NOVEMBER 2026", 2, GOLD)
    draw_text(cv, W - 14 - text_w("41 STORIES - 1 DAY", 2), 12,
              "41 STORIES - 1 DAY", 2, WHITE)
    draw_text(cv, W - 14 - text_w("ONE PAGE, THE WHOLE PLANET", 1), 44,
              "ONE PAGE, THE WHOLE PLANET", 1, WHITE)
    # hero row
    hx = 8
    for num, scene, kicker, head, body in HERO:
        hero_panel(cv, hx, 86, 330, 210, scene, num, kicker, head, body)
        hx += 338
    # grid rows
    for row in range(2):
        for col in range(5):
            num, scene, kicker, head, body = GRID[row * 5 + col]
            panel(cv, 8 + col * 204, 304 + row * 174, 196, 166,
                  scene, num, kicker, head, body)
    # briefs + map
    cv.rect(8, 652, 608, 318, WHITE)
    cv.rect(8, 652, 608, 318, INK)
    cv.rect(9, 653, 606, 316, WHITE)
    draw_text(cv, 20, 662, "THE REST OF THE DAY - NUMBERED BRIEFS", 1, INK)
    cv.hline(20, 674, 584, INK)
    brief_column(cv, 20, 682, 292, BRIEFS_A)
    brief_column(cv, 316, 682, 292, BRIEFS_B)
    draw_map(cv, 624, 652, 392, 318)
    # footer
    draw_text(cv, 8, 982,
              "SOURCES: REUTERS, AP, CNN, BBC, UN NEWS, AL JAZEERA, EURONEWS, REPORTS, 28 NOV 2026.",
              1, INK)
    draw_text(cv, 8, 994,
              "DISPUTED CLAIMS ARE ATTRIBUTED. MAP IS SCHEMATIC. FIGURES AS REPORTED THAT DAY.",
              1, GREY)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    size = write_png(os.path.join(out_dir, "entry.png"), build())
    print("wrote entry.png", size, "bytes")


if __name__ == "__main__":
    main()
