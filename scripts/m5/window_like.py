"""S2.6, "Sticky fingers on the glass": a thumbs-up, drawn with a finger in the fog on the hall window (human interventions 167; the brief had her fingertips there). Made here, not generated: the panes fog up (the street behind
goes soft and pale in the hall's amber light, more toward the sill), the finger's strokes are clear glass with beads of water along their edges, and a few runs come down from them, one still moving. The dark apartment window
across the street (undercurrent) stays in the clear upper part, beside the drawing.
  .venv/bin/python scripts/m5/window_like.py <folder of the finished frames> <out folder> [frames a-b]"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

A, B, W, H = 879, 938, 1920, 1080
PANES = [(-40, 592), (660, 1446)]                                          # the glass, left and right of the bar (x, 1920 wide)
AT, SIZE = (1008, 392), 414                                                 # the drawing's corner and size
# a like: outline, cuff, the three lines between the fingers (0 to 100)
HAND = [(33, 50), (41, 45), (49, 35), (53, 23), (54, 12), (59, 7), (66, 10), (69, 20), (67, 31), (64, 40), (78, 40), (90, 41), (95, 47), (91, 53), (95, 59), (92, 66), (94, 72), (89, 78), (89, 84), (82, 91), (66, 93), (48, 92), (33, 87)]
CUFF = [(8, 49), (24, 48), (25, 70), (24, 92), (9, 92), (7, 70), (8, 49)]
LINES = [[(74, 54), (90, 54)], [(76, 66.5), (91, 66.5)], [(75, 79), (88, 79)]]
RUNS = [((12, 93), 84, 9, 0), ((52, 93), 104, 11, 40), ((71, 93), 56, 8, 0), ((23, 92), 34, 7, 0)]       # (where, how long, how wide, how far it still runs in the shot)


def curve(p, n=24):
    """a smooth line through the points (Catmull-Rom)"""
    p = np.array(p, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o = []
    for i in range(1, len(q) - 2):
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        o.append(.5 * (2 * q[i] + (q[i + 1] - q[i - 1]) * t + (2 * q[i - 1] - 5 * q[i] + 4 * q[i + 1] - q[i + 2]) * t ** 2 + (3 * q[i] - q[i - 1] - 3 * q[i + 1] + q[i + 2]) * t ** 3))
    return np.vstack([*o, p[-1:]])


def noise(g, s, shape=(H, W)):
    n = cv2.GaussianBlur(g.normal(0, 1, (shape[0] // 2, shape[1] // 2)).astype(np.float32), (0, 0), s / 2); return cv2.resize(n / n.std(), shape[::-1], interpolation=cv2.INTER_CUBIC)


def strokes(f):
    """how clear the glass is wiped (0 to 1) in frame f"""
    g = np.random.default_rng(41); m = np.zeros((H, W), np.float32); at = lambda p: np.array(p) * SIZE / 100 + AT
    for k, (line, w) in enumerate([(HAND, 30), (CUFF, 27), *((l, 19) for l in LINES)]):
        c = at(curve(line)); u = np.linspace(0, 1, len(c)); r = w / 2 * (1 + .10 * np.sin(u * 17 + k) + .06 * np.sin(u * 41 + 2 * k))
        c += np.stack([np.sin(u * 9 + k), np.cos(u * 7 + 2 * k)], 1) * 2.2                      # (a hand's wobble)
        for (x, y), q in zip(c, r):
            cv2.circle(m, (int(x * 16), int(y * 16)), int(q * 16), 1.0, -1, cv2.LINE_AA, 4)
    for (p, n, w, go) in RUNS:
        x, y = at(p); n = n + go * (f - A) / (B - A); yy = np.arange(0, n, 1.5); xx = x + 2.2 * np.sin(yy / 23 + x) + 1.2 * np.sin(yy / 9)
        for a, b in zip(xx, yy): cv2.circle(m, (int(a * 16), int((y + b) * 16)), int(w / 2 * (1 - .25 * b / n) * 16), .85, -1, cv2.LINE_AA, 4)
        cv2.ellipse(m, (int(xx[-1]), int(y + n)), (int(w * .72), int(w * .95)), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    return m


def one(q):
    src, dst, f = q; cv2.setNumThreads(1); g = np.random.default_rng(412)
    im = cv2.imread(str(src / f"{f:04d}.png"))[:, :, :3].astype(np.float32); h, w = im.shape[:2]
    im = im if w == W else cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4)
    yy, xx = np.mgrid[:H, :W].astype(np.float32)
    pane = sum(np.clip((xx - a) / 7, 0, 1) * np.clip((b - xx) / 7, 0, 1) for a, b in PANES)
    fog = .50 + .36 * np.clip((yy - 330) / 560, 0, 1) + .05 * noise(g, 150) + .035 * noise(g, 38)
    fog -= .36 * np.exp(-(((xx - 960) / 165) ** 4 + ((yy - 520) / 260) ** 4))                      # (clearer where the apartment window is)
    fog = np.clip(fog, .10, .90)
    s = strokes(f); s = cv2.GaussianBlur(s, (0, 0), 1.5)
    rim = np.clip(cv2.GaussianBlur(s, (0, 0), 4.5) - s * .9, 0, 1) * np.clip(.55 + 1.0 * noise(g, 3.0), 0, 2.6)      # (the water the finger pushed aside, in beads)
    d = fog * (1 - .93 * s) * pane
    soft = cv2.GaussianBlur(im, (0, 0), 17)
    drops = 1 + .03 * noise(g, 1.6)
    milk = (soft * .60 + np.float32([24, 55, 88]) * (.72 + .50 * np.clip((yy - 250) / 500, 0, 1))[..., None]) * drops[..., None]
    o = im * (1 - d[..., None]) + milk * d[..., None]
    lit = np.float32([34, 78, 124]) * (rim * pane)[..., None] * .95
    o = o + lit
    o = cv2.GaussianBlur(o, (0, 0), .8) * pane[..., None] + im * (1 - pane[..., None])
    o += np.random.default_rng(1000 + f).normal(0, 1.1, (H, W, 1)) * pane[..., None]                   # (the film's grain, which the fog had smoothed away)
    cv2.imwrite(str(dst / f"{f:04d}.png"), np.clip(o + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])


if __name__ == "__main__":
    src, dst = Path(sys.argv[1]), Path(sys.argv[2]); a, b = (int(v) for v in sys.argv[3].split("-")) if len(sys.argv) > 3 else (A, B); dst.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(6) as ex: list(ex.map(one, [(src, dst, f) for f in range(a, b + 1)]))
    print("LIKE", dst, b - a + 1)
