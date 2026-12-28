import os
import sys
import bpy as b
import mathutils
sys.path.insert(0, os.path.dirname(__file__))
from shared import *  # noqa: E402
s = b.context.scene
new = b.data.collections.new('NEW')
s.collection.children.link(new)
replaces = b.data.texts.new('REPLACES')
replaces.use_fake_user = True


def obj(name, data):
    o = b.data.objects.new(name, data)
    new.objects.link(o)
    return o


def replace(name):
    o = b.data.objects[name]
    o.hide_render = True
    o.hide_viewport = True
    replaces.write(name+'\n')
    return o


def mesh(name, p):
    m = b.data.meshes.new(name)
    m.vertices.add(len(p))
    m.vertices.foreach_set('co', np.ascontiguousarray(p, 'f').ravel())
    return obj(name, m)


def animate(o, seq):
    # one absolute key per frame; the clock advances exactly one key per frame
    o.shape_key_add(name='Basis', from_mix=False)
    sk = o.data.shape_keys
    sk.use_relative = False
    sk.name = o.name+' • baked'
    sk.key_blocks[0].interpolation = 'KEY_LINEAR'
    for f, a in zip(frames[1:], seq[1:]):
        key = o.shape_key_add(name=str(f), from_mix=False)
        key.interpolation = 'KEY_LINEAR'
        key.data.foreach_set('co', np.ascontiguousarray(a, 'f').ravel())
    for f, key in zip(frames, sk.key_blocks):
        sk.eval_time = key.frame
        sk.keyframe_insert('eval_time', frame=f)
    for fc in sk.animation_data.action.layers[0].strips[0].channelbag(sk.animation_data.action_slot).fcurves:
        for pt in fc.keyframe_points:
            pt.interpolation = 'LINEAR'
    clock(o.name, len(o.data.vertices), sk.eval_time)


def rigid(o, M):
    o.rotation_mode = 'QUATERNION'
    q0 = None
    for f, m in zip(frames, M):
        t, q, a = mathutils.Matrix(m).decompose()
        if q0 is not None and q.dot(q0) < 0:
            q.negate()
        o.location = t
        o.rotation_quaternion = q
        o.scale = a
        q0 = q
        for prop in ('location', 'rotation_quaternion', 'scale'):
            o.keyframe_insert(prop, frame=f)


def attr(m, name, arr, typ='FLOAT_VECTOR', dom='POINT'):
    a = m.attributes.new(name, typ, dom)
    a.data.foreach_set('vector' if typ == 'FLOAT_VECTOR' else 'value',
                       np.ascontiguousarray(arr, 'i' if typ == 'INT' else 'f').ravel())
    return a


def shader(name):
    ma = b.data.materials.new(name)
    ma.use_nodes = True
    g = ma.node_tree
    return ma, g, g.nodes.get('Principled BSDF')


def link(g, n, i, node, out=0):
    g.links.new(node.outputs[out], n.inputs[i])


def save():
    s.frame_start = F0
    s.frame_end = F1
    s.frame_set(int(os.environ.get('OPEN', max(F0, min(560, F1)))))
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.cycles.samples = 48
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 4
    s.cycles.diffuse_bounces = 2
    s.cycles.glossy_bounces = 2
    s.cycles.transparent_max_bounces = 10
    s.render.use_compositing = False
    s.render.hair_type = 'STRIP'
    s.render.hair_subdiv = 1
    s.render.resolution_percentage = 100
    s.render.filepath = '//renders/'
    s.render.image_settings.file_format = 'PNG'
    b.context.preferences.filepaths.save_version = 0
    for a in b.context.screen.areas:
        if a.type == 'VIEW_3D':
            a.spaces.active.overlay.show_overlays = False
            a.spaces.active.region_3d.view_perspective = 'CAMERA'
            a.spaces.active.region_3d.view_camera_zoom = 8
            a.spaces.active.shading.color_type = 'MATERIAL'
    clock('saving')
    b.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.environ.get(
        'BLEND', base.parent/'couple_codex.blend')), compress=bool(int(os.environ.get('COMPRESS', 0))))
    clock('saved')


if os.environ.get('DOHAIR', '1') == '1':
    exec((base/'groom.py').read_text())
if os.environ.get('DODRESS', '1') == '1':
    exec((base/'dress.py').read_text())
    exec((base/'surfaces.py').read_text())
save()
if os.environ.get('FASTEXIT'):
    os._exit(0)
