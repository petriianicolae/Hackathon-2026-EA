"""
Builds the training set from the photos.

For every labelled photo: find the signs, warp them to 96x96, keep only the white
symbol. Roundabouts also get their digit cut out (28x28, MNIST style).
Split by photo into train / val / test (70 / 15 / 15, per class) and save:
  dataset/<split>/<CLASS>/<name>.png           colour crop of the sign
  dataset_filtered/<split>/<CLASS>/<name>.png  only the white symbol (what the sign net sees)
  dataset_digits/<split>/<2|3|4>/<name>.png    the digit (what the digit net sees)
  dataset/labels.csv                           which photo every sample comes from
NONE = things that are not a sign (doors, walls, floor) so the net can say "nothing".

Labels are in labels.json, by photo file name:
  "photo.jpg": "FUEL"                  -> the biggest sign in the photo
  "photo.jpg": ["R3", "R4", "NONE"]    -> one label per sign, biggest first (null = skip)
  R2 / R3 / R4 = roundabout with that digit.
To add photos: put them in the folder, add them to labels.json, run this again.

Usage:  python build_dataset.py --photos <folder with the photos>
"""

import argparse
import csv
import json
import os
import random
import shutil

import cv2
import numpy as np

import preprocessing as P

CLASSES = ["TURN_LEFT", "TURN_RIGHT", "ROUNDABOUT", "LIGHTNING", "FUEL", "NONE"]
DIGITS = ["2", "3", "4"]
HERE = os.path.dirname(os.path.abspath(__file__))


def force_mask(crop):
    """Like P.white_symbol but without the checks, for NONE patches."""
    red = cv2.GaussianBlur(crop[:, :, 2], (3, 3), 0)
    thr, _ = cv2.threshold(red[P.DISC].reshape(-1, 1), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return ((red > thr) & P.DISC).astype(np.uint8) * 255


def load_photo(path):
    img = cv2.imread(path)
    if img is None:
        return None
    # work at ~800 px like the car camera, phone photos are 4000 px
    s = 800 / max(img.shape[:2])
    if s < 1:
        img = cv2.resize(img, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--photos", required=True)
    ap.add_argument("--labels", default=os.path.join(HERE, "labels.json"))
    ap.add_argument("--out", default=HERE)
    ap.add_argument("--none-patches", type=int, default=120)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    rng = random.Random(args.seed)
    cfg = json.load(open(args.labels))

    groups = {}   # photo -> list of samples, a photo goes to one split as a whole
    for fname, lab in cfg["labels"].items():
        img = load_photo(os.path.join(args.photos, fname))
        if img is None:
            print(f"  missing: {fname}")
            continue
        labs = lab if isinstance(lab, list) else [lab]
        signs = P.find_signs(img)
        stem = os.path.splitext(fname)[0].replace(" ", "_")
        for k, (e, fine) in enumerate(zip(signs, labs)):
            if fine is None:
                continue
            crop = P.warp_sign(img, e)
            mask = P.white_symbol(crop)
            if mask is None:
                mask = force_mask(crop)
            cls = "ROUNDABOUT" if fine.startswith("R") else fine
            digit = fine[1] if fine.startswith("R") else None
            dimg = P.digit_image(crop) if digit else None
            groups.setdefault(fname, []).append((f"{stem}_{k}", cls, digit, crop, mask, dimg, fname))
        if not signs:
            print(f"  {fname}: no sign found, skipped")

    # random round patches of the empty room -> NONE
    bg = cfg["background"]
    per = max(1, args.none_patches // max(1, len(bg)) + 1)
    for fname in bg:
        img = load_photo(os.path.join(args.photos, fname))
        if img is None:
            continue
        h, w = img.shape[:2]
        stem = os.path.splitext(fname)[0].replace(" ", "_")
        for k in range(per):
            rad = rng.randint(20, min(h, w) // 3)
            cx, cy = rng.randint(rad, w - rad), rng.randint(rad, h - rad)
            crop = P.warp_sign(img, ((cx, cy), (2 * rad, 2 * rad * rng.uniform(0.6, 1.0)), rng.uniform(0, 180)))
            groups.setdefault(fname, []).append((f"{stem}_bg{k}", "NONE", None, crop, force_mask(crop), None, fname))

    # split per class (roundabouts per digit) so every class is in every split
    def key(g):
        s = groups[g][0]
        return s[1] + (s[2] or "")
    by_key = {}
    for g in groups:
        by_key.setdefault(key(g), []).append(g)

    for root in ("dataset", "dataset_filtered"):
        shutil.rmtree(os.path.join(args.out, root), ignore_errors=True)
    for split in ("train", "val", "test"):
        shutil.rmtree(os.path.join(args.out, "dataset_digits", split), ignore_errors=True)

    rows = []
    for k in sorted(by_key):
        photos = sorted(by_key[k])
        rng.shuffle(photos)
        n = len(photos)
        n_test = max(1, round(0.15 * n))
        n_val = max(1, round(0.15 * n))
        count = {"train": 0, "val": 0, "test": 0}
        for j, g in enumerate(photos):
            split = "test" if j < n_test else "val" if j < n_test + n_val else "train"
            for name, cls, digit, crop, mask, dimg, src in groups[g]:
                for root, im in (("dataset", crop), ("dataset_filtered", mask)):
                    d = os.path.join(args.out, root, split, cls)
                    os.makedirs(d, exist_ok=True)
                    cv2.imwrite(os.path.join(d, name + ".png"), im)
                if dimg is not None:
                    d = os.path.join(args.out, "dataset_digits", split, digit)
                    os.makedirs(d, exist_ok=True)
                    cv2.imwrite(os.path.join(d, name + ".png"), (dimg * 255).astype(np.uint8))
                rows.append((split, cls, digit or "", name, src))
                count[split] += 1
        print(f"{k:14s} photos {n:3d}  samples train {count['train']:3d}  val {count['val']:3d}  test {count['test']:3d}")

    with open(os.path.join(args.out, "dataset", "labels.csv"), "w", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow(["split", "class", "digit", "sample", "source_photo"])
        wr.writerows(sorted(rows))


if __name__ == "__main__":
    main()
