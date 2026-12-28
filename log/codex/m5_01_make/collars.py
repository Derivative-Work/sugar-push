import bpy
import sys
import os
from mathutils.bvhtree import BVHTree as BV
sys.path.insert(0, os.path.dirname(__file__))
from shared import *  # noqa: E402


def fit(k):
    r = np.load(tmp/f'rest{k}.npz')
    p = r['p']
    m = np.load(tmp/f'motion{k}.npz')
    s = m['skin']
    t = r['skintri']
    M = m['M'][:, 3]
    X = np.memmap(tmp/f'baked{k}', mode='r+', dtype='f').reshape(len(frames), -1, 3)
    x, y, z = p.T
    t = t[r['skin'][t[:, 0], 2] > 1.15]
    if k:
        sel = (z > 1.467) & (abs(x) < .084) & (y > -.065)
    else:
        sel = ((z > 1.339) & (z < 1.44) & (abs(x) < .078) & (y < .036)) | (
            (z > 1.269) & (z < 1.344) & (abs(x) < .064) & (y < -.06) & (y > -.13))
    ids = np.flatnonzero(sel)
    index = np.full(len(p), -1, 'i')
    index[ids] = np.arange(len(ids))
    e = index[r['edges']]
    a, b = e[(e >= 0).all(1)].T
    i = np.r_[a, b]
    j = np.r_[b, a]
    w = 1/np.maximum(1, np.bincount(i, minlength=len(ids)))

    def smooth(q):
        return np.array([np.bincount(i, x[j], minlength=len(ids))*w for x in q.T]).T

    def correction(f):
        tree = BV.FromPolygons(s[f].tolist(), t.tolist(), all_triangles=True)
        Q = X[f, ids].astype('d')
        dx = np.zeros_like(Q)
        for step in range(6):
            near = [tree.find_nearest(v, .031) for v in Q+dx]
            ix = [u for u, i in enumerate(near) if i[0] != None]
            normal = np.array([near[u][1] for u in ix])
            dif = Q[ix]+dx[ix]-np.array([near[u][0] for u in ix])
            signed = (dif*normal).sum(1)
            # reject back-facing projections beyond the open skin edges
            mag = np.clip((.00265 if not k else .00165)-signed, 0, .028) * \
                sm(.018, .006, norm(np.cross(dif, normal))[:, 0])
            dx[ix] += normal*mag[:, None]
            for _ in range(2):
                dx = .45*dx+.55*smooth(dx)
        return dx@M[f, :3, :3]
    # Sample close fits through motion, smooth contact corrections in time
    knots = np.unique(np.r_[np.arange(0, len(frames), 5), len(frames)-1])
    corr = np.array([correction(f) for f in knots])
    print(k, len(ids), np.percentile(norm(corr)*1000, [50, 85, 97, 100]), flush=True)
    for f in range(len(frames)):
        w = np.exp(-((knots-f)/4.15)**2)
        delta = np.einsum('i,ijk->jk', w/w.sum(), corr)
        X[f, ids] += delta@M[f, :3, :3].T
    clock('collar', k)


fit(0)
fit(1)
if os.environ.get('FASTEXIT'):
    os._exit(0)
