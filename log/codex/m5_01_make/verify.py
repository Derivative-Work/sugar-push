"""Check the reloaded file. Reuse only the original extraction as a motion reference."""
from mathutils.bvhtree import BVHTree as BV
import bpy as b
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from shared import *  # noqa: E402
s = b.context.scene
new = b.data.collections['NEW']
print('Baked', s.frame_start, s.frame_end, len(new.objects))
print(b.data.texts['REPLACES'].as_string())
assert not len(b.data.libraries)
assert not len([im for im in b.data.images if im.source == 'FILE' and not im.packed_file])
assert s.frame_start == F0 and s.frame_end == F1
assert set(b.data.texts['REPLACES'].as_string().splitlines()) == set(x for n in names for x in n[2:])
for n in names:
    for name in n[2:]:
        assert b.data.objects[name].hide_render and b.data.objects[name].hide_viewport
    for name in n[0:2]:
        assert not b.data.objects[name].hide_render


def get(name): return s.objects[name].evaluated_get(b.context.evaluated_depsgraph_get())


def getmesh(name):
    o = get(name)
    return mat(np.array(o.matrix_world, 'f'), xyz(o.data))


def hair(name):
    o = get(name)
    a = np.empty((len(o.data.points), 3), 'f')
    o.data.position_data.foreach_get('vector', a.ravel())
    return a


def tree(Q, F):
    ix = np.unique(F)
    lookup = np.full(len(Q), -1, 'i')
    lookup[ix] = np.arange(len(ix))
    return BV.FromPolygons(Q[ix].tolist(), lookup[F].tolist(), all_triangles=True)


motion = [np.load(tmp/f'motion{k}.npz') for k in range(2)]
rest = [np.load(tmp/f'rest{k}.npz') for k in range(2)]
skin = [m['skin'] for m in motion]
shoes = [m['shoes'] for m in motion]
long = np.load(tmp/'long.npy')
levels = [(F0, F1), (max(F0, 521), min(619, F1))]
history = {}


def stat(key, n):
    history.setdefault(key, []).append([f, float(n)])


def maxdist(Q): return np.sqrt(np.max(np.einsum('...i,...i->...', Q, Q)))*1000


def cloth(k):
    main, facings = [('Follow | Cotton & denim', 'Follow | Buttons, loops & rivets'),
                     ('Lead | Worsted two-piece', 'Lead | Hip pockets')][k]
    panel = getmesh(main)
    trim = getmesh(facings)
    if not i:
        faces[k] = np.vstack([triangles(get(main).data), triangles(get(facings).data)+len(panel)])
        edges[k] = rest[k]['edges']
        seq[k] = np.memmap(tmp/f'baked{k}', mode='r', dtype='f').reshape(len(frames), -1, 3)
    stat(f'{k} cloth error', maxdist(panel-seq[k][i]))
    pr = panel-raw[k][i]
    if i:
        old, base, sub, acc = prev[k]
        d = panel-old
        stat(f'{k} cloth step', maxdist(d))
        stat(f'{k} kit step', maxdist(raw[k][i]-raw[k][i-1]))
        stat(f'{k} details step', maxdist(trim-sub))
        stat(f'{k} residual step', maxdist(pr-base))
        a, b = edges[k].T
        change = abs(norm(panel[a]-panel[b])-norm(old[a]-old[b]))
        stat(f'{k} edge delta', 1000*change.max())
        stat(f'{k} p99 edge delta', 1000*np.partition(change.ravel(), int(len(a)*.99))[int(len(a)*.99)])
        if i > 1:
            stat(f'{k} second difference', maxdist(d-acc))
    else:
        d = None
    prev[k] = (panel, pr, trim, d)
    return np.vstack([panel, trim])


def broad(p, q, margin):
    return ((p >= q.min(0)-margin) & (p <= q.max(0)+margin)).all(1)


def skin_test(k, j):
    Q = P[k]
    F = faces[k]
    B = body[j]
    T = bt[j]
    overlaps = 0
    for part in [-1, 1, 0, 2]:
        mask = zone[j] == part
        if not mask.any():
            continue
        valid = broad(Q, B[mask], .022 if j == k else .080)
        if not valid.any():
            continue
        a = tree(Q, F[np.any(valid[F], 1)])
        other = tree(B, T[mask[T[:, 0]]])
        overlaps += len(a.overlap(other))
        if j != k or abs(part) == 1:
            if j == k:
                root = rest[j]['j'][9 if part > 0 else 13]
                mask &= (rest[j]['skin']-root)@unit(np.array([.42*part, -.68, -.60])) > .036
            if mask.any():
                d = min(a.find_nearest(v)[-1] for v in B[mask])
                stat('own hand gap' if j == k else 'partner gap', 1000*d)
    stat(f'{k} vs {j} skin overlaps', overlaps)


def wardrobe():
    valid = broad(P[0], P[1], .04)
    other = broad(P[1], P[0], .04)
    n = 0
    if valid.any() and other.any():
        a = tree(P[0], faces[0][np.any(valid[faces[0]], 1)])
        b = tree(P[1], faces[1][np.any(other[faces[1]], 1)])
        n = len(a.overlap(b))
    stat('garment pairs', n)


prev = {}
faces = {}
edges = {}
seq = {}
bt = {}
zone = []
raw = [np.memmap(tmp/f'raw{k}', mode='r', dtype='f').reshape(len(frames), -1, 3) for k in range(2)]
for k, r in enumerate(rest):
    x, y, z = r['skin'].T
    zone.append(np.where(abs(x) > .34, np.sign(x), np.where(z > 1.16, 0, 2)))
for i, f in enumerate(frames):
    s.frame_set(f)
    P = [cloth(k) for k in range(2)]
    body = [getmesh(n[1]) for n in names]
    for k, n in enumerate(names):
        if i == 0:
            bt[k] = triangles(get(n[1]).data)
        stat(f'{k} body error', maxdist(body[k]-skin[k][i]))
        X = getmesh(['Follow | Blue flats', 'Lead | Two-tone flats'][k])
        stat(f'{k} shoe error', maxdist(X-shoes[k][i]))
    for k in range(2):
        for j in [0, 1]:
            skin_test(k, j)
        X = getmesh(['Follow | Blue flats', 'Lead | Two-tone flats'][k])
        sh = tree(X, rest[k]['shoetri'])
        for j in (0, 1):
            # Test both hems against the complete shoe meshes, socks included.
            pj = P[j]
            lo, hi = X.min(0)-.025, X.max(0)+.025
            sel = np.all((pj >= lo) & (pj <= hi), axis=1)
            face = faces[j][np.any(sel[faces[j]], axis=1)]
            count = len(sh.overlap(tree(pj, face))) if len(face) else 0
            stat(f'{j} vs {k} shoe overlaps', count)
    wardrobe()
    q = hair('Follow | Loose lengths')
    if i == 0:
        c = b.data.objects['Follow | Loose lengths'].data
        offset = np.empty_like(q)
        c.attributes['fiber'].data.foreach_get('vector', offset.ravel())
        print('hair', len(c.curves), len(get('Lead | Coils').data.curves), flush=True)
        assert not np.isnan(q).any()
    stat('pinned hair error', maxdist((q-offset).reshape(len(long[i]), 15, -1, 3)[:, ::3, :27]-long[i, :, None,:27]))
    L = norm(np.diff(q.reshape(-1, 50, 3), axis=1)).sum(1)
    if not i:
        low = L
        high = L
    low = np.minimum(low, L)
    high = np.maximum(high, L)
    if i:
        step = q-q0
        stat('hair step', maxdist(step))
        if i > 1:
            stat('hair second difference', maxdist(step-dq))
        dq = step
    q0 = q
    if i % 20 == 0:
        clock(f)
print('length change by strand, mm', np.percentile((high-low)*1000, [50, 95, 99, 100]))
for key, data in history.items():
    out = []
    for a, b1 in levels:
        vals = [(x, f) for f, x in data if a <= f <= b1]
        if vals:
            x, g = (min if 'gap' in key else max)(vals)
            out.append((round(x, 6), g))
    print(key, out)
clock('reopened and checked')
if os.environ.get('FASTEXIT'):
    os._exit(0)
