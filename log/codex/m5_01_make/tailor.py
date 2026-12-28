from shared import *
import ctypes as C


def cloth_info(k, r):
    p = r['p']
    j = r['j']
    ix = r['lp']
    uv = r['uv']
    e = r['edges']
    assert np.all(r['size'] == 4)
    c = np.repeat(r['ids'], 4)
    ids = np.empty(len(p), 'i')
    ids[ix] = c
    out = np.zeros((len(p), 5), 'f')
    out[:, 0] = ids
    for sign, ix0 in [(1, 7), (-1, 11)]:
        which = (ids == 2) & (p[:, 0]*sign > 0)
        el = j[ix0+1]
        l = unit(el-j[ix0])
        d = unit(j[ix0+2]-el)
        q = 1000*(p[which]-el)
        u = q@unit(d+l)
        v = q@unit(np.cross(l, d))*(-sign)
        c = q@unit(d-l)
        mid = np.sqrt((u+12)**2+47**2)*(.397 if k else .336)+(-1 if k else -9)
        out[which, 1:4] = np.stack([u, v, c-mid], 1)
    # seams by split UV corners and distance over pattern
    ref = np.zeros((len(p), 2), 'f')
    ref[ix] = uv
    seam = np.unique(ix[norm(ref[ix]-uv).ravel() > 1e-4])
    dis = np.full(len(p), 99, dtype='f')
    dis[seam] = 0
    a, b = e.T
    dw = norm(p[a]-p[b]).ravel()*1000
    for step in range(10):
        np.minimum.at(dis, a, dis[b]+dw)
        np.minimum.at(dis, b, dis[a]+dw)
    out[:, 4] = dis
    np.save(tmp/f'pattern{k}.npy', out)
    return out


def forces(k):
    m = np.load(tmp/f'motion{k}.npz')
    M = m['M']
    j = m['j']

    def acc(q, omega, damping, scale):
        a = np.gradient(np.gradient(q, axis=0), axis=0)*900
        return -spring(a, omega, damping)*scale

    def angle(i):
        a, b = map(unit, [j[:, i+1]-j[:, i], j[:, i+2]-j[:, i+1]])
        return np.arccos(np.clip((a*b).sum(1), -1, 1))*57.296

    def axis(q): return np.einsum('nij,ni->nj', M[:, 3, :3, :3], q)
    col = []
    for i, l in [(7, 14), (11, 17)]:
        e = j[:, i+1]
        knee = j[:, l+1]
        foot = j[:, l+2]
        flex = np.clip((angle(i)-15)/84, .04, 1.17)
        lift = -axis(unit(e-j[:, i]))[:, 1]
        bend = np.clip((angle(l)-10)/51, 0, 1.26)
        strike = -axis(unit(knee-j[:, l]))[:, 1]
        # ankle angle, axial drag, shoulder pull
        toe = np.clip(M[:, l+2, 2, 1]*2, -.9, .9)
        sway = np.tanh(acc(e, 3.7, .64, .14)[:, 2])
        twist = axis(e-j[:, 3])[:, 1]*4+.9
        for x in (flex, lift, bend, strike, toe, sway, twist):
            col.append(.67*x+.33*spring(x, 4.35))
    waist = mat(M[:, 0], [0, 0, .95])
    shoulder = mat(M[:, 3], [0, .02, 1.34])
    lag = acc(.65*waist+.35*shoulder, 2.24, .53, 4.8)
    lag = 13*np.tanh(lag/13)*[1, 1, .53]
    turn = acc(M[:, 0, :3, 0]*.19, 2.9, .57, 2.8)
    inertia = acc(shoulder, 3.87, .68, 1.3)
    print('hem drift mm', lag.min(0), lag.max(0))
    return np.ascontiguousarray(np.column_stack(col+[lag, 6*np.tanh(turn/6), 3.7*np.tanh(inertia/3.7), M[:, 0, :3, 0], M[:, 0, :3, 1]]), 'f')


def run(k):
    r = np.load(tmp/f'rest{k}.npz')
    p = r['p']
    lp = r['lp']
    e = r['edges']
    t = cloth_info(k, r)
    f = forces(k)
    seq = np.memmap(tmp/f'raw{k}', dtype='f', mode='r').reshape(len(frames), len(p), 3)
    baked = np.memmap(tmp/f'baked{k}', dtype='f', mode='w+', shape=seq.shape)
    clock('drape', k)
    cloth = C.CDLL(str(tmp/'cloth.so'))
    cloth.drape.restype = None
    cloth.drape(k, len(frames), len(p), len(lp)//4, len(e), *
                [C.c_void_p(a.ctypes.data) for a in [p, t, lp, e, f, seq, baked]], int(os.environ.get('THREADS', 12)))
    clock('finished', k, np.abs(baked-seq).max())
    del baked


for k in [0, 1]:
    run(k)
