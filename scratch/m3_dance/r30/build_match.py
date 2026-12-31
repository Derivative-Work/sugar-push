"""Round 30: which class figure carries each clone build in the solve (decisions 45/46: the clones are the donors' own bodies
at one build each, lead fig 36 at 1.82 m, follow fig 25 at 1.68 m; config/m4_look.json crowd.clone_heights). Bone lengths of
each build (the donor scaled to its height) against the class figures (the rig's sizes), the largest relative difference."""
import bpy, json, sys
sys.path.insert(0, "blender")
import dance_body as DB
from pathlib import Path
CH = {"lead": (36, 1.82), "follow": (25, 1.68)}
cand = {"lead": [24, 11, 13, 20, 18, 32, 44], "follow": [15, 21, 9, 27, 3, 37, 32, 44]}
figs = sorted({36, 25} | set(cand["lead"]) | set(cand["follow"]))
lib = DB.link_people(figs)
BONES = ["LeftUpLeg", "LeftLeg", "LeftFoot", "LeftArm", "LeftForeArm", "Spine", "Spine1", "Spine2", "Neck", "Head", "LeftShoulder"]
meas = {}
for p in figs:
    c, rig = DB.local_copy(lib[p], f"probe{p}", bpy.context.scene.collection)
    b = DB.Body(rig)
    H = b.tail("Head").z + 0.02
    L = {}
    for n in BONES:
        try:
            L[n] = float(b.len[DB.bn(n)])
        except Exception:
            pass
    meas[p] = {"height": H, "len": L}
out = {}
for role, (d, h) in CH.items():
    s = h / meas[d]["height"]
    rows = []
    for p in cand[role]:
        diffs = {n: meas[p]["len"][n] / (meas[d]["len"][n] * s) - 1 for n in meas[d]["len"] if n in meas[p]["len"]}
        worst = max(diffs, key=lambda n: abs(diffs[n]))
        rows.append({"fig": p, "height": round(meas[p]["height"], 3), "worst_bone": worst,
                     "worst_pct": round(100 * diffs[worst], 1), "mean_abs_pct": round(100 * sum(abs(v) for v in diffs.values()) / len(diffs), 1)})
    rows.sort(key=lambda r: (abs(r["worst_pct"]), r["mean_abs_pct"]))
    out[role] = {"donor": d, "donor_height": round(meas[d]["height"], 3), "build_height": h, "scale": round(s, 4), "candidates": rows}
Path("scratch/m3_dance/r30/build_match.json").write_text(json.dumps(out, indent=1))
print("BUILDMATCH", json.dumps(out))
