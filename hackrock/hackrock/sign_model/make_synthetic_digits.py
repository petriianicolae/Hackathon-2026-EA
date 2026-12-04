"""
Makes extra digit images from computer fonts, so the digit net doesn't only
know the 3 printed signs we have. Output: dataset_digits/synthetic/<2|3|4|X>/
X = "not one of our digits": other digits, pieces of ring, blobs. It lets the
net say "I don't know" instead of guessing.

The images are already saved in the folder, you only need to run this again
if you want more (needs some .ttf fonts, set FONT_DIRS).

  python make_synthetic_digits.py --per-class 400
"""

import argparse
import glob
import os
import random

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import preprocessing as P

FONT_DIRS = ["/usr/share/fonts/truetype", "C:/Windows/Fonts"]
# plain sans fonts look like the signs, a few others for variety
PREFER = ["DejaVuSans", "LiberationSans", "Roboto", "OpenSans", "FreeSans", "Carlito", "Montserrat",
          "SourceSans3", "DMSans", "FiraSans", "Poppins", "arial", "segoeui", "calibri", "verdana", "tahoma"]


def find_fonts():
    fonts = []
    for d in FONT_DIRS:
        for f in glob.glob(os.path.join(d, "**", "*.ttf"), recursive=True):
            name = os.path.basename(f)
            if any(name.lower().startswith(p.lower()) for p in PREFER) and "Mono" not in name:
                fonts.append(f)
    return sorted(set(fonts))


def render(ch, font_path, rng):
    img = Image.new("L", (160, 160), 0)
    try:
        font = ImageFont.truetype(font_path, rng.randint(80, 110))
        if hasattr(font, "set_variation_by_axes"):      # variable fonts: random weight
            try:
                axes = font.get_variation_axes()
                font.set_variation_by_axes([rng.uniform(a["minimum"], a["maximum"]) for a in axes])
            except Exception:
                pass
    except OSError:
        return None
    ImageDraw.Draw(img).text((40, 10), ch, fill=255, font=font)
    return np.array(img)


def distort(a, rng):
    """Rotation, shear, stroke width, blur, broken pixels - like a real photo."""
    h, w = a.shape
    M = cv2.getRotationMatrix2D((w / 2, h / 2), rng.uniform(-14, 14), 1.0)
    M[0, 1] += rng.uniform(-0.2, 0.2)
    a = cv2.warpAffine(a, M, (w, h))
    a = cv2.resize(a, None, fx=rng.uniform(0.8, 1.2), fy=1.0)
    k = rng.choice([0, 0, 1, 2, -1, -2])
    if k > 0:
        a = cv2.dilate(a, np.ones((k * 3, k * 3), np.uint8))
    elif k < 0:
        a = cv2.erode(a, np.ones((-k * 3, -k * 3), np.uint8))
    a = cv2.GaussianBlur(a, (0, 0), rng.uniform(0.5, 4.0))
    a = a.astype(np.float32) + np.random.normal(0, rng.uniform(0, 40), a.shape)
    return ((a > rng.uniform(90, 150)) * 255).astype(np.uint8)


def junk(rng):
    """Not-a-digit: ring arcs, blobs, lines."""
    a = np.zeros((160, 160), np.uint8)
    for _ in range(rng.randint(1, 3)):
        t = rng.random()
        if t < 0.5:
            c = (rng.randint(20, 140), rng.randint(20, 140))
            r = rng.randint(30, 90)
            s = rng.randint(0, 360)
            cv2.ellipse(a, c, (r, r), 0, s, s + rng.randint(30, 150), 255, rng.randint(6, 18))
        elif t < 0.8:
            cv2.circle(a, (rng.randint(30, 130), rng.randint(30, 130)), rng.randint(8, 35), 255, -1)
        else:
            cv2.line(a, (rng.randint(0, 160), rng.randint(0, 160)), (rng.randint(0, 160), rng.randint(0, 160)),
                     255, rng.randint(6, 16))
    return a


def to_digit(a):
    # drop noise specks, otherwise they stretch the box and the digit ends up tiny
    n, lab, st, _ = cv2.connectedComponentsWithStats(a)
    if n < 2:
        return None
    big = st[1:, cv2.CC_STAT_AREA].max()
    a = np.isin(lab, [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] >= 0.1 * big]).astype(np.uint8) * 255
    ys, xs = np.nonzero(a)
    if len(xs) < 30:
        return None
    return P.normalise_digit(a[ys.min():ys.max() + 1, xs.min():xs.max() + 1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-class", type=int, default=400)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                  "dataset_digits", "synthetic"))
    ap.add_argument("--seed", type=int, default=3)
    args = ap.parse_args()
    rng = random.Random(args.seed)
    np.random.seed(args.seed)
    fonts = find_fonts()
    print(f"{len(fonts)} fonts")

    for cls in ["2", "3", "4", "X"]:
        d = os.path.join(args.out, cls)
        os.makedirs(d, exist_ok=True)
        n = 0
        while n < args.per_class:
            if cls == "X":
                a = junk(rng) if rng.random() < 0.5 else render(rng.choice("0156789"), rng.choice(fonts), rng)
            else:
                a = render(cls, rng.choice(fonts), rng)
            if a is None:
                continue
            dimg = to_digit(distort(a, rng))
            if dimg is None:
                continue
            cv2.imwrite(os.path.join(d, f"syn_{n:04d}.png"), (dimg * 255).astype(np.uint8))
            n += 1
        print(f"  {cls}: {n}")


if __name__ == "__main__":
    main()
