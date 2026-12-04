"""
Image preprocessing for the sign classifier.

Pipeline (same code is used for training and on the car):
  frame -> blue HSV mask -> round blobs (ellipses) -> each sign warped to an
  upright 96x96 disc -> keep ONLY the white symbol (Otsu on the red channel,
  the blue panel is dark there, the white symbol is bright) -> edges of the
  symbol (Sobel) -> 32x32 mask + 32x32 edges = feature vector for the sign net.

Roundabout digit: the global threshold is set by the thick ring, so the thin
grey digit falls apart. digit_image() thresholds again ONLY inside the ring
(4x upscaled), throws away ring pieces and centres the digit in 28x28 like
MNIST -> a second small net reads 2 / 3 / 4. A third net looks at the whole
roundabout sign (old way: mask + edges + centre zoom) and the two are combined,
so a blurry camera frame still gets a number.

The colour of the panel, its size and the light don't matter much after this,
the network only sees the white shape and its edges.
"""

import cv2
import numpy as np

# --- blue panel (OpenCV HSV: H 0-179), can be tuned live from the web page ---
BLUE_H_MIN = 95
BLUE_H_MAX = 130
BLUE_S_MIN = 60             # lower it if the signs look greyish under the lights
BLUE_V_MIN = 35             # lower it if the signs are in the shadow

MIN_RADIUS_FRAC = 0.016     # smallest blue disc we look at (fraction of frame width)
MAX_RADIUS_FRAC = 0.48
MIN_ELLIPSE_FILL = 0.80     # blob area / ellipse area, a disc is ~0.95
MIN_AXIS_RATIO = 0.35       # a sign seen almost edge-on can't be read anyway

CROP = 96                   # warped sign size
FEAT = 32                   # network input is FEAT x FEAT (x2 channels)
DISC_INNER = 0.86           # only look inside this part of the disc (skip the rim)
MIN_CONTRAST = 35           # white symbol must be this much brighter than the panel
MIN_WHITE_FRAC = 0.04       # symbol must cover at least this much of the disc
MAX_WHITE_FRAC = 0.45

N_FEATURES = 2 * FEAT * FEAT
MIN_READ_RADIUS = 13        # px, smaller signs are too blurry to read
BORDER_MARGIN = 2           # px, a sign touching the frame edge is cut -> skip it

# digit (inside the roundabout ring)
DIGIT_SIZE = 28             # MNIST style
DIGIT_BOX = 20              # digit fits in 20x20, centred in 28x28
DIGIT_UP = 4                # upscale before thresholding, the digit is thin
DIGIT_MIN_CONTRAST = 25
N_DIGIT_FEATURES = DIGIT_SIZE * DIGIT_SIZE


def blue_mask(bgr):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    m = cv2.inRange(hsv, (BLUE_H_MIN, BLUE_S_MIN, BLUE_V_MIN), (BLUE_H_MAX, 255, 255))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    return m


def find_signs(bgr):
    """Returns a list of ellipses ((cx, cy), (w, h), angle) of round blue panels."""
    h, w = bgr.shape[:2]
    m = blue_mask(bgr)
    contours, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    rmin, rmax = MIN_RADIUS_FRAC * w, MAX_RADIUS_FRAC * w
    out = []
    for c in contours:
        if len(c) < 20:
            continue
        area = cv2.contourArea(c)       # outer contour -> the white symbol hole is "filled"
        if area < np.pi * rmin * rmin * 0.5:
            continue
        bx, by, bw, bh = cv2.boundingRect(c)
        if bx < BORDER_MARGIN or by < BORDER_MARGIN or bx + bw > w - BORDER_MARGIN or by + bh > h - BORDER_MARGIN:
            continue        # half the sign is outside the picture
        (cx, cy), (ew, eh), ang = cv2.fitEllipse(c)
        a, b = max(ew, eh) / 2, min(ew, eh) / 2
        if b < rmin * 0.6 or a > rmax:
            continue
        if b / a < MIN_AXIS_RATIO:
            continue
        fill = area / (np.pi * a * b + 1e-6)
        if fill < MIN_ELLIPSE_FILL or fill > 1.15:
            continue
        out.append(((cx, cy), (ew, eh), ang))
    # biggest (closest) first
    out.sort(key=lambda e: -e[1][0] * e[1][1])
    return out


def warp_sign(bgr, ellipse, size=CROP):
    """Maps the ellipse onto a circle (undoes the tilt) without rotating it."""
    (cx, cy), (ew, eh), ang = ellipse
    t = np.deg2rad(ang)
    u = np.array([np.cos(t), np.sin(t)])      # direction of the ew axis
    v = np.array([-np.sin(t), np.cos(t)])     # direction of the eh axis
    r = size / 2.0
    c = np.array([cx, cy])
    src = np.float32([c, c + u * ew / 2, c + v * eh / 2])
    dst = np.float32([[r, r], [r + u[0] * r, r + u[1] * r], [r + v[0] * r, r + v[1] * r]])
    M = cv2.getAffineTransform(src, dst)
    return cv2.warpAffine(bgr, M, (size, size), flags=cv2.INTER_LINEAR,
                          borderMode=cv2.BORDER_REPLICATE)


_yy, _xx = np.mgrid[0:CROP, 0:CROP]
DISC = ((_xx - CROP / 2 + 0.5) ** 2 + (_yy - CROP / 2 + 0.5) ** 2) <= (CROP / 2 * DISC_INNER) ** 2


def white_symbol(sign_bgr):
    """Keeps only what is white on the sign. Returns a 0/255 mask or None
    if there is no clear white symbol (blue thing without a symbol)."""
    # red channel: blue panel is dark, white symbol is bright, light blue panels
    # are in the middle -> Otsu picks the split automatically
    red = cv2.GaussianBlur(sign_bgr[:, :, 2], (3, 3), 0)
    vals = red[DISC]
    thr, _ = cv2.threshold(vals.reshape(-1, 1), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    hi, lo = vals[vals > thr], vals[vals <= thr]
    if len(hi) == 0 or len(lo) == 0 or hi.mean() - lo.mean() < MIN_CONTRAST:
        return None
    mask = ((red > thr) & DISC).astype(np.uint8) * 255
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    frac = cv2.countNonZero(mask) / DISC.sum()
    if frac < MIN_WHITE_FRAC or frac > MAX_WHITE_FRAC:
        return None
    return mask


def features(mask):
    """White mask -> [32x32 mask, 32x32 edge map] flattened, values 0..1."""
    small = cv2.resize(mask, (FEAT, FEAT), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
    # edges of the symbol, Sobel like in the IP course
    m = cv2.GaussianBlur(mask.astype(np.float32) / 255.0, (3, 3), 0)
    gx = cv2.Sobel(m, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(m, cv2.CV_32F, 0, 1, ksize=3)
    mag = cv2.magnitude(gx, gy)
    mag = cv2.resize(mag, (FEAT, FEAT), interpolation=cv2.INTER_AREA)
    mag /= (mag.max() + 1e-6)
    return np.concatenate([small.ravel(), mag.ravel()]).astype(np.float32)


CENTER = 20                 # half size of the centre zoom, in CROP pixels


def number_features(sign_bgr, mask):
    """Whole roundabout sign -> [mask, edges, grey centre zoom] (3072). Blurry but robust."""
    red = sign_bgr[:, :, 2].astype(np.float32)
    c0, c1 = CROP // 2 - CENTER, CROP // 2 + CENTER
    z = red[c0:c1, c0:c1]
    z = (z - z.min()) / (z.max() - z.min() + 1e-6)
    z = cv2.resize(z, (FEAT, FEAT), interpolation=cv2.INTER_AREA)
    return np.concatenate([features(mask), z.ravel()]).astype(np.float32)


N_NUMBER_FEATURES = 3 * FEAT * FEAT

_S = CROP * DIGIT_UP
_by, _bx = np.mgrid[0:_S, 0:_S]
_rad = np.hypot(_bx - _S / 2, _by - _S / 2)
DIGIT_RADII = (0.48, 0.42, 0.36)   # try smaller search areas if the (blurry) ring creeps in


def _digit_parts(m, rin):
    """Connected white parts inside radius rin that don't touch its border (ring pieces do)."""
    area = _rad <= rin * _S / 2
    edge = _rad > rin * _S / 2 - 2 * DIGIT_UP
    n, lab, st, cen = cv2.connectedComponentsWithStats((m & area).astype(np.uint8))
    parts = [i for i in range(1, n)
             if st[i, cv2.CC_STAT_AREA] >= 12 * DIGIT_UP * DIGIT_UP and not edge[lab == i].any()]
    return parts, lab, st, cen


def digit_image(sign_bgr):
    """Digit in the middle of a roundabout sign -> 28x28 float image (0..1),
    white digit on black (grey levels kept, survives blur better than black/white),
    or None if nothing readable is there."""
    big = cv2.resize(sign_bgr, (_S, _S), interpolation=cv2.INTER_CUBIC)[:, :, 2].astype(np.float32)
    inner = _rad <= DIGIT_RADII[0] * _S / 2
    vals = big[inner]
    thr, _ = cv2.threshold(vals.astype(np.uint8).reshape(-1, 1), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    hi, lo = vals[vals > thr], vals[vals <= thr]
    if len(hi) == 0 or len(lo) == 0 or hi.mean() - lo.mean() < DIGIT_MIN_CONTRAST:
        return None
    m = big > thr
    for rin in DIGIT_RADII:
        parts, lab, st, cen = _digit_parts(m, rin)
        if parts:
            break
    else:
        return None
    # main part = the one closest to the centre, plus small bits inside its box (broken strokes)
    main = min(parts, key=lambda i: np.hypot(cen[i][0] - _S / 2, cen[i][1] - _S / 2))
    x, y, w, h = st[main, :4]
    pad = 3 * DIGIT_UP
    keep = np.isin(lab, [i for i in parts if i == main or
                         (x - pad <= cen[i][0] <= x + w + pad and y - pad <= cen[i][1] <= y + h + pad)])
    # grey version: panel -> 0, white -> 1, only around the kept parts
    soft = np.clip((big - lo.mean()) / (hi.mean() - lo.mean() + 1e-6), 0, 1)
    soft *= cv2.dilate(keep.astype(np.uint8), np.ones((2 * DIGIT_UP + 1,) * 2, np.uint8)) > 0
    ys, xs = np.nonzero(keep)
    return normalise_digit(soft[ys.min():ys.max() + 1, xs.min():xs.max() + 1] * 255)


def normalise_digit(d):
    """Binary digit crop -> fits in 20x20, centred by centre of mass in 28x28 (like MNIST)."""
    h, w = d.shape
    sc = DIGIT_BOX / max(h, w)
    d = cv2.resize(d.astype(np.float32), (max(1, round(w * sc)), max(1, round(h * sc))), interpolation=cv2.INTER_AREA)
    out = np.zeros((DIGIT_SIZE, DIGIT_SIZE), np.float32)
    h, w = d.shape
    y0, x0 = (DIGIT_SIZE - h) // 2, (DIGIT_SIZE - w) // 2
    out[y0:y0 + h, x0:x0 + w] = d / 255.0
    mom = cv2.moments(out)
    if mom["m00"] > 0:
        dx = DIGIT_SIZE / 2 - mom["m10"] / mom["m00"]
        dy = DIGIT_SIZE / 2 - mom["m01"] / mom["m00"]
        out = cv2.warpAffine(out, np.float32([[1, 0, dx], [0, 1, dy]]), (DIGIT_SIZE, DIGIT_SIZE))
    return out


def scan(full, detect_width=800, max_signs=4):
    """What the car uses. Looks for the blue discs on a small copy of the frame (fast),
    but cuts every sign out of the FULL resolution frame (sharp, readable from further away).
    Returns (small_frame, scale, items); every item is a dict with
      ellipse (in small-frame pixels), and either crop/mask/feat, or reason (why it can't be read)."""
    h, w = full.shape[:2]
    scale = w / detect_width if w > detect_width else 1.0
    small = cv2.resize(full, (round(w / scale), round(h / scale)), interpolation=cv2.INTER_AREA) \
        if scale > 1 else full
    items = []
    for e in find_signs(small)[:max_signs]:
        (cx, cy), (ew, eh), ang = e
        big = ((cx * scale, cy * scale), (ew * scale, eh * scale), ang)
        if min(ew, eh) * scale / 2 < MIN_READ_RADIUS:
            items.append({"ellipse": e, "reason": "too small"})
            continue
        crop = warp_sign(full, big)
        mask = white_symbol(crop)
        if mask is None:
            items.append({"ellipse": e, "reason": "no white symbol"})
            continue
        items.append({"ellipse": e, "crop": crop, "mask": mask, "feat": features(mask)})
    return small, scale, items


def extract(bgr, max_signs=3):
    """Full chain on one frame. Returns a list of (ellipse, crop, mask, feature_vector)."""
    res = []
    for e in find_signs(bgr)[:max_signs]:
        if min(e[1]) / 2 < MIN_READ_RADIUS:
            continue
        crop = warp_sign(bgr, e)
        mask = white_symbol(crop)
        if mask is None:
            continue
        res.append((e, crop, mask, features(mask)))
    return res


# ---------------- traffic light (monitor) ----------------
# Measured on the photos of the monitor (OpenCV HSV). The yellow is very pale.
LIGHT_RANGES = {
    "RED":    [((0, 110, 90), (8, 255, 255)), ((170, 110, 90), (179, 255, 255))],
    "YELLOW": [((20, 40, 120), (36, 170, 255))],
    "GREEN":  [((45, 60, 90), (95, 255, 255))],
}
LIGHT_MIN_AREA = 0.03       # fraction of the frame the screen must cover
LIGHT_MIN_RECT_FILL = 0.70  # blob area / its rotated rectangle -> a screen is a quad
LIGHT_MAX_TEXTURE = 7.0     # screens are flat colour, the wooden floor is not
LIGHT_MIN_BEZEL = 0.6       # part of the band around the screen that must be dark (black frame)


def detect_light(bgr):
    """Returns "RED" / "YELLOW" / "GREEN" or None. The monitor can be anywhere in the frame."""
    return detect_light_box(bgr)[0]


def detect_light_box(bgr):
    """Same as detect_light, but also returns the screen box (x, y, w, h) for drawing."""
    h, w = bgr.shape[:2]
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)
    # local std dev = texture
    mu = cv2.blur(gray, (7, 7))
    tex = np.sqrt(np.maximum(cv2.blur(gray * gray, (7, 7)) - mu * mu, 0))
    best, best_area, best_box = None, 0, None
    for color, ranges in LIGHT_RANGES.items():
        m = np.zeros((h, w), np.uint8)
        for lo, hi in ranges:
            m |= cv2.inRange(hsv, lo, hi)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for c in cnts:
            area = cv2.contourArea(c)
            if area < LIGHT_MIN_AREA * w * h or area <= best_area:
                continue
            (_, _), (rw, rh), _ = cv2.minAreaRect(c)
            if area / (rw * rh + 1e-6) < LIGHT_MIN_RECT_FILL:
                continue
            blob = np.zeros((h, w), np.uint8)
            cv2.drawContours(blob, [c], -1, 255, -1)
            blob = cv2.erode(blob, np.ones((9, 9), np.uint8))
            if cv2.countNonZero(blob) == 0 or tex[blob > 0].mean() > LIGHT_MAX_TEXTURE:
                continue
            # the monitor has a black frame around it, beige paper / wood doesn't
            full = np.zeros((h, w), np.uint8)
            cv2.drawContours(full, [c], -1, 255, -1)
            ring = cv2.dilate(full, np.ones((25, 25), np.uint8)) & ~cv2.dilate(full, np.ones((5, 5), np.uint8))
            if cv2.countNonZero(ring) == 0 or (hsv[:, :, 2][ring > 0] < 90).mean() < LIGHT_MIN_BEZEL:
                continue
            best, best_area, best_box = color, area, cv2.boundingRect(c)
    return best, best_box
