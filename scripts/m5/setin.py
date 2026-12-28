"""M5: a wide still for the look, made in pieces (human interventions 135: "one or two characters in the crowded cut are still showing some CG looks in clothing and face"). In a wide picture each dancer has some 200 pixels, too few for
the image model to make a person of the render. So the still is rendered and generated a second time in pieces, two to three times larger, and the pieces set back into the wide one at their places: broad light from the wide still,
everything else from the piece. Within a piece, the people named by an outline may come from a freer pass of the same frames, and the rest from the pass that keeps the crowd's skin tones.
  setin.py <settings.json>   {"wide": <png>, "out": <png>, "pieces": [{"box": [x0, y0, x1, y1] at 1280 x 720, "base": <png>, "free": <png>, "outlines": [[[x, y], ..], ..] at 1280 x 720 of the piece, "ramp": [left, top, right, bottom]
in px at 1920, 0 = to the picture's edge, "keep": [x0, x1] at 1920, "whole": true where the piece is cut from another wide still}]}"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
rd = lambda p: cv2.imread(str(ROOT / p))[:, :, :3].astype(np.float32)
S = json.loads(Path(sys.argv[1]).read_text())
out = cv2.resize(rd(S["wide"]), (1920, 1080), interpolation=cv2.INTER_CUBIC)
wide = out.copy()
soft = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
for p in S["pieces"]:
    im, m = rd(p["base"]), None
    if p.get("free"):
        m = np.zeros(im.shape[:2], np.float32)
        for o in p["outlines"]:
            cv2.fillPoly(m, [np.array(o, np.int32)], 1.0)
        fr = rd(p["free"])
        k = soft(m, 25) + 1e-3                                                               # the freer pass at the other's exposure, around the people it gives
        g = (soft(im * m[:, :, None], 25) / k[:, :, None] + 4) / (soft(fr * m[:, :, None], 25) / k[:, :, None] + 4)
        g = np.repeat(np.clip(g.mean(2, keepdims=True), .8, 1.25), 3, 2)
        a = soft(m, 2.2)[:, :, None]
        im = im * (1 - a) + np.clip(fr * g, 0, 255) * a
    x0, y0, x1, y1 = (int(round(v * 1.5)) for v in p["box"])
    if p.get("whole"):                                                                        # the piece is cut from another wide still
        im = cv2.resize(im, (1920, 1080), interpolation=cv2.INTER_CUBIC)[y0:y1, x0:x1]
    im = cv2.resize(im, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    ref = wide[y0:y1, x0:x1]
    g = np.clip((soft(ref, 110) + 5) / (soft(im, 110) + 5), .6, 1.8)
    im = np.clip(im * g, 0, 255)
    h, w = im.shape[:2]
    l, t, r, b = p["ramp"]
    e = lambda n, q, s: np.ones(n, np.float32) if not s else np.clip((np.arange(n) if q == 0 else np.arange(n)[::-1]) / s, 0, 1).astype(np.float32)
    ax, ay = e(w, 0, l) * e(w, 1, r), e(h, 0, t) * e(h, 1, b)
    if p.get("keep"):
        X = np.arange(w) + x0
        ax = ax * np.clip((X - p["keep"][0]) / 40 + .5, 0, 1) * np.clip((p["keep"][1] - X) / 40 + .5, 0, 1)
    a = (ay[:, None] * ax[None])[:, :, None]
    a = a * a * (3 - 2 * a)
    if m is not None:                                                                         # an outlined person is never faded by the ramp
        a = np.maximum(a, soft(cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA), 2)[:, :, None])
    out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - a) + im * a
for q in S.get("tint", []):                                                                   # cloth brought back to the cast's colour: {"box": [x0, y0, x1, y1] at 1920, "ab": [a, b] added in Lab} on what is bluer than skin
    x0, y0, x1, y1 = q["box"]
    c = np.clip(out[y0:y1, x0:x1], 0, 255) / 255
    k = soft(((c[:, :, 0] > .78 * c[:, :, 2]) & (c.max(2) < .62)).astype(np.float32), 3)
    k = cv2.morphologyEx(k, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))[:, :, None]
    c = cv2.cvtColor(c.astype(np.float32), cv2.COLOR_BGR2LAB)
    c[:, :, 1:] += np.array(q["ab"], np.float32) * k * np.clip(c[:, :, :1] / 22, 0, 1)
    out[y0:y1, x0:x1] = np.clip(cv2.cvtColor(c, cv2.COLOR_LAB2BGR), 0, 1) * 255
Path(ROOT / S["out"]).parent.mkdir(parents=True, exist_ok=True)
cv2.imwrite(str(ROOT / S["out"]), np.clip(out + .5, 0, 255).astype(np.uint8))
print("SETIN", S["out"], len(S["pieces"]), "pieces")
