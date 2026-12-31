"""holes.py <window,...> <fix|none> [frame step]: shirt pixels enclosed by hair pixels, seen from behind (yaw 0, +-40, +-75 deg about the torso), orthographic 6 mm rays -> printed per window"""
import sys, json, importlib
import numpy as np
sys.path.insert(0, "/home/antiai-aiclub/Projects/sugar-push/scratch/m5_hair")
import lib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
av = sys.argv[sys.argv.index("--") + 1:]; wins, fix, st = av[0].split(","), av[1], int(av[2]) if len(av) > 2 else 3
who = av[3] if len(av) > 3 else "follow3"
def label(mask):
    lab = -np.ones(mask.shape, int); n = 0; sizes = []; edge = []
    for a, b in zip(*np.nonzero(mask)):
        if lab[a, b] >= 0: continue
        st_, lab[a, b], sz, e = [(a, b)], n, 0, False
        while st_:
            i, j = st_.pop(); sz += 1
            if i in (0, mask.shape[0] - 1) or j in (0, mask.shape[1] - 1): e = True
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                x, y = i + di, j + dj
                if 0 <= x < mask.shape[0] and 0 <= y < mask.shape[1] and mask[x, y] and lab[x, y] < 0: lab[x, y] = n; st_.append((x, y))
        sizes.append(sz); edge.append(e); n += 1
    return lab, sizes, edge
for win in wins:
    Z, M = lib.load(win); D = lib.Dn(Z, M, who); hair, shirt = D.find("long01", "pony", "braid", "bob", "afro", "short0"), D.find("casualsuit", "suit"); names = M[who]["bones"]; bi = {b: i for i, b in enumerate(names)}
    sl = hl = None
    if fix != "none":
        F = importlib.import_module(fix); sl, hl = F.apply(D, shirt, hair)
    res = []; HIT = []; DEP = []; DEPV = []
    for i in range(0, len(Z["frames"]), st):
        s, h = D.posed(shirt, i, sl), D.posed(hair, i, hl); Ts, Th = D.o[shirt]["tri"], D.o[hair]["tri"]
        Bs = BVHTree.FromPolygons([tuple(v) for v in s], [tuple(int(x) for x in t) for t in Ts], epsilon=0.0); Bh = BVHTree.FromPolygons([tuple(v) for v in h], [tuple(int(x) for x in t) for t in Th], epsilon=0.0)
        bone = D.B[i][bi["mixamorig:Spine2"]]; rot = bone[:3, :3]; fwd0 = rot @ np.array([0, -1, 0]); fwd0[2] = 0; fwd0 /= np.linalg.norm(fwd0); ctr = (D.B[i][bi["mixamorig:Spine1"]] @ np.array([0, 0, 1.13, 1]))[:3]
        row = []
        for yaw in (0, 40, -40, 75, -75):
            a = np.radians(yaw); back = np.array([fwd0[0] * np.cos(a) - fwd0[1] * np.sin(a), fwd0[0] * np.sin(a) + fwd0[1] * np.cos(a), 0]); d = back * 1.0           # ray direction: from behind toward the front (fwd0 turned)
            d = np.array([d[0], d[1], 0.0]); d /= np.linalg.norm(d); up = np.array([0, 0, 1.0]); rt = np.cross(d, up); rt /= np.linalg.norm(rt)
            us, vs = np.arange(-0.24, 0.24, 0.007), np.arange(-0.30, 0.30, 0.007); img = np.zeros((len(vs), len(us)), np.int8); dd = np.zeros_like(img, float); FI = -np.ones(img.shape, int)
            for q, v in enumerate(vs):
                for p, u in enumerate(us):
                    o = ctr + up * (v + 0.10) + rt * u - d * 0.5; rs = Bs.ray_cast(Vector(o), Vector(d), 1.0); FI[q, p] = rs[2] if rs[2] is not None else -1; rh = Bh.ray_cast(Vector(o), Vector(d), 1.0); ts, th = (rs[3] if rs[0] is not None else 9), (rh[3] if rh[0] is not None else 9)
                    img[q, p] = 1 if th < ts and th < 9 else (2 if ts < 9 else 0); dd[q, p] = th - ts if (th < 9 and ts < 9) else 9
            lab, sizes, edge = label(img == 2); area = 0; cells = 0
            for k, (z, e) in enumerate(zip(sizes, edge)):
                if e or z < 2 or z > 250: continue
                m_ = lab == k; nb = np.zeros_like(m_)
                nb[1:] |= m_[:-1]; nb[:-1] |= m_[1:]; nb[:, 1:] |= m_[:, :-1]; nb[:, :-1] |= m_[:, 1:]; nb &= ~m_
                if (img[nb] == 1).mean() > 0.6:
                    area += z * 49; cells += z           # mm2
                    for fi_ in FI[m_]: HIT.append(int(fi_)); DEP.append(0)
                    for a_, b_ in zip(*np.nonzero(m_)): DEPV.append((int(FI[a_, b_]), float(dd[a_, b_])))
            row.append(area)
        res.append((int(Z["frames"][i]), row))
    Tr = D.o[shirt]['rest'][Ts].mean(1); hc = np.array([d_[0] for d_ in DEPV]); dv = np.array([d_[1] for d_ in DEPV])
    if len(hc):
        z_ = Tr[hc, 2]; x_ = Tr[hc, 0]; print('HOLE FACES', win, 'rest z', np.percentile(z_, [0, 10, 50, 90, 100]).round(2), 'x', np.percentile(x_, [0, 10, 50, 90, 100]).round(2), 'hair deeper than the shirt by mm p50/90/max', (np.percentile(dv, [50, 90, 100]) * 1000).round(1), 'hole pixels by z band', {round(float(b), 2): int(((z_ >= b) & (z_ < b + 0.05)).sum()) for b in np.arange(0.95, 1.45, 0.05)})
    a = np.array([r[1] for r in res]); print("HOLES", win, fix, "frames", len(res), "| enclosed mm2 by yaw 0,40,-40,75,-75: mean", a.mean(0).round(0).tolist(), "max", a.max(0).tolist(), "frames with any (yaw 0, 40, -40, 75, -75)", (a > 0).sum(0).tolist(), "worst", [(r[0], r[1]) for r in sorted(res, key=lambda r: -sum(r[1]))[:3]], flush=True)
