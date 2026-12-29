"""M5: a video codec's own mistakes, on purpose (human interventions 142: "digital video compression artifacts?"): the hands stick together because the decoder goes on without the correction it needs. Nothing is painted. It is what
a real decoder does with a damaged stream: each block of the picture (16 x 16, as in H.264) is fetched from the picture before, moved by the block's motion vector; the residual, which would put it right, arrives only in part.
  - where: near the two skins (their masks), wider as the shot goes on; elsewhere the picture is untouched
  - vectors: measured block by block between the true pictures, on a quarter of the size, whole pixels; quantised as a starved encoder does it (blocks of one object share a vector)
  - never redder than what is really there within 40 px (nothing beside the hands may read as a wound), and the block edges softened as a decoder's own filter does
  - residual: DCT 8 x 8 of (true - predicted), quantised with step q, and lost altogether in a share of the blocks for some frames
  .venv/bin/python scripts/m5/mosh.py <in dir> <hers dir> <his dir> <out dir> --ramp f0-f1 [--q 40] [--loss 0.6] [--reach 90] [--seed 41]
  blockier (human interventions 144): --n 48 the block's side in px, --d 24 the transform's side, --raw no smoothing over the block edges, --on 0.1 a block counts with that share of skin (so the outline breaks into squares too),
  --chroma one colour a block"""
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


def tiles(a):
    """--tiles (human interventions 144: "blockier compression"): a video starved of bits, as its decoder shows it. The hands in squares: large ones (--n) where the skin is even, quarters of them at edges; each keeps its mean and a
    few of the lowest waves of its picture, coarsely stepped, and one colour (so where her skin and his meet, they share squares); single squares stick for some frames, moved on with the hand or left where they were. Every square
    comes from the true picture again and again, so nothing tears; and none is redder than the skin really is"""
    arg = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d
    src, A, B, out = map(Path, a[1:5])
    f0, f1 = map(int, arg("--ramp", "0-1").split("-"))
    n, q, stick, thr = arg("--n", 48), arg("--q", 60.), arg("--stick", .10), arg("--on", .12)
    rng = np.random.default_rng(arg("--seed", 41))
    out.mkdir(parents=True, exist_ok=False)
    global N
    N = n
    C = {s: cv2.dct(np.eye(s, dtype=np.float32), flags=cv2.DCT_ROWS).T for s in (n, n // 2, n // 4)}
    ycc = lambda x: cv2.cvtColor(x.astype(np.float32) / 255, cv2.COLOR_BGR2YCrCb) * 255
    bgr = lambda x: np.clip(cv2.cvtColor(x / 255, cv2.COLOR_YCrCb2BGR) * 255 + .5, 0, 255).astype(np.uint8)
    prev = last = left = kind = None
    spread, noise = arg("--spread", 0.), 0

    def coded(t, s, u):
        """one square: its mean, a few waves, stepped"""
        D = C[s]
        k = D @ t[..., 0] @ D.T
        f = np.add.outer(np.arange(s), np.arange(s)).astype(np.float32)
        st = (2 + q * u) * s / 16 * (.45 + .55 * f ** 1.2)
        st[0, 0] = (1 + 7 * u) * s                                                          # (the mean in steps of up to 8 levels)
        k = np.sign(k) * np.floor(np.abs(k) / st + .42) * st
        k[f > (6 if u < .5 else 3)] *= 1 - u
        z = np.empty_like(t)
        z[..., 0] = np.clip(D.T @ k @ D, t[..., 0].min() - 4, t[..., 0].max() + 4)
        z[..., 1:] = t[..., 1:] * (1 - u) + t[..., 1:].mean((0, 1)) * u
        return z

    for f in sorted(int(p.stem) for p in src.glob("*.png")):
        T = cv2.imread(str(src / f"{f:04d}.png"))[:, :, :3]
        H, W = T.shape[:2]
        h, w = H // n * n, W // n * n
        u = float(np.clip((f - f0) / (f1 - f0), 0, 1))
        Y = ycc(T[:h, :w])
        Z = Y.copy()
        if u > 0:
            hers, his = (cv2.resize(cv2.imread(str(d / f"{f:04d}.png"))[:, :, 0], (W, H)) > 140 for d in (A, B))
            if np.isscalar(noise):
                noise = rng.random((h // n, w // n))
            both = cv2.dilate((hers | his).astype(np.uint8), np.ones((7, 7), np.uint8))
            r = int(40 + 150 * u)
            e = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
            near = cv2.dilate(hers.astype(np.uint8), e) & cv2.dilate(his.astype(np.uint8), e)
            cov = blocks(both[:h, :w, None]).mean((2, 3, 4))
            on = (cov > thr) & (blocks((near & both)[:h, :w, None]).mean((2, 3, 4)) > .02)
            core = on
            if spread:                                                                      # weaker and weaker into the sleeves and what is behind: the video fails there, not a censor's mosaic on the hands
                d_ = cv2.distanceTransform(1 - np.kron(core, np.ones((n, n))).astype(np.uint8), cv2.DIST_L2, 5) if core.any() else np.full((h, w), 1e6, np.float32)
                g_ = np.clip(1 - blocks(d_[..., None]).mean((2, 3, 4)) / (spread * (.3 + .7 * u)), 0, 1) ** 1.3 * (.75 + .5 * noise)
                far = np.where(core, 1.0, np.clip(g_ * .8, 0, .8)) * u
                on = far > .10
            else:
                far = np.where(core, u, 0)
            v = vectors(last[:h, :w], T[:h, :w]) if last is not None else np.zeros(on.shape + (2,), np.int32)
            if left is None:
                left, kind = np.zeros(on.shape, np.int32), np.zeros(on.shape, np.int32)
            new = on & (left == 0) & (rng.random(on.shape) < stick * far)
            left = np.where(new, rng.integers(3, 9, on.shape), np.maximum(left - 1, 0))
            kind = np.where(new, rng.random(on.shape) < .3, kind)                           # (three in ten stay where they are)
            top = np.percentile(Y[..., 1][both[:h, :w] > 0], 90)
            for y, x in np.argwhere(on):
                a_, b_ = y * n, x * n
                t = Y[a_:a_ + n, b_:b_ + n]
                z = None
                if left[y, x] and prev is not None:
                    dx, dy = (0, 0) if kind[y, x] else v[y, x]
                    sy, sx = np.clip(a_ + dy, 0, h - n), np.clip(b_ + dx, 0, w - n)
                    z = prev[sy:sy + n, sx:sx + n].copy()
                    if np.abs(z.mean((0, 1)) - t.mean((0, 1))).max() > 14 or z[..., 0].min() < t[..., 0].min() - 18:      # (a stuck square that has nothing to do with what is there any more is sent again)
                        z, left[y, x] = None, 0
                if z is not None:
                    pass
                elif (cov[y, x] > .93 or cov[y, x] < .02) and t[..., 0].std() < 16:
                    z = coded(t, n, float(far[y, x]))
                else:
                    z = np.empty_like(t)
                    s = n // 2
                    for i in (0, s):
                        for j in (0, s):
                            p = t[i:i + s, j:j + s]
                            if p[..., 0].std() < 20 or n < 40:
                                z[i:i + s, j:j + s] = coded(p, s, float(far[y, x]))
                            else:
                                for i2 in (0, s // 2):
                                    for j2 in (0, s // 2):
                                        z[i + i2:i + i2 + s // 2, j + j2:j + j2 + s // 2] = coded(p[i2:i2 + s // 2, j2:j2 + s // 2], s // 2, float(far[y, x]))
                if cov[y, x] > .02:
                    z[..., 1] = np.minimum(z[..., 1], top)
                Z[a_:a_ + n, b_:b_ + n] = np.clip(z, 0, 255)
        O = T.copy()
        if u > 0:
            m = np.kron(on, np.ones((n, n), bool))
            O[:h, :w][m] = bgr(Z)[m]
        cv2.imwrite(str(out / f"{f:04d}.png"), O, [cv2.IMWRITE_PNG_COMPRESSION, 1])
        prev, last = Z, T
    print("MOSH tiles", out)


def main():
    a = sys.argv
    if "--tiles" in a:
        return tiles(a)
    arg = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d
    src, A, B, out = map(Path, a[1:5])
    f0, f1 = map(int, arg("--ramp", "0-1").split("-"))
    q, loss, reach, rng = arg("--q", 40.), arg("--loss", .6), arg("--reach", 90), np.random.default_rng(arg("--seed", 41))
    out.mkdir(parents=True, exist_ok=False)
    F = sorted(int(p.stem) for p in src.glob("*.png"))
    global N
    N = arg("--n", 16)
    d_, raw, thr, flat = arg("--d", 8), "--raw" in a, arg("--on", .3), "--chroma" in a
    D = cv2.dct(np.eye(d_, dtype=np.float32))                                               # (a mistake kept as the human saw it in version B: in two dimensions this is the unit matrix, so the residual was cut pixel by pixel, not wave by wave)
    wt = 1 + .7 * np.add.outer(np.arange(d_), np.arange(d_)).astype(np.float32)               # fine detail is thrown away first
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
            on = blocks((near & skin)[..., None]).mean((2, 3, 4)) > thr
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
                    for by in range(0, N, d_):
                        for bx in range(0, N, d_):
                            for ch in range(3):
                                if flat and ch:                                             # (the colour of the whole block as one)
                                    if by == bx == 0:
                                        z[..., ch] = tru[Y:Y + N, X:X + N, ch].mean()
                                    continue
                                k = D @ res[by:by + d_, bx:bx + d_, ch] @ D.T
                                s8 = st * wt * (1 if ch == 0 else .7)
                                z[by:by + d_, bx:bx + d_, ch] += D.T @ (np.trunc(k / s8 + np.sign(k) / 6) * s8) @ D
                Z[Y:Y + N, X:X + N] = z
            Z[..., 1] = np.minimum(Z[..., 1], hi)
            m = cv2.resize(on.astype(np.float32), (w, h), interpolation=cv2.INTER_NEAREST)
            for ax in () if raw else (0, 1):                                                 # the decoder's filter over the block edges: two pixels either side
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
