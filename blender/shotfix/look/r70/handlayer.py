"""handlayer.py: his hand of S10.6 alone, as pictures with transparency: comp.py run over black and over white gives colour and alpha exactly (for Codex's version of the bridge, human interventions 155)"""
import cv2, numpy as np, subprocess
from pathlib import Path
R = Path("/home/antiai-aiclub/Projects/sugar-push"); W = R / "renders/m5/look70/handlayer"; D = R / "scratch/codex/look55/bridge/given/hand"; D.mkdir(parents=True, exist_ok=True)
for n, c in (("black", 0), ("white", 255)):
    (W / f"{n}_in").mkdir(parents=True, exist_ok=True)
    for f in range(6209, 6270): cv2.imwrite(str(W / f"{n}_in/{f}.png"), np.full((1080, 1920, 3), c, np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    subprocess.run([str(R / ".venv/bin/python"), "scratch/m5_review/r67/comp.py", str(W / f"{n}_in"), str(W / n)], cwd=R, check=True)
for f in range(6209, 6270):
    b, w = (cv2.imread(str(W / f"{n}/{f}.png")).astype(np.float32) for n in ("black", "white")); a = np.clip(1 - (w - b).mean(2) / 255, 0, 1); c = np.where(a[..., None] > .02, b / np.maximum(a[..., None], .02), 0)
    cv2.imwrite(str(D / f"{f}.png"), np.dstack([np.clip(c + .5, 0, 255), a * 255 + .5]).astype(np.uint8))
print("HAND", len(list(D.glob("*.png"))))
