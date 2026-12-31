import numpy as np, json
exec(open("scratch/m5_phone/solve.py").read().split("best = []")[0].replace('print("cuff', '#').replace('print("surface', '#'))
PK_ = dict(th=31.0, ro=0.0, ya=0.0, x0=0.002, y0=0.082)
Q = rot(*np.radians([PK_["th"], PK_["ro"], PK_["ya"]])); near = np.array([PK_["x0"], PK_["y0"], 0.0]); D = (P - near) @ Q
inxy = (np.abs(D[:, 0]) < LX + 0.0005) & (D[:, 1] > -0.0005) & (D[:, 1] < 2 * LY + 0.0005); zb = D[inxy, 2].max() + 0.0004
c3 = near + Q @ np.array([0, 0, zb + LZ])                       # the near end's middle, at the slab's mid-plane
ctr = c3 + Q @ np.array([0, LY, 0])
# (a) hand surface points inside the slab, how deep
Ld = (P - ctr) @ Q; hd = np.minimum.reduce([LX - np.abs(Ld[:, 0]), LY - np.abs(Ld[:, 1]), LZ - np.abs(Ld[:, 2])]); print("(a) hand points inside the slab:", int((hd > 0).sum()), "deepest mm", round(float(hd.max() * 1000), 2) if (hd > 0).any() else 0.0)
# (b) slab surface points inside the hand, by winding number over the hand + forearm mesh
gx, gy, gz = np.meshgrid(np.linspace(-LX, LX, 19), np.linspace(-LY, LY, 37), np.linspace(-LZ, LZ, 5), indexing="ij"); box = np.stack([gx, gy, gz], -1).reshape(-1, 3); shell = np.minimum.reduce([LX - abs(box[:, 0]), LY - abs(box[:, 1]), LZ - abs(box[:, 2])]) < 1e-9; pts = (box[shell] @ Q.T) + ctr
tri = L[Th].astype(float); wn = np.zeros(len(pts))
for i, p in enumerate(pts):
    a, b, c = tri[:, 0] - p, tri[:, 1] - p, tri[:, 2] - p; la, lb, lc = (np.linalg.norm(v, axis=1) for v in (a, b, c)); num = np.einsum("ij,ij->i", a, np.cross(b, c)); den = la * lb * lc + np.einsum("ij,ij->i", a, b) * lc + np.einsum("ij,ij->i", b, c) * la + np.einsum("ij,ij->i", c, a) * lb; wn[i] = (2 * np.arctan2(num, den)).sum() / (4 * np.pi)
ins = np.abs(wn) > 0.5; print("(b) slab points inside the hand:", int(ins.sum()), "of", len(pts))
from scipy.spatial import cKDTree
if ins.any(): print("    deepest mm", round(float(cKDTree(P).query(pts[ins])[0].max() * 1000), 2))
# (c) the cuff and the wrist crease, every frame the phone shows
Z = np.load("scratch/m5_phone/hand.npz"); Bn = list(Z["bones"]); Bf = Z["B"].astype(float); fr = Z["frames"]; Sx = Z["S"].astype(float); dmin = []; ymin = []; wmin = []
for i in range(len(fr)):
    W_ = Bf[i, Bn.index("LeftHand"), 0]; MK_ = Bf[i, Bn.index("LeftHandMiddle1"), 0]; IX_ = Bf[i, Bn.index("LeftHandIndex1"), 0]; PKk = Bf[i, Bn.index("LeftHandPinky1"), 0]
    y_ = (MK_ - W_) / np.linalg.norm(MK_ - W_); n_ = np.cross(IX_ - W_, PKk - W_); n_ /= np.linalg.norm(n_); n_ = -n_; x_ = np.cross(y_, n_); x_ /= np.linalg.norm(x_); n_ = np.cross(x_, y_); R_ = np.stack([x_, y_, n_], 1)
    if i == list(fr).index(2671): print("    handedness check, local x-axis agrees with the solve's:", round(float(x_ @ x), 4), "normal", round(float(n_ @ n), 4))
    w = pts @ R_.T + W_; dmin.append(cKDTree(w).query(Sx[i])[0].min()); wmin.append(np.linalg.norm(w - W_, axis=1).min()); ymin.append(np.array([0]))
print("(c) slab to the sleeve, every one of %d frames: least cm %.2f at frame %d" % (len(fr), 100 * min(dmin), int(fr[int(np.argmin(dmin))])))
cor = np.array([[sx * LX, sy * LY, sz * LZ] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]) @ Q.T + ctr; print("    slab to the wrist joint, least cm", round(100 * min(wmin), 2)); print("    slab's least y in the hand's frame (wrist crease 0) cm %.2f | corners z mm" % (100 * cor[:, 1].min()), (cor[:, 2] * 1000).round(0).tolist())
print("    near edge bottom above the palm skin mm", round(float((c3 - Q @ np.array([0, 0, LZ]))[2] * 1000), 1), "(skin about 20)")
json.dump({"Q": Q.tolist(), "c": ctr.tolist(), "params": PK_, "size_mm": [71, 147, 8]}, open("scratch/m5_phone/pick.json", "w"))
