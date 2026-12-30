"""ins64.py --mode street|horizon|field|face|cut --set <name> <look51.py's options>: the breakdown's shots nobody had built (S9.1, S9.3, S9.4, S9.6), staged on r60/ins60.py's frame:
  street   the hall from outside, from over the pavement: its brick wall (never built: a black box), the tall windows with the copies dancing behind them
  horizon  through the arched window at the end of the balcony: roofs, fields, a windowless building on the horizon (a model at 1 : 8, 80 m off, inside the scene's sky)
  field    the same building from over the field
  face     the DJ from the side, lit by the laptop's green status page
  cut      a shot as it is, things hidden ("hide")"""
from pathlib import Path
_R = Path('/home/antiai-aiclub/Projects/sugar-push'); _s = (_R / "blender/shotfix/inserts/ins60.py").read_text()
_new = '''
def seedr(k): import random as _r; return _r.Random(json.loads((R_ / "config/seeds.json").read_text()).get("main", 41) * 1000 + k)


def none_seen(): (R_ / f"renders/m5/look60/pts/{SETF.split('_')[1]}.json").write_text(json.dumps({"hands": {f: [] for f in range(F0, F1 + 9)}, "heads": {}}))


def cam_of(): c, t = (Vector(v) for v in SET["cam"]); camera(c, t, SET["lens"], SET.get("focus", (t - c).length), SET["fstop"], SET.get("move"))


def street():
    K = BR.K; K.into(BR.C["exterior"]); LW, UW, X = BR.LAY["lower_windows"], BR.LAY["upper_windows"], BR.X1 + BR.T; w, (z0, z1) = LW["width"] / 2, LW["z"]; r = UW["width"] / 2
    st = K.mat("hall_stone", "#8a8478", .55); b = K.B([K.brick_mat("hall_brick", "#6a4030", "#5c564e", rough=.5), st]); op = [(c - w, c + w, z0, z1, False) for c in LW["E"]] + [(c - r, c + r, UW["sill_z"], UW["spring_z"] + r, True) for c in UW["E"]]
    BR.wall_run(b, "y", X, 1, (-20., 20.), op, zlo=-5.2, zhi=11.5, mi_lo=0, mi_hi=0, z_split=-99., thick=.10)
    for c in LW["E"]: b.box((X + .13, c, z0 - .07), (.24, 2 * w + .3, .13), 1); b.box((X + .115, c, z1 + .13), (.05, 2 * w + .36, .26), 1)
    for c in UW["E"]: b.box((X + .13, c, UW["sill_z"] - .07), (.22, 2 * r + .3, .13), 1)
    b.box((X + .13, 0, 4.75), (.12, 40., .22), 1); b.rod((X + .19, SET.get("pipe", 0.), -5.2), (X + .19, SET.get("pipe", 0.), 11.4), .055, 1); b.obj("hall_street_front")
    g_, gl = BR.OBJ.get("hall_window_glass"), next((o for o in bpy.data.objects if "glass_E3" in o.name), None)
    if g_ and gl: g_.data = g_.data.copy(); g_.data.materials.clear(); g_.data.materials.append(gl.data.materials[0])         # (its fog looks like smoke from out here)
    for i, (p, t, e) in enumerate(SET.get("lamps", [])): K.spot(f"street64_{i}", tuple(p), tuple(t), e, "#dfe8ff", 100, group="street", blend=.8, radius=.25, shadow=True, volume=0.)
    none_seen(); cam_of()


def land(y0):
    """the country behind the hall: roofs, fields, the building; all at 1 : 8, beyond y0"""
    K = BR.K; K.into(BR.C["exterior"]); q = seedr(1); g = -5.2; b = K.B([K.mat("roof64", "#15161a", .8), K.mat("wall64", "#2a2622", .85), K.emit_mat("win64", "#ffc27a", 1.3, "street"), K.mat("field64", "#1d1a14", .9), K.mat("dc64", "#a4a8ac", .6), K.mat("dcd64", "#5a5e64", .6), K.emit_mat("flood64", "#e8f0ff", 9., "street"), K.emit_mat("red64", "#ff2018", 12., "street"), K.mat("road64", "#24262a", .4)])
    b.box((0, y0 - 45, g - .3), (170, 90, .1), 3)
    if SET.get("sky", 0): K.area("sky64", (0, y0 - 40, 26.), (0, y0 - 46, g), SET["sky"], 60., "#9ab0d8", group="street", size_y=60., shadow=True, volume=0.)      # (the town's glow off the clouds)
    if SET.get("roofs", 1):
        for i in range(70):
            x, y = q.uniform(-26, 26), y0 - 8 - 22 * q.random() ** .8; h = q.uniform(1.5, 3.4) * (1.15 if y > y0 - 14 else 1.); sx, sy = q.uniform(1.5, 3.2), q.uniform(1.5, 3.); b.box((x, y, g + h / 2), (sx, sy, h), 1); b.box((x, y, g + h + .05), (sx + .12, sy + .12, .1), 0)
            for k in range(3):
                if q.random() < .3: b.box((x + q.uniform(-.35, .35) * sx, y + sy / 2 + .006, g + h * q.uniform(.35, .8)), (.13, .01, .19), 2)
    for k in range(150): b.box((0, y0 - 31 - k * .36, g - .24), (170, .15, .07), 3)                                     # (furrows)
    X, Y, L, H, D = SET.get("dc", [2., y0 - 72, 34., 3.0, 9.]); f = Y + D / 2
    b.box((X, Y, g + H / 2), (L, D, H), 4)
    for k in range(int(L / .55) + 1): b.box((X - L / 2 + k * .55, f + .02, g + H / 2), (.07, .06, H), 5)                       # (ribs; not one window)
    b.box((X, f + .03, g + H - .14), (L + .1, .1, .26), 5); b.box((X - L * .31, f + .06, g + .3), (.9, .12, .6), 5)
    for k in range(17): b.box((X - L / 2 + 1.2 + k * (L - 2.4) / 16, Y + 1.5, g + H + .32), (1.35, 1.9, .62), 5); b.cyl((X - L / 2 + 1.2 + k * (L - 2.4) / 16, Y + 1.5, g + H + .66), .5, .08, 4, segs=16)
    for k in range(9):
        x = X - L / 2 + 1. + k * (L - 2.) / 8; b.box((x, f + .16, g + H * .8), (.34, .1, .08), 6); s = K.spot(f"flood64_{k}", (x, f + .55, g + H * .8), (x, f - .05, g), SET.get("flood", 55.), "#e4edff", 130, group="street", blend=1., radius=.08, shadow=True, volume=0.); ST.setdefault("floods", []).append(s)
    for x in (X - L / 2, X, X + L / 2): b.rod((x, Y, g + H), (x, Y, g + H + 1.5), .03, 5); b.ball((x, Y, g + H + 1.55), .10, 7)
    for k in range(60): b.rod((X - L * .75 + k * L * 1.5 / 59, f + 2.6, g - .2), (X - L * .75 + k * L * 1.5 / 59, f + 2.6, g + .32), .012, 5, segs=4)
    b.box((X, f + 2.6, g + .32), (L * 1.5, .012, .012), 5); b.box((0, f + 4.2, g - .19), (170, 1.1, .02), 8); b.obj("land64")


def horizon():
    """(the balcony's own end window has its blind down: a window like the hall's tall ones stands outside the end wall, the camera behind it)"""
    land(BR.Y0 - 4.); K = BR.K; K.into(BR.C["exterior"]); y = BR.Y0 - 3.2; w = .65; z0, z1 = .95, 3.55; fr = K.mat("window_frame", "#2a2022", .6); b = K.B([K.mat("plum64", "#33141f", .8), fr])
    b.box((-3.65, y - .15, 2.2), (6., .3, 6.), 0); b.box((3.65, y - .15, 2.2), (6., .3, 6.), 0); b.box((0, y - .15, z0 - .8), (1.31, .3, 1.6), 0); b.box((0, y - .15, z1 + .8), (1.31, .3, 1.6), 0)
    for zz in (z0, z1): b.box((0, y + .03, zz), (2 * w + .1, .08, .09), 1)
    for x in (-w, w): b.box((x, y + .03, (z0 + z1) / 2), (.09, .08, z1 - z0), 1)
    b.box((0, y - .13, z0 + (z1 - z0) * SET.get("bar", .62)), (2 * w, .07, .06), 1); zb = z0 + (z1 - z0) * SET.get("bar", .62); b.box((0, y - .13, (zb + z1) / 2), (.05, .05, z1 - zb), 1); b.box((0, y + .08, z0 - .03), (2 * w + .2, .18, .05), 1); b.obj("window64")
    d = K.B([K.fabric_mat("velvet", "velvet", "velvet_faded", BR.YEAR["fade"], BR.YEAR["dust"] * .5, sheen=.7, seed=3.)])
    for s_ in (-1, 1): BR.drape(d, "x", y + .06, *sorted((s_ * (w + .55), s_ * (w - .22))), z0 - .9, z1 + .22, 7, .07, normal=1, tie=s_ * (w + .3))
    d.obj("drapes64"); K.area("room64", (.9, y + 2.6, 3.4), (0, y, 1.9), SET.get("room", 14.), 1.2, "#ffb878", group="street", size_y=.8, shadow=True, volume=0.)
    for o in bpy.data.objects:
        if o.name.startswith("bal_") and "sky_dome" not in o.name and not any(k in o.name for k in ("land64", "window64", "drapes64", "room64", "flood64")) and o.type == "MESH": o.hide_render = True
    none_seen(); cam_of()


def field():
    land(BR.Y0 - 1.); none_seen(); cam_of()


def cut():
    none_seen()
    for o in bpy.data.objects:
        if any(k in o.name for k in SET["hide"]): o.hide_render = True; print("INS64 hidden", o.name, flush=True)


def face():
    BP = BR.POINTS; tz = BP["dj_laptop_screen"][2] - .33; X, Y = -3.4, 17.15; scr = BR.OBJ["laptop_screen"]; par = bpy.data.collections.new("ins64"); bpy.context.scene.collection.children.link(par)
    src = DB.link_people([SET["fig"]])[SET["fig"]]; coll, rig = DB.local_copy(src, "ins64_dj", par); b = DB.Body(rig); b.reset(); DB.scale_arms(rig, b, {"upper": .186, "fore": .146}); m = Man(rig, (X + SET["at"][0], 17.75 + SET["at"][1], 1.0), math.radians(SET["yaw"])); d = math.radians(SET["yaw"]); fw = Vector((math.cos(d), math.sin(d), 0)); rt = fw.cross(Z)
    # the laptop by itself, turned to him and a little to the camera
    piv = Vector((X + .42, Y + .02, tz)); T = Matrix.Translation(Vector((SET["laptop"][0], SET["laptop"][1], tz))) @ Matrix.Rotation(math.radians(SET["laptop"][2]), 4, "Z") @ Matrix.Translation(-piv)
    bo = bpy.data.objects["dj_booth"] if "dj_booth" in bpy.data.objects else next(o for o in bpy.data.objects if o.name.endswith("dj_booth")); import bmesh; bm = bmesh.new(); bm.from_mesh(bo.data); seen = set(); W = bo.matrix_world; n = 0
    for v0 in bm.verts:
        if v0 in seen: continue
        isl, st = [], [v0]; seen.add(v0)
        while st:
            v = st.pop(); isl.append(v)
            for e in v.link_edges:
                o = e.other_vert(v)
                if o not in seen: seen.add(o); st.append(o)
        c = W @ (sum((v.co for v in isl), Vector()) / len(isl))
        if abs(c.x - piv.x) < .06 and tz + .05 < c.z and abs(c.y - piv.y) < .2:
            n += 1
            for v in isl: v.co = W.inverted() @ (T @ (W @ v.co))
    bm.to_mesh(bo.data); bm.free(); scr.matrix_world = T @ scr.matrix_world
    for o in bpy.data.objects:
        if o.name.startswith("laptop_light"): o.matrix_world = T @ o.matrix_world
        if o.type == "LIGHT" and o.name.startswith("laptop_light_cut"): o.data.energy *= SET.get("green", 1.)
    im = bpy.data.images.load(str(R_ / SET["page"])); mt = bpy.data.materials.new("page64"); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear(); tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = im; em = nt.nodes.new("ShaderNodeEmission"); ou = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(tx.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], ou.inputs[0]); em.inputs[1].default_value = SET.get("screen", 1.)
    scr.data = scr.data.copy(); scr.data.materials.clear(); scr.data.materials.append(mt); print("INS64 laptop parts", n, "screen", [round(v, 3) for v in scr.matrix_world.translation], [tuple(round(x, 2) for x in l.uv) for l in scr.data.uv_layers.active.data] if scr.data.uv_layers else "no uv", flush=True)
    for f in range(F0, F1 + 1):
        u = (f - F0) / (F1 - F0); br = math.sin(u * math.pi * 1.1); m.b.reset(); m.lean("Spine", rt, -5 - .5 * br); m.lean("Spine1", rt, -5); m.lean("Spine2", rt, -3 + .4 * br); m.lean("Neck", Z, SET["head"][0] * .4 + 1.5 * u); m.lean("Head", Z, SET["head"][0] * .6 + 2. * u); m.lean("Neck", rt, SET["head"][1]); m.lean("Head", rt, SET["head"][1])
        for sd, s_ in (("Left", -1), ("Right", 1)):
            S = m.rig.matrix_world @ m.b.head(f"{sd}Arm"); w = Vector((S.x, S.y, tz + .055)) + fw * .30 + rt * s_ * .02; r = m.arm(sd, w, S + rt * s_ * .4 - Z * .4, fw * .95 - rt * s_ * .25 - Z * .1, -Z, (14, 16, 10), 8)
        m.rec.add()
    print("INS64 reach", round(r, 3), "head", [round(v, 3) for v in m.rig.matrix_world @ m.b.head("Head")], flush=True); m.rec.write(list(range(F0, F1 + 1)))
    for o in bpy.data.objects:
        if "dj_monitor" in o.name and SET.get("no_monitor", 1): o.hide_render = True
        if o.name.startswith(("bal_dj_lamp", "dj_lamp")) and SET.get("no_lamp", 1): o.hide_render = True
    cam_of(); points([(m, "Right")]); from bpy_extras.object_utils import world_to_camera_view as wcv; sc = bpy.context.scene; Q = {}
    for f in range(F0, F1 + 1): sc.frame_set(f); bpy.context.view_layer.update(); uv = scr.data.uv_layers.active.data; Q[f] = [[round(uv[l].uv.x), round(uv[l].uv.y), *(lambda p: (round(p.x * 1920, 2), round((1 - p.y) * 1080, 2)))(wcv(sc, ST["cam60"], scr.matrix_world @ scr.data.vertices[scr.data.loops[l].vertex_index].co))] for l in scr.data.polygons[0].loop_indices]
    (R_ / f"scratch/m5_review/r64/corners_{SETF}.json").write_text(json.dumps(Q)); print("INS64 corners", Q[F0], flush=True)


_base = base
'''
_s = _s.replace("scratch/m5_review/r60/ins60.json", "scratch/m5_review/r64/ins64.json").replace("\n_base = base\n", _new, 1).replace('"phone": phone}', '"phone": phone, "street": street, "horizon": horizon, "field": field, "face": face, "cut": cut}')
_s = _s.replace('r = bpy.context.scene; r.camera = ST["cam60"]', 'r = bpy.context.scene; r.camera = ST.get("cam60") or r.camera')
_host = """
_sid = sys.argv[sys.argv.index("--shot") + 1]
if SET.get("cam") and M.CAMS["shots"][_sid]["status"] == "paper":          # (a shot on paper hosts itself: the camera given here, the copies on the floor)
    _p = M.AN["placeholders"].setdefault(_sid, {}); [_p.pop(k, None) for k in ("camera_rel", "card")]; _p.update(camera={"loc": SET["cam"][0], "target": SET["cam"][1], "lens": SET["lens"]}, people=SET.get("people", True))
M.main()"""
_i = _s.rindex("M.main()"); _s = _s[:_i] + _host + _s[_i + 8:]
assert _s.count('"cut": cut') == 1 and "def street" in _s
exec(compile(_s, "ins64", "exec"))
