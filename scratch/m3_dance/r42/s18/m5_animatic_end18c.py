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

# (stage 6 step 18, the end candidate (decisions 238; s18/mkend18.py wrote this from blender/m5_animatic.py): the clone floors replayed
# from END_REPLAY/<floor>/rec18.pkl, never solved; --out required; the thumb tuck as installed; its own PID folder. Nothing installed)
# (part C: s18/mkend18c.py added CAM18, a candidate camera, and FUSE18, the merged skin, to part B's s18/m5_animatic_end18.py)
HERE = Path("/home/antiai-aiclub/Projects/sugar-push/blender")
if not os.environ.get("END_REPLAY"):
    raise SystemExit("the end candidate renders only from a replay (END_REPLAY)")
if os.environ.get("M5_NO_THUMB_TUCK"):
    raise SystemExit("the end candidate keeps the installed thumb tuck: unset M5_NO_THUMB_TUCK")
ROOT = HERE.parent
AN = json.loads((ROOT / "config" / "m5_animatic.json").read_text())
# (the rig: the pinned copy, or, for a sweep of a solve that isn't installed, another root laid out the same way: M5_RIG_ROOT, with
# GRIP_JSON for its grip; scripts/m5/skin_bake.py --rig. Never for a render)
PIN = Path(os.environ["M5_RIG_ROOT"]) if os.environ.get("M5_RIG_ROOT") else ROOT / AN["rig_pin"]["dir"]


# (decisions 238: a shot in one of config class_replay's windows (round 42's, frames 322-4466) replays the installed round 42 poses
# on their own pin (blender/pins/r42_G13: replay only), the class never solved fresh there; every other window keeps rig_pin as
# before. Chosen here, before the rig is imported, from the shot's song frames; do_shot checks the scene's window agrees. Anything
# missing or not matching its sha256 stops the render: there is no fallback to a solve.)
CR = AN.get("class_replay")


def _cr_args():
    av = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    o = {}
    for i, x in enumerate(av):
        for k in ("--shot", "--what", "--window"):
            if x == k and i + 1 < len(av):
                o[k] = av[i + 1]
            elif x.startswith(k + "="):
                o[k] = x.split("=", 1)[1]
    return o


def _cr_window():
    """The class_replay window a shot render (or a check of a window) is in, or None."""
    if not CR:
        return None
    a_ = _cr_args()
    wins = set(CR["windows"])
    if a_.get("--what") in ("classcheck", "poses") and a_.get("--window") in wins:
        if a_.get("--what") == "classcheck":
            raise SystemExit(f"class_replay: {a_['--window']}'s class is the installed replay (decisions 238), not a solve to check")
        return None          # (the crowd's poses: the class isn't solved there)
    sid = a_.get("--shot")
    if a_.get("--what") != "shot" or not sid:
        return None
    cr_ = ROOT / AN["cameras_snapshot"]["dir"] if AN.get("cameras_snapshot") else ROOT
    C_ = json.loads((cr_ / "config" / "m5_cameras.json").read_text())["shots"][sid]
    f0_, f1_ = C_["frames"]
    ws = {k for k, v in AN["spans"].items() if not k.startswith("_") and v["frames"][0] <= f1_ and f0_ <= v["frames"][1]}
    if ws & wins and not ws <= wins:
        raise SystemExit(f"class_replay: {sid} ({f0_}-{f1_}) crosses into windows {sorted(ws - wins)} outside the replay's")
    return sorted(ws)[0] if ws & wins else None


def _sha(p):
    import hashlib
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


REPLAY_WIN = _cr_window()
if REPLAY_WIN:
    if os.environ.get("M5_RIG_ROOT"):
        raise SystemExit("class_replay: M5_RIG_ROOT is set on a shot the installed replay renders")
    PIN = ROOT / CR["pin"]["dir"]
    PJ_ = json.loads((PIN / "PIN.json").read_text())
    if PJ_.get("commit") != CR["pin"]["commit"]:
        raise SystemExit(f"class_replay: {PIN}/PIN.json is {PJ_.get('commit')}, the config wants {CR['pin']['commit']}")
    for rel_, e_ in PJ_["files"].items():
        if _sha(PIN / rel_) != e_["sha256"]:
            raise SystemExit(f"class_replay: {PIN / rel_} doesn't match its sha256 in PIN.json")
    for f_ in CR["pin"]["files"]:
        want_ = (ROOT / CR["pin"]["from"] / (Path(f_).name + ".sha256")).read_text().split()[0]
        if _sha(PIN / f_) != want_ or PJ_["files"][f_]["sha256"] != want_:
            raise SystemExit(f"class_replay: {PIN / f_} isn't {CR['pin']['from']}'s")
    RD_ = ROOT / CR["replay_dir"]
    RJ_ = json.loads((RD_ / "REPLAY.json").read_text())
    for w_ in CR["windows"]:
        b_ = AN["spans"][w_]["class"]
        for p_ in (RD_ / f"{b_[0]}_{b_[1]}" / "rec15.pkl", ROOT / "renders" / "m3" / "dance" / w_ / "joints.npz"):
            if not p_.exists():
                raise SystemExit(f"class_replay: {p_} is missing")
    b_ = AN["spans"][REPLAY_WIN]["class"]
    for nm_ in ("rec15.pkl", "joints.npz"):
        p_ = RD_ / f"{b_[0]}_{b_[1]}" / nm_
        if _sha(p_) != RJ_["windows"][REPLAY_WIN][nm_]:
            raise SystemExit(f"class_replay: {p_} doesn't match its sha256 in {RD_}/REPLAY.json")
    os.environ["CAND_REPLAY"] = str(RD_)            # (the pinned dance.py's add_dancers replays <bar0>_<bar1>/rec15.pkl, or stops)
    os.environ["M5_NO_THUMB_TUCK"] = "1"            # (round 42 holds the thumb itself: the tuck stays off, as the candidates rendered)
    print(f"M5ANIM class_replay {REPLAY_WIN}: pin {PIN} ({CR['pin']['commit']}), replay {RD_}", flush=True)
elif os.environ.get("CAND_REPLAY"):
    raise SystemExit("CAND_REPLAY is set outside class_replay's windows")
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
# the camera plan and its files: a snapshot of a committed pass when the config names one (cameras_snapshot), so a pass
# running meanwhile can't change a shot under a render; else the live plan
CAM_ROOT = ROOT / AN["cameras_snapshot"]["dir"] if AN.get("cameras_snapshot") else ROOT
CAMS = json.loads((CAM_ROOT / "config" / "m5_cameras.json").read_text())
SHOT_T = json.loads((ROOT / "timing" / "shot_times.json").read_text())["shots"]
FPS = AN["fps"]


def aside(p):
    """A file a check is about to write over, moved to archive/m5_animatic_superseded/runs/<time>/ (nothing is deleted)."""
    import shutil
    if p.exists():
        q = ROOT / "archive/m5_animatic_superseded/runs" / time.strftime("%Y%m%d_%H%M%S") / p.relative_to(ROOT)
        q.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(p), str(q))


def load_dress():
    sys.path.insert(0, str(ROOT / "scripts" / "m4"))
    import m5_crowd_dress as MCD
    return MCD


# ---------------------------------------------------------------- poses

def do_poses(a):
    import m5_crowd_poses as MCP
    MCP.OUT = OUT / "poses"
    w = AN["spans"][a.window]
    b0, b1 = w.get("crowd_beats", w["beats"])        # (the prelude's crowd: its 8-20 window, held before beat 8)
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
    st = SHOT_T.get(sid)          # (an edit insert, S6.9a, has no row in timing/shot_times.json: computed only)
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
        with np.load(CAM_ROOT / C["path"]) as Z_:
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
VARIANT_FL = None          # a montage variant's floor (setup_clones), whose Follow the focus holds
# this pipeline's running Blender pids (gpu_wait's "mine"): in scratch/, not renders/, so scripts/manifest.sh never hashes a
# file that vanishes as a shot ends (decisions 109); the old renders/m5/animatic/logs/pids/ is still read while emptying
PID_DIR = ROOT / "scratch" / "m5_candidate" / "end18" / "pids"
ARGS = None
SCENE_FL = None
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
    if os.environ.get("END_REPLAY"):         # (step 18: the replayed floor's own hands at the freeze, placed as the rigs are)
        Zr = np.load(Path(os.environ["END_REPLAY"]) / "clones" / "joints.npz")
        k_ = [int(x) for x in Zr["frames"]].index(int(Z["frames"][0]))
        mv_ = json.loads((ROOT / "renders" / "m3" / "clones_solve" / "place.json").read_text())["main_moved_m"]
        off_ = np.array([mv_[0], mv_[1], 0.0])
        _b0 = min(((i, j, float(np.linalg.norm(a_[i] - b_[j]))) for i in (4, 7) for j in (4, 7)), key=lambda x: x[2])
        _h0 = (a_[_b0[0]] + b_[_b0[1]]) / 2
        a_, b_ = Zr["kp_follow3"][k_] + off_, Zr["kp_lead1"][k_] + off_
    best = min(((i, j, float(np.linalg.norm(a_[i] - b_[j]))) for i in (4, 7) for j in (4, 7)), key=lambda x: x[2])
    if os.environ.get("END_REPLAY"):         # (v4: the installed pair of wrists, the light moved with those hands)
        best = (_b0[0], _b0[1], float(np.linalg.norm(a_[_b0[0]] - b_[_b0[1]])))
    hands = Vector(((a_[best[0]] + b_[best[1]]) / 2).tolist())
    if os.environ.get("END_REPLAY"):
        print("SLIVER18 pair", best[:2], "installed hands", np.round(_h0, 3).tolist(), "now", [round(v, 3) for v in hands], "moved_cm",
              round(float(np.linalg.norm(np.array(list(hands)) - _h0)) * 100, 1), flush=True)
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


def ghost(objs, alpha):
    """Half-transparent (S5.1: "a half-transparent third dancer"): each material copied with a transparent mix."""
    done = {}
    for o in objs:
        if o.type != "MESH":
            continue
        for sl in o.material_slots:
            m0 = sl.material
            if m0 is None:
                continue
            if m0.name not in done:
                m = m0.copy()
                m.name = f"{m0.name}_ghost"
                if hasattr(m, "surface_render_method"):
                    m.surface_render_method = "BLENDED"
                nt = m.node_tree
                out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
                if out is not None and out.inputs["Surface"].is_linked:
                    src = out.inputs["Surface"].links[0].from_socket
                    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
                    mx = nt.nodes.new("ShaderNodeMixShader")
                    mx.inputs[0].default_value = 1.0 - alpha
                    nt.links.new(src, mx.inputs[1])
                    nt.links.new(tr.outputs[0], mx.inputs[2])
                    nt.links.new(mx.outputs[0], out.inputs["Surface"])
                done[m0.name] = m
            sl.link = "OBJECT"
            sl.material = done[m0.name]
    return len(done)


def featureless(objs, alpha):
    """Decisions 103 (A21): the third dancer has no cast look of his own: his hair, brows, lashes and eyes hidden, every
    other mesh (body and clothes) in one neutral matte grey, half-transparent (mixed with transparency at alpha), so nobody
    reads him as Partner 4, whose body (fig 24) he is solved on, or as anyone else."""
    m = bpy.data.materials.get("m5a_featureless") or bpy.data.materials.new("m5a_featureless")
    m.use_nodes = True
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "BLENDED"
    nt = m.node_tree
    nt.nodes.clear()
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Base Color"].default_value = tuple(AN["scene_look"]["featureless_rgb"]) + (1.0,)
    bs.inputs["Roughness"].default_value = 0.9
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs[0].default_value = 1.0 - alpha
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(bs.outputs[0], mx.inputs[1])
    nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    hide_words = ("hair", "brow", "lash", "eye", "teeth", "tongue")
    hidden, kept = [], 0
    for o in objs:
        if o.type != "MESH":
            continue
        nm = o.name.lower()
        if any(w_ in nm for w_ in hide_words):
            o.hide_render = True
            hidden.append(o.name.split(".")[-1][:30])
            continue
        for sl in o.material_slots:
            sl.link = "OBJECT"
            sl.material = m
        kept += 1
    return {"meshes_grey": kept, "hidden": hidden}


def setup_scene(sid, kind, fl, info, BR, log):
    """Round 32's scenes (blender/dance_scenes.py, config/scenes_rig.json), solved here exactly as dance_scenes solves them:
    - "stranger_floor" (S5.1): the third dancer's shadow of the Follow's track in the class's plan, beats 120-124 (planned
      from 118), half-transparent;
    - "door" (S5.2-S5.7): her walk, stance and hands on the props' marks on the scene's own clock (beats 124-143), the third
      dancer at her shoulder and at her ear (S5.6), half-transparent; the class's own Follow hidden (the scene's is hers);
      the props placed from renders/m3/dance/door/door.json: the coat rack moved to its rack, the coat on its hook or in her
      right hand, the door turned so its handle is the scene's, her phone face-down on her left palm while she holds it.
    Checked against the rig's exports (door/joints.npz; scenes_solve/stranger_floor.npz)."""
    import dance_scenes as DSC
    cfg = D.cfg_load()
    t0 = time.time()
    SF = DSC._scene_floor_class()
    rep = {"kind": kind}
    SA = AN["scene_look"]
    if kind == "stranger_floor":
        CP, her = DSC.class_her_track()
        S = DSC.SC["stranger"]
        steps = sorted((k.t, F) for F in "LR" for k in her.feet[F] if k.kind not in ("tap", "kick", "start"))
        pb0, pb1 = S["floor"]["plan_b"]

        def build(P):
            fl_ = S["floor"]["side_flip_b"]

            def off(b):
                u = DS.smooth(min(max((b - fl_[0]) / (fl_[1] - fl_[0]), 0.0), 1.0))
                return S["back_m"], S["side_m"] * (1.0 - 2.0 * u)
            DSC.shadow_keys(P, P.tracks["stranger"], lambda t: her.pelvis(t), lambda t: float(her.yaw(t)[0]), steps, pb0, pb1, off)
            g_ = P.tracks["ghost"]
            g_.key(P.t0, (0.0, 100.0), 90.0)
            g_.key(P.T(pb1 + 2), (0.0, 100.0), 90.0)
            g_.step(DS.StepEv(P.t0, P.t0, "L", "start", "start"))
            g_.step(DS.StepEv(P.t0, P.t0, "R", "start", "start"))
            g_.walks.append((P.t0 - 1.0, P.T(pb1 + 3)))
        ob0, ob1 = S["floor"]["out_b"]
        fs = SF(cfg, ob0, ob1, [("stranger", "lead", S["fig"]), ("ghost", "follow", 17)], pb0, pb1, build, "stranger_floor")
        fs.solve(checks=False, contacts=False)
        for o in fs.dancers["ghost"].coll.all_objects:
            o.hide_render = True
        ref = ROOT / "renders" / "m3" / "scenes_solve" / "stranger_floor.npz"
        rep["stranger_look"] = featureless(list(fs.dancers["stranger"].coll.all_objects), SA["stranger_alpha"])
        names = ["stranger"]
    else:
        # "door" (S5.2-S5.7) or "s13" (S1.3: she hangs her coat before the dance), as dance_scenes.solve_door solves them
        D.HAND_TARGETS = DSC.make_targets(kind, chain=D.box_targets if getattr(D, "BOX", None) else None)
        if kind == "door":
            b0, b1, pb0, pb1 = 124, 143, 123, 144
            tracks = [("follow3", "follow", 17), ("stranger", "lead", DSC.SC["stranger"]["fig"])]
            build, sub = DSC.build_door, "door"
        else:
            S13 = DSC.SC["door_scene"]["s13"]
            (b0, b1), (pb0, pb1) = S13["b"], S13["plan_b"]
            tracks = [("follow3", "follow", 17)]
            build, sub = DSC.build_s13, "door_s13"
        fs = SF(cfg, b0, b1, tracks, pb0, pb1, build, f"scene_{kind}")
        for d in fs.dancers.values():
            d.scene = kind
        fs.solve(checks=False, contacts=True)
        global SCENE_FL
        SCENE_FL = fs
        ref = ROOT / "renders" / "m3" / "dance" / sub / "joints.npz"
        # the class's own Follow out (the scene's is hers); the third dancer half-transparent
        for o in fl.dancers["follow3"].coll.all_objects:
            o.hide_render = True
        if "stranger" in fs.dancers:
            rep["stranger_look"] = featureless(list(fs.dancers["stranger"].coll.all_objects), SA["stranger_alpha"])
        rep["props"] = door_props(BR, fs, sub)
        rep["skin_inset"] = inset_also("scene", fs, only=("follow3",))
        rep["hair_clear"] = hair_clear([(n, list(d_.coll.all_objects), d_.rig) for n, d_ in fs.dancers.items()])
        rep["rings"] = rings([("follow3", list(fs.dancers["follow3"].coll.all_objects), fs.dancers["follow3"].rig, "follow3")] if "follow3" in fs.dancers else [], int(RING_F0))
        names = [n for n in ("follow3", "stranger") if n in fs.dancers]
    # against the rig's export, every frame both have
    Z = np.load(ref)
    zf = [int(x) for x in Z["frames"]]
    dev = {}
    for nm in names:
        if f"kp_{nm}" not in Z.files:
            continue
        both = [f for f in zf if fs.frames[0] <= f <= fs.frames[-1]]
        A_ = np.asarray([fs.kp[nm][f - fs.frames[0]] for f in both])
        dev[nm] = round(float(np.abs(A_ - Z[f"kp_{nm}"][[zf.index(f) for f in both]]).max()), 6)
    rep.update({"frames": [fs.frames[0], fs.frames[-1]], "vs_rig_export_m": dev, "solve_s": round(time.time() - t0, 1)})
    return rep


def door_props(BR, fs, sub="door"):
    """The door scene's props from door.json (renders/m3/dance/<sub>/): the hall's rack and handle checked against it, the
    coat keyed on its hook or in her hand, her phone keyed to her left palm while she holds it. S1.3 (sub door_s13): the coat
    in her right hand, following her palm, until the hand leaves the hook (its 'hook' moment's end), on the hook after."""
    Dj = json.loads((ROOT / "renders" / "m3" / "dance" / sub / "door.json").read_text())
    P_ = Dj["props"]
    out = {}
    if sub == "door_s13":
        rack = bpy.data.objects.get("bal_coat_rack")
        if rack is not None:
            out["rack_off_m"] = round(float((Vector((rack.location.x, rack.location.y)) - Vector(P_["rack"]["xy"])).length), 3)
        coat = BR.OBJ.get("coat")
        G_ = DS.Grid(swing=DS.default_cfg()["swing"])
        on_hook = [m for m in Dj["moments"] if m["hand"] == "Right" and m.get("on") == "hook"]
        if coat is not None and on_hook:
            f_rel = int(round(G_.time(on_hook[0]["beats"][1]) * FPS))
            f0_ = Dj["frames"][0]
            palms = Dj["palms"]["Right"]
            i_rel = min(max(f_rel - f0_, 0), len(palms) - 1)
            base = coat.location.copy()
            for i, p_ in enumerate(palms):
                f = f0_ + i
                coat.location = base + ((Vector(p_) - Vector(palms[i_rel])) if f < f_rel else Vector())
                coat.keyframe_insert("location", frame=f)
            out["coat_in_hand_until"] = f_rel
            out["coat_note"] = Dj["coat"] if isinstance(Dj["coat"], str) else None
        return out
    # the hall's props are where door.json puts them (config/ballroom.json, decisions 103 A20): checked, not moved
    rack = bpy.data.objects.get("bal_coat_rack")
    if rack is not None:
        out["rack_off_m"] = round(float((Vector((rack.location.x, rack.location.y)) - Vector(P_["rack"]["xy"])).length), 3)
    out["handle_off_m"] = round(float((Vector(BR.POINTS["door_handle"]) - Vector(P_["door"]["handle"])).length), 3)
    # the coat: on its hook as built, in her right hand following her palm from the moment she takes it
    coat = BR.OBJ.get("coat")
    if coat is not None:
        base = coat.location.copy()
        held = [c for c in Dj["coat"] if c["on"] == "hand" and c.get("at")]
        a0 = Vector(held[0]["at"]) if held else None
        for c in Dj["coat"]:
            coat.location = base + ((Vector(c["at"]) - a0) if (c["on"] == "hand" and c.get("at") and a0 is not None) else Vector())
            coat.keyframe_insert("location", frame=c["frame"])
        out["coat_frames_in_hand"] = len(held)
    # her phone, face-down on her left palm from the moment it's in her hand to the moment it leaves
    mom = [m for m in Dj["moments"] if m["hand"] == "Left" and ("phone" in (m.get("on"), m.get("to"), m.get("from")))]
    if mom:
        G_ = DS.Grid(swing=DS.default_cfg()["swing"])
        a_ = round(G_.time(min(m["beats"][0] for m in mom)) * FPS)
        z_ = round(G_.time(max(m["beats"][1] for m in mom)) * FPS)
        PH_ = AN["phone"]
        # (a phone's real size, decisions after 135: 147 x 71 x 8 mm, its corners rounded, its screen on the underside)
        import bmesh
        sx_, sy_, sz_ = (v / 1000.0 for v in PH_["size_mm"])
        me = bpy.data.meshes.new("m5a_phone")
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v_ in bm.verts:
            v_.co.x *= sx_
            v_.co.y *= sy_
            v_.co.z *= sz_
        up_ = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 0.5 * sz_]
        bmesh.ops.bevel(bm, geom=up_, offset=0.009, segments=5, profile=0.5, affect="EDGES")
        bm.to_mesh(me)
        bm.free()
        ph = bpy.data.objects.new("m5a_phone", me)
        mat = bpy.data.materials.new("m5a_phone")
        mat.diffuse_color = (0.02, 0.02, 0.025, 1)
        mat.use_nodes = True
        bs = mat.node_tree.nodes.get("Principled BSDF")
        if bs is not None:
            bs.inputs["Base Color"].default_value = (0.02, 0.02, 0.025, 1)
            bs.inputs["Roughness"].default_value = 0.65
            bs.inputs["Specular IOR Level"].default_value = 0.15
        me.materials.append(mat)
        bpy.context.scene.collection.objects.link(ph)
        # the screen, face down: a thin plate just under the body that lights only while it buzzes (a soft pulse), and a small
        # light under it, facing the palm, so the edges glow on her palm and fingers
        sm = bpy.data.meshes.new("m5a_phone_screen")
        hx, hy = sx_ / 2 - 0.004, sy_ / 2 - 0.006
        z0 = -sz_ / 2 - 0.0006
        sm.from_pydata([(-hx, -hy, z0), (-hx, hy, z0), (hx, hy, z0), (hx, -hy, z0)], [], [(0, 1, 2, 3)])
        sc_ob = bpy.data.objects.new("m5a_phone_screen", sm)
        sc_mat = bpy.data.materials.new("m5a_phone_screen")
        sc_mat.use_nodes = True
        em_ = sc_mat.node_tree.nodes["Principled BSDF"]
        em_.inputs["Base Color"].default_value = (0.0, 0.0, 0.0, 1)
        em_.inputs["Emission Color"].default_value = (*PH_["rgb"], 1)
        em_.inputs["Emission Strength"].default_value = 0.0
        sm.materials.append(sc_mat)
        bpy.context.scene.collection.objects.link(sc_ob)
        sc_ob.parent = ph
        lt = bpy.data.lights.new("m5a_phone_light", "AREA")
        lt.shape, lt.size, lt.size_y, lt.color = "RECTANGLE", 2 * hx, 2 * hy, tuple(PH_["rgb"])
        lt.energy = 0.0
        lt_ob = bpy.data.objects.new("m5a_phone_light", lt)
        bpy.context.scene.collection.objects.link(lt_ob)
        lt_ob.parent = ph
        lt_ob.matrix_parent_inverse = Matrix.Identity(4)
        lt_ob.location = (0.0, 0.0, z0 - 0.001)
        f0_ = Dj["frames"][0]
        # (its place in her hand's own frame, constant over the hold because her fingers are: y from the wrist to the middle knuckle,
        # z out of the palm, x across; solved against the rendered meshes (scratch/m5_phone): nothing through it, 2 mm or less to what it
        # rests on, 4.7 cm or more from the cuff)
        Q_ = Matrix([list(r_) for r_ in PH_["rot"]])
        c_loc = Vector(PH_["c"])
        KF = np.asarray(fs.kp["follow3"], float)
        f_lo = int(fs.frames[0])
        idxs = [f_ for f_ in range(a_, z_ + 1) if 0 <= f_ - f_lo < len(KF)]
        nz = {f_: np.cross(KF[f_ - f_lo][29] - KF[f_ - f_lo][24], KF[f_ - f_lo][41] - KF[f_ - f_lo][24]) for f_ in idxs}
        mid_ = max(idxs, key=lambda f_: abs(nz[f_][2]) / np.linalg.norm(nz[f_]))
        sgn_ = 1.0 if nz[mid_][2] > 0 else -1.0
        pulses = PH_["buzz_frames"]
        for i, p_ in enumerate(Dj["palms"]["Left"]):
            f = f0_ + i
            show = a_ <= f <= z_
            k_ = KF[min(max(f - f_lo, 0), len(KF) - 1)]
            wr_, ix_, mk_, pk_ = (Vector(k_[j_]) for j_ in (24, 29, 33, 41))
            y_ = (mk_ - wr_).normalized()
            n_ = (ix_ - wr_).cross(pk_ - wr_).normalized() * sgn_
            x_ = y_.cross(n_).normalized()
            n_ = x_.cross(y_)
            Rh_ = Matrix((x_, y_, n_)).transposed()
            ph.matrix_world = Matrix.Translation(wr_ + Rh_ @ c_loc) @ (Rh_ @ Q_).to_4x4()
            ph.rotation_mode = "QUATERNION"
            q_now = ph.matrix_world.to_quaternion()
            ph.rotation_quaternion = q_now
            ph.location = wr_ + Rh_ @ c_loc
            ph.keyframe_insert("location", frame=f)
            ph.keyframe_insert("rotation_quaternion", frame=f)
            ph.hide_render = not show
            ph.keyframe_insert("hide_render", frame=f)
            amp = 0.0
            for b0_, b1_ in pulses:
                if b0_ <= f <= b1_:
                    amp = max(amp, math.sin(math.pi * (f - b0_) / (b1_ - b0_)) ** 2)
            for ob_, vv in ((sc_ob, amp * PH_["screen_emit"]),):
                em_.inputs["Emission Strength"].default_value = vv
                em_.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
            lt.energy = amp * PH_["light_w"]
            lt.keyframe_insert("energy", frame=f)
            for o_ in (sc_ob, lt_ob):
                o_.hide_render = not show
                o_.keyframe_insert("hide_render", frame=f)
        out["phone_frames"] = [a_, z_]
    return out


TEX_BLEED = ("female_casualsuit01",)          # clothes whose painted islands stop short of their faces' UVs (pale grey background shows at seams)


def texture_bleed():
    """The female T-shirt's diffuse texture: its pale grey background shows as lines at the sleeve joins and the neckline (faces' UVs reach
    past the painted island). Each image used is copied in memory, its background filled from the painted colour's edge outward (never the library
    file), and the copy put in every material that used it. Returns {image: pixels filled}."""
    out = {}
    done = {}
    # (the materials are linked from the library and can't be edited: a local copy of each, put in the objects' own material slots)
    mats = {}
    for ob in list(bpy.data.objects):
        if ob.type != "MESH" or ob.library is not None:
            continue                        # (the library's own objects are read-only and never rendered)
        for sl in ob.material_slots:
            mat = sl.material
            if mat is not None and mat.use_nodes and any(k in mat.name.lower() for k in TEX_BLEED) and not mat.name.startswith("m5_bleed_"):
                if mat.name not in mats:
                    cm = mat.copy()
                    cm.name = "m5_bleed_" + mat.name
                    mats[mat.name] = cm
                sl.link = "OBJECT"
                sl.material = mats[mat.name]
    for mat in mats.values():
        for nd in mat.node_tree.nodes:
            img = getattr(nd, "image", None)
            if nd.type != "TEX_IMAGE" or img is None or "diffuse" not in (img.name + nd.name).lower() or "m5_bleed" in img.name:
                continue
            if img.name not in done:
                w, h = img.size
                px = np.empty(w * h * 4, np.float32)
                img.pixels.foreach_get(px)
                px = px.reshape(h, w, 4)
                mx, mn = px[..., :3].max(2), px[..., :3].min(2)
                bg = (mn > 0.78) & (mx - mn < 0.05)                   # the neutral pale background
                rows_ = (np.arange(h)[:, None] > 0.55 * h) | (np.arange(w)[None, :] > 0.72 * w)     # (the upper half and the right edge hold the T-shirt's islands: anything lighter than
                bg |= rows_ & (mx > 0.62)                             # the shirt there is the background or its soft border, not cloth)
                for _ in range(3):                                    # and its soft border
                    b2 = bg.copy()
                    b2[1:] |= bg[:-1]
                    b2[:-1] |= bg[1:]
                    b2[:, 1:] |= bg[:, :-1]
                    b2[:, :-1] |= bg[:, 1:]
                    bg = b2
                known = ~bg
                col = px[..., :3].copy()
                for _ in range(48):                                   # (48 px of 2048 outward: past the seams' overhang)
                    if known.all():
                        break
                    acc = np.zeros_like(col)
                    cnt = np.zeros(known.shape, np.float32)
                    for (a_, b_) in (((slice(1, None), slice(None)), (slice(None, -1), slice(None))), ((slice(None, -1), slice(None)), (slice(1, None), slice(None))),
                                     ((slice(None), slice(1, None)), (slice(None), slice(None, -1))), ((slice(None), slice(None, -1)), (slice(None), slice(1, None)))):
                        acc[a_] += col[b_] * known[b_][..., None]
                        cnt[a_] += known[b_]
                    new = (~known) & (cnt > 0)
                    col[new] = acc[new] / cnt[new][:, None]
                    known |= new
                # (the rest of the background: the upper, shirt islands' average colour: a join's faces stretch far past the edge)
                far = bg & ~known
                upper = (~bg) & (np.arange(h)[:, None] > 0.55 * h)
                col[far] = px[..., :3][upper].mean(0) if upper.any() else px[..., :3][~bg].mean(0)
                px[..., :3] = np.where(bg[..., None], col, px[..., :3])
                cp = bpy.data.images.new(f"m5_bleed_{img.name}", w, h, alpha=True, float_buffer=img.is_float)
                cp.colorspace_settings.name = img.colorspace_settings.name
                cp.alpha_mode = img.alpha_mode
                cp.pixels.foreach_set(px.ravel())
                cp.update()
                done[img.name] = cp
                out[img.name] = int(bg.sum())
            nd.image = done[img.name]
    return out


def hair_clear(who):
    """Her long hair over her shirt (config/m5_hair_clear.json): the shirt's back dented in by a constant, smooth displacement before the
    armature, in the garment's own rest space, where the hair's outer surface lies a few mm under the cloth. Nothing per frame, nothing
    opened, the hair untouched. who: [(name, objects, rig)]. Returns {name: {...}}."""
    cfgp = ROOT / "config" / "m5_hair_clear.json"
    CF = json.loads(cfgp.read_text()) if cfgp.exists() else {}
    if not CF.get("enabled") or os.environ.get("M5_NO_HAIR_CLEAR"):
        return {}
    out = {}
    for name, objs, rig in who:
        Dc = CF["dancers"].get(name)
        if not Dc:
            continue
        gar = [o for o in objs if o.type == "MESH" and not o.hide_render and len(o.data.polygons) and Dc["garment"] in o.name.lower()]
        if not gar:
            out[name] = {"garment": "not found"}
            continue
        o = max(gar, key=lambda q: len(q.data.vertices))
        was, rig.data.pose_position = rig.data.pose_position, "REST"
        bpy.context.view_layer.update()
        T = rig.matrix_world.inverted() @ o.matrix_world
        o.data = o.data.copy()
        me = o.data
        co = np.array([list(T @ v.co) for v in me.vertices])
        fall = Dc["falloff_m"]
        dx = np.maximum(np.abs(co[:, 0]) - Dc["half_x"], 0.0)
        dz = np.maximum(np.abs(co[:, 2] - Dc["center_z"]) - Dc["half_z"], 0.0)
        w = np.clip(1.0 - np.hypot(dx, dz) / fall, 0.0, 1.0)
        w = w * w * (3 - 2 * w)
        # (only the back: the vertex normals that point backward)
        nv = np.array([list((T.to_3x3() @ v.normal).normalized()) for v in me.vertices])
        b = np.clip((nv[:, 1] - 0.2) / 0.3, 0.0, 1.0)
        w = w * (b * b * (3 - 2 * b))
        vg = o.vertex_groups.new(name="m5_hairclear")
        for i in np.nonzero(w > 0.001)[0]:
            vg.add([int(i)], float(w[i]), "REPLACE")
        md = o.modifiers.new("m5_hairclear", "DISPLACE")
        md.direction, md.strength, md.mid_level, md.vertex_group = "NORMAL", -Dc["amp_mm"] / 1000.0, 0.0, "m5_hairclear"
        o.modifiers.move(len(o.modifiers) - 1, 0)
        rig.data.pose_position = was
        bpy.context.view_layer.update()
        out[name] = {"garment": o.name, "verts": int((w > 0.001).sum()), "amp_mm": Dc["amp_mm"]}
    return out


# ---------------------------------------------------------------- the rings (config/m5_rings.json; blender/m5_rings.py)

def rings_cfg():
    p = Path(os.environ["M5_RINGS_JSON"]) if os.environ.get("M5_RINGS_JSON") else ROOT / "config" / "m5_rings.json"          # (the variable: a test's own config)
    C = json.loads(p.read_text()) if p.exists() and not os.environ.get("M5_NO_RINGS") else {}
    return C if C.get("enabled") else None


def rest_body(objs, rig, spec, bones=None):
    """the body's skin near one finger at rest, as rendered (the pushes and dents in, the masks on): blender/m5_rings.py's arrays, and the
    body object. The rig must stand at rest (pose_position REST) and the scene updated."""
    ms = [o for o in objs if o.type == "MESH" and not o.hide_render and len(o.data.polygons)]
    if not ms:
        return None, None
    body = max(ms, key=lambda o: len(o.data.vertices))
    names = [b.name for b in rig.data.bones]
    plain = [b.replace("mixamorig:", "") for b in names]
    bi = {b: i for i, b in enumerate(plain)}
    rest = np.array([np.array(b.matrix_local) for b in rig.data.bones])
    dep = bpy.context.evaluated_depsgraph_get()
    e = body.evaluated_get(dep)
    me = e.to_mesh()
    n = len(me.vertices)
    co = np.empty(n * 3)
    me.vertices.foreach_get("co", co)
    mw = np.linalg.inv(np.array(rig.matrix_world)) @ np.array(e.matrix_world)
    V = co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
    me.calc_loop_triangles()
    t = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", t)
    T = t.reshape(-1, 3)
    ln = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("loops", ln)
    uv = None
    if me.uv_layers:
        u = np.empty(len(me.loops) * 2)
        me.uv_layers.active.data.foreach_get("uv", u)
        uv = u.reshape(-1, 2)[ln.reshape(-1, 3)]
    mi = np.empty(len(me.loop_triangles), np.int32)
    me.loop_triangles.foreach_get("material_index", mi)
    # the weights of the vertices near the finger only
    b = f'{spec["side"]}Hand{spec["finger"]}1'
    h, nx = rest[bi[b]][:3, 3], rest[bi[f'{spec["side"]}Hand{spec["finger"]}2']][:3, 3]
    near = np.nonzero(np.linalg.norm(V - (h + nx) / 2, axis=1) < 0.09)[0]
    gi = [bi.get(g.name.replace("mixamorig:", ""), -1) if g.name in names or g.name.replace("mixamorig:", "") in bi else -1 for g in body.vertex_groups]
    I = np.full((n, 6), -1, int)
    X = np.zeros((n, 6))
    for v in near:
        w = sorted(((g.weight, gi[g.group]) for g in me.vertices[int(v)].groups if g.group < len(gi) and gi[g.group] >= 0 and g.weight > 0), reverse=True)[:6]
        for j, (x, k) in enumerate(w):
            I[v, j], X[v, j] = k, x
    s = X.sum(1, keepdims=True)
    X = np.where(s > 0, X / np.maximum(s, 1e-9), 0)
    e.to_mesh_clear()
    return {"V": V, "T": T, "K": np.zeros(len(T), int), "I": I, "X": X, "bones": plain, "rest": rest, "uv": uv, "mi": mi, "names": names}, body


def ring_material(spec, name):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Base Color"].default_value = (*spec["gold"], 1.0)
        bs.inputs["Metallic"].default_value = spec["metallic"]
        bs.inputs["Roughness"].default_value = spec["roughness"]
    return m


def rings(who, f0):
    """who: [(name, objects, rig, kind)], kind "lead" or "follow3" (a lead's signet; her ring before config hers.gone_from_frame, the pale band
    from it). f0: the shot's first frame. Made at rest, moved by the armature like the skin. Returns {name: facts}."""
    C = rings_cfg()
    if C is None or not who:
        return {}
    import m5_rings as MR
    out = {}
    was = {}
    for _n, _o, rig, _k in who:
        if rig.data.name not in was:                # (several rigs may share one armature's data: its own setting is kept once)
            was[rig.data.name] = (rig, rig.data.pose_position)
        rig.data.pose_position = "REST"
    masks = []
    for _n, objs, _r, _k in who:
        for o in objs:
            if o.type == "MESH" and not o.hide_render:
                for md in o.modifiers:
                    if md.type == "MASK":
                        masks.append((md, md.show_viewport))
                        md.show_viewport = md.show_render
                    elif md.type == "SUBSURF":
                        masks.append((md, md.show_viewport))
                        md.show_viewport = False
    bpy.context.view_layer.update()
    built = []
    for name, objs, rig, kind in who:
        spec = C["signet"] if kind == "lead" else C["hers"]
        gone = kind == "follow3" and f0 >= C["hers"]["gone_from_frame"]
        P, body = rest_body(objs, rig, spec)
        if P is None:
            continue
        if gone:
            out[name] = dict(pale_band(P, body, spec, C["pale_band"], MR), gone=True)
            continue
        g = MR.build(P, spec["side"], spec["finger"], spec)
        if g is None:
            out[name] = {"error": "the finger isn't free there"}
            continue
        built.append((name, rig, body, g, P, spec, kind))
    for rig, p in was.values():
        rig.data.pose_position = p
    for md, p in masks:
        md.show_viewport = p
    for name, rig, body, g, P, spec, kind in built:
        me = bpy.data.meshes.new(f"m5_ring_{name}")
        me.from_pydata([tuple(v) for v in g["V"]], [], [tuple(int(i) for i in f) for f in g["F"]])
        me.update()
        for p in me.polygons:
            p.use_smooth = True
        ob = bpy.data.objects.new(f"m5_ring_{name}", me)
        for c in body.users_collection:
            c.objects.link(ob)
        ob.parent = rig
        ob.matrix_parent_inverse = Matrix.Identity(4)
        ob.matrix_basis = Matrix.Identity(4)
        me.materials.append(ring_material(spec, f"m5_ring_{kind}"))
        for i, b in enumerate(P["names"]):
            w = g["W"][:, i]
            if w.max() > 1e-4:
                vg = ob.vertex_groups.new(name=b)
                for v in np.nonzero(w > 1e-4)[0]:
                    vg.add([int(v)], float(w[v]), "REPLACE")
        md = ob.modifiers.new("Armature", "ARMATURE")
        md.object = rig
        out[name] = {"kind": kind, **g["facts"]}
    bpy.context.view_layer.update()
    return out


def pale_band(P, body, spec, band, MR):
    """the skin of one finger a little lighter in a soft-edged band, painted into a copy of the skin's own picture (in memory: the library's is
    never touched), on a copy of the body's material. Returns what was painted."""
    bi = {b: i for i, b in enumerate(P["bones"])}
    h, ax, L, dorsal, e2 = MR.frame(P["rest"], bi, spec["side"], spec["finger"])
    mid = h + ax * L * spec["at"]
    tri = P["V"][P["T"]]
    c = tri.mean(1)
    half = band["width_mm"] * MR.MM / 2 + band["soft_mm"] * MR.MM + 0.004
    lon = np.abs((c - mid) @ ax)
    lat = np.linalg.norm((c - mid) - ((c - mid) @ ax)[:, None] * ax, axis=1)
    pick = np.nonzero((lon < half) & (lat < 0.0115))[0]                    # (this finger's own, not its neighbours')
    if P["uv"] is None or not len(pick):
        return {"error": "no picture"}
    mats = {}
    painted = 0
    done = set()
    for k in pick:
        mt = body.material_slots[P["mi"][k]].material if P["mi"][k] < len(body.material_slots) else None
        if mt is None or not mt.use_nodes:
            continue
        mats.setdefault(mt.name, (mt, []))[1].append(k)
    for nm, (mt, ks) in mats.items():
        cm = mt.copy()
        cm.name = "m5_pale_" + nm
        for nd in cm.node_tree.nodes:
            img = getattr(nd, "image", None)
            if nd.type != "TEX_IMAGE" or img is None:
                continue
            w, h_ = img.size
            px = np.empty(w * h_ * 4, np.float32)
            img.pixels.foreach_get(px)
            px = px.reshape(h_, w, 4)
            M = np.zeros((h_, w), np.float32)
            for k in ks:
                uv = P["uv"][k] * [w, h_] - 0.5
                x0, x1 = int(np.floor(uv[:, 0].min())) - 1, int(np.ceil(uv[:, 0].max())) + 1
                y0, y1 = int(np.floor(uv[:, 1].min())) - 1, int(np.ceil(uv[:, 1].max())) + 1
                X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
                a, b, c_ = uv
                den = (b[1] - c_[1]) * (a[0] - c_[0]) + (c_[0] - b[0]) * (a[1] - c_[1])
                if abs(den) < 1e-9:
                    continue
                u = ((b[1] - c_[1]) * (X - c_[0]) + (c_[0] - b[0]) * (Y - c_[1])) / den
                v = ((c_[1] - a[1]) * (X - c_[0]) + (a[0] - c_[0]) * (Y - c_[1])) / den
                q = 1 - u - v
                tol = 0.12
                m = (u > -tol) & (v > -tol) & (q > -tol) & (X >= 0) & (X < w) & (Y >= 0) & (Y < h_)
                pos = u[..., None] * tri[k][0] + v[..., None] * tri[k][1] + q[..., None] * tri[k][2]
                d = np.abs((pos - mid) @ ax)
                r = np.linalg.norm((pos - mid) - ((pos - mid) @ ax)[..., None] * ax, axis=-1)
                s = np.clip((band["width_mm"] * MR.MM / 2 + band["soft_mm"] * MR.MM - d) / (band["soft_mm"] * MR.MM), 0, 1)
                s = s * s * (3 - 2 * s) * (r < 0.0125)
                for yy, xx, sv in zip(Y[m], X[m], s[m]):
                    M[yy, xx] = max(M[yy, xx], sv)
            g = 1.0 + (band["lighten"] - 1.0) * M[..., None]
            px[..., :3] = np.clip(px[..., :3] * g, 0, 1)
            cp = bpy.data.images.new(f"m5_pale_{img.name}", w, h_, alpha=True, float_buffer=img.is_float)
            cp.colorspace_settings.name = img.colorspace_settings.name
            cp.alpha_mode = img.alpha_mode
            cp.pixels.foreach_set(px.ravel())
            cp.update()
            nd.image = cp
            painted = int((M > 0.5).sum())
        for sl in body.material_slots:
            if sl.material is not None and sl.material.name == nm:
                sl.link = "OBJECT"
                sl.material = cm
    return {"painted_px": painted, "triangles": int(len(pick)), "lighten": band["lighten"]}


_TUCK = None


def tuck_cfg():
    """config/m5_thumb_tuck.json, or None (off, or M5_NO_THUMB_TUCK=1: the rig as it is)."""
    global _TUCK
    if _TUCK is None:
        p = ROOT / "config" / "m5_thumb_tuck.json"
        _TUCK = json.loads(p.read_text()) if p.exists() and not os.environ.get("M5_NO_THUMB_TUCK") else {}
    return _TUCK if _TUCK.get("enabled") else None


def tuck_weight(w, f):
    """0 at frames[0], 1 from frames[1] to frames[2], 0 at frames[3], smooth (no jump in speed or acceleration)."""
    a, b, c, d = w["frames"]
    u = 0.0 if f <= a or f >= d else 1.0 if b <= f <= c else (f - a) / (b - a) if f < b else (d - f) / (d - c)
    return u * u * u * (u * (6 * u - 15) + 10)


def thumb_tuck(dancers, solve):
    """The lead's right thumb folded in against the side of his index finger on the way into a whip's hold (the wound guardrail: it came
    out through her sleeve): the three thumb joints' F-curves, inside the windows only, turned from the rig's own value toward the config's.
    dancers: {name: dancer with .rig}; solve: "class" or "final" (solve D's floor). Every other joint and frame is untouched."""
    C = tuck_cfg()
    if C is None:
        return {}
    from mathutils import Quaternion
    rep = []
    for w in C["windows"]:
        d = dancers.get(w["lead"])
        if d is None or w["solve"] != solve:
            continue
        rig = d.rig
        a_, d_ = w["frames"][0], w["frames"][3]
        row = {"lead": w["lead"], "whip_beat": w["whip_beat"], "frames": w["frames"], "keys": 0}
        for b in C["joints"]:
            path = f'pose.bones["mixamorig:{b}"].rotation_quaternion'
            fcs = {fc.array_index: fc for fc in DB_fcurves(rig) if fc.data_path == path}
            if len(fcs) != 4:
                raise SystemExit(f"thumb_tuck: {w['lead']} {b}: {len(fcs)} rotation curves, not 4")
            tgt = Quaternion(C["basis"][b])
            pts = [{int(round(k.co.x)): k for k in fcs[i].keyframe_points if abs(k.co.x - round(k.co.x)) < 1e-4} for i in range(4)]
            prev = None
            for f in range(int(a_), int(d_) + 1):
                if f not in pts[0]:
                    continue                # (outside this span's solve)
                q0 = Quaternion([pts[i][f].co.y for i in range(4)]).normalized()
                x = tuck_weight(w, f)
                if x <= 0.0:
                    prev = Quaternion([pts[i][f].co.y for i in range(4)])
                    continue
                q = q0.slerp(tgt if q0.dot(tgt) >= 0 else -tgt, x)
                if prev is not None and prev.dot(q) < 0:
                    q = -q
                for i in range(4):
                    pts[i][f].co.y = q[i]
                prev = q
                row["keys"] += 1
            for i in range(4):
                fcs[i].update()
        rep.append(row)
    return {"windows": [r for r in rep if r["keys"]], "joints": C["joints"]}


def DB_fcurves(rig):
    import dance_body as DB_
    return DB_._fcurves(rig.animation_data.action)


def tuck_skips(solve, name, f):
    """the 66-keypoint indices rig_vs_joints leaves out for this dancer and frame: the joints the fold moves (Thumb2's and Thumb3's heads and
    the tip; Thumb1's own head doesn't move), inside a window only"""
    C = tuck_cfg()
    if C is None or not any(w["solve"] == solve and w["lead"] == name and w["frames"][0] < f < w["frames"][3] for w in C["windows"]):
        return ()
    return (45 + 2, 45 + 3, 45 + 4)


def rig_vs_joints(sid, W, fl, SCENE, win, t, want, skipped=None):
    """The standing check (decisions 135): each solved dancer's shoulders, elbows and wrists, and every finger joint and tip, as the built
    rig stands now (the scene's frame set and updated), against the exported joints.npz (the span's, the clone solve's, the door scene's).
    want: the dicts {(name, joint): worst cm}, updated in place. Frames between the export's (the tape's) are skipped, and the folded
    thumb's joints in its windows (config/m5_thumb_tuck.json; each one named in skipped) and nothing else. Returns the number compared."""
    BONES = [("RightArm", 2, 0), ("RightForeArm", 3, 0), ("RightHand", 4, 0), ("LeftArm", 5, 0), ("LeftForeArm", 6, 0), ("LeftHand", 7, 0)]
    for side_, base_ in (("Left", 24), ("Right", 45)):           # (18 body, 6 feet, 21 left hand, 21 right hand: HAND21's order)
        for i_, fg in enumerate(("Thumb", "Index", "Middle", "Ring", "Pinky")):
            BONES += [(f"{side_}Hand{fg}{k_}", base_ + 1 + 4 * i_ + k_ - 1, 0) for k_ in (1, 2, 3)] + [(f"{side_}Hand{fg}3", base_ + 4 + 4 * i_, 1)]
    if abs(t - round(t)) > 1e-6:
        return 0
    solve_ = "final" if W.get("clone_rig") else "clones" if W.get("kind") == "clones" else "class"
    RD = ROOT / "renders" / "m3" / "dance"
    srcs = []
    if W.get("kind") == "clones":
        # (the freeze's first frame and after are in their own files)
        for nm_ in (("final", "final_freeze") if W.get("clone_rig") else ("clones", "freeze")):
            srcs.append((nm_, fl))
    else:
        srcs.append((win if W["class"] is not None else "verse1", fl))
    if SCENE is not None:
        for sub_, names in (("door", ("follow3", "stranger")), ("door_s13", ("follow3",))):
            if any(n in SCENE.dancers for n in names) and (RD / sub_ / "joints.npz").exists():
                srcs.append((sub_, SCENE))
                break
    n = 0
    for span_, F_ in srcs:
        pth = RD / span_ / "joints.npz"
        if not pth.exists():
            continue
        if span_ not in _RVJ:
            z_ = np.load(pth)
            _RVJ[span_] = {"frames": [int(x) for x in z_["frames"]], **{k: z_[k] for k in z_.files if k.startswith("kp_")}}
        Jn = _RVJ[span_]
        f_ = int(round(t))
        if f_ not in Jn["frames"]:
            continue
        i_ = Jn["frames"].index(f_)
        for nm, d_ in F_.dancers.items():
            if f"kp_{nm}" not in Jn:
                continue
            k_ = np.asarray(Jn[f"kp_{nm}"][i_], float)
            off_ = tuck_skips(solve_, nm, f_) if F_ is fl else ()
            for b, j, tip in BONES:
                if j >= len(k_) or "mixamorig:" + b not in d_.rig.pose.bones:
                    continue
                if j in off_:
                    if skipped is not None:
                        skipped.setdefault(f"{nm} {b}{' tip' if tip else ''}", []).append(f_)
                    continue
                pb_ = d_.rig.pose.bones["mixamorig:" + b]
                h = np.asarray(d_.rig.matrix_world @ (pb_.tail if tip else pb_.head))
                e = 100.0 * float(np.linalg.norm(h - k_[j]))
                key = f"{nm} {b}{' tip' if tip else ''}"
                if e > want.get(key, (0.0, None))[0]:
                    want[key] = (round(e, 3), int(t))
                n += 1
    return n


_RVJ = {}


def inset_also(kind, floor, only=None):
    """inset_skin on a floor that isn't the class's (the clone floor, a montage variant's, the door scene's Follow), if the
    cover config's "also" names the kind. Hidden dancers are skipped by inset_skin (their meshes are hidden)."""
    cfgp = ROOT / "config" / "m5_skin_cover.json"
    CF = json.loads(cfgp.read_text()) if cfgp.exists() else {}
    if kind not in CF.get("also", []):
        return {}
    return inset_skin([(n, list(d_.coll.all_objects), d_.rig) for n, d_ in floor.dancers.items() if only is None or n in only])


def inset_skin(who):
    """The wound guardrail (Lead 1's shirt): skin that a bend pushes through a garment is pushed in instead, all of it kept. At
    rest, each body vertex the garment covers (the cloth's outside within ray_m along the vertex's normal) is moved in along its
    normal by inset_mm, falling smoothly to 0 within falloff_m of the skin that is uncovered at rest (neck, hands, ankles: what an
    opening shows), so nothing opens and no silhouette at an opening moves. A Displace modifier before the armature, on a private
    copy of the body's mesh: constant in rest space, so it can't pop. who: [(name, objects, rig)]. Returns {name: {...}}."""
    from mathutils.bvhtree import BVHTree
    from mathutils.kdtree import KDTree
    cfgp = ROOT / "config" / "m5_skin_cover.json"
    CF = json.loads(cfgp.read_text()) if cfgp.exists() else {}
    if not (CF.get("enabled") or os.environ.get("M5_INSET")):
        return {}                # (off until accepted; M5_INSET=1 for the tests)
    FALL, RAY = CF["falloff_m"], CF["ray_m"]
    out = {}
    for name, objs, rig in who:
        ms = [o for o in objs if o.type == "MESH" and not o.hide_render and len(o.data.polygons)]
        if not ms:
            continue
        body = max(ms, key=lambda o: len(o.data.vertices))
        gar = [o for o in ms if o is not body and ("suit" in o.name.lower() or "casual" in o.name.lower() or "shoe" in o.name.lower())]
        if not gar:
            continue
        masks = [m for o in [body] + gar for m in o.modifiers if m.type == "MASK" and m.show_viewport]
        for m in masks:
            m.show_viewport = False
        was, rig.data.pose_position = rig.data.pose_position, "REST"
        bpy.context.view_layer.update()
        dep = bpy.context.evaluated_depsgraph_get()

        def world(o):
            e = o.evaluated_get(dep)
            me = e.to_mesh()
            co = np.empty(len(me.vertices) * 3)
            me.vertices.foreach_get("co", co)
            nn = np.empty(len(me.vertices) * 3)
            me.vertices.foreach_get("normal", nn)
            mw = np.array(e.matrix_world)
            e.to_mesh_clear()
            n3 = nn.reshape(-1, 3) @ mw[:3, :3].T
            return co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3], n3 / np.maximum(np.linalg.norm(n3, axis=1), 1e-9)[:, None]
        B, N = world(body)
        # the faces the body shows (its Delete masks read from the groups)
        nv = len(body.data.vertices)
        hid = np.zeros(nv, bool)
        for md in body.modifiers:
            if md.type == "MASK" and md.show_render:
                g = body.vertex_groups.get(md.vertex_group)
                if g is None:
                    continue
                w = np.array([next((ge.weight for ge in v.groups if ge.group == g.index), 0.0) for v in body.data.vertices])
                hid |= (w > md.threshold) if md.invert_vertex_group else ~(w > md.threshold)
        shown = np.zeros(nv, bool)
        for pl in body.data.polygons:
            vs = list(pl.vertices)
            if not hid[vs].any():
                shown[vs] = True
        pts, tri, off = [], [], 0
        for o in gar:
            G, _ = world(o)
            o.data.calc_loop_triangles()
            T = np.array([lt.vertices for lt in o.data.loop_triangles], int)
            pts.append(G)
            tri.append(T + off)
            off += len(G)
        rig.data.pose_position = was
        for m in masks:
            m.show_viewport = True
        tree = BVHTree.FromPolygons([tuple(x) for x in np.concatenate(pts)], [tuple(int(v) for v in t) for t in np.concatenate(tri)], epsilon=0.0)
        cov = np.zeros(nv, bool)
        for i in np.nonzero(shown)[0]:
            h = tree.ray_cast(Vector(B[i] + N[i] * 0.0005), Vector(N[i]), RAY)
            cov[i] = h[0] is not None and Vector(N[i]).dot(h[1]) > 0.2
        unc = np.nonzero(shown & ~cov)[0]
        kd = KDTree(max(1, len(unc)))
        for i in unc:
            kd.insert(Vector(B[i]), int(i))
        kd.balance()
        w = np.zeros(nv)
        for i in np.nonzero(cov)[0]:
            d = kd.find(Vector(B[i]))[2] if len(unc) else 9.0
            u = min(1.0, max(0.0, d / FALL))
            w[i] = u * u * (3 - 2 * u)
        # (no push on skin weighted to the neck, head, hands and feet, fading over the weight: what the collar, cuffs and
        # trouser hems open on must not move)
        keep_ = {g.index for g in body.vertex_groups if any(k in g.name for k in ("Neck", "Head", "Hand", "Thumb", "Index", "Middle", "Ring", "Pinky", "Foot", "Toe"))}
        for i in np.nonzero(w > 0)[0]:
            bw = sum(ge.weight for ge in body.data.vertices[int(i)].groups if ge.group in keep_)
            w[i] *= max(0.0, 1.0 - bw / CF.get("keep_weight", 0.25))
        # smooth the weights over the surface so the edge of the push isn't a step
        nb = [set() for _ in range(nv)]
        for e in body.data.edges:
            a_, b_ = e.vertices
            nb[a_].add(b_)
            nb[b_].add(a_)
        for _ in range(3):
            w2 = w.copy()
            for i in np.nonzero(w > 0)[0]:
                ns = [x for x in nb[i]]
                if ns:
                    w2[i] = 0.5 * w[i] + 0.5 * float(np.mean([w[x] for x in ns]))
            w2[~cov] = 0.0
            w = w2
        body.data = body.data.copy()
        vg = body.vertex_groups.new(name="m5_inset")
        for i in np.nonzero(w > 0.001)[0]:
            vg.add([int(i)], float(w[i]), "REPLACE")
        md = body.modifiers.new("m5_inset", "DISPLACE")
        D_ = CF.get("inset_mm_for", {}).get(name, CF["inset_mm"]) / 1000.0        # (Lead 1 deeper: his patch is at the shoulder)
        md.direction, md.strength, md.mid_level, md.vertex_group = "NORMAL", -D_, 0.0, "m5_inset"
        idx = list(body.modifiers).index(md)
        body.modifiers.move(idx, 0)
        out[name] = {"covered_verts": int(cov.sum()), "pushed_full": int((w > 0.99).sum()), "mean_w": round(float(w[cov].mean()), 3) if cov.any() else 0.0}
    if out:
        bpy.context.view_layer.update()
    return out


def stage_tally(sid, C, rows, BR, fl):
    """S4.7d: the ballroom's camcorder's red light blinks twice in the beat (the cut list's undercurrent; decisions 120): dark for
    3 frames, twice, at a fixed place in the insert. Only the red light, not the LCD (the kit's 'tally' group holds both)."""
    f0 = rows[0][0]
    off = [(4, 6), (12, 14)]
    mats = [m for m in bpy.data.materials if m.name.endswith("tally_red") and m.use_nodes]
    lamp = next((o for o in bpy.data.objects if o.type == "LIGHT" and "tally_glow" in o.name), None)
    if lamp is not None:
        # (the prop's glow light sits 6 cm over the head's centre, so it made a second red spot on the body: brought to the tally
        # ball itself, 2 cm over it, for this insert only)
        tw = json.loads((ROOT / "config" / "m5_cameras.json").read_text())["edit_inserts"][sid]["staging"]["tally_world"]
        lamp.parent = None
        lamp.matrix_world = Matrix.Translation(Vector(tw) + Vector((0.0, 0.0, 0.02)))
    base = [(m, float(m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value)) for m in mats]
    en = lamp.data.energy if lamp is not None else None
    for (f, t, M, fr) in rows:
        on = not any(a_ <= f - f0 <= b_ for a_, b_ in off)
        for m, v in base:
            sk = m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
            sk.default_value = v if on else 0.0
            sk.keyframe_insert("default_value", frame=f)
        if lamp is not None:
            lamp.data.energy = en if on else 0.0
            lamp.data.keyframe_insert("energy", frame=f)
    return {"off_frames": [[f0 + a_, f0 + b_] for a_, b_ in off], "materials": [m.name for m in mats], "lamp": lamp.name if lamp else None}


def stage_notebook_man(sid, C, rows, BR, fl):
    """S7.2a: a man at the corner table writing in a notebook, out of focus (decisions 120, 121): fig 0 (figures.blend) in its
    seated pose at the plan's chair, his head bowed, a pencil in his right hand moving 1-2 cm at about 2 Hz, an open notebook of
    plain pale pages. Nothing on it can be read. The rig is unchanged; the figure is a posed local copy."""
    import dance_body as DB
    ST_ = json.loads((ROOT / "config" / "m5_cameras.json").read_text())["edit_inserts"][sid]["staging"]
    seat = BR.SEATS[("W", 0, 1)]
    loc, tbl = Vector(seat[0]), Vector((*seat[2], 0.0))
    nm = "fig_00_seated_play"
    lib = BR.K.load_people([nm])
    src = lib[nm]
    sc = bpy.context.scene
    coll = bpy.data.collections.new("m5a_notebook_man")
    sc.collection.children.link(coll)
    c_, rig = DB.local_copy(src, "m5a_notebook_man_0", coll)
    src_rig = next(o for o in src.objects if o.type == "ARMATURE")
    act = src_rig.animation_data.action if src_rig.animation_data else None
    if act is not None:
        rig.animation_data_create()
        rig.animation_data.action = act
        sc.frame_set(sc.frame_current)
        bpy.context.view_layer.update()
        basis = {pb.name: pb.matrix_basis.copy() for pb in rig.pose.bones}
        rig.animation_data.action = None
        for pb in rig.pose.bones:
            pb.matrix_basis = basis[pb.name]
    rz = BR.K.facing(tuple(loc), tuple(tbl[:2])) + math.pi
    rig.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(rz, 4, "Z")
    bpy.context.view_layer.update()
    fwd = Vector((tbl.x - loc.x, tbl.y - loc.y, 0.0)).normalized()
    hd = rig.pose.bones["mixamorig:Head"]
    top0 = rig.matrix_world @ hd.tail
    sign = None
    for sgn in (1.0, -1.0):
        for bn, share in (("mixamorig:Neck", 0.4), ("mixamorig:Head", 0.6)):
            pb = rig.pose.bones[bn]
            pb.rotation_mode = "QUATERNION"
            pb.matrix_basis = basis_of(pb) @ Matrix.Rotation(math.radians(sgn * 25.0 * share), 4, "X")
        bpy.context.view_layer.update()
        moved = (rig.matrix_world @ rig.pose.bones["mixamorig:Head"].tail) - top0
        if moved.dot(fwd) > 0 and moved.z < 0.001:
            sign = sgn
            break
        for bn in ("mixamorig:Neck", "mixamorig:Head"):
            pb = rig.pose.bones[bn]
            pb.matrix_basis = BASIS0[pb.as_pointer()]
    BASIS0.clear()
    # seated at the plan's hip height (0.45 m over the perimeter step, z 0.18): the library's seated pose roots him at the floor of its own chair
    hips = rig.matrix_world @ rig.pose.bones["mixamorig:Hips"].head
    dz = (0.18 + 0.45) - hips.z
    rig.matrix_world = Matrix.Translation((0, 0, dz)) @ rig.matrix_world
    bpy.context.view_layer.update()
    nb0 = Vector((-8.70, -8.14, 0.955))
    side = Vector((-fwd.y, fwd.x, 0.0))          # his left
    for nm_, sg, tgt in (("Left", 1.0, nb0 + side * 0.06 + Vector((0, 0, 0.03))), ("Right", -1.0, nb0 - side * 0.07 - fwd * 0.02 + Vector((0, 0, 0.045)))):
        fa = rig.pose.bones[f"mixamorig:{nm_}ForeArm"]
        sh = rig.matrix_world @ rig.pose.bones[f"mixamorig:{nm_}Arm"].head
        e = bpy.data.objects.new(f"m5a_nb_{nm_}_ik", None)
        e.location = tgt - fwd * 0.0
        pole = bpy.data.objects.new(f"m5a_nb_{nm_}_pole", None)
        pole.location = sh + side * (0.35 * sg) - fwd * 0.25 - Vector((0, 0, 0.35))
        for o_ in (e, pole):
            sc.collection.objects.link(o_)
        ik = fa.constraints.new("IK")
        ik.target, ik.pole_target, ik.pole_angle, ik.chain_count = e, pole, math.radians(-90.0), 2
    bpy.context.view_layer.update()

    def box(name, size, rgb, loc_, rot=0.0):
        me = bpy.data.meshes.new(name)
        import bmesh
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(name, me)
        o.scale = size
        o.location = loc_
        o.rotation_euler = (0, 0, rot)
        mt = bpy.data.materials.new(name)
        mt.use_nodes = True
        bs = mt.node_tree.nodes["Principled BSDF"]
        bs.inputs["Base Color"].default_value = (*rgb, 1.0)
        bs.inputs["Roughness"].default_value = 0.85
        me.materials.append(mt)
        sc.collection.objects.link(o)
        return o
    nb = Vector((-8.70, -8.14, 0.955))
    yaw = math.atan2(fwd.y, fwd.x) - math.pi / 2
    box("m5a_notebook", (0.21, 0.15, 0.012), (0.83, 0.81, 0.75), tuple(nb), yaw)
    box("m5a_notebook_gutter", (0.006, 0.146, 0.013), (0.55, 0.53, 0.48), tuple(nb + Vector((0, 0, 0.001))), yaw)
    pen = box("m5a_pencil", (0.006, 0.006, 0.14), (0.20, 0.18, 0.16), tuple(nb + Vector((0.05, 0.02, 0.06))))
    pen.rotation_euler = (0.6, 0.3, yaw)
    for (f, t, M, fr_) in rows:
        k = math.sin(2 * math.pi * 2.0 * (t - rows[0][1]) / 30.0)
        pen.location = nb + Vector((0.05 + 0.008 * k, 0.02 + 0.008 * k, 0.06))
        pen.keyframe_insert("location", frame=int(round(t)))
    # a small warm practical on his table, dim (decisions 123): a brass-footed lamp with a paper shade, a light inside it, no exposure change
    LP = AN.get("props", {}).get("S7.2a", {}).get("lamp")
    if LP:
        lx, ly, lz = LP["pos"]
        foot = box("m5a_lamp_foot", (0.06, 0.06, 0.010), (0.20, 0.15, 0.08), (lx, ly, lz + 0.005))
        stem = box("m5a_lamp_stem", (0.012, 0.012, LP["stem"]), (0.22, 0.17, 0.09), (lx, ly, lz + 0.01 + LP["stem"] / 2))
        me = bpy.data.meshes.new("m5a_lamp_shade")
        import bmesh as _bm
        bm = _bm.new()
        _bm.ops.create_cone(bm, cap_ends=False, segments=20, radius1=0.075, radius2=0.05, depth=0.10)
        bm.to_mesh(me)
        bm.free()
        sh_ = bpy.data.objects.new("m5a_lamp_shade", me)
        sh_.location = (lx, ly, lz + LP["stem"] + 0.045)
        mt_ = bpy.data.materials.new("m5a_lamp_shade")
        mt_.use_nodes = True
        bsdf = mt_.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value = (0.0, 0.0, 0.0, 1.0)     # emission only: the bulb inside must not blow the shade out
        bsdf.inputs["Specular IOR Level"].default_value = 0.0
        bsdf.inputs["Emission Color"].default_value = (*LP["rgb"], 1.0)
        bsdf.inputs["Emission Strength"].default_value = LP["shade_emit"]
        me.materials.append(mt_)
        sc.collection.objects.link(sh_)
        sh_.visible_shadow = False     # paper: lets the light through to him
        ld_ = bpy.data.lights.new("m5a_lamp", "POINT")
        ld_.energy, ld_.color, ld_.shadow_soft_size = LP["w"], tuple(LP["rgb"]), 0.03
        lo_ = bpy.data.objects.new("m5a_lamp", ld_)
        lo_.location = (lx, ly, lz + LP["stem"] + 0.03)
        sc.collection.objects.link(lo_)
    bpy.context.view_layer.update()
    ends = {n_: [round(float(v), 3) for v in (rig.matrix_world @ rig.pose.bones[f"mixamorig:{n_}"].head)] for n_ in ("Head", "Hips", "LeftHand", "RightHand")}
    return {"joints": ends, "hip_shift_m": round(float(dz), 3), "figure": nm, "chair": [round(v, 2) for v in loc], "head_bow_sign": sign, "note": "the plan's staging names fig 0 of figures_m5_crowd.blend; fig 0 is in figures.blend"}


def stage_notes(sid, C, rows, BR, fl):
    """S11.8a: folded notes spill from Lead 1's right trouser pocket (decisions 120, 121): 7 plain folded notes, 37 x 52 x 4 mm, off-white, blank.
    Two stay in the pocket; five leave it one by one at 7050, 7053, 7056, 7059, 7062 and fall under gravity, 0.2 m/s outward. The pocket's
    world place per frame is the plan's staging.json."""
    S = json.loads((ROOT / "renders/m5/cameras/S11.8a/staging.json").read_text())
    pk = {x["frame"]: Vector(x["pocket"]) for x in S["frames"]}
    J = np.load(ROOT / "renders/m3/dance/final/joints.npz")
    jf = [int(x) for x in J["frames"]]
    sc = bpy.context.scene
    rows_f = [r[0] for r in rows]

    def outward(f):
        hip = Vector(J["kp_lead1"][jf.index(f)][8].tolist())
        v = pk[f] - hip
        v.z = 0.0
        return v.normalized()
    mt = bpy.data.materials.new("m5a_note")
    mt.use_nodes = True
    bs = mt.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.86, 0.84, 0.78, 1.0)
    bs.inputs["Roughness"].default_value = 0.9
    import bmesh
    release = {0: 7050, 1: 7053, 2: 7056, 3: 7059, 4: 7062}
    out = []
    last = max(pk)
    for k in range(7):
        me = bpy.data.meshes.new(f"m5a_note_{k}")
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(mt)
        o = bpy.data.objects.new(f"m5a_note_{k}", me)
        o.scale = (0.037, 0.004, 0.052)
        o.rotation_mode = "XYZ"
        sc.collection.objects.link(o)
        for f in rows_f:
            P = pk[f] if f in pk else pk[last]
            off = Vector((0.0, 0.0, 0.0))
            rf = release.get(k)
            if rf is None or f < rf:
                o.location = P + Vector((0.0, 0.0, 0.02)) + Vector(((k - 3) * 0.006, 0.0, 0.0))
                o.rotation_euler = (0.1 * (k - 3), 0.0, 0.15 * (k - 3))
                o.hide_render = False
            else:
                tt = (f - rf) / 30.0
                Pr = pk[rf] if rf in pk else P
                o.location = Pr + outward(rf) * (0.2 * tt) + Vector((0.0, 0.0, 0.02 - 0.5 * 9.8 * tt * tt)) + Vector(((k - 3) * 0.006, 0.0, 0.0))
                o.rotation_euler = (0.1 * (k - 3) + 4.0 * tt, 0.5 * tt, 0.15 * (k - 3))
                o.hide_render = (0.5 * 9.8 * tt * tt) > 0.6
            for path in ("location", "rotation_euler", "hide_render"):
                o.keyframe_insert(path, frame=f)
        out.append({"note": k, "release": release.get(k)})
    return {"notes": len(out), "release": release, "pocket_from": "renders/m5/cameras/S11.8a/staging.json"}


STAGED_INSERTS = {"S4.7d": stage_tally, "S7.2a": stage_notebook_man, "S11.8a": stage_notes}


def stage_props(sid, PR, rows, BR, fl):
    """The picture's own staged props (config props), keyed on the scene's clock, with the hall's own setters:
    - exit_flicker (S6.7, "the exit sign, flickering"): the EXIT sign's level keyed every frame, full but for short dips
      (config/seeds.json m5_animatic, sub-stream [seed, sub]);
    - banner (S7.1, "a 'Sponsored' banner unrolls across the slot"): the hall's roller banner unrolled 0..1 between two song
      frames, eased, its word in plain type near the hem riding down with the weight (the hall's cloth is blank, for the
      film's crisp overlay label: the animatic's stand-in for it);
    - underlight (S7.6, "her face, lit blue from below"): a small blue light under her chin on her camera side, moved with
      her head every frame. Returns (record, the underlight's per-frame mover or None)."""
    out, mover = {}, None
    ts = [r[1] for r in rows]
    t0_, t1_ = int(math.floor(min(ts))) - 1, int(math.ceil(max(ts))) + 1
    E = PR.get("exit_flicker")
    if E:
        seed = json.loads((ROOT / "config" / "seeds.json").read_text())["m5_animatic"]
        rng = np.random.default_rng([seed, int(E["sub"])])
        lv, run_ = [], 0
        for f in range(t0_, t1_ + 1):
            if run_ > 0:
                run_ -= 1
                u = lv[-1]
            elif rng.random() < E["p_dip"]:
                run_ = int(rng.integers(E["dip_frames"][0], E["dip_frames"][1] + 1)) - 1
                u = float(rng.uniform(E["low"][0], E["low"][1]))
            else:
                u = 1.0
            lv.append(u)
            BR.set_exit(u, frame=f)
        out["exit_flicker"] = {"frames": [t0_, t1_], "dipped_frames": int(sum(1 for x in lv if x < 1.0)),
                               "lowest": round(min(lv), 3), "seed": [seed, int(E["sub"])]}
    Bn = PR.get("banner")
    if Bn:
        fa, fb = Bn["frames"]
        bp = BR.PROPS["banner"]
        txt = None
        if Bn.get("text"):
            cu = bpy.data.curves.new("m5a_banner_text", "FONT")
            cu.body = Bn["text"]
            cu.align_x = "CENTER"
            cu.size = Bn["text_h_m"]
            txt = bpy.data.objects.new("m5a_banner_text", cu)
            txt.rotation_euler = (math.pi / 2, 0.0, 0.0)          # (standing in x-z, read from -Y as the cloth faces)
            mt = bpy.data.materials.new("m5a_banner_ink")
            mt.use_nodes = True
            bs = mt.node_tree.nodes.get("Principled BSDF")
            if bs is not None:
                bs.inputs["Base Color"].default_value = tuple(Bn.get("ink", [0.05, 0.05, 0.06])) + (1.0,)
                bs.inputs["Roughness"].default_value = 0.8
            cu.materials.append(mt)
            bpy.context.scene.collection.objects.link(txt)
        for f in range(t0_, t1_ + 1):
            u = min(1.0, max(0.0, (f - fa) / max(1, fb - fa)))
            u = u * u * (3 - 2 * u) * Bn.get("to", 1.0)
            BR.set_banner(u, frame=f)
            if txt is not None:
                drop = bp["drop"] * u
                txt.location = (bp["pos"][0], bp["pos"][1] - 0.075, bp["pos"][2] - 0.05 - drop + Bn["text_above_hem_m"])
                txt.keyframe_insert("location", frame=f)
                txt.hide_render = drop < Bn["text_above_hem_m"] + Bn["text_h_m"] + 0.1
                txt.keyframe_insert("hide_render", frame=f)
        out["banner"] = {"frames": [fa, fb], "to": Bn.get("to", 1.0), "text": Bn.get("text"), "drop_m": bp["drop"]}
        # (the cloth's faint emission, unregistered, stayed lit through the blackout: put in the hall's group so the light
        # states dim it, and set for the state now; in the cut lights a lit panel over a dark floor)
        mult = BR.CFG["states"][BR.STATE["state"]].get("hall", 1.0)
        dim = 0
        for m_ in bpy.data.materials:
            if m_.name.endswith("banner_cloth") and m_.use_nodes:
                bs_ = m_.node_tree.nodes.get("Principled BSDF")
                sk_ = bs_.inputs["Emission Strength"] if bs_ is not None else None
                if sk_ is not None and not any(e_[0] == sk_ for e_ in BR.K.REG["emit"]):
                    base = float(sk_.default_value)               # (the kit's faint cloth emission, 0.05: not registered itself)
                    BR.K.REG["emit"].append((sk_, "hall", base))
                    sk_.default_value = base * mult
                    dim += 1
        out["banner"]["emission_grouped_to_hall"] = {"sockets": dim, "state": BR.STATE["state"], "hall": mult}
    LM = PR.get("light_mult")
    if LM:
        # (S6.9a, decisions 110: the back room lit so the tapes read through the door's gap)
        hit = {}
        for o in bpy.data.objects:
            if o.type == "LIGHT" and o.library is None:
                for k, m in LM.items():
                    if k in o.name:
                        o.data.energy *= m
                        hit[o.name] = round(o.data.energy, 2)
        out["light_mult"] = {"mult": LM, "lights": hit}
    for i, AL in enumerate(PR.get("add_area", [])):
        ld = bpy.data.lights.new(f"m5a_area_{i}", "AREA")
        ld.energy, ld.size = AL["w"], AL["size_m"]
        ld.color = tuple(AL.get("rgb", (1.0, 1.0, 1.0)))
        lo = bpy.data.objects.new(f"m5a_area_{i}", ld)
        lo.location = Vector(AL["loc"])
        lo.rotation_euler = (Vector(AL["target"]) - Vector(AL["loc"])).to_track_quat("-Z", "Y").to_euler()
        bpy.context.scene.collection.objects.link(lo)
        out.setdefault("add_area", []).append(AL)
    U = PR.get("underlight")
    if U:
        rig = fl.dancers[U["who"]].rig
        ld = bpy.data.lights.new("m5a_underlight", "POINT")
        ld.energy = U["w"]
        ld.color = tuple(U["rgb"])
        ld.shadow_soft_size = U.get("radius_m", 0.04)
        lo = bpy.data.objects.new("m5a_underlight", ld)
        bpy.context.scene.collection.objects.link(lo)

        class _Mover:
            def update(self, camo):
                pb_ = rig.pose.bones["mixamorig:Head"]
                hd = rig.matrix_world @ pb_.head
                # in front of her face (the head bone's +Z, as the hips' faces her partner), a little toward the camera:
                # a phone held low before her, not beside her shoulder (in her hair) as the camera's side alone put it
                fw = rig.matrix_world.to_3x3() @ (pb_.matrix.to_3x3() @ Vector((0, 0, 1)))
                tc = camo.matrix_world.translation - hd
                fw.z = tc.z = 0.0
                fw = fw.normalized() if fw.length > 1e-6 else Vector((0, -1, 0))
                tc = tc.normalized() if tc.length > 1e-6 else fw
                to = (fw * 0.8 + tc * 0.2).normalized()
                lo.location = hd + to * U["toward_camera_m"] + Vector((0, 0, -U["below_m"]))
        mover = _Mover()
        out["underlight"] = {k: U[k] for k in ("who", "w", "rgb", "below_m", "toward_camera_m")}
    return out, mover


def setup_box(BR):
    """Partner 4's box (round 32-33; renders/m3/dance/verse3/box.json, config/box_rig.json): a box keyed per frame to its
    centre and yaw from the reach on (held at its first pose before, its last after), and the table under it."""
    Bj = json.loads((ROOT / "renders" / "m3" / "dance" / "verse3" / "box.json").read_text())
    BXc = json.loads((PIN / "config" / "box_rig.json").read_text())
    w, d_, h = BXc["size_m"]["w"], BXc["size_m"]["d"], BXc["size_m"]["h"]
    import bmesh
    def cube(name, sx, sy, sz, rgba):
        me = bpy.data.meshes.new(name)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(name, me)
        o.scale = (sx, sy, sz)
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        bs = m.node_tree.nodes.get("Principled BSDF")
        if bs is not None:
            bs.inputs["Base Color"].default_value = rgba
            bs.inputs["Roughness"].default_value = 0.8
        me.materials.append(m)
        bpy.context.scene.collection.objects.link(o)
        return o
    box = cube("m5a_box", d_, w, h, (0.55, 0.42, 0.28, 1))       # (cardboard; its d axis along his facing: local x)
    for fr in Bj["frames"]:
        box.location = fr["centre"]
        box.rotation_euler = (0, 0, math.radians(fr["yaw_deg"]))
        box.keyframe_insert("location", frame=fr["frame"])
        box.keyframe_insert("rotation_euler", frame=fr["frame"])
    T = Bj["table"]
    tz = T["top_z"]
    ne = T["near_edge_centre"]
    fa = math.radians(T["facing_deg"])
    cx = ne[0] + math.cos(fa) * T["depth_m"] / 2
    cy = ne[1] + math.sin(fa) * T["depth_m"] / 2
    tab = cube("m5a_box_table", T["depth_m"], T["width_m"], 0.04, (0.3, 0.2, 0.14, 1))
    tab.location = (cx, cy, tz - 0.02)
    tab.rotation_euler = (0, 0, fa)
    legs = cube("m5a_box_table_legs", T["depth_m"] * 0.8, T["width_m"] * 0.8, tz - 0.04, (0.2, 0.14, 0.1, 1))
    legs.location = (cx, cy, (tz - 0.04) / 2)
    legs.rotation_euler = (0, 0, fa)
    return {"frames": [Bj["frames"][0]["frame"], Bj["frames"][-1]["frame"]], "size_m": [w, d_, h], "table_top_z": tz}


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


def _end_replay(fl, name):
    """(step 18) a clone floor's recorded poses written to its rigs instead of its solve: END_REPLAY/<name>/rec18.pkl (s18/clone18.py's
    record, or a pass on it), checked as the class's replay is: frames, dancers, keyed bones, figures, then the rigs as built against the
    record's own matrices at its check frames (over 1e-4 stops). Never a solve."""
    import pickle
    pth = Path(os.environ["END_REPLAY"]) / name / "rec18.pkl"
    if not pth.exists():
        raise SystemExit(f"END_REPLAY: {pth} is missing")
    Z = pickle.load(open(pth, "rb"))
    if [int(x) for x in Z["frames"]] != [int(x) for x in fl.frames]:
        raise SystemExit(f"END_REPLAY {name}: frames {Z['frames'][0]}-{Z['frames'][-1]} against {fl.frames[0]}-{fl.frames[-1]}")
    if sorted(Z["dancers"]) != sorted(fl.dancers):
        raise SystemExit(f"END_REPLAY {name}: dancers {sorted(Z['dancers'])} against {sorted(fl.dancers)}")
    for nm, d in fl.dancers.items():
        e = Z["dancers"][nm]
        if list(e["bones"]) != list(d.rec.bones) or list(e["loc"]) != list(d.rec.loc):
            raise SystemExit(f"END_REPLAY {name}: {nm}'s keyed bones differ")
        if e["person"] != d.track.person:
            raise SystemExit(f"END_REPLAY {name}: {nm} is fig {d.track.person} here, {e['person']} in the replay")
        q = np.asarray(e["q"], float)
        l_ = np.asarray(e["l"], float)
        d.rec.q = {b: [tuple(q[i, j]) for i in range(q.shape[0])] for j, b in enumerate(e["bones"])}
        d.rec.l = {b: [tuple(l_[i, j]) for i in range(l_.shape[0])] for j, b in enumerate(e["loc"])}
        for b, (mode, m) in e["static"].items():
            pb = d.rig.pose.bones[b]
            pb.rotation_mode = mode
            pb.matrix_basis = Matrix(m)
        d.rec.write(fl.frames)
    fl.kp = {n: np.asarray(v, np.float32) for n, v in Z["kp"].items()}
    sc = bpy.context.scene
    f_was = sc.frame_current
    worst = 0.0
    for f, per in Z.get("check", {}).items():
        sc.frame_set(int(f))
        for nm, bm in per.items():
            rig = fl.dancers[nm].rig
            for b, m in bm.items():
                M = rig.pose.bones[b].matrix
                worst = max(worst, max(abs(M[r][c] - m[r][c]) for r in range(4) for c in range(4)))
    sc.frame_set(f_was)
    print(f"END_REPLAY {name} from {pth}: {len(fl.frames)} frames, {len(fl.dancers)} dancers; rig against the record at "
          f"{sorted(int(f) for f in Z.get('check', {}))}: max {worst:.7f}", flush=True)
    if worst > 1e-4:
        raise SystemExit(f"END_REPLAY {name}: the rig as built is {worst} off the record's")
    return {"file": str(pth), "check_max_abs": round(worst, 7), "made": Z.get("made"), "code": Z.get("code"), "pass": Z.get("pass18")}


_FUSE18 = json.loads(Path(os.environ["FUSE18"]).read_text()) if os.environ.get("FUSE18") else {}


def _fuse18_m(sid, f):
    """(step 18 part C) the merged skin's amount at song frame f: FUSE18's keys for the shot, a smootherstep between them, held outside"""
    J = _FUSE18.get(sid)
    if not J:
        return 0.0
    k = J["m"]
    if f <= k[0][0]:
        return float(k[0][1])
    if f >= k[-1][0]:
        return float(k[-1][1])
    for (a, ma), (b, mb) in zip(k, k[1:]):
        if a <= f <= b:
            u = (f - a) / max(1, b - a)
            u = u * u * u * (u * (6 * u - 15) + 10)
            return float(ma + (mb - ma) * u)
    return 0.0


def _key18(keys, f):
    """(v4) a value keyed by song frame, a smootherstep between keys, held outside"""
    if f <= keys[0][0]:
        return float(keys[0][1])
    if f >= keys[-1][0]:
        return float(keys[-1][1])
    for (a, ma), (b, mb) in zip(keys, keys[1:]):
        if a <= f <= b:
            u = (f - a) / max(1, b - a)
            u = u * u * u * (u * (6 * u - 15) + 10)
            return float(ma + (mb - ma) * u)
    return float(keys[-1][1])


def _c18le(c, f):
    """(v5) the CAM18 lens and exposure offset at song frame f (None where the camera has none)"""
    if not c:
        return (None, None)
    ln = round(_key18(c["lens_keys"], f), 4) if c.get("lens_keys") else None
    ev = c.get("exposure")
    ev = None if ev is None else round(_key18(ev, f) if isinstance(ev, list) else float(ev), 4)
    return (ln, ev)


def _fuse18_body(coll, side):
    """the dancer's mesh with the most vertices on that hand (weight over 0.5): the body, not a sleeve"""
    best = None
    for o in coll.all_objects:
        if o.type != "MESH" or o.hide_render:
            continue
        gi = {vg.index for vg in o.vertex_groups if vg.name.startswith(f"mixamorig:{side}Hand")}
        if not gi:
            continue
        n = sum(1 for v in o.data.vertices if any(g.group in gi and g.weight > 0.5 for g in v.groups))
        if best is None or n > best[0]:
            best = (n, o)
    return best


def _fuse18_setup(sid, fl, log, STG):
    J = _FUSE18.get(sid)
    if not J:
        return None
    H = STG.ST["hands"]
    flo = VARIANT_FL if (J.get("floor") == "variant" and VARIANT_FL is not None) else fl
    ng = STG.fuse_group(STG.skin_material())
    if J.get("blur_iter"):
        for nd in ng.nodes:
            if nd.bl_idname == "GeometryNodeBlurAttribute":
                nd.inputs["Iterations"].default_value = int(J["blur_iter"])
    coll = bpy.data.collections.new("m5a_fuse18")
    bpy.context.scene.collection.children.link(coll)
    made = []
    for lead, ls, fol, fs in J["pairs"]:
        A = _fuse18_body(flo.dancers[lead].coll, ls)
        B = _fuse18_body(flo.dancers[fol].coll, fs)
        me = bpy.data.meshes.new(f"fuse18_{lead}_{fol}")
        me.from_pydata([(0, 0, 0)], [], [])
        ob = bpy.data.objects.new(me.name, me)
        coll.objects.link(ob)
        md = ob.modifiers.new("fuse", "NODES")
        md.node_group = ng
        ids = {sk.name: sk.identifier for sk in ng.interface.items_tree if getattr(sk, "in_out", "") == "INPUT"}
        sock = (lambda key, md=md, ids=ids: getattr(md.properties.inputs, ids[key]))
        sock("Body A").value = A[1]
        sock("Body B").value = B[1]
        sock("Point").value = float(H["point_m"]) * float(J.get("point_scale", 1.0))
        sock("Voxel").value = float(H["voxel_m"])
        made.append({"ob": ob, "sock": sock, "rigs": (flo.dancers[lead].rig, ls, flo.dancers[fol].rig, fs), "bodies": [A[1].name, A[0], B[1].name, B[0]]})
    log["fuse18"] = {"pairs": J["pairs"], "m": J["m"], "floor": J.get("floor", "main"), "bodies": [m_["bodies"] for m_ in made],
                     "params": {k: H[k] for k in ("point_m", "voxel_m", "select_min", "select_max", "bridge_m")}, "point_scale": J.get("point_scale", 1.0), "blur_iter": J.get("blur_iter", 3)}
    print(f"FUSE18 {sid}: {log['fuse18']}", flush=True)
    return made


def _fuse18_set(made, sid, f, STG):
    if not made:
        return
    H = STG.ST["hands"]
    m = _fuse18_m(sid, f)
    for e in made:
        rl, ls, rf, fs = e["rigs"]
        c = [(r.matrix_world @ r.pose.bones[f"mixamorig:{s_}HandMiddle1"].head) for r, s_ in ((rl, ls), (rf, fs))]
        e["sock"]("Center").value = tuple((c[0] + c[1]) / 2)
        e["sock"]("Select").value = float(H["select_min"] + (H["select_max"] - H["select_min"]) * m) if m > 0 else 0.0
        e["sock"]("Bridge").value = float(H["bridge_m"] * m) if m > 0 else 0.0
        e["ob"].hide_render = m <= 0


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
    log["end_replay"] = {"main": _end_replay(fl, "final" if os.environ.get("CLONE_RIG", "").endswith("clone_rig_D.json") else "clones")}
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
    # solve D (the final chorus; CLONE_RIG=config/clone_rig_D.json): lane 1's lead in his own (cast) look, as round 31's
    # review renders have him; with a montage variant (--variant k): D's main couple hidden, lane k's slot left out, and
    # the variant's two couples solved beside (the Follow with lane k's lead in his own body, moved by montage.json's
    # offset; lane 1's lead with lane k's follow, moved as D's main couple), exactly as dance_clones.solve / render_D
    own = set()
    var = getattr(ARGS, "variant", None)
    vf = None
    rep_v = None
    skip_slots = set()
    if "montage" in CLc:
        own = {F["lead_name"]}
    if var is not None:
        MJ = json.loads((ROOT / "renders" / "m3" / "dance" / "montage.json").read_text())
        vinfo = MJ["variants"][f"k{var}"]
        for nm in (F["name"], F["lead_name"]):
            for o in fl.dancers[nm].coll.all_objects:
                o.hide_render = True
        skip_slots.add(f"lane{var}")
        DCL.VARIANT = str(var)
        vf = DCL.CloneFloor(cfg, b0, CLc["montage"]["b"][1] + 0.25)
        DCL.VARIANT = None
        log["end_replay"]["variant"] = _end_replay(vf, f"final_k{var}")
        # (the variant's own floor: the focus is on its Follow, not D's hidden main couple, which sits at D's lane 1)
        global VARIANT_FL
        VARIANT_FL = vf
        off = vinfo["her_offset_m"]
        for nm in (vinfo["lead"], F["name"]):
            vf.dancers[nm].rig.location = (off[0], off[1], 0.0)
        for nm in (vinfo["lane1_lead"], vinfo["lane1_follow"]):
            vf.dancers[nm].rig.location = (pl["main_moved_m"][0], pl["main_moved_m"][1], 0.0)
        Zv = np.load(ROOT / (CLc["solve_dir"] + f"_k{var}") / "joints_solved.npz")
        zv = [int(x) for x in Zv["frames"]]
        dv = {}
        for nm in vf.kp:
            if f"kp_{nm}" in Zv.files:
                both = [f for f in zv if vf.frames[0] <= f <= vf.frames[-1]]
                dv[nm] = round(float(np.abs(np.asarray([vf.kp[nm][f - vf.frames[0]] for f in both]) -
                                            Zv[f"kp_{nm}"][[zv.index(f) for f in both]]).max()), 6)
        rep_v = {"variant": var, "lead": vinfo["lead"], "vs_rig_solve_m": dv, "her_offset_m": off}
    st = {"info": {"floor": fl}, "S": {"couple": [F["name"]]}, "hidden": class_hidden + sorted(own)}
    done = STG.stage_clones(st, follow_face=AN["clones"]["follow_face"])
    M5C_ = json.loads((ROOT / "config" / "m5_cast.json").read_text())
    if own:
        M5o = dict(M5C_, dancers={k: v for k, v in M5C_["dancers"].items() if k in own})
        done += [f"{k} (own look)" for k in STG.stage_cast(fl, M5o)]
    if vf is not None:
        vown = {F["name"], vinfo["lead"], vinfo["lane1_lead"]}
        stv = {"info": {"floor": vf}, "S": {"couple": [F["name"]]}, "hidden": sorted(vown - {F["name"]})}
        done += [f"variant:{n}" for n in STG.stage_clones(stv, follow_face=AN["clones"]["follow_face"])]
        M5v = dict(M5C_, dancers={k: v for k, v in M5C_["dancers"].items() if k in vown})
        done += [f"variant:{k} (own look)" for k in STG.stage_cast(vf, M5v)]
    for nm in class_hidden:
        for o in fl.dancers[nm].coll.all_objects:
            o.hide_render = True
    # (skin through cloth, as the class's: the clone sources before they're instanced, solve D's own-look lead, a variant's floor)
    log["thumb_tuck"] = thumb_tuck(fl.dancers, "final") if os.environ.get("CLONE_RIG", "").endswith("clone_rig_D.json") else {}
    log["skin_inset"] = {"clones": inset_also("clones", fl)}
    log["hair_clear"] = hair_clear([(n, list(d_.coll.all_objects), d_.rig) for n, d_ in fl.dancers.items()])
    log["rings"] = rings([(n, list(d_.coll.all_objects), d_.rig, "lead" if n.startswith(("lead", "clone_lead")) else "follow3") for n, d_ in fl.dancers.items()
                          if n.startswith(("lead", "clone_lead")) or n == "follow3"], int(RING_F0))
    if vf is not None:
        log["skin_inset"]["variant"] = inset_also("variant", vf)
        log["hair_clear_variant"] = hair_clear([(n, list(d_.coll.all_objects), d_.rig) for n, d_ in vf.dancers.items()])
        log["rings_variant"] = rings([(n, list(d_.coll.all_objects), d_.rig, "lead" if n.startswith("lead") else "follow3") for n, d_ in vf.dancers.items()
                                      if n.startswith("lead") or n == "follow3"], int(RING_F0))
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
        if t["slot"] in skip_slots:
            continue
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
    _c18 = json.loads(Path(os.environ["CAM18"]).read_text()).get(sid) if os.environ.get("CAM18") else None
    if _c18 and ("loc" in _c18 or "path" in _c18):            # (step 18 part C: the clone crowd's instances by their floor distance from the candidate camera)
        _fr = [int(x) for x in Z["frames"]]
        _fi = _fr.index(int(_c18.get("frame", 7343))) if int(_c18.get("frame", 7343)) in _fr else len(_fr) - 1
        _locs = [_c18["loc"]] if "loc" in _c18 else [p_[1] for p_ in _c18["path"]]
        _tg = {t_["slot"]: t_ for t_ in DCL.targets(geo)}
        _near = []
        for o_ in list(sc.collection.objects):
            if not o_.name.startswith("m5a_inst_"):
                continue
            slot_, role_ = o_.name[len("m5a_inst_"):].rsplit("_", 1)
            k_ = Z[f"kp_clone_{role_}"][_fi]
            pel = o_.matrix_world @ Vector(((k_[8] + k_[11]) / 2).tolist())
            hd = o_.matrix_world @ Vector(k_[0].tolist())
            dmin = min(math.hypot(pel.x - l_[0], pel.y - l_[1]) for l_ in _locs)
            _near.append((round(dmin, 2), _tg[slot_][role_], [round(pel.x, 2), round(pel.y, 2)], [round(hd.x, 2), round(hd.y, 2), round(hd.z, 2)]))
        _near.sort()
        log["cam18_crowd"] = _near[:60]
        print("CAM18 crowd nearest", _near[:12], flush=True)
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
    if rep_v is not None:
        log["clones"]["variant"] = rep_v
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
    span = (("final" if W.get("clone_rig") else "clones") if W.get("kind") == "clones" else win_of_joints(rows))   # (solve D: final)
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
    f = int(round(rows[0][1]))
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
    mine_dir = PID_DIR
    waited = 0
    while True:
        try:
            out = subprocess.run(["nvidia-smi", "--query-compute-apps=pid,process_name", "--format=csv,noheader"],
                                 capture_output=True, text=True, timeout=20).stdout
            out2 = subprocess.run(["nvidia-smi"], capture_output=True, text=True, timeout=20).stdout
        except Exception:
            return waited
        mine = {int(p.stem) for d_ in (mine_dir, OUT / "logs" / "pids") if d_.exists() for p in d_.glob("*.pid")}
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


RING_F0 = 0


def do_shot(a):
    T0 = time.time()
    global ARGS
    ARGS = a
    sid = a.shot
    if not a.out:
        raise SystemExit("the end candidate writes only to --out")
    C = CAMS["shots"][sid]
    for k_, v_ in AN["spans"].items():
        if not k_.startswith("_") and v_.get("clone_rig") and C.get("frames") and v_["frames"][0] <= C["frames"][0] <= v_["frames"][1]:
            os.environ["CLONE_RIG"] = v_["clone_rig"]          # (dance_clones reads it on import: solve D for the final chorus)
    OV = AN.get("camera_override", {}).get(sid)
    if OV:
        ch = json.loads((ROOT / OV["from"]).read_text())[sid]["chosen"]
        C = dict(C, _override={"loc": ch["loc"], "target": ch["target"], "lens": ch["lens"]},
                 hidden=list(ch.get("class_hidden", [])), crowd_cleared_for_crew=list(ch.get("cleared", [])))
    _C18 = json.loads(Path(os.environ["CAM18"]).read_text()).get(sid) if os.environ.get("CAM18") else None
    if _C18 and not ("loc" in _C18 or "path" in _C18):
        _C18 = None   # (v5: exposure or lens keys alone keep the shot's camera)
    if _C18:            # (step 18 part C: a candidate camera; the hidden list is its own)
        C = dict(C, hidden=list(_C18.get("hide", [])), crowd_cleared_for_crew=[])
    PHc = (AN["placeholders"].get(sid) or {}).get("camera")
    if PHc:                 # (a paper shot's stand-in moved where the plan's can't see: config placeholders)
        C = dict(C, stand_in_camera=PHc)
    paper = C["status"] == "paper"
    rows, cam, (f0, f1) = time_map(sid, C)
    if _C18:
        def _mat(loc, tgt):
            loc, tgt = Vector(loc), Vector(tgt)
            q = (tgt - loc).to_track_quat("-Z", "Y")
            return np.array(Matrix.Translation(loc) @ q.to_matrix().to_4x4())
        if "path" in _C18:
            K_ = _C18["path"]
            def _at(f):
                if f <= K_[0][0]:
                    return _mat(K_[0][1], K_[0][2])
                if f >= K_[-1][0]:
                    return _mat(K_[-1][1], K_[-1][2])
                for a_, b_ in zip(K_, K_[1:]):
                    if a_[0] <= f <= b_[0]:
                        u = (f - a_[0]) / (b_[0] - a_[0])
                        return _mat([x + (y - x) * u for x, y in zip(a_[1], b_[1])], [x + (y - x) * u for x, y in zip(a_[2], b_[2])])
            rows = [(f, t, _at(f), fr) for (f, t, M, fr) in rows]
        else:
            _M = _mat(_C18["loc"], _C18["target"])
            rows = [(f, t, _M, fr) for (f, t, M, fr) in rows]
        cam = {"lens": float(_C18["lens"]), "sensor_width": 36.0, "npz": None}
        print(f"CAM18 {sid}: {'path' if 'path' in _C18 else 'static'} lens {_C18['lens']}, hidden {_C18.get('hide', [])}", flush=True)
    global RING_F0
    RING_F0 = int(rows[0][0])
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
    if CR and (win in CR["windows"]) != bool(REPLAY_WIN):
        raise SystemExit(f"class_replay: {sid}'s scene is in {win}, its song frames chose {REPLAY_WIN or 'the rig pin'}")
    sd = OUT / sid if a.variant is None else OUT / sid / f"variant_k{a.variant}"
    if a.out:                # (stills and tests: their own folder, the shot's own frames untouched)
        sd = ROOT / a.out / sid
        if sd.exists():
            raise SystemExit(f"{sd} exists: nothing is written over")
    (sd / "frames").mkdir(parents=True, exist_ok=True)
    log = {"shot": sid, "status": C["status"], "year": C["year"], "frames": [f0, f1], "window": win,
           "camera_override": dict(OV, **C["_override"]) if OV else None, "camera_reindexed": CAM_REINDEX.get(sid),
           "scene_time": [round(t_lo, 3), round(t_hi, 3)], "framing": C.get("framing")}
    # (what the camera was, for a later re-check against a new plan: the camera file's hash and the rig pin)
    import hashlib
    cp_ = CAM_ROOT / C["path"] if C.get("path") and not paper and not OV else None
    log["camera_file"] = ({"path": C.get("path"), "sha256_16": hashlib.sha256(cp_.read_bytes()).hexdigest()[:16],
                           "from": str(CAM_ROOT.relative_to(ROOT)) if CAM_ROOT != ROOT else "live"} if cp_ and cp_.exists() else None)
    log["rig_pin"] = CR["pin"]["commit"] if REPLAY_WIN else AN["rig_pin"]["commit"]
    if REPLAY_WIN:
        log["class_replay"] = {"window": REPLAY_WIN, "replay_dir": CR["replay_dir"], "pin": CR["pin"]["dir"], "thumb_tuck": "off"}
    pid_dir = PID_DIR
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
    year = AN.get("year_hall", {}).get(C["year"], C["year"])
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
    DL = AN.get("door_leaf")
    if DL and AN.get("scenes", {}).get(sid) == "door":
        ks = DL["keys"]
        for (f_, _t, _M, _fr) in rows:
            g_ = next((i for i in range(len(ks) - 1) if ks[i][0] <= f_ <= ks[i + 1][0]), None)
            if g_ is None:
                u_ = ks[0][1] if f_ < ks[0][0] else ks[-1][1]
            else:
                x_ = (f_ - ks[g_][0]) / (ks[g_ + 1][0] - ks[g_][0])
                u_ = ks[g_][1] + (ks[g_ + 1][1] - ks[g_][1]) * x_ * x_ * (3 - 2 * x_)
            BR.set_door(u_, frame=f_)
        log["door_leaf"] = {"keys": ks}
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
        # ending elsewhere settles the footwork differently (up to 18 cm off the accepted joints near a span's end); the
        # prelude (S1.1-S1.3) is its own span now (rig round 32), its first frame held before beat 0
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
        # (skin through cloth: decisions 119's follow-up, the wound guardrail)
        log["skin_inset"] = inset_skin([(n, list(d_.coll.all_objects), d_.rig) for n, d_ in fl.dancers.items()])
        log["hair_clear"] = hair_clear([(n, list(d_.coll.all_objects), d_.rig) for n, d_ in fl.dancers.items()])
        log["thumb_tuck"] = thumb_tuck(fl.dancers, "class")
        # (leads are whoever the plan has leading; the instructor and the featureless third dancer wear none)
        log["rings"] = rings([(n, list(d_.coll.all_objects), d_.rig, "lead" if n.startswith("lead") else "follow3") for n, d_ in fl.dancers.items()
                              if (n.startswith("lead") or n == "follow3") and n not in class_hidden and d_.track.role != "instructor"], int(RING_F0))
        # the class's solve against the accepted joints (renders/m3/dance/<span>/joints.npz) over the shot's frames
        jname = win if W["class"] is not None else "verse1"
        J = np.load(ROOT / "renders" / "m3" / "dance" / jname / "joints.npz")
        jf = [int(x) for x in J["frames"]]
        want = sorted({min(max(int(round(r[1])), info["frames"][0]), info["frames"][1]) for r in rows})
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
        if AN.get("scenes", {}).get(sid):
            log["scene"] = setup_scene(sid, AN["scenes"][sid], fl, info, BR, log)
        if W.get("box") or AN.get("box", {}).get("shots", {}).get(sid):
            log["box"] = setup_box(BR)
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
        want_g = W.get("crowd_groups", list(range(AN["crowd_groups"])))
        if len(pj) != len(want_g):
            raise SystemExit(f"{sid}: {len(pj)} pose groups for window {win}, want {len(want_g)}")
        vs_export = {}
        for jf in pj:
            meta = json.loads(jf.read_text())
            Zp = np.load(jf.with_suffix(".npz"))
            vs_export[jf.stem] = meta.get("vs_rig_export")
            for n, m in meta["dancers"].items():
                poses[n] = {"frames": np.asarray(Zp["frames"], int), "q": Zp[f"q_{n}"], "l": Zp[f"l_{n}"], "s": Zp[f"s_{n}"],
                            "kp": Zp[f"kp_{n}"] if f"kp_{n}" in Zp.files else None, **m}
        log["poses_vs_rig_export"] = vs_export
        hold = W.get("crowd_hold_frame")
        if hold is not None:
            # (the prelude's crowd: its beat-8 frame held before it, as the rig's export holds it over S1.1)
            t_lo, t_hi = max(t_lo, float(hold)), max(t_hi, float(hold))
            log["crowd_hold_frame"] = hold
        if poses:
            pf = poses[next(iter(poses))]["frames"]
            fr_lo, fr_hi = max(int(math.floor(t_lo)), int(pf[0])), min(int(math.ceil(t_hi)), int(pf[-1]))
        else:
            fr_lo, fr_hi = int(math.floor(t_lo)), int(math.ceil(t_hi))
        fi = np.arange(fr_lo, fr_hi + 1)
        rows_all = CC["dancers"]
        # (the door scene's leaving couple and the dancer by the rack: round 37/38's own export on the scene's clock, as the rig
        # solved them (scratch/m5_leavers), dressed as the cast has the couple and figure 19 for her; decisions 113, 117)
        lv = set()
        if AN.get("scenes", {}).get(sid) == "door" and AN.get("leavers") and sid in AN["leavers"]["shots"]:
            lj = json.loads((OUT / "poses" / "door_leavers.json").read_text())
            Zl = np.load(OUT / "poses" / "door_leavers.npz")
            if any(v != 0.0 for v in lj["vs_rig_export"].values()):
                raise SystemExit(f"{sid}: the leavers are off the rig's export: {lj['vs_rig_export']}")
            for n, m_ in lj["dancers"].items():
                poses[n] = {"frames": np.asarray(Zl["frames"], int), "q": Zl[f"q_{n}"], "l": Zl[f"l_{n}"], "s": Zl[f"s_{n}"],
                            "kp": Zl[f"kp_{n}"], **m_}
                lv.add(n)
            rows_all = dict(rows_all, rackside=AN["leavers"]["rackside"])
            log["leavers"] = {"placed": sorted(lv), "vs_rig_export_m": lj["vs_rig_export"], "from": "round 38 (a28815b)"}
        # (on the floor only between the rig's start and leave beats: people.json, the solve record)
        PJ = json.loads((ROOT / "renders" / "m5" / "crowd_solved" / "people.json").read_text())
        G_ = DS.Grid(swing=DS.default_cfg()["swing"])
        def alive(n):
            r_ = PJ.get(n)
            if r_ is None:
                return True
            # (a start beat inside the prelude's count-in is the couple's first count: it stands at its start pose before
            # it, in the rig's export; a later one is an arrival)
            arr = r_["start_beat"] >= AN["spans"]["verse1"]["beats"][0] and round(G_.time(r_["start_beat"]) * FPS) > fr_lo
            return not arr and round(G_.time(r_["leave_beat"]) * FPS) > fr_hi
        present = [n for n in sorted(rows_all) if n in poses and poses[n]["frames"][0] <= fr_lo and poses[n]["frames"][-1] >= fr_hi
                   and (alive(n) or n in lv)]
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
        # (a crowd lead's ring only where its face would be crowd_min_px or more in some frame)
        RC_ = rings_cfg()
        ringed, small = [], []
        for name, d_ in dd.items():
            if RC_ is None or not name.startswith("lead") or poses[name]["kp"] is None:
                continue
            fp_ = cam["lens"] / cam["sensor_width"] * size[0]
            best = 0.0
            kk_ = np.clip(np.searchsorted(poses[name]["frames"], [int(round(r[1])) for r in rows_r]), 0, len(poses[name]["frames"]) - 1)
            for (f_, t_, M_, _), k_ in zip(rows_r, kk_):
                q_ = (np.asarray(poses[name]["kp"][k_][7], float) - np.asarray(M_)[:3, 3]) @ np.asarray(M_)[:3, :3]
                if q_[2] < -0.2 and abs(fp_ * q_[0] / -q_[2]) < size[0] * 0.6 and abs(fp_ * q_[1] / -q_[2]) < size[1] * 0.6:
                    best = max(best, RC_["signet"]["face_mm"][0] * 0.001 * fp_ / -q_[2])
            (ringed if best >= RC_["crowd_min_px"] else small).append((name, round(best, 1)))
        if ringed:
            log["rings_crowd"] = rings([(n, [o for o in dd[n]["coll"].all_objects if o.type == "MESH"], dd[n]["rig"], "lead") for n, _ in ringed], int(RING_F0))
        log["rings_crowd_px"] = {"on": dict(ringed), "left_out": dict(small)}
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
    focus_bone = "mixamorig:Head"
    fixed_focus = float(rule.split(":", 1)[1]) if rule.startswith("fixed:") else None
    if ":" in rule and fixed_focus is None:
        rule, bn_ = rule.split(":", 1)
        focus_bone = f"mixamorig:{bn_}"
    elif fixed_focus is not None:
        rule = "fixed"
    if rule in ("follow", "lead"):
        nm = mc[0] if rule == "follow" else mc[1]
        if SCENE_FL is not None and nm in SCENE_FL.dancers:
            focus_rig = SCENE_FL.dancers[nm].rig          # (the door scene's Follow is hers in these shots)
        elif VARIANT_FL is not None and nm in VARIANT_FL.dancers:
            focus_rig = VARIANT_FL.dancers[nm].rig        # (a montage variant's Follow)
        elif nm in fl.dancers and nm not in class_hidden:
            focus_rig = fl.dancers[nm].rig
    aim = None
    if focus_rig is None:
        tg = (C.get("camera") or {}).get("target") or (C.get("stand_in_camera") or {}).get("target")
        aim = Vector(tg) if tg else None
    log["focus"] = {"rule": rule, "fixed_m": fixed_focus, "rig": focus_rig.name if focus_rig else None, "aim": list(aim) if aim else None}
    # ---- the slot line, in the scene (decisions 101)
    if sid in AN.get("slot_line", {}).get("shots", {}):
        log["slot_line"] = slot_line(sid, C, W, rows, cam, BR)
    # ---- the picture's own staged props (config props)
    UL = None
    PR_ = dict(AN.get("props", {}).get(sid) or {})
    BD = AN.get("banner_down")
    if BD and not PR_.get("banner") and rows[0][0] >= BD["from_frame"]:
        # (decisions 110, A24: the banner stays down from S7.1 to the end: fully unrolled before the shot's first frame)
        t_first = int(math.floor(min(r[1] for r in rows)))
        PR_["banner"] = dict(BD["banner"], frames=[t_first - 3, t_first - 2])
    if PR_:
        log["props_staged"], UL = stage_props(sid, PR_, rows, BR, fl)
    # ---- the over-inserts' own staging (decisions 121; the plan's edit_inserts.<shot>.staging)
    if sid in STAGED_INSERTS:
        log["insert_staging"] = STAGED_INSERTS[sid](sid, C, rows, BR, fl)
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
    elif "," in a.frames:
        pick = {int(v) for v in a.frames.split(",")}
        todo = [r for r in rows if r[0] in pick]
        if len(todo) != len(pick):
            raise SystemExit(f"{sid}: not in the shot: {sorted(pick - {r[0] for r in todo})}")
    elif a.frames:
        x0, x1 = (int(v) for v in a.frames.split("-"))
        todo = [r for r in rows if x0 <= r[0] <= x1]
    log["texture_bleed"] = texture_bleed()
    log["gpu_wait_s"] = gpu_wait(log)
    s11 = AN["s1_1"] if sid == "S1.1" else None
    rendered, copied, per_frame = 0, 0, []
    cam_check = {}
    dark = dark_set(M5CAST, CC) | ({"rackside"} if AN.get("leavers", {}).get("rackside", {}).get("skin") == "dark" else set())
    dark_seen = {}
    prev = None
    import shutil
    check_at = {rows_r[0][0], rows_r[len(rows_r) // 2][0], rows_r[-1][0]}
    cut_done = [None]
    win_seen = {}
    FZ = freeze_frame() if W.get("kind") == "clones" else None
    rvj, rvj_n, rvj_skip = {}, [0], {}

    def check_frame(f, frozen):
        mw = np.array(camo.matrix_world)
        ref = np.asarray(cam["npz"]["matrix_world"][[int(x) for x in cam["npz"]["frames"]].index(f)]) if cam["npz"] is not None else np.asarray(dict((r_[0], r_[2]) for r_ in rows)[f])
        cam_check[f] = {"max_abs_dev": float(np.abs(mw - ref).max()), "frozen": bool(frozen),
                        "lens": cd.lens, "plan_lens": float(cam["npz"]["lens"]) if cam["npz"] is not None else cam["lens"]}
        dark_seen[f] = dark_in_frame(fl, dd, dark, class_hidden, camo, cam, size)
        win_seen[f] = dict(zip(("in_frame", "seen"), window_seen(camo, cam, size, BR)), state=window_state(BR))

    FZ18 = _fuse18_setup(sid, fl, log, STG)
    _c18f = json.loads(Path(os.environ["CAM18"]).read_text()).get(sid) if os.environ.get("CAM18") else None
    _H18 = {}
    _EXP18 = bpy.context.scene.view_settings.exposure
    if os.environ.get("END18_HOOK"):         # (v4: a step 18 hook, exec'd once)
        _hp = os.environ["END18_HOOK"]
        exec(compile(open(_hp).read(), _hp, "exec"), _H18)
        _H18["setup"](dict(sid=sid, fl=fl, VFL=VARIANT_FL, log=log, STG=STG, camo=camo, cd=cd, rows=rows, todo=todo, sd=sd, ROOT=ROOT,
                           fuse_body=_fuse18_body, key18=_key18))
    for (f, t, M, frozen) in todo:
        out = sd / "frames" / f"{f:04d}.png"
        if s11 and f < s11["black_until"]:
            continue                 # (black: made by the edit, scripts/m5/animatic.py)
        ph_on = (f >= ST_["phone_on_frame"]) if ST_.get("phone_on_frame") is not None else None
        key = (round(t, 4), tuple(np.round(np.asarray(M).ravel(), 6)), ph_on, round(_fuse18_m(sid, f), 4) if FZ18 else None, _H18["key"](f) if _H18.get("key") else None, _c18le(_c18f, f))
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
        _fuse18_set(FZ18, sid, f, STG)
        if s11:
            (fa, ua), (fb, ub) = s11["door"]
            u = min(1.0, max(0.0, (f - fa) / (fb - fa)))
            u = u * u * (3 - 2 * u)
            BR.set_door(ua + (ub - ua) * u)
        bpy.context.view_layer.update()
        if (f - rows[0][0]) % 4 == 0 or f in check_at:
            rvj_n[0] += rig_vs_joints(sid, W, fl, SCENE_FL, win, t, rvj, rvj_skip)
        if UL is not None:
            UL.update(camo)
            bpy.context.view_layer.update()
        if fixed_focus is not None:
            cd.dof.focus_distance = fixed_focus          # (a staged out-of-focus shot: S7.2a focuses on nothing in particular)
        elif focus_rig is not None:
            hd = focus_rig.matrix_world @ focus_rig.pose.bones[focus_bone].head
            cd.dof.focus_distance = float((camo.matrix_world.translation - hd).length)
        elif aim is not None:
            cd.dof.focus_distance = float((camo.matrix_world.translation - aim).length)
        if _c18f and _c18f.get("focus"):        # (v4: focus on the named hands, along the view axis)
            _fl18 = VARIANT_FL if _c18f.get("focus_floor") == "variant" else fl
            _p18 = [_fl18.dancers[n_].rig.matrix_world @ _fl18.dancers[n_].rig.pose.bones[f"mixamorig:{s_}HandMiddle1"].head for n_, s_ in _c18f["focus"]]
            _c18p = sum(_p18, Vector()) / len(_p18)
            _fw18 = -(camo.matrix_world.to_3x3() @ Vector((0.0, 0.0, 1.0)))
            cd.dof.focus_distance = float((_c18p - camo.matrix_world.translation).dot(_fw18.normalized()))
            if _c18f.get("focus_from"):         # (v6: a held focus eased to the hands)
                _m18, _a18, _b18 = _c18f["focus_from"]
                _w18 = _key18([[_a18, 0.0], [_b18, 1.0]], f)
                cd.dof.focus_distance = float(_m18 + (cd.dof.focus_distance - _m18) * _w18)
        if _c18f and _c18f.get("fstop"):
            cd.dof.aperture_fstop = _key18(_c18f["fstop"], f)
        if _c18f and (_c18f.get("focus") or _c18f.get("fstop")):
            log.setdefault("cam18_dof", {})[str(f)] = [round(float(cd.dof.focus_distance), 3), round(float(cd.dof.aperture_fstop), 2)]
        if _c18f and (_c18f.get("lens_keys") or ("exposure" in _c18f)):        # (v5: the lens and the exposure keys)
            _le18 = _c18le(_c18f, f)
            if _le18[0] is not None:
                cd.lens = _le18[0]
            if _le18[1] is not None:
                bpy.context.scene.view_settings.exposure = _EXP18 + _le18[1]
            log.setdefault("cam18_lens_ev", {})[str(f)] = [round(float(cd.lens), 3), round(float(bpy.context.scene.view_settings.exposure), 3)]
        if _H18.get("frame") and _H18["frame"](f, t) == "skip":
            continue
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
            log["focus"].setdefault("dist_m", {})[str(f)] = round(float(cd.dof.focus_distance), 3)
    if _H18.get("done"):
        _H18["done"]()
    log["render"] = {"rendered": rendered, "copied": copied, "s_per_frame": per_frame,
                     "mean_s": round(float(np.mean(per_frame)), 2) if per_frame else None,
                     "total_s": round(float(np.sum(per_frame)), 1)}
    log["camera_check"] = cam_check
    log["rig_vs_joints_cm"] = {"max_cm": max([v[0] for v in rvj.values()], default=None), "compared": rvj_n[0],
                               "over_0.5": {k: v for k, v in sorted(rvj.items(), key=lambda q: -q[1][0]) if v[0] > 0.5},
                               "thumb_tuck_skipped": {k: v for k, v in sorted(rvj_skip.items())}}
    log["dark_in_frame"] = dark_seen
    log["window_across"] = win_seen
    log["time_map"] = [[r[0], round(r[1], 3), bool(r[3])] for r in rows]
    log["wall_s"] = round(time.time() - T0, 1)
    (sd / ("shot_provisional.json" if a.provisional else "shot_test.json" if a.test else "shot.json" if not a.frames else "shot_list.json" if "," in a.frames else f"shot_{a.frames}.json")).write_text(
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
    aside(OUT / f"classcheck_{a.window}.json")
    (OUT / f"classcheck_{a.window}.json").write_text(json.dumps(rep, indent=1))
    print("M5ANIM classcheck", json.dumps(rep), flush=True)


def do_windowcheck(a):
    """The window across the street in every shot of a slice (decisions 97): the hall built for the shot's year and light
    state (its own people as the shot has them), the shot's camera every 10th frame and at its first, middle and last,
    the window's 9 glass points in frame and seen (a ray cast past glass and the haze), and its state (dark, glow, lit).
    No render. -> renders/m5/animatic/windowcheck_<slice>.json"""
    import ballroom as BR
    S = AN["slices"][a.slice]
    shots = [x for x in (a.shots.split(",") if a.shots else S["shots"] + list(S.get("inserts", [])))
             if not ((AN["placeholders"].get(x) or {}).get("card") or (AN["placeholders"].get(x) or {}).get("kit"))]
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
        yh = AN.get("year_hall", {}).get(C["year"], C["year"])
        key = (yh, ST_.get("state", "lit"), W0.get("kind"))
        if built != key:
            scale_people()
            if W0.get("kind") == "clones" and AN["clones"].get("hall_people"):
                hall_clones(BR)
            BR.build(year=yh, state=ST_.get("state", "lit"), into_current=False, people=True)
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
    aside(OUT / f"windowcheck_{a.slice}.json")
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
    ap.add_argument("--out", default="", help="shot: write to <out>/<shot>/ instead of the shot's own folder (stills, tests; must not exist)")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--slice", default="slice1")
    ap.add_argument("--variant", type=int, default=None, help="shot: a montage variant D_k (renders <shot>/variant_k<k>/)")
    ap.add_argument("--provisional", action="store_true", help="shot: a test on cameras as they stand (shot_provisional.json)")
    ap.add_argument("--shots", default="")
    a = ap.parse_args(argv)
    if os.environ.get("M5_RIG_ROOT"):
        raise SystemExit("M5_RIG_ROOT is set: nothing is rendered, posed or checked here on a rig that isn't installed")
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
