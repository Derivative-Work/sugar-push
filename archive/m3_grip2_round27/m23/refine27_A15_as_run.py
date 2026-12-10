"""Round 27, phase C, stage 4: the continuous refinement of a path (path27's lattice path, or a refinement's) by a tube search. Each
iteration: smooth the path (her hand's turn as a quaternion, her palm's middle, her elbow: Gaussian, sigma= frames); around the smoothed
hand, per frame, candidate hands (turned about her palm's middle by 0, 3 and 6 degrees about his hand's axes and 4.5 on the diagonals, slid
0.4 cm across the contact; her finger shape and its neighbours, C-M-K-H) each seated afresh to about 1 mm deep along the contact's normal
(hk27.Fast) and read by the KD proxy (hk27.Contact: touching, never sandwiched, his index never on her back, 3 mm at most); per seated
hand her elbow on its circle every 3 degrees, the 7 nearest the smoothed elbow, through the shoulder model's static rules (shoulder27:
joints.py + 1 degree, the reach cone, her elbow beside her head); then the exact path (Viterbi) over them with every step limit hard (her
hand 25 degrees and 3.4 cm a frame against his, her elbow 9 cm in the world, K1 10, K2 12, K3 5 cm, K4 3 a frame and 15 in all from the
first frame, both in her chest's frame and as check27 reads it, about the world's up), costing comfort, the distance from the smoothed path and the steps. The start as path27's (one step from the hold-on chain's
seat at 2.75, D26b's elbow within 9 cm); the first frame's elbow azimuth within 1 degree of the input's, the later ones at most 14 above it
(so 15 in all, exactly).
  .venv/bin/python scratch/m3_dance/grip2/m23/refine27.py tag=<tag> path=<m23/path27_x.json or refine27_x.json> [iters=4] [sigma=1.5]
      [workers=6] [turn=0] [rot=3,6] [slide=0.4] [ewin=7] [wpalm=0] [arm=1]
      (arm=1, round 27's second solve: contact by m23/arm27.py, hand plus forearm skin both ways with no capped cut, the forearms'
      capsules and sandwich.py's pairs: a seat that reads deeper than 3 mm is pushed out 1.5, 3, 4.5 mm along its normal; each hand and
      elbow state's forearm read (his hand against her wrist, forearm skin and capsule); a frame whose current state fails gets slides of
      0.4, 0.8 and 1.2 cm and turns of 10 too (wide=2.4: slides to 2.4 cm and turns of 16); the current state stays a state, costing
      10000 + 100 a mm past, so the path can leave it; jerkwide=deg: frames where her hand's turn rate jumps by more than deg a frame
      get the wide moves too; rotmax=deg: her hand's turn a frame held to deg, below the brief's 25, so the path can't hop through his
      fingers between frames (m23/mid27.py reads between the frames); hopguard=mm [hoprot=8]: each iteration's path is read between the
      frames where her hand turns hoprot degrees or more in a step, a step past mm is banned with its neighbours (every pair of states
      within hopnb=6 degrees of its two ends) and the path found again (up to 10 times); midsand=1: every step is read so, and one
      sandwiched between the frames is banned as a hop is; free=f0:f1: only frames f0-f1 move, the rest keep the input path's states)
      (wpalm: past the palms' limits (the rig's wrist reading, wrist17/reach17) costs wpalm x (10 + degrees past), as round 26 priced it)
Writes m23/refine27_<tag>.json (per iteration the cost and the worst steps; the rows as path27 writes them, plus the hand's second
differences: the smoothness) and m23/logs/refine27_<tag>.log."""
import os as _os; _os.environ.setdefault("OMP_NUM_THREADS", "2")
import sys, json, math, time
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Rn
from scipy.ndimage import gaussian_filter1d
M23 = Path(__file__).resolve().parent; M20 = M23.parent / "m20"; ROOT = M23.parents[3]
for p_ in (str(M20), str(M23), str(ROOT / "scripts/m5")): sys.path.insert(0, p_)
import joints as J, shoulder27 as SH, hk27
_a = list(sys.argv); opt = lambda k, d=None: next((x.split("=", 1)[1] for x in _a if x.startswith(k + "=")), d)
SHAPES = ["C", "M", "K", "H"]
SHAPES_USE = opt("shapes", "C,M,K,H").split(",")          # (shapes=C: her fingers' shape held at C, the only shape the solve has chosen)
_W = {}
ARM = opt("arm", "0") == "1"
def _init():
    K = hk27.load(); _W["F"] = hk27.Fast(K, sub=2); _W["C"] = hk27.Contact(K, sub=2)
    if ARM:
        import arm27; _W["A"] = arm27.Arms(sub=2, shapes=tuple(SHAPES))
def _seat(job):
    s, R, t, dirs = job[:4]; f = job[4] if len(job) > 4 else None; off = None          # (the contact's normal first, then her palm's back, then away from his hand's middle; 1.2 cm out, then 3)
    for hi in (0.012, 0.03):
        for n in dirs:
            off = _W["F"].seat(R, t, s, n, target=1.0, lo=-0.012, hi=hi)
            if off is not None: break
        if off is not None: break
    if off is None: return None
    ts = t + n * off
    if ARM and f is not None:          # (arm=1: read by arm27; deeper than 3 mm (his wrist as it bends, which hk27's hand-only grid can't see): pushed out along n)
        first = None
        for extra in (0.0, 0.0015, 0.003, 0.0045):
            tt = ts + n * extra; m = _W["A"].measure_hand(f, R, tt, s); rec = (tt, float(max(m["deep_hers"], m["deep_his_hand"])), float(m["touch"]), float(m["index_on_back"]), int(m["sandwich_pairs"]), bool(m["ok_hand"]), float(m["cap_his_mm"]))
            if m["ok_hand"]: return rec
            if first is None: first = rec
            if not (m["deep_hers"] > 3.0 or m["deep_his_hand"] > 3.0): break
        return first
    m = _W["C"].measure(R, ts, s)
    return (ts, float(m["deepest"]), float(m["touch"]), float(m["index_on_back"]), int(m["sandwich_pairs"]), bool(m["ok"]))
def _fore(job):
    """arm=1: one hand and elbow state's forearm read (arm27.measure_fore) -> (his hand into her wrist and forearm skin, into her capsule), mm"""
    import arm27
    f, R, t, s, S_h, E_h = job; Mh = np.eye(4); Mh[:3, :3] = R; Mh[:3, 3] = t; m = _W["A"].measure_fore(f, R, t, s, arm27.fa_matrix(S_h, E_h, Mh)); return (m["deep_his_wrist"], m["cap_her_mm"])
def palms_read(S_h, E_h, M):
    """the rig's wrist reading (wrist17, as reach17.candidates reads an elbow): flex, deviation, twist, past the palms' limits, past the
    gate's, for her elbow E_h and shoulder S_h in his hand's frame and her hand M (4x4) there"""
    import wrist17 as W_, reach17 as RH_
    if "rest" not in _W: _W["rest"] = W_.rest_axes("lead2__follow3")
    RELA, NLA, TLA = _W["rest"]; Wp = M[:3, 3]; fa = (Wp - E_h) / np.linalg.norm(Wp - E_h); hn = np.cross(E_h - S_h, Wp - E_h); xx = hn / max(np.linalg.norm(hn), 1e-9); xx = xx - fa * (xx @ fa); xx /= np.linalg.norm(xx)
    f, d, tw, _ = W_.reading(M[:3, :3], np.stack([xx, fa, np.cross(xx, fa)], 1), RELA, NLA, TLA); return f, d, tw, RH_.over(f, d, RH_.PALMS), RH_.over(f, d, RH_.GATE)
def psi_world(E, O, T):
    """K4 as check27 reads it: her elbow's azimuth about the world's up through the middle of her shoulders, minus her chest's yaw (its
    forward axis about the world's up), clockwise from above, degrees in (-180, 180]"""
    E = np.atleast_2d(E); az = -np.degrees(np.arctan2(E[:, 1] - O[1], E[:, 0] - O[0])); yw = -math.degrees(math.atan2(T[1, 0], T[0, 0])); return ((az - yw + 180.0) % 360.0) - 180.0
def ang(Ra, Rb): return np.degrees(2 * np.arcsin(np.clip(np.linalg.norm(Ra - Rb, axis=(-2, -1)) / (2 * math.sqrt(2)), 0, 1)))
if __name__ == "__main__":
    import gridsum20 as GS
    from jointfree23 import JF
    from multiprocessing import Pool
    TAG = opt("tag"); assert TAG; OUT = M23 / f"refine27_{TAG}.json"; assert OUT.parent == M23
    NIT, SIG, NW, TURN = int(opt("iters", 4)), float(opt("sigma", 1.5)), int(opt("workers", 6)), float(opt("turn", 0))
    WPALM = float(opt("wpalm", 0)); ROTS = [float(x) for x in opt("rot", "3,6").split(",")]; SLIDE = float(opt("slide", 0.4)) / 100; EWIN = int(opt("ewin", 7))
    ROTMAX, PALMMAX, ELBMAX = float(opt("rotmax", 25.0)), 0.034, SH.ELB_WORLD; LIMIT = 1e9          # (rotmax=: her hand's turn a frame held below the brief's 25, so the path can't hop a band of failing turns between frames)
    P = json.loads((ROOT / opt("path")).read_text()); rows = P["rows"]; FR = [r["frame"] for r in rows]; NF = len(FR)
    K = hk27.load(); _m = (K["her_part"] == "Hand") & (K["her_vol"] > 0.6); VPALM = SH._n(K["her_C_n"][_m].mean(0)); HMID = K["his_p"].mean(0); jf = JF("QH8a6"); jf._setup("60"); kn = jf.kn["60"]; kn2 = 0.5 * kn[2]
    Q = GS.qrows("QH8a6")["lead2/follow3 at 60"]; QR = {r["frame"]: r for r in Q["rows"]}
    Zc = np.load(ROOT / "scratch/m3_dance/r42/rx/QH8a6r/joints.npz"); FC = [int(x) for x in Zc["frames"]]; KF, KL = np.asarray(Zc["kp_follow3"], float), np.asarray(Zc["kp_lead2"], float)
    FD = []
    for f in FR:
        r = QR[f]; R_, t_, T = jf.world(f); kh = KL[FC.index(f)]
        if TURN: ax = J._n(kh[7] - kh[6]); Ra = J._rot(ax, TURN); R_, t_ = Ra @ R_, Ra @ t_ + (kh[7] - Ra @ kh[7])
        k = KF[FC.index(f)]; _, O = J.thorax(k[2], k[5], k[1], k[8], k[11])
        FD.append({"R_": R_, "t_": t_, "T": T, "O": O, "head": (k[16] + k[17]) / 2, "hw": np.linalg.norm(k[16] - k[17]) / 2, "S": R_ @ np.asarray(r["her_shoulder_in_his_hand"], float) + t_, "a": float(r["upper_arm_m"]), "b": float(r["forearm_m"])})
    HS = json.loads((ROOT / json.loads((M20 / "palm_hs26/lead2__follow3__main__holdon.json").read_text())["from"]).read_text()); M0 = np.asarray(HS["her_hand_in_his_hand_bone"], float)
    E0 = np.asarray(json.loads((M20 / "arm_paths/elbow_paths21b.json").read_text())["D26b"]["lead2__follow3@60"]["turn"]["rows"][0]["elbow_world_cm"], float) / 100; PM0 = M0[:3, 3] + M0[:3, :3] @ kn2
    PSI0 = float(rows[0]["elbow_psi_deg"]); PSIW0 = float(psi_world(np.asarray(rows[0]["elbow_world_cm"], float) / 100, FD[0]["O"], FD[0]["T"])[0])          # (K4 both ways: in her chest's frame and as check27 reads it, about the world's up)
    # the rotation offsets (about her palm's middle, in his hand's frame) and the slides
    offs = [np.zeros(3)]
    for d in ROTS:
        for ax in np.eye(3): offs += [ax * d, -ax * d]
    dg = 0.75 * max(ROTS); offs += [np.array([sx, sy, sz]) / math.sqrt(3) * dg for sx in (1, -1) for sy in (1, -1) for sz in (1, -1)]
    DR = [Rn.from_rotvec(np.radians(o)).as_matrix() for o in offs]
    JW = float(opt("jerkwide", 0)); HG, HGROT, HGNB = float(opt("hopguard", 0)), float(opt("hoprot", 8)), float(opt("hopnb", 6)); MS = opt("midsand", "0") == "1"
    FREE = [int(x) for x in opt("free", "0:99999").split(":")]          # (free=f0:f1: frames outside keep the input path's state, hand and elbow, alone)          # (midsand=1: every step is read between the frames, and one sandwiched there is banned as a hop is)          # (hopguard=mm: a step of the path turning her hand hoprot degrees or more is read between the frames (as m23/mid27.py); past mm it's banned and the path found again)
    WIDE = float(opt("wide", 1.2)) / 100          # (arm=1: the widest slide at a frame whose current state fails, m; past 1.2 cm, also 1.8 and 2.4 and turns of 16)
    DRW = DR + [Rn.from_rotvec(np.radians(ax * d)).as_matrix() for d in ((10.0, -10.0) + ((16.0, -16.0) if WIDE > 0.0121 else ())) for ax in np.eye(3)]          # (arm=1: the wider turns at a frame whose current state fails)
    def arm_cur(i, R, t, s, E):
        """arm=1: the current state's read: (ok, mm past the limits, the read)"""
        import arm27
        fd = FD[i]; a = _W["A"].measure_hand(FR[i], R, t, s); Mh = np.eye(4); Mh[:3, :3] = R; Mh[:3, 3] = t
        b = _W["A"].measure_fore(FR[i], R, t, s, arm27.fa_matrix(fd["R_"].T @ (fd["S"] - fd["t_"]), fd["R_"].T @ (E - fd["t_"]), Mh))
        ex = max(0.0, a["deep_hers"] - 3, a["deep_his_hand"] - 3, a["cap_his_mm"] - 3, b["deep_his_wrist"] - 3, b["cap_her_mm"] - 3) + 3.0 * a["sandwich_pairs"] / max(a["sandwich_pairs"], 1) * (a["sandwich_pairs"] > 0) + 3.0 * (a["touch_arm"] == 0) + 3.0 * (a["index_on_back"] > 0.2)
        return ex <= 0.0, ex, dict(a, **b)
    cur = {"R": np.stack([np.asarray(r["her_hand_in_his_hand_bone"], float)[:3, :3] for r in rows]), "t": np.stack([np.asarray(r["her_hand_in_his_hand_bone"], float)[:3, 3] for r in rows]),
           "shape": [r["shape"] for r in rows], "E": np.stack([np.asarray(r["elbow_world_cm"], float) / 100 for r in rows])}
    log = {"opts": _a[1:], "from": opt("path"), "iterations": []}; pool = Pool(NW, initializer=_init)
    BAD = set()
    for it in range(NIT):
        t0 = time.time()
        if ARM:
            if "A" not in _W: _init()
            CA = [arm_cur(i, cur["R"][i], cur["t"][i], cur["shape"][i], cur["E"][i]) for i in range(NF)]; BAD = {i for i in range(NF) if not CA[i][0]}
            print("iteration", it, "current path's frames failing the arm read:", [FR[i] for i in sorted(BAD)], flush=True)
        WIDESET = set(BAD)
        if JW > 0:          # (jerkwide=: frames where her hand's turn rate changes by more than JW degrees a frame against either neighbour get the wide moves too)
            rate = np.r_[0.0, ang(cur["R"][1:], cur["R"][:-1])]; jk = np.abs(np.diff(rate)); JERKY = {j_ for i in range(2, NF) if jk[i - 1] > JW for j_ in (i - 1, i)}
            WIDESET |= JERKY; print("iteration", it, "frames with the turn rate jumping more than", JW, ":", [FR[i] for i in sorted(JERKY)], flush=True)
        # ---- smooth: quaternions sign-aligned, palm middles, elbows (world)
        q = Rn.from_matrix(cur["R"]).as_quat()
        for i in range(1, NF):
            if q[i] @ q[i - 1] < 0: q[i] = -q[i]
        qs = gaussian_filter1d(q, SIG, axis=0, mode="nearest"); qs /= np.linalg.norm(qs, axis=1, keepdims=True); Rs = Rn.from_quat(qs).as_matrix()
        PMc = cur["t"] + np.einsum("nij,j->ni", cur["R"], kn2); PMs = gaussian_filter1d(PMc, SIG, axis=0, mode="nearest"); Es = gaussian_filter1d(cur["E"], SIG, axis=0, mode="nearest")
        # ---- candidates and seats
        jobs, meta = [], []
        for i in range(NF):
            if not FREE[0] <= FR[i] <= FREE[1]: continue
            si = SHAPES.index(cur["shape"][i]) if cur["shape"][i] in SHAPES else 0; shp = [SHAPES[j] for j in (si - 1, si, si + 1) if 0 <= j < len(SHAPES) and SHAPES[j] in SHAPES_USE]
            # the contact's normal: his skin's gradient at her nearest point, at the smoothed hand
            ts0 = PMs[i] - Rs[i] @ kn2; Fz = _W.get("F")
            if Fz is None: _init(); Fz = _W["F"]
            a_, _ = Fz.sd(Rs[i], ts0, cur["shape"][i] if cur["shape"][i] in SHAPES else "C"); j_ = int(np.argmin(a_)); pt = Fz.fp[cur["shape"][i] if cur["shape"][i] in SHAPES else "C"][j_] @ Rs[i].T + ts0
            e = 0.002; gr = np.array([(Fz._look("his", (pt + e * ax)[None])[0] - Fz._look("his", (pt - e * ax)[None])[0]) / (2 * e) for ax in np.eye(3)]); n = gr / max(np.linalg.norm(gr), 1e-9)
            u1 = J._n(np.cross(n, [1.0, 0, 0]) if abs(n[0]) < 0.9 else np.cross(n, [0, 1.0, 0])); u2 = np.cross(n, u1)
            slides = [np.zeros(3)] + ([s_ * SLIDE * u for u in (u1, u2) for s_ in (1, -1)] if SLIDE > 0 else [])
            if i in WIDESET: slides += [s_ * k_ * u for k_ in (0.008, 0.012, 0.018, 0.024) if k_ <= WIDE + 1e-9 for u in (u1, u2) for s_ in (1, -1)]
            for D in (DRW if i in WIDESET else DR):
                R = D @ Rs[i]; dirs = [n, SH._n(-(R @ VPALM)), SH._n(PMs[i] - HMID)]
                for sl in slides:
                    t = PMs[i] + sl - R @ kn2
                    for s in shp: jobs.append((s, R, t, dirs) + ((FR[i],) if ARM else ())); meta.append((i, s, R))
        res = pool.map(_seat, jobs, chunksize=64)
        # ---- states per frame
        STS = []; diag = {}
        for i in range(NF):
            fd = FD[i]; idx = [k_ for k_, (ii, _, _) in enumerate(meta) if ii == i and res[k_] is not None and res[k_][5]]
            diag[FR[i]] = {"jobs": sum(1 for (ii, _, _) in meta if ii == i), "seated": sum(1 for k_, (ii, _, _) in enumerate(meta) if ii == i and res[k_] is not None), "ok": len(idx)}
            Rh = np.stack([meta[k_][2] for k_ in idx] + [cur["R"][i]]); th = np.stack([res[k_][0] for k_ in idx] + [cur["t"][i]]); sh = np.array([meta[k_][1] for k_ in idx] + [cur["shape"][i]])
            if ARM: ca = CA[i][2]; seats_i = [res[k_][1:5] for k_ in idx] + [(float(max(ca["deep_hers"], ca["deep_his_hand"], ca["deep_his_wrist"])), float(ca["touch"]), float(ca["index_on_back"]), int(ca["sandwich_pairs"]))]          # (the current path's state: always there, so the path never gets worse than it; arm=1: at a cost where it fails)
            else: mc = _W["C"].measure(cur["R"][i], cur["t"][i], cur["shape"][i]); seats_i = [res[k_][1:5] for k_ in idx] + [(float(mc["deepest"]), float(mc["touch"]), float(mc["index_on_back"]), int(mc["sandwich_pairs"]))]          # (the current path's state: always there, so the path never gets worse than it)
            W = th @ fd["R_"].T + fd["t_"]; Rw = fd["R_"][None] @ Rh; Ik, Mk, Lk = (np.einsum("nij,j->ni", Rw, kn[j]) + W for j in (1, 2, 3))
            S = fd["S"]; d = W - S; L = np.linalg.norm(d, axis=1); a_, b_ = fd["a"], fd["b"]; ok = (L < a_ + b_ - 1e-4) & (L > abs(a_ - b_) + 1e-4)
            u = d / L[:, None]; x = (a_ * a_ - b_ * b_ + L ** 2) / (2 * L); rho = np.sqrt(np.maximum(a_ * a_ - x * x, 0))
            v1 = SH._n(np.cross(u, Es[i] - S)); v2 = np.cross(v1, u)          # (v2: towards the smoothed elbow; the angle 0 is the nearest point to it)
            EL = np.radians(np.arange(-3 * (EWIN // 2) * 1.0, 3 * (EWIN // 2) + 0.1, 3.0)); E = (S + u * x[:, None])[:, None, :] + rho[:, None, None] * (np.cos(EL)[None, :, None] * v2[:, None, :] + np.sin(EL)[None, :, None] * v1[:, None, :])
            E[-1, len(EL) // 2] = cur["E"][i]          # (the current state's own elbow, exactly)
            n_ = len(Rh) * len(EL); rep = lambda A: np.repeat(A, len(EL), axis=0); Ef = E.reshape(-1, 3)
            okk, m, mi, cf, g, an = SH.static(fd["T"], fd["O"], fd["head"], fd["hw"], np.broadcast_to(S, (n_, 3)), Ef, rep(W), rep(Ik), rep(Mk), rep(Lk))
            okk = okk & rep(ok); diag[FR[i]].update({"reach": int(ok.sum()), "static": int(okk.sum()), "margin_best": round(float(m.max()), 2), "geom_any": int(SH.geom_ok(g, fd["hw"]).sum())})
            El = np.stack([g["fwd"], g["up"], g["right"]], 1); psi = np.degrees(np.arctan2(El[:, 2], El[:, 0]))
            if not FREE[0] <= FR[i] <= FREE[1]: okk &= np.arange(n_) == (len(Rh) - 1) * len(EL) + len(EL) // 2          # (outside free=: the current state only)
            psiw = psi_world(Ef, fd["O"], fd["T"]); okk &= (psiw <= PSIW0 + 14.0) if i > 0 else (np.abs(psiw - PSIW0) <= 1.0)
            okk &= (psi <= PSI0 + 14.0) if i > 0 else ((np.abs(psi - PSI0) <= 1.0) & (ang(rep(Rh), M0[None, :3, :3]) <= 25.0) & (np.linalg.norm(rep(th + np.einsum("nij,j->ni", Rh, kn2)) - PM0, axis=1) <= 0.034) & (np.linalg.norm(Ef - E0, axis=1) <= 0.09))
            w_ = np.flatnonzero(okk); diag[FR[i]]["states"] = int(len(w_)); pen = np.zeros(len(w_)); forer = np.zeros((len(w_), 2))
            if ARM and len(w_):          # (her forearm read per hand and elbow state; his hand far from her forearm (5.5 cm from the segment wrist to elbow) passes unread)
                cidx = (len(Rh) - 1) * len(EL) + len(EL) // 2; Wh = th[w_ // len(EL)]; Eh = (Ef[w_] - fd["t_"]) @ fd["R_"]; uu = np.linspace(0, 1, 12)
                segp = (Wh[:, None, :] + uu[None, :, None] * (Eh - Wh)[:, None, :]).reshape(-1, 3); dmin = _W["C"].th.query(segp, distance_upper_bound=0.06)[0].reshape(len(w_), -1).min(1)
                need = np.flatnonzero(dmin < 0.055); S_h = fd["R_"].T @ (S - fd["t_"])
                if len(need):
                    fr_ = pool.map(_fore, [(FR[i], Rh[w_[k_] // len(EL)], th[w_[k_] // len(EL)], sh[w_[k_] // len(EL)], S_h, Eh[k_]) for k_ in need], chunksize=16); forer[need] = np.array(fr_)
                badf = (forer[:, 0] > 3.0) | (forer[:, 1] > 3.0); iscur = w_ == cidx
                if iscur.any() and not CA[i][0]: pen[iscur] = 1e4 + 100.0 * CA[i][1]
                keep = ~badf | iscur; diag[FR[i]]["fore_read"] = int(len(need)); diag[FR[i]]["fore_fail"] = int(badf.sum()); w_, pen, forer = w_[keep], pen[keep], forer[keep]; diag[FR[i]]["states"] = int(len(w_))
            if not len(w_): STS.append(None); continue
            hi_ = w_ // len(EL); Rsel = Rh[hi_]; PMsel = th[hi_] + np.einsum("nij,j->ni", Rsel, kn2)
            S_h = fd["R_"].T @ (S - fd["t_"]); pp = np.zeros(len(w_))
            if WPALM > 0:
                for q_, w__ in enumerate(w_):
                    Mh_ = np.eye(4); Mh_[:3, :3] = Rh[w__ // len(EL)]; Mh_[:3, 3] = th[w__ // len(EL)]; pp[q_] = palms_read(S_h, fd["R_"].T @ (Ef[w__] - fd["t_"]), Mh_)[3]
            dev = (WPALM * 10.0 * (pp > 0) + WPALM * pp) + 0.1 * ang(Rsel, Rs[i][None]) ** 2 + 1.0 * (100 * np.linalg.norm(PMsel - PMs[i], axis=1)) ** 2 + 0.1 * (100 * np.linalg.norm(Ef[w_] - Es[i], axis=1)) ** 2 + pen
            STS.append({"R": Rsel, "t": th[hi_], "PM": PMsel, "shape": sh[hi_], "E": Ef[w_], "El": El[w_], "psi": psi[w_], "psiw": psiw[w_], "HF": SH.humerus_frame(fd["T"], np.broadcast_to(S, (len(w_), 3)), Ef[w_], W[hi_]),
                        "cf": cf[w_], "pp": pp, "unary": cf[w_] + dev, "mg": m[w_], "an": {k_: an[k_][w_] for k_ in ("shoulder_elevation", "shoulder_plane", "shoulder_axial", "elbow_flexion", "pronation", "wrist_flexion", "wrist_deviation")},
                        "seat": [seats_i[h] for h in hi_], "fore": forer, "pen": pen})
        empty = [FR[i] for i in range(NF) if STS[i] is None]
        if empty: print("iteration", it, "frames without a state:", empty, flush=True); print({f_: diag[f_] for f_ in empty[:12]}, flush=True); log["iterations"].append({"it": it, "empty": empty, "diag": {str(k_): v for k_, v in diag.items()}}); break
        # ---- the path
        def run_dp(bans):
            cost = STS[0]["unary"].copy(); back = []; blocked = None
            for i in range(1, NF):
                A, B = STS[i - 1], STS[i]; nb = len(B["R"]); best = np.full(nb, np.inf); arg = np.zeros(nb, int); live = np.flatnonzero(cost < LIMIT)
                for c0 in range(0, len(live), 400):
                    aa = live[c0:c0 + 400]; rot = ang(A["R"][aa][:, None], B["R"][None]); pm = np.linalg.norm(A["PM"][aa][:, None] - B["PM"][None], axis=2); de = np.linalg.norm(A["E"][aa][:, None] - B["E"][None], axis=2)
                    hu = np.degrees(np.arccos(np.clip(np.einsum("ai,bi->ab", A["HF"][aa][:, :, 1], B["HF"][:, :, 1]), -1, 1))); dr = np.linalg.norm(A["El"][aa][:, None] - B["El"][None], axis=2)
                    dp = ((B["psi"][None] - A["psi"][aa][:, None] + 180) % 360) - 180; dpw = ((B["psiw"][None] - A["psiw"][aa][:, None] + 180) % 360) - 180
                    hard = (rot > ROTMAX) | (pm > PALMMAX) | (de > ELBMAX) | (hu > SH.HUM_RATE) | (dr > SH.ELB_REL) | (dp > SH.LEAD_RATE) | (dpw > SH.LEAD_RATE)
                    tw = np.full(hard.shape, np.inf); cand = np.argwhere(~hard)
                    if len(cand): tw[cand[:, 0], cand[:, 1]] = np.abs(SH.twist(A["HF"][aa][cand[:, 0]], B["HF"][cand[:, 1]]))
                    okp = np.isfinite(tw) & (tw <= SH.AX_RATE)
                    c = cost[aa][:, None] + 0.005 * rot ** 2 + 0.2 * (100 * pm) ** 2 + 0.05 * (100 * de) ** 2 + 20.0 * np.maximum(100 * de - 8.0, 0) ** 2 + 2.0 * (A["shape"][aa][:, None] != B["shape"][None]); c = np.where(okp, c, np.inf)
                    for (sa, sb) in bans.get(i, ()):          # (hopguard=: steps that pass through his fingers between the frames, banned with their neighbours: every state within HGNB degrees of each end)
                        wa = np.flatnonzero(np.isin(aa, sa))
                        if len(wa): c[np.ix_(wa, sb)] = np.inf
                    j = np.argmin(c, axis=0); v = c[j, np.arange(nb)]; better = v < best; best[better] = v[better]; arg[better] = aa[j[better]]
                back.append(arg); cost = np.where(np.isfinite(best), best + B["unary"], LIMIT * 10)
                if not np.any(cost < LIMIT): blocked = FR[i]; break
            return cost, back, blocked
        def trace(cost, back):
            pos = [int(np.argmin(cost))]
            for i in range(NF - 1, 0, -1): pos.append(int(back[i - 1][pos[-1]]))
            return pos[::-1]
        def hop_read(i, pa, pb):
            """the step from frame i-1 to i between the frames (m23/mid27.py's reading): the worst of her hand's and his hand's skin depth and
            the capsules at a quarter, a half and three quarters (mm)"""
            import arm27
            A, B = STS[i - 1], STS[i]; fa_, fb_ = FD[i - 1], FD[i]; from scipy.spatial.transform import Slerp
            sl = Slerp([0, 1], Rn.from_matrix([A["R"][pa], B["R"][pb]])); w = 0.0
            Sa, Sb = fa_["R_"].T @ (fa_["S"] - fa_["t_"]), fb_["R_"].T @ (fb_["S"] - fb_["t_"]); Ea, Eb = fa_["R_"].T @ (A["E"][pa] - fa_["t_"]), fb_["R_"].T @ (B["E"][pb] - fb_["t_"])
            for al in (0.25, 0.5, 0.75):
                R = sl([al]).as_matrix()[0]; t = (1 - al) * A["PM"][pa] + al * B["PM"][pb] - R @ kn2; Mh = np.eye(4); Mh[:3, :3] = R; Mh[:3, 3] = t
                m = _W["A"].measure(FR[i - 1], R, t, str(A["shape"][pa]), arm27.fa_matrix((1 - al) * Sa + al * Sb, (1 - al) * Ea + al * Eb, Mh)); w = max(w, m["deepest"], m["capsule_mm"])
                if MS and m["sandwich_pairs"] > 0: w = np.inf
            return w
        BANS = {}; cost, back, blocked = run_dp(BANS)
        if blocked: print("iteration", it, "BLOCKED at", blocked, flush=True); log["iterations"].append({"it": it, "blocked": blocked}); break
        pos = trace(cost, back)
        if HG > 0:
            if "A" not in _W: _init()
            for tries in range(10):
                hops = []
                for i in range(1, NF):
                    if not MS and ang(STS[i - 1]["R"][pos[i - 1]], STS[i]["R"][pos[i]]) < HGROT: continue
                    w = hop_read(i, pos[i - 1], pos[i])
                    if w > HG: hops.append((i, pos[i - 1], pos[i], w))
                if not hops: break
                print("iteration", it, "hops between frames (frame, mm):", [(FR[i], round(w, 1)) for i, _, _, w in hops], flush=True)
                for i, pa, pb, _ in hops:
                    sa = np.flatnonzero(ang(STS[i - 1]["R"], STS[i - 1]["R"][pa][None]) < HGNB); sb = np.flatnonzero(ang(STS[i]["R"], STS[i]["R"][pb][None]) < HGNB)
                    BANS.setdefault(i, []).append((sa, sb))
                c2, b2, bl2 = run_dp(BANS)
                if bl2: print("iteration", it, "with the hops banned the path is blocked at", bl2, "; keeping the path with the hops", flush=True); break
                cost, back = c2, b2; pos = trace(cost, back)
            log.setdefault("hops", []).append({"it": it, "banned_blocks": {str(FR[i]): len(v) for i, v in BANS.items()}})
        cur = {"R": np.stack([STS[i]["R"][p] for i, p in enumerate(pos)]), "t": np.stack([STS[i]["t"][p] for i, p in enumerate(pos)]), "shape": [str(STS[i]["shape"][p]) for i, p in enumerate(pos)], "E": np.stack([STS[i]["E"][p] for i, p in enumerate(pos)])}
        # ---- the rows and the steps
        out = []; turn_cum = 0.0
        for i, p in enumerate(pos):
            s = STS[i]; Mh = np.eye(4); Mh[:3, :3] = s["R"][p]; Mh[:3, 3] = s["t"][p]
            row = {"frame": FR[i], "count": round((FR[i] - 1177) / 20, 2), "shape": str(s["shape"][p]), "her_hand_in_his_hand_bone": np.round(Mh, 6).tolist(), "elbow_world_cm": np.round(100 * s["E"][p], 2).tolist(),
                   "elbow_chest_cm": np.round(100 * s["El"][p], 1).tolist(), "elbow_psi_deg": round(float(s["psi"][p]), 1), "elbow_psi_world_deg": round(float(s["psiw"][p]), 1), "margin": round(float(s["mg"][p]), 2), "comfort": round(float(s["cf"][p]), 2), "past_palms_deg": round(float(s["pp"][p]), 2) if WPALM > 0 else None,
                   "angles": {k_: round(float(v[p]), 1) for k_, v in s["an"].items()}, "seat_proxy": {"deepest_mm": round(s["seat"][p][0], 2), "touch_cm2": round(s["seat"][p][1], 2), "index_on_back_cm2": round(s["seat"][p][2], 3), "sandwich_pairs": s["seat"][p][3]},
                   "arm_fore": {"deep_his_wrist_mm": round(float(s["fore"][p][0]), 2), "capsule_her_mm": round(float(s["fore"][p][1]), 2)} if ARM else None, "penalised": bool(s["pen"][p] > 0) if ARM else None}
            if i:
                pp = pos[i - 1]; A = STS[i - 1]; rel = Rn.from_matrix(s["R"][p] @ A["R"][pp].T).as_rotvec(); turn_cum += math.degrees(float(rel[1]))
                row.update({"hand_turn_deg": round(float(ang(A["R"][pp], s["R"][p])), 2), "palm_step_cm": round(float(100 * np.linalg.norm(A["PM"][pp] - s["PM"][p])), 2), "elbow_step_cm": round(float(100 * np.linalg.norm(A["E"][pp] - s["E"][p])), 2),
                            "humerus_dpf": round(float(np.degrees(np.arccos(np.clip(A["HF"][pp][:, 1] @ s["HF"][p][:, 1], -1, 1)))), 2), "twist_dpf": round(float(SH.twist(A["HF"][pp], s["HF"][p])), 2),
                            "elbow_rel_cm": round(float(100 * np.linalg.norm(A["El"][pp] - s["El"][p])), 2), "lead_dpf": round(float(s["psi"][p] - A["psi"][pp]), 2), "lead_world_dpf": round(float(((s["psiw"][p] - A["psiw"][pp] + 180) % 360) - 180), 2)})
            row["hand_turn_about_his_fingers_cum_deg"] = round(turn_cum, 1); out.append(row)
        hs = np.array([r.get("hand_turn_deg", 0) for r in out]); ps = np.array([r.get("palm_step_cm", 0) for r in out]); es = np.array([r.get("elbow_step_cm", 0) for r in out])
        st = {"it": it, "cost": float(np.min(cost)), "states_min": int(min(len(s_["R"]) for s_ in STS)), "hand_turn_max": float(hs.max()), "palm_step_max": float(ps.max()), "elbow_step_max": float(es.max()),
              "hand_turn_jerk_max": float(np.abs(np.diff(hs[1:])).max()), "palm_jerk_max": float(np.abs(np.diff(ps[1:])).max()), "elbow_jerk_max": float(np.abs(np.diff(es[1:])).max()),
              "lead_total_max": round(max(r["elbow_psi_deg"] for r in out) - out[0]["elbow_psi_deg"], 1), "turn_total": out[-1]["hand_turn_about_his_fingers_cum_deg"], "seconds": round(time.time() - t0)}
        for k_ in ("humerus_dpf", "twist_dpf", "elbow_rel_cm", "lead_dpf"): st[k_ + "_max"] = float(max(abs(r.get(k_, 0)) if k_ != "lead_dpf" else r.get(k_, -99) for r in out))
        log["iterations"].append(st); log["rows"] = out; print("iteration", it, st, flush=True)
        OUT.write_text(json.dumps(log))
    pool.close(); OUT.write_text(json.dumps(log)); print(OUT)
