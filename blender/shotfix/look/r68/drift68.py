"""drift68.py: S11.3's lead mid-drift: the still that contradicts the guide. The montage's plum-shirted partner (S11.1, variant 0, frame 6298, the same step of the dance) laid by hand-drawn outline over the suited one at 6463; her,
the hands and the room stay the guide's. Out: a guide picture for one VACE still, not a frame of the film"""
import cv2, numpy as np, sys
from pathlib import Path
R = Path("/home/antiai-aiclub/Projects/sugar-push"); L = R / "renders/m5/look68/traced"
P0 = [(786, 100), (797, 74), (826, 58), (862, 60), (884, 78), (892, 108), (889, 142), (880, 162), (905, 176), (935, 192), (950, 232), (951, 300), (946, 362), (930, 410), (918, 436), (925, 470), (926, 505), (916, 545), (907, 600), (888, 650), (874, 720), (762, 720),
      (747, 650), (748, 570), (764, 490), (770, 446), (776, 428), (740, 432), (714, 433), (713, 398), (716, 372), (664, 388), (636, 378), (690, 356), (726, 316), (752, 262), (778, 214), (822, 182), (806, 170), (793, 150), (789, 122)]
P3 = [(838, 82), (855, 62), (890, 53), (935, 62), (964, 85), (968, 120), (958, 165), (944, 192), (985, 232), (1008, 275), (1010, 330), (1000, 420), (1004, 585), (968, 582), (955, 650), (938, 720), (790, 720), (796, 640), (808, 565), (798, 548), (818, 470), (716, 482), (712, 426), (690, 420),
      (662, 418), (650, 410), (720, 378), (790, 310), (832, 240), (878, 220), (862, 195), (845, 172), (842, 130)]
def mask(p, r=0): m = np.zeros((720, 1280), np.uint8); cv2.fillPoly(m, [np.int32(p)], 255); return cv2.dilate(m, np.ones((r, r), np.uint8)) if r else m
a = cv2.resize(cv2.imread(str(L / "S11.1k0/codex/S11.1/6298.png"))[:, :, :3], (1280, 720), interpolation=cv2.INTER_AREA)
src = np.float32([(705, 415), (770, 245), (944, 225), (838, 110), (770, 440), (920, 436)]); dst = np.float32([(715, 452), (830, 268), (1000, 262), (902, 120), (806, 500), (985, 500)])
A = np.vstack([np.linalg.lstsq(np.c_[src[:, i:i + 1], np.ones(6)], dst[:, i], rcond=None)[0] for i in (0, 1)]); M = np.float32([[A[0, 0], 0, A[0, 1]], [0, A[1, 0], A[1, 1]]]); print("DRIFT fit", M.round(3).tolist())
for f in map(int, sys.argv[1:] or ["6463"]):
    b = cv2.resize(cv2.imread(str(L / f"S11.3k3/codex/S11.3/{f}.png"))[:, :, :3], (1280, 720), interpolation=cv2.INTER_AREA); dx = {6463: 0, 6471: -18}[f]; T = M + np.float32([[0, 0, dx], [0, 0, 0]])
    m3 = mask([(x + dx, y) for x, y in P3], 9); bg = cv2.inpaint(b, m3, 7, cv2.INPAINT_TELEA)
    X = np.interp(np.arange(1280) - dx, [600, 708, 826, 902, 1002, 1280], [590, 712, 770, 838, 944, 1220]).astype(np.float32); Y = ((np.arange(720) - M[1, 2]) / M[1, 1]).astype(np.float32); X, Y = np.meshgrid(X, Y)      # (his cuff at the guide's wrist, his shoulders where the guide's are)
    w = cv2.remap(a, X, Y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); m = cv2.GaussianBlur(cv2.remap(mask(P0), X, Y, cv2.INTER_LINEAR), (0, 0), 1.2)[..., None] / 255.
    keep = cv2.GaussianBlur(mask([(560 + dx, 350), (708 + dx, 350), (708 + dx, 488), (560 + dx, 488)]), (0, 0), 1)[..., None] / 255.                       # the hands: the guide's own
    o = (bg * (1 - m) + w * m) * (1 - keep) + b * keep; d = R / "renders/m5/look68/drift/collage"; d.mkdir(exist_ok=True); cv2.imwrite(str(d / f"{f}.png"), np.clip(o + .5, 0, 255).astype(np.uint8)); print("DRIFT", f)
