"""The rings (config/m5_rings.json, blender/m5_rings.py) on the baked people (scripts/m5/skin_bake.py), no Blender: in every planned shot and
frame, how much of each ring the camera sees (the ring's triangles, a ray each to the camera past every baked person and the ring itself), and
whether a ring goes into a partner, the wearer's own other fingers or a sleeve.
  .venv/bin/python scripts/m5/rings_test.py <bake> [--step 1] [--min 2] [--procs 8]   -> scratch/m5_rings/test_<bake>.json
  .venv/bin/python scripts/m5/rings_test.py table                                      -> the rows
What it can't see: furniture and the hall, other clone instances in the way; motion blur and focus. The pale band is the skin's own patch."""
import argparse, json, math, os, sys, time
from multiprocessing import get_context
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "scripts/m5"), str(ROOT / "blender")]
import skin_through as T
import m5_rings as R
CF = json.loads((ROOT / "config/m5_rings.json").read_text())
SWAP = os.environ.get("RINGS_SWAP", "")          # ("lead", "hers" or both, comma separated: the other hand, for the question which hand shows)
OUTD = ROOT / "scratch/m5_rings"
G = {}


def fit_all():
    for k, A in T.B["P"].items():
        nm = k.split(".")[-1]
        spec = None
        if nm.startswith("lead") or nm.startswith("clone_lead"): spec, kind = CF["signet"], "signet"
        elif nm == "follow3": spec, kind = CF["hers"], "hers"
        if spec is not None and ("lead" if kind == "signet" else "hers") in SWAP: spec = dict(spec, side={"Left": "Right", "Right": "Left"}[spec["side"]])
        if spec is None: continue
        P = {"V": A.V, "T": A.T, "K": A.K, "I": A.I, "X": A.X, "bones": A.bones, "rest": A.rest}
        g = R.build(P, spec["side"], spec["finger"], spec)
        if g is None: print("no free finger", k); continue
        g["T"] = R.fan(g["F"]); g["side"] = spec["side"]; g["kind"] = kind; g["bones_used"] = np.nonzero(g["W"].sum(0) > 1e-6)[0]; G[k] = g
        # the skin of the same hand that isn't this finger: the neighbours the metal could go into
        sd, fin = spec["side"], spec["finger"]; bn = np.array(A.bones); fb = bn[A.dom[A.T[:, 0]]]
        g["other"] = (A.K == 0) & np.array([b.startswith(sd + "Hand") and not b.startswith(f"{sd}Hand{fin}") for b in fb]); g["own_cloth"] = A.K == 1


def ring_at(k, i, K):
    g = G[k]; bu = g["bones_used"]; M = np.einsum("vb,bij->vij", g["W"][:, bu], K[bu]); return np.einsum("vij,vj->vi", M, np.c_[g["V"], np.ones(len(g["V"]))])[:, :3]


def tuck(k, K, i):          # (the thumb's fold is not in these bakes; the rings are on other fingers)
    return K


def one(a):
    i, jobs = a; t = float(T.B["times"][i]); V, Kk, RV = {}, {}, {}
    res, hits = [], []

    def get(k):
        if k not in V: v, kk = T.pose(k, i); V[k], Kk[k] = v, kk.astype(float)
        return V[k]
    for sid, f, M, lens, sw, hid, inst in jobs:
        fp = lens / sw * T.W_
        for k in G:
            nm = k.split(".")[-1]
            if nm in hid or (T.B["meta"]["kind"] == "clones" and T.B["meta"].get("variant") is not None and k in ("fl.follow3", "fl.lead1")): continue
            if T.B["meta"]["kind"] == "class" and k not in T.B["meta"]["class"]:
                fr = T.B["meta"]["crowd_frames"].get(k) or [1, 0]
                if not (fr[0] <= t <= fr[1]) or sid not in T.B["meta"]["crowd_px"].get(k, {}): continue
            if G[k]["kind"] == "hers" and T.B["meta"]["kind"] == "class" and f >= CF["hers"]["gone_from_frame"]: kind = "band"
            elif G[k]["kind"] == "hers" and T.B["meta"]["kind"] == "clones": kind = "band"
            else: kind = G[k]["kind"]
            for E in (inst.get(nm, [None]) if T.B["meta"]["kind"] == "clones" and nm.startswith("clone_") else [None]):
                Mc = M if E is None else np.linalg.inv(E) @ M
                wr = T.B["P"][k].wrist(T.B["K"][k][i], G[k]["side"]); p = (wr - Mc[:3, 3]) @ Mc[:3, :3]
                if p[2] > -0.2: continue
                x, y = 480 + fp * p[0] / -p[2], 270 - fp * p[1] / -p[2]
                if not (-30 < x < 990 and -30 < y < 570) or 0.011 * fp / -p[2] < ARGS.min: continue
                get(k)
                if k not in RV: RV[k] = ring_at(k, i, Kk[k])
                r = RV[k]; tr = G[k]["T"]; tri = r[tr]; n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); c = tri.mean(1); cam = Mc[:3, 3]
                fr_ = (n * (cam - c)).sum(1) > 0; q = (c - cam) @ Mc[:3, :3]; fr_ &= q[:, 2] < -0.1; X = 480 + fp * q[:, 0] / -q[:, 2]; Y = 270 - fp * q[:, 1] / -q[:, 2]; fr_ &= (X >= 0) & (X < 960) & (Y >= 0) & (Y < 540)
                if not fr_.any(): continue
                Q = (tri - cam) @ Mc[:3, :3]; qx, qy = fp * Q[..., 0] / -Q[..., 2], -fp * Q[..., 1] / -Q[..., 2]; ar = np.abs((qx[:, 1] - qx[:, 0]) * (qy[:, 2] - qy[:, 0]) - (qx[:, 2] - qx[:, 0]) * (qy[:, 1] - qy[:, 0])) / 2
                bx = (X[fr_].min() - 3, X[fr_].max() + 3, Y[fr_].min() - 3, Y[fr_].max() + 3); zmax = -q[fr_, 2].min() + 0.02; bl = np.zeros(int(fr_.sum()), bool)
                if kind == "band": pass
                occ = [(r, tr, True)]
                for k2 in T.B["P"]:
                    if k2.split(".")[-1] in hid or (T.B["meta"]["kind"] == "clones" and not (k2 == k or k2.split(".")[0] == k.split(".")[0] and E is None)): continue
                    V2 = get(k2); rr = (V2 - cam) @ Mc[:3, :3]; z = -rr[:, 2]; xs, ys = 480 + fp * rr[:, 0] / np.maximum(z, 1e-3), 270 - fp * rr[:, 1] / np.maximum(z, 1e-3); T2 = T.B["P"][k2].T; z3 = z[T2]; on = (z3.min(1) > 0.05) & (z3.min(1) < zmax) & (xs[T2].max(1) >= bx[0]) & (xs[T2].min(1) <= bx[1]) & (ys[T2].max(1) >= bx[2]) & (ys[T2].min(1) <= bx[3])
                    if on.any(): occ.append((V2, T2[on], False))
                for V2, T2, own in occ: bl |= T.blocked(c[fr_], cam, V2, T2, 0.0006)
                vis = ar[fr_][~bl]; px = float(vis.sum())
                if px >= 0.5:
                    xs, ys = X[fr_][~bl], Y[fr_][~bl]; res.append([sid, int(f), k, kind, round(px, 1), round(float(max(xs.max() - xs.min(), ys.max() - ys.min())), 1), [round(float(v)) for v in (xs.min(), ys.min(), xs.max(), ys.max())], round(float(0.011 * fp / -p[2]), 1), round(float(-p[2]), 2)])
    # the collisions, once per wearer at this time (any shot shows them)
    for k in RV:
        g = G[k]; A = T.B["P"][k]; r = RV[k]; ot = r[g["n_inner"]:]
        # partner: everyone within 0.4 m of the ring
        c0 = r.mean(0)
        for q in T.B["P"]:
            if q == k: continue
            VB = get(q)
            if np.linalg.norm(VB - c0, axis=1).min() > 0.03: continue
            Pb = T.B["P"][q]; tb = Pb.TB; ot_d = 0.0
            w = np.maximum(T.winding(ot, VB, Pb.T[Pb.K == 1]), T.winding(ot, VB, Pb.T[Pb.K == 0])); ins = w > 0.5
            if ins.any():
                from scipy.spatial import cKDTree
                tq = VB[Pb.TB]; dm = cKDTree(np.concatenate([tq.mean(1), tq.reshape(-1, 3)])).query(ot[ins])[0]; hits.append([t, k, g["kind"], "partner " + q, round(float(dm.max() * 1000), 1), int(ins.sum())])
        VA = V[k]
        TO = A.T[g["other"]]
        if len(TO):
            w = T.winding(ot, VA, TO); ins = w > 0.5
            if ins.any():
                from scipy.spatial import cKDTree
                tq = VA[TO]; dm = cKDTree(np.concatenate([tq.mean(1), tq.reshape(-1, 3)])).query(ot[ins])[0]; hits.append([t, k, g["kind"], "own other fingers", round(float(dm.max() * 1000), 1), int(ins.sum())])
        TC = A.T[g["own_cloth"]]
        if len(TC):
            d = VA[TC].mean(1) - c0; near = np.linalg.norm(d, axis=1) < 0.05
            if near.any() and T.cut_faces(r, g["T"], VA, TC[near]).any(): hits.append([t, k, g["kind"], "own sleeve", 0.0, 0])
    return res, hits


ARGS = None


def main():
    global ARGS
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("bake"); ap.add_argument("--step", type=int, default=1); ap.add_argument("--min", type=float, default=1.5); ap.add_argument("--procs", type=int, default=8); ap.add_argument("--shots", default=""); ARGS = ap.parse_args(); T.ARGS = argparse.Namespace(px=25.0)
    T.load(ARGS.bake); meta = T.B["meta"]
    if meta.get("variant") is not None:
        import importlib.util
        sp = importlib.util.spec_from_file_location("an", ROOT / "scripts/m5/animatic.py"); drv = importlib.util.module_from_spec(sp); sys.modules["an"] = drv; sp.loader.exec_module(drv)
        for k in ("fl.follow3", "fl.lead1"): T.B["P"].pop(k, None); T.B["K"].pop(k, None)
    fit_all(); ti = {round(float(t), 4): i for i, t in enumerate(T.B["times"])}; inst = {f"clone_{r}": [np.array(E) for _, E in L] for r, L in meta["inst"].items()} if meta["kind"] == "clones" else {}; jobs = {}; want = set(ARGS.shots.split(",")) if ARGS.shots else None
    for sid, c in T.B["cams"].items():
        if want and sid not in want: continue
        for n in range(0, len(c["f"]), ARGS.step):
            if meta.get("variant") is not None and not (drv.montage_jobs(sid) and drv.montage_source(int(c["f"][n])) == meta["variant"]): continue
            i = ti.get(round(c["t"][n], 4))
            if i is not None: jobs.setdefault(i, []).append((sid, c["f"][n], np.array(c["M"][n]), c["lens"], c["sw"], set(c["hidden"]), inst))
    res, hits = [], []; t0 = time.time()
    with get_context("fork").Pool(ARGS.procs) as pool:
        for r, h in pool.imap_unordered(one, [(i, jobs[i]) for i in sorted(jobs)], chunksize=2): res += r; hits += h
    p = OUTD / f"test_{ARGS.bake}{'_swap' if SWAP else ''}.json"; OUTD.mkdir(exist_ok=True); T.aside(p) if p.exists() else None
    p.write_text(json.dumps({"bake": ARGS.bake, "rings": {k: {"kind": g["kind"], **g["facts"]} for k, g in G.items()}, "seen": res, "collisions": hits})); print("RINGS", ARGS.bake, len(G), "rings,", len(res), "sightings,", len(hits), "collisions", f"{time.time()-t0:.0f} s", flush=True)


if __name__ == "__main__":
    os.environ.setdefault("OMP_NUM_THREADS", "1"); main()
