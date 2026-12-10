"""Round 27: the hand kit for the continuous solve. From the hold model palm20 uses (m3/batch.build, the palms pose's his fingers: palm
forward, fingers up), the skin's sample points of each hand in its own hand bone's frame (metres): position, outward normal, part
(bone), volar score (+ palm side, - back), the hard joint backs (jm). His at the palms pose; hers at several finger shapes (flex1, flex2,
flex3 for all four fingers, her thumb as at the palms pose). Also her wrist, index, middle and little knuckles per shape (as
knuckles23), to check the frames against the rig's.
  .venv/bin/python scratch/m3_dance/grip2/m23/hk27.py [shapes=C:8,5,3;M:18,22,14;K:30,40,25;H:40,55,35;F:0,0,0]
Writes m23/cache/hk27.npz (his_*, her_<shape>_*) and m23/cache/hk27.json (the shapes, counts, the knuckle check).
In code: import hk27; K = hk27.load() -> dict; hk27.Contact(K) for the fast measure (KD trees, point to plane)."""
import os as _os; _os.environ.setdefault("OMP_NUM_THREADS", "2")
import sys, json
from pathlib import Path
import numpy as np
M23 = Path(__file__).resolve().parent; G = M23.parent; ROOT = M23.parents[3]
NPZ = M23 / "cache" / "hk27.npz"; JS = M23 / "cache" / "hk27.json"; assert NPZ.parent == M23 / "cache"
SHAPES_DEF = "C:8,5,3;M:18,22,14;K:30,40,25;H:40,55,35;F:0,0,0"
def build(shapes_s=SHAPES_DEF):
    import torch; torch.set_num_threads(2)
    for p_ in (G / "m4", G / "m3", G, G / "m20"): sys.path.insert(0, str(p_))
    COUPLE = "lead2__follow3"; l, f = COUPLE.split("__"); JJ = json.loads((G / "m3/jobs.json").read_text())
    i_ = next(i for i, j in enumerate(JJ) if j["pairing"] == [l, f] and j["pair"] == "main" and j["hold"] == "I" and j["tension"] == "stretch")
    _argv = sys.argv; sys.argv = [_argv[0], str(G / "m3/jobs.json"), str(i_)]
    import batch as B; from batch import load as qload, T_
    sys.argv = _argv; import geo
    from pose import vnorm
    H = B.build(JJ[i_]); PT = next(p for p in (G / "m12/palms_final" / f"{COUPLE}__main__palms.json", G / "m11/palms_final" / f"{COUPLE}__main__palms.json", G / "m6/palms_final" / f"{COUPLE}__main__palms.json") if p.exists())
    q0 = qload(json.loads(PT.read_text())["pose"])
    def posed(q):
        with torch.no_grad(): VL, VF, ML, MF = H.hands(dict(q, tilt=0))
        return VL.numpy(), VF.numpy(), {k: v.numpy() for k, v in ML.items()}, {k: v.numpy() for k, v in MF.items()}
    def pts(P, V, Mb):
        Q = geo.at(V, P.T, P.ti, P.bc.numpy()); N = vnorm(V, P.T); Nq = (N[P.T[P.ti]] * P.bc.numpy()[..., None]).sum(1); Nq /= np.maximum(np.linalg.norm(Nq, axis=1, keepdims=True), 1e-12)
        Mi = np.linalg.inv(Mb); return (Q @ Mi[:3, :3].T + Mi[:3, 3]), Nq @ Mi[:3, :3].T
    out = {}; meta = {"shapes": {}, "his_points": None}
    VL, VF, ML, MF = posed(q0); Lh = ML[H.L.side + "Hand"]; p, n = pts(H.L, VL, Lh)
    out.update(his_p=p, his_n=n, his_part=np.array(H.L.sp), his_vol=np.asarray(H.L.vol, float), his_jm=np.asarray(H.L.jm, bool), his_ar=np.asarray(H.L.ar, float)); meta["his_points"] = len(p)
    kp = lambda M_, s_: np.array([np.linalg.inv(M_[f"{s_}Hand"]) @ np.r_[M_[f"{s_}Hand{b}"][:3, 3], 1.0] for b in ("Index1", "Middle1", "Pinky1")])[:, :3]
    for sd in shapes_s.split(";"):
        nm, fl = sd.split(":"); fl = [float(x) for x in fl.split(",")]; q = dict(q0)
        for n_ in ("FIndex", "FMiddle", "FRing", "FPinky"): v_ = [float(x) for x in q[n_]]; q[n_] = T_([fl[0], fl[1], fl[2], v_[3]])
        VL, VF, ML, MF = posed(q); Fh = MF[H.F.side + "Hand"]; p, n = pts(H.F, VF, Fh)
        out.update({f"her_{nm}_p": p, f"her_{nm}_n": n}); meta["shapes"][nm] = {"flex": fl, "points": len(p), "knuckles_idx_mid_little_m": np.round(kp(MF, H.F.side), 5).tolist()}
    out.update(her_part=np.array(H.F.sp), her_vol=np.asarray(H.F.vol, float), her_jm=np.asarray(H.F.jm, bool), her_ar=np.asarray(H.F.ar, float))
    KN = json.loads((M23 / "knuckles23.json").read_text())["60"]["wrist_index_middle_little_mcp_in_her_hand_bone_m"]; meta["knuckles23_60"] = KN
    NPZ.parent.mkdir(exist_ok=True); np.savez_compressed(NPZ, **out); JS.write_text(json.dumps(meta, indent=1)); print(NPZ, JS, json.dumps({k: v["points"] for k, v in meta["shapes"].items()}), meta["his_points"])
def load():
    Z = np.load(NPZ, allow_pickle=False); return {k: Z[k] for k in Z.files} | {"_meta": json.loads(JS.read_text())}
CUT = 0.022; FAR = 0.006          # (the skin within 2.2 cm of the wrist cut: left out; FAR: see sd_her)
class Contact:
    """fast contact proxy between her hand (shape s) at pose (R, t) in his hand bone's frame and his hand: each sample point's signed distance
    to the other hand's nearest sample point's tangent plane (negative = inside). Reliable for shallow contact (under about 5 mm), which is
    all a seat needs; the full measure (swivelfix20, ok11) checks the final. sub=: every sub-th sample point (speed).
    The rules as scripts/m5/sandwich.py reads them: sandwiched = two of his points touching her (3 mm), within 4 cm, normals more than 120
    degrees apart, each facing the other, with her hand between them (a point of the segment between them inside her skin); his index on
    her back = her back (volar score under -0.5, no thumb) within 3 mm of his index, in cm2 (fails over 0.2)."""
    def __init__(self, K, sub=1):
        from scipy.spatial import cKDTree
        hm = np.flatnonzero(~((K["his_part"] == "Hand") & (K["his_p"][:, 1] < CUT)))[::sub]; fm = np.flatnonzero(~((K["her_part"] == "Hand") & (K["her_C_p"][:, 1] < CUT)))[::sub]          # (no skin next to the cut wrists, as contact.py)
        self.K = K; self.sub = sub; self.fm = fm; self.hp, self.hn = K["his_p"][hm], K["his_n"][hm]; self.th = cKDTree(self.hp); self.tr = {}
        self.hpart = K["his_part"][hm]; self.fv = K["her_vol"][fm]; self.fpart = K["her_part"][fm]; self.far = K["her_ar"][fm] * sub
        self.idx_his = np.char.startswith(self.hpart, "HandIndex"); self.back = (self.fv < -0.5) & ~np.char.startswith(self.fpart, "HandThumb")
    def _her(self, s):
        if s not in self.tr:
            from scipy.spatial import cKDTree
            self.tr[s] = (cKDTree(self.K[f"her_{s}_p"][self.fm]), self.K[f"her_{s}_p"][self.fm], self.K[f"her_{s}_n"][self.fm])
        return self.tr[s]
    def sd_her(self, Q, s):
        """signed distance of points Q (her hand bone's frame) to her skin"""
        tr, Pf, Nf = self._her(s); d, j = tr.query(Q, distance_upper_bound=0.03); ok = np.isfinite(d); out = np.full(len(Q), 0.03)
        out[ok] = np.einsum("ij,ij->i", Q[ok] - Pf[j[ok]], Nf[j[ok]]); far = ok & (d > FAR); out[far] = d[far]; return out          # (beyond FAR the plane's sign isn't trusted: outside, as pose.sdist)
    def measure(self, R, t, s, rules=True):
        """R, t: her hand bone in his hand bone's frame. -> deepest (mm, either way), gap (mm), touch (cm2 of her within 1 mm), and with
        rules: index_on_back (cm2), sandwiched (pairs), ok (deepest <= 3, touching, never sandwiched, index never over)"""
        tr, Pf, Nf = self._her(s); P = Pf @ R.T + t
        d, j = self.th.query(P, distance_upper_bound=0.03); ok = np.isfinite(d); sd = np.full(len(P), 0.03); sd[ok] = np.einsum("ij,ij->i", P[ok] - self.hp[j[ok]], self.hn[j[ok]]); far = ok & (d > FAR); sd[far] = d[far]
        Ph = (self.hp - t) @ R; sd2 = self.sd_her(Ph, s)
        deep = max(0.0, -float(sd.min()), -float(sd2.min())) * 1000.0; gap = max(0.0, float(min(sd.min(), sd2.min()))) * 1000.0
        out = {"deepest": deep, "gap": gap, "touch": float(self.far[np.abs(sd) <= 0.001].sum() * 1e4)}
        if not rules: return out
        out["index_on_back"] = float(self.far[self.back & (np.abs(sd) <= 0.003) & self.idx_his[np.where(ok, j, 0)] & ok].sum() * 1e4)
        tm = np.flatnonzero(np.abs(sd2) <= 0.003); npair = 0
        if len(tm) > 1:
            from scipy.spatial import cKDTree
            Pm, Nm = self.hp[tm], self.hn[tm]; cand = cKDTree(Pm).query_pairs(0.04, output_type="ndarray")
            if len(cand):
                i, jx = cand[:, 0], cand[:, 1]; v = Pm[jx] - Pm[i]
                okp = ((Nm[i] * Nm[jx]).sum(1) < -0.5) & ((v * Nm[i]).sum(1) > 0.002) & ((-v * Nm[jx]).sum(1) > 0.002); i, jx = i[okp], jx[okp]
                if len(i):
                    S_ = np.concatenate([Pm[i] + (Pm[jx] - Pm[i]) * u for u in (0.3, 0.5, 0.7)]); ins = (self.sd_her((S_ - t) @ R, s) < 0).reshape(3, -1).any(0); npair = int(ins.sum())
        out["sandwich_pairs"] = npair; out["ok"] = deep <= 3.0 and out["touch"] > 0.0 and npair == 0 and out["index_on_back"] <= 0.2; return out
    def seat(self, R, t, s, n, target=1.0, lo=-0.012, hi=0.03, steps=9):
        """slide her hand along n (his frame, toward him = negative) to the offset where the deepest point is about target mm, approaching
        from outside: the first contact, never through his hand. -> (offset m, measure) or (None, measure) when it never touches"""
        n = np.asarray(n, float) / np.linalg.norm(n); m_hi = self.measure(R, t + n * hi, s, rules=False)
        if m_hi["deepest"] > target: return None, m_hi          # (in contact even 3 cm out: no seat from this side)
        prev = hi; x = hi
        while x > lo:          # (steps of the gap less a millimetre: never past the first contact)
            m = self.measure(R, t + n * x, s, rules=False)
            if m["deepest"] > target:
                a, b = x, prev
                for _ in range(steps - 4):
                    mid = 0.5 * (a + b); mm = self.measure(R, t + n * mid, s, rules=False)
                    if mm["deepest"] > target: a = mid
                    else: b = mid
                return b, self.measure(R, t + n * b, s)
            prev = x; x = x - max(0.0015, min(0.006, m["gap"] / 1000.0 - 0.001)) if m["gap"] > 0 else x - 0.0015
        return None, self.measure(R, t + n * lo, s)
if __name__ == "__main__":
    a = next((x.split("=", 1)[1] for x in sys.argv if x.startswith("shapes=")), SHAPES_DEF); build(a)
