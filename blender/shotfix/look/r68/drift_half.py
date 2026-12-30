"""drift_half.py: S11.3kd's picture in between (6447): the suited man as the small take has him there, with the other man's head (from the still at 6463), shifted to where his own is"""
import cv2, numpy as np
from pathlib import Path
R = Path("/home/antiai-aiclub/Projects/sugar-push"); O = R / "renders/m5/look"; S = O / "out/S11.3kd_set"
c = cv2.VideoCapture(str(R / "assets/gen/m5/look/S11.3kd_6431-6479_lo_s139.mp4")); c.set(cv2.CAP_PROP_POS_FRAMES, 16); a = c.read()[1]
p = cv2.imread(str(S / "6463.png"))[:, :, :3]; h, w = p.shape[:2]; f = w / 1280; print("sizes", a.shape, p.shape)
g = a.shape[1] / 1920 * 4; a = cv2.resize(a[round(g):a.shape[0] - round(g)], (w, h), interpolation=cv2.INTER_CUBIC)          # (4 lines more at top and bottom of 1088)
L = [cv2.cvtColor(cv2.resize(cv2.imread(str(O / f"layout/S11.3k3/{q}.png"))[:, :, :3], (1280, 720)), cv2.COLOR_BGR2GRAY) for q in (6463, 6447)]
t = L[0][60:210, 840:960]; r = cv2.matchTemplate(L[1][20:260, 780:1040], t, cv2.TM_CCOEFF_NORMED); _, v, _, (x, y) = cv2.minMaxLoc(r); dx, dy = x + 780 - 840, y + 20 - 60; print("head moved", dx, dy, round(v, 3))
P = [(838, 118), (846, 78), (872, 58), (915, 55), (948, 74), (962, 112), (956, 160), (940, 178), (934, 205), (905, 214), (880, 222), (862, 214), (846, 190), (838, 150)]
m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.int32([(q * f, z * f) for q, z in P])], 255); T = np.float32([[1, 0, dx * f], [0, 1, dy * f]])
m = cv2.GaussianBlur(cv2.warpAffine(m, T, (w, h)), (0, 0), 3 * f)[..., None] / 255.; b = cv2.warpAffine(p, T, (w, h), borderMode=cv2.BORDER_REPLICATE)
cv2.imwrite(str(S / "6447.png"), np.clip(a * (1 - m) + b * m + .5, 0, 255).astype(np.uint8)); cv2.imwrite("/tmp/claude-1000/s/302920549350/scratchpad/half.jpg", np.hstack([cv2.resize(cv2.imread(str(S / q)), (960, 540)) for q in ("6447.png", "6463.png")]))
