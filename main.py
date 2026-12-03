#!/usr/bin/env python3
"""News image for Thursday 3 December 2026.

Pure standard library. Draws a 1024x1024 newspaper-style front page
summing up the world's news of 3 December 2026 and writes it to
/output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).

Deterministic: no randomness, no clock, no network, no dict-order
dependence. Two runs write byte-identical files.
"""

import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette
INK = (18, 24, 38)          # near-black blue
PAPER = (247, 243, 232)      # newsprint cream
NAVY = (11, 31, 58)         # header navy
GOLD = (201, 162, 39)        # gold rule
RED = (178, 34, 34)         # headline red
BLUE = (31, 78, 140)        # story blue
TEAL = (14, 110, 110)
GREEN = (34, 110, 60)
ORANGE = (214, 110, 20)
GREY = (90, 96, 108)
LIGHT = (226, 231, 238)
WHITE = (255, 255, 255)
SKY = (135, 190, 225)
SEA = (24, 90, 150)
SAND = (222, 196, 140)

# ------------------------------------------------------------------- font
# 5x7 bitmap font. Each glyph is 7 rows; each row is a 5-bit number,
# bit 4 is the leftmost pixel. Only uppercase is stored; text is
# upper-cased before drawing.
FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x15, 0x0A),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    "3": (0x1E, 0x01, 0x01, 0x0E, 0x01, 0x01, 0x1E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x0E, 0x10, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x01, 0x0E),
    " ": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
    ".": (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    ",": (0x00, 0x00, 0x00, 0x00, 0x0C, 0x04, 0x08),
    ":": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00),
    ";": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x04, 0x08),
    "'": (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),
    "-": (0x00, 0x00, 0x00, 0x0E, 0x00, 0x00, 0x00),
    "/": (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "%": (0x19, 0x1A, 0x02, 0x04, 0x08, 0x0B, 0x13),
    "+": (0x00, 0x04, 0x04, 0x1F, 0x04, 0x04, 0x00),
    "=": (0x00, 0x00, 0x1F, 0x00, 0x1F, 0x00, 0x00),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    '"': (0x0A, 0x0A, 0x00, 0x00, 0x00, 0x00, 0x00),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "*": (0x00, 0x04, 0x15, 0x0E, 0x15, 0x04, 0x00),
    "#": (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
    "_": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x1F),
    "\u2022": (0x00, 0x04, 0x0E, 0x0E, 0x0E, 0x04, 0x00),
}


def text_width(text, scale):
    """Pixel width of text at the given scale (6 px per char cell)."""
    return len(text) * 6 * scale


def wrap_text(text, max_width, scale):
    """Wrap text to lines that fit max_width pixels at the given scale."""
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------ canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.clip = (0, 0, w, h)
        self.px = bytearray(w * h * 3)
        self.rect(0, 0, w, h, bg)

    def clip_set(self, x, y, w, h):
        self.clip = (x, y, x + w, y + h)

    def clip_clear(self):
        self.clip = (0, 0, self.w, self.h)

    def set(self, x, y, color):
        cx0, cy0, cx1, cy1 = self.clip
        if cx0 <= x < cx1 and cy0 <= y < cy1 and 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = color[0]
            self.px[i + 1] = color[1]
            self.px[i + 2] = color[2]

    def rect(self, x, y, w, h, color):
        cx0, cy0, cx1, cy1 = self.clip
        x0 = max(0, x, cx0)
        y0 = max(0, y, cy0)
        x1 = min(self.w, x + w, cx1)
        y1 = min(self.h, y + h, cy1)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = color[0]
                self.px[i + 1] = color[1]
                self.px[i + 2] = color[2]

    def hline(self, x, y, length, color):
        self.rect(x, y, length, 1, color)

    def vline(self, x, y, length, color):
        self.rect(x, y, 1, length, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def ring(self, cx, cy, r, color):
        steps = max(24, r * 6)
        for k in range(steps):
            import math
            a = 2.0 * math.pi * k / steps
            self.set(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)), color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        # Filled triangle by scanline over its bounding box.
        minx = min(x0, x1, x2)
        maxx = max(x0, x1, x2)
        miny = min(y0, y1, y2)
        maxy = max(y0, y1, y2)
        d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if d == 0:
            return
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / d
                b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / d
                c = 1.0 - a - b
                if a >= 0 and b >= 0 and c >= 0:
                    self.set(xx, yy, color)

    def text(self, x, y, s, scale, color):
        s = s.upper()
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def text_center(self, cx, y, s, scale, color):
        w = text_width(s, scale)
        self.text(cx - w // 2, y, s, scale, color)


# --------------------------------------------------------------------- png
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(path, canvas):
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = canvas.w * 3
    for yy in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.px[yy * stride:(yy + 1) * stride]
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

# ------------------------------------------------------------------ scenes
# Each scene draws a small pictogram inside the box (x, y, w, h).
# All coordinates are computed from the box so scenes scale to any size.


def scene_train(c, x, y, w, h):
    """Kim's armoured train arriving in Beijing."""
    c.rect(x, y, w, h, SKY)
    c.circle(x + int(w * 0.78), y + int(h * 0.22), int(h * 0.13), (255, 220, 90))
    c.rect(x, y + int(h * 0.62), w, int(h * 0.38), (70, 90, 70))
    # train body
    bx, by = x + int(w * 0.08), y + int(h * 0.34)
    bw, bh = int(w * 0.84), int(h * 0.30)
    c.rect(bx, by, bw, bh, (30, 60, 110))
    c.rect(bx, by, bw, int(bh * 0.22), (200, 40, 40))
    for i in range(4):
        wx = bx + int(bw * (0.10 + i * 0.22))
        c.rect(wx, by + int(bh * 0.32), int(bw * 0.14), int(bh * 0.42), (210, 235, 245))
    for i in range(3):
        cx = bx + int(bw * (0.20 + i * 0.30))
        c.circle(cx, by + bh + 4, int(bh * 0.16), INK)
    # rails
    c.hline(x, by + bh + int(bh * 0.30), w, INK)
    c.hline(x, by + bh + int(bh * 0.40), w, INK)
    # flags on the train
    c.vline(bx + int(bw * 0.50), by - int(h * 0.16), int(h * 0.16), INK)
    c.rect(bx + int(bw * 0.50), by - int(h * 0.16), int(w * 0.14), int(h * 0.10), (200, 30, 30))
    c.vline(bx + int(bw * 0.72), by - int(h * 0.16), int(h * 0.16), INK)
    c.rect(bx + int(bw * 0.72), by - int(h * 0.16), int(w * 0.14), int(h * 0.10), (30, 60, 160))


def scene_wave(c, x, y, w, h):
    """M7.5 quake off Alaska, tsunami warning."""
    c.rect(x, y, w, h, (10, 40, 80))
    # sea waves
    for k in range(4):
        wy = y + int(h * (0.55 + k * 0.12))
        for xx in range(x, x + w, 6):
            c.set(xx, wy, (120, 200, 240))
            c.set(xx + 1, wy + 1, (120, 200, 240))
        c.rect(x, wy + 6, w, 2, (40, 130, 200))
    # warning triangle
    tx, ty = x + w // 2, y + int(h * 0.10)
    s = int(h * 0.42)
    c.triangle(tx, ty, tx - s // 2, ty + s, tx + s // 2, ty + s, (255, 200, 0))
    c.triangle(tx, ty + 6, tx - s // 2 + 8, ty + s - 4, tx + s // 2 - 8, ty + s - 4, (10, 40, 80))
    c.rect(tx - 2, ty + int(s * 0.32), 4, int(s * 0.34), (255, 200, 0))
    c.rect(tx - 2, ty + int(s * 0.74), 4, 4, (255, 200, 0))
    # shaking ground line
    c.line(x + int(w * 0.08), y + int(h * 0.92), x + int(w * 0.30), y + int(h * 0.86), (255, 220, 90))
    c.line(x + int(w * 0.30), y + int(h * 0.86), x + int(w * 0.52), y + int(h * 0.93), (255, 220, 90))
    c.line(x + int(w * 0.52), y + int(h * 0.93), x + int(w * 0.74), y + int(h * 0.87), (255, 220, 90))
    c.line(x + int(w * 0.74), y + int(h * 0.87), x + int(w * 0.94), y + int(h * 0.92), (255, 220, 90))


def scene_boat(c, x, y, w, h):
    """Migrant boat capsized off Mauritania."""
    c.rect(x, y, w, h, (20, 60, 110))
    c.circle(x + int(w * 0.80), y + int(h * 0.20), int(h * 0.12), (255, 225, 150))
    # sea
    c.rect(x, y + int(h * 0.60), w, int(h * 0.40), SEA)
    for k in range(3):
        wy = y + int(h * (0.66 + k * 0.11))
        c.rect(x + int(w * 0.05), wy, int(w * 0.25), 3, (140, 205, 245))
        c.rect(x + int(w * 0.65), wy + 4, int(w * 0.28), 3, (140, 205, 245))
    # capsized hull, upside down
    hx, hy = x + int(w * 0.22), y + int(h * 0.42)
    hw, hh = int(w * 0.56), int(h * 0.20)
    c.triangle(hx, hy + hh, hx + hw, hy + hh, hx + int(hw * 0.82), hy, (150, 80, 40))
    c.rect(hx + int(hw * 0.30), hy + hh, int(hw * 0.40), 4, (90, 45, 20))
    # mast sticking out of the water
    c.line(hx + int(hw * 0.55), hy + hh, hx + int(hw * 0.45), hy + hh + int(h * 0.22), (220, 200, 160))
    # life ring
    c.ring(x + int(w * 0.82), y + int(h * 0.72), int(h * 0.09), (255, 120, 40))


def scene_blast(c, x, y, w, h):
    """Russian strike damages the German embassy in Kyiv."""
    c.rect(x, y, w, h, (40, 40, 55))
    # city silhouette
    for i, bh in enumerate((0.45, 0.62, 0.38, 0.55, 0.48)):
        bx = x + int(w * (0.04 + i * 0.19))
        bw = int(w * 0.15)
        c.rect(bx, y + h - int(h * bh) - int(h * 0.12), bw, int(h * bh), (20, 20, 30))
        c.rect(bx + 3, y + h - int(h * bh) - int(h * 0.12) + 6, 4, 4, (255, 220, 120))
    c.rect(x, y + int(h * 0.88), w, int(h * 0.12), (15, 15, 22))
    # blast star
    cx, cy = x + int(w * 0.62), y + int(h * 0.34)
    for dx, dy in ((0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1)):
        c.line(cx, cy, cx + dx * int(h * 0.30), cy + dy * int(h * 0.30), (255, 160, 30))
    c.circle(cx, cy, int(h * 0.13), (255, 200, 60))
    c.circle(cx, cy, int(h * 0.06), (255, 240, 160))
    # smoke
    c.circle(x + int(w * 0.30), y + int(h * 0.30), int(h * 0.10), (120, 120, 130))
    c.circle(x + int(w * 0.38), y + int(h * 0.22), int(h * 0.08), (140, 140, 150))


def scene_satellite(c, x, y, w, h):
    """China's in-orbit space weapon test, reported by Reuters."""
    c.rect(x, y, w, h, (8, 12, 32))
    import math
    for i in range(14):
        sx = x + int(w * ((i * 37) % 100) / 100.0)
        sy = y + int(h * ((i * 53) % 100) / 100.0)
        c.set(sx, sy, WHITE)
        c.set(sx + 1, sy, (200, 200, 220))
    # orbit ellipse
    cx, cy = x + w // 2, y + h // 2
    for k in range(90):
        a = 2.0 * math.pi * k / 90.0
        c.set(int(cx + w * 0.42 * math.cos(a)), int(cy + h * 0.30 * math.sin(a)), (120, 160, 220))
    # satellite body + panels
    sx, sy = x + int(w * 0.55), y + int(h * 0.38)
    c.rect(sx - int(w * 0.10), sy - 6, int(w * 0.20), 12, (180, 190, 205))
    c.rect(sx - int(w * 0.28), sy - 3, int(w * 0.16), 6, (40, 90, 180))
    c.rect(sx + int(w * 0.12), sy - 3, int(w * 0.16), 6, (40, 90, 180))
    c.line(sx, sy - 6, sx + int(w * 0.10), sy - int(h * 0.18), (220, 220, 230))
    c.circle(sx + int(w * 0.10), sy - int(h * 0.18), 3, (255, 80, 60))
    # earth arc at the bottom
    c.circle(x + w // 2, y + int(h * 1.55), int(h * 0.85), (30, 90, 160))
    c.circle(x + int(w * 0.30), y + int(h * 0.92), int(h * 0.10), (50, 130, 80))


def scene_scales(c, x, y, w, h):
    """UN report: Israel committed war crimes in Lebanon."""
    c.rect(x, y, w, h, (235, 232, 220))
    cx = x + w // 2
    top = y + int(h * 0.14)
    bot = y + int(h * 0.86)
    c.vline(cx, top, bot - top, INK)
    c.hline(x + int(w * 0.18), top, int(w * 0.64), INK)
    c.circle(cx, top, 4, GOLD)
    for side in (-1, 1):
        px = cx + side * int(w * 0.30)
        c.line(cx, top, px, top + int(h * 0.22), INK)
        c.line(px - int(w * 0.10), top + int(h * 0.22), px + int(w * 0.10), top + int(h * 0.22), INK)
        c.triangle(px - int(w * 0.10), top + int(h * 0.22), px + int(w * 0.10),
                   top + int(h * 0.22), px, top + int(h * 0.42), GOLD)
    c.rect(x + int(w * 0.30), bot, int(w * 0.40), 5, INK)


def scene_capitol(c, x, y, w, h):
    """US Congress passes the Epstein files bill."""
    c.rect(x, y, w, h, (225, 228, 235))
    cx = x + w // 2
    base = y + int(h * 0.88)
    # dome
    for r in range(int(h * 0.30), 0, -1):
        yy = y + int(h * 0.42) - r
        ww = int((r / (h * 0.30)) ** 0.5 * w * 0.26)
        c.hline(cx - ww, yy, ww * 2, (200, 200, 210))
    c.rect(cx - int(w * 0.26), y + int(h * 0.42), int(w * 0.52), int(h * 0.10), (200, 200, 210))
    # columns
    for i in range(5):
        colx = x + int(w * (0.18 + i * 0.16))
        c.rect(colx, y + int(h * 0.54), int(w * 0.06), int(h * 0.32), WHITE)
    c.rect(x + int(w * 0.10), base - 4, int(w * 0.80), 6, INK)
    # flag
    c.vline(cx, y + int(h * 0.06), int(h * 0.10), INK)
    c.rect(cx, y + int(h * 0.06), int(w * 0.16), int(h * 0.08), (180, 40, 40))


def scene_parliament(c, x, y, w, h):
    """India's Lok Sabha passes the delimitation bills."""
    c.rect(x, y, w, h, (240, 225, 200))
    cx = x + w // 2
    base = y + int(h * 0.88)
    # dome
    for r in range(int(h * 0.26), 0, -1):
        yy = y + int(h * 0.40) - r
        ww = int((r / (h * 0.26)) ** 0.5 * w * 0.24)
        c.hline(cx - ww, yy, ww * 2, (200, 120, 60))
    c.rect(cx - int(w * 0.24), y + int(h * 0.40), int(w * 0.48), int(h * 0.10), (200, 120, 60))
    # wings
    c.rect(x + int(w * 0.06), y + int(h * 0.56), int(w * 0.20), int(h * 0.32), (220, 150, 90))
    c.rect(x + int(w * 0.74), y + int(h * 0.56), int(w * 0.20), int(h * 0.32), (220, 150, 90))
    for i in range(4):
        colx = x + int(w * (0.30 + i * 0.11))
        c.rect(colx, y + int(h * 0.52), int(w * 0.05), int(h * 0.36), (250, 240, 220))
    c.rect(x + int(w * 0.06), base - 4, int(w * 0.88), 6, INK)
    # saffron flag
    c.vline(cx, y + int(h * 0.06), int(h * 0.12), INK)
    c.rect(cx, y + int(h * 0.06), int(w * 0.18), int(h * 0.05), (255, 150, 40))
    c.rect(cx, y + int(h * 0.11), int(w * 0.18), int(h * 0.05), (240, 240, 240))
    c.rect(cx, y + int(h * 0.16), int(w * 0.18), int(h * 0.05), (20, 130, 60))


def scene_storm(c, x, y, w, h):
    """Los Angeles flash floods in a winter storm."""
    c.rect(x, y, w, h, (70, 85, 110))
    cx, cy = x + w // 2, y + int(h * 0.34)
    for dx, dy, r in ((-0.28, 0.05, 0.20), (0.0, -0.08, 0.26), (0.28, 0.05, 0.20), (0.0, 0.08, 0.24)):
        c.circle(int(cx + dx * w), int(cy + dy * h), int(r * h), (60, 65, 80))
    # rain
    for i in range(7):
        rx = x + int(w * (0.12 + i * 0.13))
        c.line(rx, y + int(h * 0.58), rx - 6, y + int(h * 0.78), (150, 200, 240))
    # lightning
    lx, ly = x + int(w * 0.62), y + int(h * 0.52)
    c.line(lx, ly, lx - 8, ly + int(h * 0.12), (255, 230, 80))
    c.line(lx - 8, ly + int(h * 0.12), lx + 2, ly + int(h * 0.12), (255, 230, 80))
    c.line(lx + 2, ly + int(h * 0.12), lx - 6, ly + int(h * 0.26), (255, 230, 80))
    # flood water
    c.rect(x, y + int(h * 0.84), w, int(h * 0.16), (40, 110, 170))


def scene_cross(c, x, y, w, h):
    """Israeli strike kills two MSF staff at a Gaza clinic."""
    c.rect(x, y, w, h, (245, 245, 245))
    cx, cy = x + w // 2, y + h // 2
    c.rect(cx - int(w * 0.10), cy - int(h * 0.28), int(w * 0.20), int(h * 0.56), (200, 30, 30))
    c.rect(cx - int(w * 0.28), cy - int(h * 0.10), int(w * 0.56), int(h * 0.20), (200, 30, 30))
    # frame
    c.hline(x, y, w, (200, 30, 30))
    c.hline(x, y + h - 1, w, (200, 30, 30))
    c.vline(x, y, h, (200, 30, 30))
    c.vline(x + w - 1, y, h, (200, 30, 30))


def scene_chart(c, x, y, w, h):
    """Markets fall: Sensex -852, Brent crude over $96."""
    c.rect(x, y, w, h, (232, 236, 242))
    base = y + int(h * 0.82)
    bars = (0.30, 0.55, 0.42, 0.70, 0.48)
    for i, f in enumerate(bars):
        bx = x + int(w * (0.10 + i * 0.18))
        bh = int(h * f)
        col = RED if i == len(bars) - 1 else BLUE
        c.rect(bx, base - bh, int(w * 0.12), bh, col)
    c.line(x + int(w * 0.08), y + int(h * 0.20), x + int(w * 0.90), y + int(h * 0.70), RED)


def scene_chess(c, x, y, w, h):
    """Gukesh draws Game 7, trails Sindarov in the world championship."""
    c.rect(x, y, w, h, (235, 225, 205))
    n = 4
    cw, ch = w // n, h // n
    for r in range(n):
        for col in range(n):
            if (r + col) % 2 == 0:
                c.rect(x + col * cw, y + r * ch, cw, ch, (40, 30, 25))
    c.circle(x + int(w * 0.30), y + int(h * 0.30), int(h * 0.14), WHITE)
    c.circle(x + int(w * 0.70), y + int(h * 0.68), int(h * 0.14), INK)
    c.rect(x + int(w * 0.30) - 2, y + int(h * 0.30) - int(h * 0.20), 4, int(h * 0.08), WHITE)


def scene_ball(c, x, y, w, h):
    """MLB lockout begins."""
    c.rect(x, y, w, h, (30, 90, 50))
    cx, cy = x + w // 2, y + h // 2
    c.circle(cx, cy, int(h * 0.32), WHITE)
    c.line(cx - int(h * 0.20), cy - int(h * 0.22), cx - int(h * 0.05), cy, RED)
    c.line(cx - int(h * 0.05), cy, cx - int(h * 0.20), cy + int(h * 0.22), RED)
    c.line(cx + int(h * 0.20), cy - int(h * 0.22), cx + int(h * 0.05), cy, RED)
    c.line(cx + int(h * 0.05), cy, cx + int(h * 0.20), cy + int(h * 0.22), RED)
    c.rect(x, y + int(h * 0.86), w, 3, (255, 255, 255))

# ------------------------------------------------------------------ layout
HEROES = [
    ("KIM IN BEIJING", "Kim Jong Un arrives by armoured train on his first state visit to China in 15 years. Xi meets him in Beijing.", scene_train),
    ("ALASKA M7.5", "A magnitude 7.5 quake strikes off the Aleutian Islands. A tsunami warning goes out across the North Pacific.", scene_wave),
    ("BOAT DISASTER", "A migrant boat capsizes off Mauritania. At least 224 people are reported dead in one of the year's worst crossings.", scene_boat),
    ("KYIV EMBASSY HIT", "Russian strikes kill 24 across Ukraine. The German embassy in Kyiv is damaged in the bombardment.", scene_blast),
]

CARDS = [
    ("SPACE WEAPON", "China tested an in-orbit space weapon in October, Reuters reports. The Pentagon confirms the test.", scene_satellite),
    ("UN: WAR CRIMES", "A UN report says Israel committed war crimes in Lebanon during the recent conflict, investigators find.", scene_scales),
    ("EPSTEIN FILES", "Congress passes a bill forcing the release of more Epstein files. It now goes to President Trump.", scene_capitol),
    ("INDIA'S BIG VOTE", "Lok Sabha passes the delimitation and women's reservation bills, 363 votes. 850 seats, 33% for women.", scene_parliament),
    ("LA UNDER WATER", "A winter storm brings life-threatening flash floods to Los Angeles. One man is dead in Ventura County.", scene_storm),
    ("MSF STAFF KILLED", "An Israeli strike kills two Doctors Without Borders staff at a clinic in Gaza, MSF says.", scene_cross),
]

TIMELINE = [
    ("OVERNIGHT", "Kim's train rolls into Beijing. Alaska quake, tsunami warning."),
    ("MORNING", "Mauritania boat disaster reported. Kyiv embassy hit, 24 dead."),
    ("MIDDAY", "Lok Sabha passes its bills. China space weapon report lands."),
    ("AFTERNOON", "Epstein files bill passes. LA floods turn deadly."),
    ("EVENING", "Schumer keeps his post. The MLB lockout begins."),
]

MORE_STORIES = [
    "IRAN USED STARLINK IN U.S. STRIKES - WAPO",
    "EU BOARDS RUSSIAN SHADOW-FLEET SHIP",
    "NATO: RUSSIA PUSHES WAR INTO CITIES",
    "UKRAINE RETAKES 875 SQ KM, 37 VILLAGES",
    "SENSEX -852 TO 83,630; BRENT OVER $96",
    "TATA PUTS RS11,500 CR INTO AIR INDIA",
    "OXFORD WORD OF YEAR: 'SLOPGANDA'",
    "SCHUMER KEEPS SENATE DEMOCRAT LEAD",
    "EISENKOT NEARS ISRAEL COALITION DEAL",
    "CANADA HIT BY SUSPECTED AI CYBERATTACK",
    "PARAGUAY EX-FIRST LADY CHARGED",
    "PNG REJECTS BOUGAINVILLE INDEPENDENCE",
    "TRIBUNAL: FALKLANDS OIL DRILLING GOES ON",
    "SETTLERS SET FIRE TO WEST BANK CHURCHES",
    "MYANMAR BUS CRASH KILLS 24 PUPILS",
    "JUDGE HALTS HASAN FIRING-SQUAD EXECUTION",
    "OPENAI COUNTERSUES APPLE IN SECRETS FIGHT",
    "HACKERS BREACH U.S. AIR FORCE CLOUD ONE",
    "OPENAI DOTS GO WORLDWIDE; AMAZON'S ERGO",
    "CLAUDE OPUS 5.5 TOPS RESEARCH BENCHMARK",
    "HUANG TO FACE SENATE OVER CHIP CURBS",
    "MLB LOCKOUT BEGINS, 10TH SINCE 1972",
    "SINNER KNEE OP; AUSTRALIAN OPEN IN DOUBT",
    "GUKESH DRAWS GAME 7, TRAILS SINDAROV",
    "PANTONE 2027 COLOUR: 'AQUA SPLASH'",
    "HASINA SETS 16 DEC FOR BANGLADESH RETURN",
    "NASA GROWS FRUIT IN SPACE-LIKE CHAMBERS",
    "INDIA REACTOR GOES CRITICAL; GDP +7.9%",
    "UK PARLIAMENT BANS SMART GLASSES",
    "AAP MLAS QUIT, JOIN BJP BEFORE POLLS",
    "DR CONGO HALTS COBALT EXPORTS",
    "DIRE-WOLF PUPS BAER AND GHOST ANNOUNCED",
    "EVA AIR RESTORES TAIPEI-DELHI FLIGHTS",
    "LEBANON HARDENS LINE ON HEZBOLLAH",
]

REGIONS = ["ASIA", "EUROPE", "N. AMERICA", "S. AMERICA", "AFRICA",
           "MIDDLE EAST", "OCEANIA", "RUSSIA", "CHINA", "INDIA"]


def draw_header(c):
    c.rect(0, 0, W, 100, NAVY)
    c.rect(0, 96, W, 4, GOLD)
    c.text_center(W // 2, 12, "THURSDAY 3 DECEMBER 2026", 5, WHITE)
    c.text_center(W // 2, 58, "THE WORLD IN ONE DAY", 3, (230, 200, 120))
    c.text_center(W // 2, 82, "45 STORIES  -  10 REGIONS  -  EVERY STORY FIRST REPORTED TODAY",
                  1, (190, 200, 215))


def draw_hero(c, x, y, w, h, title, caption, scene):
    c.rect(x, y, w, h, WHITE)
    # border
    c.hline(x, y, w, INK)
    c.hline(x, y + h - 1, w, INK)
    c.vline(x, y, h, INK)
    c.vline(x + w - 1, y, h, INK)
    scene_h = int(h * 0.58)
    c.clip_set(x + 2, y + 2, w - 4, scene_h - 2)
    scene(c, x + 2, y + 2, w - 4, scene_h - 2)
    c.clip_clear()
    c.text(x + 8, y + scene_h + 8, title, 2, RED)
    lines = wrap_text(caption, w - 16, 1)
    yy = y + scene_h + 28
    for ln in lines[:4]:
        c.text(x + 8, yy, ln, 1, INK)
        yy += 11


def draw_card(c, x, y, w, h, title, caption, scene):
    c.rect(x, y, w, h, WHITE)
    c.hline(x, y, w, INK)
    c.hline(x, y + h - 1, w, INK)
    c.vline(x, y, h, INK)
    c.vline(x + w - 1, y, h, INK)
    icon = 72
    c.clip_set(x + 6, y + 6, icon, h - 12)
    scene(c, x + 6, y + 6, icon, h - 12)
    c.clip_clear()
    tx = x + 6 + icon + 8
    tw = w - (6 + icon + 8) - 8
    c.text(tx, y + 8, title, 2, RED)
    lines = wrap_text(caption, tw, 1)
    yy = y + 28
    for ln in lines[:4]:
        c.text(tx, yy, ln, 1, INK)
        yy += 11


def draw_timeline(c, y):
    c.rect(0, y, W, 86, NAVY)
    c.text(16, y + 6, "THE DAY, HOUR BY HOUR (UTC)", 2, (230, 200, 120))
    # rail
    rail_y = y + 52
    c.hline(24, rail_y, W - 48, GOLD)
    n = len(TIMELINE)
    for i, (label, text) in enumerate(TIMELINE):
        cx = 40 + i * ((W - 80) // (n - 1))
        c.circle(cx, rail_y, 6, GOLD)
        c.circle(cx, rail_y, 3, NAVY)
        c.text_center(cx, rail_y - 18, label, 1, WHITE)
        lines = wrap_text(text, 170, 1)
        yy = rail_y + 12
        for ln in lines[:2]:
            lw = text_width(ln, 1)
            tx = cx - lw // 2
            tx = max(8, min(tx, W - 8 - lw))
            c.text(tx, yy, ln, 1, (200, 208, 220))
            yy += 10


def draw_more(c, y):
    c.rect(0, y, W, 296, PAPER)
    c.text(16, y + 6, "MORE OF THE DAY - 34 MORE STORIES", 2, NAVY)
    c.hline(16, y + 26, W - 32, GOLD)
    col_w = (W - 32) // 2
    half = (len(MORE_STORIES) + 1) // 2
    for idx, story in enumerate(MORE_STORIES):
        col = idx // half
        row = idx % half
        sx = 16 + col * col_w
        sy = y + 36 + row * 15
        # bold the list text: draw twice, 1 px apart, for legibility
        c.text(sx, sy, "\u2022 " + story, 1, INK)
        c.text(sx + 1, sy, "\u2022 " + story, 1, INK)


def draw_regions(c, y):
    c.rect(0, y, W, 30, LIGHT)
    total = sum(text_width(r, 1) for r in REGIONS) + 20 * len(REGIONS)
    x = (W - total) // 2
    for r in REGIONS:
        w = text_width(r, 1)
        c.rect(x - 4, y + 6, w + 8, 18, NAVY)
        c.text(x, y + 11, r, 1, WHITE)
        x += w + 20


def draw_footer(c, y):
    c.rect(0, y, W, 1024 - y, INK)
    c.text_center(W // 2, y + 6,
                  "TRIBUTES CONTINUE FOR WARREN BUFFETT (96) AND MICHAEL CAINE (93), WHO DIED TUESDAY",
                  1, (230, 200, 120))
    c.text_center(W // 2, y + 20,
                  "SOURCES: REUTERS - BBC - AP - AFP - WASHINGTON POST - ALL EVENTS FIRST REPORTED 3 DECEMBER 2026",
                  1, (190, 200, 215))


def build():
    c = Canvas(W, H, PAPER)
    draw_header(c)
    # hero row: 4 panels
    hx, hy, hw, hh = 8, 108, 244, 208
    for i, (title, caption, scene) in enumerate(HEROES):
        draw_hero(c, hx + i * (hw + 8), hy, hw, hh, title, caption, scene)
    # section label
    c.text(8, 326, "THE DAY'S BIGGEST STORIES", 2, NAVY)
    c.hline(8, 348, W - 16, GOLD)
    # cards: 3 cols x 2 rows
    cw, ch = 328, 100
    for i, (title, caption, scene) in enumerate(CARDS):
        col = i % 3
        row = i // 3
        draw_card(c, 8 + col * (cw + 8), 356 + row * (ch + 8), cw, ch,
                  title, caption, scene)
    draw_timeline(c, 572)
    draw_more(c, 658)
    draw_regions(c, 954)
    draw_footer(c, 984)
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    canvas = build()
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, canvas)
    print("wrote %s (%d bytes, %dx%d)" % (path, size, W, H))


if __name__ == "__main__":
    main()
