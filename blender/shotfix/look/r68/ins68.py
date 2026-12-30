"""ins68.py --mode corridor --set corridor_S11.5 <look51.py's options>: the corridor that wasn't there (S11.5), staged on r64/ins64.py's frame: the hall's own door, card and EXIT sign carried to the far end of a passage in the hall's own
plum, carpet and wall lamps; the camera walks towards it and it moves away faster than that ("far": its distance from the hall's wall on the first and the last frame)"""
from pathlib import Path
_P = Path('/home/antiai-aiclub/Projects/sugar-push'); _t = (_P / "scratch/m5_review/r64/ins64.py").read_text(); assert _t.count("scratch/m5_review/r64/ins64.json") == 1 and _t.count("\n_base = base\n'''") == 1
_c = '''
def corridor():
    K = BR.K; K.into(BR.C["props"]); X, Y0, Z0 = 6.02, BR.Y0, BR.PZ; w, h = SET["width"] / 2, SET["height"]; a, b_ = SET["far"]; L = b_ + 6.; q = seedr(68); m_ = lambda *k: next((m for m in bpy.data.materials if any(m.name.replace("bal_", "").startswith(x) for x in k)), None)
    plum = m_("wall_lower", "plum", "wall_plum") or K.paint_mat("plum68", "#4a1e2e", "#5a3a3e", BR.YEAR["fade"], BR.YEAR["stain"], z_top=3., seed=68.); ceil = K.paint_mat("ceil68", "#4a4038", "#6a5e52", BR.YEAR["fade"], BR.YEAR["stain"], z_top=3.2, seed=69.)
    print("INS68 wall", plum.name, flush=True); trim = K.mat("door_trim68", "#24181a", .5); gilt = K.mat("sconce68", "#8a6a34", .4, metal=.7); cream = K.mat("candle68", "#d8cdb8", .7)
    lit = {"on": K.emit_mat("bulb68", "#ffb468", 18., "hall"), "led": K.emit_mat("led68", "#cfe0ff", 18., "hall"), "out": K.mat("dead68", "#5a5048", .3)}; b = K.B([plum, ceil, trim, K.carpet_mat("carpet68", BR.YEAR)])
    for s_ in (-1, 1):
        b.box((X + s_ * (w + .1), Y0 - L / 2, Z0 + h / 2), (.2, L, h), 0); b.box((X + s_ * (w - .012), Y0 - L / 2, Z0 + .09), (.025, L, .18), 2); b.box((X + s_ * (w - .015), Y0 - L / 2, Z0 + .98), (.03, L, .06), 2)
    b.box((X, Y0 - L / 2, Z0 + h + .05), (2 * w + .4, L, .1), 1); b.box((X, Y0 - L / 2, Z0 - .05), (2 * w + .4, L, .1), 3); b.box((X, Y0 + .1, Z0 + h / 2), (2 * w + .4, .2, h), 0); b.obj("corridor68")
    g = K.B([gilt, cream, *lit.values()]); mi = {"on": 2, "led": 3, "out": 4}; n = int(L / SET["every"])
    for i in range(n):
        s_ = 1 if i % 2 else -1; y = Y0 - 1.9 - i * SET["every"]; st = q.choices(["on", "led", "out"], [5, 3, 2])[0] if i > 1 else "on"; P0 = Vector((X + s_ * (w - .02), y, 1.98 + Z0)); out = Vector((-s_, 0, 0)); g.ball(tuple(P0), 1., 0, scale=(.03, .09, .16))
        for k in (-1, 1):
            t = P0 + out * .16 + Vector((0, k * .14, .07)); g.rod(P0 + out * .02, t, .011, 0, segs=6); g.cyl(tuple(t + Vector((0, 0, .06))), .017, .12, 1, segs=8); g.ball(tuple(t + Vector((0, 0, .15))), .021, mi[st], scale=(1, 1, 1.7))
        if st != "out": K.point(f"sconce68_{i}", tuple(P0 + out * .30 + Vector((0, 0, .22))), SET["sconce"], "#ffb468" if st == "on" else "#cfe0ff", radius=.06, cutoff=7., volume=.2)
    g.obj("sconces68"); K.box("end68", (X, Y0 - .19, Z0 + h / 2), (2 * w + .3, .1, h), plum)
    e = bpy.data.objects.new("far68", None); bpy.context.scene.collection.objects.link(e); mv = []; bpy.context.view_layer.update()
    for o in list(bpy.data.objects):
        k = o.name.replace("bal_", "").split(".")[0]
        if k in ("lobby", "lobby_bulb"): o.hide_render = True
        if k in ("door_hinge", "door_frame", "exit_box", "exit_face", "exit_text", "exit_glow", "end68") and o.parent is None: M_ = o.matrix_world.copy(); o.parent = e; o.matrix_parent_inverse = Matrix(); o.matrix_world = M_; mv.append(o.name)
    print("INS68 carried", mv, flush=True); assert len(mv) == 7, mv
    def tick(f):
        u = min(max((f - F0) / (F1 - F0), 0.), 1.); e.location.y = -(a + (b_ - a) * (u * u * (3 - 2 * u) * .5 + u * .5)); c = ST["cam60"]; c.animation_data_clear(); c.matrix_world = cam_mat(Vector(SET["cam"][0]) + Vector(SET["move"]) * u, SET["cam"][1]); print("INS68 tick", f, round(e.location.y, 2), flush=True)
    ST["tick"] = tick
    none_seen(); cam_of()



_cut64 = cut
def cut():
    """ins64.py's cut; the camera's small move by the picture's number, because this scene's clock stands still"""
    _cut64(); cam_of(); c = ST["cam60"]; c.animation_data_clear(); a, b_ = (Vector(v) for v in SET["cam"])
    def tick(f):
        u = min(max((f - F0) / (F1 - F0), 0.), 1.); c.matrix_world = cam_mat(a + Vector(SET["move"]) * u, b_); print("INS68 cut", f, [round(v, 3) for v in c.location], flush=True)
    ST["tick"] = tick


def ring():
    """the ring (S11.3a): close on the joined hands of whichever partner the montage variant has, the camera fixed to the place of his ring: it stays where it is in the picture while the hand round it changes"""
    sc = bpy.context.scene; own = lambda r: [o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" and m.object is r for m in o.modifiers)]; w = "lead" + sys.argv[sys.argv.index("--variant") + 1]
    R68 = max((o for o in bpy.data.objects if o.type == "ARMATURE" and o.library is None and w in o.name and "clone_clone" not in o.name), key=lambda r: sum(not o.hide_render for o in own(r))); b1, b2 = (next(b.name for b in R68.pose.bones if b.name.split(":")[-1] == "RightHandIndex" + k) for k in "12"); P = {}; none_seen()
    for f in range(F0 - 6, F1 + 7): sc.frame_set(f); bpy.context.view_layer.update(); q = R68.evaluated_get(bpy.context.evaluated_depsgraph_get()); P[f] = q.matrix_world @ ((q.pose.bones[b1].head + q.pose.bones[b2].head) / 2)
    cam_of(); c = ST["cam60"]; c.animation_data_clear(); c.data.dof.focus_object = None; off, aim = Vector(SET["off"]), Vector(SET["aim"])
    def tick(f):
        g = [math.exp(-.5 * (k / 2.) ** 2) for k in range(-6, 7)]; p = sum((P[min(max(f + k, F0 - 6), F1 + 6)] * g[k + 6] for k in range(-6, 7)), Vector()) / sum(g); c.matrix_world = cam_mat(p + off, p + aim); c.data.dof.focus_distance = off.length; c.data.shift_y = 0.; print("INS68 ring", f, w, [round(v, 3) for v in p], flush=True)
    ST["tick"] = tick


_base = base
\'\'\''''
_t = _t.replace("scratch/m5_review/r64/ins64.json", "scratch/m5_review/r68/ins68.json").replace("\n_base = base\n'''", _c, 1).replace('"cut": cut', '"cut": cut, "corridor": corridor, "ring": ring', 1).replace("assert _s.count('\"cut\": cut, \"corridor\": corridor')", "assert _s.count('\"cut\": cut')")
_a = "M.main()\"\"\""; assert _t.count(_a) == 1                  # (the host's clock stands still: one picture for all frames; a thousandth of a frame between them makes them 81 (below the last frame of that floor, where time is capped))
_t = _t.replace(_a, """_tm68 = M.time_map
def time_map(s, C, *a, **k):
    rows, cam, fr = _tm68(s, C, *a, **k); return ([(q[0], min(float(q[1]), float(M.freeze_frame())) - (F1 - q[0] + 1) * 1e-3, *q[2:]) for q in rows] if MODE == "corridor" else rows), cam, fr
M.time_map = time_map
M.main()\"\"\"""")
exec(compile(_t, "ins68", "exec"))
