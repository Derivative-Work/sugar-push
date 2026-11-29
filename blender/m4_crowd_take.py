"""M4 packed floor, part B (decisions 46): the S1.2 take's Blender side. The 2015 hall with the class as solved and the
crowd of renders/m4/crowd/take/layout.json (scripts/m4/crowd_layout.py --take) moving over the clip's frames, through
the ballroom's still wide_entrance camera.

- The window: the chorus 1 frames that play on the clip (crowd_layout.take_window: S1.2's first beat on chorus 1's
  bar 22.2, 121 frames); the scene's frames are those chorus frames (the class's keys), so every output is numbered by
  them, and the clip's song frame is frame - c0 + s0.
- The crowd: per couple, copies of a class couple's rigs moved rigidly into the slot, posed every frame from the
  source's keys a constant number of frames on (the couple's whole-beat lag at the window's start: d_frames). Each
  person is retargeted every frame (blender/m4_crowd.py Retarget's rule): every bone takes the copy's rotation from
  rest, the hips the copy's place with their height scaled by the rest hips once per dancer (its foot offset fixed at
  the first frame), then two-bone solves bring each wrist to the copy's wrist and each foot's ball to the copy's ball
  (raised or lowered by the two balls' rest heights), the foot at the copy's angle. The 5 people dressed by the transfer ride the copied rig itself. The solved
  poses are keyed (one key a frame); nothing is solved at render time.
- Checks, before any render (on the keyed result, frame by frame): every pair of dancers across couples at every
  frame (capsules, clearance >= 2 cm), the limb jumps (dance_audit's limb_jump: each frame's step off the mean of its
  neighbours') on the copies and on the retargeted bodies, the planted feet (stance from the copy: ball under 3 cm
  over its rest height and slower than 0.1 m/s; the person's ball drifting over 1 cm or off its rest height by over
  1 cm flagged) and every wrist and ankle's distance to its target.
- Renders (--render): depth (route (b)'s guide: the rig's mist encoding, far plane crowd.take.depth_far), final
  (the ballroom's look, 64 samples, motion blur, focus on the Follow's head), and at the keyframes (crowd.take.keys)
  the masks for the keyframes' denoise map: the main couple, and the mixed-role couples at least
  crowd.take.mask_min_px tall (each group alone, everything else a holdout).
Writes renders/m4/crowd/take/: final/, guides/depth/, masks/<group>_<frame>.png, joints.npz (every body, every frame),
checks.json, blender.json.
Usage: blender -b --factory-startup --python blender/m4_crowd_take.py -- [--frames N] [--render] [--samples 64]
"""
import argparse
import json
import math
import re
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import ballroom as BR  # noqa: E402
import dance as D  # noqa: E402
import dance_body as DB  # noqa: E402
import m4_crowd as MCR  # noqa: E402
import m4_stage as STG  # noqa: E402

CL = MCR.CL
CFG = MCR.CFG
CR = MCR.CR
TK = CR["take"]
# the take's directory (config crowd.take.dir); M4_TAKE_DIR overrides it (the skin check's render of an older floor)
OUT = ROOT / "renders" / "m4" / "crowd" / (__import__("os").environ.get("M4_TAKE_DIR") or TK.get("dir", "take"))
BN = lambda k: "mixamorig:" + k                       # noqa: E731  (the library's bone names)


class Source:
    """A source rig's keyed channels, parsed once: (bone, prop, index, fcurve)."""

    def __init__(self, rig):
        self.ch = []
        act = rig.animation_data.action if rig.animation_data else None
        for fc in (DB._fcurves(act) if act else []):
            p = fc.data_path
            if not p.startswith('pose.bones["'):
                continue
            self.ch.append((p.split('"')[1], p.rsplit(".", 1)[1], fc.array_index, fc))

    def pose(self, dst, frame):
        P = dst.pose.bones
        for bone, prop, i, fc in self.ch:
            pb = P.get(bone)
            if pb is not None:
                getattr(pb, prop)[i] = fc.evaluate(frame)


def two_bone(S, E, Wr, T):
    """The rotations (about S, then about E) that bring the chain S-E-Wr's end to T, the bend kept in its plane."""
    a, b_ = (E - S).length, (Wr - E).length
    dt = min(max((T - S).length, abs(a - b_) + 1e-4), a + b_ - 1e-4)
    n = (E - S).cross(Wr - E)
    if n.length < 1e-6:
        # a straight chain: bend about any axis square to it
        u_ = (E - S).normalized()
        ax = min((Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))), key=lambda v: abs(v.dot(u_)))
        n = u_.cross(ax)
    n.normalize()
    th_c = (S - E).angle(Wr - E)
    th_t = math.acos(max(-1.0, min(1.0, (a * a + b_ * b_ - dt * dt) / (2 * a * b_))))
    Rel = Quaternion(n, th_c - th_t)
    Wr2 = E + Rel @ (Wr - E)
    Rsh = (Wr2 - S).rotation_difference(T - S)
    A = Matrix.Translation(S) @ Rsh.to_matrix().to_4x4() @ Matrix.Translation(-S)
    B = Matrix.Translation(E) @ Rel.to_matrix().to_4x4() @ Matrix.Translation(-E)
    return A, B


def solve_frame(items, depth, levels, first):
    """One frame's retarget for every person (their copies already posed and evaluated)."""
    vl = bpy.context.view_layer
    hips = BN("Hips")
    want = {}
    for L in range(levels):
        for it in items:
            rs, rp, sc_ = it["rig_s"], it["rig"], it["scale"]
            R0s, R0p = it["rest_s"], it["rest_p"]
            for name in it["by_depth"][L]:
                pbs, pbp = rs.pose.bones[name], rp.pose.bones[name]
                Rp = pbs.matrix.to_3x3().normalized() @ R0s[name] @ R0p[name]
                want[(it["tag"], name)] = Rp
                if name == hips:
                    h = pbs.head
                    loc = Vector((h.x / sc_, h.y / sc_, h.z * it["hips_k"] + it.get("dz", 0.0) / sc_))
                else:
                    loc = pbp.head.copy()
                pbp.matrix = Matrix.LocRotScale(loc, Rp.to_quaternion(), it["scale0"][name])
                pbp.scale = it["scale0"][name]
        vl.update()
    if first:
        # the hips' height, once per dancer: the lowest foot point onto the copy's at the first frame
        for it in items:
            it["dz"] = MCR.foot_low(it["rig_s"]) - MCR.foot_low(it["rig"])
            pb = it["rig"].pose.bones[hips]
            pb.matrix = Matrix.Translation((0, 0, it["dz"] / it["scale"])) @ pb.matrix
            pb.scale = it["scale0"][hips]
        vl.update()
    # wrists and ankles to the copy's (two-bone solves); the hands and feet keep their angle (hands: to the forearm;
    # feet: the copy's own)
    plans = []
    for it in items:
        rs, rp, sc_ = it["rig_s"], it["rig"], it["scale"]
        P = rp.pose.bones
        for side in ("Left", "Right"):
            for upper, lower, end in (("Arm", "ForeArm", "Hand"), ("UpLeg", "Leg", "Foot")):
                u, lw, e = BN(side + upper), BN(side + lower), BN(side + end)
                if end == "Foot":
                    # the foot's ball where the copy's is (raised or lowered by the two balls' rest heights), the foot
                    # at the copy's angle: the ankle goes where that puts it (a longer or shorter foot, turned the same,
                    # would otherwise lift or sink the ball as the heel comes up)
                    tb = BN(side + "ToeBase")
                    ball = (rs.pose.bones[tb].head + Vector((0, 0, it["ball_dz"][side]))) / sc_
                    v = it["foot_vec"][side]
                    T = ball - want[(it["tag"], e)] @ (it["rest_p"][e].transposed() @ v)
                else:
                    T = rs.pose.bones[e].head.copy() / sc_
                S_, E_, W_ = P[u].head.copy(), P[lw].head.copy(), P[e].head.copy()
                if min((E_ - S_).length, (W_ - E_).length) < 1e-5 or not all(math.isfinite(x) for x in (*S_, *E_, *W_, *T)):
                    raise RuntimeError(f"degenerate chain {it['tag']} {side}{upper}: S {tuple(S_)} E {tuple(E_)} "
                                       f"W {tuple(W_)} T {tuple(T)}; scales {tuple(P[u].scale)} {tuple(P[lw].scale)}")
                A, B = two_bone(S_, E_, W_, T)
                if end == "Foot":
                    endm = None              # the foot: the copy's angle, set after the chain
                else:
                    endm = A @ B @ P[e].matrix
                plans.append((it, e, T, [(u, A @ P[u].matrix), (lw, A @ B @ P[lw].matrix), (e, endm)]))
    for j in range(3):
        for it, e, T, mats in plans:
            name, M = mats[j]
            pb = it["rig"].pose.bones[name]
            if M is None:
                M = Matrix.LocRotScale(pb.head.copy(), want[(it["tag"], name)].to_quaternion(), it["scale0"][name])
            pb.matrix = M
            pb.scale = it["scale0"][name]       # (Blender's matrix setter drifts a scaled bone's scale frame on frame)
        vl.update()
    errs = {}
    for it, e, T, mats in plans:
        errs[(it["tag"], e)] = (it["rig"].pose.bones[e].head - T).length * it["scale"]
    return errs      # (the ankle against its target: the ball then sits on the copy's by construction)


def key_rig(rig, series, frames):
    """Key a rig's pose bases: series {bone: (n x 4 quaternions, n x 3 locations)}, one key a frame (linear)."""
    ad = rig.animation_data or rig.animation_data_create()
    act = bpy.data.actions.new(f"take_{rig.name}")
    ad.action = act
    fr = np.asarray(frames, np.float32)
    lin = bpy.types.Keyframe.bl_rna.properties["interpolation"].enum_items["LINEAR"].value
    for bone, (Q, Lc) in series.items():
        for prop, arr in (("rotation_quaternion", Q), ("location", Lc)):
            path = f'pose.bones["{bone}"].{prop}'
            for i in range(arr.shape[1]):
                fc = act.fcurve_ensure_for_datablock(rig, path, index=i)
                fc.keyframe_points.add(len(fr))
                co = np.empty(2 * len(fr), np.float32)
                co[0::2] = fr
                co[1::2] = arr[:, i]
                fc.keyframe_points.foreach_set("co", co)
                fc.keyframe_points.foreach_set("interpolation", [lin] * len(fr))
                fc.update()


def kp_of(rig):
    """rig_kp with the library's names (no search): 18 points, world."""
    P = rig.pose.bones
    W = rig.matrix_world
    h = lambda k: np.array(W @ P[BN(k)].head)           # noqa: E731
    hd = P[BN("Head")]
    kp = np.zeros((18, 3))
    kp[0] = np.array(W @ (hd.head + 0.45 * (hd.tail - hd.head)))
    kp[2], kp[3], kp[4] = h("RightArm"), h("RightForeArm"), h("RightHand")
    kp[5], kp[6], kp[7] = h("LeftArm"), h("LeftForeArm"), h("LeftHand")
    kp[1] = (kp[2] + kp[5]) / 2
    kp[8], kp[9], kp[10] = h("RightUpLeg"), h("RightLeg"), h("RightFoot")
    kp[11], kp[12], kp[13] = h("LeftUpLeg"), h("LeftLeg"), h("LeftFoot")
    return kp


def balls(rig):
    """Each foot's ball (ToeBase head), world: (2 x 3), left then right."""
    W = rig.matrix_world
    return np.array([np.array(W @ rig.pose.bones[BN(s + "ToeBase")].head) for s in ("Left", "Right")])


def rest_ball_z(rig):
    W = rig.matrix_world
    return np.array([(W @ rig.data.bones[BN(s + "ToeBase")].head_local).z for s in ("Left", "Right")])


def limb_jump(p):
    """blender/dance_audit.py limb_jump: each frame's step off the mean of the steps either side (m)."""
    n = len(p)
    if n < 7:
        return np.zeros(n)
    d = np.diff(p, axis=0)
    o = np.r_[0.0, np.linalg.norm(d[1:-1] - (d[:-2] + d[2:]) / 2, axis=1), 0.0, 0.0][:n]
    o[:3] = 0.0
    o[-3:] = 0.0
    return o


def jumps(K):
    """{joint class: over 3 / 6 / 10 cm, max} over a set of dancers' points (name -> T x 18 x 3)."""
    J = {"elbow": (3, 6), "wrist": (4, 7), "knee": (9, 12), "ankle": (10, 13)}
    out = {}
    for c, ids in J.items():
        v = np.concatenate([limb_jump(P[:, j]) for P in K.values() for j in ids]) if K else np.zeros(1)
        out[c] = {"over_3cm": int((v > 0.03).sum()), "over_6cm": int((v > 0.06).sum()),
                  "over_10cm": int((v > 0.10).sum()), "max_m": round(float(v.max()), 4)}
    return out


def depth_setup_knee(K):
    """The mist guide in two straight runs (decisions 47's "range fitted to the crowd" without losing the far floor):
    near (bright, 1) to knee falling to knee_value, then a shallow run to far_value at far, black beyond. A single 3-18 m
    ramp blacked out the floor's far third (some 20 couples, the instructor) and the arch and the screen, the room's
    landmarks, leaving them unguided."""
    sc = bpy.context.scene
    vl = sc.view_layers[0]
    vl.use_pass_mist = True
    ms = sc.world.mist_settings
    ms.start, ms.depth, ms.falloff = K["near"], K["far"] - K["near"], "LINEAR"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0
    mk = (K["knee"] - K["near"]) / (K["far"] - K["near"])
    a1 = (1.0 - K["knee_value"]) / mk
    a2 = (K["knee_value"] - K["far_value"]) / (1.0 - mk)
    tree = bpy.data.node_groups.new("depth_knee", "CompositorNodeTree")
    sc.compositing_node_group = tree
    rl = tree.nodes.new("CompositorNodeRLayers")

    def math(op, a=None, b=None):
        n = tree.nodes.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            elif v is not None:
                tree.links.new(v, n.inputs[i])
        return n.outputs[0]

    m = rl.outputs["Mist"]
    steep = math("SUBTRACT", 1.0, math("MULTIPLY", m, a1))                       # 1 - a1 m
    shallow = math("SUBTRACT", K["knee_value"], math("MULTIPLY", math("SUBTRACT", m, mk), a2))
    v = math("MAXIMUM", steep, shallow)
    v = math("MAXIMUM", v, 0.0)
    out = tree.nodes.new("NodeGroupOutput")
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    tree.links.new(v, out.inputs[0])
    sc.render.image_settings.color_mode = "BW"
    sc.eevee.taa_render_samples = 4


SKIN_SLOT = re.compile(r"(^|\.)(body|ears)(\.|_|$)")


def skin_code(i):
    """Person i (from 1) as an emission colour on a 16-level grid per channel (decoded with a tolerance)."""
    return ((i >> 8 & 15) * 16 + 8, (i >> 4 & 15) * 16 + 8, (i & 15) * 16 + 8)


_IDS = {}            # the ID renders' one-time setup (people, codes, the slots' own materials)
ROOM_CODE = 4095     # the hall's landmarks in a whole-person render (skin_code(4095): 248, 248, 248)


def ids_setup(sc, body):
    """The ID renders' one-time setup: the room's and the perimeter's people (instances of the linked library
    figures, whose meshes can't take other materials) become local copies in their instances' places, their rigs
    keeping the library's pose and motion, the instances hidden; each person (a rig with a skin mesh) gets a code;
    every slot's own material is kept (a later mode reads the skin slots by their names)."""
    if _IDS:
        return _IDS
    extra = {}
    for e in [o for o in bpy.data.objects if o.library is None and o.instance_type == "COLLECTION" and
              o.instance_collection is not None and o.instance_collection.name.startswith("fig_") and not o.hide_render]:
        src = e.instance_collection
        coll = bpy.data.collections.new(f"m4skin_{e.name}")
        sc.collection.children.link(coll)
        m = {o: o.copy() for o in src.all_objects}
        off = Matrix.Translation(-Vector(src.instance_offset))
        for o, c in m.items():
            coll.objects.link(c)
            if o.parent in m:
                c.parent = m[o.parent]
            for md in getattr(c, "modifiers", []):
                if md.type == "ARMATURE" and md.object in m:
                    md.object = m[md.object]
        for o, c in m.items():
            if o.parent not in m:
                c.matrix_world = e.matrix_world @ off @ o.matrix_world
        for c in m.values():
            if c.type == "ARMATURE":
                extra[c.name_full] = f"room:{e.name}"
        e.hide_render = True
    bpy.context.view_layer.update()
    # each local mesh by its Armature modifier's rig (objects, not names: local copies and the library's linked
    # figures can share names); a person is a rig with a skin mesh
    orig = {}
    owner, owner_all = {}, {}
    for o in bpy.data.objects:
        if o.type in ("MESH", "CURVE", "SURFACE", "META", "FONT") and o.library is None:
            orig[o.as_pointer()] = [sl.material for sl in o.material_slots]
        if o.type != "MESH" or o.library is not None:
            continue
        for m in o.modifiers:
            if m.type == "ARMATURE" and m.object is not None:
                owner_all[o.as_pointer()] = m.object
                if any(sl.material and SKIN_SLOT.search(sl.material.name.lower()) for sl in o.material_slots):
                    owner[o.as_pointer()] = m.object
    name_of = {r_.name_full: k_ for k_, r_ in body.items()}
    name_of.update(extra)
    rig_obj = {r_.name_full: r_ for r_ in owner.values()}
    ids = {r_: i + 1 for i, r_ in enumerate(sorted(rig_obj))}
    # what each person is made of (part C's tile prompts): the body's skin texture (the library's
    # <age>_<light|dark>skinned_<sex> MakeHuman skins), the hair and clothes meshes by their proxy names.
    # M5 (decisions 72): the skin is the one the person is seen in, from the meshes that render. A dancer dressed by
    # m4_stage's transfer (stage_cast: cast_<dancer>_*, stage_clones: clone_<dancer>_*) keeps the rig's own body
    # hidden under the same rig; its texture is recorded apart (skin_tex_hidden) and never as the person's skin.
    desc = {}
    by_rig = {}
    for o in bpy.data.objects:
        r_ = owner_all.get(o.as_pointer())
        if r_ is not None:
            by_rig.setdefault(r_.name_full, []).append(o)
    for r_, objs in by_rig.items():
        d = {"meshes": sorted({o.name.split(".")[1] if o.name.startswith("Human.") and "." in o.name else o.name
                               for o in objs})}
        seen, hid = [], []
        for o in objs:
            for m in orig.get(o.as_pointer(), []):
                if m is not None and SKIN_SLOT.search(m.name.lower()) and m.node_tree:
                    tex = [n.image.name for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image]
                    if tex:
                        (hid if o.hide_render else seen).append(tex[0])
        shown = [o for o in objs if o.type == "MESH" and not o.hide_render]
        d["dressed"] = ("cast" if any(o.name.startswith("cast_") for o in shown) else
                        "clone" if any(o.name.startswith("clone_") for o in shown) else "own")
        if seen:
            d["skin_tex"] = seen[0]
        elif hid:
            d["skin_tex"] = hid[0]           # nobody of theirs renders (a hidden dancer): their own body's, marked
            d["skin_not_rendered"] = True
        if hid and seen and hid[0] != seen[0]:
            d["skin_tex_hidden"] = hid[0]
        if "skin_tex" in d:
            d["skin"] = "dark" if "darkskinned" in d["skin_tex"] else "light"
        desc[r_] = d

    def emit(name, rgb):
        m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        try:
            m.use_nodes = True
        except (AttributeError, TypeError):
            pass
        nt = m.node_tree
        nt.nodes.clear()
        e = nt.nodes.new("ShaderNodeEmission")
        e.inputs["Color"].default_value = (*[c / 255 for c in rgb], 1.0)
        e.inputs["Strength"].default_value = 1.0
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(e.outputs[0], out.inputs[0])
        return m
    _IDS.update(orig=orig, owner=owner, owner_all=owner_all, name_of=name_of, rig_obj=rig_obj, ids=ids, desc=desc,
                black=emit("m4skin_black", (0, 0, 0)), room=emit("m4skin_room", skin_code(ROOM_CODE)),
                mats={r_: emit(f"m4skin_{i:03d}", skin_code(i)) for r_, i in ids.items()})
    return _IDS


def render_skin(sc, cam, frames, body, full=False, at=None, size=None, od=None, room_prefixes=(), only=None, tag=""):
    """The skin check's ID render (decisions 50): every person's visible skin (the MakeHuman body mesh's body and
    ears materials) as a flat colour coding the person, everything else flat black and still in front where it is
    (clothes, hair, eyes, the room), no lights, no blur, one sample, the Raw view: skin/<frame>.png every 4th frame,
    skin/skin.json (each code's person and, per frame, the box round their bones in pixels, the head and forearms).
    full: the whole person (every mesh on their rig: body, clothes, hair) instead of their skin, at the frames `at`
    -> people_ids/<frame>.png, people_ids/ids.json (decisions 51: the people round the floor in the keys' mask).
    Part C (decisions 54) adds: size, od (the output folder), room_prefixes (the hall's landmarks in their own code,
    ROOM_CODE), only (rig names: everyone else hidden, e.g. the main couple alone, for their occlusion), tag (a file
    name prefix)."""
    import bpy_extras
    W, H = size or CFG["size"]
    S = ids_setup(sc, body)
    ids, mats, black = S["ids"], S["mats"], S["black"]
    n_skin = n_linked = 0
    hid = {}
    for o in bpy.data.objects:
        if o.type not in ("MESH", "CURVE", "SURFACE", "META", "FONT"):
            continue
        if not o.material_slots and o.type == "MESH" and o.data.library is None:
            o.data.materials.append(black)
        if o.library is not None:
            n_linked += 1
            continue
        r_ = (S["owner_all"] if full else S["owner"]).get(o.as_pointer())
        if r_ is not None and r_.name_full not in mats:
            r_ = None
        own = S["orig"].get(o.as_pointer(), [])
        is_room = bool(room_prefixes) and r_ is None and any(o.name.startswith(p_) for p_ in room_prefixes)
        if only is not None and o.type == "MESH" and S["owner_all"].get(o.as_pointer()) is not None:
            hid.setdefault(o.as_pointer(), (o, o.hide_render))
            o.hide_render = o.hide_render or S["owner_all"][o.as_pointer()].name_full not in only
        for j, sl in enumerate(o.material_slots):
            m0 = own[j] if j < len(own) else sl.material
            is_skin = r_ is not None and m0 is not None and (full or SKIN_SLOT.search(m0.name.lower()) is not None)
            sl.link = "OBJECT"
            sl.material = mats[r_.name_full] if is_skin else S["room"] if is_room else black
            n_skin += is_skin
    for o in bpy.data.objects:
        if o.type == "LIGHT" or o.name == "haze" or o.type == "VOLUME":
            o.hide_render = True
    haze = BR.OBJ.get("haze")
    if haze is not None:
        haze.hide_render = True
    if sc.world is not None:
        sc.world.color = (0, 0, 0)
        if sc.world.node_tree is not None:
            for nd in sc.world.node_tree.nodes:
                if nd.type == "BACKGROUND":
                    nd.inputs["Strength"].default_value = 0.0
    sc.camera = cam
    sc.compositing_node_group = None
    sc.render.use_motion_blur = False
    cam.data.dof.use_dof = False
    D.render_settings((W, H), 1)
    sc.view_settings.view_transform = "Raw"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0
    sc.view_settings.gamma = 1.0
    sc.render.dither_intensity = 0.0
    sc.render.filter_size = 0.0
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.color_depth = "8"
    od = od or OUT / ("people_ids" if full else "skin")
    od.mkdir(parents=True, exist_ok=True)
    meta = {"codes": {str(i): {"rig": r_, "who": S["name_of"].get(r_, f"other:{r_}"), "rgb": skin_code(i),
                               "desc": S["desc"].get(r_, {})}
                      for r_, i in ids.items()}, "frames": {}, "size": [W, H], "room_code": ROOM_CODE if room_prefixes else None}
    for f in (at if at is not None else frames[::4]):
        sc.frame_set(f)
        boxes = {}
        for r_, i in ids.items():
            rig = S["rig_obj"][r_]
            pts = []
            for pb in rig.pose.bones:
                for co in (pb.head, pb.tail):
                    v = bpy_extras.object_utils.world_to_camera_view(sc, cam, rig.matrix_world @ co)
                    if v.z > 0.2:
                        pts.append((v.x * W, (1 - v.y) * H))
            if pts:
                P = np.array(pts)
                row = [round(float(x), 1) for x in (*P.min(0), *P.max(0))]
                # the head (its bone's midpoint, 13 cm round it) and the forearms and hands as image segments
                # (elbow, wrist, the hand's end; 7 cm round them): the face is skin in the head's disc, the arms skin
                # along the segments (legs and the rest left out: a skirt's bare legs can be drawn as tights)
                bn = {pb.name.split(":")[-1]: pb for pb in rig.pose.bones}
                right = cam.matrix_world.to_3x3() @ Vector((1, 0, 0))

                def px_of(co):
                    v = bpy_extras.object_utils.world_to_camera_view(sc, cam, co)
                    return (v.x * W, (1 - v.y) * H, v.z)
                hb = bn.get("Head")
                if hb is not None:
                    c = rig.matrix_world @ ((hb.head + hb.tail) / 2)
                    a_, b_ = px_of(c), px_of(c + 0.13 * right)
                    if a_[2] > 0.2:
                        row += [round(a_[0], 1), round(a_[1], 1), round(math.hypot(b_[0] - a_[0], b_[1] - a_[1]), 1)]
                arms = []
                for sd in ("Left", "Right"):
                    fa, hd = bn.get(sd + "ForeArm"), bn.get(sd + "Hand")
                    if fa is None or hd is None:
                        continue
                    e_, w_, t_ = (px_of(rig.matrix_world @ v) for v in (fa.head, fa.tail, hd.tail))
                    r2 = px_of(rig.matrix_world @ fa.tail + 0.07 * right)
                    if min(e_[2], w_[2], t_[2]) > 0.2:
                        arms.append([round(v, 1) for v in (e_[0], e_[1], w_[0], w_[1], t_[0], t_[1],
                                                           math.hypot(r2[0] - w_[0], r2[1] - w_[1]))])
                boxes[str(i)] = row
                if arms:
                    boxes[f"{i}_arms"] = arms
        meta["frames"][str(f)] = boxes
        sc.render.filepath = str(od / f"{tag}{f:04d}.png")
        bpy.ops.render.render(write_still=True)
    for o, h in hid.values():
        o.hide_render = h
    (od / (f"{tag}ids.json" if (full or tag) else "skin.json")).write_text(json.dumps(meta))
    return {"people": len(ids), "slots": n_skin, "linked_objects_left": n_linked, "frames": len(meta["frames"])}


def render_probe(sc, info_b, frames, body, K, keys, a):
    """Part C (decisions 54): stills at S1.2's turn key (crowd.probe_c.frame) -> renders/m4/crowd/probe_c/:
    - wide_entrance/final_2x.png: the take's own camera and look at twice the take's size (rendered, not upscaled);
    - <camera>/final_{1x,2x}.png for each crowd.probe_c.cameras entry, "filmed as a real camera would": its lens,
      position and aim, a fast aperture focused on the Follow's head, motion blur, and crowd.probe_c.look (the hall's
      fill turned down and its practicals up, thicker haze, stronger bloom);
    - for every camera, wide_entrance included, at 1x and 2x: the whole-person ID render with the hall's landmarks
      in their own code (ids_{1x,2x}.png, .json), the skin ID render (skin_{1x,2x}.png, .json), and at 1x the main
      couple alone (main_1x.png: their occlusion is 1 - their pixels in ids / here).
    The ID renders recolour the scene, so they come last. --samples sets the finals' samples; --probe-preview
    renders the probe cameras' 1x finals only, at the samples given, into probe_c/preview/."""
    P = CR["probe_c"]
    f = P["frame"]
    k = frames.index(f)
    PD = ROOT / "renders" / "m4" / "crowd" / "probe_c"
    F = CFG["blender"]["final"]
    W1, H1 = CR["size"]
    her = Vector(K[f"class:{TK['couple'][0]}"][k][0])
    rep = {"frame": f, "cameras": {}}
    cw = info_b["cameras"][TK["camera"]]

    def final(cam, size, fstop, shutter, exposure, bloom, path, samples):
        BR.K.render_settings(tuple(size), samples, exposure)
        sc.eevee.shadow_pool_size = "2048"      # (1024 overflows at 2x and with the practicals up)
        BR.K.bloom(**bloom)
        sc.render.image_settings.color_mode = "RGB"
        sc.render.image_settings.color_depth = "8"
        sc.camera = cam
        sc.render.use_motion_blur = True
        sc.render.motion_blur_shutter = shutter
        cd = cam.data
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = fstop
        if cd.animation_data:
            cd.animation_data_clear()
        cd.dof.focus_distance = float((cam.matrix_world.translation - her).length)
        sc.frame_set(f)
        path.parent.mkdir(parents=True, exist_ok=True)
        sc.render.filepath = str(path)
        t = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"M4PROBE {path.relative_to(ROOT)} {time.time() - t:.0f} s", flush=True)
        return round(cd.dof.focus_distance, 2)
    if not a.probe_preview:
        fd = final(cw, (2 * W1, 2 * H1), F["fstop"], F["shutter"], BR.YEAR["exposure"], BR.CFG["look"]["bloom"],
                   PD / "wide_entrance" / "final_2x.png", a.samples)
        rep["cameras"]["wide_entrance"] = {"lens": cw.data.lens, "fstop": F["fstop"], "shutter": F["shutter"],
                                           "focus_m": fd, "loc": list(cw.matrix_world.translation)}
    # the camera-real look: the fill down, the practicals up (crowd.probe_c.look.lights: name part -> gain), haze
    L = P["look"]
    scaled = {}
    for o in bpy.data.objects:
        if o.type != "LIGHT" or o.library is not None:
            continue
        for part, g in L["lights"].items():
            if part in o.name:
                o.data.energy *= g
                scaled[part] = scaled.get(part, 0) + 1
                break
    haze = BR.OBJ.get("haze")
    if haze is not None and L.get("haze"):
        for nd in haze.active_material.node_tree.nodes:
            if nd.type == "PRINCIPLED_VOLUME":
                nd.inputs["Density"].default_value = L["haze"]
    rep["look"] = {"lights_scaled": scaled, "haze": L.get("haze")}
    cams = {}
    for name, C in P["cameras"].items():
        cd = cw.data.copy()
        cd.name = f"probe_{name}"
        cd.lens = C["lens"]
        cam = bpy.data.objects.new(f"probe_{name}", cd)
        sc.collection.objects.link(cam)
        cam.location = Vector(C["loc"])
        d = Vector(C["target"]) - Vector(C["loc"])
        cam.rotation_mode = "QUATERNION"
        cam.rotation_quaternion = d.to_track_quat("-Z", "Y")
        bpy.context.view_layer.update()
        cams[name] = cam
        for sc_ in ((1,) if a.probe_preview else (1, 2)):
            out = (PD / "preview" / f"{name}_1x.png") if a.probe_preview else (PD / name / f"final_{sc_}x.png")
            fd = final(cam, (sc_ * W1, sc_ * H1), C["fstop"], L["shutter"], BR.YEAR["exposure"] + L["exposure"],
                       L["bloom"], out, a.samples)
        rep["cameras"][name] = {"lens": C["lens"], "fstop": C["fstop"], "shutter": L["shutter"], "focus_m": fd,
                                "loc": C["loc"], "target": C["target"]}
    # a flat-lit colour render (no lights, a white world, no haze, no bloom, the Standard view): each person's
    # clothes and hair colours for the tile prompts, not lit by the hall's warm bulbs
    allc = ({} if a.probe_preview else {"wide_entrance": cw}) | cams
    if not a.probe_preview:
        for o in bpy.data.objects:
            if o.type == "LIGHT":
                o.hide_render = True
        if haze is not None:
            haze.hide_render = True
        if sc.world is not None and sc.world.node_tree is not None:
            for nd in sc.world.node_tree.nodes:
                if nd.type == "BACKGROUND":
                    nd.inputs["Color"].default_value = (1, 1, 1, 1)
                    nd.inputs["Strength"].default_value = 1.0
        for name, cam in allc.items():
            BR.K.render_settings((2 * W1, 2 * H1), 16, 0.0)
            sc.compositing_node_group = None
            sc.view_settings.view_transform = "Standard"
            sc.view_settings.look = "None"
            sc.view_settings.exposure = 0.0
            sc.render.use_motion_blur = False
            cam.data.dof.use_dof = False
            sc.camera = cam
            sc.frame_set(f)
            sc.render.filepath = str(PD / name / "albedo_2x.png")
            bpy.ops.render.render(write_still=True)
            print(f"M4PROBE albedo {name}", flush=True)
    # the ID renders (last: they recolour the scene)
    main_rigs = {body[f"class:{n}"].name_full for n in TK["couple"]}
    for name, cam in allc.items():
        for sc_ in ((1,) if a.probe_preview else (1, 2)):
            size = (sc_ * W1, sc_ * H1)
            od = PD / ("preview" if a.probe_preview else name)
            render_skin(sc, cam, frames, body, full=True, at=[f], size=size, od=od, room_prefixes=tuple(TK["room_objects"]),
                tag=f"{name}_ids_{sc_}x_" if a.probe_preview else f"ids_{sc_}x_")
            if not a.probe_preview:
                render_skin(sc, cam, frames, body, at=[f], size=size, od=od, tag=f"skin_{sc_}x_")
            if sc_ == 1:
                render_skin(sc, cam, frames, body, full=True, at=[f], size=size, od=od, only=main_rigs,
                            tag=f"{name}_main_1x_" if a.probe_preview else "main_1x_")
    (PD / ("preview" if a.probe_preview else ".") / "blender_probe.json").write_text(json.dumps(rep, indent=1, default=str))
    return rep


def probe_camera(sc, cw, name):
    """A part C camera (crowd.probe_c.cameras) as an object, made once."""
    o = bpy.data.objects.get(f"probe_{name}")
    if o is not None:
        return o
    C = CR["probe_c"]["cameras"][name]
    cd = cw.data.copy()
    cd.name = f"probe_{name}"
    cd.lens = C["lens"]
    o = bpy.data.objects.new(f"probe_{name}", cd)
    sc.collection.objects.link(o)
    o.location = Vector(C["loc"])
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = (Vector(C["target"]) - Vector(C["loc"])).to_track_quat("-Z", "Y")
    bpy.context.view_layer.update()
    return o


def pose_points(rig):
    """OpenPose's COCO-18 body (0 nose, 1 neck, shoulders, elbows, wrists, hips, knees, ankles, 14-17 the eyes and
    ears) and two 21-point hands (wrist, then each finger's three joints and tip, thumb to little finger), world, from
    the rig's bones: the face points from the head bone's frame, oriented by the shoulders (so facing is encoded)."""
    P = rig.pose.bones
    W = rig.matrix_world
    bn = {pb.name.split(":")[-1]: pb for pb in P}
    h = lambda k: W @ bn[k].head
    t = lambda k: W @ bn[k].tail
    kp = [None] * 18
    kp[2], kp[3], kp[4] = h("RightArm"), h("RightForeArm"), h("RightHand")
    kp[5], kp[6], kp[7] = h("LeftArm"), h("LeftForeArm"), h("LeftHand")
    kp[1] = (kp[2] + kp[5]) / 2
    kp[8], kp[9], kp[10] = h("RightUpLeg"), h("RightLeg"), h("RightFoot")
    kp[11], kp[12], kp[13] = h("LeftUpLeg"), h("LeftLeg"), h("LeftFoot")
    hd = bn["Head"]
    c = W @ (hd.head + 0.45 * (hd.tail - hd.head))
    up = (W @ hd.tail - W @ hd.head).normalized()
    R3 = (W.to_3x3() @ hd.matrix.to_3x3())
    right = R3.col[0].normalized()
    if right.dot(kp[2] - kp[5]) < 0:
        right = -right
    fwd = up.cross(right).normalized()
    kp[0] = c + 0.095 * fwd - 0.025 * up
    kp[14] = c + 0.075 * fwd + 0.03 * up + 0.033 * right
    kp[15] = c + 0.075 * fwd + 0.03 * up - 0.033 * right
    kp[16] = c + 0.075 * right
    kp[17] = c - 0.075 * right
    hands = {}
    for sd in ("Left", "Right"):
        pts = [h(sd + "Hand")]
        for fg in ("Thumb", "Index", "Middle", "Ring", "Pinky"):
            names = [f"{sd}Hand{fg}{i}" for i in (1, 2, 3)]
            if not all(n in bn for n in names):
                pts = None
                break
            pts += [h(names[0]), h(names[1]), h(names[2]), t(names[2])]
        hands[sd] = [list(v) for v in pts] if pts else None
    return {"body": [list(v) for v in kp], "lhand": hands["Left"], "rhand": hands["Right"]}


def render_pose(sc, info_b, frames, body, a):
    """Part D (decisions 57): the control images' sources -> renders/m4/crowd/probe_d/:
    keypoints_<frame>.json (every person with a code, as part C's ID renders: OpenPose body and hands, world) and
    <camera>/depth_2x_<frame>.png (16-bit, 1 - mist from crowd.probe_d.depth near to far: near white) for each of
    crowd.probe_d.cameras at crowd.probe_d.frames."""
    Dd = CR["probe_d"]
    PDd = ROOT / "renders" / "m4" / "crowd" / "probe_d"
    PDd.mkdir(parents=True, exist_ok=True)
    cw = info_b["cameras"][TK["camera"]]
    S = ids_setup(sc, body)
    for f in Dd["frames"]:
        sc.frame_set(f)
        out = {}
        for r_, i in S["ids"].items():
            try:
                pp = pose_points(S["rig_obj"][r_])
            except KeyError:
                continue
            out[str(i)] = {"who": S["name_of"].get(r_, f"other:{r_}"), **pp}
        (PDd / f"keypoints_{f}.json").write_text(json.dumps(out))
        print(f"M4POSE keypoints {f}: {len(out)} people", flush=True)
    # the depth: mist linear from near to far, near white, 16 bit
    haze = BR.OBJ.get("haze")
    if haze is not None:
        haze.hide_render = True
    vl = sc.view_layers[0]
    vl.use_pass_mist = True
    ms = sc.world.mist_settings
    ms.start, ms.depth, ms.falloff = Dd["depth"]["near"], Dd["depth"]["far"] - Dd["depth"]["near"], "LINEAR"
    tree = bpy.data.node_groups.new("depth_linear", "CompositorNodeTree")
    rl = tree.nodes.new("CompositorNodeRLayers")
    inv = tree.nodes.new("ShaderNodeMath")
    inv.operation, inv.inputs[0].default_value = "SUBTRACT", 1.0
    tree.links.new(rl.outputs["Mist"], inv.inputs[1])
    o_ = tree.nodes.new("NodeGroupOutput")
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    tree.links.new(inv.outputs[0], o_.inputs[0])
    for name in Dd["cameras"]:
        cam = cw if name == "wide_entrance" else probe_camera(sc, cw, name)
        D.render_settings((2 * CR["size"][0], 2 * CR["size"][1]), 4)
        sc.view_settings.view_transform = "Standard"
        sc.view_settings.look = "None"
        sc.view_settings.exposure = 0.0
        sc.compositing_node_group = tree
        sc.render.use_motion_blur = False
        cam.data.dof.use_dof = False
        sc.render.image_settings.color_mode = "BW"
        sc.render.image_settings.color_depth = "16"
        sc.camera = cam
        (PDd / name).mkdir(parents=True, exist_ok=True)
        for f in Dd["frames"]:
            sc.frame_set(f)
            sc.render.filepath = str(PDd / name / f"depth_2x_{f}.png")
            bpy.ops.render.render(write_still=True)
            print(f"M4POSE depth {name} {f}", flush=True)
    sc.compositing_node_group = None
    return {"frames": Dd["frames"], "cameras": Dd["cameras"]}


def render_clean(sc, info_b, frames, body, K, keys, a):
    """Part D3 (decisions 59): the colour sources' renders -> renders/m4/crowd/probe_d3/:
    - <camera>/clean_2x_<frame>.png: the same camera and lights with no haze and no depth of field (motion blur kept):
      wide_entrance with the take's look at crowd.probe_d3.frames_wide, balcony_28 with part C's camera-real look at
      1720;
    - for crowd.probe_d3.far ({camera, box2x, scale}): a border render of that 2x box at scale times the take's size:
      far_clean, far_skin (ID), far_ids (ID with the landmarks), far_depth (mist, 16 bit), far_albedo (flat-lit);
    - wide_entrance's skin and whole-person ID renders at 2x for the frames after 1720 (the identity probe).
    The ID renders recolour the scene, so they come last."""
    P3 = CR["probe_d3"]
    PD3 = ROOT / "renders" / "m4" / "crowd" / "probe_d3"
    W1, H1 = CR["size"]
    F = CFG["blender"]["final"]
    cw = info_b["cameras"][TK["camera"]]
    haze = BR.OBJ.get("haze")
    if haze is not None:
        haze.hide_render = True
    rep = {}

    def final(cam, size, exposure, bloom, path, f, border=None):
        BR.K.render_settings(tuple(size), a.samples, exposure)
        sc.eevee.shadow_pool_size = "2048"
        BR.K.bloom(**bloom)
        sc.render.image_settings.color_mode = "RGB"
        sc.render.image_settings.color_depth = "8"
        sc.camera = cam
        sc.render.use_motion_blur = True
        sc.render.motion_blur_shutter = F["shutter"]
        cam.data.dof.use_dof = False
        set_border(border)
        sc.frame_set(f)
        path.parent.mkdir(parents=True, exist_ok=True)
        sc.render.filepath = str(path)
        t = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"M4CLEAN {path.relative_to(ROOT)} {time.time() - t:.0f} s", flush=True)

    def set_border(border):
        if border is None:
            sc.render.use_border = False
            sc.render.use_crop_to_border = False
            return
        x0, y0, x1, y1, Wf, Hf = border
        sc.render.use_border = True
        sc.render.use_crop_to_border = True
        sc.render.border_min_x, sc.render.border_max_x = x0 / Wf, x1 / Wf
        sc.render.border_min_y, sc.render.border_max_y = 1 - y1 / Hf, 1 - y0 / Hf

    FA = P3["far"]
    sF = FA["scale"]
    bx = [v * sF / 2 for v in FA["box2x"]]
    border = (*bx, W1 * sF, H1 * sF)
    # the take's look: wide_entrance
    for f in P3["frames_wide"]:
        final(cw, (2 * W1, 2 * H1), BR.YEAR["exposure"], BR.CFG["look"]["bloom"],
              PD3 / "wide_entrance" / f"clean_2x_{f}.png", f)
    final(cw, (W1 * sF, H1 * sF), BR.YEAR["exposure"], BR.CFG["look"]["bloom"],
          PD3 / "wide_entrance" / f"far_clean_{sF}x_{P3['frame']}.png", P3["frame"], border)
    # the camera-real look: balcony_28
    L = CR["probe_c"]["look"]
    for o in bpy.data.objects:
        if o.type != "LIGHT" or o.library is not None:
            continue
        for part, g in L["lights"].items():
            if part in o.name:
                o.data.energy *= g
                break
    bc = probe_camera(sc, cw, "balcony_28")
    final(bc, (2 * W1, 2 * H1), BR.YEAR["exposure"] + L["exposure"], L["bloom"],
          PD3 / "balcony_28" / f"clean_2x_{P3['frame']}.png", P3["frame"])
    for o in bpy.data.objects:          # the take's lights back (the far render's albedo and IDs ignore them)
        if o.type != "LIGHT" or o.library is not None:
            continue
        for part, g in L["lights"].items():
            if part in o.name:
                o.data.energy /= g
                break
    # the far region's depth (mist, near white, 16 bit)
    Dd = CR["probe_d"]["depth"]
    vl = sc.view_layers[0]
    vl.use_pass_mist = True
    ms = sc.world.mist_settings
    ms.start, ms.depth, ms.falloff = Dd["near"], Dd["far"] - Dd["near"], "LINEAR"
    tree = bpy.data.node_groups.new("depth_linear3", "CompositorNodeTree")
    rl = tree.nodes.new("CompositorNodeRLayers")
    inv = tree.nodes.new("ShaderNodeMath")
    inv.operation, inv.inputs[0].default_value = "SUBTRACT", 1.0
    tree.links.new(rl.outputs["Mist"], inv.inputs[1])
    o_ = tree.nodes.new("NodeGroupOutput")
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    tree.links.new(inv.outputs[0], o_.inputs[0])
    D.render_settings((W1 * sF, H1 * sF), 4)
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0
    sc.compositing_node_group = tree
    sc.render.use_motion_blur = False
    cw.data.dof.use_dof = False
    sc.render.image_settings.color_mode = "BW"
    sc.render.image_settings.color_depth = "16"
    sc.camera = cw
    set_border(border)
    sc.frame_set(P3["frame"])
    sc.render.filepath = str(PD3 / "wide_entrance" / f"far_depth_{sF}x_{P3['frame']}.png")
    bpy.ops.render.render(write_still=True)
    sc.compositing_node_group = None
    vl.use_pass_mist = False
    print("M4CLEAN far depth", flush=True)
    # the far region's flat-lit colours
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            o.hide_render = True
    if sc.world is not None and sc.world.node_tree is not None:
        for nd in sc.world.node_tree.nodes:
            if nd.type == "BACKGROUND":
                nd.inputs["Color"].default_value = (1, 1, 1, 1)
                nd.inputs["Strength"].default_value = 1.0
    BR.K.render_settings((W1 * sF, H1 * sF), 16, 0.0)
    sc.compositing_node_group = None
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0
    sc.render.use_motion_blur = False
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.color_depth = "8"
    set_border(border)
    sc.frame_set(P3["frame"])
    sc.render.filepath = str(PD3 / "wide_entrance" / f"far_albedo_{sF}x_{P3['frame']}.png")
    bpy.ops.render.render(write_still=True)
    print("M4CLEAN far albedo", flush=True)
    # the ID renders (last)
    set_border(border)
    od = PD3 / "wide_entrance"
    render_skin(sc, cw, frames, body, at=[P3["frame"]], size=(W1 * sF, H1 * sF), od=od, tag=f"far_skin_{sF}x_")
    render_skin(sc, cw, frames, body, full=True, at=[P3["frame"]], size=(W1 * sF, H1 * sF), od=od,
                room_prefixes=tuple(TK["room_objects"]), tag=f"far_ids_{sF}x_")
    set_border(None)
    later = [f for f in P3["frames_wide"] if f != P3["frame"]]
    if later:
        render_skin(sc, cw, frames, body, at=later, size=(2 * W1, 2 * H1), od=od, tag="skin_2x_")
        render_skin(sc, cw, frames, body, full=True, at=later, size=(2 * W1, 2 * H1), od=od,
                    room_prefixes=tuple(TK["room_objects"]), tag="ids_2x_")
    rep["border_4x"] = bx
    (PD3 / "blender_clean.json").write_text(json.dumps(rep, indent=1))
    return rep


def render_probe_e(sc, info_b, frames, body, K, keys, a):
    """Part E (decisions 61): wide_entrance at 2x for the one-tile video test -> renders/m4/crowd/probe_e/ and
    probe_d3/: the clean frame (no haze, no defocus) at crowd.probe_e.new_keys; the skin and whole-person ID renders
    at crowd.probe_e.id_frames (all in one json, as part D3's 1736); the mist depth (near white, 16 bit) at every frame
    of crowd.probe_e.frames into probe_e/depth/, and at the new keys into probe_d/ as part D's."""
    PE = CR[__import__("os").environ.get("M4_PROBE_E_CFG", "probe_e")]     # (part E2: probe_e2)
    W1, H1 = CR["size"]
    cw = info_b["cameras"][TK["camera"]]
    F = CFG["blender"]["final"]
    PD3 = ROOT / "renders" / "m4" / "crowd" / "probe_d3" / "wide_entrance"
    PDd = ROOT / "renders" / "m4" / "crowd" / "probe_d" / "wide_entrance"
    PE_ = ROOT / "renders" / "m4" / "crowd" / "probe_e"
    haze = BR.OBJ.get("haze")
    if haze is not None:
        haze.hide_render = True
    for f in PE["new_keys"]:
        BR.K.render_settings((2 * W1, 2 * H1), a.samples, BR.YEAR["exposure"])
        sc.eevee.shadow_pool_size = "2048"
        BR.K.bloom(**BR.CFG["look"]["bloom"])
        sc.render.image_settings.color_mode = "RGB"
        sc.render.image_settings.color_depth = "8"
        sc.camera = cw
        sc.render.use_motion_blur = True
        sc.render.motion_blur_shutter = F["shutter"]
        cw.data.dof.use_dof = False
        sc.frame_set(f)
        sc.render.filepath = str(PD3 / f"clean_2x_{f}.png")
        bpy.ops.render.render(write_still=True)
        print(f"M4E clean {f}", flush=True)
    Dd = CR["probe_d"]["depth"]
    vl = sc.view_layers[0]
    vl.use_pass_mist = True
    ms = sc.world.mist_settings
    ms.start, ms.depth, ms.falloff = Dd["near"], Dd["far"] - Dd["near"], "LINEAR"
    tree = bpy.data.node_groups.new("depth_linear_e", "CompositorNodeTree")
    rl = tree.nodes.new("CompositorNodeRLayers")
    inv = tree.nodes.new("ShaderNodeMath")
    inv.operation, inv.inputs[0].default_value = "SUBTRACT", 1.0
    tree.links.new(rl.outputs["Mist"], inv.inputs[1])
    o_ = tree.nodes.new("NodeGroupOutput")
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    tree.links.new(inv.outputs[0], o_.inputs[0])
    D.render_settings((2 * W1, 2 * H1), 4)
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0
    sc.compositing_node_group = tree
    sc.render.use_motion_blur = False
    sc.render.image_settings.color_mode = "BW"
    sc.render.image_settings.color_depth = "16"
    sc.camera = cw
    (PE_ / "depth").mkdir(parents=True, exist_ok=True)
    for f in range(PE["frames"][0], PE["frames"][1] + 1):
        sc.frame_set(f)
        sc.render.filepath = str(PE_ / "depth" / f"{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        if f in PE["new_keys"]:
            sc.render.filepath = str(PDd / f"depth_2x_{f}.png")
            bpy.ops.render.render(write_still=True)
    sc.compositing_node_group = None
    vl.use_pass_mist = False
    print("M4E depth", flush=True)
    render_skin(sc, cw, frames, body, at=PE["id_frames"], size=(2 * W1, 2 * H1), od=PD3, tag="skin_2x_")
    render_skin(sc, cw, frames, body, full=True, at=PE["id_frames"], size=(2 * W1, 2 * H1), od=PD3,
                room_prefixes=tuple(TK["room_objects"]), tag="ids_2x_")
    return {"new_keys": PE["new_keys"], "depth_frames": PE["frames"]}


def render_take_f(sc, info_b, frames, body, K, keys, a):
    """Part F (decisions 64): S1.2's packed wide as a camera-real Blender take: crowd.take_f.camera (a nudged
    balcony_28), part C's look (crowd.probe_c.look: the fill down and the practicals up, haze, bloom, exposure),
    motion blur at the look's shutter, the depth of field on the Follow's head (keyed per frame), at the take's size,
    frames --range (default the whole window) -> <take dir>/final_f/<frame>.png."""
    QF = CR["take_f"]
    C = QF["camera"]
    L = CR["probe_c"]["look"]
    W1, H1 = CR["size"]
    cw = info_b["cameras"][TK["camera"]]
    cd = cw.data.copy()
    cd.name = "take_f_cam"
    cd.lens = C["lens"]
    cam = bpy.data.objects.new("take_f_cam", cd)
    sc.collection.objects.link(cam)
    cam.location = Vector(C["loc"])
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (Vector(C["target"]) - Vector(C["loc"])).to_track_quat("-Z", "Y")
    bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.type != "LIGHT" or o.library is not None:
            continue
        for part, g in L["lights"].items():
            if part in o.name:
                o.data.energy *= g
                break
    haze = BR.OBJ.get("haze")
    if haze is not None and L.get("haze"):
        for nd in haze.active_material.node_tree.nodes:
            if nd.type == "PRINCIPLED_VOLUME":
                nd.inputs["Density"].default_value = L["haze"]
    BR.K.render_settings((W1, H1), a.samples, BR.YEAR["exposure"] + L["exposure"])
    sc.eevee.shadow_pool_size = "2048"
    BR.K.bloom(**L["bloom"])
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.color_depth = "8"
    sc.camera = cam
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = L["shutter"]
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = C["fstop"]
    ki = keys.index(f"class:{TK['couple'][0]}")
    for k, f in enumerate(frames):
        cd.dof.focus_distance = float((cam.matrix_world.translation - Vector(K[keys[ki]][k][0])).length)
        cd.dof.keyframe_insert("focus_distance", frame=f)
    r0, r1 = (int(v) for v in a.range.split(":")) if a.range else (frames[0], frames[-1])
    sc.frame_start, sc.frame_end = r0, r1
    od = OUT / "final_f"
    od.mkdir(parents=True, exist_ok=True)
    sc.render.filepath = str(od) + "/"
    t = time.time()
    bpy.ops.render.render(animation=True)
    print(f"M4F rendered {r0}-{r1} in {time.time() - t:.0f} s", flush=True)
    return {"camera": C, "range": [r0, r1], "s": round(time.time() - t, 1)}


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", type=int, default=0, help="only the first N frames (a timing test)")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--samples", type=int, default=CFG["blender"]["final"]["samples"])
    ap.add_argument("--what", default="depth,final,masks")
    ap.add_argument("--probe-preview", action="store_true", help="probe: the probe cameras' 1x finals only, low samples")
    ap.add_argument("--range", default="", help="take_f: the frames to render, start:end (parallel jobs)")
    a = ap.parse_args(argv)
    L = json.loads((OUT / "layout.json").read_text())
    tw = L["window"]
    frames = tw["chorus"][:a.frames] if a.frames else tw["chorus"]
    t0 = time.time()
    for p in BR.CFG["people"]["list"]:
        if p["who"] == 44:
            p["who"] = CR["perimeter"]["swap_44"]
    info_b = BR.build(year="2015", state="lit", into_current=False, people=True)
    sp = CR["bars"]
    info = D.add_dancers(span=(str(sp[0]), int(sp[1]) if isinstance(sp[1], int) else sp[1]), lanes=None,
                         into_current=True, checks=False, contacts=True)
    t1 = time.time()
    sc = bpy.context.scene
    sc.render.fps = CFG["fps"]
    fl = info["floor"]
    wr = MCR.Wardrobe()
    rt = MCR.Retarget()
    coll = bpy.data.collections.new("m4_crowd")
    sc.collection.children.link(coll)
    src_coll = bpy.data.collections.new("m4_crowd_src")
    sc.collection.children.link(src_coll)
    src_coll.hide_render = True
    outf = MCR.Outfits()
    for d_ in fl.dancers.values():
        outf.worn(d_.coll.objects)
    couples = L["couples"]
    sources = {n: Source(d_.rig) for n, d_ in fl.dancers.items()}
    rigs, colls, dancers, copies = {}, {}, [], []
    used_figs = {}
    for s in couples:
        T = MCR.slot_matrix(s)
        for role, src in zip(("lead", "follow"), s["src"]):
            tag = f"crowd_{s['id']}_{role}"
            method = s[f"{role}_method"]
            sub = bpy.data.collections.new(tag)
            (coll if method == "lbs" else src_coll).children.link(sub)
            rig = MCR.copy_rig(fl.dancers[src].rig, sub, f"{tag}_rig", T, frames[0] + s["d_frames"])
            copies.append({"rig": rig, "src": src, "d": s["d_frames"], "id": s["id"], "role": role})
            row = {"id": s["id"], "role": role, "src": src, "method": method, "fig": s[f"{role}_fig"],
                   "rig_fig": s[f"{role}_rig_fig"], "fit": s[f"{role}_fit"], "copy": rig.name}
            if method == "lbs":
                wr.dress(s[f"{role}_fig"], rig, sub, tag)
                row["outfit_hues"] = outf.tint(list(sub.objects))
                rigs[(s["id"], role)], colls[(s["id"], role)] = rig, sub
            else:
                c_p, r_p = rt.add(s[f"{role}_fig"], rig, coll, f"{tag}_own", scale=s[f"{role}_scale"])
                row["outfit_hues"] = outf.tint(list(c_p.objects))
                rigs[(s["id"], role)], colls[(s["id"], role)] = r_p, c_p
                row["item"] = rt.items[-1]
            used_figs.setdefault(s[f"{role}_fig"], []).append((s["cx"], s["cy"]))
            dancers.append(row)
    for p in BR.CFG["people"]["list"]:
        if p["who"] == CR["perimeter"]["swap_44"] and "table" in p:
            loc_ = BR.SEATS[(p["table"][0], p["table"][1], p["seat"])][0]
            used_figs.setdefault(p["who"], []).append((loc_[0], loc_[1]))
    per = MCR.perimeter("2015", L, used_figs)
    t2 = time.time()
    # the per-frame solve: meshes out of the viewport depsgraph (only the rigs evaluate), restored for the renders
    meshes = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_viewport]
    for o in meshes:
        o.hide_viewport = True
    items = rt.items
    names = [b.name for b in items[0]["rig"].data.bones] if items else []
    depth = MCR.bone_depths(items[0]["rig"]) if items else {}
    levels = max(depth.values()) + 1 if depth else 0
    for it in items:
        rs, rp = it["rig_s"], it["rig"]
        it["rest_s"] = {n: rs.data.bones[n].matrix_local.to_3x3().normalized().transposed() for n in names}
        it["rest_p"] = {n: rp.data.bones[n].matrix_local.to_3x3().normalized() for n in names}
        it["by_depth"] = [[n for n in names if depth[n] == L_] for L_ in range(levels)]
        it["hips_k"] = rp.data.bones[BN("Hips")].head_local.z / max(1e-6, rs.data.bones[BN("Hips")].head_local.z)
        it["ball_dz"] = {sd: it["scale"] * rp.data.bones[BN(sd + "ToeBase")].head_local.z -
                         rs.data.bones[BN(sd + "ToeBase")].head_local.z for sd in ("Left", "Right")}
        it["foot_vec"] = {sd: rp.data.bones[BN(sd + "ToeBase")].head_local - rp.data.bones[BN(sd + "Foot")].head_local
                          for sd in ("Left", "Right")}
        for pb in rp.pose.bones:
            pb.rotation_mode = "QUATERNION"
        it["scale0"] = {pb.name: Vector(pb.scale) for pb in rp.pose.bones}
    series = {it["tag"]: {n: (np.zeros((len(frames), 4)), np.zeros((len(frames), 3))) for n in names} for it in items}
    lbs_rigs = [c for c in copies if rigs[(c["id"], c["role"])] is c["rig"]]
    lbs_series = {c["rig"].name: {n: (np.zeros((len(frames), 4)), np.zeros((len(frames), 3))) for n in names}
                  for c in lbs_rigs}
    err_w = {}
    copy_kp = {c["rig"].name: np.zeros((len(frames), 18, 3)) for c in copies}
    copy_ball = {c["rig"].name: np.zeros((len(frames), 2, 3)) for c in copies}
    person_ball = {it["tag"]: np.zeros((len(frames), 2, 3)) for it in items}
    ts = time.time()
    for k, f in enumerate(frames):
        sc.frame_set(f)
        for c in copies:
            sources[c["src"]].pose(c["rig"], f + c["d"])
        bpy.context.view_layer.update()
        errs = solve_frame(items, depth, levels, first=(k == 0))
        for key, v in errs.items():
            err_w.setdefault(key, []).append(v)
        for it in items:
            for n in names:
                loc_, q, _ = it["rig"].pose.bones[n].matrix_basis.decompose()
                Q, Lc = series[it["tag"]][n]
                if k and np.dot(Q[k - 1], q) < 0:
                    q = -q
                Q[k], Lc[k] = q, loc_
            person_ball[it["tag"]][k] = balls(it["rig"])
        for c in lbs_rigs:
            for n in names:
                loc_, q, _ = c["rig"].pose.bones[n].matrix_basis.decompose()
                Q, Lc = lbs_series[c["rig"].name][n]
                if k and np.dot(Q[k - 1], q) < 0:
                    q = -q
                Q[k], Lc[k] = q, loc_
        for c in copies:
            copy_kp[c["rig"].name][k] = kp_of(c["rig"])
            copy_ball[c["rig"].name][k] = balls(c["rig"])
        if k % 20 == 0:
            print(f"M4TAKE solved frame {f} ({k + 1}/{len(frames)}), {time.time() - ts:.0f} s", flush=True)
    t3 = time.time()
    # key everything solved; the copies the people were posed from keep no animation (not rendered)
    for it in items:
        key_rig(it["rig"], series[it["tag"]], frames)
    for c in lbs_rigs:
        key_rig(c["rig"], lbs_series[c["rig"].name], frames)
    t4 = time.time()
    # the built bodies, every frame: the class, the instructor, every crowd body as keyed
    body = {f"class:{n}": d_.rig for n, d_ in fl.dancers.items()}
    for (cid, role), r_ in rigs.items():
        body[f"{cid}:{role}"] = r_
    K = {k_: np.zeros((len(frames), 18, 3)) for k_ in body}
    for k, f in enumerate(frames):
        sc.frame_set(f)
        for k_, r_ in body.items():
            K[k_][k] = kp_of(r_)
    t5 = time.time()
    # the checks
    fl_couple = {}
    kf = frames.index(CR["frame"]) if CR["frame"] in frames else len(frames) // 2   # the class's pairs as the layout's
    kps1716 = {n: K[f"class:{n}"][kf] for n in fl.dancers}
    for ld in [n for n in fl.dancers if n.startswith("lead")]:
        fo = min([n for n in fl.dancers if n.startswith("follow")],
                 key=lambda f_: np.linalg.norm(kps1716[f_][1][:2] - kps1716[ld][1][:2]))
        fl_couple[ld] = f"class_{ld}"
        fl_couple[fo] = f"class_{ld}"
    group = {}
    for k_ in K:
        a_, b_ = k_.split(":")
        group[k_] = fl_couple.get(b_, b_) if a_ == "class" else a_
    keys = list(K)
    caps = {k_: CL.caps_v(K[k_]) for k_ in keys}
    pairs = []
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            if group[keys[i]] == group[keys[j]]:
                continue
            if np.linalg.norm(K[keys[i]][:, 1, :2] - K[keys[j]][:, 1, :2], axis=1).min() > 2.6:
                continue
            A0, A1, ra = caps[keys[i]]
            B0, B1, rb = caps[keys[j]]
            dd = CL.seg_dist_v(A0[:, :, None], A1[:, :, None], B0[:, None], B1[:, None]) - ra[None, :, None] - rb[None, None, :]
            m = dd.reshape(len(frames), -1).min(1)
            pairs.append((float(m.min()), int(frames[int(m.argmin())]), keys[i], keys[j], int((m < CR["min_clear_m"]).sum())))
    pairs.sort()
    under = [p for p in pairs if p[0] < CR["min_clear_m"]]
    near = [p for p in pairs if 0.05 <= p[0] <= 0.20]
    # the feet: stance from the copy; the person's ball drifting or off its rest height
    feet = []
    fps = CFG["fps"]
    for it, row in [(r_["item"], r_) for r_ in dancers if "item" in r_]:
        cb = copy_ball[row["copy"]]
        pb_ = person_ball[it["tag"]]
        rz_c = rest_ball_z(it["rig_s"])
        rz_p = rest_ball_z(it["rig"])
        for s_ in range(2):
            h = cb[:, s_, 2] - rz_c[s_]
            v = np.r_[0.0, np.linalg.norm(np.diff(cb[:, s_, :2], axis=0), axis=1) * fps]
            st = (h < 0.03) & (v < 0.1)
            # stance runs
            i = 0
            while i < len(st):
                if not st[i]:
                    i += 1
                    continue
                j = i
                while j + 1 < len(st) and st[j + 1]:
                    j += 1
                if j - i + 1 >= 3:
                    seg = pb_[i:j + 1, s_]
                    cseg = cb[i:j + 1, s_]
                    drift = float(np.linalg.norm(seg[:, :2] - seg[0, :2], axis=1).max())
                    added = float(np.linalg.norm((seg[:, :2] - seg[0, :2]) - (cseg[:, :2] - cseg[0, :2]), axis=1).max())
                    off = float(np.abs(seg[:, 2] - rz_p[s_] - (cb[i:j + 1, s_, 2] - rz_c[s_])).max())
                    feet.append({"dancer": f"{row['id']}:{row['role']}", "foot": "LR"[s_], "frames": [frames[i], frames[j]],
                                 "drift_cm": round(drift * 100, 2), "added_cm": round(added * 100, 2),
                                 "off_floor_cm": round(off * 100, 2)})
                i = j + 1
    feet.sort(key=lambda r_: -max(r_["added_cm"], r_["off_floor_cm"]))
    # flagged: the retarget's own slide (the person's ball against the copy's over the stance) or float/sink over 1 cm;
    # the copy's own creep in a stance (the solve's feet under 0.1 m/s) is counted apart
    flagged = [r_ for r_ in feet if r_["added_cm"] > 1.0 or r_["off_floor_cm"] > 1.0]
    src_creep = [r_ for r_ in feet if r_["drift_cm"] > 1.0]
    ew = {}
    for (tag, e), v in err_w.items():
        cls = "wrist" if "Hand" in e else "ankle"
        ew.setdefault(cls, []).extend(v)
    retarget_K = {k_: K[k_] for k_ in K if not k_.startswith("class:") and
                  any(r_.get("item") and f"{r_['id']}:{r_['role']}" == k_ for r_ in dancers)}
    copy_K = {}
    for r_ in dancers:
        if r_.get("item"):
            copy_K[f"{r_['id']}:{r_['role']}"] = copy_kp[r_["copy"]]
    checks = {
        "frames": [frames[0], frames[-1]], "bodies": len(K),
        "clearance": {"pairs_under_2cm": len(under), "pair_frames_under": int(sum(p[4] for p in under)),
                      "near_misses_5_20cm": len(near),
                      "closest": [(round(p[0], 3), p[1], p[2], p[3]) for p in pairs[:15]]},
        "limb_jumps": {"copies (the solve's motion)": jumps(copy_K), "retargeted bodies": jumps(retarget_K)},
        "feet": {"stances": len(feet), "flagged": len(flagged), "worst": feet[:12],
                 "absolute_drift_over_1cm": len(src_creep),
                 "max_drift_cm": max([r_["drift_cm"] for r_ in feet] or [0]),
                 "max_added_cm": max([r_["added_cm"] for r_ in feet] or [0]),
                 "max_off_floor_cm": max([r_["off_floor_cm"] for r_ in feet] or [0])},
        "targets_cm": {c: {"max": round(max(v) * 100, 3), "p99": round(float(np.percentile(v, 99)) * 100, 3)}
                       for c, v in ew.items()},
    }
    OUT.mkdir(parents=True, exist_ok=True)
    skin_only = a.render and set(a.what.split(",")) <= {"skin", "people", "probe", "pose", "clean", "probe_e"}    # (a check's render: the floor's own outputs stay)
    jdir = OUT / "skin" if skin_only else OUT
    jdir.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(jdir / "joints.npz", frames=np.array(frames), names=np.array(keys),
                        **{f"kp_{i}": K[k_] for i, k_ in enumerate(keys)})
    (jdir / "checks.json").write_text(json.dumps(checks, indent=1))
    print("M4TAKE checks", json.dumps({k_: v for k_, v in checks.items() if k_ != "feet"}), flush=True)
    print("M4TAKE feet", json.dumps({"stances": len(feet), "flagged": len(flagged), "worst": feet[:4]}), flush=True)
    rep = {"frames": [frames[0], frames[-1]], "build_s": round(t1 - t0, 1), "crowd_s": round(t2 - t1, 1),
           "solve_s": round(t3 - t2, 1), "key_s": round(t4 - t3, 1), "export_s": round(t5 - t4, 1),
           "perimeter_added": len(per), "objects": len(bpy.data.objects),
           "dancers": [{k_: v for k_, v in r_.items() if k_ not in ("item",)} for r_ in dancers], "renders": {}}
    for o in meshes:
        o.hide_viewport = False
    if a.render:
        cam = info_b["cameras"][TK["camera"]]
        sc.camera = cam
        sc.frame_start, sc.frame_end = frames[0], frames[-1]
        what = a.what.split(",")
        fol = fl.dancers[TK["couple"][0]].rig
        if "depth" in what:
            t = time.time()
            haze = BR.OBJ.get("haze")
            if haze is not None:
                haze.hide_render = True
            sc.render.use_motion_blur = False
            cam.data.dof.use_dof = False
            D.render_settings(tuple(CFG["size"]), CFG["blender"]["depth"]["samples"])
            if TK.get("depth_knee"):
                depth_setup_knee(TK["depth_knee"])
            else:
                D.depth_setup({"render": {"depth_near": TK["depth_near"], "depth_far": TK["depth_far"]}})
            sc.render.filepath = str(OUT / "guides" / "depth") + "/"
            bpy.ops.render.render(animation=True)
            D.depth_clear()
            if haze is not None:
                haze.hide_render = False
            rep["renders"]["depth_s"] = round(time.time() - t, 1)
            print(f"M4TAKE depth {rep['renders']['depth_s']} s", flush=True)
        if "final" in what:
            t = time.time()
            F = CFG["blender"]["final"]
            BR.K.render_settings(tuple(CR["size"]), a.samples, BR.YEAR["exposure"])
            BR.K.bloom(**BR.CFG["look"]["bloom"])
            sc.render.image_settings.color_mode = "RGB"
            sc.render.use_motion_blur = F["motion_blur"]
            sc.render.motion_blur_shutter = F["shutter"]
            cd = cam.data
            cd.dof.use_dof = F["dof"]
            cd.dof.aperture_fstop = F["fstop"]
            ki = keys.index(f"class:{TK['couple'][0]}")
            for k, f in enumerate(frames):
                cd.dof.focus_distance = float(np.linalg.norm(np.array(cam.matrix_world.translation) - K[keys[ki]][k][0]))
                cd.dof.keyframe_insert("focus_distance", frame=f)
            sc.render.filepath = str(OUT / "final") + "/"
            bpy.ops.render.render(animation=True)
            rep["renders"]["final_s"] = round(time.time() - t, 1)
            print(f"M4TAKE final {rep['renders']['final_s']} s", flush=True)
        if "masks" in what:
            t = time.time()
            groups = {"main": [fl.dancers[n].coll for n in TK["couple"]]}
            # the hall's landmarks (decisions 47: the same place in every shot), the dancers in front of them holdouts
            room = [o for o in bpy.data.objects if o.type == "MESH" and any(o.name.startswith(p_) for p_ in TK["room_objects"])]
            pats = L["views"]["2015"]["patterns"]
            M = CL.cam_matrix(CL.BALL["cameras"][TK["camera"]])
            sys.path.insert(0, str(ROOT / "scripts"))
            import m4_camera as MC
            made = {}
            for f in [frames[0] + i for i in TK["keys"].values() if frames[0] + i <= frames[-1]]:
                k = frames.index(f)
                mixed = []
                for cid, pat in pats.items():
                    if pat == "MW":
                        continue
                    tall = 0.0
                    for role in ("lead", "follow"):
                        px, z = MC.project(K[f"{cid}:{role}"][k][:14], M, CL.BALL["cameras"][TK["camera"]]["lens"],
                                           tuple(CFG["size"]))
                        if (z > 0.2).all():
                            tall = max(tall, float(px[:, 1].max() - px[:, 1].min()))
                    if tall >= TK["mask_min_px"]:
                        mixed += [colls[(cid, "lead")], colls[(cid, "follow")]]
                        made.setdefault(f, []).append(cid)
                groups["mixed"] = mixed
                groups["room"] = None
                for gname, cls in groups.items():
                    keep = {o.name for o in room} if cls is None else {o.name for c in cls for o in c.all_objects}
                    for o in bpy.data.objects:
                        if o.type in ("MESH", "META") and o.name not in keep:
                            o.is_holdout = True
                    haze = BR.OBJ.get("haze")
                    if haze is not None:
                        haze.hide_render = True
                    sc.compositing_node_group = None
                    sc.render.use_motion_blur = False
                    cam.data.dof.use_dof = False
                    D.render_settings(tuple(CFG["size"]), 4)
                    sc.render.film_transparent = True
                    sc.render.image_settings.color_mode = "RGBA"
                    sc.frame_set(f)
                    sc.render.filepath = str(OUT / "masks" / f"{gname}_{f:04d}.png")
                    bpy.ops.render.render(write_still=True)
                    for o in bpy.data.objects:
                        o.is_holdout = False
                    sc.render.film_transparent = False
                    if haze is not None:
                        haze.hide_render = False
            rep["renders"]["masks_s"] = round(time.time() - t, 1)
            rep["renders"]["mixed_in_masks"] = {str(k_): v for k_, v in made.items()}
            print(f"M4TAKE masks {rep['renders']['masks_s']} s: {made}", flush=True)
        if "take_f" in what:
            t = time.time()
            rep["renders"]["take_f"] = render_take_f(sc, info_b, frames, body, K, keys, a)
            print(f"M4TAKE take_f {time.time() - t:.1f} s", flush=True)
        if "probe_e" in what:
            t = time.time()
            rep["renders"]["probe_e"] = render_probe_e(sc, info_b, frames, body, K, keys, a)
            print(f"M4TAKE probe_e {time.time() - t:.1f} s", flush=True)
        if "clean" in what:
            t = time.time()
            rep["renders"]["clean"] = render_clean(sc, info_b, frames, body, K, keys, a)
            print(f"M4TAKE clean {time.time() - t:.1f} s", flush=True)
        if "pose" in what:
            t = time.time()
            rep["renders"]["pose"] = render_pose(sc, info_b, frames, body, a)
            print(f"M4TAKE pose {time.time() - t:.1f} s", flush=True)
        if "probe" in what:
            t = time.time()
            rep["renders"]["probe"] = render_probe(sc, info_b, frames, body, K, keys, a)
            rep["renders"]["probe_s"] = round(time.time() - t, 1)
            print(f"M4TAKE probe {rep['renders']['probe_s']} s", flush=True)
        if "people" in what:          # before the skin render: both recolour the scene
            t = time.time()
            at = [frames[0] + i for i in TK["keys"].values() if frames[0] + i <= frames[-1]]
            rep["renders"]["people"] = render_skin(sc, cam, frames, body, full=True, at=at)
            rep["renders"]["people_s"] = round(time.time() - t, 1)
            print(f"M4TAKE people {rep['renders']['people_s']} s: {rep['renders']['people']}", flush=True)
        if "skin" in what:
            t = time.time()
            rep["renders"]["skin"] = render_skin(sc, cam, frames, body)
            rep["renders"]["skin_s"] = round(time.time() - t, 1)
            print(f"M4TAKE skin {rep['renders']['skin_s']} s: {rep['renders']['skin']}", flush=True)
    rep["total_s"] = round(time.time() - t0, 1)
    rep_name = "blender_skin.json" if skin_only else "blender.json" if a.render else "blender_solve.json"
    if a.render and "take_f" in a.what.split(","):
        rep_name = f"blender_take_f_{(a.range or 'all').replace(':', '-')}.json"
    (jdir / rep_name).write_text(
        json.dumps(rep, indent=1))
    print("M4TAKE done", json.dumps({k_: v for k_, v in rep.items() if k_ != "dancers"}), flush=True)


if __name__ == "__main__":
    main()
