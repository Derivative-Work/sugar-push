"""cam16.py (stage 6 step 16, item E, decisions 232; my own script): the insert cameras re-aimed from the candidate's joints with
scripts/m5/camera_plan.py's own method (imported, not copied; nothing tracked or live is written).
  - RIG: a rig folder laid out as renders/m3/dance (the candidate's 8 spans as <span>/joints.npz with names, the rest linked): camera_plan's
    load_rig reads it in place of the installed animatic's. Without RIG, the installed one (the check that the method gives the live cameras).
  - SNAP: the snapshot root (a copy of config/m5_cameras.json and renders/m5/cameras made beforehand): camera_plan's OUT is pointed there, so
    the whisper searches it adopts are the snapshot's copies, and with WRITE=1 save_min writes the shot's camera.npz, hidden.json and
    framing.json there, and the shot's entry in SNAP/config/m5_cameras.json is remade as write_config makes it (the path kept relative to the
    snapshot root, as the renderer reads it: CAM_ROOT / path).
  - Per shot: run_one with the shot's own spec (lens, move, side and timing unchanged), hard_ok (a failing shot is named, not repaired), the
    camera's change against the live one (position, cm; turn, degrees), and the framing of the connection: the two hands of the main couple
    that meet (hers and his nearest at the shot's middle), all 42 points projected at 1280x704 through the live camera and the new one, both
    on the candidate's joints (NEWRIG, default RIG): the hands' centre and box per key, the share of points in frame over the shot, and the
    least margin to the frame's edge.
  - KEEPLENS=1 (default): the lens is the live camera's (the method refits it by 0.2-0.4 mm on the new joints; the brief keeps the lens).
  cam16.py SHOTS=S6.4,S5.8a,S4.2 [RIG=<dir>] [SNAP=<dir>] [WRITE=0] [NEWRIG=<dir>] [OUT=<json>] [KEEPLENS=1]"""
import sys, os, json, math, time, numpy as np
from pathlib import Path
ROOT = Path("/home/antiai-aiclub/Projects/sugar-push"); sys.path.insert(0, str(ROOT / "scripts" / "m5"))
kv = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); SHOTS = kv["SHOTS"].split(","); WRITE = int(kv.get("WRITE", 0)); T0 = time.time()
import camera_plan as CP  # noqa: E402
LIVE_OUT = CP.OUT
if kv.get("RIG"): CP.RIG = Path(kv["RIG"])
if kv.get("SNAP"): CP.OUT = Path(kv["SNAP"]) / "renders" / "m5" / "cameras"; assert CP.OUT.is_dir(), CP.OUT
assert not (WRITE and not kv.get("SNAP")), "WRITE needs SNAP"
CP.init_worker(); RR = CP.RIG_CACHE["R"]
def kp_at(R_, n, f):
    a0, a = R_["kp"][n]          # (camera_plan's _sparse: (first index, array) from the rig's first frame f0)
    return np.asarray(a[int(round(f)) - R_["f0"] - a0], float)
NEW = RR
if kv.get("NEWRIG") and kv["NEWRIG"] != kv.get("RIG"):
    keep = CP.RIG; CP.RIG = Path(kv["NEWRIG"]); NEW = CP.load_rig(); CP.RIG = keep
def rotdeg(A, B):
    c = (np.trace(A[:3, :3].T @ B[:3, :3]) - 1.0) / 2.0; return math.degrees(math.acos(max(-1.0, min(1.0, c))))
def hands(sh, mats, R_):
    """the connection's 42 points through the camera mats, per camera frame"""
    her = [n for n in sh["main"] if n.startswith("follow")][0]; him = [n for n in sh["main"] if n.startswith("lead")][0]
    km = len(sh["frames"]) // 2; fm = sh["rfs"][km]; best = None
    for hs, ho in (("Left", 24), ("Right", 45)):
        for ms, mo in (("Left", 24), ("Right", 45)):
            d = np.linalg.norm(kp_at(R_, her, fm)[ho:ho + 21].mean(0) - kp_at(R_, him, fm)[mo:mo + 21].mean(0))
            if best is None or d < best[0]: best = (d, hs, ho, ms, mo)
    _, hs, ho, ms, mo = best; W, H = CP.TAKE; rows = []
    for k, rf in enumerate(sh["rfs"]):
        P_ = np.concatenate([kp_at(R_, her, rf)[ho:ho + 21], kp_at(R_, him, rf)[mo:mo + 21]])
        px, z = CP.M4.project(P_, mats[k], sh["lens"], CP.TAKE)
        inside = (px[:, 0] >= 0) & (px[:, 0] <= W) & (px[:, 1] >= 0) & (px[:, 1] <= H) & (z > 0)
        marg = float(min(px[:, 0].min(), W - px[:, 0].max(), px[:, 1].min(), H - px[:, 1].max()))
        rows.append({"frame": sh["frames"][k], "centre": [round(float(v), 1) for v in px.mean(0)], "box": [round(float(v), 1) for v in (px.max(0) - px.min(0))],
                     "in": float(inside.mean()), "margin": round(marg, 1)})
    return {"her": f"{her} {hs}", "his": f"{him} {ms}", "share_in_frame": round(float(np.mean([r["in"] for r in rows])), 3),
            "frames_not_whole": sum(r["in"] < 1.0 for r in rows), "least_margin_px": min(r["margin"] for r in rows),
            "keys": {t: rows[k] for t, k in (("first", 0), ("mid", len(rows) // 2), ("last", len(rows) - 1))}}
out = {"rig": str(CP.RIG), "snap": kv.get("SNAP"), "write": WRITE, "shots": {}}
for sid in SHOTS:
    sh = CP.run_one((sid, CP.SPECS[sid], None)); live = np.load(LIVE_OUT / sid / "camera.npz"); LM = live["matrix_world"]
    same_len = len(LM) == len(sh["mats"]); fit_lens = sh["lens"]
    if int(kv.get("KEEPLENS", 1)): sh["lens"] = float(live["lens"])
    o = {"hard_ok": bool(CP.hard_ok(sh)), "lens": sh["lens"], "frames": sh["shot_frames"], "ltx_window": [sh["frames"][0], sh["frames"][-1]],
         "main": list(sh["main"]), "hidden": sh["hidden"], "live_lens": float(live["lens"]), "fitted_lens": fit_lens, "same_length_as_live": same_len}
    if same_len:
        o["moved_cm_max"] = round(float(100 * np.abs(sh["mats"][:, :3, 3] - LM[:, :3, 3]).max()), 2)
        o["turned_deg_max"] = round(max(rotdeg(a, b) for a, b in zip(sh["mats"], LM)), 2)
        o["framing_live_camera"] = hands(sh, LM, NEW)
    o["framing_new_camera"] = hands(sh, sh["mats"], NEW); o["checks_failing"] = [k for k, v in sh["checks"].items() if isinstance(v, dict) and v.get("pass") is False]
    if WRITE:
        CP.save_min(sh); cfgp = Path(kv["SNAP"]) / "config" / "m5_cameras.json"; cfg = json.loads(cfgp.read_text()); e = cfg["shots"][sid]
        sp = {k: v for k, v in sh["spec"].items() if not k.startswith("_") and k not in ("why",)}
        for k in ("_phi_searched", "_side_along_slot", "_end_x_sign", "_dist_spec", "_lens_spec", "_spec_phi_dist_lens", "_cleared_crowd"):
            if k in sh["spec"]: sp[k[1:]] = sh["spec"][k]
        cam = sh["mats"][:, :3, 3]
        e.update({"frames": sh["shot_frames"], "ltx_window": [sh["frames"][0], sh["frames"][-1]], "lens_mm": sh["lens"],
                  "height_m": round(float(cam[:, 2].mean()), 2),
                  "distance_m": round(float(np.mean([np.linalg.norm(cam[k] - CP.head_c(sh["P"][sh["main"][0]][k])) for k in range(len(cam))])), 2),
                  "camera": sp, "main_couple": list(sh["main"]), "path": f"renders/m5/cameras/{sid}/camera.npz", "hidden": sh["hidden"],
                  "camera_first": [round(float(v), 3) for v in cam[0]], "camera_last": [round(float(v), 3) for v in cam[-1]], "checks": sh["checks"],
                  "crowd_cleared_for_crew": sh["spec"].get("_cleared_crowd"),
                  "_cam16": f"re-aimed from {CP.RIG} by scratch/m3_dance/r42/s16/cam16.py at {time.strftime('%Y-%m-%d %H:%M:%S')}"})
        cfgp.write_text(json.dumps(cfg, indent=1, default=str)); o["written"] = str(CP.OUT / sid)
    out["shots"][sid] = o
    print("CAM16", sid, json.dumps({k: v for k, v in o.items() if k not in ("framing_live_camera", "framing_new_camera")})[:600], flush=True)
    for t in ("framing_live_camera", "framing_new_camera"):
        if t in o: print("CAM16  ", t, json.dumps(o[t])[:700], flush=True)
if kv.get("OUT"): Path(kv["OUT"]).write_text(json.dumps(out, indent=1, default=str))
print("CAM16 done", f"{time.time() - T0:.0f} s", flush=True)
