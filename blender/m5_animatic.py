"""M5 stage 3, the Blender animatic (config/m5_animatic.json; decisions 68 stage 3): one shot camera-real at 540p, no
generation. Driven by scripts/m5/animatic.py.

The rig is pinned first: dance.py and dance_steps.py (and config/dance.json) are imported from the accepted commit's copy
in scratch/m5_animatic/pinroot (scripts/m5/animatic.py pin), so round 32's edits to the working copies don't reach the
animatic, and the footwork caches are the committed round's.

--what poses --window <w> --groups <g,...>: the crowd's poses over one span window (config spans), by
  blender/m5_crowd_poses.py's run (the rig's own crowd solve, read-only), into renders/m5/animatic/poses/<w>_g<g>.npz/json;
  the windows are the class's accepted spans, so the poses match renders/m5/crowd_solved/<span> (reported, vs_rig_export).
--what shot --shot <id>: the shot as the camera plan has it (config/m5_cameras.json, renders/m5/cameras/<shot>/):
  - the hall for the shot's year (blender/ballroom.py build(), state "lit", the scale people as M5 swaps them,
    config/m5_cast.json scale_people), in M4/M5's camera-real look (config/m4_look.json crowd.probe_c.look: the fill down
    and the practicals up, the year's exposure + 0.3, bloom; the wides' haze, the year's elsewhere; motion blur at 0.5;
    depth of field on the favoured dancer's head per frame);
  - the class solved from its accepted span's start past the shot (blender/dance.py add_dancers, the cached footwork),
    dressed as M5 casts it (blender/m4_stage.py stage_cast, config/m5_cast.json), the shot's hidden dancers left out;
    before the rig's first frame (322) the class holds its start pose;
  - the crowd dressed on its solved motion (blender/m5_crowd_dress.py's solve rigs, dressing and retarget, the cast
    config/m5_crowd_cast.json), the shot's hidden and cleared crowd dancers left out, and those never in frame culled;
    the outfits' tint cycle advanced over every crowd dancer in name order, so each wears the same colours in every
    shot;
  - the 2015 perimeter people (decisions 91 K11; config/m4_look.json crowd.perimeter, A2's placement,
    blender/m4_crowd.py perimeter, its own seed), apart from their floor copies;
  - the camera from camera.npz (matrix for matrix, its lens and sensor), the rig's time per frame from its rig_frames
    (chorus 1's tape: the pause, the slowed resume, the four beats behind; decisions 76); a paper shot's stand-in
    camera, marked PLACEHOLDER.
  Renders renders/m5/animatic/<shot>/frames/<song frame>.png (a frame repeated in the tape's pause is rendered once and
  copied) and <shot>/shot.json: the time map, the camera against camera.npz at three frames, who's in, hidden, cleared
  and culled, the figures in the scene, the dark-skinned dancers in frame, timings. --test renders the middle frame
  only (and times it); --frames a-b a range.
Usage: blender -b --factory-startup -t 4 --python blender/m5_animatic.py -- --what shot --shot S2.2 [--test]
"""
import argparse
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
AN = json.loads((ROOT / "config" / "m5_animatic.json").read_text())
PIN = ROOT / AN["rig_pin"]["dir"]
if not (PIN / "blender" / "dance.py").exists():
    raise SystemExit(f"no rig pin at {PIN}: run scripts/m5/animatic.py pin")
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(PIN / "blender"))
import dance_steps as DS  # noqa: E402  (pinned)
import dance as D  # noqa: E402  (pinned)
assert Path(DS.__file__).parent == PIN / "blender" and Path(D.__file__).parent == PIN / "blender", (DS.__file__, D.__file__)
print("M5ANIM pinned", D.__file__, DS.__file__, flush=True)

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

OUT = ROOT / AN["out"]
CAMS = json.loads((ROOT / "config" / "m5_cameras.json").read_text())
SHOT_T = json.loads((ROOT / "timing" / "shot_times.json").read_text())["shots"]
FPS = AN["fps"]


def load_dress():
    sys.path.insert(0, str(ROOT / "scripts" / "m4"))
    import m5_crowd_dress as MCD
    return MCD


# ---------------------------------------------------------------- poses

def do_poses(a):
    import m5_crowd_poses as MCP
    MCP.OUT = OUT / "poses"
    w = AN["spans"][a.window]
    b0, b1 = w["beats"]
    for g in [int(x) for x in a.groups.split(",")]:
        MCP.run(b0, b1, g, a.window)


# ---------------------------------------------------------------- the shot

def window_of(fr):
    for k, v in AN["spans"].items():
        if k.startswith("_"):
            continue
        if v["frames"][0] <= fr <= v["frames"][1]:
            return k
    raise SystemExit(f"no span window holds frame {fr}")


def beat_bar(b):
    b = int(b)
    return f"{b // 4 + 1}.{b % 4 + 1}"


def time_map(sid, C):
    """[(song frame, scene time, camera matrix 4x4, frozen)] for the shot's edit frames, and the camera data."""
    paper = C["status"] == "paper"
    st = SHOT_T[sid]
    if C.get("_override"):
        # a stand-in camera the decisions name for the animatic (config camera_override): static, from its loc and target
        ov = C["_override"]
        f0, f1 = C["frames"]
        loc, tgt = Vector(ov["loc"]), Vector(ov["target"])
        q = (tgt - loc).to_track_quat("-Z", "Y")
        M = (Matrix.Translation(loc) @ q.to_matrix().to_4x4())
        cam = {"lens": float(ov["lens"]), "sensor_width": 36.0, "npz": None}
        mats = {f: np.array(M) for f in range(f0, f1 + 1)}
        rig = {f: float(f) for f in range(f0, f1 + 1)}
    elif paper:
        f0, f1 = st["start_frame"], st["end_frame"] - 1
        sc_ = C["stand_in_camera"]
        loc, tgt = Vector(sc_["loc"]), Vector(sc_["target"])
        q = (tgt - loc).to_track_quat("-Z", "Y")
        M = (Matrix.Translation(loc) @ q.to_matrix().to_4x4())
        cam = {"lens": float(sc_["lens"]), "sensor_width": 36.0, "npz": None}
        mats = {f: np.array(M) for f in range(f0, f1 + 1)}
        rig = {f: float(f) for f in range(f0, f1 + 1)}
    else:
        f0, f1 = C["frames"]
        with np.load(ROOT / C["path"]) as Z_:
            Z = {k: np.array(Z_[k]) for k in Z_.files}     # (read whole at once: the camera plan may rewrite it mid-render)
        fr = [int(x) for x in Z["frames"]]
        cam = {"lens": float(Z["lens"]), "sensor_width": float(Z["sensor_width"]), "npz": Z}
        mats = {f: Z["matrix_world"][fr.index(f)] for f in range(f0, f1 + 1)}
        rig = {f: float(Z["rig_frames"][fr.index(f)]) for f in range(f0, f1 + 1)}
        taped = {x["shot"] for x in _SEQ.get("tape", {}).get("segments", [])}
        tape = {f: tape_rig_frame(f, sid) for f in range(f0, f1 + 1)} if sid in taped else rig
        if any(abs(tape[f] - rig[f]) > 1e-3 for f in tape):
            # the plan's camera was made on an older tape: re-indexed by the rig time each frame shows
            rf_old = np.asarray(Z["rig_frames"], float)
            M_old = [Matrix([list(r_) for r_ in m]) for m in Z["matrix_world"]]
            for f in tape:
                r = tape[f]
                k = int(np.clip(np.searchsorted(rf_old, r) - 1, 0, len(rf_old) - 2))
                u = float(np.clip((r - rf_old[k]) / max(1e-9, rf_old[k + 1] - rf_old[k]), 0.0, 1.0))
                mats[f] = np.array(M_old[k].lerp(M_old[k + 1], u))
            CAM_REINDEX[sid] = {"from_rig": [round(rig[f0], 3), round(rig[f1], 3)], "to_rig": [round(tape[f0], 3), round(tape[f1], 3)]}
            rig = tape
    cs = AN["class_start_frame"]
    rows = []
    P = AN["tape"]["pause"]
    frozen_at = None
    for f in range(f0, f1 + 1):
        r = rig[f]
        t = float(f) if (f < cs and abs(r - cs) < 1e-6) else r
        M = mats[f]
        frozen = False
        if sid == P["shot"] and rows and abs(rows[-1][1] - t) < 1e-6:
            # the tape's pause: the whole frame frozen at its first paused frame, the camera too
            if frozen_at is None:
                frozen_at = rows[-1][2]
                rows[-1] = (rows[-1][0], rows[-1][1], frozen_at, True)
            M = frozen_at
            frozen = True
        rows.append((f, t, M, frozen))
    return rows, cam, (f0, f1)


CAM_REINDEX = {}
_SEQ = json.loads((ROOT / "config" / "m5_sequence.json").read_text())
_G = None


def tape_rig_frame(f, sid):
    """Song frame -> the rig's frame through chorus 1's tape, as scripts/m5/camera_plan.py rig_frame (its Grid, its
    segments, the padding rule) with the tape as config/m5_sequence.json has it now."""
    global _G
    if _G is None:
        _G = DS.Grid()
    segs = _SEQ.get("tape", {}).get("segments", [])
    if not segs or _SEQ["shots"].get(sid, {}).get("b", [999])[0] >= 90:
        return float(f)
    b = _G.beat_at(f / FPS)
    own = [x for x in segs if x["shot"] == sid]
    # decisions 97 (A15): a taped shot's frames take its own segment, so a cut a hair before the segment's beat (S4.2's
    # first frame, 0.08 frames before 76 on the rig's grid) plays its own segment, not the shot before's
    s = next((x for x in own if x["b0"] <= b < x["b1"]), None)
    if s is None and own and own[0]["b0"] - 0.25 <= b < own[0]["b0"] and abs(_SEQ["shots"][sid]["b"][0] - own[0]["b0"]) < 1e-6:
        s = own[0]                                        # (only where the shot opens on its segment: S4.2, not S4.1)
    if s is None and own and b >= own[-1]["b1"] and _SEQ["shots"][sid]["b"][1] <= own[-1]["b1"] + 1e-6:
        s = own[-1]                                       # (the padding past a taped shot carries its own play on)
    if s is None:
        s = next((x for x in segs if x["b0"] <= b < x["b1"] and x["shot"] == sid), None)
    if s is None:
        return float(f)
    return _G.time(s["rig"] + (b - s["b0"]) * s["speed"]) * FPS


def project(M, lens, sw, size, P):
    """World points P (N,3) through a camera (matrix_world M, lens, sensor width, horizontal fit) -> (N,2) pixels
    (x right, y down) and in-front flags."""
    Mi = np.linalg.inv(np.asarray(M))
    Q = (np.c_[P, np.ones(len(P))] @ Mi.T)[:, :3]
    z = -Q[:, 2]
    W, H = size
    s = lens / (sw / 2.0)
    with np.errstate(divide="ignore", invalid="ignore"):
        x = Q[:, 0] / z * s
        y = Q[:, 1] / z * s * (W / H)
    px = np.c_[(x + 1) / 2 * W, (1 - y) / 2 * H]
    return px, z > 0.05


def in_frame(M, cam, size, P, margin):
    px, front = project(M, cam["lens"], cam["sensor_width"], size, P)
    W, H = size
    mx, my = W * margin, H * margin
    ok = front & (px[:, 0] >= -mx) & (px[:, 0] <= W + mx) & (px[:, 1] >= -my) & (px[:, 1] <= H + my)
    return ok


def laptop_page(BR):
    """Decisions 97 (A11): the status page (the M3 kit's 16:10 laptop texture) on the DJ laptop's screen in its cut state,
    in place of ballroom.py's procedural green; the state's switch and the screen's light are ballroom.py's."""
    img = ROOT / AN["laptop_page"]
    m = BR.OBJ["laptop_screen"].active_material
    nt = m.node_tree
    fac = BR.K.REG["laptop"][0]
    sel = fac.node
    b_in = sel.inputs[7]                                  # (ShaderNodeMix RGBA: B_Color, as ballroom_kit's mix sets it)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(img), check_existing=True)
    uv = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(uv.outputs["UV"], tex.inputs["Vector"])
    hs = nt.nodes.new("ShaderNodeHueSaturation")
    hs.inputs["Value"].default_value = AN.get("laptop_page_value", 0.3)
    nt.links.new(tex.outputs["Color"], hs.inputs["Color"])
    for lk in list(b_in.links):
        nt.links.remove(lk)
    nt.links.new(hs.outputs["Color"], b_in)
    return {"image": AN["laptop_page"], "screen": [round(v, 3) for v in BR.OBJ["laptop_screen"].location]}


def sliver(Sv, cam_M=None):
    """Decisions 97 (A12): a sliver of the street's light on the frozen joined hands (S9.8): a narrow spot from the street
    windows' side onto the main couple's nearest wrists at the freeze (renders/m3/dance/freeze joints, as placed)."""
    Z = np.load(ROOT / "renders" / "m3" / "dance" / "freeze" / "joints.npz")
    a_, b_ = Z["kp_follow3"][0], Z["kp_lead1"][0]
    best = min(((i, j, float(np.linalg.norm(a_[i] - b_[j]))) for i in (4, 7) for j in (4, 7)), key=lambda x: x[2])
    hands = Vector(((a_[best[0]] + b_[best[1]]) / 2).tolist())
    if Sv.get("from_camera") and cam_M is not None:
        # from the camera's side (what the close sees is what's lit), a little above and to the street's side
        cp = Vector(np.asarray(cam_M)[:3, 3].tolist())
        d_ = (cp - hands)
        d_.z = 0.0
        d_.normalize()
        side = Vector((-d_.y, d_.x, 0.0))
        dist, up, lat = Sv["from_camera"]
        pos = hands + d_ * dist + Vector((0, 0, up)) + side * lat
    else:
        pos = hands + Vector(Sv["from"])
    ld = bpy.data.lights.new("m5a_sliver", "SPOT")
    ld.energy = Sv["energy"]
    ld.spot_size = math.radians(Sv["cone_deg"])
    ld.spot_blend = Sv.get("blend", 0.4)
    ld.color = Sv.get("color", (0.62, 0.7, 1.0))
    ld.use_shadow = True
    o = bpy.data.objects.new("m5a_sliver", ld)
    bpy.context.scene.collection.objects.link(o)
    o.location = pos
    o.rotation_euler = (hands - pos).to_track_quat("-Z", "Y").to_euler()
    return {"hands": [round(v, 3) for v in hands], "light_at": [round(v, 3) for v in pos], "energy": Sv["energy"],
            "cone_deg": Sv["cone_deg"]}


def window_state(BR):
    """The window across the street as ballroom.py builds it for the year (dark / glow / lit) and the light state's
    apartment level now."""
    from ballroom import YEAR, STATE
    lvl = BR.CFG["states"][STATE["state"]].get("apartment", 1.0)
    mode = YEAR["apartment"]
    return mode if (mode == "dark" or lvl > 0) else "off"


def window_seen(camo, cam, size, BR):
    """The apartment window across the street through the camera: 9 points on its glass, in frame and not blocked by
    anything opaque (a ray cast through the scene, passing glass and the haze) -> (in frame, seen) counts."""
    LAY = BR.CFG["layout"]
    ap = LAY["apartment"]
    fx = LAY["facade_x"]
    sc = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    M = np.array(camo.matrix_world)
    org = camo.matrix_world.translation
    pts = [Vector((fx + 0.3, ap["y"] + dy * ap["width"] / 2 * 0.8, ap["z"][0] + (ap["z"][1] - ap["z"][0]) * (0.5 + dz * 0.4)))
           for dy in (-1, 0, 1) for dz in (-1, 0, 1)]
    inside = in_frame(M, cam, size, np.array([list(p) for p in pts]), 0.0)
    seen = 0
    for p, ok in zip(pts, inside):
        if not ok:
            continue
        d = (p - org)
        L = d.length
        d.normalize()
        o_ = org.copy()
        blocked = False
        for _ in range(12):
            hit, loc, nrm, idx, ob, mw = sc.ray_cast(dg, o_, d, distance=L - (o_ - org).length - 0.02)
            if not hit:
                break
            nm = ob.name.lower() if ob else ""
            if "glass" in nm or "haze" in nm or "apartment" in nm:
                o_ = loc + d * 0.01
                continue
            blocked = True
            break
        seen += 0 if blocked else 1
    return int(inside.sum()), seen


def freeze_frame():
    import dance_clones as DCL
    return DCL.frame_of(DCL.CL["freeze"]["b"])


def phone_points():
    """S9.9's phone (ballroom.phone): at her hip, its glow toward her face, from the accepted freeze's first frame (the
    main couple as placed)."""
    Z = np.load(ROOT / "renders" / "m3" / "dance" / "freeze" / "joints.npz")
    k = Z["kp_follow3"][0]
    hip = (k[8] + k[11]) / 2
    sh = (k[2] + k[5]) / 2
    fwd = np.cross(k[2] - k[5], [0, 0, 1.0])
    fwd = fwd / (np.linalg.norm(fwd) or 1.0)
    face = k[0]
    phone = hip + (sh - hip) * 0.35 + fwd * 0.12
    return {"phone_at": [round(float(x), 3) for x in phone], "face_at": [round(float(x), 3) for x in face]}


def setup_clones(sid, C, log, BR, STG):
    """The clone floor (round 30, blender/dance_clones.py; decisions 86, 87): its solve over the exported span exactly
    (223 to just past the freeze, contacts on, as dance_clones.solve), the main couple moved as placed, every dancer but the
    Follow dressed in the clone builds by M4's transfer (m4_stage.stage_clones: lead fig 36, follow fig 25, one face per
    role: decisions 68), the clone lead and the clone follow each instanced on every slot as dance_clones.render places
    them (rotated about z, never mirrored), a slot's lead or follow left out where the shot hides it; S8.3a's watchers."""
    import dance_clones as DCL
    if hasattr(DCL, "set_whispers"):
        DCL.set_whispers(D)
    cfg = D.cfg_load()
    CLc = DCL.CL
    b0 = DCL.span_list()[0][1][0]
    b1 = CLc["freeze"]["b"] + 0.25
    t0 = time.time()
    fl = DCL.CloneFloor(cfg, b0, b1)
    fl.solve(checks=False, contacts=True)
    SD_ = ROOT / CLc.get("solve_dir", "renders/m3/clones_solve")
    pl = json.loads((SD_ / "place.json").read_text())
    geo = json.loads((SD_ / "geometry.json").read_text())["geo"]
    # the solve against the rig's own (joints_solved.npz), every frame, every solved dancer
    Z = np.load(SD_ / "joints_solved.npz")
    zf = [int(x) for x in Z["frames"]]
    dev = {}
    for nm in fl.kp:
        if f"kp_{nm}" not in Z.files:
            continue
        both = [f for f in zf if fl.frames[0] <= f <= fl.frames[-1]]
        A_ = np.asarray([fl.kp[nm][f - fl.frames[0]] for f in both])
        B_ = Z[f"kp_{nm}"][[zf.index(f) for f in both]]
        dev[nm] = round(float(np.abs(A_ - B_).max()), 6)
    F = CLc["follow"]
    for nm in (F["name"], F["lead_name"]):
        fl.dancers[nm].rig.location = (pl["main_moved_m"][0], pl["main_moved_m"][1], 0.0)
    hidden = set(C.get("hidden") or [])
    class_hidden = [n for n in hidden if n in fl.dancers]
    ST = STG.ST
    builds = CLc["builds"]
    if (ST["lead_donor"], ST["follow_donor"]) != (builds["lead"]["donor"], builds["follow"]["donor"]):
        raise SystemExit(f"the staged donors {ST['lead_donor']}/{ST['follow_donor']} aren't the clone builds' {builds}")
    st = {"info": {"floor": fl}, "S": {"couple": [F["name"]]}, "hidden": class_hidden}
    done = STG.stage_clones(st, follow_face=AN["clones"]["follow_face"])
    for nm in class_hidden:
        for o in fl.dancers[nm].coll.all_objects:
            o.hide_render = True
    # the clone couple, each role its own source collection, instanced on every slot
    sc = bpy.context.scene
    srcs = {}
    for nm, role in (("clone_lead", "lead"), ("clone_follow", "follow")):
        c_ = fl.dancers[nm].coll
        fl.coll.children.unlink(c_)
        src = bpy.data.collections.new(f"m5a_clone_{role}_src")
        src.children.link(c_)
        srcs[role] = src
    sp_default = None
    inst, skipped = 0, []
    for t in DCL.targets(geo):
        ang = t["angle"]
        R = Matrix.Rotation(ang, 4, "Z")
        if t.get("src_point") is not None:
            sp = np.array(t["src_point"])
        else:
            if sp_default is None:
                k = Z["kp_clone_follow"][0]
                sp_default = np.array([(k[8, 0] + k[11, 0]) / 2, (k[8, 1] + k[11, 1]) / 2, 0.0])
            sp = sp_default
        dst = np.array(t["dst"])
        c_, s_ = math.cos(ang), math.sin(ang)
        tr_ = dst - np.array([c_ * sp[0] - s_ * sp[1], s_ * sp[0] + c_ * sp[1], 0.0])
        for role in ("lead", "follow"):
            if t[role] in hidden:
                skipped.append(t[role])
                continue
            e = bpy.data.objects.new(f"m5a_inst_{t['slot']}_{role}", None)
            e.instance_type = "COLLECTION"
            e.instance_collection = srcs[role]
            e.matrix_world = Matrix.Translation(tuple(tr_)) @ R
            sc.collection.objects.link(e)
            inst += 1
    # S8.3a's watchers at the mezzanine rail (decisions 88 C24): still clone figures, rows of the same face
    wat = []
    Wc = AN["clones"].get("watchers", {}).get(sid)
    tilt = None
    if Wc:
        tilt = watchers(Wc, BR, wat)
    log["clones"] = {"span": [b0, b1], "solve_frames": [fl.frames[0], fl.frames[-1]], "freeze_frame": freeze_frame(),
                     "vs_rig_solve_m": dev, "main_moved_m": pl["main_moved_m"], "dressed": done,
                     "instances": inst, "hidden_slots": skipped,
                     "watchers": {"fig": Wc["fig"], "n": len(wat), "head_tilt": tilt} if Wc else None,
                     "follow_face": AN["clones"]["follow_face"], "solve_s": round(time.time() - t0, 1)}
    log["class_hidden"] = class_hidden
    log["class_people"] = {n: {"fig": d.track.person, "donor": None if n == F["name"] else
                               (builds["follow"]["donor"] if d.track.role == "follow" else builds["lead"]["donor"]),
                               "label": n} for n, d in fl.dancers.items()}
    log["class_vs_accepted_joints"] = {"span": "clones (the rig's solve)", "frames": len(fl.frames),
                                       "max_abs_m": max(dev.values()) if dev else None}
    return fl, class_hidden


def slot_line(sid, C, W, rows, cam, BR):
    """Decisions 101 (human interventions 39): the slot line as part of the scene, not an overlay: a glowing strip on the
    floor (emissive, a few cm wide) with a soft glow onto the boards (a long thin area light just above it), so dancers'
    bodies and feet pass in front of it. It runs the main couple's own slot end to end as the rig places it at that beat:
    the lane nearest the couple's mean pelvis over the shot (config/world.json class_line: slots along X, centred on 0,
    half length 2.2), moved with the main couple where the clone floor moves them. S1.2: it glows on from the centre out
    as the floor starts (the kit's reveal)."""
    SL = AN["slot_line"]
    WL = json.loads((ROOT / "config" / "world.json").read_text())["class_line"]
    mc = C.get("main_couple") or ["follow3", "lead2"]
    span = "clones" if W.get("kind") == "clones" else (win_of_joints(rows))
    Z = np.load(ROOT / "renders" / "m3" / "dance" / span / "joints.npz")
    fr = [int(x) for x in Z["frames"]]
    want = [min(max(int(round(r[1])), fr[0]), fr[-1]) for r in rows]
    ys = []
    for nm in mc:
        K = Z[f"kp_{nm}"][[fr.index(f) for f in want]]
        ys.append(((K[:, 8, 1] + K[:, 11, 1]) / 2).mean())
    y_c = float(np.mean(ys))
    lane = min(WL["lane_y"], key=lambda y: abs(y - y_c))
    dx = dy = 0.0
    if W.get("kind") == "clones":
        import dance_clones as DCL
        pl = json.loads((ROOT / DCL.CL.get("solve_dir", "renders/m3/clones_solve") / "place.json").read_text())
        dx, dy = pl["main_moved_m"]
    H = WL["slot_half_length"]
    y = lane + dy
    x0, x1 = -H + dx, H + dx
    wdt = SL["width_m"]
    # the strip
    me = bpy.data.meshes.new("m5a_slot_line")
    me.from_pydata([(x0, y - wdt / 2, SL["z"]), (x1, y - wdt / 2, SL["z"]), (x1, y + wdt / 2, SL["z"]), (x0, y + wdt / 2, SL["z"])],
                   [], [(0, 1, 2, 3)])
    ob = bpy.data.objects.new("m5a_slot_line", me)
    bpy.context.scene.collection.objects.link(ob)
    m = bpy.data.materials.new("m5a_slot_line")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission")
    col = [int(SL["color"][i:i + 2], 16) / 255.0 for i in (1, 3, 5)]
    em.inputs["Color"].default_value = (*[c_ ** 2.2 for c_ in col], 1.0)
    em.inputs["Strength"].default_value = SL["strength"]
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    me.materials.append(m)
    ob.visible_shadow = False
    # its glow on the boards
    ld = bpy.data.lights.new("m5a_slot_glow", "AREA")
    ld.shape = "RECTANGLE"
    ld.size, ld.size_y = (x1 - x0), SL["glow_width_m"]
    ld.energy = SL["glow_w"]
    ld.color = tuple(c_ ** 2.2 for c_ in col)
    ld.use_shadow = False
    lo = bpy.data.objects.new("m5a_slot_glow", ld)
    bpy.context.scene.collection.objects.link(lo)
    lo.location = ((x0 + x1) / 2, y, SL["glow_z"])
    LO = lo
    # S1.2's reveal: drawn out from the centre over `frames`, the glow rising over `glow_frames`
    rv = SL["shots"][sid].get("reveal")
    f0 = rows[0][0]
    if rv:
        sc_ = bpy.context.scene
        # (the scene's time is the song frame before the class starts; keyed on the scene time of the shot's frames)
        t0 = float(rows[0][1])
        ob.location = ((x0 + x1) / 2, 0, 0)
        for v in me.vertices:
            v.co.x -= (x0 + x1) / 2
        # the glow drawn out with the strip: the area light parented to it, so the strip's scale scales its size too
        LO.parent = ob
        LO.location = (0.0, y, SL["glow_z"])
        for t_, sx in ((t0 - 1, 0.001), (t0 + rv["at"], 0.001), (t0 + rv["at"] + rv["frames"], 1.0)):
            ob.scale = (sx, 1.0, 1.0)
            ob.keyframe_insert("scale", frame=int(t_))
        for t_, k in ((t0 + rv["at"], rv["glow_from"]), (t0 + rv["at"] + rv["glow_frames"], 1.0)):
            em.inputs["Strength"].default_value = SL["strength"] * k
            em.inputs["Strength"].keyframe_insert("default_value", frame=int(t_))
            ld.energy = SL["glow_w"] * k
            ld.keyframe_insert("energy", frame=int(t_))
    # in frame? the two ends through the shot's first and middle cameras
    vis = {}
    for r in (rows[0], rows[len(rows) // 2]):
        px, front = project(r[2], cam["lens"], cam["sensor_width"], tuple(AN["size"]), np.array([[x0, y, 0.0], [x1, y, 0.0], [(x0 + x1) / 2, y, 0.0]]))
        W_, H_ = AN["size"]
        vis[r[0]] = [bool(front[i] and 0 <= px[i][0] <= W_ and 0 <= px[i][1] <= H_) for i in range(3)]
    return {"lane_y": lane, "couple_y_mean": round(y_c, 3), "moved": [dx, dy], "x": [round(x0, 3), round(x1, 3)], "y": round(y, 3),
            "width_m": wdt, "strength": SL["strength"], "reveal": rv, "ends_and_centre_in_frame": vis}


def win_of_joints(rows):
    """The accepted span whose joints hold the shot's frames (the class's held start before 322: verse1)."""
    cs = AN["class_start_frame"]
    f = max(int(round(rows[0][1])), cs)
    for k, v in AN["spans"].items():
        if k.startswith("_") or not v.get("class"):
            continue
        if v["frames"][0] <= f <= v["frames"][1]:
            return k
    return "verse1"


def watchers(Wc, BR, wat):
    """S8.3a's watchers (decisions 88 C24, 97 A14): fig Wc["fig"] in its library pose as posed local copies (the pose
    baked from the library's action), placed in rows at the rail facing the floor, each head and neck tilted down
    (Wc["head_down_deg"], split neck and head) so the face looks at the floor; the sign is found by the head's top moving
    toward the floor."""
    import dance_body as DB
    nm_ = f"fig_{Wc['fig']:02d}_{Wc['pose']}"
    lib = BR.K.load_people([nm_])
    src = lib[nm_]
    src_rig = next(o for o in src.objects if o.type == "ARMATURE")
    act = src_rig.animation_data.action if src_rig.animation_data else None
    parent = bpy.data.collections.new("m5a_watchers")
    bpy.context.scene.collection.children.link(parent)
    sc = bpy.context.scene
    deg = Wc.get("head_down_deg", 30.0)
    out = []
    for ri, row in enumerate(Wc["rows"]):
        for i in range(row["n"]):
            y = row["y"][0] + (row["y"][1] - row["y"][0]) * (i / max(1, row["n"] - 1))
            loc = Vector((row["x"], y, Wc["z"]))
            c, rig = DB.local_copy(src, f"m5a_watch_{ri}_{i}", parent)
            if act is not None:
                rig.animation_data_create()
                rig.animation_data.action = act
                sc.frame_set(sc.frame_current)
                bpy.context.view_layer.update()
                basis = {pb.name: pb.matrix_basis.copy() for pb in rig.pose.bones}
                rig.animation_data.action = None
                for pb in rig.pose.bones:
                    pb.matrix_basis = basis[pb.name]
            rz = BR.K.facing(tuple(loc), (Wc["face_x"], y)) + math.pi
            rig.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(rz, 4, "Z")
            bpy.context.view_layer.update()
            fwd = Vector((Wc["face_x"] - loc.x, 0.0, 0.0)).normalized()
            hd = rig.pose.bones["mixamorig:Head"]
            top0 = rig.matrix_world @ hd.tail
            sign = None
            for sgn in (1.0, -1.0):
                for bn, share in (("mixamorig:Neck", 0.4), ("mixamorig:Head", 0.6)):
                    pb = rig.pose.bones[bn]
                    pb.rotation_mode = "QUATERNION"
                    pb.matrix_basis = basis_of(pb) @ Matrix.Rotation(math.radians(sgn * deg * share), 4, "X")
                bpy.context.view_layer.update()
                moved = (rig.matrix_world @ rig.pose.bones["mixamorig:Head"].tail) - top0
                if moved.dot(fwd) > 0 and moved.z < 0.001:
                    sign = sgn
                    break
                for bn in ("mixamorig:Neck", "mixamorig:Head"):
                    pb = rig.pose.bones[bn]
                    pb.matrix_basis = BASIS0[pb.as_pointer()]
            LN = row.get("lean")
            if LN:
                lean_on_rail(rig, LN, y, fwd)
            out.append([round(loc.x, 2), round(loc.y, 2), round(loc.z, 2)] + (["leaning"] if LN else []))
            wat.append(out[-1])
            BASIS0.clear()
    return {"deg": deg, "sign": sign, "n": len(out)}


BASIS0 = {}


def lean_on_rail(rig, LN, y, fwd):
    """Decisions 99 (A16): a watcher leaning on the mezzanine rail, hands on it: the spine bent forward (spread over
    Spine, Spine1 and Spine2; the sign found by the head moving toward the floor), each wrist taken onto the rail's top by
    an IK constraint on the forearm (two bones) with a pole out and back for the elbow."""
    bpy.context.view_layer.update()
    hd0 = rig.matrix_world @ rig.pose.bones["mixamorig:Head"].head
    best = None
    for sgn in (1.0, -1.0):
        for bn, share in (("mixamorig:Spine", 0.4), ("mixamorig:Spine1", 0.35), ("mixamorig:Spine2", 0.25)):
            pb = rig.pose.bones[bn]
            pb.rotation_mode = "QUATERNION"
            pb.matrix_basis = basis_of(pb) @ Matrix.Rotation(math.radians(sgn * LN["spine_deg"] * share), 4, "X")
        bpy.context.view_layer.update()
        mv = (rig.matrix_world @ rig.pose.bones["mixamorig:Head"].head) - hd0
        if mv.dot(fwd) > 0:
            best = sgn
            break
    rx, rz = LN["rail_x"], LN["rail_z"]
    side = Vector((-fwd.y, fwd.x, 0.0))
    for nm, sg in (("Left", 1.0), ("Right", -1.0)):
        fa = rig.pose.bones[f"mixamorig:{nm}ForeArm"]
        sh = rig.matrix_world @ rig.pose.bones[f"mixamorig:{nm}Arm"].head
        sgn_side = 1.0 if (sh - rig.matrix_world.translation).dot(side) > 0 else -1.0
        tgt = Vector((rx - fwd.x * LN["wrist_back_m"], y + side.y * sgn_side * LN["hand_dy"], rz + LN["wrist_up_m"]))
        e = bpy.data.objects.new(f"{rig.name}_{nm}_ik", None)
        bpy.context.scene.collection.objects.link(e)
        e.location = tgt
        pole = bpy.data.objects.new(f"{rig.name}_{nm}_pole", None)
        bpy.context.scene.collection.objects.link(pole)
        pole.location = sh + side * sgn_side * 0.45 - fwd * 0.35 - Vector((0, 0, 0.25))
        c = fa.constraints.new("IK")
        c.target = e
        c.pole_target = pole
        c.pole_angle = math.radians(LN.get("pole_angle_deg", -90.0))
        c.chain_count = 2
    bpy.context.view_layer.update()
    return best


def basis_of(pb):
    """A bone's basis before this script's tilt (kept once, so a second try starts from the same pose)."""
    k = pb.as_pointer()
    if k not in BASIS0:
        BASIS0[k] = pb.matrix_basis.copy()
    return BASIS0[k]


def hall_clones(BR):
    """Decisions 97 (A13): from S8.1 the hall's own people are clones too, in the clone builds: the lead build (fig 36) for
    anyone standing, men and women alike, as lane 4's woman lead wears it; seated, the build of their sex (odd figures are
    women: the follow build, fig 25). Their poses are kept."""
    B = AN["clones"]["hall_people"]
    out = []
    for p_ in BR.CFG["people"]["list"]:
        if p_["pose"] in ("stand", "phone", "phone_up", "walk", "raised", "raised_one", "bowed"):
            new = B["standing"]
        else:
            new = B["seated_woman"] if p_["who"] % 2 == 1 else B["seated_man"]
        out.append({"name": p_["name"], "was": p_["who"], "now": new, "pose": p_["pose"]})
        p_["who"] = new
    return out


def scale_people():
    M5CAST = json.loads((ROOT / "config" / "m5_cast.json").read_text())
    import ballroom as BR
    sw = M5CAST["scale_people"]
    for p in BR.CFG["people"]["list"]:
        if p["name"] in sw:
            p["who"] = sw[p["name"]]["new"]
    BR.CFG["people"]["apartment_who"] = sw["apartment"]["new"]
    return M5CAST


def look(BR, L, wide, samples):
    for o in bpy.data.objects:
        if o.type != "LIGHT" or o.library is not None:
            continue
        for part, g in L["lights"].items():
            if part in o.name:
                o.data.energy = o.data.energy * g
                break
    haze = BR.OBJ.get("haze")
    dens = AN["look"]["haze_wide"] if wide else BR.YEAR["haze"]
    if haze is not None:
        haze.hide_render = not dens
        for nd in haze.active_material.node_tree.nodes:
            if nd.type == "PRINCIPLED_VOLUME":
                nd.inputs["Density"].default_value = dens
    sc = bpy.context.scene
    BR.K.render_settings(tuple(AN["size"]), samples, BR.YEAR["exposure"] + L["exposure"])
    sc.eevee.shadow_pool_size = AN["look"]["shadow_pool"]
    BR.K.bloom(**L["bloom"])
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.color_depth = "8"
    sc.render.use_motion_blur = AN["look"]["motion_blur"]
    sc.render.motion_blur_shutter = AN["look"]["shutter"]
    return dens


def gpu_wait(log):
    """Wait while another Blender (not this process's family) renders on the GPU (nvidia-smi's process list)."""
    me = {os.getpid(), os.getppid()}
    mine_dir = OUT / "logs" / "pids"
    waited = 0
    while True:
        try:
            out = subprocess.run(["nvidia-smi", "--query-compute-apps=pid,process_name", "--format=csv,noheader"],
                                 capture_output=True, text=True, timeout=20).stdout
            out2 = subprocess.run(["nvidia-smi"], capture_output=True, text=True, timeout=20).stdout
        except Exception:
            return waited
        mine = {int(p.stem) for p in mine_dir.glob("*.pid")} if mine_dir.exists() else set()
        pids = set()
        for line in (out + "\n" + out2).splitlines():
            if "blender" not in line.lower():
                continue
            for tok in line.replace(",", " ").split():
                if tok.isdigit() and len(tok) > 3:
                    pids.add(int(tok))
                    break
        others = pids - me - mine
        if not others:
            return waited
        if waited % 60 == 0:
            print(f"M5ANIM waiting for another Blender on the GPU: {sorted(others)}", flush=True)
            log.setdefault("gpu_waits", []).append({"at": time.strftime("%H:%M:%S"), "pids": sorted(others)})
        time.sleep(15)
        waited += 15


def do_shot(a):
    T0 = time.time()
    sid = a.shot
    C = CAMS["shots"][sid]
    OV = AN.get("camera_override", {}).get(sid)
    if OV:
        ch = json.loads((ROOT / OV["from"]).read_text())[sid]["chosen"]
        C = dict(C, _override={"loc": ch["loc"], "target": ch["target"], "lens": ch["lens"]},
                 hidden=list(ch.get("class_hidden", [])), crowd_cleared_for_crew=list(ch.get("cleared", [])))
    PHc = (AN["placeholders"].get(sid) or {}).get("camera")
    if PHc:                 # (a paper shot's stand-in moved where the plan's can't see: config placeholders)
        C = dict(C, stand_in_camera=PHc)
    paper = C["status"] == "paper"
    rows, cam, (f0, f1) = time_map(sid, C)
    W0 = AN["spans"][window_of(int(rows[0][1]))]
    if W0.get("kind") == "clones":
        fz = freeze_frame()          # from the freeze's first frame every joint is that frame's (round 30)
        rows = [(f, min(t, float(fz)), M, fr) for (f, t, M, fr) in rows]
    blk = AN["s1_1"]["black_until"] if sid == "S1.1" else -1
    ts = [r[1] for r in rows if r[0] >= blk]
    t_lo, t_hi = min(ts), max(ts)
    win = window_of(int(math.floor(t_lo)))
    if window_of(int(math.ceil(t_hi))) != win:
        raise SystemExit(f"{sid}: scene times {t_lo}-{t_hi} cross span windows")
    W = AN["spans"][win]
    sd = OUT / sid
    (sd / "frames").mkdir(parents=True, exist_ok=True)
    log = {"shot": sid, "status": C["status"], "year": C["year"], "frames": [f0, f1], "window": win,
           "camera_override": dict(OV, **C["_override"]) if OV else None, "camera_reindexed": CAM_REINDEX.get(sid),
           "scene_time": [round(t_lo, 3), round(t_hi, 3)], "framing": C.get("framing")}
    pid_dir = OUT / "logs" / "pids"
    pid_dir.mkdir(parents=True, exist_ok=True)
    (pid_dir / f"{os.getpid()}.pid").write_text(sid)
    try:
        _do_shot(a, sid, C, paper, rows, cam, f0, f1, t_lo, t_hi, win, W, sd, log, T0, blk)
    finally:
        (pid_dir / f"{os.getpid()}.pid").unlink(missing_ok=True)


def _do_shot(a, sid, C, paper, rows, cam, f0, f1, t_lo, t_hi, win, W, sd, log, T0, blk):
    MCD = load_dress()
    import ballroom as BR
    import m4_crowd as MCR
    import m4_crowd_take as MCT
    import m4_stage as STG
    CC = MCD.CC
    M5CAST = scale_people()
    LOOK = json.loads((ROOT / "config" / "m4_look.json").read_text())["crowd"]
    L = LOOK["probe_c"]["look"]
    year = C["year"]
    door0 = 0.0
    if sid == "S1.1":
        door0 = AN["s1_1"]["door"][0][1]
    ST_ = AN.get("states", {}).get(sid, {})
    if W.get("kind") == "clones" and AN["clones"].get("hall_people"):
        log["hall_people_cloned"] = hall_clones(BR)
    kw = {}
    if ST_.get("phone"):
        kw = phone_points()
    info_b = BR.build(year=year, state=ST_.get("state", "lit"), into_current=False, people=True, door_open=door0, **kw)
    log["state"] = dict(ST_, **({"phone_at": kw} if kw else {}))
    PHr = (AN["placeholders"].get(sid) or {}).get("camera_rel")
    if PHr:                 # (a stand-in placed from a point the hall's build gives: S9.6 over the DJ's shoulder)
        P0 = Vector(BR.POINTS[PHr["point"]])
        loc_, tgt_ = P0 + Vector(PHr["loc"]), P0 + Vector(PHr["target"])
        Mr = np.array(Matrix.Translation(loc_) @ (tgt_ - loc_).to_track_quat("-Z", "Y").to_matrix().to_4x4())
        rows[:] = [(f, t, Mr, fr) for (f, t, M, fr) in rows]
        cam["lens"] = float(PHr["lens"])
        log["camera_rel"] = {"point": PHr["point"], "loc": [round(v, 3) for v in loc_], "target": [round(v, 3) for v in tgt_]}
    if AN.get("laptop_page") and BR.OBJ.get("laptop_screen") is not None:
        log["laptop_page"] = laptop_page(BR)
    if ST_.get("sliver"):
        log["sliver"] = sliver(ST_["sliver"], rows[0][2])
    sc = bpy.context.scene
    sc.render.fps = FPS
    t1 = time.time()
    CLONE = W.get("kind") == "clones"
    if CLONE:
        if (AN["placeholders"].get(sid) or {}).get("people", True):
            fl, class_hidden = setup_clones(sid, C, log, BR, STG)
        else:
            class _NoFloor:
                dancers = {}
            fl, class_hidden = _NoFloor(), []
            log["clones"] = "none: the shot sees no floor (placeholder)"
        info = None
        rows_r = [r for r in rows if r[0] >= blk]
        size = tuple(AN["size"])
        dd = {}
        log["crowd"] = {"present": 0, "dressed": [], "culled": [], "note": "the clone floor: the clone couple instanced on every slot"}
        log["crowd_tints"] = {}
        log["perimeter"] = []
        M5CAST = json.loads((ROOT / "config" / "m5_cast.json").read_text())
        t2 = t3 = t4 = time.time()
    else:
        # ---- the class
        cs = AN["class_start_frame"]
        # the accepted span exactly, start and end: the footwork plan's horizon is the span's end (+4 beats), and a solve
        # ending elsewhere settles the footwork differently (up to 18 cm off the accepted joints near a span's end); before
        # the class starts (the intro window) it holds verse 1's first frame
        span = tuple(W["class"] if W["class"] is not None else AN["spans"]["verse1"]["class"])
        info = D.add_dancers(span=span, lanes=None, into_current=True, checks=False, contacts=True)
        fl = info["floor"]
        hidden = list(C.get("hidden") or [])
        cleared = list(C.get("crowd_cleared_for_crew") or [])
        class_hidden = [n for n in hidden if n in fl.dancers]
        cast_done = STG.stage_cast(fl, M5CAST, hidden=class_hidden)
        for name in class_hidden:
            coll = bpy.data.collections[info["people"][name]["collection"]]
            coll.hide_render = True
            for o in coll.all_objects:
                o.hide_render = True
        # the class's solve against the accepted joints (renders/m3/dance/<span>/joints.npz) over the shot's frames
        jname = win if W["class"] is not None else "verse1"
        J = np.load(ROOT / "renders" / "m3" / "dance" / jname / "joints.npz")
        jf = [int(x) for x in J["frames"]]
        want = sorted({min(max(int(round(r[1])), cs), info["frames"][1]) for r in rows})
        want = [f for f in want if f in jf and info["frames"][0] <= f <= info["frames"][1]]
        dev = 0.0
        for name in fl.dancers:
            kp = info["keypoints"][name]
            for f in want:
                dev = max(dev, float(np.abs(np.asarray(kp[f - info["frames"][0]]) - J[f"kp_{name}"][jf.index(f)]).max()))
        log["class_vs_accepted_joints"] = {"span": jname, "frames": len(want), "max_abs_m": round(dev, 6)}
        log["class_span"] = list(span)
        log["class_solve_frames"] = list(info["frames"])
        log["class_hidden"] = class_hidden
        log["class_cast"] = {k: v for k, v in cast_done.items()}
        log["class_people"] = {n: {"fig": p["person"], "donor": (M5CAST["dancers"].get(n) or {}).get("donor"),
                                   "label": p["label"]} for n, p in info["people"].items()}
        t2 = time.time()
        # ---- placeholders (paper shots)
        PH = AN["placeholders"].get(sid)
        if PH and PH.get("follow_at") == "stand_in":
            fol = fl.dancers["follow3"]
            sc.frame_set(cs)
            bpy.context.view_layer.update()
            hips = fol.rig.matrix_world @ fol.rig.pose.bones["mixamorig:Hips"].head
            to = Vector(C["stand_in"]["follow3"] + [0.0])
            rack = BR.OBJ.get("coat_rack")
            face = (rack.matrix_world.translation if rack is not None else Vector(C["stand_in_camera"]["target"]))
            # her start pose faces her lead (+Y or -Y); turn her about her hips to face the rack
            fwd = fol.rig.matrix_world.to_3x3() @ (fol.rig.pose.bones["mixamorig:Hips"].matrix.to_3x3() @ Vector((0, 0, 1)))
            a0 = math.atan2(fwd.y, fwd.x)
            a1 = math.atan2(face.y - to.y, face.x - to.x)
            R = Matrix.Rotation(a1 - a0, 4, "Z")
            Tm = Matrix.Translation(Vector((to.x, to.y, 0))) @ R @ Matrix.Translation(-Vector((hips.x, hips.y, 0)))
            fol.rig.matrix_world = Tm @ fol.rig.matrix_world
            log["placeholder"] = {"follow3_moved_to": list(to)[:2], "facing": [round(face.x, 2), round(face.y, 2)]}
        # ---- the crowd
        poses = {}
        pj = sorted((OUT / "poses").glob(f"{win}_g*.json"))
        if len(pj) != AN["crowd_groups"]:
            raise SystemExit(f"{sid}: {len(pj)} pose groups for window {win}, want {AN['crowd_groups']}")
        vs_export = {}
        for jf in pj:
            meta = json.loads(jf.read_text())
            Zp = np.load(jf.with_suffix(".npz"))
            vs_export[jf.stem] = meta.get("vs_rig_export")
            for n, m in meta["dancers"].items():
                poses[n] = {"frames": np.asarray(Zp["frames"], int), "q": Zp[f"q_{n}"], "l": Zp[f"l_{n}"], "s": Zp[f"s_{n}"],
                            "kp": Zp[f"kp_{n}"] if f"kp_{n}" in Zp.files else None, **m}
        log["poses_vs_rig_export"] = vs_export
        pf = poses[next(iter(poses))]["frames"]
        fr_lo, fr_hi = max(int(math.floor(t_lo)), int(pf[0])), min(int(math.ceil(t_hi)), int(pf[-1]))
        fi = np.arange(fr_lo, fr_hi + 1)
        rows_all = CC["dancers"]
        present = [n for n in sorted(rows_all) if n in poses and poses[n]["frames"][0] <= fr_lo and poses[n]["frames"][-1] >= fr_hi]
        rows_r = [r for r in rows if r[0] >= blk]
        absent = sorted(set(rows_all) - set(present))
        size = tuple(AN["size"])
        keep, culled = [], []
        for n in present:
            if n in hidden or n in cleared:
                continue
            P_ = poses[n]
            if P_["kp"] is None:
                keep.append(n)
                continue
            k_ = np.clip(np.searchsorted(P_["frames"], [int(round(r[1])) for r in rows_r]), 0, len(P_["frames"]) - 1)
            seen = False
            for (f, t, M, _), k in zip(rows_r, k_):
                pts = np.asarray(P_["kp"][k][:18], float)
                if in_frame(M, cam, size, pts, AN["cull_margin"]).any():
                    seen = True
                    break
            (keep if seen else culled).append(n)
        log["crowd"] = {"present": len(present), "absent_in_window": absent, "hidden": sorted(set(hidden) & set(present)),
                        "cleared": sorted(set(cleared) & set(present)), "culled": culled, "dressed": keep}
        parent = bpy.data.collections.new("m5a_crowd")
        sc.collection.children.link(parent)
        wr, rt, outf = MCR.Wardrobe(), MCR.Retarget(), MCD.outfits()
        lib_all = MCD.link_people(sorted({rows_all[n]["fig"] for n in present}))
        src_lib = MCD.link_people(sorted({poses[n]["person"] for n in keep}))
        src_coll = bpy.data.collections.new("m5a_src")
        parent.children.link(src_coll)
        dd, tints = {}, {}
        for name in sorted(rows_all):
            r = rows_all[name]
            if name not in keep:
                # the tint cycle advanced as if dressed: each clothes mesh of the figure, in the library's order
                c_ = lib_all.get(r["fig"]) if name in present else MCD.link_people([r["fig"]]).get(r["fig"])
                if c_ is not None:
                    for o in c_.all_objects:
                        if o.type == "MESH" and STG.is_clothes(o):
                            k = outf.key(o)
                            outf.n[k] = outf.n.get(k, 0) + 1
                            outf.nb += 1
                continue
            tag = f"m5c_{name}"
            _c, src = MCD.source_rig(name, poses[name], src_lib, src_coll, fi)
            if r["method"] == "lbs":
                sub = bpy.data.collections.new(tag)
                parent.children.link(sub)
                before = set(sub.objects)
                wr.dress(r["fig"], src, sub, tag)
                objs = [o for o in sub.objects if o not in before]
                tints[name] = outf.tint(objs)
                dd[name] = {"rig": src, "src": src, "coll": sub, "method": "lbs"}
            else:
                c_p, r_p = rt.add(r["fig"], src, parent, f"{tag}_own", scale=r["scale"])
                objs = [o for o in c_p.objects if o.type == "MESH"]
                tints[name] = outf.tint(objs)
                dd[name] = {"rig": r_p, "src": src, "coll": c_p, "method": "retarget", "item": rt.items[-1]}
        src_coll.hide_render = True
        log["crowd_tints"] = tints
        t3 = time.time()
        # the retarget, every integer frame of the scene times (meshes out of the depsgraph meanwhile)
        meshes = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_viewport]
        for o in meshes:
            o.hide_viewport = True
        items = [d_["item"] for d_ in dd.values() if d_["method"] == "retarget"]
        if items:
            names, depth, levels = MCD.retarget_prepare(items)
            series = {it["tag"]: {n: (np.zeros((len(fi), 4)), np.zeros((len(fi), 3))) for n in names} for it in items}
            for k, f in enumerate(fi):
                sc.frame_set(int(f))
                bpy.context.view_layer.update()
                MCT.solve_frame(items, depth, levels, first=(k == 0))
                for it in items:
                    for n in names:
                        loc_, q, _ = it["rig"].pose.bones[n].matrix_basis.decompose()
                        Q, Lc = series[it["tag"]][n]
                        if k and np.dot(Q[k - 1], q) < 0:
                            q = -q
                        Q[k], Lc[k] = q, loc_
            for it in items:
                MCT.key_rig(it["rig"], series[it["tag"]], list(int(x) for x in fi))
        for o in meshes:
            o.hide_viewport = False
        t4 = time.time()
        # ---- the perimeter (2015)
        per = []
        if LOOK["perimeter"]["keep"].get(year, 0) > 0:
            # the floor copies' places from one fixed frame for every shot (verse 1's first, 322: the crowd's export and the
            # class's joints), so A2's placement picks the same people for the same spots in every shot of the year
            used = {}
            Zc = np.load(ROOT / "renders" / "m5" / "crowd_solved" / "verse1" / "joints.npz")
            Zk = np.load(ROOT / "renders" / "m3" / "dance" / "verse1" / "joints.npz")
            for n in sorted(rows_all):
                if f"kp_{n}" in Zc.files:
                    p = Zc[f"kp_{n}"][0][1]
                    if np.isfinite(p).all():
                        used.setdefault(rows_all[n]["fig"], []).append((float(p[0]), float(p[1])))
            for n, d_ in fl.dancers.items():
                dn = (M5CAST["dancers"].get(n) or {}).get("donor")
                fg = dn if dn is not None else d_.track.person
                p = Zk[f"kp_{n}"][0][1]
                used.setdefault(fg, []).append((float(p[0]), float(p[1])))
            for p in BR.CFG["people"]["list"]:
                if "table" in p and str(year) in p.get("years", str(year)):
                    loc_ = BR.SEATS.get((p["table"][0], p["table"][1], p["seat"]))
                    if loc_ is not None:
                        used.setdefault(p["who"], []).append((loc_[0][0], loc_[0][1]))
            per = MCR.perimeter(year, None, used)
        log["perimeter"] = per
    # ---- the camera
    cd = bpy.data.cameras.new("m5a_cam_" + sid)
    cd.lens = cam["lens"]
    cd.sensor_width = cam["sensor_width"]
    cd.sensor_fit = "AUTO"
    cd.clip_start, cd.clip_end = 0.05, 400.0
    camo = bpy.data.objects.new("m5a_cam_" + sid, cd)
    sc.collection.objects.link(camo)
    sc.camera = camo
    wide = (C.get("framing") == "wide")
    dens = look(BR, L, wide, a.samples)
    if ST_.get("exposure"):
        sc.view_settings.exposure += ST_["exposure"]      # (config/ballroom.json states' board_exposure: the camera opened up)
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = AN["look"]["fstop"]
    log["look"] = {"haze": dens, "samples": a.samples, "fstop": AN["look"]["fstop"], "motion_blur": sc.render.use_motion_blur,
                   "shutter": sc.render.motion_blur_shutter, "exposure": round(sc.view_settings.exposure, 3)}
    # focus: who
    rule = AN["focus"]["shots"].get(sid, AN["focus"]["default"])
    mc = C.get("main_couple") or ["follow3", "lead2"]
    focus_rig = None
    if rule in ("follow", "lead"):
        nm = mc[0] if rule == "follow" else mc[1]
        if nm in fl.dancers and nm not in class_hidden:
            focus_rig = fl.dancers[nm].rig
    aim = None
    if focus_rig is None:
        tg = (C.get("camera") or {}).get("target") or (C.get("stand_in_camera") or {}).get("target")
        aim = Vector(tg) if tg else None
    log["focus"] = {"rule": rule, "rig": focus_rig.name if focus_rig else None, "aim": list(aim) if aim else None}
    # ---- the slot line, in the scene (decisions 101)
    if sid in AN.get("slot_line", {}).get("shots", {}):
        log["slot_line"] = slot_line(sid, C, W, rows, cam, BR)
    # ---- the checks' scene facts
    figs_in = scene_figs()
    log["figures_in_scene"] = figs_in
    t5 = time.time()
    log["timing_s"] = {"hall": round(t1 - T0, 1), "class": round(t2 - t1, 1), "crowd_dress": round(t3 - t2, 1),
                       "retarget": round(t4 - t3, 1), "perimeter_camera": round(t5 - t4, 1)}
    print("M5ANIM setup", json.dumps({k: v for k, v in log.items() if k not in ("crowd_tints", "class_cast")})[:4000], flush=True)
    # ---- frames to render
    todo = rows
    if a.test:
        todo = [rows[len(rows) // 2]]
    elif a.frames:
        x0, x1 = (int(v) for v in a.frames.split("-"))
        todo = [r for r in rows if x0 <= r[0] <= x1]
    log["gpu_wait_s"] = gpu_wait(log)
    s11 = AN["s1_1"] if sid == "S1.1" else None
    rendered, copied, per_frame = 0, 0, []
    cam_check = {}
    dark = dark_set(M5CAST, CC)
    dark_seen = {}
    prev = None
    import shutil
    check_at = {rows_r[0][0], rows_r[len(rows_r) // 2][0], rows_r[-1][0]}
    cut_done = [None]
    win_seen = {}
    FZ = freeze_frame() if W.get("kind") == "clones" else None

    def check_frame(f, frozen):
        mw = np.array(camo.matrix_world)
        ref = np.asarray(cam["npz"]["matrix_world"][[int(x) for x in cam["npz"]["frames"]].index(f)]) if cam["npz"] is not None else np.asarray(dict((r_[0], r_[2]) for r_ in rows)[f])
        cam_check[f] = {"max_abs_dev": float(np.abs(mw - ref).max()), "frozen": bool(frozen),
                        "lens": cd.lens, "plan_lens": float(cam["npz"]["lens"]) if cam["npz"] is not None else cam["lens"]}
        dark_seen[f] = dark_in_frame(fl, dd, dark, class_hidden, camo, cam, size)
        win_seen[f] = dict(zip(("in_frame", "seen"), window_seen(camo, cam, size, BR)), state=window_state(BR))

    for (f, t, M, frozen) in todo:
        out = sd / "frames" / f"{f:04d}.png"
        if s11 and f < s11["black_until"]:
            continue                 # (black: made by the edit, scripts/m5/animatic.py)
        ph_on = (f >= ST_["phone_on_frame"]) if ST_.get("phone_on_frame") is not None else None
        key = (round(t, 4), tuple(np.round(np.asarray(M).ravel(), 6)), ph_on)
        if prev is not None and prev[0] == key and not a.test:
            shutil.copyfile(prev[1], out)
            copied += 1
            if f in check_at:            # (the scene and camera are the frame just rendered)
                check_frame(f, frozen)
            continue
        if ST_.get("phone_on_frame") is not None:
            on = f >= ST_["phone_on_frame"]
            if cut_done[0] != ("phone", on):
                BR.apply_state(ST_["state"])
                if not on:                                    # (her phone dark until it buzzes)
                    for o_, g_, e_ in BR.K.REG["lights"]:
                        if g_ == "phone":
                            o_.data.energy = 0.0
                    for sk_, g_, s_ in BR.K.REG["emit"]:
                        if g_ == "phone":
                            sk_.default_value = 0.0
                cut_done[0] = ("phone", on)
        if AN.get("clock", {}).get(sid):
            (c0, c1) = AN["clock"][sid]["from"], AN["clock"][sid]["to"]
            u = (f - rows_r[0][0]) / max(1, rows_r[-1][0] - rows_r[0][0])
            h0, m0 = (int(x) for x in c0.split(":"))
            h1, m1 = (int(x) for x in c1.split(":"))
            mm = (h0 * 60 + m0) + ((h1 * 60 + m1) - (h0 * 60 + m0)) * u
            BR.set_clock(f"{int(mm // 60)}:{int(mm % 60):02d}")
        if ST_.get("cut_at_freeze") and not cut_done[0] and f >= freeze_frame():
            BR.apply_state(ST_["cut_at_freeze"])          # the lights cut as the floor freezes (S9.5)
            cut_done[0] = f
            log["state"]["cut_frame"] = f
        if FZ is not None:
            # the freeze holds every joint: no motion blur on the held frames (the solve runs on past it)
            sc.render.use_motion_blur = AN["look"]["motion_blur"] and t < FZ
        fi_ = int(math.floor(t))
        sc.frame_set(fi_, subframe=t - fi_)
        camo.matrix_world = Matrix([list(r_) for r_ in M])
        if s11:
            (fa, ua), (fb, ub) = s11["door"]
            u = min(1.0, max(0.0, (f - fa) / (fb - fa)))
            u = u * u * (3 - 2 * u)
            BR.set_door(ua + (ub - ua) * u)
        bpy.context.view_layer.update()
        if focus_rig is not None:
            hd = focus_rig.matrix_world @ focus_rig.pose.bones["mixamorig:Head"].head
            cd.dof.focus_distance = float((camo.matrix_world.translation - hd).length)
        elif aim is not None:
            cd.dof.focus_distance = float((camo.matrix_world.translation - aim).length)
        tr = time.time()
        sc.render.filepath = str(out)
        bpy.ops.render.render(write_still=True)
        per_frame.append(round(time.time() - tr, 2))
        rendered += 1
        prev = (key, out)
        if len(per_frame) % 20 == 1:
            print(f"M5ANIM {sid} frame {f} ({len(per_frame)}/{len(todo)}) {per_frame[-1]} s", flush=True)
        # the checks at a few frames: the camera against the plan, the dark-skinned dancers in frame
        if f in check_at or a.test:
            check_frame(f, frozen)
    log["render"] = {"rendered": rendered, "copied": copied, "s_per_frame": per_frame,
                     "mean_s": round(float(np.mean(per_frame)), 2) if per_frame else None,
                     "total_s": round(float(np.sum(per_frame)), 1)}
    log["camera_check"] = cam_check
    log["dark_in_frame"] = dark_seen
    log["window_across"] = win_seen
    log["time_map"] = [[r[0], round(r[1], 3), bool(r[3])] for r in rows]
    log["wall_s"] = round(time.time() - T0, 1)
    (sd / ("shot_test.json" if a.test else "shot.json" if not a.frames else f"shot_{a.frames}.json")).write_text(
        json.dumps(log, indent=1, default=str))
    print("M5ANIM done", sid, json.dumps(log["render"])[:300], f"wall {log['wall_s']} s", flush=True)


def black(path):
    sc = bpy.context.scene
    W, H = AN["size"]
    img = bpy.data.images.get("m5a_black") or bpy.data.images.new("m5a_black", W, H)
    img.pixels.foreach_set(np.tile(np.array([0, 0, 0, 1], np.float32), W * H))
    img.filepath_raw = str(path)
    img.file_format = "PNG"
    img.save()


def scene_figs():
    """Every library figure the scene renders: objects linked into the scene (its collection tree, render-visible), the
    library instances among them (the hall's people, the perimeter: fig_NN_<pose>), the class's local copies
    (dance_<name>_figNN) and the crowd's dressed figures (m5c_<name>, by the cast)."""
    sc = bpy.context.scene
    hidden_colls = set()

    def walk(c, hid):
        hid = hid or c.hide_render
        if hid:
            hidden_colls.add(c.name)
        for ch in c.children:
            walk(ch, hid)
    for ch in sc.collection.children:
        walk(ch, False)
    figs = {}
    CC = json.loads((ROOT / "config" / "m5_crowd_cast.json").read_text())["dancers"]
    for o in sc.objects:
        if o.hide_render or any(c.name in hidden_colls for c in o.users_collection):
            continue
        names = [c.name for c in o.users_collection]
        if o.instance_type == "COLLECTION" and o.instance_collection is not None:
            names.append(o.instance_collection.name)
        for nm in names:
            fg = None
            if nm.startswith("fig_"):
                fg = nm.split("_")[1]
            elif nm.startswith("dance_") and "_fig" in nm:
                fg = nm.rsplit("_fig", 1)[1][:2]
            elif nm.startswith("m5c_"):
                key = nm[4:].replace("_own", "")
                if key in CC:
                    fg = str(CC[key]["fig"])
            if fg is not None and fg.isdigit():
                figs.setdefault(int(fg), set()).add(nm[:40])
    return {str(k): sorted(v)[:4] for k, v in sorted(figs.items())}


def dark_set(M5CAST, CC):
    d = {n for n, v in M5CAST["dancers"].items() if v.get("skin") == "dark"}
    d |= {n for n, v in CC["dancers"].items() if v.get("skin") == "dark"}
    return d


def dark_in_frame(fl, dd, dark, class_hidden, camo, cam, size):
    """The dark-skinned dancers whose head is inside the frame now (no occlusion test)."""
    M = np.array(camo.matrix_world)
    out = []
    for n, d_ in fl.dancers.items():
        if n in class_hidden or n not in dark:
            continue
        hd = d_.rig.matrix_world @ d_.rig.pose.bones["mixamorig:Head"].head
        if in_frame(M, cam, size, np.array([list(hd)]), 0.0)[0]:
            out.append(n)
    for n, d_ in dd.items():
        if n not in dark:
            continue
        rig = d_["rig"]
        hd = rig.matrix_world @ rig.pose.bones["mixamorig:Head"].head
        if in_frame(M, cam, size, np.array([list(hd)]), 0.0)[0]:
            out.append(n)
    return sorted(out)


def do_classcheck(a):
    """The class's solve as the shots make it (add_dancers from the span's start), against the accepted joints
    (renders/m3/dance/<window>/joints.npz) over the whole window: one solve covers every shot of the window.
    -> renders/m5/animatic/classcheck_<window>.json"""
    W = AN["spans"][a.window]
    info = D.add_dancers(span=tuple(W["class"]), lanes=None, into_current=False, checks=False, contacts=True)
    J = np.load(ROOT / "renders" / "m3" / "dance" / a.window / "joints.npz")
    jf = [int(x) for x in J["frames"]]
    f0 = info["frames"][0]
    both = [f for f in jf if info["frames"][0] <= f <= info["frames"][1]]
    dev = {}
    for name in info["floor"].dancers:
        kp = info["keypoints"][name]
        dev[name] = round(max(float(np.abs(np.asarray(kp[f - f0]) - J[f"kp_{name}"][jf.index(f)]).max()) for f in both), 6)
    rep = {"window": a.window, "span": W["class"], "frames": [both[0], both[-1]], "n": len(both), "max_abs_m": dev,
           "worst_m": max(dev.values())}
    (OUT / f"classcheck_{a.window}.json").write_text(json.dumps(rep, indent=1))
    print("M5ANIM classcheck", json.dumps(rep), flush=True)


def do_windowcheck(a):
    """The window across the street in every shot of a slice (decisions 97): the hall built for the shot's year and light
    state (its own people as the shot has them), the shot's camera every 10th frame and at its first, middle and last,
    the window's 9 glass points in frame and seen (a ray cast past glass and the haze), and its state (dark, glow, lit).
    No render. -> renders/m5/animatic/windowcheck_<slice>.json"""
    import ballroom as BR
    S = AN["slices"][a.slice]
    shots = [x for x in (a.shots.split(",") if a.shots else S["shots"]) if not (AN["placeholders"].get(x) or {}).get("card")]
    size = tuple(AN["size"])
    out = {}
    built = None
    for sid in shots:
        C = CAMS["shots"][sid]
        OV = AN.get("camera_override", {}).get(sid)
        if OV:
            ch = json.loads((ROOT / OV["from"]).read_text())[sid]["chosen"]
            C = dict(C, _override={"loc": ch["loc"], "target": ch["target"], "lens": ch["lens"]})
        PHc = (AN["placeholders"].get(sid) or {}).get("camera")
        if PHc:
            C = dict(C, stand_in_camera=PHc)
        rows, cam, (f0, f1) = time_map(sid, C)
        W0 = AN["spans"][window_of(int(rows[0][1]))]
        ST_ = AN.get("states", {}).get(sid, {})
        key = (C["year"], ST_.get("state", "lit"), W0.get("kind"))
        if built != key:
            scale_people()
            if W0.get("kind") == "clones" and AN["clones"].get("hall_people"):
                hall_clones(BR)
            BR.build(year=C["year"], state=ST_.get("state", "lit"), into_current=False, people=True)
            cd = bpy.data.cameras.new("m5a_wcam")
            camo = bpy.data.objects.new("m5a_wcam", cd)
            bpy.context.scene.collection.objects.link(camo)
            cd.sensor_width, cd.sensor_fit = 36.0, "AUTO"
            built = key
        PHr = (AN["placeholders"].get(sid) or {}).get("camera_rel")
        if PHr:
            P0 = Vector(BR.POINTS[PHr["point"]])
            loc_, tgt_ = P0 + Vector(PHr["loc"]), P0 + Vector(PHr["target"])
            Mr = np.array(Matrix.Translation(loc_) @ (tgt_ - loc_).to_track_quat("-Z", "Y").to_matrix().to_4x4())
            rows = [(f, t, Mr, fr) for (f, t, M, fr) in rows]
            cam["lens"] = float(PHr["lens"])
        cd.lens = cam["lens"]
        cd.sensor_width = cam["sensor_width"]
        pick = sorted({r[0] for r in rows[::10]} | {rows[0][0], rows[len(rows) // 2][0], rows[-1][0]})
        res = {}
        for f, t, M, fr in rows:
            if f not in pick:
                continue
            if ST_.get("cut_at_freeze") and f >= freeze_frame():
                BR.apply_state(ST_["cut_at_freeze"])
            camo.matrix_world = Matrix([list(r_) for r_ in M])
            bpy.context.view_layer.update()
            n_in, n_seen = window_seen(camo, cam, size, BR)
            res[f] = {"in_frame": n_in, "seen": n_seen, "state": window_state(BR)}
        if ST_.get("cut_at_freeze"):
            BR.apply_state(ST_.get("state", "lit"))
        seen_frames = [f for f, v in res.items() if v["seen"]]
        out[sid] = {"year": C["year"], "frames_checked": len(res), "frames_seen": len(seen_frames),
                    "max_points_seen": max((v["seen"] for v in res.values()), default=0),
                    "states": sorted({v["state"] for v in res.values()}), "seen_at": seen_frames[:12], "per_frame": res}
        print(f"M5ANIM window {sid}: seen at {len(seen_frames)} of {len(res)} frames, {out[sid]['states']}", flush=True)
    (OUT / f"windowcheck_{a.slice}.json").write_text(json.dumps(out, indent=1))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--what", required=True)
    ap.add_argument("--shot", default="")
    ap.add_argument("--window", default="")
    ap.add_argument("--groups", default="0")
    ap.add_argument("--samples", type=int, default=AN["samples"])
    ap.add_argument("--frames", default="")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--slice", default="slice1")
    ap.add_argument("--shots", default="")
    a = ap.parse_args(argv)
    if a.what == "poses":
        do_poses(a)
    elif a.what == "shot":
        do_shot(a)
    elif a.what == "classcheck":
        do_classcheck(a)
    elif a.what == "windowcheck":
        do_windowcheck(a)
    else:
        raise SystemExit(a.what)


if __name__ == "__main__":
    main()
