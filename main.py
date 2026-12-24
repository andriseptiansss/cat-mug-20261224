"""A cat who clearly did not knock over that mug.

Standard library only: the picture is drawn into a pixel buffer with
small shape helpers (rectangles, ellipses, polygons, thick lines) and
written out as a PNG with zlib + struct, so the program runs anywhere
Python 3 does, with nothing to install.
"""

import math
import os
import struct
import zlib

W = H = 1024


class Canvas:
    def __init__(self, color):
        self.px = bytearray(bytes(color) * W * H)

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        row = bytes(color) * (x1 - x0)
        for y in range(max(0, y0), min(H, y1)):
            i = (y * W + max(0, x0)) * 3
            self.px[i:i + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.rect(int(cx - dx), y, int(cx + dx) + 1, y + 1, color)

    def polygon(self, points, color):
        ys = [p[1] for p in points]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
                if (y1 <= y < y2) or (y2 <= y < y1):
                    nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for a, b in zip(nodes[::2], nodes[1::2]):
                self.rect(int(a), y, int(b) + 1, y + 1, color)

    def line(self, x1, y1, x2, y2, width, color):
        steps = int(max(abs(x2 - x1), abs(y2 - y1))) + 1
        for s in range(steps + 1):
            x = x1 + (x2 - x1) * s / steps
            y = y1 + (y2 - y1) * s / steps
            self.ellipse(x, y, width / 2, width / 2, color)

    def save_png(self, path):
        raw = b"".join(
            b"\x00" + bytes(self.px[y * W * 3:(y + 1) * W * 3])
            for y in range(H))

        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data
                    + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(raw, 9))
               + chunk(b"IEND", b""))
        with open(path, "wb") as fh:
            fh.write(png)


# Palette
WALL = (246, 231, 205)
WALL_SHADE = (238, 218, 188)
TABLE = (150, 96, 58)
TABLE_DARK = (122, 74, 42)
ORANGE = (240, 140, 52)
ORANGE_DARK = (205, 105, 32)
CREAM = (255, 244, 224)
PINK = (244, 150, 160)
INK = (43, 32, 28)
MUG = (46, 130, 170)
MUG_DARK = (32, 100, 135)
COFFEE = (92, 52, 30)
COFFEE_LIGHT = (128, 78, 44)
WHITE = (255, 255, 255)


def draw_cat(c):
    # Tail curling low around the right side, striped tip.
    c.line(560, 845, 690, 875, 62, ORANGE)
    c.line(690, 875, 725, 800, 58, ORANGE)
    c.line(725, 800, 718, 745, 54, ORANGE_DARK)
    # Body: proud upright pear.
    c.ellipse(420, 700, 215, 235, ORANGE)
    c.ellipse(420, 745, 130, 165, CREAM)          # chest/belly
    # Haunches and front legs.
    c.ellipse(255, 855, 105, 80, ORANGE)
    c.ellipse(585, 855, 105, 80, ORANGE)
    c.rect(345, 720, 400, 905, ORANGE)
    c.rect(445, 720, 500, 905, ORANGE)
    c.ellipse(372, 905, 52, 30, CREAM)            # paws
    c.ellipse(472, 905, 52, 30, CREAM)
    for x in (352, 372, 392, 452, 472, 492):      # toe lines
        c.line(x, 890, x, 915, 5, ORANGE_DARK)
    # Body stripes.
    for i, y in enumerate((600, 650, 700)):
        c.line(232, y, 300, y + 18, 16, ORANGE_DARK)
        c.line(608, y, 540, y + 18, 16, ORANGE_DARK)
    # Head.
    c.polygon([(300, 330), (285, 165), (415, 255)], ORANGE)   # ears
    c.polygon([(540, 330), (555, 165), (425, 255)], ORANGE)
    c.polygon([(318, 300), (308, 205), (390, 262)], PINK)
    c.polygon([(522, 300), (532, 205), (450, 262)], PINK)
    c.ellipse(420, 395, 185, 160, ORANGE)
    c.ellipse(420, 460, 105, 78, CREAM)           # muzzle
    for x in (380, 420, 460):                     # forehead stripes
        c.line(x, 248, x, 300, 14, ORANGE_DARK)
    # Innocent eyes, glancing away from the mug (to the left).
    for cx in (350, 490):
        c.ellipse(cx, 385, 42, 48, WHITE)
        c.ellipse(cx - 16, 392, 20, 30, INK)
        c.ellipse(cx - 23, 378, 7, 10, WHITE)
    # Raised innocent brows.
    c.line(312, 322, 382, 308, 10, ORANGE_DARK)
    c.line(458, 308, 528, 322, 10, ORANGE_DARK)
    # Nose and small flat mouth: nothing to see here.
    c.polygon([(402, 448), (438, 448), (420, 468)], PINK)
    c.line(420, 468, 420, 482, 6, INK)
    c.line(420, 482, 398, 490, 6, INK)
    c.line(420, 482, 442, 490, 6, INK)
    # Whiskers.
    for dy in (-14, 0, 14):
        c.line(300, 455 + dy, 195, 445 + dy * 2, 5, WHITE)
        c.line(540, 455 + dy, 645, 445 + dy * 2, 5, WHITE)
    # One paw raised in a shrug.
    c.line(575, 640, 665, 540, 58, ORANGE)
    c.ellipse(678, 522, 46, 42, CREAM)
    for x in (655, 678, 700):
        c.line(x, 495, x, 522, 5, ORANGE_DARK)


def draw_mug_and_spill(c):
    # Coffee puddle spreading from the fallen mug toward the cat.
    c.ellipse(800, 918, 195, 40, COFFEE)
    c.ellipse(665, 932, 105, 26, COFFEE)
    c.ellipse(905, 900, 80, 24, COFFEE_LIGHT)
    for x, y, r in ((605, 895, 12), (572, 922, 8), (950, 932, 10),
                    (725, 958, 8), (860, 955, 9)):
        c.ellipse(x, y, r, r * 0.6, COFFEE)
    # Handle first: a loop rising above where the body will sit, so
    # the body drawn next covers its feet and it reads as attached.
    for t in range(0, 181, 6):
        a = math.radians(t)
        x = 852 + 58 * math.cos(a)
        y = 752 - 82 * math.sin(a)
        c.ellipse(x, y, 16, 16, MUG)
    c.ellipse(852, 738, 40, 52, WALL)             # loop hole
    # Mug on its side: tapered body, open rim toward the cat.
    c.polygon([(745, 720), (905, 760), (890, 895), (730, 855)], MUG)
    c.polygon([(745, 720), (905, 760), (900, 800), (740, 762)], MUG_DARK)
    c.ellipse(742, 788, 34, 70, WHITE)            # rim highlight
    c.ellipse(742, 788, 26, 60, MUG_DARK)         # open mouth
    c.ellipse(740, 788, 16, 46, COFFEE)           # coffee inside
    c.ellipse(828, 822, 30, 30, WHITE)            # spot on the mug
    # Drips running off the table edge.
    c.line(885, 940, 885, 1012, 15, COFFEE)
    c.line(795, 950, 795, 998, 11, COFFEE)


def main():
    c = Canvas(WALL)
    c.rect(0, 0, W, 120, WALL_SHADE)
    # A crooked picture frame on the wall, also not his fault.
    c.polygon([(90, 110), (330, 80), (350, 300), (110, 330)], TABLE_DARK)
    c.polygon([(115, 132), (312, 106), (328, 282), (132, 308)], (190, 220, 235))
    c.ellipse(225, 185, 42, 42, (250, 205, 80))
    c.polygon([(132, 308), (220, 220), (290, 300), (328, 282)], (120, 180, 110))
    # Table.
    c.rect(0, 880, W, H, TABLE)
    c.rect(0, 880, W, 900, TABLE_DARK)
    for y in (930, 975):
        c.line(0, y, W, y, 4, TABLE_DARK)
    # Soft shadow under the cat.
    c.ellipse(430, 925, 280, 42, (128, 80, 46))
    draw_mug_and_spill(c)
    draw_cat(c)
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    c.save_png(os.path.join(out, "entry.png"))


if __name__ == "__main__":
    main()
