#!/usr/bin/env python3
"""Entry for Cutest Kitten Picture Showdown (u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115).

Deterministically draws one adorable kitten with Pillow and writes it to
/output/entry.png as a 1024x1024 PNG (<= 1 MiB). Everything is drawn on a
2048x2048 supersample canvas and downscaled with LANCZOS for soft edges.
No randomness, no network, no wall-clock: two runs are byte-identical.
"""
from pathlib import Path

from PIL import Image, ImageDraw

SIZE = 2048
OUT = 1024

CREAM = "#fdf3e3"
GLOW = "#fff8ec"
RUG = "#f3d9c2"
RUG2 = "#efcdb1"
BODY = "#f5d8b0"
BODY_DARK = "#ecc99d"
STRIPE = "#d9a86f"
EAR_IN = "#f2b8bd"
EYE = "#5f9e8f"
EYE_DARK = "#3f6f63"
EYE_SHINE = "#ffffff"
NOSE = "#e7909c"
MOUTH = "#a8735a"
BLUSH = "#f6b8b2"
WHISKER = "#c9a578"
CUSHION = "#e8a3b4"
CUSHION_DARK = "#d78ba0"
YARN = "#a7c4e2"
YARN_DARK = "#8aa9cb"
PAW = "#fdf1dc"


def ellipse(d, box, fill=None, outline=None, width=1):
    d.ellipse(box, fill=fill, outline=outline, width=width)


def rounded(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def polygon(d, pts, fill=None):
    d.polygon(pts, fill=fill)


def main() -> None:
    img = Image.new("RGB", (SIZE, SIZE), CREAM)
    d = ImageDraw.Draw(img)
    cx = SIZE // 2

    # warm vertical wash for depth
    for y in range(SIZE):
        t = y / SIZE
        col = Image.blend(Image.new("RGB", (1, 1), CREAM), Image.new("RGB", (1, 1), "#fbe9d2"), t)
        d.line([(0, y), (SIZE, y)], fill=col.getpixel((0, 0)))

    # soft glow behind the kitten
    for r, a in ((980, GLOW), (760, GLOW)):
        ellipse(d, [cx - r, 700 - r, cx + r, 700 + r], fill=GLOW)

    # round cushion the kitten sits on
    ellipse(d, [cx - 760, 1290, cx + 760, 1900], fill=CUSHION_DARK)
    ellipse(d, [cx - 700, 1260, cx + 700, 1840], fill=CUSHION)
    ellipse(d, [cx - 560, 1300, cx + 560, 1720], fill=CUSHION_DARK)
    ellipse(d, [cx - 540, 1290, cx + 540, 1660], fill=CUSHION)

    # tail curled around the cushion edge
    for w, col in ((70, BODY_DARK), (54, BODY)):
        d.arc([cx + 380, 1300, cx + 900, 1780], start=300, end=90, fill=col, width=w)
    # tail tip fluff
    ellipse(d, [cx + 790, 1430, cx + 910, 1550], fill=BODY)

    # hind body (pear-shaped, sitting)
    ellipse(d, [cx - 430, 980, cx + 430, 1720], fill=BODY_DARK)
    ellipse(d, [cx - 400, 1000, cx + 400, 1700], fill=BODY)

    # front paws planted between the haunches
    for k in (-180, 180):
        ellipse(d, [cx + k - 95, 1580, cx + k + 95, 1720], fill=PAW)
        for tpx in (k - 42, k, k + 42):
            ellipse(d, [cx + tpx - 16, 1660, cx + tpx + 16, 1694], fill=BODY_DARK)

    # head (big and round for baby proportions)
    ellipse(d, [cx - 560, 420, cx + 560, 1560], fill=BODY)

    # ears
    polygon(d, [(cx - 540, 700), (cx - 300, 380), (cx - 140, 760)], fill=BODY)
    polygon(d, [(cx + 140, 760), (cx + 300, 380), (cx + 540, 700)], fill=BODY)
    polygon(d, [(cx - 470, 690), (cx - 305, 460), (cx - 205, 740)], fill=EAR_IN)
    polygon(d, [(cx + 205, 740), (cx + 305, 460), (cx + 470, 690)], fill=EAR_IN)
    # head-top fur tufts
    for k in (-70, 0, 70):
        polygon(d, [(cx + k - 45, 470), (cx + k, 360), (cx + k + 45, 470)], fill=BODY)

    # tabby stripes on the forehead and cheeks
    for k, (x0, x1, y0, y1) in enumerate(
        [(-90, -30, 560, 640), (30, 90, 560, 640), (-190, -110, 600, 660), (110, 190, 600, 660)]
    ):
        polygon(d, [(cx + x0, y1), (cx + (x0 + x1) // 2, y0), (cx + x1, y1)], fill=STRIPE)
    for sgn in (-1, 1):
        for i, dy in enumerate((0, 46)):
            polygon(
                d,
                [(cx + sgn * 540 + sgn * i * 12, 880 + dy), (cx + sgn * 600, 910 + dy), (cx + sgn * 540 + sgn * i * 12, 940 + dy)],
                fill=STRIPE,
            )

    # eyes: huge, glossy, looking slightly up-left toward the yarn
    for sgn in (-1, 1):
        ex = cx + sgn * 265 - 40
        ellipse(d, [ex - 170, 900, ex + 170, 1240], fill=EYE_DARK)
        ellipse(d, [ex - 150, 920, ex + 150, 1220], fill=EYE)
        ellipse(d, [ex - 95, 975, ex + 95, 1170], fill="#2e3d38")
        # double shine
        ellipse(d, [ex - 110, 950, ex - 30, 1030], fill=EYE_SHINE)
        ellipse(d, [ex + 20, 1090, ex + 70, 1140], fill=EYE_SHINE)
        # upper lid line + lashes
        d.arc([ex - 170, 880, ex + 170, 1220], start=200, end=340, fill=MOUTH, width=14)
        for lx in (-140, -90, -40):
            d.line([(ex + lx, 930), (ex + lx - 30, 890)], fill=MOUTH, width=12)

    # muzzle: blush on the cheeks, nose, mouth, chin fluff
    for sgn in (-1, 1):
        ellipse(d, [cx + sgn * 330 - 120, 1200, cx + sgn * 330 + 120, 1330], fill=BLUSH)
    ellipse(d, [cx - 130, 1300, cx + 130, 1460], fill=PAW)
    polygon(d, [(cx - 52, 1330), (cx + 52, 1330), (cx, 1400)], fill=NOSE)
    d.arc([cx - 60, 1390, cx, 1450], start=0, end=180, fill=MOUTH, width=12)
    d.arc([cx, 1390, cx + 60, 1450], start=0, end=180, fill=MOUTH, width=12)
    # chin fluff knots below the muzzle (tiny fur accents)
    for k in (-70, 0, 70):
        ellipse(d, [cx + k - 18, 1470, cx + k + 18, 1506], fill=PAW)

    # whiskers
    for sgn in (-1, 1):
        for dy in (-26, 12, 50):
            d.line(
                [(cx + sgn * 140, 1370 + dy), (cx + sgn * 620, 1310 + dy * 2)],
                fill=WHISKER,
                width=8,
            )

    # one playful front paw raised beside the body, batting the yarn ball
    ellipse(d, [cx + 640, 1360, cx + 900, 1580], fill=PAW)
    for tpx in (710, 770, 830):
        ellipse(d, [cx + tpx - 20, 1480, cx + tpx + 20, 1520], fill=BODY_DARK)

    # yarn ball on the cushion, mid-pull
    ellipse(d, [cx - 980, 1400, cx - 540, 1840], fill=YARN)
    for off in (-140, -60, 20, 100):
        d.arc([cx - 980, 1400, cx - 540, 1840], start=off, end=off + 120, fill=YARN_DARK, width=16)
    # loose strand from the ball to the raised paw
    d.arc([cx - 200, 1600, cx + 780, 2160], start=195, end=335, fill=YARN_DARK, width=14)

    # downscale for smooth edges
    out = img.resize((OUT, OUT), Image.LANCZOS)
    out_path = Path("/output/entry.png")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out.save(out_path, format="PNG", optimize=True)
    print(f"wrote {out_path} {out_path.stat().st_size} bytes")


if __name__ == "__main__":
    main()
