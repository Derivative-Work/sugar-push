"""M5 crowd recast (decisions 86, proposal 175): the recast crowd dressed, on the lineup and on the solved motion.

The cast is config/m5_crowd_cast.json (scripts/m5/crowd_cast.py): each crowd dancer's dressing figure, its method and
scale. The solved motion is the rig's own crowd solve, re-run over a window by blender/m5_crowd_poses.py (the rig's keypoints
reproduced to 0.0 mm away from a span's edges) and saved as each dancer's keyed bones per frame
(renders/m5/crowd_cast/poses/<tag>_g<g>.npz).

- The solve rigs: each dancer's solve figure (a class figure) as the solve makes it (dance_body.local_copy, scale_arms),
  its keyed bones keyed again from the saved poses, its static bones (the finger curls) set; checked against the saved
  keypoints.
- The dressing, part A2's (blender/m4_crowd_take.py): "lbs", the person's meshes carried onto the solve rig by
  m4_stage's transfer (blender/m4_crowd.py Wardrobe), so the motion is the solve's exactly; "retarget", the person's own
  rig, scaled uniformly to the dancer's height, posed every frame from the solve rig (m4_crowd_take.solve_frame: each
  bone's rotation from rest, the hips' height scaled, two-bone solves for each wrist onto the solve's wrist and each foot's
  ball onto the solve's ball, the foot at the solve's angle), keyed. Clothes re-tinted by outfit (m4_crowd.Outfits, the
  class's outfits counted as worn first, then the crowd in name order).
- The checks (the dressing's errors): planted feet (stance from the solve rig's ball, A2's rule: the dressed ball's slide
  added over the stance and its height off the solve's), joined hands (frames the solve's hand centres are within 9 cm:
  the dressed hand centres' distance and its increase over the solve's), the wrists' and ankles' distance to their
  targets, bodies through bodies across couples (crowd_layout's capsules, clearance under 2 cm; the class at its held
  pose included) and within a couple (a limb's capsule into the partner's torso deeper dressed than solved).
- Renders: --what lineup (every crowd dancer as recast, front view, rows of ten couples) -> renders/m5/crowd_cast/lineup/;
  --what faces (every recast figure's head, front and 35 degrees) -> renders/m5/crowd_cast/faces/; --what dress (the 2015
  hall, the class at its start pose dressed per config/m5_cast.json, the crowd dressed on the solved motion over the
  shot's frames, through the shot's camera from renders/m5/cameras/<shot>/camera.npz, Eevee) -> renders/m5/crowd_cast/<shot>/.

Usage: blender -b --factory-startup -t 4 --python blender/m5_crowd_dress.py -- --what lineup|faces|dress [--shot S1.2]
       [--poses s12] [--size 640x352] [--samples 16] [--no-render]
"""
import argparse
import json
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "scripts" / "m4"))
import ballroom as BR  # noqa: E402
import dance as D  # noqa: E402
import dance_body as DB  # noqa: E402
import m4_crowd as MCR  # noqa: E402
import m4_crowd_take as MCT  # noqa: E402
import m4_stage as STG  # noqa: E402
import crowd_layout as CL  # noqa: E402

CC = json.loads((ROOT / "config" / "m5_crowd_cast.json").read_text())
M5CAST = json.loads((ROOT / "config" / "m5_cast.json").read_text())
LIBSPEC = json.loads((ROOT / "renders" / "m5" / "cast" / "people" / "library_specs.json").read_text())
OUT = ROOT / "renders" / "m5" / "crowd_cast"
BN = MCT.BN
ENGINE = "eevee"
PROP = D.cfg_load()["body"]["arm_proportions"]

# ---------------------------------------------------------------- the three figure libraries

_link_lib = DB.link_people


def link_people(people, pose="stand"):
    """dance_body.link_people over the three libraries: figures.blend (0-47), figures_m5.blend (48-53, the class's new
    people) and figures_m5_crowd.blend (54 up, the crowd's)."""
    people = list(people)
    out = {}
    low = [p for p in people if p < 48]
    if low:
        out.update(_link_lib(low, pose))
    for path, sel in ((ROOT / M5CAST["library_m5"], lambda p: 48 <= p < 54), (ROOT / CC["library"], lambda p: p >= 54)):
        ps = [p for p in people if sel(p)]
        if not ps:
            continue
        want = {f"fig_{p:02d}_{pose}" for p in ps}
        have = {c.name: c for c in bpy.data.collections if c.name in want and c.library is not None}
        need = sorted(want - set(have))
        if need:
            with bpy.data.libraries.load(str(path), link=True) as (src, dst):
                dst.collections = [c for c in src.collections if c in need]
            for c in dst.collections:
                have[c.name] = c
        out.update({int(n.split("_")[1]): c for n, c in have.items()})
    return out


DB.link_people = link_people          # (m4_crowd's Wardrobe and Retarget, m4_stage's stage_cast look it up at call time)


def spec_of(fig):
    if str(fig) in CC["new_people"]:
        return CC["new_people"][str(fig)]
    return LIBSPEC.get(f"fig_{fig:02d}_stand", {})


def class_outfits():
    """The class's clothes as the hall shows them (config/dance.json's bodies: the recast class keeps its bodies'
    outfits, m5_cast rules.keep_outfit), each counted once as worn, for Outfits."""
    C = D.cfg_load()["cast"]
    figs = list(C["leads_by_lane"]) + list(C["follows_by_lane"]) + [C["instructor"]]
    return [LIBSPEC[f"fig_{f:02d}_stand"]["clothes"] for f in figs]


# K8 (decisions 89): the crowd's trousers in denim, black, grey and khaki only. An outfit's texture is one atlas for top
# and trousers, so part A2's hue turn (m4_crowd.Outfits) turned the jeans too (pastel and green jeans). The trousers (or
# the skirt, or a suit) are masked on the atlas (scripts/m5/crowd_trouser_masks.py) and take the raw texture through a
# trouser tint of their own, cycling over BOTTOMS; the top keeps A2's cycle. Hue/Saturation node: (hue turn, saturation,
# value); a turn of -0.486 takes denim's blue (about 215 degrees) to khaki (about 40).
BOTTOMS = [("denim", 0.0, 1.0, 1.0), ("black", 0.0, 0.0, 0.22), ("khaki", -0.486, 0.42, 1.15), ("grey", 0.0, 0.0, 0.72),
           ("dark denim", 0.0, 1.1, 0.55)]
# the skirt (grey-green) and the suit (grey): their own greys
GREYS = [("as made", 0.0, 1.0, 1.0), ("black", 0.0, 0.0, 0.35), ("grey", 0.0, 0.0, 0.95), ("charcoal", 0.0, 0.0, 0.6)]
MASKS = OUT / "masks"


class CrowdOutfits(MCR.Outfits):
    """m4_crowd.Outfits with the trousers apart: the top's hue and lightness turn as part A2's (the outfit's first wearer
    keeps its colour), the trousers from the raw texture through the next of BOTTOMS (GREYS for the skirt and the suit),
    by the outfit's trouser mask."""

    def __init__(self):
        super().__init__()
        self.nb = 0
        self.cache = {}

    def tint(self, objs):
        out = []
        for o in objs:
            if o.type != "MESH" or not STG.is_clothes(o):
                continue
            k = self.key(o)
            i = self.n.get(k, 0)
            self.n[k] = i + 1
            mpath = MASKS / f"{k}_trousers.png"
            pal = GREYS if k in ("female_elegantsuit01", "male_elegantsuit01") else BOTTOMS
            bottom = pal[self.nb % len(pal)] if mpath.exists() else None
            self.nb += 1
            if i == 0:
                hv = None
            else:
                hues, vals = MCR.CR["outfit_hues"], MCR.CR.get("outfit_values") or [1.0]
                hv = (hues[(i - 1) % len(hues)], vals[(i - 1) % len(vals)])
            for sl in o.material_slots:
                if sl.material is None:
                    continue
                key = (sl.material.name, hv, bottom[0] if bottom else None)
                if key not in self.cache:
                    self.cache[key] = two_tone(sl.material, hv, bottom, mpath)
                sl.link = "OBJECT"
                sl.material = self.cache[key]
            out.append((k, hv, bottom[0] if bottom else None))
        return out


def two_tone(base, hv, bottom, mpath):
    """A copy of a clothing material: the top as part A2's tint (m4_crowd.tinted_hv, or as made), the trousers (the mask's
    texels) from the raw texture through the bottom's Hue/Saturation."""
    m = MCR.tinted_hv(base, *hv) if hv else base.copy()
    m.name = f"{base.name}_m5c_{bottom[0] if bottom else 'top'}"
    if bottom is None or not m.use_nodes:
        return m
    nt = m.node_tree
    b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b is None or not b.inputs["Base Color"].is_linked:
        return m
    inp = b.inputs["Base Color"]
    top = inp.links[0].from_socket
    tex, n = None, top.node
    seen = set()
    while n is not None and n.name not in seen:          # back up the colour chain to the image
        seen.add(n.name)
        if n.type == "TEX_IMAGE":
            tex = n
            break
        lk = next((i_.links[0] for i_ in n.inputs if i_.is_linked and i_.type == "RGBA"), None)
        n = lk.from_node if lk else None
    if tex is None:
        return m
    hb = nt.nodes.new("ShaderNodeHueSaturation")
    hb.inputs["Hue"].default_value = (0.5 + bottom[1]) % 1.0
    hb.inputs["Saturation"].default_value = bottom[2]
    hb.inputs["Value"].default_value = bottom[3]
    nt.links.new(tex.outputs["Color"], hb.inputs["Color"])
    mk = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(str(mpath), check_existing=True)
    img.colorspace_settings.name = "Non-Color"
    mk.image = img
    if tex.inputs["Vector"].is_linked:
        nt.links.new(tex.inputs["Vector"].links[0].from_socket, mk.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    A_ = next(x for x in mix.inputs if x.name == "A" and x.type == "RGBA")
    B_ = next(x for x in mix.inputs if x.name == "B" and x.type == "RGBA")
    out_ = next(x for x in mix.outputs if x.type == "RGBA")
    nt.links.new(mk.outputs["Color"], mix.inputs["Factor"])
    nt.links.new(top, A_)
    nt.links.new(hb.outputs["Color"], B_)
    nt.links.new(out_, inp)
    return m


def outfits():
    o = CrowdOutfits()
    for k in class_outfits():
        o.n[k] = o.n.get(k, 0) + 1
    return o


# ---------------------------------------------------------------- the solve rigs from the saved poses

def load_poses(tag):
    P = {}
    for jf in sorted((OUT / "poses").glob(f"{tag}_g*.json")):
        meta = json.loads(jf.read_text())
        Z = np.load(jf.with_suffix(".npz"))
        for n, m in meta["dancers"].items():
            P[n] = {"frames": np.asarray(Z["frames"], int), "q": Z[f"q_{n}"], "l": Z[f"l_{n}"], "s": Z[f"s_{n}"],
                    "kp": Z[f"kp_{n}"] if f"kp_{n}" in Z.files else None, **m}
    return P


def source_rig(name, pose, lib, parent, frames):
    """The dancer's solve figure as the solve makes it, keyed from the saved poses over frames (its meshes removed)."""
    c, rig = DB.local_copy(lib[pose["person"]], f"src_{name}", parent)
    sc_ = DB.scale_arms(rig, DB.Body(rig), PROP)
    for k, v in pose["arm_scale"].items():
        if abs(sc_.get(k, v) - v) > 1e-3:
            raise RuntimeError(f"{name}: arm scale {k} {sc_.get(k)} against the solve's {v}")
    for o in [o for o in c.objects if o.type == "MESH"]:
        bpy.data.objects.remove(o)
    for b, M in zip(pose["static"], pose["s"]):
        rig.pose.bones[b].matrix_basis = Matrix([list(r) for r in M])
    fi = np.searchsorted(pose["frames"], frames)
    if not np.array_equal(pose["frames"][fi], frames):
        raise RuntimeError(f"{name}: frames {frames[0]}-{frames[-1]} not in the saved poses")
    for j, b in enumerate(pose["keyed"]):
        rig.pose.bones[b].rotation_mode = "QUATERNION"
        Q = pose["q"][fi, j]
        for i in range(4):
            DB.key_series(rig, f'pose.bones["{b}"].rotation_quaternion', i, list(frames), Q[:, i])
    for j, b in enumerate(pose["loc"]):
        Lc = pose["l"][fi, j]
        for i in range(3):
            DB.key_series(rig, f'pose.bones["{b}"].location', i, list(frames), Lc[:, i])
    return c, rig


# ---------------------------------------------------------------- dressing

def dress_all(rows, poses, frames, parent, wr, rt, outf, lineup=False):
    """Every dancer's dressing: {name: {"rig": the dressed rig, "src": the solve rig, "coll", "method", "objs"}}."""
    lib = DB.link_people(sorted({p["person"] for p in poses.values()} if poses else set()))
    src_coll = bpy.data.collections.new("m5c_src")
    parent.children.link(src_coll)
    out = {}
    for name in sorted(rows):
        r = rows[name]
        tag = f"m5c_{name}"
        if poses is not None:
            sc_, src = source_rig(name, poses[name], lib, src_coll, frames)
        else:
            sc_, src = None, None
        if r["method"] == "lbs":
            sub = bpy.data.collections.new(tag)
            parent.children.link(sub)
            if src is None:        # (the lineup: the solve figure at rest, arms as the solve scales them)
                lib.update(DB.link_people([r["solve_fig"]]))
                c0, src = DB.local_copy(lib[r["solve_fig"]], f"src_{name}", src_coll)
                for pb in src.pose.bones:
                    pb.location = (0, 0, 0)
                    pb.rotation_mode = "QUATERNION"
                    pb.rotation_quaternion = (1, 0, 0, 0)
                DB.scale_arms(src, DB.Body(src), PROP)
                for o in [o for o in c0.objects if o.type == "MESH"]:
                    bpy.data.objects.remove(o)
            before = set(sub.objects)
            wr.dress(r["fig"], src, sub, tag)
            objs = [o for o in sub.objects if o not in before]
            tints = outf.tint(objs)
            out[name] = {"rig": src, "src": src, "coll": sub, "method": "lbs", "objs": objs, "tints": tints}
        else:
            if src is None:
                ident = bpy.data.objects.new(f"src_{name}", None)
                src_coll.objects.link(ident)
                src_ = ident
            else:
                src_ = src
            c_p, r_p = rt.add(r["fig"], src_, parent, f"{tag}_own", scale=r["scale"])
            objs = [o for o in c_p.objects if o.type == "MESH"]
            tints = outf.tint(objs)
            out[name] = {"rig": r_p, "src": src, "coll": c_p, "method": "retarget", "objs": objs, "tints": tints,
                         "item": rt.items[-1]}
    src_coll.hide_render = True
    return out


def retarget_prepare(items):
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
    return names, depth, levels


def hand_centre(rig, side):
    W = rig.matrix_world
    P = rig.pose.bones
    return np.array(W @ ((P[BN(side + "Hand")].head + P[BN(side + "HandMiddle1")].head) / 2))


# ---------------------------------------------------------------- lineup and faces

def studio(sc, sun=3.0, world=0.6):
    w = bpy.data.worlds.new("m5c_world")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.82, 0.82, 0.84, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = world
    for nm, rot, e in (("key", (math.radians(55), 0, math.radians(-25)), sun), ("fill", (math.radians(65), 0, math.radians(150)), sun * 0.35)):
        ld = bpy.data.lights.new(nm, "SUN")
        ld.energy = e
        o = bpy.data.objects.new(nm, ld)
        o.rotation_euler = rot
        sc.collection.objects.link(o)
    if ENGINE == "cycles":            # (CPU: the GPU left to the other projects' renders)
        sc.render.engine = "CYCLES"
        sc.cycles.device = "CPU"
        sc.cycles.use_denoising = True
    else:
        sc.render.engine = "BLENDER_EEVEE"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "None"
    sc.render.film_transparent = False


def arms_down(rig, deg=72.0):
    """Lower the arms from the rest pose's spread for a front view (each upper arm turned about the body's front axis)."""
    bpy.context.view_layer.update()
    for side, sgn in (("Left", 1), ("Right", -1)):
        pb = rig.pose.bones[BN(side + "Arm")]
        h = pb.head.copy()
        d = (pb.tail - pb.head).normalized()
        want = Vector((sgn * math.sin(math.radians(90 - deg)) * 0.45, 0.0, -1.0)).normalized()
        q = d.rotation_difference(want)
        pb.matrix = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ pb.matrix
        bpy.context.view_layer.update()


def lineup(a):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    rows = CC["dancers"]
    order = sorted(rows, key=lambda n: (rows[n]["slot"], rows[n]["role"] != "lead"))
    parent = bpy.data.collections.new("m5c_lineup")
    sc.collection.children.link(parent)
    wr, rt, outf = MCR.Wardrobe(), MCR.Retarget(), outfits()
    t0 = time.time()
    dd = dress_all(rows, None, None, parent, wr, rt, outf, lineup=True)
    per_row, dx = 20, 0.95
    cells = {}
    for i, n in enumerate(order):
        r_, c_ = divmod(i, per_row)
        x = (c_ - (per_row - 1) / 2) * dx
        rig = dd[n]["rig"]
        s = rows[n]["scale"] if dd[n]["method"] == "retarget" else 1.0
        rig.matrix_world = Matrix.Translation((x, 0.0, 0.0)) @ Matrix.Scale(s, 4)
        arms_down(rig)
        cells[n] = (r_, c_, x)
    nrows = (len(order) + per_row - 1) // per_row
    studio(sc)
    cam = bpy.data.objects.new("m5c_cam", bpy.data.cameras.new("m5c_cam"))
    sc.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    W_m = per_row * dx
    cam.data.ortho_scale = W_m
    cam.location = (0.0, -20.0, 1.0)
    cam.rotation_euler = (math.radians(90), 0, 0)
    sc.camera = cam
    px_w = 3800
    sc.render.resolution_x, sc.render.resolution_y = px_w, int(px_w * 2.1 / W_m)
    sc.eevee.taa_render_samples = a.samples
    if ENGINE == "cycles":
        sc.cycles.samples = a.samples
    cam.location.z = 1.0
    od = OUT / "lineup"
    od.mkdir(parents=True, exist_ok=True)
    floor = bpy.data.objects.new("m5c_floor", bpy.data.meshes.new("m5c_floor"))
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=30)
    bm.to_mesh(floor.data)
    sc.collection.objects.link(floor)
    for r_ in range(nrows):
        for n, (rr, cc, x) in cells.items():
            on = rr == r_
            for o in list(dd[n]["coll"].objects):
                o.hide_render = not on
        sc.render.filepath = str(od / f"row{r_}.png")
        bpy.ops.render.render(write_still=True)
    meta = {"order": order, "per_row": per_row, "dx": dx, "width_m": W_m, "px_w": px_w, "rows": nrows,
            "height_px": sc.render.resolution_y, "cam_z": 1.0, "cells": {n: list(v) for n, v in cells.items()},
            "tints": {n: dd[n]["tints"] for n in order}, "methods": {n: dd[n]["method"] for n in order}}
    (od / "lineup.json").write_text(json.dumps(meta, indent=1))
    print(f"M5CROWDDRESS lineup: {len(order)} dancers, {nrows} rows, {time.time() - t0:.0f} s", flush=True)


def faces(a):
    """Every figure the recast uses: the head, front and 35 degrees, 85 mm from about 1 m, in the studio's light."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    figs = sorted({r["fig"] for r in CC["dancers"].values()})
    if a.figs:                       # (only these: a new person's check before the casting takes them)
        figs = [int(x) for x in a.figs.split(",")]
    lib = DB.link_people(figs)
    parent = bpy.data.collections.new("m5c_faces")
    sc.collection.children.link(parent)
    studio(sc, sun=2.5, world=0.7)
    cam = bpy.data.objects.new("m5c_cam", bpy.data.cameras.new("m5c_cam"))
    sc.collection.objects.link(cam)
    cam.data.lens = 85
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = 360, 420
    sc.eevee.taa_render_samples = a.samples
    if ENGINE == "cycles":
        sc.cycles.samples = a.samples
    od = OUT / "faces"
    od.mkdir(parents=True, exist_ok=True)
    made = []
    for f in figs:
        c, rig = DB.local_copy(lib[f], f"face_{f}", parent)
        bpy.context.view_layer.update()
        hd = rig.pose.bones[BN("Head")]
        h = rig.matrix_world @ (hd.head + 0.55 * (hd.tail - hd.head))
        for view, ang in (("front", 0.0), ("q", 35.0)):
            th = math.radians(ang)
            loc = h + Vector((math.sin(th) * 1.25, -math.cos(th) * 1.25, 0.03))
            cam.location = loc
            cam.rotation_euler = (h - loc).to_track_quat("-Z", "Y").to_euler()
            sc.render.filepath = str(od / f"fig{f:02d}_{view}.png")
            bpy.ops.render.render(write_still=True)
        for o in list(c.objects):
            bpy.data.objects.remove(o)
        made.append(f)
    fj = od / "faces.json"
    if a.figs and fj.exists():       # (added to the figures already rendered)
        made = sorted(set(json.loads(fj.read_text())["figs"]) | set(made))
    fj.write_text(json.dumps({"figs": made}))
    print(f"M5CROWDDRESS faces: {len(made)} figures", flush=True)


# ---------------------------------------------------------------- the dressing on the solved motion

def dress(a):
    t0 = time.time()
    shot = a.shot
    Cz = np.load(ROOT / "renders" / "m5" / "cameras" / shot / "camera.npz")
    frames = [int(f) for f in Cz["frames"]]
    poses = load_poses(a.poses)
    rows = CC["dancers"]
    missing = sorted(set(rows) - set(poses))
    if missing:
        raise SystemExit(f"no saved poses for {missing[:5]} ...")
    pf = poses[next(iter(poses))]["frames"]
    if a.frames:                     # (another window of the saved poses, checked through the shot's camera)
        f0, f1 = (int(x) for x in a.frames.split("-"))
        frames = list(range(f0, f1 + 1))
    frames = [f for f in frames if pf[0] <= f <= pf[-1]]
    # the hall, the scale people as M5 swaps them (m5_cast scale_people), the class at its start pose (the rig's first
    # frame, 322, held before it, as the camera plan holds it), dressed as M5 casts it
    sw = M5CAST["scale_people"]
    for p in BR.CFG["people"]["list"]:
        if p["name"] in sw:
            p["who"] = sw[p["name"]]["new"]
    BR.CFG["people"]["apartment_who"] = sw["apartment"]["new"]
    info_b = BR.build(year="2015", state="lit", into_current=False, people=True)
    span = ("5.1", "5.2")
    if frames[-1] > 342:             # (a window inside the class's own solve: the class danced over it)
        import dance_steps as DS
        g = DS.Grid(swing=DS.default_cfg()["swing"])
        b1 = int(math.ceil(g.beat_at(frames[-1] / 30.0))) + 1
        span = ("5.1", f"{b1 // 4 + 1}.{b1 % 4 + 1}")
    info = D.add_dancers(span=span, lanes=None, into_current=True, checks=False, contacts=True)
    fl = info["floor"]
    sc = bpy.context.scene
    sc.render.fps = 30
    cast_done = STG.stage_cast(fl, M5CAST)
    t1 = time.time()
    parent = bpy.data.collections.new("m5c_crowd")
    sc.collection.children.link(parent)
    wr, rt, outf = MCR.Wardrobe(), MCR.Retarget(), outfits()
    dd = dress_all(rows, poses, np.array(frames), parent, wr, rt, outf)
    t2 = time.time()
    # the solve rigs checked against the saved keypoints (the 12 joints both define as bone heads)
    sc.frame_set(frames[0])
    bpy.context.view_layer.update()
    kp_err = 0.0
    for n, d_ in dd.items():
        K = poses[n]["kp"]
        if K is None:
            continue
        k = int(np.searchsorted(poses[n]["frames"], frames[0]))
        mine = MCT.kp_of(d_["src"])
        kp_err = max(kp_err, float(np.abs(mine[2:14] - K[k][2:14]).max()))
    print(f"M5CROWDDRESS solve rigs vs saved keypoints at {frames[0]}: {kp_err * 1000:.2f} mm", flush=True)
    # the retarget, every frame (meshes out of the depsgraph meanwhile)
    meshes = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_viewport]
    for o in meshes:
        o.hide_viewport = True
    items = [d_["item"] for d_ in dd.values() if d_["method"] == "retarget"]
    names, depth, levels = retarget_prepare(items)
    series = {it["tag"]: {n: (np.zeros((len(frames), 4)), np.zeros((len(frames), 3))) for n in names} for it in items}
    err_w = {}
    for k, f in enumerate(frames):
        sc.frame_set(f)
        bpy.context.view_layer.update()
        errs = MCT.solve_frame(items, depth, levels, first=(k == 0))
        for key, v in errs.items():
            err_w.setdefault("wrist" if "Hand" in key[1] else "ankle", []).append(v)
        for it in items:
            for n in names:
                loc_, q, _ = it["rig"].pose.bones[n].matrix_basis.decompose()
                Q, Lc = series[it["tag"]][n]
                if k and np.dot(Q[k - 1], q) < 0:
                    q = -q
                Q[k], Lc[k] = q, loc_
        if k % 20 == 0:
            print(f"M5CROWDDRESS retarget frame {f} ({k + 1}/{len(frames)}), {time.time() - t2:.0f} s", flush=True)
    for it in items:
        MCT.key_rig(it["rig"], series[it["tag"]], frames)
    t3 = time.time()
    # the checks, on the keyed result
    F = len(frames)
    dressed = {n: np.zeros((F, 18, 3)) for n in dd}
    solved = {n: np.zeros((F, 18, 3)) for n in dd}
    ball_d = {n: np.zeros((F, 2, 3)) for n in dd}
    ball_s = {n: np.zeros((F, 2, 3)) for n in dd}
    hands_d = {n: np.zeros((F, 2, 3)) for n in dd}
    hands_s = {n: np.zeros((F, 2, 3)) for n in dd}
    klass = {n: np.zeros((F, 18, 3)) for n in fl.dancers}
    for k, f in enumerate(frames):
        sc.frame_set(f)
        for n, d_ in dd.items():
            dressed[n][k] = MCT.kp_of(d_["rig"])
            solved[n][k] = MCT.kp_of(d_["src"])
            ball_d[n][k] = MCT.balls(d_["rig"])
            ball_s[n][k] = MCT.balls(d_["src"])
            hands_d[n][k] = [hand_centre(d_["rig"], s) for s in ("Left", "Right")]
            hands_s[n][k] = [hand_centre(d_["src"], s) for s in ("Left", "Right")]
        for n, d_ in fl.dancers.items():
            klass[n][k] = MCT.kp_of(d_.rig)
    checks = check(rows, dd, frames, dressed, solved, ball_d, ball_s, hands_d, hands_s, klass, err_w)
    checks["solve_rigs_vs_saved_kp_mm"] = round(kp_err * 1000, 3)
    checks["timing_s"] = {"hall_class": round(t1 - t0, 1), "dress": round(t2 - t1, 1), "retarget": round(t3 - t2, 1)}
    checks["class_cast"] = cast_done
    od = OUT / (shot if not a.frames else f"{shot}_{a.frames}")
    od.mkdir(parents=True, exist_ok=True)
    (od / "checks.json").write_text(json.dumps(checks, indent=1))
    np.savez_compressed(od / "joints.npz", frames=np.array(frames), names=np.array(sorted(dd)),
                        **{f"kp_{n}": dressed[n] for n in sorted(dd)})
    print("M5CROWDDRESS checks", json.dumps({k: v for k, v in checks.items() if k not in ("class_cast",)})[:3000], flush=True)
    for o in meshes:
        o.hide_viewport = False
    if a.no_render:
        return
    cam = bpy.data.objects.new(f"m5c_{shot}", bpy.data.cameras.new(f"m5c_{shot}"))
    sc.collection.objects.link(cam)
    cam.data.lens = float(Cz["lens"])
    cam.data.sensor_width = float(Cz["sensor_width"])
    cam.matrix_world = Matrix([list(r) for r in Cz["matrix_world"][0]])
    sc.camera = cam
    W, H = (int(x) for x in a.size.split("x"))
    BR.K.render_settings((W, H), a.samples, BR.YEAR["exposure"])
    BR.K.bloom(**BR.CFG["look"]["bloom"])
    sc.render.image_settings.color_mode = "RGB"
    sc.render.use_motion_blur = False
    cam.data.dof.use_dof = False
    (od / "final").mkdir(parents=True, exist_ok=True)
    t4 = time.time()
    mw = {int(f): Cz["matrix_world"][i] for i, f in enumerate(Cz["frames"])}
    for f in frames:                 # (a static camera: its first matrix outside the shot's own frames)
        mw.setdefault(f, Cz["matrix_world"][0])
    for f in frames[::a.every]:
        sc.frame_set(f)
        cam.matrix_world = Matrix([list(r) for r in mw[f]])
        sc.render.filepath = str(od / "final" / f"{f:04d}.png")
        bpy.ops.render.render(write_still=True)
    (od / "render.json").write_text(json.dumps({"frames": frames[::a.every], "size": [W, H], "samples": a.samples,
                                                "render_s": round(time.time() - t4, 1)}))
    print(f"M5CROWDDRESS rendered {len(frames[::a.every])} frames in {time.time() - t4:.0f} s", flush=True)


def check(rows, dd, frames, dressed, solved, ball_d, ball_s, hands_d, hands_s, klass, err_w):
    fps = 30.0
    F = len(frames)
    out = {"frames": [frames[0], frames[-1]], "dancers": len(dd),
           "methods": {m: sum(1 for d_ in dd.values() if d_["method"] == m) for m in ("lbs", "retarget")}}
    # feet: A2's rule (blender/m4_crowd_take.py): stance from the solve rig's ball (under 3 cm over its rest height and
    # slower than 0.1 m/s, 3 frames or more); the dressed ball's slide added over the stance and its height off the solve's
    feet = []
    for n, d_ in dd.items():
        rz_s = MCT.rest_ball_z(d_["src"])
        rz_d = MCT.rest_ball_z(d_["rig"]) if d_["method"] == "retarget" else rz_s
        cb, pb_ = ball_s[n], ball_d[n]
        for s_ in range(2):
            h = cb[:, s_, 2] - rz_s[s_]
            v = np.r_[0.0, np.linalg.norm(np.diff(cb[:, s_, :2], axis=0), axis=1) * fps]
            st = (h < 0.03) & (v < 0.1)
            i = 0
            while i < F:
                if not st[i]:
                    i += 1
                    continue
                j = i
                while j + 1 < F and st[j + 1]:
                    j += 1
                if j - i + 1 >= 3:
                    seg, cseg = pb_[i:j + 1, s_], cb[i:j + 1, s_]
                    added = float(np.linalg.norm((seg[:, :2] - seg[0, :2]) - (cseg[:, :2] - cseg[0, :2]), axis=1).max())
                    off = float(np.abs(seg[:, 2] - rz_d[s_] - (cseg[:, 2] - rz_s[s_])).max())
                    drift = float(np.linalg.norm(cseg[:, :2] - cseg[0, :2], axis=1).max())
                    feet.append({"dancer": n, "method": d_["method"], "foot": "LR"[s_], "frames": [frames[i], frames[j]],
                                 "added_slide_cm": round(added * 100, 2), "off_floor_cm": round(off * 100, 2),
                                 "solve_creep_cm": round(drift * 100, 2)})
                i = j + 1
    feet.sort(key=lambda r: -max(r["added_slide_cm"], r["off_floor_cm"]))
    out["feet"] = {"stances": len(feet), "flagged_over_1cm": sum(1 for r in feet if r["added_slide_cm"] > 1 or r["off_floor_cm"] > 1),
                   "max_added_slide_cm": max([r["added_slide_cm"] for r in feet] or [0]),
                   "p95_added_slide_cm": round(float(np.percentile([r["added_slide_cm"] for r in feet], 95)), 2) if feet else 0,
                   "max_off_floor_cm": max([r["off_floor_cm"] for r in feet] or [0]),
                   "max_solve_creep_cm": max([r["solve_creep_cm"] for r in feet] or [0]),
                   "worst": feet[:10]}
    # joined hands: each couple's four hand pairings, where the solve's hand centres are within 9 cm
    hj = []
    for n, r in rows.items():
        if r["role"] != "lead":
            continue
        fo = r["partner"]
        for a_ in range(2):
            for b_ in range(2):
                ds = np.linalg.norm(hands_s[n][:, a_] - hands_s[fo][:, b_], axis=1)
                dd_ = np.linalg.norm(hands_d[n][:, a_] - hands_d[fo][:, b_], axis=1)
                m = ds < 0.09
                if m.sum():
                    hj.append({"couple": r["slot"], "hands": f"{'LR'[a_]}/{'LR'[b_]}", "frames": int(m.sum()),
                               "solve_max_cm": round(float(ds[m].max()) * 100, 2),
                               "dressed_max_cm": round(float(dd_[m].max()) * 100, 2),
                               "added_max_cm": round(float((dd_[m] - ds[m]).max()) * 100, 2),
                               "methods": f"{dd[n]['method']}/{dd[fo]['method']}"})
    hj.sort(key=lambda x: -x["added_max_cm"])
    out["hands"] = {"joined_pairs": len(hj), "joined_frames": sum(x["frames"] for x in hj),
                    "max_dressed_cm": max([x["dressed_max_cm"] for x in hj] or [0]),
                    "max_added_cm": max([x["added_max_cm"] for x in hj] or [0]),
                    "pairs_added_over_1cm": sum(1 for x in hj if x["added_max_cm"] > 1.0), "worst": hj[:10]}
    out["targets_cm"] = {c: {"max": round(max(v) * 100, 3), "p99": round(float(np.percentile(v, 99)) * 100, 3)}
                         for c, v in err_w.items()}
    # bodies through bodies across couples (capsules), dressed and as solved; the class (held) included
    group = {n: rows[n]["slot"] for n in dd}
    K = {n: dressed[n] for n in dd}
    S = {n: solved[n] for n in dd}
    for n, kk in klass.items():
        K[f"class:{n}"] = kk
        S[f"class:{n}"] = kk
        group[f"class:{n}"] = f"class_{n[-1]}"     # (lane: a class lead and follow of one lane don't count)

    def through(KK):
        keys = list(KK)
        caps = {k_: CL.caps_v(KK[k_]) for k_ in keys}
        res = []
        for i in range(len(keys)):
            for j in range(i + 1, len(keys)):
                if group[keys[i]] == group[keys[j]]:
                    continue
                if keys[i].startswith("class:") and keys[j].startswith("class:"):
                    continue
                if np.linalg.norm(KK[keys[i]][:, 1, :2] - KK[keys[j]][:, 1, :2], axis=1).min() > 2.6:
                    continue
                A0, A1, ra = caps[keys[i]]
                B0, B1, rb = caps[keys[j]]
                d = CL.seg_dist_v(A0[:, :, None], A1[:, :, None], B0[:, None], B1[:, None]) - ra[None, :, None] - rb[None, None, :]
                m = d.reshape(F, -1).min(1)
                res.append((round(float(m.min()), 3), int(frames[int(m.argmin())]), keys[i], keys[j], int((m < 0.02).sum())))
        res.sort()
        return res

    rd, rs_ = through(K), through(S)
    out["clearance"] = {"dressed": {"pairs_under_2cm": sum(1 for p in rd if p[0] < 0.02), "closest": rd[:8]},
                        "as_solved": {"pairs_under_2cm": sum(1 for p in rs_ if p[0] < 0.02), "closest": rs_[:8]}}
    # within a couple: a limb capsule into the partner's torso capsule, deeper dressed than solved
    limbs = [(2, 3), (3, 4), (5, 6), (6, 7), (8, 9), (9, 10), (11, 12), (12, 13)]

    def pen(KA, KB):
        """(F,) the deepest of A's limb segments into B's torso (neck to mid-hip, radius 0.14): negative inside."""
        tor0, tor1 = KB[:, 1], (KB[:, 8] + KB[:, 11]) / 2
        best = np.full(len(KA), 9.0)
        for a_, b_ in limbs:
            d = CL.seg_dist_v(KA[:, a_][:, None], KA[:, b_][:, None], tor0[:, None], tor1[:, None])[:, 0] - 0.14 - 0.045
            best = np.minimum(best, d)
        return best

    wc = []
    for n, r in rows.items():
        if r["role"] != "lead":
            continue
        fo = r["partner"]
        for x, y in ((n, fo), (fo, n)):
            dD, dS = pen(dressed[x], dressed[y]), pen(solved[x], solved[y])
            worse = dS - dD
            k = int(worse.argmax())
            if dD[k] < 0 and worse[k] > 0.01:
                wc.append({"limb_of": x, "into": y, "frame": frames[k], "dressed_cm": round(float(dD[k]) * 100, 2),
                           "solved_cm": round(float(dS[k]) * 100, 2), "deeper_cm": round(float(worse[k]) * 100, 2),
                           "frames_deeper_1cm": int(((worse > 0.01) & (dD < 0)).sum())})
    wc.sort(key=lambda x: -x["deeper_cm"])
    out["within_couple"] = {"limbs_deeper_than_solved_over_1cm": len(wc), "worst": wc[:10]}
    # how far the dressed body's joints sit from the solve's (the retarget's proportions), per joint class
    jd = {}
    for nm, ids in (("shoulder", (2, 5)), ("elbow", (3, 6)), ("wrist", (4, 7)), ("hip", (8, 11)), ("knee", (9, 12)), ("ankle", (10, 13))):
        v = np.concatenate([np.linalg.norm(dressed[n][:, list(ids)] - solved[n][:, list(ids)], axis=2).ravel() for n in dd])
        jd[nm] = {"median_cm": round(float(np.median(v)) * 100, 2), "max_cm": round(float(v.max()) * 100, 2)}
    out["joint_offsets_vs_solve"] = jd
    out["limb_jumps_dressed"] = MCT.jumps({n: dressed[n] for n in dd})
    out["limb_jumps_solved"] = MCT.jumps({n: solved[n] for n in dd})
    return out


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--what", default="dress")
    ap.add_argument("--shot", default="S1.2")
    ap.add_argument("--poses", default="s12")
    ap.add_argument("--size", default="640x352")
    ap.add_argument("--samples", type=int, default=16)
    ap.add_argument("--every", type=int, default=1)
    ap.add_argument("--frames", default="", help="dress: frames a-b of the saved poses instead of the shot's")
    ap.add_argument("--figs", default="", help="faces: only these figures (added to faces.json)")
    ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--engine", default="eevee", help="lineup and faces: eevee, or cycles on the CPU")
    a = ap.parse_args(argv)
    global ENGINE
    ENGINE = a.engine
    {"lineup": lineup, "faces": faces, "dress": dress}[a.what](a)


if __name__ == "__main__":
    main()
