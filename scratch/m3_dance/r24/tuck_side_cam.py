"""Round 24's review renders of every tuck turn in one span, from one code tree, solved as scripts/m3_dance.sh solves it
(the whole span, checks and contacts on, so the joints are the pipeline's: checked against <ref joints.npz> if given).
blender -b --factory-startup --python tuck_side_cam.py -- <code_root> <tag> <span> <out_root> [ref_joints.npz]
- vid: each tuck turn from the side camera as the pipeline's (config cameras.side: 3.6 m from the couple's lane on the -Y
  side, 0.45 m up, aimed at 0.95 m over the lane, 24 mm, tracking the couple's middle along X smoothed over 1.2 s; anyone
  between it and that lane hidden, as clear_foreground), every frame from count 2.5 to 6.75, at the preview size and
  samples: <out_root>/<tag>/vid/<span>_<b0>_<follow>/<frame>.png, with frames.json (frames, counts, lead, follow, hidden);
- stills (STILLS_ONLY=1: the stills alone), the couple alone, for the main couple's tuck turns and those where an arm went into an arm in round 23: "legs" (low at the side,
  2.0 m across the slot from her pelvis, 0.5 m up, at her knees' height, 32 mm) and "arms" (2.4 m across the slot from the
  couple's middle at 1.35 m, 35 mm), counts 4 to 6.25 by eighths: <out_root>/<tag>/still/<span>_<b0>_<follow>/<view>_<c>.png"""
import json, math, sys, time
from pathlib import Path
import bpy
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:]
code, tag, spn, out_root = argv[0], argv[1], argv[2], Path(argv[3])
ref = argv[4] if len(argv) > 4 else None
sys.path.insert(0, str(Path(code) / "blender"))
import dance
import dance_steps as DS
import numpy as np
STILL_TUCKS = {("verse1", 48, "follow6"), ("rotation1", 60, "follow1")}   # round 23's arm contacts (Lead 6, Lead 0)
t0 = time.time()
cfg = dance.cfg_load()
world = DS.load_json("config/world.json")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 30
dance.stage(world)
span = cfg["spans"].get(spn)
info = dance.add_dancers(span=tuple(span), lanes=None, into_current=True, checks=True, contacts=True)
fl = info["floor"]; P = fl.plan; g = fl.grid; K = fl.kp; fr = list(fl.frames)
print(f"TUCKCAM solved {spn} in {time.time() - t0:.0f} s", flush=True)
if ref:
    z = np.load(ref)
    dmax = max(float(np.abs(z[f"kp_{n}"] - K[n]).max()) for n in K)
    print(f"TUCKCAM joints against {ref}: max difference {dmax:.2e} m", flush=True)
S = cfg["cameras"]["side"]
lanes = world["class_line"]["lane_y"]
R = cfg["render"]
pel = lambda n, i: (K[n][i, 8] + K[n][i, 11]) / 2
beats = np.array([g.beat_at(f / fl.fps) for f in fr])
cam = dance.make_camera("cam_tuck", S["lens"])
sc.camera = cam
tucks = []
for name, tr in P.tracks.items():
    if tr.role != "follow":
        continue
    for b0, nm, n in tr.patterns:
        if nm != "TUCK":
            continue
        c = beats - b0 + 1
        if c.min() > 2.5 or c.max() < 6.75:
            continue
        i3 = int(np.argmin(np.abs(c - 3.0)))
        ld = P.partner_at(name, fr[i3] / fl.fps)
        tucks.append((b0, name, ld))
main = P.main_follow
for b0, fo, ld in sorted(tucks):
    c = beats - b0 + 1
    idx = [i for i in range(len(fr)) if 2.5 - 1e-6 <= c[i] <= 6.75 + 1e-6]
    # the couple's lane and middle, the camera's track along X smoothed as the pipeline's (over the window and a second
    # either side)
    wide = [i for i in range(len(fr)) if 1.0 <= c[i] <= 8.25]
    ys = np.array([(pel(ld, i)[1] + pel(fo, i)[1]) / 2 for i in wide])
    lane_y = min(lanes, key=lambda y: abs(y - float(np.median(ys))))
    xs = np.array([(pel(ld, i)[0] + pel(fo, i)[0]) / 2 for i in wide])
    xs = dance.smooth_track(list(xs), fl.fps, S["track_smooth_s"])
    xmap = {wide[k]: float(xs[k]) for k in range(len(wide))}
    cam_y = lane_y - S["dist"]
    hidden = []
    for nm_, d in fl.dancers.items():
        if nm_ in (ld, fo):
            continue
        for i in idx[::3]:
            p = d.track.pelvis(fr[i] / fl.fps)
            if cam_y - 0.5 < p[1] < lane_y - 0.9 and abs(p[0] - xmap[i]) < 2.5:
                hidden.append(nm_)
                break
    import os as _os
    stills_only = _os.environ.get("STILLS_ONLY") == "1"
    if stills_only and not (fo == main or (spn, b0, fo) in STILL_TUCKS):
        continue
    dance.set_hidden(fl, hidden)
    cam.animation_data_clear()
    cam.data.lens = S["lens"]
    for i in idx:
        cam.location = (xmap[i], cam_y, S["z"])
        cam.rotation_euler = dance.look_rot(cam.location, (xmap[i], lane_y, S["aim_z"]))
        cam.keyframe_insert("location", frame=fr[i]); cam.keyframe_insert("rotation_euler", frame=fr[i])
    od = out_root / tag / "vid" / f"{spn}_{b0}_{fo}"
    od.mkdir(parents=True, exist_ok=True)
    dance.render_settings(tuple(R["preview_size"]), R["preview_samples"])
    sc.frame_start, sc.frame_end = fr[idx[0]], fr[idx[-1]]
    sc.render.filepath = str(od) + "/"
    t1 = time.time()
    if not stills_only:
        bpy.ops.render.render(animation=True)
    (od / "frames.json").write_text(json.dumps({"frames": [fr[i] for i in idx], "counts": [round(float(c[i]), 3) for i in idx],
                                                "lead": ld, "follow": fo, "label_lead": fl.label(ld), "label_follow": fl.label(fo),
                                                "main": fo == main, "hidden": hidden, "lane_y": lane_y}))
    print(f"TUCKCAM {tag} {spn} {b0} {ld}/{fo}: {len(idx)} frames in {time.time() - t1:.0f} s, hidden {hidden}", flush=True)
    if fo == main or (spn, b0, fo) in STILL_TUCKS:
        cam.animation_data_clear()
        # (the stills show the couple alone: the lanes either side are 2.4 m away and the close cameras stand among them)
        dance.set_hidden(fl, [n for n in fl.dancers if n not in (ld, fo)])
        sd = out_root / tag / "still" / f"{spn}_{b0}_{fo}"
        sd.mkdir(parents=True, exist_ok=True)
        dance.render_settings((480, 400), 8)
        for cc in np.arange(4.0, 6.25 + 1e-6, 0.125):
            i = int(np.argmin(np.abs(c - cc)))
            sc.frame_set(fr[i])
            pf_ = pel(fo, i); ctr = (pel(ld, i) + pf_) / 2
            for view in ("legs", "arms"):
                if view == "legs":
                    loc = Vector((pf_[0], lane_y - 2.0, 0.5)); tgt = Vector((pf_[0], pf_[1], 0.45)); cam.data.lens = 32
                else:
                    loc = Vector((ctr[0], lane_y - 2.4, 1.35)); tgt = Vector((ctr[0], ctr[1], 1.35)); cam.data.lens = 35
                cam.location = loc
                cam.rotation_euler = dance.look_rot(loc, tgt)
                sc.render.filepath = str(sd / f"{view}_{cc:.3f}.png")
                bpy.ops.render.render(write_still=True)
        print(f"TUCKCAM {tag} {spn} {b0} {fo}: stills", flush=True)
print(f"TUCKCAM done {tag} {spn} in {time.time() - t0:.0f} s", flush=True)
