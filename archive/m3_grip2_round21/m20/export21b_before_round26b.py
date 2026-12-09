"""Round 21 (option (b)): B's and C2's elbow paths for the rig, turn and exit, at 60 and 84, into m20/arm_paths/elbow_paths21b.json.
Turn rows from elbowout21's output (the elbow as far out as the palms' limits and a forearm roll step of at most twcap allow, on the
lifted rows reach_<qh>L), exit rows from the exit's reach read (exitreach20). Per row, besides the elbow, wrist and wrist reading:
  forearm_in_his_hand_3x3: her forearm bone (wrist17's: rot(forearm axis, twist) @ the arm-plane frame) in his left hand bone's frame,
    matrix rows, columns x, y (elbow to wrist), z, so the rig can steer her forearm to it directly;
  twist_rig_deg: the same as the rig's forearm_twist_deg, on the zero frames of <zero rows> (where the row has one);
  forearm_roll_step_deg: the forearm's roll from the frame before, in the world (convention-free).
  .venv/bin/python scratch/m3_dance/grip2/m20/export21b.py <zero rows file> name=<turn eo json>|<exit dir>|<lifted rows file>[|<exit's rows file, default reach_QH7>] ..."""
import sys, json, math, re
from pathlib import Path
import numpy as np
M20 = Path(__file__).resolve().parent; ROOT = M20.parents[3]; sys.path.insert(0, str(M20)); import wrist17 as W
ZF = sys.argv[1]; ZQ = json.loads((ROOT / ZF).read_text())
def least_rot(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); v = np.cross(a, b); c = float(a @ b); s = np.linalg.norm(v)
    if s < 1e-9: return np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K * ((1 - c) / s ** 2)
def forearm(S, E, Wp, tw):
    fa = (Wp - E) / np.linalg.norm(Wp - E); hn = np.cross(E - S, Wp - E); xx = hn / np.linalg.norm(hn); xx = xx - fa * (xx @ fa); xx /= np.linalg.norm(xx)
    return W.rot_about(fa, math.radians(tw)) @ np.stack([xx, fa, np.cross(xx, fa)], 1)
def rig_twist(F, Z):
    fa = F[:, 1]; Zt = least_rot(Z[:, 1], fa) @ Z; zx = Zt[:, 0] - fa * (Zt[:, 0] @ fa); fx = F[:, 0] - fa * (F[:, 0] @ fa)
    return math.degrees(math.atan2(float(np.cross(zx, fx) @ fa), float(zx @ fx)))
OUT = M20 / "arm_paths/elbow_paths21b.json"; D = json.loads(OUT.read_text()) if OUT.exists() else {}
D["_doc"] = __doc__.split("  .venv")[0].strip() + f" Zero frames from {ZF}."
for spec in sys.argv[2:]:
    name, rest = spec.split("=", 1); turnf, exitd, liftf = rest.split("|")[:3]; exrf = (rest.split("|") + ["", ""])[3] or "scratch/m3_dance/r42/out/reach_QH7.json"; T = json.loads((ROOT / turnf).read_text()); key = T["couple@beat"]; b = key.split("@")[1]; tk = f"lead2/follow3 at {b}"
    LR = {r["frame"]: r for r in json.loads((ROOT / liftf).read_text())[tk]["rows"]}; Zr = {r["frame"]: r for r in ZQ[tk]["rows"]}
    def finish(rows, Sof, Eof, Wof, twof):
        prevF = None
        for r in rows:
            f = r["frame"]; tw = twof(r)
            if tw is None or Sof(r) is None: r["forearm_in_his_hand_3x3"] = None; r["twist_rig_deg"] = None; prevF = None; continue
            F = forearm(np.asarray(Sof(r), float), np.asarray(Eof(r), float), np.asarray(Wof(r), float), float(tw)); r["forearm_in_his_hand_3x3"] = np.round(F, 5).tolist()
            z = (Zr.get(f) or {}).get("forearm_twist_zero_in_his_hand_3x3"); r["twist_rig_deg"] = None if z is None else round(rig_twist(F, np.asarray(z, float)), 1)
            r["his_hand_lift_m"] = (LR.get(f) or {}).get("his_hand_lift_m")
    trows = T["rows"]; finish(trows, lambda r: (LR.get(r["frame"]) or {}).get("her_shoulder_in_his_hand"), lambda r: r["elbow_in_his_hand"], lambda r: r["wrist_in_his_hand"], lambda r: r.get("twist"))
    for r in trows: r["twist_deg"] = r.get("twist")
    ex = None
    if exitd and exitd != "-":
        ed = ROOT / exitd; ch = json.loads((ed / f"lead2__follow3__b{b}__exit.json").read_text()); rr = json.loads((ed / f"lead2__follow3__b{b}__exit__reach{b}.json").read_text())
        KK = [(float(ch["swivel"]["counts"][0]), np.asarray(json.loads((ROOT / ch["from"]).read_text())["her_hand_in_his_hand_bone"], float))] + [(float(x["count"]), np.asarray(x["her_hand_in_his_hand_bone"], float)) for x in ch["keys"]]; cs = [x[0] for x in KK]
        def wr_at(cn):
            j = max(0, min(len(KK) - 2, int(np.searchsorted(cs, cn, side="right")) - 1)); t = 0.0 if cs[j + 1] == cs[j] else min(max((cn - cs[j]) / (cs[j + 1] - cs[j]), 0.0), 1.0); return KK[j][1][:3, 3] + (KK[j + 1][1][:3, 3] - KK[j][1][:3, 3]) * t
        RQ = {r["frame"]: r for r in json.loads((ROOT / ch.get("reach_rows", "scratch/m3_dance/r42/out/reach_QH7.json")).read_text())[tk]["rows"]} if False else None
        erows = [dict(r, wrist_in_his_hand=np.round(wr_at(float(r["count"])), 5).tolist()) for r in rr["rows"] if r.get("elbow_in_his_hand") is not None]
        _rf = re.search(r"reach_(QH\w+)\.json", json.dumps(rr.get("tuck", "")) + json.dumps(ch.get("swivel", {}))); EQ = {r["frame"]: r for r in json.loads((ROOT / exrf).read_text())[tk]["rows"]}
        finish(erows, lambda r: (EQ.get(r["frame"]) or {}).get("her_shoulder_in_his_hand"), lambda r: r["elbow_in_his_hand"], lambda r: r["wrist_in_his_hand"], lambda r: r.get("twist_deg"))
        ex = {"chain": str((ed / f"lead2__follow3__b{b}__exit.json").relative_to(ROOT)), "read_on": exrf, "rows": erows}
    rs = [abs(r["forearm_roll_step_deg"]) for r in trows if r.get("forearm_roll_step_deg") is not None]
    D.setdefault(name, {})[key] = {"turn": {"source": turnf, "chain": T["chain"], "holdon": T.get("holdon"), "rows_file": T["rows_file"], "summary": T["summary"], "rows": trows}, "exit": ex,
                                   "forearm_roll_step_max_deg": round(max(rs), 1) if rs else None}
    print(name, key, "turn rows", len(trows), "exit rows", len(ex["rows"]) if ex else 0, "roll step max", round(max(rs), 1) if rs else None, "twist_rig rows", sum(1 for r in trows if r.get("twist_rig_deg") is not None))
OUT.write_text(json.dumps(D)); print(OUT)
