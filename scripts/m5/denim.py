"""M5: her jeans stay blue (S4.5a, decisions 283). The hall's amber light laid over blue denim turns it green toward the floor, where the light is strongest. Her jeans are found in the guide render (the cool cloth below
her blue shirt); in the finished frame their colour, not their light, is drawn to the denim's as it is higher up, out of the strong light.
  .venv/bin/python scripts/m5/denim.py <guide folder> <finished folder> <out folder> <first> <last> [--a 3.9 --b 6.3 --most .85]"""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

lab = lambda im: cv2.cvtColor(im[:, :, :3].astype(np.float32) / 255, cv2.COLOR_BGR2LAB)


def jeans(g):
    """her jeans and shoes in the guide: 0 to 1"""
    L, a, b = cv2.split(cv2.GaussianBlur(lab(g), (0, 0), .8)); h, w = L.shape; q = w / 1280
    n, l, s, c = cv2.connectedComponentsWithStats(((b < -2) & (a < 6) & (L > 14)).astype(np.uint8)); k = 1 + int(np.argmax(s[1:, 4])); x0, y0, bw, bh = s[k][:4]
    r = np.zeros((h, w), bool); r[int(y0 + bh * .62):int(y0 + bh + 250 * q), int(max(x0 + bw * .25 - 40 * q, 0)):int(x0 + bw + 70 * q)] = True      # (below the shirt; to the left her sleeves reach further than her legs)
    m = (r & (b < 7.5) & (a < 7) & (L > 10) & (l != k)).astype(np.uint8); m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3))), cv2.MORPH_CLOSE, np.ones((9, 9)))
    n, l, s, c = cv2.connectedComponentsWithStats(m); keep = l == 1 + int(np.argmax(s[1:, 4]))
    return cv2.GaussianBlur(cv2.dilate(keep.astype(np.float32), np.ones((3, 3))), (0, 0), 1.6 * q)


def one(j):
    f, G, D, O, A, B, most = j; im = cv2.imread(f"{D}/{f:04d}.png"); m = cv2.resize(jeans(cv2.imread(f"{G}/{f:04d}.png")), im.shape[1::-1], interpolation=cv2.INTER_CUBIC).clip(0, 1)
    p = lab(im); L, a, b = cv2.split(p); w = m * most * np.clip((A + 1.5 - a) / 1.5, 0, 1)                  # (only what is greener than the denim: the floor seen between her legs isn't)
    mean = lambda c: cv2.GaussianBlur(c * m, (0, 0), 9) / (cv2.GaussianBlur(m, (0, 0), 9) + 1e-3)
    a, b = a + w * (A * np.clip(L / 14, .4, 1.3) - mean(a)), b + w * (B * np.clip(L / 14, .4, 1.3) - mean(b))
    cv2.imwrite(f"{O}/{f:04d}.png", np.clip(cv2.cvtColor(cv2.merge([L, a, b]), cv2.COLOR_LAB2BGR) * 255 + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1]); return float((w > .3).sum())


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); [ap.add_argument(x) for x in ("guide", "done", "out")]; ap.add_argument("first", type=int); ap.add_argument("last", type=int); ap.add_argument("--a", type=float, default=3.9); ap.add_argument("--b", type=float, default=6.3)
    ap.add_argument("--most", type=float, default=.85); z = ap.parse_args(); Path(z.out).mkdir(parents=True, exist_ok=True); cv2.setNumThreads(1)
    with ProcessPoolExecutor(12) as ex: n = list(ex.map(one, [(f, z.guide, z.done, z.out, z.a, z.b, z.most) for f in range(z.first, z.last + 1)]))
    print("DENIM", len(n), "frames, changed pixels", int(min(n)), "to", int(max(n)))
