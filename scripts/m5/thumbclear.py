"""M5: no thumb on the partner (human interventions 135: "The grip should still never use the thumbs"), over the whole song, after backstep.py and pushgrip.py. Wherever a thumb comes to the partner's hand while the hands are
joined (bone to bone under LIM; two skins touch at about 1.6 cm), it is turned away about its own first two joints by the least angle that clears it on every frame of that stretch, eased in and out; nothing else moves.
  thumbclear.py <in> <out> [--floors <class replay dir>] [--jobs 12]      Seed: config/seeds.json "m5_grip4"."""
import argparse, json, os, pickle, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
sys.path.insert(0, str(Path(__file__).resolve().parent))
import backstep as BS, pushgrip as PG  # noqa: E402
from backstep import FK, P, ROOT, HO  # noqa: E402
LIM, WANT, EASE = .019, .0215, 7                                    # m, m, frames
SEG = [(0, k) for k in (5, 9, 13, 17)] + [(k + i, k + i + 1) for k in (5, 9, 13, 17) for i in range(3)] + [(5, 9), (9, 13), (13, 17)]
W = None


def line(h, S, m): t = np.linspace(0, 1, m)[None, :, None]; a = h[[s[0] for s in S]][:, None]; b = h[[s[1] for s in S]][:, None]; return (a + (b - a) * t).reshape(-1, 3)
def near(h, S, o): return float(np.linalg.norm(line(h, S, 6)[:, None] - o[None], axis=-1).min())


def runs(pairs):
    """[(who, side, partner, partner's side, first, last)] of frames with a thumb on the partner"""
    o = []
    for L, F in pairs:
        for sl in HO:
            for sf in HO:
                a, b = W.kp[L][:, HO[sl]:HO[sl] + 21], W.kp[F][:, HO[sf]:HO[sf] + 21]; ix = np.flatnonzero(np.linalg.norm(a[:, 9] - b[:, 9], axis=1) < .16)
                for who, sd, m, sm, p, q in ((L, sl, F, sf, a, b), (F, sf, L, sl, b, a)):
                    J = [i for i in ix if near(p[i], [(2, 3), (3, 4)], line(q[i], SEG, 5)) < LIM and np.linalg.norm(line(p[i], SEG, 4)[:, None] - line(q[i], SEG, 4)[None], axis=-1).min() < .022]; k = 0
                    while k < len(J):
                        e = k
                        while e + 1 < len(J) and J[e + 1] - J[e] <= 10: e += 1
                        o.append((who, sd, m, sm, int(J[k]), int(J[e]))); k = e + 1
    return o


def turned(S, n, sd, M, x):
    """the thumb with its first joint turned by x[0], x[1] about two axes across it and its second straightened by x[2] (deg): the points of the hand and the three bones"""
    B = [P + sd + "HandThumb" + k for k in "123"]; N = {b: M[b].copy() for b in B}; ax = N[B[0]][:3, 0], N[B[0]][:3, 2]; R = FK.rot(ax[0], x[0]) @ FK.rot(ax[1], x[1]); h = N[B[0]][:3, 3].copy()
    for b in B: N[b][:3, :3] = R @ N[b][:3, :3]; N[b][:3, 3] = h + R @ (N[b][:3, 3] - h)
    R = FK.rot(N[B[1]][:3, 0], x[2]); h = N[B[1]][:3, 3].copy()
    for b in B[1:]: N[b][:3, :3] = R @ N[b][:3, :3]; N[b][:3, 3] = h + R @ (N[b][:3, 3] - h)
    A = dict(M); A.update(N); return A


def points(S, n, sd, A, h): h = h.copy(); T = "HandThumb"; h[1:5] = [A[P + sd + T + k][:3, 3] for k in "123"] + [S.tail(n, A, sd + T + "3")]; return h


def find(r):
    n, sd, m, sm, a, b, seed = r; rng = np.random.default_rng([PG.SEED, seed]); fr = sorted(set(np.linspace(a, b, min(b - a + 1, 9)).round().astype(int).tolist())); D = []
    for i in fr: S, j = W.at[i]; h = W.kp[n][i, HO[sd]:HO[sd] + 21]; D.append((S, S.fk(n, j), h, line(W.kp[m][i, HO[sm]:HO[sm] + 21], SEG + [(1, 2), (2, 3), (3, 4)], 5), line(W.kp[n][i, HO[sd]:HO[sd] + 21], [(5, 6), (6, 7), (7, 8), (9, 10)], 5)))
    own0 = min(near(h, [(2, 3), (3, 4)], o) for _, _, h, _, o in D)
    def cost(x):
        c, g = 1e9, 1e9
        for S, M, h, q, o in D: k = points(S, n, sd, turned(S, n, sd, M, x), h); c = min(c, near(k, [(2, 3), (3, 4)], q)); g = min(g, near(k, [(2, 3), (3, 4)], o))
        return 4000 * max(WANT - c, 0) + 3000 * max(min(own0, .015) - g, 0) + .02 * float(np.abs(x).sum()) + .002 * float((np.asarray(x) ** 2).sum()), c
    best = (*cost(np.zeros(3)), np.zeros(3)); was = best[1]
    for it in range(160): x = rng.uniform([-45, -45, -25], [45, 45, 10]); c = cost(x); best = (*c, x) if c[0] < best[0] else best
    for it in range(260): x = np.clip(best[2] + rng.normal(0, 1, 3) * 12 * (1 - it / 280), [-55, -55, -30], [55, 55, 12]); c = cost(x); best = (*c, x) if c[0] < best[0] else best
    return best[2].tolist(), was, best[1]


def init(src, sk): global W; PG.init(src, sk); W = PG.W


def go(srcs, dst, sk, jobs):
    init(srcs, sk); Q = json.load(open(ROOT / "config/m5_sequence.json")); pats = BS.floor_patterns(Q, W.parts[0]) if sk else BS.class_patterns(Q); R = runs(sorted({(p[2], p[3]) for p in pats if p[2] in W.kp and p[3] in W.kp})); t0 = time.time()
    if sk: R = [r for r in R if not any(a <= W.F[r[4]] <= b or a <= W.F[r[5]] <= b for a, b in ((5340, 5400), (6262, 6520), (7255, 7700)))]     # (the freeze and the hands that merge stay as they are)
    with ProcessPoolExecutor(jobs, initializer=init, initargs=(srcs, sk)) as ex: X = list(ex.map(find, [(*r, i) for i, r in enumerate(R)]))
    left = []
    for (n, sd, m, sm, a, b), (x, was, now) in zip(R, X):
        if now < LIM: left.append((n, sd, m, int(W.F[a]), int(W.F[b]), round(100 * was, 2), round(100 * now, 2)))
        lo, hi = max(0, a - EASE), min(W.n - 1, b + EASE); w = gaussian_filter1d(np.pad(np.where((np.arange(lo, hi + 1) >= a - 2) & (np.arange(lo, hi + 1) <= b + 2), 1.0, 0.0), 8), 1.8)[8:-8]; w = np.where((np.arange(lo, hi + 1) >= a) & (np.arange(lo, hi + 1) <= b), 1.0, w)
        for i, v in zip(range(lo, hi + 1), w):
            if v < .01: continue
            S, j = W.at[i]; e = S.Z["dancers"][n]; A = turned(S, n, sd, S.fk(n, j), np.array(x) * v)
            for k in "123":
                q, c = S.local_q(n, A, P + sd + "HandThumb" + k)[0], e["bones"].index(P + sd + "HandThumb" + k); e["q"][j, c] = q if q @ e["q"][j, c] >= 0 else -q
            S.Z["kp"][n][j] = S.arm_hand_kp(n, S.fk(n, j), np.asarray(S.Z["kp"][n][j], float))
    for S, s in zip(W.parts, sorted(srcs, key=lambda p: pickle.load(open(p, "rb"))["frames"][0])):
        Z = S.Z; o = Path(dst) if sk else Path(dst) / Path(s).parent.name; nm = "joints_rec.npz" if sk else "joints.npz"
        for f_, per in Z["check"].items():
            for n in per: M = S.fk(n, S.fi[int(f_)]); per[n] = {b: [list(map(float, q)) for q in M[b]] for b in per[n]}
        Z["made"] = time.strftime("%Y-%m-%d %H:%M:%S"); Z["thumbclear"] = dict(source=str(s)); os.makedirs(o, exist_ok=True); pickle.dump(Z, open(o / "rec15.pkl", "wb")); D = dict(np.load(Path(s).parent / nm, allow_pickle=True)); D.update({"kp_" + n: np.asarray(v, np.float32) for n, v in Z["kp"].items()}); np.savez_compressed(o / nm, **D)
    print(f"THUMBCLEAR {len(R)} stretches, {sum(r[5] - r[4] + 1 for r in R)} frames, turned at most {max((max(map(abs, x[0])) for x in X), default=0):.0f} deg (median {np.median([max(map(abs, x[0])) for x in X]) if X else 0:.0f}), {time.time() - t0:.0f} s; still nearer than {100 * LIM:.1f} cm: {len(left)}", left[:12], flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("dst"); ap.add_argument("--jobs", type=int, default=12); ap.add_argument("--floors"); a = ap.parse_args()
    if a.floors:
        sk = PG.class_skeletons(a.floors)
        for k in sorted(os.listdir(a.src)): print(k, end=": ", flush=True); go([Path(a.src) / k / "rec15.pkl"], Path(a.dst) / k, sk, a.jobs)
    else: go([Path(a.src) / w / "rec15.pkl" for w in sorted(os.listdir(a.src)) if (Path(a.src) / w / "rec15.pkl").exists()], a.dst, None, a.jobs)
