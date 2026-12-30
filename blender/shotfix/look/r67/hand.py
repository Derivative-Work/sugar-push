"""hand.py: S10.6's hand (the only photographed thing in the vector bridge): the lead's right arm with his signet ring, from the look's own couple file, reaching in from the left, thumb up, and turning palm up.
blender -b --factory-startup --python hand.py -- <out> <frames a-b or a,b,c> [--samples n] [--w 1280]   -> <out>/rgb/ (on the bridge's plain wall colour), <out>/a/ (its outline)"""
import bpy, sys, math, json
from mathutils import Vector, Matrix, Quaternion
A = sys.argv[sys.argv.index("--") + 1:]; out = A[0]; F = [int(x) for x in A[1].split(",")] if "-" not in A[1] else list(range(int(A[1].split("-")[0]), int(A[1].split("-")[1]) + 1))
opt = lambda k, d: type(d)(A[A.index(k) + 1]) if k in A else d
R = "/home/antiai-aiclub/Projects/sugar-push/"
bpy.ops.wm.read_factory_settings(use_empty=True)
N = ["dance_lead3_fig18_rig", "Human.163", "Human.male_elegantsuit01.019", "m5_ring_lead1"]
with bpy.data.libraries.load(R + "scratch/codex/look55/s8/couple_codex.blend") as (src, dst): dst.objects = [n for n in N]
sc = bpy.context.scene; ob = {o.name: o for o in dst.objects}
for o in ob.values(): sc.collection.objects.link(o)
rig = ob[N[0]]; rig.animation_data_clear(); rig.hide_render = True
for o in ob.values():
    o.hide_render = o is rig; o.hide_viewport = False
    if o.type == "MESH" and o.data.shape_keys: o.data.shape_keys.animation_data_clear() if o.data.shape_keys.animation_data else None
for m in list(ob["Human.163"].modifiers):
    if "-v" in A: print("MOD", m.name, m.type, getattr(m, "vertex_group", ""), getattr(m, "invert_vertex_group", ""))
import bmesh                                                             # only the arm: everything whose skin follows another bone goes
for o in (ob["Human.163"], ob["Human.male_elegantsuit01.019"]):
    keep = {g.index for g in o.vertex_groups if g.name.startswith("mixamorig:Right") and any(k in g.name for k in ("Arm", "Hand"))}; bones = {g.index for g in o.vertex_groups if g.name.startswith("mixamorig:")}
    if o.data.shape_keys: o.shape_key_clear()
    w = [sum(g.weight for g in v.groups if g.group in keep) >= .5 * max(1e-6, sum(g.weight for g in v.groups if g.group in bones)) and any(g.group in keep for g in v.groups) for v in o.data.vertices]
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not w[v.index]], context="VERTS"); bm.to_mesh(o.data); bm.free(); print("KEPT", o.name, len(o.data.vertices))
rig.matrix_world = Matrix.Identity(4)
P = rig.pose.bones; b = lambda n: P["mixamorig:Right" + n]
for x in P: x.matrix_basis = Matrix.Identity(4)
smooth = lambda t: t * t * t * (t * (6 * t - 15) + 10)
ramp = lambda f, a, z: smooth(max(0., min(1., (f - a) / (z - a))))


def flex(n, k, deg, ax="Z"): b(f"Hand{n}{k}").matrix_basis = Matrix.Rotation(math.radians(deg), 4, ax) @ b(f"Hand{n}{k}").matrix_basis


def pose(f):
    """f: frame of the shot (0 to 60)"""
    for x in P: x.matrix_basis = Matrix.Identity(4)
    o = ramp(f, 8, 34)                                                   # the hand opens as it turns; once, on "back", the fingers call her
    for n, c in (("Index", (10, 14, 8)), ("Middle", (13, 17, 10)), ("Ring", (17, 21, 12)), ("Pinky", (20, 24, 14))):
        for k in (1, 2, 3): flex(n, k, c[k - 1] * (1.5 - .75 * o + (.55 + .12 * k) * math.sin(math.pi * ramp(f, 41, 63)) ** 2))
    b("ForeArm").matrix_basis = Matrix.Rotation(math.radians(opt("--elbow", 10.)), 4, "Z")
    bpy.context.view_layer.update()
    h, m, i, p = (Vector((rig.matrix_world @ b(n).head)) for n in ("Hand", "HandMiddle1", "HandIndex1", "HandPinky1"))
    return h, (m - h).normalized(), (i - p).normalized()


bpy.context.view_layer.update(); h, d, s = pose(60)
if "-v" in A:
    print("REST hand", h, "dir", d, "pinky to index", s, "forearm", b("ForeArm").head, "shoulder", b("Arm").head)
    for o in ob.values(): print("O", o.name, [tuple(round(x, 2) for x in c) for c in (o.bound_box[0], o.bound_box[6])], [(m.type, m.name) for m in o.modifiers])


def place(f):
    """the whole arm carried by its wrist: hand along the picture's right, rolled from thumb up to palm up"""
    rig.matrix_world = Matrix.Identity(4); h, d, s = pose(f)
    e = ramp(f, -8, 26); roll = 8 + 66 * ramp(f, 9, 36)                      # 0: thumb up, the back of the hand to us; 90: palm up
    x = d; z = (s - s.dot(x) * x).normalized(); y = z.cross(x)              # the hand's own frame: along the fingers, towards the thumb side, across
    M = Matrix((x, y, z)).transposed()                                      # its axes in the rig's rest
    pitch = math.radians(-14 + 20 * e + 1.2 * math.sin(f * .16)); W = Matrix.Rotation(-pitch, 3, "Y") @ Matrix.Rotation(math.radians(opt("--sign", 1.) * roll), 3, "X")
    Q = (W @ M.transposed()).to_4x4()
    at = Vector((-.52 + .40 * e + .002 * math.sin(f * .11), 0, -.10 + .085 * e + .0015 * math.sin(f * .21)))
    rig.matrix_world = Matrix.Translation(at) @ Q @ Matrix.Translation(-h)
    bpy.context.view_layer.update()


# the picture: .62 m wide at the hand; from a little above
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 85; cam.data.sensor_width = 36
dist = opt("--wide", .56) * 85 / 36; el = math.radians(opt("--above", 17.)); cam.location = (.0, -dist * math.cos(el), dist * math.sin(el)); cam.rotation_euler = (math.pi / 2 - el, 0, 0)
cam.data.dof.use_dof = False


def light(n, loc, e, size, col):
    L = bpy.data.lights.new(n, "AREA"); L.energy = e; L.size = size; L.color = col; o = bpy.data.objects.new(n, L); o.location = loc; o.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)


light("amber", (-.55, -.45, 1.15), 9, .35, (1., .62, .30)); light("cold", (1.1, .55, .55), 6.5, .5, (.62, .82, 1.)); light("fill", (.2, -1.6, .3), 1.6, 1.4, (1., .82, .66))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.012, .009, .016, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1
sc.render.engine = "CYCLES"; pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
for v in pr.devices: v.use = v.type == "OPTIX"
sc.cycles.device = "GPU"; sc.cycles.samples = opt("--samples", 64); sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"
sc.render.film_transparent = True; sc.render.resolution_x = opt("--w", 1280); sc.render.resolution_y = opt("--w", 1280) * 9 // 16; sc.view_settings.view_transform = "AgX"; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
if "--noring" in A: ob["m5_ring_lead1"].hide_render = True
if "--ring" in A:                                                         # only the ring, the hand and the sleeve cut out of it
    for n in ("Human.163", "Human.male_elegantsuit01.019"): ob[n].is_holdout = True
    nt = w.node_tree; g, c, m = nt.nodes.new("ShaderNodeTexGradient"), nt.nodes.new("ShaderNodeValToRGB"), nt.nodes.new("ShaderNodeSeparateXYZ"); tc = nt.nodes.new("ShaderNodeTexCoord")      # what the gold mirrors: a warm hall, light above, dark below
    nt.links.new(tc.outputs["Generated"], m.inputs[0]); q = nt.nodes.new("ShaderNodeMapRange"); q.inputs[1].default_value = -1; nt.links.new(m.outputs[2], q.inputs[0]); nt.links.new(q.outputs[0], c.inputs[0]); nt.links.new(c.outputs[0], nt.nodes["Background"].inputs[0])
    e = c.color_ramp.elements; e[0].position, e[0].color = .30, (.03, .018, .012, 1); e[1].position, e[1].color = .78, (1.0, .74, .46, 1); x = e.new(.52); x.color = (.30, .19, .11, 1)
for f in F:
    place(f); sc.render.filepath = f"{out}/rgba/{f:04d}.png"; bpy.ops.render.render(write_still=True); print("HAND", f, flush=True)
