"""
Trains the three networks:
  1. sign net   - white symbol + edges (2048 inputs) -> TURN_LEFT / TURN_RIGHT / ROUNDABOUT /
                  LIGHTNING / FUEL / NONE
  2. digit net  - 28x28 digit from inside the roundabout ring (784 inputs) -> 2 / 3 / 4 / X
  3. number net - whole roundabout sign, mask + edges + grey centre zoom (3072) -> 2 / 3 / 4
     (blurrier view, but it still works when the camera frame is too soft to cut the digit out)

  python train.py                 -> tries relu / tanh / sigmoid for each net, keeps the best on validation
  python train.py --act relu      -> only one activation

Output:
  sign_model_weights.npz, digit_model_weights.npz, number_model_weights.npz
                                 weights + biases + activation + classes (used on the car)
  weights_txt/sign/W1.txt ..., weights_txt/digit/...  the same numbers as text
  training_report.txt, training_curves.png
"""

import argparse
import csv
import glob
import json
import os
import time

import cv2
import numpy as np

import preprocessing as P
from build_dataset import CLASSES, DIGITS, force_mask
from sign_classifier import ACTIVATIONS, MLP

DIGIT_CLASSES = DIGITS + ["X"]
MIRROR = {"TURN_LEFT": "TURN_RIGHT", "TURN_RIGHT": "TURN_LEFT"}  # a flipped left arrow is a right arrow
HERE = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------- data
def load_split(split):
    out = []
    for c in CLASSES:
        for f in sorted(glob.glob(os.path.join(HERE, "dataset", split, c, "*.png"))):
            out.append((cv2.imread(f), c, os.path.basename(f)[:-4]))
    return out


def digit_of_sample():
    d = {}
    with open(os.path.join(HERE, "dataset", "labels.csv")) as fh:
        for row in csv.DictReader(fh):
            if row["digit"]:
                d[row["sample"]] = row["digit"]
    return d


def sign_features(crop):
    m = P.white_symbol(crop)
    if m is None:
        m = force_mask(crop)
    return P.features(m)


def camera_like(img, rng):
    """What the Pi camera does to a sign far away: few pixels, soft focus, noise, jpeg."""
    s = img.shape[0]
    f = rng.uniform(0.2, 0.6)
    img = cv2.resize(img, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
    img = cv2.GaussianBlur(img, (0, 0), rng.uniform(0.3, 1.2))
    img = np.clip(img.astype(np.float32) + rng.normal(0, rng.uniform(1, 6), img.shape), 0, 255).astype(np.uint8)
    _, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, int(rng.integers(45, 90))])
    return cv2.resize(cv2.imdecode(buf, 1), (s, s), interpolation=cv2.INTER_LINEAR)


def augment(crop, rng, camera=0.4):
    """Random version of a sign crop: tilt, rotation, size, light, blur, noise.
    Done on the colour crop, so the white filter runs again like on the car.
    camera = how often to also make it look like a far / soft Pi camera frame."""
    s = P.CROP
    M = cv2.getRotationMatrix2D((s / 2, s / 2), rng.uniform(-15, 15), rng.uniform(0.88, 1.08))
    M[:, 2] += rng.uniform(-4, 4, 2)
    img = cv2.warpAffine(crop, M, (s, s), borderMode=cv2.BORDER_REPLICATE)
    # squash on one axis = sign seen from the side, warp_sign is never perfect
    if rng.random() < 0.5:
        k = rng.uniform(0.8, 1.0)
        d = (1 - k) * s / 2
        pts1 = np.float32([[0, 0], [s, 0], [0, s], [s, s]])
        pts2 = np.float32([[d, 0], [s - d, 0], [d, s], [s - d, s]]) if rng.random() < 0.5 else \
            np.float32([[0, d], [s, d], [0, s - d], [s, s - d]])
        img = cv2.warpPerspective(img, cv2.getPerspectiveTransform(pts1, pts2), (s, s),
                                  borderMode=cv2.BORDER_REPLICATE)
    if rng.random() < camera:
        img = camera_like(img, rng)
    img = img.astype(np.float32)
    img = img * rng.uniform(0.6, 1.3) + rng.uniform(-30, 30)
    img += rng.uniform(-20, 20, 3)              # colour cast
    if rng.random() < 0.5:
        k = int(rng.choice([3, 5]))
        img = cv2.GaussianBlur(img, (k, k), 0)  # motion / focus blur
    img += rng.normal(0, rng.uniform(0, 8), img.shape)
    return np.clip(img, 0, 255).astype(np.uint8)


def sign_train_set(samples, n_aug, n_aug_none, rng):
    X, y = [], []
    for crop, c, _ in samples:
        variants = [(crop, c)]
        if c in MIRROR:
            variants.append((cv2.flip(crop, 1), MIRROR[c]))
        for img, cls in variants:
            X.append(sign_features(img)); y.append(CLASSES.index(cls))
            for _ in range(n_aug_none if cls == "NONE" else n_aug):
                X.append(sign_features(augment(img, rng))); y.append(CLASSES.index(cls))
    return np.array(X, np.float32), np.array(y)


def digit_train_set(samples, digits, n_aug, rng):
    """Real roundabout crops (augmented, digit cut out each time) + synthetic font digits."""
    X, y = [], []
    for crop, c, name in samples:
        if c != "ROUNDABOUT" or name not in digits:
            continue
        lab = DIGIT_CLASSES.index(digits[name])
        for k in range(n_aug + 1):
            d = P.digit_image(crop if k == 0 else augment(crop, rng, camera=0.6))
            if d is not None:
                X.append(d.ravel()); y.append(lab)
    n_real = len(X)
    for c in DIGIT_CLASSES:
        for f in glob.glob(os.path.join(HERE, "dataset_digits", "synthetic", c, "*.png")):
            d = cv2.imread(f, 0).astype(np.float32) / 255.0
            if rng.random() < 0.6:     # soft edges like a blurry camera digit
                d = cv2.GaussianBlur(d, (0, 0), rng.uniform(0.4, 1.2))
                d /= d.max() + 1e-6
            X.append(d.ravel()); y.append(DIGIT_CLASSES.index(c))
    print(f"digit train: {n_real} from photos (augmented) + {len(X) - n_real} synthetic")
    return np.array(X, np.float32), np.array(y)


def number_set(samples, digits, n_aug, rng):
    """Whole roundabout signs -> number features, label 2 / 3 / 4."""
    X, y = [], []
    for crop, c, name in samples:
        if c != "ROUNDABOUT" or name not in digits:
            continue
        for k in range(n_aug + 1):
            img = crop if k == 0 else augment(crop, rng, camera=0.6)
            m = P.white_symbol(img)
            if m is None:
                m = force_mask(img)
            X.append(P.number_features(img, m)); y.append(DIGITS.index(digits[name]))
    return np.array(X, np.float32), np.array(y)


def degraded_check(reader, samples, digits, rng, n=6):
    """Same val+test roundabouts, made small and blurry like a far camera frame.
    Returns accuracy of the final ROUNDABOUT_<n> label (unreadable counts as wrong)."""
    ok = tot = 0
    for crop, c, name in samples:
        if c != "ROUNDABOUT" or name not in digits:
            continue
        for _ in range(n):
            img = camera_like(crop, rng)
            m = P.white_symbol(img)
            if m is None:
                m = force_mask(img)
            lab, _ = reader.read(img, m, P.features(m))
            ok += lab == f"ROUNDABOUT_{digits[name]}"
            tot += 1
    return ok / max(tot, 1), tot


def digit_eval_set(split):
    X, y = [], []
    for c in DIGITS:
        for f in sorted(glob.glob(os.path.join(HERE, "dataset_digits", split, c, "*.png"))):
            X.append(cv2.imread(f, 0).astype(np.float32).ravel() / 255.0); y.append(DIGIT_CLASSES.index(c))
    return np.array(X, np.float32), np.array(y)


# ---------------------------------------------------------------- training
def one_hot(y, n):
    o = np.zeros((len(y), n), np.float32)
    o[np.arange(len(y)), y] = 1
    return o


def train(model, Xtr, ytr, Xva, yva, epochs=60, lr=1e-3, batch=64, l2=1e-4, patience=15, seed=0, min_epochs=8):
    """Mini-batch gradient descent with Adam + L2, cross-entropy loss, early stopping on val accuracy / loss."""
    rng = np.random.default_rng(seed)
    _, dact = ACTIVATIONS[model.activation]
    n_cls = model.sizes[-1]
    # class weights so a class with many samples doesn't take over
    counts = np.bincount(ytr, minlength=n_cls)
    cw = (len(ytr) / (n_cls * np.maximum(counts, 1))).astype(np.float32)

    params = model.W + model.b
    m = [np.zeros_like(p) for p in params]
    v = [np.zeros_like(p) for p in params]
    b1, b2, eps, t = 0.9, 0.999, 1e-8, 0
    hist = {"train_loss": [], "val_loss": [], "train_acc": [], "val_acc": []}
    best = ((-1, -1e9), None, 0)      # (val acc, -val loss): accuracy first, then loss
    Y = one_hot(ytr, n_cls)

    for ep in range(epochs):
        order = rng.permutation(len(Xtr))
        for i in range(0, len(order), batch):
            idx = order[i:i + batch]
            p, cache = model.forward(Xtr[idx], keep=True)
            # backprop: softmax + cross-entropy -> (p - y)
            delta = (p - Y[idx]) * cw[ytr[idx]][:, None] / len(idx)
            gW, gb = [None] * len(model.W), [None] * len(model.b)
            for L in range(len(model.W) - 1, -1, -1):
                gW[L] = cache[L].T @ delta + l2 * model.W[L]
                gb[L] = delta.sum(axis=0)
                if L > 0:
                    delta = (delta @ model.W[L].T) * dact(cache[L])
            t += 1
            for k, g in enumerate(gW + gb):
                m[k] = b1 * m[k] + (1 - b1) * g
                v[k] = b2 * v[k] + (1 - b2) * g * g
                params[k] -= lr * (m[k] / (1 - b1 ** t)) / (np.sqrt(v[k] / (1 - b2 ** t)) + eps)

        tl, ta = evaluate(model, Xtr, ytr)
        vl, va = evaluate(model, Xva, yva)
        for k, val in zip(hist, (tl, vl, ta, va)):
            hist[k].append(val)
        if ep % 5 == 0 or ep == epochs - 1:
            print(f"  ep {ep:3d}  train loss {tl:.3f} acc {ta:.3f} | val loss {vl:.3f} acc {va:.3f}")
        if ep >= min_epochs and (va, -vl) > best[0]:
            best = ((va, -vl), ([w.copy() for w in model.W], [b.copy() for b in model.b]), ep)
        elif ep >= min_epochs and ep - best[2] >= patience:
            print(f"  early stop at epoch {ep}, best was {best[2]}")
            break
    model.W[:], model.b[:] = best[1]   # keep the best epoch
    return hist, best[2]


def evaluate(model, X, y):
    p = model.forward(X)
    loss = -np.log(p[np.arange(len(y)), y] + 1e-9).mean()
    return float(loss), float((p.argmax(1) == y).mean())


def confusion(model, X, y, n):
    cm = np.zeros((n, n), int)
    for t, pr in zip(y, model.forward(X).argmax(1)):
        cm[t, pr] += 1
    return cm


def fit_best(name, sizes, classes, data, acts, epochs, seed):
    """Trains one net per activation, keeps the best on validation."""
    Xtr, ytr, Xva, yva = data
    results = {}
    for act in acts:
        print(f"\n== {name} net, activation: {act} ==")
        model = MLP(sizes, act, seed=seed)
        model.classes = classes
        hist, best_ep = train(model, Xtr, ytr, Xva, yva, epochs=epochs, seed=seed)
        vl, va = evaluate(model, Xva, yva)
        results[act] = (va, -vl, model, hist, best_ep)
        print(f"  -> val acc {va:.3f}  val loss {vl:.3f}")
    best = max(results, key=lambda a: results[a][:2])   # best accuracy, then lowest loss
    return best, results


def export(model, sizes, act, path_npz, txt_dir, extra):
    model.save(os.path.join(HERE, path_npz), extra=extra)
    d = os.path.join(HERE, "weights_txt", txt_dir)
    os.makedirs(d, exist_ok=True)
    for i, (W, b) in enumerate(zip(model.W, model.b)):
        np.savetxt(os.path.join(d, f"W{i + 1}.txt"), W, fmt="%.6f")
        np.savetxt(os.path.join(d, f"b{i + 1}.txt"), b, fmt="%.6f")
    with open(os.path.join(d, "model.json"), "w") as f:
        json.dump({"layers": sizes, "hidden_activation": act, "output_activation": "softmax",
                   "classes": model.classes}, f, indent=2)


def report_block(title, classes, results, best, test_acc, n_test, cm):
    s = f"===== {title} =====\n"
    for a, (v_acc, nvl, *_ ) in results.items():
        s += f"{a:8s} val acc {v_acc:.3f}  val loss {-nvl:.3f}\n"
    s += f"chosen: {best} (best epoch {results[best][4]})\n"
    s += f"test accuracy: {test_acc:.3f}  ({int(round(test_acc * n_test))}/{n_test})\n"
    s += "confusion matrix on test (rows = true, cols = predicted)\n"
    s += " " * 12 + " ".join(f"{c[:6]:>6s}" for c in classes) + "\n"
    for c, row in zip(classes, cm):
        s += f"{c:12s}" + " ".join(f"{n:6d}" for n in row) + "\n"
    return s + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--act", choices=list(ACTIVATIONS), help="only train this activation")
    ap.add_argument("--epochs", type=int, default=60)
    ap.add_argument("--aug", type=int, default=30, help="augmented copies per sign photo")
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()
    rng = np.random.default_rng(args.seed)
    acts = [args.act] if args.act else ["relu", "tanh", "sigmoid"]
    t0 = time.time()

    train_s, val_s, test_s = load_split("train"), load_split("val"), load_split("test")

    # ---------- sign net ----------
    Xtr, ytr = sign_train_set(train_s, args.aug, 3, rng)
    Xva = np.array([sign_features(c) for c, _, _ in val_s]); yva = np.array([CLASSES.index(c) for _, c, _ in val_s])
    Xte = np.array([sign_features(c) for c, _, _ in test_s]); yte = np.array([CLASSES.index(c) for _, c, _ in test_s])
    print(f"sign: train {len(Xtr)} (augmented)  val {len(Xva)}  test {len(Xte)}  [{time.time() - t0:.0f}s]")
    s_sizes = [P.N_FEATURES, 128, 64, len(CLASSES)]
    s_best, s_res = fit_best("sign", s_sizes, CLASSES, (Xtr, ytr, Xva, yva), acts, args.epochs, args.seed)
    s_model = s_res[s_best][2]
    _, s_test = evaluate(s_model, Xte, yte)
    s_cm = confusion(s_model, Xte, yte, len(CLASSES))

    # ---------- digit net ----------
    digits = digit_of_sample()
    Dtr, dtr = digit_train_set(train_s, digits, 40, rng)
    Dva, dva = digit_eval_set("val")
    Dte, dte = digit_eval_set("test")
    print(f"digit: train {len(Dtr)}  val {len(Dva)}  test {len(Dte)}  [{time.time() - t0:.0f}s]")
    d_sizes = [P.N_DIGIT_FEATURES, 128, 64, len(DIGIT_CLASSES)]
    d_best, d_res = fit_best("digit", d_sizes, DIGIT_CLASSES, (Dtr, dtr, Dva, dva), acts, args.epochs, args.seed)
    d_model = d_res[d_best][2]
    _, d_test = evaluate(d_model, Dte, dte)
    d_cm = confusion(d_model, Dte, dte, len(DIGIT_CLASSES))

    # ---------- number net (whole sign) ----------
    Ntr, ntr = number_set(train_s, digits, 40, rng)
    Nva, nva = number_set(val_s, digits, 0, rng)
    Nte, nte = number_set(test_s, digits, 0, rng)
    print(f"number: train {len(Ntr)}  val {len(Nva)}  test {len(Nte)}  [{time.time() - t0:.0f}s]")
    n_sizes = [P.N_NUMBER_FEATURES, 128, 64, len(DIGITS)]
    n_best, n_res = fit_best("number", n_sizes, DIGITS, (Ntr, ntr, Nva, nva), acts, args.epochs, args.seed)
    n_model = n_res[n_best][2]
    _, n_test = evaluate(n_model, Nte, nte)
    n_cm = confusion(n_model, Nte, nte, len(DIGITS))

    # ---------- save ----------
    export(s_model, s_sizes, s_best, "sign_model_weights.npz", "sign", {
        "feature": {"crop": P.CROP, "feat": P.FEAT, "channels": ["white_mask", "sobel_edges"]},
        "val_acc": s_res[s_best][0], "test_acc": s_test})
    export(d_model, d_sizes, d_best, "digit_model_weights.npz", "digit", {
        "feature": {"size": P.DIGIT_SIZE, "box": P.DIGIT_BOX},
        "val_acc": d_res[d_best][0], "test_acc": d_test})

    export(n_model, n_sizes, n_best, "number_model_weights.npz", "number", {
        "feature": {"crop": P.CROP, "feat": P.FEAT, "center": P.CENTER,
                    "channels": ["white_mask", "sobel_edges", "grey_centre_zoom"]},
        "val_acc": n_res[n_best][0], "test_acc": n_test})

    rep = report_block("SIGN NET " + str(s_sizes), CLASSES, s_res, s_best, s_test, len(yte), s_cm)
    rep += report_block("DIGIT NET " + str(d_sizes), DIGIT_CLASSES, d_res, d_best, d_test, len(dte), d_cm)
    rep += report_block("NUMBER NET " + str(n_sizes), DIGITS, n_res, n_best, n_test, len(nte), n_cm)

    # all three together on blurry, far-away versions of the val + test roundabouts
    from sign_classifier import SignReader
    reader = SignReader(HERE)
    acc, n = degraded_check(reader, val_s + test_s, digits, np.random.default_rng(99))
    rep += f"===== ROUNDABOUT NUMBER on camera-like blurry val+test signs =====\naccuracy {acc:.3f} ({n} frames)\n"
    with open(os.path.join(HERE, "training_report.txt"), "w") as f:
        f.write(rep)
    print("\n" + rep)

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(3, 2, figsize=(11, 10))
        for row, (name, res, best) in enumerate((("sign", s_res, s_best), ("digit", d_res, d_best),
                                                 ("number", n_res, n_best))):
            for a, (_, _, _, h, _) in res.items():
                ax[row, 0].plot(h["val_loss"], label=f"{a} val")
                ax[row, 1].plot(h["val_acc"], label=f"{a} val")
            h = res[best][3]
            ax[row, 0].plot(h["train_loss"], "--", label=f"{best} train")
            ax[row, 1].plot(h["train_acc"], "--", label=f"{best} train")
            ax[row, 0].set_title(f"{name} net - loss"); ax[row, 1].set_title(f"{name} net - accuracy")
        for x in ax.ravel():
            x.set_xlabel("epoch"); x.legend(fontsize=8); x.grid(alpha=0.3)
        fig.tight_layout()
        fig.savefig(os.path.join(HERE, "training_curves.png"), dpi=110)
    except ImportError:
        pass


if __name__ == "__main__":
    main()
