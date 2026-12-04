"""
Camera as a line sensor. The 3 IR sensors only say left / middle / right; the camera
sees where the black line is (any position, not 3 steps) AND where it goes ahead,
so the car can start a corner before it gets there.

How: bottom part of the (upright) frame -> dark pixels (black tape) -> cut in horizontal
bands -> in every band the dark piece closest to the one below it -> line points from
near (bottom) to far (top). near / far are -1 (left edge) .. 0 (middle) .. +1 (right edge).
All the values below can be tuned live from the web page.
"""

import cv2
import numpy as np

LINE_ROI_TOP = 0.55       # look at the frame from here (part of the height) to the bottom
LINE_DARK_REL = 0.62      # tape = darker than this part of the floor around it (same row)
LINE_DARK_MAX = 120       # ...and never brighter than this (0-255)
LINE_BANDS = 8
LINE_MAX_W = 0.09         # a piece wider than this (part of frame width) is a shadow / monitor foot
LINE_MAX_JUMP = 0.15      # the line can't jump more than this between two bands
CAM_X_OFFSET = 0.0        # if the camera isn't in the middle of the car: shifts the "middle"


def line_mask(small):
    """Dark (tape) pixels in the bottom part, 0/255, same size as the frame."""
    h = small.shape[0]
    y0 = int(h * LINE_ROI_TOP)
    v = cv2.cvtColor(small[y0:], cv2.COLOR_BGR2HSV)[:, :, 2].astype(np.float32)
    # dark compared to the floor in the same row -> works with light and shade
    floor = np.median(v[:, ::4], axis=1, keepdims=True)
    m = (v < np.minimum(LINE_DARK_REL * floor, LINE_DARK_MAX)).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    full = np.zeros(small.shape[:2], np.uint8)
    full[y0:] = m
    return full


def _pieces(col, min_fill):
    """Runs of columns where the band is dark enough -> list of (x0, x1)."""
    on = col >= min_fill
    out, start = [], None
    for x, v in enumerate(on):
        if v and start is None:
            start = x
        elif not v and start is not None:
            out.append((start, x - 1))
            start = None
    if start is not None:
        out.append((start, len(col) - 1))
    return out


def find_line(small, prev_near=None):
    """Returns dict(found, near, far, points[(x, y)], mask).
    prev_near = last frame's near value, so we keep following the same line at a crossing."""
    h, w = small.shape[:2]
    mask = line_mask(small)
    y0 = int(h * LINE_ROI_TOP)
    band_h = (h - y0) // LINE_BANDS
    bands = []                                       # dark pieces per band, bottom band first
    for b in range(LINE_BANDS):
        y1 = h - b * band_h
        col = mask[y1 - band_h:y1].sum(axis=0) / 255.0
        pieces = [((a + c) / 2, y1 - band_h / 2) for a, c in _pieces(col, band_h * 0.3)
                  if (c - a + 1) <= LINE_MAX_W * w]
        bands.append(pieces)

    def follow(start_band, start):
        """Go up from one piece, always to the closest piece above it."""
        pts, misses, x = [start], 0, start[0]
        for pieces in bands[start_band + 1:]:
            near = [p for p in pieces if abs(p[0] - x) <= LINE_MAX_JUMP * w]
            if not near:
                misses += 1
                if misses >= 2:
                    break
                continue
            p = min(near, key=lambda q: abs(q[0] - x))
            pts.append(p)
            x, misses = p[0], 0
        return pts

    want = w / 2 if prev_near is None else (prev_near - CAM_X_OFFSET + 1) * w / 2
    best = []
    for sb in range(min(3, LINE_BANDS)):            # the line has to start near the bottom
        for p in bands[sb]:
            pts = follow(sb, p)
            # longest line wins; if equal, the one closest to where it was last frame
            if (len(pts), -abs(pts[0][0] - want)) > (len(best), -abs(best[0][0] - want) if best else -1e9):
                best = pts
    found = len(best) >= 3
    norm = lambda x: (x - w / 2) / (w / 2) + CAM_X_OFFSET
    near = norm(np.mean([p[0] for p in best[:2]])) if found else 0.0
    far = norm(best[-1][0]) if found else 0.0
    return {"found": found, "near": float(near), "far": float(far), "points": best, "mask": mask}
