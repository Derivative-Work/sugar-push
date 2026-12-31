"""run50.py (human interventions 120): the look test's inputs for one shot, from the fifth candidate's own scene (r45/run45.py: the trial hall, the coats, the class hold): the
picture at 1280 x 720, then in the same scene, at each frame's own time and camera, without blur or depth of field:
- co/<f>.exr : where on its own surface each pixel sits. People: Blender's Generated coordinate (0..1 in the undeformed mesh's box, so it moves with the skin and cloth);
  the room: the world position minus "corner" (passes.json; an emission can't be negative), coarse (half floats, up to 3 cm);
- fi/<f>.exr : the room's world position again, over 4 m and without its whole part: 2 mm (corner + co says which 4 m);
- id/<f>.png : R + 256 G the object, B the person (0: the room); passes.json says who and what they are;
- depth/<f>.png : M4's depth guide (1 - mist^0.6, 1 to 24 m, no haze).
blender -b --factory-startup -t 6 --python run50.py -- [run45's options] [--nobeauty] --what shot --shot S2.2 [--frames a-b] --out renders/m5/look50/in"""
import sys, re, json, math, time
from pathlib import Path
R = Path(__file__).resolve().parents[3]
NOB = "--nobeauty" in sys.argv
if NOB: sys.argv.remove("--nobeauty")
exec(compile((R / "scratch/m5_review/r45/run45.py").read_text().rsplit("M.main()", 1)[0], "run45", "exec"))
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
SIZE = (1280, 720); M.AN["size"] = list(SIZE); ROWS = {}
_tm = M.time_map
def time_map(s, C, *a, **k):
    r = _tm(s, C, *a, **k); ROWS[s] = r; return r
M.time_map = time_map
T0 = time.time(); OUT = R / sys.argv[sys.argv.index("--out") + 1] / sid; FR = sys.argv[sys.argv.index("--frames") + 1] if "--frames" in sys.argv else ""
if NOB:
    if FR: sys.argv[sys.argv.index("--frames") + 1] = "10000000-10000001"
    else: sys.argv += ["--frames", "10000000-10000001"]
M.main()
print("RUN50 beauty", round(time.time() - T0, 1), flush=True)
sc = bpy.context.scene; camo = sc.camera; r = sc.render; rows = ROWS[sid][0]; vl = bpy.context.view_layer
if FR: x0, x1 = (int(v) for v in FR.split("-")); rows = [q for q in rows if x0 <= q[0] <= x1]


def at(q):
    fi = int(math.floor(q[1])); sc.frame_set(fi, subframe=q[1] - fi); camo.matrix_world = Matrix([list(x) for x in q[2]]); vl.update(); return q[0]


for o in bpy.data.objects:                                                      # (what stands in front without being a surface)
    if o.library is None and ("haze" in o.name or o.type == "VOLUME" or "glass" in o.name): o.hide_render = True
r.use_motion_blur = False; camo.data.dof.use_dof = False
# ---- depth, M4's encoding
B = json.loads((R / "config/m4_look.json").read_text())["blender"]["depth"]
M.D.render_settings(SIZE, B["samples"]); M.D.depth_setup({"render": {"depth_near": B["near"], "depth_far": B["far"]}}); (OUT / "depth").mkdir(parents=True, exist_ok=True); t1 = time.time()
for q in rows: f = at(q); r.filepath = str(OUT / "depth" / f"{f:04d}.png"); bpy.ops.render.render(write_still=True)
M.D.depth_clear(); print("RUN50 depth", len(rows), round(time.time() - t1, 1), flush=True)
# ---- who and where
import m4_crowd_take as MCT  # noqa: E402
S = MCT.ids_setup(sc, {}); who, objs = {}, {}
for o in bpy.data.objects:
    if o.library is not None or o.type not in ("MESH", "CURVE", "SURFACE", "META", "FONT") or o.hide_render: continue
    rig = S["owner_all"].get(o.as_pointer()); i = len(objs) + 1
    p = who.setdefault(rig.name_full, len(who) + 1) if rig is not None else 0
    skin = any(sl.material and MCT.SKIN_SLOT.search(sl.material.name.lower()) for sl in o.material_slots)
    objs[i] = {"name": o.name, "person": p, "skin": bool(skin)}; assert p < 256
    o["p50"] = [(i % 256) / 255, (i // 256) / 255, p / 255]; o["p50k"] = 1.0 if p else 0.0
cen = Vector((-40.0, -40.0, -10.0))                                             # (the hall and the street in front of its windows lie past it)
m = bpy.data.materials.new("run50"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
em = N("ShaderNodeEmission"); mo = N("ShaderNodeOutputMaterial"); L(em.outputs[0], mo.inputs["Surface"])
tc = N("ShaderNodeTexCoord"); ge = N("ShaderNodeNewGeometry"); sub = N("ShaderNodeVectorMath"); sub.operation = "SUBTRACT"; sub.inputs[1].default_value = cen; L(ge.outputs["Position"], sub.inputs[0])
ak = N("ShaderNodeAttribute"); ak.attribute_type = "OBJECT"; ak.attribute_name = "p50k"; ai = N("ShaderNodeAttribute"); ai.attribute_type = "OBJECT"; ai.attribute_name = "p50"
def mix(fac, a, b):
    x = N("ShaderNodeMix"); x.data_type = "VECTOR"
    if hasattr(fac, "links"): L(fac, x.inputs[0])
    else: x.inputs[0].default_value = fac
    L(a, x.inputs[4]); L(b, x.inputs[5]); return x
co = mix(ak.outputs["Fac"], sub.outputs[0], tc.outputs["Generated"]); s1 = mix(0.0, co.outputs[1], ai.outputs["Vector"])
sc4 = N("ShaderNodeVectorMath"); sc4.operation = "SCALE"; sc4.inputs["Scale"].default_value = .25; L(ge.outputs["Position"], sc4.inputs[0]); fr = N("ShaderNodeVectorMath"); fr.operation = "FRACTION"; L(sc4.outputs[0], fr.inputs[0])
s2 = mix(0.0, s1.outputs[1], fr.outputs[0]); L(s2.outputs[1], em.inputs["Color"])
OVR = hasattr(vl, "material_override")
for o in bpy.data.objects:                                                      # (by slots: every local object takes the one material; the view layer's own override as well)
    if o.library is not None or o.type not in ("MESH", "CURVE", "SURFACE", "META", "FONT") or o.hide_render: continue
    if not o.material_slots and o.type == "MESH" and o.data.library is None: o.data.materials.append(m)
    for sl in o.material_slots: sl.link = "OBJECT"; sl.material = m
if OVR: vl.material_override = m
for o in bpy.data.objects:
    if o.type == "LIGHT": o.hide_render = True
sc.world = None; sc.compositing_node_group = None; r.use_compositing = False; M.D.render_settings(SIZE, 1); r.use_motion_blur = False; sc.world = None
sc.eevee.taa_render_samples = 1; r.filter_size = 0.0; r.dither_intensity = 0.0; vs = sc.view_settings; vs.view_transform = "Raw"; vs.look = "None"; vs.exposure = 0.0; vs.gamma = 1.0; t1 = time.time()
for d in ("co", "id", "fi"): (OUT / d).mkdir(exist_ok=True)
for q in rows:
    f = at(q); I = r.image_settings
    s1.inputs[0].default_value = s2.inputs[0].default_value = 0.0; I.file_format = "OPEN_EXR"; I.color_mode = "RGB"; I.color_depth = "16"; I.exr_codec = "ZIP"; r.filepath = str(OUT / "co" / f"{f:04d}.exr"); bpy.ops.render.render(write_still=True)
    s2.inputs[0].default_value = 1.0; r.filepath = str(OUT / "fi" / f"{f:04d}.exr"); bpy.ops.render.render(write_still=True)
    s1.inputs[0].default_value = 1.0; s2.inputs[0].default_value = 0.0; I.file_format = "PNG"; I.color_mode = "RGB"; I.color_depth = "8"; r.filepath = str(OUT / "id" / f"{f:04d}.png"); bpy.ops.render.render(write_still=True)
(OUT / "passes.json").write_text(json.dumps({"size": SIZE, "corner": list(cen), "people": {str(v): {"rig": k, **{a: b for a, b in S["desc"].get(k, {}).items() if a in ("skin", "dressed", "meshes")}} for k, v in who.items()},
    "objects": {str(k): v for k, v in objs.items()}, "lens": camo.data.lens, "sensor": camo.data.sensor_width, "frames": [int(q[0]) for q in rows], "camera": [np.asarray(q[2]).tolist() for q in rows], "time": [float(q[1]) for q in rows]}))
print("RUN50 done", sid, len(rows), "frames", len(who), "people", len(objs), "objects; passes", round(time.time() - t1, 1), "all", round(time.time() - T0, 1), flush=True)
