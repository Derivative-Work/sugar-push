"""M4 packed floor, part A (decisions 43): the hall for a year with the class line as built and the social crowd from
scripts/m4/crowd_layout.py (renders/m4/crowd/layout.json), rendered as stills through the ballroom's cameras.

- The class: blender/dance.py add_dancers() over the accepted chorus 1 span (the same solve as the M4 shots).
- The crowd: per social couple (layout.json views; 2026c the 2015 slots), copies of a class couple's rigs (lane 2, the
  main couple, never), their keyed pose evaluated at the couple's whole-beat-shifted source frame (F-curves read
  directly; checked against frame_set: the joints the solve's), the rigs moved rigidly into the slot (rotated, never
  mirrored). Each dancer is dressed per the casting (crowd_layout.fit): "lbs", the person's meshes on the copied rig
  by blender/m4_stage.py's transfer (same-sex skeleton, every bone within roles.lbs_tol), or "retarget", the person's
  own rig and meshes posed from the copy (Retarget: no mesh stretched; human interventions 27, a man following can't
  wear a woman's rig; decisions 45: scaled uniformly to a plausible height near the rig's). Clothes re-tinted by
  outfit (Outfits: the class's outfits count as worn). The 2026 clones, the class's included (all but the Follow),
  retargeted onto the donors' own bodies at one build each (crowd.clone_heights; config staged).
- The perimeter: config/ballroom.json's people, with fig 44 (Lead 2's figure, at table S1) swapped out for this test,
  and in 2015 more people at the tables, at the bar, waiting at the floor's edge and along the mezzanine rail
  (config/m4_look.json crowd.perimeter), thinned by year.
- Years (crowd.views): "2015" packed; "2025" the class and a few social couples; "2026" the class alone; "2026c" the
  floor refilled by clones (every dancer but the Follow, crowd included, as the staged clone donors, the follows with
  the lead's face; config staged).
- A crew's space: anyone within crowd.camera_clear_m of a floor camera is hidden from that camera.
- The check on the bodies as built (every pair across couples, crowd_layout's capsules on the rigs' bones at the frame).
- --closeups: each couple that isn't a man leading a woman, two three-quarter views, everyone else hidden.
Writes renders/m4/crowd/<view>/<camera>.png, close_<slot>_{a,b}.png, joints.json and blender.json (timings, counts,
every dancer's dressing and errors, the checks).
Usage: blender -b --factory-startup --python blender/m4_crowd.py -- --view 2015 --cams wide_entrance,overhead
       [--samples 32] [--dry] [--closeups]
"""
import argparse
import json
import math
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
import m4_stage as STG  # noqa: E402

sys.path.insert(0, str(ROOT / "scripts" / "m4"))
import crowd_layout as CL  # noqa: E402

CFG = json.loads((ROOT / "config" / "m4_look.json").read_text())
CR = CFG["crowd"]
ST = CFG["staged"]
OUT = ROOT / "renders" / "m4" / "crowd"


def fcurve_pose(src_rig, dst_rig, frame):
    """dst_rig's pose bones set from src_rig's keyed F-curves evaluated at `frame` (rotation_quaternion, location)."""
    act = src_rig.animation_data.action if src_rig.animation_data else None
    if act is None:
        return 0
    n = 0
    for fc in DB._fcurves(act):
        path = fc.data_path
        if not path.startswith('pose.bones["'):
            continue
        bone = path.split('"')[1]
        prop = path.rsplit(".", 1)[1]
        pb = dst_rig.pose.bones.get(bone)
        if pb is None:
            continue
        v = getattr(pb, prop)
        v[fc.array_index] = fc.evaluate(frame)
        setattr(pb, prop, v)
        n += 1
    return n


def copy_rig(src_rig, coll, name, T, frame):
    rig = src_rig.copy()
    rig.name = name
    coll.objects.link(rig)
    rig.animation_data_clear()
    fcurve_pose(src_rig, rig, frame)
    rig.matrix_world = Matrix(T.tolist()) @ src_rig.matrix_world
    return rig


def slot_matrix(s):
    """The rigid move from the source lane's slot (x 0, y src_lane_y) into the slot: rotate about z, translate."""
    th = math.radians(s["theta_deg"] + (180.0 if s["turned"] else 0.0))
    c, si = math.cos(th), math.sin(th)
    R = np.array([[c, -si, 0, 0], [si, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.0]])
    A = np.eye(4)
    A[1, 3] = -s["src_lane_y"]
    B = np.eye(4)
    B[0, 3], B[1, 3] = s["cx"], s["cy"]
    return B @ R @ A


class Wardrobe:
    """Library people's meshes, loaded and weighted once each, dressed onto any rig (m4_stage's transfer)."""

    def __init__(self):
        self.parts, self.w, self.tints = {}, {}, {}

    def person(self, fig):
        if fig not in self.parts:
            lib = DB.link_people([fig])
            rig, meshes, body = STG.donor_parts(lib[fig])
            names = STG.bone_names(rig)
            self.parts[fig] = (rig, meshes, body, names)
            self.w[fig] = {o.name: STG.weights(o, names) for o in meshes}
        return self.parts[fig]

    def dress(self, fig, rig_c, coll, tag, tint=0.0, face_of=None):
        """fig's look on rig_c; face_of: another fig whose head (and brows, lashes, eyes) the body takes."""
        rig_d, meshes, body, names = self.person(fig)
        T = STG.bone_maps(rig_d, rig_c, names)
        made = 0
        F = None
        if face_of is not None:
            F = self.person(face_of)
        for o in meshes:
            if F is not None and STG.is_face_part(o):
                continue
            co = STG.lbs(STG.rest_coords(o, rig_d), self.w[fig][o.name], T)
            if F is not None and o == body:
                rig_f, meshes_f, body_f, _ = F
                TL = STG.bone_maps(rig_f, rig_c, names)
                co_l = STG.lbs(STG.rest_coords(body_f, rig_f), self.w[face_of][body_f.name], TL)
                wh = self.w[fig][o.name][:, names.index(STG.find_bone(rig_d, "head"))]
                h = np.clip((wh - 0.35) / 0.5, 0.0, 1.0)[:, None]
                co = (1 - h) * co + h * co_l
            ob = place_fast(o, co, rig_c, coll, f"{tag}_{o.name}")
            if tint and STG.is_clothes(o):
                key = (o.name, round(tint, 3))
                if key not in self.tints:
                    self.tints[key] = [STG.tinted(m, tint) if m else None for m in o.data.materials]
                for i, m in enumerate(self.tints[key]):
                    ob.data.materials[i] = m
            made += 1
        if F is not None:
            rig_f, meshes_f, body_f, _ = F
            TL = STG.bone_maps(rig_f, rig_c, names)
            for o in meshes_f:
                if STG.is_face_part(o):
                    co = STG.lbs(STG.rest_coords(o, rig_f), self.w[face_of][o.name], TL)
                    place_fast(o, co, rig_c, coll, f"{tag}_{o.name}")
        return made


def place_fast(src, co_arm, rig_c, coll, name):
    """m4_stage.place_mesh without the per-vertex weight copy: a mesh's deform weights travel with its data, so only the
    object's vertex group names (in the same order) are made."""
    me = src.data.copy()
    me.name = name
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    if me.shape_keys:
        ob.shape_key_clear()
    me.vertices.foreach_set("co", co_arm.reshape(-1).astype(np.float64))
    me.update()
    for g in src.vertex_groups:
        ob.vertex_groups.new(name=g.name)
    ob.parent = rig_c
    ob.matrix_parent_inverse = rig_c.matrix_world.inverted()
    ob.matrix_world = rig_c.matrix_world.copy()
    STG.copy_modifiers(src, ob, rig_c)
    return ob


def bone_depths(rig):
    d = {}
    for b in rig.data.bones:
        n, k = b, 0
        while n.parent:
            n, k = n.parent, k + 1
        d[b.name] = k
    return d


class Retarget:
    """A library person on their own skeleton, posed from a copied class rig (human interventions 27: a man following
    can't wear a woman's rig, the skeletons differ by template). Each bone takes the copied rig's rotation from its rest
    (armature space; the two rigs share an object transform), the hips their height scaled by the legs, the body
    lowered or raised so the lowest foot point matches the copy's, then each wrist brought to the copy's wrist by a
    two-bone solve (shoulder and elbow; the hand keeps its angle to the forearm): the joined hands meet as solved."""

    def __init__(self):
        self.lib = {}
        self.items = []
        self.prop = D.cfg_load()["body"]["arm_proportions"]

    def add(self, fig, rig_s, parent, tag, scale=1.0, height=None, wardrobe=None, face_of=None, tint=0.0):
        """fig's own rig and meshes (a local copy, arms corrected as in the dance), scaled uniformly by `scale`
        (decisions 45: a plausible height), to be posed from rig_s. wardrobe with face_of: the meshes made by
        Wardrobe.dress instead (the clone follows: the follow donor's body with the lead donor's head)."""
        if fig not in self.lib:
            self.lib.update(DB.link_people([fig]))
        coll, rig = DB.local_copy(self.lib[fig], tag, parent)
        DB.scale_arms(rig, DB.Body(rig), self.prop)
        H = rig.data.bones[CL_bone(rig, "Head")].tail_local.z + 0.02
        if height is not None:
            scale = height / H
        rig.matrix_world = rig_s.matrix_world @ Matrix.Scale(scale, 4)
        for pb in rig.pose.bones:
            pb.location = (0, 0, 0)
            pb.rotation_mode = "QUATERNION"
            pb.rotation_quaternion = (1, 0, 0, 0)
        if wardrobe is not None:
            for o in [o for o in coll.objects if o.type == "MESH"]:
                bpy.data.objects.remove(o)
            wardrobe.dress(fig, rig, coll, tag, tint=tint, face_of=face_of)
        self.items.append({"rig_s": rig_s, "rig": rig, "coll": coll, "tag": tag, "scale": scale,
                           "height_m": round(H * scale, 3)})
        return coll, rig

    def solve(self):
        if not self.items:
            return
        vl = bpy.context.view_layer
        vl.update()
        depth = bone_depths(self.items[0]["rig"])
        hips = CL_bone(self.items[0]["rig"], "Hips")
        for L in range(max(depth.values()) + 1):
            for it in self.items:
                rs, rp = it["rig_s"], it["rig"]
                for b in rp.data.bones:
                    if depth[b.name] != L:
                        continue
                    pbs, pbp = rs.pose.bones[b.name], rp.pose.bones[b.name]
                    Rs = pbs.matrix.to_3x3().normalized()
                    Rs0 = rs.data.bones[b.name].matrix_local.to_3x3().normalized()
                    Rp = Rs @ Rs0.transposed() @ b.matrix_local.to_3x3().normalized()
                    if b.name == hips:
                        # (the person's armature space is the copy's scaled by 1 / scale: same origin and turn)
                        h = pbs.head
                        k = b.head_local.z / max(1e-6, rs.data.bones[b.name].head_local.z)
                        loc = Vector((h.x / it["scale"], h.y / it["scale"], h.z * k))
                    else:
                        loc = pbp.head.copy()
                    pbp.matrix = Matrix.LocRotScale(loc, Rp.to_quaternion(), Vector(pbp.scale))
            vl.update()
        # the feet on the floor as the copy's
        for it in self.items:
            rs, rp = it["rig_s"], it["rig"]
            dz = foot_low(rs) - foot_low(rp)
            pb = rp.pose.bones[hips]
            pb.matrix = Matrix.Translation((0, 0, dz / it["scale"])) @ pb.matrix
            it["foot_dz_m"] = round(dz, 3)
        vl.update()
        # the wrists to the copy's wrists
        plans = []
        for it in self.items:
            rs, rp = it["rig_s"], it["rig"]
            for side in ("Left", "Right"):
                ua, fa, ha = (CL_bone(rp, side + n) for n in ("Arm", "ForeArm", "Hand"))
                P = rp.pose.bones
                S, E, Wr = P[ua].head.copy(), P[fa].head.copy(), P[ha].head.copy()
                T = rs.pose.bones[ha].head.copy() / it["scale"]
                a, b_ = (E - S).length, (Wr - E).length
                dt = min(max((T - S).length, abs(a - b_) + 1e-4), a + b_ - 1e-4)
                n = (E - S).cross(Wr - E)
                if n.length < 1e-6:
                    n = P[fa].matrix.to_3x3().col[0]
                n.normalize()
                th_c = (S - E).angle(Wr - E)
                th_t = math.acos(max(-1.0, min(1.0, (a * a + b_ * b_ - dt * dt) / (2 * a * b_))))
                Rel = Quaternion(n, th_c - th_t)
                Wr2 = E + Rel @ (Wr - E)
                Rsh = (Wr2 - S).rotation_difference(T - S)
                A = Matrix.Translation(S) @ Rsh.to_matrix().to_4x4() @ Matrix.Translation(-S)
                B = Matrix.Translation(E) @ Rel.to_matrix().to_4x4() @ Matrix.Translation(-E)
                plans.append((it, side, T, [(ua, A @ P[ua].matrix), (fa, A @ B @ P[fa].matrix),
                                            (ha, A @ B @ P[ha].matrix)]))
        for j in range(3):
            for it, side, T, mats in plans:
                name, M = mats[j]
                it["rig"].pose.bones[name].matrix = M
            vl.update()
        for it, side, T, mats in plans:
            ha = mats[2][0]
            it.setdefault("wrist_err_cm", {})[side] = round((it["rig"].pose.bones[ha].head - T).length * it["scale"] * 100, 2)


def tinted_hv(mat, hue, value):
    """blender/m4_stage.py tinted() with the lightness turned as well: the Hue/Saturation node's Value (decisions 47:
    the crowd's outfits varied in lightness, not only hue; the restyle turned hue-only tints to near-black)."""
    m = STG.tinted(mat, hue)
    if m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type == "HUE_SAT":
                n.inputs["Value"].default_value = value
    return m


class Outfits:
    """Clothes re-tinted by outfit, not only by person (decisions 45: the green-striped top on several library
    people): the first wearer of an outfit on the floor keeps its colour (the class's outfits counted as worn), every
    later wearer gets the next hue turn in crowd.outfit_hues."""

    def __init__(self):
        self.n = {}

    @staticmethod
    def key(o):
        n = o.name.split("Human.", 1)[-1]
        return n.split(".")[0]

    def worn(self, objs):
        for o in objs:
            if o.type == "MESH" and STG.is_clothes(o):
                self.n[self.key(o)] = self.n.get(self.key(o), 0) + 1

    def tint(self, objs):
        """Turn the clothes of objs (one dancer's meshes) to their outfit's next hue; returns the turns used."""
        out = []
        for o in objs:
            if o.type != "MESH" or not STG.is_clothes(o):
                continue
            k = self.key(o)
            i = self.n.get(k, 0)
            self.n[k] = i + 1
            if i == 0:
                out.append((k, 0.0))
                continue
            hues = CR["outfit_hues"]
            h = hues[(i - 1) % len(hues)]
            vals = CR.get("outfit_values") or [1.0]
            v = vals[(i - 1) % len(vals)]          # (a different cycle length: hue and lightness don't repeat together)
            for sl in o.material_slots:
                if sl.material is not None:
                    base = sl.material
                    sl.link = "OBJECT"
                    sl.material = tinted_hv(base, h, v)
            out.append((k, h, v))
        return out


def CL_bone(rig, key):
    return STG.find_bone(rig, key.lower()) if not key.startswith("mixamorig") else key


def foot_low(rig):
    zs = []
    for side in ("Left", "Right"):
        for key in ("Foot", "ToeBase"):
            pb = rig.pose.bones[CL_bone(rig, side + key)]
            zs += [(rig.matrix_world @ pb.head).z, (rig.matrix_world @ pb.tail).z]
    return min(zs)


def rig_kp(rig):
    """A dancer's COCO-18 points from the rig's bones (world): 0 the skull's middle (the head's sphere), 1 between
    the shoulders, then shoulders, elbows, wrists, hips, knees, ankles (crowd_layout's capsules)."""
    P = rig.pose.bones
    W = rig.matrix_world
    h = lambda k: np.array(W @ P[CL_bone(rig, k)].head)
    hd = P[CL_bone(rig, "Head")]
    kp = np.zeros((18, 3))
    kp[0] = np.array(W @ (hd.head + 0.45 * (hd.tail - hd.head)))
    kp[2], kp[3], kp[4] = h("RightArm"), h("RightForeArm"), h("RightHand")
    kp[5], kp[6], kp[7] = h("LeftArm"), h("LeftForeArm"), h("LeftHand")
    kp[1] = (kp[2] + kp[5]) / 2
    kp[8], kp[9], kp[10] = h("RightUpLeg"), h("RightLeg"), h("RightFoot")
    kp[11], kp[12], kp[13] = h("LeftUpLeg"), h("LeftLeg"), h("LeftFoot")
    return kp


def closeups(sc, out, couples, rigs, colls, ids, samples):
    """Each mixed-role couple close: two three-quarter views (each dancer's front once), everyone else hidden."""
    made = {}
    hide_all = list(colls.values()) + [BR.C["people"]]     # the hall's people too: one stood in front of a close view
    for s in couples:
        if s["id"] not in ids:
            continue
        rl, rf = rigs[(s["id"], "lead")], rigs[(s["id"], "follow")]
        pl, pf = rig_kp(rl), rig_kp(rf)
        c = (pl[8] + pl[11] + pf[8] + pf[11]) / 4
        u = (pf[8] + pf[11] - pl[8] - pl[11])[:2]
        u = u / max(1e-6, np.linalg.norm(u))
        v = np.array([-u[1], u[0]])
        for c_ in hide_all:
            c_.hide_render = True
        for k in (s["id"],):
            colls[(k, "lead")].hide_render = False
            colls[(k, "follow")].hide_render = False
        for tag, d in (("a", v + u), ("b", -v - u)):
            d = d / np.linalg.norm(d)
            loc = (c[0] + 3.4 * d[0], c[1] + 3.4 * d[1], 1.4)
            cd = bpy.data.cameras.new(f"close_{s['id']}_{tag}")
            cd.lens, cd.sensor_width = 35, 36
            cam = bpy.data.objects.new(cd.name, cd)
            sc.collection.objects.link(cam)
            cam.location = loc
            aim = Vector((c[0], c[1], 1.0)) - Vector(loc)
            cam.rotation_euler = aim.to_track_quat("-Z", "Y").to_euler()
            sc.camera = cam
            sc.render.filepath = str(out / f"close_{s['id']}_{tag}.png")
            bpy.ops.render.render(write_still=True)
            made.setdefault(s["id"], []).append(f"close_{s['id']}_{tag}.png")
        for c_ in hide_all:
            c_.hide_render = False
    return made


def perimeter(view, layout, used_figs):
    """More people round the floor for the year (config crowd.perimeter): library figures not on the floor nearby."""
    P = CR["perimeter"]
    keep = P["keep"].get(view, 0.0)
    if keep <= 0:
        return []
    r = np.random.default_rng(int(json.loads((ROOT / "config" / "seeds.json").read_text())["m4_crowd"][0]) + 7)
    spots = []
    taken = {(p["table"][0], p["table"][1], p["seat"]) for p in BR.CFG["people"]["list"] if "table" in p}
    for key, (loc, rz, tc) in sorted(BR.SEATS.items()):
        if key in taken:
            continue
        spots.append(("seat", loc, tc))
    for x, y in P["edge"]:
        spots.append(("edge", (x, y, 0.18), (0.0, y)))
    for x, y in P["bar"]:
        spots.append(("bar", (x, y, 0.18), (x, y + 1.0)))
    for x, y in P["rail"]:
        spots.append(("rail", (x, y, 4.2), (0.0, y)))
    # the share kept of each kind of spot (the tables, the floor's edge, the bar, the rail), at least one of each
    chosen = []
    for kind in ("seat", "edge", "bar", "rail"):
        ks = [sp_ for sp_ in spots if sp_[0] == kind]
        order = r.permutation(len(ks))
        chosen += [ks[i] for i in order[:max(1, int(round(len(ks) * keep)))]]
    pool = [f for f in P["figs"]]
    out = []
    lib = None
    for j, (kind, loc, look) in enumerate(chosen):
        # a figure whose floor copies are all far from this spot
        def apart(f):
            if len(used_figs.get(f, [])) >= P["max_total"]:
                return False
            if any(math.hypot(loc[0] - x, loc[1] - y) < CR["repeat_apart_m"] for (x, y) in used_figs.get(f, [])):
                return False
            # and apart in every repeat camera where both are big enough to tell (crowd_layout.screen_xy)
            pts = [(loc[0], loc[1], 1.0)] + [(x, y, 1.3) for (x, y) in used_figs.get(f, [])]
            if len(pts) > 1:
                for cname, (px, inside) in CL.screen_xy(pts).items():
                    if inside[0] and any(inside[1:][q] and np.linalg.norm(px[0] - px[1 + q]) < CR["repeat_tiers"][0][1] * CR["size"][0]
                                         for q in range(len(pts) - 1)):
                        return False
            return True
        cands = [f for f in pool if apart(f)]
        if not cands:
            continue                  # a spot left empty rather than a figure past its uses
        fig = min(cands, key=lambda f_: (len(used_figs.get(f_, [])), pool.index(f_)))
        pose = "seated_play" if kind == "seat" and r.random() < 0.6 else "seated_phone" if kind == "seat" else \
            ("stand" if r.random() < 0.75 else "phone")
        nm = f"fig_{fig:02d}_{pose}"
        lib = BR.K.load_people([nm])
        if nm not in lib:
            continue
        BR.K.into(BR.C["people"])
        o = BR.K.person(f"crowdp_{j}", lib[nm], (loc[0], loc[1], loc[2] if kind != "seat" else BR.PZ),
                        BR.K.facing(loc, look))
        BR.K.into(None)
        out.append({"kind": kind, "fig": fig, "pose": pose, "loc": [round(v, 2) for v in loc]})
        used_figs.setdefault(fig, []).append((loc[0], loc[1]))
    return out


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--view", default="2015", choices=list(CR["views"]))
    ap.add_argument("--cams", default="wide_entrance")
    ap.add_argument("--samples", type=int, default=CR["samples"])
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--closeups", action="store_true", help="also the mixed-role couples close (two views each)")
    a = ap.parse_args(argv)
    V = CR["views"][a.view]
    L = json.loads((OUT / "layout.json").read_text())
    F = L["frame"]
    t0 = time.time()
    # the scale people: fig 44 (Lead 2's figure) swapped out for this test
    for p in BR.CFG["people"]["list"]:
        if p["who"] == 44:
            p["who"] = CR["perimeter"]["swap_44"]
    info_b = BR.build(year=V["year"], state="lit", into_current=False, people=True)
    t1 = time.time()
    sp = CR["bars"]
    info = D.add_dancers(span=(str(sp[0]), int(sp[1]) if isinstance(sp[1], int) else sp[1]), lanes=None,
                         into_current=True, checks=False, contacts=True)
    t2 = time.time()
    sc = bpy.context.scene
    sc.render.fps = CFG["fps"]
    fl = info["floor"]
    wr = Wardrobe()
    rt = Retarget()
    used_figs = {}
    coll = bpy.data.collections.new("m4_crowd")
    sc.collection.children.link(coll)
    src_coll = bpy.data.collections.new("m4_crowd_src")        # the copied rigs a retargeted person is posed from
    sc.collection.children.link(src_coll)
    src_coll.hide_render = True
    # the crowd for this view (2026c: the 2015 floor's slots, everyone a clone)
    clones = V.get("clones", False)
    couples = [] if V["social"] == "none" else L["views"]["2025" if a.view == "2025" else "2015"]["couples"]
    rigs, colls, dancers = {}, {}, []
    outf = Outfits()
    for d_ in fl.dancers.values():
        outf.worn(d_.coll.objects)                     # the class's outfits count as worn
    CH = CR["clone_heights"]
    for s in couples:
        T = slot_matrix(s)
        for role, src in zip(("lead", "follow"), s["src"]):
            tag = f"crowd_{s['id']}_{role}"
            method = "retarget" if clones else s[f"{role}_method"]
            sub = bpy.data.collections.new(tag)
            (coll if method == "lbs" else src_coll).children.link(sub)
            rig = copy_rig(fl.dancers[src].rig, sub, f"{tag}_rig", T, s["src_frame"])
            row = {"id": s["id"], "role": role, "src": src, "method": method}
            if clones:
                # decisions 45: every clone the donors' own body, one build (crowd.clone_heights)
                fig = ST["lead_donor"] if role == "lead" else ST["follow_donor"]
                face = ST["lead_donor"] if (role == "follow" and ST["follow_face"] == "lead") else None
                tint = 0.0 if role == "lead" else ST.get("follow_tint") or 0.0
                c_p, r_p = rt.add(fig, rig, coll, f"{tag}_clone", height=CH[role],
                                  wardrobe=wr if (face or tint) else None, face_of=face, tint=tint)
                rigs[(s["id"], role)], colls[(s["id"], role)] = r_p, c_p
                row["fig"] = fig
                row["item"] = rt.items[-1]
            elif method == "lbs":
                wr.dress(s[f"{role}_fig"], rig, sub, tag)
                row["outfit_hues"] = outf.tint(list(sub.objects))
                rigs[(s["id"], role)], colls[(s["id"], role)] = rig, sub
            else:
                c_p, r_p = rt.add(s[f"{role}_fig"], rig, coll, f"{tag}_own", scale=s[f"{role}_scale"])
                row["outfit_hues"] = outf.tint(list(c_p.objects))
                rigs[(s["id"], role)], colls[(s["id"], role)] = r_p, c_p
                row["item"] = rt.items[-1]
            if not clones:
                row.update({"fig": s[f"{role}_fig"], "rig_fig": s[f"{role}_rig_fig"], "fit": s[f"{role}_fit"]})
                used_figs.setdefault(s[f"{role}_fig"], []).append((s["cx"], s["cy"]))
            dancers.append(row)
    # the class as clones too (every dancer but the Follow), on the donors' own bodies
    body_rig = {n: d_.rig for n, d_ in fl.dancers.items()}
    if clones:
        for n, d_ in fl.dancers.items():
            if n == fl.plan.main_follow:
                continue
            role = "follow" if d_.track.role == "follow" else "lead"
            for o in d_.coll.objects:
                if o.type == "MESH":
                    o.hide_render = True
            fig = ST["lead_donor"] if role == "lead" else ST["follow_donor"]
            face = ST["lead_donor"] if (role == "follow" and ST["follow_face"] == "lead") else None
            tint = 0.0 if role == "lead" else ST.get("follow_tint") or 0.0
            c_p, r_p = rt.add(fig, d_.rig, coll, f"clone_{n}", height=CH[role],
                              wardrobe=wr if (face or tint) else None, face_of=face, tint=tint)
            body_rig[n] = r_p
            colls[("classclone", n)] = c_p
            dancers.append({"id": "class", "role": role, "src": n, "method": "retarget", "fig": fig,
                            "item": rt.items[-1]})
    sc.frame_set(F)                                    # the class's rigs at the frame, for the clones' poses
    rt.solve()
    for row in dancers:
        it = row.pop("item", None)
        if it is not None:
            row["wrist_err_cm"], row["foot_dz_m"] = it.get("wrist_err_cm"), it.get("foot_dz_m")
            row["scale"], row["height_m"] = round(it["scale"], 4), it["height_m"]
    t3 = time.time()
    # the hall's scale person swapped in at table S1 counts as a use of that figure
    for p in BR.CFG["people"]["list"]:
        if p["who"] == CR["perimeter"]["swap_44"] and "table" in p:
            loc_ = BR.SEATS[(p["table"][0], p["table"][1], p["seat"])][0]
            used_figs.setdefault(p["who"], []).append((loc_[0], loc_[1]))
    per = perimeter(a.view, L, used_figs)
    t4 = time.time()
    sc.frame_set(F)
    out = OUT / a.view
    out.mkdir(parents=True, exist_ok=True)
    # the copies' poses against the solve's (frame_set at a couple's source frame): the copied rig's bones are the
    # source's moved by the slot's matrix (the joints unmoved)
    ver = []
    for s in couples[:3]:
        T = Matrix(slot_matrix(s).tolist())
        heads = {}
        for role, src in zip(("lead", "follow"), s["src"]):
            r_s = next((o for o in bpy.data.objects if o.name == f"crowd_{s['id']}_{role}_rig"), None)
            heads[role] = [r_s.matrix_world @ pb.head for pb in r_s.pose.bones]
        sc.frame_set(s["src_frame"])
        for role, src in zip(("lead", "follow"), s["src"]):
            r0 = fl.dancers[src].rig
            e = max((T @ (r0.matrix_world @ pb.head) - h).length for pb, h in zip(r0.pose.bones, heads[role]))
            ver.append((s["id"], role, round(e * 1000, 3)))
    sc.frame_set(F)
    # the check on the bodies as built (class, instructor and crowd; the retargeted dancers' own skeletons)
    others = {}
    kps = {n: rig_kp(body_rig[n]) for n in fl.dancers}
    for ld in [n for n in kps if n.startswith("lead")]:
        fo = min([n for n in kps if n.startswith("follow")], key=lambda f_: np.linalg.norm(kps[f_][1][:2] - kps[ld][1][:2]))
        others[f"class_{ld}"] = [kps[ld], kps[fo]]
    if "instructor" in kps:
        others["instructor"] = [kps["instructor"]]
    for s in couples:
        others[s["id"]] = [rig_kp(rigs[(s["id"], "lead")]), rig_kp(rigs[(s["id"], "follow")])]
    res, bad = CL.check(others, print)
    (out / "joints.json").write_text(json.dumps({k: [p.round(4).tolist() for p in v] for k, v in others.items()}))
    rep = {"view": a.view, "year": V["year"], "frame": F, "social_couples": len(couples), "perimeter_added": len(per),
           "perimeter": per, "build_s": round(t1 - t0, 1), "solve_s": round(t2 - t1, 1),
           "crowd_s": round(t3 - t2, 1), "extras_s": round(t4 - t3, 1), "objects": len(bpy.data.objects),
           "copy_vs_solve_mm": ver, "check": {"closest": res[:12], "under_min": bad}, "dancers": dancers,
           "renders": {}}
    if not a.dry:
        BR.K.render_settings(tuple(CR["size"]), a.samples, BR.YEAR["exposure"])
        BR.K.bloom(**BR.CFG["look"]["bloom"])
        for cname in a.cams.split(","):
            cam = info_b["cameras"][cname]
            # a crew's space: dancers within camera_clear_m of a floor camera hidden from it
            hid = []
            for c in list(colls.values()) + [d.coll for d in fl.dancers.values()]:
                near = False
                for o in c.objects:
                    if o.type == "ARMATURE":
                        for pb in o.pose.bones:
                            p = o.matrix_world @ pb.head
                            if math.hypot(p.x - cam.location.x, p.y - cam.location.y) < CR["camera_clear_m"] and \
                                    cam.location.z < 3.0:
                                near = True
                                break
                    if near:
                        break
                c.hide_render = near
                if near:
                    hid.append(c.name)
            sc.camera = cam
            sc.render.filepath = str(out / f"{cname}.png")
            t = time.time()
            bpy.ops.render.render(write_still=True)
            rep["renders"][cname] = {"s": round(time.time() - t, 1), "hidden": hid}
            for c in list(colls.values()) + [d.coll for d in fl.dancers.values()]:
                c.hide_render = False
            print(f"M4CROWD render {a.view} {cname}: {rep['renders'][cname]['s']} s, hidden {hid}", flush=True)
        if a.closeups and not clones:
            pats = L["views"]["2025" if a.view == "2025" else "2015"]["patterns"]
            ids = [k for k, v in pats.items() if v != "MW"]
            sc.render.resolution_x, sc.render.resolution_y = 960, 720
            t = time.time()
            for d_ in fl.dancers.values():
                colls[("class", d_.name)] = d_.coll
            sc.view_settings.exposure += CR["closeup_ev"]   # brighter than the year's look: a check of the bodies
            rep["closeups"] = closeups(sc, out, couples, rigs, colls, ids, a.samples)
            print(f"M4CROWD closeups {a.view}: {round(time.time() - t, 1)} s", flush=True)
    rep["total_s"] = round(time.time() - t0, 1)
    (out / "blender.json").write_text(json.dumps(rep, indent=1))
    print("M4CROWD done", json.dumps({k: v for k, v in rep.items() if k != "perimeter"}), flush=True)


if __name__ == "__main__":
    main()
