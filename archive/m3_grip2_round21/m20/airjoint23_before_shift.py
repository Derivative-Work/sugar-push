"""Round 23 (the coordinator: the exit's air path chosen by her arm, hooking at 8.15): the exit chain's air path (from its release to
its hook) re-timed to hook at hook= (count 8.15), and at every air frame her hand turned at her wrist about its own long axis (wrist
to middle knuckle; -60..60) and about her palm's normal (-45..45), so that an elbow on her circle is free of injury (joints.py) and
inside the palms' limits, with his hand turned as the exit turn turns it (histurn=). A Viterbi over the two turns: 0 at the release and
the hook, at most step degrees a frame each. Writes m23/airjoint23_<rows>_<beat><tag>.json: per frame count, the turns, her hand in his
hand bone's frame (her_hand_in_his_hand_bone), free elbows.
  .venv/bin/python scratch/m3_dance/grip2/m23/airjoint23.py <rows> <beat> exit=<exit chain json> histurn=<exitexport json> [rel=7.5] [oldhook=8.05] [hook=8.15] [step=15] [tag=]"""
import os as _os; _os.environ.setdefault("OMP_NUM_THREADS", "2")
import sys, json, re
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Rn, Slerp
M23 = Path(__file__).resolve().parent; M20 = M23.parent / "m20"; ROOT = M23.parents[3]; sys.path.insert(0, str(M20)); sys.path.insert(0, str(M23)); sys.path.insert(0, str(ROOT / "scripts/m5"))
_a = list(sys.argv); QN, BEAT = _a[1], _a[2]; opt = lambda k, d=None: next((x.split("=", 1)[1] for x in _a if x.startswith(k + "=")), d)
import wrist17 as W, reach17 as RH, gridsum20 as GS, joints as J
from jointfree23 import JF
OUT = M23 / f"airjoint23_{QN}_{BEAT}{opt('tag', '')}.json"; assert OUT.parent == M23
REL, OH, HK, STEP = float(opt("rel", 7.5)), float(opt("oldhook", 8.05)), float(opt("hook", 8.15)), float(opt("step", 15))
X = json.loads((ROOT / opt("exit")).read_text()); K = sorted([(float(k["count"]), np.asarray(k["her_hand_in_his_hand_bone"], float)) for k in X["keys"]], key=lambda x: x[0])
def interp(t):
    ts = [k[0] for k in K]; t = min(max(t, ts[0]), ts[-1]); j = max(0, min(len(K) - 2, int(np.searchsorted(ts, t, side="right")) - 1)); a = 0.0 if ts[j + 1] == ts[j] else (t - ts[j]) / (ts[j + 1] - ts[j])
    A, B = K[j][1], K[j + 1][1]; M = np.eye(4); M[:3, :3] = Slerp([0, 1], Rn.from_matrix(np.stack([A[:3, :3], B[:3, :3]])))([a]).as_matrix()[0]; M[:3, 3] = A[:3, 3] + (B[:3, 3] - A[:3, 3]) * a; return M
def oldc(c): return REL + (c - REL) * (OH - REL) / (HK - REL) if c <= HK else OH + (c - HK)          # (the air path stretched from release..oldhook to release..hook)
HT = {x["frame"]: x for x in json.loads((ROOT / opt("histurn")).read_text())["rows"]} if opt("histurn") else None; KN = json.loads((M23 / "knuckles23.json").read_text())[BEAT]["wrist_index_middle_little_mcp_in_her_hand_bone_m"]; KN = np.asarray(KN, float)
RELA, NLA, TLA = W.rest_axes("lead2__follow3"); jf = JF(QN); Q = GS.qrows(QN)[f"lead2/follow3 at {BEAT}"]
Zh = np.load(ROOT / f"scratch/m3_dance/r42/rx/{Q['window'].split('/')[-1]}/joints.npz"); FH = [int(x) for x in Zh["frames"]]
ROWS = [r for r in Q["rows"] if REL - 1e-6 <= r["count"] <= HK + 0.15 + 1e-6 and jf.has(r["frame"])]
AS = np.arange(-60.0, 60.0 + 1e-6, 15.0); BS = np.arange(-45.0, 45.0 + 1e-6, 15.0); SS = [(a, b) for a in AS for b in BS]
def turned(f):
    R_, t_, T = jf.world(f)
    if HT is None: return R_, t_, T
    x = HT.get(f) or HT[max(HT)]
    k = np.asarray(Zh["kp_lead2"][FH.index(f)], float); wh = k[7]; ax = (k[7] - k[6]) / np.linalg.norm(k[7] - k[6]); pn = np.cross(k[29] - k[24], k[41] - k[24]); pn = pn / np.linalg.norm(pn); pcm = 0.5 * (k[24] + k[33])
    Ra = J._rot(ax, x["theta_forearm_deg"]); pa = Ra @ (pcm - wh) + wh; Rb = J._rot(Ra @ pn, x["theta_in_plane_deg"]); Rr = Rb @ Ra; cR = Rb @ (wh - Ra @ wh - pa) + pa
    return Rr @ R_, Rr @ t_ + cR, T
FR, OKS, MS = [], [], []
for r in ROWS:
    f = r["frame"]; c = r["count"]; R2, t2, T = turned(f); S_w = jf.world(f)[0] @ np.asarray(r["her_shoulder_in_his_hand"], float) + jf.world(f)[1]
    S_h = R2.T @ (S_w - t2); M0 = interp(oldc(c)); ok = []; ms = []
    h_ax = M0[:3, :3] @ (KN[2] - KN[0]); h_ax = h_ax / np.linalg.norm(h_ax); kl = M0[:3, :3] @ (KN[3] - KN[1]); pn_ = np.cross(h_ax, kl); pn_ = pn_ / np.linalg.norm(pn_)
    for a, b in SS:
        Rt = J._rot(pn_, b) @ J._rot(h_ax, a); M = np.eye(4); M[:3, :3] = Rt @ M0[:3, :3]; M[:3, 3] = M0[:3, 3]          # (turned about her wrist (the hand bone's origin))
        cs = RH.candidates(S_h, float(r["upper_arm_m"]), float(r["forearm_m"]), M, W, RELA, NLA, TLA, step=5.0); nf = 0
        Wr = R2 @ M[:3, 3] + t2; I, Mi, L = (R2 @ (M[:3, :3] @ KN[j] + M[:3, 3]) + t2 for j in (1, 2, 3))
        for cd in cs:
            if cd[5] <= 0.0 and not J.tiers(J.arm_frame("Right", T, S_w, R2 @ np.asarray(cd[1], float) + t2, Wr, I, Mi, L), "her")["injury"]: nf += 1
        ok.append(nf); ms.append(M)
    FR.append(r); OKS.append(np.array(ok)); MS.append(ms); print(f, c, "turn states free", int((np.array(ok) > 0).sum()), "of", len(SS), flush=True)
A_ = np.array([s[0] for s in SS]); B_ = np.array([s[1] for s in SS]); n = len(SS)
TR = 0.01 * ((A_[:, None] - A_[None, :]) ** 2 + (B_[:, None] - B_[None, :]) ** 2) + 1e9 * ((np.abs(A_[:, None] - A_[None, :]) > STEP + 1e-6) | (np.abs(B_[:, None] - B_[None, :]) > STEP + 1e-6))
def node(i):
    c = FR[i]["count"]; z = 1e4 * (OKS[i] == 0) + 0.002 * (A_ ** 2 + B_ ** 2)
    if c <= REL + 1e-6 or c >= HK - 1e-6: z = z + 1e9 * ((A_ != 0) | (B_ != 0))          # (no turn at the release and from the hook on)
    return z
cost = node(0); back = []
for i in range(1, len(FR)): tot = cost[:, None] + TR; j = np.argmin(tot, axis=0); cost = tot[j, np.arange(n)] + node(i); back.append(j)
path = [int(np.argmin(cost))]
for i in range(len(FR) - 1, 0, -1): path.append(int(back[i - 1][path[-1]]))
path = path[::-1]
rows = [{"frame": r["frame"], "count": r["count"], "old_count": round(oldc(r["count"]), 4), "turn_long_axis_deg": float(A_[p]), "turn_palm_normal_deg": float(B_[p]), "free_elbows": int(OKS[i][p]),
         "her_hand_in_his_hand_bone": np.round(MS[i][p], 5).tolist()} for i, (r, p) in enumerate(zip(FR, path))]
O = {"rows_file": QN, "beat": BEAT, "opts": _a[3:], "rows": rows, "frames_not_free": [x["frame"] for x in rows if x["free_elbows"] == 0], "frames_any_free": {str(r["frame"]): int((o > 0).sum()) for r, o in zip(FR, OKS)}}
OUT.write_text(json.dumps(O)); print(json.dumps({"frames_not_free": O["frames_not_free"], "turns": [(x["count"], x["turn_long_axis_deg"], x["turn_palm_normal_deg"], x["free_elbows"]) for x in rows]}))
