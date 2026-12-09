"""Round 21 (human interventions 66, decisions 194): her elbow OUT during the turn. For lead2/follow3's turn elbow path (elbow_paths20's
couple@beat, from its first frame to its last), on a rows file (default reach_QH7) and its capture: at every frame her hand is the chain's
as the rig plays it (the rise from count 3.0 to her turn's start by count_u, then the chain by turn_body_deg); her elbow is chosen on its
circle (reach17 candidates, every cstep degrees) by a second-order Viterbi in the WORLD (his hand bone fitted per frame from the capture,
gridsum20.fit): never past the palms' limits where any elbow is inside them; then as far OUT as it can: the elbow's offset from her
shoulder-to-wrist line along her torso's sideways axis (her right shoulder minus her left, from the capture's joints; + = out to her right)
weighted by wout per cm; the second difference squared (cm) and a steep cost over cap; the gate weighed lightly; and at both ends a pull to
the neighbouring paths (the current path's first frames, the exit's elbow from count 6.9) eased over nblend frames.
Writes m20/arm_paths/elbowout21_<couple>_<beat>.json: per frame the new elbow (his hand's frame, the arm solve's field), its read, its
world step and second difference, and the offset for the current path and the new one.
  .venv/bin/python scratch/m3_dance/grip2/m20/elbowout21.py <beat 60|84> [wout=1.0] [cap=2.5] [cstep=3] [nblend=4] [reach=<rows file>]"""
import sys, json, math
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Rn, Slerp
M20 = Path(__file__).resolve().parent; ROOT = M20.parents[3]; sys.path.insert(0, str(M20))
import wrist17 as W, reach17 as RH, gridsum20 as GS
_a = sys.argv; BEAT = _a[1]; opt = lambda k, d=None: next((x.split("=", 1)[1] for x in _a if x.startswith(k + "=")), d)
WOUT, CAP, CSTEP, NB = float(opt("wout", 1.0)), float(opt("cap", 2.5)), float(opt("cstep", 3)), int(opt("nblend", 4))
COUPLE = opt("couple", "lead2__follow3"); LEAD, FOLLOW = COUPLE.split("__"); TK = f"{LEAD}/{FOLLOW} at {BEAT}"; KEY = f"{COUPLE}@{BEAT}"          # (round 21: any couple; the class reads on reach_QH2 by default)
RFILE = opt("reach", "scratch/m3_dance/r42/out/reach_QH7.json" if COUPLE == "lead2__follow3" else "scratch/m3_dance/r42/out/reach_QH2.json"); QHN = RFILE.split("reach_")[1].split(".json")[0]
OUT = M20 / "arm_paths" / f"elbowout21_{COUPLE}_{BEAT}{opt('tag', '')}.json"; assert OUT.parent == M20 / "arm_paths"
EP = json.loads((M20 / "arm_paths/elbow_paths20.json").read_text())[KEY]; CUR = {r["frame"]: np.asarray(r["elbow_in_his_hand"], float) for r in EP["rows"] if r.get("elbow_in_his_hand") is not None}
FR0, FR1 = min(CUR), max(CUR)
_EXJ = json.loads((M20 / "exits20.json").read_text()); EX = _EXJ[KEY]["elbow_path"]["rows"] if (KEY in _EXJ and "elbow_path" in _EXJ[KEY] and opt("exitblend", "1") == "1") else []
if opt("exitfile"): EX = json.loads((ROOT / opt("exitfile")).read_text())["rows"]          # (round 21, exitfile=<an exit's reach json (exitreach20)>: the end pulls to that exit's elbow instead (option (b)'s re-fitted exits))
EXE = {r["frame"]: np.asarray(r["elbow_in_his_hand"], float) for r in EX if r.get("elbow_in_his_hand") is not None} or {f_: e_ for f_, e_ in CUR.items() if f_ >= FR1 - 2}          # (no exit path yet (the class): the end pulls to the current path's last frames)
Q = json.loads((ROOT / RFILE).read_text())[TK]; ROWS = {r["frame"]: r for r in Q["rows"]}; ST = Q["turn_body_start_frame"]; C1 = ROWS[ST]["count"]
CHP = opt("chain", EP["chain"]); CH = json.loads((ROOT / CHP).read_text())          # (round 21, chain=<turn chain>: her hand from another chain (option (b): her hand turned further); the rise stays the one the rig plays)
_RP = next((v_["rise_chain"] for P_ in ("classpass20.json", "classpass21.json") if (M20 / P_).exists() for k_, v_ in json.loads((M20 / P_).read_text()).items() if k_ == KEY), EP["chain"].replace(".json", "__rise.json"))          # (the rise the rig plays: classpass's rise_chain where listed)
_RP = opt("rise", _RP)          # (round 22, rise=<rise json>: her hand's rise from another chain (D's, to -45 counterclockwise))
RI = json.loads((ROOT / _RP).read_text())
def keyed(keys, fld, frm):
    K = sorted([(float(k[fld]), np.asarray(k["her_hand_in_his_hand_bone"], float)) for k in keys], key=lambda x: x[0])
    if frm is not None: K = [(0.0, np.asarray(json.loads((ROOT / frm).read_text())["her_hand_in_his_hand_bone"], float))] + K
    return K
KC, KR = keyed(CH["keys"], "turn_body_deg", None), keyed(RI["keys"], "count_u", RI["from"])
def interp(K, t):
    ts = [k[0] for k in K]; t = min(max(t, ts[0]), ts[-1]); j = max(0, min(len(K) - 2, int(np.searchsorted(ts, t, side="right")) - 1)); a = 0.0 if ts[j + 1] == ts[j] else (t - ts[j]) / (ts[j + 1] - ts[j])
    A, B = K[j][1], K[j + 1][1]; M = np.eye(4); M[:3, :3] = Slerp([0, 1], Rn.from_matrix(np.stack([A[:3, :3], B[:3, :3]])))([a]).as_matrix()[0]; M[:3, 3] = A[:3, 3] + (B[:3, 3] - A[:3, 3]) * a; return M
_win = Q["window"].split("/")[-1]; _Z = np.load(ROOT / f"scratch/m3_dance/r42/rx/{_win}/joints.npz"); _F = [int(f) for f in _Z["frames"]]; _KF = _Z[f"kp_{FOLLOW}"]
if COUPLE == "lead2__follow3": FRw, KLw, Rcw, tcw = GS.fit(BEAT, QHN)
else:          # (the class: his hand bone from his keypoints and the couple's kpoff (fitted from her shoulder, elbow and wrist, as gridsum20.fit))
    _ko = json.loads((M20 / "kpoff" / f"{COUPLE}.json").read_text()); FRw, KLw, Rcw, tcw = _F, _Z[f"kp_{LEAD}"], np.asarray(_ko["A"], float), np.asarray(_ko["a0"], float)
def Tw(f): Rk, ok = GS.kframe(KLw[FRw.index(f), 24:45].astype(float)); return Rk @ Rcw, Rk @ tcw + ok
def right_axis(f): k = _KF[_F.index(f)]; v = k[2] - k[5]; return v / np.linalg.norm(v)
RELA, NLA, TLA = W.rest_axes(COUPLE)
KH, HC0 = None, None
if opt("holdon"):          # (round 21, holdon=<count-keyed hold-on chain (palm20 holdon)>: the coordinator's C2, the inverted hold going on by count)
    _HO = json.loads((ROOT / opt("holdon")).read_text()); HC0 = float(_HO["swivel"]["counts"][0]); KH = [(HC0, np.asarray(json.loads((ROOT / _HO["from"]).read_text())["her_hand_in_his_hand_bone"], float))] + sorted([(float(k["count"]), np.asarray(k["her_hand_in_his_hand_bone"], float)) for k in _HO["keys"]], key=lambda x: x[0])
JCHK = "jointcheck" in _a          # (_a: wrist17 resets sys.argv on import)
if JCHK:
    sys.path.insert(0, str(ROOT / "scripts/m5")); import joints as JT; KN_ = np.asarray(json.loads((M20.parent / "m23/knuckles23.json").read_text())[BEAT]["wrist_index_middle_little_mcp_in_her_hand_bone_m"], float)
frames = [f for f in range(FR0, FR1 + 1) if f in ROWS and f in FRw]; data = []
for f in frames:
    r = ROWS[f]; M = interp(KR, (r["count"] - 3.0) / (C1 - 3.0)) if (f < ST and r["count"] >= 3.0) else interp(KC, float(r.get("turn_body_deg") or 0.0))
    if KH is not None and r["count"] >= HC0 - 1e-6: M = interp(KH, float(r["count"]))          # (holdon: from its first count her hand goes on by count)
    S = np.asarray(r["her_shoulder_in_his_hand"], float); cs = RH.candidates(S, float(r["upper_arm_m"]), float(r["forearm_m"]), M, W, RELA, NLA, TLA, step=CSTEP)
    R_, t_ = Tw(f); rt = right_axis(f); Sw = R_ @ S + t_; Ww = R_ @ M[:3, 3] + t_; u = (Ww - Sw) / np.linalg.norm(Ww - Sw)
    def offw(Eh): Ew = R_ @ Eh + t_; d = (Ew - Sw) - u * ((Ew - Sw) @ u); return float(d @ rt) * 100.0, Ew * 100.0
    inj = None
    if JCHK and COUPLE == "lead2__follow3":          # (round 23, jointcheck: each elbow's arm read by scripts/m5/joints.py (her chest from the capture, her knuckles from her hand bone) and marked where it would injure)
        k_ = _KF[_F.index(f)].astype(float); Tt, _ = JT.thorax(k_[2], k_[5], k_[1], k_[8], k_[11]); kn = [R_ @ (M[:3, :3] @ KN_[j] + M[:3, 3]) + t_ for j in (1, 2, 3)]
        inj = []
        for c in cs:
            m_ = JT.arm_frame("Right", Tt, Sw, R_ @ c[1] + t_, Ww, kn[0], kn[1], kn[2]); tr_ = JT.tiers(m_, "her"); inj.append(tr_["injury"])
    data.append({"f": f, "M": M, "cs": cs, "off": [offw(c[1]) for c in cs], "cur": offw(CUR[f]) if f in CUR else None, "R": R_, "t": t_, "inj": inj})
assert all(d["cs"] for d in data), "a frame with no elbow in reach"
n = len(data); EE = [np.stack([o[1] for o in d["off"]]) for d in data]; OFF = [np.array([o[0] for o in d["off"]]) for d in data]
TWC, TWW = float(opt("twcap", 25.0)), float(opt("twstep", 0.0))          # (round 21, twstep=<weight>: her forearm's roll step a frame (in the world, convention-free: the last frame's forearm carried onto this one's by the least rotation) costs twstep x deg^2 / 100, and 100 x (deg over twcap)^2: her hand's roll split between the elbow's swivel and the forearm)
def _fx(i):          # (each candidate's forearm in the world: its axis and its x (wrist17's forearm = rot(axis, twist) @ the arm-plane frame))
    d = data[i]; S_ = np.asarray(ROWS[d["f"]]["her_shoulder_in_his_hand"], float); Wp = d["M"][:3, 3]; FA, FX = [], []
    for c in d["cs"]:
        E_ = c[1]; fa = (Wp - E_) / np.linalg.norm(Wp - E_); hn = np.cross(E_ - S_, Wp - E_); xx = hn / np.linalg.norm(hn); xx = xx - fa * (xx @ fa); xx /= np.linalg.norm(xx)
        F_ = W.rot_about(fa, math.radians(c[4])) @ np.stack([xx, fa, np.cross(xx, fa)], 1); FA.append(d["R"] @ fa); FX.append(d["R"] @ F_[:, 0])
    return np.array(FA), np.array(FX)
FAX = [_fx(i) for i in range(n)] if TWW else None
def rollstep(i):          # (deg, previous frame's candidates x this frame's)
    A0, X0 = FAX[i - 1]; A1, X1 = FAX[i]; v = np.cross(A0[:, None, :], A1[None, :, :]); c_ = np.einsum("ik,jk->ij", A0, A1)
    Xc = X0[:, None, :] * c_[..., None] + np.cross(v, np.broadcast_to(X0[:, None, :], v.shape)) + v * (np.einsum("ijk,ik->ij", v, X0) / (1.0 + c_))[..., None]
    return np.degrees(np.arctan2(np.einsum("ijk,jk->ij", np.cross(Xc, np.broadcast_to(X1[None, :, :], Xc.shape)), A1), np.einsum("ijk,jk->ij", Xc, X1)))
def twcost(i):
    if not TWW: return 0.0
    rs = np.abs(rollstep(i)); return TWW * rs ** 2 / 100.0 + 100.0 * np.maximum(rs - TWC, 0.0) ** 2
def refw(i):          # (the end pulls: the current path's elbow at the first frames, the exit's elbow from count 6.9 at the last)
    d = data[i]; f = d["f"]
    if i < NB and f in CUR: return (d["R"] @ CUR[f] + d["t"]) * 100.0, (NB - i) / NB
    if i >= n - NB:
        fe = min(EXE, key=lambda x: abs(x - f)); return (d["R"] @ EXE[fe] + d["t"]) * 100.0, (i - (n - NB) + 1) / NB
    return None, 0.0
EXC, RADC, ULNC, WCAP = float(opt("extcap", 999)), float(opt("radcap", 999)), float(opt("ulncap", 999)), float(opt("wcap", 5.0))          # (round 21, extcap=/radcap=/ulncap= deg: her wrist's extension / radial / ulnar deviation past these costs wcap x deg^2: the rig skins her palm with her forearm as steered, and a wrist bent far back pushes her palm's heel into his (QH7yB))
def node(i):
    d = data[i]; op = np.array([c[5] for c in d["cs"]]); og = np.array([c[6] for c in d["cs"]])
    fl = np.array([c[2] for c in d["cs"]]); dv = np.array([c[3] for c in d["cs"]])
    base = 0.02 * og - WOUT * OFF[i] + WCAP * (np.maximum(0.0, -fl - EXC) ** 2 + np.maximum(0.0, dv - RADC) ** 2 + np.maximum(0.0, -dv - ULNC) ** 2)
    rw, wr = refw(i)
    if rw is not None: base = base + 4.0 * wr * np.sum((EE[i] - rw) ** 2, axis=1)
    if d.get("inj") is not None:          # (round 23: an injuring elbow is out wherever an elbow inside the palms' limits doesn't injure; where every elbow injures, the fewest reasons)
        ni = np.array([len(x) for x in d["inj"]], float); good = (ni == 0) & (op <= 0.0)
        if good.any(): return base + np.where(good, 0.0, 1e5 + 1e3 * op + 1e4 * ni)
        return base + 1e4 * ni + (np.where(op > 0.0, 1e4 + 1e3 * op, 0.0) if (op <= 0.0).any() else 1e3 * op)
    return base + (np.where(op > 0.0, 1e4 + 1e3 * op, 0.0) if (op <= 0.0).any() else 1e3 * op)
N0, N1 = node(0), node(1); cost = N0[:, None] + N1[None, :] + 0.02 * np.sum((EE[1][None, :, :] - EE[0][:, None, :]) ** 2, axis=2) + twcost(1); backs = [None, None]
for i in range(2, n):
    A, B, Cc = EE[i - 2], EE[i - 1], EE[i]; acc = np.linalg.norm(Cc[None, None, :, :] - 2.0 * B[None, :, None, :] + A[:, None, None, :], axis=3)
    tot = cost[:, :, None] + acc ** 2 + 100.0 * np.maximum(acc - CAP, 0.0) ** 2; kpp = np.argmin(tot, axis=0); best = np.take_along_axis(tot, kpp[None], axis=0)[0]
    stp = np.sum((Cc[None, :, :] - B[:, None, :]) ** 2, axis=2); cost = best + 0.02 * stp + node(i)[None, :] + twcost(i); backs.append(kpp)
kp, k = np.unravel_index(int(np.argmin(cost)), cost.shape); path = [None] * n; path[-1] = int(k); path[-2] = int(kp)
for i in range(n - 1, 1, -1): path[i - 2] = int(backs[i][path[i - 1], path[i]])
NEW = np.stack([EE[i][path[i]] for i in range(n)]); CURW = np.stack([(d["R"] @ CUR[d["f"]] + d["t"]) * 100.0 for d in data])
def steps(P): s_ = np.r_[np.nan, np.linalg.norm(np.diff(P, axis=0), axis=1)]; d2 = np.r_[np.nan, np.linalg.norm(np.diff(P, 2, axis=0), axis=1), np.nan]; return s_, d2
sn, dn = steps(NEW); sc, dc = steps(CURW); rows = []
if FAX is None: FAX = [_fx(i) for i in range(n)]
RST = [None] + [float(rollstep(i)[path[i - 1], path[i]]) for i in range(1, n)]
for i, d in enumerate(data):
    c = d["cs"][path[i]]
    rows.append({"frame": d["f"], "count": ROWS[d["f"]]["count"], "turn_body_deg": ROWS[d["f"]].get("turn_body_deg"), "elbow_in_his_hand": np.round(c[1], 5).tolist(), "wrist_in_his_hand": np.round(d["M"][:3, 3], 5).tolist(),
                 "joint_injury": (d["inj"][path[i]] if d.get("inj") is not None else None), "joint_injury_free_elbows": (sum(1 for x, cc in zip(d["inj"], d["cs"]) if not x and cc[5] <= 0.0) if d.get("inj") is not None else None),
                 "flex": round(c[2], 1), "dev": round(c[3], 1), "twist": round(c[4], 1), "forearm_roll_step_deg": None if RST[i] is None else round(RST[i], 1), "past_palms": round(c[5], 2), "past_gate": round(c[6], 2),
                 "elbow_out_cm": round(OFF[i][path[i]], 2), "elbow_out_cm_current": round(d["cur"][0], 2) if d["cur"] else None,
                 "elbow_world_step_cm": None if np.isnan(sn[i]) else round(float(sn[i]), 2), "elbow_world_second_diff_cm": None if np.isnan(dn[i]) else round(float(dn[i]), 2),
                 "current_world_second_diff_cm": None if np.isnan(dc[i]) else round(float(dc[i]), 2), "out_max_possible_in_palms_cm": round(float(max([OFF[i][j] for j, cc in enumerate(d["cs"]) if cc[5] <= 0.0] or [float("nan")])), 2)})
oc = [r["elbow_out_cm_current"] for r in rows if r["elbow_out_cm_current"] is not None]; on = [r["elbow_out_cm"] for r in rows]
o = {"couple@beat": KEY, "chain": CHP, "holdon": opt("holdon"), "exitfile": opt("exitfile"), "rows_file": RFILE, "frames": [FR0, FR1], "wout": WOUT, "cap": CAP, "cstep": CSTEP, "nblend": NB,
     "summary": {"out_cm_current": [round(min(oc), 2), round(max(oc), 2)], "out_cm_new": [round(min(on), 2), round(max(on), 2)], "past_palms_max_new": max(r["past_palms"] for r in rows),
                 "frames_past_palms_new": [r["frame"] for r in rows if r["past_palms"] > 0], "second_diff_max_new": round(float(np.nanmax(dn)), 2), "second_diff_max_current": round(float(np.nanmax(dc)), 2),
                 "step_max_new": round(float(np.nanmax(sn)), 2), "forearm_roll_step_max_deg": round(max(abs(x) for x in RST[1:]), 1), "twstep": TWW, "twcap": TWC, "frames_new_out_below_0": [r["frame"] for r in rows if r["elbow_out_cm"] < 0]}, "rows": rows}
OUT.write_text(json.dumps(o, indent=1)); print(KEY, json.dumps(o["summary"]))
