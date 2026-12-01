"""Usage: imported by scripts/m5/twoway.py (needs BL=<code dir> in the environment): put(d, bones, mats) poses one dancer from captured bases, depth_his/depth_hers measure the meshes.
Round 42: replay of captured poses (no solve) and the depth of a lead's right hand and forearm in his follow's left arm, sleeve and ribs on the meshes.
Import from a Blender run: floor(mode args) makes the dancers; put(d, bones, mats) poses one from captured bases; depth(ld, fd) measures."""
import os, sys, math, pickle
import numpy as np, bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import dance as DA, dance_body as DB
HIS = ("RightHand", "RightForeArm")
def floor(av):
    cfg = DA.cfg_load(); sc = bpy.context.scene; sc.render.fps = 30
    if av[0] == "class": return DA.Floor(cfg, tuple(cfg["spans"][av[1]]), None)
    if av[0] == "clone":
        import dance_clones as DCL
        DCL.set_whispers(DA); b1 = DCL.CL["freeze"]["b"] + 0.25 if DCL.VARIANT is None else DCL.CL["montage"]["b"][1] + 0.25
        return DCL.CloneFloor(cfg, DCL.span_list()[0][1][0], b1)
    import dance_crowd as DC
    return DC.CrowdFloor(cfg, tuple(cfg["spans"].get(av[2]) or av[2].split(":")), int(av[1]))
def put(d, bones, mats, rig=True):
    B = d.body
    for b, m in zip(bones, mats): B.basis[b] = Matrix([list(r) for r in m])
    B.memo = {}
    if rig: to_rig(d)
def to_rig(d, only=None):
    r = d.rig
    if r.animation_data and r.animation_data.action: r.animation_data.action = None
    for b, m in d.body.basis.items():
        pb = r.pose.bones.get(b)
        if pb is None: continue
        pb.rotation_mode = "QUATERNION"; pb.rotation_quaternion = m.to_quaternion()
        if b.endswith("Hips"): pb.location = m.translation
def rig_err(d):
    """the posed rig against the body's own joints (m, worst of the arms, hands and fingers)"""
    dg = bpy.context.evaluated_depsgraph_get(); ev = d.rig.evaluated_get(dg); wm = ev.matrix_world; e = 0.0
    for b in ("RightArm", "RightForeArm", "RightHand", "LeftArm", "LeftForeArm", "LeftHand", "RightHandThumb3", "RightHandIndex3", "RightHandPinky3", "Head"):
        e = max(e, (wm @ ev.pose.bones[DB.bn(b)].head - d.body.head(b)).length)
    return e
_SK, _GA = {}, {}
def _dom(o):
    gi = {g.index: g.name[len(DB.P):] for g in o.vertex_groups if g.name.startswith(DB.P)}; dom = []
    for v in o.data.vertices:
        gg = [g for g in v.groups if g.group in gi]; dom.append(gi[max(gg, key=lambda g: g.weight).group] if gg else "")
    return dom
def _is_body(o): return any(m is not None and ".body" in m.name for m in o.data.materials)
def _objs(d):
    out = []
    for o in d.coll.objects:
        if o.type != "MESH" or o.hide_render: continue
        n = o.name.lower()
        if any(q in n for q in ("hair", "eye", "brow", "lash", "shoe", "boot", "teeth", "tongue")): continue
        out.append(o)
    return out
def _static(d, kind):
    key = (d.name, kind)
    if key in _SK: return _SK[key]
    res = []
    for o in _objs(d):
        if _is_body(o) != (kind == "skin"): continue
        for m_ in o.modifiers:
            if m_.type == "MASK": m_.show_viewport = False
        bpy.context.view_layer.update()
        dom = _dom(o); hg = o.vertex_groups.get("HelperGeometry")
        helper = {v.index for v in o.data.vertices if hg is not None and any(g.group == hg.index and g.weight > 0 for g in v.groups)}
        res.append((o, dom, helper, [tuple(p.vertices) for p in o.data.polygons]))
    _SK[key] = res; return res
def _co(o, dg):
    ev = o.evaluated_get(dg); me = ev.to_mesh(); ok = len(me.vertices) == len(o.data.vertices)
    c = None
    if ok:
        a = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", a); M = np.array(o.matrix_world); c = a.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    ev.to_mesh_clear()
    if not ok: raise SystemExit(f"{o.name}: evaluated vertices differ from rest")
    return c
def surf(d, kind):
    """one closed-skin (or cloth-shell) surface of a dancer as posed: BVH, per-face region bone, boundary faces"""
    st_ = _static(d, kind); dg = bpy.context.evaluated_depsgraph_get(); V, F, R, fb = [], [], [], []
    for o, dom, helper, polys in st_:
        co = _co(o, dg); base = len(V); V.extend([tuple(x) for x in co])
        for p in polys:
            if any(i in helper for i in p): continue
            F.append([base + i for i in p]); c = {}
            for i in p: c[dom[i]] = c.get(dom[i], 0) + 1
            R.append(max(c, key=c.get))
    if not F: return None
    ec = {}
    if kind != "skin":
        for f in F:
            for i in range(len(f)):
                e = tuple(sorted((f[i], f[(i + 1) % len(f)]))); ec[e] = ec.get(e, 0) + 1
    bd = {i for e, n in ec.items() if n == 1 for i in e}
    return BVHTree.FromPolygons(V, F), R, [any(i in bd for i in f) for f in F]
def verts(d, names, kinds=("skin", "cloth")):
    for k in kinds: _static(d, k)
    dg = bpy.context.evaluated_depsgraph_get(); out = []
    for k in kinds:
        for o, dom, helper, polys in _static(d, k):
            co = None
            for i, b in enumerate(dom):
                if i in helper or not any(b.startswith(n) for n in names): continue
                if co is None: co = _co(o, dg)
                out.append((co[i], b, k))
    return out
ARM = ("LeftArm", "LeftForeArm", "LeftShoulder"); TOR = ("Spine", "Hips", "Neck")
def grp(b):
    if b.startswith("RightForeArm"): return "forearm"
    n = b[len("RightHand"):]
    for f in ("Thumb", "Index", "Middle", "Ring", "Pinky"):
        if n.startswith(f): return f.lower()
    return "palm"
DIRS = [Vector(v).normalized() for v in ((0.37, 0.81, 0.45), (-0.62, 0.21, 0.76), (0.15, -0.55, -0.82), (-0.28, -0.88, 0.39), (0.91, -0.31, -0.27))]
def inside_skin(bv, p):
    """odd number of faces passed in most of five directions (the body mesh is closed)"""
    v = 0
    for d in DIRS:
        o, n_, c = p, 0, 0
        while c < 24:
            h = bv.ray_cast(o, d, 2.5)
            if h[0] is None: break
            n_ += 1; o = h[0] + d * 1e-5; c += 1
        v += n_ % 2
    return v >= 3
def depth(ld, fd):
    """per (his part, her region, skin|cloth) the deepest of his vertices inside (mm, positive in); vertices of his hand, forearm and cuff.
    skin: inside her closed skin (ray parity), the nearest distance to it. cloth: under the shell of her clothes where the shell lies within 30 mm of her
    skin or inside it (or the point is inside her skin), the distance to the shell; negative: outside by that much (nearest)."""
    sk, cl = surf(fd, "skin"), surf(fd, "cloth"); res = {}
    def put_(key, d_, co):
        if key not in res or d_ > res[key][0]: res[key] = (d_, tuple(co))
    def reg(rb):
        return "arm" if rb.startswith(ARM[:2]) and not rb.startswith("LeftHand") else "ribs" if rb.startswith("Spine") or rb.startswith("LeftShoulder") else None
    for p, b, k in verts(ld, HIS):
        p = Vector(p); co, n, fi, dist = sk[0].find_nearest(p, 0.15)
        if co is None: continue
        rg = reg(sk[1][fi]); g = grp(b)
        ins = False
        if dist < 0.06: ins = inside_skin(sk[0], p)
        if rg: put_((g, rg, "skin"), dist if ins else -dist, co)
        if cl is None: continue
        # under the shell: out along the skin's own normal from the point there is cloth within 6 cm, and the nearest cloth is nearer than that
        hc = cl[0].ray_cast(p, n, 0.06)
        cc, cn, cf, cd = cl[0].find_nearest(p, 0.06)
        if cc is None or cl[2][cf]: continue
        rc = reg(cl[1][cf])
        if rc is None: continue
        if hc[0] is not None and (ins or (-(p - cc).dot(cn) > 0)): put_((g, rc, "cloth"), min(cd, hc[3]), cc)
        else: put_((g, rc, "cloth"), -cd, cc)
    return {k: (round(1000 * v[0], 1), v[1], "") for k, v in res.items()}

def grp2(b):
    if b.startswith("LeftForeArm"): return "forearm"
    n = b[len("LeftHand"):]
    for f in ("Thumb", "Index", "Middle", "Ring", "Pinky"):
        if n.startswith(f): return f.lower()
    return "palm"
def reg2(rb):
    """his right arm, shoulder, chest"""
    if rb.startswith("RightArm"): return "upper arm"
    if rb.startswith("RightForeArm"): return "forearm"
    if rb.startswith("RightShoulder"): return "shoulder"
    if rb.startswith("Spine") or rb.startswith("Neck") or rb.startswith("Hips"): return "chest"
    return None
def _gen(mover, names, gf, host, rf):
    """per (part, region, skin|cloth) the deepest vertex of mover's parts inside host (mm), as depth(); and the nearest of each part to host's outer surface (touch)"""
    sk, cl = surf(host, "skin"), surf(host, "cloth"); res, near = {}, {}
    def put_(key, d_, co):
        if key not in res or d_ > res[key][0]: res[key] = (d_, tuple(co))
    for p, b, k in verts(mover, names):
        p = Vector(p); co, n, fi, dist = sk[0].find_nearest(p, 0.15)
        if co is None: continue
        rg = rf(sk[1][fi]); g = gf(b); ins = dist < 0.06 and inside_skin(sk[0], p)
        if rg: put_((g, rg, "skin"), dist if ins else -dist, co)
        tc = None
        if cl is not None:
            hc = cl[0].ray_cast(p, n, 0.06); cc, cn, cf, cd = cl[0].find_nearest(p, 0.06)
            if cc is not None and not cl[2][cf]:
                rc = rf(cl[1][cf])
                if rc is not None:
                    if hc[0] is not None and (ins or (-(p - cc).dot(cn) > 0)): put_((g, rc, "cloth"), min(cd, hc[3]), cc); tc = 0.0
                    else: put_((g, rc, "cloth"), -cd, cc); tc = cd
        if tc is None and rg and k == "skin": tc = 0.0 if ins else dist
        if tc is not None and (rg or cl is not None):
            if g not in near or tc < near[g]: near[g] = tc
    return {k: round(1000 * v[0], 1) for k, v in res.items()}, {k: round(1000 * v, 1) for k, v in near.items()}
def depth_hers(fd, ld): return _gen(fd, ("LeftHand", "LeftForeArm"), grp2, ld, reg2)
def depth_his(ld, fd): return _gen(ld, HIS, grp, fd, lambda rb: "arm" if rb.startswith(ARM[:2]) and not rb.startswith("LeftHand") else "ribs" if rb.startswith("Spine") or rb.startswith("LeftShoulder") else None)
