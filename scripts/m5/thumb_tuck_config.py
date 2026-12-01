"""config/m5_thumb_tuck.json: where the lead's right thumb lies folded against his index finger (decisions: the wound guardrail, his thumb
through her sleeve on the way into a whip's hold), one window per whip of config/m5_sequence.json at the same phase, and the fold's angles.
Angles: bone-local basis turns of RightHandThumb1..3, solved by scratch/m5_through/fold.py. Usage: .venv/bin/python scripts/m5/thumb_tuck_config.py"""
import json, sys, time, shutil
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "blender"))
import dance_steps as DS
PHASE = {"in_from": 1.10, "full_from": 1.50, "full_to": 2.40, "out_to": 2.80}          # beats after the whip's 1
g = DS.Grid(swing=json.loads((ROOT / "config/dance.json").read_text())["swing"])
S = json.loads((ROOT / "config/m5_sequence.json").read_text())
SP = json.loads((ROOT / "config/m5_animatic.json").read_text())["spans"]
fold = json.loads((ROOT / "scratch/m5_through/fold_lead1.json").read_text())
win = []
for k, L in S["lanes"].items():
    for it in L["items"]:
        if it.get("name") != "WHIP": continue
        fol = [f["follow"] for f in L["follows"] if f["b0"] <= it["b0"]][-1]; b0 = it["b0"]
        fr = [round(g.time(b0 + PHASE[q]) * 30) for q in ("in_from", "full_from", "full_to", "out_to")]
        fr[0] = min(fr[0], fr[1] - 6); fr[3] = max(fr[3], fr[2] + 6)
        if b0 >= 304:
            if k != "1": continue          # (D's floor solves lane 1 and one clone couple; the other lanes are its instances)
            win += [{"solve": "final", "lead": n, "follow": f, "whip_beat": b0, "frames": fr} for n, f in (("lead1", "follow3"), ("clone_lead", "clone_follow"))]
        else: win.append({"solve": "class", "lead": L["lead"]["dancer"], "follow": fol, "whip_beat": b0, "frames": fr})
win.sort(key=lambda w: (w["whip_beat"], w["lead"]))
out = {"_doc": "The lead's right thumb, folded in against the side of his index finger over the whip's way into the hold (blender/m5_animatic.py thumb_tuck; read by its rig_vs_joints, which skips these joints in these frames only, and by scripts/m5/animatic.py check). In the animatic's dressing only: the rig, its exports and every other joint stay as they are. The weight runs smoothly from 0 at frames[0] to 1 at frames[1], stays 1 to frames[2] and is 0 again at frames[3]. Made by scripts/m5/thumb_tuck_config.py.",
       "enabled": True, "phase_beats": PHASE, "joints": ["RightHandThumb1", "RightHandThumb2", "RightHandThumb3"], "basis": fold["basis"],
       "angles_deg": {"RightHandThumb1 (rotation vector)": fold["rotvec1_deg"], "RightHandThumb2 about X": fold["flex2_deg"], "RightHandThumb3 about X": fold["flex3_deg"]},
       "_angles": "the turns the rig's rest pose needs, not the change: the rig holds Thumb1 at (0, 0, 45) and the others at 0", "windows": win}
p = ROOT / "config/m5_thumb_tuck.json"
if p.exists():
    q = ROOT / "archive/m5_through_superseded" / (time.strftime("%m%d_%H%M%S_") + p.name); q.parent.mkdir(parents=True, exist_ok=True); shutil.move(str(p), str(q))
p.write_text(json.dumps(out, indent=1)); print(len(win), "windows"); [print(w) for w in win[:3] + win[-3:]]
