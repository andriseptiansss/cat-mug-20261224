#!/usr/bin/env python3
"""Paw Still Up, Coffee Still Wet.

A calm house cat sits beside a tipped-over coffee mug, one front paw
still raised, wearing a look of total innocence. Pure standard library:
shapes are rasterised into a pixel buffer (2x supersampled) and encoded
as a 1024x1024 PNG with zlib + struct.
"""

import math
import os
import struct
import zlib

SIZE = 1024
SS = 2  # supersampling factor for anti-aliased edges
W = SIZE * SS
H = SIZE * SS


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bytes(bg) * (w * h))

    def _span(self, y, x0, x1, color):
        if y < 0 or y >= self.h:
            return
        x0 = max(0, int(x0))
        x1 = min(self.w - 1, int(x1))
        if x1 < x0:
            return
        start = (y * self.w + x0) * 3
        self.px[start:start + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)

    def rect(self, x, y, w, h, color):
        for yy in range(int(y), int(y + h)):
            self._span(yy, x, x + w - 1, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for yy in range(int(cy - ry), int(cy + ry) + 1):
            t = (yy - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self._span(yy, cx - dx, cx + dx, color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def polygon(self, pts, color):
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    nodes.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self._span(yy, nodes[i], nodes[i + 1], color)

    def thick_line(self, x0, y0, x1, y1, width, color):
        dist = math.hypot(x1 - x0, y1 - y0)
        steps = max(1, int(dist / max(1.0, width * 0.25)))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, color)

    def arc(self, cx, cy, r, a0, a1, width, color):
        steps = max(8, int(abs(a1 - a0) * r / max(1.0, width * 0.25)))
        prev = None
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            pt = (cx + r * math.cos(a), cy + r * math.sin(a))
            if prev:
                self.thick_line(prev[0], prev[1], pt[0], pt[1], width, color)
            prev = pt

    def downscale(self):
        out = bytearray(SIZE * SIZE * 3)
        src = self.px
        stride = self.w * 3
        for y in range(SIZE):
            row0 = (2 * y) * stride
            row1 = row0 + stride
            dst = y * SIZE * 3
            for x in range(SIZE):
                s0 = row0 + x * 6
                s1 = row1 + x * 6
                d = dst + x * 3
                out[d] = (src[s0] + src[s0 + 3] + src[s1] + src[s1 + 3]) // 4
                out[d + 1] = (src[s0 + 1] + src[s0 + 4] + src[s1 + 1] + src[s1 + 4]) // 4
                out[d + 2] = (src[s0 + 2] + src[s0 + 5] + src[s1 + 2] + src[s1 + 5]) // 4
        return out


def lerp_color(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# palette (warm kitchen light)
WALL_TOP = (250, 231, 199)
WALL_BOT = (243, 205, 160)
FLOOR = (176, 116, 72)
FLOOR_DARK = (150, 94, 56)
RUG = (196, 84, 66)
RUG_EDGE = (168, 64, 52)
FUR = (240, 150, 64)
FUR_DARK = (214, 116, 40)
FUR_LIGHT = (252, 222, 178)
PINK = (244, 150, 150)
DARK = (52, 36, 28)
WHITE = (255, 252, 246)
MUG = (64, 128, 150)
MUG_DARK = (46, 98, 118)
COFFEE = (92, 52, 30)
COFFEE_LIGHT = (128, 78, 46)


def s(v):
    return v * SS


def draw():
    c = Canvas(W, H, WALL_TOP)

    # wall with a soft vertical gradient
    horizon = 660
    for y in range(s(horizon)):
        c.rect(0, y, W, 1, lerp_color(WALL_TOP, WALL_BOT, y / s(horizon)))
    # skirting board
    c.rect(0, s(horizon - 18), W, s(18), (236, 196, 150))
    # floor planks
    c.rect(0, s(horizon), W, H - s(horizon), FLOOR)
    for i, py in enumerate(range(horizon + 52, SIZE, 64)):
        c.rect(0, s(py), W, s(4), FLOOR_DARK)
        for px in range((i * 173) % 320, SIZE, 320):
            c.rect(s(px), s(py - 60), s(4), s(60), FLOOR_DARK)
    # framed fish picture on the wall (the cat has taste)
    c.rect(s(668), s(118), s(238), s(188), (122, 78, 46))
    c.rect(s(682), s(132), s(210), s(160), (252, 240, 214))
    c.ellipse(s(772), s(212), s(62), s(34), (96, 160, 178))  # fish body
    c.polygon([(s(828), s(212)), (s(866), s(182)), (s(866), s(242))],
              (96, 160, 178))  # fish tail
    c.circle(s(736), s(202), s(7), DARK)
    c.arc(s(758), s(212), s(26), math.pi * 0.6, math.pi * 1.4, s(5),
          (70, 124, 140))
    for bx, by, br in [(712, 168, 8), (736, 152, 6), (846, 158, 7)]:
        c.circle(s(bx), s(by), s(br), (170, 205, 214))
    # small wall clock, stopped at coffee o'clock
    c.circle(s(150), s(190), s(58), (122, 78, 46))
    c.circle(s(150), s(190), s(48), WHITE)
    c.thick_line(s(150), s(190), s(150), s(156), s(7), DARK)
    c.thick_line(s(150), s(190), s(178), s(204), s(7), DARK)
    c.circle(s(150), s(190), s(6), RUG)

    # round rug under the scene
    c.ellipse(s(520), s(880), s(470), s(118), RUG_EDGE)
    c.ellipse(s(520), s(872), s(452), s(108), RUG)
    c.ellipse(s(520), s(872), s(392), s(88), (206, 100, 80))

    # soft shadow under cat and mug
    c.ellipse(s(360), s(902), s(250), s(42), (150, 62, 50))
    c.ellipse(s(790), s(896), s(190), s(34), (150, 62, 50))

    # ---- spilled coffee (drawn before the mug so the mug overlaps it) ----
    c.ellipse(s(760), s(884), s(205), s(46), COFFEE)
    c.ellipse(s(640), s(906), s(120), s(30), COFFEE)
    c.ellipse(s(880), s(858), s(105), s(26), COFFEE)
    c.ellipse(s(735), s(872), s(120), s(24), COFFEE_LIGHT)
    for dx, dy, r in [(540, 872, 13), (575, 928, 10), (930, 912, 12),
                      (962, 868, 8), (505, 912, 8), (900, 938, 9)]:
        c.ellipse(s(dx), s(dy), s(r), s(r * 0.55), COFFEE)
    # a tiny paw print pressed into the spill
    c.ellipse(s(655), s(892), s(17), s(12), (70, 38, 20))
    for dx, dy in [(-20, -14), (-7, -19), (7, -19), (20, -14)]:
        c.ellipse(s(655 + dx), s(892 + dy), s(7), s(9), (70, 38, 20))

    # ---- tipped mug on its side, mouth facing the spill ----
    # body: a slightly tapered quad lying sideways
    c.polygon([(s(700), s(782)), (s(852), s(756)), (s(866), s(852)),
               (s(716), s(878))], MUG)
    # shading band along the lower edge
    c.polygon([(s(712), s(848)), (s(862), s(824)), (s(866), s(852)),
               (s(716), s(878))], MUG_DARK)
    # stripe decoration
    c.polygon([(s(742), s(775)), (s(766), s(771)), (s(778), s(868)),
               (s(754), s(872))], (250, 226, 170))
    # base of the mug (right end)
    c.ellipse(s(858), s(804), s(26), s(50), MUG_DARK)
    c.ellipse(s(856), s(804), s(17), s(40), MUG)
    # open mouth (left end) with coffee still inside the rim
    c.ellipse(s(706), s(830), s(30), s(52), MUG_DARK)
    c.ellipse(s(704), s(830), s(22), s(43), (70, 40, 24))
    c.ellipse(s(700), s(818), s(12), s(24), COFFEE_LIGHT)
    # handle sticking up
    c.arc(s(792), s(742), s(46), math.pi * 0.95, math.pi * 2.05, s(17), MUG)
    c.arc(s(792), s(742), s(46), math.pi * 1.15, math.pi * 1.7, s(8), MUG_DARK)

    # steam still curling up from the wet spill
    for sx in (712, 768, 824):
        pts = [(sx + 16 * math.sin(t / 38.0), 742 - t) for t in range(0, 118, 10)]
        for i in range(len(pts) - 1):
            c.thick_line(s(pts[i][0]), s(pts[i][1]),
                         s(pts[i + 1][0]), s(pts[i + 1][1]),
                         s(9), (252, 240, 222))
    # scattered coffee beans
    for bx, by, ang in [(612, 852, 0.6), (936, 884, 1.2), (884, 926, 0.3),
                        (566, 892, 1.9)]:
        c.ellipse(s(bx), s(by), s(13), s(9), (96, 58, 34))
        c.thick_line(s(bx - 9 * math.cos(ang)), s(by - 6 * math.sin(ang)),
                     s(bx + 9 * math.cos(ang)), s(by + 6 * math.sin(ang)),
                     s(4), (62, 36, 20))

    # ---- the cat, sitting big at left-centre ----
    # tail curling around the right side, tip flicked up
    tail_pts = [(470, 856), (548, 872), (596, 838), (596, 778), (566, 736)]
    for i in range(len(tail_pts) - 1):
        c.thick_line(s(tail_pts[i][0]), s(tail_pts[i][1]),
                     s(tail_pts[i + 1][0]), s(tail_pts[i + 1][1]),
                     s(52), FUR)
    for tx, ty in [(578, 812), (588, 762)]:
        c.circle(s(tx), s(ty), s(27), FUR_DARK)
    c.circle(s(566), s(736), s(27), FUR_LIGHT)

    # haunches and body
    c.ellipse(s(258), s(800), s(118), s(108), FUR)
    c.ellipse(s(452), s(800), s(108), s(102), FUR)
    c.ellipse(s(355), s(726), s(168), s(196), FUR)
    # cream chest
    c.ellipse(s(355), s(756), s(96), s(142), FUR_LIGHT)
    # back stripes
    for i, (sx, sy) in enumerate([(228, 640), (216, 706), (232, 772),
                                  (484, 648), (496, 716)]):
        c.thick_line(s(sx), s(sy), s(sx + (26 if sx < 355 else -26)),
                     s(sy + 20), s(17), FUR_DARK)

    # hind paws peeking out at the base
    c.ellipse(s(238), s(896), s(66), s(28), FUR)
    c.ellipse(s(478), s(896), s(66), s(28), FUR)
    for px in (222, 248, 462, 488):
        c.thick_line(s(px), s(884), s(px), s(902), s(5), FUR_DARK)

    # front leg planted on the floor (left)
    c.thick_line(s(306), s(782), s(298), s(888), s(56), FUR)
    c.ellipse(s(298), s(894), s(40), s(22), FUR_LIGHT)
    # front leg RAISED mid-air (right) -- the guilty paw, still up
    c.thick_line(s(420), s(760), s(492), s(700), s(54), FUR)
    c.circle(s(506), s(692), s(40), FUR)
    c.ellipse(s(506), s(700), s(24), s(20), PINK)  # paw pad facing viewer
    for dx, dy in [(-26, -22), (-9, -30), (9, -30), (26, -22)]:
        c.ellipse(s(506 + dx), s(692 + dy), s(9), s(12), PINK)

    # ears
    c.polygon([(s(238), s(392)), (s(262), s(258)), (s(352), s(338))], FUR)
    c.polygon([(s(472), s(392)), (s(448), s(258)), (s(358), s(338))], FUR)
    c.polygon([(s(262), s(366)), (s(276), s(292)), (s(328), s(340))], PINK)
    c.polygon([(s(448), s(366)), (s(434), s(292)), (s(382), s(340))], PINK)

    # head
    c.circle(s(355), s(452), s(158), FUR)
    c.ellipse(s(355), s(516), s(104), s(80), FUR_LIGHT)  # muzzle area
    # forehead stripes
    for sx in (316, 355, 394):
        c.thick_line(s(sx), s(308), s(sx), s(348), s(14), FUR_DARK)
    # cheek stripes
    for sx, sy, ex in [(212, 470, 252), (218, 512, 256),
                       (498, 470, 458), (492, 512, 454)]:
        c.thick_line(s(sx), s(sy), s(ex), s(sy + 8), s(12), FUR_DARK)

    # wide innocent eyes, pupils slid sideways away from the mug
    for ex in (296, 414):
        c.ellipse(s(ex), s(448), s(40), s(48), WHITE)
        c.ellipse(s(ex - 13), s(452), s(24), s(32), (88, 140, 84))
        c.ellipse(s(ex - 15), s(452), s(12), s(22), DARK)
        c.circle(s(ex - 20), s(438), s(8), WHITE)
        c.circle(s(ex - 6), s(466), s(4), WHITE)
    # raised brows sell the innocence
    c.arc(s(296), s(404), s(42), math.pi * 1.15, math.pi * 1.85, s(9), FUR_DARK)
    c.arc(s(414), s(404), s(42), math.pi * 1.15, math.pi * 1.85, s(9), FUR_DARK)

    # nose and tiny mouth
    c.polygon([(s(338), s(512)), (s(372), s(512)), (s(355), s(530))], PINK)
    c.arc(s(340), s(532), s(17), math.pi * 0.1, math.pi * 0.95, s(6), DARK)
    c.arc(s(370), s(532), s(17), math.pi * 0.05, math.pi * 0.9, s(6), DARK)
    # blush
    c.ellipse(s(252), s(522), s(30), s(16), (248, 172, 140))
    c.ellipse(s(458), s(522), s(30), s(16), (248, 172, 140))
    # whiskers
    for wy, tilt in [(500, -14), (522, 0), (544, 14)]:
        c.thick_line(s(300), s(wy), s(196), s(wy + tilt), s(5), WHITE)
        c.thick_line(s(410), s(wy), s(514), s(wy + tilt), s(5), WHITE)

    return c.downscale()


def encode_png(rgb):
    raw = bytearray()
    stride = SIZE * 3
    for y in range(SIZE):
        raw.append(0)  # filter: none
        raw += rgb[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    png = encode_png(draw())
    try:
        os.makedirs("/output", exist_ok=True)
        path = "/output/entry.png"
        with open(path, "wb") as fh:
            fh.write(png)
    except OSError:
        path = os.path.join(os.getcwd(), "entry.png")
        with open(path, "wb") as fh:
            fh.write(png)
    print(f"wrote {path} ({len(png)} bytes)")


if __name__ == "__main__":
    main()
