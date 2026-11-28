"""M4 look test, the Blender side (config/m4_look.json): one shot in the ballroom with the accepted dance, through the
shot camera scripts/m4_camera.py computed (renders/m4/shots/<shot>/camera.npz, keyed here matrix for matrix).

- setup: the hall for the shot's year (blender/ballroom.py build(), state "lit", its scale people off: they include
  fig 44 and fig 17, Lead 2 and the Follow), the dancers solved from the accepted span's start to past the window
  (blender/dance.py add_dancers(), the cached footwork, so the window's poses are round 23's; checked against
  joints.npz and printed), the camera, the hidden dancers (renders/m4/shots/<shot>/hidden.json) left out.
- final: route (a), the Blender final look: the ballroom's look (config/ballroom.json look: AgX Base Contrast, the
  year's exposure, bloom), Eevee, motion blur, depth of field focused on the favoured dancer's head per frame.
  -> renders/m4/shots/<shot>/final/<frame>.png
- depth: route (b)'s guide, the rig's mist encoding (blender/dance.py depth_setup: 1 - mist^0.6, near bright) with
  the hall in it, haze off. -> guides/depth/<frame>.png
- mask: the Follow's visible silhouette (everything else a holdout, transparent film): alpha is her coverage, for the
  dial's attention mask. -> guides/mask/<frame>.png (RGBA)
- skin: the skin check's ID render (part G, decisions 66; blender/m4_crowd_take.py render_skin) every 4th frame
  -> skin/<frame>.png, skin.json; its report is blender_skin.json.
--dry: setup only, no render: prints the frame range, the hidden dancers, the deviation of the solved joints from
joints.npz over the window, the camera's first matrix against camera.npz, and the scene's size. --save writes the
set-up scene (renders/m4/shots/<shot>/_setup.blend, git-ignored).
Usage: blender -b --factory-startup --python blender/m4_shots.py -- --shot S2.2 --what final,depth,mask[,skin]
       [--frames 521-560] [--samples 64] [--dry] [--save]
"""
import argparse
import json
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import ballroom as BR  # noqa: E402
import dance as D  # noqa: E402

CFG = json.loads((ROOT / "config" / "m4_look.json").read_text())


def bar_arg(v):
    return str(v) if isinstance(v, str) else int(v)


def setup(sid, dry=False):
    S = CFG["shots"][sid]
    sd = ROOT / CFG["out"] / "shots" / sid
    cam_npz = np.load(sd / "camera.npz")
    hidden = json.loads((sd / "hidden.json").read_text())["hidden"]
    t0 = time.time()
    info_b = BR.build(year=S["year"], state="lit", into_current=False, people=False)
    t1 = time.time()
    info = D.add_dancers(span=(bar_arg(S["bars"][0]), bar_arg(S["bars"][1])), lanes=None, into_current=True,
                         checks=False, contacts=True)
    t2 = time.time()
    sc = bpy.context.scene
    sc.render.fps = CFG["fps"]
    a, b = S["window"]
    if not (info["frames"][0] <= a and b <= info["frames"][1]):
        raise SystemExit(f"{sid}: the solve covers {info['frames']}, not the window {a}-{b}")
    sc.frame_start, sc.frame_end = a, b
    # the shot camera, keyed per frame from camera.npz
    cd = bpy.data.cameras.new("cam_m4_" + sid)
    cd.lens = float(cam_npz["lens"])
    cd.sensor_width = float(cam_npz["sensor_width"])
    cd.sensor_fit = "AUTO"
    cd.clip_start, cd.clip_end = 0.05, 400.0
    cam = bpy.data.objects.new("cam_m4_" + sid, cd)
    sc.collection.objects.link(cam)
    for f, M in zip(cam_npz["frames"], cam_npz["matrix_world"]):
        cam.matrix_world = Matrix([list(r) for r in M])
        cam.keyframe_insert("location", frame=int(f))
        cam.keyframe_insert("rotation_euler", frame=int(f))
    sc.camera = cam
    # the hidden dancers (the cleared foreground)
    for name in hidden:
        coll = bpy.data.collections[info["people"][name]["collection"]]
        coll.hide_render = True
        for o in coll.objects:
            if o.type == "MESH":
                o.hide_render = True
    # the solve against the accepted joints, over the window
    J = np.load(ROOT / CFG["dance_source"] / S["span"] / "joints.npz")
    jf = [int(x) for x in J["frames"]]
    dev = {}
    for name in S["couple"]:
        kp = info["keypoints"][name]
        solved = np.array([np.asarray(kp[f - info["frames"][0]]) for f in range(a, b + 1)])
        ref = J[f"kp_{name}"][jf.index(a):jf.index(b) + 1]
        dev[name] = round(float(np.abs(solved.reshape(ref.shape) - ref).max()), 5)
    sc.frame_set(a)
    m0 = np.array(cam.matrix_world)
    rep = {"shot": sid, "year": S["year"], "window": [a, b], "solve_frames": list(info["frames"]),
           "hidden": hidden, "build_s": round(t1 - t0, 1), "solve_s": round(t2 - t1, 1),
           "joints_max_dev_m": dev, "camera_dev_m": round(float(np.abs(m0 - cam_npz["matrix_world"][0]).max()), 6),
           "objects": len(bpy.data.objects), "lights": sum(1 for o in bpy.data.objects if o.type == "LIGHT")}
    print("M4SHOT setup", json.dumps(rep), flush=True)
    return dict(S=S, sd=sd, cam=cam, info=info, info_b=info_b, hidden=hidden, report=rep, J=J, jf=jf, cam_npz=cam_npz)


def frames_arg(st, spec):
    a, b = st["S"]["window"]
    if spec:
        a, b = (int(x) for x in spec.split("-"))
    return list(range(a, b + 1))


NO_RENDER = False   # --settings-only: every pass set up, nothing rendered (a phase 1 check of the settings code)


def render_frames(out, frames):
    sc = bpy.context.scene
    if NO_RENDER:
        print(f"M4SHOT would render {len(frames)} frames -> {out} ({sc.render.resolution_x}x{sc.render.resolution_y}, "
              f"{sc.render.engine}, {sc.eevee.taa_render_samples} samples, motion blur {sc.render.use_motion_blur}, "
              f"film transparent {sc.render.film_transparent}, {sc.render.image_settings.color_mode})", flush=True)
        return 0.0
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    sc.frame_start, sc.frame_end = frames[0], frames[-1]
    sc.render.filepath = str(out) + "/"
    bpy.ops.render.render(animation=True)
    return round(time.time() - t0, 1)


def focus_keys(st, frames):
    """Depth of field on the favoured dancer's head (the mean of nose, eyes and ears in joints.npz), per frame, from
    camera.npz's positions (no frame_set: evaluating the posed bodies per frame took seconds a frame)."""
    S, cam = st["S"], st["cam"]
    who = S["couple"][0] if S["camera"]["favour"] == "follow" else S["couple"][1]
    kp = st["J"][f"kp_{who}"]
    cf = [int(x) for x in st["cam_npz"]["frames"]]
    cd = cam.data
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = CFG["blender"]["final"]["fstop"]
    for f in frames:
        head = kp[st["jf"].index(f)][[0, 14, 15, 16, 17]].mean(0)
        loc = st["cam_npz"]["matrix_world"][cf.index(f)][:3, 3]
        cd.dof.focus_distance = float(np.linalg.norm(loc - head))
        cd.dof.keyframe_insert("focus_distance", frame=f)


def do_final(st, frames, samples):
    F = CFG["blender"]["final"]
    BR.K.render_settings(tuple(CFG["size"]), samples, BR.YEAR["exposure"])
    BR.K.bloom(**BR.CFG["look"]["bloom"])
    sc = bpy.context.scene
    sc.render.image_settings.color_mode = "RGB"
    sc.render.use_motion_blur = F["motion_blur"]
    sc.render.motion_blur_shutter = F["shutter"]
    if F["dof"]:
        focus_keys(st, frames)
    return render_frames(st["sd"] / "final", frames)


def do_depth(st, frames):
    B = CFG["blender"]["depth"]
    sc = bpy.context.scene
    haze = BR.OBJ.get("haze")
    if haze is not None and not B["haze"]:
        haze.hide_render = True
    sc.render.use_motion_blur = False
    st["cam"].data.dof.use_dof = False
    D.render_settings(tuple(CFG["size"]), B["samples"])
    D.depth_setup({"render": {"depth_near": B["near"], "depth_far": B["far"]}})
    dt = render_frames(st["sd"] / "guides" / "depth", frames)
    D.depth_clear()
    if haze is not None:
        haze.hide_render = False
    return dt


def do_mask(st, frames):
    """The Follow's visible silhouette: every other mesh a holdout, film transparent, flat shading; alpha = her."""
    sc = bpy.context.scene
    fol = st["S"]["couple"][0]
    keep = {o.name for o in bpy.data.collections[st["info"]["people"][fol]["collection"]].all_objects}
    for o in bpy.data.objects:
        if o.type in ("MESH", "META") and o.name not in keep:     # META: the staged fused hands (m4_stage.py)
            o.is_holdout = True
    haze = BR.OBJ.get("haze")
    if haze is not None:
        haze.hide_render = True
    sc.compositing_node_group = None
    sc.render.use_motion_blur = False
    st["cam"].data.dof.use_dof = False
    D.render_settings(tuple(CFG["size"]), 4)
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    dt = render_frames(st["sd"] / "guides" / "mask", frames)
    for o in bpy.data.objects:
        o.is_holdout = False
    sc.render.film_transparent = False
    return dt


def do_skin(st, frames):
    """Part G (decisions 66): the skin check's ID render (blender/m4_crowd_take.py render_skin, decisions 50) of this
    shot from its own camera, every 4th frame of the window: each person's visible skin as a flat colour coding them,
    everything else black and still in front -> <sd>/skin/<frame>.png, skin.json (each code's person by the floor's
    dancer names, their bones' box, head and forearms per frame). Run last: it swaps every material."""
    import m4_crowd_take as MCT
    body = {n: d_.rig for n, d_ in st["info"]["floor"].dancers.items()}
    if NO_RENDER:
        print(f"M4SHOT would render the skin IDs of {len(body)} dancers at {len(frames[::4])} frames", flush=True)
        return 0.0
    t0 = time.time()
    rep = MCT.render_skin(bpy.context.scene, st["cam"], frames, body, od=st["sd"] / "skin")
    print("M4SHOT skin", json.dumps(rep), flush=True)
    return round(time.time() - t0, 1)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--shot", required=True)
    ap.add_argument("--what", default="final,depth,mask")
    ap.add_argument("--frames", default="", help="a-b, inside the window (default: the whole window)")
    ap.add_argument("--samples", type=int, default=CFG["blender"]["final"]["samples"])
    ap.add_argument("--dry", action="store_true", help="set up and check only, no render")
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--settings-only", action="store_true", help="run every pass's settings, render nothing")
    a = ap.parse_args(argv)
    global NO_RENDER
    NO_RENDER = a.settings_only
    st = setup(a.shot, a.dry)
    if a.save:
        bpy.ops.wm.save_as_mainfile(filepath=str(st["sd"] / "_setup.blend"), copy=True, compress=True)
    T = dict(st["report"])
    if not a.dry:
        fr = frames_arg(st, a.frames)
        what = a.what.split(",")
        # the depth and mask passes first: the final look's compositor and DOF keys don't touch them
        for k, fn in (("depth", lambda: do_depth(st, fr)), ("mask", lambda: do_mask(st, fr)),
                      ("final", lambda: do_final(st, fr, a.samples)), ("skin", lambda: do_skin(st, fr))):
            if k in what:
                t = time.time()
                T[f"{k}_s"] = fn()
                print(f"M4SHOT {k}: {time.time() - t:.1f} s", flush=True)
        T["frames"] = [fr[0], fr[-1]]
    # a skin-only run (part G) keeps the passes' own report (blender_all.json) as it is
    tag = "dry" if a.dry else "settings" if a.settings_only else "skin" if a.what == "skin" else (a.frames or "all")
    (st["sd"] / f"blender_{tag}.json").write_text(json.dumps(T, indent=1))
    print("M4SHOT done", json.dumps(T), flush=True)


if __name__ == "__main__":
    main()
