"""M5: flicker taken out of a floor or wall (human interventions 139: "some flickering in the floor at the end, potentially due to sparkle from too few samples in the render"). The path-traced guide's noise is cleaned frame by
frame, so what is left of it changes from frame to frame, and the generator follows it. Our installed video of the same cut doesn't flicker: its movement (optical flow) says where every place was in the frames around, and where
that agrees (its own picture, carried over, is the same), the frames around are averaged in. People and whatever comes into view stay their own frame's.
  steady.py <frames> <installed frames> <out> [--reach 4] [--own .08] [--band lo,hi] [--still]     --own: for a finished take, how far (share of the light) it may differ from itself and still be steadied; --band: only detail between these widths (px at 1920) is steadied, for a finished take whose fine detail and grain should stay. PNG, the same names."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

FW, FH = 960, 540                                                                       # the size the movement is measured at
arg = lambda k, d: type(d)(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d


def ref(p):
    x = cv2.resize(cv2.imread(str(p))[:, :, :3], (FW, FH), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    return x, (np.clip(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), 0, 1) ** .6 * 255).astype(np.uint8)


def chain(I, f, step, reach, F, dis, G):
    """[(frame, where each place of f lies in it, how much it can be trusted)] outward from f"""
    pos, trust, o = G.copy(), np.ones((FH, FW), np.float32), []
    x0 = cv2.GaussianBlur(I[f][0], (0, 0), 1.5)
    for q in range(1, reach + 1):
        a, b = f + step * (q - 1), f + step * q
        if b not in I:
            break
        fl = dis.calc(I[a][1], I[b][1], None)
        back = dis.calc(I[b][1], I[a][1], None)
        d = cv2.remap(fl, pos, None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        n = pos + d
        r = cv2.remap(back, n, None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        inside = ((n[..., 0] > 0) & (n[..., 0] < FW - 1) & (n[..., 1] > 0) & (n[..., 1] < FH - 1)).astype(np.float32)
        pos = n
        same = np.abs(cv2.remap(cv2.GaussianBlur(I[b][0], (0, 0), 1.5), pos, None, cv2.INTER_LINEAR) - x0).max(2)
        t = inside * np.clip(1.5 - np.hypot(*np.moveaxis(d + r, 2, 0)), 0, 1) * np.clip(1.6 - same / (.012 + .05 * x0.max(2)), 0, 1)
        trust = np.minimum(trust, cv2.erode(t, np.ones((5, 5))))
        o.append((b, pos.copy(), cv2.GaussianBlur(trust, (0, 0), 1.5)))
    return o


def plane(pos, t, G):
    """the floor: what moves as one flat plane does (a homography through the lower half of the picture), 0 to 1"""
    m = t > .5
    m[:int(FH * .5)] = False
    ys, xs = np.nonzero(m)
    if len(ys) < 3000:
        return np.zeros((FH, FW), np.float32)
    i = np.random.default_rng(0).choice(len(ys), 3000, replace=False)
    M, _ = cv2.findHomography(G[ys[i], xs[i]], pos[ys[i], xs[i]], cv2.RANSAC, .4)
    if M is None:
        return np.zeros((FH, FW), np.float32)
    h = cv2.perspectiveTransform(G.reshape(1, -1, 2), M).reshape(FH, FW, 2)
    k = np.clip(2 - np.hypot(*np.moveaxis(pos - h, 2, 0)) / .5, 0, 1)
    k[:int(FH * .4)] = 0
    return cv2.GaussianBlur(cv2.erode(k, np.ones((7, 7))), (0, 0), 2)


def one(a):
    f, src, ins, out, reach, band, own = a
    near = 5                                                                            # beyond this many frames only the floor is averaged
    cv2.setNumThreads(1)
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    G = np.stack(np.meshgrid(np.arange(FW), np.arange(FH)), -1).astype(np.float32)
    F = range(f - reach, f + reach + 1)
    I = {g: ref(ins / f"{g:04d}.png") for g in F if (ins / f"{g:04d}.png").exists() and (src / f"{g:04d}.png").exists()}
    x = cv2.imread(str(src / f"{f:04d}.png"))[:, :, :3].astype(np.float32)
    H, W = x.shape[:2]
    k = W / FW
    s, n = x.copy(), np.ones((H, W, 1), np.float32)
    for step in (-1, 1):
        for b, pos, t in chain(I, f, step, reach, F, dis, G):
            p = (cv2.resize(pos, (W, H), interpolation=cv2.INTER_LINEAR) + .5) * k - .5
            y = cv2.remap(cv2.imread(str(src / f"{b:04d}.png"))[:, :, :3].astype(np.float32), p, None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            if "--still" in sys.argv:                                                   # a camera that stands still: whoever moves keeps their own frame's (S1.2: a small couple on the big floor was averaged into a ghost)
                t = t * cv2.GaussianBlur(cv2.erode(np.clip(1.6 - np.hypot(*np.moveaxis(pos - G, 2, 0)), 0, 1), np.ones((9, 9))), (0, 0), 2)
            t0, t = t, cv2.resize(t, (W, H), interpolation=cv2.INTER_LINEAR)
            if own:                                                                     # a finished take: only where it nearly agrees with itself too; faces, hair, hands and folds keep their own frame's
                yb, xb = (cv2.GaussianBlur(q, (0, 0), 2.5 * W / 1920) for q in (y, x))
                r = np.abs(yb - xb).max(2) / (xb.max(2) + 6)
                fl = cv2.resize(plane(pos, t0, G), (W, H), interpolation=cv2.INTER_LINEAR)
                o_ = own + (.9 - own) * fl if "--still" not in sys.argv else .08                                              # the floor is steadied whatever the generator makes of it; anybody on it isn't floor
                q = np.clip(2 - r / o_, 0, 1) * (1 if abs(b - f) <= near else fl)
                t = t * cv2.GaussianBlur(cv2.erode(q, np.ones((9, 9))), (0, 0), 4 * W / 1920)
            t = t[..., None]
            s += y * t
            n += t
    m = s / n
    if band:
        lo, hi = (float(v) * W / 1920 for v in band.split(","))
        d = m - x
        m = x + cv2.GaussianBlur(d, (0, 0), lo) - cv2.GaussianBlur(d, (0, 0), hi)
    cv2.imwrite(str(out / f"{f:04d}.png"), np.clip(m + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    return float((n - 1).mean() / (2 * reach))


if __name__ == "__main__":
    cv2.setNumThreads(1)
    src, ins, out = (Path(x) for x in sys.argv[1:4])
    out.mkdir(parents=True, exist_ok=False)
    J = [(int(p.stem), src, ins, out, arg("--reach", 4), arg("--band", ""), arg("--own", 0.0)) for p in sorted(src.glob("*.png"))]
    with ProcessPoolExecutor(12) as ex:
        t = list(ex.map(one, J))
    print("STEADY", len(J), "frames; of the frames around", round(100 * float(np.mean(t))), "% averaged in", out)
