#!/usr/bin/env python3
"""Paint entry.png: "A Little Off the Top".

Inside a fridge at 3 a.m., a broccoli sits in a barber chair under a
white cape while a red chili-pepper barber trims its floret crown with
oversized scissors. A striped barber pole hangs on the fridge wall,
cut florets litter the cape and the shelf floor, an egg and a tomato
wait their turn on a bench, and the fridge bulb throws warm light
against the dark. One frame, one joke, readable at thumbnail size:
big green broccoli + big scissors + barber pole.

Deterministic, offline, PIL only. Drawn at 2x and downscaled so edges
stay smooth. Run:  python3 build_entry.py
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersample factor
W = H = 1024

INK = (18, 42, 52)          # outline
NIGHT = (8, 18, 34)         # kitchen dark around the fridge
WALL_TOP = (34, 96, 116)    # fridge wall, lit
WALL_BOT = (16, 52, 70)     # fridge wall, shadow
SHELF = (44, 112, 130)
SHELF_EDGE = (120, 190, 205)
BULB = (255, 222, 150)
GREEN_D = (24, 105, 52)
GREEN = (42, 160, 78)
GREEN_L = (92, 199, 110)
GREEN_XL = (150, 226, 140)
STALK = (196, 232, 168)
STALK_D = (150, 205, 128)
RED = (222, 58, 44)
RED_D = (176, 36, 30)
RED_L = (245, 110, 92)
CREAM = (248, 243, 230)
SILVER = (214, 226, 232)
SILVER_D = (150, 168, 178)
WOOD = (146, 96, 58)
WOOD_D = (110, 68, 40)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), NIGHT)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def ellipse(self, x0, y0, x1, y1, fill, outline=None, width=5):
        self.d.ellipse(box(x0, y0, x1, y1), fill=fill,
                       outline=outline, width=sc(width) if outline else 1)

    def circle(self, cx, cy, r, fill, outline=None, width=5):
        self.ellipse(cx - r, cy - r, cx + r, cy + r, fill, outline, width)

    def rrect(self, x0, y0, x1, y1, r, fill, outline=None, width=5):
        self.d.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(r), fill=fill,
                                 outline=outline,
                                 width=sc(width) if outline else 1)

    def poly(self, seq, fill, outline=None, width=5, joint="curve"):
        self.d.polygon(pts(seq), fill=fill)
        if outline:
            self.d.line(pts(seq + [seq[0]]), fill=outline,
                        width=sc(width), joint=joint)

    def line(self, seq, fill, width=6):
        self.d.line(pts(seq), fill=fill, width=sc(width), joint="curve")
        for x, y in (seq[0], seq[-1]):
            self.circle(x, y, width / 2, fill)

    def arc(self, x0, y0, x1, y1, a0, a1, fill, width=6):
        self.d.arc(box(x0, y0, x1, y1), a0, a1, fill=fill, width=sc(width))


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def fridge_room(c):
    # wall gradient inside the fridge box
    for y in range(46, 978):
        t = (y - 46) / 932
        c.d.line([(sc(64), sc(y)), (sc(960), sc(y))],
                 fill=lerp(WALL_TOP, WALL_BOT, t), width=sc(2))
    # side walls in shadow (perspective cheeks)
    c.poly([(64, 46), (128, 110), (128, 880), (64, 978)], (12, 44, 60, 160))
    c.poly([(960, 46), (896, 110), (896, 880), (960, 978)], (12, 44, 60, 160))
    # top shelf with dim jars and bottles
    c.rrect(128, 238, 896, 256, 6, SHELF, INK, 4)
    c.line([(128, 240), (896, 240)], SHELF_EDGE, 4)
    jars = [(170, 150, 226, 238, (90, 140, 120)), (246, 168, 292, 238, (150, 120, 80)),
            (700, 158, 748, 238, (120, 90, 110)), (768, 140, 820, 238, (80, 120, 150))]
    for x0, y0, x1, y1, col in jars:
        c.rrect(x0, y0, x1, y1, 12, col + (210,), INK, 4)
        c.rrect(x0 + 6, y0 - 14, x1 - 6, y0 + 4, 5, (60, 70, 80), INK, 3)
        c.rrect(x0 + 10, y0 + 26, x1 - 10, y0 + 58, 6, CREAM + (150,))
    # milk carton silhouette, far left of top shelf
    c.poly([(316, 238), (316, 176), (338, 152), (368, 152), (390, 176), (390, 238)],
           (225, 232, 238, 220), INK, 4)
    c.line([(316, 176), (390, 176)], INK, 3)
    # floor shelf the scene stands on
    c.poly([(128, 880), (896, 880), (960, 978), (64, 978)], (24, 74, 92), INK, 5)
    c.line([(128, 880), (896, 880)], SHELF_EDGE, 6)
    for x in (300, 512, 724):
        c.line([(x, 884), (x - 24, 972)], (16, 54, 70), 5)
    # fridge frame
    c.rrect(64, 46, 960, 978, 34, None, (210, 228, 236), 10)
    c.rrect(64, 46, 960, 978, 34, None, INK, 4)


def bulb_glow(c):
    glow = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for r, a in [(430, 26), (330, 34), (240, 44), (160, 56), (96, 80)]:
        gd.ellipse(box(512 - r, 118 - r, 512 + r, 118 + r),
                   fill=(255, 214, 130, a))
    glow = glow.filter(ImageFilter.GaussianBlur(sc(30)))
    c.img.paste(Image.alpha_composite(c.img.convert("RGBA"), glow).convert("RGB"), (0, 0))
    c.d = ImageDraw.Draw(c.img, "RGBA")
    # bulb housing + bulb
    c.rrect(468, 52, 556, 92, 12, (90, 104, 116), INK, 5)
    c.circle(512, 122, 34, BULB, INK, 5)
    c.circle(500, 110, 11, (255, 248, 220))
    for ang in (-50, -25, 0, 25, 50):
        x = 512 + 62 * math.sin(math.radians(ang))
        y = 122 + 62 * math.cos(math.radians(ang))
        x2 = 512 + 84 * math.sin(math.radians(ang))
        y2 = 122 + 84 * math.cos(math.radians(ang))
        c.line([(x, y), (x2, y2)], (255, 222, 150, 200), 7)
    # warm cone of bulb light falling on the barber scene
    cone = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cone)
    cd.polygon(pts([(470, 140), (554, 140), (820, 880), (210, 880)]),
               fill=(255, 216, 140, 30))
    cone = cone.filter(ImageFilter.GaussianBlur(sc(46)))
    c.img.paste(Image.alpha_composite(c.img.convert("RGBA"), cone).convert("RGB"), (0, 0))
    c.d = ImageDraw.Draw(c.img, "RGBA")


def clock(c):
    # wall clock reading 3:00 — the hour, no words needed
    c.circle(838, 330, 46, CREAM, INK, 6)
    c.circle(838, 330, 5, INK)
    c.line([(838, 330), (838, 298)], INK, 7)      # minute hand up
    c.line([(838, 330), (864, 330)], RED, 7)      # hour hand at 3
    for ang in range(0, 360, 30):
        x = 838 + 36 * math.sin(math.radians(ang))
        y = 330 - 36 * math.cos(math.radians(ang))
        c.circle(x, y, 3, INK)


def barber_pole(c):
    x0, x1, y0, y1 = 148, 196, 330, 600
    c.rrect(x0 - 8, y0 - 34, x1 + 8, y0 - 6, 10, SILVER_D, INK, 5)
    c.rrect(x0 - 8, y1 + 6, x1 + 8, y1 + 34, 10, SILVER_D, INK, 5)
    c.circle(172, y0 - 48, 15, RED, INK, 5)
    c.rrect(x0, y0, x1, y1, 20, CREAM, INK, 6)
    # diagonal stripes, clipped by drawing inside with a mask
    mask = Image.new("L", (W * S, H * S), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(20), fill=255)
    stripes = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stripes)
    cols = [RED, CREAM, (52, 96, 178)]
    for i, yy in enumerate(range(y0 - 90, y1 + 40, 44)):
        sd.polygon(pts([(x0 - 30, yy + 44), (x1 + 30, yy), (x1 + 30, yy + 30),
                        (x0 - 30, yy + 74)]), fill=cols[i % 3] + (255,))
    c.img.paste(Image.alpha_composite(
        c.img.convert("RGBA"),
        Image.composite(stripes, Image.new("RGBA", stripes.size, (0, 0, 0, 0)), mask)
    ).convert("RGB"), (0, 0))
    c.d = ImageDraw.Draw(c.img, "RGBA")
    c.rrect(x0, y0, x1, y1, 20, None, INK, 6)
    c.line([(x0 + 10, y0 + 18), (x0 + 10, y1 - 18)], (255, 255, 255, 140), 8)


def mirror(c):
    c.rrect(756, 404, 916, 640, 22, (178, 222, 232), INK, 7)
    c.rrect(772, 420, 900, 624, 16, (205, 238, 244))
    # vague green reflection of the customer
    for cx, cy, r in [(836, 500, 52), (796, 522, 38), (876, 522, 38), (836, 462, 40)]:
        c.circle(cx, cy, r, GREEN_L + (120,))
    c.poly([(818, 548), (854, 548), (866, 624), (806, 624)], STALK + (130,))
    c.line([(792, 616), (862, 440)], (255, 255, 255, 110), 16)
    for yy in range(436, 624, 47):
        c.circle(756, yy, 9, BULB, INK, 3)
        c.circle(916, yy, 9, BULB, INK, 3)


def floret(c, cx, cy, r, seed):
    rng = random.Random(seed)
    bumps = [(cx, cy, r)]
    for _ in range(7):
        a = rng.uniform(0, 6.283)
        bumps.append((cx + r * 0.62 * math.cos(a), cy + r * 0.62 * math.sin(a),
                      r * rng.uniform(0.42, 0.58)))
    for x, y, rr in bumps:
        c.circle(x, y, rr + 6, GREEN_D)
    for x, y, rr in bumps:
        c.circle(x, y, rr, GREEN)
    for x, y, rr in bumps:
        c.circle(x - rr * 0.3, y - rr * 0.34, rr * 0.52, GREEN_L)
    for _ in range(9):
        a = rng.uniform(0, 6.283)
        d = rng.uniform(0, r * 0.8)
        c.circle(cx + d * math.cos(a), cy + d * math.sin(a), rng.uniform(4, 8), GREEN_XL)


def broccoli(c):
    # barber chair: back, seat, chrome stem, footrest
    c.rrect(292, 596, 566, 800, 42, RED_D, INK, 7)
    c.rrect(312, 616, 546, 780, 34, RED)
    c.line([(330, 640), (330, 756)], RED_L, 12)
    c.rrect(282, 786, 576, 838, 24, RED, INK, 7)
    c.rrect(404, 838, 454, 892, 10, SILVER_D, INK, 5)
    c.ellipse(330, 884, 528, 920, SILVER, INK, 6)
    c.line([(356, 846), (300, 884)], SILVER_D, 12)   # footrest arm
    c.rrect(252, 876, 330, 900, 10, SILVER_D, INK, 5)
    # stalk body + face, peeking over the cape
    c.poly([(392, 540), (470, 540), (492, 700), (370, 700)], STALK, INK, 6)
    c.poly([(392, 540), (424, 540), (420, 700), (370, 700)], STALK_D)
    # crown of florets — the "hair", one side already trimmed flat
    crown = [(300, 470, 74), (352, 402, 86), (436, 368, 94), (520, 392, 82),
             (566, 458, 66), (268, 540, 58), (430, 452, 88), (516, 500, 62)]
    for i, (cx, cy, r) in enumerate(crown):
        floret(c, cx, cy, r, seed=100 + i)
    # worried face looking up at the scissors
    for ex in (408, 456):
        c.ellipse(ex - 17, 566, ex + 17, 606, (255, 255, 255), INK, 5)
        c.circle(ex + 7, 578, 8, INK)
        c.circle(ex + 10, 574, 3, (255, 255, 255))
    c.line([(388, 556), (424, 546)], INK, 7)   # raised brows
    c.line([(440, 546), (476, 556)], INK, 7)
    c.ellipse(420, 622, 446, 648, (120, 60, 50), INK, 5)  # small "o" mouth
    c.circle(376, 616, 13, (244, 160, 140, 170))           # blush
    c.circle(490, 616, 13, (244, 160, 140, 170))
    # sweat drop flying off
    c.poly([(548, 540), (566, 578), (530, 578)], (150, 214, 245), INK, 4)
    c.circle(548, 574, 17, (150, 214, 245), INK, 4)
    # white cape over the body, clippings on it
    c.poly([(356, 668), (506, 668), (586, 842), (276, 842)], CREAM, INK, 7)
    c.poly([(356, 668), (408, 668), (372, 842), (276, 842)], (232, 224, 204))
    c.rrect(398, 652, 464, 680, 13, (255, 255, 255), INK, 5)  # neck strip
    c.line([(398, 678), (431, 716), (464, 678)], (206, 196, 172), 6)
    rng = random.Random(7)
    for _ in range(16):
        x = rng.uniform(320, 545)
        y = rng.uniform(700, 822)
        floret(c, x, y, rng.uniform(9, 15), seed=rng.randint(0, 9999))
    # little feet on the footrest
    c.ellipse(262, 852, 316, 884, STALK_D, INK, 5)
    c.ellipse(322, 852, 376, 884, STALK_D, INK, 5)


def scissors(c, px, py):
    # oversized barber scissors, blades open around the cut patch
    c.poly([(px, py), (px - 128, py - 66), (px - 138, py - 40)], SILVER, INK, 5)
    c.poly([(px, py), (px - 118, py + 58), (px - 132, py + 30)], SILVER, INK, 5)
    c.line([(px - 6, py - 4), (px - 126, py - 54)], SILVER_D, 5)
    c.line([(px - 6, py + 4), (px - 116, py + 44)], SILVER_D, 5)
    c.circle(px, py, 11, SILVER_D, INK, 5)
    c.line([(px, py), (px + 52, py - 40)], SILVER_D, 13)
    c.line([(px, py), (px + 56, py + 36)], SILVER_D, 13)
    c.ellipse(px + 42, py - 72, px + 92, py - 26, None, INK, 11)
    c.ellipse(px + 46, py + 16, px + 96, py + 64, None, INK, 11)
    # the tuft caught between the blades, and one floret mid-fall
    floret(c, px - 108, py - 4, 30, seed=77)
    floret(c, px - 88, py + 142, 28, seed=55)
    c.line([(px - 88, py + 92), (px - 88, py + 110)], (190, 235, 200), 7)
    c.line([(px - 112, py + 98), (px - 112, py + 114)], (190, 235, 200), 6)


def chili_barber(c):
    # curved red chili body, standing right of the chair
    body = [(706, 470), (668, 560), (664, 690), (692, 806), (736, 872),
            (776, 806), (792, 680), (788, 556), (760, 470)]
    c.poly(body, RED, INK, 7)
    c.poly([(706, 470), (684, 560), (682, 690), (706, 800), (724, 840),
            (706, 690), (712, 560), (728, 478)], RED_L)
    # green stem swept like a quiff
    c.poly([(702, 488), (714, 424), (758, 396), (788, 416), (752, 434),
            (770, 462), (738, 468), (752, 494)], GREEN, INK, 6)
    # face: confident, half-lidded, big moustache
    for ex in (716, 758):
        c.ellipse(ex - 15, 520, ex + 15, 556, (255, 255, 255), INK, 5)
        c.circle(ex - 6, 540, 7, INK)
        c.line([(ex - 16, 528), (ex + 16, 528)], INK, 6)
    c.line([(698, 508), (730, 502)], INK, 7)
    c.line([(744, 502), (776, 508)], INK, 7)
    c.ellipse(688, 566, 738, 602, INK)          # moustache
    c.ellipse(736, 566, 786, 602, INK)
    c.arc(712, 586, 764, 630, 15, 165, INK, 7)  # grin under it
    # white apron + bow tie
    c.poly([(692, 640), (782, 640), (796, 812), (680, 812)], CREAM, INK, 6)
    c.rrect(716, 716, 762, 764, 8, None, INK, 4)  # apron pocket
    c.line([(724, 716), (724, 690)], SILVER_D, 7)  # spare comb in pocket
    c.poly([(737, 622), (706, 606), (706, 640)], (52, 96, 178), INK, 4)
    c.poly([(737, 622), (768, 606), (768, 640)], (52, 96, 178), INK, 4)
    c.circle(737, 622, 8, (52, 96, 178), INK, 4)
    # arm reaching left, hand in the scissor rings
    c.line([(700, 664), (652, 566), (694, 448)], RED_D, 30)
    c.line([(700, 664), (652, 566), (694, 448)], RED, 20)
    c.circle(696, 442, 20, RED, INK, 5)
    # other arm holding a comb up by the crown
    c.line([(782, 680), (838, 612), (830, 540)], RED_D, 30)
    c.line([(782, 680), (838, 612), (830, 540)], RED, 20)
    c.circle(830, 532, 19, RED, INK, 5)
    c.rrect(820, 446, 846, 532, 8, (52, 96, 178), INK, 5)  # comb spine
    for yy in range(456, 528, 11):
        c.line([(820, yy), (782, yy)], (52, 96, 178), 7)
    # shoes
    c.ellipse(676, 856, 744, 892, INK)
    c.ellipse(736, 856, 804, 892, INK)


def waiting_bench(c):
    # bench with the next customers: a sleepy egg and a tomato
    c.rrect(112, 806, 318, 838, 12, WOOD, INK, 6)
    c.rrect(140, 838, 168, 888, 6, WOOD_D, INK, 5)
    c.rrect(282, 838, 310, 888, 6, WOOD_D, INK, 5)
    # egg, nodding off
    c.ellipse(128, 664, 212, 812, CREAM, INK, 6)
    c.ellipse(144, 690, 194, 760, (255, 255, 255, 120))
    c.arc(144, 724, 170, 748, 200, 340, INK, 6)   # closed eye
    c.arc(172, 724, 198, 748, 200, 340, INK, 6)
    c.ellipse(162, 758, 180, 776, (120, 60, 50), INK, 4)
    # tomato reading a tiny magazine, glancing over
    c.circle(262, 752, 52, RED, INK, 6)
    c.poly([(262, 708), (238, 686), (256, 702), (262, 674), (270, 702),
            (288, 686)], GREEN, INK, 5)
    for ex in (244, 274):
        c.ellipse(ex - 12, 730, ex + 12, 760, (255, 255, 255), INK, 4)
        c.circle(ex + 5, 742, 6, INK)
    c.arc(246, 762, 278, 788, 20, 160, INK, 6)
    c.poly([(216, 796), (262, 778), (262, 840), (216, 852)], (240, 240, 246), INK, 5)
    c.poly([(308, 796), (262, 778), (262, 840), (308, 852)], (222, 228, 238), INK, 5)
    c.line([(228, 804), (252, 797)], SILVER_D, 5)
    c.line([(228, 820), (252, 813)], SILVER_D, 5)
    c.line([(272, 797), (296, 804)], SILVER_D, 5)
    c.line([(272, 813), (296, 820)], SILVER_D, 5)


def floor_clippings(c):
    rng = random.Random(11)
    for _ in range(22):
        x = rng.uniform(280, 640)
        y = rng.uniform(884, 946)
        floret(c, x, y, rng.uniform(10, 20), seed=rng.randint(0, 9999))
    # broom leaning on the wall, ready for the sweep-up
    c.line([(876, 700), (838, 884)], WOOD, 13)
    c.poly([(838, 884), (792, 952), (884, 952)], (222, 184, 96), INK, 6)
    for x in range(806, 876, 14):
        c.line([(840, 892), (x, 946)], WOOD_D, 5)


def vignette(c):
    v = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    vd = ImageDraw.Draw(v)
    vd.ellipse(box(-260, -200, 1284, 1224), outline=(4, 10, 22, 190), width=sc(300))
    v = v.filter(ImageFilter.GaussianBlur(sc(90)))
    c.img.paste(Image.alpha_composite(c.img.convert("RGBA"), v).convert("RGB"), (0, 0))
    c.d = ImageDraw.Draw(c.img, "RGBA")


def main():
    c = Canvas()
    fridge_room(c)
    bulb_glow(c)
    clock(c)
    barber_pole(c)
    mirror(c)
    # soft shadows on the shelf floor
    c.ellipse(240, 872, 640, 932, (8, 34, 46, 150))
    c.ellipse(640, 866, 850, 918, (8, 34, 46, 150))
    c.ellipse(110, 876, 350, 920, (8, 34, 46, 130))
    waiting_bench(c)
    broccoli(c)
    chili_barber(c)
    scissors(c, 628, 392)
    floor_clippings(c)
    vignette(c)
    out = c.img.resize((W, H), Image.LANCZOS)
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "entry.png")
    out.save(path, "PNG", optimize=True)
    print(f"wrote {path} {os.path.getsize(path)} bytes {out.size[0]}x{out.size[1]}")


if __name__ == "__main__":
    main()
