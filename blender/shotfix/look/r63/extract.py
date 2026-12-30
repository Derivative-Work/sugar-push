import sys
import os
import bpy as b
sys.path.insert(0, os.path.dirname(__file__))
from shared import *  # noqa: E402
s = b.context.scene
def data(o): return o.evaluated_get(b.context.evaluated_depsgraph_get()).data


def world(o):
    p = xyz(data(o))
    return mat(np.array(o.matrix_world, dtype='f'), p)


def cut(o, k):
    if k == 0:
        o.modifiers.remove(o.modifiers['m5_hairclear'])
    # preserve patterns, assign panel ids on faces using uv atlas
    m = o.data
    attr = m.attributes.new('cut', 'INT', 'FACE')
    for face, c in zip(m.polygons, attr.data):
        u, v = np.mean([m.uv_layers.active.data[j].uv[:] for j in face.loop_indices], 0)
        x, y, z = face.center
        if k == 0:
            c.value = 1 if .35 < u < .717 else 2 if u > .717 and (v > .50 or v < .285) else 3 if u > .717 else 0
        else:
            c.value = 1 if face.vertices[0] < 1357 else 2 if u > .721 or (
                abs(x) > .31) else 3 if (.32 < u < .49 and v > .803 and abs(x) < .081) or .32 < u < .37 else 0
    m.update()
    sub = o.modifiers.new('Refine', 'SUBSURF')
    sub.levels = sub.render_levels = level
    sub.quality = 3


def setup():
    for k, N in enumerate(names):
        r, h, o, a, shoe = map(b.data.objects.get, N)
        cut(o, k)
        r.data.pose_position = 'REST'
    b.context.view_layer.update()
    for k, N in enumerate(names):
        r, h, o, a, shoe = map(b.data.objects.get, N)
        m = data(o)
        p = xyz(m)
        ids = np.empty(len(m.polygons), 'i')
        m.attributes['cut'].data.foreach_get('value', ids)
        lp = np.empty(len(m.loops), 'i')
        m.loops.foreach_get('vertex_index', lp)
        uv = np.empty((len(lp), 2), 'f')
        m.uv_layers.active.data.foreach_get('uv', uv.ravel())
        # store polygon sizes for exact reproduction
        size = np.empty(len(ids), 'i')
        m.polygons.foreach_get('loop_total', size)
        edges = np.empty((len(m.edges), 2), 'i')
        m.edges.foreach_get('vertices', edges.ravel())
        j = np.array([r.data.bones['mixamorig:'+n].head_local for n in bones])
        np.savez(tmp/f'rest{k}', p=p, n=xyz(m, True), lp=lp, size=size, ids=ids, uv=uv, edges=edges, j=j,
                 skin=xyz(data(h)), skintri=triangles(data(h)), shoes=xyz(data(shoe)), shoetri=triangles(data(shoe)))
        clock(k, len(p), len(ids), np.bincount(ids), np.unique(size, return_counts=True))
        r.data.pose_position = 'POSE'


setup()


def seq(k):
    r, h, o, a, shoe = map(b.data.objects.get, names[k])
    bn = [r.pose.bones['mixamorig:'+n] for n in bones]
    rest = [p.bone.matrix_local.inverted() for p in bn]
    A = []
    J = []
    S = []
    H = []
    for f in frames:
        s.frame_set(f)
        w = r.matrix_world
        A.append([np.array(w@p.matrix@u) for p, u in zip(bn, rest)])
        J.append([w@p.head for p in bn])
        S.append(world(h))
        H.append(world(shoe))
        p = world(o)
        if f == F0:
            buf = np.memmap(tmp/f'raw{k}', dtype='f', mode='w+', shape=(len(frames), len(p), 3))
        buf[f-F0] = p
    np.savez(tmp/f'motion{k}', M=np.array(A), j=np.array(J), skin=np.array(S), shoes=np.array(H))
    clock('sampled', k)


seq(0)
seq(1)
if os.environ.get('FASTEXIT'):
    os._exit(0)
