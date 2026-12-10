"""Round 27, phase C, stage 3: the path. Over QH8a6 at 60 (frames f0-f1), his hand as played (turned by turn= about his forearm, 0 =
the rows), her hand on any seated pose (seat27: touching about 1 mm, never sandwiched, his index never on her back, 3 mm at most) and her
elbow on its circle (every estep degrees): every state the shoulder model allows (shoulder27: S1 joints.py + 1 degree, S2 the reach cone,
S4 her elbow beside her head), then one exact path over all frames (Viterbi), the steps limited hard:
  her hand against his: turn at most 25 degrees, her palm's middle at most 3.4 cm; her elbow at most 9 cm in the world; K1 the humerus at
  most 10 degrees against her chest, K2 its twist at most 12, K3 her elbow at most 5 cm in her chest's frame; K4 her elbow's azimuth about
  her vertical (in her chest's frame: her arm against her turn) gaining at most 3 degrees a frame and 15 in all from the first frame.
K4's total: the run takes the first frame's azimuth from a bin (psi0=lo:hi) and holds every later state to at most hi + 15 (checked
exactly after). Costs: comfort (shoulder27.comfort), her hand's turn, slide and finger shape changing, her elbow's step (and over 8 cm),
the humerus's turn and twist. The first frame's hand within start= (deg:cm) of the hold-on chain's start (what the rig plays at 2.75).
Without a path (blocked) it reports the frames and limits that bind: how far forward the reachable set gets, and from where it can't go on.
Writes m23/path27_<tag>.json (per frame: pose, her hand in his hand bone (4x4), shape, his point's part, the elbow (world, chest frame),
angles, margin, comfort, the rates; the hands' relation: her hand's turn against his since the first frame, about his fingers' line).
  .venv/bin/python scratch/m3_dance/grip2/m23/path27.py tag=<tag> feas=<m23/feas27_x.npz> seats=<m23/seat27_x.npz> [f0=1232] [f1=1320]
      [turn=0] [estep=15] [nmax=2500] [psi0=lo:hi] [start=15:3] [startelbow=cm] [save=<cache>] [load=<cache>] [rotw=0.02] [slw=0.5]"""
import os as _os; _os.environ.setdefault("OMP_NUM_THREADS", "2")
import sys, json, math, time, pickle
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Rn
M23 = Path(__file__).resolve().parent; M20 = M23.parent / "m20"; ROOT = M23.parents[3]
for p_ in (str(M20), str(M23), str(ROOT / "scripts/m5")): sys.path.insert(0, p_)
import joints as J, gridsum20 as GS, shoulder27 as SH, hk27
from jointfree23 import JF
_a = list(sys.argv); opt = lambda k, d=None: next((x.split("=", 1)[1] for x in _a if x.startswith(k + "=")), d)
TAG = opt("tag"); assert TAG; OUT = M23 / f"path27_{TAG}.json"; assert OUT.parent == M23
F0, F1, TURN, ESTEP, NMAX = int(opt("f0", 1232)), int(opt("f1", 1320)), float(opt("turn", 0)), float(opt("estep", 15)), int(opt("nmax", 2500))
ROTMAX, PALMMAX, ELBMAX, ELBSOFT = 25.0, 0.034, SH.ELB_WORLD, 0.08; ROTW, SLW = float(opt("rotw", 0.02)), float(opt("slw", 0.5)); LIMIT = 1e9
P0 = [float(x) for x in opt("psi0", "-180:180").split(":")]; ST = [float(x) for x in opt("start", "15:3").split(":")]; SE = float(opt("startelbow", 0)) / 100
K = hk27.load(); KN = None
CACHE = M23 / "cache" / (opt("load") or opt("save") or "_none"); assert CACHE.parent == M23 / "cache"
def ang(Ra, Rb): return np.degrees(2 * np.arcsin(np.clip(np.linalg.norm(Ra - Rb, axis=(-2, -1)) / (2 * math.sqrt(2)), 0, 1)))          # (the rotation angle between two rotations, from the Frobenius distance)
if opt("load"): FR, STS, META = pickle.loads(CACHE.read_bytes()); print("loaded", CACHE.name, flush=True)
else:
    Z = np.load(ROOT / opt("feas")); SZ = np.load(ROOT / opt("seats")); ok = SZ["ok"].astype(bool) & np.isfinite(SZ["off"])
    pid = SZ["pid"][ok]; PR = Z["pose_R"][pid]; PT = SZ["t"][ok]; PS = Z["pose_shape"][pid]; PH = Z["pose_his"][pid]; print(len(pid), "seated poses", flush=True)
    Q = GS.qrows("QH8a6")["lead2/follow3 at 60"]; ROWS = {r["frame"]: r for r in Q["rows"]}; jf = JF("QH8a6"); jf._setup("60"); kn = jf.kn["60"]
    Zc = np.load(ROOT / "scratch/m3_dance/r42/rx/QH8a6r/joints.npz"); FC = [int(x) for x in Zc["frames"]]; KF, KL = np.asarray(Zc["kp_follow3"], float), np.asarray(Zc["kp_lead2"], float)
    PM = PT + np.einsum("nij,j->ni", PR, 0.5 * kn[2])          # (her palm's middle in his hand's frame)
    EL = np.radians(np.arange(0, 360, ESTEP)); FR, STS, META = [], [], []
    for f in range(F0, F1 + 1):
        t0 = time.time(); r = ROWS[f]; R_, t_, T = jf.world(f); kh = KL[FC.index(f)]
        if TURN: ax = J._n(kh[7] - kh[6]); Ra = J._rot(ax, TURN); R_, t_ = Ra @ R_, Ra @ t_ + (kh[7] - Ra @ kh[7])
        k = KF[FC.index(f)]; _, O = J.thorax(k[2], k[5], k[1], k[8], k[11]); head = (k[16] + k[17]) / 2; hw = np.linalg.norm(k[16] - k[17]) / 2
        S = R_ @ np.asarray(r["her_shoulder_in_his_hand"], float) + t_; a_, b_ = float(r["upper_arm_m"]), float(r["forearm_m"])
        W = PT @ R_.T + t_; Rw = R_[None] @ PR; Ik, Mk, Lk = (np.einsum("nij,j->ni", Rw, kn[j]) + W for j in (1, 2, 3))
        d = W - S; L = np.linalg.norm(d, axis=1); ix = np.flatnonzero((L < a_ + b_ - 1e-4) & (L > abs(a_ - b_) + 1e-4)); keep = []
        for c0 in range(0, len(ix), 4000):
            jj = ix[c0:c0 + 4000]; u = d[jj] / L[jj, None]; x = (a_ * a_ - b_ * b_ + L[jj] ** 2) / (2 * L[jj]); rho = np.sqrt(np.maximum(a_ * a_ - x * x, 0))
            v1 = np.cross(u, [0.0, 0.0, 1.0]); v1 /= np.maximum(np.linalg.norm(v1, axis=1, keepdims=True), 1e-9); v2 = np.cross(u, v1)
            E = (S + u * x[:, None])[:, None, :] + rho[:, None, None] * (np.cos(EL)[None, :, None] * v1[:, None, :] + np.sin(EL)[None, :, None] * v2[:, None, :]); n_ = len(jj) * len(EL)
            rep = lambda A: np.repeat(A, len(EL), axis=0); Ef = E.reshape(-1, 3); Sb = np.broadcast_to(S, (n_, 3))
            okk, m, mi, cf, g, an = SH.static(T, O, head, hw, Sb, Ef, rep(W[jj]), rep(Ik[jj]), rep(Mk[jj]), rep(Lk[jj]))
            w_ = np.flatnonzero(okk)
            if len(w_):
                pi = jj[w_ // len(EL)]; keep.append((pi, w_ % len(EL), Ef[w_], cf[w_], m[w_], np.stack([g["fwd"][w_], g["up"][w_], g["right"][w_]], 1),
                                                    {k_: an[k_][w_] for k_ in ("shoulder_elevation", "shoulder_plane", "shoulder_axial", "elbow_flexion", "pronation", "wrist_flexion", "wrist_deviation")}))
        if not keep: FR.append(f); STS.append(None); META.append({"frame": f}); print(f, "no free state", flush=True); continue
        pi = np.concatenate([k_[0] for k_ in keep]); ei = np.concatenate([k_[1] for k_ in keep]); Ew = np.concatenate([k_[2] for k_ in keep]); cf = np.concatenate([k_[3] for k_ in keep])
        mg = np.concatenate([k_[4] for k_ in keep]); El = np.concatenate([k_[5] for k_ in keep]); an = {k_: np.concatenate([kk[6][k_] for kk in keep]) for k_ in keep[0][6]}
        n0 = len(pi)
        if len(pi) > NMAX:          # (thinning, deterministic: the best per cell of her palm's middle (1.5 cm), her hand's turn (about 20 deg) and the elbow's place (3 cm); then round-robin over the hand's
            # cells (palm and turn), the best of each first, so every way of holding survives and the comfort decides only within a way)
            rv = Rn.from_matrix(PR[pi]).as_rotvec(); key = np.concatenate([np.floor(PM[pi] / 0.015), np.floor(rv / 0.35), np.floor(Ew / 0.03)], 1).astype(np.int64)
            o = np.lexsort((cf,) + tuple(key.T[::-1])); ks = key[o]; first = np.ones(len(o), bool); first[1:] = np.any(ks[1:] != ks[:-1], axis=1); sel = o[first]
            hk = key[sel, :6]; o2 = np.lexsort((cf[sel],) + tuple(hk.T[::-1])); hs = hk[o2]; new = np.ones(len(o2), bool); new[1:] = np.any(hs[1:] != hs[:-1], axis=1)
            gid = np.cumsum(new) - 1; start = np.flatnonzero(new); rank = np.arange(len(o2)) - start[gid]; sel = sel[o2[np.lexsort((cf[sel][o2], rank))[:NMAX]]]
            pi, ei, Ew, cf, mg, El = pi[sel], ei[sel], Ew[sel], cf[sel], mg[sel], El[sel]; an = {k_: v[sel] for k_, v in an.items()}
        HF = SH.humerus_frame(T, np.broadcast_to(S, (len(pi), 3)), Ew, W[pi]); psi = np.degrees(np.arctan2(El[:, 2], El[:, 0]))
        STS.append({"pi": pi, "ei": ei, "E": Ew, "cf": cf, "mg": mg, "El": El, "HF": HF, "psi": psi, "R": PR[pi], "PM": PM[pi], "shape": PS[pi], "his": PH[pi], "W": W[pi], "an": an, "t": PT[pi]})
        FR.append(f); META.append({"frame": f, "count": round((f - 1177) / 20, 2), "T": T, "S": S, "free": n0, "kept": len(pi)})
        print(f, META[-1]["count"], "free", n0, "kept", len(pi), round(time.time() - t0, 1), "s", flush=True)
    if opt("save"): CACHE.parent.mkdir(exist_ok=True); CACHE.write_bytes(pickle.dumps((FR, STS, META)))
# ---- the start
HS = json.loads((ROOT / json.loads((M20 / "palm_hs26/lead2__follow3__main__holdon.json").read_text())["from"]).read_text()); M0 = np.asarray(HS["her_hand_in_his_hand_bone"], float)
E0 = np.asarray(json.loads((M20 / "arm_paths/elbow_paths21b.json").read_text())["D26b"]["lead2__follow3@60"]["turn"]["rows"][0]["elbow_world_cm"], float) / 100
kn2 = np.asarray(json.loads((M23 / "knuckles23.json").read_text())["60"]["wrist_index_middle_little_mcp_in_her_hand_bone_m"], float)[2] * 0.5; PM0 = M0[:3, 3] + M0[:3, :3] @ kn2
def node(i):
    s = STS[i]; c = s["cf"].copy()
    hi_ = P0[1] + SH.LEAD_MAX; c = c + LIMIT * (s["psi"] > hi_ + 1e-6)          # (K4's total, against the bin's top)
    if i == 0:
        c = c + LIMIT * ((ang(s["R"], M0[None, :3, :3]) > ST[0]) | (np.linalg.norm(s["PM"] - PM0, axis=1) > ST[1] / 100) | (s["psi"] < P0[0]) | (s["psi"] > P0[1]))
        if SE > 0: c = c + LIMIT * (np.linalg.norm(s["E"] - E0, axis=1) > SE)
    return c
cost = node(0); back = []; reach = [int(np.sum(cost < LIMIT))]; why = []
for i in range(1, len(FR)):
    A, B = STS[i - 1], STS[i]; nb = len(B["pi"]); tot = np.full((len(A["pi"]), nb), np.inf); bins = {"rot": 0, "palm": 0, "elbow": 0, "K1": 0, "K2": 0, "K3": 0, "K4": 0}
    live = np.flatnonzero(cost < LIMIT)
    for c0 in range(0, len(live), 300):
        aa = live[c0:c0 + 300]; rot = ang(A["R"][aa][:, None], B["R"][None]); pm = np.linalg.norm(A["PM"][aa][:, None] - B["PM"][None], axis=2); de = np.linalg.norm(A["E"][aa][:, None] - B["E"][None], axis=2)
        hu = np.degrees(np.arccos(np.clip(np.einsum("ai,bi->ab", A["HF"][aa][:, :, 1], B["HF"][:, :, 1]), -1, 1))); dr = np.linalg.norm(A["El"][aa][:, None] - B["El"][None], axis=2); dp = ((B["psi"][None] - A["psi"][aa][:, None] + 180) % 360) - 180
        hard = (rot > ROTMAX) | (pm > PALMMAX) | (de > ELBMAX) | (hu > SH.HUM_RATE) | (dr > SH.ELB_REL) | (dp > SH.LEAD_RATE)
        for nm_, m_ in (("rot", rot > ROTMAX), ("palm", pm > PALMMAX), ("elbow", de > ELBMAX), ("K1", hu > SH.HUM_RATE), ("K3", dr > SH.ELB_REL), ("K4", dp > SH.LEAD_RATE)): bins[nm_] += int(m_.sum())
        cand = np.argwhere(~hard)
        tw = np.full(hard.shape, np.inf)
        if len(cand): tw[cand[:, 0], cand[:, 1]] = np.abs(SH.twist(A["HF"][aa][cand[:, 0]], B["HF"][cand[:, 1]]))
        bins["K2"] += int(np.sum(np.isfinite(tw) & (tw > SH.AX_RATE)))
        ok_ = np.isfinite(tw) & (tw <= SH.AX_RATE)
        c = cost[aa][:, None] + ROTW * rot ** 2 + SLW * (pm * 100) ** 2 + 0.05 * (de * 100) ** 2 + 20.0 * np.maximum(de * 100 - ELBSOFT * 100, 0) ** 2 + 0.05 * hu ** 2 + 0.03 * np.where(ok_, tw, 0) ** 2 + 5.0 * (A["shape"][aa][:, None] != B["shape"][None])
        tot[aa] = np.where(ok_, c, np.inf)
    j = np.argmin(tot, axis=0); best = tot[j, np.arange(nb)]; cost = np.where(np.isfinite(best), best, LIMIT * 10) + node(i); back.append(j)
    reach.append(int(np.sum(cost < LIMIT)))
    if reach[-1] == 0:
        why.append({"frame": FR[i], "count": META[i]["count"], "live_before": int(len(live)), "pairs_failing_each_limit": bins}); print("BLOCKED at", FR[i], META[i]["count"], why[-1], flush=True); break
    if i % 10 == 0: print(FR[i], "reachable", reach[-1], "of", nb, flush=True)
res = {"opts": _a[1:], "frames": FR, "reachable": reach, "blocked": why}
if not why:
    pos = [int(np.argmin(cost))]
    for i in range(len(FR) - 1, 0, -1): pos.append(int(back[i - 1][pos[-1]]))
    pos = pos[::-1]; rows = []; Rref = None; turn_cum = 0.0; up_ax = None
    for i, f in enumerate(FR):
        s = STS[i]; p = pos[i]; R = s["R"][p]; Mh = np.eye(4); Mh[:3, :3] = R; Mh[:3, 3] = s["t"][p]
        if i == 0: Rprev = R
        rel = Rn.from_matrix(R @ Rprev.T).as_rotvec(); fax = np.array([0.0, 1.0, 0.0])          # (her hand's turn against his since the last frame, about his fingers' line (his hand bone's y))
        turn_cum += math.degrees(float(rel @ fax)); Rprev = R
        prv = None if i == 0 else STS[i - 1]; pp = None if i == 0 else pos[i - 1]
        row = {"frame": f, "count": META[i]["count"], "pose": int(s["pi"][p]), "shape": str(s["shape"][p]), "his_part": str(K["his_part"][s["his"][p]]), "her_hand_in_his_hand_bone": np.round(Mh, 6).tolist(),
               "elbow_world_cm": np.round(100 * s["E"][p], 2).tolist(), "elbow_chest_cm": np.round(100 * s["El"][p], 1).tolist(), "elbow_psi_deg": round(float(s["psi"][p]), 1), "margin": round(float(s["mg"][p]), 2),
               "comfort": round(float(s["cf"][p]), 2), "angles": {k_: round(float(v[p]), 1) for k_, v in s["an"].items()}, "hand_turn_about_his_fingers_cum_deg": round(turn_cum, 1)}
        if prv is not None:
            row.update({"hand_turn_deg": round(float(ang(prv["R"][pp], R)), 2), "palm_step_cm": round(float(100 * np.linalg.norm(prv["PM"][pp] - s["PM"][p])), 2), "elbow_step_cm": round(float(100 * np.linalg.norm(prv["E"][pp] - s["E"][p])), 2),
                        "humerus_dpf": round(float(np.degrees(np.arccos(np.clip(prv["HF"][pp][:, 1] @ s["HF"][p][:, 1], -1, 1)))), 2), "twist_dpf": round(float(SH.twist(prv["HF"][pp], s["HF"][p])), 2),
                        "elbow_rel_cm": round(float(100 * np.linalg.norm(prv["El"][pp] - s["El"][p])), 2), "lead_dpf": round(float(s["psi"][p] - prv["psi"][pp]), 2)})
        rows.append(row)
    res.update({"cost": float(np.min(cost)), "lead_total_max": round(max(r["elbow_psi_deg"] for r in rows) - rows[0]["elbow_psi_deg"], 1), "rows": rows})
    print("path:", round(float(np.min(cost)), 1), "lead total max", res["lead_total_max"])
    for r in rows[::4]: print(r["frame"], r["count"], r["shape"], r["his_part"], "psi", r["elbow_psi_deg"], "elbow", r["elbow_chest_cm"], "margin", r["margin"], "hand turn cum", r["hand_turn_about_his_fingers_cum_deg"], flush=True)
OUT.write_text(json.dumps(res)); print(OUT)
