"""pts68.py <look51.py's options>: where the main couple's four hands are in the picture in every frame of a piece ([x, y, the size of 11 cm] in 1280 x 720), as look_cuts.py wants them for a staged shot; nothing rendered. PTS=<piece>"""
import os
from pathlib import Path
_P = Path('/home/antiai-aiclub/Projects/sugar-push'); f_ = _P / "scratch/m5_review/r50/look51.py"
exec(compile(f_.read_text().rsplit("M.bpy = Px(", 1)[0].replace("Path(__file__)", f"Path({str(f_)!r})"), "look51", "exec"))
H_ = {}; SH_ = json.loads((_P / "config/m5_shotfix.json").read_text()).get("frame_shift", {})
def render(**k):
    from bpy_extras.object_utils import world_to_camera_view as wcv
    sc = bpy.context.scene; sc.camera.data.shift_y = SH_.get(sid, 0.0); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); pj = lambda p: (lambda q: (q.x * 1280, (1 - q.y) * 720, q.z))(wcv(sc, sc.camera, p)); L = []
    own = lambda r: [o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" and m.object is r for m in o.modifiers)]; lead = "lead" + (sys.argv[sys.argv.index("--variant") + 1] if "--variant" in sys.argv else "1")
    for w in ("follow3", lead):
        r = max((o for o in bpy.data.objects if o.type == "ARMATURE" and o.library is None and w in o.name and "clone_clone" not in o.name), key=lambda r: (sum(not o.hide_render for o in own(r)), -(r.matrix_world.translation - sc.camera.matrix_world.translation).length)); e = r.evaluated_get(dg)
        for sd in ("Left", "Right"):
            b = next(x for x in e.pose.bones if x.name.split(":")[-1] == sd + "Hand"); m = next(x for x in e.pose.bones if x.name.split(":")[-1] == sd + "HandMiddle3"); c = e.matrix_world @ ((b.head + m.tail) / 2); x, y, d = pj(c); L.append([round(x, 1), round(y, 1), round(abs(pj(c + Vector((0, 0, .11)))[1] - y), 1)] if d > .1 else [-999., -999., 1.])
    f = int(re.sub(r"\D", "", Path(sc.render.filepath).stem)); H_[f] = L; (_P / f"renders/m5/look60/pts/{os.environ['PTS']}.json").write_text(json.dumps({"hands": H_, "heads": {}})); return {"FINISHED"}
class Px:
    def __init__(s, o, **k): s.__dict__.update(_o=o, **k)
    def __getattr__(s, n): return getattr(s._o, n)
M.bpy = Px(bpy, ops=Px(bpy.ops, render=Px(bpy.ops.render, render=render)))
_E = json.loads((_P / "config/m5_shotfix.json").read_text())["ending"]; _s = sys.argv[sys.argv.index("--shot") + 1]; _c = _E[_s]
M.CAMS["shots"][_s]["path"] = _c["path"]; M.AN["end_look"][_s] = {**_c["end_look"], "camera_sha256": _c["sha256"]}
M.AN["end_skin"]["shots"].pop(_s, None)                                    # (no grown-together skin: 15 s a frame for nothing)
M.main()
