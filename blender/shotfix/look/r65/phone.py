"""phone.py <frames folder> [<out.png>]: what is left of S8.3's melt on a small screen (the human: "lost at higher compression levels/smaller screens"): the cut at 640x360 / 300 kbit/s and 426x240 / 150 kbit/s, the head followed; how far the head's picture (shape and
brightness, 0-255) is from what it was at the cut's start, against the same for a piece of wall-and-suit beside it that doesn't change (the compression's own noise). Pictures: the head every 10 frames at the smaller size, enlarged"""
import json, os, subprocess, sys, tempfile
from pathlib import Path
import cv2
import numpy as np
sys.path.insert(0, "scripts/m5"); os.environ.setdefault("M5_LOOK", "config/m5_look.json")
import look as L
d = Path(sys.argv[1]); q = L.C["shots"]["S8.3"]["melt"]; F = list(range(4689, 4769)); rows = []
for w, h, br in ((640, 360, 300), (426, 240, 150)):
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "30", "-start_number", str(F[0]), "-i", str(d / "%04d.png"), "-vf", f"scale={w}:{h}:flags=area", "-c:v", "libx264", "-preset", "medium", "-b:v", f"{br}k", "-maxrate", f"{br * 1.5}k", "-bufsize", f"{br * 2}k", "-pix_fmt", "yuv420p", t + "/a.mp4"], check=True)
        c = cv2.VideoCapture(t + "/a.mp4"); V = [c.read()[1] for _ in F]
    k = w / 1920; C = [L.melt_head("S8.3", q, f) for f in F]
    cut = lambda im, x, y, r: cv2.getRectSubPix(im, (int(2 * r * k), int(2 * r * k)), (x * k, y * k)).astype(np.float32)
    H = [cut(v, x + 25, y, 190) for v, (x, y) in zip(V, C)]; B = [cut(v, x - 10, y + 330, 130) for v, (x, y) in zip(V, C)]      # (his chest: the same man's suit all through)
    y_ = lambda a: cv2.GaussianBlur(a @ np.float32([.114, .587, .299]), (0, 0), 1)
    dh, db = ([float(np.abs(y_(a) - y_(X[0])).mean()) for a in X] for X in (H, B))
    print(f"PHONE {d.name if d.name != 'frames' else d.parent.name} {w}x{h} {br} kbit/s: head differs from the start by", " ".join(f"{dh[i]:.1f}" for i in range(0, 80, 8)), f"| mean {np.mean(dh[10:]):.2f} most {max(dh):.2f} | his suit meanwhile {np.mean(db[10:]):.2f}")
    rows.append(np.hstack([cv2.resize(np.clip((H[i] / 255) ** .8 * 255, 0, 255).astype(np.uint8), (220, 220), interpolation=cv2.INTER_CUBIC) for i in range(3, 80, 9)]))
if len(sys.argv) > 2: cv2.imwrite(sys.argv[2], np.vstack(rows))
