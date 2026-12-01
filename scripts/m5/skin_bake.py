"""One span's people as the animatic builds and dresses them (blender/m5_animatic.py: the pinned rig's solve, the cast, the skin push, the
hair dent; the crowd dancers the span's shots show close), baked once for scripts/m5/skin_through.py: each person's meshes at rest in the
armature's space, their weights, and the bones' skinning matrices on every scene time the shots use. No render.

  blender -b --factory-startup -t 8 --python scripts/m5/skin_bake.py -- cams                  every shot's frames, times and camera
  blender -b --factory-startup -t 8 --python scripts/m5/skin_bake.py -- class <span>          a class window and its near crowd
  blender -b --factory-startup -t 8 --python scripts/m5/skin_bake.py -- clones <span> [k]     the clone floor (clones, final; k: a montage variant)
  blender -b --factory-startup -t 8 --python scripts/m5/skin_bake.py -- scene <shot>          a scene's people (door: S5.2; s13: S1.3)
-> scratch/m5_through/bake/<name>/{meta.json,poses.npz,mesh_<who>.npz}. An existing bake is moved to archive/ first, never overwritten."""
import json, os, shutil, sys, time
from pathlib import Path
from types import SimpleNamespace
import bpy, numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "blender")]
av = sys.argv[sys.argv.index("--") + 1:]
os.environ["M5_NO_THUMB_TUCK"] = "1"          # (the bakes are the rig as it is: the tuck is laid on in the test)
import m5_animatic as m
OUTB = ROOT / "scratch/m5_through/bake"
HAIR = ("short", "long", "bob", "pony", "afro", "braid", "hair", "bald", "bun", "curly")
OTHER = ("eyebrow", "eyelash", "low-poly", "teeth", "tongue", "eye")
HAND_M, MIN_PX, MARGIN = 0.18, 25.0, 60


def aside(p):
    if p.exists():
        d = ROOT / "archive/m5_through_superseded" / (time.strftime("%m%d_%H%M%S_") + p.name)
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(p), str(d))


def all_rows():
    out = {}
    for sid, C in m.CAMS["shots"].items():
        if C["status"] == "paper":
            continue
        try:
            rows, cam, _ = m.time_map(sid, C)
        except (SystemExit, Exception) as e:
            print("CAMS skip", sid, repr(e)[:100]); continue
        win = m.window_of(int(rows[0][1]))
        if m.AN["spans"][win].get("kind") == "clones":
            import dance_clones as DCL          # (each clone floor has its own freeze: the module's CL is only the one this process set)
            b = json.loads((ROOT / (m.AN["spans"][win].get("clone_rig") or "config/clone_rig.json")).read_text())["freeze"]["b"]
            fz = float(DCL.frame_of(b)); rows = [(f, min(t, fz), M, fr) for f, t, M, fr in rows]
        out[sid] = {"win": win, "lens": cam["lens"], "sw": cam["sensor_width"], "hidden": list(C.get("hidden") or []) + list(C.get("crowd_cleared_for_crew") or []),
                    "f": [r[0] for r in rows], "t": [float(r[1]) for r in rows], "M": [np.asarray(r[2], float).tolist() for r in rows]}
    return out


def kind_of(o, body):
    n = o.name.lower()
    if o is body: return 0
    if any(k in n for k in OTHER): return 3
    if any(k in n for k in HAIR) and not any(k in n for k in ("suit", "casual", "shoe", "shirt", "dress")): return 2
    return 1


def export_mesh(objs, rig, path):
    """rest (pushes and dents included), as rendered: V in armature space, T, kind per triangle, weights, bone names"""
    ms = [o for o in objs if o.type == "MESH" and not o.hide_render and len(o.data.polygons)]
    if not ms: return None
    body = max(ms, key=lambda o: len(o.data.vertices)); bones = [b.name for b in rig.data.bones]; bi = {b: i for i, b in enumerate(bones)}
    saved = []
    for o in ms:
        saved.append((o, o.hide_viewport)); o.hide_viewport = False
        for md in o.modifiers:
            if md.type in ("MASK", "SUBSURF", "DISPLACE"): md.show_viewport = md.show_render if md.type != "SUBSURF" else False
    was, rig.data.pose_position = rig.data.pose_position, "REST"
    bpy.context.view_layer.update(); dep = bpy.context.evaluated_depsgraph_get()
    Wi = np.linalg.inv(np.array(rig.matrix_world)); Vs, Ts, Ks, Is, Xs, names, off = [], [], [], [], [], [], 0
    for o in ms:
        e = o.evaluated_get(dep); me = e.to_mesh(); nv = len(me.vertices); co = np.empty(nv * 3); me.vertices.foreach_get("co", co)
        mw = Wi @ np.array(e.matrix_world); co = co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
        me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t)
        gi = [bi.get(g.name, -1) for g in o.vertex_groups]; I = np.full((nv, 6), -1, np.int16); X = np.zeros((nv, 6), np.float32)
        for v in me.vertices:
            w = sorted(((g.weight, gi[g.group]) for g in v.groups if g.group < len(gi) and gi[g.group] >= 0 and g.weight > 0), reverse=True)[:6]
            for j, (x, b) in enumerate(w): I[v.index, j], X[v.index, j] = b, x
        e.to_mesh_clear(); s = X.sum(1, keepdims=True); X = np.where(s > 0, X / np.maximum(s, 1e-9), 0)
        Vs.append(co); Ts.append(t.reshape(-1, 3) + off); Ks.append(np.full(len(t) // 3, kind_of(o, body), np.int8)); Is.append(I); Xs.append(X); names.append([o.name, off, nv, kind_of(o, body)]); off += nv
    rig.data.pose_position = was
    for o, h in saved: o.hide_viewport = h
    R = np.array([np.array(b.matrix_local) for b in rig.data.bones])
    par = np.array([bi[b.parent.name] if b.parent else -1 for b in rig.data.bones])
    np.savez(path, V=np.concatenate(Vs).astype(np.float32), T=np.concatenate(Ts), K=np.concatenate(Ks), I=np.concatenate(Is), X=np.concatenate(Xs), bones=np.array(bones), rest=R, parent=par)
    return names


def lbs(d, Kb, Wm):
    V = np.c_[d["V"], np.ones(len(d["V"]))]; A = np.where((d["I"] >= 0)[..., None, None], Kb[np.maximum(d["I"], 0)], 0) * d["X"][..., None, None]
    A = A.sum(1); none = d["X"].sum(1) <= 0; A[none] = Wm
    return np.einsum("nij,nj->ni", A, V)[:, :3]


def write(name, who, times, meta):
    """who: {key: (rig, objs)}; every key's meshes, then every time's bone matrices (the meshes out of the depsgraph), then a check of
    the skinning against Blender's own evaluated vertices at three times."""
    d0 = OUTB / name; aside(d0); d0.mkdir(parents=True); sc = bpy.context.scene; t0 = time.time(); mesh = {}
    for k, (rig, objs) in who.items():
        nm = export_mesh(objs, rig, d0 / f"mesh_{k}.npz")
        if nm: mesh[k] = nm
    who = {k: v for k, v in who.items() if k in mesh}
    allm = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_viewport]
    for o in allm: o.hide_viewport = True
    P = {k: np.zeros((len(times), len(r.data.bones), 4, 4), np.float32) for k, (r, _) in who.items()}; Wd = {k: np.zeros((len(times), 4, 4), np.float32) for k in who}
    rinv = {k: np.array([np.linalg.inv(np.array(b.matrix_local)) for b in r.data.bones]) for k, (r, _) in who.items()}
    for i, t in enumerate(times):
        sc.frame_set(int(np.floor(t)), subframe=t - np.floor(t)); bpy.context.view_layer.update(); dep = bpy.context.evaluated_depsgraph_get()
        for k, (r, _) in who.items():
            re = r.evaluated_get(dep); Wm = np.array(re.matrix_world); Pb = np.array([np.array(re.pose.bones[b.name].matrix) for b in r.data.bones])
            P[k][i] = Wm[None] @ Pb @ rinv[k]; Wd[k][i] = Wm
    for o in allm: o.hide_viewport = False
    np.savez(d0 / "poses.npz", times=np.array(times), **{f"K_{k}": v for k, v in P.items()}, **{f"W_{k}": v for k, v in Wd.items()})
    # the check
    worst = {}
    for i in sorted({0, len(times) // 2, len(times) - 1}):
        t = times[i]; sc.frame_set(int(np.floor(t)), subframe=t - np.floor(t)); bpy.context.view_layer.update(); dep = bpy.context.evaluated_depsgraph_get()
        for k, (r, objs) in list(who.items()):
            d = dict(np.load(d0 / f"mesh_{k}.npz")); L = lbs(d, P[k][i].astype(float), Wd[k][i].astype(float))
            for o, off, nv, kd in [(bpy.data.objects[n], a, b, c) for n, a, b, c in mesh[k]]:
                was = o.hide_viewport; o.hide_viewport = False
                for md in o.modifiers:
                    if md.type == "SUBSURF": md.show_viewport = False
                e = o.evaluated_get(dep) if not was else o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); mw = np.array(e.matrix_world); e.to_mesh_clear(); co = co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]; o.hide_viewport = was
                if len(co) == nv: worst[k] = max(worst.get(k, 0.0), float(np.abs(co - L[off:off + nv]).max() * 1000))
                else: worst[k] = 999.0
    meta.update({"name": name, "mesh": mesh, "times": len(times), "lbs_vs_blender_mm": {k: round(v, 3) for k, v in worst.items()}, "pin": m.AN["rig_pin"]["commit"], "made": time.strftime("%F %T"), "export_s": round(time.time() - t0)})
    (d0 / "meta.json").write_text(json.dumps(meta, indent=1)); print("BAKE", name, len(who), "people", len(times), "times, skinning off Blender's by at most", max(worst.values()), "mm", flush=True)


def near_crowd(win, R):
    """crowd dancers with a hand of MIN_PX or more in frame in some rendered shot of the window (their saved poses' keypoints), and partners"""
    kp, fr = {}, {}
    for jf in sorted((m.OUT / "poses").glob(f"{win}_g*.json")):
        Z = np.load(jf.with_suffix(".npz"))
        for n in json.loads(jf.read_text())["dancers"]:
            if f"kp_{n}" in Z.files: kp[n], fr[n] = Z[f"kp_{n}"], np.asarray(Z["frames"], int)
    out = {}
    for sid, r in R.items():
        sj = m.OUT / sid / "shot.json"
        if r["win"] != win or not sj.exists(): continue
        dr = set(json.loads(sj.read_text()).get("crowd", {}).get("dressed", [])); fp = r["lens"] / r["sw"] * 960
        for n in dr & set(kp):
            best = 0.0
            for f, t, M in list(zip(r["f"], r["t"], r["M"]))[::3]:
                i = int(np.searchsorted(fr[n], int(round(t))))
                if i >= len(fr[n]) or fr[n][i] != int(round(t)): continue
                M = np.array(M)
                for w in (4, 7):
                    p = (kp[n][i][w] - M[:3, 3]) @ M[:3, :3]
                    if p[2] > -0.2: continue
                    x, y = 480 + fp * p[0] / -p[2], 270 - fp * p[1] / -p[2]
                    if -MARGIN < x < 960 + MARGIN and -MARGIN < y < 540 + MARGIN: best = max(best, HAND_M * fp / -p[2])
            if best >= MIN_PX: out.setdefault(n, {})[sid] = round(best, 1)
    for n in list(out):
        q = n.replace("lead_", "follow_") if n.startswith("lead_") else n.replace("follow_", "lead_")
        if q in kp: out.setdefault(q, {})
    return out


def bake_class(win):
    R = all_rows(); W = m.AN["spans"][win]; MCD = m.load_dress(); import m4_crowd as MCR, m4_crowd_take as MCT, m4_stage as STG
    CC, M5CAST = MCD.CC, m.scale_people(); sc = bpy.context.scene; sc.render.fps = 30; t0 = time.time()
    info = m.D.add_dancers(span=tuple(W["class"]), lanes=None, into_current=True, checks=False, contacts=True); fl = info["floor"]; STG.stage_cast(fl, M5CAST, hidden=[])
    who0 = [(n, list(d.coll.all_objects), d.rig) for n, d in fl.dancers.items()]; ins = m.inset_skin(who0); m.hair_clear(who0); t1 = time.time()
    near = near_crowd(win, R); times = sorted({round(t, 4) for r in R.values() if r["win"] == win for t in r["t"]}); fi = np.arange(int(np.floor(times[0])), int(np.ceil(times[-1])) + 1)
    poses = {}
    for jf in sorted((m.OUT / "poses").glob(f"{win}_g*.json")):
        meta = json.loads(jf.read_text()); Z = np.load(jf.with_suffix(".npz"))
        for n, q in meta["dancers"].items(): poses[n] = {"frames": np.asarray(Z["frames"], int), "q": Z[f"q_{n}"], "l": Z[f"l_{n}"], "s": Z[f"s_{n}"], "kp": Z[f"kp_{n}"] if f"kp_{n}" in Z.files else None, **q}
    keep = [n for n in sorted(near) if n in poses and n in CC["dancers"]]
    parent = bpy.data.collections.new("m5a_crowd"); sc.collection.children.link(parent); wr, rt = MCR.Wardrobe(), MCR.Retarget()
    if keep: MCD.link_people(sorted({CC["dancers"][n]["fig"] for n in keep})); src_lib = MCD.link_people(sorted({poses[n]["person"] for n in keep}))
    src_coll = bpy.data.collections.new("m5a_src"); parent.children.link(src_coll); dd = {}
    for name in keep:
        r = CC["dancers"][name]; tag = f"m5c_{name}"; fr_ = np.intersect1d(fi, poses[name]["frames"]); _c, src = MCD.source_rig(name, poses[name], src_lib, src_coll, fr_)
        if r["method"] == "lbs":
            sub = bpy.data.collections.new(tag); parent.children.link(sub); before = set(sub.objects); wr.dress(r["fig"], src, sub, tag); dd[name] = {"rig": src, "objs": [o for o in sub.objects if o not in before], "method": "lbs", "fr": fr_}
        else:
            c_p, r_p = rt.add(r["fig"], src, parent, f"{tag}_own", scale=r["scale"]); dd[name] = {"rig": r_p, "objs": [o for o in c_p.objects if o.type == "MESH"], "method": "retarget", "item": rt.items[-1], "fr": fr_}
    meshes = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_viewport]
    for o in meshes: o.hide_viewport = True
    items = [d["item"] for d in dd.values() if d["method"] == "retarget"]
    if items:
        names, depth, levels = MCD.retarget_prepare(items); series = {it["tag"]: {n: (np.zeros((len(fi), 4)), np.zeros((len(fi), 3))) for n in names} for it in items}
        for k, f in enumerate(fi):
            sc.frame_set(int(f)); bpy.context.view_layer.update(); MCT.solve_frame(items, depth, levels, first=(k == 0))
            for it in items:
                for n in names:
                    loc_, q, _ = it["rig"].pose.bones[n].matrix_basis.decompose(); Q, Lc = series[it["tag"]][n]
                    if k and np.dot(Q[k - 1], q) < 0: q = -q
                    Q[k], Lc[k] = q, loc_
        for it in items: MCT.key_rig(it["rig"], series[it["tag"]], list(int(x) for x in fi))
    for o in meshes: o.hide_viewport = False
    who = {n: (d.rig, list(d.coll.all_objects)) for n, d in fl.dancers.items()}; who.update({n: (d["rig"], d["objs"]) for n, d in dd.items()})
    write(win, who, times, {"kind": "class", "win": win, "class": sorted(fl.dancers), "crowd_px": near, "crowd_frames": {n: [int(d["fr"][0]), int(d["fr"][-1])] if len(d["fr"]) else [] for n, d in dd.items()}, "class_s": round(t1 - t0), "inset": ins,
                           "note": "the crowd past a dancer's saved frames holds its last pose; the test uses only the frames a shot dresses it"})


def bake_clones(win, var):
    W = m.AN["spans"][win]
    if W.get("clone_rig"): os.environ["CLONE_RIG"] = W["clone_rig"]
    m.load_dress(); m.scale_people(); import ballroom as BR, m4_stage as STG
    m.ARGS = SimpleNamespace(variant=var); sc = bpy.context.scene; sc.render.fps = 30; log = {}
    fl, _ = m.setup_clones("bake", {"hidden": [], "main_couple": ["follow3", "lead1"]}, log, BR, STG); R = all_rows()
    times = sorted({round(t, 4) for r in R.values() if r["win"] == win for t in r["t"]}); who = {}
    for tag, f_ in [("fl", fl)] + ([("vf", m.VARIANT_FL)] if m.VARIANT_FL is not None else []):
        for n, d in f_.dancers.items(): who[f"{tag}.{n}"] = (d.rig, list(d.coll.all_objects))
    inst = {}
    for o in sc.objects:
        if o.name.startswith("m5a_inst_"):
            slot, role = o.name[len("m5a_inst_"):].rsplit("_", 1); inst.setdefault(role, []).append([slot, np.array(o.matrix_world).tolist()])
    write(win + (f"_k{var}" if var is not None else ""), who, times, {"kind": "clones", "win": win, "variant": var, "inst": inst, "class": [k.split(".")[1] for k in who if k.startswith("fl.")]})


def bake_scene(sid0):
    kind = m.AN["scenes"][sid0]

    def stop(log):
        F = m.SCENE_FL; R = all_rows(); sids = [s for s, k in m.AN["scenes"].items() if k == kind and s in R]; times = sorted({round(t, 4) for s in sids for t in R[s]["t"]})
        write("scene_" + kind, {n: (d.rig, list(d.coll.all_objects)) for n, d in F.dancers.items()}, times, {"kind": "scene", "scene": kind, "shots": sids}); raise SystemExit("SCENE BAKE DONE")
    m.gpu_wait = stop; sys.argv = sys.argv[:sys.argv.index("--") + 1] + ["--what", "shot", "--shot", sid0]; real = m.OUT
    m.OUT = ROOT / "scratch/m5_through/_scene_out"; (m.OUT).mkdir(parents=True, exist_ok=True)
    if not (m.OUT / "poses").exists(): (m.OUT / "poses").symlink_to(real / "poses")
    m.main()


if av[0] == "cams":
    p = ROOT / "scratch/m5_through/cams.json"; aside(p); p.parent.mkdir(parents=True, exist_ok=True); m.load_dress(); R = all_rows(); p.write_text(json.dumps(R)); print("CAMS", len(R), p)
elif av[0] == "class": bake_class(av[1])
elif av[0] == "clones": bake_clones(av[1], int(av[2]) if len(av) > 2 else None)
elif av[0] == "scene": bake_scene(av[1])
