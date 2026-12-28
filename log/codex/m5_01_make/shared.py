import os
import sys
import time
import numpy as np
from pathlib import Path
base = Path(__file__).resolve().parent
tmp = base.parent.parent/'work'
tmp.mkdir(exist_ok=True)
F0 = int(os.environ.get('START', 476))
F1 = int(os.environ.get('END', 621))
frames = range(F0, F1+1)
names = [
    ('dance_follow3_fig17_rig', 'Human.154', 'Human.male_casualsuit01.028', 'Human.long01.001', 'Human.shoes06.019'),
    ('dance_lead3_fig18_rig', 'Human.163', 'Human.male_elegantsuit01.019', 'Human.afro01.019', 'Human.shoes05.010')]
bones = 'Hips Spine Spine1 Spine2 Neck Head LeftShoulder LeftArm LeftForeArm LeftHand RightShoulder RightArm RightForeArm RightHand LeftUpLeg LeftLeg LeftFoot RightUpLeg RightLeg RightFoot'.split()
level = int(os.environ.get('LEVEL', 2))
def clock(*msg): print('%.2f' % (time.perf_counter()-t0), *msg, flush=True)


t0 = time.perf_counter()
def norm(a): return np.sqrt((a*a).sum(-1, keepdims=True))
def unit(a): return a/np.maximum(1e-12, norm(a))


def sm(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def mat(M, v): return np.einsum('...ij,...j->...i', M[..., :3, :3], v)+M[..., :3, 3]


def xyz(m, ns=False):
    a = np.empty((len(m.vertices), 3), np.float32)
    m.vertices.foreach_get('normal' if ns else 'co', a.ravel())
    return a


def triangles(m):
    a = np.empty((len(m.loop_triangles), 3), np.int32)
    m.loop_triangles.foreach_get('vertices', a.ravel())
    return a


def spring(x, freq, damp=.68):
    # track the target with a damped, substepped spring
    a = np.array(x[0])
    v = a*0
    buf = [a]
    dt = 1/240
    w = freq*2*np.pi
    for i in range(1, len(x)):
        for t in range(8):
            y = x[i-1]+(x[i]-x[i-1])*(t+1)/8
            v = v+dt*(w*w*(y-a)-2*damp*w*v)
            a = a+dt*v
        buf.append(a)
    return np.array(buf)
