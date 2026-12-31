"""wide_light.py <shot> <seed> <t1> .. <t7>: the light under the wide's take: every partner's own approved picture, cross-faded over seven frames where the take really turns one into the next (as r66/setup.py); links the hl take as the finished one"""
import json, os, sys
from pathlib import Path
import cv2, numpy as np
R = Path("/home/antiai-aiclub/Projects/sugar-push"); O = R / "renders/m5/look"; P = R / "renders/m5/ending48/parts"; s, seed, T = sys.argv[1], sys.argv[2], [float(x) for x in sys.argv[3:]]; assert len(T) == 7
W = ["own_7261", "f18_7276", "f44_7296", "f24_7317", "f32_7343", "f50_7358", "f36_7378", "own_7398"]; X = {"f24_7317": ["f24_7343"], "f32_7343": ["f32_7337"]}
Q = [{int(p.stem): p for w in [n] + X.get(n, []) for p in (P / f"w_{w}").glob("S12*/frames/*.png")} for n in W]; n = O / f"light/{s}"
if n.is_symlink(): n.unlink()                                                                # (a link of mine to the unblended light)
n.mkdir(exist_ok=True); e = [-1e9] + T + [1e9]
for f in range(7261, 7422):
    q = f if f <= 7417 else 2 * 7417 - f; im = 0
    for i in range(8):
        w = float(np.clip((q - e[i]) / 7 + .5, 0, 1) - np.clip((q - e[i + 1]) / 7 + .5, 0, 1))
        if w > 0: im = im + w * cv2.imread(str(Q[i][min(max(q, min(Q[i])), max(Q[i]))]))[:, :, :3].astype(np.float32)
    cv2.imwrite(str(n / f"{f:04d}.png"), np.clip(im + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
for x in ("", "_hd"):
    d = O / f"out/{s}t_d_s{seed}{x}"
    if not d.is_symlink(): os.symlink(f"{s}t_hl_s{seed}{x}", d)
print("LIGHT", s, T)
