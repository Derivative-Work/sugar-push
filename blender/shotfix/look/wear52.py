"""wear52.py: puts our clothes and hair on the couple (option 5, our version), in the couple's own file or in the full scene. dress(objects, folder, version) builds the new objects and hides the kit's; at(t) sets
them to a moment of the scene's clock (frames of a second's thirtieth, any fraction)."""
import json
import bpy, numpy as np
S = {}


def cloth_obj(name, Z, mats):
    F = Z["faces"]; faces = [tuple(int(i) for i in f if i >= 0) for f in F]; me = bpy.data.meshes.new(name); me.from_pydata(Z["P"][0].tolist(), [], faces); uv = me.uv_layers.new(name="UVMap"); uv.data.foreach_set("uv", Z["uv"].ravel()); me.polygons.foreach_set("material_index", Z["mi"]); me.shade_smooth()
    for m in mats: me.materials.append(m)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); P, F0 = Z["P"], int(Z["F0"]); o.shape_key_add(name="b", from_mix=False)
    for i in range(len(P)): o.shape_key_add(name=f"f{F0 + i}", from_mix=False).data.foreach_set("co", P[i].ravel())
    K = me.shape_keys; K.use_relative = False
    for b in K.key_blocks: b.interpolation = "KEY_LINEAR"
    f = [b.frame for b in K.key_blocks][1:]; K.eval_time = f[0]
    for fr, v in ((F0, f[0]), (F0 + len(P) - 1, f[-1])): K.eval_time = v; K.keyframe_insert("eval_time", frame=fr)
    A = K.animation_data.action; fc = A.fcurves if hasattr(A, "fcurves") else [q for l in A.layers for s_ in l.strips for cb in s_.channelbags for q in cb.fcurves]
    for q in fc:
        for k in q.keyframe_points: k.interpolation = "LINEAR"
    s = o.modifiers.new("round", "SUBSURF"); s.levels = 0; s.render_levels = 1; return o


def hair_mat(name, base, rough=.32):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); o = n.nodes.new("ShaderNodeOutputMaterial"); h = n.nodes.new("ShaderNodeBsdfHairPrincipled"); h.parametrization = "MELANIN"
    h.inputs["Melanin"].default_value = base; h.inputs["Melanin Redness"].default_value = .28; h.inputs["Roughness"].default_value = rough; h.inputs["Radial Roughness"].default_value = .45; h.inputs["Random Color"].default_value = .28; h.inputs["Random Roughness"].default_value = .25
    i = n.nodes.new("ShaderNodeHairInfo"); n.links.new(i.outputs["Random"], h.inputs["Random"]); n.links.new(h.outputs[0], o.inputs["Surface"]); return m




def dress(O, folder, ver):
    rng = np.random.default_rng(141); find = lambda s: next(o for o in bpy.data.objects if o.name == s and any(m.type == "ARMATURE" and m.object and "dance_" in m.object.name and ("follow3" in m.object.name or "lead3" in m.object.name) for m in o.modifiers))
    for who, gar in (("follow", "Human.male_casualsuit01.028"), ("lead", "Human.male_elegantsuit01.019")):
        try: Z = np.load(f"{folder}/cloth_{who}_{ver}.npz")
        except FileNotFoundError: print("WEAR no", who); continue
        g = find(gar); S[who] = (cloth_obj(f"wear_{who}", Z, [s.material for s in g.material_slots]), Z["P"], int(Z["F0"])); g.hide_render = g.hide_viewport = True
    try: H = np.load(f"{folder}/hair_{ver}.npz")
    except FileNotFoundError: return
    Q, F0, NG, NP = H["Q"], int(H["F0"]), H["Q"].shape[1], H["Q"].shape[2]; N = 52000; q0 = Q[0]; par = rng.integers(0, NG, N); rt = q0[:, 0]
    from mathutils.kdtree import KDTree
    kd = KDTree(NG); [kd.insert(rt[i].tolist(), i) for i in range(NG)]; kd.balance(); nb = np.array([[j for _, j, _ in kd.find_n(rt[i].tolist(), 6)] for i in range(NG)]); same = np.linalg.norm(q0[nb, NP // 2] - q0[np.arange(NG), NP // 2][:, None], axis=2) < .09; nb = np.where(same, nb, np.arange(NG)[:, None])
    a, b = nb[par, rng.integers(1, 6, N)], nb[par, rng.integers(1, 6, N)]; w = rng.dirichlet((1.2, 1, 1), N); u = np.linspace(0, 1, NP)
    ang, rad = rng.random(N) * 6.283, np.sqrt(rng.random(N)) * .0075; clump = 1 - .55 * u ** 1.5; fly = rng.random(N) < .035; amp = np.where(fly, rng.uniform(.006, .022, N), rng.uniform(0, .0014, N)); ph = rng.random((N, 2)) * 6.283; fr = rng.uniform(2, 6, N); cut = np.where(rng.random(N) < .2, rng.uniform(.55, .95, N), rng.uniform(.93, 1, N))
    cu = bpy.data.hair_curves.new("wear_hair"); cu.add_curves([NP] * N); o = bpy.data.objects.new("wear_hair", cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(hair_mat("wear_hair", .97)); R = np.repeat((.000042 * (1 - .55 * u ** 3))[None], N, 0).astype(np.float32); at_ = cu.attributes.get("radius") or cu.attributes.new("radius", "FLOAT", "POINT"); at_.data.foreach_set("value", R.ravel())
    S["hair"] = (o, Q, F0, dict(par=par, a=a, b=b, w=w, ang=ang, rad=rad, clump=clump, amp=amp, ph=ph, fr=fr, cut=cut, u=u)); find("Human.long01.001").hide_render = True
    curls(np.random.default_rng(143))


def hair_points(q, K):
    P = q[K["par"]] * K["w"][:, 0, None, None] + q[K["a"]] * K["w"][:, 1, None, None] + q[K["b"]] * K["w"][:, 2, None, None]; g = q[K["par"]]; c = K["u"][None, :, None] ** 1.2 * .45; P = P * (1 - c) + g * c          # locks draw together towards the tips
    T = np.gradient(P, axis=1); T /= np.linalg.norm(T, axis=2, keepdims=True) + 1e-9; s = np.cross(T, [0, 1, 0]); s /= np.linalg.norm(s, axis=2, keepdims=True) + 1e-9; n = np.cross(T, s); r = (K["rad"][:, None] * K["clump"][None])[..., None]; on = np.minimum(1, K["u"] / .05)[None, :, None]
    P = P + on * r * (np.cos(K["ang"])[:, None, None] * s + np.sin(K["ang"])[:, None, None] * n); wv = K["u"][None, :] * K["fr"][:, None] * 6.283; P = P + on * (K["amp"][:, None] * np.sin(wv + K["ph"][:, :1]) * K["u"][None])[..., None] * s + on * (K["amp"][:, None] * np.sin(wv * 1.3 + K["ph"][:, 1:]) * K["u"][None])[..., None] * n
    ln = K["cut"][:, None] * K["u"][None] * (len(K["u"]) - 1); i = np.minimum(ln.astype(int), len(K["u"]) - 2); f = (ln - i)[..., None]; j = np.arange(len(P))[:, None]; return (P[j, i] * (1 - f) + P[j, i + 1] * f).astype(np.float32)


def at(t, shutter=0.0):
    for k, v in S.items():
        o, P, F0 = v[:3]; x = min(max(t - F0, 0), len(P) - 1); i = min(int(x), len(P) - 2); f = x - i; q = P[i] * (1 - f) + P[i + 1] * f; vel = (P[i + 1] - P[i])
        if k == "hair":
            a = hair_points(q, v[3]); c = hair_points(q + vel * .5, v[3]); o.data.attributes["position"].data.foreach_set("vector", a.ravel()); w = o.data.attributes.get("velocity") or o.data.attributes.new("velocity", "FLOAT_VECTOR", "POINT"); w.data.foreach_set("vector", ((c - a) * 2 * 30).ravel()); o.data.update_tag()


def curls(rng, n=34000, np_=15):
    """his short curly hair: helices grown from the scalp under the kit's shell, fixed to his head (short curls hardly swing); their rest shape, and the head's bone to carry them"""
    from mathutils.bvhtree import BVHTree
    sc = bpy.context.scene; find = lambda s: next(o for o in bpy.data.objects if o.name == s and any(m.type == "ARMATURE" and m.object and "dance_" in m.object.name and ("follow3" in m.object.name or "lead3" in m.object.name) for m in o.modifiers)); body, shell, rig = find("Human.163"), find("Human.afro01.019"), next(o for o in bpy.data.objects if o.type == "ARMATURE" and "lead3" in o.name and "dance_" in o.name)
    def ev(o):
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); me.calc_loop_triangles(); v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); t = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); m = np.array(e.matrix_world); e.to_mesh_clear(); return v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3], t.reshape(-1, 3)
    bv, bt = ev(body); sv, st = ev(shell); H = np.array(rig.matrix_world @ rig.pose.bones["mixamorig:Head"].matrix); T = BVHTree.FromPolygons(sv.tolist(), st.tolist()); a, b, c = bv[bt[:, 0]], bv[bt[:, 1]], bv[bt[:, 2]]; ce = (a + b + c) / 3; nn = np.cross(b - a, c - a); ar = np.linalg.norm(nn, axis=1); nn /= ar[:, None] + 1e-12
    hc = H[:3, 3] + H[:3, 1] / np.linalg.norm(H[:3, 1]) * .09; w = np.zeros(len(ce))
    for i in np.flatnonzero(np.linalg.norm(ce - hc, axis=1) < .17):
        r = T.ray_cast(ce[i].tolist(), nn[i].tolist(), .06); q = T.find_nearest(ce[i].tolist(), .03)
        if nn[i] @ (ce[i] - hc) > 0 and q[0] is not None: w[i] = ar[i] * (1. if r[0] is not None else .05) * (ce[i][2] > hc[2] - .055)      # thinner where the shell ends: the hairline
    w /= w.sum(); k = rng.choice(len(w), n, p=w); r1, r2 = np.sqrt(rng.random(n)), rng.random(n); P0 = a[k] * (1 - r1)[:, None] + b[k] * (r1 * (1 - r2))[:, None] + c[k] * (r1 * r2)[:, None]; N = nn[k]; up = H[:3, 1] / np.linalg.norm(H[:3, 1]); edge = w[k] < np.median(w[k]) * .45
    g = rng.integers(0, 2600, n); ctr = P0[rng.integers(0, n, 2600)]; from mathutils.kdtree import KDTree; kd = KDTree(2600); [kd.insert(p.tolist(), i) for i, p in enumerate(ctr)]; kd.balance(); g = np.array([kd.find(p.tolist())[1] for p in P0])      # curls keep company
    rg = np.random.default_rng(142); ph, rad, pit, ln, tl = rg.random(2600) * 6.283, rg.uniform(.0028, .0058, 2600), rg.uniform(1.4, 2.8, 2600), rg.uniform(.020, .038, 2600), rg.normal(0, .35, (2600, 3)); D = N + tl[g] - up * .12; D /= np.linalg.norm(D, axis=1)[:, None]; L = ln[g] * rng.uniform(.75, 1.12, n) * np.where(edge, .5, 1)
    s = np.cross(D, up); s /= np.linalg.norm(s, axis=1)[:, None] + 1e-9; q = np.cross(D, s); u = np.linspace(0, 1, np_)[None]; an = ph[g][:, None] + u * pit[g][:, None] * 6.283 + rng.normal(0, .25, (n, 1)); rr = rad[g][:, None] * np.minimum(1, u / .25) * rng.uniform(.8, 1.25, (n, 1)); X = P0[:, None] + D[:, None] * (L[:, None] * u * .78)[..., None] + s[:, None] * (rr * np.cos(an))[..., None] + q[:, None] * (rr * np.sin(an))[..., None] - up * (L[:, None] * .22 * u ** 2)[..., None]
    cu = bpy.data.hair_curves.new("wear_curls"); cu.add_curves([np_] * n); o = bpy.data.objects.new("wear_curls", cu); sc.collection.objects.link(o); cu.materials.append(hair_mat("wear_curls", 1.0, .34)); Hi = np.linalg.inv(H); cu.attributes["position"].data.foreach_set("vector", (X.reshape(-1, 3) @ Hi[:3, :3].T + Hi[:3, 3]).astype(np.float32).ravel())
    at_ = cu.attributes.get("radius") or cu.attributes.new("radius", "FLOAT", "POINT"); sc_ = np.linalg.norm(H[:3, 1]); at_.data.foreach_set("value", (np.repeat(.000052 * (1 - .5 * u ** 2), n, 0) / sc_).astype(np.float32).ravel()); o.parent = rig; o.parent_type = "BONE"; o.parent_bone = "mixamorig:Head"; bpy.context.view_layer.update()
    from mathutils import Matrix; o.matrix_world = Matrix(H.tolist()); shell.hide_render = True; print("WEAR curls", n, flush=True)
