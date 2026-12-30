"""M5: a guide whose floor is lit far brighter than the hall's (S6.2c: two hands over a floor that shines in the traced render and lies in the dark in the installed one): the light pass left a glow round the hands. The floor is
taken from the plain render of the same frames instead, before anything else; what is a hand and what is floor shows in how far apart the two renders are at each place.
  look_floor.py <traced frames> <plain frames> <out>"""
import sys
from pathlib import Path

import cv2
import numpy as np

a, b, o = (Path(x) for x in sys.argv[1:4])
o.mkdir(parents=True, exist_ok=False)
lin = lambda im: (im[:, :, :3].astype(np.float32) / 255) ** 2.2
for p in sorted(a.glob("*.png")):
    T = cv2.imread(str(p))[:, :, :3]
    h, w = T.shape[:2]
    P = cv2.resize(cv2.imread(str(b / p.name))[:, :, :3], (w, h), interpolation=cv2.INTER_CUBIC)
    r = cv2.GaussianBlur(lin(P).max(2), (0, 0), 1) / (cv2.GaussianBlur(lin(T).max(2), (0, 0), 1) + 1e-3)
    t = np.clip((r - .05) / .3, 0, 1)
    k = cv2.GaussianBlur(cv2.erode(t * t * (3 - 2 * t), np.ones((5, 5), np.uint8)), (0, 0), .8)      # (a little inside the edge, or the bright floor shows as a thin line round the hands)
    L = lin(T)
    gold = ((L[..., 2] > 30 * L[..., 0]) & (L[..., 2] > .08)).astype(np.uint8)                  # (the signet's face, black in the plain render)
    gold = cv2.morphologyEx(gold, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    k = np.maximum(k, cv2.GaussianBlur(gold.astype(np.float32), (0, 0), .6))[..., None]
    cv2.imwrite(str(o / p.name), np.clip(255 * (lin(T) * k + lin(P) * (1 - k)) ** (1 / 2.2) + .5, 0, 255).astype(np.uint8))
print("FLOOR", len(list(o.glob("*.png"))), o)
