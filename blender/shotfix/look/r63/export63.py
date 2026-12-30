"""export55.py (human interventions 124, option 5): the couple of a cut on their own, for work on their clothes and hair: a .blend with the two of them (rigs, meshes, materials, the recorded dance), the shot's
camera on every frame, its lights and a plain floor; frames from <pre> before the cut to its end, on the scene's own clock. Checks the copy's vertices against the scene's at three frames.
blender -b ... --python export55.py -- --who follow3,lead3 --pre 45 --what shot --shot S2.2 --frames 521-619 --out renders/m5/look55/kit"""
import sys, json, os
from pathlib import Path
R = Path(__file__).resolve().parents[3]
def opt(k):
    i = sys.argv.index(k); v = sys.argv[i + 1]; del sys.argv[i:i + 2]; return v
exec(compile((R / "scratch/m5_review/r54/replay54.py").read_text(), "replay54", "exec"))
WHO, PRE = opt("--who").split(","), int(opt("--pre"))
exec(compile((R / "scratch/m5_review/r45/run45.py").read_text().rsplit("M.main()", 1)[0], "run45", "exec"))
import numpy as np  # noqa: E402
from mathutils import Matrix  # noqa: E402
M.AN["size"] = [1280, 720]; ROWS = {}; _tm = M.time_map
def time_map(s, C, *a, **k):
    r = _tm(s, C, *a, **k); ROWS[s] = r; return r
if "--long" in sys.argv:
    i_ = sys.argv.index("--long"); L0_, L1_ = (int(v) for v in sys.argv[i_ + 1].split("-")); del sys.argv[i_:i_ + 2]; _t0 = time_map
    def time_map(s, C, *a, **k):
        rows, cam, fr = _t0(s, C, *a, **k); q = list(rows[0]); r = [[f, float(f), q[2]] + q[3:] for f in range(L0_, L1_ + 1)], cam, (L0_, L1_); ROWS[s] = r; return r
M.time_map = time_map; OUT5 = R / sys.argv[sys.argv.index("--out") + 1]


def verts(names):
    dg = bpy.context.evaluated_depsgraph_get(); o_ = {}
    for n in names:
        e = bpy.data.objects[n].evaluated_get(dg); me = e.to_mesh(); a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", a); m = np.array(e.matrix_world); o_[n] = a.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]; e.to_mesh_clear()
    return o_


def go(**k):
    # (the clone floor: her partner is a clone in the leads' suit; both get the names the clothes' build knows)
    NM = {"clone_lead1_Human.325": "Human.163", "clone_lead1_Human.male_elegantsuit01.028": "Human.male_elegantsuit01.019", "clone_lead1_Human.afro01.073": "Human.afro01.019", "clone_lead1_Human.shoes02.055": "Human.shoes05.010",
          "clone_lead1_Human.eyebrow006.028": "Human.eyebrow003.019", "clone_lead1_Human.eyelashes01.325": "Human.eyelashes01.163", "clone_lead1_Human.low-poly.325": "Human.low-poly.163", "clone_follow3_rig": "dance_follow3_fig17_rig", "clone_lead1_rig": "dance_lead3_fig18_rig"}
    for o in list(bpy.data.objects):
        if o.library is None and o.name in NM:
            w_ = NM[o.name]; q_ = bpy.data.objects.get(w_)
            if q_ is not None and q_.library is None: q_.name = "old_" + w_
            v_ = o.name; o.name = w_; print("EXPORT named", v_, "->", o.name, flush=True); assert o.name == w_
    sc = bpy.context.scene; rows = ROWS[sid][0]; print("EXPORT rows", len(rows), rows[0][:2], rows[-1][:2], "fps", sc.render.fps, flush=True)
    rigs = [next(o for o in bpy.data.objects if o.type == "ARMATURE" and w in o.name and o.library is None and "dance_" in o.name) for w in WHO]
    P = {}
    LEAD3_ = ("Human.163", "Human.male_elegantsuit01.019", "Human.afro01.019", "Human.shoes05.010", "Human.eyebrow003.019", "Human.eyelashes01.163", "Human.low-poly.163")
    for r in rigs:                                                                  # (a dancer the camera plan hides in this shot is exported all the same: Codex's build wants both; look51.py hides the new clothes again)
        if "lead3" in r.name:
            for o in bpy.data.objects:
                if o.type == "MESH" and o.name in LEAD3_ and o.library is None and (o.hide_render or o.hide_viewport) and (o.parent is r or any(m.type == "ARMATURE" and m.object is r for m in o.modifiers)): o.hide_render = o.hide_viewport = False; o.hide_set(False); print("EXPORT shown again", o.name, flush=True)
        P[r.name] = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render and (o.parent is r or any(m.type == "ARMATURE" and m.object is r for m in o.modifiers))]
        print("EXPORT", r.name, "action", r.animation_data.action.name if r.animation_data and r.animation_data.action else None, "constraints", sum(len(b.constraints) for b in r.pose.bones), "drivers", len(r.animation_data.drivers) if r.animation_data else 0)
        for o in P[r.name]: print("  ", o.name, len(o.data.vertices), "lib", bool(o.data.library), "override", bool(o.override_library), [(m.type, m.name) for m in o.modifiers], [s.material.name_full if s.material else None for s in o.material_slots], flush=True)
    names = [o.name for l in P.values() for o in l]; T = [q[1] for q in rows]; chk = {}
    for t in (T[0], T[len(T) // 2], T[-1]): sc.frame_set(int(t), subframe=t - int(t)); chk[t] = verts(names)
    # the shot's camera on the scene's clock, keyed
    cam = sc.camera; f0, f1 = int(T[0]) - PRE, int(T[-1]) + 2; cd = {}
    for q in rows: cd[q[1]] = q[2]
    keep = set(rigs) | {o for l in P.values() for o in l} | {cam} | {o for o in bpy.data.objects if o.type == "LIGHT" and not o.hide_render and o.data.energy > 0}
    fl = next(o for o in bpy.data.objects if o.name.endswith("dance_floor")); keep.add(fl)
    for o in list(bpy.data.objects):
        if o not in keep: bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.object.make_local(type="ALL"); bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_post.clear()
    if cam.animation_data: cam.animation_data_clear()
    for t, mw in cd.items():
        cam.matrix_world = Matrix([list(x) for x in mw])
        for p in ("location", "rotation_euler" if cam.rotation_mode != "QUATERNION" else "rotation_quaternion"): cam.keyframe_insert(p, frame=t)
    sc.frame_start, sc.frame_end = f0, f1; sc["song_frame_of"] = json.dumps([[q[0], q[1]] for q in rows]); sc["who"] = json.dumps({r.name: [o.name for o in P[r.name]] for r in rigs})
    e = {}
    for t, V in chk.items():
        sc.frame_set(int(t), subframe=t - int(t)); N = verts(names); e[t] = max(float(np.abs(N[n] - V[n]).max()) for n in names)
    print("EXPORT vertices against the scene, worst mm", {round(t, 2): round(v * 1000, 3) for t, v in e.items()}, flush=True)
    OUT5.mkdir(parents=True, exist_ok=True); bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=str(OUT5 / f"{sid}_couple.blend"), compress=True); print("EXPORT saved", f0, f1, flush=True); os._exit(0)


class Px:
    def __init__(s, o, **k): s.__dict__.update(_o=o, **k)
    def __getattr__(s, n): return getattr(s._o, n)
M.bpy = Px(bpy, ops=Px(bpy.ops, render=Px(bpy.ops.render, render=go)))
M.main()
