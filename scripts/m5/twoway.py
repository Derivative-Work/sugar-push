"""Both ways round, per frame: his right hand and forearm in her left arm and ribs; her left hand and forearm in his right arm, shoulder, chest (mm in, skin and cloth), and the
touch of her left hand (mm from her hand's parts to his clothed arm). BL=.. blender -b --factory-startup -t 4 --python twoway.py -- <cap.pkl> <out.json> [which] [lead,on] [f0:f1]"""
import os, sys, json, pickle
BL = os.environ["BL"]; sys.path.insert(0, BL); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.chdir("/home/antiai-aiclub/Projects/sugar-push")
import numpy as np, bpy, time
import dance as DA, rep
av = sys.argv[sys.argv.index("--") + 1:]; C = pickle.load(open(av[0], "rb")); which = av[2] if len(av) > 2 else "post"; flt = av[3].split(",") if len(av) > 3 and av[3] != "-" else None; rg = [int(x) for x in av[4].split(":")] if len(av) > 4 else None
bpy.ops.wm.read_factory_settings(use_empty=True); fl = rep.floor(C["mode"]); RES = {}
for key, e in sorted(C[which].items()):
    if flt and (key[0] != flt[0] or abs(key[2] - float(flt[1])) > 1.5): continue
    ld, fd = fl.dancers[key[0]], fl.dancers[key[1]]; rows = []
    for i, f in enumerate(e["frames"]):
        if rg and not rg[0] <= f <= rg[1]: continue
        rep.put(ld, e["bones_lead"], e["lead"][i]); rep.put(fd, e["bones_follow"], e["follow"][i]); bpy.context.view_layer.update()
        a, ta = rep.depth_his(ld, fd); h, th = rep.depth_hers(fd, ld)
        rows.append([f, round(fl.grid.beat_at(f / 30), 3), {"|".join(k): v for k, v in a.items()}, {"|".join(k): v for k, v in h.items()}, th])
    RES["%s %s %.2f" % key] = {"iv": e["iv"], "rows": rows}
json.dump(RES, open(av[1], "w")); print("WROTE", av[1], flush=True)
