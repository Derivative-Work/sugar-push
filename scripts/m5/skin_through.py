"""One person's skin coming out through another person's clothes or body, in every shot (the wound guardrail). No Blender: reads the spans
scripts/m5/skin_bake.py baked (the animatic's own build, its meshes and bone matrices) and the cameras it wrote.

A's rendered skin (hand, forearm and arm of each side; head and neck; legs) is cut where its triangles cross B's triangles (clothes and
skin, hair left out). A piece of A's skin that the cuts sever from A's own root (the sleeve's end of the arm, the neck, the trouser's end
of the leg) has come through B; its visible area is measured from each shot's camera (a ray from every triangle of it to the camera, every
person baked for that frame in the way). A hand lying on a back or a finger over a sleeve stays one piece with its wrist and is not flagged,
however deep its pads sink; fingers wrapped through a partner's hand are, and are legitimate, so the clusters are to be read by eye.

  .venv/bin/python scripts/m5/skin_through.py test <bake> [--tuck config/m5_thumb_tuck.json] [--step 1] [--px 25] [--geo lead:follow:f0:f1,...]
  .venv/bin/python scripts/m5/skin_through.py report <bake,bake,...> [--tag base]      clusters, sorted by size; the 4x boxes
  --bakes NAME on either: a solve that isn't installed (skin_bake.py --rig ... --tag NAME: bakes in bake_NAME/): its tests go to test_NAME/,
  its report to renders/m5/animatic/skin_through/NAME/, and its boxes are sketches of the baked people (no frame is rendered on it)
  gate NAME [--rig ROOT --grip JSON --joints DIR] [--spans a,b,...]      both, for a list of spans: bake (one Blender at a time), test, report
-> scratch/m5_through/test/<bake>.json; renders/m5/animatic/skin_through/. What it can't see: skin that sinks into a partner without
coming out; cloth through cloth; hair; the hall, furniture and other clone instances as things in the way; couples whose hands stay under
--px; frames skipped by --step; a piece smaller than a couple of triangles; whatever the motion blur and focus then do to it."""
import argparse, json, math, os, shutil, sys, time
from multiprocessing import get_context
from pathlib import Path
import numpy as np
from numba import njit
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
ROOT = Path(__file__).resolve().parents[2]
S = ROOT / "scratch/m5_through"
OUT = ROOT / "renders/m5/animatic/skin_through"
W_, H_ = 960, 540
HAND_M = 0.18


def aside(p):
    if p.exists():
        q = ROOT / "archive/m5_through_superseded" / (time.strftime("%m%d_%H%M%S_") + p.name); n = 0
        while q.exists(): n += 1; q = q.with_name(q.name + f".{n}")
        q.parent.mkdir(parents=True, exist_ok=True); shutil.move(str(p), str(q))


@njit(cache=True, fastmath=True)
def skin_lbs(V, I, X, K, Wm, out):
    for n in range(len(V)):
        x = V[n, 0]; y = V[n, 1]; z = V[n, 2]; a = 0.0; b = 0.0; c = 0.0; s = 0.0
        for j in range(I.shape[1]):
            w = X[n, j]
            if w <= 0 or I[n, j] < 0: continue
            M = K[I[n, j]]; s += w
            a += w * (M[0, 0] * x + M[0, 1] * y + M[0, 2] * z + M[0, 3]); b += w * (M[1, 0] * x + M[1, 1] * y + M[1, 2] * z + M[1, 3]); c += w * (M[2, 0] * x + M[2, 1] * y + M[2, 2] * z + M[2, 3])
        if s <= 0:
            a = Wm[0, 0] * x + Wm[0, 1] * y + Wm[0, 2] * z + Wm[0, 3]; b = Wm[1, 0] * x + Wm[1, 1] * y + Wm[1, 2] * z + Wm[1, 3]; c = Wm[2, 0] * x + Wm[2, 1] * y + Wm[2, 2] * z + Wm[2, 3]
        out[n, 0] = a; out[n, 1] = b; out[n, 2] = c


@njit(cache=True, fastmath=True)
def seg_tri(p, q, a, b, c):
    """does the segment p-q cross triangle abc"""
    d = q - p; e1 = b - a; e2 = c - a
    hx = d[1] * e2[2] - d[2] * e2[1]; hy = d[2] * e2[0] - d[0] * e2[2]; hz = d[0] * e2[1] - d[1] * e2[0]
    det = e1[0] * hx + e1[1] * hy + e1[2] * hz
    if abs(det) < 1e-18: return False
    f = 1.0 / det; s = p - a
    u = f * (s[0] * hx + s[1] * hy + s[2] * hz)
    if u < 0 or u > 1: return False
    qx = s[1] * e1[2] - s[2] * e1[1]; qy = s[2] * e1[0] - s[0] * e1[2]; qz = s[0] * e1[1] - s[1] * e1[0]
    v = f * (d[0] * qx + d[1] * qy + d[2] * qz)
    if v < 0 or u + v > 1: return False
    t = f * (e2[0] * qx + e2[1] * qy + e2[2] * qz)
    return 0.0 <= t <= 1.0


@njit(cache=True, fastmath=True)
def cut_faces(VA, TA, VB, TB):
    """for each triangle of A: does it cross any triangle of B"""
    nb = len(TB); lo = np.empty((nb, 3)); hi = np.empty((nb, 3)); cut = np.zeros(len(TA), np.bool_)
    for j in range(nb):
        for k in range(3):
            x, y, z = VB[TB[j, 0], k], VB[TB[j, 1], k], VB[TB[j, 2], k]; lo[j, k] = min(x, y, z); hi[j, k] = max(x, y, z)
    order = np.argsort(lo[:, 0]); lx = lo[order, 0]
    for i in range(len(TA)):
        p0 = VA[TA[i, 0]]; p1 = VA[TA[i, 1]]; p2 = VA[TA[i, 2]]
        a0 = min(p0[0], p1[0], p2[0]); a1 = max(p0[0], p1[0], p2[0]); b0 = min(p0[1], p1[1], p2[1]); b1 = max(p0[1], p1[1], p2[1]); c0 = min(p0[2], p1[2], p2[2]); c1 = max(p0[2], p1[2], p2[2])
        for m in range(nb):
            if lx[m] > a1: break
            j = order[m]
            if hi[j, 0] < a0 or hi[j, 1] < b0 or lo[j, 1] > b1 or hi[j, 2] < c0 or lo[j, 2] > c1: continue
            q0 = VB[TB[j, 0]]; q1 = VB[TB[j, 1]]; q2 = VB[TB[j, 2]]
            if seg_tri(p0, p1, q0, q1, q2) or seg_tri(p1, p2, q0, q1, q2) or seg_tri(p2, p0, q0, q1, q2) or seg_tri(q0, q1, p0, p1, p2) or seg_tri(q1, q2, p0, p1, p2) or seg_tri(q2, q0, p0, p1, p2):
                cut[i] = True; break
    return cut


@njit(cache=True, fastmath=True)
def blocked(P, cam, V, T, near_end):
    """for each point P: does any triangle of (V, T) cross the segment from just off P to the camera"""
    out = np.zeros(len(P), np.bool_)
    for i in range(len(P)):
        d = cam - P[i]; L = math.sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2]); p = P[i] + d * (near_end / L)
        for j in range(len(T)):
            if seg_tri(p, cam, V[T[j, 0]], V[T[j, 1]], V[T[j, 2]]): out[i] = True; break
    return out


@njit(cache=True, fastmath=True)
def winding(P, V, T):
    out = np.zeros(len(P))
    for i in range(len(P)):
        s = 0.0
        for j in range(len(T)):
            a = V[T[j, 0]] - P[i]; b = V[T[j, 1]] - P[i]; c = V[T[j, 2]] - P[i]
            la = math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]); lb = math.sqrt(b[0] * b[0] + b[1] * b[1] + b[2] * b[2]); lc = math.sqrt(c[0] * c[0] + c[1] * c[1] + c[2] * c[2])
            det = a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0])
            den = la * lb * lc + (a[0] * b[0] + a[1] * b[1] + a[2] * b[2]) * lc + (b[0] * c[0] + b[1] * c[1] + b[2] * c[2]) * la + (c[0] * a[0] + c[1] * a[1] + c[2] * a[2]) * lb
            s += 2.0 * math.atan2(det, den)
        out[i] = s / (4 * math.pi)
    return out


@njit(cache=True, fastmath=True)
def covered(P, N, V, T, far):
    """for each skin triangle's centre: does a ray along its normal leave through the person's own clothes within far (cloth facing out)"""
    out = np.zeros(len(P), np.bool_)
    for i in range(len(P)):
        p = P[i] + N[i] * 0.0005; q = P[i] + N[i] * far
        for j in range(len(T)):
            a = V[T[j, 0]]
            if abs(a[0] - P[i, 0]) > far + 0.06 or abs(a[1] - P[i, 1]) > far + 0.06 or abs(a[2] - P[i, 2]) > far + 0.06: continue
            b = V[T[j, 1]]; c = V[T[j, 2]]
            if seg_tri(p, q, a, b, c):
                e = b - a; g = c - a
                d = (e[1] * g[2] - e[2] * g[1]) * N[i, 0] + (e[2] * g[0] - e[0] * g[2]) * N[i, 1] + (e[0] * g[1] - e[1] * g[0]) * N[i, 2]
                if d > 0: out[i] = True; break
    return out


class Person:
    def __init__(self, f):
        d = np.load(f); self.V = d["V"].astype(np.float64); self.T = d["T"].astype(np.int64); self.K = d["K"]; self.I = d["I"].astype(np.int64); self.X = d["X"].astype(np.float64)
        self.bones = [str(b).replace("mixamorig:", "") for b in d["bones"]]; self.bi = {b: i for i, b in enumerate(self.bones)}; self.rest = d["rest"].astype(float); self.par = d["parent"]
        self.dom = np.where(self.X.max(1) > 0, self.I[np.arange(len(self.I)), self.X.argmax(1)], 0)
        bn = np.array(self.bones); skin = np.nonzero(self.K == 0)[0]
        sc = self.V[self.T[skin]]; sn = np.cross(sc[:, 1] - sc[:, 0], sc[:, 2] - sc[:, 0]); sn /= np.maximum(np.linalg.norm(sn, axis=1), 1e-12)[:, None]
        fz = Path(f).with_name(Path(f).stem + "_cov.npy")          # (the skin its own clothes cover at rest: never seen, left out of A's skin)
        if not fz.exists(): np.save(fz, covered(sc.mean(1), sn, self.V, self.T[self.K == 1], 0.06))
        skin = skin[~np.load(fz)]; fb = bn[self.dom[self.T[skin, 0]]]; self.chunks = {}
        head = lambda b: self.rest[self.bi[b]][:3, 3]
        for nm, keys in (("R arm", ("RightHand", "RightForeArm", "RightArm")), ("L arm", ("LeftHand", "LeftForeArm", "LeftArm")), ("head", ("Head", "Neck")), ("legs", ("UpLeg", "Leg", "Foot", "Toe"))):
            on = np.array([any(b.startswith(k) if nm != "legs" else k in b for k in keys) for b in fb])
            F = skin[on]
            if len(F) < 20: continue
            c = self.V[self.T[F]].mean(1)
            if nm.endswith("arm"):
                sd = "Right" if nm[0] == "R" else "Left"; ax = head(sd + "Hand") - head(sd + "ForeArm"); t = (c - head(sd + "ForeArm")) @ (ax / np.linalg.norm(ax))
            else: t = c[:, 2] if nm == "head" else -c[:, 2]
            # neighbours across edges, by vertex position (a seam splits vertices)
            key = np.unique(np.round(self.V * 1e5).astype(np.int64), axis=0, return_inverse=True)[1].reshape(-1); Tk = key[self.T[F]]; E = np.concatenate([np.sort(Tk[:, [0, 1]], 1), np.sort(Tk[:, [1, 2]], 1), np.sort(Tk[:, [2, 0]], 1)]); fi = np.tile(np.arange(len(F)), 3); o = np.lexsort((E[:, 1], E[:, 0])); E, fi = E[o], fi[o]; same = (E[1:] == E[:-1]).all(1)
            ai, aj = fi[:-1][same], fi[1:][same]; lab0 = connected_components(coo_matrix((np.ones(len(ai)), (ai, aj)), shape=(len(F), len(F))), directed=False)[1]; n0 = np.bincount(lab0)
            keep = n0[lab0] >= 20          # (single stray triangles left by the cover test are not a limb)
            if not keep.any(): continue
            new = np.cumsum(keep) - 1; ok = keep[ai] & keep[aj]; F, t, lab0, fbk = F[keep], t[keep], lab0[keep], fb[on][keep]; tm = np.full(len(n0), 1e9); np.minimum.at(tm, lab0, t)
            self.chunks[nm] = {"F": F, "root": t <= tm[lab0] + 0.025, "adj": (new[ai[ok]], new[aj[ok]]), "fb": fbk, "of": lab0}
        self.TB = self.T[(self.K == 0) | (self.K == 1)]; self.out = np.empty_like(self.V)
        self.hand = {s: (self.bi[s + "Hand"], self.rest[self.bi[s + "Hand"]][:3, 3]) for s in ("Left", "Right")}

    def world(self, K, Wm):
        skin_lbs(self.V, self.I, self.X, K.astype(np.float64), Wm.astype(np.float64), self.out); return self.out

    def wrist(self, K, s):
        b, h = self.hand[s]; return K[b][:3, :3] @ h + K[b][:3, 3]


B = {}
BK = ""          # (--bakes: which bakes; "" the installed rig's)


def rotq(R):
    from scipy.spatial.transform import Rotation as Ro
    return Ro.from_matrix(R)


def tucked(P, K, Wm, cfg, w):
    """the lead's right thumb, weight w of the way from the rig's own joint turns to cfg's (bone-local basis quaternions, wxyz)"""
    from scipy.spatial.transform import Rotation as Ro, Slerp
    K = K.astype(float).copy()
    for b in ("RightHandThumb1", "RightHandThumb2", "RightHandThumb3"):
        i = P.bi[b]; p = int(P.par[i]); L = np.linalg.inv(P.rest[p]) @ P.rest[i]
        Pp = K[p] @ P.rest[p]                                     # (the parent as just set)
        Pb0 = P._K0[i] @ P.rest[i]; Pp0 = P._K0[p] @ P.rest[p]; bas = np.linalg.inv(Pp0 @ L) @ Pb0
        U = bas[:3, :3]; sc = np.linalg.norm(U, axis=0); q0 = Ro.from_matrix(U / sc); q1 = Ro.from_quat(np.roll(cfg["basis"][b], -1))
        q = Slerp([0, 1], Ro.concatenate([q0, q1]))([w])[0]; nb = bas.copy(); nb[:3, :3] = q.as_matrix() * sc
        K[i] = Pp @ L @ nb @ np.linalg.inv(P.rest[i])
    return K


def tuck_weight(cfg, f, lead):
    best = 0.0
    for w in cfg["windows"]:
        if w["lead"] != lead: continue
        a, b, c, d = w["frames"]                # eases in over a..b, holds b..c, out over c..d
        u = 0.0 if f <= a or f >= d else 1.0 if b <= f <= c else (f - a) / (b - a) if f < b else (d - f) / (d - c)
        best = max(best, u * u * u * (u * (6 * u - 15) + 10))
    return best


def load(name, tuck=None):
    d = S / ("bake" + (f"_{BK}" if BK else "")) / name; meta = json.loads((d / "meta.json").read_text()); Z = np.load(d / "poses.npz")
    B.update(name=name, meta=meta, times=Z["times"], P={k: Person(d / f"mesh_{k}.npz") for k in meta["mesh"]}, K={k: Z[f"K_{k}"] for k in meta["mesh"]}, W={k: Z[f"W_{k}"] for k in meta["mesh"]}, tuck=tuck)
    B["cams"] = {s: c for s, c in json.loads((S / "cams.json").read_text()).items() if c["win"] == meta.get("win") or (meta["kind"] == "scene" and s in meta.get("shots", []))}


def pose(k, i):
    P = B["P"][k]; K = B["K"][k][i]; t = float(B["times"][i])
    if B["tuck"]:
        nm = k.split(".")[-1]; w = tuck_weight(B["tuck"], t, nm) if B["tuck"].get("solve_of", {}).get(B["name"], True) else 0.0
        if w > 0: P._K0 = K.astype(float); K = tucked(P, K, B["W"][k][i], B["tuck"], w)
    return P.world(K, B["W"][k][i]).copy(), K


def islands(A, VA, Bp, VB, chunk):
    """triangles (indices into A.T) of the chunk severed from its root by B, or None"""
    ch = A.chunks[chunk]; TA = A.T[ch["F"]]; P = VA[TA]; lo, hi = P.reshape(-1, 3).min(0) - 1e-4, P.reshape(-1, 3).max(0) + 1e-4
    q = VB[Bp.TB]; on = (q.max(1) >= lo).all(1) & (q.min(1) <= hi).all(1)
    if not on.any(): return None
    cut = cut_faces(VA, TA, VB, Bp.TB[on])
    if not cut.any(): return None
    i, j = ch["adj"]; ok = ~cut[i] & ~cut[j]; n = len(TA); lab = connected_components(coo_matrix((np.ones(ok.sum()), (i[ok], j[ok])), shape=(n, n)), directed=False)[1]
    cnt = np.bincount(lab[~cut], minlength=lab.max() + 1); root = set()
    for g in np.unique(ch["of"]):               # (each limb piece has its own root; none left uncut: the whole root is in B and every piece has come through)
        r = np.bincount(lab[ch["root"] & ~cut & (ch["of"] == g)], minlength=lab.max() + 1)
        if r.max() > 0: root |= set(np.nonzero(r >= max(1, 0.2 * r.max()))[0].tolist())
    out = [np.nonzero((lab == l) & ~cut)[0] for l in np.unique(lab[~cut]) if l not in root and cnt[l] >= 2]
    return out or None


def island_facts(A, VA, Bp, VB, chunk, isl):
    """the pieces outside B (winding of its clothes and of its skin both under a half): [(faces, mm past B's surface, bones)]"""
    ch = A.chunks[chunk]; out = []
    TBc, TBs = Bp.T[Bp.K == 1], Bp.T[Bp.K == 0]
    for F in isl:
        if len(F) > 60: F = F[np.linspace(0, len(F) - 1, 60).astype(int)] if ARGS is None else F
        T = A.T[ch["F"][F]]; c = VA[T].mean(1); sm = np.linspace(0, len(F) - 1, min(len(F), 40)).astype(int); w = np.maximum(winding(c[sm], VB, TBc), winding(c[sm], VB, TBs)); free = np.zeros(len(F), bool)
        if (w < 0.5).sum() < min(2, len(sm)): continue
        free[np.unique(np.concatenate([np.nonzero(np.abs(np.arange(len(F))[:, None] - sm[w < 0.5][None]).min(1) <= max(1, len(F) // 80))[0]]))] = True        # (a sample: 40 of the piece's triangles)
        if free.sum() < 2: continue
        from scipy.spatial import cKDTree
        q = VB[Bp.TB]; near = (q.max(1) >= c.min(0) - 0.1).all(1) & (q.min(1) <= c.max(0) + 0.1).all(1); qc = q[near]
        tri = np.concatenate([qc.mean(1), qc.reshape(-1, 3)]) if near.any() else q.mean(1); dm = cKDTree(tri).query(c[free])[0]
        n = np.cross(VA[T[:, 1]] - VA[T[:, 0]], VA[T[:, 2]] - VA[T[:, 0]]); ar = np.linalg.norm(n, axis=1) / 2
        out.append((F[free], float(dm.max() * 1000), float(ar[free].sum() * 1e6), sorted(set(ch["fb"][F[free]]))))
    return out


def one_time(a):
    i, jobs, geo = a; t = float(B["times"][i]); ev = []
    vis_who = sorted({k for _, _, _, _, _, hid, _ in jobs for k in B["P"]} | set(geo and [k for g in geo for k in g[:2]] or []))
    V, K, bb = {}, {}, {}

    def get(k):
        if k not in V:
            v, kk = pose(k, i); V[k], K[k] = v, kk; bb[k] = (v.min(0), v.max(0))
        return V[k]
    # who has a hand of px or more in which shot
    need = {}
    for sid, f, M, lens, sw, hid, inst in jobs:
        fp = lens / sw * W_
        for k in B["P"]:
            nm = k.split(".")[-1]
            if nm in hid or k in hid: continue
            if B["meta"]["kind"] == "class" and k not in B["meta"]["class"]:
                fr = B["meta"]["crowd_frames"].get(k) or [1, 0]
                if not (fr[0] <= t <= fr[1]) or not (sid in B["meta"]["crowd_px"].get(k, {}) or sid in B["meta"]["crowd_px"].get(k.replace("lead_", "follow_") if k.startswith("lead_") else k.replace("follow_", "lead_"), {})): continue
            for mi, E in enumerate(inst.get(nm, [None]) if B["meta"]["kind"] == "clones" and nm.startswith("clone_") else [None]):
                Mc = M if E is None else np.linalg.inv(E) @ M
                for s in ("Left", "Right"):
                    p = (B["P"][k].wrist(B["K"][k][i], s) - Mc[:3, 3]) @ Mc[:3, :3]
                    if p[2] > -0.2: continue
                    x, y = 480 + fp * p[0] / -p[2], 270 - fp * p[1] / -p[2]
                    if -60 < x < 1020 and -60 < y < 600 and HAND_M * fp / -p[2] >= ARGS.px: need.setdefault(k, {}).setdefault(sid, []).append((f, Mc, fp, hid, E is not None))
    pairs = set(); st = {}
    for k, shs in need.items():
        for sid in shs: st.setdefault(sid, [0, 0, set()])[0] += 1; st[sid][2].add(k)
    for k in need:
        get(k)
        for q in B["P"]:
            if q == k: continue
            hv = [x for s in need[k].values() for x in s]
            if all(q.split(".")[-1] in h[3] for h in hv): continue
            # cheap: are the two near (hips or any wrist within 0.9 m of the other's hips)
            a0 = B["K"][k][i][B["P"][k].bi["Spine2"]]; b0 = B["K"][q][i][B["P"][q].bi["Spine2"]]; ra = B["P"][k].rest[B["P"][k].bi["Spine2"]][:3, 3]; rb = B["P"][q].rest[B["P"][q].bi["Spine2"]][:3, 3]
            if np.linalg.norm((a0[:3, :3] @ ra + a0[:3, 3]) - (b0[:3, :3] @ rb + b0[:3, 3])) < 1.3: pairs.add((k, q)); pairs.add((q, k))
    for g in geo or []:
        if g[2] <= t <= g[3]: pairs.add((g[0], g[1])); pairs.add((g[1], g[0]))
    for A_, B_ in sorted(pairs):
        VA, VB = get(A_), get(B_)
        if not ((bb[A_][1] >= bb[B_][0]).all() and (bb[A_][0] <= bb[B_][1]).all()): continue
        PA, PB = B["P"][A_], B["P"][B_]
        for chn in PA.chunks:
            isl = islands(PA, VA, PB, VB, chn)
            if not isl: continue
            facts = island_facts(PA, VA, PB, VB, chn, isl)
            if not facts: continue
            for F, mm, mm2, bones in facts:
                e = {"t": t, "A": A_, "B": B_, "part": chn, "bones": bones, "out_mm": round(mm, 1), "mm2": round(mm2, 1), "shots": []}
                ch = PA.chunks[chn]; T = PA.T[ch["F"][F]]; c = VA[T].mean(1); n = np.cross(VA[T[:, 1]] - VA[T[:, 0]], VA[T[:, 2]] - VA[T[:, 0]])
                if geo:          # (seen from anywhere: the piece's area the best of 42 directions sees past A and B, mm2)
                    ga = 0.5 * np.linalg.norm(n, axis=1) * 1e6; best = 0.0; pick = np.linspace(0, len(c) - 1, min(len(c), 30)).astype(int); sc = len(c) / len(pick); cp, npk, gp = c[pick], n[pick], ga[pick]; TT = [(VB, PB.T, VB[PB.T].mean(1)), (VA, PA.T, VA[PA.T].mean(1))]
                    for u in DIRS[::2]:
                        on = (npk @ u) > 0
                        if not on.any(): continue
                        e1 = np.cross(u, [0, 0, 1.0]) if abs(u[2]) < 0.9 else np.cross(u, [1.0, 0, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(u, e1); cam2 = cp.mean(0) + u * 2.5; q0 = np.c_[cp[on] @ e1, cp[on] @ e2]; lo2, hi2 = q0.min(0) - 0.03, q0.max(0) + 0.03; bl = np.zeros(int(on.sum()), bool)
                        for Vx, Tx, cx in TT:
                            a1, a2, a3 = cx @ e1, cx @ e2, (cx - cp.mean(0)) @ u; nr = (a1 > lo2[0] - 0.02) & (a1 < hi2[0] + 0.02) & (a2 > lo2[1] - 0.02) & (a2 < hi2[1] + 0.02) & (a3 > -0.05)
                            if nr.any(): bl |= blocked(cp[on], cam2, Vx, Tx[nr], 0.0007)
                        nn = np.abs((npk[on] / np.linalg.norm(npk[on], axis=1)[:, None]) @ u); best = max(best, float((gp[on] * nn)[~bl].sum() * sc))
                    e["open_mm2"] = round(best, 1)
                seen_in = {}
                for kk in (A_, B_):
                    for sid, L in need.get(kk, {}).items():
                        for f, Mc, fp, hid, isin in L: seen_in[(sid, f, isin, tuple(np.round(Mc.ravel(), 4)))] = (sid, f, Mc, fp, hid)
                for (sid, f, Mc, fp, hid) in seen_in.values():
                    if A_.split(".")[-1] in hid: continue
                    cam = Mc[:3, 3]; p = (c - cam) @ Mc[:3, :3]; fr = (p[:, 2] < -0.1) & ((n * (cam - c)).sum(1) > 0)
                    if not fr.any(): continue
                    x = 480 + fp * p[:, 0] / -p[:, 2]; y = 270 - fp * p[:, 1] / -p[:, 2]; fr &= (x >= 0) & (x < W_) & (y >= 0) & (y < H_)
                    if not fr.any(): continue
                    q = (VA[T] - cam) @ Mc[:3, :3]; qx = fp * q[..., 0] / -q[..., 2]; qy = -fp * q[..., 1] / -q[..., 2]; ar = np.abs((qx[:, 1] - qx[:, 0]) * (qy[:, 2] - qy[:, 0]) - (qx[:, 2] - qx[:, 0]) * (qy[:, 1] - qy[:, 0])) / 2
                    bx = (x[fr].min() - 2, x[fr].max() + 2, y[fr].min() - 2, y[fr].max() + 2); zmax = -p[fr, 2].min() + 0.02; hit = np.zeros(int(fr.sum()), bool)
                    for k2 in B["P"]:
                        if k2.split(".")[-1] in hid or (B["meta"]["kind"] == "clones" and k2 not in (A_, B_)): continue
                        V2 = get(k2); r = (V2 - cam) @ Mc[:3, :3]; z = -r[:, 2]; X = 480 + fp * r[:, 0] / np.maximum(z, 1e-3); Y = 270 - fp * r[:, 1] / np.maximum(z, 1e-3); T2 = B["P"][k2].T; z3 = z[T2]; X3, Y3 = X[T2], Y[T2]
                        on = (z3.min(1) > 0.05) & (z3.min(1) < zmax) & (X3.max(1) >= bx[0]) & (X3.min(1) <= bx[1]) & (Y3.max(1) >= bx[2]) & (Y3.min(1) <= bx[3])
                        if on.any(): hit |= blocked(c[fr], cam, V2, T2[on], 0.0007)
                    px = float(ar[fr][~hit].sum())
                    if px >= 1.0:
                        xs, ys = x[fr][~hit], y[fr][~hit]; e["shots"].append([sid, int(f), round(px, 1), [round(float(v)) for v in (xs.min(), ys.min(), xs.max(), ys.max())]])
                if e["shots"] or geo: ev.append(e)
    for sid in st: st[sid][1] = len(pairs)
    return ev, st


ARGS = None
_g = (1 + 5 ** 0.5) / 2
DIRS = np.array([[math.cos(i * 2 * math.pi / _g) * math.sqrt(1 - z * z), math.sin(i * 2 * math.pi / _g) * math.sqrt(1 - z * z), z] for i, z in enumerate(np.linspace(-0.98, 0.98, 42))])


def cmd_test(a):
    global ARGS
    ARGS = a; tuck = json.loads(Path(a.tuck).read_text()) if a.tuck else None
    if tuck and not tuck.get("enabled", True): print("the fold is switched off in", a.tuck, flush=True); tuck = None
    load(a.bake, tuck); t0 = time.time(); meta = B["meta"]; ti = {round(float(t), 4): i for i, t in enumerate(B["times"])}; inst = {}
    if meta["kind"] == "clones": inst = {f"clone_{r}": [np.array(E) for _, E in L] for r, L in meta["inst"].items()}
    jobs = {}
    var = meta.get("variant")
    if var is not None:          # (a montage variant: its own couples and the clones; D's main couple is hidden, and only the frames the cut gives it)
        import importlib.util
        sp = importlib.util.spec_from_file_location("an", ROOT / "scripts/m5/animatic.py"); drv = importlib.util.module_from_spec(sp); sys.modules["an"] = drv; sp.loader.exec_module(drv)
        for k in ("fl.follow3", "fl.lead1"): B["P"].pop(k, None); B["K"].pop(k, None)
    for sid, c in ({} if a.geo_only else B["cams"]).items():
        for k in range(0, len(c["f"]), a.step):
            if var is not None and not (drv.montage_jobs(sid) and drv.montage_source(int(c["f"][k])) == var): continue
            i = ti.get(round(c["t"][k], 4))
            if i is not None: jobs.setdefault(i, []).append((sid, c["f"][k], np.array(c["M"][k]), c["lens"], c["sw"], set(c["hidden"]), inst))
    geo = [(x.split(":")[0], x.split(":")[1], float(x.split(":")[2]), float(x.split(":")[3])) for x in a.geo.split(",")] if a.geo else []
    for i, t in enumerate(B["times"]):
        if any(g[2] <= t <= g[3] for g in geo): jobs.setdefault(i, [])
    todo = [(i, jobs[i], geo) for i in sorted(jobs)]
    ev, cov = [], {}
    with get_context("fork").Pool(a.procs) as pool:
        for r, st in pool.imap_unordered(one_time, todo, chunksize=2):
            ev += r
            for sid, (n, pr, ks) in st.items(): c = cov.setdefault(sid, {"frames": 0, "people": set(), "pairs_tested": 0}); c["frames"] += 1; c["people"] |= ks; c["pairs_tested"] += pr
    cov = {s: {"frames_with_a_hand_over_px": c["frames"], "people": sorted(c["people"]), "pairs_tested": c["pairs_tested"]} for s, c in cov.items()}
    ev.sort(key=lambda e: e["t"]); tag = a.tag and "_" + a.tag
    p = S / ("test" + (f"_{BK}" if BK else "")) / f"{a.bake}{tag}.json"; aside(p); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"bake": a.bake, "tuck": a.tuck, "step": a.step, "px": a.px, "times": len(todo), "events": ev, "people": sorted(B["P"]), "shots": sorted(B["cams"]), "coverage": cov}))
    print(f"TEST {a.bake}{tag} {len(todo)} times, {len(ev)} pieces, {sum(bool(e['shots']) for e in ev)} seen by a camera, {time.time() - t0:.0f} s", flush=True)


def clusters(D):
    """events -> hits: one per shot, A, B and part, frames with gaps of at most 4 joined"""
    g = {}
    for e in D["events"]:
        for sid, f, px, box in e["shots"]: g.setdefault((sid, e["A"], e["B"], e["part"]), []).append((f, px, box, e["out_mm"], e["bones"], e["t"]))
    out = []
    for (sid, A, Bn, part), L in g.items():
        L.sort(); run = []
        for x in L:
            if run and x[0] - run[-1][0] > 4: out.append((sid, A, Bn, part, run)); run = []
            run.append(x)
        out.append((sid, A, Bn, part, run))
    H = []
    for sid, A, Bn, part, run in out:
        top = max(run, key=lambda x: x[1]); per = {}
        for x in run: per[x[0]] = per.get(x[0], 0) + x[1]
        bones = sorted({b for x in run for b in x[4]}); fmax = max(per, key=per.get); bx = [x[2] for x in run if x[0] == fmax]; box = [min(b[0] for b in bx), min(b[1] for b in bx), max(b[2] for b in bx), max(b[3] for b in bx)]
        H.append({"shot": sid, "who": A, "through": Bn, "part": part, "bones": bones, "f0": run[0][0], "f1": run[-1][0], "frames": sorted(per), "peak_frame": fmax, "peak_px": round(per[fmax], 1), "box": box, "sticks_out_mm": max(x[3] for x in run)})
    return H


@njit(cache=True, fastmath=True)
def raster(P, Z, T, C, N, img, zb):
    """flat triangles with a depth buffer: P the pixels (x, y), Z the depths, C the colour per triangle, N its shade"""
    H, W = zb.shape
    for j in range(len(T)):
        a, b, c = T[j, 0], T[j, 1], T[j, 2]
        if Z[a] < 0.05 or Z[b] < 0.05 or Z[c] < 0.05: continue
        x0 = max(0, int(min(P[a, 0], P[b, 0], P[c, 0]))); x1 = min(W - 1, int(max(P[a, 0], P[b, 0], P[c, 0])) + 1); y0 = max(0, int(min(P[a, 1], P[b, 1], P[c, 1]))); y1 = min(H - 1, int(max(P[a, 1], P[b, 1], P[c, 1])) + 1)
        den = (P[b, 1] - P[c, 1]) * (P[a, 0] - P[c, 0]) + (P[c, 0] - P[b, 0]) * (P[a, 1] - P[c, 1])
        if x1 < x0 or y1 < y0 or abs(den) < 1e-9: continue
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                u = ((P[b, 1] - P[c, 1]) * (x - P[c, 0]) + (P[c, 0] - P[b, 0]) * (y - P[c, 1])) / den; v = ((P[c, 1] - P[a, 1]) * (x - P[c, 0]) + (P[a, 0] - P[c, 0]) * (y - P[c, 1])) / den; w = 1 - u - v
                if u < 0 or v < 0 or w < 0: continue
                z = u * Z[a] + v * Z[b] + w * Z[c]
                if z < zb[y, x]: zb[y, x] = z; img[y, x, 0] = C[j, 0] * N[j]; img[y, x, 1] = C[j, 1] * N[j]; img[y, x, 2] = C[j, 2] * N[j]


def sketch(h, L, T_, w, hh):
    """the baked people as plain shapes through the shot's camera, the crop only: A's skin orange, A's clothes blue, B's skin tan, B's clothes green"""
    c = B["cams"][h["shot"]]; k = c["f"].index(h["peak_frame"]); i = int(np.argmin(abs(B["times"] - c["t"][k]))); M = np.array(c["M"][k]); fp = c["lens"] / c["sw"] * W_; s = 440 / w; img = np.full((360, 440, 3), 40.0); zb = np.full((360, 440), 1e9)
    for q, P in B["P"].items():
        if q.split(".")[-1] in c["hidden"]: continue
        V = pose(q, i)[0]; r = (V - M[:3, 3]) @ M[:3, :3]; z = -r[:, 2]; px = np.c_[(480 + fp * r[:, 0] / np.maximum(z, 1e-3) - L) * s, (270 - fp * r[:, 1] / np.maximum(z, 1e-3) - T_) * s]; tri = V[P.T]; n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; lit = 0.45 + 0.55 * np.abs(n @ M[:3, 2])
        pal = {h["who"]: [(250, 150, 50), (90, 110, 200), (120, 60, 30), (230, 230, 230)], h["through"]: [(225, 195, 160), (90, 150, 90), (70, 45, 30), (230, 230, 230)]}.get(q, [(150, 130, 120), (105, 105, 105), (60, 50, 45), (160, 160, 160)]); col = np.array([pal[int(x)] for x in P.K], float); raster(px, z, P.T, col, lit, img, zb)
    from PIL import Image
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def depth_of(H):
    """at each hit's peak frame, the deepest skin of the part inside B (mm, to the nearest triangle centre or corner, so a few mm high) and at which bone"""
    from scipy.spatial import cKDTree
    for h in H:
        c = B["cams"][h["shot"]]; i = int(np.argmin(abs(B["times"] - c["t"][c["f"].index(h["peak_frame"])]))); A, Q = B["P"][h["who"]], B["P"][h["through"]]; vv = np.unique(A.T[A.chunks[h["part"]]["F"]]); VA = pose(h["who"], i)[0]; VB = pose(h["through"], i)[0]; P = VA[vv]; near = ((P > VB.min(0) - .02) & (P < VB.max(0) + .02)).all(1); P = P[near]; bn = np.array(A.bones)[A.dom[vv]][near]
        if not len(P): continue
        ins = np.maximum(winding(P, VB, Q.T[Q.K == 1]), winding(P, VB, Q.T[Q.K == 0])) > .5
        if ins.any():
            q = VB[Q.TB]; dm = cKDTree(np.concatenate([q.mean(1), q.reshape(-1, 3)])).query(P[ins])[0]; k = int(dm.argmax()); h["depth_mm"], h["depth_at"] = round(float(dm[k] * 1000), 1), str(bn[ins][k])


def cmd_report(a):
    """the hits of the named bakes' base tests: hits_<name>.json and 4x boxes, largest first. The installed rig: boxes from the frames as they
    are rendered now (a shot whose camera changed since has no such frame and gets no box). A solve that isn't installed: sketches of the baked
    people, and each hit marked new or as installed against the installed tests, with what is gone."""
    from PIL import Image, ImageDraw, ImageFont
    import hashlib
    font = ImageFont.load_default(); names = a.bake.split(","); H, cov, gone = [], {}, []; T_dir = S / ("test" + (f"_{BK}" if BK else "")); D_out = OUT / BK if BK else OUT
    for n in names:
        D = json.loads((T_dir / f"{n}_{a.tag or 'base'}.json").read_text()); cov.update({s: {**c, "bake": n} for s, c in D.get("coverage", {}).items()}); L_ = clusters(D); B.clear(); load(n)
        for h in L_: h["bake"] = n
        depth_of(L_)
        if BK:
            old = S / "test" / f"{n}_{a.tag or 'base'}.json"; key = lambda h: (h["shot"], h["who"], h["through"], h["part"]); OH = clusters(json.loads(old.read_text())) if old.exists() else []
            for h in L_: near = [o for o in OH if key(o) == key(h) and o["f0"] - 6 <= h["f1"] and o["f1"] + 6 >= h["f0"]]; h["installed"] = "new" if not near else f"installed {max(o['peak_px'] for o in near)} px"
            gone += [dict(o, bake=n) for o in OH if not any(key(o) == key(h) and o["f0"] - 6 <= h["f1"] and o["f1"] + 6 >= h["f0"] for h in L_)]
            for h in L_:
                x0, y0, x1, y1 = h["box"]; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; w = max(110, (x1 - x0) + 40); hh = max(90, (y1 - y0) + 40); w, hh = max(w, hh * 110 / 90), max(hh, w * 90 / 110); L = max(0, min(cx - w / 2, W_ - w)); T_ = max(0, min(cy - hh / 2, H_ - hh)); h["_geo"] = (L, T_, w, hh); h["_img"] = sketch(h, L, T_, w, hh); h["box_source"] = "sketch"
        H += L_
    H.sort(key=lambda h: -h["peak_px"]); D_out.mkdir(parents=True, exist_ok=True); tag = "_".join(names) if len(names) < 4 else "all"
    CN = json.loads((S / "cams.json").read_text()); CR = json.loads((S / "cams_as_rendered.json").read_text())          # (the cameras now, and those the frames on disk were rendered on)

    def same(sid, f):
        a_, b = CN.get(sid), CR.get(sid)
        return bool(a_ and b and f in a_["f"] and f in b["f"] and abs(a_["lens"] - b["lens"]) < 1e-6 and np.abs(np.array(a_["M"][a_["f"].index(f)]) - np.array(b["M"][b["f"].index(f)])).max() < 1e-6)

    def on_file(sid):          # (the frames on disk were rendered on the plan's camera file as it is now)
        sj = ROOT / "renders/m5/animatic" / sid / "shot.json"; cf = json.loads(sj.read_text()).get("camera_file") if sj.exists() else None
        return bool(cf) and (ROOT / cf["path"]).exists() and hashlib.sha256((ROOT / cf["path"]).read_bytes()).hexdigest()[:16] == cf["sha256_16"]
    for h in H:
        h["box_image"] = None; x0, y0, x1, y1 = h["box"]
        if BK: L, T_, w, hh = h.pop("_geo"); im = None
        else:
            sd = ROOT / "renders/m5/animatic" / h["shot"]; src = sd / "frames" / f"{h['peak_frame']:04d}.png"; alt = ROOT / f"renders/m5/animatic/review_pass9/{h['shot']}/frames/{h['peak_frame']:04d}.png"; im = None
            h["camera_changed_since_render"] = not (on_file(h["shot"]) or same(h["shot"], h["peak_frame"]))
            if not h["camera_changed_since_render"] and src.exists(): im = Image.open(src).convert("RGB"); h["box_source"] = "the shot's frames"
            elif alt.exists(): im = Image.open(alt).convert("RGB"); h["box_source"] = "the pass 9 stills"
            if im is None: continue
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; w, hh = max(110, (x1 - x0) + 40), max(90, (y1 - y0) + 40); w, hh = max(w, hh * 110 / 90), max(hh, w * 90 / 110); L, T_ = max(0, min(cx - w / 2, W_ - w)), max(0, min(cy - hh / 2, H_ - hh)); h["_img"] = im.crop((int(L), int(T_), int(L + w), int(T_ + hh))).resize((440, 360), Image.LANCZOS)
        d = ImageDraw.Draw(h["_img"]); s = 440 / w; d.rectangle([(x0 - L) * s - 2, (y0 - T_) * s - 2, (x1 - L) * s + 2, (y1 - T_) * s + 2], outline=(255, 60, 60)); h["zoom"] = round(s, 2)
    shown = [h for h in H if "_img" in h]; cols = 4; o = Image.new("RGB", (cols * 446, max(1, -(-len(shown) // cols)) * 386), (25, 25, 25)); d = ImageDraw.Draw(o)
    for k, h in enumerate(shown):
        X, Y = (k % cols) * 446, (k // cols) * 386; o.paste(h["_img"], (X, Y + 22)); d.text((X + 3, Y + 1), f"{k+1} {h['shot']} f{h['peak_frame']} ({h['f0']}-{h['f1']}) {h['who']} {h['part']} through {h['through']}", font=font, fill=(255, 220, 100)); d.text((X + 3, Y + 11), f"{h['peak_px']} px, out {h['sticks_out_mm']} mm, depth {h.get('depth_mm')} mm, zoom x{h['zoom']}" + (f", {h['installed']}" if BK else ""), font=font, fill=(200, 200, 200)); h["box_image"] = f"{tag}.jpg #{k+1}"
    aside(D_out / f"{tag}.jpg"); o.save(D_out / f"{tag}.jpg", quality=90)
    for h in H: h.pop("_img", None)
    aside(D_out / f"hits_{tag}.json"); (D_out / f"hits_{tag}.json").write_text(json.dumps({"hits": H, "gone_against_installed": gone, "coverage": cov}, indent=1)); print(len(H), "hits;", len(shown), "with a box ->", D_out / f"{tag}.jpg")
    for h in H: print(f"{h['shot']:6s} {h['f0']}-{h['f1']} ({len(h['frames'])}f) {h['who']} {h['part']} {'/'.join(b_.replace('Right','R').replace('Left','L').replace('Hand','') for b_ in h['bones'][:4])} through {h['through']}: peak {h['peak_px']} px at {h['peak_frame']}, out {h['sticks_out_mm']} mm, depth {h.get('depth_mm')} mm, {h['box_image'] or 'no frame on this camera'}" + (f", {h['installed']}" if BK else ""))
    if BK: print("GONE against the installed:", [(g["shot"], g["f0"], g["f1"], g["who"], g["peak_px"]) for g in gone])


def cmd_gate(a):
    """a solve that isn't installed, swept: for each span its joints root has, bake (one Blender, this one's own), test, then the report"""
    import subprocess
    spans = a.spans.split(",") if a.spans else ["verse3", "final", "chorus2", "chorus1_tail", "verse1", "rotation2", "verse2", "clones", "rotation1", "chorus1"]
    sub = {"final": "D", "clones": "clones"}; done = []; J = Path(a.joints) if a.joints else None
    for w in spans:
        if J and not (J / sub.get(w, w) / ("joints_solved.npz" if w in sub else "joints.npz")).exists(): print("no", J / sub.get(w, w), "- skipped", flush=True); continue
        if not J and not (S / f"bake_{BK}" / w / "meta.json").exists(): print(w, "has no bake and no --joints was given - skipped", flush=True); continue
        if J:
            aside(S / f"bake_{BK}" / w)          # (a bake that fails must not leave an earlier one to be tested in its place)
            log = S / "logs" / f"gate_{BK}_{w}.log"; aside(log); log.parent.mkdir(parents=True, exist_ok=True)
            cmd = ["blender", "-b", "--factory-startup", "-t", "8", "--python-exit-code", "1", "--python", str(ROOT / "scripts/m5/skin_bake.py"), "--", "clones" if w in sub else "class", w, "--tag", BK, "--joints", str(J)] + (["--rig", a.rig] if a.rig else []) + (["--grip", a.grip] if a.grip else [])
            with log.open("w") as fh: rc = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT, cwd=ROOT).returncode
            if rc or not (S / f"bake_{BK}" / w / "meta.json").exists(): print(w, "NOT BAKED, rc", rc, "see", log, flush=True); continue
        rc = subprocess.run([sys.executable, str(Path(__file__).resolve()), "test", w, "--bakes", BK, "--tag", "base", "--px", str(a.px), "--step", str(a.step), "--procs", str(a.procs)], cwd=ROOT).returncode
        if rc == 0: done.append(w)
    if done: a.bake = ",".join(done); a.tag = "base"; cmd_report(a)
    print("GATE", BK, "swept:", done, "| not swept:", [w for w in spans if w not in done], flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("what"); ap.add_argument("bake", nargs="?", default="")
    ap.add_argument("--tuck", default=""); ap.add_argument("--step", type=int, default=1); ap.add_argument("--px", type=float, default=25.0); ap.add_argument("--geo", default=""); ap.add_argument("--procs", type=int, default=10); ap.add_argument("--tag", default=""); ap.add_argument("--bakes", default=""); ap.add_argument("--rig", default=""); ap.add_argument("--grip", default=""); ap.add_argument("--joints", default=""); ap.add_argument("--spans", default=""); ap.add_argument("--geo-only", action="store_true", help="the --geo pairs only, no camera")
    a = ap.parse_args()
    global BK
    BK = a.bakes or (a.bake if a.what == "gate" else "")
    if a.what == "gate": return cmd_gate(a)
    if a.what == "test": cmd_test(a)
    elif a.what == "report": cmd_report(a)


if __name__ == "__main__":
    os.environ.setdefault("OMP_NUM_THREADS", "1"); main()
