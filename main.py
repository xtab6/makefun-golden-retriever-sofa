#!/usr/bin/env python3
"""Deny Everything: a golden retriever sitting proudly in exploded sofa
cushion fluff, wearing the calm of a dog certain nothing happened.

Deterministic, stdlib-only editorial cartoon rendered to /output/entry.png
(1024x1024). Shapes are scanline-filled at 2x and box-downsampled for
anti-aliasing; the PNG is hand-encoded with zlib/struct.
"""
import math
import os
import random
import struct
import zlib

W = H = 1024
SS = 2                      # supersample factor
CW, CH = W * SS, H * SS

INK = (58, 38, 28)          # warm dark-brown outline
WALL_TOP = (250, 231, 199)
WALL_BOT = (244, 205, 164)
FLOOR = (176, 118, 72)
FLOOR_D = (146, 94, 55)
RUG = (38, 110, 112)
RUG_D = (28, 88, 92)
SOFA = (35, 102, 116)
SOFA_D = (24, 76, 90)
SOFA_L = (52, 128, 140)
CUSHION = (66, 150, 156)
CUSHION_D = (44, 116, 126)
HOLE = (30, 52, 58)
FLUFF = (255, 253, 248)
FLUFF_S = (214, 224, 232)
FLUFF_D = (178, 196, 210)
GOLD = (232, 168, 76)
GOLD_L = (246, 198, 110)
GOLD_D = (196, 128, 48)
EAR = (176, 108, 42)
CREAM = (252, 232, 196)
NOSE = (40, 30, 30)
PINK = (226, 140, 140)


class Canvas:
    def __init__(self):
        self.px = bytearray(CW * CH * 3)

    def _span(self, y, x0, x1, color, alpha=255):
        if y < 0 or y >= CH:
            return
        x0 = max(0, int(x0))
        x1 = min(CW - 1, int(x1))
        if x1 < x0:
            return
        r, g, b = color
        base = (y * CW + x0) * 3
        n = x1 - x0 + 1
        if alpha >= 255:
            self.px[base:base + n * 3] = bytes((r, g, b)) * n
        else:
            a = alpha / 255.0
            ia = 1.0 - a
            for i in range(base, base + n * 3, 3):
                self.px[i] = int(r * a + self.px[i] * ia)
                self.px[i + 1] = int(g * a + self.px[i + 1] * ia)
                self.px[i + 2] = int(b * a + self.px[i + 2] * ia)

    def rect(self, x, y, w, h, color, alpha=255):
        for yy in range(int(y * SS), int((y + h) * SS)):
            self._span(yy, x * SS, (x + w) * SS - 1, color, alpha)

    def ellipse(self, cx, cy, rx, ry, color, alpha=255):
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        for yy in range(int(cy - ry), int(cy + ry) + 1):
            t = (yy - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self._span(yy, cx - dx, cx + dx, color, alpha)

    def polygon(self, pts, color, alpha=255):
        p = [(x * SS, y * SS) for x, y in pts]
        ys = [q[1] for q in p]
        for yy in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            for i in range(len(p)):
                x0, y0 = p[i]
                x1, y1 = p[(i + 1) % len(p)]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    nodes.append(x0 + (yy - y0) / (y1 - y0) * (x1 - x0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self._span(yy, nodes[i], nodes[i + 1], color, alpha)

    def thick_line(self, pts, width, color, alpha=255):
        w = width * SS / 2
        p = [(x * SS, y * SS) for x, y in pts]
        for (x0, y0), (x1, y1) in zip(p, p[1:]):
            steps = max(2, int(math.hypot(x1 - x0, y1 - y0) / 2))
            for s in range(steps + 1):
                cx = x0 + (x1 - x0) * s / steps
                cy = y0 + (y1 - y0) * s / steps
                for yy in range(int(cy - w), int(cy + w) + 1):
                    t = (yy - cy) / w if w else 0
                    if abs(t) <= 1:
                        dx = w * math.sqrt(1 - t * t)
                        self._span(yy, cx - dx, cx + dx, color, alpha)

    # outlined variants -------------------------------------------------
    def o_ellipse(self, cx, cy, rx, ry, fill, ow=5, outline=INK, alpha=255):
        if ow:
            self.ellipse(cx, cy, rx + ow, ry + ow, outline)
        self.ellipse(cx, cy, rx, ry, fill, alpha)

    def o_polygon(self, pts, fill, ow=5, outline=INK, alpha=255):
        self.polygon(pts, fill, alpha)
        if ow:
            self.thick_line(list(pts) + [pts[0]], ow, outline)

    def o_rrect(self, x, y, w, h, r, fill, ow=5, outline=INK):
        pts = []
        for cx, cy, a0 in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0),
                           (x + r, y + h - r, 90), (x + r, y + r, 180)):
            for a in range(a0, a0 + 91, 15):
                pts.append((cx + r * math.cos(math.radians(a)),
                            cy + r * math.sin(math.radians(a))))
        self.o_polygon(pts, fill, ow, outline)

    def blob(self, cx, cy, r, seed=0, outline=True):
        """A puff of cushion fluff: shaded cluster of circles."""
        rng = random.Random(seed)
        parts = [(0, 0, 1.0)]
        for _ in range(6):
            ang = rng.uniform(0, 6.283)
            d = rng.uniform(0.35, 0.75)
            parts.append((math.cos(ang) * d, math.sin(ang) * d * 0.7,
                          rng.uniform(0.45, 0.7)))
        if outline:
            for dx, dy, s in parts:
                self.ellipse(cx + dx * r, cy + dy * r + 3, r * s + 3,
                              r * s * 0.82 + 3, FLUFF_D)
        for dx, dy, s in parts:
            self.ellipse(cx + dx * r, cy + dy * r + r * 0.16, r * s,
                          r * s * 0.82, FLUFF_S)
        for dx, dy, s in parts:
            self.ellipse(cx + dx * r, cy + dy * r - r * 0.08, r * s * 0.92,
                          r * s * 0.74, FLUFF)
        # fibre strokes so it reads as stuffing, not snow
        for k, (dx, dy, s) in enumerate(parts[:4]):
            x0 = cx + dx * r - r * s * 0.35
            y0 = cy + dy * r + (k % 2) * r * 0.12
            self.thick_line([(x0, y0), (x0 + r * s * 0.4, y0 - r * 0.09),
                             (x0 + r * s * 0.75, y0 - r * 0.02)],
                            max(1.6, r * 0.05), (196, 210, 222))

    def downsample(self):
        out = bytearray(W * H * 3)
        for y in range(H):
            for x in range(W):
                i = ((y * SS) * CW + x * SS) * 3
                j = (y * W + x) * 3
                for c in range(3):
                    out[j + c] = (self.px[i + c] + self.px[i + 3 + c] +
                                  self.px[i + CW * 3 + c] +
                                  self.px[i + CW * 3 + 3 + c]) // 4
        return bytes(out)


def draw():
    c = Canvas()
    rng = random.Random(20261215)

    # ---- room ---------------------------------------------------------
    for y in range(0, 660, 4):
        t = y / 660
        col = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                    for i in range(3))
        c.rect(0, y, W, 4, col)
    c.rect(0, 660, W, H - 660, FLOOR)
    for i in range(7):                       # floor planks
        y = 660 + i * 52
        c.thick_line([(0, y), (W, y)], 3, FLOOR_D)
    for x in range(-200, W + 200, 170):      # plank seams, slight perspective
        c.thick_line([(x, 660), (x - 90, H)], 3, FLOOR_D)
    c.thick_line([(0, 660), (W, 660)], 6, INK)

    # crooked picture frame, knocked askew by the blast
    c.o_polygon([(96, 96), (300, 70), (322, 252), (118, 280)], (120, 76, 44), 5)
    c.polygon([(122, 116), (284, 94), (300, 236), (140, 256)], (196, 226, 232))
    c.ellipse(212, 160, 34, 34, (250, 214, 110))          # little sun
    c.polygon([(140, 256), (210, 196), (258, 240), (300, 210), (300, 236)],
              (110, 168, 110))

    # rug
    c.o_ellipse(512, 918, 430, 96, RUG, 5)
    c.ellipse(512, 918, 372, 76, RUG_D)
    c.ellipse(512, 918, 300, 56, RUG)

    # ---- sofa ---------------------------------------------------------
    c.o_rrect(150, 300, 724, 330, 70, SOFA, 6)            # backrest
    c.o_rrect(186, 330, 652, 270, 56, SOFA_D, 0)          # inner back shade
    c.o_rrect(196, 340, 300, 250, 48, SOFA_L, 5)          # left back cushion
    c.o_rrect(528, 340, 300, 250, 48, SOFA_L, 5)          # right back cushion
    for x in (300, 660):                                  # cushion buttons
        for y in (420, 510):
            c.ellipse(x + 46, y, 9, 9, SOFA_D)
    c.o_rrect(120, 560, 784, 190, 46, SOFA, 6)            # seat base
    c.o_rrect(96, 470, 150, 280, 60, SOFA_L, 6)           # left arm
    c.o_rrect(778, 470, 150, 280, 60, SOFA_L, 6)          # right arm
    c.ellipse(171, 486, 66, 34, CUSHION)
    c.ellipse(853, 486, 66, 34, CUSHION)
    for x in (190, 800):                                  # legs
        c.o_polygon([(x, 744), (x + 34, 744), (x + 28, 800), (x + 6, 800)],
                    (96, 60, 36), 4)

    # intact side seat cushions, centre one gone
    c.o_rrect(238, 600, 190, 96, 34, CUSHION, 5)
    c.o_rrect(596, 600, 190, 96, 34, CUSHION, 5)
    c.thick_line([(258, 626), (408, 626)], 4, CUSHION_D)
    c.thick_line([(616, 626), (766, 626)], 4, CUSHION_D)

    # ---- the exploded centre cushion ----------------------------------
    c.o_polygon([(420, 612), (604, 612), (630, 700), (394, 700)], HOLE, 5)
    # torn fabric flaps peeling outward, jagged burst seams
    flaps = [
        [(424, 618), (352, 566), (392, 612), (338, 610), (398, 648),
         (356, 676), (424, 688)],
        [(600, 618), (672, 566), (632, 612), (686, 610), (626, 648),
         (668, 676), (600, 688)],
        [(452, 700), (470, 756), (502, 712), (528, 762), (552, 712),
         (576, 750), (580, 700)],
        [(448, 614), (478, 560), (502, 606), (530, 556), (552, 606),
         (580, 566), (584, 614)],
    ]
    for f in flaps:
        c.o_polygon(f, CUSHION, 5)
        cx = sum(p[0] for p in f) / len(f)
        cy = sum(p[1] for p in f) / len(f)
        c.thick_line([(cx, cy)], 4, CUSHION_D)
    # stuffing erupting from the hole, behind the dog
    for i, (x, y, r) in enumerate([(430, 600, 52), (512, 578, 62),
                                   (594, 600, 52), (466, 626, 46),
                                   (560, 626, 46)]):
        c.blob(x, y, r, seed=100 + i)
    # big torn flaps splayed either side of the dog so the burst cushion
    # reads even with him planted in the middle of it
    c.o_polygon([(420, 640), (318, 588), (352, 652), (300, 650), (360, 706),
                 (322, 744), (428, 724)], CUSHION, 6)
    c.o_polygon([(604, 640), (706, 588), (672, 652), (724, 650), (664, 706),
                 (702, 744), (596, 724)], CUSHION, 6)
    c.thick_line([(408, 664), (348, 652)], 5, CUSHION_D)
    c.thick_line([(616, 664), (676, 652)], 5, CUSHION_D)
    # ripped cushion cover draped over the left arm like a shed skin
    c.o_polygon([(128, 520), (216, 508), (230, 640), (196, 606),
                 (172, 668), (148, 612), (118, 648)], CUSHION_D, 5)
    c.blob(176, 540, 30, seed=88)
    # exposed springs bouncing out of the wreckage
    for sx, sy in ((356, 596), (668, 596)):
        pts = []
        for i in range(25):
            t = i / 24
            pts.append((sx + 26 * math.sin(t * 18.85) * (1 - t * 0.4),
                        sy - t * 92))
        c.thick_line(pts, 6, (120, 128, 138))
        c.blob(sx, sy - 100, 22, seed=sx)

    # ---- the dog, dead centre, sitting proudly ------------------------
    # haunches
    c.o_ellipse(404, 690, 96, 78, GOLD_D, 6)
    c.o_ellipse(620, 690, 96, 78, GOLD_D, 6)
    # tail curled along the seat front, thumping with total innocence
    tail = [(636, 722), (728, 748), (806, 736), (848, 692)]
    c.thick_line(tail, 56, INK)
    c.thick_line(tail, 45, GOLD)
    c.thick_line([(712, 742), (792, 730), (838, 696)], 6, GOLD_D)
    for r in (34, 56):                                    # wag arcs
        pts = [(856 + r * math.cos(math.radians(a)),
                676 + r * math.sin(math.radians(a)) * 0.8)
               for a in range(-64, 36, 10)]
        c.thick_line(pts, 6, INK)
    # torn cushion flaps splayed in front of the seat, pale lining showing
    c.o_polygon([(424, 656), (330, 606), (356, 668), (296, 668), (356, 720),
                 (318, 760), (430, 736)], (172, 218, 220), 6)
    c.o_polygon([(600, 656), (694, 606), (668, 668), (728, 668), (668, 720),
                 (706, 760), (594, 736)], (172, 218, 220), 6)
    c.thick_line([(410, 688), (344, 676)], 5, CUSHION_D)
    c.thick_line([(614, 688), (680, 676)], 5, CUSHION_D)
    # stuffing still erupting behind his shoulders
    c.blob(372, 548, 44, seed=501)
    c.blob(652, 548, 44, seed=502)
    # body / chest
    c.o_polygon([(512, 430), (612, 500), (636, 660), (600, 736),
                 (424, 736), (388, 660), (412, 500)], GOLD, 6)
    c.ellipse(512, 620, 96, 128, GOLD_L)                  # chest light
    # chest ruff: scalloped cream bib
    c.o_ellipse(512, 576, 82, 104, CREAM, 4)
    for i in range(7):
        a = math.radians(215 - i * 25)
        c.ellipse(512 + 78 * math.cos(a), 576 + 100 * math.sin(a), 24, 24,
                  CREAM)
    c.thick_line([(512, 520), (506, 580), (514, 640)], 4, GOLD_L)
    # front legs, straight and formal
    for x in (452, 548):
        c.o_rrect(x, 610, 52, 140, 24, GOLD, 6)
        c.ellipse(x + 26, 660, 15, 52, GOLD_L)
    # paws: left on the seat, right resting on a pile of evidence
    c.blob(606, 764, 58, seed=77)
    c.o_ellipse(478, 756, 46, 26, GOLD_L, 6)
    c.o_ellipse(584, 748, 46, 26, GOLD_L, 6)
    for x in (462, 478, 494, 568, 584, 600):
        c.thick_line([(x, 738), (x, 756)], 4, INK)

    # ears first, floppy and unbothered
    c.o_polygon([(424, 300), (356, 330), (348, 470), (396, 540),
                 (452, 500), (458, 380)], EAR, 6)
    c.o_polygon([(600, 300), (668, 330), (676, 470), (628, 540),
                 (572, 500), (566, 380)], EAR, 6)
    c.thick_line([(404, 360), (392, 470)], 5, GOLD_D)
    c.thick_line([(620, 360), (632, 470)], 5, GOLD_D)

    # head
    c.o_ellipse(512, 400, 128, 118, GOLD, 6)
    c.ellipse(512, 352, 104, 74, GOLD_L)                  # forehead light
    c.ellipse(430, 452, 44, 40, GOLD_L)                   # cheeks
    c.ellipse(594, 452, 44, 40, GOLD_L)
    # a tuft of fluff stuck on his head: the smoking gun he ignores
    c.blob(512, 272, 34, seed=55)
    # muzzle
    c.o_ellipse(512, 472, 72, 54, CREAM, 5)
    c.o_ellipse(512, 446, 34, 25, NOSE, 4)
    c.ellipse(500, 438, 11, 7, (120, 110, 110))           # nose shine
    # mouth: flat, unbothered, one corner curled in a smirk
    c.thick_line([(512, 470), (512, 490)], 5, INK)
    c.thick_line([(512, 490), (482, 496), (468, 490)], 5, INK)
    c.thick_line([(512, 490), (544, 494), (562, 478)], 5, INK)
    # eyes: half-lidded serenity, pupils slid sideways in denial
    for cx in (456, 568):
        c.o_ellipse(cx, 394, 28, 30, (255, 255, 255), 5)
        c.ellipse(cx - 12, 400, 13, 15, (46, 32, 24))
        c.ellipse(cx - 16, 392, 4.5, 5.5, (255, 255, 255))
        # heavy lid drooping over the top third: utterly unbothered
        lid = [(cx - 29, 386), (cx - 14, 374), (cx + 14, 374), (cx + 29, 386),
               (cx + 14, 390), (cx - 14, 390)]
        c.polygon(lid, GOLD)
        c.thick_line([(cx - 29, 387), (cx - 14, 391), (cx + 14, 391),
                      (cx + 29, 387)], 6, INK)
    # brows floated high and flat: who, me?
    c.thick_line([(426, 330), (456, 320), (486, 328)], 8, EAR)
    c.thick_line([(538, 328), (568, 320), (598, 330)], 8, EAR)
    # blush of pure innocence
    c.ellipse(414, 452, 24, 14, PINK, alpha=120)
    c.ellipse(610, 452, 24, 14, PINK, alpha=120)

    # ---- fluff everywhere ----------------------------------------------
    # drifts across seat, arms and floor
    drifts = [(300, 700, 44), (724, 700, 44), (196, 560, 36), (902, 770, 30),
              (330, 640, 34), (694, 640, 34), (512, 716, 40),
              (240, 820, 56), (420, 856, 64), (620, 862, 60), (800, 824, 54),
              (140, 900, 48), (900, 906, 50), (512, 928, 58),
              (330, 790, 40), (700, 792, 42)]
    for i, (x, y, r) in enumerate(drifts):
        c.blob(x, y, r, seed=200 + i)
    # still falling through the air
    for i in range(26):
        x = rng.uniform(70, 954)
        y = rng.uniform(120, 620)
        if 360 < x < 664 and 240 < y < 560:      # keep the face clear
            continue
        c.blob(x, y, rng.uniform(13, 30), seed=300 + i)
    # a few feathers of stuffing on the rug, paw-print trail of fluff
    for i, (x, y) in enumerate([(430, 820), (478, 848), (528, 876),
                                (584, 902)]):
        c.blob(x, y, 20, seed=400 + i)

    return c.downsample()


def write_png(path, rgb):
    raw = b"".join(b"\x00" + rgb[y * W * 3:(y + 1) * W * 3]
                   for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(raw, 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out_dir = "/output" if os.path.isdir("/output") else "output"
    os.makedirs(out_dir, exist_ok=True)
    for name in os.listdir(out_dir):          # clean contents, keep folder
        p = os.path.join(out_dir, name)
        if os.path.isfile(p):
            os.remove(p)
    n = write_png(os.path.join(out_dir, "entry.png"), draw())
    assert n <= 1048576, n


if __name__ == "__main__":
    main()
