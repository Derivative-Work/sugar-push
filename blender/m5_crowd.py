"""M5 photographic crowd, research part 1 (decisions 63 option 1, 68 stage 5): the test bed's Blender side.

Part F's packed M4 floor (take_f's layout, solved again by blender/m4_crowd_take.py into the bed's own folder, so
take_f's files stay as they are) with the class in M5's working cast (config/m5_cast.json through blender/m4_stage.py
stage_cast), through a one-tile camera of about 50 mm (config/m5_crowd.json `camera`). Everything at the take's
1280 x 704, into renders/m5/crowd/bed/ (M5C_JOBS picks the jobs):
- preview: each of config `candidates` at `preview_frame`, the camera-real look, low samples -> preview/<name>.png
- final: the camera-real Blender take, as part F (config/m4_look.json crowd.probe_c.look: the fill down, the practicals
  up, haze, bloom, the year's exposure + 0.3, motion blur at 0.5; depth of field at the camera's f-stop on the Follow's
  head, keyed per frame), over --range -> final/<frame>.png
- clean: the same light with no haze and no depth of field (motion blur kept), every `every` frames of the window ->
  clean/<frame>.png: the colour source, and the skin check's reference before the haze goes back
- depth: mist depth (near white, crowd.probe_d.depth 0.5-45 m, 16 bit), every frame of the window -> depth/<frame>.png:
  the LTX guide, the FLUX depth control, the haze and the defocus put back
- albedo: flat-lit colours (no lights, a white world), every `every` frames -> albedo/<frame>.png
- ids: the skin check's ID render (skin/: skin.json, <frame>.png) and the whole-person ID render with the hall's
  landmarks in their own code (people_ids/: ids.json, <frame>.png), every `every` frames (blender/m4_crowd_take.py
  render_skin)
- rest: every person's undeformed surface position (their mesh's rest shape in their rig's space, normalised per
  person to their own box, 16 bit RGB; black where no one is), every `every` frames -> rest/<frame>.png, rest.json.
  With people_ids, each pixel is a known point on a known person, so any two frames correspond exactly (the warped
  keys and the identity measure, scripts/m5/crowd_chain.py). Runs last: it recolours the scene.
The rig: another agent is running the dance's next round on blender/dance_steps.py; M5_PIN=scratch imports the
committed copy (scratch/dance_steps.py, from git show HEAD:) first, as blender/m5_cast.py does, so the build is
round 23 as committed and its footwork comes from round 23's cache.
Usage (two jobs, about a minute apart):
  M5_PIN=scratch M4_TAKE_DIR=../../m5/crowd/bed M5C_JOBS=final,depth,albedo OMP_NUM_THREADS=2 blender -b
      --factory-startup -t 4 --python blender/m5_crowd.py -- --render --what take_f --samples 96 --range 1696:1756
  M5_PIN=scratch M4_TAKE_DIR=../../m5/crowd/bed M5C_JOBS=final,clean,ids,rest ... --range 1757:1816
"""
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
PIN = os.environ.get("M5_PIN")
if PIN:
    sys.path.insert(0, str(ROOT / PIN))
    import dance_steps  # noqa: E402,F401  (the committed round, pinned)
    sys.path.remove(str(ROOT / PIN))
    print("M5CROWD pinned", dance_steps.__file__, flush=True)
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

import ballroom as BR  # noqa: E402
import dance as D  # noqa: E402
import m4_crowd_take as MCT  # noqa: E402
import m4_stage as STG  # noqa: E402

CAST = json.loads((ROOT / "config" / "m5_cast.json").read_text())
C5 = json.loads((ROOT / "config" / "m5_crowd.json").read_text())
CR = MCT.CR
TK = MCT.TK
OUT = MCT.OUT
STASH = {}
_add = D.add_dancers


def _add_dancers(*a, **k):
    """D.add_dancers, its floor kept for stage_cast (m4_crowd_take.main doesn't hand it on)."""
    r = _add(*a, **k)
    STASH["info"] = r
    return r


D.add_dancers = _add_dancers


def camera(sc, cw, name, C):
    cd = cw.data.copy()
    cd.name = f"m5c_{name}"
    cd.lens = C["lens"]
    cam = bpy.data.objects.new(f"m5c_{name}", cd)
    sc.collection.objects.link(cam)
    cam.location = Vector(C["loc"])
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (Vector(C["target"]) - Vector(C["loc"])).to_track_quat("-Z", "Y")
    bpy.context.view_layer.update()
    return cam


def look_lights(L, on=True):
    for o in bpy.data.objects:
        if o.type != "LIGHT" or o.library is not None:
            continue
        for part, g in L["lights"].items():
            if part in o.name:
                o.data.energy = o.data.energy * g if on else o.data.energy / g
                break


def set_haze(density):
    haze = BR.OBJ.get("haze")
    if haze is None:
        return
    haze.hide_render = density is None
    if density is not None:
        for nd in haze.active_material.node_tree.nodes:
            if nd.type == "PRINCIPLED_VOLUME":
                nd.inputs["Density"].default_value = density


def lit(sc, cam, L, samples, dof, fstop=None):
    BR.K.render_settings(tuple(CR["size"]), samples, BR.YEAR["exposure"] + L["exposure"])
    sc.eevee.shadow_pool_size = "2048"
    BR.K.bloom(**L["bloom"])
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.color_depth = "8"
    sc.camera = cam
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = L["shutter"]
    cam.data.dof.use_dof = dof
    if fstop:
        cam.data.dof.aperture_fstop = fstop


def key_focus(cam, frames, K, keys):
    ki = keys.index(f"class:{TK['couple'][0]}")
    cd = cam.data
    for k, f in enumerate(frames):
        cd.dof.focus_distance = float((cam.matrix_world.translation - Vector(K[keys[ki]][k][0])).length)
        cd.dof.keyframe_insert("focus_distance", frame=f)


def still(sc, f, path):
    sc.frame_set(f)
    path.parent.mkdir(parents=True, exist_ok=True)
    sc.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def depth_tree():
    Dd = CR["probe_d"]["depth"]
    sc = bpy.context.scene
    vl = sc.view_layers[0]
    vl.use_pass_mist = True
    ms = sc.world.mist_settings
    ms.start, ms.depth, ms.falloff = Dd["near"], Dd["far"] - Dd["near"], "LINEAR"
    tree = bpy.data.node_groups.new("m5c_depth", "CompositorNodeTree")
    rl = tree.nodes.new("CompositorNodeRLayers")
    inv = tree.nodes.new("ShaderNodeMath")
    inv.operation, inv.inputs[0].default_value = "SUBTRACT", 1.0
    tree.links.new(rl.outputs["Mist"], inv.inputs[1])
    o_ = tree.nodes.new("NodeGroupOutput")
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    tree.links.new(inv.outputs[0], o_.inputs[0])
    return tree


def render_rest(sc, cam, body, at, od):
    """Each person's rest-shape surface position as a colour (see the module's doc): every local mesh deformed by a
    person's rig gets a point attribute m5rest = its undeformed vertex position in the rig's space, normalised to the
    person's box over all their meshes; one emission material reads it. Mesh data shared between objects or linked from
    the library is made a local single-user copy first, so each person's attribute is their own."""
    S = MCT.ids_setup(sc, body)
    by_rig = {}
    for o in bpy.data.objects:
        if o.type != "MESH" or o.library is not None:
            continue
        r_ = S["owner_all"].get(o.as_pointer())
        if r_ is not None and r_.name_full in S["ids"]:
            by_rig.setdefault(r_.name_full, []).append(o)
    rest, meta = {}, {}
    for rn, objs in by_rig.items():
        rig = S["rig_obj"].get(rn) or bpy.data.objects.get(rn)
        Minv = np.array(rig.matrix_world.inverted())
        pts = []
        for o in objs:
            if o.data.library is not None or o.data.users > 1:
                o.data = o.data.copy()
            n = len(o.data.vertices)
            co = np.zeros(n * 3, np.float32)
            o.data.vertices.foreach_get("co", co)
            co = co.reshape(-1, 3)
            M = Minv @ np.array(o.matrix_world)
            co = co @ M[:3, :3].T + M[:3, 3]
            rest[o.name_full] = co
            pts.append(co)
        P = np.concatenate(pts)
        mn, mx = P.min(0), P.max(0)
        sc_ = float(np.mean(np.array(rig.matrix_world.to_scale())))
        meta[rn] = {"who": S["name_of"].get(rn, f"other:{rn}"), "code": S["ids"][rn], "min": mn.tolist(),
                    "max": mx.tolist(), "rig_scale": sc_, "meshes": len(objs)}
        for o in objs:
            c = (rest[o.name_full] - mn) / np.maximum(mx - mn, 1e-6)
            a = o.data.attributes.get("m5rest") or o.data.attributes.new("m5rest", "FLOAT_COLOR", "POINT")
            rgba = np.concatenate([np.clip(c, 0, 1), np.ones((len(c), 1), np.float32)], 1).astype(np.float32)
            a.data.foreach_set("color", rgba.ravel())
    m = bpy.data.materials.new("m5c_rest")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    at_ = nt.nodes.new("ShaderNodeAttribute")
    at_.attribute_type = "GEOMETRY"
    at_.attribute_name = "m5rest"
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Strength"].default_value = 1.0
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(at_.outputs["Color"], e.inputs["Color"])
    nt.links.new(e.outputs[0], out.inputs[0])
    person = {o.as_pointer() for objs in by_rig.values() for o in objs}
    for o in bpy.data.objects:
        if o.type not in ("MESH", "CURVE", "SURFACE", "META", "FONT") or o.library is not None:
            continue
        if not o.material_slots and o.type == "MESH":
            o.data.materials.append(S["black"])
        for sl in o.material_slots:
            sl.link = "OBJECT"
            sl.material = m if o.as_pointer() in person else S["black"]
    for o in bpy.data.objects:
        if o.type == "LIGHT" or o.name == "haze" or o.type == "VOLUME":
            o.hide_render = True
    set_haze(None)
    if sc.world is not None and sc.world.node_tree is not None:
        for nd in sc.world.node_tree.nodes:
            if nd.type == "BACKGROUND":
                nd.inputs["Strength"].default_value = 0.0
    sc.camera = cam
    sc.compositing_node_group = None
    sc.render.use_motion_blur = False
    cam.data.dof.use_dof = False
    D.render_settings(tuple(CR["size"]), 1)
    sc.view_settings.view_transform = "Raw"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0
    sc.view_settings.gamma = 1.0
    sc.render.dither_intensity = 0.0
    sc.render.filter_size = 0.0
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.color_depth = "16"
    od.mkdir(parents=True, exist_ok=True)
    for f in at:
        still(sc, f, od / f"{f:04d}.png")
    (od / "rest.json").write_text(json.dumps({"people": meta, "attribute": "m5rest"}, indent=0))
    return {"people": len(meta), "frames": len(at)}


def render_m5(sc, info_b, frames, body, K, keys, a):
    """The test bed's renders (see the module's doc); called by m4_crowd_take.main in render_take_f's place."""
    jobs = os.environ.get("M5C_JOBS", "final").split(",")
    rep = {"jobs": jobs}
    t0 = time.time()
    rep["cast"] = STG.stage_cast(STASH["info"]["floor"], CAST)
    cw = info_b["cameras"][TK["camera"]]
    L = CR["probe_c"]["look"]
    w0, w1 = C5["window"]
    every = [f for f in range(w0, w1 + 1, C5["every"])]
    rng = [int(v) for v in a.range.split(":")] if a.range else [w0, w1]
    look_lights(L, True)
    if "preview" in jobs:
        for name, C in C5["candidates"].items():
            cam = camera(sc, cw, name, C)
            set_haze(L["haze"])
            lit(sc, cam, L, a.samples, True, C.get("fstop", 2.0))
            k = frames.index(C5["preview_frame"])
            her = Vector(K[f"class:{TK['couple'][0]}"][k][0])
            cam.data.dof.focus_distance = float((cam.matrix_world.translation - her).length)
            still(sc, C5["preview_frame"], OUT / "preview" / f"{name}.png")
            print(f"M5CROWD preview {name}", flush=True)
        rep["preview_s"] = round(time.time() - t0, 1)
    cam = camera(sc, cw, C5["camera"]["name"], C5["camera"])
    if "final" in jobs:
        t = time.time()
        set_haze(L["haze"])
        lit(sc, cam, L, a.samples, True, C5["camera"]["fstop"])
        key_focus(cam, frames, K, keys)
        sc.frame_start, sc.frame_end = rng
        (OUT / "final").mkdir(parents=True, exist_ok=True)
        sc.render.filepath = str(OUT / "final") + "/"
        bpy.ops.render.render(animation=True)
        rep["final"] = {"range": rng, "s": round(time.time() - t, 1)}
        print(f"M5CROWD final {rng} {time.time() - t:.0f} s", flush=True)
    if "clean" in jobs:
        t = time.time()
        set_haze(None)
        lit(sc, cam, L, a.samples, False)
        for f in every:
            still(sc, f, OUT / "clean" / f"{f:04d}.png")
        rep["clean"] = {"frames": len(every), "s": round(time.time() - t, 1)}
        print(f"M5CROWD clean {time.time() - t:.0f} s", flush=True)
    if "depth" in jobs:
        t = time.time()
        set_haze(None)
        D.render_settings(tuple(CR["size"]), 4)
        sc.view_settings.view_transform = "Standard"
        sc.view_settings.look = "None"
        sc.view_settings.exposure = 0.0
        sc.compositing_node_group = depth_tree()
        sc.render.use_motion_blur = False
        cam.data.dof.use_dof = False
        sc.render.image_settings.color_mode = "BW"
        sc.render.image_settings.color_depth = "16"
        sc.camera = cam
        for f in range(w0, w1 + 1):
            still(sc, f, OUT / "depth" / f"{f:04d}.png")
        sc.compositing_node_group = None
        sc.view_layers[0].use_pass_mist = False
        rep["depth"] = {"frames": w1 - w0 + 1, "s": round(time.time() - t, 1)}
        print(f"M5CROWD depth {time.time() - t:.0f} s", flush=True)
    if "albedo" in jobs:
        t = time.time()
        for o in bpy.data.objects:
            if o.type == "LIGHT":
                o.hide_render = True
        set_haze(None)
        if sc.world is not None and sc.world.node_tree is not None:
            for nd in sc.world.node_tree.nodes:
                if nd.type == "BACKGROUND":
                    nd.inputs["Color"].default_value = (1, 1, 1, 1)
                    nd.inputs["Strength"].default_value = 1.0
        BR.K.render_settings(tuple(CR["size"]), 16, 0.0)
        sc.compositing_node_group = None
        sc.view_settings.view_transform = "Standard"
        sc.view_settings.look = "None"
        sc.view_settings.exposure = 0.0
        sc.render.use_motion_blur = False
        cam.data.dof.use_dof = False
        sc.render.image_settings.color_mode = "RGB"
        sc.render.image_settings.color_depth = "8"
        sc.camera = cam
        for f in every:
            still(sc, f, OUT / "albedo" / f"{f:04d}.png")
        rep["albedo"] = {"frames": len(every), "s": round(time.time() - t, 1)}
        print(f"M5CROWD albedo {time.time() - t:.0f} s", flush=True)
    if "ids" in jobs:
        t = time.time()
        rep["skin"] = MCT.render_skin(sc, cam, frames, body, at=every, od=OUT / "skin")
        rep["people_ids"] = MCT.render_skin(sc, cam, frames, body, full=True, at=every, od=OUT / "people_ids",
                                            room_prefixes=tuple(TK["room_objects"]))
        rep["ids_s"] = round(time.time() - t, 1)
        print(f"M5CROWD ids {time.time() - t:.0f} s", flush=True)
    if "rest" in jobs:
        t = time.time()
        rep["rest"] = render_rest(sc, cam, body, every, OUT / "rest")
        rep["rest_s"] = round(time.time() - t, 1)
        print(f"M5CROWD rest {time.time() - t:.0f} s", flush=True)
    rep["s"] = round(time.time() - t0, 1)
    (OUT / f"blender_m5_{'-'.join(jobs)}_{rng[0]}-{rng[1]}.json").write_text(json.dumps(rep, indent=1, default=str))
    return rep


MCT.render_take_f = render_m5

if __name__ == "__main__":
    MCT.main()
