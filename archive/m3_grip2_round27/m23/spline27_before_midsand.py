"""Round 27, phase C, stage 5: the spline pass on a refined path (refine27). Her hand's turn (quaternions, sign-aligned), her palm's middle
and her elbow (world) are smoothed (Gaussian, sigma= frames; several tried), then each frame's hand is seated afresh to about 1 mm deep
(hk27.Fast along the contact's normal, her palm's back or away from his hand; read by hk27.Contact: touching, never sandwiched, his index
never on her back, 3 mm at most) and her elbow put on its circle nearest the smoothed elbow. Every hard rule is then checked per frame and
step: the shoulder model's static rules (joints.py + 1 degree, the reach cone, her elbow beside her head), the palms' wrist limits (no
further past than the refined state), her hand's steps against his (25
degrees, 3.4 cm), her elbow's (9 cm in the world), K1-K4 (K4 from the first frame). A frame or step that fails keeps the refined path's
state there. Of the sigmas that pass everywhere, the smoothest is kept (the least change of her hand's turn rate between frames; then the
larger sigma).
  .venv/bin/python scratch/m3_dance/grip2/m23/spline27.py tag=<tag> path=<m23/refine27_x.json> [sigmas=2.5,2,1.5,1,0.75] [workers=6] [arm=1] [rotmax=25]
      [hopguard=mm] [hoprot=6] (a step read between the frames past mm, as refine27's guard: both its frames keep the refined state)
Writes m23/spline27_<tag>.json: the rows (as refine27's) and per sigma the failures; the per-frame check on the kept rows."""
import os as _os; _os.environ.setdefault("OMP_NUM_THREADS", "2")
import sys, json, math, time
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Rn
from scipy.ndimage import gaussian_filter1d
M23 = Path(__file__).resolve().parent; M20 = M23.parent / "m20"; ROOT = M23.parents[3]
for p_ in (str(M20), str(M23), str(ROOT / "scripts/m5")): sys.path.insert(0, p_)
import joints as J, shoulder27 as SH, hk27
from refine27 import _init, _seat, _W, ang, palms_read, psi_world, ARM          # (arm=1 on the command line: contact by m23/arm27.py, as refine27's arm=1; each smoothed frame's forearm read too)
_a = list(sys.argv); opt = lambda k, d=None: next((x.split("=", 1)[1] for x in _a if x.startswith(k + "=")), d)
def frames_setup(FR, turn=0.0):
    import gridsum20 as GS
    from jointfree23 import JF
    jf = JF("QH8a6"); jf._setup("60"); kn = jf.kn["60"]; Q = GS.qrows("QH8a6")["lead2/follow3 at 60"]; QR = {r["frame"]: r for r in Q["rows"]}
    Zc = np.load(ROOT / "scratch/m3_dance/r42/rx/QH8a6r/joints.npz"); FC = [int(x) for x in Zc["frames"]]; KF, KL = np.asarray(Zc["kp_follow3"], float), np.asarray(Zc["kp_lead2"], float); FD = []
    for f in FR:
        r = QR[f]; R_, t_, T = jf.world(f); kh = KL[FC.index(f)]
        if turn: ax = J._n(kh[7] - kh[6]); Ra = J._rot(ax, turn); R_, t_ = Ra @ R_, Ra @ t_ + (kh[7] - Ra @ kh[7])
        k = KF[FC.index(f)]; _, O = J.thorax(k[2], k[5], k[1], k[8], k[11])
        FD.append({"frame": f, "R_": R_, "t_": t_, "T": T, "O": O, "head": (k[16] + k[17]) / 2, "hw": np.linalg.norm(k[16] - k[17]) / 2, "S": R_ @ np.asarray(r["her_shoulder_in_his_hand"], float) + t_,
                   "a": float(r["upper_arm_m"]), "b": float(r["forearm_m"]), "kp": k})
    return FD, kn
def state(fd, kn, R, t, E):
    """one frame's state: the static rules and what the steps need"""
    W = fd["R_"] @ t + fd["t_"]; Rw = fd["R_"] @ R; I, Mi, Li = (Rw @ kn[j] + W for j in (1, 2, 3)); S = fd["S"]
    ok, m, mi, cf, g, an = SH.static(fd["T"], fd["O"], fd["head"], fd["hw"], S[None], E[None], W[None], I[None], Mi[None], Li[None])
    El = np.array([g["fwd"][0], g["up"][0], g["right"][0]]); return {"ok": bool(ok[0]), "margin": float(m[0]), "margin_of": SH.NAMES[int(mi[0])], "cf": float(cf[0]), "El": El, "psi": math.degrees(math.atan2(El[2], El[0])), "psiw": float(psi_world(E, fd["O"], fd["T"])[0]),
            "HF": SH.humerus_frame(fd["T"], S, E, W), "E": E, "W": W, "geom": {k_: float(v[0]) for k_, v in g.items()}, "an": {k_: float(v[0]) for k_, v in an.items() if np.ndim(v)}, "PM": t + R @ (0.5 * kn[2])}
def step(A, B, R_a, R_b):
    return {"hand_turn_deg": float(ang(R_a, R_b)), "palm_step_cm": float(100 * np.linalg.norm(A["PM"] - B["PM"])), "elbow_step_cm": float(100 * np.linalg.norm(A["E"] - B["E"])),
            "humerus_dpf": float(np.degrees(np.arccos(np.clip(A["HF"][:, 1] @ B["HF"][:, 1], -1, 1)))), "twist_dpf": float(SH.twist(A["HF"], B["HF"])), "elbow_rel_cm": float(100 * np.linalg.norm(A["El"] - B["El"])),
            "lead_dpf": float(((B["psi"] - A["psi"] + 180) % 360) - 180), "lead_world_dpf": float(((B["psiw"] - A["psiw"] + 180) % 360) - 180)}
LIM = {"hand_turn_deg": 25.0, "palm_step_cm": 3.4, "elbow_step_cm": 100 * SH.ELB_WORLD, "humerus_dpf": SH.HUM_RATE, "twist_dpf": SH.AX_RATE, "elbow_rel_cm": 100 * SH.ELB_REL, "lead_dpf": SH.LEAD_RATE, "lead_world_dpf": SH.LEAD_RATE}
LIM["hand_turn_deg"] = float(opt("rotmax", LIM["hand_turn_deg"]))          # (rotmax=: as refine27's, her hand's turn a frame held below the brief's 25)
def step_fails(st):
    return [k_ for k_, v in st.items() if (abs(v) if not k_.startswith("lead") else v) > LIM[k_] + 1e-9]
def elbow_near(fd, W, Eref):
    S = fd["S"]; d = W - S; L = np.linalg.norm(d); a_, b_ = fd["a"], fd["b"]
    if not (abs(a_ - b_) + 1e-4 < L < a_ + b_ - 1e-4): return None
    u = d / L; x = (a_ * a_ - b_ * b_ + L * L) / (2 * L); rho = math.sqrt(max(a_ * a_ - x * x, 0)); w = Eref - S; w = w - u * (w @ u); w /= max(np.linalg.norm(w), 1e-12); return S + u * x + rho * w
if __name__ == "__main__":
    from multiprocessing import Pool
    TAG = opt("tag"); assert TAG; OUT = M23 / f"spline27_{TAG}.json"; assert OUT.parent == M23
    SIGS = [float(x) for x in opt("sigmas", "2.5,2,1.5,1,0.75").split(",")]; NW = int(opt("workers", 6))
    P = json.loads((ROOT / opt("path")).read_text()); rows = P["rows"]; FR = [r["frame"] for r in rows]; NF = len(FR)
    FD, kn = frames_setup(FR); kn2 = 0.5 * kn[2]; K = hk27.load(); _m = (K["her_part"] == "Hand") & (K["her_vol"] > 0.6); VPALM = SH._n(K["her_C_n"][_m].mean(0)); HMID = K["his_p"].mean(0); pool = Pool(NW, initializer=_init); _init()          # (the workers first: arm27's model uses OpenMP, which can't be forked once it runs)
    R0 = np.stack([np.asarray(r["her_hand_in_his_hand_bone"], float)[:3, :3] for r in rows]); t0_ = np.stack([np.asarray(r["her_hand_in_his_hand_bone"], float)[:3, 3] for r in rows]); E0 = np.stack([np.asarray(r["elbow_world_cm"], float) / 100 for r in rows]); SHP = [r["shape"] for r in rows]
    base = [state(FD[i], kn, R0[i], t0_[i], E0[i]) for i in range(NF)]
    def _pp(i):
        Mh_ = np.eye(4); Mh_[:3, :3] = R0[i]; Mh_[:3, 3] = t0_[i]; return palms_read(FD[i]["R_"].T @ (FD[i]["S"] - FD[i]["t_"]), FD[i]["R_"].T @ (E0[i] - FD[i]["t_"]), Mh_)[3]
    PPB = [max(0.0, _pp(i)) for i in range(NF)]
    q = Rn.from_matrix(R0).as_quat()
    for i in range(1, NF):
        if q[i] @ q[i - 1] < 0: q[i] = -q[i]
    HG, HGROT = float(opt("hopguard", 0)), float(opt("hoprot", 6))
    def hop_read(i, use, St):
        """the step from frame i-1 to i between the frames (m23/mid27.py's reading): the worst depth or capsule at a quarter, a half and three quarters (mm)"""
        import arm27
        from scipy.spatial.transform import Slerp
        Ra, Rb = use[i - 1][1], use[i][1]; PMa, PMb = use[i - 1][2] + Ra @ kn2, use[i][2] + Rb @ kn2; fa_, fb_ = FD[i - 1], FD[i]; sl = Slerp([0, 1], Rn.from_matrix([Ra, Rb])); w = 0.0
        Sa, Sb = fa_["R_"].T @ (fa_["S"] - fa_["t_"]), fb_["R_"].T @ (fb_["S"] - fb_["t_"]); Ea, Eb = fa_["R_"].T @ (St[i - 1]["E"] - fa_["t_"]), fb_["R_"].T @ (St[i]["E"] - fb_["t_"])
        for al in (0.25, 0.5, 0.75):
            R = sl([al]).as_matrix()[0]; t = (1 - al) * PMa + al * PMb - R @ kn2; Mh = np.eye(4); Mh[:3, :3] = R; Mh[:3, 3] = t
            m = _W["A"].measure(FR[i - 1], R, t, SHP[i - 1], arm27.fa_matrix((1 - al) * Sa + al * Sb, (1 - al) * Ea + al * Eb, Mh)); w = max(w, m["deepest"], m["capsule_mm"])
        return w
    PM0 = t0_ + np.einsum("nij,j->ni", R0, kn2); res = {"opts": _a[1:], "from": opt("path"), "sigmas": {}}; best = None
    for sg in SIGS:
        t1 = time.time(); qs = gaussian_filter1d(q, sg, axis=0, mode="nearest"); qs /= np.linalg.norm(qs, axis=1, keepdims=True); Rs = Rn.from_quat(qs).as_matrix(); Rs[0], Rs[-1] = R0[0], R0[-1]
        PMs = gaussian_filter1d(PM0, sg, axis=0, mode="nearest"); PMs[0], PMs[-1] = PM0[0], PM0[-1]; Es = gaussian_filter1d(E0, sg, axis=0, mode="nearest")
        jobs = []
        for i in range(NF):
            t = PMs[i] - Rs[i] @ kn2; Fz = _W["F"]; a_, _ = Fz.sd(Rs[i], t, SHP[i]); j_ = int(np.argmin(a_)); pt = Fz.fp[SHP[i]][j_] @ Rs[i].T + t; e = 0.002
            gr = np.array([(Fz._look("his", (pt + e * ax)[None])[0] - Fz._look("his", (pt - e * ax)[None])[0]) / (2 * e) for ax in np.eye(3)]); n = gr / max(np.linalg.norm(gr), 1e-9)
            jobs.append((SHP[i], Rs[i], t, [n, SH._n(-(Rs[i] @ VPALM)), SH._n(PMs[i] - HMID)]) + ((FR[i],) if ARM else ()))
        seats = pool.map(_seat, jobs)
        # per frame: the smoothed state where it seats and passes; else the refined state
        use, St, why = [], [], {}
        for i in range(NF):
            s_ = seats[i]; ok = s_ is not None and s_[5] and i not in (0,)
            if ok:
                W = FD[i]["R_"] @ s_[0] + FD[i]["t_"]; E = elbow_near(FD[i], W, Es[i]); ok = E is not None
            if ok:
                st = state(FD[i], kn, Rs[i], s_[0], E); Mh_ = np.eye(4); Mh_[:3, :3] = Rs[i]; Mh_[:3, 3] = s_[0]; S_h = FD[i]["R_"].T @ (FD[i]["S"] - FD[i]["t_"])
                pp = palms_read(S_h, FD[i]["R_"].T @ (E - FD[i]["t_"]), Mh_)[3]; ok = st["ok"] and (st["psi"] <= base[0]["psi"] + SH.LEAD_MAX) and (st["psiw"] <= base[0]["psiw"] + SH.LEAD_MAX) and pp <= PPB[i] + 1e-6          # (the palms' limits: no further past than the refined state)
                if ok and ARM:
                    import arm27; mf = _W["A"].measure_fore(FR[i], Rs[i], s_[0], SHP[i], arm27.fa_matrix(S_h, FD[i]["R_"].T @ (E - FD[i]["t_"]), Mh_)); ok = mf["deep_his_wrist"] <= 3.0 and mf["cap_her_mm"] <= 3.0
            if ok: use.append(("s", Rs[i], s_[0], s_[1:5])); St.append(st)
            else: use.append(("r", R0[i], t0_[i], None)); St.append(base[i]); why[FR[i]] = "seat" if (s_ is None or not s_[5]) else "static"
        # steps: where a step fails, fall back to the refined state on both sides, repeatedly
        for _ in range(NF):
            bad = [i for i in range(1, NF) if step_fails(step(St[i - 1], St[i], use[i - 1][1], use[i][1]))]
            if not bad: break
            changed = False
            for i in bad:
                for j in (i - 1, i):
                    if use[j][0] == "s": use[j] = ("r", R0[j], t0_[j], None); St[j] = base[j]; why[FR[j]] = "step"; changed = True
            if not changed: break
        hops = []
        if HG > 0:          # (hopguard=mm: a step turning her hand hoprot degrees or more is read between the frames (as m23/mid27.py); past mm both its frames fall back to the refined state, repeatedly)
            for _ in range(NF):
                hb = [i for i in range(1, NF) if ang(use[i - 1][1], use[i][1]) >= HGROT and hop_read(i, use, St) > HG]
                if not hb: break
                changed = False
                for i in hb:
                    for j in (i - 1, i):
                        if use[j][0] == "s": use[j] = ("r", R0[j], t0_[j], None); St[j] = base[j]; why[FR[j]] = "hop"; changed = True
                if not changed: hops = [FR[i] for i in hb]; break
        bad = [(FR[i], step_fails(step(St[i - 1], St[i], use[i - 1][1], use[i][1]))) for i in range(1, NF) if step_fails(step(St[i - 1], St[i], use[i - 1][1], use[i][1]))] + [(f_, ["hop"]) for f_ in hops]
        steps = [step(St[i - 1], St[i], use[i - 1][1], use[i][1]) for i in range(1, NF)]; ht = np.array([s["hand_turn_deg"] for s in steps])
        summ = {"smoothed_frames": sum(1 for u in use if u[0] == "s"), "kept_refined": {str(k_): v for k_, v in why.items()}, "steps_failing": bad, "hand_turn_max": round(float(ht.max()), 2), "hand_turn_jerk_max": round(float(np.abs(np.diff(ht)).max()), 2),
                "palm_step_max": round(max(s["palm_step_cm"] for s in steps), 2), "elbow_step_max": round(max(s["elbow_step_cm"] for s in steps), 2), "seconds": round(time.time() - t1)}
        res["sigmas"][str(sg)] = summ; print("sigma", sg, summ, flush=True)
        if not bad:
            score = (summ["hand_turn_jerk_max"], -sg)          # (the smoothest: the least change of her hand's turn rate from frame to frame; then the larger sigma)
            if best is None or score < best[3]: best = (sg, use, St, score)
    pool.close()
    sg, use, St, _ = best; out = []; tc = 0.0; mc_ = _W["C"]
    for i in range(NF):
        R, t = use[i][1], use[i][2]; Mh = np.eye(4); Mh[:3, :3] = R; Mh[:3, 3] = t; st = St[i]; m = mc_.measure(R, t, SHP[i])
        if ARM:
            import arm27; m = _W["A"].measure(FR[i], R, t, SHP[i], arm27.fa_matrix(FD[i]["R_"].T @ (FD[i]["S"] - FD[i]["t_"]), FD[i]["R_"].T @ (st["E"] - FD[i]["t_"]), Mh))
        row = {"frame": FR[i], "count": round((FR[i] - 1177) / 20, 2), "shape": SHP[i], "her_hand_in_his_hand_bone": np.round(Mh, 6).tolist(), "elbow_world_cm": np.round(100 * st["E"], 2).tolist(), "elbow_chest_cm": np.round(100 * st["El"], 1).tolist(),
               "elbow_psi_deg": round(st["psi"], 1), "elbow_psi_world_deg": round(st["psiw"], 1), "margin": round(st["margin"], 2), "margin_of": st["margin_of"], "comfort": round(st["cf"], 2), "elbow_geom_cm": {k_: round(100 * v, 1) for k_, v in st["geom"].items()},
               "angles": {k_: round(v, 1) for k_, v in st["an"].items()}, "from": "smoothed" if use[i][0] == "s" else "refined",
               "seat_proxy": {"deepest_mm": round(float(m["deepest"]), 2), "touch_cm2": round(float(m["touch"]), 2), "index_on_back_cm2": round(float(m["index_on_back"]), 3), "sandwich_pairs": int(m["sandwich_pairs"]), "ok": bool(m["ok"]),
                              **({"capsule_mm": round(float(m["capsule_mm"]), 2), "deep_hers_mm": round(float(m["deep_hers"]), 2), "deep_his_mm": round(float(m["deep_his"]), 2), "model": "arm27"} if ARM else {"model": "hk27"})}}
        if i:
            s = step(St[i - 1], St[i], use[i - 1][1], R); row.update({k_: round(v, 2) for k_, v in s.items()}); rel = Rn.from_matrix(R @ use[i - 1][1].T).as_rotvec(); tc += math.degrees(float(rel[1]))
        row["hand_turn_about_his_fingers_cum_deg"] = round(tc, 1); out.append(row)
    res.update({"sigma": sg, "lead_total_max": round(max(r["elbow_psi_deg"] for r in out) - out[0]["elbow_psi_deg"], 1), "rows": out}); OUT.write_text(json.dumps(res)); print("kept sigma", sg, OUT)
