"""Pin-hole visibility comparison of the palms and fingers through the keyed lens."""
import os
import sys
import ctypes as C
import bpy as b
sys.path.insert(0, os.path.dirname(__file__))
from shared import *
s = b.context.scene
width, height = 1280, 720
calc = C.CDLL(str(tmp/'visibility.so')).depth
calc.restype = None
old = [n[2] for n in names]
new = ['Follow | Cotton & denim', 'Lead | Worsted two-piece',
       'Follow | Buttons, loops & rivets', 'Lead | Hip pockets']
# Bring the original meshes back into the dependency graph for this process alone.
for name in old:
    b.data.objects[name].hide_viewport = False
b.context.view_layer.update()
skin = {}
for k, n in enumerate(names):
    rest = np.load(tmp/f'rest{k}.npz')
    pos = rest['skin']
    tris = rest['skintri']
    mean = pos[tris].mean(1)
    label = np.zeros(len(tris), 'i')
    for sign, j in [(1, 9), (-1, 13)]:
        along = (mean-rest['j'][j])@unit(np.array([.42*sign, -.68, -.60]))
        label[(sign*mean[:, 0] > .34) & (along > .010)] = 1
        label[(sign*mean[:, 0] > .34) & (along > .036)] = 2
    skin[n[1]] = label


def draw(name, z, index):
    o = b.data.objects[name].evaluated_get(dg)
    p = xyz(o.data)
    tri = triangles(o.data)
    M = np.array(proj@o.matrix_world, 'f', order='C')
    label = skin.get(name)
    if label is not None:
        assert len(tri) == len(label)
    calc(width, height, len(p), len(tri), *[C.c_void_p(a.ctypes.data) if a is not None else None
            for a in [p, tri, M, z, index, label]])


def seen(objects):
    z, index = ref.copy(), labels.copy()
    for name in objects:
        draw(name, z, index)
    return index


results = []
for f in frames:
    s.frame_set(f)
    dg = b.context.evaluated_depsgraph_get()
    cam = s.camera.evaluated_get(dg)
    proj = cam.calc_matrix_camera(dg, x=width, y=height)@cam.matrix_world.inverted()
    ref = np.zeros((height, width), 'f')
    labels = np.zeros((height, width), 'i')
    for name in skin:
        draw(name, ref, labels)
    before, after = seen(old), seen(new)
    values = [f]
    for tag in [2, 1]:
        values += [np.count_nonzero(before == tag), np.count_nonzero(after == tag),
                   np.count_nonzero((before == tag) & (after == 0))]
    results.append(values)
    if values[3] or values[6]:
        print("change", list(map(int,values)), flush=True)
q = np.array(results)
for part in (q, q[(q[:, 0] >= 521) & (q[:, 0] <= 619)]):
    if len(part):
        print('Range', part[0, 0], part[-1, 0], 'hand old / new / lost, wrist old / new / lost')
        print('total', part[:, 1:].sum(0))
        print('largest hand loss', part[np.argmax(part[:, 3])])
        print('largest wrist loss', part[np.argmax(part[:, 6])])
clock('visibility')
if os.environ.get('FASTEXIT'):
    os._exit(0)
