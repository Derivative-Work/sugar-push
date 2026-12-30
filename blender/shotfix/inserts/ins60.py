"""ins60.py --mode feed|dj|note [--feed <dir>] <look51.py's options>: the two shots the brief had and nobody had built (human interventions 146), staged in the hall as the shot of that moment has it (year, light, crowd):
  feed  what the house camera sees of her (the DJ's monitor)
  dj    over the DJ's shoulder: his hand eases a fader up, his eyes on the small monitor with her on it
  note  behind her back: the outgoing lead's right hand slips the next lead's left one a folded note"""
import json, math, os, sys
from pathlib import Path
R_ = Path('/home/antiai-aiclub/Projects/sugar-push')
def pick(k, d=None):
    if k not in sys.argv: return d
    i = sys.argv.index(k); v = sys.argv[i + 1]; del sys.argv[i:i + 2]; return v
MODE, FEED, SETF = pick("--mode"), pick("--feed"), pick("--set")
SET = json.loads((R_ / "scratch/m5_review/r60/ins60.json").read_text())[SETF]
src = (R_ / "scratch/m5_review/r50/look51.py").read_text().rsplit("M.bpy = Px(", 1)[0].replace("Path(__file__)", f"Path({str(R_ / 'scratch/m5_review/r50/look51.py')!r})")
exec(compile(src, "look51", "exec"))
import numpy as np
from mathutils import Matrix, Vector
import dance_body as DB
FS = {}; _dp = M.door_props
def door_props(BR_, fs, sub="door"): FS["fs"] = fs; return _dp(BR_, fs, sub)
M.door_props = door_props
F0, F1 = SET["frames"]; Z = Vector((0, 0, 1)); sm = lambda x: (lambda u: u * u * u * (u * (6 * u - 15) + 10))(min(max(x, 0.), 1.))


def cam_mat(l, t):
    l, t = Vector(l), Vector(t); return Matrix.Translation(l) @ (t - l).to_track_quat("-Z", "Y").to_matrix().to_4x4()


if SET.get("cam"):                                                          # the crowd is dressed for this camera, not the shot's
    _if = M.in_frame; CM = cam_mat(SET["cam"][0], SET["cam"][1]); M.in_frame = lambda m, cam, size, P, margin: _if(np.array(CM), {**cam, "lens": SET["lens"]}, size, P, margin)


def camera(l, t, lens, focus, fstop, move=None):
    sc = bpy.context.scene; d = bpy.data.cameras.new("ins60"); c = bpy.data.objects.new("ins60", d); sc.collection.objects.link(c); d.lens = lens; d.clip_start = .02; d.dof.use_dof = True; d.dof.aperture_fstop = fstop; d.dof.focus_distance = focus
    for f in (F0, F1):
        c.matrix_world = cam_mat(Vector(l) + (Vector(move) * ((f - F0) / (F1 - F0)) if move else Vector()), t); c.keyframe_insert("location", frame=f); c.rotation_mode = "XYZ"; c.keyframe_insert("rotation_euler", frame=f)
    for o in sc.collection.all_objects:
        if o.type == "CAMERA" and o is not c and o.animation_data: pass
    sc.camera = c; ST["cam60"] = c; return c


class Man:
    """somebody standing at a place, facing a way, in the hall's coordinates; arms by targets"""
    def __init__(s, rig, at, yaw):
        if rig.animation_data: rig.animation_data.action = None
        rig.constraints.clear(); s.rig = rig; s.b = DB.Body(rig); s.b.reset(); fw = s.b.head("LeftToeBase") - s.b.head("LeftFoot"); y0 = math.atan2(fw.y, fw.x)
        rig.parent = None; rig.matrix_world = Matrix.Translation(Vector(at)) @ Matrix.Rotation(yaw - y0, 4, "Z"); s.i = rig.matrix_world.inverted(); s.r3 = s.i.to_3x3(); s.rec = DB.Rec(s.b, bones=DB.KEYED + DB.FINGERS)
    def lean(s, bone, axis, deg):
        from mathutils import Quaternion
        s.b.turn(bone, Quaternion((s.r3 @ Vector(axis)).normalized(), math.radians(deg)))
    def arm(s, side, wrist, pole, y, n, curl=(12, 10, 8), thumb=12):
        b = s.b; K, r = b.two_bone(f"{side}Arm", f"{side}ForeArm", s.i @ Vector(wrist), s.i @ Vector(pole), reach=.995); b.hand_to(side, s.r3 @ Vector(y), s.r3 @ Vector(n), lim={"flex": 60., "ext": 55., "uln": 25., "rad": 18.})
        for f in ("Index", "Middle", "Ring", "Pinky"):
            for k in (1, 2, 3): b.flex(side, f, k, curl[k - 1] if not isinstance(curl, dict) else curl[f][k - 1])
        for k in (2, 3): b.flex(side, "Thumb", k, thumb)
        return r
    def tip(s, side, f): return s.rig.matrix_world @ s.b.tail(f"{side}Hand{f}3")
    def hang(s, side, fwd):
        S = s.rig.matrix_world @ s.b.head(f"{side}Arm"); s.arm(side, S - Z * .5 + fwd * .06, S - fwd * .5 - Z * .2, -Z + fwd * .1, fwd.cross(Z) * (1 if side == "Left" else -1), (14, 16, 10))


def clip(e, m=.03): return e if e.length <= m else e * (m / e.length)


def rig_of(n): return next(o for o in bpy.data.objects if o.type == "ARMATURE" and n in o.name and o.library is None)


def matte(name, rgb, rough=.8):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough; return m


def mesh(name, V, F, mat):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); me.update(); o = bpy.data.objects.new(name, me); o.data.materials.append(mat); bpy.context.scene.collection.objects.link(o); return o


def points(who):
    """where the hands are in the picture, as look_cuts.py wants them: [x, y, the size of 11 cm] in 1280 x 720 a frame"""
    from bpy_extras.object_utils import world_to_camera_view as wcv
    sc = bpy.context.scene; H = {}; pj = lambda p: (lambda q: (q.x * 1280, (1 - q.y) * 720, q.z))(wcv(sc, ST["cam60"], p))
    for f in range(F0, F1 + 9):
        sc.frame_set(min(f, F1)); bpy.context.view_layer.update(); H[f] = []
        for m, sd in who:
            c = m.rig.matrix_world @ ((m.rig.pose.bones[DB.bn(f"{sd}Hand")].head + m.rig.pose.bones[DB.bn(f"{sd}HandMiddle3")].tail) / 2); x, y, d = pj(c); H[f].append([round(x, 1), round(y, 1), round(abs(pj(c + Vector((0, 0, .11)))[1] - y), 1)])
    p = R_ / f"renders/m5/look60/pts/{SETF.split('_')[1]}.json"; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps({"hands": H, "heads": {}}))


def feed():
    who = FS["fs"].dancers["follow3"].rig if FS else rig_of("follow3"); sc = bpy.context.scene; c = camera(SET["cam"][0], SET["cam"][1], SET["lens"], 20, 16); L = Vector(SET["cam"][0]); T = []
    for f in range(F0, F1 + 1): sc.frame_set(f); T.append(who.matrix_world @ who.pose.bones["mixamorig:Spine2"].head)
    T = np.array([list(t) for t in T]); k = np.exp(-.5 * (np.arange(-15, 16) / 6.) ** 2); k /= k.sum(); T = np.stack([np.convolve(np.pad(T[:, i], 15, mode="edge"), k, "valid") for i in range(3)], 1)
    for f, t in zip(range(F0, F1 + 1), T): c.matrix_world = cam_mat(L, Vector(t) + Vector(SET.get("aim", (0, 0, 0)))); c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_euler", frame=f)
    c.data.dof.use_dof = False


def dj():
    BP = BR.POINTS; tz = BP["dj_laptop_screen"][2] - .33; X, Y = -3.4, 17.15; mon = Vector(BP["dj_monitor_screen"]); par = bpy.data.collections.new("ins60"); bpy.context.scene.collection.children.link(par)
    src = DB.link_people([SET["fig"]])[SET["fig"]]; coll, rig = DB.local_copy(src, "ins60_dj", par); b = DB.Body(rig); b.reset(); DB.scale_arms(rig, b, {"upper": .186, "fore": .146}); m = Man(rig, (X + SET["at"][0], 17.75 + SET["at"][1], 1.0), -math.pi / 2); fw = Vector((0, -1, 0)); rt = Vector((-1, 0, 0))
    fad = Vector((X - .10, Y + .12, tz + .058)); cap = K_box("ins60_fader", (.016, .026, .016), matte("ins60_cap", (.62, .6, .55), .4)); slot = K_box("ins60_slot", (.005, .11, .002), matte("ins60_slot", (.01, .01, .01))); slot.location = fad + Vector((0, 0, -.004))
    for f in [None] * 30 + list(range(F0, F1 + 1)):
        warm, f = f is None, f or F0; u = sm((f - F0 - 4) / (F1 - F0 - 8)); m.b.reset(); m.lean("Spine", rt, -7 - 1.5 * u); m.lean("Spine1", rt, -8); m.lean("Spine2", rt, -4); m.lean("Neck", Z, -14 - 4 * u); m.lean("Head", Z, -20 - 5 * u); m.lean("Head", rt, -10)
        c = fad + Vector((0, .038 - .076 * u, .012)); cap.location = c; cap.keyframe_insert("location", frame=f); y = Vector((-.10, -1, -.52)).normalized(); T0 = c + Vector((0, 0, .010))
        w = T0 - y * .165 + Z * .012
        for _ in range(4):                                                  # the wrist where two fingertips end up on the cap
            q = dict(m.b.basis); r = m.arm("Right", w, m.rig.matrix_world @ m.b.head("RightArm") + rt * .45 - Z * .35, y, Vector((.15, 0, -1)), {"Index": (20, 24, 14), "Middle": (22, 26, 14), "Ring": (34, 40, 24), "Pinky": (38, 44, 26)}, 22); e = T0 - (m.tip("Right", "Index") + m.tip("Right", "Middle")) / 2; w += clip(e); m.b.reset(q) if _ < 3 else None
        S = m.rig.matrix_world @ m.b.head("LeftArm"); m.arm("Left", Vector((X + .30, Y + .30, tz + .045)), S - rt * .5 - Z * .3, Vector((-.35, -.9, -.12)), -Z, (16, 18, 10), 10); warm or m.rec.add()
    print("INS60 dj right reach", round(r, 3), "miss mm", round(e.length * 1000, 1), flush=True)
    m.rec.write(list(range(F0, F1 + 1))); camera(SET["cam"][0], SET["cam"][1], SET["lens"], (mon - Vector(SET["cam"][0])).length, SET["fstop"], SET.get("move"))
    for o in bpy.data.objects:
        if o.name.startswith(("bal_dj_lamp", "dj_lamp")): o.location += Vector(SET.get("lamp", (0, 0, 0)))
    s = bpy.data.objects.get("bal_dj_monitor_screen") or next(o for o in bpy.data.objects if "dj_monitor_screen" in o.name)
    for o in bpy.data.objects:
        if "dj_monitor_figure" in o.name: o.hide_render = True
    mt = bpy.data.materials.new("ins60_feed"); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear(); tx = nt.nodes.new("ShaderNodeTexImage"); em = nt.nodes.new("ShaderNodeEmission"); ou = nt.nodes.new("ShaderNodeOutputMaterial"); gc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(gc.outputs["UV"], tx.inputs["Vector"]); nt.links.new(tx.outputs["Color"], em.inputs["Color"]); nt.links.new(em.outputs[0], ou.inputs["Surface"]); em.inputs["Strength"].default_value = SET.get("screen", 1.3); tx.extension = "EXTEND"
    from bpy_extras.object_utils import world_to_camera_view as wcv
    sc = bpy.context.scene; Q = {}
    for f in range(F0, F1 + 1):
        sc.frame_set(f); bpy.context.view_layer.update(); uv = s.data.uv_layers.active.data; Q[f] = [[round(uv[l].uv.x), round(uv[l].uv.y), *(lambda p: (round(p.x * 1920, 2), round((1 - p.y) * 1080, 2)))(wcv(sc, ST["cam60"], s.matrix_world @ s.data.vertices[s.data.loops[l].vertex_index].co))] for l in s.data.polygons[0].loop_indices]
    points([(m, "Right")]); (R_ / f"scratch/m5_review/r60/corners_{SETF}.json").write_text(json.dumps(Q)); print("INS60 corners", Q[F0], flush=True)
    s.data = s.data.copy(); s.data.materials.clear(); s.data.materials.append(mt); ST["feed"] = tx


def K_box(name, size, mat):
    x, y, z = (v / 2 for v in size); return mesh(name, [(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat)


def strands(her, O, D, rt):
    """her hair for a close view: single strands down her back (the figure's own is flat strips, which reads as pleated cloth); they hang a little off the shirt and move with her upper back"""
    sc = bpy.context.scene; sc.frame_set(F0); bpy.context.view_layer.update(); rg = np.random.default_rng(41); mine = [o for o in bpy.data.objects if o.type == "MESH" and (o.parent is her.rig or any(m.type == "ARMATURE" and m.object is her.rig for m in o.modifiers))]
    H = [o for o in mine if any(k in o.name.lower() for k in ("long0", "hair", "braid", "ponytail", "bob0"))]; print("INS60 hair", [o.name for o in H], "of", [o.name for o in mine], flush=True)
    mat = next((m for o in H for m in o.data.materials if m), None)
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get(); T = []
    for o in mine:
        if o in H or o.hide_render: continue
        e = o.evaluated_get(dg); me = e.to_mesh(); T.append(BVHTree.FromPolygons([e.matrix_world @ v.co for v in me.vertices], [tuple(q.vertices) for q in me.polygons])); e.to_mesh_clear()
    def back(x, z):
        q = O + rt * x + Z * z - D * .8; h = [r[3] for b in T for r in [b.ray_cast(q, D, 1.0)] if r[0] is not None]; return -.8 + min(h) if h else None
    X = np.linspace(-.24, .24, 49); ZZ = np.linspace(.90, 1.62, 37); G = np.array([[(lambda v: np.nan if v is None else v)(back(x, z)) for x in X] for z in ZZ]); G = np.where(np.isnan(G), np.nanmedian(G), G)
    for i in range(len(ZZ) - 2, -1, -1): G[i] = np.minimum(G[i], G[i + 1] + .006)                 # (it falls straight from the shoulder blades, it doesn't follow the hollow of the back)
    G = np.stack([np.convolve(np.pad(r, 3, mode="edge"), np.ones(7) / 7, "valid") for r in G])
    def dep(x, z):
        i = np.clip(np.searchsorted(ZZ, z) - 1, 0, len(ZZ) - 2); w = np.clip((z - ZZ[i]) / (ZZ[1] - ZZ[0]), 0, 1); return (1 - w) * np.interp(x, X, G[i]) + w * np.interp(x, X, G[i + 1])
    cu = bpy.data.curves.new("ins60_hair", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .00034; cu.bevel_resolution = 1; cu.resolution_u = 3
    locks = [(rg.uniform(-.135, .135), rg.normal(0, .010), rg.uniform(.955, 1.045), rg.uniform(0, 6.28), rg.uniform(.002, .007)) for _ in range(90)]
    for k in range(5200):
        c, sl, tip, ph, am = locks[k % 90]; x0 = c + rg.normal(0, .008); zt = tip + abs(rg.normal(0, .028)) - .01; off = .003 + .020 * rg.random() ** .7 * (1 - (c / .17) ** 2); fly = rg.normal(0, .03) if rg.random() < .035 else rg.normal(0, .003); s = cu.splines.new("NURBS"); n = 9; s.points.add(n - 1); s.order_u = 4; s.use_endpoint_u = True; pull = rg.uniform(.0, .55)
        for j in range(n):
            u = j / (n - 1); z = 1.62 + (zt - 1.62) * u; x = x0 + (c - x0) * pull * u * u + sl * u + am * math.sin(ph + 5.2 * u) * u + fly * u ** 3; q = O + rt * x + D * (dep(x, z) - off - .002 * math.sin(ph * 2 + 4 * u)) + Z * z; s.points[j].co = (*q, 1); s.points[j].radius = 1 - .5 * u ** 3
    o = bpy.data.objects.new("ins60_hair", cu); sc.collection.objects.link(o); m = bpy.data.materials.new("ins60_hair"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); h = nt.nodes.new("ShaderNodeBsdfPrincipled"); h.inputs["Base Color"].default_value = (.030, .016, .010, 1); h.inputs["Roughness"].default_value = .38; h.inputs["Specular IOR Level"].default_value = .6; ou = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(h.outputs[0], ou.inputs["Surface"]); cu.materials.append(m)
    bone = DB.bn("Spine2"); bm = her.rig.matrix_world @ her.rig.pose.bones[bone].matrix; inv = bm.inverted()
    for f in range(F0, F1 + 1): sc.frame_set(f); o.matrix_world = (her.rig.matrix_world @ her.rig.pose.bones[bone].matrix) @ inv; o.rotation_mode = "QUATERNION"; o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)
    for q in H: q.hide_render = True; q.hide_viewport = True
    sc.frame_set(F0)


def note():
    O, D = Vector(SET["place"]), Vector((*SET["dir"], 0)).normalized(); rt = D.cross(Z); yaw = lambda v: math.atan2(v.y, v.x); fr = list(range(F0, F1 + 1)); n = len(fr) - 1
    her = Man(rig_of("follow3"), O, yaw(D)); a = Man(rig_of(SET["out"]), O - rt * SET["side"][0] + D * SET["side"][2], yaw(D + rt * .25)); b = Man(rig_of(SET["in"]), O + rt * SET["side"][1] + D * SET["side"][2], yaw(D - rt * .25)); P = lambda x, d, z: O + rt * x + D * d + Z * z
    pap = matte("ins60_paper", (.80, .74, .60), .9); w_, h_ = .034, .024                                       # a sheet folded in four, 68 x 48 mm, its leaves a little open
    V = []; F = []
    for k, (t0, t1) in enumerate(((0, .0012), (.0016, .0045), (.0024, .0080), (.0030, .0105)) if not SET.get("leaves") else [(.0019 * q, .0019 * q + .0012 + .0011 * q) for q in range(SET["leaves"])]):      # (S6.1: thicker)
        if k == 0: w_, h_ = w_ * SET.get("size", 1), h_ * SET.get("size", 1)
        i = len(V); V += [(-w_, -h_, t0), (w_, -h_, t1 * .6), (w_, h_ - .001 * k, t1), (-w_, h_, t0 + .0004 * k)]; V += [(x, y, z + .00035) for x, y, z in V[i:i + 4]]; F += [(i, i + 1, i + 2, i + 3), (i + 4, i + 7, i + 6, i + 5), (i, i + 4, i + 5, i + 1), (i + 1, i + 5, i + 6, i + 2), (i + 2, i + 6, i + 7, i + 3), (i + 3, i + 7, i + 4, i)]
    pn = mesh("ins60_note", V, F, pap); pn.rotation_mode = "QUATERNION"; hold = SET["take"]; keep = None
    B2 = b.b; best = None                                                   # thumb and forefinger of the taking hand: how far each bends for the tips to meet, 7 mm apart
    for x1 in range(20, 75, 9):
        for x2 in range(20, 75, 9):
            for h1 in range(-10, 41, 10):
                for h2 in range(0, 61, 10):
                    B2.reset(); [B2.flex("Left", "Index", k, v) for k, v in ((1, x1), (2, x2), (3, x2 * .55))]; [B2.flex("Left", "Thumb", k, v) for k, v in ((1, h1), (2, h2), (3, h2 * .8))]; g = abs((B2.tail("LeftHandIndex3") - B2.tail("LeftHandThumb3")).length - .007) + .00006 * (h1 * h1 / 10 + h2 + max(0, x1 - 50))
                    if best is None or g < best[0]: best = (g, x1, x2, h1, h2)
    print("INS60 pinch", best, flush=True); _, x1, x2, h1, h2 = best
    for i, f in [(0, None)] * 30 + list(enumerate(fr)):
        s = math.sin(i / n * math.pi * .9); her.b.reset(); her.b.basis[DB.bn("Hips")] = her.b.basis[DB.bn("Hips")].copy(); her.lean("Spine", D, 1.6 * s); her.lean("Spine2", Z, 2.0 * s)
        for sd, g in (("Left", -1), ("Right", 1)): S = her.rig.matrix_world @ her.b.head(f"{sd}Arm"); her.arm(sd, S + D * .36 - Z * .24 + rt * g * .02, S - Z * .5 + rt * g * .25, D + Z * .1, -Z)
        ia = sm(i / hold[0]) - .95 * sm((i - hold[1]) / (n + 3 - hold[1])); ib = sm((i - 2) / (hold[0])) - 1.0 * sm((i - hold[1] - 1) / (n + 3 - hold[1] - 1)); cl = sm((i - hold[0]) / 5.); op = sm((i - hold[1] + 2) / 4.)
        a.b.reset(); a.hang("Left", D); a.lean("Spine2", Z, 6); b.b.reset(); b.hang("Right", D); b.lean("Spine2", Z, -6)
        ya = (rt + Z * .10 - D * .05 - (D * .55 + Z * .35) * (1 - ia)).normalized(); T = P(-.030, SET["depth"], SET["z"]); st = P(-.030 - SET["travel"], SET["depth"] + .02, SET["z"] - .05); T = st.lerp(T, ia); w = T - ya * .17
        for _ in range(5):
            q = dict(a.b.basis); ra = a.arm("Right", w, P(-.42, -.40, SET["z"] - .32), ya, (D * .75 - Z * .66), {"Index": (16, 12 - 6 * op, 8), "Middle": (24, 18 - 8 * op, 10), "Ring": (36, 40, 24), "Pinky": (42, 44, 26)}, 20 - 10 * op); e = T - (a.tip("Right", "Index") + a.tip("Right", "Middle")) / 2; w += clip(e); a.b.reset(q) if _ < 4 else None
        yb = (-rt + Z * .06 - D * .04 - (D * .55 + Z * .45) * (1 - ib)).normalized(); T2 = P(.004, SET["depth"], SET["z"] + .002); st2 = P(.004 + SET["travel"], SET["depth"] + .02, SET["z"] - .10); T2 = st2.lerp(T2, ib); w = T2 - yb * .15 - Z * .03; o_ = .42 + .58 * cl
        for _ in range(7):
            q = dict(b.b.basis); rb = b.arm("Left", w, P(.42, -.40, SET["z"] - .36), yb, (Z * .86 + D * .45), {"Index": (x1 * o_, x2 * o_, x2 * .55 * o_), "Middle": (14 + 40 * cl, 18 + 34 * cl, 10 + 12 * cl), "Ring": (18 + 44 * cl, 22 + 36 * cl, 12 + 12 * cl), "Pinky": (20 + 48 * cl, 24 + 36 * cl, 12 + 12 * cl)}, 0); b.b.flex("Left", "Thumb", 1, h1 * o_); b.b.flex("Left", "Thumb", 2, h2 * o_); b.b.flex("Left", "Thumb", 3, h2 * .8 * o_)
            e2 = T2 - (b.tip("Left", "Index") + b.tip("Left", "Thumb")) / 2; w += clip(e2); b.b.reset(q) if _ < 6 else None
        if f is None: continue
        a.rec.add(); b.rec.add(); her.rec.add()
        def frame(m, sd):
            y, nn, t = m.b.palm(sd); q3 = m.rig.matrix_world.to_3x3(); return (q3 @ y).normalized(), (q3 @ nn).normalized(), (q3 @ t).normalized()
        y, nn, t = frame(a, "Right"); tipa = (a.tip("Right", "Index") + a.tip("Right", "Middle")) / 2; Ma = Matrix((y, t, y.cross(t))).transposed().to_4x4(); Ma.translation = tipa + y * .012 + nn * .004
        y2, n2, t2 = frame(b, "Left"); Mb = Matrix((y2, t2, y2.cross(t2))).transposed().to_4x4(); Mb.translation = (b.tip("Left", "Index") + b.tip("Left", "Thumb")) / 2
        if i <= hold[1]: Mn = Ma; rel = Mb.inverted() @ Ma
        else: Mn = Mb @ rel
        pn.location, pn.rotation_quaternion = Mn.translation, Mn.to_quaternion(); pn.keyframe_insert("location", frame=f); pn.keyframe_insert("rotation_quaternion", frame=f)
        if i % 6 == 0: print("INS60 note", f, "reach", round(ra, 2), round(rb, 2), "miss", round(e.length * 1000, 1), round(e2.length * 1000, 1), "pinch mm", round((b.tip("Left", "Index") - b.tip("Left", "Thumb")).length * 1000, 1), flush=True)
    for m in (her, a, b): m.rec.write(fr)
    strands(her, O, D, rt)
    L = P(*SET["cam_at"]); camera(L, P(*SET["cam_to"]), SET["lens"], (P(-.02, SET["depth"], SET["z"]) - L).length, SET["fstop"], rt * SET.get("drift", 0)); points([(a, "Right"), (b, "Left")])


def band():
    """her left hand comes down over the new lead's right one (sideways, the thumb up, as they hold): the pale band where her ring was, his signet beside it"""
    O, D = Vector(SET["place"]), Vector((*SET["dir"], 0)).normalized(); rt = D.cross(Z); yaw = lambda v: math.atan2(v.y, v.x); fr = list(range(F0, F1 + 1)); n = len(fr) - 1; z0 = SET["z"]; P = lambda x, d, z: O + rt * x + D * d + Z * z
    him, her = Man(rig_of(SET["lead"]), O - rt * .50 + D * .16, yaw(rt)), Man(rig_of("follow3"), O + rt * .50 + D * .02, yaw(-rt))
    for i, f in [(0, None)] * 30 + list(enumerate(fr)):
        u = sm((i + 5) / 19.); s = math.sin(i / n * 2.6); him.b.reset(); her.b.reset(); him.hang("Left", rt); her.hang("Right", -rt); him.lean("Spine", D, .8 * s); her.lean("Spine", D, -.8 * s)
        ya = (rt + Z * .04 + D * .10).normalized(); T = P(.030, .0, z0 - .004 * u); w = T - ya * .17
        for _ in range(6):
            q = dict(him.b.basis); ra = him.arm("Right", w, P(-.45, -.10, z0 - .35), ya, (D + Z * .10), {"Index": (12 + 6 * u, 14, 8), "Middle": (14 + 6 * u, 16, 9), "Ring": (16 + 6 * u, 18, 10), "Pinky": (18 + 6 * u, 20, 11)}, 4); e = T - him.tip("Right", "Index"); w += clip(e); him.b.reset(q) if _ < 5 else None
        yb = (-rt - Z * .10 + D * .42).normalized(); T2 = P(SET["on"][0] + .045 * (1 - u), SET["on"][1] - .02 * (1 - u), z0 + SET["on"][2] + .085 * (1 - u)); w = T2 - yb * .17 + Z * .02
        for _ in range(6):
            q = dict(her.b.basis); rb = her.arm("Left", w, P(.45, -.10, z0 - .40), yb, (-Z + D * .05), {"Index": (4 + 10 * u, 10 + 12 * u, 6 + 6 * u), "Middle": (5 + 11 * u, 11 + 13 * u, 6 + 6 * u), "Ring": (6 + 12 * u, 12 + 13 * u, 7 + 6 * u), "Pinky": (6 + 13 * u, 13 + 13 * u, 7 + 6 * u)}, 8); e2 = T2 - (her.tip("Left", "Middle") + her.tip("Left", "Ring")) / 2; w += clip(e2); her.b.reset(q) if _ < 5 else None
        if f is None: continue
        him.rec.add(); her.rec.add()
        if i % 6 == 0: print("INS60 band", f, "reach", round(ra, 2), round(rb, 2), "miss", round(e.length * 1000, 1), round(e2.length * 1000, 1), flush=True)
    for m in (him, her): m.rec.write(fr)
    L = P(*SET["cam_at"]); camera(L, P(*SET["cam_to"]), SET["lens"], (P(.03, -.03, z0 + .02) - L).length, SET["fstop"], rt * SET.get("drift", 0)); points([(him, "Right"), (her, "Left")])


def clock():
    """the hall's clock, close"""
    L, T = Vector(SET["cam"][0]), Vector(SET["cam"][1]); camera(L, T, SET["lens"], (T - L).length, SET["fstop"], SET.get("move")); from bpy_extras.object_utils import world_to_camera_view as wcv
    sc = bpy.context.scene; H = {}
    for f in range(F0, F1 + 9): sc.frame_set(min(f, F1)); H[f] = []
    p = R_ / f"renders/m5/look60/pts/{SETF.split('_')[1]}.json"; p.write_text(json.dumps({"hands": H, "heads": {}})); C = {}
    for f in (F0, F1): sc.frame_set(f); bpy.context.view_layer.update(); c, e = wcv(sc, ST["cam60"], T), wcv(sc, ST["cam60"], T + Z * .62); C[f] = [round(c.x * 1920), round((1 - c.y) * 1080), round((e.y - c.y) * 1080)]
    print("INS60 clock at", C, flush=True); (R_ / f"scratch/m5_review/r60/clock_{SETF}.json").write_text(json.dumps(C))


def phone():
    """her phone on a chair at the floor's edge: somebody calls (the name blurred); it buzzes itself a little across the velvet, the dancing goes on behind it"""
    sc = bpy.context.scene; CH = [o for o in bpy.data.objects if "chair_" in o.name and o.type == "MESH" and not o.hide_render]
    if not any(o.name.endswith(SET["chair"]) for o in CH): print("INS60 chairs", [(o.name, [round(v, 2) for v in o.matrix_world.translation], round(math.degrees(o.matrix_world.to_euler().z))) for o in CH], flush=True)
    c = next(o for o in CH if o.name.endswith(SET["chair"])); W = c.matrix_world.copy(); print("INS60 chair", c.name, [round(v, 2) for v in W.translation], round(math.degrees(W.to_euler().z)), flush=True)
    a_, h_ = .0735 / 2, .1525 / 2; r_ = .011; t_ = .0082
    def slab(name, a, h, z0, z1, r, mat):
        ring = [(sx * (a - r) + r * math.cos(q), sy * (h - r) + r * math.sin(q)) for sx, sy, q0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for q in [math.radians(q0 + k * 11.25) for k in range(9)]]; n = len(ring)
        return mesh(name, [(x, y, z0) for x, y in ring] + [(x, y, z1) for x, y in ring], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], mat)
    body = matte("ph_body", (.012, .012, .014), .22); body.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = .3; o = slab("ph60", a_, h_, 0, t_, r_, body)
    m = bpy.data.materials.new("ph_screen"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(str(R_ / "renders/m5/look62/phone/screen.png")); nt.links.new(im.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = SET.get("glow", 2.0); b.inputs["Base Color"].default_value = (.004, .004, .005, 1); b.inputs["Roughness"].default_value = .08
    a2, h2 = a_ - .0024, h_ - .0024; s = mesh("ph60_screen", [(-a2, -h2, t_ + .0002), (a2, -h2, t_ + .0002), (a2, h2, t_ + .0002), (-a2, h2, t_ + .0002)], [(0, 1, 2, 3)], m); uv = s.data.uv_layers.new(name="uv")
    for l, q in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))): l.uv = q
    s.parent = o; L, T = W @ Vector(SET["cam_at"]), W @ Vector(SET["cam_to"]); at = Vector(SET["on"]); d = (W.inverted() @ L - at); yaw = math.atan2(-d.y, -d.x) - math.pi / 2 + math.radians(SET.get("turn", 12)); import random as _r; rr = _r.Random(json.loads((R_ / "config/seeds.json").read_text()).get("main", 41))
    o.rotation_mode = "XYZ"; run = 0
    for i, f in enumerate(range(F0, F1 + 9)):
        on = (i % SET["buzz"][1]) < SET["buzz"][0]; run += on; k = (1 if i % 2 else -1) * on
        X = W @ Matrix.Translation(at + Vector((.00011 * run + .0006 * k, .00005 * run + .0004 * k * rr.uniform(-1, 1), .0003 * on))) @ Matrix.Rotation(yaw + math.radians(.10 * run + .55 * k), 4, "Z"); o.location = X.translation; o.rotation_euler = X.to_euler(); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
    F_ = W @ at; camera(L, T, SET["lens"], (F_ - L).length, SET["fstop"], SET.get("move")); from bpy_extras.object_utils import world_to_camera_view as wcv; Q = {}
    for f in range(F0, F1 + 1): sc.frame_set(f); bpy.context.view_layer.update(); Q[f] = [[round(p_.x * 1920, 1), round((1 - p_.y) * 1080, 1)] for p_ in (wcv(sc, ST["cam60"], s.matrix_world @ v.co) for v in s.data.vertices)]
    (R_ / f"scratch/m5_review/r62/screen_{SETF}.json").write_text(json.dumps(Q)); (R_ / f"renders/m5/look60/pts/{SETF.split('_')[1]}.json").write_text(json.dumps({"hands": {f: [] for f in range(F0, F1 + 9)}, "heads": {}})); print("INS60 screen at", Q[F0], Q[F1], flush=True)


_base = base
def base():
    sc = bpy.context.scene; f = sc.frame_current; _base(); {"feed": feed, "dj": dj, "note": note, "band": band, "clock": clock, "phone": phone}[MODE](); sc.frame_set(f); bpy.context.view_layer.update()      # (back to the frame being rendered: the first one came out in the last pose)


_render = render
def render(**k):
    r = bpy.context.scene
    if ST and ST.get("cam60"): r.camera = ST["cam60"]
    f = r.frame_current_final if hasattr(r, "frame_current_final") else r.frame_current
    pass
    return _render(**k)


_put = put
def put(name, V):
    _put(name, V); r = bpy.context.scene; r.camera = ST["cam60"]
    if os.environ.get("CPU60"): r.cycles.device = "CPU"; r.cycles.denoiser = "OPENIMAGEDENOISE"; r.render.resolution_percentage = 50        # (a test while the card is busy)
    if ST.get("feed"):
        p = R_ / FEED / f"{r.frame_current:04d}.png"; ST["feed"].image = bpy.data.images.load(str(p), check_existing=True); ST["feed"].image.colorspace_settings.name = "sRGB"
    bpy.context.view_layer.update()


M.bpy = Px(bpy, ops=Px(bpy.ops, render=Px(bpy.ops.render, render=render)))
M.main()
