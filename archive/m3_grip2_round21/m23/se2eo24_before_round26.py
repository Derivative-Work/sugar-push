"""Round 24: a seatelbow23 path (her hand's seat and her elbow per frame) as an elbowout21-format arm path, so export21b can export it for
the rig: per frame the elbow (his hand's frame), her wrist (the seat's), the forearm twist, wrist flexion/deviation and past-palms of the
reach17 candidate at that elbow (every 5 degrees, the one seatelbow23 chose), and joints.py's injury reasons. Writes
m20/arm_paths/elbowout21_lead2__follow3_<beat>_<tag>.json.
  .venv/bin/python scratch/m3_dance/grip2/m23/se2eo24.py <rows> <beat> <seatelbow json> holdon=<the hand's holdpath json> tag=<tag>"""
import sys, json
from pathlib import Path
import numpy as np
M23 = Path(__file__).resolve().parent; M20 = M23.parent / "m20"; ROOT = M23.parents[3]; sys.path.insert(0, str(M20)); sys.path.insert(0, str(M23))
_a = list(sys.argv); QN, BEAT, SEJ = _a[1], _a[2], _a[3]; opt = lambda k, d=None: next((x.split("=", 1)[1] for x in _a if x.startswith(k + "=")), d)
import wrist17 as W, reach17 as RH, gridsum20 as GS
from jointfree23 import JF
OUT = M20 / "arm_paths" / f"elbowout21_lead2__follow3_{BEAT}_{opt('tag')}.json"; assert OUT.parent == M20 / "arm_paths"
SEATS = json.loads((M23 / "seats23.json").read_text()); RELA, NLA, TLA = W.rest_axes("lead2__follow3"); jf = JF(QN)
Q = {r["frame"]: r for r in GS.qrows(QN)[f"lead2/follow3 at {BEAT}"]["rows"]}; P = json.loads(Path(SEJ).read_text())["path"]; rows = []; prev = None
for p in P:
    f = p["frame"]; r = Q[f]; M = np.asarray(SEATS[p["seat"]]["her_hand_in_his_hand_bone"], float); E = np.asarray(p["elbow_in_his_hand"], float)
    cs = RH.candidates(np.asarray(r["her_shoulder_in_his_hand"], float), float(r["upper_arm_m"]), float(r["forearm_m"]), M, W, RELA, NLA, TLA, step=5.0)
    c = min(cs, key=lambda c_: float(np.linalg.norm(np.asarray(c_[1], float) - E))); m = jf.read(r, c[1], M)
    R_, t_, _ = jf.world(f); Ew = (R_ @ np.asarray(c[1], float) + t_) * 100.0
    rows.append({"frame": f, "count": r["count"], "turn_body_deg": r.get("turn_body_deg"), "seat": p["seat"], "elbow_in_his_hand": np.round(np.asarray(c[1], float), 5).tolist(), "wrist_in_his_hand": np.round(M[:3, 3], 5).tolist(),
                 "joint_injury": m["injury"], "joint_angles": {k: m[k] for k in ("shoulder_elevation", "shoulder_plane", "shoulder_axial", "elbow_flexion", "pronation", "wrist_flexion", "wrist_deviation")},
                 "flex": round(c[2], 1), "dev": round(c[3], 1), "twist": round(c[4], 1), "past_palms": round(c[5], 2), "past_gate": round(c[6], 2), "elbow_out_cm": p["out_cm"],
                 "elbow_world_step_cm": None if prev is None else round(float(np.linalg.norm(Ew - prev)), 2), "match_mm": round(float(np.linalg.norm(np.asarray(c[1], float) - E)) * 1000, 2)})
    prev = Ew
O = {"couple@beat": f"lead2__follow3@{BEAT}", "chain": None, "holdon": opt("holdon"), "rows_file": f"scratch/m3_dance/r42/out/reach_{QN}.json", "source_seatelbow": SEJ,
     "summary": {"injury_frames": [x["frame"] for x in rows if x["joint_injury"]], "out_cm": [min(x["elbow_out_cm"] for x in rows), max(x["elbow_out_cm"] for x in rows)], "past_palms_max": max(x["past_palms"] for x in rows), "match_mm_max": max(x["match_mm"] for x in rows)}, "rows": rows}
OUT.write_text(json.dumps(O)); print(OUT, json.dumps(O["summary"]))
