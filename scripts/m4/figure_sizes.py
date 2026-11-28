"""The people kit's figures measured on their rigs at rest (Blender's Python, no render): height, the leg, arm and
torso bones' lengths and the shoulder and hip widths, for casting a person onto a copied rig of a similar build
(blender/m4_crowd.py; the crowd's mixed-role dancers within about 5%). -> renders/m4/crowd/figure_sizes.json
Usage: blender -b --factory-startup --python scripts/m4/figure_sizes.py"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "blender"))
import dance_body as DB  # noqa: E402

lib = DB.link_people(list(range(48)))
out = {}
for p, c in sorted(lib.items()):
    rig = next(o for o in c.objects if o.type == "ARMATURE")
    B = rig.data.bones
    g = lambda key: next(b for b in B if b.name.lower().endswith(key.lower()))
    head = g("Head")
    d = {"height": round(head.tail_local.z + 0.02, 4)}
    for k in ("LeftUpLeg", "LeftLeg", "LeftArm", "LeftForeArm", "Spine", "Spine1", "Spine2", "Neck"):
        d[k] = round(g(k).length, 4)
    d["torso"] = round((g("Neck").head_local - g("Hips").head_local).length, 4)
    d["shoulders"] = round((g("LeftArm").head_local - g("RightArm").head_local).length, 4)
    d["hips"] = round((g("LeftUpLeg").head_local - g("RightUpLeg").head_local).length, 4)
    d["sex"] = "F" if p % 2 == 1 else "M"
    out[p] = d
dst = ROOT / "renders" / "m4" / "crowd" / "figure_sizes.json"
dst.parent.mkdir(parents=True, exist_ok=True)
dst.write_text(json.dumps(out, indent=1))
print("FIGSIZES", len(out), "->", dst)
