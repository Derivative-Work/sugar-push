"""drift_man.py: S11.3kd's still at 6463: only the man from the wrong man's still, everything else (her, the room, the hands, the floor) from the shot's own still of that frame"""
import cv2, numpy as np, re, shutil
from pathlib import Path
R = Path("/home/antiai-aiclub/Projects/sugar-push"); O = R / "renders/m5/look/out"; t = (R / "scratch/m5_review/r68/drift68.py").read_text(); ns = {}
exec("import numpy as np, cv2\n" + "\n".join(l for l in t[t.index("P0 = "):t.index("a = cv2.resize")].splitlines()), ns)
src = O / "S11.3kd_set/6463.png"; keep = R / "renders/m5/look/old/S11.3kd_set1/6463_whole.png"
if not keep.exists(): shutil.copy(src, keep)
b, a = cv2.imread(str(keep))[:, :, :3].astype(np.float32), cv2.imread(str(O / "S11.3k3_set/6463.png"))[:, :, :3].astype(np.float32); h, w = b.shape[:2]
X = np.interp(np.arange(1280), [600, 708, 826, 902, 1002, 1280], [590, 712, 770, 838, 944, 1220]).astype(np.float32); Y = ((np.arange(720) + 3.039) / 1.133).astype(np.float32); X, Y = np.meshgrid(X, Y)
m = cv2.max(cv2.remap(ns["mask"](ns["P0"]), X, Y, cv2.INTER_LINEAR), ns["mask"](ns["P3"])); m = cv2.dilate(m, np.ones((13, 13), np.uint8)); m[:, :722] = 0
m = cv2.GaussianBlur(cv2.resize(m, (w, h)), (0, 0), 5)[..., None] / 255.
cv2.imwrite(str(src), np.clip(a * (1 - m) + b * m + .5, 0, 255).astype(np.uint8)); cv2.imwrite("/tmp/claude-1000/s/302920549350/scratchpad/man.jpg", np.clip(1.6 * cv2.imread(str(src)), 0, 255))
