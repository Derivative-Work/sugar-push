"""hands43.py (human interventions 110, decisions 243): the close hands made finely, after the generated still of S12.2a.
Each hand of a pair (or alone) from the evaluated, posed body mesh:
  1 its faces (any hand-bone weight, grown by `grow` rings up the wrist) as a cage, Catmull-Clark to `levels`, the cage moved so that the
    smooth surface passes near the original vertices (`fit`), so fingers keep their thickness;
  2 a pair is joined as one closed surface: two level sets (OpenVDB) at voxel_mm, the quadratic smooth minimum of width k, meshed whole;
    every vertex off the web is put back on its own hand's smooth surface;
  3 creases placed from the skeleton in rest pose (finger joints, knuckles, palm lines), carved as shallow grooves and darkened a little;
  4 colour: each hand's own skin texture, softened, a tint per hand; her colour runs out along her fingers into his (`fade_t`);
  5 a skin material: subsurface scattering, lower roughness, fine bump, smoother nails.
The body's own hand faces are deleted at render time under the new surface (attribute hole43)."""
import bpy, math, time, json, numpy as np, openvdb
from mathutils.bvhtree import BVHTree

FN = ("Thumb", "Index", "Middle", "Ring", "Pinky")
ST = {"img": {}, "obs": {}}
DEF = {"levels": 3, "fit": 0.75, "grow": 3, "taper_mm": 1.0, "voxel_mm": 0.6, "k_mm": 12.0, "close_mm": 3.0, "close_near_mm": [14.0, 22.0], "fill_smooth": 60, "fill": 0.0018, "tol_mm": 0.25, "smooth_iter": 10,
       "crease": 1.0, "palm": 0.42, "finger": 0.55, "shoulder": 0.35, "mottle": 0.05, "relax": 80, "relax_mm": 9.0, "crease_dark": 0.36, "crease_color": 1.0, "fade_t": [0.75, 1.6], "blur_px": 3.0,
       "tint": {"A": [1.15, 1.06, 0.93], "B": [1.32, 1.17, 1.08]}, "palm_lift": {"A": 1.35, "B": 1.05}, "rough": 0.6, "nail_rough": 0.38, "spec": 0.25,
       "sss": 0.18, "sss_scale": 0.004, "sss_radius": [1.0, 0.35, 0.18], "bump": 0.12, "shadow": True}


def _ss(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _blur(img, s):
    if s <= 0:
        return img
    r = int(3 * s + 0.5)
    g = np.exp(-0.5 * (np.arange(-r, r + 1) / s) ** 2); g /= g.sum()
    for ax in (0, 1):
        img = sum(w * np.roll(img, i - r, axis=ax) for i, w in enumerate(g))
    return img.astype(np.float32)


def _skin(o, C):
    m = [s.material for s in o.material_slots if s.material and "fingernail" not in s.material.name.lower()][0]
    im = m.node_tree.nodes["diffuseTexture"].image
    k = (im.name, C["blur_px"])
    if k not in ST["img"]:
        w, h = im.size
        px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px)
        px = px.reshape(h, w, 4)[:, :, :3]
        ST["img"][k] = _blur(_lin(px).astype(np.float32), C["blur_px"])
    return ST["img"][k]


def _rest(o):
    me = o.data
    co = np.empty(len(me.vertices) * 3)
    if me.shape_keys:
        kb = me.shape_keys.key_blocks
        kb[0].data.foreach_get("co", co); base = co.copy(); out = co.copy()
        for q in kb[1:]:
            if abs(q.value) > 1e-6 and not q.mute:
                q.data.foreach_get("co", co); out += q.value * (co - base)
        co = out
    else:
        me.vertices.foreach_get("co", co)
    return co.reshape(-1, 3)


def _scene():
    s = bpy.data.scenes.get("hands43_tmp") or bpy.data.scenes.new("hands43_tmp")
    return s


def _subdiv(V, polys, attrs, levels, fit):
    """Catmull-Clark (Blender's Subdivision) of a cage; the cage is moved so the smooth surface passes `fit` of the way to V"""
    s = _scene()
    me = bpy.data.meshes.new("h43"); ob = bpy.data.objects.new("h43", me); s.collection.objects.link(ob)
    me.from_pydata(V.tolist(), [], polys); me.update()
    for n, a in attrs.items():
        if n == "uv":
            u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", a.astype(np.float32).ravel())
        elif a.ndim == 2:
            t = me.attributes.new(n, "FLOAT_VECTOR", "POINT"); t.data.foreach_set("vector", a.astype(np.float32).ravel())
        else:
            t = me.attributes.new(n, "FLOAT", "POINT"); t.data.foreach_set("value", a.astype(np.float32))
    md = ob.modifiers.new("s", "SUBSURF"); md.levels = levels; md.render_levels = levels; md.use_limit_surface = True
    cage = V.copy(); n = len(V); err = []
    for it in range(4):
        me.vertices.foreach_set("co", cage.astype(np.float32).ravel()); me.update()
        with bpy.context.temp_override(scene=s, view_layer=s.view_layers[0]):
            dg = bpy.context.evaluated_depsgraph_get(); dg.update()
        ev = ob.evaluated_get(dg); em = ev.to_mesh()
        X = np.empty(len(em.vertices) * 3); em.vertices.foreach_get("co", X); X = X.reshape(-1, 3)
        d = V - X[:n]; err.append(float(np.linalg.norm(d, axis=1).max()))
        if it < 3:
            cage = cage + fit * d
            ev.to_mesh_clear()
    out = {"co": X, "err_mm": [round(e * 1000, 2) for e in err]}
    N = np.empty(len(em.vertices) * 3); em.vertices.foreach_get("normal", N); out["vn"] = N.reshape(-1, 3)
    em.calc_loop_triangles()
    t = np.empty(len(em.loop_triangles) * 3, np.int32); em.loop_triangles.foreach_get("vertices", t); out["tri"] = t.reshape(-1, 3)
    t = np.empty(len(em.loop_triangles) * 3, np.int32); em.loop_triangles.foreach_get("loops", t); tl = t.reshape(-1, 3)
    out["quads"] = [tuple(p.vertices) for p in em.polygons] if levels <= 3 else None
    for n_, a in attrs.items():
        if n_ == "uv":
            u = np.empty(len(em.loops) * 2); em.uv_layers[0].data.foreach_get("uv", u); out["uv_tri"] = u.reshape(-1, 2)[tl]
        elif a.ndim == 2:
            u = np.empty(len(em.vertices) * 3); em.attributes[n_].data.foreach_get("vector", u); out[n_] = u.reshape(-1, 3)
        else:
            u = np.empty(len(em.vertices)); em.attributes[n_].data.foreach_get("value", u); out[n_] = u
    ev.to_mesh_clear()
    bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    return out


def _joints(rig, side):
    """rest joints (armature space): wrist, and for each finger its three joints and tip"""
    b = rig.data.bones
    J = {"W": np.array(b[f"mixamorig:{side}Hand"].head_local), "E": np.array(b[f"mixamorig:{side}ForeArm"].head_local)}
    for f in FN:
        q = [b[f"mixamorig:{side}Hand{f}{i}"] for i in (1, 2, 3)]
        J[f] = np.array([list(x.head_local) for x in q] + [list(q[2].tail_local)])
    return J


def hand(o, rig, side, dg, C):
    t0 = time.time()
    ev = o.evaluated_get(dg); me = ev.to_mesh()
    n = len(me.vertices)
    co = np.empty(n * 3); me.vertices.foreach_get("co", co)
    M = np.array(o.matrix_world); co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    orig = np.empty(n, np.int32); me.attributes["orig18"].data.foreach_get("value", orig)
    gi = {}
    for vg in o.vertex_groups:
        if vg.name.startswith(f"mixamorig:{side}Hand"):
            nm = vg.name[len(f"mixamorig:{side}Hand"):]
            gi[vg.index] = next((j for j, f in enumerate(FN) if nm.startswith(f)), 5)
    W = np.zeros((n, 6))
    for i, v in enumerate(me.vertices):
        for g in v.groups:
            if g.group in gi:
                W[i, gi[g.group]] += g.weight
    wt = W.sum(1)
    nailm = {i for i, s in enumerate(o.material_slots) if s.material and "fingernail" in s.material.name.lower()}
    P = [(tuple(p.vertices), tuple(p.loop_indices), p.material_index in nailm) for p in me.polygons]
    sel = np.array([max(wt[i] for i in p[0]) > 0.01 for p in P])
    vin = np.zeros(n, bool); ring = np.full(n, 99)
    for r in range(C["grow"] + 1):
        for p, s in zip(P, sel):
            if s:
                vin[list(p[0])] = True
        ring[vin & (ring == 99)] = r
        if r < C["grow"]:
            sel = np.array([bool(vin[list(p[0])].any()) for p in P])
    uvl = np.empty(len(me.loops) * 2); me.uv_layers[0].data.foreach_get("uv", uvl); uvl = uvl.reshape(-1, 2)
    vn = np.empty(n * 3); me.vertices.foreach_get("normal", vn); vn = vn.reshape(-1, 3) @ M[:3, :3].T
    vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-9)
    inner = vin.copy()                                       # (vertices with every face in the region: the body's faces there go)
    for p, s in zip(P, sel):
        if not s:
            inner[list(p[0])] = False
    co = co - vn * (np.clip(ring - 1, 0, 9) * vin * C["taper_mm"] / 1000)[:, None]      # (under the sleeve, a little thinner ring by ring)
    ev.to_mesh_clear()
    use = np.nonzero(vin)[0]; rm = -np.ones(n, int); rm[use] = np.arange(len(use))
    pf = [p for p, s in zip(P, sel) if s]
    nail = np.zeros(n); cnt = np.zeros(n)
    for p in pf:
        for i in p[0]:
            nail[i] += p[2]; cnt[i] += 1
    nail = nail / np.maximum(cnt, 1)
    rest = _rest(o)[orig]
    at = {"rest": rest[use], "nail": nail[use], "uv": np.array([uvl[l] for p in pf for l in p[1]])}
    for j in range(6):
        at[f"w{j}"] = W[use, j]
    S = _subdiv(co[use], [tuple(int(rm[i]) for i in p[0]) for p in pf], at, C["levels"], C["fit"])
    pj = {f: np.array([list(rig.matrix_world @ rig.pose.bones[f"mixamorig:{side}Hand{f}{i}"].head) for i in (2, 3)]) for f in FN}
    if C["relax"]:
        T = S["tri"]; E = np.unique(np.sort(np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0); X = S["co"]; X0 = X.copy()
        deg = np.maximum(np.bincount(E.ravel(), minlength=len(X)), 1)[:, None]
        wj = np.zeros(len(X))
        for j, f in enumerate(FN):
            for i in ((1,) if f == "Thumb" else ()):
                dj = np.linalg.norm(X - pj[f][i], axis=1) * 1000
                wj = np.maximum(wj, np.exp(-0.5 * (np.maximum(dj - 8, 0) / C["relax_mm"]) ** 2) * (S[f"w{j}"] > .3) * (dj < 26))
        wj *= 1 - _ss(S["nail"], .05, .3)
        for _ in range(C["relax"]):
            acc = np.stack([np.bincount(E[:, 0], X[E[:, 1], q], len(X)) + np.bincount(E[:, 1], X[E[:, 0], q], len(X)) for q in range(3)], 1)
            X = X + .5 * wj[:, None] * (acc / deg - X)
        S["co"] = X; S["relax_mm"] = round(float(np.linalg.norm(X - X0, axis=1).max() * 1000), 2)
        fn = np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]); N = np.zeros_like(X)
        for q in range(3): np.add.at(N, T[:, q], fn)
        S["vn"] = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-15)
    # cap the open wrist
    T = S["tri"]; E = np.sort(np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1)
    u, c = np.unique(E, axis=0, return_counts=True); be = u[c == 1]
    dirE = {(a, b) for t in T for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))} if len(be) < 0 else None
    par = {}
    def find(x):
        while par.setdefault(x, x) != x: x = par[x]
        return x
    for a, b in be: par[find(int(a))] = find(int(b))
    loops = {}
    for a, b in be: loops.setdefault(find(int(a)), []).append((int(a), int(b)))
    X = S["co"]; caps, extra = [], []
    for es in loops.values():
        c_ = X[np.unique(np.array(es))].mean(0); ci = len(X) + len(extra); extra.append(c_)
        caps += [(b, a, ci) for a, b in es]
    S["nhand"] = len(T)
    S["Xc"] = np.vstack([X] + ([np.array(extra)] if extra else [])); S["Tc"] = np.vstack([T] + ([np.array(caps)] if caps else []))
    S["bvh"] = BVHTree.FromPolygons(S["Xc"].tolist(), S["Tc"].tolist())
    pb = rig.pose.bones; Mr = np.array(rig.matrix_world)
    S["PJ"] = {f: np.array([list(rig.matrix_world @ pb[f"mixamorig:{side}Hand{f}{i}"].head) for i in (1, 2, 3)] + [list(rig.matrix_world @ pb[f"mixamorig:{side}Hand{f}3"].tail)]) for f in FN}
    S.update(o=o, side=side, J=_joints(rig, side), orig=orig[use], boundary=[len(e) for e in loops.values()], cage_n=len(use), inner=orig[inner])
    S["s"] = round(time.time() - t0, 1)
    return S


def _nearest(S, V):
    n = len(V); idx = np.zeros(n, int); loc = np.zeros((n, 3)); d = np.zeros(n); f = S["bvh"].find_nearest
    for i, p in enumerate(V.tolist()):
        r = f(p); loc[i] = r[0]; idx[i] = r[2]; d[i] = r[3]
    return idx, loc, d


def _bary(S, idx, loc):
    T = S["Tc"][idx]; a, b, c = (S["Xc"][T[:, j]] for j in range(3))
    v0, v1, v2 = b - a, c - a, loc - a
    d00, d01, d11 = (v0 * v0).sum(1), (v0 * v1).sum(1), (v1 * v1).sum(1); d20, d21 = (v2 * v0).sum(1), (v2 * v1).sum(1)
    den = np.maximum(d00 * d11 - d01 * d01, 1e-24)
    wb = np.clip((d11 * d20 - d01 * d21) / den, 0, 1); wc = np.clip((d00 * d21 - d01 * d20) / den, 0, 1)
    return np.stack([np.clip(1 - wb - wc, 0, 1), wb, wc], 1)


def _attr(S, idx, B, name):
    A = S[name]; A = np.vstack([A, np.zeros((len(S["Xc"]) - len(A), A.shape[1]))]) if A.ndim == 2 else np.append(A, np.zeros(len(S["Xc"]) - len(A)))
    T = S["Tc"][idx]
    return sum((B[:, j:j + 1] if A.ndim == 2 else B[:, j]) * A[T[:, j]] for j in range(3))


def _tex(S, idx, B, C):
    img = _skin(S["o"], C); h, w = img.shape[:2]
    i = np.minimum(idx, S["nhand"] - 1); uv = (B[:, :, None] * S["uv_tri"][i]).sum(1)
    x = np.clip(uv[:, 0] * w - 0.5, 0, w - 1.001); y = np.clip(uv[:, 1] * h - 0.5, 0, h - 1.001)
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); tx, ty = (x - x0)[:, None], (y - y0)[:, None]
    return img[y0, x0] * (1 - tx) * (1 - ty) + img[y0, x0 + 1] * tx * (1 - ty) + img[y0 + 1, x0] * (1 - tx) * ty + img[y0 + 1, x0 + 1] * tx * ty


def _mottle(R, C):
    """a faint unevenness of the skin's red and lightness, 4 to 15 mm across"""
    a = np.sin(R @ [410., 530., 290.] + 1) * np.sin(R @ [-350., 260., 470.] + 2) + .6 * np.sin(R @ [980., -760., 610.] + 3) * np.sin(R @ [540., 910., -830.] + 4)
    b = np.sin(R @ [300., -420., 510.] + 5) * np.sin(R @ [460., 380., -240.] + 6)
    m = C["mottle"]
    return 1 + m * np.stack([.5 * a + .4 * b, .8 * a - .5 * b, .8 * a - .5 * b], 1)


def _curve(P, n=60):
    """a Catmull-Rom curve through 2D points"""
    P = np.array(P, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(1, len(P) - 2):
        t = np.linspace(0, 1, n, endpoint=False)[:, None]; a, b, c, d = P[i - 1:i + 3]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(out + [P[-2:-1]])


PALM = [  # (points in palm coordinates: u 0 index knuckle .. 1 little finger's, v 0 wrist .. 1 knuckles; width mm, depth 0..1)
    ([(1.17, .70), (1.02, .76), (.84, .795), (.64, .82), (.46, .88), (.35, .96), (.29, 1.07)], .50, .85),              # heart line
    ([(-.22, .90), (-.05, .865), (.14, .80), (.34, .735), (.52, .66), (.67, .56), (.79, .43)], .50, .8),            # head line
    ([(-.22, .885), (-.04, .83), (.13, .735), (.28, .60), (.375, .44), (.41, .28), (.395, .12), (.34, .0)], .55, .95),  # life line
    ([(.50, .16), (.535, .30), (.545, .42), (.53, .52)], .40, .22), ([(.62, .56), (.66, .64), (.655, .70)], .35, .25),
    ([(.44, .735), (.47, .79), (.475, .85)], .35, .25), ([(.30, .57), (.38, .53), (.44, .47)], .35, .25),
    ([(-.1, -.02), (.4, -.05), (1.1, -.02)], .6, .6), ([(-.1, -.07), (.4, -.10), (1.1, -.07)], .5, .4)]


def creases(S, R, W, nail, nrm_rest, C):
    """groove depth (mm, 0..) and a finger coordinate t (0 knuckle, 1, 2, 3 tip) at rest points R (n, 3)"""
    J = S["J"]; g = np.zeros(len(R)); t = np.zeros(len(R))
    I1, P1, M1, Wr = J["Index"][0], J["Pinky"][0], J["Middle"][0], J["W"]
    mid = (I1 + P1) / 2; eu = P1 - I1; ev = mid - Wr
    pn = np.cross(eu, ev); pn /= np.linalg.norm(pn)
    dors = S["dorsal"]
    if (pn * dors[1:].mean(0)).sum() > 0:
        pn = -pn                                                  # (the palm's own direction: away from the nails)
    d = R - mid
    G2 = np.array([[eu @ eu, eu @ ev], [eu @ ev, ev @ ev]]); uv = np.linalg.solve(G2, np.stack([d @ eu, d @ ev])).T
    u, v = uv[:, 0] + 0.5, uv[:, 1] + 1.0
    Lu, Lv = np.linalg.norm(eu), np.linalg.norm(ev)
    fing = W[:, :5].argmax(1); fw = W[np.arange(len(R)), fing]
    palmar = _ss(nrm_rest @ pn, 0.05, 0.55)
    wob = lambda a, s: 0.35 * np.sin(a * 2.1 + s * 1.7) + 0.25 * np.sin(a * 5.3 + s * 4.1) + 0.15 * np.sin(a * 11.7 + s * 2.9)
    q = np.stack([u * Lu, v * Lv], 1)
    q = q + .0008 * np.stack([np.sin(q[:, 1] * 120 + 1), np.sin(q[:, 0] * 130 + 3)], 1)   # (no ruled lines)
    near_palm = np.nonzero((palmar > 0) & (v > -0.3) & (v < 1.35))[0]
    for s, (pts, wd, dp) in enumerate(PALM):
        c = _curve(pts) * [Lu, Lv]; L = np.linspace(0, 1, len(c))
        x = q[near_palm]; D = np.full(len(x), 9.0); K = np.zeros(len(x), int)
        for a in range(0, len(x), 20000):
            m = np.linalg.norm(x[a:a + 20000, None] - c[None], axis=2); K[a:a + 20000] = m.argmin(1); D[a:a + 20000] = m.min(1)
        D = D * 1000 + 0; tt = L[K]
        taper = np.minimum(_ss(tt, 0, .12), 1 - _ss(tt, .85, 1.0)); w_ = wd * (1 + 0.35 * np.sin(tt * 17 + s))
        L_ = tt * np.linalg.norm(np.diff(c, axis=0), axis=1).sum() * 1000                 # (mm along the line)
        vary = .72 + .18 * np.sin(L_ * .43 + s) + .10 * np.sin(L_ * 1.13 + 2 * s)
        g[near_palm] = np.maximum(g[near_palm], dp * C["palm"] * vary * taper * (np.exp(-0.5 * (D / w_) ** 2) + C["shoulder"] * np.exp(-0.5 * (D / 2.2) ** 2)) * palmar[near_palm])
    for j, f in enumerate(FN):
        m = np.nonzero(W[:, j] > 0.15)[0]
        if not len(m):
            continue
        Q = J[f]; x = R[m]; L = np.linalg.norm(np.diff(Q, axis=0), axis=1); ax = np.diff(Q, axis=0) / L[:, None]
        # the coordinate along the finger's bones
        best = np.full(len(m), 1e9); tc = np.zeros(len(m)); sl = np.zeros(len(m)); base = np.concatenate([[0], np.cumsum(L)]); ctr = np.zeros((len(m), 3))
        for i in range(3):
            s_ = (x - Q[i]) @ ax[i]; lo = -1e9 if i == 0 else 0; hi = 1e9 if i == 2 else L[i]; sc_ = np.clip(s_, lo, hi)
            pr = Q[i] + sc_[:, None] * ax[i]; dd = np.linalg.norm(x - pr, axis=1); b = dd < best
            best[b] = dd[b]; tc[b] = i + sc_[b] / L[i]; sl[b] = base[i] + sc_[b]; ctr[b] = pr[b]
        t[m] = np.maximum(t[m], np.where(W[m, j] >= W[m, :5].max(1), tc, 0))
        rad = x - ctr; rad /= np.maximum(np.linalg.norm(rad, axis=1, keepdims=True), 1e-9)
        pal = -(rad @ dors[j]); side = np.arccos(np.clip(pal, -1, 1))
        fade = _ss(W[m, j], .3, .7)
        r_ = float(np.median(best)) * 1000
        def line(s0, wd, dp, bow=0.0, dorsal=False, half=1.75):
            pp = side if not dorsal else np.pi - side
            c_ = s0 * 1000 + bow * (pp ** 2) + 0.45 * wob(side * 3 + j, s0 * 900)
            br = .75 + .25 * np.sin(side * 5.0 + s0 * 1300 + j)
            y_ = sl * 1000 - c_
            return dp * C["finger"] * br * (np.exp(-0.5 * (y_ / wd) ** 2) + C["shoulder"] * np.exp(-0.5 * (y_ / 1.6) ** 2)) * (1 - _ss(pp, half * 0.45, half)) * fade
        if f == "Thumb":
            ls = [line(base[2] - .001, .5, .8), line(base[2] + .0016, .4, .35), line(base[1] + .001, .5, .4)]
            dl = [line(base[2] + o_, .4, .22, dorsal=True, half=.95) for o_ in (-.0030, -.0008, .0014)]
        else:
            ls = [line(base[0] + .47 * L[0], .55, .9, -.5), line(base[0] + .47 * L[0] + .0024, .45, .45, -.4),
                  line(base[1] - .0012, .55, 1.0), line(base[1] + .0014, .5, .7), line(base[2] - .0006, .5, .9), line(base[2] + .0016, .4, .3)]
            dl = [line(base[1] + o_, .4, .25, dorsal=True, half=1.0) for o_ in (-.0040, -.0016, .0008, .0030)] + \
                 [line(base[2] + o_, .35, .2, dorsal=True, half=.9) for o_ in (-.0016, .0004, .0024)]
        g[m] = np.maximum(g[m], np.maximum.reduce(ls + dl))
    S["_pal"] = np.maximum(palmar, _ss(np.where(fw > .3, -(nrm_rest * dors[fing]).sum(1), 0), .05, .55))      # (the palm side, fingers too)
    return g * (1 - _ss(nail, .2, .6)), t


def _prep(S):
    """per hand: the back direction of each finger in rest pose (its nail's side), and rest normals of the fine mesh"""
    T = S["tri"]; R = S["rest"]
    fn = np.cross(R[T[:, 1]] - R[T[:, 0]], R[T[:, 2]] - R[T[:, 0]]); N = np.zeros_like(R)
    for j in range(3):
        np.add.at(N, T[:, j], fn)
    S["rn"] = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-15)
    W = np.stack([S[f"w{j}"] for j in range(6)], 1); S["W"] = W; D = []
    for j, f in enumerate(FN):
        m = (S["nail"] > .6) & (W[:, :5].argmax(1) == j) & (W[:, j] > .3)
        ax = S["J"][f][3] - S["J"][f][2]; ax /= np.linalg.norm(ax)
        d = S["rn"][m].mean(0) if m.any() else np.zeros(3); d = d - (d @ ax) * ax; D.append(d / max(np.linalg.norm(d), 1e-9))
    S["dorsal"] = np.array(D); S["nail_n"] = [int(((S["nail"] > .6) & (W[:, :5].argmax(1) == j)).sum()) for j in range(5)]


def _surface(S, V, C, which, near=None):
    """at world points V: nearest point on the fine hand, its normal, colour, groove depth, finger coordinate, nail; the ones where `near`
    is False (far from this hand) get only a large distance"""
    if near is not None and not near.all():
        q = _surface(S, V[near], C, which); r = {}
        for k_, x in q.items():
            y = np.zeros((len(V),) + x.shape[1:], x.dtype); y[near] = x; r[k_] = y
        r["d"][~near] = 1.0; r["n"][~near] = [0, 0, 1]
        return r
    idx, loc, d = _nearest(S, V); B = _bary(S, idx, loc)
    r = {"d": d, "loc": loc, "cap": idx >= S["nhand"]}
    r["n"] = _attr(S, idx, B, "vn"); r["n"] /= np.maximum(np.linalg.norm(r["n"], axis=1, keepdims=True), 1e-9)
    r["nail"] = _attr(S, idx, B, "nail"); r["rest"] = _attr(S, idx, B, "rest"); W = _attr(S, idx, B, "W")
    rn = _attr(S, idx, B, "rn"); rn /= np.maximum(np.linalg.norm(rn, axis=1, keepdims=True), 1e-9)
    r["g"], r["t"] = creases(S, r["rest"], W, r["nail"], rn, C); r["fing"] = W[:, :5].argmax(1); r["wf"] = W[:, :5].max(1)
    r["col"] = _tex(S, idx, B, C) * np.array(C["tint"][which]) * _mottle(r["rest"], C) * (1 + (C["palm_lift"][which] - 1) * S["_pal"])[:, None]
    r["col"] = r["col"] / np.maximum(r["col"].max(1, keepdims=True) / .78, 1)          # (no skin lighter than skin)
    return r


def _levelset(S, lo, h, shape, band):
    X = ((S["Xc"] - lo) / h).astype(np.float32)
    g = openvdb.FloatGrid.createLevelSetFromPolygons(X, triangles=S["Tc"].astype(np.uint32), exBandWidth=float(band), inBandWidth=float(band))
    a = np.empty(shape, np.float32); g.copyToArray(a, ijk=(0, 0, 0))
    return a


def _mesh_of(F):
    g = openvdb.FloatGrid(); g.background = float(F.max()); g.copyFromArray(F.astype(np.float32), ijk=(0, 0, 0), tolerance=0.0)
    p, t, q = g.convertToPolygons(isovalue=0.0, adaptivity=0.0)
    return np.asarray(p, float), np.asarray(t).reshape(-1, 3).astype(int), np.asarray(q).reshape(-1, 4).astype(int)


def _grad(F, X):
    X = np.clip(X, 1, np.array(F.shape) - 2.001); out = np.zeros((len(X), 3)); val = _tri(F, X)
    for j in range(3):
        e = np.zeros(3); e[j] = .5
        out[:, j] = _tri(F, X + e) - _tri(F, X - e)
    return val, out


def _tri(F, X):
    i = np.floor(X).astype(int); t = X - i; o = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                o = o + (t[:, 0] if dx else 1 - t[:, 0]) * (t[:, 1] if dy else 1 - t[:, 1]) * (t[:, 2] if dz else 1 - t[:, 2]) * F[i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz]
    return o


def _edges(Q, n):
    a = np.sort(np.vstack([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]]), 1); a = a[a[:, 0] != a[:, 1]]
    k = np.unique(a[:, 0].astype(np.int64) * n + a[:, 1]); E = np.stack([k // n, k % n], 1)
    return E, np.maximum(np.bincount(E.ravel(), minlength=n), 1)[:, None]


def _avg(V, ED):
    E, deg = ED; n = len(V)
    return np.stack([np.bincount(E[:, 0], V[E[:, 1], j], n) + np.bincount(E[:, 1], V[E[:, 0], j], n) for j in range(V.shape[1])], 1) / deg


def _smooth(V, ED, w, it, lams=(.5, -.53)):
    for _ in range(it):
        for lam in lams:
            V = V + lam * w[:, None] * (_avg(V, ED) - V)
    return V


def material(C, name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    N = nt.nodes.new; L = nt.links.new
    out = N("ShaderNodeOutputMaterial"); bs = N("ShaderNodeBsdfPrincipled"); L(bs.outputs[0], out.inputs["Surface"])
    ca = N("ShaderNodeVertexColor"); ca.layer_name = "col43"; L(ca.outputs["Color"], bs.inputs["Base Color"])
    na = N("ShaderNodeAttribute"); na.attribute_name = "nail43"
    mr = N("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = .25; mr.inputs["From Max"].default_value = .6
    mr.inputs["To Min"].default_value = C["rough"]; mr.inputs["To Max"].default_value = C["nail_rough"]
    L(na.outputs["Fac"], mr.inputs["Value"]); L(mr.outputs["Result"], bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = C["spec"]
    bs.inputs["Subsurface Weight"].default_value = C["sss"]; bs.inputs["Subsurface Scale"].default_value = C["sss_scale"]
    bs.inputs["Subsurface Radius"].default_value = C["sss_radius"]
    L(ca.outputs["Color"], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = C["fill"]     # (a faint fill: skin that faces no light isn't black)
    if C["bump"] > 0:
        ra = N("ShaderNodeAttribute"); ra.attribute_name = "rest43"
        nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 700.0; nz.inputs["Detail"].default_value = 3.0; L(ra.outputs["Vector"], nz.inputs["Vector"])
        bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = C["bump"]; bp.inputs["Distance"].default_value = .0006
        L(nz.outputs[0], bp.inputs["Height"]); L(bp.outputs["Normal"], bs.inputs["Normal"])
    if C.get("fine"):                             # (S5.8a, human interventions 142: skin that isn't one even tone: blotches of red, fine unevenness, the skin's own small cells and folds; only where a shot's settings ask for it)
        ra = N("ShaderNodeAttribute"); ra.attribute_name = "rest43"; s = float(C["fine"]); tot = None
        for sc_, de, am in ((55.0, 3.0, .34), (210.0, 3.0, .20), (900.0, 2.0, .12)):
            nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = sc_; nz.inputs["Detail"].default_value = de; L(ra.outputs["Vector"], nz.inputs["Vector"])
            mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY_ADD"; mu.inputs[1].default_value = 2 * am * s; mu.inputs[2].default_value = -am * s; L(nz.outputs[0], mu.inputs[0])
            if tot is None: tot = mu
            else: ad = N("ShaderNodeMath"); L(tot.outputs[0], ad.inputs[0]); L(mu.outputs[0], ad.inputs[1]); tot = ad
        cx = N("ShaderNodeCombineXYZ")
        for i, w in enumerate((.42, 1.0, 1.0)):    # (red varies least: darker places are redder)
            mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY_ADD"; mu.inputs[1].default_value = w; mu.inputs[2].default_value = 1.0; L(tot.outputs[0], mu.inputs[0]); L(mu.outputs[0], cx.inputs[i])
        vm = N("ShaderNodeVectorMath"); vm.operation = "MULTIPLY"; L(ca.outputs["Color"], vm.inputs[0]); L(cx.outputs[0], vm.inputs[1])
        for q in ("Base Color", "Emission Color"):
            for l in list(bs.inputs[q].links): nt.links.remove(l)
            L(vm.outputs[0], bs.inputs[q])
        prev = None
        for kind, sc_, st, di in (("V", 620.0, .55, .00022), ("V", 1500.0, .45, .00012), ("N", 130.0, .5, .0009)):
            if kind == "V": tx = N("ShaderNodeTexVoronoi"); tx.feature = "DISTANCE_TO_EDGE"
            else: tx = N("ShaderNodeTexNoise"); tx.inputs["Detail"].default_value = 5.0
            tx.inputs["Scale"].default_value = sc_; L(ra.outputs["Vector"], tx.inputs["Vector"]); bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = min(1.0, st * s); bp.inputs["Distance"].default_value = di * s
            L(tx.outputs[0], bp.inputs["Height"])
            if prev is not None: L(prev.outputs["Normal"], bp.inputs["Normal"])
            prev = bp
        for l in list(bs.inputs["Normal"].links): nt.links.remove(l)
        L(prev.outputs["Normal"], bs.inputs["Normal"])
    return m


def _put(name, V, Q, col, nail, rest, C, mat):
    ob = ST["obs"].get(name)
    if ob is None:
        ob = bpy.data.objects.new(name, bpy.data.meshes.new(name)); bpy.context.scene.collection.objects.link(ob); ST["obs"][name] = ob
        ob.data.materials.append(mat); ob.visible_shadow = bool(C["shadow"])
    me = ob.data; me.clear_geometry()
    Q = np.asarray(Q); nl = Q.shape[1]
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(Q.size); me.loops.foreach_set("vertex_index", Q.astype(np.int32).ravel())
    me.polygons.add(len(Q)); me.polygons.foreach_set("loop_start", np.arange(0, Q.size, nl, dtype=np.int32))
    me.update(calc_edges=True); me.shade_smooth()
    a = me.color_attributes.new("col43", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.hstack([col, np.ones((len(col), 1))]).astype(np.float32).ravel())
    a = me.attributes.new("nail43", "FLOAT", "POINT"); a.data.foreach_set("value", nail.astype(np.float32))
    a = me.attributes.new("rest43", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", rest.astype(np.float32).ravel())
    ob.hide_render = False
    return ob


def _dark(col, g, C):
    a = np.clip(g * C["crease_dark"], 0, .9)[:, None]
    return col * (1 - a * np.array([.80, 1.0, 1.05]))


def _nailcol(col, nail, C):
    n = _ss(nail, .25, .6)[:, None]
    return col * (1 - n) + n * col * np.array([1.0, .86, .82])


def pair(SA, SB, C, name):
    """the two hands as one skin; returns the object and a report"""
    t0 = time.time(); rep = {}; tm = []; tk = lambda n: tm.append([n, round(time.time() - t0, 1)])
    _prep(SA); _prep(SB); tk("prep")
    h = C["voxel_mm"] / 1000; k = C["k_mm"] / C["voxel_mm"]; band = max(k, 3, C["close_mm"] / C["voxel_mm"] + 3) + 3        # (as wide as the filling reaches, too)
    P = np.vstack([SA["Xc"], SB["Xc"]]); lo = P.min(0) - .004 - k / 4 * h; hi = P.max(0) + .004 + k / 4 * h
    shape = tuple(int(x) for x in np.ceil((hi - lo) / h) + 1); rep["grid"] = shape
    fA, fB = _levelset(SA, lo, h, shape, band), _levelset(SB, lo, h, shape, band)
    tk("levelsets")
    hh = np.maximum(k - np.abs(fA - fB), 0) / k; F = np.minimum(fA, fB) - hh * hh * k / 4; del hh
    if C["close_mm"] > 0:                        # (small pits between the two hands filled: out by r, back in by r, only near both)
        r = C["close_mm"] / C["voxel_mm"]; p, t, q = _mesh_of(np.clip(F - r, -4, 4))
        g = openvdb.FloatGrid.createLevelSetFromPolygons(p.astype(np.float32), triangles=t.astype(np.uint32) if len(t) else None, quads=q.astype(np.uint32), exBandWidth=4.0, inBandWidth=float(r + 5))
        a = np.empty(shape, np.float32); g.copyToArray(a, ijk=(0, 0, 0)); a += r
        rep["close_sign"] = [float(np.median((a - F)[np.abs(F) < 1]))]
        tk("closed"); w = 1 - _ss(np.maximum(fA, fB), *(x / C["voxel_mm"] for x in C["close_near_mm"]))
        w[np.abs(F) > 8] = 0; tk("near"); ii = np.argwhere(w > 0); pp = lo + ii * h; dt = np.full(len(ii), 1.0)
        for S_ in ((SA,) if C.get("thumb_free") == "B" else (SA, SB)):                      # (never a web to a thumb; "thumb_free": "B", but to hers, hidden behind the join)
            for q0, q1 in zip(S_["PJ"]["Thumb"][:-1], S_["PJ"]["Thumb"][1:]):
                e_ = q1 - q0; u_ = np.clip((pp - q0) @ e_ / (e_ @ e_), 0, 1); dt = np.minimum(dt, np.linalg.norm(pp - q0 - u_[:, None] * e_, axis=1))
        w[tuple(ii.T)] *= _ss(dt * 1000, 20, 30).astype(np.float32); rep["close_vox"] = int((w > .01).sum())
        F0 = F; F = np.where(w > 0, F + w * np.minimum(a - F, 0), F); dF = F0 - F; del a, w, F0
    t1 = time.time()
    X, T, Q = _mesh_of(np.clip(F, -4, 4))
    if len(T):
        Q = np.vstack([Q, np.stack([T[:, 0], T[:, 1], T[:, 2], T[:, 2]], 1)])
    V = lo + X * h
    vA, vB = _tri(fA, np.clip(X, 0, np.array(shape) - 1.001)), _tri(fB, np.clip(X, 0, np.array(shape) - 1.001)); far = band - 1.5
    a, b = _surface(SA, V, C, "A", (vA < far) | (vA <= vB)), _surface(SB, V, C, "B", (vB < far) | (vB < vA))
    tk("surface"); val, G = _grad(F, X); G /= np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-9)
    near = a["d"] <= b["d"]; dsep = np.abs(a["d"] - b["d"]) * 1000; dfc = np.maximum(C["k_mm"] - dsep, 0) ** 2 / (4 * C["k_mm"])
    off = np.abs(np.minimum(a["d"], b["d"])) * 1000      # (how far the joined surface stands off both hands: the join, and the filled pits)
    web = _ss(np.maximum(dfc, np.where(off > C["voxel_mm"] * .5, off, 0)), C["tol_mm"], 3 * C["tol_mm"])       # (0 on a hand, 1 in the join)
    tgt = np.where(near[:, None], a["loc"], b["loc"]); n0 = np.where(near[:, None], a["n"], b["n"])
    V1 = V - G * val[:, None] * h
    web = np.maximum(web, 1 - _ss((n0 * G).sum(1), .3, .7)); web = np.maximum(web, _ss(np.linalg.norm(tgt - V1, axis=1) / h, .8, 1.6))   # (folds: the joined surface itself)
    V = tgt * (1 - web)[:, None] + V1 * web[:, None]
    ED = _edges(Q, len(V)); fold = 1 - _ss((n0 * G).sum(1), .3, .7); fold = np.maximum(fold, _ss(np.linalg.norm(tgt - V1, axis=1) / h, .8, 1.6))[:, None]
    for _ in range(6): fold = np.maximum(fold, .97 * _avg(fold, ED) * 1.25).clip(0, 1)      # (a few rings wider than the fold)
    fold = fold[:, 0]; rep["fold"] = int((fold > .5).sum())
    V = _smooth(V, ED, np.maximum(web, fold), C["smooth_iter"]); V = _smooth(V, ED, fold, 6, (.5,))
    if C["close_mm"] > 0 and C["fill_smooth"]:       # (the filled pits and what's round them, eased into the hands)
        fw = _ss(_tri(dF, np.clip(X, 0, np.array(shape) - 1.001)), .3, 1.5)[:, None]; rep["filled"] = int((fw > .5).sum())
        for _ in range(8): fw = np.maximum(fw, 1.15 * _avg(fw, ED)).clip(0, 1)
        V = _smooth(V, ED, fw[:, 0], C["fill_smooth"], (.5,)); fold = np.maximum(fold, fw[:, 0])
    cap = np.where(near, a["cap"], b["cap"]); Q = Q[~cap[Q].any(1)]
    tk("smooth")
    # colour: each hand's skin near itself; hers runs out along her fingers into his
    u = a["d"] / np.maximum(a["d"] + b["d"], 1e-9); wB = u ** 3 * (u * (6 * u - 15) + 10)
    own = 1 - _ss(b["t"], *C["fade_t"]) * (b["fing"] > 0) * _ss(b["wf"], .3, .7)
    touch = _ss(np.minimum(a["d"] * 1000, C["k_mm"]), C["k_mm"] * .6, C["k_mm"]); own = np.maximum(own, touch)        # (only where his hand is near)
    wB = (wB * own)[:, None]
    g = (a["g"] * (1 - wB[:, 0]) * (1 - _ss(a["d"] * 1000, .5, 3)) + b["g"] * u * (1 - _ss(b["d"] * 1000, .5, 3))) * (1 - .6 * web)
    g = g * (1 - fold)
    col = _smooth(_dark((1 - wB) * a["col"] + wB * b["col"], g, C), ED, np.maximum(fold, .5 * web), 20, (.5,))
    V = V - np.where(near[:, None], a["n"], b["n"]) * (g * C["crease"] * .0005)[:, None] * (1 - web)[:, None] - G * (g * C["crease"] * .0006 * web)[:, None]
    nail = np.where(near, a["nail"], b["nail"]) * (1 - web); rest = np.where(near[:, None], a["rest"], b["rest"])
    ob = _put(name, V, Q, _nailcol(col, nail, C), nail, rest, C, material(C, name + "_mat"))
    f0 = Q[:2000]; nn = np.cross(V[f0[:, 1]] - V[f0[:, 0]], V[f0[:, 2]] - V[f0[:, 0]])
    if (nn * G[f0[:, 0]]).sum() < 0:
        ob.data.flip_normals()
        rep["flipped"] = True
    tk("put"); rep["tm"] = tm
    rep.update(verts=len(V), quads=len(Q), web=int((web > .5).sum()), dfc_max_mm=round(float(dfc.max()), 2), s=[SA["s"], SB["s"], round(t1 - t0, 1), round(time.time() - t1, 1)],
               relax=[SA.get("relax_mm"), SB.get("relax_mm")], fit=[SA["err_mm"], SB["err_mm"]], loops=[SA["boundary"], SB["boundary"]], nails=[SA["nail_n"], SB["nail_n"]])
    return ob, rep


def solo(S, C, which, name):
    _prep(S); V = S["co"]; r = {"g": None}; W = S["W"]
    g, t = creases(S, S["rest"], W, S["nail"], S["rn"], C)
    idx, loc, d = _nearest(S, V); B = _bary(S, idx, loc); col = _tex(S, idx, B, C) * np.array(C["tint"][which]) * (1 + (C["palm_lift"][which] - 1) * S["_pal"])[:, None]
    col = _dark(col / np.maximum(col.max(1, keepdims=True) / .78, 1), g, C)
    V = V - S["vn"] * (g * C["crease"] * .0005)[:, None]
    ob = _put(name, V, np.array(S["quads"]), _nailcol(col, S["nail"], C), S["nail"], S["rest"], C, material(C, name + "_mat"))
    return ob, {"verts": len(V), "s": S["s"], "fit": S["err_mm"], "loops": S["boundary"]}


def _holegroup():
    ng = bpy.data.node_groups.get("hands43_hole")
    if ng: return ng
    ng = bpy.data.node_groups.new("hands43_hole", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    gi, go, na, cm, dl = (ng.nodes.new(x) for x in ("NodeGroupInput", "NodeGroupOutput", "GeometryNodeInputNamedAttribute", "FunctionNodeCompare", "GeometryNodeDeleteGeometry"))
    na.data_type = "FLOAT"; na.inputs["Name"].default_value = "hole43"; cm.data_type = "FLOAT"; cm.operation = "GREATER_THAN"; cm.inputs[1].default_value = .001
    dl.domain = "FACE"; L = ng.links.new
    L(gi.outputs[0], dl.inputs["Geometry"]); L(na.outputs["Attribute"], cm.inputs[0]); L(cm.outputs["Result"], dl.inputs["Selection"]); L(dl.outputs["Geometry"], go.inputs[0])
    return ng


def holes(o, hands):
    """the body's faces under the fine hands are left out of the render: every face with a hand-weighted vertex"""
    me = o.data
    if "hole43" not in me.attributes: me.attributes.new("hole43", "FLOAT", "POINT")
    hv = np.zeros(len(me.vertices), np.float32)
    for S in hands: hv[S["inner"]] = 1
    me.attributes["hole43"].data.foreach_set("value", hv); me.update()
    if "hands43_hole" not in o.modifiers:
        md = o.modifiers.new("hands43_hole", "NODES"); md.node_group = _holegroup(); md.show_viewport = False; md.show_render = True


def open_sleeves(o):
    """the wrist goes on under the cuff: the masks that drop the body under the clothes off for the hands' own evaluation (the render keeps them)"""
    for m in o.modifiers:
        if m.type == "MASK" and m.name.startswith("Delete"): m.show_viewport = False


def cloth(rig, levels, names=("suit",)):
    """the sleeves smoothed: a Subdivision modifier last on the dancer's shirt"""
    out = []
    for c in rig.children_recursive:
        if c.type == "MESH" and not c.hide_render and any(n in c.name for n in names) and "hands43_sub" not in c.modifiers:
            m = c.modifiers.new("hands43_sub", "SUBSURF"); m.levels = 0; m.render_levels = levels; m.show_viewport = False; out.append(c.name)
    return out


# ---- the renderer's hook (the interface of blender/m5_skin18.py: setup, key, frame, done)
G, CFG = {}, {}


def setup(g):
    G.clear(); G.update(g); CFG.clear(); CFG.update(json.loads(json.dumps(DEF))); CFG.update(json.loads(json.dumps(g["cfg"])))
    fl = g["VFL"] if (CFG.get("floor") == "variant" and g["VFL"] is not None) else g["fl"]
    ST["pairs"], ST["solo"], ST["bodies"] = [], [], {}
    def body(d, s):
        o = g["fuse_body"](fl.dancers[d].coll, s)[1]; me = o.data
        if "orig18" not in me.attributes:
            a = me.attributes.new("orig18", "INT", "POINT"); a.data.foreach_set("value", np.arange(len(me.vertices), dtype=np.int32))
        open_sleeves(o); ST["bodies"].setdefault(o.name, [o, fl.dancers[d].rig]); return o, fl.dancers[d].rig, s
    for a, sa, b, sb in CFG["pairs"]: ST["pairs"].append((body(a, sa), body(b, sb), f"hands43_{a}{sa[0]}_{b}{sb[0]}"))
    for a, sa, w in CFG.get("solo", []): ST["solo"].append((body(a, sa), w, f"hands43_{a}{sa[0]}"))
    cl = [cloth(r, CFG["cloth"]) for _, r in ST["bodies"].values()] if CFG.get("cloth") else []
    if CFG.get("samples"): bpy.context.scene.eevee.taa_render_samples = CFG["samples"]
    g["log"]["hands43"] = {"cfg": CFG, "cloth": cl, "frames": {}}
    print("H43 setup", g["sid"], [p[2] for p in ST["pairs"]], [p[2] for p in ST["solo"]], cl, flush=True)


def key(f):
    return "hands43"


def frame(f, t):
    t0 = time.time(); reps = []; hs = {}
    def mk(q):
        dg = bpy.context.evaluated_depsgraph_get(); S = hand(q[0], q[1], q[2], dg, CFG); hs.setdefault(q[0].name, []).append(S); return S
    for A, B, n in ST["pairs"]: reps.append(pair(mk(A), mk(B), CFG, n)[1])
    for A, w, n in ST["solo"]: reps.append(solo(mk(A), CFG, w, n)[1])
    for n, L in hs.items(): holes(ST["bodies"][n][0], L)
    bpy.context.view_layer.update()
    cam = G["camo"]; from bpy_extras.object_utils import world_to_camera_view as wv
    P = []
    for A, B, n in ST["pairs"]:
        for o, r, s in (A, B):
            for b in ("HandMiddle1", "HandIndex3", "HandThumb3"):
                q = wv(bpy.context.scene, cam, r.matrix_world @ r.pose.bones[f"mixamorig:{s}{b}"].tail); P.append([round(q.x * 1280, 2), round((1 - q.y) * 704, 2)])
    G["log"]["hands43"]["frames"][str(f)] = {"rep": reps, "px": P, "s": round(time.time() - t0, 1)}
    print("H43", f, round(time.time() - t0, 1), "s", json.dumps({k: reps[0][k] for k in ("verts", "web", "fold", "close_vox")}), flush=True)
    if CFG.get("also"):                       # (the same frame at the generator's size)
        sc = bpy.context.scene; r = sc.render; old = (r.resolution_x, r.resolution_y, r.filepath)
        r.resolution_x, r.resolution_y = CFG["also"]["size"]; r.filepath = str(G["sd"] / CFG["also"]["dir"] / f"{f:04d}.png")
        bpy.ops.render.render(write_still=True); r.resolution_x, r.resolution_y, r.filepath = old
    return None


def done():
    return None
