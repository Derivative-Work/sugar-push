"""Round 27, phase A: how her right arm moves against her torso through the tuck turn, from a dancer's keypoints (the rig's rx/<window>/
joints.npz, read only; or a solve's keypoints in an npz with the same keys: frames, kp_follow3, kp_lead2). Per frame:
  - her chest's yaw in the world: joints.thorax's forward axis about the world's up, clockwise from above, unwrapped, from the ref frame;
  - the whole arm's swivel: her elbow's angle about the line from her shoulder to her wrist, clockwise from above (the line points up
    through the turn), in the world, unwrapped, from the ref frame. Against her chest: the swivel minus her chest's yaw. An arm tied to
    the torso keeps that flat; rising = the arm turning with the turn faster than her chest (ahead of her body); falling = behind;
  - her elbow's azimuth about her vertical axis (the world's up through the middle of her shoulders), against her chest's yaw (the lead),
    in degrees and in frames (how many frames until her chest's yaw reaches the elbow's, negative = her chest was there that long ago).
    Unstable where the elbow passes within a few cm of that axis (its radius is given): there it flips by up to 180;
  - her elbow in her chest frame (cm from the middle of her shoulders: forward, up, right; right < 0 = medial to her sternum's plane);
  - her upper arm in her chest frame: joints.arm_frame's elevation, plane of elevation and axial rotation, and the humerus's own turn
    against her chest per frame (convention-free);
  - her hand's turn on his: the angle of her hand's axis (wrist to middle knuckle) against his, about his palm's normal, unwrapped.
Bursts: runs of frames where the arm against her chest moves more than 2 degrees a frame one way; per burst the degrees gained and the
same in frames of her chest's turn (degrees over her chest's mean rate over the burst).
Writes m23/armlead27_<tag>.json and, with png=, a timeline picture (small multiples, one measure per panel) of the runs given.
  .venv/bin/python scratch/m3_dance/grip2/m23/armlead27.py tag=<tag> runs=<name>:<npz>[,<name>:<npz>..] [f0=1232] [f1=1320] [ref=1232]
      [png=renders/m5/grip2/round27/<file>.png] [beat=60]"""
import os as _os; _os.environ.setdefault("OMP_NUM_THREADS", "2")
import sys, json, math
from pathlib import Path
import numpy as np
M23 = Path(__file__).resolve().parent; ROOT = M23.parents[3]; sys.path.insert(0, str(ROOT / "scripts/m5")); sys.path.insert(0, str(M23.parent / "m20"))
import joints as J, gridsum20 as GS
_a = list(sys.argv); opt = lambda k, d=None: next((x.split("=", 1)[1] for x in _a if x.startswith(k + "=")), d)
TAG = opt("tag"); assert TAG; OUT = M23 / f"armlead27_{TAG}.json"; assert OUT.parent == M23
F0, F1, REF, BEAT = int(opt("f0", 1232)), int(opt("f1", 1320)), int(opt("ref", 1232)), opt("beat", "60")
CNT = {r["frame"]: r["count"] for r in GS.qrows("QH8a6")[f"lead2/follow3 at {BEAT}"]["rows"]}
FPS = 30.0
def unwrap(v): return list(np.degrees(np.unwrap(np.radians(np.asarray(v, float)))))
def az(v): v = np.asarray(v, float); return -math.degrees(math.atan2(float(v[1]), float(v[0])))          # (clockwise from above, world z up)
def swivel(sh, el, wr):          # (the elbow's angle about the shoulder-to-wrist line, clockwise from above, from the world's x projected)
    a = J._n(np.asarray(wr, float) - sh); r = J._n(np.array([1.0, 0.0, 0.0]) - a * a[0]); s = np.cross(a, r); v = np.asarray(el, float) - sh; v = v - a * (v @ a)
    return -math.degrees(math.atan2(float(v @ s), float(v @ r)))
def hand_turn(kh, kl):          # (her hand's axis against his, about his palm's normal; his left hand 24-44, hers right 45-65)
    hh = J._n(kl[33] - kl[24]); hk = J._n(kl[41] - kl[29]); hn = J._n(np.cross(hh, hk)); fh = J._n(kh[54] - kh[45]); fh = fh - hn * (fh @ hn)
    return math.degrees(math.atan2(float(np.cross(hh, fh) @ hn), float(hh @ fh)))
def measure(npz):
    Z = np.load(ROOT / npz, allow_pickle=True); FR = [int(x) for x in Z["frames"]]; K = np.asarray(Z["kp_follow3"], float); KL = np.asarray(Z["kp_lead2"], float)
    fr = [f for f in FR if F0 <= f <= F1]; kps = [K[FR.index(f)] for f in fr]; kls = [KL[FR.index(f)] for f in fr]
    Ts = [J.thorax(k[2], k[5], k[1], k[8], k[11]) for k in kps]; ms = J.read_kp(kps, "Right", "her"); i0 = fr.index(REF) if REF in fr else 0
    yaw = unwrap([az(T[:, 0]) for T, _ in Ts]); sw = unwrap([swivel(k[2], k[3], k[4]) for k in kps]); azE = unwrap([az(k[3] - O) for k, (_, O) in zip(kps, Ts)])
    ht = unwrap([hand_turn(k, l) for k, l in zip(kps, kls)])
    rel = [s - y - (sw[i0] - yaw[i0]) for s, y in zip(sw, yaw)]; dE0 = azE[i0] - yaw[i0]; leadE = [e - y - dE0 for e, y in zip(azE, yaw)]
    hum = [T.T @ J._n(k[3] - k[2]) for k, (T, _) in zip(kps, Ts)]
    hstep = [None] + [round(math.degrees(math.acos(max(-1.0, min(1.0, float(a @ b))))), 2) for a, b in zip(hum[:-1], hum[1:])]
    def lead_frames(target, i):
        for j in range(i, len(fr) - 1):
            if (yaw[j] - target) * (yaw[j + 1] - target) <= 0 and yaw[j + 1] != yaw[j]: return round(j + (target - yaw[j]) / (yaw[j + 1] - yaw[j]) - i, 1)
        for j in range(i, 0, -1):
            if (yaw[j] - target) * (yaw[j - 1] - target) <= 0 and yaw[j - 1] != yaw[j]: return round(j - (yaw[j] - target) / (yaw[j] - yaw[j - 1]) - i, 1)
        return None
    rows = []
    for i, f in enumerate(fr):
        k = kps[i]; T, O = Ts[i]; E = T.T @ (k[3] - O); m = ms[i]; rE = math.hypot(*(k[3] - O)[:2])
        rows.append({"frame": f, "count": CNT.get(f), "thorax_yaw_deg": round(yaw[i] - yaw[i0], 1), "thorax_yaw_rate_dpf": None if i == 0 else round(yaw[i] - yaw[i - 1], 2),
                     "arm_swivel_world_deg": round(sw[i] - sw[i0], 1), "arm_vs_chest_deg": round(rel[i], 1), "arm_vs_chest_rate_dpf": None if i == 0 else round(rel[i] - rel[i - 1], 2),
                     "elbow_az_deg": round(azE[i] - azE[i0], 1), "elbow_lead_deg": round(leadE[i], 1), "elbow_lead_frames": lead_frames(azE[i] - dE0, i) if abs(leadE[i]) > 1.0 else 0.0,
                     "elbow_axis_radius_cm": round(100 * rE, 1), "elbow_fwd_cm": round(100 * E[0], 1), "elbow_up_cm": round(100 * E[1], 1), "elbow_right_cm": round(100 * E[2], 1),
                     "elevation": m["shoulder_elevation"], "plane": m["shoulder_plane"], "axial": m["shoulder_axial"], "elbow_flexion": m["elbow_flexion"], "pronation": m["pronation"],
                     "humerus_turn_vs_chest_dpf": hstep[i], "hand_turn_on_his_deg": round(ht[i] - ht[i0], 1), "injury": m["injury"]})
    return rows
def bursts(rows, thr=2.0):
    out = []; cur = None
    for r in rows[1:]:
        v = r["arm_vs_chest_rate_dpf"]; sg = 1 if v > thr else (-1 if v < -thr else 0)
        if cur and sg == cur["sign"]: cur["rows"].append(r)
        else:
            if cur: out.append(cur)
            cur = {"sign": sg, "rows": [r]} if sg else None
    if cur: out.append(cur)
    res = []
    for b in out:
        rs = b["rows"]; gain = sum(r["arm_vs_chest_rate_dpf"] for r in rs); cy = sum(r["thorax_yaw_rate_dpf"] for r in rs) / len(rs)
        arm = sum(r["arm_vs_chest_rate_dpf"] + r["thorax_yaw_rate_dpf"] for r in rs)
        res.append({"frames": [rs[0]["frame"] - 1, rs[-1]["frame"]], "counts": [round(rs[0]["count"] - 0.05, 2), rs[-1]["count"]], "way": "ahead" if b["sign"] > 0 else "behind",
                    "arm_vs_chest_deg": round(gain, 1), "arm_world_deg": round(arm, 1), "chest_deg": round(cy * len(rs), 1), "peak_dpf": round(max((r["arm_vs_chest_rate_dpf"] for r in rs), key=abs), 1),
                    "frames_of_chest_turn": round(gain / cy, 1) if abs(cy) > 0.5 else None})
    return [b for b in res if abs(b["arm_vs_chest_deg"]) >= 15]
RUNS = [x.split(":", 1) for x in opt("runs").split(",")]; RES = {n: measure(p) for n, p in RUNS}
def summ(rows):
    t = [r for r in rows if r["count"] is not None and 3.5 <= r["count"] <= 6.5]; e = [r for r in t if r["elbow_right_cm"] < 0]
    return {"chest_turn_deg": rows[-1]["thorax_yaw_deg"], "arm_vs_chest_end_deg": rows[-1]["arm_vs_chest_deg"], "arm_world_end_deg": rows[-1]["arm_swivel_world_deg"],
            "arm_vs_chest_max_rate_dpf": max((r["arm_vs_chest_rate_dpf"] for r in t[1:]), key=abs), "humerus_turn_vs_chest_max_dpf": max(r["humerus_turn_vs_chest_dpf"] for r in t[1:]),
            "chest_yaw_rate_max_dpf": max(abs(r["thorax_yaw_rate_dpf"] or 0) for r in t), "elbow_medial_frames": [r["frame"] for r in e],
            "elbow_most_medial_cm": min(r["elbow_right_cm"] for r in t), "hand_turn_on_his_range": [min(r["hand_turn_on_his_deg"] for r in t), max(r["hand_turn_on_his_deg"] for r in t)],
            "bursts": bursts(rows)}
O = {"_doc": __doc__.split("Writes")[0].strip(), "fps": FPS, "ref_frame": REF, "runs": {n: {"npz": p, "summary": summ(RES[n]), "rows": RES[n]} for n, p in RUNS}}
OUT.write_text(json.dumps(O)); print(OUT)
for n, _ in RUNS:
    s = O["runs"][n]["summary"]; print(n, json.dumps({k: v for k, v in s.items() if k != "bursts"}))
    for b in s["bursts"]: print("   ", json.dumps(b))
if opt("png"):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    PNG = ROOT / opt("png"); assert PNG.parent == ROOT / "renders/m5/grip2/round27"; PNG.parent.mkdir(parents=True, exist_ok=True)
    C1, C2, C3, TX, TX2, GR = "#257de0", "#f47230", "#00b894", "#191919", "#666666", "#e6e6e6"; STY = ["-", "--", ":"]
    panels = [("Her chest's yaw and her whole arm's swivel (the elbow about the shoulder-to-hand line), in the world, clockwise from above (deg)",
               [("thorax_yaw_deg", "chest yaw", C1), ("arm_swivel_world_deg", "arm swivel", C2)]),
              ("Her arm against her body: arm swivel minus chest yaw (deg). Flat = tied to the torso; rising = ahead of her body", [("arm_vs_chest_deg", "arm vs chest", C2)]),
              ("Rates (deg a frame at 30 fps): her chest's yaw; her arm against her chest (+ ahead, - behind)", [("thorax_yaw_rate_dpf", "chest yaw", C1), ("arm_vs_chest_rate_dpf", "arm vs chest", C2)]),
              ("Her elbow's azimuth about her vertical minus her chest's yaw (deg; flips where the elbow nears the axis)", [("elbow_lead_deg", "elbow lead", C2)]),
              ("Her elbow from the middle of her shoulders, in her chest frame (cm; right < 0 = across her midline)", [("elbow_right_cm", "right", C2), ("elbow_fwd_cm", "forward", C1), ("elbow_up_cm", "up", C3)]),
              ("Upper arm in her chest frame: elevation (deg)", [("elevation", "elevation", C1)]),
              ("Upper arm in her chest frame: plane of elevation (deg; 0 side, 90 forward, past 90 across, < 0 behind; wraps at 180)", [("plane", "plane", C1)]),
              ("Upper arm in her chest frame: axial rotation (deg; + internal)", [("axial", "axial", C1)]),
              ("Her hand's turn on his, about his palm's normal (deg)", [("hand_turn_on_his_deg", "hand on his", C3)])]
    fig, axs = plt.subplots(len(panels), 1, figsize=(12, 2.3 * len(panels)), sharex=True)
    for ax, (title, ser) in zip(axs, panels):
        for k, lab, col in ser:
            for si, (n, _) in enumerate(RUNS):
                pts = [(r["count"], r[k]) for r in RES[n] if r[k] is not None and r["count"] is not None]
                ax.plot([p[0] for p in pts], [p[1] for p in pts], STY[si % 3], color=col, lw=2, label=f"{lab}, {n}")
        ax.set_title(title, fontsize=9.5, color=TX, loc="left"); ax.grid(True, color=GR, lw=0.8); ax.tick_params(colors=TX2, labelsize=8)
        for s_ in ax.spines.values(): s_.set_color(GR)
        ax.axvspan(4.35, 5.3, color="#f2f2f2", zorder=0); ax.legend(fontsize=7, frameon=False, loc="best", ncol=3)
    axs[-1].set_xlabel("count at 60 (frame = 1177 + 20 x count); shaded 4.35-5.3: her elbow in across her front in QH8c3 (human interventions 74)", fontsize=9, color=TX2)
    fig.suptitle(f"Her right arm against her body through the tuck turn: {', '.join(f'{n} ' + ('solid' if i == 0 else 'dashed' if i == 1 else 'dotted') for i, (n, _) in enumerate(RUNS))}",
                 fontsize=12, color=TX, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.99)); fig.savefig(PNG, dpi=105); print(PNG)
