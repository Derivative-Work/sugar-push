"""light2.py: the light of the breakdown's own shots, where the plain render is speckled or black: from the traced one, darker (stops); the DJ's plain one, darker. And the two hands' outlines (S9.8) cut from the traced picture"""
import os, sys, cv2, numpy as np
from pathlib import Path
R = Path("/home/antiai-aiclub/Projects/sugar-push"); L = R / "renders/m5/look64"; rd = lambda p: (cv2.imread(str(p))[:, :, :3].astype(np.float32) / 255) ** 2.2
for s, src, ev, a, b in (("S9.1", "traced", -.55, 4972, 5052), ("S9.3", "traced", -.8, 5133, 5213), ("S9.6", "plain", -.8, 5356, 5415), ("S9.9", "traced", -.7, 5700, 5781)):
    d = L / f"light2/{s}"; d.mkdir(parents=True); q = sorted((L / f"{src}/{s}/codex/{s}").glob("*.png")); one = None
    for f in range(a, b + 1):
        if len(q) == 1 and one: os.symlink(one, d / f"{f:04d}.png"); continue
        one = d / f"{f:04d}.png"; cv2.imwrite(str(one), np.clip((rd(q[0] if len(q) == 1 else q[f - a]) * 2 ** ev) ** (1 / 2.2) * 255 + .5, 0, 255).astype(np.uint8))
    print("LIGHT2", s, len(list(d.iterdir())), flush=True)
a = cv2.imread(str(L / "traced/S9.8/codex/S9.8/5538.png"))[:, :, :3].astype(np.float32); g = cv2.GaussianBlur(a, (0, 0), 1.2); B, G, Rr = g[..., 0], g[..., 1], g[..., 2]; k = ((Rr > 1.12 * B) & (Rr > 38)).astype(np.uint8); box = np.zeros_like(k); box[270:560, 430:830] = 1; k &= box
n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(k, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))); i = 1 + int(np.argmax(st[1:, 4])); m = (lab == i).astype(np.uint8); print("hands box", st[i]); cv2.imwrite("/tmp/claude-1000/s/302920549350/scratchpad/st/mk.jpg", np.hstack([np.clip(a * 1.5, 0, 255), np.dstack([m * 255.] * 3)])[200:620])
