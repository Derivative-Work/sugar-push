"""M5: the room's colour in a generated still taken back from our render (human interventions 134): the guided Wan puts magenta patches on the walls and between the floorboards. Only hue and strength of colour change, only where
nobody stands (the person pass); light and detail stay the still's. Usage: .venv/bin/python -I scripts/m5/roomcolour.py <shot> <stills folder> <render folder> <out folder>"""
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
s, src, ren, out = sys.argv[1], *(Path(x) for x in sys.argv[2:5])
out.mkdir(parents=True, exist_ok=False)
for p in sorted(src.glob("*.png")):
    a, b = (cv2.cvtColor(cv2.imread(str(q))[:, :, :3].astype(np.float32) / 255, cv2.COLOR_BGR2LAB) for q in (p, ren / p.name))
    who = cv2.imread(str(ROOT / "renders/m5/looktest3/in" / s / "id" / p.name), -1)[:, :, 0]
    room = (cv2.dilate((who > 0).astype(np.uint8), np.ones((5, 5), np.uint8)) == 0).astype(np.float32)
    w = cv2.GaussianBlur(room, (0, 0), 1.5) * room
    blur = lambda x, r=5: cv2.GaussianBlur(x * room[..., None], (0, 0), r) / np.maximum(cv2.GaussianBlur(room, (0, 0), r), 1e-3)[..., None]
    n = a.copy()
    d = (a[..., 1:] - b[..., 1:])[room > 0].mean(0) * .5                                     # half of the still's own overall tint stays
    n[..., 1:] = a[..., 1:] * (1 - w[..., None]) + w[..., None] * (blur(b[..., 1:]) + d + .25 * (a[..., 1:] - blur(a[..., 1:])))
    cv2.imwrite(str(out / p.name), np.clip(cv2.cvtColor(n, cv2.COLOR_LAB2BGR) * 255 + .5, 0, 255).astype(np.uint8))
print("ROOM", out, len(list(out.glob("*.png"))))
