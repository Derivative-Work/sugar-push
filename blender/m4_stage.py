"""M4 staged artifacts (decisions 37, from human interventions 22): the brief's 2026 peak artifacts designed in
Blender, for route (b) to make photographic. Built on blender/m4_shots.py's shot (the hall, the accepted dance, the
shot camera); the joints don't move (the solve and its check are m4_shots.setup's; everything here is skin and set).

- clones (`--clones`): every dancer but the Follow wears one couple's look from the people kit
  (config/m4_look.json staged.lead_donor / follow_donor): the donor's meshes (body, clothes, hair, eyes, brows, shoes)
  are copied onto each dancer's own rig, their rest shape carried from the donor's skeleton to the dancer's by linear
  blend skinning with each bone's length matched (T_b = rest_c(b) · scale_y(len_c/len_d) · rest_d(b)^-1), so the pose,
  the joints and the choreography are the dancer's own. With staged.follow_face "lead", the cloned follows' faces
  are the lead donor's (the head region of the lead's body blended in by the head bone's weight, his brows, lashes
  and eyes), so the whole class wears one face.
- fused hands (`--hands`): per couple, a metaball over both joined hands' 21 joints each, at the frames the hands
  are joined (hand centres under 9 cm apart, smoothed), skin-coloured, growing in over the first part of the window
  (staged.hands.grow): one smooth, continuous shape at the connection. Hers too.
- warping floor (`--floor`): the dance floor's top as a fine grid with the floor's own (world-coordinate) material,
  displaced only downward (up to staged.floor.depth_m), concentric ripples spreading slowly from a moving centre, the
  amplitude ramped in over the window; so no foot sinks through it.
Passes as m4_shots (depth, mask, final; skin, the skin check's ID render, part G) into renders/m4/staged/<shot>/.
- cast (`--cast config/m5_cast.json`, M5): the class recast, each named dancer in a donor's look by the same transfer
  (stage_cast), before any staging.
Usage: blender -b --factory-startup --python blender/m4_stage.py -- --shot S8.4 [--what depth,mask,final]
       [--frames a-b] [--dry] [--save] [--settings-only] [--no-clones] [--no-hands] [--no-floor] [--follow-face own]
       [--cast config/m5_cast.json]
"""
import argparse
import json
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import dance_body as DB  # noqa: E402
import m4_shots as MS  # noqa: E402

ROOT = HERE.parent
CFG = MS.CFG
ST = CFG["staged"]
HEAD_BONES = ("head",)
TINTS = {}


def bone_names(rig):
    return [b.name for b in rig.data.bones]


def find_bone(rig, key):
    for b in rig.data.bones:
        if b.name.lower() == key:
            return b.name
    return next(b.name for b in rig.data.bones if key in b.name.lower())


def weights(obj, names):
    """Per-vertex bone weights (n x len(names)), normalised; vertices with none get the root's."""
    idx = {g.index: names.index(g.name) for g in obj.vertex_groups if g.name in names}
    W = np.zeros((len(obj.data.vertices), len(names)))
    for v in obj.data.vertices:
        for ge in v.groups:
            j = idx.get(ge.group)
            if j is not None:
                W[v.index, j] += ge.weight
    s = W.sum(1)
    W[s == 0, 0] = 1.0
    return W / W.sum(1, keepdims=True)


def bone_maps(rig_d, rig_c, names):
    """Per bone, the 4x4 taking the donor's rest (armature space) to the clone's, the bone's length matched."""
    T = []
    for n in names:
        bd, bc = rig_d.data.bones[n], rig_c.data.bones[n]
        s = bc.length / max(bd.length, 1e-6)
        S = Matrix.Diagonal((1.0, s, 1.0, 1.0))
        T.append(np.array(bc.matrix_local @ S @ bd.matrix_local.inverted()))
    return np.array(T)


def key_co(kb):
    a = np.empty(len(kb.data) * 3)
    kb.data.foreach_get("co", a)
    return a.reshape(-1, 3)


def rest_coords(obj, rig):
    """The mesh's rest vertices in its armature's space, with its shape keys mixed in as they evaluate (the library's
    bodies carry keys: their vertex positions alone are not what renders)."""
    n = len(obj.data.vertices)
    co = np.empty(n * 3)
    obj.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    sk = obj.data.shape_keys
    if sk and sk.key_blocks:
        basis = sk.reference_key
        co = key_co(basis).copy()
        if sk.use_relative:
            for kb in sk.key_blocks:
                if kb == basis or kb.mute or kb.value == 0.0:
                    continue
                co += kb.value * (key_co(kb) - key_co(kb.relative_key))
    M = np.array(rig.matrix_world.inverted() @ obj.matrix_world)
    return co @ M[:3, :3].T + M[:3, 3]


def lbs(co, W, T):
    """Linear blend skinning of rest points co (n x 3) by weights W through per-bone maps T."""
    h = np.concatenate([co, np.ones((len(co), 1))], 1)
    out = np.zeros((len(co), 3))
    for j in range(T.shape[0]):
        w = W[:, j]
        if not w.any():
            continue
        out += w[:, None] * (h @ T[j].T)[:, :3]
    return out


def copy_modifiers(src, dst, rig):
    for md in src.modifiers:
        new = dst.modifiers.new(md.name, md.type)
        for p in md.bl_rna.properties:
            if p.is_readonly or p.identifier in ("name", "type", "object"):
                continue
            try:
                setattr(new, p.identifier, getattr(md, p.identifier))
            except Exception:
                pass
        if md.type == "ARMATURE":
            new.object = rig


def place_mesh(src, co_arm, rig_c, coll, name):
    """A local copy of src's mesh with rest vertices co_arm (clone armature space), parented to rig_c."""
    me = src.data.copy()
    me.name = name
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    if me.shape_keys:
        ob.shape_key_clear()            # the keys are mixed into co_arm already (rest_coords)
    me.vertices.foreach_set("co", co_arm.reshape(-1).astype(np.float64))
    me.update()
    for g in src.vertex_groups:
        ob.vertex_groups.new(name=g.name)
    # vertex groups: copy weights
    gi = {g.index: g.name for g in src.vertex_groups}
    for v in src.data.vertices:
        for ge in v.groups:
            ob.vertex_groups[gi[ge.group]].add([v.index], ge.weight, "REPLACE")
    ob.parent = rig_c
    ob.matrix_parent_inverse = rig_c.matrix_world.inverted()
    ob.matrix_world = rig_c.matrix_world.copy()
    copy_modifiers(src, ob, rig_c)
    return ob


def donor_parts(coll):
    rig = next(o for o in coll.objects if o.type == "ARMATURE")
    meshes = [o for o in coll.objects if o.type == "MESH"]
    body = max(meshes, key=lambda o: len(o.data.vertices) if o.data.vertices else 0)
    return rig, meshes, body


def is_face_part(o):
    n = o.name.lower()
    return any(k in n for k in ("eyebrow", "eyelash", "low-poly"))


def tinted(mat, hue_shift):
    """A copy of a clothing material with its base colour's hue turned by hue_shift (a Hue/Saturation node between
    the colour and the BSDF), so the cloned follows can't be taken for the Follow (navy and denim)."""
    m = mat.copy()
    m.name = mat.name + "_m4tint"
    if not m.use_nodes:
        return m
    nt = m.node_tree
    b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b is None:
        return m
    inp = b.inputs["Base Color"]
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Hue"].default_value = (0.5 + hue_shift) % 1.0
    hsv.inputs["Saturation"].default_value = 1.15
    if inp.is_linked:
        src = inp.links[0].from_socket
        nt.links.remove(inp.links[0])
        nt.links.new(src, hsv.inputs["Color"])
    else:
        hsv.inputs["Color"].default_value = inp.default_value
    nt.links.new(hsv.outputs["Color"], inp)
    return m


def is_clothes(o):
    n = o.name.lower()
    return "suit" in n or "casual" in n


def stage_clones(st, follow_face="lead"):
    """Every dancer but the Follow (and the hidden) wears the donors' look on its own rig."""
    lib = DB.link_people([ST["lead_donor"], ST["follow_donor"]])
    Ld = donor_parts(lib[ST["lead_donor"]])
    Fd = donor_parts(lib[ST["follow_donor"]])
    names = bone_names(Ld[0])
    head = find_bone(Ld[0], "head")
    fl = st["info"]["floor"]
    fol_name = st["S"]["couple"][0]
    t0 = time.time()
    done = []
    WL = {o.name: weights(o, names) for o in Ld[1]}
    WF = {o.name: weights(o, names) for o in Fd[1]}
    for name, d in fl.dancers.items():
        if name == fol_name or name in st["hidden"]:
            continue
        role = d.track.role
        rig_c = d.rig
        for o in list(d.coll.objects):
            if o.type == "MESH":
                o.hide_render = True
                o.hide_viewport = True
        if role == "follow":
            rig_d, meshes, body = Fd
            W = WF
        else:
            rig_d, meshes, body = Ld
            W = WL
        T = bone_maps(rig_d, rig_c, names)
        for o in meshes:
            if role == "follow" and follow_face == "lead" and is_face_part(o):
                continue                    # the lead's brows, lashes and eyes instead, below
            co = lbs(rest_coords(o, rig_d), W[o.name], T)
            if role == "follow" and follow_face == "lead" and o == body:
                # the head region from the lead donor's body (same topology), blended by the head bone's weight
                TL = bone_maps(Ld[0], rig_c, names)
                co_l = lbs(rest_coords(Ld[2], Ld[0]), WL[Ld[2].name], TL)
                wh = W[o.name][:, names.index(head)]
                h = np.clip((wh - 0.35) / 0.5, 0.0, 1.0)[:, None]
                co = (1 - h) * co + h * co_l
            ob = place_mesh(o, co, rig_c, d.coll, f"clone_{name}_{o.name}")
            if role == "follow" and ST.get("follow_tint") is not None and is_clothes(o):
                tint = TINTS.setdefault(o.name, [tinted(m, ST["follow_tint"]) if m else None for m in o.data.materials])
                for i, m in enumerate(tint):
                    ob.data.materials[i] = m
        if role == "follow" and follow_face == "lead":
            TL = bone_maps(Ld[0], rig_c, names)
            for o in Ld[1]:
                if is_face_part(o):
                    co = lbs(rest_coords(o, Ld[0]), WL[o.name], TL)
                    place_mesh(o, co, rig_c, d.coll, f"clone_{name}_{o.name}")
        done.append(name)
    print(f"M4STAGE clones: {len(done)} dancers in {time.time() - t0:.1f} s: {done}", flush=True)
    return done


def asset_key(o):
    """A library or MPFB mesh's asset name (its object name after "Human.", up to the next dot): body, a garment, shoes,
    hair."""
    return o.name.split("Human.", 1)[-1].split(".")[0]


def stage_cast(fl, cast, hidden=()):
    """M5 casting (config/m5_cast.json, decisions 68-69): each class dancer with a donor in cast["dancers"] wears the
    donor's look (a library figure, or from 48 up one of M5's new people in cast["library_m5"]) (body with face and skin, hair, eyes, brows, lashes, clothes, shoes) on its own rig, by the clones'
    transfer: the donor's rest shape carried to the dancer's skeleton with each bone's length matched, so the pose,
    the joints and the dance stay the dancer's own. The dancer's own meshes are hidden. Returns {dancer: [donor,
    bones, the worst bone's length ratio]}."""
    rows = {k: v for k, v in cast["dancers"].items() if v.get("donor") is not None}
    if not rows:
        return {}
    figs = sorted({v["donor"] for v in rows.values()})
    lib = DB.link_people([f for f in figs if f < 48]) if any(f < 48 for f in figs) else {}
    new = [f for f in figs if f >= 48]          # M5's new people (blender/m5_people.py), in their own library file
    if new:
        want = {f"fig_{p:02d}_stand" for p in new}
        with bpy.data.libraries.load(str(ROOT / cast["library_m5"]), link=True) as (src, dst):
            dst.collections = [c for c in src.collections if c in want]
        for c in dst.collections:
            lib[int(c.name.split("_")[1])] = c
        if set(new) - set(lib):
            raise RuntimeError(f"new people {sorted(set(new) - set(lib))} aren't in {cast['library_m5']}")
    t0 = time.time()
    done = {}
    for name, row in rows.items():
        d = fl.dancers.get(name)
        if d is None or name in hidden:
            continue
        rig_d, meshes, body = donor_parts(lib[row["donor"]])
        names = bone_names(rig_d)
        miss = [n for n in names if n not in d.rig.data.bones]
        if miss:
            raise RuntimeError(f"{name}: the donor's bones {miss[:5]} aren't on the dancer's rig")
        own = {}
        for o in list(d.coll.objects):
            if o.type == "MESH":
                own.setdefault(asset_key(o), o)
                o.hide_render = True
                o.hide_viewport = True
        T = bone_maps(rig_d, d.rig, names)
        ratios = [d.rig.data.bones[n].length / max(rig_d.data.bones[n].length, 1e-6) for n in names]
        kept = []
        for o in meshes:
            co = lbs(rest_coords(o, rig_d), weights(o, names), T)
            ob = place_mesh(o, co, d.rig, d.coll, f"cast_{name}_{o.name}")
            # the class keeps its look (decisions 69): a garment the dancer already wears (the same MakeHuman asset)
            # takes the dancer's own materials, its colours exactly
            src = own.get(asset_key(o))
            if cast.get("rules", {}).get("keep_outfit") and src is not None and (is_clothes(o) or "shoes" in o.name.lower()) \
                    and len(src.data.materials) == len(ob.data.materials):
                for i, m in enumerate(src.data.materials):
                    ob.data.materials[i] = m
                kept.append(asset_key(o))
        worst = max(ratios, key=lambda r: abs(r - 1))
        done[name] = [row["donor"], len(names), round(worst, 3)] + ([sorted(kept)] if kept else [])
    print(f"M4STAGE cast: {len(done)} dancers in {time.time() - t0:.1f} s: {done}", flush=True)
    return done


# ---------------------------------------------------------------- fused hands

def skin_material():
    """A plain skin-toned material for the fused shapes (the library's skin is UV-textured, and a metaball has no UVs:
    it rendered invisible). Colour from config staged.hands.skin (sRGB)."""
    m = bpy.data.materials.new("m4_fused_skin")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    r, g, bl = (int(ST["hands"]["skin"][i:i + 2], 16) / 255 for i in (1, 3, 5))
    lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    b.inputs["Base Color"].default_value = (lin(r), lin(g), lin(bl), 1.0)
    b.inputs["Roughness"].default_value = 0.45
    for k in ("Subsurface Weight", "Subsurface"):
        if k in b.inputs:
            b.inputs[k].default_value = 0.15
    return m


def stage_hands(st):
    """Per couple, a metaball over both joined hands' joints, keyed per frame, growing in over the window."""
    H = ST["hands"]
    J, jf = st["J"], st["jf"]
    a, b = st["S"]["window"]
    frames = list(range(a, b + 1))
    fl = st["info"]["floor"]
    names = [str(n) for n in J["names"]]
    sc = bpy.context.scene
    mat = skin_material()
    coll = bpy.data.collections.new("m4_fused_hands")
    sc.collection.children.link(coll)
    LH, RH = slice(24, 45), slice(45, 66)
    made = []
    for lead in [n for n in names if n.startswith("lead") or n == "instructor"]:
        if lead in st["hidden"]:
            continue
        # the follow whose hands are nearest this lead's, over the window
        best = None
        for fol in [n for n in names if n.startswith("follow")]:
            if fol in st["hidden"]:
                continue
            dmin = min(np.linalg.norm(J[f"kp_{lead}"][jf.index(f)][hs].mean(0) - J[f"kp_{fol}"][jf.index(f)][hf].mean(0))
                       for f in frames[::8] for hs in (LH, RH) for hf in (LH, RH))
            if best is None or dmin < best[0]:
                best = (dmin, fol)
        if best is None or best[0] > 0.15:
            continue
        fol = best[1]
        for hs_name, hs in (("L", LH), ("R", RH)):
            for hf_name, hf in (("L", LH), ("R", RH)):
                P = np.array([J[f"kp_{lead}"][jf.index(f)][hs] for f in frames])   # n x 21 x 3
                Q = np.array([J[f"kp_{fol}"][jf.index(f)][hf] for f in frames])
                dist = np.linalg.norm(P.mean(1) - Q.mean(1), axis=1)
                joined = (dist < H["joined_m"]).astype(float)
                if joined.sum() < 3:
                    continue
                k = max(1, int(H["smooth_frames"]))
                joined = np.convolve(np.pad(joined, k, mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), "valid")
                grow = np.clip((np.arange(len(frames)) / max(1, len(frames) - 1)) / H["grow"], 0, 1)
                grow = grow * grow * (3 - 2 * grow)
                amp = joined * grow
                nm = f"fuse_{lead}_{hs_name}{hf_name}"
                mb = bpy.data.metaballs.new(nm)
                mb.resolution = H["resolution"]
                mb.render_resolution = H["resolution"]
                mb.threshold = 0.6
                mb.materials.append(mat)
                ob = bpy.data.objects.new(nm, mb)
                coll.objects.link(ob)
                # five large elements, not one per joint (42 joint balls read as clawed fingers): each hand's palm
                # (wrist and the finger roots) and fingers (the middle joints), and a bridge between the palms
                PALM, MID = [0, 5, 9, 13, 17], [6, 10, 14, 18]
                spec = [(lambda i: P[i][PALM].mean(0), H["palm_r"]), (lambda i: P[i][MID].mean(0), H["finger_r"]),
                        (lambda i: Q[i][PALM].mean(0), H["palm_r"]), (lambda i: Q[i][MID].mean(0), H["finger_r"]),
                        (lambda i: 0.5 * (P[i][PALM].mean(0) + Q[i][PALM].mean(0)), H["bridge_r"])]
                els = []
                for _ in spec:
                    e = mb.elements.new()
                    e.type = "BALL"
                    e.stiffness = 2.0
                    els.append(e)
                for i, f in enumerate(frames):
                    for e, (pos, r) in zip(els, spec):
                        e.co = pos(i).tolist()
                        e.radius = float(r * amp[i]) + 1e-4
                        e.keyframe_insert("co", frame=f)
                        e.keyframe_insert("radius", frame=f)
                made.append((nm, fol, round(float(dist.min()), 3), int((joined > 0.5).sum())))
    print(f"M4STAGE fused hands: {made}", flush=True)
    return made


# ---------------------------------------------------------------- fused hands, v3: the hands' own meshes

def body_mesh(coll):
    """A dancer's rendered body mesh: the largest visible mesh in its collection (the clone's copy, or the Follow's)."""
    ms = [o for o in coll.objects if o.type == "MESH" and not o.hide_render]
    return max(ms, key=lambda o: len(o.data.vertices))


def fuse_group(mat):
    """Geometry nodes: both dancers' evaluated bodies, the skin within `Select` m of `Center` (the joined hands'
    contact), as points of radius `Point`, a volume, one mesh (voxel `Voxel`), smoothed, in the skin material. The two
    hands keep their own shape and size (inflated by about Point); where they touch the volumes join."""
    ng = bpy.data.node_groups.new("m4_fuse_hands", "GeometryNodeTree")
    it = ng.interface
    it.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    for nm, t in (("Body A", "NodeSocketObject"), ("Body B", "NodeSocketObject"), ("Center", "NodeSocketVector"),
                  ("Select", "NodeSocketFloat"), ("Point", "NodeSocketFloat"), ("Voxel", "NodeSocketFloat"),
                  ("Bridge", "NodeSocketFloat")):
        it.new_socket(nm, in_out="INPUT", socket_type=t)
    it.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes, ng.links
    gi, go = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    join = N.new("GeometryNodeJoinGeometry")
    for key in ("Body A", "Body B"):
        oi = N.new("GeometryNodeObjectInfo")
        oi.transform_space = "RELATIVE"
        L.new(gi.outputs[key], oi.inputs["Object"])
        pos = N.new("GeometryNodeInputPosition")
        dist = N.new("ShaderNodeVectorMath")
        dist.operation = "DISTANCE"
        L.new(pos.outputs[0], dist.inputs[0])
        L.new(gi.outputs["Center"], dist.inputs[1])
        far = N.new("ShaderNodeMath")
        far.operation = "GREATER_THAN"
        L.new(dist.outputs["Value"], far.inputs[0])
        L.new(gi.outputs["Select"], far.inputs[1])
        dele = N.new("GeometryNodeDeleteGeometry")
        dele.domain = "POINT"
        L.new(oi.outputs["Geometry"], dele.inputs["Geometry"])
        L.new(far.outputs[0], dele.inputs["Selection"])
        m2p = N.new("GeometryNodeMeshToPoints")
        m2p.mode = "VERTICES"
        L.new(dele.outputs["Geometry"], m2p.inputs["Mesh"])
        L.new(gi.outputs["Point"], m2p.inputs["Radius"])
        L.new(m2p.outputs["Points"], join.inputs["Geometry"])
    # the web at the contact: one point at Center, radius Bridge (0 until the hands join), so the skin runs on across
    bridge = N.new("GeometryNodePoints")
    bridge.inputs["Count"].default_value = 1
    L.new(gi.outputs["Center"], bridge.inputs["Position"])
    L.new(gi.outputs["Bridge"], bridge.inputs["Radius"])
    L.new(bridge.outputs["Geometry"], join.inputs["Geometry"])
    p2v = N.new("GeometryNodePointsToVolume")
    try:
        p2v.inputs["Resolution Mode"].default_value = "Size"     # a menu socket in Blender 5
    except Exception:
        p2v.resolution_mode = "VOXEL_SIZE"
    L.new(join.outputs["Geometry"], p2v.inputs["Points"])
    L.new(gi.outputs["Voxel"], p2v.inputs["Voxel Size"])
    L.new(N.new("GeometryNodeInputRadius").outputs[0], p2v.inputs["Radius"])    # each point's own radius
    v2m = N.new("GeometryNodeVolumeToMesh")
    L.new(p2v.outputs["Volume"], v2m.inputs["Volume"])
    blur = N.new("GeometryNodeBlurAttribute")
    blur.data_type = "FLOAT_VECTOR"
    L.new(N.new("GeometryNodeInputPosition").outputs[0], blur.inputs[0])
    blur.inputs["Iterations"].default_value = 3
    setp = N.new("GeometryNodeSetPosition")
    L.new(v2m.outputs["Mesh"], setp.inputs["Geometry"])
    L.new(blur.outputs[0], setp.inputs["Position"])
    smooth = N.new("GeometryNodeSetShadeSmooth")
    L.new(setp.outputs["Geometry"], smooth.inputs[0])
    sm = N.new("GeometryNodeSetMaterial")
    sm.inputs["Material"].default_value = mat
    L.new(smooth.outputs[0], sm.inputs["Geometry"])
    L.new(sm.outputs["Geometry"], go.inputs["Geometry"])
    return ng


def stage_hands_mesh(st):
    """v3 (the lead's review of v2: the metaball read as a ball, close up like a bald doll's head): per couple and
    joined pair, the two hands' own skin merged where they touch (fuse_group), the selection growing from the contact
    outward over the window (staged.hands.grow), so the touching fingers fuse first and then both hands."""
    H = ST["hands"]
    J, jf = st["J"], st["jf"]
    a, b = st["S"]["window"]
    frames = list(range(a, b + 1))
    fl = st["info"]["floor"]
    names = [str(n) for n in J["names"]]
    sc = bpy.context.scene
    ng = fuse_group(skin_material())
    coll = bpy.data.collections.new("m4_fused_hands")
    sc.collection.children.link(coll)
    LH, RH = slice(24, 45), slice(45, 66)
    made = []
    for lead in [n for n in names if n.startswith("lead") or n == "instructor"]:
        if lead in st["hidden"] or lead not in fl.dancers:
            continue
        best = None
        for fol in [n for n in names if n.startswith("follow")]:
            if fol in st["hidden"] or fol not in fl.dancers:
                continue
            dmin = min(np.linalg.norm(J[f"kp_{lead}"][jf.index(f)][hs].mean(0) - J[f"kp_{fol}"][jf.index(f)][hf].mean(0))
                       for f in frames[::8] for hs in (LH, RH) for hf in (LH, RH))
            if best is None or dmin < best[0]:
                best = (dmin, fol)
        if best is None or best[0] > 0.15:
            continue
        fol = best[1]
        A, B = body_mesh(fl.dancers[lead].coll), body_mesh(fl.dancers[fol].coll)
        for hs_name, hs in (("L", LH), ("R", RH)):
            for hf_name, hf in (("L", LH), ("R", RH)):
                P = np.array([J[f"kp_{lead}"][jf.index(f)][hs] for f in frames])
                Q = np.array([J[f"kp_{fol}"][jf.index(f)][hf] for f in frames])
                dist = np.linalg.norm(P.mean(1) - Q.mean(1), axis=1)
                joined = (dist < H["joined_m"]).astype(float)
                if joined.sum() < 3:
                    continue
                k = max(1, int(H["smooth_frames"]))
                joined = np.convolve(np.pad(joined, k, mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), "valid")
                grow = np.clip((np.arange(len(frames)) / max(1, len(frames) - 1)) / H["grow"], 0, 1)
                grow = grow * grow * (3 - 2 * grow)
                nm = f"fuse_{lead}_{hs_name}{hf_name}"
                me = bpy.data.meshes.new(nm)
                me.from_pydata([(0, 0, 0)], [], [])
                ob = bpy.data.objects.new(nm, me)
                coll.objects.link(ob)
                md = ob.modifiers.new("fuse", "NODES")
                md.node_group = ng
                ids = {sk.name: sk.identifier for sk in ng.interface.items_tree if getattr(sk, "in_out", "") == "INPUT"}
                # Blender 5: a geometry-nodes modifier's inputs are md.properties.inputs.<Socket_n>.value
                sock = lambda key: getattr(md.properties.inputs, ids[key])
                sock("Body A").value = A
                sock("Body B").value = B
                sock("Point").value = H["point_m"]
                sock("Voxel").value = H["voxel_m"]
                for i, f in enumerate(frames):
                    j = joined[i] > 0.5
                    sock("Center").value = ((P[i].mean(0) + Q[i].mean(0)) / 2).tolist()
                    sock("Select").value = float(H["select_min"] + (H["select_max"] - H["select_min"]) * grow[i]) if j else 0.0
                    sock("Bridge").value = float(H["bridge_m"] * grow[i]) if j else 0.0
                    ob.keyframe_insert(sock("Center").path_from_id("value"), frame=f)
                    ob.keyframe_insert(sock("Select").path_from_id("value"), frame=f)
                    ob.keyframe_insert(sock("Bridge").path_from_id("value"), frame=f)
                made.append((nm, fol, round(float(dist.min()), 3), int((joined > 0.5).sum())))
    print(f"M4STAGE fused hands (mesh): {made}", flush=True)
    return made


# ---------------------------------------------------------------- floor

def stage_floor(st):
    """The dance floor's top as a displaced grid: rings spreading from a slowly moving centre, only downward."""
    F = ST["floor"]
    floor = bpy.data.objects.get("bal_dance_floor")
    if floor is None:
        print("M4STAGE floor: no bal_dance_floor", flush=True)
        return None
    bb = [floor.matrix_world @ __import__("mathutils").Vector(c) for c in floor.bound_box]
    x0, x1 = min(v.x for v in bb), max(v.x for v in bb)
    y0, y1 = min(v.y for v in bb), max(v.y for v in bb)
    step = F["grid_m"]
    nx, ny = int((x1 - x0) / step), int((y1 - y0) / step)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=nx, y_subdivisions=ny, size=1.0, location=((x0 + x1) / 2, (y0 + y1) / 2, 0.0))
    g = bpy.context.active_object
    g.name = "m4_floor_warp"
    g.scale = (x1 - x0, y1 - y0, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for m in floor.data.materials:
        g.data.materials.append(m)
    floor.hide_render = True
    tex = bpy.data.textures.new("m4_floor_rings", "WOOD")
    tex.wood_type = "RINGS"
    tex.noise_basis_2 = "SIN"
    tex.turbulence = F["turbulence"]
    tex.noise_scale = 1.0
    ctr = bpy.data.objects.new("m4_floor_centre", None)
    bpy.context.scene.collection.objects.link(ctr)
    md = g.modifiers.new("ripple", "DISPLACE")
    md.texture = tex
    md.texture_coords = "OBJECT"
    md.texture_coords_object = ctr
    md.mid_level = 0.0
    md.direction = "Z"
    a, b = st["S"]["window"]
    n = b - a
    for i, f in enumerate(range(a, b + 1)):
        u = i / max(1, n)
        ramp = min(1.0, u / F["ramp"])
        ramp = ramp * ramp * (3 - 2 * ramp)
        md.strength = -F["depth_m"] * ramp
        md.keyframe_insert("strength", frame=f)
        # the rings spread: the centre drifts and the texture space grows slowly
        ctr.location = (F["centre"][0] + F["drift_mps"][0] * i / 30, F["centre"][1] + F["drift_mps"][1] * i / 30, 0.0)
        s = F["ring_m"] * (1.0 + F["spread"] * u)
        ctr.scale = (s, s, s)
        ctr.keyframe_insert("location", frame=f)
        ctr.keyframe_insert("scale", frame=f)
    print(f"M4STAGE floor: grid {nx}x{ny} ({step} m), up to {F['depth_m']} m down", flush=True)
    return g.name


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--shot", required=True)
    ap.add_argument("--what", default="depth,mask,final")
    ap.add_argument("--frames", default="")
    ap.add_argument("--samples", type=int, default=CFG["blender"]["final"]["samples"])
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--settings-only", action="store_true")
    ap.add_argument("--no-clones", action="store_true")
    ap.add_argument("--no-hands", action="store_true")
    ap.add_argument("--no-floor", action="store_true")
    ap.add_argument("--follow-face", default=ST["follow_face"], choices=["lead", "own"])
    ap.add_argument("--tag", default="", help="a sub-folder name for a variant (e.g. a test of follow-face own)")
    ap.add_argument("--cast", default="", help="M5: a casting config (config/m5_cast.json): the class dressed by "
                                               "stage_cast before any staging")
    a = ap.parse_args(argv)
    MS.NO_RENDER = a.settings_only
    st = MS.setup(a.shot, a.dry)
    st["sd"] = ROOT / ST["out"] / (a.shot + (f"_{a.tag}" if a.tag else ""))
    st["sd"].mkdir(parents=True, exist_ok=True)
    T = dict(st["report"])
    t = time.time()
    if a.cast:
        T["cast"] = stage_cast(st["info"]["floor"], json.loads((ROOT / a.cast).read_text()), st["hidden"])
    if not a.no_clones:
        T["clones"] = stage_clones(st, a.follow_face)
    if not a.no_hands:
        T["fused_hands"] = stage_hands_mesh(st) if ST["hands"].get("mode") == "mesh" else stage_hands(st)
    if not a.no_floor:
        T["floor"] = stage_floor(st)
    T["stage_s"] = round(time.time() - t, 1)
    T["follow_face"] = a.follow_face
    if a.save:
        bpy.ops.wm.save_as_mainfile(filepath=str(st["sd"] / "_staged.blend"), copy=True, compress=True)
    if not a.dry:
        fr = MS.frames_arg(st, a.frames)
        what = a.what.split(",")
        for k, fn in (("depth", lambda: MS.do_depth(st, fr)), ("mask", lambda: MS.do_mask(st, fr)),
                      ("final", lambda: MS.do_final(st, fr, a.samples)), ("skin", lambda: MS.do_skin(st, fr))):
            if k in what:
                t = time.time()
                T[f"{k}_s"] = fn()
                print(f"M4STAGE {k}: {time.time() - t:.1f} s", flush=True)
        T["frames"] = [fr[0], fr[-1]]
    # a skin-only run (part G: the clones' skin IDs) keeps the build's own report (blender_all.json) as it is
    tag = "dry" if a.dry else "settings" if a.settings_only else "skin" if a.what == "skin" else (a.frames or "all")
    (st["sd"] / f"blender_{tag}.json").write_text(json.dumps(T, indent=1, default=str))
    print("M4STAGE done", json.dumps(T, default=str)[:3000], flush=True)


if __name__ == "__main__":
    main()
