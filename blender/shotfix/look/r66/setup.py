"""setup.py: S8.3's experiments (human interventions 152: "reading too intentional rather than an effect of an old model"): a config of their own, their stills and layouts. na: three different men as stills, the approved guide (contradicting); nb: the same stills, a guide
whose heads are the three guides averaged; nc: only the first still"""
import json, os
from pathlib import Path
import cv2
import numpy as np
R = Path("/home/antiai-aiclub/Projects/sugar-push"); O = R / "renders/m5/look"; C = json.loads((R / "config/m5_look.json").read_text())
S = {k: v for k, v in C["shots"]["S8.3"].items() if k not in ("melt", "fix", "keep_sign", "faces")}
S["face"] = "a white man with an ordinary face"; d = C["arms"]["d"]; X0 = O.relative_to(R)
C["shots"] = {"S8.3na": {**S, "frames_from": f"{X0}/layout/S8.3"}, "S8.3nb": {**S, "frames_from": f"{X0}/layout/S8.3"}, "S8.3nc": {**S, "stills": ["first"], "frames_from": f"{X0}/layout/S8.3"}}
for s, st in {"S8.3nd": ["first", "4748"], "S8.3ne": ["first", "4748"], "S8.3nf": ["first", "4716", "4748"]}.items():       # one wrong man only: bald late; silver late; silver, then nearly himself
    C["shots"][s] = {**S, "stills": st, "frames_from": f"{X0}/layout/S8.3"}
for s in ("S8.3na", "S8.3nf"): C["shots"][s]["rings"] = f"renders/m5/look66/rings/{s}"
C["arms"] = {"hs": {**d, "half": "lh"}, "hl": {**d, "half": "lh", "sig2": "0.725, 0.421875, 0.0"}, "t2": {**d, "size": [448, 256]}, "d": d, "lo": {**d, "size": [576, 320]}, "ti": {**d, "size": [448, 256], "stages": 1}, "lw": {**d, "size": [576, 320], "guide": .55, "still": .7}}
(R / "scratch/m5_review/r66/look66.json").write_text(json.dumps(C, indent=1, ensure_ascii=False) + "\n")
SRC = {"S8.3nd": {4689: "S8.3", 4748: "S8.3m3"}, "S8.3ne": {4689: "S8.3", 4748: "S8.3m2"}, "S8.3nf": {4689: "S8.3", 4716: "S8.3m2", 4748: "S8.3"}}
for s in C["shots"]:
    (O / f"out/{s}_set").mkdir(parents=True, exist_ok=True)
    for f, m in SRC.get(s, {4689: "S8.3", 4716: "S8.3m2", 4748: "S8.3m3"}).items():
        q = O / f"out/{s}_set/{f}.png"
        if not q.exists(): os.symlink(O / f"out/{m}_set/{f}.png", q)
for s in ("S8.3na", "S8.3nc", "S8.3nd", "S8.3ne", "S8.3nf"):
    if not (O / f"dark/{s}").exists(): os.symlink("S8.3", O / f"dark/{s}")
n = O / "dark/S8.3nb"; n.mkdir(exist_ok=True)
for f in range(4689, 4770):
    w = [np.interp(f, [4698, 4716], [1, 0]), np.interp(f, [4698, 4716, 4730, 4748], [0, 1, 1, 0]), np.interp(f, [4730, 4748], [0, 1])]
    cv2.imwrite(str(n / f"{f:04d}.png"), np.clip(sum(a * cv2.imread(str(O / f"dark/{m}/{f:04d}.png"))[:, :, :3].astype(np.float32) for a, m in zip(w, ("S8.3", "S8.3m2", "S8.3m3"))) + .5, 0, 255).astype(np.uint8))
print("SETUP", list(C["shots"]), list(C["arms"]))
for s, w in {"S8.3nf": {"S8.3m2": ([4698, 4713, 4728, 4738], [0, 1, 1, 0])}, "S8.3na": {"S8.3m2": ([4698, 4713, 4724, 4744], [0, 1, 1, 0]), "S8.3m3": ([4724, 4744], [0, 1])}}.items():
    # the light pass takes broad brightness from the installed picture: of the man he is for the moment
    for k in ("layout",):
        if not (O / f"{k}/{s}").exists(): os.symlink("S8.3", O / f"{k}/{s}")
    n = O / f"light/{s}"; n.mkdir(exist_ok=True)
    for f in range(4689, 4770):
        g = {m: float(np.interp(f, *v)) for m, v in w.items()}; g["S8.3"] = 1 - sum(g.values())
        cv2.imwrite(str(n / f"{f:04d}.png"), np.clip(sum(a * cv2.imread(str(O / f"light/{m}/{f:04d}.png"))[:, :, :3].astype(np.float32) for m, a in g.items() if a) + .5, 0, 255).astype(np.uint8))
    for e in ("", "_hd"):
        q = O / f"out/{s}t_d_s139{e}"
        if not q.is_symlink(): os.symlink(f"{s}t_hl_s139{e}", q)
