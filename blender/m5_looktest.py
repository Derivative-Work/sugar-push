"""M5 look test (the human's question: do the models draw the hand holds?), the Blender side: route (b)'s inputs for an
animatic shot, from the animatic's own scene. blender/m5_animatic.py is imported and run as it is (its render path is not
edited: its builder is mid-fix on the overlays); this module only changes, in memory, what it renders and where:

- the size 1280 x 704 (route (b)'s, config/m4_look.json size) for the animatic's 960 x 540;
- the shot's frames: the camera plan's ltx_window (camera.npz covers it; 8k+1 frames for LTX; the edit trims to the shot)
  for its frames, the time map otherwise the animatic's (chorus 1's tape: S4.2 at 0.5x from rig beat 74.0, its padding
  carrying its own play on);
- the output: renders/m5/looktest/<shot>/ (frames/ the camera-real final look, the keys' source), the animatic's crowd
  poses linked read-only (renders/m5/looktest/poses -> ../animatic/poses);
- the samples (--samples, 24 by default: the keys' source at 1280 x 704).
Then, in the same scene, at each song frame's own scene time and camera (the tape's fractional rig frames as subframes):
- guides/depth/<frame>.png: route (b)'s guide, M4's encoding (blender/dance.py depth_setup: 1 - mist^0.6, near 1 m, far
  24 m, the hall in it, haze off, no blur or depth of field; config/m4_look.json blender.depth);
- skin/<frame>.png + skin/skin.json: the skin check's ID render (blender/m4_crowd_take.py render_skin's codes and boxes)
  every 4th frame from the first, and the window's last frame;
- people_ids/<frame>.png + ids.json: the whole-person ID render at the same frames (the check's room mask, the hold and
  per-person masks);
  in both, every dancer is coded by name, the class's and the crowd's (whose skin, sex, age and role the json records
  from config/m5_cast.json and config/m5_crowd_cast.json, decisions 89 K2);
- timemap.json: per song frame the scene time and the camera matrix the frame was rendered with (the hand check's camera).
Run with the animatic's rig pin, as blender/m5_animatic.py.
Usage: blender -b --factory-startup -t 6 --python blender/m5_looktest.py -- --shot S4.2 [--samples 24] [--frames a-b]
       [--skip-beauty]
"""
import argparse
import json
import math
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--shot", required=True)
ap.add_argument("--samples", type=int, default=24)
ap.add_argument("--frames", default="", help="a-b: a test range (beauty and passes)")
ap.add_argument("--skip-beauty", action="store_true", help="build the scene, render only the passes")
ap.add_argument("--max-wait-s", type=int, default=1800, help="the longest wait for another Blender on the GPU")
ap.add_argument("--round", default="", choices=["", "r2"], help="r2: the second look test (on the rig's cupped grip), into renders/m5/looktest2/")
A = ap.parse_args(argv)

import m5_animatic as M  # noqa: E402  (pins the rig as the animatic does)
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

LT = ROOT / "renders" / "m5" / ("looktest2" if A.round == "r2" else "looktest")
SIZE = (1280, 704)
M4L = json.loads((ROOT / "config" / "m4_look.json").read_text())
CAST = json.loads((ROOT / "config" / "m5_cast.json").read_text())["dancers"]
CCAST = json.loads((ROOT / "config" / "m5_crowd_cast.json").read_text())["dancers"]

# ---- the animatic, redirected in memory
LT.mkdir(parents=True, exist_ok=True)
(LT / "logs" / "pids").mkdir(parents=True, exist_ok=True)
if not (LT / "poses").exists():
    (LT / "poses").symlink_to(Path("..") / "animatic" / "poses")
M.OUT = LT
if A.round:                  # (this round's pids kept apart from the animatic's own)
    M.PID_DIR = LT / "logs" / "pids"
M.AN["size"] = list(SIZE)
C0 = M.CAMS["shots"][A.shot]
LTXW = list(C0["ltx_window"])
M.CAMS["shots"][A.shot] = dict(C0, frames=LTXW)

_gpu_wait = M.gpu_wait


def gpu_wait(log):
    """The animatic's wait for another Blender on the GPU, capped (two waiters can't hold each other forever)."""
    import threading
    res = {}
    th = threading.Thread(target=lambda: res.update(w=_gpu_wait(log)), daemon=True)
    th.start()
    th.join(A.max_wait_s)
    if th.is_alive():
        log.setdefault("gpu_waits", []).append({"at": time.strftime("%H:%M:%S"), "capped_s": A.max_wait_s})
        print(f"LOOKTEST gpu wait capped at {A.max_wait_s} s: rendering", flush=True)
        return A.max_wait_s
    return res.get("w", 0)


M.gpu_wait = gpu_wait

CAP = {"class": None, "src": {}, "ret": {}}
_add = M.D.add_dancers


def add_dancers(*a, **k):
    info = _add(*a, **k)
    CAP["class"] = info
    return info


M.D.add_dancers = add_dancers
_load_dress = M.load_dress


def load_dress():
    MCD = _load_dress()
    if not getattr(MCD, "_lt_wrapped", False):
        _src = MCD.source_rig

        def source_rig(name, *a, **k):
            c, src = _src(name, *a, **k)
            CAP["src"][name] = src
            return c, src
        MCD.source_rig = source_rig
        MCD._lt_wrapped = True
    return MCD


M.load_dress = load_dress
import m4_crowd as MCR  # noqa: E402
_radd = MCR.Retarget.add


def r_add(self, fig, src, parent, tag, *a, **k):
    c, r = _radd(self, fig, src, parent, tag, *a, **k)
    if tag.startswith("m5c_") and tag.endswith("_own"):
        CAP["ret"][tag[4:-4]] = r
    return c, r


MCR.Retarget.add = r_add

T0 = time.time()
sid = A.shot
sd = LT / sid
rep = {"shot": sid, "size": list(SIZE), "ltx_window": LTXW, "shot_frames": C0["frames"], "samples": A.samples}
a = argparse.Namespace(what="shot", shot=sid, samples=A.samples, frames=A.frames, test=False, window="", groups="0",
                       slice="slice1", shots="", out="", variant=None, provisional=False)
if A.skip_beauty:
    a.frames = f"{10**6}-{10**6 + 1}"        # no row in range: the loop renders nothing
M.do_shot(a)
rep["beauty_s"] = round(time.time() - T0, 1)
fin = sd / "final"
if not fin.exists():
    fin.symlink_to("frames")
print("LOOKTEST beauty done", rep["beauty_s"], flush=True)

# ---- the passes, at each song frame's own scene time and camera
sc = bpy.context.scene
camo = sc.camera
rows, cam, (f0, f1) = M.time_map(sid, M.CAMS["shots"][sid])
if A.frames:
    x0, x1 = (int(v) for v in A.frames.split("-"))
    rows = [r for r in rows if x0 <= r[0] <= x1]
(sd / "timemap.json").write_text(json.dumps({
    "_doc": "per song frame: the scene time (rig frame) and the camera's world matrix it was rendered with; lens and "
            "sensor width (blender/m5_looktest.py)", "lens": cam["lens"], "sensor_width": cam["sensor_width"],
    "size": list(SIZE), "rows": [[int(r[0]), float(r[1]), np.asarray(r[2]).tolist()] for r in rows]}))


def at(row):
    f, t, Mx, _ = row
    fi = int(math.floor(t))
    sc.frame_set(fi, subframe=t - fi)
    camo.matrix_world = Matrix([list(r_) for r_ in Mx])
    bpy.context.view_layer.update()
    return f


# depth
B = M4L["blender"]["depth"]
haze = None
for o in bpy.data.objects:
    if o.name == "haze":
        haze = o
hz = haze.hide_render if haze is not None else None
if haze is not None:
    haze.hide_render = True
sc.render.use_motion_blur = False
camo.data.dof.use_dof = False
M.D.render_settings(SIZE, B["samples"])
M.D.depth_setup({"render": {"depth_near": B["near"], "depth_far": B["far"]}})
dd = sd / "guides" / "depth"
dd.mkdir(parents=True, exist_ok=True)
t1 = time.time()
for r in rows:
    f = at(r)
    sc.render.filepath = str(dd / f"{f:04d}.png")
    bpy.ops.render.render(write_still=True)
M.D.depth_clear()
if haze is not None:
    haze.hide_render = hz
rep["depth_s"] = round(time.time() - t1, 1)
print("LOOKTEST depth done", rep["depth_s"], flush=True)

# the ID renders (they swap every material: last)
import bpy_extras  # noqa: E402
import m4_crowd_take as MCT  # noqa: E402
info = CAP["class"]
body = {}
if info is not None:
    body.update({n: d_.rig for n, d_ in info["floor"].dancers.items()})
for n, s_ in CAP["src"].items():
    body[n] = CAP["ret"].get(n, s_)
S = MCT.ids_setup(sc, body)
W, H = SIZE
id_frames = sorted({rows[k][0] for k in range(0, len(rows), 4)} | {rows[-1][0]})
rows_at = {r[0]: r for r in rows}


def who_desc(name):
    if name in CAST:
        c = CAST[name]
        return {"group": "class", "role": c.get("role"), "skin_cast": c.get("skin"), "fig": c.get("fig"),
                "donor": c.get("donor")}
    if name in CCAST:
        c = CCAST[name]
        return {"group": "crowd", "role": c.get("role"), "skin_cast": c.get("skin"), "sex": c.get("sex"),
                "race": c.get("race"), "years": c.get("years"), "band": c.get("band"), "fig": c.get("fig"),
                "partner": c.get("partner")}
    return {"group": "other"}


def id_pass(full, od):
    ids, mats, black = S["ids"], S["mats"], S["black"]
    for o in bpy.data.objects:
        if o.type not in ("MESH", "CURVE", "SURFACE", "META", "FONT"):
            continue
        if not o.material_slots and o.type == "MESH" and o.data.library is None:
            o.data.materials.append(black)
        if o.library is not None:
            continue
        r_ = (S["owner_all"] if full else S["owner"]).get(o.as_pointer())
        if r_ is not None and r_.name_full not in mats:
            r_ = None
        own = S["orig"].get(o.as_pointer(), [])
        for j, sl in enumerate(o.material_slots):
            m0 = own[j] if j < len(own) else sl.material
            is_skin = r_ is not None and m0 is not None and (full or MCT.SKIN_SLOT.search(m0.name.lower()) is not None)
            sl.link = "OBJECT"
            sl.material = mats[r_.name_full] if is_skin else black
    for o in bpy.data.objects:
        if o.type == "LIGHT" or o.name == "haze" or o.type == "VOLUME":
            o.hide_render = True
    if sc.world is not None:
        sc.world.color = (0, 0, 0)
        if sc.world.node_tree is not None:
            for nd in sc.world.node_tree.nodes:
                if nd.type == "BACKGROUND":
                    nd.inputs["Strength"].default_value = 0.0
    sc.compositing_node_group = None
    sc.render.use_motion_blur = False
    camo.data.dof.use_dof = False
    M.D.render_settings(SIZE, 1)
    sc.view_settings.view_transform = "Raw"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0
    sc.view_settings.gamma = 1.0
    sc.render.dither_intensity = 0.0
    sc.render.filter_size = 0.0
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.color_depth = "8"
    od.mkdir(parents=True, exist_ok=True)
    meta = {"codes": {str(i): {"rig": r_, "who": S["name_of"].get(r_, f"other:{r_}"), "rgb": MCT.skin_code(i),
                               "desc": dict(S["desc"].get(r_, {}), **who_desc(S["name_of"].get(r_, "")))}
                      for r_, i in ids.items()}, "frames": {}, "size": [W, H], "room_code": None}
    right_of = lambda: camo.matrix_world.to_3x3() @ Vector((1, 0, 0))
    for f in id_frames:
        at(rows_at[f])
        right = right_of()
        boxes = {}

        def px_of(co):
            v = bpy_extras.object_utils.world_to_camera_view(sc, camo, co)
            return (v.x * W, (1 - v.y) * H, v.z)
        for r_, i in ids.items():
            rig = S["rig_obj"][r_]
            pts = []
            for pb in rig.pose.bones:
                for co in (pb.head, pb.tail):
                    v = bpy_extras.object_utils.world_to_camera_view(sc, camo, rig.matrix_world @ co)
                    if v.z > 0.2:
                        pts.append((v.x * W, (1 - v.y) * H))
            if not pts:
                continue
            P_ = np.array(pts)
            row = [round(float(x), 1) for x in (*P_.min(0), *P_.max(0))]
            bn = {pb.name.split(":")[-1]: pb for pb in rig.pose.bones}
            hb = bn.get("Head")
            if hb is not None:
                c = rig.matrix_world @ ((hb.head + hb.tail) / 2)
                a_, b_ = px_of(c), px_of(c + 0.13 * right)
                if a_[2] > 0.2:
                    row += [round(a_[0], 1), round(a_[1], 1), round(math.hypot(b_[0] - a_[0], b_[1] - a_[1]), 1)]
            arms = []
            for sd_ in ("Left", "Right"):
                fa, hd = bn.get(sd_ + "ForeArm"), bn.get(sd_ + "Hand")
                if fa is None or hd is None:
                    continue
                e_, w_, t_ = (px_of(rig.matrix_world @ v) for v in (fa.head, fa.tail, hd.tail))
                r2 = px_of(rig.matrix_world @ fa.tail + 0.07 * right)
                if min(e_[2], w_[2], t_[2]) > 0.2:
                    arms.append([round(v, 1) for v in (e_[0], e_[1], w_[0], w_[1], t_[0], t_[1],
                                                       math.hypot(r2[0] - w_[0], r2[1] - w_[1]))])
            boxes[str(i)] = row
            if arms:
                boxes[f"{i}_arms"] = arms
        meta["frames"][str(f)] = boxes
        sc.render.filepath = str(od / f"{f:04d}.png")
        bpy.ops.render.render(write_still=True)
    (od / ("ids.json" if full else "skin.json")).write_text(json.dumps(meta))
    return len(meta["frames"])


t2 = time.time()
rep["skin_frames"] = id_pass(False, sd / "skin")
rep["people_frames"] = id_pass(True, sd / "people_ids")
rep["ids_s"] = round(time.time() - t2, 1)
rep["people_coded"] = len(S["ids"])
rep["crowd_captured"] = sorted(body)
rep["wall_s"] = round(time.time() - T0, 1)
(sd / "looktest_blender.json").write_text(json.dumps(rep, indent=1))
print("LOOKTEST done", json.dumps({k: v for k, v in rep.items() if k != "crowd_captured"}), flush=True)
