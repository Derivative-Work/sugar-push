"""Round 27: a dancer's arm read against the shoulder model (m23/shoulder27.py) frame by frame: S1/S2 (joints.py and the reach cone, with
the 1-degree margin), S4 (her elbow beside her head, never across her front), K1-K4 (her arm's rates against her chest, its lead on her
turn). Reads a bake's keypoints (rx/<window>/joints.npz, read only) or a solve's in the same keys.
  .venv/bin/python scratch/m3_dance/grip2/m23/check27.py tag=<tag> runs=<name>:<npz>[,..] [f0=1232] [f1=1320] [ref=1247]
Writes m23/check27_<tag>.json (per frame and run: pass flags, margins, the elbow's offsets, the rates) and prints the failing frames."""
import os as _os; _os.environ.setdefault("OMP_NUM_THREADS", "2")
import sys, json, math
from pathlib import Path
import numpy as np
M23 = Path(__file__).resolve().parent; ROOT = M23.parents[3]; sys.path.insert(0, str(ROOT / "scripts/m5")); sys.path.insert(0, str(M23))
import joints as J, shoulder27 as SH
_a = list(sys.argv); opt = lambda k, d=None: next((x.split("=", 1)[1] for x in _a if x.startswith(k + "=")), d)
TAG = opt("tag"); assert TAG; OUT = M23 / f"check27_{TAG}.json"; assert OUT.parent == M23
F0, F1, REF = int(opt("f0", 1232)), int(opt("f1", 1320)), int(opt("ref", 1247))
def az(v): return -math.degrees(math.atan2(float(v[1]), float(v[0])))
def run(npz):
    Z = np.load(ROOT / npz); FR = [int(x) for x in Z["frames"]]; K = np.asarray(Z["kp_follow3"], float); fr = [f for f in FR if F0 <= f <= F1]; rows = []; prev = None
    seq = [K[FR.index(f)] for f in fr]; ms = J.read_kp(seq, "Right", "her")          # (joints.py with its carried forearm, the check of record)
    yaw0 = None; lead0 = None; yaw_u = 0.0; az_u = 0.0
    for i, f in enumerate(fr):
        k = seq[i]; T, O = J.thorax(k[2], k[5], k[1], k[8], k[11]); head = (k[16] + k[17]) / 2; hw = np.linalg.norm(k[16] - k[17]) / 2
        a = SH.arm_angles(T, k[2][None], k[3][None], k[4][None], k[50][None], k[54][None], k[62][None], carry=ms[i]["pronation"] if ms[i]["straight"] else 0.0)
        mg = SH.margins(a)[0]; g = {x: float(v[0]) for x, v in SH.elbow_geom(T, O, head, k[3][None], k[4][None], k[2][None]).items()}; gok = bool(SH.geom_ok({x: np.array([v]) for x, v in g.items()}, hw)[0])
        y = az(T[:, 0]); ea = az(k[3] - O); hd = SH.humerus_dir(T, k[2], k[3]); El = (k[3] - O) @ T; HF = SH.humerus_frame(T, k[2], k[3], k[4])
        if prev is not None:
            dy = ((y - prev["y"] + 180) % 360) - 180; de = ((ea - prev["ea"] + 180) % 360) - 180; yaw_u += dy; az_u += de
            hum = math.degrees(math.acos(max(-1.0, min(1.0, float(hd @ prev["hd"]))))); axr = abs(float(SH.twist(prev["HF"], HF)))
            erel = float(np.linalg.norm(El - prev["El"])); ew = float(np.linalg.norm(k[3] - prev["E"])); lr = de - dy
        else: hum = axr = erel = ew = lr = None
        if f == REF: lead0 = az_u - yaw_u
        lead = None if lead0 is None else (az_u - yaw_u) - lead0
        why = []
        if ms[i]["injury"]: why.append("injury: " + "; ".join(ms[i]["injury"]))
        if mg.min() < SH.MARGIN: why.append(f"margin {mg.min():.1f} ({SH.NAMES[int(mg.argmin())]})")
        if not gok: why.append(f"elbow across/over (right {100 * g['right']:.1f} cm at up {100 * g['up']:.1f}; head {100 * g['elb_head']:.1f}/{100 * g['fore_head']:.1f}/{100 * g['upper_head']:.1f})")
        if hum is not None and hum > SH.HUM_RATE: why.append(f"K1 humerus {hum:.1f}/frame")
        if axr is not None and axr > SH.AX_RATE: why.append(f"K2 axial {axr:.1f}/frame")
        if erel is not None and erel > SH.ELB_REL: why.append(f"K3 elbow vs chest {100 * erel:.1f} cm")
        if ew is not None and ew > SH.ELB_WORLD: why.append(f"K3 elbow world {100 * ew:.1f} cm")
        turning = prev is not None and abs(dy) > 1.0          # (K4 only while her chest turns)
        if lr is not None and turning and g["right"] > 0.05 and lr > SH.LEAD_RATE: why.append(f"K4 lead rate {lr:.1f}/frame")
        if lead is not None and turning and g["right"] > 0.05 and lead > SH.LEAD_MAX: why.append(f"K4 lead {lead:.0f}")
        rows.append({"frame": f, "count": round((f - 1177) / 20, 2), "ok": not why, "why": why, "margin": round(float(mg.min()), 2), "margin_of": SH.NAMES[int(mg.argmin())],
                     "elbow_cm": {x: round(100 * g[x], 1) for x in ("fwd", "up", "right")}, "humerus_dpf": None if hum is None else round(hum, 2), "axial_dpf": None if axr is None else round(axr, 2),
                     "elbow_rel_cm": None if erel is None else round(100 * erel, 2), "elbow_world_cm": None if ew is None else round(100 * ew, 2), "lead_rate_dpf": None if lr is None else round(lr, 2), "lead_deg": None if lead is None else round(lead, 1)})
        prev = {"y": y, "ea": ea, "hd": hd, "HF": HF, "El": El, "E": k[3]}
    return rows
RUNS = [x.split(":", 1) for x in opt("runs").split(",")]; RES = {n: run(p) for n, p in RUNS}
O = {"_doc": __doc__.split("  .venv")[0].strip(), "runs": {n: {"npz": p, "rows": RES[n]} for n, p in RUNS}}; OUT.write_text(json.dumps(O)); print(OUT)
for n, _ in RUNS:
    rs = RES[n]; bad = [r for r in rs if not r["ok"]]; kinds = {}
    for r in bad:
        for w in r["why"]: kinds.setdefault(w.split(" ")[0] + (" " + w.split(" ")[1] if w.startswith("K") else ""), []).append(r["frame"])
    print(n, f"{len(bad)} of {len(rs)} frames fail;", {k: (len(v), v[0], v[-1]) for k, v in kinds.items()})
