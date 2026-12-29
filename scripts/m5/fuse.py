"""M5: the hands that begin to grow together (the brief's table for S5: "hands start to fuse"; decisions 260), made in the guide of a cut, before anything is generated: where his skin and hers meet, the edge between them is
dissolved into one soft skin, more and more over the cut. Uncanny, not injury: only smooth skin, in the mean of the two tones, no strings, no red. Needs the two skins' masks (look51.py, "skin:<role>").
  .venv/bin/python scripts/m5/fuse.py <guide dir> <hers dir> <his dir> <out dir> --ramp <f0>-<f1> [--px 26]"""
import sys
from pathlib import Path

import cv2
import numpy as np


def one(G, A, B, w, px):
    """G the picture (float, bgr); A, B the skins' masks (0..1); w how far; px how wide the meeting is"""
    e = lambda m, r: cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    b = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
    U = np.clip(A + B, 0, 1)
    z = np.minimum(e(A, px), e(B, px))                                                      # near both skins
    c = e(np.minimum(e(A, 4), e(B, 4)), px)                                                 # and near where they touch
    z = b(np.minimum(z, c), px * .35)
    F = np.clip(cv2.morphologyEx(U, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (px | 1, px | 1))), 0, 1)     # the small gaps between the two are filled with skin
    s = px * .55
    S = b(G * U[..., None], s) / np.maximum(b(U, s), 1e-3)[..., None]                        # skin only, smoothed: no line between his and hers
    lo = b(G * U[..., None], 60) / np.maximum(b(U, 60), 1e-3)[..., None]
    S = S * .8 + lo * .2
    k = np.clip(z * 1.35, 0, 1) * b(F, 1.2) * w
    return G * (1 - k[..., None]) + S * k[..., None]


if __name__ == "__main__":
    a = sys.argv
    g, h, m, o = map(Path, a[1:5])
    f0, f1 = map(int, a[a.index("--ramp") + 1].split("-"))
    px = int(a[a.index("--px") + 1]) if "--px" in a else 26
    o.mkdir(parents=True, exist_ok=False)
    for p in sorted(g.glob("*.png")):
        f = int(p.stem)
        w = float(np.clip((f - f0) / (f1 - f0), 0, 1))
        w = w * w * (3 - 2 * w)
        G = cv2.imread(str(p))[:, :, :3].astype(np.float32)
        A, B = (np.clip((cv2.imread(str(d / p.name))[:, :, :3].min(2).astype(np.float32) / 255 - .45) / .5, 0, 1) for d in (h, m))
        cv2.imwrite(str(o / p.name), np.clip(one(G, A, B, w, px) + .5, 0, 255).astype(np.uint8))
    print("FUSE", len(list(o.glob("*.png"))), "frames", o)
