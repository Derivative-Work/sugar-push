"""lost68.py: the final chorus's changes of partner with some of the hands' slices lost (cutdrop.py), a little more each time; the hands from their places in the scene (medium shots) or outlined by eye (the four close-ups of S11.3a).
  lost68.py [out dir]   (from the finished pictures, renders/m5/look/final)"""
import json, os, subprocess, sys
from pathlib import Path
R = Path("/home/antiai-aiclub/Projects/sugar-push"); F = R / "renders/m5/look/final"; P = R / "renders/m5/look/pts"; out = Path(sys.argv[1]) if len(sys.argv) > 1 else F / "lost"
SRC = [(6270, 6310, "S11.1/variant_k0", "S11.1k0"), (6311, 6350, "S11.1/variant_k6", "S11.1k6"), (6351, 6391, "S11.2/variant_k5", "S11.2k5"), (6392, 6430, "S11.2/variant_k4", "S11.2k4"), (6431, 6431, "S11.3/variant_k4", "S11.3k3"), (6432, 6471, "S11.3/variant_k3", "S11.3k3"),
       (6755, 6794, "S11.6a/variant_k2", "S11.6ak2"), (6795, 6814, "S11.6a/variant_k6", "S11.6ak6")]
H = {"k0": [[370, 390], [400, 250], [500, 60], [570, 60], [560, 200], [690, 190], [840, 300], [850, 350], [790, 460], [660, 470], [620, 570], [400, 560]], "k5": [[385, 355], [470, 320], [555, 170], [600, 215], [690, 222], [840, 250], [860, 300], [830, 400], [690, 400], [690, 520], [560, 525], [385, 500]],
     "k4": [[400, 300], [430, 230], [500, 60], [620, 60], [760, 90], [800, 300], [830, 400], [780, 490], [650, 470], [560, 540], [400, 540], [370, 380]], "k6": [[380, 360], [450, 280], [520, 90], [590, 90], [600, 200], [700, 195], [830, 260], [840, 400], [790, 450], [680, 470], [620, 540], [360, 540]]}
pics, hands = {}, []
for a, b, d, s in SRC:
    q = json.loads((P / f"{s}.json").read_text())["hands"]
    for f in range(a, b + 1): pics[str(f)] = str(F / d / f"{f:04d}.png"); hands.append([f, f, q[str(min(f, max(map(int, q))))]])
for i, k in enumerate(("k0", "k5", "k4", "k6")):
    a = 6472 + 10 * i; hands.append([a, a + 9, [H[k]]])
    for f in range(a, a + 10): pics[str(f)] = str(F / f"S11.3a/{f:04d}.png")
J = [(6311, 4, .4, 11), (6351, 5, .5, 12), (6392, 6, .55, 13), (6431, 6, .6, 14), (6472, 5, .5, 15), (6482, 6, .6, 1), (6492, 6, .6, 2), (6502, 7, .6, 3), (6795, 8, .65, 16)]
c = {"size": 640, "mbs": 17, "q": 26, "ec": "favor_inter", "pics": pics, "hands": hands, "jobs": [{"at": a, "heal": a + n, "share": s, "stray": .12, "seed": z} for a, n, s, z in J]}
(R / "scratch/m5_review/r68/lost68.json").write_text(json.dumps(c) + "\n"); subprocess.run([str(R / ".venv/bin/python"), str(R / "scripts/m5/cutdrop.py"), str(R / "scratch/m5_review/r68/lost68.json"), str(out)], check=True)
