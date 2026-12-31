"""cam75.py: S4.5a's camera (decisions 283): one whole sugar push, beats 90 to 96, from the side, still, feet in the picture. Projects the recorded class and crowd, lists who stands between the lens and the couple (hidden for the
shot, camera_plan.py's rule), writes renders/m5/cameras/S4.5a/camera.npz and the entry in config/m5_cameras.json.  cam75.py <x> <y> <z> <target z> <lens> [--write]"""
import json, sys, numpy as np
from pathlib import Path
R = Path("/home/antiai-aiclub/Projects/sugar-push"); A, B = 1796, 1915; a = [float(v) for v in sys.argv[1:6]]; loc, tgt, lens = np.array(a[:3]), np.array([-.35, -2.4, a[3]]), a[4]
z_ = (loc - tgt) / np.linalg.norm(loc - tgt); x_ = np.cross([0, 0, 1], z_); x_ /= np.linalg.norm(x_); y_ = np.cross(z_, x_); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x_, y_, z_, loc
def px(p): q = (p - loc) @ M[:3, :3]; d = -q[..., 2]; k = lens / 36 * 1920; return np.stack([960 + k * q[..., 0] / d, 540 - k * q[..., 1] / d], -1), d
Z = np.load(R / "renders/m3/dance/replay_C3/19.1_25.1/joints.npz", allow_pickle=True); C = np.load(R / "renders/m5/crowd_solved/chorus1/joints.npz", allow_pickle=True)
def tracks():
    for z in (Z, C):
        fr = [int(v) for v in z["frames"]]; i0, i1 = fr.index(A), fr.index(B)
        for k in z.files:
            if k.startswith("kp_"): yield k[3:], z[k][i0:i1 + 1]
T = dict(tracks()); D = min(px(T[k])[1].min() for k in ("follow3", "lead2")); hid = []
for n, p in T.items():
    if n in ("follow3", "lead2"):
        q, d = px(p); print(n, "x %d-%d y %d-%d" % (q[..., 0].min(), q[..., 0].max(), q[..., 1].min(), q[..., 1].max()), "first", q[0].min(0).round(), "last", q[-1].min(0).round()); continue
    q, d = px(p); near = (d > -.3) & (d < D - .1) & (np.abs(((p - loc) @ x_)) < d * 18 / lens + .5)
    if near.any(): hid.append(n); print("in the way", n, "at", np.round(p[0].mean(0), 1), int(near.any(1).sum()), "frames")
if "--write" in sys.argv:
    o = R / "renders/m5/cameras/S4.5a"; o.mkdir(exist_ok=True); F = np.arange(A, B + 2); np.savez(o / "camera.npz", frames=F, matrix_world=np.repeat(M[None], len(F), 0), lens=lens, sensor_width=36.0, size=np.array([1280, 704]), rig_frames=F.astype(float))
    (o / "hidden.json").write_text(json.dumps({"hidden": sorted(hid), "rule": "anyone between the lens and the couple in the frame's width (scratch/m5_review/r75/cam75.py)"}, indent=1)); print("written", o)
