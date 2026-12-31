"""M5/M6: pictures of a cut for the audit apps that can't watch a film: a picture every <step> seconds with its time and shot, <cols> x <rows> to a sheet: <cut.mp4> <out folder> [step=2] [cols=4] [rows=4]"""
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import animatic as X  # noqa: E402

src, out = Path(sys.argv[1]), Path(sys.argv[2])
step, cols, rows = (int(v) for v in (sys.argv[3:6] + ["2", "4", "4"][len(sys.argv) - 3:]))
out.mkdir(parents=True, exist_ok=True)
order = [(s, *X.shot_range(s)) for S in X.A["slices"].values() if isinstance(S, dict) for s in S["shots"]]
W, H, B = 640, 360, 30
r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-vf", f"select=not(mod(n\\,{step * 30})),scale={W}:{H}:flags=area", "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
F = np.frombuffer(r, np.uint8).reshape(-1, H, W, 3)
T = []
for i, a in enumerate(F):
    f = i * step * 30
    s = next((s for s, p, q in order if p <= f <= q), "")
    t = np.zeros((H + B, W, 3), np.uint8)
    t[:H] = a
    cv2.putText(t, f"{f // 1800}:{f // 30 % 60:02d}   {s}", (8, H + 22), cv2.FONT_HERSHEY_SIMPLEX, .62, (235, 235, 235), 1, cv2.LINE_AA)
    T.append(t)
n = cols * rows
for k in range(0, len(T), n):
    q = T[k:k + n] + [np.zeros_like(T[0])] * (n - len(T[k:k + n]))
    p = out / f"sheet_{k // n + 1:02d}.jpg"
    cv2.imwrite(str(p), np.vstack([np.hstack(q[j:j + cols]) for j in range(0, n, cols)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
    print(p, p.stat().st_size // 1024, "KiB")
