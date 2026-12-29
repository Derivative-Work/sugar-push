"""M5: nothing on anybody may read as a wound (brief; human interventions 139): every finished cut of the look searched for small places that are pinker or redder than what is round them and than our own render is there. Lists
the strongest per cut and makes a sheet of them to be looked at by eye; it judges nothing itself, and it is no proof: it did not find the one
known case (pink slits on plum trousers in S2.7). Every cut is still to be looked at at full size (decisions 259).
  .venv/bin/python scripts/m5/redscan.py <sheet.png> <cut> ...   [--step 3] [--top 6]"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
O = ROOT / "renders/m5/look"
C = json.loads((ROOT / "config/m5_look.json").read_text())["shots"]


def a_(im):
    """how pink, against how bright (dark places count less)"""
    x = cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2LAB)
    return x[..., 1], x[..., 0]


def one(q):
    s, f = q
    cv2.setNumThreads(1)
    F = cv2.resize(cv2.imread(str(O / f"final/{s}/{f:04d}.png")), (1280, 720), interpolation=cv2.INTER_AREA)
    G = cv2.resize(cv2.imread(str(O / f"light/{s}/{f:04d}.png"))[:, :, :3], (1280, 720), interpolation=cv2.INTER_AREA)
    (a, L), (g, _) = a_(F), a_(G)
    b = lambda x, r: cv2.GaussianBlur(x, (0, 0), r)
    A = b(a, 1.5)
    ring = [np.roll(A, (int(round(22 * np.sin(t))), int(round(22 * np.cos(t)))), (0, 1)) for t in np.arange(8) * np.pi / 4]
    n = np.sort(np.stack(ring), 0)                                                          # shut in: pinker than nearly every place 22 px away (a hand or an ear at the edge of somebody isn't)
    d = [b(np.roll(b(L, 1.5), (int(round(22 * np.sin(t))), int(round(22 * np.cos(t)))), (0, 1)), 1) for t in np.arange(8) * np.pi / 4]
    lit = np.clip((np.sort(np.stack(d), 0)[2] - 5) / 8, 0, 1)                                # and the cloth or skin round it is lit, not a dark gap
    m = np.minimum(A - n[6], A - b(g, 4) + 3) * np.clip((b(L, 2) - 6) / 10, 0, 1) * lit
    m[:12], m[-12:], m[:, :12], m[:, -12:] = -99, -99, -99, -99
    o = []
    for _ in range(4):
        _, v, _, (x, y) = cv2.minMaxLoc(m)
        o.append((round(float(v), 1), s, f, x, y))
        cv2.circle(m, (x, y), 40, -99, -1)
    return o


if __name__ == "__main__":
    arg = lambda k, d: int(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
    st, top = arg("--step", 3), arg("--top", 6)
    cuts = [x for x in sys.argv[2:] if x in C]
    J = [(s, f) for s in cuts for f in range(C[s]["cut"][0], C[s]["cut"][1] + 1, st)]
    with ProcessPoolExecutor(12) as ex:
        R = [r for q in ex.map(one, J) for r in q]
    rows = []
    for s in cuts:
        pick = []
        for r in sorted((r for r in R if r[1] == s), reverse=True):
            if all(abs(r[2] - p[2]) > 12 or np.hypot(r[3] - p[3], r[4] - p[4]) > 70 for p in pick):
                pick.append(r)
            if len(pick) == top:
                break
        print(s, [(r[0], r[2], int(r[3] * 1.5), int(r[4] * 1.5)) for r in pick])
        t = []
        for v, _, f, x, y in pick:
            im = cv2.imread(str(O / f"final/{s}/{f:04d}.png"))
            im = cv2.copyMakeBorder(im, 110, 110, 110, 110, cv2.BORDER_REPLICATE)
            X, Y = int(x * 1.5) + 110, int(y * 1.5) + 110
            c = cv2.resize(im[Y - 110:Y + 110, X - 110:X + 110], (300, 300), interpolation=cv2.INTER_CUBIC)
            t.append(cv2.putText(np.clip((c / 255.) ** .7 * 255, 0, 255).astype(np.uint8), f"{s} {f} {v}", (5, 16), 0, .45, (0, 255, 255), 1))
        rows.append(np.hstack(t))
    cv2.imwrite(sys.argv[1], np.vstack(rows))
