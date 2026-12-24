import os

S = 2  # supersample: draw at 2048, shrink to the 1024 gate size


def draw():
    from PIL import Image, ImageDraw, ImageFilter

    W = 1024 * S
    img = Image.new("RGB", (W, W), (246, 231, 205))
    d = ImageDraw.Draw(img, "RGBA")

    def sc(v):
        return v * S

    def box(x0, y0, x1, y1):
        return [sc(x0), sc(y0), sc(x1), sc(y1)]

    def ell(x0, y0, x1, y1, **kw):
        d.ellipse(box(x0, y0, x1, y1), **kw)

    def circ(cx, cy, r, **kw):
        ell(cx - r, cy - r, cx + r, cy + r, **kw)

    def line(pts, fill, w):
        d.line([(sc(x), sc(y)) for x, y in pts], fill=fill, width=sc(w), joint="curve")

    def poly(pts, **kw):
        d.polygon([(sc(x), sc(y)) for x, y in pts], **kw)

    def arc(bb, a0, a1, fill, w):
        d.arc(box(*bb), a0, a1, fill=fill, width=sc(w))

    # ---- kitchen wall, warm morning gradient ----
    for y in range(730):
        t = y / 730
        c = (int(250 - 26 * t), int(236 - 34 * t), int(208 - 44 * t))
        d.line([(0, sc(y)), (W, sc(y))], fill=c, width=S)
    # teal tile backsplash
    d.rectangle(box(0, 585, 1024, 735), fill=(122, 178, 168))
    for x in range(0, 1025, 128):
        line([(x, 585), (x, 735)], (96, 152, 143, 160), 4)
    line([(0, 660), (1024, 660)], (96, 152, 143, 160), 4)
    line([(0, 585), (1024, 585)], (84, 138, 130), 6)

    # window, top right, sun coming in
    d.rounded_rectangle(box(742, 58, 968, 330), radius=sc(18), fill=(255, 248, 220), outline=(146, 104, 70), width=sc(12))
    circ(895, 128, 42, fill=(255, 205, 92))
    line([(855, 58), (855, 330)], (146, 104, 70), 9)
    line([(742, 194), (968, 194)], (146, 104, 70), 9)
    poly([(742, 330), (968, 330), (1024, 735), (560, 735)], fill=(255, 238, 190, 52))

    # crooked picture on the wall, knocked askew by nobody in particular
    poly([(78, 92), (268, 66), (292, 238), (102, 264)], fill=(120, 82, 54))
    poly([(96, 108), (254, 86), (274, 222), (116, 244)], fill=(190, 222, 214))
    circ(150, 150, 24, fill=(255, 205, 92))
    poly([(96, 232), (170, 158), (224, 214), (252, 186), (274, 222), (116, 244)], fill=(96, 150, 120))

    # ---- table ----
    for y in range(735, 1024):
        t = (y - 735) / 289
        c = (int(176 - 42 * t), int(122 - 30 * t), int(76 - 18 * t))
        d.line([(0, sc(y)), (W, sc(y))], fill=c, width=S)
    line([(0, 735), (1024, 735)], (120, 78, 44), 7)
    for x, y in [(-80, 1024), (220, 1024), (520, 1024), (820, 1024), (1120, 1024)]:
        line([(512 + (x - 512) * 0.55, 735), (x, y)], (128, 84, 48, 110), 4)
    line([(0, 838), (1024, 838)], (128, 84, 48, 70), 3)
    line([(0, 938), (1024, 938)], (128, 84, 48, 70), 3)

    # soft shadows
    shadow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.ellipse(box(150, 842, 640, 930), fill=(70, 38, 18, 110))
    sd.ellipse(box(610, 838, 965, 918), fill=(70, 38, 18, 120))
    img.paste(Image.alpha_composite(img.convert("RGBA"), shadow.filter(ImageFilter.GaussianBlur(sc(14)))).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    ORANGE = (238, 140, 52)
    ORANGE_D = (204, 104, 34)
    ORANGE_DD = (168, 78, 26)
    CREAM = (255, 240, 214)
    PINK = (244, 150, 150)

    # tail is drawn after the body, curled round the front (see below)

    # ---- body, sitting very upright and very calm ----
    poly([(262, 520), (548, 520), (612, 856), (566, 892), (244, 892), (198, 856)], fill=ORANGE)
    ell(198, 500, 612, 900, fill=ORANGE)
    # haunches
    ell(196, 690, 356, 900, fill=ORANGE)
    ell(452, 690, 614, 900, fill=ORANGE)
    ell(214, 724, 330, 884, fill=(244, 156, 70))
    ell(480, 724, 596, 884, fill=(244, 156, 70))
    # cream chest
    ell(318, 540, 492, 888, fill=CREAM)
    poly([(405, 548), (492, 640), (470, 888), (340, 888), (318, 640)], fill=CREAM)
    # body stripes
    for x, y, ln in [(252, 600, 46), (240, 668, 52), (556, 600, 46), (568, 668, 52)]:
        line([(x, y), (x + (ln if x < 405 else -ln), y + 16)], ORANGE_D, 14)

    # both front legs down, paws planted, one of them wet
    d.rounded_rectangle(box(330, 700, 392, 886), radius=sc(30), fill=ORANGE)
    d.rounded_rectangle(box(420, 700, 482, 886), radius=sc(30), fill=ORANGE)
    ell(316, 848, 408, 902, fill=CREAM)
    ell(406, 848, 498, 902, fill=CREAM)
    for x in (338, 362, 386, 428, 452, 476):
        line([(x, 866), (x, 888)], ORANGE_D, 5)
    ell(330, 882, 398, 904, fill=(92, 50, 26, 190))  # wet paw
    # toe lines on the haunch feet
    for x in (248, 276, 536, 564):
        line([(x, 852), (x, 878)], ORANGE_D, 5)

    # ---- tail, curled round the front, tip dipped in the evidence ----
    tail_pts = [(238, 800), (186, 830), (158, 868), (180, 902), (258, 922), (380, 928), (500, 920), (588, 894)]
    line(tail_pts, ORANGE_DD, 50)
    line(tail_pts, ORANGE, 40)
    line([(238, 792), (192, 822), (170, 860), (192, 892), (262, 910), (380, 915), (496, 906), (582, 884)], (244, 156, 70), 22)
    for x, y in [(300, 922), (430, 918)]:
        line([(x, y - 13), (x + 7, y + 12)], ORANGE_DD, 11)
    circ(592, 890, 25, fill=ORANGE)
    ell(570, 878, 616, 908, fill=(92, 50, 26))  # coffee-dipped tail tip

    # raised paw, frozen mid-oath, nowhere near the mug, honest
    line([(500, 660), (612, 574)], ORANGE, 58)
    line([(500, 652), (606, 570)], (244, 156, 70), 40)
    circ(638, 556, 46, fill=CREAM)
    for dx, dy in [(-30, -26), (-8, -38), (16, -34), (34, -16)]:
        circ(638 + dx, 556 + dy, 15, fill=CREAM)
        circ(638 + dx, 556 + dy, 7, fill=PINK)
    circ(638, 566, 17, fill=PINK)
    # one guilty droplet falling off the raised paw
    poly([(630, 614), (638, 634), (646, 614)], fill=(92, 50, 26))
    circ(638, 636, 9, fill=(92, 50, 26))
    circ(620, 668, 5, fill=(92, 50, 26, 200))

    # ---- head ----
    # ears
    poly([(248, 268), (262, 96), (392, 190)], fill=ORANGE)
    poly([(562, 268), (548, 96), (418, 190)], fill=ORANGE)
    poly([(276, 238), (284, 140), (360, 198)], fill=PINK)
    poly([(534, 238), (526, 140), (450, 198)], fill=PINK)
    # cheek fluff + skull
    poly([(216, 380), (196, 500), (262, 478), (238, 560), (330, 520)], fill=ORANGE)
    poly([(594, 380), (614, 500), (548, 478), (572, 560), (480, 520)], fill=ORANGE)
    ell(212, 168, 598, 572, fill=ORANGE)
    ell(238, 196, 572, 540, fill=(242, 150, 62))
    # forehead stripes
    for x in (348, 405, 462):
        line([(x, 196), (x + (10 if x < 405 else -10 if x > 405 else 0), 252)], ORANGE_DD, 15)
    for x, y in [(248, 380), (562, 380), (256, 440), (554, 440)]:
        line([(x, y), (x + (44 if x < 405 else -44), y + 10)], ORANGE_D, 12)
    # muzzle
    ell(300, 404, 510, 556, fill=CREAM)
    ell(330, 380, 480, 500, fill=CREAM)
    # nose + tiny flat mouth that says nothing
    poly([(384, 452), (426, 452), (405, 476)], fill=(222, 104, 112))
    line([(405, 476), (405, 494)], ORANGE_DD, 6)
    arc((362, 470, 405, 512), 20, 130, ORANGE_DD, 6)
    arc((405, 470, 448, 512), 50, 160, ORANGE_DD, 6)
    # coffee on the chin, somehow
    circ(438, 528, 10, fill=(92, 50, 26))
    circ(452, 514, 6, fill=(92, 50, 26))
    # whiskers
    for y0, y1 in [(452, 438), (472, 472), (492, 508)]:
        line([(322, y0), (196, y1)], (255, 252, 244, 220), 5)
        line([(488, y0), (614, y1)], (255, 252, 244, 220), 5)
    # raised brows
    arc((272, 252, 378, 330), 195, 330, ORANGE_DD, 11)
    arc((432, 252, 538, 330), 210, 345, ORANGE_DD, 11)
    # huge innocent eyes, glancing away from the mug
    for cx in (326, 484):
        ell(cx - 58, 296, cx + 58, 430, fill=(255, 255, 250), outline=ORANGE_DD, width=sc(6))
        circ(cx - 20, 352, 40, fill=(86, 160, 92))
        circ(cx - 20, 352, 40, outline=(44, 96, 52), width=sc(5))
        ell(cx - 34, 316, cx - 6, 388, fill=(24, 24, 28))
        circ(cx - 36, 330, 13, fill=(255, 255, 255))
        circ(cx - 8, 372, 6, fill=(255, 255, 255, 220))
    # eyelid lines, wide open
    arc((266, 288, 386, 438), 180, 345, ORANGE_DD, 8)
    arc((424, 288, 544, 438), 195, 360, ORANGE_DD, 8)

    # ---- the mug, on its side, still rocking ----
    # handle, looped up in the air off the top side of the mug
    arc((806, 612, 944, 796), 180, 360, (158, 42, 44), 34)
    arc((806, 612, 944, 796), 180, 360, (204, 72, 64), 20)
    arc((820, 626, 930, 782), 195, 330, (232, 120, 104), 7)
    # body lying down, mouth to the left
    poly([(688, 726), (902, 700), (922, 862), (700, 886)], fill=(204, 72, 64))
    poly([(688, 726), (902, 700), (910, 768), (694, 790)], fill=(222, 92, 80))
    poly([(700, 830), (916, 806), (922, 862), (700, 886)], fill=(168, 48, 48))
    # cream band + dots
    poly([(792, 712), (838, 708), (848, 874), (800, 878)], fill=CREAM)
    for x, y in [(818, 756), (824, 806), (830, 850)]:
        circ(x, y, 11, fill=(204, 72, 64))
    # base end
    ell(884, 698, 940, 866, fill=(178, 52, 52))
    ell(896, 720, 934, 844, fill=(196, 64, 58))
    # open mouth with coffee still in it
    ell(652, 718, 728, 894, fill=CREAM)
    ell(664, 734, 720, 878, fill=(92, 50, 26))
    ell(674, 752, 712, 856, fill=(118, 68, 34))
    arc((664, 734, 720, 878), 90, 270, (255, 240, 214), 7)
    # steam wisps rising off the fresh spill
    import math
    for x0, y0, ph in [(700, 700, 0.0), (762, 684, 1.7)]:
        pts = [(x0 + 14 * math.sin(ph + t / 26.0), y0 - t) for t in range(0, 118, 4)]
        line(pts, (255, 255, 255, 165), 10)

    # ---- the spill, spreading straight to the cat ----
    COFFEE = (92, 50, 26)
    for bb in [(560, 858, 760, 942), (452, 876, 660, 958), (620, 838, 820, 922),
               (392, 896, 540, 962), (700, 884, 884, 950)]:
        ell(*bb, fill=COFFEE)
    for bb in [(580, 868, 720, 922), (486, 890, 620, 940)]:
        ell(*bb, fill=(118, 68, 34))
    # glossy highlights, short and flat on the surface
    line([(624, 876), (676, 871)], (255, 226, 190, 170), 7)
    line([(512, 906), (556, 902)], (255, 226, 190, 140), 6)
    line([(748, 906), (790, 902)], (255, 226, 190, 120), 6)
    # droplets
    for x, y, r in [(540, 852, 11), (872, 928, 11), (918, 896, 8)]:
        circ(x, y, r, fill=COFFEE)
    # wet paw prints on the dry table, walking away from the puddle
    # straight toward one particular cat
    for x, y, s in [(640, 986, 0.9), (530, 994, 0.82), (428, 982, 0.75)]:
        ell(x - 19 * s, y - 11 * s, x + 19 * s, y + 15 * s, fill=(86, 46, 22, 225))
        for dx, dy in [(-23, -20), (-8, -27), (8, -27), (23, -20)]:
            circ(x + dx * s, y + dy * s, 7.5 * s, fill=(86, 46, 22, 225))

    img = img.resize((1024, 1024), Image.LANCZOS)
    return img


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    img = draw()
    path = os.path.join(out_dir, "entry.png")
    img.save(path, optimize=True)
    print(path, img.size, os.path.getsize(path))


if __name__ == "__main__":
    main()
