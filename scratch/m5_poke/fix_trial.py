"""fix_trial.py <window> <shot:dancer:f0-f1> ... : several settings of the push for one window's marks, measured on the same frames -> printed. The config file is read
from a scratch copy per trial; the live config/m5_skin_cover.json is not touched."""
import json, sys, shutil
from pathlib import Path
import bpy, numpy as np, os
ROOT = Path("/home/antiai-aiclub/Projects/sugar-push"); sys.path[:0] = [str(ROOT / "blender"), str(ROOT / "scratch/m5_poke")]
os.environ["M5_INSET"] = "1"
import m5_animatic as m, poke as P
D = m.D; import m4_stage as STG
P.OUT_M = 0.001
av = sys.argv[sys.argv.index("--") + 1:]; win = av[0]; T = [t.split(":") for t in av[1:]]
W = m.AN["spans"][win]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30
info = D.add_dancers(span=tuple(W["class"]), lanes=None, into_current=True, checks=False, contacts=True); fl = info["floor"]
M5 = json.loads((ROOT / "config/m5_cast.json").read_text()); STG.stage_cast(fl, M5, hidden=[])
ds = {n: P.Dancer(n, d.coll.all_objects, d.rig) for n, d in fl.dancers.items()}; ds = {n: d for n, d in ds.items() if d.ok}; need = sorted({t[1] for t in T})
P.set_masks(list(ds.values()), False)
for d in ds.values(): d.rig.data.pose_position = "REST"
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); cov = {}
for n in need: c = P.rest_cover(ds[n], dg); cov[n] = c[0] & (c[1] >= 0.005)
for d in ds.values(): d.rig.data.pose_position = "POSE"
TMP = ROOT / "scratch/m5_poke/_tmproot"; (TMP / "config").mkdir(parents=True, exist_ok=True)
base = json.loads((ROOT / "config/m5_skin_cover.json").read_text())
def clear(d):
    md = d.body.modifiers.get("m5_inset")
    if md is not None: d.body.modifiers.remove(md)
    vg = d.body.vertex_groups.get("m5_inset")
    if vg is not None: d.body.vertex_groups.remove(vg)
trials = [("now", {})] + [(f"{v:g}mm", {"inset_mm_for": {"lead1": float(v), "follow3": float(v)}}) for v in (20, 22, 24, 26)]
rows_of = {}
for sid, who, fr in T:
    C = m.CAMS["shots"][sid]; rows, cam, _ = m.time_map(sid, C); a, b = [int(x) for x in fr.split("-")]; rows_of[(sid, who)] = ([r for r in rows if a <= r[0] <= b], cam)
for nm, over in trials:
    cfg = dict(base, **{k: v for k, v in over.items() if k != "inset_mm_for"}); cfg["inset_mm_for"] = dict(base["inset_mm_for"], **over.get("inset_mm_for", {}))
    (TMP / "config/m5_skin_cover.json").write_text(json.dumps(cfg))
    for n in need: clear(ds[n])
    real = m.ROOT; m.ROOT = TMP; rep = m.inset_skin([(n, list(fl.dancers[n].coll.all_objects), fl.dancers[n].rig) for n in need]); m.ROOT = real
    bpy.context.view_layer.update(); out = {}
    for (sid, who), (rows, cam) in rows_of.items():
        tot, worst, fw = 0, 0.0, None
        for (f, t, M, _) in rows:
            bpy.context.scene.frame_set(int(np.floor(t)), subframe=t - np.floor(t)); bpy.context.view_layer.update(); dep = bpy.context.evaluated_depsgraph_get(); M = np.array(M)
            idx, dm, vis, ar = P.poke(ds[who], dep, cov[who], [(M, cam["lens"], cam["sensor_width"])])
            if vis and vis[0][0] >= 1.5:
                tot += 1
                if vis[0][0] > worst: worst, fw = vis[0][0], int(f)
        out[f"{sid} {who}"] = (f"{tot} of {len(rows)} frames", f"worst {worst:.1f} px²", fw)
    print("TRIAL", nm, {k: v for k, v in rep.items()} if nm == "now" else "", out, flush=True)
print("DONE", win, flush=True)
