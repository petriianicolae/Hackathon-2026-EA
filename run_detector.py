"""
Quick test of the whole chain (preprocessing + network + traffic light).

  python run_detector.py --images ../antrenare_model_ai_ghidaj/*.jpg   -> writes annotated copies to results/
  python run_detector.py --camera                                       -> on the Pi, prints what it sees
  python run_detector.py --camera --save pi_frames                      -> also saves a frame every 0.5 s
                                                                           (copy them to the photos folder to train on them)
"""

import argparse
import glob
import os
import time

import cv2
import numpy as np

import preprocessing as P
from sign_classifier import SignReader

MIN_CONF = 0.85


def analyse(model, img):
    """Same as the car: find the discs on an 800 px copy, read them from the full image.
    Returns (small image, found, light); found = (ellipse on the small image, mask, name, prob)."""
    small, _, items = P.scan(img, 800)
    found = []
    for it in items:
        if "crop" in it:
            name, prob = model.read(it["crop"], it["mask"], it["feat"])
            found.append((it["ellipse"], it["mask"], name, prob))
    return small, found, P.detect_light(small)


def draw(img, found, light):
    out = img.copy()
    for ellipse, mask, name, prob in found:
        ok = prob >= MIN_CONF and name != "NONE" and not name.endswith("?")
        col = (0, 255, 0) if ok else (0, 0, 255)
        cv2.ellipse(out, ellipse, col, 2)
        (cx, cy), _, _ = ellipse
        cv2.putText(out, f"{name} {prob:.2f}", (int(cx) - 60, int(cy) - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, col, 2)
        # small preview of what the network saw, top-left
        out[0:96, 0:96] = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
    if light:
        cv2.putText(out, f"LIGHT {light}", (10, out.shape[0] - 15), cv2.FONT_HERSHEY_SIMPLEX, 1.0,
                    {"RED": (0, 0, 255), "YELLOW": (0, 220, 255), "GREEN": (0, 200, 0)}[light], 3)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--images", nargs="+")
    ap.add_argument("--camera", action="store_true")
    ap.add_argument("--out", default="results")
    ap.add_argument("--save", help="with --camera: folder to save frames in (one every 0.5 s)")
    ap.add_argument("--no-flip", action="store_true",
                    help="camera mounted the right way up (default: upside down -> turned 180)")
    ap.add_argument("--models", default=os.path.dirname(os.path.abspath(__file__)),
                    help="folder with sign_model_weights.npz and digit_model_weights.npz")
    args = ap.parse_args()
    model = SignReader(args.models)

    if args.images:
        os.makedirs(args.out, exist_ok=True)
        paths = sorted(p for pat in args.images for p in glob.glob(pat))
        for p in paths:
            img = cv2.imread(p)
            if img is None:
                continue
            # big phone photos are scaled to 1600 px, about what the Pi camera gives
            s = 1600 / max(img.shape[:2])
            if s < 1:
                img = cv2.resize(img, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
            img, found, light = analyse(model, img)
            txt = ", ".join(f"{n} {pr:.2f}" for _, _, n, pr in found) or "-"
            print(f"{os.path.basename(p):46s} | {txt}" + (f"  LIGHT {light}" if light else ""))
            cv2.imwrite(os.path.join(args.out, os.path.basename(p)), draw(img, found, light))

    elif args.camera:
        from picamera2 import Picamera2
        cam = Picamera2()
        cfg = {"main": {"size": (1600, 1200), "format": "RGB888"}}
        soft_flip = False
        if not args.no_flip:                 # camera is mounted upside down
            try:
                from libcamera import Transform
                cfg["transform"] = Transform(hflip=1, vflip=1)
            except ImportError:
                soft_flip = True
        cam.configure(cam.create_preview_configuration(**cfg))
        cam.start()
        if args.save:
            os.makedirs(args.save, exist_ok=True)
        last_save = 0
        while True:
            t = time.time()
            frame = cam.capture_array()
            if soft_flip:
                frame = cv2.rotate(frame, cv2.ROTATE_180)
            _, found, light = analyse(model, frame)
            txt = ", ".join(f"{n} {pr:.2f}" for _, _, n, pr in found) or "-"
            print(f"{txt}  light={light}  {1 / (time.time() - t):.1f} fps")
            if args.save and t - last_save > 0.5:
                cv2.imwrite(os.path.join(args.save, time.strftime("pi_%H%M%S_") + f"{int(t * 10) % 10}.jpg"), frame)
                last_save = t


if __name__ == "__main__":
    main()
