"""Round 27, phase D, step 2: D27's rows for the rig and the per-frame check. From the solve's rows (spline27) and the count-keyed hand
(keys27's chain: her hand per frame as the rig will play it, the keys' own matrices), on QH8a6 at 60 with his hand as played (turn 0):
  - the elbowout21-format turn rows (as d26b writes them: elbow, wrist and her shoulder in his hand's frame, the rig's twist-zero frame,
    joints.py's injury reasons, margin and angles, the rig's wrist reading (wrist17: flex, deviation, twist, past the palms and the gate),
    out), m20/arm_paths/elbowout21_lead2__follow3_60_<tag>_turn.json, for export21b (the forearm fields);
  - his turn's path (0 at every frame, her seats the solve's keys), m23/histurn27_<tag>_60_path.json, for exitexport23;
  - the check (m23/check27_<tag>_rows.json): per frame joints.py's margin and its limit, the shoulder model's (S1 + the reach cone S2),
    her elbow's place (S4: right of her sternum's plane, the need beside her head, from her head and the segments), K1-K4 per step and
    K4's total from the first frame, her hand's steps against his, and the worst of each with where.
  - her keypoints on QH8a6's body with her right arm from the solve (m23/kp27_<tag>_QH8a6.npz), for armlead27 and check27.
  .venv/bin/python scratch/m3_dance/grip2/m23/export27.py rows=<m23/spline27_x.json> chain=<m20/palm_hs27/..holdon.json> tag=D27"""
import os as _os; _os.environ.setdefault("OMP_NUM_THREADS", "2")
import sys, json, math
from pathlib import Path
import numpy as np
M23 = Path(__file__).resolve().parent; M20 = M23.parent / "m20"; ROOT = M23.parents[3]
for p_ in (str(M20), str(M23), str(ROOT / "scripts/m5")): sys.path.insert(0, p_)
import joints as JJ, shoulder27 as SH, gridsum20 as GS
from jointfree23 import JF
from refine27 import palms_read, ang
from spline27 import frames_setup, state, step, LIM
_a = list(sys.argv); opt = lambda k, d=None: next((x.split("=", 1)[1] for x in _a if x.startswith(k + "=")), d)
TAG = opt("tag"); assert TAG and TAG.startswith("D27")
EOT = M20 / "arm_paths" / f"elbowout21_lead2__follow3_60_{TAG}_turn.json"; HTP = M23 / f"histurn27_{TAG}_60_path.json"; CHK = M23 / f"check27_{TAG}_rows.json"
assert EOT.parent == M20 / "arm_paths" and HTP.parent == M23 == CHK.parent
def margin(m):
    """d26b's: the least headroom (degrees) to any of joints.py's injury limits and loaded combinations, and which"""
    lim = JJ.limits_at(m, "her"); e, p, a = m["shoulder_elevation"], m["shoulder_plane"], m["shoulder_axial"]
    se_ = math.sin(math.radians(e)); dx, dz = se_ * math.sin(math.radians(p)), se_ * math.cos(math.radians(p)); behind = math.degrees(math.asin(max(0.0, min(1.0, -dx)))); across = math.degrees(math.asin(max(0.0, min(1.0, -dz))))
    wf, wd = m["wrist_flexion"], m["wrist_deviation"]; WI = JJ.LIM["wrist_injury"]
    it = {"elevation": lim["elevation"] - e, "arm behind the body": lim["behind"] - behind, "arm across the body": lim["across"] - across, "internal rotation": lim["internal"] - max(a, 0.0),
          "external rotation": lim["external"] - max(-a, 0.0), "elbow flexion": lim["flexion"] - max(m["elbow_flexion"], 0.0), "elbow hyperextension": lim["hyper"] - m["elbow_hyperextension"],
          "pronation": lim["pron"] - max(m["pronation"], 0.0), "supination": lim["sup"] - max(-m["pronation"], 0.0), "wrist flexion": WI["flex"] - max(wf, 0.0), "wrist extension": WI["ext"] - max(-wf, 0.0),
          "radial deviation": WI["rad"] - max(wd, 0.0), "ulnar deviation": WI["uln"] - max(-wd, 0.0), "high elevation with internal rotation": max(120.0 - e, 50.0 - a),
          "external rotation with the arm out and back": max(75.0 + a, 60.0 - e, e - 120.0, 10.0 - behind), "arm behind raised with internal rotation": max(25.0 - behind, 60.0 - e, 40.0 - a)}
    k = min(it, key=it.get); return float(it[k]), k
if __name__ == "__main__":
    P = json.loads((ROOT / opt("rows")).read_text()); rows = P["rows"]; CH = json.loads((ROOT / opt("chain")).read_text()); ST0 = json.loads((ROOT / CH["from"]).read_text())
    KM = {round(float(k["count"]), 2): np.asarray(k["her_hand_in_his_hand_bone"], float) for k in CH["keys"]}; KM[round(rows[0]["count"], 2)] = np.asarray(ST0["her_hand_in_his_hand_bone"], float)
    KS = {round(float(k["count"]), 2): k["seat"] for k in CH["keys"]}
    FR = [r["frame"] for r in rows]; FD, kn = frames_setup(FR); Q = GS.qrows("QH8a6")["lead2/follow3 at 60"]; QR = {r["frame"]: r for r in Q["rows"]}
    out, chk, sts, prevE, hp = [], [], [], None, []; KPN = M23 / f"kp27_{TAG}_QH8a6.npz"; assert KPN.parent == M23
    Z0 = np.load(ROOT / "scratch/m3_dance/r42/rx/QH8a6r/joints.npz", allow_pickle=True); ZZ = {k: np.array(Z0[k]) for k in Z0.files}; FZ = [int(x) for x in ZZ["frames"]]; KPF = np.asarray(ZZ["kp_follow3"], float).copy()
    for i, r in enumerate(rows):
        f = r["frame"]; c = round(r["count"], 2); fd = FD[i]; q = QR[f]; M = KM[c]; R_, t_, T = fd["R_"], fd["t_"], fd["T"]; S_w = fd["S"]; S_h = np.asarray(q["her_shoulder_in_his_hand"], float)
        E = np.asarray(r["elbow_world_cm"], float) / 100.0; E_h = R_.T @ (E - t_); Wr = R_ @ M[:3, 3] + t_
        la, lb = np.linalg.norm(E_h - S_h), np.linalg.norm(M[:3, 3] - E_h); assert abs(la - float(q["upper_arm_m"])) < 2e-4 and abs(lb - float(q["forearm_m"])) < 2e-4, (f, la, lb)
        I_, Mi_, L_ = (R_ @ (M[:3, :3] @ kn[j] + M[:3, 3]) + t_ for j in (1, 2, 3)); m = JJ.arm_frame("Right", T, S_w, E, Wr, I_, Mi_, L_); inj = JJ.tiers(m, "her")["injury"]; mg, mk = margin(m)
        j_ = FZ.index(f); KPF[j_, 3] = E; KPF[j_, 4] = Wr; KPF[j_, 45] = Wr; KPF[j_, 50] = I_; KPF[j_, 54] = Mi_; KPF[j_, 62] = L_
        fl, dv, tw, pp, pg = palms_read(S_h, E_h, M); u = (Wr - S_w) / np.linalg.norm(Wr - S_w); d = (E - S_w) - u * ((E - S_w) @ u); o = float(d @ T[:, 2]) * 100.0
        st = None if prevE is None else round(float(100 * np.linalg.norm(E - prevE)), 2); prevE = E
        out.append({"frame": f, "count": c, "part": "hold-on", "turn_body_deg": q.get("turn_body_deg"), "seat": KS.get(c, "start"), "his_turn_deg": 0.0, "his_turn_base_deg": 0.0, "his_turn_in_plane_deg": 0.0,
                    "elbow_in_his_hand": np.round(E_h, 5).tolist(), "wrist_in_his_hand": np.round(M[:3, 3], 5).tolist(), "elbow_world_cm": np.round(100 * E, 2).tolist(), "elbow_world_step_cm": st,
                    "her_shoulder_in_his_hand": np.round(S_h, 5).tolist(), "forearm_twist_zero_in_his_hand_3x3": q.get("forearm_twist_zero_in_his_hand_3x3"), "frame_note": None,
                    "joint_injury": inj, "joint_margin_deg": round(mg, 2), "joint_margin_of": mk, "joint_angles": {k: m[k] for k in ("shoulder_elevation", "shoulder_plane", "shoulder_axial", "elbow_flexion", "pronation", "wrist_flexion", "wrist_deviation")},
                    "his_arm_free": True, "flex": round(fl, 1), "dev": round(dv, 1), "twist": round(tw, 1), "past_palms": round(pp, 2), "past_gate": round(pg, 2), "elbow_out_cm": round(o, 2)})
        # the shoulder model on the keyed hand
        s = state(fd, kn, M[:3, :3], M[:3, 3], E); sts.append((s, M[:3, :3])); a = SH.arm_angles(T, S_w[None], E[None], Wr[None], I_[None], Mi_[None], L_[None]); mgs = SH.margins(a)[0]; g = s["geom"]
        need = (fd["hw"] + SH.HEADPAD) if g["up"] > SH.UPH else 0.0
        row = {"frame": f, "count": c, "injury": inj, "joints_margin_deg": round(mg, 2), "joints_margin_of": mk, "S1_margin_deg": round(float(mgs[:-1].min()), 2), "S1_of": SH.NAMES[int(mgs[:-1].argmin())], "S2_cone_headroom_deg": round(float(mgs[-1]), 2),
               "S4_right_cm": round(100 * g["right"], 1), "S4_need_cm": round(100 * need, 1), "S4_right_spare_cm": round(100 * (g["right"] - need), 1), "S4_up_cm": round(100 * g["up"], 1), "S4_elbow_head_cm": round(100 * g["elb_head"], 1),
               "S4_forearm_head_cm": round(100 * g["fore_head"], 1), "S4_upper_head_cm": round(100 * g["upper_head"], 1), "elbow_psi_deg": round(s["psi"], 1), "past_palms_deg": round(pp, 2), "comfort": round(s["cf"], 2), "static_ok": s["ok"]}
        if i:
            sp = step(sts[i - 1][0], s, sts[i - 1][1], M[:3, :3]); row.update({k: round(v, 2) for k, v in sp.items()}); row["steps_failing"] = [k for k, v in sp.items() if (abs(v) if k != "lead_dpf" else v) > LIM[k] + 1e-9]
        row["K4_lead_total_deg"] = round(s["psi"] - sts[0][0]["psi"], 1); chk.append(row)
        hp.append({"frame": f, "count": c, "his_hand_turn_deg": 0.0, "his_hand_in_plane_turn_deg": 0.0, "her_seat": KS.get(c, "start"), "psi": 0.0})
    summ = {"injury_frames": [r["frame"] for r in out if r["joint_injury"]], "out_cm": [min(r["elbow_out_cm"] for r in out), max(r["elbow_out_cm"] for r in out)], "past_palms_max": max(r["past_palms"] for r in out), "margin_min": min(r["joint_margin_deg"] for r in out)}
    EOT.write_text(json.dumps({"couple@beat": "lead2__follow3@60", "chain": None, "holdon": opt("chain"), "rows_file": "scratch/m3_dance/r42/out/reach_QH8a6.json", "source_round27": opt("rows"), "summary": summ, "rows": out}))
    HTP.write_text(json.dumps({"_doc": f"Round 27: {TAG}'s his-turn path: his hand as played (turn 0) at every frame 1232-1320; her seats the solve's keys (m23/keys27). No rows after 1320: the exit and hand-off are the next round's.", "release_count": 99.0, "apart_frames_to_hook": 0, "path": hp}))
    def worst(k, lo=True):
        v = [(r[k], r["frame"]) for r in chk if r.get(k) is not None]; x = min(v) if lo else max(v, key=lambda t: abs(t[0])); return {"value": x[0], "frame": x[1], "count": round((x[1] - 1177) / 20, 2)}
    W_ = {"joints_margin_deg": worst("joints_margin_deg"), "S1_margin_deg": worst("S1_margin_deg"), "S2_cone_headroom_deg": worst("S2_cone_headroom_deg"), "S4_right_spare_cm": worst("S4_right_spare_cm"), "S4_elbow_head_cm": worst("S4_elbow_head_cm"),
          "S4_forearm_head_cm": worst("S4_forearm_head_cm"), "S4_upper_head_cm": worst("S4_upper_head_cm"), "past_palms_deg": worst("past_palms_deg", False)}
    for k in ("hand_turn_deg", "palm_step_cm", "elbow_step_cm", "humerus_dpf", "twist_dpf", "elbow_rel_cm"): W_[k] = worst(k, False)
    W_["lead_dpf"] = max(({"value": r["lead_dpf"], "frame": r["frame"], "count": r["count"]} for r in chk if "lead_dpf" in r), key=lambda d_: d_["value"]); W_["K4_lead_total_deg"] = max(({"value": r["K4_lead_total_deg"], "frame": r["frame"], "count": r["count"]} for r in chk), key=lambda d_: d_["value"])
    fails = {"injury": summ["injury_frames"], "static": [r["frame"] for r in chk if not r["static_ok"]], "steps": [(r["frame"], r["steps_failing"]) for r in chk if r.get("steps_failing")], "K4_total": [r["frame"] for r in chk if r["K4_lead_total_deg"] > SH.LEAD_MAX]}
    ZZ["kp_follow3"] = KPF; ZZ["note"] = np.array(f"Round 27: {TAG} on QH8a6's bake (rx/QH8a6r/joints.npz, read only): her right elbow (3), wrist (4, 45) and index, middle and little knuckles (50, 54, 62) replaced by the solve's at {FR[0]}-{FR[-1]}; her other finger points not. Not a rig bake: for the measures (armlead27, check27).")
    np.savez_compressed(KPN, **ZZ); print(KPN)
    CHK.write_text(json.dumps({"rows_from": opt("rows"), "chain": opt("chain"), "worst": W_, "fails": fails, "rows": chk})); print(EOT); print(HTP); print(CHK); print(json.dumps(summ)); print(json.dumps(fails)); print(json.dumps(W_))
