import numpy as np, itertools, json
A = np.load("scratch/m5_phone/hand1.npz"); Bo = list(A["bones"]); f = 0
H, Th, S, B = A["H"][f].astype(float), A["Th"], A["S"][f].astype(float), A["B"][f].astype(float)
W = B[Bo.index("LeftHand"), 0]; MK = B[Bo.index("LeftHandMiddle1"), 0]; IX = B[Bo.index("LeftHandIndex1"), 0]; PK = B[Bo.index("LeftHandPinky1"), 0]
y = (MK - W) / np.linalg.norm(MK - W); n = np.cross(IX - W, PK - W); n /= np.linalg.norm(n); n = n if n[2] > 0 else -n; x = np.cross(y, n); x /= np.linalg.norm(x); n = np.cross(x, y); R = np.stack([x, y, n], 1)
L = (H - W) @ R; Sl = (S - W) @ R; print("cuff y max", Sl[:, 1].max().round(4), "hand local y range", L[:, 1].min().round(3), L[:, 1].max().round(3))
# the palm side of the hand: dense surface samples with outward normals
T = L[Th]; nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ar = np.linalg.norm(nn, axis=1); nn /= np.maximum(ar, 1e-12)[:, None]
rng = np.random.default_rng(3301); P, N = [], []
k = np.maximum(1, (ar / 2 / 1.0e-6 * 0.6).astype(int)).clip(1, 60)
for t, c, nm in zip(T, k, nn):
    u = rng.random((c, 2)); m = u.sum(1) > 1; u[m] = 1 - u[m]; P.append(t[0] + u[:, :1] * (t[1] - t[0]) + u[:, 1:] * (t[2] - t[0])); N.append(np.repeat(nm[None], c, 0))
P = np.concatenate(P); N = np.concatenate(N); use = P[:, 1] > 0.03; P, N = P[use], N[use]; print("surface samples", len(P))
LX, LY, LZ = 0.0355, 0.0735, 0.004
def rot(th, ro, ya):
    cx, sx, cy, sy, cz, sz = np.cos(th), np.sin(th), np.cos(ro), np.sin(ro), np.cos(ya), np.sin(ya)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]); Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]); return Rz @ Rx @ Ry
best = []
for th, ro, ya, x0, y0 in itertools.product(np.radians([16, 20, 24, 28, 32, 36, 40, 45]), np.radians([-16, -8, 0, 8, 16]), np.radians([-10, 0, 10, 20]), [-0.004, 0.004, 0.012, 0.018, 0.024], [0.060, 0.064]):
    Q = rot(th, ro, ya); near = np.array([x0, y0, 0.0]); ctr = near + Q @ np.array([0, LY, 0])      # near-end middle at (x0, y0), the slab's bottom plane through it at z0 (found next)
    D = (P - near) @ Q           # box frame, origin at the near end's middle of the mid-plane
    inxy = (np.abs(D[:, 0]) < LX) & (D[:, 1] > 0) & (D[:, 1] < 2 * LY); 
    if inxy.sum() < 200: continue
    # top of the hand under the slab: points whose normal faces up toward the slab; the bottom plane just above the highest
    z = D[inxy, 2]; top = z.max() + 0.0005; zb = top + LZ   # (box mid-plane z in the box frame)
    # after lifting, what stands above the bottom plane within the footprint: none; gap below
    c3 = near + Q @ np.array([0, 0, zb]) ; gap = (zb - LZ) - z
    Ld = (P - c3) @ Q; ins = (np.abs(Ld[:, 0]) < LX - 0.001) & (Ld[:, 1] > 0.001) & (Ld[:, 1] < 2 * LY - 0.001) & (np.abs(Ld[:, 2]) < LZ - 0.001)
    cor = np.array([[sx * LX, sy, sz * LZ] for sx in (-1, 1) for sy in (0, 2 * LY) for sz in (-1, 1)]) @ Q.T + c3
    # distance of the near edge to the cuff
    dcuff = np.linalg.norm(Sl[None] - cor[[0, 1, 4, 5]][:, None], axis=2).min()
    cuffy = (cor[:, 1].min() - Sl[:, 1].max())
    close = (gap < 0.003)
    best.append((float(zb), np.degrees(th), np.degrees(ro), np.degrees(ya), x0, y0, int(inxy.sum()), float(close.mean()), float(np.percentile(gap, 30)), int(ins.sum()), float(dcuff), c3, Q))
print(len(best)); ok = [b for b in best if b[9] == 0]
for b in sorted(ok, key=lambda b: (-b[7], b[0]))[:12]: print("lift %.4f pitch %d roll %d yaw %d x0 %.3f y0 %.3f under %d close %.2f gap30 %.4f in %d cuff %.3f" % b[:11])
print("lowest lift", sorted(ok, key=lambda b: b[0])[0][:6])
print("palm-side top z (mm) by x (cols, mm) and y (rows, mm); '.' = nothing")
xs, ys = np.arange(-0.065, 0.06, 0.01), np.arange(0.03, 0.145, 0.01)
print("      " + " ".join("%4d" % (v * 1000) for v in xs))
for yy in ys:
    r = []
    for xx in xs:
        m = (np.abs(P[:, 0] - xx) < 0.005) & (np.abs(P[:, 1] - yy) < 0.005); r.append("%4d" % (P[m, 2].max() * 1000) if m.any() else "   .")
    print("%4d  " % (yy * 1000) + " ".join(r))
