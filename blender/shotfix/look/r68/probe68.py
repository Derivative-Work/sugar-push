"""probe68.py <look51.py's options>: where the bones of every rig of the Follow and her partner are in a shot (or a montage variant), printed; nothing rendered"""
from pathlib import Path
_P = Path('/home/antiai-aiclub/Projects/sugar-push'); f_ = _P / "scratch/m5_review/r50/look51.py"
exec(compile(f_.read_text().rsplit("M.bpy = Px(", 1)[0].replace("Path(__file__)", f"Path({str(f_)!r})"), "look51", "exec"))
def render(**k):
    dg = bpy.context.evaluated_depsgraph_get(); O = {}
    for o in bpy.data.objects:
        if o.type != "ARMATURE" or o.library is not None or not any(w in o.name for w in ("follow3", "lead0", "lead1", "lead2", "lead3", "lead4", "lead5", "lead6")): continue
        e = o.evaluated_get(dg); b = {n.split(":")[-1]: [round(v, 4) for v in e.matrix_world @ e.pose.bones[n].head] for n in (x.name for x in e.pose.bones) if n.split(":")[-1] in ("Hips", "Head", "LeftHand", "RightHand", "LeftFoot", "RightFoot")}
        ms = [m for m in bpy.data.objects if m.type == "MESH" and any(q.type == "ARMATURE" and q.object is o for q in m.modifiers)]; O[o.name] = {"bones": b, "shown": sum(not m.hide_render for m in ms), "meshes": [m.name for m in ms if not m.hide_render][:9]}
    p = OUT51 / "probe.json"; p.parent.mkdir(parents=True, exist_ok=True); D = json.loads(p.read_text()) if p.exists() else {}; D[str(bpy.context.scene.frame_current_final)] = O; p.write_text(json.dumps(D)); print("PROBE", len(O), flush=True); return {"FINISHED"}
class Px:
    def __init__(s, o, **k): s.__dict__.update(_o=o, **k)
    def __getattr__(s, n): return getattr(s._o, n)
M.bpy = Px(bpy, ops=Px(bpy.ops, render=Px(bpy.ops.render, render=render)))
M.main()
