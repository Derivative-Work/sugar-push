from mathutils.bvhtree import BVHTree as BV
import os
import sys
import bpy
sys.path.insert(0, os.path.dirname(__file__))
from shared import *  # noqa: E402
r = np.load(tmp/'rest1.npz')
p = r['p']
ids = r['ids']
L = r['lp'].reshape(-1, 4)
X = np.memmap(tmp/'baked1', dtype='f', mode='r').reshape(len(frames), -1, 3)


def prepare(f):
    t = np.concatenate([f[:, [0, 1, 2]], f[:, [2, 3, 0]]])
    q = np.unique(t)
    a = np.full(len(p), -1, 'i')
    a[q] = np.arange(len(q))
    F = a[t].tolist()
    return t, lambda i: BV.FromPolygons(X[i, q].tolist(), F, all_triangles=True)


M = np.load(tmp/'motion1.npz')['M'][:, 0]
Z = p[L[:, 0], 2]
F, A = prepare(L[(ids == 0) & (Z < 1.13)])
G, B = prepare(L[(ids == 1) & (Z > .66)])
for i in range(0, len(X), int(os.environ.get('STEP', 1))):
    a = A(i)
    b = B(i)
    pairs = a.overlap(b)
    if pairs:
        patch = np.unique(F[[i for i, j in pairs]])
        a = p[patch]
        q = (X[i, patch]-M[i, :3, 3])@M[i, :3, :3]
        print(i+F0, len(pairs), len(patch), np.round(a.min(0)*1000), np.round(a.max(0)*1000),
              np.round(q.min(0)*1000), np.round(q.max(0)*1000), flush=True)
clock('done')
if os.environ.get('FASTEXIT'):
    os._exit(0)
