"""M5 casting, part 1 (decisions 68): the class recast proposal (config/m5_cast.json) in Blender, before any long render.

- lineup: the 7-couple floor at one frame (S2.2's build, the 2015 hall; the shot's hidden dancers shown again), each
  class dancer alone from the front (a camera 3.6 m off their chest, a grey studio: the hall hidden, three area
  lights), as the class is now and, for the recast dancers, as proposed (blender/m4_stage.py stage_cast, the clones'
  transfer) -> renders/m5/cast/lineup/{now,new}/<dancer>.png, lineup.json.
- views: one camera on the 7-couple floor as the shots used it, the class recast: a shot's own camera (S2.2, S6.3,
  S8.4: blender/m4_shots.py setup, its hidden dancers hidden) or a ballroom camera over S1.2's frames (wide_entrance,
  balcony_28b: the 2015 hall with its scale people, swapped as m5_cast.json's scale_people say, and the class over the
  packed floor's span) -> renders/m5/cast/<camera>/final/<frame>.png (every 8th frame, the ballroom's look, 32
  samples, no blur), skin/ (the skin check's ID render, every 4th frame) and skin_dark/ (the same with only the
  dark-skinned class dancers, for their occlusion).

The rig: another agent is running the dance's next round on blender/dance_steps.py, uncommitted. M5_PIN names a folder
holding the committed copy (scratch/dance_steps.py: its ROOT, parents[1], is the repo); it is imported first, so this
builds round 23 as committed and the footwork comes from its cache (the cache key is the file's bytes).
- faces (part 2): the new people's faces close in the 2015 hall's light (faces()) -> renders/m5/cast/faces/.
Usage: M5_PIN=scratch blender -b --factory-startup --python blender/m5_cast.py -- --what lineup|views|faces
       [--cam S2.2|S6.3|S8.4|wide_entrance|balcony_28b] [--frame 521]
"""
import argparse
import json
import math
import os
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
PIN = os.environ.get("M5_PIN")
if PIN:
    sys.path.insert(0, str(ROOT / PIN))
    import dance_steps  # noqa: E402,F401  (the committed round, pinned)
    sys.path.remove(str(ROOT / PIN))
    print("M5CAST pinned", dance_steps.__file__, flush=True)
import ballroom as BR  # noqa: E402
import dance as D  # noqa: E402
import m4_shots as MS  # noqa: E402
import m4_stage as STG  # noqa: E402
import m4_crowd_take as MCT  # noqa: E402

CAST = json.loads((ROOT / "config" / "m5_cast.json").read_text())
LOOK = json.loads((ROOT / "config" / "m4_look.json").read_text())
OUT = ROOT / "renders" / "m5" / "cast"


def dark_names():
    return [n for n, r in CAST["dancers"].items() if r.get("skin") == "dark"]


def bone_world(rig, key):
    pb = next(b for b in rig.pose.bones if b.name.split(":")[-1] == key)
    return rig.matrix_world @ pb.head


def studio(sc):
    """A grey studio: the world a flat grey, no hall lights (hidden with the hall), three area lights per shot."""
    w = bpy.data.worlds.new("m5_studio")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.18, 0.18, 0.19, 1.0)
    bg.inputs["Strength"].default_value = 1.0
    sc.world = w
    lights = []
    for nm, e in (("key", 450.0), ("fill", 160.0), ("rim", 260.0)):
        ld = bpy.data.lights.new(f"m5_{nm}", "AREA")
        ld.energy = e
        ld.size = 1.5
        o = bpy.data.objects.new(f"m5_{nm}", ld)
        sc.collection.objects.link(o)
        lights.append(o)
    cd = bpy.data.cameras.new("m5_lineup_cam")
    cd.lens = 50
    cd.sensor_width = 36
    cam = bpy.data.objects.new("m5_lineup_cam", cd)
    sc.collection.objects.link(cam)
    cam.rotation_mode = "QUATERNION"
    return cam, lights


def aim(o, loc, target):
    o.location = Vector(loc)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y")


def lineup(a):
    st = MS.setup("S2.2")
    sc = bpy.context.scene
    fl = st["info"]["floor"]
    for name in st["hidden"]:                      # S2.2's cleared lane: shown again for the lineup
        coll = bpy.data.collections[st["info"]["people"][name]["collection"]]
        coll.hide_render = False
        for o in coll.objects:
            if o.type == "MESH" and not o.name.startswith("cast_"):
                o.hide_render = False
    keep = {o.name for d in fl.dancers.values() for o in d.coll.all_objects}
    for o in bpy.data.objects:
        if o.name not in keep:
            o.hide_render = True
    haze = BR.OBJ.get("haze")
    if haze is not None:
        haze.hide_render = True
    cam, lights = studio(sc)
    sc.camera = cam
    sc.compositing_node_group = None
    BR.K.render_settings((400, 720), 32, 0.0)
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Base Contrast"
    sc.render.use_motion_blur = False
    sc.frame_set(a.frame)
    od = OUT / "lineup"
    info = {"frame": a.frame, "dancers": {}}

    def shoot(which, names):
        (od / which).mkdir(parents=True, exist_ok=True)
        for name in names:
            d = fl.dancers[name]
            hips = bone_world(d.rig, "Hips")
            L, R = bone_world(d.rig, "LeftArm"), bone_world(d.rig, "RightArm")
            right = Vector((R.x - L.x, R.y - L.y, 0.0)).normalized()
            fwd = Vector((0, 0, 1)).cross(right).normalized()
            c = Vector((hips.x, hips.y, 0.92))
            aim(cam, c + 3.6 * fwd + Vector((0, 0, 0.05)), c)
            side = fwd.cross(Vector((0, 0, 1))).normalized()
            for o, off, z in zip(lights, (2.2, -2.4, 0.0), (2.6, 1.6, 2.8)):
                p = c + 2.4 * fwd + off * side + Vector((0, 0, z - 0.92)) if o.name != "m5_rim" else c - 2.2 * fwd + Vector((0, 0, z - 0.92))
                aim(o, p, c + Vector((0, 0, 0.3)))
            for n2, d2 in fl.dancers.items():
                d2.coll.hide_render = n2 != name
            sc.render.filepath = str(od / which / f"{name}.png")
            bpy.ops.render.render(write_still=True)
            info["dancers"].setdefault(name, {})[which] = {"cam": [round(v, 3) for v in cam.location],
                                                           "fwd": [round(v, 3) for v in fwd]}
        for d2 in fl.dancers.values():
            d2.coll.hide_render = False
    t0 = time.time()
    shoot("now", list(fl.dancers))
    done = STG.stage_cast(fl, CAST)
    # stage_cast hides the dancers' own meshes for render and viewport; the lineup's per-dancer isolation is by
    # collection, so nothing else to do
    shoot("new", list(done))
    info["cast"] = done
    info["render_s"] = round(time.time() - t0, 1)
    (od / "lineup.json").write_text(json.dumps(info, indent=1))
    print("M5CAST lineup", json.dumps(info["cast"]), info["render_s"], "s", flush=True)


def faces(a):
    """The new people's faces close, under the ballroom's 2015 light: S2.2's build (the hall lit as the shots have
    it), the class recast, the other dancers hidden for each portrait, each new person's head from the front and from
    35 degrees to their left, 85 mm at 1.0 m,
    the ballroom's look (the year's exposure, bloom), no blur -> renders/m5/cast/faces/<dancer>_<angle>.png."""
    st = MS.setup("S2.2")
    sc = bpy.context.scene
    fl = st["info"]["floor"]
    for name in st["hidden"]:
        coll = bpy.data.collections[st["info"]["people"][name]["collection"]]
        coll.hide_render = False
        for o in coll.objects:
            if o.type == "MESH":
                o.hide_render = False
    done = STG.stage_cast(fl, CAST)
    new = [n for n, r in CAST["dancers"].items() if r.get("new_person")]
    cd = bpy.data.cameras.new("m5_face_cam")
    cd.lens = 85
    cd.sensor_width = 36
    cam = bpy.data.objects.new("m5_face_cam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    BR.K.render_settings((512, 512), 64, BR.YEAR["exposure"])
    BR.K.bloom(**BR.CFG["look"]["bloom"])
    sc.render.use_motion_blur = False
    od = OUT / "faces"
    od.mkdir(parents=True, exist_ok=True)
    rep = {}
    for f in (a.frame,):
        sc.frame_set(f)
        for name in new:
            d = fl.dancers[name]
            hb = next(b for b in d.rig.pose.bones if b.name.split(":")[-1] == "Head")
            head = d.rig.matrix_world @ ((hb.head + hb.tail) / 2)
            L, R = bone_world(d.rig, "LeftArm"), bone_world(d.rig, "RightArm")
            right = Vector((R.x - L.x, R.y - L.y, 0.0)).normalized()
            fwd = Vector((0, 0, 1)).cross(right).normalized()
            for n2, d2 in fl.dancers.items():           # the others hidden: nobody between the camera and the face
                d2.coll.hide_render = n2 != name
            for ang in (0, 35):
                rot = fwd.copy()
                rot.rotate(__import__("mathutils").Matrix.Rotation(math.radians(ang), 3, "Z"))
                aim(cam, head + 1.0 * rot + Vector((0, 0, 0.02)), head)
                sc.render.filepath = str(od / f"{name}_{ang}.png")
                bpy.ops.render.render(write_still=True)
            rep[name] = {"frame": f, "head": [round(v, 3) for v in head]}
    (od / "faces.json").write_text(json.dumps({"cast": done, "faces": rep}, indent=1))
    print("M5CAST faces", json.dumps(rep), flush=True)


def ballroom_floor():
    """The 2015 hall with its scale people (m5_cast.json's swaps) and the class over the packed floor's span (the span
    the S1.2 takes used: crowd.bars), as blender/m4_crowd_take.py builds it before its crowd."""
    sw = CAST["scale_people"]
    for p in BR.CFG["people"]["list"]:
        if p["name"] in sw:
            p["who"] = sw[p["name"]]["new"]
    BR.CFG["people"]["apartment_who"] = sw["apartment"]["new"]
    info_b = BR.build(year="2015", state="lit", into_current=False, people=True)
    sp = MCT.CR["bars"]
    info = D.add_dancers(span=(str(sp[0]), int(sp[1]) if isinstance(sp[1], int) else sp[1]), lanes=None,
                         into_current=True, checks=False, contacts=True)
    sc = bpy.context.scene
    sc.render.fps = LOOK["fps"]
    return info_b, info, sc


def views(a):
    cam_name = a.cam
    od = OUT / cam_name
    t0 = time.time()
    if cam_name in LOOK["shots"]:
        st = MS.setup(cam_name)
        sc = bpy.context.scene
        fl = st["info"]["floor"]
        cam = st["cam"]
        frames = MS.frames_arg(st, "")
        hidden = st["hidden"]
        exposure = BR.YEAR["exposure"]
    else:
        info_b, info, sc = ballroom_floor()
        fl = info["floor"]
        hidden = []
        if cam_name == "balcony_28b":
            C = LOOK["crowd"]["take_f"]["camera"]
        else:
            C = BR.CFG["cameras"][cam_name]
        cam = bpy.data.objects.new(f"m5_{cam_name}", bpy.data.cameras.new(f"m5_{cam_name}"))
        sc.collection.objects.link(cam)
        cam.data.lens = C["lens"]
        cam.data.sensor_width = 36
        aim(cam, C["loc"], C["target"])
        tw = json.loads((ROOT / "renders" / "m4" / "crowd" / "take_f" / "layout.json").read_text())["window"]
        frames = list(tw["chorus"])
        exposure = BR.YEAR["exposure"]
    done = STG.stage_cast(fl, CAST, hidden)
    sc.camera = cam
    # the finals, every 8th frame: the ballroom's look, no blur, no depth of field (a casting check, not a take)
    BR.K.render_settings(tuple(LOOK["size"]), a.samples, exposure)
    BR.K.bloom(**BR.CFG["look"]["bloom"])
    sc.render.image_settings.color_mode = "RGB"
    sc.render.use_motion_blur = False
    cam.data.dof.use_dof = False
    (od / "final").mkdir(parents=True, exist_ok=True)
    for f in frames[::8]:
        sc.frame_set(f)
        sc.render.filepath = str(od / "final" / f"{f:04d}.png")
        bpy.ops.render.render(write_still=True)
    t1 = time.time()
    body = {n: d_.rig for n, d_ in fl.dancers.items()}
    r1 = MCT.render_skin(sc, cam, frames, body, od=od / "skin")
    dark = {body[n].name_full for n in dark_names() if n in body}
    r2 = MCT.render_skin(sc, cam, frames, body, od=od / "skin_dark", only=dark, tag="dark_")
    rep = {"camera": cam_name, "frames": [frames[0], frames[-1]], "cast": done, "hidden": hidden,
           "finals": len(frames[::8]), "final_s": round(t1 - t0, 1), "skin": r1, "skin_dark": r2,
           "ids_s": round(time.time() - t1, 1)}
    (od / "blender.json").write_text(json.dumps(rep, indent=1))
    print("M5CAST views", json.dumps(rep), flush=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--what", required=True, choices=["lineup", "views", "faces"])
    ap.add_argument("--cam", default="S2.2")
    ap.add_argument("--frame", type=int, default=521)
    ap.add_argument("--samples", type=int, default=32)
    a = ap.parse_args(argv)
    {"lineup": lineup, "views": views, "faces": faces}[a.what](a)


if __name__ == "__main__":
    main()
