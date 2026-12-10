"""Round 27, phase A: how her right arm moves against her torso through the tuck turn, from a bake's keypoints (the rig's rx/<window>/
joints.npz, read only) or from a solve's arm (phase D: the same keypoints rebuilt from the solve's rows, npz=<file> with the same keys).
Per frame:
  - her thorax yaw in the world (the chest frame's forward axis, joints.thorax, about the world's up), clockwise from above, unwrapped;
  - her upper arm in her chest frame: joints.arm_frame's plane of elevation, elevation and axial rotation, and the humerus direction's own
    turn against her chest per frame (deg a frame; convention-free, no gimbal);
  - her elbow's and her wrist's azimuth about her vertical axis (the world's up through the middle of her shoulders), clockwise, unwrapped;
  - the lead: the elbow's azimuth against her thorax yaw, from the turn's start (ref= frame), in degrees, and in frames: how many frames
    later her chest reaches the yaw her elbow is at now (where her chest's yaw is still rising).
Writes m23/armlead27_<tag>.json and, with png=, a timeline picture (small multiples, one measure per panel) of the windows given.
  .venv/bin/python scratch/m3_dance/grip2/m23/armlead27.py tag=<tag> runs=<name>:<npz>[,<name>:<npz>..] [f0=1225] [f1=1330] [ref=1247]
      [png=renders/m5/grip2/round27/<file>.png] [beat=60]"""
import os as _os; _os.environ.setdefault("OMP_NUM_THREADS", "2")
import sys, json, math
from pathlib import Path
import numpy as np
M23 = Path(__file__).resolve().parent; ROOT = M23.parents[3]; sys.path.insert(0, str(ROOT / "scripts/m5")); sys.path.insert(0, str(M23.parent / "m20"))
import joints as J, gridsum20 as GS
_a = list(sys.argv); opt = lambda k, d=None: next((x.split("=", 1)[1] for x in _a if x.startswith(k + "=")), d)
TAG = opt("tag"); assert TAG; OUT = M23 / f"armlead27_{TAG}.json"; assert OUT.parent == M23
F0, F1, REF, BEAT = int(opt("f0", 1225)), int(opt("f1", 1330)), int(opt("ref", 1247)), opt("beat", "60")
CNT = {r["frame"]: r["count"] for r in GS.qrows("QH8a6")[f"lead2/follow3 at {BEAT}"]["rows"]}
FPS = 30.0
def unwrap(v): return list(np.degrees(np.unwrap(np.radians(np.asarray(v, float)))))
def measure(npz):
    Z = np.load(ROOT / npz, allow_pickle=True); FR = [int(x) for x in Z["frames"]]; K = np.asarray(Z["kp_follow3"], float)
    fr = [f for f in FR if F0 <= f <= F1]; kps = [K[FR.index(f)] for f in fr]
    Ts = [J.thorax(k[2], k[5], k[1], k[8], k[11]) for k in kps]; up = J._n(np.mean([T[:, 1] for T, _ in Ts], 0)); up = np.array([0.0, 0.0, 1.0]) if abs(up[2]) > 0.9 else up
    e1 = J._n(np.cross(up, [1.0, 0.0, 0.0]) if abs(up[0]) < 0.9 else np.cross(up, [0.0, 1.0, 0.0])); e2 = np.cross(up, e1)
    def az(v): v = np.asarray(v, float); return -math.degrees(math.atan2(float(v @ e2), float(v @ e1)))          # (clockwise from above)
    yaw = unwrap([az(T[:, 0]) for T, _ in Ts]); ms = J.read_kp(kps, "Right", "her")
    azE = unwrap([az(k[3] - O) for k, (_, O) in zip(kps, Ts)]); azW = unwrap([az(k[4] - O) for k, (_, O) in zip(kps, Ts)])
    hum = [T.T @ J._n(k[3] - k[2]) for k, (T, _) in zip(kps, Ts)]          # (the humerus, shoulder to elbow, in her chest's frame)
    hstep = [None] + [round(math.degrees(math.acos(max(-1.0, min(1.0, float(a @ b))))), 2) for a, b in zip(hum[:-1], hum[1:])]
    i0 = fr.index(REF) if REF in fr else 0; dE0 = azE[i0] - yaw[i0]; dW0 = azW[i0] - yaw[i0]
    leadE = [round(e - y - dE0, 1) for e, y in zip(azE, yaw)]; leadW = [round(w - y - dW0, 1) for w, y in zip(azW, yaw)]
    def lead_frames(target, i):          # (frames until her chest's yaw reaches the elbow's yaw-equivalent, on the rising part of her yaw)
        for j in range(i, len(fr) - 1):
            if (yaw[j] - target) * (yaw[j + 1] - target) <= 0 and yaw[j + 1] != yaw[j]: return round(j + (target - yaw[j]) / (yaw[j + 1] - yaw[j]) - i, 1)
        for j in range(i, 0, -1):
            if (yaw[j] - target) * (yaw[j - 1] - target) <= 0 and yaw[j - 1] != yaw[j]: return round(j - (yaw[j] - target) / (yaw[j] - yaw[j - 1]) - i, 1)
        return None
    rows = []
    for i, f in enumerate(fr):
        m = ms[i]; rows.append({"frame": f, "count": CNT.get(f), "thorax_yaw_deg": round(yaw[i] - yaw[i0], 1), "thorax_yaw_rate_dpf": None if i == 0 else round(yaw[i] - yaw[i - 1], 2),
                                "elbow_az_deg": round(azE[i] - yaw[i0] - dE0, 1), "wrist_az_deg": round(azW[i] - yaw[i0] - dW0, 1), "elbow_lead_deg": leadE[i], "wrist_lead_deg": leadW[i],
                                "elbow_lead_frames": lead_frames(azE[i] - dE0, i) if abs(leadE[i]) > 1.0 else 0.0,
                                "elevation": m["shoulder_elevation"], "plane": m["shoulder_plane"], "axial": m["shoulder_axial"], "axial_isb": m["shoulder_axial_isb"], "elbow_flexion": m["elbow_flexion"], "pronation": m["pronation"],
                                "humerus_turn_vs_chest_dpf": hstep[i], "injury": m["injury"]})
    return rows
RUNS = [x.split(":", 1) for x in opt("runs").split(",")]; RES = {n: measure(p) for n, p in RUNS}
def summ(rows):
    t = [r for r in rows if r["count"] is not None and 3.75 <= r["count"] <= 6.2]
    mx = max(t, key=lambda r: abs(r["elbow_lead_deg"])); hs = [r for r in t if r["humerus_turn_vs_chest_dpf"] is not None]
    return {"elbow_lead_max_deg": mx["elbow_lead_deg"], "at": [mx["frame"], mx["count"]], "elbow_lead_frames_at_max": mx["elbow_lead_frames"],
            "humerus_turn_vs_chest_max_dpf": max(r["humerus_turn_vs_chest_dpf"] for r in hs), "at_h": max(hs, key=lambda r: r["humerus_turn_vs_chest_dpf"])["frame"],
            "thorax_yaw_rate_max_dpf": max(abs(r["thorax_yaw_rate_dpf"] or 0) for r in t), "plane_range": [min(r["plane"] for r in t), max(r["plane"] for r in t)],
            "elevation_range": [min(r["elevation"] for r in t), max(r["elevation"] for r in t)], "axial_range": [min(r["axial"] for r in t), max(r["axial"] for r in t)]}
O = {"_doc": __doc__.split("Writes")[0].strip(), "fps": FPS, "ref_frame": REF, "runs": {n: {"npz": p, "summary": summ(RES[n]), "rows": RES[n]} for n, p in RUNS}}
OUT.write_text(json.dumps(O)); print(OUT); [print(n, json.dumps(O["runs"][n]["summary"])) for n, _ in RUNS]
if opt("png"):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    PNG = ROOT / opt("png"); assert PNG.parent == ROOT / "renders/m5/grip2/round27"; PNG.parent.mkdir(parents=True, exist_ok=True)
    C1, C2, C3, TX, TX2, GR = "#257de0", "#f47230", "#00b894", "#191919", "#666666", "#e6e6e6"
    STY = ["-", "--", ":"]
    panels = [("Her chest's yaw and her elbow's azimuth, clockwise from above (deg)", [("thorax_yaw_deg", "chest yaw", C1), ("elbow_az_deg", "elbow azimuth", C2)]),
              ("Elbow lead: elbow azimuth minus chest yaw, from the turn's start (deg)", [("elbow_lead_deg", "elbow lead", C2), ("wrist_lead_deg", "wrist lead", C3)]),
              ("Elbow lead in frames (how long her chest takes to catch up)", [("elbow_lead_frames", "elbow lead", C2)]),
              ("Upper arm in her chest frame: elevation (deg)", [("elevation", "elevation", C1)]),
              ("Upper arm in her chest frame: plane of elevation (deg; 0 side, 90 forward, <0 behind)", [("plane", "plane", C1)]),
              ("Upper arm in her chest frame: axial rotation (deg; + internal)", [("axial", "axial", C1)]),
              ("Rates (deg a frame at 30 fps): her chest's yaw, her upper arm against her chest", [("thorax_yaw_rate_dpf", "chest yaw rate", C1), ("humerus_turn_vs_chest_dpf", "upper arm vs chest", C2)])]
    fig, axs = plt.subplots(len(panels), 1, figsize=(12, 2.35 * len(panels)), sharex=True)
    for ax, (title, ser) in zip(axs, panels):
        for k, lab, col in ser:
            for si, (n, _) in enumerate(RUNS):
                xs = [r["count"] for r in RES[n] if r[k] is not None and r["count"] is not None]; ys = [r[k] for r in RES[n] if r[k] is not None and r["count"] is not None]
                ax.plot(xs, ys, STY[si % 3], color=col, lw=2, label=f"{lab}, {n}")
        ax.set_title(title, fontsize=10, color=TX, loc="left"); ax.grid(True, color=GR, lw=0.8); ax.tick_params(colors=TX2, labelsize=8)
        for s_ in ax.spines.values(): s_.set_color(GR)
        ax.axvspan(4.35, 5.3, color="#f2f2f2", zorder=0); ax.legend(fontsize=7, frameon=False, loc="upper left", ncol=4)
    axs[-1].set_xlabel("count (frame = count x 20 + 1177 at 60; shaded: 4.35-5.3, her elbow in across her front in QH8c3)", fontsize=9, color=TX2)
    fig.suptitle(f"Her right arm against her body through the tuck turn ({', '.join(n for n, _ in RUNS)}; solid / dashed)", fontsize=12, color=TX, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.985)); fig.savefig(PNG, dpi=110); print(PNG)
