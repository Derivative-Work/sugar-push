"""M3 dance rig, part 2: library people as local rigs, posed per frame by FK and two-bone IK from the choreography
(blender/dance_steps.py), keyed as quaternions; their joints for the pose guides; the checks.

Copied in from All Systems Operational (MIT; ../all-systems-operational at commit 701009f), adapted, not imported:
- class Body (FK from rest matrices plus a basis per bone, analytic two-bone IK, hand axes and wrist limits with the
  palm normal and finger flexion measured on the library meshes): blender/perf.py, commit 701009f.
- Rec (per-frame quaternions to F-curves) from blender/perf.py; key_series (Blender 5 layered actions) from
  blender/coverage.py, commit 701009f.
- local copies of a linked person (rig plus meshes sharing the library's mesh data, the library's loop dropped):
  own_copy in blender/perf.py and variant in blender/poses.py, commit 701009f.
- linking the library (fig_<person>_<pose> collections): load_people in blender/aso_kit.py, commit 701009f.
- arm spheres against the body's own meshes split by bone weight (the hand/forearm collision check): blender/contact.py,
  commit 701009f; here also against the partner's body, plus capsules for every limb between partners.
New here: the dancer's lower body (feet planted from the choreography's floor points, the hips riding the legs, a
soft-knee dip after each weight step), the lean and twist through the spine, the arms to connection points shared by
both partners (elastic: placed where both arms are equally extended), free-arm styles, the head's look, and the
joints for OpenPose-style guides (COCO-18 body, feet, hands; face points measured on each person's mesh).
All solving is in each rig's armature space, and every rig sits at the world origin unrotated, so armature space is
config/world.json's frame.
Second pass: measurements on the meshes (face points, hip width, the contact parts) read each person's shape through
rest_co() (the body mesh's shape keys applied). The first pass read the raw vertices, which hold MakeHuman's basis
shape, so its contact meshes and hip widths were the basis body's for everyone, and the recast leads (figs 26 and
34, 1.99 and 2.07 m) broke its face measurement.
"""
import json
import math
from pathlib import Path

import bpy
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
FIGS = ROOT / "assets" / "figures" / "figures.blend"
P = "mixamorig:"


def bn(b):
    return b if b.startswith(P) else P + b


# ---------------------------------------------------------------- the library (aso_kit.py load_people, 701009f)

def link_people(people, pose="stand"):
    """Link fig_<nn>_<pose> for each person index; returns {person: collection}."""
    want = {f"fig_{p:02d}_{pose}" for p in people}
    have = {c.name: c for c in bpy.data.collections if c.name in want and c.library is not None}
    need = sorted(want - set(have))
    if need:
        with bpy.data.libraries.load(str(FIGS), link=True) as (src, dst):
            dst.collections = [c for c in src.collections if c in need]
        for c in dst.collections:
            have[c.name] = c
    return {int(n.split("_")[1]): c for n, c in have.items()}


def local_copy(src, name, parent):
    """A local copy of a linked person collection: its rig (an object of its own, the library's motion loop dropped)
    and its meshes (local objects sharing the library's mesh data, their Armature modifiers on the copied rig), in a
    new collection under parent. (perf.py own_copy / poses.py variant, 701009f.)"""
    coll = bpy.data.collections.new(name)
    parent.children.link(coll)
    m = {o: o.copy() for o in src.objects}
    for o, c in m.items():
        coll.objects.link(c)
        if o.parent in m:
            c.parent = m[o.parent]
        for md in getattr(c, "modifiers", []):
            if md.type == "ARMATURE" and md.object in m:
                md.object = m[md.object]
    rig = next(c for c in m.values() if c.type == "ARMATURE")
    rig.name = f"{name}_rig"
    if rig.animation_data:
        rig.animation_data.action = None
    rig.matrix_world = Matrix.Identity(4)
    for k in src.keys():
        coll[k] = src[k]
    return coll, rig


# ---------------------------------------------------------------- F-curves (coverage.py key_series, 701009f)

def _fcurves(act):
    if hasattr(act, "fcurves") and len(getattr(act, "fcurves", [])):
        return list(act.fcurves)
    out = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for bag in strip.channelbags:
                out += list(bag.fcurves)
    return out


def key_series(idb, path, index, frames, values, interp="LINEAR"):
    """Replace one channel's keys with a value per frame."""
    ad = idb.animation_data or idb.animation_data_create()
    if ad.action is None:
        ad.action = bpy.data.actions.new(f"dance_{idb.name}")
    act = ad.action
    for fc in _fcurves(act):
        if fc.data_path == path and fc.array_index == index:
            for layer in act.layers:
                for strip in layer.strips:
                    for cb in strip.channelbags:
                        if fc in list(cb.fcurves):
                            cb.fcurves.remove(fc)
            break
    fc = act.fcurve_ensure_for_datablock(idb, path, index=index)
    n = len(frames)
    fc.keyframe_points.add(n)
    co = np.empty(2 * n, np.float32)
    co[0::2] = frames
    co[1::2] = values
    fc.keyframe_points.foreach_set("co", co)
    lin = bpy.types.Keyframe.bl_rna.properties["interpolation"].enum_items[interp].value
    fc.keyframe_points.foreach_set("interpolation", [lin] * n)
    fc.update()
    return fc


# ---------------------------------------------------------------- the body (perf.py class Body, 701009f)

def flex_matrix(side, finger, deg):
    """The local rotation that flexes a finger joint by deg toward the palm: fingers about Z (- on the left hand, +
    on the right), the thumb about -X (measured on the library meshes; perf.py)."""
    if finger == "Thumb":
        return Matrix.Rotation(math.radians(-deg), 4, "X")
    return Matrix.Rotation(math.radians(-deg if side == "Left" else deg), 4, "Z")


# Wrist limits (degrees), perf.py: flexion and extension within 25, ulnar deviation 15, radial 10; the forearm turns
# at most TWIST_MAX from the rig's rest, so the palm's facing comes from the forearm, not a twisted wrist.
WRIST = {"flex": 25.0, "ext": 25.0, "uln": 15.0, "rad": 10.0}
TWIST_MAX = 175.0
WRIST_STEP_DEG = 15.0       # the most a wrist's flexion or deviation changes from one frame to the next, the nearer way round
# (degrees; 0: no limit. Round 21: a hand asked to point past the back of the wrist flipped from full extension to full
# flexion in a frame, his hand on her back as the whip's hold formed, the wrist 5 to 8 cm)
TWIST_STEP = 24.0            # the most a forearm's twist changes from one frame to the next (degrees; 720 deg/s)


class Body:
    def __init__(self, rig):
        self.rig = rig
        bones = rig.data.bones
        self.rest = {b.name: b.matrix_local.copy() for b in bones}
        self.rinv = {k: v.inverted() for k, v in self.rest.items()}
        self.par = {b.name: (b.parent.name if b.parent else None) for b in bones}
        self.len = {b.name: b.length for b in bones}
        self.base = {b.name: Matrix.Identity(4) for b in bones}       # the rest pose (A-pose), not the library's
        self.basis = dict(self.base)
        self.memo = {}
        self.memo_static = {}
        # bones lengthened by a static pose scale along Y (the arms, scale_arms()), and bones that do not inherit
        # their parent's scale (Blender's inherit_scale NONE: the head follows the parent's scaled tail, the
        # orientation the parent's rotation only)
        sc = json.loads(rig.get("dance_bone_scale", "{}"))
        self.bscale = {bn(k): float(v) for k, v in sc.items()}
        self.S = {b: Matrix.Diagonal((1.0, s, 1.0, 1.0)) for b, s in self.bscale.items()}
        self.Sinv = {b: m.inverted() for b, m in self.S.items()}
        self.noinh = {b.name for b in bones if b.inherit_scale == "NONE"}
        self.slen = {b: L * self.bscale.get(b, 1.0) for b, L in self.len.items()}

    def reset(self, to=None):
        self.basis = dict(to if to is not None else self.base)
        self.memo = {}
        # each forearm's twist as the last frame left it (`hand_to`)
        self.twist_last = dict(getattr(self, "twist_now", {}))
        self.wrist_last = dict(getattr(self, "wrist_now", {}))

    def keep(self):
        self.base = dict(self.basis)

    def _par(self, b):
        """The bone's parent space (Blender's BKE_bone_parent_transform for inherit_scale FULL or NONE)."""
        p = self.par[b]
        if p is None:
            return self.rest[b]
        offs = self.rinv[p] @ self.rest[b]
        Mp = self.M(p)
        if b in self.noinh:
            R = Mp.to_3x3().normalized().to_4x4()
            R.translation = Mp.translation
            m = R @ offs
            m.translation = (Mp @ offs).translation
            return m
        return Mp @ offs

    def M(self, b):
        b = bn(b)
        m = self.memo.get(b)
        if m is None:
            par = self._par(b)
            if b in self.noinh:
                m = par.to_3x3().to_4x4() @ self.basis[b]
                m.translation = par.translation
            else:
                m = par @ self.basis[b]
            if b in self.S:
                m = m @ self.S[b]
            self.memo[b] = m
        return m

    def head(self, b):
        return self.M(b).translation.copy()

    def tail(self, b):
        b = bn(b)
        return self.M(b) @ Vector((0, self.len[b], 0))

    def mid(self, b):
        return (self.head(b) + self.tail(b)) / 2

    def _dirty(self, b):
        """Drop the memo of b and everything below it."""
        b = bn(b)
        kids = self.memo_static.get(("kids", b))
        if kids is None:
            kids = [x for x in self.par if self._under(x, b)]
            self.memo_static[("kids", b)] = kids
        for k in kids:
            self.memo.pop(k, None)

    def _under(self, x, b):
        while x is not None:
            if x == b:
                return True
            x = self.par[x]
        return False

    def set_M(self, b, Mdes):
        b = bn(b)
        par = self._par(b)
        Md = Mdes @ self.Sinv[b] if b in self.S else Mdes
        if b in self.noinh:
            # the head is fixed by the parent: only the orientation is the bone's own
            self.basis[b] = (par.to_3x3().inverted() @ Md.to_3x3()).to_4x4()
        else:
            self.basis[b] = par.inverted() @ Md
        self._dirty(b)

    def turn(self, b, q, about=None):
        """Rotate bone b (and its children) by armature-space rotation q about its head (or `about`)."""
        M0 = self.M(b)
        c = M0.translation if about is None else Vector(about)
        R = q.to_matrix().to_4x4()
        self.set_M(b, Matrix.Translation(c) @ R @ Matrix.Translation(-c) @ M0)

    def aim(self, b, d):
        """Turn b (minimal rotation) so its head-to-tail axis points along d."""
        M0 = self.M(b)
        y0 = M0.col[1].xyz.normalized()
        q = y0.rotation_difference(Vector(d).normalized())
        m = (q.to_matrix() @ M0.to_3x3()).to_4x4()
        m.translation = M0.translation
        self.set_M(b, m)

    def orient(self, b, R3):
        M0 = self.M(b)
        m = R3.to_4x4()
        m.translation = M0.translation
        self.set_M(b, m)

    def two_bone(self, b1, b2, target, pole, reach=1.0):
        """Solve b1-b2 so b2's tail reaches target (clamped to reach x the chain's length), the middle joint toward
        pole. Returns (middle joint, wanted distance / chain length)."""
        b1, b2 = bn(b1), bn(b2)
        S = self.head(b1)
        L1, L2 = self.slen[b1], self.slen[b2]
        d = Vector(target) - S
        ratio = d.length / (L1 + L2)
        dl = min(max(d.length, abs(L1 - L2) + 1e-3), reach * (L1 + L2) - 1e-4)
        u = d.normalized()
        a = (L1 * L1 - L2 * L2 + dl * dl) / (2 * dl)
        h = math.sqrt(max(L1 * L1 - a * a, 0.0))
        n = Vector(pole) - S
        n = n - u * n.dot(u)
        n = n.normalized() if n.length > 1e-6 else Vector((0, -1, 0))
        Kn = S + u * a + n * h
        self.aim(b1, Kn - S)
        self.aim(b2, S + u * dl - self.head(b2))
        return Kn, ratio

    def flex(self, side, finger, k, deg):
        b = bn(f"{side}Hand{finger}{k}")
        self.basis[b] = self.basis[b] @ flex_matrix(side, finger, deg)
        self._dirty(b)

    def curl(self, side, deg, thumb=None, fingers=("Index", "Middle", "Ring", "Pinky")):
        for f in fingers:
            for k in (1, 2, 3):
                self.flex(side, f, k, deg)
        if thumb is not None:
            for k in (2, 3):
                self.flex(side, "Thumb", k, thumb)

    def hand_axes(self, side):
        """(rel, n_loc, t_loc): the hand's rest orientation in the forearm's frame, and the palm normal (out of the
        palm) and the thumb-side axis in the hand bone's own frame. Palm side verified on the mesh in perf.py: the
        palm normal is t x y for the right hand and y x t for the left."""
        k = ("axes", side)
        v = self.memo_static.get(k)
        if v is not None:
            return v
        Rh = self.rest[bn(f"{side}Hand")].to_3x3()
        Rf = self.rest[bn(f"{side}ForeArm")].to_3x3()
        y = Rh.col[1].normalized()
        t = self.rest[bn(f"{side}HandIndex1")].translation - self.rest[bn(f"{side}HandPinky1")].translation
        t = (t - y * t.dot(y)).normalized()
        n = y.cross(t) if side == "Left" else t.cross(y)
        Rhi = Rh.inverted()
        v = (Rf.inverted() @ Rh, (Rhi @ n).normalized(), (Rhi @ t).normalized())
        self.memo_static[k] = v
        return v

    def neutral(self, side):
        rel, nl, tl = self.hand_axes(side)
        R = self.M(f"{side}ForeArm").to_3x3().normalized() @ rel
        return R.col[1].normalized(), (R @ nl).normalized(), (R @ tl).normalized(), R

    def palm(self, side):
        _, nl, tl = self.hand_axes(side)
        R = self.M(f"{side}Hand").to_3x3()
        return R.col[1].normalized(), (R @ nl).normalized(), (R @ tl).normalized()

    def wrist_angles(self, side):
        y0, n0, t0, R0 = self.neutral(side)
        y, n, t = self.palm(side)
        f = math.degrees(math.atan2(y.dot(n0), y.dot(y0)))
        d = math.degrees(math.atan2(y.dot(t0), y.dot(y0)))
        q = (R0.inverted() @ self.M(f"{side}Hand").to_3x3()).to_quaternion()
        r = math.degrees(2 * math.atan2(q.y, q.w))
        r = (r + 180) % 360 - 180
        return f, d, r

    def forearm_twist(self, side):
        q = self.basis[bn(f"{side}ForeArm")].to_quaternion()
        r = math.degrees(2 * math.atan2(q.y, q.w))
        return (r + 180) % 360 - 180

    def hand_to(self, side, y_des, n_des=None, lim=None, twist_max=None):
        """perf.py hand_to: the forearm turns about its axis (up to twist_max from rest) so the palm faces n_des as
        nearly as it can, then the hand bends toward y_des within the wrist limits."""
        lim = WRIST if lim is None else lim
        tmax = TWIST_MAX if twist_max is None else twist_max
        fa = bn(f"{side}ForeArm")
        a = self.M(fa).col[1].xyz.normalized()
        y_des = Vector(y_des).normalized()
        if n_des is not None:
            m = self.basis[fa]
            q = m.to_quaternion()
            qt = Quaternion((q.w, 0.0, q.y, 0.0))
            if qt.magnitude > 1e-9:
                qt.normalize()
                sw = (q @ qt.inverted()).to_matrix().to_4x4()
                sw.translation = m.translation
                self.basis[fa] = sw
                self._dirty(fa)
            _, n0, _, _ = self.neutral(side)
            nd = Vector(n_des)
            pe_ = (getattr(self, "palm_ext", None) or {}).get(side, 0.0)
            if pe_ > 0.0:
                # (a palm laid on a palm, the fingers up from a level forearm: the forearm turned to where the wrist's own bending
                # from it to the fingers brings the palm round; by its bare projection the palm stood sideways; round 41i)
                nd = nd.lerp(a.rotation_difference(y_des).inverted() @ nd, pe_)
            p0 = n0 - a * n0.dot(a)
            p1 = nd - a * nd.dot(a)
            if p0.length > 1e-6 and p1.length > 1e-6:
                ang = math.degrees(p0.angle(p1))
                if p0.cross(p1).dot(a) < 0:
                    ang = -ang
                cur = self.forearm_twist(side)
                tgt = cur + ang
                prev = getattr(self, "twist_last", {}).get(side)
                if prev is not None:
                    # the same palm direction the nearer way round from where the forearm was, and no faster than a
                    # forearm turns: a palm direction passing behind the forearm flipped the twist from one end of
                    # its range to the other in a frame, and the wrist with it (round 12: his hand coming onto her
                    # back, 3 to 5 cm jumps)
                    dt_ = (tgt - prev + 180.0) % 360.0 - 180.0
                    if side in getattr(self, "twist_wrap", ()) and abs(prev + dt_) > tmax:
                        # (round 41f, twist_wrap: where the nearer way round ends past the forearm's range, the other way: it stayed
                        # at the end of the range with the hand backwards, his palm's back on her)
                        dt_ = (tgt + 180.0) % 360.0 - 180.0 - prev
                    tgt = prev + max(-TWIST_STEP, min(TWIST_STEP, dt_))
                new = max(-tmax, min(tmax, tgt))
                if not hasattr(self, "twist_now"):
                    self.twist_now = {}
                self.twist_now[side] = new
                self.basis[fa] = self.basis[fa] @ Matrix.Rotation(math.radians(new - cur), 4, "Y")
                self._dirty(fa)
        y0, n0, t0, R0 = self.neutral(side)
        f = math.degrees(math.atan2(y_des.dot(n0), y_des.dot(y0)))
        d = math.degrees(math.atan2(y_des.dot(t0), y_des.dot(y0)))
        if WRIST_STEP_DEG > 0:
            pw_ = getattr(self, "wrist_last", {}).get(side)
            if pw_ is not None:
                # (from where the wrist was last frame, the nearer way round, by at most WRIST_STEP_DEG)
                f = pw_[0] + max(-WRIST_STEP_DEG, min(WRIST_STEP_DEG, (f - pw_[0] + 180.0) % 360.0 - 180.0))
                d = pw_[1] + max(-WRIST_STEP_DEG, min(WRIST_STEP_DEG, (d - pw_[1] + 180.0) % 360.0 - 180.0))
        f = max(-lim["ext"], min(lim["flex"], f))
        d = max(-lim["uln"], min(lim["rad"], d))
        if not hasattr(self, "wrist_now"):
            self.wrist_now = {}
        self.wrist_now[side] = (f, d)
        y = (y0 + n0 * math.tan(math.radians(f)) + t0 * math.tan(math.radians(d))).normalized()
        R = y0.rotation_difference(y).to_matrix() @ R0
        self.orient(f"{side}Hand", R)
        return f, d

    def palm_point(self, side, off=0.018):
        """The palm's surface centre (between the wrist and the middle finger's root, `off` out of the palm)."""
        _, n, _ = self.palm(side)
        return (self.head(f"{side}Hand") + self.head(f"{side}HandMiddle1")) / 2 + n * off


KEYED = ["Hips", "Spine", "Spine1", "Spine2", "Neck", "Head", "LeftShoulder", "RightShoulder"] + \
    [f"{s}{b}" for s in ("Left", "Right") for b in ("Arm", "ForeArm", "Hand")] + \
    [f"{s}{b}" for s in ("Left", "Right") for b in ("UpLeg", "Leg", "Foot", "ToeBase")]


class Rec:
    """Collects the keyed bones' bases per frame and writes them as quaternion (and Hips location) F-curves
    (perf.py Rec, 701009f)."""

    def __init__(self, body, bones=KEYED, loc=("Hips",)):
        self.body = body
        self.bones = [bn(b) for b in bones if bn(b) in body.rest]
        self.loc = [bn(b) for b in loc]
        self.q = {b: [] for b in self.bones}
        self.l = {b: [] for b in self.loc}

    def add(self):
        for b in self.bones:
            q = self.body.basis[b].to_quaternion()
            if self.q[b] and np.dot(self.q[b][-1], q) < 0:
                q = -q
            self.q[b].append(tuple(q))
        for b in self.loc:
            self.l[b].append(tuple(self.body.basis[b].translation))

    def write(self, frames):
        rig = self.body.rig
        if rig.animation_data:
            rig.animation_data.action = None
        for b in self.bones:
            rig.pose.bones[b].rotation_mode = "QUATERNION"
            arr = np.array(self.q[b])
            for i in range(4):
                key_series(rig, f'pose.bones["{b}"].rotation_quaternion', i, frames, arr[:, i])
        for b in self.loc:
            arr = np.array(self.l[b])
            for i in range(3):
                key_series(rig, f'pose.bones["{b}"].location', i, frames, arr[:, i])


def apply_static(body, bones):
    """Bones not keyed but posed once (finger curls): set on the rig directly (perf.py, 701009f)."""
    rig = body.rig
    for b in bones:
        b = bn(b)
        pb = rig.pose.bones.get(b)
        if pb is not None:
            pb.rotation_mode = "QUATERNION"
            pb.matrix_basis = body.basis[b]


FINGERS = [f"{s}Hand{f}{k}" for s in ("Left", "Right") for f in ("Index", "Middle", "Ring", "Pinky", "Thumb")
           for k in (1, 2, 3)]


# ---------------------------------------------------------------- measurements on the rest rig and mesh

def rest_co(o):
    """World rest coordinates of a mesh's vertices (n x 3, the mesh's own vertex order) with its shape keys applied
    (relative keys at their stored values), not deformed by the rig. The library's body meshes keep the MakeHuman
    basis shape in their raw vertices and each person's shape in shape keys (fig 26 is 1.9 m tall, its raw body
    1.67 m), so raw coordinates are only right for the fitted proxies (clothes, eyes, hair)."""
    me = o.data
    n = len(me.vertices)
    co = np.empty(n * 3)
    me.vertices.foreach_get("co", co)
    sk = me.shape_keys
    if sk is not None and len(sk.key_blocks) > 1 and sk.use_relative:
        kco = {}

        def get(kb):
            if kb.name not in kco:
                a = np.empty(n * 3)
                kb.data.foreach_get("co", a)
                kco[kb.name] = a
            return kco[kb.name]
        ref = sk.reference_key
        out = get(ref).copy()
        for kb in sk.key_blocks:
            if kb == ref or kb.mute or abs(kb.value) < 1e-6:
                continue
            out += kb.value * (get(kb) - get(kb.relative_key))
        co = out
    co = co.reshape(-1, 3)
    M = np.array(o.matrix_world)
    return co @ M[:3, :3].T + M[:3, 3]


def body_mesh(coll):
    for o in coll.objects:
        if o.type == "MESH" and any(m.type == "MASK" for m in o.modifiers):
            return o
    return None


def arm_length(body):
    """Shoulder joint to the palm's centre (m), the bones as they are (scaled or not)."""
    R = body.rest
    wrist_palm = (R[bn("LeftHand")].translation - 0.5 * (R[bn("LeftHand")].translation +
                                                         R[bn("LeftHandMiddle1")].translation)).length
    return body.slen[bn("LeftArm")] + body.slen[bn("LeftForeArm")] + wrist_palm


def scale_arms(rig, body, prop):
    """Correct the library's short arms to adult-average proportions on this local copy (the library file is not
    touched): the upper arm and the forearm reach prop["upper"] and prop["fore"] of the person's height (Drillis and
    Contini's table: 0.186 H and 0.146 H) by a static pose scale along each bone; the armature data becomes a local
    copy so the forearm and the hand stop inheriting the scale (they move to the lengthened bone's tail, keep their
    own size). Returns {bone: scale}, stored on the rig for Body()."""
    H = body.tail("Head").z + 0.02
    if rig.data.library is not None or rig.data.users > 1:
        rig.data = rig.data.copy()
    out = {}
    for side in ("Left", "Right"):
        for bone, key in (("Arm", "upper"), ("ForeArm", "fore")):
            b = bn(side + bone)
            s = prop[key] * H / body.len[b]
            out[b] = round(float(s), 4)
            rig.pose.bones[b].scale = (1.0, s, 1.0)
        for child in ("ForeArm", "Hand"):
            rig.data.bones[bn(side + child)].inherit_scale = "NONE"
    rig["dance_bone_scale"] = json.dumps(out)
    return out


def measure(coll, rig, body):
    """Sizes the choreography needs (hips and shoulder height, arm reach) and the rest-frame points for the
    guides: foot (ankle, ball, heel, toe tips) and face (nose, eyes, ears) measured on this person's meshes."""
    R = body.rest
    d = {}
    d["hips_z"] = R[bn("Hips")].translation.z
    d["shoulder_z"] = 0.5 * (R[bn("LeftArm")].translation.z + R[bn("RightArm")].translation.z)
    d["arm"] = arm_length(body)
    d["upper_arm"] = body.slen[bn("LeftArm")]
    d["forearm"] = body.slen[bn("LeftForeArm")]
    d["height"] = body.tail("Head").z + 0.02
    d["leg"] = body.len[bn("LeftUpLeg")] + body.len[bn("LeftLeg")]
    d["hip_w"] = hip_half_width(coll, d["hips_z"])
    # foot points per side (armature rest frame)
    feet = {}
    for s, sg in (("Left", 1.0), ("Right", -1.0)):
        A0 = R[bn(f"{s}Foot")].translation.copy()
        B = R[bn(f"{s}ToeBase")].translation.copy()
        T = body.tail(f"{s}ToeBase")
        ball = Vector((B.x, B.y, 0.0))
        heel = Vector((A0.x, A0.y + 0.055, 0.0))
        ref = (ball + heel) / 2
        big = Vector((T.x - sg * 0.022, T.y, 0.02))
        small = Vector((T.x + sg * 0.03, T.y + 0.035, 0.02))
        feet[s] = {"ankle": A0, "ball": ball, "heel": heel, "ref": ref, "big": big, "small": small,
                   "heel_kp": Vector((A0.x, A0.y + 0.06, 0.025))}
    d["feet"] = feet
    # face points from the meshes at rest
    eyes = next((o for o in coll.objects if o.type == "MESH" and "low-poly" in o.name), None)
    bm = body_mesh(coll)
    face = {}
    Mh = R[bn("Head")]
    hd = Mh.translation
    if eyes is not None:
        co = np.array([tuple(eyes.matrix_world @ v.co) for v in eyes.data.vertices])
        L = co[co[:, 0] > 0].mean(0)
        Rr = co[co[:, 0] < 0].mean(0)
        face["LEye"] = Vector(L) + Vector((0, -0.012, 0))
        face["REye"] = Vector(Rr) + Vector((0, -0.012, 0))
        ez = 0.5 * (L[2] + Rr[2])
    else:
        ez = hd.z + 0.09
        face["LEye"] = Vector((0.032, hd.y - 0.09, ez))
        face["REye"] = Vector((-0.032, hd.y - 0.09, ez))
    if bm is not None:
        gi = bm.vertex_groups.get("body")
        wco = rest_co(bm)
        keep = []
        for v in bm.data.vertices:
            if gi is not None and not any(g.group == gi.index and g.weight > 0.5 for g in v.groups):
                continue
            keep.append(v.index)
        pts = wco[keep] if keep else np.zeros((0, 3))
        pts = pts[pts[:, 2] > ez - 0.12] if len(pts) else pts
        if len(pts):
            band = pts[(pts[:, 2] > ez - 0.075) & (pts[:, 2] < ez - 0.01) & (np.abs(pts[:, 0]) < 0.02)]
            if len(band):
                face["Nose"] = Vector(band[np.argmin(band[:, 1])])
            ear = pts[(pts[:, 2] > ez - 0.045) & (pts[:, 2] < ez + 0.005) & (np.abs(pts[:, 1] - (hd.y + 0.0)) < 0.06)]
            if len(ear):
                face["LEar"] = Vector(ear[np.argmax(ear[:, 0])])
                face["REar"] = Vector(ear[np.argmin(ear[:, 0])])
    face.setdefault("Nose", Vector((0, hd.y - 0.11, ez - 0.04)))
    face.setdefault("LEar", Vector((0.075, hd.y, ez - 0.02)))
    face.setdefault("REar", Vector((-0.075, hd.y, ez - 0.02)))
    d["face"] = {k: Mh.inverted() @ v for k, v in face.items()}       # in the Head bone's rest frame
    d["feet_local"] = {s: {k: R[bn(f"{s}Foot")].inverted() @ v for k, v in f.items()} for s, f in feet.items()}
    return d


def hip_half_width(coll, hz):
    """Half the hips' width at rest (body and clothes vertices that move with the hips or thighs, from 0.15 below
    the hip joints to 0.08 above), for where free hands hang clear of them."""
    w = 0.17
    for o in coll.objects:
        if o.type != "MESH" or o.hide_render:
            continue
        gi = {g.index: g.name[len(P):] for g in o.vertex_groups if g.name.startswith(P)}
        if not gi:
            continue
        wco = rest_co(o)
        for v in o.data.vertices:
            gg = [g for g in v.groups if g.group in gi]
            if not gg or gi[max(gg, key=lambda g: g.weight).group] not in ("Hips", "LeftUpLeg", "RightUpLeg"):
                continue
            c = wco[v.index]
            if hz - 0.15 < c[2] < hz + 0.08:
                w = max(w, abs(float(c[0])))
    return w


# ---------------------------------------------------------------- keypoints (OpenPose order)

COCO18 = ["Nose", "Neck", "RShoulder", "RElbow", "RWrist", "LShoulder", "LElbow", "LWrist", "RHip", "RKnee", "RAnkle",
          "LHip", "LKnee", "LAnkle", "REye", "LEye", "REar", "LEar"]
FEET6 = ["LBigToe", "LSmallToe", "LHeel", "RBigToe", "RSmallToe", "RHeel"]
HAND21 = ["Wrist"] + [f"{f}{k}" for f in ("Thumb", "Index", "Middle", "Ring", "Pinky") for k in (1, 2, 3, 4)]


def keypoints(body, dims):
    """(body 18 x 3, feet 6 x 3, left hand 21 x 3, right hand 21 x 3) in world space, OpenPose order."""
    H = lambda b: body.head(b)
    face = {k: body.M("Head") @ v for k, v in dims["face"].items()}
    sh_mid = (H("LeftArm") + H("RightArm")) / 2
    neck = sh_mid * 0.6 + H("Neck") * 0.4
    b = [face["Nose"], neck, H("RightArm"), H("RightForeArm"), H("RightHand"), H("LeftArm"), H("LeftForeArm"),
         H("LeftHand"), H("RightUpLeg"), H("RightLeg"), H("RightFoot"), H("LeftUpLeg"), H("LeftLeg"), H("LeftFoot"),
         face["REye"], face["LEye"], face["REar"], face["LEar"]]
    ft = []
    for s in ("Left", "Right"):
        Mf = body.M(f"{s}Foot")
        fl = dims["feet_local"][s]
        # toes ride the toe bone when it bends: take them from the toe bone's frame
        Mt = body.M(f"{s}ToeBase")
        Rt = body.rest[bn(f"{s}ToeBase")]
        Rf = body.rest[bn(f"{s}Foot")]
        big = Mt @ (Rt.inverted() @ (Rf @ fl["big"]))
        small = Mt @ (Rt.inverted() @ (Rf @ fl["small"]))
        ft += [big, small, Mf @ fl["heel_kp"]]
    hands = []
    for s in ("Left", "Right"):
        pts = [H(f"{s}Hand")]
        for f in ("Thumb", "Index", "Middle", "Ring", "Pinky"):
            pts += [H(f"{s}Hand{f}1"), H(f"{s}Hand{f}2"), H(f"{s}Hand{f}3"), body.tail(f"{s}Hand{f}3")]
        hands.append(pts)
    arr = lambda L: np.array([tuple(p) for p in L], np.float32)
    return arr(b), arr(ft), arr(hands[0]), arr(hands[1])


# ---------------------------------------------------------------- contacts (contact.py, 701009f)

CLIP = 0.004
FING = ("Index", "Middle", "Ring", "Pinky")
R_FORE, R_PALM = 0.030, 0.016
R_FING = (0.0095, 0.0085, 0.0072, 0.006)
BODY_PARTS = {"Hips": "Hips", "Spine": "Spine", "Spine1": "Spine1", "Spine2": "Spine2", "LeftShoulder": "Spine2",
              "RightShoulder": "Spine2", "Neck": "Spine2", "LeftUpLeg": "LeftUpLeg", "RightUpLeg": "RightUpLeg",
              "Head": "Head"}


def arm_spheres(body, side):
    """[(point, radius, part)] for one arm: the forearm from 40% of its length (the sleeve), the palm, every finger
    and thumb joint and midpoint (contact.py)."""
    out = []
    fh, ft = body.head(f"{side}ForeArm"), body.tail(f"{side}ForeArm")
    for u in np.linspace(0.4, 0.95, 6):
        out.append((fh.lerp(ft, u), R_FORE, "forearm"))
    w = body.head(f"{side}Hand")
    for f in FING:
        r1 = body.head(f"{side}Hand{f}1")
        for u in (0.3, 0.65, 1.0):
            out.append((w.lerp(r1, u), R_PALM if u < 1 else R_FING[0] + 0.002, "palm"))
        js = [body.head(f"{side}Hand{f}{k}") for k in (1, 2, 3)] + [body.tail(f"{side}Hand{f}3")]
        for k in range(3):
            out.append((js[k].lerp(js[k + 1], 0.5), (R_FING[k] + R_FING[k + 1]) / 2, "finger"))
            out.append((js[k + 1], R_FING[k + 1], "finger"))
    js = [body.head(f"{side}HandThumb{k}") for k in (1, 2, 3)] + [body.tail(f"{side}HandThumb3")]
    for k in range(3):
        out.append((js[k].lerp(js[k + 1], 0.5), 0.0105 - 0.0012 * k, "finger"))
        out.append((js[k + 1], 0.0095 - 0.0012 * k, "finger"))
    return out


class Part:
    """One body part's triangles in its bone's rest frame (rides the bone)."""

    def __init__(self, name, bone, verts, polys):
        self.name, self.bone = name, bn(bone)
        self.bvh = BVHTree.FromPolygons([tuple(v) for v in verts], polys)
        self.V = np.asarray(verts, float)
        self.lo = np.asarray(verts).min(0) - 0.06
        self.hi = np.asarray(verts).max(0) + 0.06


def body_parts(coll, body, table=None, skin_only=False):
    """The person's torso, head and thighs (or the parts of `table`) from the meshes at rest (the clothes' masks off, so
    the skin under the clothes counts too), split by each vertex's strongest bone weight (contact.py body_obstacles).
    skin_only: the body mesh alone (a dancer's own legs, round 14: trousers and shoes overlap when the legs are merely
    close, and a shoe's vertices are weighted to the shin)."""
    table = BODY_PARTS if table is None else table
    parts = {}
    for o in coll.objects:
        if o.type != "MESH" or o.hide_render:
            continue
        if skin_only and not any(m is not None and ".body" in m.name for m in o.data.materials):
            continue
        gi = {g.index: g.name[len(P):] for g in o.vertex_groups if g.name.startswith(P)}
        if not gi:
            continue
        me = o.data
        co = rest_co(o)
        dom = []
        # (the body mesh carries the generator's helper geometry, tights and a skirt round the legs, masked out at render:
        # it read as skin between two legs that are 15 cm apart; round 14)
        hg_ = o.vertex_groups.get("HelperGeometry") if skin_only else None
        for v in me.vertices:
            gg = [g for g in v.groups if g.group in gi]
            if hg_ is not None and any(g.group == hg_.index and g.weight > 0.0 for g in v.groups):
                gg = []
            dom.append(table.get(gi[max(gg, key=lambda g: g.weight).group]) if gg else None)
        polys = [tuple(p.vertices) for p in me.polygons]
        for part in set(table.values()):
            ps = [p for p in polys if all(dom[i] == part for i in p)]
            if not ps:
                continue
            used = sorted({i for p in ps for i in p})
            remap = {v: k for k, v in enumerate(used)}
            parts.setdefault(part, []).append((co[used], [tuple(remap[i] for i in p) for p in ps]))
    out = []
    for part, lst in parts.items():
        V = np.concatenate([c for c, _ in lst])
        polys, off = [], 0
        for c, ps in lst:
            polys += [tuple(i + off for i in p) for p in ps]
            off += len(c)
        Rinv = np.array(body.rest[bn(part)].inverted())
        Vl = V @ Rinv[:3, :3].T + Rinv[:3, 3]
        out.append(Part(part, part, Vl, polys))
    return out


_ACROSS = [Vector(v) for v in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0.71, 0, 0.71), (-0.71, 0, 0.71),
                                (0.71, 0, -0.71), (-0.71, 0, -0.71))]


def inside(bvh, q, reach=0.6):
    """Is q (in the part's bone frame) inside the part's surface? Inside, every ray across the bone meets the surface;
    outside, some leave freely. Across the bone only: each part is open where it was cut from the next (the neck, the
    waist), and ray parity fails on the nested skin and hair shells."""
    for v in _ACROSS:
        if bvh.ray_cast(q, v, reach)[0] is None:
            return False
    return True


def sphere_hits(spheres, parts, body):
    """Deepest penetration (m) of the spheres into any of body's parts (each part riding its bone): {part: (pen,
    sphere part)}."""
    pts = np.array([tuple(p) for p, r, k in spheres])
    rad = np.array([r for p, r, k in spheres])
    kinds = [k for p, r, k in spheres]
    out = {}
    for pt in parts:
        Mi = np.array(body.M(pt.bone).inverted())
        q = pts @ Mi[:3, :3].T + Mi[:3, 3]
        near = np.all((q > pt.lo) & (q < pt.hi), axis=1)
        worst, wk = -1.0, None
        for i in np.nonzero(near)[0]:
            loc, nrm, _, d = pt.bvh.find_nearest(Vector(q[i]), rad[i] + 0.03)
            if loc is None:
                continue
            sd = d if (Vector(q[i]) - loc).dot(nrm) >= 0 else -d
            if sd < 0 and not inside(pt.bvh, Vector(q[i])):
                # the nearest face's normal said inside, but the point is outside the part (round 9: the hair's
                # and head's faces near the crown face inward in places; a forearm 2 to 3 cm clear of her hair read
                # as 8 to 9 cm into her head)
                sd = d
            pen = rad[i] - sd
            if pen > worst:
                worst, wk = pen, kinds[i]
        if worst > -1.0:
            out[pt.name] = (worst, wk)
    return out


# ---- a dancer's own legs, by the mesh (round 14)
LEG_PARTS = {"LeftUpLeg": "LeftUpLeg", "RightUpLeg": "RightUpLeg", "LeftLeg": "LeftLeg", "RightLeg": "RightLeg"}
# (class, this side's part, the other side's part). Not the feet: the foot's skin is cut open at the ankle and hidden in the
# shoe, and it read as in at 11 to 16 cm apart; the feet are checked by their heel-to-toe lines (`dance_audit.own_legs`)
OWN_LEG_PAIRS = (("shin/shin", "LeftLeg", "RightLeg"), ("thigh/thigh", "LeftUpLeg", "RightUpLeg"),
                 ("shin/thigh", "LeftLeg", "RightUpLeg"), ("shin/thigh", "RightLeg", "LeftUpLeg"))


def mesh_into(A, B, body, step=3, reach=0.10, skip_from_head=0.0):
    """How deep part A's vertices go inside part B, both riding their bones (m), or None if none is inside. Vertices of
    A within `skip_from_head` (m) of its bone's head are left out: a thigh's top, where the two thighs meet at the
    crotch whatever the legs do."""
    Ma, Mbi = np.array(body.M(A.bone)), np.array(body.M(B.bone).inverted())
    V = A.V[::step]
    if skip_from_head > 0:
        V = V[np.linalg.norm(V, axis=1) >= skip_from_head]
    if not len(V):
        return None
    W = V @ Ma[:3, :3].T + Ma[:3, 3]
    Q = W @ Mbi[:3, :3].T + Mbi[:3, 3]
    worst = None
    for q in Q[np.all((Q > B.lo) & (Q < B.hi), axis=1)]:
        v = Vector(q)
        loc, _, _, d = B.bvh.find_nearest(v, reach)
        if loc is not None and (worst is None or d > worst) and inside(B.bvh, v):
            worst = d
    return worst


UPPER_ARM_R = 0.045    # the upper arm's capsule radius
SLEEVE_M = 0.012       # a sleeve's thickness over it, for a hand resting on the arm


# capsules: (bone, from, to, radius) for limb-vs-body checks between partners
def capsules(body, dims):
    H, T = body.head, body.tail
    c = {
        "torso": (H("Hips"), H("Neck"), 0.12),
        "head": (H("Head") + Vector((0, 0, 0.04)), T("Head") - Vector((0, 0, 0.06)), 0.09),
    }
    for s in ("Left", "Right"):
        c[f"{s}UpperArm"] = (H(f"{s}Arm"), H(f"{s}ForeArm"), UPPER_ARM_R)
        c[f"{s}ForeArm"] = (H(f"{s}ForeArm"), H(f"{s}Hand"), 0.035)
        c[f"{s}Thigh"] = (H(f"{s}UpLeg"), H(f"{s}Leg"), 0.07)
        c[f"{s}Shin"] = (H(f"{s}Leg"), H(f"{s}Foot"), 0.05)
        c[f"{s}Foot"] = (H(f"{s}Foot"), T(f"{s}ToeBase"), 0.04)
    return c


def seg_closest(p1, q1, p2, q2):
    """Closest distance between segments p1q1 and p2q2, and the closest points on each: (d, c1, c2)."""
    d1, d2, r = q1 - p1, q2 - p2, p1 - p2
    a, e, f = d1 @ d1, d2 @ d2, d2 @ r
    if a < 1e-12 and e < 1e-12:
        return float(np.linalg.norm(r)), p1, p2
    if a < 1e-12:
        s, t = 0.0, min(max(f / e, 0), 1)
    else:
        c = d1 @ r
        if e < 1e-12:
            t, s = 0.0, min(max(-c / a, 0), 1)
        else:
            b = d1 @ d2
            den = a * e - b * b
            s = min(max((b * f - c * e) / den, 0), 1) if den > 1e-12 else 0.0
            t = (b * s + f) / e
            if t < 0:
                t, s = 0.0, min(max(-c / a, 0), 1)
            elif t > 1:
                t, s = 1.0, min(max((b - c) / a, 0), 1)
    c1, c2 = p1 + d1 * s, p2 + d2 * t
    return float(np.linalg.norm(c1 - c2)), c1, c2


def seg_dist(p1, q1, p2, q2):
    """Closest distance between segments p1q1 and p2q2 (numpy 3-vectors)."""
    d1, d2, r = q1 - p1, q2 - p2, p1 - p2
    a, e, f = d1 @ d1, d2 @ d2, d2 @ r
    if a < 1e-12 and e < 1e-12:
        return float(np.linalg.norm(r))
    if a < 1e-12:
        s, t = 0.0, min(max(f / e, 0), 1)
    else:
        c = d1 @ r
        if e < 1e-12:
            t, s = 0.0, min(max(-c / a, 0), 1)
        else:
            b = d1 @ d2
            den = a * e - b * b
            s = min(max((b * f - c * e) / den, 0), 1) if den > 1e-12 else 0.0
            t = (b * s + f) / e
            if t < 0:
                t, s = 0.0, min(max(-c / a, 0), 1)
            elif t > 1:
                t, s = 1.0, min(max((b - c) / a, 0), 1)
    return float(np.linalg.norm((p1 + d1 * s) - (p2 + d2 * t)))
