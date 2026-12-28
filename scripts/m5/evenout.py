"""M5: a long take made in pieces, kept at one contrast and colour (after level.py). Each 1080p piece starts from the last frame of the piece before and comes out a little harder and more coloured, so it adds up. With a still
camera the drift can be measured where nothing in our render ever moves: per frame, for lightness and both colour axes and for each size of detail, how much stronger the still parts of the room are than in the first frames; that
gain is taken out of the whole picture, smoothed over time but not across the joins. look5.py does the same to the frame a piece starts from (an arm's "even"), so that little is left to add up.
  evenout.py <frames> <render frames> <out> --ref a-b --joins 617,713,809,905"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

arg = lambda k: sys.argv[sys.argv.index(k) + 1]
S = (0, 1.5, 3, 6, 12, 24, 48)                                                               # detail between these widths (px at 1920)
if __name__ == "__main__":
    src, ren, out = (Path(x) for x in sys.argv[1:4])
    F = sorted(int(p.stem) for p in src.glob("*.png"))


def split(im):
    x = cv2.cvtColor(im[:, :, :3].astype(np.float32) / 255, cv2.COLOR_BGR2LAB)
    g = [x] + [cv2.GaussianBlur(x, (0, 0), s) for s in S[1:]]
    return [g[i] - g[i + 1] for i in range(len(S) - 1)], g[-1]


def bands(f): return split(cv2.imread(str(src / f"{f:04d}.png")))


def rms(b, m): return np.array([[float(np.sqrt((x[..., c][m] ** 2).mean())) for c in range(3)] for x in b])


def one(im, refs, m):
    """a hand-over frame (1920 x 1080) with its detail as strong as in the reference frames, where the room is still"""
    b, low = split(im)
    k = np.clip(np.mean([rms(split(q)[0], m) for q in refs], 0) / rms(b, m), .4, 1.15)
    return np.clip(cv2.cvtColor(low + sum(x * np.float32(k[i]) for i, x in enumerate(b)), cv2.COLOR_LAB2BGR) * 255 + .5, 0, 255).astype(np.uint8)


def still(ren, F):
    """where the render never changes (its frames every 8, at half size), a little in from the edges"""
    I = np.stack([cv2.cvtColor(cv2.resize(cv2.imread(str(ren / f"{f:04d}.png"))[:, :, :3], (640, 360), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32) for f in F[::8]])
    m = (np.percentile(I, 95, 0) - np.percentile(I, 5, 0) < 2.5).astype(np.uint8)
    m = cv2.erode(cv2.resize(m, (1920, 1080), interpolation=cv2.INTER_NEAREST), np.ones((25, 25), np.uint8)) > 0
    return m


def stat(a):
    return rms(bands(a[0])[0], a[1])


def make(a):
    f, k = a
    b, low = bands(f)
    y = low + sum(x * np.float32(k[i]) for i, x in enumerate(b))
    cv2.imwrite(str(out / f"{f:04d}.png"), np.clip(cv2.cvtColor(y, cv2.COLOR_LAB2BGR) * 255 + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])


if __name__ == "__main__":
    cv2.setNumThreads(1)
    m = still(ren, F)
    print("EVENOUT still part of the picture", round(100 * float(m.mean()), 1), "%", flush=True)
    a, b = (int(v) for v in arg("--ref").split("-"))
    J = [F[0]] + [int(v) for v in arg("--joins").split(",")] + [F[-1] + 1]
    out.mkdir(parents=True)
    with ProcessPoolExecutor(12) as ex:
        T = np.array(list(ex.map(stat, [(f, m) for f in F], chunksize=4)))
        R = T[[i for i, f in enumerate(F) if a <= f <= b]].mean(0)
        G = R / T
        for q, w in zip(J, J[1:]):                                                           # within a piece the gain runs smoothly (a straight line through it)
            i = [n for n, f in enumerate(F) if q < f <= w] if q != F[0] else [n for n, f in enumerate(F) if f <= w]
            t = np.linspace(-1, 1, len(i))
            A = np.stack([np.ones_like(t), t], 1)
            G[i] = np.einsum("ij,jkl->ikl", A, np.einsum("ij,jkl->ikl", np.linalg.pinv(A), G[i]))
        G = np.clip(G, .4, 1.15)
        list(ex.map(make, zip(F, G), chunksize=4))
    for f in (F[0], *J[1:-1], F[-1]):
        g = G[F.index(f)]
        print("EVENOUT", f, "gain by detail size, lightness", g[:, 0].round(2).tolist(), "colour", g[:, 1:].mean(1).round(2).tolist())
