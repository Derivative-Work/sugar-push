# Lead agent's review of the dance rig's round 41 (production log 112): the joined hands measured on the skinned meshes, not on
# the bones. One span solved as the rig solves it (GRIP_JSON gives the grip), checked against a class's own joints, then at the
# given frames: every vertex of her fingers and thumb against his hand's surface and of his against hers (the closest point,
# signed by its face normal: negative is inside), and a close of the two hands from both open sides.
# Usage: GRIP_JSON=<json> blender -b --factory-startup -t 4 --python blender/grip_mesh_check.py -- <span> <class_root> <lead:Side/follow:Side> <frames,comma> <out dir>
import sys, json, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import dance as DA
import dance_body as DB
import dance_steps as DS
span, root, pair, frames, out = sys.argv[sys.argv.index('--') + 1:][:5]
frames = [int(x) for x in frames.split(',')]
out = Path(out); out.mkdir(parents=True, exist_ok=True)
(ln, ls), (fn, fs) = [x.split(':') for x in pair.split('/')]
P = DB.P if hasattr(DB, 'P') else ''
cfg = DA.cfg_load()
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 30
DA.stage(DS.load_json('config/world.json'))
info = DA.add_dancers(span=tuple(cfg['spans'].get(span) or span.split(':')), into_current=True, checks=False, contacts=False)
fl = info['floor']
Z = np.load(Path(root) / span / 'joints.npz')
zf = {int(f): i for i, f in enumerate(Z['frames'])}
fi = {f: i for i, f in enumerate(fl.frames)}


def hands_mesh(d, side):
    """(verts world, polys, finger mask) of one hand from the skinned body mesh"""
    dg = bpy.context.evaluated_depsgraph_get()
    V, F, M = [], [], []
    for o in d.coll.objects:
        if o.type != 'MESH' or not any(m is not None and '.body' in m.name for m in o.data.materials):
            continue
        for m_ in o.modifiers:                  # (the clothes' masks cut vertices: off while the skin is measured)
            if m_.type == 'MASK':
                m_.show_viewport = False
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        if len(me.vertices) != len(o.data.vertices):
            raise SystemExit(f'{o.name}: {len(me.vertices)} evaluated vertices, {len(o.data.vertices)} at rest')
        gi = {g.index: g.name[len(DB.P):] for g in o.vertex_groups if g.name.startswith(DB.P)}
        dom = []
        for v in o.data.vertices:
            gg = [g for g in v.groups if g.group in gi]
            dom.append(gi[max(gg, key=lambda g: g.weight).group] if gg else '')
        co = np.array([o.matrix_world @ v.co for v in me.vertices])
        hg = o.vertex_groups.get('HelperGeometry')
        helper = {v.index for v in o.data.vertices if hg is not None and any(g.group == hg.index and g.weight > 0 for g in v.groups)}
        hand = [n.startswith(f'{side}Hand') and i not in helper for i, n in enumerate(dom)]
        base = len(V)
        idx = {}
        for i, h in enumerate(hand):
            if h:
                idx[i] = len(V)
                V.append(co[i]); M.append(len(dom[i]) > len(f'{side}Hand') + 0)
        for p in me.polygons:
            if all(i in idx for i in p.vertices):
                F.append([idx[i] for i in p.vertices])
        ev.to_mesh_clear()
    if not V:
        raise SystemExit(f'{d.name} {side}: no hand vertices; groups: {sorted(set(dom))[:20]}')
    return np.array(V), F, np.array(M)


def signed(A, B):
    """each vertex of A against B's surface: the distance, negative inside (the face normal's side), only where it can be told:
    a vertex whose nearest face touches B's cut edge at the wrist is left out, and an inside reading over 15 mm is too"""
    Va, Fa, Ma = A; Vb, Fb, Mb = B
    t = BVHTree.FromPolygons([tuple(v) for v in Vb], Fb)
    ec = {}
    for f in Fb:
        for i in range(len(f)):
            e = tuple(sorted((f[i], f[(i + 1) % len(f)])))
            ec[e] = ec.get(e, 0) + 1
    bd = {i for e, n in ec.items() if n == 1 for i in e}
    r = np.full(len(Va), np.inf)
    for i, v in enumerate(Va):
        co, n, fi_, dist = t.find_nearest(Vector(v), 0.12)
        if co is None or any(q in bd for q in Fb[fi_]):
            continue
        sg = (Vector(v) - co).dot(n)
        r[i] = dist if sg > 0 else (-dist if dist < 0.015 else np.inf)
    return r


rows = []
for f in frames:
    sc.frame_set(f)
    L, F = fl.dancers[ln], fl.dancers[fn]
    d = max(abs(np.asarray(fl.kp[f'{n}'][fi[f]], float) - Z[f'kp_{n}'][zf[f]]).max() for n in (ln, fn))
    A, B = hands_mesh(L, ls), hands_mesh(F, fs)
    her = signed(B, A); his = signed(A, B)
    hf = B[2]; lf = A[2]
    rows.append(dict(frame=f, joints_off_mm=round(1000 * d, 3), her_fingers_min_mm=round(1000 * her[hf].min(), 1), her_all_min_mm=round(1000 * her.min(), 1),
                     her_inside_pct=round(100 * float((her < -0.0005).mean()), 1), his_all_min_mm=round(1000 * his.min(), 1),
                     his_inside_pct=round(100 * float((his < -0.0005).mean()), 1),
                     gap_mm=round(1000 * min(her.min(), his.min()), 1),
                     palms_cm=round(100 * float(np.linalg.norm(A[0].mean(0) - B[0].mean(0))), 1)))
    K = lambda n: Z[f'kp_{n}'][zf[f]]
    hb = K(ln)[24 if ls == 'Left' else 45:][:21]; fb = K(fn)[24 if fs == 'Left' else 45:][:21]
    sg_ = [(b + k, b + k + 1) for b in (1, 5, 9, 13, 17) for k in range(3)]
    def sd(p0, p1, q0, q1):
        ts = np.linspace(0, 1, 25)
        P_ = p0[None] + ts[:, None] * (p1 - p0)[None]; Q_ = q0[None] + ts[:, None] * (q1 - q0)[None]
        return np.linalg.norm(P_[:, None] - Q_[None], axis=-1).min()
    bone = min(sd(fb[a].astype(float), fb[b_].astype(float), hb[c].astype(float), hb[e].astype(float)) for a, b_ in sg_ for c, e in sg_)
    rows[-1]['bone_min_mm'] = round(1000 * bone, 1)
    ok_ = np.isfinite(her) & hf
    rows[-1]['her_finger_skin_abs_mm'] = round(1000 * float(np.abs(her[ok_]).min()), 1) if ok_.any() else None
    print('MESH', json.dumps(rows[-1]), flush=True)
    M = Vector((A[0].mean(0) + B[0].mean(0)) / 2)
    ax = Vector(Z[f'kp_{fn}'][zf[f], [8, 11]].mean(0) - Z[f'kp_{ln}'][zf[f], [8, 11]].mean(0)); ax.z = 0; ax.normalize()
    perp = Vector((-ax.y, ax.x, 0))
    DA.render_settings((960, 540), 16)
    DA.set_hidden(fl, [n for n in fl.dancers if n not in (ln, fn)])
    for tag, loc in (('a', M + perp * 0.5 + Vector((0, 0, 0.14))), ('b', M - perp * 0.5 + Vector((0, 0, 0.14))), ('u', M + perp * 0.22 + Vector((0, 0, 0.5)))):
        c = DA.make_camera(f'mc_{tag}_{f}', 50.0)
        c.location = loc; c.rotation_euler = DA.look_rot(tuple(loc), tuple(M)); sc.camera = c
        sc.render.filepath = str(out / f'{span}_{f:04d}_{tag}.png')
        bpy.ops.render.render(write_still=True)
json.dump(rows, open(out / f'{span}_{ln}_{fn}.json', 'w'), indent=1)
