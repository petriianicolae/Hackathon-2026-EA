"""
The neural network, written with numpy only (same as in the AI labs):
a fully connected net  input -> hidden -> hidden -> softmax.

Everything the car needs is in sign_model_weights.npz: the weights W1..Wn,
the biases b1..bn, the activation name and the class names.
"""

import json

import numpy as np


# ---- activation functions ----
def relu(z):
    return np.maximum(0, z)


def relu_grad(a):
    return (a > 0).astype(a.dtype)


def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30)))


def sigmoid_grad(a):
    return a * (1 - a)


def tanh(z):
    return np.tanh(z)


def tanh_grad(a):
    return 1 - a * a


ACTIVATIONS = {
    "relu": (relu, relu_grad),
    "sigmoid": (sigmoid, sigmoid_grad),
    "tanh": (tanh, tanh_grad),
}


def softmax(z):
    z = z - z.max(axis=1, keepdims=True)   # numerically stable
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


class MLP:
    def __init__(self, sizes, activation="relu", seed=0):
        rng = np.random.default_rng(seed)
        self.sizes = list(sizes)
        self.activation = activation
        self.W, self.b = [], []
        for n_in, n_out in zip(sizes[:-1], sizes[1:]):
            # He init for relu, Xavier for sigmoid / tanh
            std = np.sqrt(2.0 / n_in) if activation == "relu" else np.sqrt(1.0 / n_in)
            self.W.append((rng.standard_normal((n_in, n_out)) * std).astype(np.float32))
            self.b.append(np.zeros(n_out, np.float32))
        self.classes = None

    def forward(self, x, keep=False):
        act, _ = ACTIVATIONS[self.activation]
        a = x
        cache = [a]
        for i in range(len(self.W) - 1):
            a = act(a @ self.W[i] + self.b[i])
            cache.append(a)
        out = softmax(a @ self.W[-1] + self.b[-1])
        return (out, cache) if keep else out

    def predict(self, x):
        """x: (n_features,) or (n, n_features). Returns (class names, probabilities)."""
        x = np.atleast_2d(x).astype(np.float32)
        p = self.forward(x)
        idx = p.argmax(axis=1)
        return [self.classes[i] for i in idx], p[np.arange(len(idx)), idx]

    # ---- save / load ----
    def save(self, path, extra=None):
        d = {f"W{i + 1}": w for i, w in enumerate(self.W)}
        d.update({f"b{i + 1}": b for i, b in enumerate(self.b)})
        meta = {"sizes": self.sizes, "activation": self.activation, "classes": self.classes,
                "output": "softmax"}
        if extra:
            meta.update(extra)
        d["meta"] = np.array(json.dumps(meta))
        np.savez(path, **d)

    @classmethod
    def load(cls, path):
        f = np.load(path)
        meta = json.loads(str(f["meta"]))
        m = cls(meta["sizes"], meta["activation"])
        n = len(meta["sizes"]) - 1
        m.W = [f[f"W{i + 1}"] for i in range(n)]
        m.b = [f[f"b{i + 1}"] for i in range(n)]
        m.classes = meta["classes"]
        m.meta = meta
        return m


class SignReader:
    """The three nets together. read(crop, mask, features) -> (label, confidence).
    Labels: TURN_LEFT, TURN_RIGHT, ROUNDABOUT_2/3/4, ROUNDABOUT_? (number not sure yet),
    LIGHTNING, FUEL, NONE.

    Roundabout number = digit net (sharp digit cut out of the ring) x number net (whole sign).
    If the digit can't be cut out (blurry frame) the number net decides alone."""

    def __init__(self, folder, min_number_conf=0.6):
        import os
        self.sign = MLP.load(os.path.join(folder, "sign_model_weights.npz"))
        self.digit = MLP.load(os.path.join(folder, "digit_model_weights.npz"))
        self.number = MLP.load(os.path.join(folder, "number_model_weights.npz"))
        self.min_number_conf = min_number_conf

    def read_number(self, crop, mask):
        """Returns (probabilities for 2, 3, 4) from both nets combined."""
        import preprocessing as P
        p = self.number.forward(P.number_features(crop, mask)[None])[0]
        d = P.digit_image(crop)
        if d is not None:
            pd = self.digit.forward(d.ravel()[None])[0]      # 2, 3, 4, X
            if pd[3] < 0.5:                                 # it is a digit
                p = p * (pd[:3] + 0.02)                     # both have to agree
                p /= p.sum()
        return p

    def read(self, crop, mask, feat):
        name, prob = self.sign.predict(feat)
        name, prob = name[0], float(prob[0])
        if name != "ROUNDABOUT":
            return name, prob
        p = self.read_number(crop, mask)
        k = int(p.argmax())
        if p[k] < self.min_number_conf:
            return "ROUNDABOUT_?", prob
        return f"ROUNDABOUT_{self.number.classes[k]}", prob * float(p[k])
