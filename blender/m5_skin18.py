"""m5_skin18.py (decisions 241: step 18's scratch/m3_dance/r42/s18/hooks/skin18.py v24 installed as a module of blender/m5_animatic.py,
its settings by shot from config/m5_animatic.json end_skin and the montage variant from the run's --variant; nothing else changed).
skin18.py (stage 6 step 18 part C, an END18_HOOK of s18/m5_animatic_end18c.py v4; my own script): the merged skin by signed distance
fields, after the coordinator's method (no M4 fuse_group, blender/m4_stage.py untouched).
SKIN18=<json> {shot: {"pairs": [[lead, side, follow, side], ...], "k_mm": [[song frame, k], ...], "floor": "main"|"variant",
                      "voxel_mm": 1.0, "tol_mm": 0.3, "overlap_mm": 1.5}}
Per rendered frame and pair, from the evaluated (posed) body meshes:
  1 each hand's surface (the faces with any vertex on that hand's bones, the wrist included) as a signed distance field, his dA and
    hers dB, on one grid of voxel_mm around the contact: unsigned distance by BVH, the sign by the generalized winding number (exact in
    a band of 4.2 voxels, from a 4-voxel coarse grid outside it), so the open wrist and the masked helpers don't matter;
  2 joined by the quadratic smooth minimum of dA and dB only, blend width k (the dial: 0 none, 15 mm at 1): away from the contact it
    gives back each hand exactly and his own fingers never web to each other;
  3 the zero set meshed by OpenVDB (volumeToMesh); the patch is the part within qmax of the other hand (qmax = max(qb, k - sqrt(4 k tol))
    + overlap, qb = clamp(0.6 k, 3.6, 9) mm), the original faces within qmax - overlap of the other hand deleted at render time by a
    Geometry Nodes modifier last on each body (named attribute hole18), so the patch overlaps the hole's edge by overlap_mm;
  4 colour: each patch vertex takes its own hand's skin from the nearest original point (the body texture through the material's own
    diffuseIntensity mix, nails excluded), the two blended by q = dA - dB over 2 qb (a smootherstep), into a colour attribute; the patch's
    material is his Principled BSDF with that colour;
  5 checks logged (SKIN18 lines and log skin18): the patch's pieces and their boundary loops (a loop away from the patch's edge is a hole),
    the web (where the joined surface lies more than tol from both hands), concave spots under 4 mm across in the web (the SDF's
    Laplacian under -1/mm), and off the web the patch's distance from the originals (max and 95th percentile).
key(f) is k, so a frozen shot with a fixed k renders once and copies.
v2 (v1 kept as old_skin18_v1.py): the sign from the angle-weighted pseudo-normal of the nearest feature (face, edge or vertex: Baerentzen
and Aanaes), exact for a closed surface and 40 times faster than v1's winding numbers (234 s a frame); "sign": "check" also runs v1's
winding numbers in the band and logs where they disagree. Off the web is now where the joined surface is under tol from the originals.
v3 (v2 kept as old_skin18_v2.py): pieces of the patch under 100 vertices are left out (one-voxel specks and bubbles, 8-20 vertices at
S12.2a 7330; no original face is deleted for so small a piece) and listed.
v4 (v3 kept as old_skin18_v3.py): off the web the patch is pulled onto the nearer original surface, by 1 - deficit/tol (none where the
joined surface stands tol or more off both hands, all of it where it meets them), so the patch meets the kept skin exactly and off the
web it is the original surface (v3 measured 0.55 mm at most and 0.29 at the 95th percentile there, from the 1 mm voxels).
v5 (v4 kept as old_skin18_v4.py): an original vertex is deleted only where the kept patch covers it (within 1 mm of it) or it lies inside
the other hand, so a dropped piece never leaves a hole; off the contact is also measured where the joined surface stands under 0.05 mm
off both hands.
v6 (v5 kept as old_skin18_v5.py): where the joined surface stands under tol off both hands, each patch vertex is set at exactly that
distance (the smooth minimum's own) along the nearer original face's normal, easing back to the meshed surface by 2 tol (v5 measured up
to 0.47 mm there, the voxels' error); each piece and each concave spot is logged with its place in cm from his middle knuckle.
v7 (v6 kept as old_skin18_v6.py): close views (50 mm at 34 cm) showed a ragged line where the patch met his palm and the faceted
meshing; so: a face of a body is deleted when any of its vertices is under the patch (v6: all), and the patch reaches overlap_mm (now 8,
more than a face) past the deleted region, lying on the original polygons there; the patch's normals are the original's own (its vertex
normals across the nearest triangle) where it lies on a hand and the field's gradient in the web, blended by the same weight; the colour
blend is confined to the join: w = dA / (dA + dB) (smootherstep), so each hand's visible surface keeps its own skin ("blend": "q" gives
v6's blend over 2 qb, which tinted her fingers' sides brown where his fingers lie within a centimetre).
v8 (v7 kept as old_skin18_v7.py): the web smoothed (Taubin, "smooth_iter" 12, lambda 0.5 / mu -0.53, each vertex moved by 1 minus its
pull onto the hands, so the patch's edge stays on the originals): v7's close views showed the voxels' ripples on his fingertips; pieces
with no web (a hand's own surface within qmax of the other but not joined to it) are left out, so the bodies keep their own faces there;
each piece is logged with the nearest bone of each hand.
v9 (v8 kept as old_skin18_v8.py): SKIN18's "light18" {"energy" W, "dist_m", "up_deg", "spot_deg", "blend", "radius_m", "color"
(sRGB hex: the 2026 practical bulbs, #ffd6b0)}: one small soft spot on the joined hands (S12.2a's real grade left them near black),
from above on the camera's side (up_deg over the hands, toward the camera's floor bearing), aimed at the middle of the pair's middle
knuckles every rendered frame, light-linked to the two bodies and the patch only (clothes, hair and the room unlit by it); its place,
aim and the light-linking receivers logged. The skin's own k may be 0 (a light alone).
v10 (v9 kept as old_skin18_v9.py): light18 "receivers": "bodies" (v9: the two skins and the patch; the hands looked cut out against
their dark cuffs) or "dancers" (every object of the two dancers, clothes and hair too, so the cuffs take the light's soft edge).
v11 (v10 kept as old_skin18_v10.py): a frozen frame reuses the last frame's patch and holes when k and every pose bone of the pairs'
two rigs (world matrices to 1e-6) are unchanged (S12.3 and S9.8 hold one pose for hundreds of frames; the build is 30-40 s); light18
"energy" may be keys [[song frame, W], ...] (smootherstep between, held outside), e.g. a light fading in over a pull-back.
v12 (v11 kept as old_skin18_v11.py): light18 "receivers": "all" (no light linking: skin, clothes, everything in its reach) and "aim":
"camera_line" (the light up_deg above the line from the hands to the camera, not above the camera's floor bearing); "focus_pairs":
[0, 1] aims at the middle of those pairs' hands; SKIN18 "expo_save": [EV, ...]: after the run, the last render saved again at each
exposure offset beside its frame (<frame>_ev<+x.xx>.png), so one render gives an exposure ladder; "k_mm": 0 builds nothing.
v13 (v12 kept as old_skin18_v12.py): SKIN18 "debug_patch_rgb": [r, g, b] (linear) paints the whole patch one flat colour, to see
where the patch ends against the original hands (a diagnostic of S12.2a's thin dark lines; never for a shot).
v14 (v13 kept as old_skin18_v13.py): two answers to those lines, each an option: "slit_mm": w fills any slit narrower than w between
the two hands (main's 12-24 review: a 1.5 mm closing, near the web only): wherever both hands are within w and their distance fields'
gradients oppose (cos under -0.5, so the walls are his and hers, never two fingers of one hand), the field takes min(F, dA + dB - w),
the slit's own width less w, so the fill ends where the slit opens to w; "lift_mm": m sets the whole patch m off the nearer original
surface along that surface's normal (the patch lies under the kept original faces by up to 0.3 mm, which may shadow it in a line).
v15 (v14 kept as old_skin18_v14.py): light18 "anchor": "camera": the light rides with the camera, "offset_up_m" above it and
"offset_side_m" to its right, aimed at "aim_at": "hands_head" (the middle of the pair's hands and the lead's head) or the hands (S12.3's
pull-back: a fill from the camera's side on both dancers, his face and their hands, faded in by "energy" keys).
v16 (v15 kept as old_skin18_v15.py): "offset_side_m" also moves a "camera_line" light along the camera's right axis (S12.3's end: the
camera-borne fill lit her hair beside the lens 18 levels before it moved his face 1; the fill now sits 1 m off the aim point on the
camera's line, to the side away from her).
v17 (v16 kept as old_skin18_v16.py): "aim_at": "head" aims at the middle of the lead's head bone (S12.3's end: aimed between his face
and the hands, a 35 degree cone lifted his white shirt stripes 36 levels and his face 1; aimed at his face, a narrow soft cone).
v18 (v17 kept as old_skin18_v17.py): "phong": alpha moves the patch where it lies on a hand (by its snap weight) from the original's flat
triangle onto that triangle's Phong-tessellated surface (the three vertex tangent planes, barycentric): S12.3's S1 start looks down on her
knuckles under the patch and saw the original's 6-8 mm facets as blocks even painted flat, with smooth normals (the patch's small faces
lie flat on each big facet, so they shade and shadow per facet; a 0.35 mm lift either way left them as they were).
v19 (v18 kept as old_skin18_v18.py): "sliver18": {"from_camera": [d, up, lat], "radius_m": r, "energy": W} places S9.8's sliver of
street light again about its own aim point (as m5_animatic's sliver(): d m toward the camera along the floor, up m, lat m to the side;
installed 1.2, 0.7, 0.35, radius 0, 12 W): in EEVEE its hard shadow of his thumb cut a black jagged notch at the thumb's base.
v20 (v19 kept as old_skin18_v19.py): "res_pct": the render's resolution percentage (a draft of a move at half size).
v21 (v20 kept as old_skin18_v20.py): "phong_floor_mm": f keeps the snapped patch at least f above the flat original face it lies on
(along that face's outward normal, by the snap weight): S9.8 at k 15 showed a 3 px brown speck on his index where the Phong step had
sunk the patch up to 1.4 mm under a kept face of the clone floor's low-poly lead (clone_lead1_Human.325's faces 2428 and 2763, rays
through the speck), so the face showed through, shadowed by the patch around it; the push is reported as "phong_floor". "eevee": {name:
value} sets scene.eevee settings once (S9.8: shadow_ray_count 4 and shadow_step_count 16 for the speckled shadow under the join).
v22 (v21 kept as old_skin18_v21.py): "phong_edge_mm": e fades the Phong step to nothing over the band's last e mm (|q| from qmax - e to
qmax, smootherstep), so the patch meets the kept original face it ends against: v21's floor left the speck as it was, and rays showed why:
the speck is the original low-poly face just past the patch's edge (patch faces 0.3 to 0.9 mm above it on the other side), in the shadow
of that 0.6 mm step under the sliver; at k 15 the band's edge crosses his index there.
v23 (v22 kept as old_skin18_v22.py): "patch_shadow": false makes the patch objects cast no shadows (visible_shadow off): v22's fade left
the speck too (S98C8k15d), and speck18's variants found it: with the patch casting no shadow, or the sliver casting none, the speck goes
(its box's minimum 27 levels under the median, then 5), with the patch hidden it gets worse (82). So the speck is the patch's own shadow
on the kept low-poly face past its edge; nothing else in the frame changes by more than 4 levels but 310 px around the join."""
# v24 (v23 kept as old_skin18_v23.py): "pairs_by_variant": {"<v>": pairs} picks a montage shot's pairs by the run's --variant (S11.1 shows
# k0 then k6, S11.2 k5 then k4; each variant is its own Blender run); a variant with none gets no skin.
import bpy, os, json, time, math, mathutils, numpy as np
from mathutils.bvhtree import BVHTree

G = {}
CFG = {}
ST = {"pairs": [], "bodies": {}, "img": {}}


def _lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _hole_group():
    ng = bpy.data.node_groups.get("skin18_hole")
    if ng:
        return ng
    ng = bpy.data.node_groups.new("skin18_hole", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    gi = ng.nodes.new("NodeGroupInput")
    go = ng.nodes.new("NodeGroupOutput")
    na = ng.nodes.new("GeometryNodeInputNamedAttribute")
    na.data_type = "FLOAT"
    na.inputs["Name"].default_value = "hole18"
    cm = ng.nodes.new("FunctionNodeCompare")
    cm.data_type = "FLOAT"
    cm.operation = "GREATER_THAN"
    cm.inputs[1].default_value = 0.001 if CFG.get("hole", "any") == "any" else 0.999      # (v7: any vertex under the patch)
    dl = ng.nodes.new("GeometryNodeDeleteGeometry")
    dl.domain = "FACE"
    ng.links.new(gi.outputs[0], dl.inputs["Geometry"])
    ng.links.new(na.outputs["Attribute"], cm.inputs[0])
    ng.links.new(cm.outputs["Result"], dl.inputs["Selection"])
    ng.links.new(dl.outputs["Geometry"], go.inputs[0])
    return ng


def _prep_body(o):
    if o.name in ST["bodies"]:
        return ST["bodies"][o.name]
    me = o.data
    n = len(me.vertices)
    if "orig18" not in me.attributes:
        a = me.attributes.new("orig18", "INT", "POINT")
        a.data.foreach_set("value", np.arange(n, dtype=np.int32))
    if "hole18" not in me.attributes:
        me.attributes.new("hole18", "FLOAT", "POINT")
    md = o.modifiers.new("skin18_hole", "NODES")
    md.node_group = _hole_group()
    md.show_viewport = False            # (the hook's own evaluation sees the whole hand; the render deletes the hole)
    md.show_render = True
    # the skin: the body material's texture and its diffuseIntensity mix
    m = [s.material for s in o.material_slots if s.material and "fingernail" not in s.material.name.lower()][0]
    nt = m.node_tree
    img = nt.nodes["diffuseTexture"].image
    mix = nt.nodes["diffuseIntensity"]
    if img.name not in ST["img"]:
        w, h = img.size
        px = np.empty(w * h * 4, np.float32)
        img.pixels.foreach_get(px)
        px = px.reshape(h, w, 4)[:, :, :3]
        if img.colorspace_settings.name.lower().startswith("srgb"):
            px = _lin(px)
        ST["img"][img.name] = px
    body_mats = {i for i, s in enumerate(o.material_slots) if s.material and "fingernail" not in s.material.name.lower()}
    B = {"o": o, "n": n, "img": img.name, "mix": (mix.blend_type, float(mix.inputs["Fac"].default_value),
                                                   np.array(mix.inputs["Color1"].default_value[:3], float)),
         "bsdf": nt.nodes["Principled BSDF"], "body_mats": body_mats, "mat": m.name}
    ST["bodies"][o.name] = B
    return B


def _patch_material(A, name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    for i in A["bsdf"].inputs:
        if i.is_linked or not hasattr(i, "default_value") or i.name not in bs.inputs:
            continue
        try:
            bs.inputs[i.name].default_value = i.default_value
        except Exception:
            pass
    ca = nt.nodes.new("ShaderNodeVertexColor")
    ca.layer_name = "col18"
    nt.links.new(ca.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Alpha"].default_value = 1.0
    return m


def setup(g):
    G.update(g)
    sid = g["sid"]
    CFG.update(json.loads(json.dumps(g.get("cfg") or {})))      # (decisions 241: config end_skin's entry, copied)
    if CFG.get("pairs_by_variant"):                  # (v24: a montage shot's pairs per variant, from the run's --variant)
        _v = g.get("variant")
        CFG["pairs"] = CFG["pairs_by_variant"].get(str(_v), [])
        print("SKIN18 variant", _v, "pairs", CFG["pairs"], flush=True)
        if not CFG["pairs"]:
            CFG.clear(); print("SKIN18 nothing for", sid, "variant", _v, flush=True); return
    if not CFG:
        print("SKIN18 nothing for", sid, flush=True)
        return
    if CFG.get("res_pct"):                           # (v20: a draft at a fraction of the size)
        bpy.context.scene.render.resolution_percentage = int(CFG["res_pct"])
        print("SKIN18 res_pct", bpy.context.scene.render.resolution_percentage, bpy.context.scene.render.resolution_x, flush=True)
    for k_, v_ in (CFG.get("eevee") or {}).items():    # (v21)
        setattr(bpy.context.scene.eevee, k_, v_)
        print("SKIN18 eevee", k_, getattr(bpy.context.scene.eevee, k_), flush=True)
    fl = g["VFL"] if (CFG.get("floor") == "variant" and g["VFL"] is not None) else g["fl"]
    for lead, ls, fol, fs in CFG["pairs"]:
        A = _prep_body(g["fuse_body"](fl.dancers[lead].coll, ls)[1])
        B = _prep_body(g["fuse_body"](fl.dancers[fol].coll, fs)[1])
        me = bpy.data.meshes.new(f"skin18_{lead}{ls[0]}_{fol}{fs[0]}")
        ob = bpy.data.objects.new(me.name, me)
        if CFG.get("patch_shadow") is False:          # (v23)
            ob.visible_shadow = False
            print("SKIN18 patch_shadow off", ob.name, flush=True)
        bpy.context.scene.collection.objects.link(ob)
        ob.data.materials.append(_patch_material(A, me.name + "_mat"))
        ST["pairs"].append({"A": A, "B": B, "sA": ls, "sB": fs, "ob": ob, "name": me.name})
    g["log"]["skin18"] = {"cfg": CFG, "pairs": [[p["name"], p["A"]["o"].name, p["B"]["o"].name] for p in ST["pairs"]], "frames": {}}
    if CFG.get("light18"):                           # (v9: the soft light on the joined hands, linked to the bodies and the patch)
        L_ = CFG["light18"]
        hx = L_.get("color", "#ffd6b0")
        rgb = [int(hx[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        rgb = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
        ld = bpy.data.lights.new("light18_hands", "SPOT")
        ld.energy = float(L_["energy"]) if not isinstance(L_["energy"], list) else 0.0
        ld.color = rgb
        ld.spot_size = math.radians(float(L_.get("spot_deg", 50)))
        ld.spot_blend = float(L_.get("blend", 1.0))
        ld.shadow_soft_size = float(L_.get("radius_m", 0.12))
        lo_ = bpy.data.objects.new("light18_hands", ld)
        bpy.context.scene.collection.objects.link(lo_)
        rc = bpy.data.collections.new("light18_receivers")
        rec = []
        obs = []
        for P_ in ST["pairs"]:
            obs += [P_["A"]["o"], P_["B"]["o"], P_["ob"]]
        if L_.get("receivers", "bodies") == "dancers":
            flo = g["VFL"] if (CFG.get("floor") == "variant" and g["VFL"] is not None) else g["fl"]
            for pr in CFG["pairs"]:
                for n_ in (pr[0], pr[2]):
                    obs += [o_ for o_ in flo.dancers[n_].coll.all_objects if o_.type == "MESH"]
        for o_ in obs:
            if o_.name not in rc.objects:
                rc.objects.link(o_)
                rec.append(o_.name)
        if L_.get("receivers", "bodies") != "all":
            lo_.light_linking.receiver_collection = rc
        else:
            rec = ["all"]
        ST["light"] = lo_
        g["log"]["skin18"]["light18"] = {"cfg": L_, "receivers": rec, "frames": {}}
        print("SKIN18 light18", L_, "receivers", rec, flush=True)
    print("SKIN18 setup", sid, g["log"]["skin18"]["pairs"], flush=True)


def _k(f):
    return G["key18"](CFG["k_mm"], f) if CFG else 0.0


def key(f):
    return round(_k(f), 3)


def _hand(B, side, dg):
    """the posed hand (with the wrist): world vertices (m), triangles, the triangles' loops, body-material flags, orig indices, UVs"""
    o = B["o"]
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    n = len(me.vertices)
    co = np.empty(n * 3)
    me.vertices.foreach_get("co", co)
    M = np.array(o.matrix_world)
    co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    gi = {vg.index for vg in o.vertex_groups if vg.name.startswith(f"mixamorig:{side}Hand")}
    wt = np.array([sum(g_.weight for g_ in v.groups if g_.group in gi) for v in me.vertices])
    vn = np.empty(n * 3)
    me.vertices.foreach_get("normal", vn)
    vn = vn.reshape(-1, 3) @ M[:3, :3].T
    vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-12)
    orig = np.empty(n, np.int32)
    me.attributes["orig18"].data.foreach_get("value", orig)
    uv = np.empty(len(me.loops) * 2)
    me.uv_layers[0].data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    tri, tlp, tbody = [], [], []
    for p in me.polygons:
        vs = p.vertices
        if not any(wt[i] > 0.01 for i in vs):
            continue
        ls = list(p.loop_indices)
        for j in range(1, len(vs) - 1):
            tri.append((vs[0], vs[j], vs[j + 1]))
            tlp.append((ls[0], ls[j], ls[j + 1]))
            tbody.append(p.material_index in B["body_mats"])
    ev.to_mesh_clear()
    tri = np.array(tri)
    hv = np.zeros(n, bool)
    hv[tri.ravel()] = True
    return {"co": co, "tri": tri, "tlp": np.array(tlp), "tbody": np.array(tbody), "uv": uv, "orig": orig, "hv": hv, "wt": wt, "vn": vn}


def _phong(H, idx, loc):
    """the original's smooth normal at loc on triangle idx (its vertex normals, barycentric)"""
    T = H["tri"][idx]
    a, b, c = (H["co"][T[:, j]] for j in range(3))
    v0, v1, v2 = b - a, c - a, loc - a
    d00, d01, d11 = (v0 * v0).sum(1), (v0 * v1).sum(1), (v1 * v1).sum(1)
    d20, d21 = (v2 * v0).sum(1), (v2 * v1).sum(1)
    den = np.maximum(d00 * d11 - d01 * d01, 1e-24)
    wb = (d11 * d20 - d01 * d21) / den
    wc = (d00 * d21 - d01 * d20) / den
    n = (1 - wb - wc)[:, None] * H["vn"][T[:, 0]] + wb[:, None] * H["vn"][T[:, 1]] + wc[:, None] * H["vn"][T[:, 2]]
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def _phong_off(H, idx, loc):
    """(v18) the Phong-tessellated point minus loc, for loc on the original's triangle idx"""
    T = H["tri"][idx]
    a, b, c = (H["co"][T[:, j]] for j in range(3))
    v0, v1, v2 = b - a, c - a, loc - a
    d00, d01, d11 = (v0 * v0).sum(1), (v0 * v1).sum(1), (v1 * v1).sum(1)
    d20, d21 = (v2 * v0).sum(1), (v2 * v1).sum(1)
    den = np.maximum(d00 * d11 - d01 * d01, 1e-24)
    wb = np.clip((d11 * d20 - d01 * d21) / den, 0, 1)
    wc = np.clip((d00 * d21 - d01 * d20) / den, 0, 1)
    wa = np.clip(1 - wb - wc, 0, 1)
    out = np.zeros_like(loc)
    for w_, P_, j in ((wa, a, 0), (wb, b, 1), (wc, c, 2)):
        n_ = H["vn"][T[:, j]]
        out -= w_[:, None] * (((loc - P_) * n_).sum(1)[:, None] * n_)
    return out


def _bvh(H, body_only=False):
    T = H["tri"][H["tbody"]] if body_only else H["tri"]
    return BVHTree.FromPolygons([tuple(v) for v in H["co"]], [tuple(t) for t in T]), (np.nonzero(H["tbody"])[0] if body_only else np.arange(len(T)))


def _near(bvh, P, maxd=None, nrm=False):
    d = np.full(len(P), np.inf)
    loc = np.zeros((len(P), 3))
    idx = np.full(len(P), -1)
    N = np.zeros((len(P), 3)) if nrm else None
    for i, p in enumerate(P):
        r = bvh.find_nearest(p) if maxd is None else bvh.find_nearest(p, maxd)
        if r[0] is not None:
            loc[i] = r[0]
            idx[i] = r[2]
            d[i] = r[3]
            if nrm:
                N[i] = r[1]
    return (d, loc, idx, N) if nrm else (d, loc, idx)


def _wind(P, T):
    out = np.empty(len(P))
    A0, B0, C0 = (T[:, j].astype(np.float32)[None] for j in range(3))
    for s in range(0, len(P), 768):
        p = P[s:s + 768, None, :].astype(np.float32)
        a, b, c = A0 - p, B0 - p, C0 - p
        la, lb, lc = (np.sqrt((x * x).sum(2)) for x in (a, b, c))
        det = (a * np.cross(b, c)).sum(2)
        den = la * lb * lc + (a * b).sum(2) * lc + (b * c).sum(2) * la + (c * a).sum(2) * lb
        out[s:s + 768] = np.arctan2(det, den).sum(1) / (2 * np.pi)
    return out


def _pseudo(H):
    """face normals, angle-weighted vertex pseudo-normals and edge pseudo-normals of the hand's triangles"""
    if "pn" in H:
        return H["pn"]
    T = H["tri"]
    X = H["co"][T]
    nf = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])
    nf /= np.maximum(np.linalg.norm(nf, axis=1, keepdims=True), 1e-18)
    nv = np.zeros_like(H["co"])
    for j in range(3):
        e1 = X[:, (j + 1) % 3] - X[:, j]
        e2 = X[:, (j + 2) % 3] - X[:, j]
        cosang = (e1 * e2).sum(1) / np.maximum(np.linalg.norm(e1, axis=1) * np.linalg.norm(e2, axis=1), 1e-18)
        np.add.at(nv, T[:, j], nf * np.arccos(np.clip(cosang, -1, 1))[:, None])
    E = np.sort(np.stack([T[:, [1, 2]], T[:, [2, 0]], T[:, [0, 1]]], 1), axis=2)      # edge j is opposite corner j
    key = E[:, :, 0].astype(np.int64) * (len(H["co"]) + 1) + E[:, :, 1]
    uk, inv = np.unique(key.ravel(), return_inverse=True)
    ne = np.zeros((len(uk), 3))
    np.add.at(ne, inv, np.repeat(nf, 3, axis=0))
    H["pn"] = (nf, nv, ne, inv.reshape(-1, 3))
    return H["pn"]


def _sign_pn(H, P, loc, idx):
    nf, nv, ne, einv = _pseudo(H)
    T = H["tri"][idx]
    a, b, c = (H["co"][T[:, j]] for j in range(3))
    v0, v1, v2 = b - a, c - a, loc - a
    d00, d01, d11 = (v0 * v0).sum(1), (v0 * v1).sum(1), (v1 * v1).sum(1)
    d20, d21 = (v2 * v0).sum(1), (v2 * v1).sum(1)
    den = np.maximum(d00 * d11 - d01 * d01, 1e-24)
    wb = (d11 * d20 - d01 * d21) / den
    wc = (d00 * d21 - d01 * d20) / den
    W = np.stack([1 - wb - wc, wb, wc], 1)
    small = W < 1e-3
    ns = small.sum(1)
    N = nf[idx].copy()
    e_ = ns == 1                                     # on an edge: the one opposite the small corner
    if e_.any():
        j = np.argmax(small[e_], 1)
        N[e_] = ne[einv[idx[e_], j]]
    v_ = ns >= 2                                     # at a vertex: the corner with the large weight
    if v_.any():
        j = np.argmax(W[v_], 1)
        N[v_] = nv[T[v_, j]]
    return np.where(((P - loc) * N).sum(1) < 0, -1.0, 1.0)


def _signed(H, bvh, P, shape, h):
    d, loc, idx = _near(bvh, P)
    sg = _sign_pn(H, P, loc, idx)
    out = sg * d
    if CFG.get("sign") != "check":
        return out, int((d < 4.2 * h).sum())
    s1, nb = _signed_wind(H, bvh, P, shape, h)
    band = d < 4.2 * h
    dis = band & (np.sign(s1) != np.sign(out)) & (d > 1e-5)
    print(f"SKIN18 sign check: band {int(band.sum())}, the pseudo-normal and the winding number disagree at {int(dis.sum())} (min distance there "
          f"{round(float(d[dis].min() * 1000), 3) if dis.any() else None} mm, max {round(float(d[dis].max() * 1000), 3) if dis.any() else None} mm); "
          f"outside the band at {int((~band & (np.sign(s1) != np.sign(out))).sum())}", flush=True)
    return out, nb


def _signed_wind(H, bvh, P, shape, h):
    """signed distance (m) of grid points P (C-order over shape) to the hand: unsigned by BVH, the sign by winding numbers"""
    d, _, _ = _near(bvh, P)
    T = H["co"][H["tri"]]
    band = d < 4.2 * h                 # (a far voxel's coarse sample is at most 4.12 voxels away, at the grid's high faces)
    w = np.zeros(len(P))
    w[band] = _wind(P[band], T)
    I = np.indices(shape).reshape(3, -1).T
    cs = tuple((np.array(shape) - 1) // 4 + 1)
    Ic = np.indices(cs).reshape(3, -1).T * 4
    Ic = np.minimum(Ic, np.array(shape) - 1)
    Pc = P.reshape(*shape, 3)[Ic[:, 0], Ic[:, 1], Ic[:, 2]]
    wc = _wind(Pc, T).reshape(cs)
    far = ~band
    J = np.minimum(np.rint(I[far] / 4).astype(int), np.array(cs) - 1)
    w[far] = wc[J[:, 0], J[:, 1], J[:, 2]]
    inside = np.abs(w) > 0.5
    return np.where(inside, -d, d), int(band.sum())


def _trilin(Fg, X):
    """trilinear sample of grid Fg at fractional index coordinates X (n, 3)"""
    s = np.array(Fg.shape) - 1
    X = np.clip(X, 0, s - 1e-6)
    i = np.floor(X).astype(int)
    t = X - i
    out = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                wgt = (t[:, 0] if dx else 1 - t[:, 0]) * (t[:, 1] if dy else 1 - t[:, 1]) * (t[:, 2] if dz else 1 - t[:, 2])
                out = out + wgt * Fg[i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz]
    return out


def _colour(B, H, bvh_ids, P):
    bvh, ids = bvh_ids
    d, loc, idx = _near(bvh, P)
    tri = H["tri"][ids[idx]]
    lp = H["tlp"][ids[idx]]
    a, b, c = (H["co"][tri[:, j]] for j in range(3))
    v0, v1, v2 = b - a, c - a, loc - a
    d00, d01, d11 = (v0 * v0).sum(1), (v0 * v1).sum(1), (v1 * v1).sum(1)
    d20, d21 = (v2 * v0).sum(1), (v2 * v1).sum(1)
    den = np.maximum(d00 * d11 - d01 * d01, 1e-18)
    wb = (d11 * d20 - d01 * d21) / den
    wc = (d00 * d21 - d01 * d20) / den
    wa = 1 - wb - wc
    uv = wa[:, None] * H["uv"][lp[:, 0]] + wb[:, None] * H["uv"][lp[:, 1]] + wc[:, None] * H["uv"][lp[:, 2]]
    img = ST["img"][B["img"]]
    hgt, wid = img.shape[:2]
    x = np.clip(uv[:, 0] * wid - 0.5, 0, wid - 1.001)
    y = np.clip(uv[:, 1] * hgt - 0.5, 0, hgt - 1.001)
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    tx, ty = (x - x0)[:, None], (y - y0)[:, None]
    tex = (img[y0, x0] * (1 - tx) * (1 - ty) + img[y0, x0 + 1] * tx * (1 - ty) + img[y0 + 1, x0] * (1 - tx) * ty + img[y0 + 1, x0 + 1] * tx * ty)
    bt, fac, c1 = B["mix"]
    if bt == "MIX":
        col = (1 - fac) * c1 + fac * tex
    elif bt == "MULTIPLY":
        col = c1 * ((1 - fac) + fac * tex)
    else:
        col = tex
    return col


def _components(nv, faces):
    par = np.arange(nv)
    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    for f in faces:
        r0 = find(f[0])
        for v in f[1:]:
            r = find(v)
            if r != r0:
                par[r] = r0
    return np.array([find(v) for v in range(nv)])


def _build(P_, k, dg, holes, rep):
    t0 = time.time()
    cfg_h = float(CFG.get("voxel_mm", 1.0)) / 1000
    tol = float(CFG.get("tol_mm", 0.3)) / 1000
    ovl = float(CFG.get("overlap_mm", 8.0)) / 1000
    A, B = P_["A"], P_["B"]
    HA, HB = _hand(A, P_["sA"], dg), _hand(B, P_["sB"], dg)
    bA, bB = _bvh(HA), _bvh(HB)
    ob = P_["ob"]
    if k <= 0:
        ob.hide_render = True
        rep.update(k_mm=0, patch=None)
        return
    qb = min(max(0.6 * k, 0.0036), 0.009)
    qmax = max(qb, k - math.sqrt(4 * k * tol)) + ovl
    vA = np.nonzero(HA["hv"])[0]
    vB = np.nonzero(HB["hv"])[0]
    dAB, _, _ = _near(bB[0], HA["co"][vA], qmax + 0.004)
    dBA, _, _ = _near(bA[0], HB["co"][vB], qmax + 0.004)
    nearA, nearB = vA[np.isfinite(dAB)], vB[np.isfinite(dBA)]
    if len(nearA) == 0 or len(nearB) == 0:
        ob.hide_render = True
        rep.update(k_mm=round(k * 1000, 2), patch=None, why="the hands are more than qmax apart")
        return
    pts = np.vstack([HA["co"][nearA], HB["co"][nearB]])
    lo = pts.min(0) - 0.004 - 2 * cfg_h
    hi = pts.max(0) + 0.004 + 2 * cfg_h
    shape = tuple(int(x) for x in np.ceil((hi - lo) / cfg_h) + 1)
    I = np.indices(shape).reshape(3, -1).T
    P = lo + I * cfg_h
    t1 = time.time()
    sA, nbA = _signed(HA, bA[0], P, shape, cfg_h)
    sB, nbB = _signed(HB, bB[0], P, shape, cfg_h)
    t2 = time.time()
    hh = np.maximum(k - np.abs(sA - sB), 0) / k
    F = (np.minimum(sA, sB) - hh * hh * k / 4).reshape(shape)
    if CFG.get("slit_mm"):                           # (v14: slits between the two hands narrower than slit_mm filled)
        w_ = float(CFG["slit_mm"]) / 1000.0
        gA_ = np.stack(np.gradient(sA.reshape(shape), cfg_h), -1)
        gB_ = np.stack(np.gradient(sB.reshape(shape), cfg_h), -1)
        cs_ = np.sum(gA_ * gB_, -1) / np.maximum(np.linalg.norm(gA_, axis=-1) * np.linalg.norm(gB_, axis=-1), 1e-9)
        sA3, sB3 = sA.reshape(shape), sB.reshape(shape)
        sl_ = (cs_ < -0.5) & (sA3 < w_) & (sB3 < w_) & (sA3 > -0.002) & (sB3 > -0.002)
        Fs_ = np.where(sl_, sA3 + sB3 - w_, 1.0)
        nfill_ = int(((Fs_ < 0) & (F > 0)).sum())
        F = np.minimum(F, Fs_)
        rep["slit_filled_voxels"] = nfill_
    import openvdb
    g = openvdb.FloatGrid()
    g.background = 1.0
    g.copyFromArray((F * 1000).astype(np.float32), ijk=(0, 0, 0), tolerance=0.0)
    pv, tv, qv = g.convertToPolygons(isovalue=0.0, adaptivity=0.0)
    pv = np.asarray(pv, float)
    faces = [tuple(int(x) for x in f) for f in np.asarray(tv).reshape(-1, 3)] + [tuple(int(x) for x in f) for f in np.asarray(qv).reshape(-1, 4)]
    X = pv                                                   # (index space)
    V = lo + X * cfg_h
    t3 = time.time()
    dA_v, lA_v, iA_v, nA_v = _near(bA[0], V, nrm=True)
    dB_v, lB_v, iB_v, nB_v = _near(bB[0], V, nrm=True)
    q = dA_v - dB_v
    deficit = np.maximum(k - np.abs(q), 0) ** 2 / (4 * k)
    pre = np.minimum(dA_v, dB_v)                    # (v6: under tol, at the smooth minimum's own distance off the nearer hand)
    nearA = (dA_v <= dB_v)[:, None]
    tgt = np.where(nearA, lA_v, lB_v) + np.where(nearA, nA_v, nB_v) * deficit[:, None]
    snap = np.clip(2 - deficit / tol, 0, 1)[:, None]
    V = V + snap * (tgt - V)
    edge = (X < 2).any(1) | (X > np.array(shape) - 3).any(1)
    vin = (np.abs(q) < qmax) & ~edge
    keep = [f for f in faces if all(vin[i] for i in f)]
    dropped = []
    if keep:                                         # (v3: the specks and bubbles under 100 vertices left out)
        cmp0 = _components(len(V), keep)
        fr0 = np.array([cmp0[f[0]] for f in keep])
        lab, cnt = np.unique(cmp0[np.unique(np.array([i for f in keep for i in f]))], return_counts=True)
        small = set(lab[cnt < 100].tolist())
        dropped = sorted(cnt[cnt < 100].tolist(), reverse=True)
        keep = [f for f, c in zip(keep, fr0) if c not in small]
    if keep:                                         # (v8: pieces with no web left out)
        cmp1 = _components(len(V), keep)
        webv = deficit > tol
        has = set(cmp1[np.nonzero(webv)[0]].tolist())
        fr1 = np.array([cmp1[f[0]] for f in keep])
        nw = [int(c) for c in set(fr1.tolist()) if c not in has]
        dropped += [-int((cmp1 == c).sum()) for c in nw]          # (negative: a piece without web)
        keep = [f for f, c in zip(keep, fr1) if c in has]
    used = np.unique(np.array([i for f in keep for i in f], int)) if keep else np.zeros(0, int)
    remap = -np.ones(len(V), int)
    remap[used] = np.arange(len(used))
    pf = [tuple(int(remap[i]) for i in f) for f in keep]
    PV = V[used]
    pq, pdef, pdA, pdB = q[used], deficit[used], dA_v[used], dB_v[used]
    gA, gB, psnap = dA_v[used], dB_v[used], snap[used, 0]
    nA_u = _phong(HA, iA_v[used], lA_v[used])
    nB_u = _phong(HB, iB_v[used], lB_v[used])
    n_orig = np.where((gA <= gB)[:, None], nA_u, nB_u)
    ppre = pre[used]
    if CFG.get("lift_mm") and len(PV):               # (v14: the patch lifted off the nearer original surface)
        PV = PV + n_orig * (float(CFG["lift_mm"]) / 1000.0)
    if CFG.get("phong") and len(PV):                 # (v18: the snapped patch onto the originals' Phong surface)
        oA_ = _phong_off(HA, iA_v[used], lA_v[used])
        oB_ = _phong_off(HB, iB_v[used], lB_v[used])
        o_ = np.where((gA <= gB)[:, None], oA_, oB_)
        if CFG.get("phong_edge_mm"):                 # (v22: no step where the patch ends)
            ue_ = np.clip((qmax - np.abs(pq)) / (float(CFG["phong_edge_mm"]) / 1000.0), 0, 1)
            o_ = o_ * (ue_ * ue_ * ue_ * (ue_ * (6 * ue_ - 15) + 10))[:, None]
            rep["phong_edge"] = {"edge_mm": float(CFG["phong_edge_mm"]), "faded": int((ue_ < 1).sum()), "zero": int((ue_ <= 0).sum())}
        PV = PV + float(CFG["phong"]) * psnap[:, None] * o_
        rep["phong_mm"] = [round(float(np.percentile(np.linalg.norm(o_, axis=1), q_)) * 1000, 3) for q_ in (50, 95, 100)]
        if CFG.get("phong_floor_mm") is not None:    # (v21: never under the flat face it lies on)
            nearA_ = (gA <= gB)
            Hs_ = [(HA, iA_v[used], lA_v[used]), (HB, iB_v[used], lB_v[used])]
            nf_ = np.zeros_like(PV); lf_ = np.where(nearA_[:, None], lA_v[used], lB_v[used])
            for j_, (H_, i_, l_) in enumerate(Hs_):
                T_ = H_["tri"][i_]
                nn_ = np.cross(H_["co"][T_[:, 1]] - H_["co"][T_[:, 0]], H_["co"][T_[:, 2]] - H_["co"][T_[:, 0]])
                nn_ /= np.maximum(np.linalg.norm(nn_, axis=1, keepdims=True), 1e-15)
                sel_ = nearA_ if j_ == 0 else ~nearA_
                nf_[sel_] = nn_[sel_]
            nf_ *= np.where((nf_ * n_orig).sum(1) < 0, -1.0, 1.0)[:, None]
            h_ = ((PV - lf_) * nf_).sum(1); fl_ = float(CFG["phong_floor_mm"]) / 1000.0
            push_ = np.maximum(fl_ - h_, 0) * psnap
            PV = PV + push_[:, None] * nf_
            rep["phong_floor"] = {"floor_mm": float(CFG["phong_floor_mm"]), "pushed": int((push_ > 1e-6).sum()),
                                  "push_mm_p95_max": [round(float(np.percentile(push_[push_ > 1e-6], 95)) * 1000, 3) if (push_ > 1e-6).any() else 0.0,
                                                      round(float(push_.max()) * 1000, 3)], "under_before": int((h_ < 0).sum())}
    it = int(CFG.get("smooth_iter", 12))
    if it and len(pf):                               # (v8: Taubin smoothing of the web, pinned where the patch lies on a hand)
        E_ = np.array([(f[i], f[(i + 1) % len(f)]) for f in pf for i in range(len(f))])
        E_ = np.unique(np.sort(E_, 1), axis=0)
        deg = np.bincount(E_.ravel(), minlength=len(PV)).astype(float)
        wv = (1 - np.clip(2 - pdef / tol, 0, 1))[:, None]
        bnd = np.zeros(len(PV), bool)
        from collections import Counter as _C
        ec_ = _C(tuple(sorted((f[i], f[(i + 1) % len(f)]))) for f in pf for i in range(len(f)))
        for (a_, b_), c_ in ec_.items():
            if c_ == 1:
                bnd[a_] = bnd[b_] = True
        wv[bnd] = 0.0
        for _ in range(it):
            for lam in (0.5, -0.53):
                acc = np.zeros_like(PV)
                np.add.at(acc, E_[:, 0], PV[E_[:, 1]])
                np.add.at(acc, E_[:, 1], PV[E_[:, 0]])
                avg = acc / np.maximum(deg, 1)[:, None]
                PV = PV + lam * wv * (avg - PV)
    pdA, _, _ = _near(bA[0], PV)                     # (after the pull: the patch's own distances)
    pdB, _, _ = _near(bB[0], PV)
    # the face orientation against the field's gradient (outward = up the field)
    gx = np.gradient(F)
    Xu = X[used]
    grad = np.stack([_trilin(gx[j], Xu) for j in range(3)], 1)
    if pf:
        fz = np.array([f[:3] for f in pf])
        nrm = np.cross(PV[fz[:, 1]] - PV[fz[:, 0]], PV[fz[:, 2]] - PV[fz[:, 0]])
        flip = float((nrm * grad[fz[:, 0]]).sum(1).mean()) < 0
        if flip:
            pf = [tuple(reversed(f)) for f in pf]
    else:
        flip = False
    # colour: each hand's own skin from its nearest original point, blended by q over 2 qb (smootherstep)
    cA = _colour(A, HA, _bvh(HA, True), PV)
    cB = _colour(B, HB, _bvh(HB, True), PV)
    u = np.clip((pq + qb) / (2 * qb), 0, 1) if CFG.get("blend") == "q" else gA / np.maximum(gA + gB, 1e-9)
    w = u * u * u * (u * (6 * u - 15) + 10)
    col = (1 - w)[:, None] * cA + w[:, None] * cB
    me = ob.data
    me.clear_geometry()
    me.from_pydata(PV.tolist(), [], pf)
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    if len(PV):                                      # (v7: the original's normals on the hands, the field's in the web)
        n_f = grad / np.maximum(np.linalg.norm(grad, axis=1, keepdims=True), 1e-12)
        nn = psnap[:, None] * n_orig + (1 - psnap[:, None]) * n_f
        nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-12)
        me.normals_split_custom_set_from_vertices([tuple(x) for x in nn])
    for nm_ in ("col18", "w18"):
        if nm_ in me.attributes:
            me.attributes.remove(me.attributes[nm_])
    if CFG.get("debug_patch_rgb"):                    # (v13: the diagnostic flat colour)
        col = np.tile(np.array(CFG["debug_patch_rgb"], float), (len(col), 1))
    ca = me.color_attributes.new("col18", "FLOAT_COLOR", "POINT")
    ca.data.foreach_set("color", np.hstack([col, np.ones((len(col), 1))]).astype(np.float32).ravel())
    wa = me.attributes.new("w18", "FLOAT", "POINT")
    wa.data.foreach_set("value", w.astype(np.float32))
    ob.hide_render = len(pf) == 0
    # the holes: the original faces within qmax - overlap of the other hand (deleted at render)
    bP = BVHTree.FromPolygons([tuple(v) for v in PV], pf) if pf else None
    uncov = 0
    for H, Bd, bo, Ho in ((HA, A, bB[0], HB), (HB, B, bA[0], HA)):
        vs = np.nonzero(H["hv"])[0]
        dd, _, _ = _near(bo, H["co"][vs], qmax - ovl)
        cand = vs[np.isfinite(dd)]
        if len(cand) and bP is not None:
            dP, _, _ = _near(bP, H["co"][cand], 0.001)
            d_o, l_o, i_o = _near(bo, H["co"][cand])
            ins = _sign_pn(Ho, H["co"][cand], l_o, i_o) < 0
            ok = np.isfinite(dP) | ins
            uncov += int((~ok).sum())
            cand = cand[ok]
        elif bP is None:
            cand = cand[:0]
        holes.setdefault(Bd["o"].name, set()).update(H["orig"][cand].tolist())
    t4 = time.time()
    # checks
    comp = _components(len(PV), pf) if pf else np.zeros(0, int)
    pieces = sorted(np.unique(comp, return_counts=True)[1].tolist(), reverse=True) if len(comp) else []
    web = pdef > tol
    web_pieces = sorted(set(comp[web].tolist())) if web.any() else []
    from collections import Counter
    ec = Counter(tuple(sorted((f[i], f[(i + 1) % len(f)]))) for f in pf for i in range(len(f)))
    bedges = [e for e, c in ec.items() if c == 1]
    adj = {}
    for a_, b_ in bedges:
        adj.setdefault(a_, []).append(b_)
        adj.setdefault(b_, []).append(a_)
    seen, loops = set(), []
    for v0 in adj:
        if v0 in seen:
            continue
        stack, lp = [v0], []
        while stack:
            v = stack.pop()
            if v in seen:
                continue
            seen.add(v)
            lp.append(v)
            stack.extend(adj[v])
        loops.append(lp)
    loop_rep = [{"verts": len(lp), "mean_q_over_qmax": round(float(np.abs(pq[lp]).mean() / qmax), 2)} for lp in loops]
    holes_in = [lr for lr in loop_rep if lr["mean_q_over_qmax"] < 0.7]
    lap = gx[0] * 0
    for j in range(3):
        lap = lap + np.gradient(np.gradient(F, axis=j), axis=j)
    lap = lap / cfg_h ** 2                    # (the field in m, the steps in voxels: 1/m)
    Lv = _trilin(lap, Xu) / 1000.0            # (1/mm: the Laplacian of a distance field is twice the mean curvature)
    conc = web & (Lv < -1.0)
    off = pdef < tol
    offd = np.minimum(pdA, pdB)[off] * 1000
    offpre = ppre[off] * 1000
    ref = None
    try:
        rl = G["fl"].dancers[CFG["pairs"][0][0]].rig if CFG.get("floor") != "variant" else G["VFL"].dancers[CFG["pairs"][0][0]].rig
        ref = np.array(rl.matrix_world @ rl.pose.bones[f"mixamorig:{P_['sA']}HandMiddle1"].head)
    except Exception:
        ref = PV.mean(0) if len(PV) else np.zeros(3)
    piece_at = []
    if len(comp):
        for lab_ in np.unique(comp):
            m_ = comp == lab_
            c_ = PV[m_].mean(0)
            nb = []
            for (nm_, sd_) in ((CFG["pairs"][0][0], P_["sA"]), (CFG["pairs"][0][2], P_["sB"])):
                try:
                    flo = G["VFL"] if CFG.get("floor") == "variant" else G["fl"]
                    rg = flo.dancers[nm_].rig
                    bb = min(((float(np.linalg.norm(np.array(rg.matrix_world @ pb.head) - c_)), pb.name.replace("mixamorig:", "")) for pb in rg.pose.bones if "Hand" in pb.name))
                    nb.append([nm_, bb[1], round(bb[0] * 100, 1)])
                except Exception as e_:
                    nb.append([nm_, repr(e_)[:40]])
            piece_at.append({"verts": int(m_.sum()), "web_verts": int((m_ & web).sum()), "at_cm": np.round((c_ - ref) * 100, 1).tolist(), "nearest_bones_cm": nb})
        piece_at.sort(key=lambda x: -x["verts"])
    conc_at = np.round((PV[conc] - ref) * 100, 1).tolist()[:12]
    rep.update({"k_mm": round(k * 1000, 2), "qb_mm": round(qb * 1000, 2), "qmax_mm": round(qmax * 1000, 2), "voxel_mm": cfg_h * 1000,
                "grid": list(shape), "band_voxels": [nbA, nbB], "patch_verts": len(PV), "patch_faces": len(pf), "flipped": bool(flip),
                "pieces": pieces[:8], "piece_at": piece_at[:6], "concave_at_cm": conc_at, "dropped_pieces": dropped[:20], "web_verts": int(web.sum()), "web_pieces": len(web_pieces), "web_max_mm": round(float(pdef.max() * 1000), 2) if len(pdef) else 0,
                "boundary_loops": loop_rep[:12], "holes_inside": holes_in, "concave_under_4mm_web_verts": int(conc.sum()),
                "concave_min_lap_per_mm": round(float(Lv[web].min()), 3) if web.any() else None,
                "off_web_mm": {"n": int(off.sum()), "max": round(float(offd.max()), 3) if off.any() else None,
                               "p95": round(float(np.percentile(offd, 95)), 3) if off.any() else None,
                               "before_pull_max": round(float(offpre.max()), 3) if off.any() else None,
                               "under_0.05_deficit_max": round(float(np.minimum(pdA, pdB)[pdef < 0.00005].max() * 1000), 3) if (pdef < 0.00005).any() else None},
                "hole_candidates_kept_uncovered": uncov,
                "hole_verts": {k_: len(v_) for k_, v_ in holes.items()},
                "s": {"hands": round(t1 - t0, 1), "sdf": round(t2 - t1, 1), "mesh": round(t3 - t2, 1), "colour_holes": round(t4 - t3, 1), "checks": round(time.time() - t4, 1)}})


def _sliver18():
    """(v19) S9.8's sliver placed again, once"""
    Sv = CFG.get("sliver18"); L = bpy.data.objects.get("m5a_sliver")
    if not Sv or L is None or ST.get("sliver18"):
        return
    from mathutils import Vector
    fw = L.matrix_world.to_3x3() @ Vector((0, 0, -1))
    hands = L.location + fw * math.sqrt(1.2 ** 2 + 0.7 ** 2 + 0.35 ** 2)
    cp = bpy.context.scene.camera.matrix_world.translation.copy()
    d_ = cp - hands; d_.z = 0.0; d_.normalize(); side = Vector((-d_.y, d_.x, 0.0))
    dd, up, lat = Sv["from_camera"]
    old = [round(x, 3) for x in L.location]
    L.location = hands + d_ * dd + Vector((0, 0, up)) + side * lat
    L.rotation_euler = (hands - L.location).to_track_quat("-Z", "Y").to_euler()
    L.data.shadow_soft_size = float(Sv.get("radius_m", L.data.shadow_soft_size))
    L.data.energy = float(Sv.get("energy", L.data.energy))
    ST["sliver18"] = {"hands": [round(x, 3) for x in hands], "was": old, "now": [round(x, 3) for x in L.location],
                      "radius_m": L.data.shadow_soft_size, "energy": L.data.energy}
    print("SKIN18 sliver18", json.dumps(ST["sliver18"]), flush=True)


def frame(f, t):
    if not CFG:
        return None
    _sliver18()
    k = _k(f) / 1000.0
    dg = bpy.context.evaluated_depsgraph_get()
    flo_ = G["VFL"] if (CFG.get("floor") == "variant" and G["VFL"] is not None) else G["fl"]
    sig = [round(k * 1e6)]                           # (v11: the pose and k this frame's patch is made from)
    for pr in CFG["pairs"]:
        for n_ in (pr[0], pr[2]):
            rg = flo_.dancers[n_].rig
            sig.append(np.round(np.array([list(rg.matrix_world @ b_.matrix) for b_ in rg.pose.bones], float) * 1e6).astype(np.int64).tobytes())
    if ST.get("sig") == sig:
        reps = [{"pair": P_["name"], "reused_from": ST["sig_f"]} for P_ in ST["pairs"]]
        print("SKIN18", f, json.dumps(reps), flush=True)
    else:
        holes = {}
        reps = []
        for P_ in ST["pairs"]:
            rep = {"pair": P_["name"]}
            _build(P_, k, dg, holes, rep)
            reps.append(rep)
            print("SKIN18", f, json.dumps(rep), flush=True)
        for nm, B in ST["bodies"].items():
            hv = np.zeros(B["n"], np.float32)
            if nm in holes:
                hv[list(holes[nm])] = 1.0
            B["o"].data.attributes["hole18"].data.foreach_set("value", hv)
            B["o"].data.update()
        ST["sig"], ST["sig_f"] = sig, f
    if ST.get("light"):                              # (v9: the light follows the hands, from the camera's side)
        L_ = CFG["light18"]
        flo = G["VFL"] if (CFG.get("floor") == "variant" and G["VFL"] is not None) else G["fl"]
        cs = []
        for i_ in L_.get("focus_pairs", [0]):
            ld_, ls_, fo_, fs_ = CFG["pairs"][i_]
            cs += [flo.dancers[n_].rig.matrix_world @ flo.dancers[n_].rig.pose.bones[f"mixamorig:{s_}HandMiddle1"].head for n_, s_ in ((ld_, ls_), (fo_, fs_))]
        c = sum(cs, mathutils.Vector()) / len(cs)
        cam = G["camo"].matrix_world.translation
        up = math.radians(float(L_.get("up_deg", 50)))
        if L_.get("aim_at") == "head":               # (v17: aim at his head)
            rl_ = flo.dancers[CFG["pairs"][0][0]].rig
            hb_ = rl_.pose.bones["mixamorig:Head"]
            c = rl_.matrix_world @ ((hb_.head + hb_.tail) / 2)
        if L_.get("aim_at") == "hands_head":         # (v15: aim between the hands and his head)
            rl_ = flo.dancers[CFG["pairs"][0][0]].rig
            c = (c + rl_.matrix_world @ rl_.pose.bones["mixamorig:Head"].head) / 2
        if L_.get("anchor") == "camera":              # (v15: the light rides with the camera)
            Mc = G["camo"].matrix_world
            pos = cam + Mc.to_3x3() @ mathutils.Vector((float(L_.get("offset_side_m", 0.0)), float(L_.get("offset_up_m", 0.3)), 0.0))
        elif L_.get("aim") == "camera_line":            # (v12: up_deg above the hands-to-camera line)
            d0 = (cam - c).normalized()
            ax = d0.cross(mathutils.Vector((0, 0, 1)))
            ax = ax.normalized() if ax.length > 1e-6 else mathutils.Vector((1, 0, 0))
            dl = mathutils.Matrix.Rotation(-up, 3, ax) @ d0
            if dl.z < d0.z:
                dl = mathutils.Matrix.Rotation(up, 3, ax) @ d0
            pos = c + dl.normalized() * float(L_.get("dist_m", 0.6))
            if L_.get("offset_side_m"):
                pos = pos + G["camo"].matrix_world.to_3x3() @ mathutils.Vector((float(L_["offset_side_m"]), 0.0, 0.0))
        else:
            dh = cam - c
            dh.z = 0.0
            dh.normalize()
            pos = c + (dh * math.cos(up) + mathutils.Vector((0, 0, 1)) * math.sin(up)) * float(L_.get("dist_m", 0.6))
        en = L_["energy"]
        ST["light"].data.energy = float(G["key18"](en, f) if isinstance(en, list) else en)
        ST["light"].location = pos
        ST["light"].rotation_euler = (c - pos).to_track_quat("-Z", "Y").to_euler()
        G["log"]["skin18"]["light18"]["frames"][str(f)] = {"hands": [round(v, 3) for v in c], "light": [round(v, 3) for v in pos], "W": round(ST["light"].data.energy, 3)}
    bpy.context.view_layer.update()
    G["log"]["skin18"]["frames"][str(f)] = reps
    return None


def done():
    """(v12) the exposure ladder: the last render saved again at each SKIN18 "expo_save" offset"""
    if not CFG or not CFG.get("expo_save"):
        return
    sc = bpy.context.scene
    p0 = bpy.path.abspath(sc.render.filepath)
    e0 = sc.view_settings.exposure
    img = bpy.data.images["Render Result"]
    for ev in CFG["expo_save"]:
        sc.view_settings.exposure = e0 + float(ev)
        q = p0[:-4] + f"_ev{float(ev):+.2f}.png"
        img.save_render(q, scene=sc)
        print("SKIN18 expo_save", round(e0, 3), ev, q, flush=True)
    sc.view_settings.exposure = e0
