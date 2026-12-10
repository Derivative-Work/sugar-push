"""Round 27 (a reading, not a rule): how far each dancer's hand goes into the other's jacket sleeve. Neither the hand-only measure nor
contact.py --arm-skin sees the sleeves; both dancers wear suits (the QH8b bake's mesh_*.npz: lead2's male_elegantsuit01, follow3's
male_casualsuit01), whose forearm-dominant vertices make a tube along each forearm bone. The tube as arm27's skin tube (an ellipse per
1 cm along the bone, its half-widths the sleeve's farthest vertex from the slice's middle: generous where the cloth folds), to the wrist
joint. Depth = the smaller half-width x (1 - the ellipse radius), the deepest of the other hand's skin points; per frame of a rows file.
  .venv/bin/python scratch/m3_dance/grip2/m23/sleeve27.py rows=<m23/spline27_x.json> [out=<m23/sleeve27_x.json>]"""
import os as _os; _os.environ.setdefault("OMP_NUM_THREADS", "2")
import sys, json
from pathlib import Path
import numpy as np
M23 = Path(__file__).resolve().parent; G = M23.parent; ROOT = M23.parents[3]
for p_ in (ROOT / "scripts/m5", G / "m20", M23): sys.path.insert(0, str(p_))
import arm27 as A27


def sleeve_tube(who, side):
    B = A27.BAKE / "c60b"; meta = json.loads((B / "meta.json").read_text()); mm = meta["mesh"] if isinstance(meta["mesh"], dict) else eval(meta["mesh"])
    d = np.load(B / f"mesh_{who}.npz"); bones = [b.split(":")[-1] for b in d["bones"]]; I = d["I"]; X = d["X"].astype(float); X = X / np.maximum(X.sum(1, keepdims=True), 1e-12); rest = d["rest"].astype(float); fi = bones.index(side + "ForeArm")
    name, s0, n, k = [m for m in mm[who] if "suit" in m[0]][0]; v = np.arange(s0, s0 + n); dom = np.array([bones[I[x][X[x].argmax()]] for x in v]); fa = dom == side + "ForeArm"
    L = (np.linalg.inv(rest[fi]) @ np.c_[d["V"][v][fa], np.ones(fa.sum())].T).T[:, :3]; bone = float(np.linalg.norm(rest[bones.index(side + "Hand")][:3, 3] - rest[fi][:3, 3]))
    return A27._tube(L, np.ones(len(L))), bone, name


def depth(tb, P, ymax):
    y = P[:, 1]; j = np.clip(np.searchsorted(tb[:, 0], y), 0, len(tb) - 1); j0 = np.clip(j - 1, 0, len(tb) - 1); j = np.where(np.abs(tb[j0, 0] - y) < np.abs(tb[j, 0] - y), j0, j); t = tb[j]
    d = np.c_[P[:, 0] - t[:, 1], P[:, 2] - t[:, 2]]; u = d[:, 0] * t[:, 3] + d[:, 1] * t[:, 4]; v = d[:, 0] * t[:, 5] + d[:, 1] * t[:, 6]; rho = np.sqrt((u / t[:, 7]) ** 2 + (v / t[:, 8]) ** 2)
    dep = np.minimum(t[:, 7], t[:, 8]) * (1 - rho); ok = (y >= tb[0, 0]) & (y <= ymax); return float(max(0.0, dep[ok].max())) if ok.any() else 0.0


if __name__ == "__main__":
    from jointfree23 import JF
    import gridsum20 as GS
    opt = lambda k, d=None: next((x.split("=", 1)[1] for x in sys.argv[1:] if x.startswith(k + "=")), d)
    P = json.loads((ROOT / opt("rows")).read_text()); rows = P["rows"]; A = A27.Arms(sub=1, shapes=tuple(sorted({r["shape"] for r in rows}))); jf = JF("QH8a6")
    Q = {r["frame"]: r for r in GS.qrows("QH8a6")["lead2/follow3 at 60"]["rows"]}; th, bh, nh = sleeve_tube("lead2", "Left"); tf, bf, nf = sleeve_tube("follow3", "Right"); out = []
    for r in rows:
        f = r["frame"]; M = np.asarray(r["her_hand_in_his_hand_bone"], float); R_, t_, _ = jf.world(f); E_h = R_.T @ (np.asarray(r["elbow_world_cm"], float) / 100 - t_); S_h = np.asarray(Q[f]["her_shoulder_in_his_hand"], float)
        Fm = A27.fa_matrix(S_h, E_h, M); hr = A.rig["his"]; Ph = hr["Q"][hr["hand"]]; her = A.rig[("her", r["shape"])]; Pf = her["Q"][her["hand"]] @ M[:3, :3].T + M[:3, 3]
        iF = np.linalg.inv(Fm); iH = np.linalg.inv(A.his_fa[A.fidx(f)])
        a = depth(tf, (iF[:3, :3] @ Ph.T).T + iF[:3, 3], bf); b = depth(th, (iH[:3, :3] @ Pf.T).T + iH[:3, 3], bh)
        out.append({"frame": f, "count": r["count"], "his_hand_into_her_sleeve_mm": round(1000 * a, 1), "her_hand_into_his_sleeve_mm": round(1000 * b, 1)})
    o = M23 / (opt("out") or "sleeve27.json"); assert o.parent == M23
    o.write_text(json.dumps({"rows_file": opt("rows"), "sleeves": {"his": nh, "hers": nf}, "rule": __doc__.split("  .venv")[0].strip(), "read": out}, indent=0))
    w1 = max(out, key=lambda x: x["his_hand_into_her_sleeve_mm"]); w2 = max(out, key=lambda x: x["her_hand_into_his_sleeve_mm"])
    print(o, "his hand into her sleeve: worst", w1["his_hand_into_her_sleeve_mm"], "mm at", w1["count"], "; frames over 3 mm", [x["count"] for x in out if x["his_hand_into_her_sleeve_mm"] > 3],
          "| her hand into his sleeve: worst", w2["her_hand_into_his_sleeve_mm"], "mm at", w2["count"], "; frames over 3 mm", [x["count"] for x in out if x["her_hand_into_his_sleeve_mm"] > 3])
