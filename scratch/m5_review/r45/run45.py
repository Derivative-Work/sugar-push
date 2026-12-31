"""r45 (human interventions 113): r44's runner (run44.py), with --hands <cfg.json> for the fine hands (hands44.py) in place of the merged skin. As there: a shot of the animatic through blender/m5_animatic.py with the trial hall (cand/ballroom.py) and, for S1.2, the class
held in its waiting pose from frame 170 (its solve sinks the follows from 172 to a reach at 250); optionally a check of what runs through what in the
real scene. Nothing installed. blender -b --factory-startup -t 6 --python run44.py -- [--collide <out.json>] --what shot --shot S1.2 --out <dir>"""
import sys, json
from pathlib import Path
import bpy
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "blender"))
COL = None
if "--collide" in sys.argv:
    i = sys.argv.index("--collide"); COL = sys.argv[i + 1]; del sys.argv[i:i + 2]
FIX = None
if "--coatfix" in sys.argv:                                               # <settings.json>:<name>: her place at the stand and her hand's way (s13fix.py)
    i = sys.argv.index("--coatfix"); FIX = sys.argv[i + 1].split(":"); del sys.argv[i:i + 2]
OLD = "--oldhall" in sys.argv
if OLD: sys.argv.remove("--oldhall")
HANDS = None
if "--hands" in sys.argv:
    i = sys.argv.index("--hands"); HANDS = json.load(open(sys.argv[i + 1])); del sys.argv[i:i + 2]
    sys.path[:0] = [str(R / "scratch/m5_review/r43_hands"), str(R / "scratch/m5_review/r45")]; import hands44; sys.modules["m5_skin18"] = hands44
    if "--rp" in sys.argv: sys.argv.remove("--rp"); sys.path.insert(0, str(R / "scratch/m5_review/r46_vid")); import pass46; pass46.hook(hands44)
import m5_animatic as M
if HANDS:
    for s_, c_ in HANDS["shots"].items():
        b_ = M.AN["end_skin"]["shots"].get(s_, {}); keep = {k: b_[k] for k in ("pairs", "pairs_by_variant", "floor", "light18", "sliver18", "eevee") if k in b_}; M.AN["end_skin"]["shots"][s_] = {**keep, **c_}
    for s_, c_ in (HANDS.get("end_look") or {}).items(): M.AN["end_look"][s_] = c_                                # (focus on the hands, exposure)
    print("RUN45 hands", json.dumps(HANDS["shots"]), flush=True)
if not OLD: sys.path.insert(0, str(R / "scratch/m5_review/r44_geo/cand"))
import ballroom; print("RUN44 hall", ballroom.__file__, flush=True)
HOLD = {"S1.2": 170, "S1.1": 170, "S1.3": 170}


def curves(act):
    if hasattr(act, "layers") and len(act.layers):
        for la in act.layers:
            for st in la.strips:
                for cb in getattr(st, "channelbags", []):
                    yield from cb.fcurves
    elif hasattr(act, "fcurves"):
        yield from act.fcurves


def class_hold(fl, H):
    """every class rig keeps its pose of frame H from there on"""
    n = k = 0
    for d in fl.dancers.values():
        objs = [d.rig] + list(d.coll.all_objects); acts = set()
        for o in objs:
            for ad in (o.animation_data, getattr(getattr(o.data, "shape_keys", None), "animation_data", None) if o.data else None):
                if ad and ad.action: acts.add(ad.action)
        for a in acts:
            for fc in curves(a):
                v = fc.evaluate(H); hit = False
                for kp in fc.keyframe_points:
                    if kp.co.x > H: kp.co.y = v; kp.handle_left.y = v; kp.handle_right.y = v; hit = True
                if hit: fc.update(); k += 1
        n += 1
    print("RUN44 class_hold", H, n, "dancers", k, "curves", flush=True)


sid = sys.argv[sys.argv.index("--shot") + 1]
if "--seencam" in sys.argv:                                               # S11.6 through the stand-in view the human has seen (the plan's newer one was never rendered)
    sys.argv.remove("--seencam"); assert sid == "S11.6"; C_ = M.CAMS["shots"][sid]; C_.update(status="paper", stand_in_camera={"loc": [4.2, -13.25, 1.45], "target": [4.55, -15.35, 1.2], "rot_deg": None, "lens": 35}); print("RUN45 seencam", flush=True)
if sid in HOLD:
    t0 = M.thumb_tuck
    def tuck(dancers, *a, **kw):
        r = t0(dancers, *a, **kw)
        if a and a[0] == "class":
            class_hold(type("F", (), {"dancers": dancers}), HOLD[sid])
        return r
    M.thumb_tuck = tuck

if FIX:
    sys.path.insert(0, str(R / "scratch/m5_review/r44_geo")); import s13fix
    import dance_scenes as DSC
    kind = "s13" if sid == "S1.3" else "door"; V_ = json.load(open(FIX[0]))[FIX[1]]; s13fix.apply(DSC, V_, kind); print("RUN44 coatfix", FIX, kind, DSC.__file__, flush=True)
    dp0 = M.door_props
    def door_props(BR_, fs, sub="door"):
        coat = BR_.OBJ["coat"]; base = coat.location.copy(); out = dp0(BR_, fs, sub); coat.animation_data_clear(); coat.location = base
        s13fix.fingers(sys.modules["dance_body"], fs.dancers["follow3"], fs, V_, kind, DSC, M.FPS)
        palms = [list(s13fix.palm(fs, f)) for f in fs.frames]
        out["coatfix"] = str((s13fix.coat_keys if sub == "door_s13" else s13fix.coat_keys_door)(coat, palms, fs.frames[0], DSC, M.FPS)); return out
    M.door_props = door_props

if COL:
    import numpy as np
    from mathutils.bvhtree import BVHTree
    done = []
    def pre(sc, dg_=None):
        if done: return
        done.append(1); dg = bpy.context.evaluated_depsgraph_get(); X = []
        for inst in dg.object_instances:
            o = inst.object; q = o.original
            if o.type != "MESH" or q.hide_render or not inst.show_self: continue
            nm = q.name; 
            if any(s in nm for s in ("haze", "glass", "street", "facade", "apart", "lobby")): continue
            par = inst.parent.original.name if inst.is_instance and inst.parent else (q.parent.name if q.parent else "")
            me = o.to_mesh(); 
            if me is None or not len(me.polygons): continue
            Mw = np.array(inst.matrix_world); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3) @ Mw[:3, :3].T + Mw[:3, 3]
            X.append((nm, par, co, [tuple(p.vertices) for p in me.polygons], co.min(0), co.max(0))); o.to_mesh_clear()
        print("COLLIDE objects", len(X), flush=True)
        lo = np.array([x[4] for x in X]); hi = np.array([x[5] for x in X]); tr = {}; out = []
        def tree(i):
            if i not in tr: tr[i] = BVHTree.FromPolygons(X[i][2].tolist(), X[i][3])
            return tr[i]
        shell = ("bal_walls", "bal_surround", "bal_dance_floor", "bal_ceiling", "bal_stage_wall")
        for i in range(len(X)):
            c = np.nonzero((lo[i + 1:] < hi[i]).all(1) & (hi[i + 1:] > lo[i]).all(1))[0] + i + 1
            for j in c:
                a, b = X[i], X[j]
                fam = lambda x: x[1] or x[0]
                if fam(a) == fam(b) or (a[0] in shell and b[0] in shell): continue
                h = tree(i).overlap(tree(int(j)))
                if not h: continue
                # how deep: the farthest a vertex of either sits inside the other (behind its nearest face)
                dp = 0.0; at = None
                for p, q in ((i, int(j)), (int(j), i)):
                    vs = np.unique([v for t in h[:4000] for v in X[p][3][t[0] if p == i else t[1]]])[:600]
                    for v in vs:
                        P = X[p][2][v]; r = tree(q).find_nearest(P.tolist())
                        if r[0] is not None:
                            d = float((P - np.array(r[0])) @ np.array(r[1]))
                            if -d > dp and r[3] < .3: dp = -d; at = [round(float(x), 2) for x in P]
                out.append([a[0], a[1], b[0], b[1], len(h), round(dp * 100, 1), at])
        out.sort(key=lambda r: -r[5]); json.dump(out, open(COL, "w"), indent=0)
        for r in out[:70]: print("COLLIDE", r, flush=True)
    bpy.app.handlers.render_pre.append(bpy.app.handlers.persistent(pre))
M.main()
