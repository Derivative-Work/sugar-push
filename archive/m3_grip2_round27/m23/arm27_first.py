"""Round 27 (coordinator, after the first full measure of D27): the solve's contact model becomes hand plus forearm skin for both dancers,
with no capped cut at either wrist, as scripts/m5/contact.py --arm-skin measures a bake (the depth of record for bakes since QH7yB2). The
first D27 slid her heel to his cut wrist and his fingers through her forearm, where hk27's hand-only kit (cut wrists left out) saw nothing.

The skins: the rig's own body meshes of lead2 and follow3 (the QH8b bake's mesh_*.npz, scratch/m3_dance/r42/bkW_QH8b/c60b, read only):
the vertices whose dominant bone is a hand bone or the forearm, cut at the elbow (contact.ArmSkin's rule), skinned here with the hold
model's hand and finger bones (m3/batch.build: the hold model's hands are these meshes' hand vertices with the forearm moving with the hand;
checked to 0.0 mm) and a forearm bone of our own:
  - his: as the rig played QH8a6's base in the QH8b bake (his hand there is QH8a6's to 0.03 degrees through 1312), his forearm bone in his
    hand bone's frame per frame; where QH8b's hand of his isn't QH8a6's, the axis from QH8a6's elbow and wrist and the roll carried from
    the last good frame;
  - hers: the rig's forearm bone as export21b gives it (m20/export21b.forearm: the arm plane's normal turned by wrist17's twist about the
    forearm; checked on the QH8c3 bake against D26b's rows: the bone's rotation to about 3 degrees and its head to 1 mm), head at her elbow.

The proxy (Arms.measure): her hand's skin points against his hand plus forearm, his hand's against hers, point to plane within 6 mm of the
skin; past that, inside when inside the capped hand (a winding-number grid, 2 mm) or the forearm's tube (ellipses fitted to the forearm's
skin every 1 cm along the bone). The sandwich as scripts/m5/sandwich.py reads it (two of his points touching her, within 4 cm, normals more
than 120 degrees apart, facing, a point of the segment between them inside her capped hand by the winding grid). Touch, gap and his index
on her back as hk27.Contact (hand to hand).
The exact read (Arms.exact): the skins posed in full, his hand bone where QH8a6 has it in the world, contact.measure with arm= (the
--arm-skin read) and sandwich.check on the hand meshes, as contact.py --bake --arm-skin reads a bake.
  .venv/bin/python scratch/m3_dance/grip2/m23/arm27.py build          (m23/cache/arm27.npz: occupancy grids, forearm tubes, his forearm per frame)
  .venv/bin/python scratch/m3_dance/grip2/m23/arm27.py read rows=<spline27_x.json> [frames=a:b] [out=<m23/arm27read_x.json>]"""
import os as _os; _os.environ.setdefault("OMP_NUM_THREADS", "2"); _os.environ.setdefault("NUMBA_NUM_THREADS", "6")
import sys, json, math
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
M23 = Path(__file__).resolve().parent; G = M23.parent; ROOT = M23.parents[3]
CACHE = M23 / "cache" / "arm27.npz"; assert CACHE.parent == M23 / "cache"
BAKE = ROOT / "scratch/m3_dance/r42/bkW_QH8b"; PIECES = ("c60a", "c60b", "c60c")
for p_ in (ROOT / "scripts/m5", G / "m20", M23): sys.path.insert(0, str(p_))
import handgeo as geo
SHAPES = {"C": (8, 5, 3), "M": (18, 22, 14), "K": (30, 40, 25), "H": (40, 55, 35), "F": (0, 0, 0)}
FAR = 0.006; STEP = 0.002; FRAMES = list(range(1232, 1321))
FING = ("Thumb", "Index", "Middle", "Ring", "Pinky")


def _hold():
    """the hold model (m3/batch.build for lead2/follow3 main I stretch) and the palms pose"""
    import torch; torch.set_num_threads(2)
    for p_ in (G / "m4", G / "m3", G): sys.path.insert(0, str(p_))
    JJ = json.loads((G / "m3/jobs.json").read_text()); i_ = next(i for i, j in enumerate(JJ) if j["pairing"] == ["lead2", "follow3"] and j["pair"] == "main" and j["hold"] == "I" and j["tension"] == "stretch")
    _argv = sys.argv; sys.argv = [_argv[0], str(G / "m3/jobs.json"), str(i_)]
    import batch as B
    sys.argv = _argv
    H = B.build(JJ[i_]); PT = next(p for p in (G / "m12/palms_final/lead2__follow3__main__palms.json", G / "m11/palms_final/lead2__follow3__main__palms.json", G / "m6/palms_final/lead2__follow3__main__palms.json") if p.exists())
    return H, B, B.load(json.loads(PT.read_text())["pose"])


def _bones_in_hand(H, B, q, side, flex=None):
    """{bone: 4x4} of one hand's bones in its own hand bone's frame, at pose q (her fingers flex1-3 = flex when given)"""
    import torch
    q = dict(q)
    if flex is not None:
        for n_ in ("FIndex", "FMiddle", "FRing", "FPinky"): v_ = [float(x) for x in q[n_]]; q[n_] = B.T_([flex[0], flex[1], flex[2], v_[3]])
    with torch.no_grad(): _, _, ML, MF = H.hands(dict(q, tilt=0))
    M = ML if side == "Left" else MF; M = {k: v.numpy().astype(float) for k, v in M.items()}; inv = np.linalg.inv(M[f"{side}Hand"]); return {k: inv @ v for k, v in M.items()}


class Skin:
    """one dancer's hand and forearm skin (contact.ArmSkin's vertices), skinned by bone matrices given in one frame"""
    def __init__(self, who, side):
        d = np.load(BAKE / "c60b" / f"mesh_{who}.npz"); meta = json.loads((BAKE / "c60b/meta.json").read_text()); mm = meta["mesh"] if isinstance(meta["mesh"], dict) else eval(meta["mesh"]); nb = mm[who][0][2]
        bones = [b.split(":")[-1] for b in d["bones"]]; self.bones = bones; self.side = side; self.rest = d["rest"].astype(float)
        V, I, X = d["V"][:nb].astype(float), d["I"][:nb].astype(int), d["X"][:nb].astype(float); X = X / np.maximum(X.sum(1, keepdims=True), 1e-12)
        T = d["T"][d["K"] == 0]; T = T[(T < nb).all(1)]
        dom = np.array([bones[I[v][X[v].argmax()]] if X[v].max() > 0 else "" for v in range(nb)]); arm = np.array([s_.startswith(f"{side}Hand") or s_ == f"{side}ForeArm" for s_ in dom])
        Ta = T[arm[T].all(1)]; idx = np.unique(Ta); rm = -np.ones(nb, int); rm[idx] = np.arange(len(idx))
        self.T = rm[Ta].astype(np.int64); self.V = V[idx]; self.I, self.X = I[idx], X[idx].copy(); self.dom = dom[idx]
        own = np.array([[bones[i].startswith(f"{side}Hand") or bones[i] == f"{side}ForeArm" for i in row] for row in self.I]); self.stray = float((self.X * ~own).max())
        self.X[~own] = 0.0; self.X = self.X / np.maximum(self.X.sum(1, keepdims=True), 1e-12)          # (follow3's one stray weight, 0.0006 of her left middle finger on a right index vertex: left out)
        self.hand = np.char.startswith(self.dom.astype(str), f"{side}Hand"); self.fa = self.dom == f"{side}ForeArm"
        self.Th = self.T[self.hand[self.T].all(1)]          # (the hand's own triangles: the hold model's mesh, cut at the wrist)
        used = sorted({bones[i] for v in range(len(idx)) for i, w in zip(self.I[v], self.X[v]) if w > 1e-6})
        assert all(b.startswith(f"{side}Hand") or b == f"{side}ForeArm" for b in used), used
        self.fa_i = bones.index(f"{side}ForeArm"); self.w_fa = np.array([sum(w for i, w in zip(self.I[v], self.X[v]) if i == self.fa_i) for v in range(len(idx))])
        self.moving = self.w_fa > 1e-6; self.bd = geo.boundary(self.T, len(self.V))
    def pose(self, M):
        """vertices with bone matrices M {bone: 4x4} (posed bone matrices, one frame); bones not given: identity skinning"""
        K = np.stack([(M[b] @ np.linalg.inv(self.rest[i])) if b in M else np.eye(4) for i, b in enumerate(self.bones)])
        A = (np.where((self.I >= 0)[..., None, None], K[np.maximum(self.I, 0)], 0) * self.X[..., None, None]).sum(1); return np.einsum("nij,nj->ni", A, np.c_[self.V, np.ones(len(self.V))])[:, :3]
    def split(self, Mh):
        """the skinning split for the fast pose: with the hand's bones Mh (hand frame) fixed, each vertex = P0 + w_fa * (forearm 4x4 @ L)"""
        Mx = dict(Mh); Mx[f"{self.side}ForeArm"] = np.zeros((4, 4)); P0 = self.pose(Mx)          # (the hand bones' share; the forearm's share zeroed)
        L = (np.linalg.inv(self.rest[self.fa_i]) @ np.c_[self.V, np.ones(len(self.V))].T).T[:, :3]; return P0, L
    def kp21(self, M):
        """21 hand keypoints from the posed bones (geo.BakeHand.at's rule)"""
        s = self.side; k = [M[f"{s}Hand"][:3, 3]]
        for f in FING:
            h = [M[f"{s}Hand{f}{j}"][:3, 3] for j in (1, 2, 3)]; d3 = h[2] - h[1]; k += h + [h[2] + M[f"{s}Hand{f}3"][:3, 1] / np.linalg.norm(M[f"{s}Hand{f}3"][:3, 1]) * 0.85 * np.linalg.norm(d3)]
        return np.array(k)


def _outward(V, T, ti, Q):
    N = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); N = N[ti]
    cap = geo.close_holes(V, T); k = np.linspace(0, len(Q) - 1, min(len(Q), 300)).astype(int); sgn = -1.0 if (geo.winding(Q[k] + 0.002 * N[k], *cap) > 0.5).mean() > 0.5 else 1.0
    return sgn


def _occ(V, T, pad=0.012, step=STEP):
    """winding-number occupancy of the capped mesh on a grid: (origin, step, uint8 grid)"""
    lo = V.min(0) - pad; hi = V.max(0) + pad; n = np.ceil((hi - lo) / step).astype(int) + 1
    g = np.stack(np.meshgrid(*[lo[i] + step * np.arange(n[i]) for i in range(3)], indexing="ij"), -1).reshape(-1, 3)
    cap = geo.close_holes(V, T); w = geo.winding(g, *cap) > 0.5; return lo, step, w.reshape(n).astype(np.uint8)


def _occ_at(o, Q):
    lo, step, g = o; u = (Q - lo) / step; i = np.floor(u).astype(int); f = u - i; n = np.array(g.shape); ok = ((i >= 0) & (i < n - 1)).all(1); out = np.zeros(len(Q))
    if ok.any():
        ii, ff = i[ok], f[ok]; acc = np.zeros(len(ii))
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    w_ = (ff[:, 0] if dx else 1 - ff[:, 0]) * (ff[:, 1] if dy else 1 - ff[:, 1]) * (ff[:, 2] if dz else 1 - ff[:, 2]); acc += w_ * g[ii[:, 0] + dx, ii[:, 1] + dy, ii[:, 2] + dz]
        out[ok] = acc
    return out > 0.5


def _tube(Lfa, w_fa):
    """the forearm's tube in its bone's frame (rest-local): per 1 cm slice along y, the ellipse (centre x, z, axes, half-widths)"""
    P = Lfa[w_fa > 0.5]; y0, y1 = float(P[:, 1].min()), float(P[:, 1].max()); out = []
    for y in np.arange(y0, y1 + 1e-9, 0.01):
        S = P[np.abs(P[:, 1] - y) <= 0.0075][:, [0, 2]]
        if len(S) < 5: continue
        c = S.mean(0); C = np.cov((S - c).T); ev, E = np.linalg.eigh(C); uv = (S - c) @ E; ax = np.abs(uv).max(0); out.append([y, c[0], c[1], E[0, 0], E[1, 0], E[0, 1], E[1, 1], ax[0], ax[1]])
    return np.array(out)


def _in_tube(tb, Q):
    """Q (forearm-local) inside the tube (the slices' ellipses, nearest slice), 2 mm inside the fitted edge"""
    if len(Q) == 0: return np.zeros(0, bool)
    y = Q[:, 1]; j = np.clip(np.searchsorted(tb[:, 0], y), 0, len(tb) - 1); j0 = np.clip(j - 1, 0, len(tb) - 1); j = np.where(np.abs(tb[j0, 0] - y) < np.abs(tb[j, 0] - y), j0, j); t = tb[j]
    inside_y = (y >= tb[0, 0] - 0.005) & (y <= tb[-1, 0] + 0.005); d = np.c_[Q[:, 0] - t[:, 1], Q[:, 2] - t[:, 2]]
    u = d[:, 0] * t[:, 3] + d[:, 1] * t[:, 4]; v = d[:, 0] * t[:, 5] + d[:, 1] * t[:, 6]; a = np.maximum(t[:, 7] - 0.002, 1e-3); b = np.maximum(t[:, 8] - 0.002, 1e-3)
    return inside_y & ((u / a) ** 2 + (v / b) ** 2 < 1.0)


def least_rot(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); v = np.cross(a, b); c = float(a @ b); s = np.linalg.norm(v)
    if s < 1e-9: return np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K * ((1 - c) / s ** 2)


def build():
    from jointfree23 import JF
    H, B, q0 = _hold(); out = {}
    his, her = Skin("lead2", "Left"), Skin("follow3", "Right")
    Mh_his = _bones_in_hand(H, B, q0, "Left"); out["his_hand_bones"] = json.dumps({k: v.tolist() for k, v in Mh_his.items()})
    Vh = his.pose(dict(Mh_his, LeftForeArm=Mh_his["LeftHand"])); o = _occ(Vh, his.Th); out["occ_his_lo"], out["occ_his_g"] = o[0], o[2]
    for s, fl in SHAPES.items():
        Mb = _bones_in_hand(H, B, q0, "Right", fl); out[f"her_{s}_bones"] = json.dumps({k: v.tolist() for k, v in Mb.items()})
        Vf = her.pose(dict(Mb, RightForeArm=Mb["RightHand"])); o = _occ(Vf, her.Th); out[f"occ_her_{s}_lo"], out[f"occ_her_{s}_g"] = o[0], o[2]
        print("occupancy", s, o[2].shape, int(o[2].sum()), flush=True)
    for nm, sk in (("his", his), ("her", her)):
        L = (np.linalg.inv(sk.rest[sk.fa_i]) @ np.c_[sk.V, np.ones(len(sk.V))].T).T[:, :3]; out[f"tube_{nm}"] = _tube(L, sk.w_fa)
    # his forearm bone in his hand bone's frame per frame: the QH8b bake where its hand of his is QH8a6's
    jf = JF("QH8a6"); Z = np.load(ROOT / "scratch/m3_dance/r42/rx/QH8a6r/joints.npz", allow_pickle=True); FZ = [int(x) for x in Z["frames"]]; KL = np.asarray(Z["kp_lead2"], float)
    d = np.load(BAKE / "c60b/mesh_lead2.npz"); bl = [x.split(":")[-1] for x in d["bones"]]; rest = d["rest"].astype(float); got = {}
    for pc in PIECES:
        P = np.load(BAKE / pc / "poses.npz")
        for k, t in enumerate(P["times"]):
            f = int(t)
            if f not in FRAMES: continue
            Mh = P["K_lead2"][k][bl.index("LeftHand")].astype(float) @ rest[bl.index("LeftHand")]; Mf = P["K_lead2"][k][bl.index("LeftForeArm")].astype(float) @ rest[bl.index("LeftForeArm")]
            R_, t_, _ = jf.world(f); ang = math.degrees(math.acos(np.clip((np.trace(Mh[:3, :3].T @ R_) - 1) / 2, -1, 1))); got[f] = (ang, np.linalg.inv(Mh) @ Mf, float(np.linalg.norm(Mh[:3, 3] - t_)))
    FA = []; src = []; last = None
    for f in FRAMES:
        ang, Mrel, dt = got[f]
        if ang < 0.5 and dt < 1e-3: FA.append(Mrel); src.append("QH8b"); last = Mrel; continue
        R_, t_, _ = jf.world(f); j = FZ.index(f); Eh = R_.T @ (KL[j, 6] - t_); Wh = R_.T @ (KL[j, 7] - t_); ax = (Wh - Eh) / np.linalg.norm(Wh - Eh)
        Rr = least_rot(last[:3, 1], ax) @ last[:3, :3]; M = np.eye(4); M[:3, :3] = Rr; M[:3, 3] = Eh; FA.append(M); src.append(f"QH8a6 axis, roll from the last QH8b frame ({ang:.1f} deg off)")
    out["his_forearm"] = np.stack(FA); out["frames"] = np.array(FRAMES)
    np.savez(CACHE, **out); (M23 / "cache/arm27.json").write_text(json.dumps({"his_forearm_source": dict(zip(map(str, FRAMES), src)), "bake": str(BAKE.relative_to(ROOT)), "step": STEP}, indent=0))
    print(CACHE, "his forearm from QH8b at", sum(s_ == "QH8b" for s_ in src), "of", len(src), "frames")


class Arms:
    """the hand plus forearm contact model (see the module's doc)"""
    def __init__(self, sub=1, shapes=("C", "M")):
        import hk27
        Z = np.load(CACHE); self.frames = [int(x) for x in Z["frames"]]; self.his_fa = Z["his_forearm"]
        self.his, self.her = Skin("lead2", "Left"), Skin("follow3", "Right")
        self.Mhis = {k: np.asarray(v) for k, v in json.loads(str(Z["his_hand_bones"])).items()}; self.Mher = {s: {k: np.asarray(v) for k, v in json.loads(str(Z[f"her_{s}_bones"])).items()} for s in shapes}
        self.occ_his = (Z["occ_his_lo"], STEP, Z["occ_his_g"]); self.occ_her = {s: (Z[f"occ_her_{s}_lo"], STEP, Z[f"occ_her_{s}_g"]) for s in shapes}; self.tube = {"his": Z["tube_his"], "her": Z["tube_her"]}
        # sample points (the elbow ring's triangles out, as contact.py), split: rigid in the hand's frame / moving with the forearm
        self.smp = {}
        for nm, sk in (("his", self.his), ("her", self.her)):
            ti, bc, ar = geo.sample(sk.V, sk.T, STEP); keep = ~sk.bd[sk.T[ti]].any(1); ti, bc, ar = ti[keep], bc[keep], ar[keep]
            mov = sk.moving[sk.T[ti]].any(1); handpt = sk.hand[sk.T[ti]].all(1); self.smp[nm] = dict(ti=ti, bc=bc, ar=ar, mov=mov, handpt=handpt)
        self.P0 = {}; self.L = {}; self.rig = {}
        P0, L = self.his.split(self.Mhis); self.P0["his"] = P0; self.L["his"] = L; self.sgn = {}
        for s in shapes: P0, L = self.her.split(self.Mher[s]); self.P0[("her", s)] = P0; self.L[("her", s)] = L
        # rigid parts: KD trees and normals in the hand's frame
        Vh = self.his.pose(dict(self.Mhis, LeftForeArm=self.Mhis["LeftHand"])); sm = self.smp["his"]; Q = geo.at(Vh, self.his.T, sm["ti"], sm["bc"]); self.sgn["his"] = _outward(Vh, self.his.T, sm["ti"], Q)
        r = ~sm["mov"]; self.rig["his"] = self._pts(Vh, self.his, sm, r, self.sgn["his"])
        for s in shapes:
            Vf = self.her.pose(dict(self.Mher[s], RightForeArm=self.Mher[s]["RightHand"])); sm = self.smp["her"]; Q = geo.at(Vf, self.her.T, sm["ti"], sm["bc"]); self.sgn[("her", s)] = _outward(Vf, self.her.T, sm["ti"], Q)
            self.rig[("her", s)] = self._pts(Vf, self.her, sm, ~sm["mov"], self.sgn[("her", s)])
        # the hand-only rules (touch, gap, his index on her back) from hk27, hand to hand
        self.K = hk27.load(); self.C = hk27.Contact(self.K, sub=sub); self.sub = sub
        hs = self.smp["his"]; self.his_hand_pts = hs["handpt"]
    def _pts(self, V, sk, sm, m, sgn):
        ti, bc = sm["ti"][m], sm["bc"][m]; Q = geo.at(V, sk.T, ti, bc); N = np.cross(V[sk.T[ti, 1]] - V[sk.T[ti, 0]], V[sk.T[ti, 2]] - V[sk.T[ti, 0]]); N = sgn * N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
        return dict(Q=Q, N=N, tr=cKDTree(Q), ar=sm["ar"][m], hand=sm["handpt"][m])
    def fidx(self, f): return self.frames.index(f)
    def his_moving(self, f):
        """his forearm and wrist skin's sample points and normals at frame f, in his hand bone's frame (cached)"""
        key = ("hm", f)
        if key not in self.rig:
            Mfa = self.his_fa[self.fidx(f)]; V = self.P0["his"] + self.his.w_fa[:, None] * (Mfa[:3, :3] @ self.L["his"].T).T + self.his.w_fa[:, None] * Mfa[:3, 3]
            self.rig[key] = self._pts(V, self.his, self.smp["his"], self.smp["his"]["mov"], self.sgn["his"])
        return self.rig[key]
    def her_moving(self, s, Mfa_h):
        """her forearm and wrist skin at her forearm bone Mfa_h (4x4 in HER hand bone's frame)"""
        V = self.P0[("her", s)] + self.her.w_fa[:, None] * (Mfa_h[:3, :3] @ self.L[("her", s)].T).T + self.her.w_fa[:, None] * Mfa_h[:3, 3]
        return self._pts(V, self.her, self.smp["her"], self.smp["her"]["mov"], self.sgn[("her", s)])
    @staticmethod
    def _sd(Qq, parts, occ_fn):
        """signed distance of Qq to the union of the parts' sample clouds (point to plane within FAR; past it, inside by occ_fn)"""
        best = np.full(len(Qq), np.inf); val = np.zeros(len(Qq))
        for p in parts:
            d, j = p["tr"].query(Qq, distance_upper_bound=0.03); ok = np.isfinite(d) & (d < best); best[ok] = d[ok]; val[ok] = np.einsum("ij,ij->i", Qq[ok] - p["Q"][j[ok]], p["N"][j[ok]])
        far = ~np.isfinite(best) | (best > FAR); out = val.copy(); out[~np.isfinite(best)] = 0.03
        if far.any():
            ins = occ_fn(Qq[far]); dd = np.where(np.isfinite(best[far]), best[far], 0.03); out[far] = np.where(ins, -dd, dd)
        return out
    def measure(self, f, R, t, s, Mfa_his_frame=None, sandwich=True):
        """her hand (R, t in his hand bone's frame, finger shape s) and her forearm bone Mfa_his_frame (4x4 in his hand bone's frame; None:
        hers left out) at frame f. -> deepest (mm, the worse way), deep_hers, deep_his, sandwich_pairs, and hk27's touch, gap, index_on_back, ok"""
        Rt = np.eye(4); Rt[:3, :3] = R; Rt[:3, 3] = t; inv = np.linalg.inv(Rt)
        hm = self.his_moving(f); hr = self.rig["his"]; tbh = self.tube["his"]; Mfh = self.his_fa[self.fidx(f)]; iMfh = np.linalg.inv(Mfh)
        occ_his = lambda Q: _occ_at(self.occ_his, Q) | _in_tube(tbh, (iMfh[:3, :3] @ Q.T).T + iMfh[:3, 3])
        # her hand's points (rigid part, hand triangles only: contact.py samples the hand meshes) in his frame
        her_r = self.rig[("her", s)]; Ph = her_r["Q"][her_r["hand"]] @ R.T + t
        if self.sub > 1: Ph = Ph[::self.sub]
        sd_h = self._sd(Ph, [hr, hm], occ_his)
        parts_her = [self.rig[("her", s)]]; Mfa_her = None
        if Mfa_his_frame is not None: Mfa_her = inv @ Mfa_his_frame; parts_her.append(self.her_moving(s, Mfa_her))
        tbf = self.tube["her"]; iMff = np.linalg.inv(Mfa_her) if Mfa_her is not None else None
        occ_her = lambda Q: _occ_at(self.occ_her[s], Q) | (_in_tube(tbf, (iMff[:3, :3] @ Q.T).T + iMff[:3, 3]) if iMff is not None else np.zeros(len(Q), bool))
        Hp = hr["Q"][hr["hand"]]
        if self.sub > 1: Hp = Hp[::self.sub]
        Hq = (Hp - t) @ R; sd_f = self._sd(Hq, parts_her, occ_her)
        dh, df = max(0.0, -float(sd_h.min())) * 1000, max(0.0, -float(sd_f.min())) * 1000; out = {"deepest": max(dh, df), "deep_hers": dh, "deep_his": df}
        base = self.C.measure(R, t, s, rules=True); out.update(touch=base["touch"], gap=base["gap"], index_on_back=base["index_on_back"], deep_hand_hk27=base["deepest"])
        npair = 0
        if sandwich:
            tm = np.flatnonzero(np.abs(sd_f) <= 0.003)
            if len(tm) > 1:
                Pm = Hq[tm]; Nm = (hr["N"][hr["hand"]][::self.sub] if self.sub > 1 else hr["N"][hr["hand"]])[tm] @ R; cand = cKDTree(Pm).query_pairs(0.04, output_type="ndarray")
                if len(cand):
                    i, jx = cand[:, 0], cand[:, 1]; v = Pm[jx] - Pm[i]
                    okp = ((Nm[i] * Nm[jx]).sum(1) < -0.5) & ((v * Nm[i]).sum(1) > 0.002) & ((-v * Nm[jx]).sum(1) > 0.002); i, jx = i[okp], jx[okp]
                    if len(i):
                        S_ = np.concatenate([Pm[i] + (Pm[jx] - Pm[i]) * u for u in (0.3, 0.5, 0.7)]); npair = int(_occ_at(self.occ_her[s], S_).reshape(3, -1).any(0).sum())
        out["sandwich_pairs"] = npair; out["ok"] = out["deepest"] <= 3.0 and out["touch"] > 0.0 and npair == 0 and out["index_on_back"] <= 0.2; return out
    def exact(self, f, R, t, s, Mfa_his_frame, world=None):
        """the --arm-skin read: contact.measure(arm=) and sandwich.check on the posed skins, in the world (his hand bone where QH8a6 has it)"""
        if not hasattr(self, "_CM"):
            import importlib.util as iu
            sys.path.insert(0, str(ROOT / "scripts/m5"))
            for nm_, fn_ in (("_CM", "contact"), ("_SWC", "sandwich")):          # (scripts/m5's, by path: grip2/ has older modules of these names)
                sp = iu.spec_from_file_location(f"{fn_}_m5_arm27", str(ROOT / f"scripts/m5/{fn_}.py")); mo = iu.module_from_spec(sp); sp.loader.exec_module(mo); setattr(self, nm_, mo)
        CM, SWC = self._CM, self._SWC
        if world is None:
            from jointfree23 import JF
            if not hasattr(self, "_jf"): self._jf = JF("QH8a6")
            R_, t_, _ = self._jf.world(f); world = np.eye(4); world[:3, :3] = R_; world[:3, 3] = t_
        Rt = np.eye(4); Rt[:3, :3] = R; Rt[:3, 3] = t
        Mh = {k: world @ v for k, v in self.Mhis.items()}; Mh["LeftForeArm"] = world @ self.his_fa[self.fidx(f)]
        Mf = {k: world @ Rt @ v for k, v in self.Mher[s].items()}; Mf["RightForeArm"] = world @ Mfa_his_frame
        VA, VB = self.his.pose(Mh), self.her.pose(Mf); kA, kB = geo.kp66(self.his.kp21(Mh), "Left"), geo.kp66(self.her.kp21(Mf), "Right")
        A, TA = self._sub(VA, self.his.Th); Bv, TB = self._sub(VB, self.her.Th)
        z = {"A": A, "B": Bv, "AF": TA, "BF": TB, "kL": kA, "kF": kB}; arm = {"his": (VA, self.his.T), "hers": (VB, self.her.T)}
        m = CM.measure(z, "Left", "Right", None, False, arm); sw = SWC.check(A, TA, Bv, TB, kA, kB, "Left", "Right")
        return {"deep_hers_mm": m["hers"]["deepest_mm"], "deep_hers_at": m["hers"]["deepest_at"], "deep_his_mm": m["his"]["deepest_mm"], "deep_his_at": m["his"]["deepest_at"],
                "touch_cm2": m["hers"]["area_1mm_cm2"], "gap_mm": round(max(m["hers"]["nearest_mm"], 0.0), 2), "sandwich_ok": bool(sw["ok"]), "sandwiches": sw["sandwiches"][:2],
                "index_on_her_back_cm2": sw["his_index_on_her_back_cm2"], "way_out_mm": sw["mouth_minus_her_finger_mm"],
                "ok": bool(max(m["hers"]["deepest_mm"], m["his"]["deepest_mm"]) <= 3.0 and sw["ok"] and m["hers"]["area_1mm_cm2"] > 0)}
    @staticmethod
    def _sub(V, Th):
        idx = np.unique(Th); rm = -np.ones(len(V), int); rm[idx] = np.arange(len(idx)); return V[idx], rm[Th]


_WR = {}
def fa_matrix(S_h, E_h, M):
    """her forearm bone (4x4, his hand bone's frame) as export21b gives the rig: the arm plane's normal turned by wrist17's twist (the
    reading refine27.palms_read and export27 write as "twist"), head at her elbow E_h"""
    import wrist17 as W_
    if "rest" not in _WR: _WR["rest"] = W_.rest_axes("lead2__follow3")
    RELA, NLA, TLA = _WR["rest"]; Wp = M[:3, 3]; fa = (Wp - E_h) / np.linalg.norm(Wp - E_h); hn = np.cross(E_h - S_h, Wp - E_h); xx = hn / max(np.linalg.norm(hn), 1e-9); xx = xx - fa * (xx @ fa); xx /= np.linalg.norm(xx)
    F0 = np.stack([xx, fa, np.cross(xx, fa)], 1); _, _, tw, _ = W_.reading(M[:3, :3], F0, RELA, NLA, TLA); out = np.eye(4); out[:3, :3] = W_.rot_about(fa, math.radians(tw)) @ F0; out[:3, 3] = E_h; return out


if __name__ == "__main__":
    _a = sys.argv[1:]; opt = lambda k, d=None: next((x.split("=", 1)[1] for x in _a if x.startswith(k + "=")), d)
    if _a and _a[0] == "build": build(); sys.exit()
    if _a and _a[0] == "read":
        P = json.loads((ROOT / opt("rows")).read_text()); rows = P["rows"]; fr = opt("frames"); A = Arms(sub=1, shapes=tuple(sorted({r["shape"] for r in rows})))
        if fr: a_, b_ = map(int, fr.split(":")); rows = [r for r in rows if a_ <= r["frame"] <= b_]
        import gridsum20 as GS; Q = {r["frame"]: r for r in GS.qrows("QH8a6")["lead2/follow3 at 60"]["rows"]}; res = []
        for r in rows:
            f = r["frame"]; M = np.asarray(r["her_hand_in_his_hand_bone"], float); from jointfree23 import JF
            if not hasattr(A, "_jf"): A._jf = JF("QH8a6")
            R_, t_, _ = A._jf.world(f); E_h = R_.T @ (np.asarray(r["elbow_world_cm"], float) / 100.0 - t_); S_h = np.asarray(Q[f]["her_shoulder_in_his_hand"], float)
            Fm = fa_matrix(S_h, E_h, M); px = A.measure(f, M[:3, :3], M[:3, 3], r["shape"], Fm); ex = A.exact(f, M[:3, :3], M[:3, 3], r["shape"], Fm)
            res.append({"frame": f, "count": r["count"], "proxy": {k: (round(v, 2) if isinstance(v, float) else v) for k, v in px.items()}, "exact": ex})
            print(f, r["count"], "proxy", round(px["deep_hers"], 1), round(px["deep_his"], 1), px["sandwich_pairs"], "| exact", ex["deep_hers_mm"], ex["deep_hers_at"], ex["deep_his_mm"], ex["deep_his_at"], ex["sandwiches"], "ok", ex["ok"], flush=True)
        o = M23 / (opt("out") or "arm27read.json"); assert o.parent == M23; o.write_text(json.dumps({"rows_file": opt("rows"), "read": res}, indent=0, default=float)); print(o)
