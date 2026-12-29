"""M5: the skin of one sharp still carried over a whole take (human interventions 142; as the ending's, scratch/m5_review/r48/carry48.py). Each pixel of the sculpted hands knows which point of the undeformed skin it shows
(look51.py "rest", 32-bit floats). The still's fine play of light and colour (creases, tendons, pores, redness: what is finer than about 8 mm) is looked up there and laid on the take's hands, in the take's own light; the
take's hands lie a few pixels beside the render's, so the lookup follows the flow between the two; and where the hands move fast it is blurred as the camera blurs them.
  carry(frame number, picture (BGR uint8, 1920 wide), layout picture, K) -> picture;  K = load(key dir, still, frame, rest dir, gain)
  .venv/bin/python scripts/m5/handcarry.py <key dir> <still> <frame> <rest dir> <in dir> <layout dir> <out dir> a-b [gain]"""
import os
import sys
from pathlib import Path

os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
import cv2  # noqa: E402
import numpy as np  # noqa: E402

E = .004
REACH = .0035
lin = lambda c: np.clip(c.astype(np.float32) / 255, 0, 1) ** 2.2
dis = lambda x: np.clip(255 * np.clip(x, 0, 1) ** (1 / 2.2) + .5, 0, 255).astype(np.uint8)


def rest(d, f):
    p = next(iter(sorted(Path(d).glob(f"**/{f:04d}.exr"))), None)
    a = cv2.imread(str(p), cv2.IMREAD_UNCHANGED)[:, :, ::-1].astype(np.float32)
    return a, a.min(2) > .2


def mblur(x, s):
    """a mean blur of an image over a mask-free field, by channel"""
    return cv2.GaussianBlur(x, (0, 0), s)


def jumps(P, m, d=.004):
    """where the undeformed skin jumps between neighbouring pixels: one part of a hand before another, or the join"""
    j = np.zeros(m.shape, np.uint8)
    for ax in (0, 1):
        q = np.abs(np.diff(P, axis=ax)).max(2) > d
        a = np.zeros_like(j)
        if ax == 0:
            a[1:] |= q
            a[:-1] |= q
        else:
            a[:, 1:] |= q
            a[:, :-1] |= q
        j |= a
    return j & m.astype(np.uint8)


def load(key, still, frame, restdir, gain=1.0, skip=(), broad=17):
    from scipy.spatial import cKDTree
    P, m = rest(Path(key) / "rest", frame)
    c = Path(key) / f"{frame}_clean.png"
    R, S = lin(cv2.imread(str(c if c.exists() else next(Path(key).glob(f"codex/*/{frame}.png"))))[:, :, :3]), lin(cv2.imread(str(still))[:, :, :3])
    lq = np.log(np.clip((S + E) / (R + E), 1 / 6, 6))
    w = m.astype(np.float32)
    soft = mblur(lq * w[..., None], broad) / np.maximum(mblur(w, broad), 1e-3)[..., None]        # (finer than about 4 mm: broader shades would be smudges, like bruises)
    fine = lq - soft
    y = fine @ np.array([.0722, .7152, .2126], np.float32)
    ch = np.clip((fine - y[..., None]) * .15, -.04, .04)                                    # light and dark mostly; a little of the colour
    ch[..., 2] = np.minimum(ch[..., 2], .015)                                                # and hardly redder (nothing on a hand may read as a wound)
    yl = R @ np.array([.0722, .7152, .2126], np.float32)
    dim = np.clip((mblur(yl, 3) / np.median(yl[m]) - .22) / .25, 0, 1)                      # nothing from the shadows between the fingers, where a ratio runs wild
    fine = (np.where(y < 0, -.42 * np.tanh(-y / .42), .30 * np.tanh(y / .30))[..., None] + ch) * dim[..., None]
    rim = (cv2.erode(w, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))) > 0) & (cv2.dilate(jumps(P, m, .003), np.ones((13, 13), np.uint8)) == 0)            # (the still draws an outline a few pixels off: nothing is taken from a hand's rim)
    if len(skip):                                                                           # the still draws an edge between the two hands again: that strip isn't taken
        z = np.zeros(m.shape, np.uint8)
        cv2.polylines(z, [np.array(skip, np.int32)], False, 255, 34)
        rim &= z == 0
    yy, xx = np.nonzero(rim)
    rng = np.random.default_rng(41)                                                         # skin the still never saw (where the two run together, the inner sides): unevenness of the same strength, fixed to the skin's own points
    n = 90
    k = rng.normal(size=(n, 3))
    k *= (2 * np.pi / np.exp(rng.uniform(np.log(.0016), np.log(.0060), n)) / np.linalg.norm(k, axis=1))[:, None]
    s = float((fine[yy, xx] @ np.array([.0722, .7152, .2126], np.float32)).std())
    return {"k": k.astype(np.float32), "ph": rng.uniform(0, 2 * np.pi, n).astype(np.float32), "s": s, "tree": cKDTree(P[rim]), "fine": fine[yy, xx], "rest": Path(restdir), "gain": gain}


def middle(P, m):
    ys, xs = np.nonzero(m)
    return np.array([xs.mean(), ys.mean()]) if len(xs) else None


def shift(pic, lay, m):
    """picture -> render at the hands: [[x0, xx, xy], [y0, yx, yy]] in px at the picture's size, the last two per 100 px from the hands' middle"""
    H, W = m.shape
    q = lambda im: cv2.resize(cv2.cvtColor((im if im.shape[1] == W else cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC))[:H, :, :3], cv2.COLOR_BGR2GRAY), (W // 2, H // 2), interpolation=cv2.INTER_AREA).astype(np.float32)
    r = []
    for im in (lay, pic):
        z = np.log(q(im) + 4)
        z = cv2.GaussianBlur(z, (0, 0), 1) - cv2.GaussianBlur(z, (0, 0), 14)
        r.append(np.clip(z / (np.abs(z).mean() * 5 + 1e-3) * 127 + 128, 0, 255).astype(np.uint8))
    v = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(r[1], r[0], None) * 2
    k = cv2.resize(m.astype(np.uint8), (W // 2, H // 2), interpolation=cv2.INTER_NEAREST) > 0
    ys, xs = np.nonzero(k)
    c = middle(None, m)
    X = np.stack([np.ones(len(xs)), (xs * 2 - c[0]) / 100, (ys * 2 - c[1]) / 100], 1)
    o = []
    for j in (0, 1):
        y = v[ys, xs, j]
        w = np.ones(len(y))
        for _ in range(6):                                                                  # (robust: what a finger drawn elsewhere says counts little)
            b = np.linalg.solve((X * w[:, None]).T @ X + np.diag([0, 40, 40]), (X * w[:, None]).T @ y)
            w = 1 / (1 + ((y - X @ b) / 1.5) ** 2)
        o.append(b)
    return np.array(o)


def shifts(F, pics, lays, K, s=3.0):
    """the shift of every frame, smoothed: K["shift"], K["mid"]"""
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(10) as ex:
        R = list(ex.map(_shift, [(f, str(pics), str(lays), str(K["rest"])) for f in F]))
    A = np.array([r[0] for r in R])
    F = np.array(F)
    out = {}
    for f in F:
        w = np.exp(-.5 * ((F - f) / s) ** 2) * (np.abs(F - f) <= 9)
        md = np.median(A[np.abs(F - f) <= 5], 0)
        g = w[:, None, None] * np.exp(-.5 * ((A - md) / 2.0) ** 2)
        out[int(f)] = (A * g).sum(0) / np.maximum(g.sum(0), 1e-6)
    K["shift"], K["mid"] = out, {int(f): r[1] for f, r in zip(F, R)}


def _shift(q):
    f, p, l, d = q
    cv2.setNumThreads(1)
    m = rest(d, f)[1]
    return shift(cv2.imread(f"{p}/{f:04d}.png"), cv2.imread(f"{l}/{f:04d}.png"), m), middle(None, m)


def carry(f, pic, lay, K):
    P, m = rest(K["rest"], f)
    if m.sum() < 500:
        return pic
    H, W = m.shape
    d, i = K["tree"].query(P[m], k=4, distance_upper_bound=.02, workers=4)
    ok = np.isfinite(d)
    wt = np.where(ok, 1 / (np.where(ok, d, 1) + 2e-4) ** 2, 0)
    v = (K["fine"][np.where(ok, i, 0)] * wt[..., None]).sum(1) / np.maximum(wt.sum(1), 1e-9)[:, None]
    near = np.clip((REACH - np.where(ok[:, 0], d[:, 0], 1)) / (REACH * .6), 0, 1)[:, None]
    q = P[m]
    z = np.zeros(len(q), np.float32)
    for j in range(0, len(q), 20000):
        z[j:j + 20000] = np.cos(q[j:j + 20000] @ K["k"].T + K["ph"]).sum(1) / np.sqrt(len(K["ph"]) / 2)
    z = np.where(z < 0, z * 1.15, z * .85) * K["s"] * .3                                          # (furrows darker than ridges are bright)
    v = v * near + z[:, None] * (1 - near)
    L = np.zeros((H, W, 3), np.float32)
    L[m] = v
    g = cv2.GaussianBlur(m.astype(np.float32), (0, 0), .8)
    L = cv2.GaussianBlur(L, (0, 0), .8) / np.maximum(g, .2)[..., None]
    L *= cv2.GaussianBlur(cv2.erode(m.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 1.5)[..., None]
    L *= 1 - cv2.GaussianBlur(cv2.dilate(jumps(P, m), np.ones((7, 7), np.uint8)).astype(np.float32), (0, 0), 2)[..., None]
    # as fast as the hands go, so far the shutter smears them (half a frame)
    n_ = None
    a, b = (middle(*rest(K["rest"], q)) if next(iter(K["rest"].glob(f"**/{q:04d}.exr")), None) else None for q in (f - 1, f + 1))
    c = middle(P, m)
    if a is not None or b is not None:
        u = ((b if b is not None else c) - (a if a is not None else c)) / (2 if a is not None and b is not None else 1) * .5
        n = int(np.hypot(*u)) | 1
        if n >= 3:
            k = np.zeros((n, n), np.float32)
            e = u / max(np.hypot(*u), 1e-6) * (n - 1) / 2
            cv2.line(k, tuple(int(round(z)) for z in (n // 2 - e[0], n // 2 - e[1])), tuple(int(round(z)) for z in (n // 2 + e[0], n // 2 + e[1])), 1.0)
            n_ = k / k.sum()
            L = cv2.filter2D(L, -1, n_)
    # where the generated hands are against the render's: one affine shift for the hands of a frame, smoothed over the frames beside it (each frame by itself, the hands trembled)
    yy, xx = np.mgrid[:H, :W].astype(np.float32)
    A = K["shift"][f] if "shift" in K else shift(pic, lay, m)
    c_ = K["mid"][f] if "mid" in K else c
    fl = np.dstack([A[j, 0] + A[j, 1] * (xx - c_[0]) / 100 + A[j, 2] * (yy - c_[1]) / 100 for j in (0, 1)]).astype(np.float32)
    L = cv2.remap(L, xx + fl[..., 0], yy + fl[..., 1], cv2.INTER_LINEAR)
    o = pic.copy()
    h = min(H, pic.shape[0])
    if K.get("own"):                                                                        # the sculpted hands themselves, moved onto the take's (which opened dark, reddish gaps in them, like wounds), in the take's light and colour
        G = lin(lay if lay.shape[1] == W else cv2.resize(lay, (W, H), interpolation=cv2.INTER_CUBIC))[:H]
        a_ = m.astype(np.float32)
        if n_ is not None:
            a_ = cv2.filter2D(a_, -1, n_)
        a_ = np.clip((cv2.GaussianBlur(a_, (0, 0), 1.6) - .30) / .55, 0, 1)
        G, a_ = (cv2.remap(z_, xx + fl[..., 0], yy + fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for z_ in (G, a_))
        T = lin(pic[:h, :, :3])
        G, a_, L = G[:h], a_[:h], L[:h]
        q_ = np.log((T.mean(2) + E) / (G.mean(2) + E))
        in_ = a_ > .9
        md = np.median(q_[in_]) if in_.any() else 0
        w_ = (in_ & (np.abs(q_ - md) < .8)).astype(np.float32)                              # (not the gaps)
        lt = np.dstack([mblur(np.log((T[..., j] + E) / (G[..., j] + E)) * w_, 55) for j in range(3)]) / np.maximum(mblur(w_, 55), 1e-3)[..., None]
        gm = lt.mean(2, keepdims=True)
        cm = np.array([np.median((np.log((T[..., j] + E) / (G[..., j] + E)) - q_)[in_]) if in_.any() else 0 for j in range(3)], np.float32)
        lt = gm + .5 * (lt - gm) + .5 * cm                                                  # (its light place by place; its colour half as one for the whole hands: no blotches)
        O_ = (G + E) * np.exp(lt + np.clip(L * K["gain"], -.6, .45)) - E
        o[:h] = dis(T * (1 - a_[..., None]) + np.clip(O_, 0, 1) * a_[..., None])
        return o
    o[:h] = dis((lin(pic[:h, :, :3]) + E) * np.exp(np.clip(L[:h] * K["gain"], -.6, .45)) - E)
    return o


if __name__ == "__main__":
    key, still, fr, rd, src, lay, out = sys.argv[1:8]
    a, b = map(int, sys.argv[8].split("-"))
    K = load(key, still, int(fr), rd, float(sys.argv[9]) if len(sys.argv) > 9 else 1.0)
    Path(out).mkdir(parents=True, exist_ok=False)
    for f in range(a, b + 1):
        cv2.imwrite(f"{out}/{f:04d}.png", carry(f, cv2.imread(f"{src}/{f:04d}.png"), cv2.imread(f"{lay}/{f:04d}.png"), K), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    print("HANDCARRY", b - a + 1, "frames", out)
