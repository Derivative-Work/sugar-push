"""Round 27: between the frames, a guard against hops (a hand that would look as if it passed through his fingers at 24 fps), not a depth
of record: the frames are what render, and the frame rules stay as they were. Every check of the solve reads whole frames; a hand turning
fast can pass through his fingers between two frames that both pass. This reads her hand and arm between each pair of frames: at a
quarter, a half and three quarters of the step, her hand's turn slerped and her palm's middle, her shoulder and her elbow (all in his hand
bone's frame) moved in a straight line, his forearm as at the earlier frame; not seated afresh (so 1-3 mm mid-step is usual where the
frames touch). Read by arm27's proxy (Arms.measure: her hand against his hand and forearm skin and his capsule, his hand against hers and
her wrist and forearm skin and her capsule, sandwich.py's pairs).
Flags: a mid-step deeper than 6 mm (flag=), and a side flip: the side of his hand her palm's middle and her three knuckles lie on (the
outward normal of his skin nearest each, his hand and forearm skin) turning by more than 120 degrees within the step (her hand passing
from one side of his fingers to the other).
Input, either:
  rows=<m23/spline27_x.json>                        (the solve's rows: her hand in his hand bone, her elbow in the world), or
  chain=<m20/palm_hs27/<chain>.json> elbows=<m20/arm_paths/elbowout21_<...>_turn.json>
                                                     (the count-keyed chain as the rig keys it, its start key from the chain's "from";
                                                     her elbow and shoulder in his hand's frame from the export's rows)
  .venv/bin/python scratch/m3_dance/grip2/m23/mid27.py (rows=... | chain=... elbows=...) out=<name.json> [flag=6]
Writes m23/<out>: per step and fraction the depths both ways, the capsules, sandwich pairs, touch and the side; per frame the step's
worst (mm); the flagged steps."""
import os as _os; _os.environ.setdefault("OMP_NUM_THREADS", "2")
import sys, json, math
from pathlib import Path
import numpy as np
M23 = Path(__file__).resolve().parent; M20 = M23.parent / "m20"; ROOT = M23.parents[3]
for p_ in (str(M20), str(M23), str(ROOT / "scripts/m5")): sys.path.insert(0, p_)
_a = list(sys.argv[1:]); opt = lambda k, d=None: next((x.split("=", 1)[1] for x in _a if x.startswith(k + "=")), d)
if __name__ == "__main__":
    from scipy.spatial.transform import Rotation as Rn, Slerp
    import arm27 as A27, gridsum20 as GS
    from jointfree23 import JF
    OUT = M23 / opt("out"); assert OUT.parent == M23; FLAG = float(opt("flag", 6.0))
    jf = JF("QH8a6"); jf._setup("60"); kn = jf.kn["60"]; kn2 = 0.5 * kn[2]
    if opt("rows"):
        src = {"rows": opt("rows")}; P = json.loads((ROOT / opt("rows")).read_text()); QR = {r["frame"]: r for r in GS.qrows("QH8a6")["lead2/follow3 at 60"]["rows"]}; B = []
        for r in P["rows"]:
            f = r["frame"]; R_, t_, _ = jf.world(f); M = np.asarray(r["her_hand_in_his_hand_bone"], float)
            B.append({"frame": f, "M": M, "S_h": np.asarray(QR[f]["her_shoulder_in_his_hand"], float), "E_h": R_.T @ (np.asarray(r["elbow_world_cm"], float) / 100 - t_), "shape": r["shape"]})
    else:
        src = {"chain": opt("chain"), "elbows": opt("elbows")}; C = json.loads((ROOT / opt("chain")).read_text()); keys = list(C["keys"])
        if C.get("from") and (ROOT / C["from"]).exists():
            S0 = json.loads((ROOT / C["from"]).read_text()); keys = ([S0] if "her_hand_in_his_hand_bone" in S0 else list(S0.get("keys", []))) + keys
        EX = {r["frame"]: r for r in json.loads((ROOT / opt("elbows")).read_text())["rows"]}; B = []; seen = set()
        for k in keys:
            lab = str(k.get("seat") or k.get("at", "")); parts = lab.split("|")
            if parts[-1].strip().isdigit(): f = int(parts[-1])
            elif "count" in k: f = int(round(1177 + 20 * float(k["count"])))
            else: f = min(EX)          # (the chain's start key (its "from"): no label, the first frame)
            shp = parts[1] if len(parts) == 3 else "C"
            if f in seen or f not in EX: continue
            seen.add(f); e = EX[f]
            B.append({"frame": f, "M": np.asarray(k["her_hand_in_his_hand_bone"], float), "S_h": np.asarray(e["her_shoulder_in_his_hand"], float), "E_h": np.asarray(e["elbow_in_his_hand"], float), "shape": shp})
        B.sort(key=lambda b: b["frame"])
    A = A27.Arms(sub=1, shapes=tuple(sorted({b["shape"] for b in B}))); hr = A.rig["his"]; print(len(B), "frames", B[0]["frame"], "-", B[-1]["frame"], flush=True)
    def side(f, R, t):
        """the outward normals of his skin (hand, wrist and forearm at frame f) nearest her palm's middle and her three knuckles"""
        P_ = np.stack([R @ kn[j] + t for j in (1, 2, 3)] + [R @ kn2 + t]); hm = A.his_moving(f); out = []
        for p in P_:
            d1, j1 = hr["tr"].query(p); d2, j2 = hm["tr"].query(p); out.append(hr["N"][j1] if d1 <= d2 else hm["N"][j2])
        return np.array(out)
    steps, per = [], []
    for k in range(len(B) - 1):
        a, b = B[k], B[k + 1]; f = a["frame"]; sl = Slerp([0, 1], Rn.from_matrix([a["M"][:3, :3], b["M"][:3, :3]])); PMa = a["M"][:3, 3] + a["M"][:3, :3] @ kn2; PMb = b["M"][:3, 3] + b["M"][:3, :3] @ kn2
        nA = side(f, a["M"][:3, :3], a["M"][:3, 3]); recs = []; sides = [nA]
        for al in (0.25, 0.5, 0.75):
            R = sl([al]).as_matrix()[0]; t = (1 - al) * PMa + al * PMb - R @ kn2; S_h = (1 - al) * a["S_h"] + al * b["S_h"]; E_h = (1 - al) * a["E_h"] + al * b["E_h"]
            Mh = np.eye(4); Mh[:3, :3] = R; Mh[:3, 3] = t; m = A.measure(f, R, t, a["shape"], A27.fa_matrix(S_h, E_h, Mh)); sides.append(side(f, R, t))
            recs.append({"fraction": al, "deep_hers_mm": round(m["deep_hers"], 2), "deep_his_mm": round(m["deep_his"], 2), "capsule_mm": round(m["capsule_mm"], 2), "sandwich_pairs": int(m["sandwich_pairs"]),
                         "touch": int(m["touch_arm"]), "index_on_back": round(float(m["index_on_back"]), 2)})
        sides.append(side(b["frame"], b["M"][:3, :3], b["M"][:3, 3])); S_ = np.stack(sides)          # (5 fractions x 4 points x 3)
        turn = float(np.degrees(np.arccos(np.clip(np.einsum("pi,qpi->qp", S_[0], S_[1:]), -1, 1))).max())
        worst = max(max(r_["deep_hers_mm"], r_["deep_his_mm"], r_["capsule_mm"]) for r_ in recs); sw = max(r_["sandwich_pairs"] for r_ in recs)
        st = {"frame": f, "to": b["frame"], "count": round((f - 1177) / 20, 2), "worst_mm": round(worst, 2), "worst_of": max(("deep_hers_mm", "deep_his_mm", "capsule_mm"), key=lambda q: max(r_[q] for r_ in recs)),
              "sandwich_pairs_max": sw, "side_turn_deg": round(turn, 1), "flag": bool(worst > FLAG or turn > 120.0), "reads": recs}
        steps.append(st); print(f, st["worst_mm"], st["worst_of"], "sandwich", sw, "side turn", st["side_turn_deg"], "FLAG" if st["flag"] else "", flush=True)
    flagged = [s for s in steps if s["flag"]]; w = max(steps, key=lambda s: s["worst_mm"])
    OUT.write_text(json.dumps({"input": src, "rule": __doc__.split("Input, either")[0].strip(), "flag_mm": FLAG, "flagged": [{k: v for k, v in s.items() if k != "reads"} for s in flagged],
                               "worst": {k: v for k, v in w.items() if k != "reads"}, "per_frame_worst_mm": {str(s["frame"]): s["worst_mm"] for s in steps}, "steps": steps}, indent=0))
    print("steps flagged (deeper than", FLAG, "mm mid-step, or her hand's side of his turning past 120 degrees):", [(s["frame"], s["worst_mm"], s["side_turn_deg"]) for s in flagged])
    print("worst mid-step:", w["frame"], w["count"], w["worst_mm"], w["worst_of"], "; sandwiched mid-step at", [s["frame"] for s in steps if s["sandwich_pairs_max"] > 0]); print(OUT)
