#!/usr/bin/env python3
"""Entry for Cutest Kitten Picture Showdown (u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115).

Deterministically draws one adorable kitten with a dependency-free software
rasterizer and writes it to /output/entry.png as a 1024x1024 PNG (<= 1 MiB).
The scene: a big-eyed kitten on a pink cushion batting a ball of blue yarn.
No randomness, no network, no clock, no third-party packages (the grader's
python3.13 image ships no Pillow): two runs are byte-identical.
"""
import math
import os
import struct
import zlib

W = H = 1024

CREAM = (253, 243, 227)
CREAM_LO = (251, 233, 210)
GLOW = (255, 248, 236)
RUG_DARK = (215, 139, 160)
RUG = (232, 163, 180)
RUG_IN = (215, 139, 160)
RUG_TOP = (232, 163, 180)
BODY = (245, 216, 176)
BODY_DARK = (236, 201, 157)
STRIPE = (217, 168, 111)
EAR_IN = (242, 184, 189)
EYE = (95, 158, 143)
EYE_DARK = (63, 111, 99)
PUPIL = (46, 61, 56)
WHITE = (255, 255, 255)
NOSE = (231, 144, 156)
MOUTH = (168, 115, 90)
BLUSH = (246, 184, 178)
WHISKER = (201, 165, 120)
PAW = (253, 241, 220)
YARN = (167, 196, 226)
YARN_DARK = (138, 169, 203)


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)

    def _runs(self, col):
        return bytes(col) * self.w

    def row_fill(self, y, x0, x1, col):
        y = int(y)
        if y < 0 or y >= self.h:
            return
        x0 = max(0, int(x0))
        x1 = min(self.w, int(x1) + 1)
        if x1 <= x0:
            return
        i = (y * self.w + x0) * 3
        self.buf[i:i + (x1 - x0) * 3] = bytes(col) * (x1 - x0)

    def ellipse(self, cx, cy, rx, ry, col):
        y0 = int(cy - ry)
        y1 = int(cy + ry)
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            t = (y + 0.5 - cy) / ry
            if abs(t) >= 1.0:
                continue
            dx = rx * math.sqrt(1.0 - t * t)
            self.row_fill(y, cx - dx, cx + dx, col)

    def disc(self, x, y, r, col):
        self.ellipse(x, y, r, r, col)

    def poly(self, pts, col):
        ys = [p[1] for p in pts]
        for y in range(max(0, int(min(ys))), min(self.h, int(max(ys)) + 1)):
            yc = y + 0.5
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= yc < y1) or (y1 <= yc < y0):
                    xs.append(x0 + (yc - y0) * (x1 - x0) / (y1 - y0))
            if len(xs) >= 2:
                xs.sort()
                self.row_fill(y, xs[0], xs[-1], col)

    def line(self, x0, y0, x1, y1, w, col):
        dist = math.hypot(x1 - x0, y1 - y0)
        steps = max(2, int(dist))
        r = w / 2.0
        for i in range(steps + 1):
            t = i / steps
            self.disc(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, col)

    def arc(self, cx, cy, rx, ry, a0, a1, w, col):
        steps = max(8, int(abs(a1 - a0) * max(rx, ry) * math.pi / 180.0))
        r = w / 2.0
        for i in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * i / steps)
            self.disc(cx + rx * math.cos(a), cy + ry * math.sin(a), r, col)

    def png(self):
        raw = bytearray()
        for y in range(self.h):
            raw.append(0)
            raw += self.buf[y * self.w * 3:(y + 1) * self.w * 3]
        comp = zlib.compress(bytes(raw), 9)
        out = bytearray(b"\x89PNG\r\n\x1a\n")

        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data
                    + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

        out += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
        out += chunk(b"IDAT", comp)
        out += chunk(b"IEND", b"")
        return bytes(out)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def main() -> None:
    img = Canvas(W, H)
    cx = W / 2.0

    # warm vertical wash for depth
    for y in range(H):
        img.row_fill(y, 0, W, lerp(CREAM, CREAM_LO, y / H))

    # soft glow behind the kitten
    img.ellipse(cx, 350, 490, 470, GLOW)

    # round cushion the kitten sits on
    img.ellipse(cx, 797, 380, 152, RUG_IN)
    img.ellipse(cx, 775, 350, 145, RUG)
    img.ellipse(cx, 755, 280, 105, RUG_IN)
    img.ellipse(cx, 737, 270, 93, RUG_TOP)

    # tail tip peeking out beside the body onto the cushion
    img.ellipse(cx + 300, 715, 55, 40, BODY)

    # hind body (pear-shaped, sitting)
    img.ellipse(cx, 675, 215, 185, BODY_DARK)
    img.ellipse(cx, 675, 200, 175, BODY)

    # front paws planted between the haunches
    for k in (-90, 90):
        img.ellipse(cx + k, 825, 47, 35, PAW)
        for tpx in (-21, 0, 21):
            img.disc(cx + k + tpx, 838, 8, BODY_DARK)

    # head (big and round for baby proportions)
    img.ellipse(cx, 495, 280, 285, BODY)

    # ears
    img.poly([(cx - 270, 350), (cx - 150, 190), (cx - 70, 380)], BODY)
    img.poly([(cx + 70, 380), (cx + 150, 190), (cx + 270, 350)], BODY)
    img.poly([(cx - 235, 345), (cx - 152, 230), (cx - 102, 370)], EAR_IN)
    img.poly([(cx + 102, 370), (cx + 152, 230), (cx + 235, 345)], EAR_IN)
    # head-top fur tufts
    for k in (-35, 0, 35):
        img.poly([(cx + k - 22, 235), (cx + k, 180), (cx + k + 22, 235)], BODY)

    # tabby stripes on the forehead and temples
    for x0, x1, y0, y1 in ((-45, -15, 280, 320), (15, 45, 280, 320),
                           (-95, -55, 300, 330), (55, 95, 300, 330)):
        img.poly([(cx + x0, y1), (cx + (x0 + x1) / 2, y0), (cx + x1, y1)], STRIPE)
    for sgn in (-1, 1):
        for i in range(2):
            dy = i * 23
            img.poly([(cx + sgn * 270 + sgn * i * 6, 440 + dy),
                      (cx + sgn * 300, 455 + dy),
                      (cx + sgn * 270 + sgn * i * 6, 470 + dy)], STRIPE)

    # eyes: huge, glossy
    for sgn in (-1, 1):
        ex = cx + sgn * 132 - 20
        img.ellipse(ex, 535, 85, 85, EYE_DARK)
        img.ellipse(ex, 535, 75, 75, EYE)
        img.ellipse(ex, 542, 47, 49, PUPIL)
        img.ellipse(ex - 35, 508, 20, 20, WHITE)
        img.disc(ex + 25, 565, 13, WHITE)
        img.arc(ex, 525, 85, 85, 200, 340, 7, MOUTH)
        for lx in (-70, -45, -20):
            img.line(ex + lx, 465, ex + lx - 15, 445, 6, MOUTH)

    # muzzle: blush on the cheeks, nose, mouth, chin fluff
    for sgn in (-1, 1):
        img.ellipse(cx + sgn * 165, 633, 60, 33, BLUSH)
    img.ellipse(cx, 690, 65, 40, PAW)
    img.poly([(cx - 26, 665), (cx + 26, 665), (cx, 700)], NOSE)
    img.arc(cx - 15, 700, 15, 15, 0, 180, 6, MOUTH)
    img.arc(cx + 15, 700, 15, 15, 0, 180, 6, MOUTH)
    for k in (-35, 0, 35):
        img.disc(cx + k, 752, 9, PAW)

    # whiskers
    for sgn in (-1, 1):
        for dy in (-13, 6, 25):
            img.line(cx + sgn * 70, 685 + dy, cx + sgn * 310, 655 + dy * 2, 4, WHISKER)

    # one playful front paw raised beside the body, batting the yarn ball
    img.ellipse(cx + 320, 735, 65, 55, PAW)
    for tpx in (290, 320, 350):
        img.disc(cx + tpx, 760, 10, BODY_DARK)

    # yarn ball on the cushion, mid-pull
    img.ellipse(230, 810, 110, 110, YARN)
    for off in (-140, -60, 20, 100):
        img.arc(230, 810, 110, 110, off, off + 120, 8, YARN_DARK)
    img.arc(430, 1010, 210, 150, 190, 330, 7, YARN_DARK)

    data = img.png()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    path = os.path.join(out_dir, "entry.png")
    os.makedirs(out_dir, exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)
    print(f"wrote {path} {len(data)} bytes")


if __name__ == "__main__":
    main()
