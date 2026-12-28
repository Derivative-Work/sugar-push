"""M5: the light and colour of a take made in pieces, brought back to the half-size take it was made over (human interventions 134): each piece starts from the last frame of the one before, and each comes out a little darker
and redder. Every frame's broad light and colour (all that is wider than about 40 px) is taken from the half-size take, its detail kept. Usage: .venv/bin/python -I scripts/m5/level.py <frames> <half-size frames> <out>"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np


def level(im, ref, s=40):
    H, W = im.shape[:2]
    a, b = im[:, :, :3].astype(np.float32) + 6, cv2.resize(ref[:, :, :3], (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) + 6
    q = lambda x: cv2.resize(cv2.GaussianBlur(cv2.resize(x, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), s * W / 1920 / 4), (W, H), interpolation=cv2.INTER_LINEAR)
    return np.clip(a * np.clip(q(b) / q(a), .6, 1.7) - 6 + .5, 0, 255).astype(np.uint8)


def one(a):
    p, h, o = a
    cv2.setNumThreads(1)
    cv2.imwrite(str(o / p.name), level(cv2.imread(str(p)), cv2.imread(str(h / p.name))), [cv2.IMWRITE_PNG_COMPRESSION, 1])


if __name__ == "__main__":
    src, half, out = (Path(x) for x in sys.argv[1:4])
    out.mkdir(parents=True, exist_ok=False)
    with ProcessPoolExecutor(12) as ex:
        n = len(list(ex.map(one, [(p, half, out) for p in sorted(src.glob("*.png"))])))
    print("LEVEL", n, out, flush=True)
