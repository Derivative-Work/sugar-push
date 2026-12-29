"""M5: a video codec's own mistakes, on purpose (human interventions 142: "digital video compression artifacts?"): the hands stick together because the decoder goes on without the correction it needs. Nothing is painted. It is what
a real decoder does with a damaged stream: each block of the picture (16 x 16, as in H.264) is fetched from the picture before, moved by the block's motion vector; the residual, which would put it right, arrives only in part.
  - where: near the two skins (their masks), wider as the shot goes on; elsewhere the picture is untouched
  - vectors: measured block by block between the true pictures, on a quarter of the size, whole pixels; quantised as a starved encoder does it (blocks of one object share a vector)
  - never redder than what is really there within 40 px (nothing beside the hands may read as a wound), and the block edges softened as a decoder's own filter does
  - residual: DCT 8 x 8 of (true - predicted), quantised with step q, and lost altogether in a share of the blocks for some frames
  .venv/bin/python scripts/m5/mosh.py <in dir> <hers dir> <his dir> <out dir> --ramp f0-f1 [--q 40] [--loss 0.6] [--reach 90] [--seed 41]"""
import sys
from pathlib import Path

import cv2
import numpy as np

N = 16


def blocks(a):
    h, w = a.shape[:2]
    return a.reshape(h // N, N, w // N, N, -1).swapaxes(1, 2)


def vectors(p, c, R=6):
    """for each block of c the shift into p with the least difference (full search at a quarter of the size)"""
    s = 4
    P, K = (cv2.resize(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), None, fx=1 / s, fy=1 / s, interpolation=cv2.INTER_AREA).astype(np.float32) for x in (p, c))
    n = N // s
    h, w = K.shape
    best = np.full((h // n, w // n), 1e9, np.float32)
    v = np.zeros((h // n, w // n, 2), np.int32)
    for dy in range(-R, R + 1):
        for dx in range(-R, R + 1):
            d = np.abs(K - cv2.warpAffine(P, np.float32([[1, 0, -dx], [0, 1, -dy]]), (w, h), borderMode=cv2.BORDER_REPLICATE))
            e = cv2.resize(cv2.blur(d, (3 * n, 3 * n)), (w // n, h // n), interpolation=cv2.INTER_AREA) + .15 * (abs(dx) + abs(dy))
            m = e < best
            best[m] = e[m]
            v[m] = (dx * s, dy * s)
    return v


def main():
    a = sys.argv
    arg = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d
    src, A, B, out = map(Path, a[1:5])
    f0, f1 = map(int, arg("--ramp", "0-1").split("-"))
    q, loss, reach, rng = arg("--q", 40.), arg("--loss", .6), arg("--reach", 90), np.random.default_rng(arg("--seed", 41))
    out.mkdir(parents=True, exist_ok=False)
    F = sorted(int(p.stem) for p in src.glob("*.png"))
    D = cv2.dct(np.eye(8, dtype=np.float32))
    wt = 1 + .7 * np.add.outer(np.arange(8), np.arange(8)).astype(np.float32)               # fine detail is thrown away first
    ycc = lambda x: cv2.cvtColor(x.astype(np.float32) / 255, cv2.COLOR_BGR2YCrCb) * 255
    bgr = lambda x: np.clip(cv2.cvtColor(x / 255, cv2.COLOR_YCrCb2BGR) * 255 + .5, 0, 255).astype(np.uint8)
    prev = last = None
    lost = None
    for f in F:
        T = cv2.imread(str(src / f"{f:04d}.png"))[:, :, :3]
        H, W = T.shape[:2]
        h, w = H // N * N, W // N * N
        u = float(np.clip((f - f0) / (f1 - f0), 0, 1))
        if prev is None or u == 0:
            O = T.copy()
        else:
            hers, his = (cv2.resize(cv2.imread(str(d / f"{f:04d}.png"))[:, :, 0], (W, H)) > 140 for d in (A, B))
            r = int(20 + reach * u)
            e = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
            near = (cv2.dilate(hers.astype(np.uint8), e) & cv2.dilate(his.astype(np.uint8), e))[:h, :w]
            skin = cv2.dilate((hers | his).astype(np.uint8), np.ones((9, 9), np.uint8))[:h, :w]                # (the hands themselves, not the dark behind them)
            on = blocks((near & skin)[..., None]).mean((2, 3, 4)) > .3
            v = vectors(last[:h, :w], T[:h, :w])
            O = T.copy()
            pic = prev
            tru = ycc(T[:h, :w])
            Z = tru.copy()
            hi = cv2.dilate(cv2.GaussianBlur(tru[..., 1], (0, 0), 3), np.ones((81, 81), np.uint8))
            if lost is None:
                lost = np.zeros(on.shape, np.int32)
            hit = (rng.random(on.shape) < loss * u * .35) & (lost == 0)
            lost = np.where(hit, rng.integers(3, 13, on.shape), np.maximum(lost - 1, 0))
            for y, x in np.argwhere(on):
                dx, dy = v[y, x]
                Y, X = y * N, x * N
                sy, sx = np.clip(Y + dy, 0, h - N), np.clip(X + dx, 0, w - N)
                p = pic[sy:sy + N, sx:sx + N]
                if lost[y, x]:
                    z = p
                else:                                                                       # the residual, coarsely
                    res = tru[Y:Y + N, X:X + N] - p
                    st = 4 + q * u
                    z = p.copy()
                    for by in (0, 8):
                        for bx in (0, 8):
                            for ch in range(3):
                                k = D @ res[by:by + 8, bx:bx + 8, ch] @ D.T
                                s8 = st * wt * (1 if ch == 0 else .7)
                                z[by:by + 8, bx:bx + 8, ch] += D.T @ (np.trunc(k / s8 + np.sign(k) / 6) * s8) @ D
                Z[Y:Y + N, X:X + N] = z
            Z[..., 1] = np.minimum(Z[..., 1], hi)
            m = cv2.resize(on.astype(np.float32), (w, h), interpolation=cv2.INTER_NEAREST)
            for ax in (0, 1):                                                                # the decoder's filter over the block edges: two pixels either side
                E = np.arange(N, Z.shape[ax], N)
                L, Q = np.take(Z, E - 1, ax), np.take(Z, E, ax)
                dl = (Q - L) / 4
                for i, s in ((E - 1, 1), (E, -1)):
                    if ax == 0:
                        Z[i] += s * dl * m[i][..., None]
                    else:
                        Z[:, i] += s * dl * m[:, i][..., None]
            O[:h, :w] = np.where(m[..., None] > 0, bgr(Z), O[:h, :w])
            state = Z
        cv2.imwrite(str(out / f"{f:04d}.png"), O, [cv2.IMWRITE_PNG_COMPRESSION, 1])
        prev, last = (state if prev is not None and u > 0 else ycc(T[:h, :w])), T
    print("MOSH", len(F), "frames", out)


if __name__ == "__main__":
    main()
