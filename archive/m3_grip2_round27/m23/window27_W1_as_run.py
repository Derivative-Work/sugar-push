"""Round 27, phase C, the second solve's window: where the arm model's refinement can't leave a failing stretch (its moves are local),
re-search a window of frames over path27's whole lattice (the cached states: every seated pose and elbow the shoulder model allows) with
the arm model's rules on every state, and splice the window's best path into the refined path.
  States: her finger shape in shapes=; K4 against the input's first frame in her chest's frame and as check27 reads it (at most 14 above
  it, as refine27 holds it); her hand read by arm27.measure_hand (her hand against his hand and forearm skin and his capsule; his hand
  against hers; sandwich.py's pairs; touching; his index never on her back); per elbow arm27.measure_fore (his hand against her wrist and
  forearm skin and her forearm's capsule), unread where his hand is 5.5 cm or more from her wrist-to-elbow segment.
  The path: Viterbi from the input's state on the frame before the window to its state on the frame after, every step limit hard (her hand
  25 degrees and 3.4 cm a frame against his, her elbow 9 cm in the world, K1 10, K2 12, K3 5 cm, K4 3 a frame in both frames), costing
  comfort, the palms' limits as refine27's wpalm prices them, and the steps as refine27 does.
Writes m23/window27_<tag>.json: the input's rows with the window's replaced (her hand in his hand bone, her elbow, shape; the rest of a row
is recomputed by the next refine27 or spline27 run), the per-frame counts (states, poses read and ok, forearm reads and fails) and the
window's steps; the input's rows outside the window unchanged.
  .venv/bin/python scratch/m3_dance/grip2/m23/window27.py tag=<tag> path=<m23/refine27_x.json> f0=<frame> f1=<frame> [cache=path27_t0.pkl]
      [shapes=C] [workers=6] [wpalm=10]"""
import os as _os; _os.environ.setdefault("OMP_NUM_THREADS", "2")
import sys, json, math, time, pickle
from pathlib import Path
import numpy as np
M23 = Path(__file__).resolve().parent; M20 = M23.parent / "m20"; ROOT = M23.parents[3]
for p_ in (str(M20), str(M23), str(ROOT / "scripts/m5")): sys.path.insert(0, p_)
_a = list(sys.argv); opt = lambda k, d=None: next((x.split("=", 1)[1] for x in _a if x.startswith(k + "=")), d)
_W = {}
def _init():
    import hk27, arm27
    K = hk27.load(); _W["C"] = hk27.Contact(K, sub=2); _W["A"] = arm27.Arms(sub=2, shapes=("C", "M", "K", "H"))
def _hand(job):
    f, R, t, s = job; m = _W["A"].measure_hand(f, R, t, s)
    return (bool(m["ok_hand"]), float(max(m["deep_hers"], m["deep_his_hand"])), float(m["cap_his_mm"]), int(m["sandwich_pairs"]), int(m["touch_arm"]))
def _elbow(job):
    """one hand and elbow state: the palms' reading (past the palms' limits, degrees) and, if near, the forearm read"""
    import arm27, refine27 as RF
    f, R, t, s, S_h, E_h, near = job; Mh = np.eye(4); Mh[:3, :3] = R; Mh[:3, 3] = t; pp = float(RF.palms_read(S_h, E_h, Mh)[3])
    if not near: return (pp, 0.0, 0.0)
    m = _W["A"].measure_fore(f, R, t, s, arm27.fa_matrix(S_h, E_h, Mh)); return (pp, float(m["deep_his_wrist"]), float(m["cap_her_mm"]))
if __name__ == "__main__":
    from multiprocessing import Pool
    import shoulder27 as SH, hk27
    from spline27 import frames_setup, state
    from refine27 import psi_world, ang
    TAG = opt("tag"); assert TAG; OUT = M23 / f"window27_{TAG}.json"; assert OUT.parent == M23
    F0, F1, NW, WPALM = int(opt("f0")), int(opt("f1")), int(opt("workers", 6)), float(opt("wpalm", 10)); SHU = opt("shapes", "C").split(",")
    CACHE = M23 / "cache" / opt("cache", "path27_t0.pkl"); assert CACHE.parent == M23 / "cache"
    P = json.loads((ROOT / opt("path")).read_text()); rows = P["rows"]; RW = {r["frame"]: r for r in rows}; assert F0 - 1 in RW and F1 + 1 in RW
    FRw = list(range(F0, F1 + 1)); FD, kn = frames_setup([F0 - 1] + FRw + [F1 + 1]); FDm = {fd["frame"]: fd for fd in FD}
    kn2 = 0.5 * kn[2]; LIMIT = 1e9
    def base_state(f):
        r = RW[f]; M = np.asarray(r["her_hand_in_his_hand_bone"], float); st = state(FDm[f], kn, M[:3, :3], M[:3, 3], np.asarray(r["elbow_world_cm"], float) / 100)
        return {"R": M[None, :3, :3], "t": M[None, :3, 3], "PM": st["PM"][None], "E": st["E"][None], "El": st["El"][None], "psi": np.array([st["psi"]]), "psiw": np.array([st["psiw"]]),
                "HF": st["HF"][None], "shape": np.array([r["shape"]]), "unary": np.zeros(1)}
    r0 = rows[0]; st0 = state(frames_setup([r0["frame"]])[0][0], kn, np.asarray(r0["her_hand_in_his_hand_bone"], float)[:3, :3], np.asarray(r0["her_hand_in_his_hand_bone"], float)[:3, 3], np.asarray(r0["elbow_world_cm"], float) / 100)
    PSI0, PSIW0 = st0["psi"], st0["psiw"]; print("K4 base: first frame psi", round(PSI0, 2), "world", round(PSIW0, 2), flush=True)
    t0 = time.time(); FRc, STc, METAc = pickle.loads(CACHE.read_bytes()); print("loaded", CACHE.name, round(time.time() - t0, 1), "s", flush=True)
    pool = Pool(NW, initializer=_init); _init(); STS = [base_state(F0 - 1)]; diag = {}
    for f in FRw:
        t1 = time.time(); s = STc[FRc.index(f)]; fd = FDm[f]; d = {"lattice": int(len(s["pi"]))}
        psiw = psi_world(s["E"], fd["O"], fd["T"]); ok = np.isin(s["shape"], SHU) & (s["psi"] <= PSI0 + 14.0) & (psiw <= PSIW0 + 14.0); d["k4_shape"] = int(ok.sum())
        w_ = np.flatnonzero(ok); up, inv = np.unique(s["pi"][w_], return_inverse=True); first = np.array([w_[np.flatnonzero(inv == k_)[0]] for k_ in range(len(up))], int)
        hres = pool.map(_hand, [(f, s["R"][j], s["t"][j], str(s["shape"][j])) for j in first], chunksize=8); hok = np.array([h[0] for h in hres], bool)
        d["poses"] = int(len(up)); d["poses_ok"] = int(hok.sum()); w_ = w_[hok[inv]]
        if len(w_):
            S_h = fd["R_"].T @ (fd["S"] - fd["t_"]); Eh = (s["E"][w_] - fd["t_"]) @ fd["R_"]; Wh = s["t"][w_]; uu = np.linspace(0, 1, 12)
            segp = (Wh[:, None, :] + uu[None, :, None] * (Eh - Wh)[:, None, :]).reshape(-1, 3); dmin = _W["C"].th.query(segp, distance_upper_bound=0.06)[0].reshape(len(w_), -1).min(1); near = dmin < 0.055
            er = np.array(pool.map(_elbow, [(f, s["R"][j], s["t"][j], str(s["shape"][j]), S_h, Eh[q], bool(near[q])) for q, j in enumerate(w_)], chunksize=16)).reshape(-1, 3)
            badf = (er[:, 1] > 3.0) | (er[:, 2] > 3.0); d["fore_read"] = int(near.sum()); d["fore_fail"] = int(badf.sum()); pp = er[~badf, 0]; w_ = w_[~badf]
        else: pp = np.zeros(0)
        d["states"] = int(len(w_)); diag[f] = d; print(f, round((f - 1177) / 20, 2), d, round(time.time() - t1, 1), "s", flush=True)
        if not len(w_): print("no state at", f, flush=True); break
        STS.append({"R": s["R"][w_], "t": s["t"][w_], "PM": s["t"][w_] + np.einsum("nij,j->ni", s["R"][w_], kn2), "E": s["E"][w_], "El": s["El"][w_], "psi": s["psi"][w_], "psiw": psiw[w_], "HF": s["HF"][w_],
                    "shape": s["shape"][w_], "unary": s["cf"][w_] + WPALM * 10.0 * (pp > 0) + WPALM * pp, "pp": pp, "pi": s["pi"][w_], "cf": s["cf"][w_]})
    pool.close()
    res = {"opts": _a[1:], "window": [F0, F1], "diag": {str(k_): v for k_, v in diag.items()}}
    if len(STS) == len(FRw) + 1:
        STS.append(base_state(F1 + 1)); cost = STS[0]["unary"].copy(); back = []; blocked = None
        for i in range(1, len(STS)):
            A, B = STS[i - 1], STS[i]; nb = len(B["R"]); best = np.full(nb, np.inf); arg = np.zeros(nb, int); live = np.flatnonzero(cost < LIMIT)
            for c0 in range(0, len(live), 400):
                aa = live[c0:c0 + 400]; rot = ang(A["R"][aa][:, None], B["R"][None]); pm = np.linalg.norm(A["PM"][aa][:, None] - B["PM"][None], axis=2); de = np.linalg.norm(A["E"][aa][:, None] - B["E"][None], axis=2)
                hu = np.degrees(np.arccos(np.clip(np.einsum("ai,bi->ab", A["HF"][aa][:, :, 1], B["HF"][:, :, 1]), -1, 1))); dr = np.linalg.norm(A["El"][aa][:, None] - B["El"][None], axis=2)
                dp = ((B["psi"][None] - A["psi"][aa][:, None] + 180) % 360) - 180; dpw = ((B["psiw"][None] - A["psiw"][aa][:, None] + 180) % 360) - 180
                hard = (rot > 25.0) | (pm > 0.034) | (de > SH.ELB_WORLD) | (hu > SH.HUM_RATE) | (dr > SH.ELB_REL) | (dp > SH.LEAD_RATE) | (dpw > SH.LEAD_RATE)
                tw = np.full(hard.shape, np.inf); cand = np.argwhere(~hard)
                if len(cand): tw[cand[:, 0], cand[:, 1]] = np.abs(SH.twist(A["HF"][aa][cand[:, 0]], B["HF"][cand[:, 1]]))
                okp = np.isfinite(tw) & (tw <= SH.AX_RATE)
                c = cost[aa][:, None] + 0.005 * rot ** 2 + 0.2 * (100 * pm) ** 2 + 0.05 * (100 * de) ** 2 + 20.0 * np.maximum(100 * de - 8.0, 0) ** 2 + 0.05 * hu ** 2 + 0.03 * np.where(okp, tw, 0) ** 2 + 2.0 * (A["shape"][aa][:, None] != B["shape"][None])
                c = np.where(okp, c, np.inf); j = np.argmin(c, axis=0); v = c[j, np.arange(nb)]; better = v < best; best[better] = v[better]; arg[better] = aa[j[better]]
            cost = best + B["unary"]; back.append(arg)
            if not np.isfinite(cost).any():
                fb = ([F0 - 1] + FRw + [F1 + 1])[i]; blocked = {"frame": fb, "count": round((fb - 1177) / 20, 2), "live_before": int(len(live))}; print("BLOCKED at", blocked, flush=True); break
        if blocked is None:
            pos = [0]
            for i in range(len(STS) - 1, 0, -1): pos.append(int(back[i - 1][pos[-1]]))
            pos = pos[::-1]; out = []; steps = []
            for i, f in enumerate(FRw, start=1):
                s = STS[i]; p = pos[i]; M = np.eye(4); M[:3, :3] = s["R"][p]; M[:3, 3] = s["t"][p]; r = dict(RW[f])
                r.update({"her_hand_in_his_hand_bone": np.round(M, 6).tolist(), "elbow_world_cm": np.round(100 * s["E"][p], 2).tolist(), "shape": str(s["shape"][p]), "pose": int(s["pi"][p]),
                          "comfort": round(float(s["cf"][p]), 2), "past_palms_deg": round(float(s["pp"][p]), 2), "elbow_psi_deg": round(float(s["psi"][p]), 1), "elbow_psi_world_deg": round(float(s["psiw"][p]), 1), "from": "window27"})
                RW[f] = r
            for i in range(1, len(STS)):
                A, B = STS[i - 1], STS[i]; a, b = pos[i - 1], pos[i]
                steps.append({"frame": ([F0 - 1] + FRw + [F1 + 1])[i], "hand_turn_deg": round(float(ang(A["R"][a], B["R"][b])), 2), "palm_step_cm": round(float(100 * np.linalg.norm(A["PM"][a] - B["PM"][b])), 2),
                              "elbow_step_cm": round(float(100 * np.linalg.norm(A["E"][a] - B["E"][b])), 2), "lead_dpf": round(float(((B["psi"][b] - A["psi"][a] + 180) % 360) - 180), 2),
                              "lead_world_dpf": round(float(((B["psiw"][b] - A["psiw"][a] + 180) % 360) - 180), 2), "psi_above_first": round(float(B["psi"][b] - PSI0), 2), "psiw_above_first": round(float(B["psiw"][b] - PSIW0), 2)})
            res.update({"cost": float(cost[0]), "steps": steps, "rows": [RW[r["frame"]] for r in rows]})
            for st_ in steps: print(st_, flush=True)
        else: res["blocked"] = blocked
    OUT.write_text(json.dumps(res)); print(OUT)
