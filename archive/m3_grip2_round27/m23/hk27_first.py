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
class Contact:
    """fast contact proxy between her hand (shape s) at pose (R, t) in his hand bone's frame and his hand: each sample point's signed distance
    to the other hand's nearest sample point's tangent plane (negative = inside). Reliable for shallow contact (under about 5 mm), which is
    all a seat needs; the full measure (swivelfix20, ok11) checks the final."""
    def __init__(self, K):
        from scipy.spatial import cKDTree
        self.K = K; self.th = cKDTree(K["his_p"]); self.tr = {}; self.hv = K["his_vol"]; self.hpart = K["his_part"]; self.fv = K["her_vol"]; self.fpart = K["her_part"]
        self.idx_his = np.array([s.startswith("Index") for s in self.hpart])
    def _tree(self, s):
        if s not in self.tr:
            from scipy.spatial import cKDTree
            self.tr[s] = cKDTree(self.K[f"her_{s}_p"])
        return self.tr[s]
    def measure(self, R, t, s, near=0.006):
        """R, t: her hand bone in his hand bone's frame. -> deepest (mm, either way), touch (her points within 1 mm), gap (mm, nearest),
        his index on her back (his index points within 2 mm of her dorsal side), sandwiched (her hand touched within 1 mm on both its
        volar and dorsal sides by his hand)"""
        K = self.K; P = K[f"her_{s}_p"] @ R.T + t; N = K[f"her_{s}_n"] @ R.T
        d, j = self.th.query(P, distance_upper_bound=0.03); ok = np.isfinite(d); sd = np.full(len(P), 0.03)
        jj = j[ok]; sd[ok] = np.einsum("ij,ij->i", P[ok] - K["his_p"][jj], K["his_n"][jj])
        Ph = (K["his_p"] - t) @ R; d2, j2 = self._tree(s).query(Ph, distance_upper_bound=0.03); ok2 = np.isfinite(d2); sd2 = np.full(len(Ph), 0.03)
        Pf, Nf = K[f"her_{s}_p"], K[f"her_{s}_n"]; jj2 = j2[ok2]; sd2[ok2] = np.einsum("ij,ij->i", Ph[ok2] - Pf[jj2], Nf[jj2])
        deep = max(0.0, -float(sd.min()), -float(sd2.min())) * 1000.0; gap = max(0.0, float(min(sd.min(), sd2.min()))) * 1000.0
        touch_her = (np.abs(sd) <= 0.001); vol_t = touch_her & (self.fv > 0.3); dor_t = touch_her & (self.fv < -0.3)
        near_back = ok2 & (np.abs(sd2) <= 0.002) & self.idx_his
        back_hits = int(np.sum(near_back & (self.fv[np.where(ok2, j2, 0)] < -0.3)))
        return {"deepest": deep, "gap": gap, "touch": float(K["her_ar"][touch_her].sum() * 1e4), "vol_touch": int(vol_t.sum()), "dor_touch": int(dor_t.sum()),
                "index_on_back": back_hits, "sandwiched": bool(vol_t.sum() >= 3 and dor_t.sum() >= 3)}
    def seat(self, R, t, s, n, target=1.0, lo=-0.012, hi=0.03, steps=9):
        """slide her hand along n (his frame, toward him = negative) to the offset where the deepest point is about target mm, approaching
        from outside: the first contact, never through his hand. -> (offset m, measure) or (None, measure) when it never touches"""
        n = np.asarray(n, float) / np.linalg.norm(n); m_hi = self.measure(R, t + n * hi, s)
        if m_hi["deepest"] > target: return None, m_hi          # (in contact even 3 cm out: no seat from this side)
        prev = hi
        for x in np.arange(hi - 0.002, lo - 1e-9, -0.002):
            m = self.measure(R, t + n * x, s)
            if m["deepest"] > target:
                a, b = x, prev
                for _ in range(steps - 4):
                    mid = 0.5 * (a + b); mm = self.measure(R, t + n * mid, s)
                    if mm["deepest"] > target: a = mid
                    else: b = mid
                return b, self.measure(R, t + n * b, s)
            prev = x
        return None, self.measure(R, t + n * lo, s)
if __name__ == "__main__":
    a = next((x.split("=", 1)[1] for x in sys.argv if x.startswith("shapes=")), SHAPES_DEF); build(a)
