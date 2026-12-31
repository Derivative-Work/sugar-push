"""M5 stage 2 (decisions 68): a camera for every shot of the cut list (S1.1-S12.4 and the lettered inserts), checked on
the rig's joints. It extends scripts/m4_camera.py's method (its look_at, project, smooth and pelvis are imported, not
copied): a numpy camera path per frame from the dancers' joints, a hidden list by M4's rule, a framing report, and the
same camera.npz format the rig and blender/m4_shots.py key matrix for matrix.

The shot table (SPECS below) is the plan's source: edit it here, not config/m5_cameras.json, then rerun. Each spec
names the subject, the framing (wide, medium, close, insert), the lens, height and distance, the side of the slot, the
move (static, pan, track, drift) and what must show (the cut list's picture, its undercurrent in the background or at
the frame edge and never captioned, and the hall's landmarks from config/ballroom.json props.shots).

- computed: every shot inside the rig's beats 16-222 (renders/m3/dance/<span>/joints.npz, the spans verse1 to verse3),
  plus S1.1 and S1.2 on the rig's start pose held (the class waits in its lanes for the count-in: the plan's "before").
  Chorus 1's tape (config/m5_sequence.json "tape": the VHS pause and slow play in S4.1-S4.3) maps screen time to the
  rig's time. The camera runs over the shot's frames padded at the end to 8k+1 (LTX's length, as M4's windows); the
  keys are that window's first and last frames (route (b)'s keyframes). -> renders/m5/cameras/<shot>/camera.npz,
  hidden.json, framing.json (and still.png from blender/m5_camera_stills.py).
- paper ("pending rig"): 223 on (the clones, the freeze, the bridge, the final chorus), the S5 door scene and S1.3 (on
  their own clock), S2.6 (her hand at the window). Intent, a stand-in camera and stand-in positions; the landmarks
  are checked on the stand-in camera; nothing else is computed until the rig covers them.
- the crowd: the rig has the class's 7 couples and the instructor only. Each shot carries the plan's crowd count
  (config/m5_sequence.json shots.<id>.couples). When a solved crowd exists (CROWD: renders/m5/crowd_solved/<span>/
  joints.npz with kp_<name> arrays on the same frames, and people.json beside them: name -> role, skin, woman), its
  people join every check, hidden rule and still unchanged; occlusion by the crowd is a re-run, not a re-plan.

The checks, per computed shot (one table: --check prints it, framing.json and config/m5_cameras.json keep it):
 1 the Follow in view, and readable where the shot is hers (face: head at least 70% clear and not from behind;
   figure: her body at least 60% clear; part: her hands or feet in frame);
 2 a dark-skinned dancer in view (head or body clear; hands for an insert) at both keys and at least 90% of the frames,
   except the clone shots and shots with no dancer in frame by design (decisions 67, 69);
 3 the cameras' rule (decisions 77): at both keys, no dark-skinned or mixed-role dancer in view is seen only from
   behind (the face more than 110 degrees from the lens); seen from straight above (over 60 degrees' elevation) is
   reported apart, for the lead;
 4 question 19's reach (decisions 81, 83): the head radius (the head bone's 13 cm, as the skin check's ID render) at
   1280x704 and 1920x1080 of every dark-skinned dancer and every dancer of a mixed-role couple in view at a key;
   under 40 px at 1280x704 is flagged, and each flagged shot gets camera variants that still serve the picture,
   tested for whether they bring every flagged dancer over 40 px or out of frame (--variants);
 5 crew space: no dancer drawn in the shot within 2 m of the camera (floor distance for a camera under 3.5 m; the
   hidden dancers are cleared from the shot, as M4's takes had them);
 6 the cut: whether the shot's first beat lands on an anchor (5&6, or a hold, the extended anchor) or a rotation; on a
   pattern's or a phrase's 1 is reported as the cut list's "on 1";
 7 the plan's needs (config/m5_sequence.json shots.<id>.needs) in frame, by check type; "note" needs by eye.
Occlusion is a capsule z-buffer of every person drawn (numpy, 320x176 for the 1280x704 frame).

Usage: .venv/bin/python -I scripts/m5/camera_plan.py [--shots S2.2,S6.3] [--check] [--variants] [--stills]
       [--sheet] [--procs 4]
  (no flag: compute every computed shot and write config/m5_cameras.json; --check: also print the checks table;
  --variants: the Q19 variant search; --stills: run blender/m5_camera_stills.py for the workbench stills at 640x352;
  --sheet: review/m5_cameras.jpg and review/m5_cameras_q19.jpg from the stills)
"""
import argparse
import hashlib
import json
import math
import re
import subprocess
import sys
import time
import zlib
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "blender"))
import m4_camera as M4  # noqa: E402  (look_at, project, smooth, pelvis, SENSOR: M4's method, extended here)
from dance_steps import Grid  # noqa: E402  (the rig's beat grid: Grid(swing).beat_at(t), .time(b))


def jload(p):
    return json.loads((ROOT / p).read_text())


SEQ = jload("config/m5_sequence.json")
CROWD_CAST = jload("config/m5_crowd_cast.json")["dancers"]   # decisions 89: the crowd's figure, skin, age and sex
BANNED_FIGS = {8, 23, 43}                                   # decisions 89 (P4, K4): out of every crowd
CAST = jload("config/m5_cast.json")
SKINS = jload("config/m5_figure_skins.json")["figures"]
WORLD = jload("config/world.json")
BALL = jload("config/ballroom.json")
SEEDS = jload("config/seeds.json")
G = Grid()
FPS = 30
RIG = ROOT / "renders" / "m3" / "dance"
SPANS = ["prelude", "verse1", "rotation1", "chorus1", "chorus1_tail", "verse2", "rotation2", "chorus2", "verse3",
         "clones", "freeze", "bridge", "final", "final_freeze"]   # rig rounds 30-33: the whole song on one clock
SCENES = {"door": "door", "door_s13": "door_s13"}  # the door scene and S1.3 on their own clock (decisions 95)
CLONE_FROM = float(SEQ["floor"]["clones"]["b"][0])    # 223: everyone but the Follow a clone (decisions 68, 69)
CROWD = ROOT / "renders" / "m5" / "crowd_solved"
OUT = ROOT / "renders" / "m5" / "cameras"
CFG_OUT = ROOT / "config" / "m5_cameras.json"
TAKE, FULL, STILL = (1280, 704), (1920, 1080), (640, 352)
SHEET_TAG = "7"                             # the second pass (decisions 84): review/m5_cameras2*.jpg
RS = 4                                      # the occlusion raster: 1280x704 / 4
Q19_PX = 40.0
CREW_M = 2.0
BEHIND_DEG = 110.0
ABOVE_DEG = 60.0
LANE_Y = WORLD["class_line"]["lane_y"]
EAST_ASIAN = {"follow5", "follow6", "lead6", "instructor"}     # decisions 78 (described as cast); the lead's brief
SEED = int(SEEDS.get("m5_cameras", SEEDS["main"]))              # the drift's seed: main (41) until a stream is named
HEAD_R_M = 0.13                                                 # blender/m4_crowd_take.py render_skin's head disc

# ---------------------------------------------------------------- the hall's landmarks (world points)
_P = {k: v["pos"] for k, v in BALL["props"].items() if not k.startswith("_") and isinstance(v.get("pos"), list)}
LANDMARKS = {
    "clock": (-9.82, 0.0, 7.0), "arch": (0.0, 16.0, 7.0), "screen": (0.0, 16.5, 3.5),
    "exit_sign": tuple(_P["exit_sign"]), "door": (6.0, -16.0, 1.3), "door_sign": tuple(_P["door_sign"]),
    "coat": tuple(_P["coat"]), "coat_rack": (_P["coat_rack"][0], _P["coat_rack"][1], 1.2), "camcorder": (8.4, 12.8, 1.35),
    "backroom_door": (10.0, 14.4, 1.2), "tapes": (12.0, 14.3, 1.2), "dj_booth": (-3.4, 17.15, 1.75),
    "dj_monitor": (-4.05, 17.2, 2.17), "hall_window": tuple(_P["hall_window"]),
    "apartment_window": tuple(_P["apartment_window"]), "banner": tuple(_P["banner"]),
    "folding_chair": (-6.35, 0.85, 0.5), "string_lights": (0.0, 3.6, 4.5), "doorman": (7.45, -14.55, 1.6),
    "corner_table": (-8.55, -8.4, 0.9), "chair_w1": (-7.9, -4.2, 0.5), "chair_e1": (7.9, -4.2, 0.5),
    "corner_table_e": (8.55, -8.4, 0.9),
    # the hall window's frame: its opening's two side edges at 1.5 and 2.7 m and its sill (config/ballroom.json layout
    # lower_windows E, y -2.1, 1.3 m wide, z 0.95-3.55): every point in frame
    "hall_window_frame": [(10.15, -2.75, 1.5), (10.15, -1.45, 1.5), (10.15, -2.75, 2.7), (10.15, -1.45, 2.7),
                          (10.15, -2.1, 0.95)],
}
# config/ballroom.json props.shots: the landmark each shot's picture uses
PROP_SHOTS = {}
for _k, _v in BALL["props"].items():
    if not _k.startswith("_") and isinstance(_v, dict):
        for _s in _v.get("shots") or []:
            PROP_SHOTS.setdefault(_s, []).append(_k)
LM_ALIAS = {"wall_clock": "clock", "dj_booth": "dj_booth", "apartment_window": "apartment_window"}
STREET_WINDOWS = BALL["layout"]["lower_windows"]


def cut_list():
    """docs/cut_list.md's rows: shot -> cue, picture, overlay, undercurrent."""
    rows = {}
    for line in (ROOT / "docs" / "cut_list.md").read_text().splitlines():
        m = re.match(r"\|\s*(S\d+\.\d+)\s*\|(.*)\|\s*$", line)
        if m:
            c = [x.strip() for x in m.group(2).split("|")]
            rows[m.group(1)] = {"cue": c[0], "counts": c[1], "picture": c[2], "overlay": c[3], "undercurrent": c[4]}
    return rows


CUT = cut_list()

# ---------------------------------------------------------------- the people


def people_meta(crowd=None):
    """Each person drawn: role, skin, East Asian (decisions 78), sex (the figure's skin texture: the donor's for a
    recast dancer), lane. The class from config/m5_cast.json; a solved crowd's from its people.json."""
    P = {}
    for n, d in CAST["dancers"].items():
        fig = d.get("donor") or d["fig"]
        tex = SKINS.get(str(fig), {}).get("skin_tex", "")
        P[n] = {"role": d["role"], "dark": d["skin"] == "dark", "skin": d["skin"], "east_asian": n in EAST_ASIAN,
                "woman": "female" in tex, "lane": d.get("lane"), "fig": fig, "crowd": False}
    for n, d in (crowd or {}).items():
        if n in CROWD_CAST:
            # config/m5_crowd_cast.json overrides people.json (the rig's solve record) for figure, skin, age, sex
            c = CROWD_CAST[n]
            d = dict(d, fig=c["fig"], skin=c["skin"], age=c["band"], woman=c["sex"] == "F",
                     east_asian=c.get("race") == "asian", race=c.get("race"))
        P[n] = {"role": d.get("role", "lead"), "dark": d.get("skin") == "dark", "skin": d.get("skin", "light"),
                "east_asian": bool(d.get("east_asian")), "woman": bool(d.get("woman")), "lane": None,
                "fig": d.get("fig"), "crowd": True, "partner": d.get("partner"), "age": d.get("age"),
                "clone": bool(d.get("clone")), "race": d.get("race"),
                "adult": d.get("age") in ("young", "middleage", "old"), "slot": d.get("slot")}
    # the door scene's own people (rig round 38's figure 19, from rackside.json; the doorman is staged, decisions 115 C45)
    base = {"east_asian": False, "lane": None, "partner": None, "clone": False, "adult": True, "slot": None}
    P["rackside"] = dict(base, role="follow", dark=True, skin="dark", woman=True, fig=19, crowd=True, age="middleage",
                         race="african")
    P["doorman"] = dict(base, role="doorman", dark=False, skin="light", woman=False, fig=None, crowd=False,
                        age="middleage", race=None)
    return P


def couples_at(b, meta):
    """(lead, follow, lane) at beat b: the class lanes' follows by rotation (config/m5_sequence.json lanes), and the
    crowd's couples from its people.json."""
    out = []
    for k, ln in SEQ["lanes"].items():
        f = [x["follow"] for x in ln["follows"] if x["b0"] <= b][-1]
        out.append((ln["lead"]["dancer"], f, int(k)))
    for n, d in meta.items():
        if d["crowd"] and d["role"] == "lead" and d.get("partner"):
            out.append((n, d["partner"], None))
    return out


def mixed(lead, follow, meta):
    """A mixed-role couple: anything but a man leading a woman (decisions 44)."""
    return not ((not meta[lead]["woman"]) and meta[follow]["woman"])


_PCACHE = {}


def partner_of(who, b, meta):
    """who's partner at beat b (the class's follows by rotation epoch; the crowd's from people.json), cached."""
    ep = 0 if b < 54 else 1 if b < 150 else 2
    key = (ep, id(meta))
    if key not in _PCACHE:
        bb = (30, 100, 200)[ep]
        d = {}
        for L, F, _ in couples_at(bb, meta):
            d[L], d[F] = F, L
        _PCACHE[key] = d
    return _PCACHE[key].get(who)


# ---------------------------------------------------------------- the rig's joints on one timeline


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:16]


def _sparse(pieces, n_total):
    """[(i0, array)] -> (first, array) over the person's finite frames only (NaN in gaps): RAM for 229 people."""
    rows = []
    for i0, A in pieces:
        ok = np.isfinite(A[:, 0, 0])
        if ok.any():
            rows.append((i0 + int(np.argmax(ok)), i0 + len(ok) - int(np.argmax(ok[::-1])), i0, A))
    if not rows:
        return None
    a = min(r[0] for r in rows)
    b = max(r[1] for r in rows)
    out = np.full((b - a, 66, 3), np.nan, np.float32)
    for f0, f1, i0, A in rows:
        out[f0 - a:f1 - a] = A[f0 - i0:f1 - i0]
    return (a, out)


def load_rig():
    frames, kp, src = [], {}, {}
    pieces = {}
    f_all = []
    for s_ in SPANS:
        J = np.load(RIG / s_ / "joints.npz")
        f_all.append(np.asarray(J["frames"], int))
        src[s_] = {"frames": [int(J["frames"][0]), int(J["frames"][-1])], "sha256_16": sha(RIG / s_ / "joints.npz")}
    fr = np.concatenate(f_all)
    if not np.all(np.diff(fr) == 1):
        raise SystemExit("the rig's spans are not contiguous")
    f0 = int(fr[0])
    for s_ in SPANS:
        J = np.load(RIG / s_ / "joints.npz")
        i0 = int(J["frames"][0]) - f0
        for n in [str(x) for x in J["names"]]:
            pieces.setdefault(n, []).append((i0, J[f"kp_{n}"].astype(np.float32)))
    crowd = {}
    if CROWD.exists():
        pj = CROWD / "people.json"
        crowd = json.loads(pj.read_text()) if pj.exists() else {}
        if pj.exists():
            src["crowd:people.json"] = {"mtime": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(pj.stat().st_mtime)),
                                        "sha256_16": sha(pj), "people": len(crowd)}
        for s_ in SPANS:
            p_ = CROWD / s_ / "joints.npz"
            if not p_.exists():
                continue
            J = np.load(p_)
            i0 = int(J["frames"][0]) - f0
            for k in J.files:
                if k.startswith("kp_"):
                    pieces.setdefault(k[3:], []).append((i0, J[k].astype(np.float32)))
            src["crowd:" + s_] = {"sha256_16": sha(p_)}
    kp = {}
    for n, pc in pieces.items():
        sp = _sparse(pc, len(fr))
        if sp is not None:
            kp[n] = sp
    # the scenes on their own clock (the door scene, S1.3) and the montage's variants, by name over their frames
    scenes = {}
    for name, d in SCENES.items():
        J = np.load(RIG / d / "joints.npz")
        f0s = int(J["frames"][0])
        scenes[name] = {"f0": f0s, "f1": int(J["frames"][-1]),
                        "kp": {str(n): (f0s, J[f"kp_{n}"].astype(np.float32)) for n in J["names"]},
                        "meta": json.loads((RIG / d / "door.json").read_text())}
        src["scene:" + name] = {"sha256_16": sha(RIG / d / "joints.npz")}
        lv = RIG / d / "leavers.npz"
        if lv.exists():
            # the couple leaving through the door (rig round 37, decisions 111 Q150): on the scene's clock, over their
            # own frames (they walk from the floor at 124 and out after 140)
            L_ = np.load(lv)
            for n in [str(x) for x in L_["names"]]:
                scenes[name]["kp"][n] = (int(L_["frames"][0]), L_[f"kp_{n}"].astype(np.float32))
            src["scene:" + name + ":leavers"] = {"sha256_16": sha(lv)}
        rk = RIG / d / "rackside.npz"
        if rk.exists():
            # the dark-skinned dancer by the rack (rig round 38, decisions 113, 117): the door scene's clock too
            L_ = np.load(rk)
            scenes[name]["kp"]["rackside"] = (int(L_["frames"][0]), L_["kp_rackside"].astype(np.float32))
            src["scene:" + name + ":rackside"] = {"sha256_16": sha(rk)}
    mont = json.loads((RIG / "montage.json").read_text())
    variants = {}
    for k, v in mont["variants"].items():
        J = np.load(ROOT / v["path"])
        variants[k] = {"f0": int(J["frames"][0]), "kp": {str(n): J[f"kp_{n}"].astype(np.float32) for n in J["names"]},
                       "lead": v["lead"], "lane": v["lane"]}
        src["montage:" + k] = {"sha256_16": sha(ROOT / v["path"])}
    box = json.loads((RIG / "verse3" / "box.json").read_text())
    cc = ROOT / "config" / "m5_crowd_cast.json"
    src["crowd_cast"] = {"path": "config/m5_crowd_cast.json", "sha256_16": sha(cc),
                         "mtime": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(cc.stat().st_mtime))}
    return {"f0": f0, "f1": int(fr[-1]), "kp": kp, "names": list(kp), "src": src, "crowd": crowd, "scenes": scenes,
            "montage": mont, "variants": variants,
            "box": {int(x["frame"]): x["centre"] for x in box["frames"]}}


def sample(R, name, rf):
    """A person's 66 points at a (fractional) rig frame, clamped to the rig's span (the start pose held before it)."""
    a0, A = R["kp"][name]
    x = rf - R["f0"] - a0
    if x < -0.5 or x > len(A) - 0.5:
        return np.full((66, 3), np.nan)        # off the floor (before their first frame or after leaving)
    x = min(max(x, 0.0), len(A) - 1.0)
    i = int(math.floor(x))
    w = x - i
    if w < 1e-6 or i + 1 >= len(A):
        return A[i].astype(np.float64)
    return (A[i] * (1 - w) + A[i + 1] * w).astype(np.float64)


# ---------------------------------------------------------------- shot timing


def tape_seg(sid, beat):
    segs = SEQ["tape"]["segments"]
    for s in segs:
        if s["b0"] <= beat < s["b1"]:
            return s
    own = [s for s in segs if s["shot"] == sid]
    if own and beat >= own[-1]["b1"] and SEQ["shots"][sid]["b"][1] <= own[-1]["b1"] + 1e-6:
        return own[-1]          # the padding past a taped shot carries its own play on
    return None


def rig_frame(f, sid):
    """Screen frame -> the rig's frame (fractional): chorus 1's tape remaps S4.1-S4.3 (decisions 76)."""
    t = f / FPS
    b = G.beat_at(t)
    s = tape_seg(sid, b) if SEQ["shots"][sid]["b"][0] < 90 else None
    if s is None:
        return float(f)
    rb = s["rig"] + (b - s["b0"]) * s["speed"]
    return G.time(rb) * FPS


# edit-time cut offsets (decisions 84's C12): the animatic moves a cut without touching config/shot_cues.json
EDIT_CUTS = {"S3.1/S3.2": {"beat": 58.25, "cued_beat": 61.0,
                           "why": "decisions 84 C12: the cut just before the hands are taken (58.4-59.4), so S3.2 "
                                  "shows Lead 2 taking her hand; the accepted span untouched (decisions 76)"},
             "S6.8a/S6.9": {"beat": 196.806, "cued_beat": 197.0,
                            "why": "the coordinator's re-render notes: at 3939-3942 of S6.8a his mouth is inside her 13 cm "
                                   "outline in profile (a forehead kiss); the cut four frames early, S6.9's static camera "
                                   "takes 3939-3942 (its outline is 1.2 to 1.8 there)"}}


# The inserts (decisions 120, human interventions 44): one beat each, laid over their shot (its own timing unchanged),
# covering the middle frames the human saw as doubtful. Beats are half-beat boundaries: an integer one-beat window can't
# cover the frames named (the draft's table)
EDIT_INSERTS = {
    "S4.7d": {"from": "S4.7", "beat": 101.5, "b": [101.5, 102.5], "over": True,
              "picture": "The camcorder in the corner, its red light blinking twice",
              "needs_what": "the camcorder close, its red light",
              "staging": {"tally_world": [8.36, 12.73, 1.43], "tally_ball_radius_m": 0.008,
                          "note": "the ballroom's own camcorder prop; the light blinks twice in the beat (animatic), "
                                  "no text or label on the body"},
              "why": "decisions 120: over S4.7's doubtful middle (frames 2033-2046); the undercurrent's red light carried "
                     "here instead of S4.7a's drawn dot; the animatic does the blink"},
    "S6.9a": {"from": "S6.9", "beat": 197.5, "b": [197.5, 198.5], "over": True,
              "picture": "A door left ajar: shelves of labeled tapes, for one beat",
              "needs_what": "the tapes through the door ajar",
              "why": "decisions 120: moved from 199-200 over S6.9's doubtful middle (frames 3960-3972); decisions 88: the "
                     "tapes can't share a frame with the whisper in lane 1"},
    "S7.2a": {"from": "S7.2", "beat": 205.5, "b": [205.5, 206.5], "over": False,
              "picture": "A man out of focus at a corner table, writing in a notebook, for one beat",
              "needs_what": "the man writing in a notebook, out of focus",
              "staging": {"figure": "fig 0 of assets/figures/figures_m5_crowd.blend (light-skinned man, middle-aged, 1.755 m; "
                                      "in the perimeter's pool, not 2, 8, 23, 43)",
                          "seat_chair": "bal_chair_W0_1 at (-9.08, -7.82), his back to the wall, facing the table W0 at "
                                        "(-8.55, -8.40) (yaw of his facing -0.70 rad)",
                          "pose": "seated, hips 0.45 m over the perimeter step (z 0.18), feet flat, head bowed about 25 "
                                  "degrees to the notebook, right hand with a pencil on it, left hand on the page; the pen's "
                                  "hand moves 1-2 cm at about 2 Hz",
                          "notebook": "0.21 x 0.15 m, open on the table's near edge at (-8.70, -8.14, 0.955), plain pale "
                                      "pages, nothing written that can be read",
                          "focus": "focus at 1.3 m, f/2.8 at 62 mm (he is about 3 m off: a blur circle of about 22 px at 1280), "
                                   "so he is out of focus and the camera focuses on nothing in particular",
                          "seated_pose_in_rig": "none in the rig: staged by the animatic; the rig isn't changed"},
              "why": "decisions 120: over S7.2's doubtful frames from 4120; its undercurrent (the notebook man), staged"},
    "S11.8a": {"from": "S11.8", "beat": 350.5, "b": [350.5, 351.5], "over": True,
               "picture": "Folded notes spill from his pocket, all unopened, for one beat",
               "needs_what": "folded notes spilling from his pocket, unopened",
               "staging": {"notes": "7 folded notes, each 37 x 52 x 4 mm (a half-sheet folded once, unopened), off-white paper, plain, "
                                    "nothing printed or written",
                           "pocket": "lead1's right trouser pocket; its world position per frame is in "
                                     "renders/m5/cameras/S11.8a/staging.json (hip joint + 7 cm outward + 3 cm forward - 6 cm)",
                           "motion": "two or three notes stand up in the pocket at frame 7048; one falls at 7050, 7053, 7056, "
                                     "7059, 7062 (drop 9.8 m/s2 from the pocket, sideways 0.2 m/s outward); they stay folded; "
                                     "they leave the frame's bottom after about 5 frames"},
               "why": "decisions 120: over S11.8's doubtful middle (frames 7054-7066); its undercurrent (the notes), staged"}}
for _k, _e in EDIT_INSERTS.items():
    _src = SEQ["shots"][_e["from"]]
    SEQ["shots"][_k] = dict(_src, b=list(_e["b"]), t=[G.time(_e["b"][0]), G.time(_e["b"][1])], picture=_e["picture"],
                            overlay="—", needs=[{"check": "note", "what": _e["needs_what"],
                                                  "expect": "covered"}], status=[])
    if not _e.get("over"):          # a tail insert cuts its shot; one laid over it leaves its shot's timing as it was
        EDIT_CUTS[f"{_e['from']}/{_k}"] = {"beat": _e["beat"], "cued_beat": _src["b"][1], "insert": True,
                                          "why": _e["why"]}


def shot_beats(sid):
    """The shot's beats as the animatic cuts it: the plan's, with EDIT_CUTS applied."""
    b0, b1 = SEQ["shots"][sid]["b"]
    for k, e in EDIT_CUTS.items():
        x, y = k.split("/")
        if sid == x:
            b1 = e["beat"]
        if sid == y:
            b0 = e["beat"]
    if sid in EDIT_INSERTS:
        b0, b1 = EDIT_INSERTS[sid]["b"]
    return float(b0), float(b1)


def shot_times(sid):
    S = SEQ["shots"][sid]
    b0, b1 = shot_beats(sid)
    t0 = S["t"][0] if b0 == S["b"][0] else G.time(b0)
    t1 = S["t"][1] if b1 == S["b"][1] else G.time(b1)
    return t0, t1


def shot_window(sid):
    t0, t1 = shot_times(sid)
    a = int(round(t0 * FPS))
    b = int(round(t1 * FPS)) - 1
    n = b - a + 1
    w = a + 8 * max(1, math.ceil((n - 1) / 8))
    return a, b, w


# ---------------------------------------------------------------- the shot table (the plan's source)
# kinds: orbit (M4's: on the slot's side `yside` -1 for -Y, +1 for +Y, `az` degrees from the perpendicular toward the
#   favoured dancer's face, `dist` from the tracked point, at `height`, aimed at `aim_z`); facing (from a person's own
#   facing, `phi` degrees round toward her right, `dist`, `height`; `toward` a landmark keeps it in the background, the
#   search picks the phi nearest her face that holds it); endslot (beyond a slot's end at |x| = `x`, `dy` off the lane,
#   looking along the slot; `end` lead or follow puts the camera behind that dancer); overhead (straight down, the slot
#   across the frame); fixed (`loc` and `target`, or a ballroom preset `preset`); moves: static, pan, track, drift.
# follow: what the Follow must give (face, figure, part, none). lm: landmarks the shot must hold (added to props.shots).
# exempt: why the dark-skinned rule doesn't apply (no dancer in frame by design). Lanes: verse 1 lane 3 (y 0), chorus 1
# and verse 2 lane 2 (y -2.4), from rotation 2 lane 1 (y -4.8).

SPECS = {
    "S1.1": dict(kind="fixed", preset="prop_door_open", move="static", framing="wide", follow="none",
                 door_open=0.7,
                 subject="the hall seen from the dark lobby as the door opens", side="the door (-Y end)",
                 why="the ballroom's prop_door_open (door 0.7): from the lobby through the door onto the warm hall; "
                     "the class far off in its lanes, the crowd's 2015 floor (64 couples) to come"),
    "S1.2": dict(kind="fixed", loc=[-1.75, -13.4, 5.8], target=[-4.99, 5.97, 2.02], lens=28, move="static",
                 framing="wide", follow="figure", subject="the 2015 floor, the class in its lanes",
                 side="the south mezzanine (-Y end)",
                 why="M4's balcony_28 (decisions 66: the packed wide's stand-in, accepted): the clock on the -X wall, "
                     "the arch at the centre, the main couple lower middle; camera-real Blender (decisions 68)"),
    "S1.4": dict(kind="fixed", loc=[9.35, 14.25, 1.62], target=[0.0, 1.2, 1.0], lens=32, move="static",
                 framing="medium", subject_point="camcorder", follow="figure", subject="the camcorder on its tripod, the floor it watches",
                 side="+X/+Y corner, behind the camcorder", lm=["camcorder"],
                 why="over the camcorder's shoulder from the corner: the camcorder big in the foreground (soft), its "
                     "red tally light, the floor it is aimed at beyond it as the class starts dancing"),
    "S2.1": dict(kind="orbit", track="hands", yside=-1, favour="both", az=8, dist=2.9, height=1.25, aim_z="hands",
                 aim_dz=0.25, lens=50, move="track", smooth_s=1.2, framing="medium", follow="figure",
                 subject="Lead 1 and the Follow, their hands in the middle", side="-Y side of lane 3",
                 why="waist-up two-shot in profile so his offered hand and hers meet mid-frame (the rings at the "
                     "centre); lane 4's couple behind"),
    "S2.2": dict(kind="orbit", track="couple", yside=-1, favour="follow", az=25, dist=3.2, height=1.3, aim_z=1.06,
                 lens=50, move="track", smooth_s=1.2, framing="medium", follow="face", req={"camcorder": "in"},
                 subject="the clean sugar push, Lead 1 and the Follow", side="-Y side of lane 3",
                 why="M4's S2.2 framing (thighs up, 25 degrees toward his back so her face reads), its camera moved 0.5 m "
                     "onto lane 2's line by the lane lock (M4's stood 1.6 m from follow1) with the lens scaled to keep "
                     "the framing; his glance at the camcorder (27.5-28.5) turns his head toward the +X/+Y corner"),
    "S2.3": dict(kind="facing", person="follow3", key_face_max=80, follow_hard=True, phi=20, dist=2.3, height=1.05, aim="head", aim_dz=0.0, lens=40,
                 move="follow_face", framing="close", follow="face", toward="string_lights", toward_split=0.3,
                 subject="the Follow's face, smiling", side="her front, below her eyeline",
                 why="close from just under her eyeline so the string lights hang in the top of the frame; lane 4's "
                     "couple soft behind her"),
    "S2.4": dict(kind="overhead", track="couple", z=8.75, lens=24, move="static", framing="wide",
                 follow="figure", subject="the couple travelling the slot, from above", side="overhead",
                 why="the ballroom's overhead over lane 3, static so the travel crosses the frame; lanes 2 and 4 in "
                     "the frame's top and bottom"),
    "S2.5": dict(kind="line", track="heads", toward="dj_booth", dist=3.0, height=1.5, aim_z="head", aim_dz=0.0,
                 lens=85, move="static", framing="close", follow="figure", hide="auto",
                 subject="Lead 1 at her ear in the whip's closed hold", side="-Y of lane 3, on the DJ line",
                 lm=["dj_booth", "dj_monitor"],
                 why="decisions 84 C13: static, on the line from the DJ booth through their heads, so the DJ and his "
                     "monitor sit behind them; her face turns through the whip, as a dancer's does"),
    "S2.7": dict(kind="orbit", track="lanes34", yside=-1, favour="both", az=6, dist=3.6, height=1.55, aim_z=1.2,
                 lens=40, move="track", smooth_s=1.5, framing="medium", follow="figure",
                 subject="the main couple and, behind them, lane 4's spin (a woman leading a woman)",
                 side="-Y side of lane 3 (in lane 2)",
                 why="her own tuck turn starts at 50.9, after the cut (question 20); lane 4's free spin (49-51.5) is "
                     "the turn in frame, full figure behind the main couple, both lanes in profile"),
    "S2.8": dict(kind="orbit", track="couple", yside=-1, favour="follow", az=15, dist=3.3, height=1.4, aim_z=1.15,
                 lens=50, move="track", smooth_s=1.0, framing="medium", follow="face",
                 subject="the anchor, both laughing", side="-Y side of lane 3",
                 why="two-shot, both faces near profile, the anchor 5&6 (52-53) in the frame's lower half"),
    "S3.1": dict(kind="fixed", loc=[2.4, 15.3, 3.7], target=[-0.4, 0.0, 0.6], lens=28, move="pan",
                 follow_share=0.7, follow_hard=True,
                 track="follow", smooth_s=2.0, framing="wide", follow="inview",
                 subject="the instructor's raised hand, the line of couples beyond it", side="the stage end (+Y), "
                 "behind the instructor", lm=["instructor"],
                 why="from behind and above the instructor's left shoulder down the class line: her raised hand in "
                     "the foreground, the follows walking one lane toward -Y, follow0 walking round the +X end"),
    "S3.2": dict(kind="orbit", track="hands", yside=1, favour="both", az=0, dist=2.45, height=1.15, aim_z="hands",
                 aim_dz=0.05, lens=70, move="track", smooth_s=0.8, framing="insert", follow="part",
                 subject="Lead 2's hand and hers, the signet ring", side="+Y side of lane 2 (in lane 3)",
                 why="close on the connection in profile, wide enough (70 mm) to hold his hand taking hers after the "
                     "cut moved to 58.25 (decisions 84 C12); lane 1's couple (both dark-skinned) soft behind"),
    "S3.2a": dict(kind="fixed", loc=[1.6, -11.8, 1.62], target=[-0.2, 3.0, 1.45], lens=85, move="pan",
                  track="leads", framing="medium", follow="none", hide="near",
                  subject="the line of leads, one behind another", side="the -Y end, along the line",
                  why="long lens along the line of leads (each in profile, facing his slot), the follows passing "
                      "between them"),
    "S3.2b": dict(kind="fixed", loc=[5.2, -10.6, 1.25], target=[-0.4, 3.0, 1.0], lens=28, move="static",
                  framing="wide", follow="part", follow_hard=True, subject="every couple's hands joined down the floor",
                  side="the -Y/+X corner, at hand height",
                  why="low diagonal across the lanes so each couple's joined hands stand in a row"),
    "S4.1": dict(kind="orbit", track="couple", yside=-1, favour="follow", az=12, dist=4.8, height=1.9, aim_z=1.0,
                 lens=32, lanes_over=2, move="track", smooth_s=1.5, framing="wide", follow="figure", hide="auto",
                 subject="the sugar push begins; the arrow from his side", side="-Y side of lane 2 (in lane 0)",
                 why="full figures from two lanes over, a little raised so lane 1 stays below them: the walk in, the "
                     "tape's pause, and room on his side of the frame for the arrow"),
    "S4.2": dict(kind="orbit", track="hands", yside=-1, favour="both", az=0, dist=2.45, height=1.1, aim_z="hands",
                 aim_dz=0.0, lens=100, clear_crowd=True, no_slot_end=True, move="track", smooth_s=0.6, framing="insert", follow="part",
                 subject="the connection (the tape slowed)", side="-Y side of lane 2 (in lane 1)",
                 why="close on the hands in profile through the compression; the lanes behind soft"),
    "S4.3": dict(kind="orbit", track="feet", yside=-1, favour="both", az=10, dist=2.5, height=0.32, aim_z="feet",
                 aim_dz=0.05, lens=60, move="track", smooth_s=0.8, framing="insert", follow="part",
                 subject="their feet: the anchor 5&6", side="-Y side of lane 2, floor level",
                 why="floor-level on the feet in profile, both pairs in frame for the anchor"),
    "S4.4": dict(kind="overhead", track="couple", z=8.75, lens=24, move="static", framing="wide", follow="figure",
                 subject="the slot line from above", side="overhead", why="the ballroom's overhead over lane 2"),
    "S4.5": dict(kind="facing", person="follow3", phi=150, dist=3.4, height=1.6, aim="head", aim_dz=-0.1, lens=40,
                 move="static", framing="medium", follow="figure", toward="exit_sign", toward_split=0.45,
                 from_behind=True,
                 face_beat=90.0, subject="her glance toward the exit sign", side="behind her, the door end deep",
                 lm=["exit_sign", "door"],
                 why="over her shoulder toward the door end: her head turns from profile toward the EXIT sign, which "
                     "glows deep in frame over the door (a face-on glance can't hold the sign: it is behind any "
                     "camera her eyes meet)"),
    "S4.6": dict(kind="orbit", track="couple", yside=1, favour="follow", az=22, dist=3.2, height=1.35, aim_z=1.1,
                 lens=50, move="track", smooth_s=1.2, framing="medium", follow="face",
                 subject="back into the push", side="+Y side of lane 2 (in lane 3)",
                 why="mid two-shot from the other side, her face toward the lens; lane 1's couple behind"),
    "S4.6a": dict(kind="fixed", loc=[-7.4, -6.2, 5.9], target=[0.0, -2.4, 0.9], lens=40, move="pan",
                  track="couple", framing="wide", follow="figure",
                  subject="the couple in the slot, 'anymore' held", side="the -X mezzanine rail",
                  why="from the -X mezzanine, panning with the couple through the held anchor into the whip"),
    "S4.7": dict(kind="facing", person="follow3", phi=-10, dist=2.7, height=1.5, aim="head", aim_dz=0.04, lens=135,
                 aim_off_partner=0.18, _dms=(1.0, 1.25, 1.5, 2.0, 2.5, 3.0),
                 move="static", framing="close", follow="face", toward="camcorder", face_beat=102.0,
                 subject="Lead 2's lips at her ear, his face out of frame", side="her front",
                 lm=["camcorder"],
                 why="close on her face in the closed hold, his jaw at the frame edge, the camcorder's red light in "
                     "the background"),
    "S4.7a": dict(kind="fixed", loc=[-5.0, -13.4, 5.8], target=[1.0, 2.0, 1.0], lens=28, move="static",
                  framing="wide", follow="figure", aim_search=True, req={"camcorder": "in"},
                  subject="the whole floor in sugar pushes; the camcorder's red light far across it",
                  side="the south balcony, x -5", why="C38 (decisions 115): the balcony's rail, aimed so the camcorder at "
                  "the back-room door is in frame with the floor whole and the Follow inside it; the -X rail puts the "
                  "railing or the frame edge on her"),
    "S4.7b": dict(kind="facing", person="follow3", phi=12, dist=2.7, height=1.5, aim="head", aim_dz=0.04, lens=135,
                  aim_off_partner=0.18, _dms=(1.0, 1.25, 1.5, 2.0, 2.5, 3.0),
                  move="static", framing="close", follow="face", toward="arch", face_beat=110.5,
                  subject="the whisper again, his face out of frame", side="her front",
                  why="as S4.7 from her other side, the arch's bulbs behind"),
    "S4.7c": dict(kind="fixed", loc=[3.6, -7.6, 1.35], target=[-0.6, 3.6, 4.2], lens=24, move="static",
                  framing="wide", follow="figure", subject="the string lights over the floor",
                  side="-Y half of the floor, low", lm=["string_lights"],
                  why="low and looking up: the string lights across the top of the frame, the floor's heads below "
                      "as the grade cools"),
    "S5.1": dict(kind="facing", person="follow3", phi=40, dist=3.1, height=1.5, aim="head", aim_dz=-0.05, lens=50,
                 move="static", framing="medium", follow="face", face_beat=122.0, stranger=True,
                 subject="the third dancer cuts in at her right shoulder", side="her front-right",
                 why="from her right front, so the half-transparent third dancer at her right shoulder (0.35 m "
                     "behind, 0.25 m out) reads beside her face; Lead 2 in frame"),
    "S5.8": dict(kind="orbit", track="couple", yside=-1, favour="both", az=10, dist=3.0, height=1.3, aim_z=1.05,
                 lens=50, move="track", smooth_s=1.0, framing="medium", follow="figure",
                 subject="she rejoins; the hands taken again", side="-Y side of lane 2 (in lane 1)",
                 why="two-shot as she comes back and the hands are retaken (142.4-143.4)"),
    "S5.8a": dict(kind="orbit", track="hands", yside=1, favour="both", az=0, dist=2.45, height=1.1, aim_z="hands",
                  aim_dz=0.0, lens=100, move="track", smooth_s=0.6, framing="insert", follow="part",
                  subject="their hands, the fingers beginning to run together", side="+Y side of lane 2 (in lane 3)",
                  why="close on the connection"),
    "S6.1": dict(kind="fixed", loc=[-3.2, -11.4, 2.6], target=[0.6, 2.5, 1.2], lens=28, move="pan",
                 track="follow", smooth_s=2.0, framing="wide", follow="figure",
                 subject="rotation 2: the instructor's call, the follows walking toward the lens",
                 side="the -Y end, raised", lm=["instructor"],
                 why="the reverse of S3.1: from the entrance end up the line to the instructor, who faces the lens; "
                     "the follows walk toward it"),
    "S6.2": dict(kind="orbit", track="hands", yside=-1, favour="both", az=0, dist=2.45, height=1.15, aim_z="hands",
                 aim_dz=0.0, lens=70, move="track", smooth_s=0.6, framing="insert", follow="part",
                 subject="her hand in Partner 3's", side="-Y side of lane 1 (in lane 0)",
                 why="close on the hands (her ring gone, the pale band)"),
    "S6.2a": dict(kind="fixed", loc=[-1.4, 11.3, 1.62], target=[0.3, -4.8, 1.45], lens=85, move="pan",
                  track="leads", framing="medium", follow="none", hide="near",
                  subject="along the line of leads, faces drifting",
                  side="the +Y end, along the line",
                  why="S3.2a's view reversed, from the instructor's end"),
    "S6.2b": dict(kind="fixed", loc=[-5.4, -9.9, 1.2], target=[0.4, 3.4, 1.0], lens=28, move="static",
                  framing="wide", follow="figure", subject="every couple takes hands at once",
                  side="the -Y/-X corner, at hand height", why="S3.2b's diagonal from the other corner"),
    "S6.3": dict(kind="orbit", track="couple", yside=-1, favour="lead", az=30, dist=3.0, height=1.45, aim_z=1.05,
                 lens=50, move="track", smooth_s=1.2, framing="medium", follow="figure",
                 subject="the held sugar push, Partner 3's face", side="-Y side of lane 1 (in lane 0)",
                 why="M4's S6.3 framing (over her shoulder onto the lead's face, his face is what drifts), now on the "
                     "chorus 2 the rig dances, lane-locked into lane 0"),
    "S6.4": dict(kind="orbit", track="hands", yside=1, favour="both", az=0, dist=2.45, height=1.1, aim_z="hands",
                 aim_dz=0.0, lens=100, move="track", smooth_s=0.6, framing="insert", follow="part",
                 subject="the connection, fingers fusing", side="+Y side of lane 1 (in lane 2)",
                 why="close on the hands through the held push"),
    "S6.5": dict(kind="orbit", track="feet", yside=-1, favour="both", az=-10, dist=2.5, height=0.32, aim_z="feet",
                 aim_dz=0.05, lens=60, move="track", smooth_s=0.8, framing="insert", follow="part",
                 subject="their feet: the anchor", side="-Y side of lane 1, floor level", why="as S4.3"),
    "S6.6": dict(kind="overhead", track="point", point=[0.0, -2.4, 0.0], z=9.2, lens=18, move="static",
                 framing="wide", follow="figure", subject="couples drifting off the line, from above",
                 side="overhead, wider", why="over lanes 0-4, wide enough to see couples drift (the drift is "
                 "the generation's: not_rig)"),
    "S6.7": dict(kind="fixed", loc=[-1.2, 14.4, 2.4], target=[-2.52, 5.4, 3.8], lens=28, move="static",
                 framing="wide", follow="none", subject="the exit sign flickering, far down the hall",
                 side="the stage end, looking to the door", lm=["exit_sign", "door", "clock"],
                 why="the ballroom's stage_to_door turned left until the clock at 1:00 holds the frame's left edge; "
                     "the EXIT sign small and red at the far end, the class between"),
    "S6.8": dict(kind="orbit", track="couple", yside=-1, favour="follow", az=20, dist=3.2, height=1.35, aim_z=1.1,
                 lens=50, move="track", smooth_s=1.2, framing="medium", follow="face",
                 subject="back into the push", side="-Y side of lane 1 (in lane 0)",
                 why="mid two-shot, Partner 3 near profile, her face toward the lens"),
    "S6.8a": dict(kind="facing", person="follow3", phi=12, dist=3.5, height=1.7, aim="head", aim_dz=0.0, lens=60,
                  move="track", smooth_s=1.0, framing="medium", follow="face", face_beat=193.5,
                  subject="her face over his shoulder", side="behind Partner 3",
                  why="from behind his right shoulder onto her face (the cut list's picture); see rule 3"),
    "S6.9": dict(kind="facing", person="follow3", phi=-15, dist=2.7, height=1.5, aim="head", aim_dz=0.06, lens=135,
                 aim_off_partner=0.18,
                 move="follow_face", framing="close", follow="face", toward="backroom_door", face_beat=198.0,
                 subject="Partner 3's lips at her ear, his face out of frame", side="her front",
                 lm=["backroom_door"],
                 why="lips only (question 18): his mouth at her ear, his eyes above the frame; the back-room door "
                     "ajar on the tapes deep behind, for one beat"),
    "S4.7d": dict(kind="fixed", loc=[7.789, 12.57, 1.681], target=[8.34, 12.72, 1.42], lens=68, move="static",
                  framing="insert", follow="none", req={"camcorder": "in"},
                  exempt="no dancer in frame: the camcorder (decisions 120)",
                  subject="the camcorder in the corner, its red light blinking twice",
                  side="the camcorder's front right, raised, +X/+Y corner",
                  why="decisions 120: the same camcorder as S4.7a's, from its front, close enough for the tally light "
                      "to read (its 8 mm ball is about 23 px in radius at 1280; Blender rays see it from here)"),
    "S6.9a": dict(kind="fixed", preset="prop_tapes", move="static", framing="insert", follow="none",
                  backroom_door=0.45, req={"tapes": "in"}, lm=["backroom_door"],
                  exempt="no dancer in frame: the back room through the door ajar",
                  subject="a door left ajar: shelves of labeled tapes, for one beat",
                  side="the camcorder's corner (+X/+Y), looking through the back-room door",
                  why="decisions 88: the ballroom's prop_tapes, the one place on the floor that sees the shelves "
                      "through the door's opening"),
    "S7.2a": dict(kind="fixed", loc=[-6.3, -8.4, 2.3], target=[-8.95, -8.0, 1.1], lens=62, move="static",
                  framing="insert", follow="none", exempt="no dancer in frame: a staged seated man (decisions 120)",
                  subject="a man out of focus at a corner table, writing in a notebook", side="the floor's -X/-Y corner",
                  why="decisions 120: the west corner table W0 from the floor, raised to see over the chairs to the "
                      "notebook; the figure, the notebook and the focus are the animatic's staging "
                      "(log/drafts/m5_cameras9.md)"),
    "S7.1": dict(kind="fixed", loc=[0.6, -10.4, 1.9], target=[0.0, -1.2, 4.4], lens=22, move="static",
                 framing="wide", follow="figure", subject="the 'Sponsored' banner unrolling over the floor",
                 side="the entrance end, looking up the slot", lm=["banner"],
                 why="the ballroom's prop_banner from further back and wider, so the main couple (lane 1) is in the "
                     "lower frame under the banner"),
    "S7.2": dict(kind="facing", person="follow3", phi=25, dist=2.8, height=1.5, aim="head", aim_dz=0.0, lens=75,
                 move="follow_face", framing="close", follow="face", toward="corner_table", face_beat=206.0,
                 subject="Partner 3 leans to her ear", side="her front", lm=["corner_table"],
                 why="close two-shot, the corner table (the man with the notebook, out of focus) behind them"),
    "S7.3": dict(kind="fixed", loc=[-3.2, -3.0, 1.65], target=[1.0, -9.0, 1.2], lens=32, move="pan",
                 track="lead0", framing="medium", follow="none", hide="near", req={"box": "in"},
                 subject="Partner 4 walks off the floor with a box; his follow left standing",
                 side="the middle of the floor, looking to the -Y edge",
                 why="panning with lead0 from his slot toward the floor's -Y edge, follow2 standing in lane 0"),
    "S7.4": dict(kind="fixed", loc=[5.9, -2.2, 1.75], target=[27.0, -1.55, 1.6], lens=32, move="static",
                 framing="insert", follow="none", req={"hall_window_frame": "in", "apartment_window": "in"},
                 exempt="no dancer in frame: through the window", subject="the apartment window across the street, "
                 "framed by the hall's window", side="inside the hall, 4.3 m from the street window",
                 lm=["apartment_window"],
                 why="decisions 84 C8: the hall window's frame in frame (its sides and sill), the apartment lit blue "
                     "through it; from 4.3 m back on 32 mm (the ballroom's apartment preset stood 0.95 m from the "
                     "glass on 85 mm, inside the frame)"),
    "S7.5": dict(kind="endslot", lane=1, x=5.6, dy=1.3, end="follow", height=1.45, aim_z=1.1, lens=50, move="pan",
                 track="couple", framing="medium", follow="figure",
                 subject="a sugar push; her phone on a chair at the floor's edge", side="the +X end, behind her",
                 lm=["chair_w1|chair_e1"],
                 why="along the slot from behind her, Partner 3 facing the lens; the -X perimeter's table and chairs "
                     "behind him, her phone buzzing on a chair"),
    # rig round 30: the clones (223-266.5) and the freeze (to 288); every dancer but the Follow a clone
    "S8.1": dict(kind="fixed", preset="wide_entrance", move="static", framing="wide", follow="figure",
                 subject="cloned couples fill the floor, one face", side="the entrance end",
                 why="the ballroom's wide_entrance: the full floor again, the clock and the arch"),
    "S8.2": dict(kind="fixed", loc=[-1.75, -13.4, 5.8], target=[-4.99, 5.97, 2.02], lens=28, move="static",
                 framing="wide", follow="figure", aim_search=True, req={"slot_line": "in"}, lm=["clock"], subject="the floor warps; the slot line stays crisp",
                 side="the south mezzanine", why="M4's balcony_28, as S1.2: a packed wide, camera-real (decisions 68)"),
    "S8.3": dict(kind="orbit", track="couple", yside=-1, favour="lead", az=30, dist=3.0, height=1.45, aim_z=1.05,
                 lens=50, move="track", smooth_s=1.2, framing="medium", follow="figure",
                 subject="the leads' faces melt; 'Partner 5' on her lead", side="-Y side of lane 1 (in lane 0)",
                 why="as S6.3: over her shoulder onto her lead's face (the lead clone's), the clones' leads behind"),
    "S8.3a": dict(kind="fixed", loc=[4.6, -3.6, 1.6], target=[-7.6, -2.0, 5.0], lens=35, move="static",
                  framing="medium", follow="none", subject="the mezzanine rail: rows of the same face looking down",
                  side="the +X end of the floor, looking up at the -X mezzanine",
                  why="across the floor and up at the -X rail (its watchers are not in the rig), the clones below"),
    "S8.4": dict(kind="orbit", track="follow", yside=-1, favour="follow", az=30, dist=4.0, height=1.45, aim_z=0.7,
                 lens=36, move="track", smooth_s=1.0, framing="medium", follow="figure",
                 subject="the Follow, the only stable figure, mid-turn", side="-Y side of lane 1 (in lane 0)",
                 why="M4's S8.4 camera on the real verse 4: full figures, her tuck turn (243.9-245.9) near the centre"),
    "S9.2": dict(kind="fixed", loc=[9.35, 14.25, 1.62], target=[0.0, -3.0, 1.0], lens=32, move="static",
                 framing="medium", subject_point="camcorder", follow="figure", lm=["camcorder"],
                 subject="inside, the floor keeps dancing; the camera still recording",
                 side="+X/+Y corner, behind the camcorder", why="S1.4's view over the camcorder, aimed at lane 1"),
    "S9.5": dict(kind="fixed", preset="cut_silhouette", move="static", framing="wide", follow="figure",
                 subject="lights cut; the floor freezes mid-push", side="low across the lanes toward the street "
                 "windows", why="the ballroom's cut_silhouette: the dancers against the street's glow"),
    "S9.7": dict(kind="fixed", loc=[-6.3, -3.4, 1.45], target=[9.0, 1.4, 1.9], lens=40, move="static",
                 framing="wide", follow="figure", subject="silhouettes, frozen, hands joined",
                 side="low across the lanes", why="cut_silhouette tighter (40 mm), the joined hands against the glow"),
    "S9.8": dict(kind="orbit", track="hands", yside=-1, favour="both", az=0, dist=2.45, height=1.1, aim_z="hands",
                 aim_dz=0.0, lens=100, move="static", framing="insert", follow="part",
                 subject="fused hands in the dark", side="-Y side of lane 1 (in lane 0)",
                 why="close on the frozen connection"),
    "S9.9": dict(kind="facing", person="follow3", phi=-15, dist=2.4, height=1.5, aim="head", aim_dz=0.0, lens=85,
                 move="static", framing="close", follow="face", subject="darkness; her phone's glow on her face",
                 side="her front", why="close on her frozen face for the phone's glow (break_dark stood at the "
                 "2015 lane)"),
    # the prelude's S1.3 and the door scene on their own clock (rig round 32: renders/m3/dance/door*, decisions 95)
    "S1.3": dict(kind="fixed", preset="door_coat", move="static", framing="medium", follow="figure", scene="door_s13",
                 exempt="the door scene's insert, her at the rack (decisions 84 C11)", lm=["coat_rack", "coat"],
                 subject="the Follow hangs her coat on the rack by the door", side="the floor's -Y edge, to the door",
                 why="the ballroom's door_coat on the rig's S1.3 (door_s13)"),
    "S2.6": dict(kind="fixed", loc=[8.3, -2.45, 1.65], target=[27.0, -1.5, 1.55], lens=45, move="static",
                 framing="insert", follow="none", req={"apartment_window": "in"}, lm=["hall_window"],
                 exempt="no dancer in frame: her hand on the glass (decisions 84 C11)",
                 subject="her fingertips on the fogged window; the apartment window across the street, dark and empty",
                 side="inside the +X street window", why="decisions 96 A8: the camera frames the apartment window across "
                 "the street (dark and empty in 2015) through the glass her fingertips touch (staged)"),
    "S5.2": dict(kind="fixed", loc=[6.6, -10.8, 1.7], target=[6.2, -15.98, 1.6], lens=35, move="pan", track="follow",
                 smooth_s=1.5, framing="medium",
                 follow="figure", scene="door", lm=["door_sign", "door"],
                 subject="the door sign; she passes the doorman", side="the -Y end, the door",
                 why="the ballroom's prop_door, panning with her past the doorman to the rack (door.json marks)"),
    "S5.3": dict(kind="fixed", loc=[9.6, -13.2, 3.4], target=[4.93, -15.62, 1.3], lens=76.2, move="static",
                 framing="insert", follow="part", scene="door", clear_of=["hands", "coat"],
                 exempt="the door scene's insert (decisions 84 C11)", lm=["coat", "coat_rack"],
                 subject="she lifts her coat off the rack, the envelope's corner in its pocket", side="the +X corner, raised",
                 why="decisions 115 C46: raised from the +X corner past the third dancer and over the doorman, so the coat "
                     "and the envelope show (blender ray test: coat 67% of the sampled points, envelope in 5 of 7 frames)"),
    "S5.4": dict(kind="fixed", loc=[5.25, -12.2, 2.8], target=[4.93, -15.62, 1.42], lens=49.8, move="static", framing="insert", follow="part", scene="door", clear_of=["hands", "coat"],
                 exempt="the door scene's insert (decisions 84 C11)", lm=["coat", "coat_rack"],
                 subject="she hangs it back (dust on its shoulders)", side="the hall side of the rack", why="as S5.3"),
    "S5.5": dict(kind="fixed", loc=[9.5, -15.3, 2.1], target=[5.72, -15.85, 1.22], lens=75.4, move="static",
                 framing="insert", follow="part", scene="door", clear_of=["hands", "handle"], exempt="the door scene's insert (decisions 84 C11)",
                 lm=["door"], subject="her hand on the exit door's handle; her phone buzzing in the other",
                 side="the door's +X corner, above the podium", why="along the door to the handle, so the third dancer "
                 "behind her and the leaving couple are past her hands, not in front of them, and 2 m from the doorman's mark (decisions 110 A23)"),
    "S5.6": dict(kind="fixed", loc=[9.6, -15.4, 1.7], target=[5.845, -15.291, 1.642], lens=67.6, dark_soft=True,
                 move="static", framing="close", follow="face", scene="door", face_beat=137.0, lm=["door"],
                 subject="the third dancer at her right ear", side="her left, the door's +X side",
                 why="decisions 95 Q134, 115 C45: on the rig's marks, him at her right ear (135-140), from her left so his "
                     "head is behind hers and her face reads; 2.2 m off the doorman's mark, the leaving couple and the "
                     "dark-skinned dancer by the rack (decisions 113, 117) beyond them (rule 2)"),
    "S5.7": dict(kind="fixed", loc=[9.6, -15.6, 2.6], target=[2.0, -6.0, 1.3], lens=28, move="pan", track="follow",
                 smooth_s=1.5, framing="medium", follow="figure", scene="door",
                 subject="she turns back toward the floor", side="beside the door (its +X side), looking up the hall",
                 why="from the door's side as she turns from the handle and walks back toward the floor, the floor "
                     "(the class and 2025's four couples) beyond her; 2 m off the doorman's mark (decisions 115 C45)"),
    # solve D: the final chorus and outro (rig round 31), the montage's variants at their cuts (montage.json)
    "S11.1": dict(kind="orbit", track="couple", yside=-1, favour="lead", az=30, dist=3.0, height=1.45, aim_z=1.05,
                  lens=50, move="track", smooth_s=0.8, framing="medium", follow="figure", montage=True,
                  subject="the rotation montage: a new lead every 2 counts", side="-Y side of each slot's lane",
                  why="as S6.3, over her shoulder onto each lead in turn; a camera per slot, cut with the montage"),
    "S11.2": dict(kind="orbit", track="couple", yside=-1, favour="lead", az=30, dist=3.0, height=1.45, aim_z=1.05,
                  lens=50, move="track", smooth_s=0.8, framing="medium", follow="figure", montage=True,
                  subject="the montage: lead5, then lead4 (a woman leading)", side="-Y side of each slot's lane",
                  why="as S11.1"),
    "S11.3": dict(kind="orbit", track="couple", yside=-1, favour="lead", az=30, dist=3.0, height=1.45, aim_z=1.05,
                  lens=50, move="track", smooth_s=0.8, framing="medium", follow="figure", montage=True,
                  subject="a lead mid-drift (Lead 1)", side="-Y side of the slot's lane", why="as S11.1"),
    "S11.4": dict(kind="overhead", track="couple", z=8.75, lens=24, move="track", smooth_s=2.0, framing="wide",
                  follow="inview", follow_share=0.9, follow_hard=True, req={"slot_line": "in"}, subject="overhead: the slot", side="overhead",
                  why="over the main couple's own slot (lane 1), the slot line the picture names (decisions 101); "
                      "tracking the couple so its keys hold her (decisions 106 C36)"),
    "S11.6": dict(kind="fixed", loc=[4.45, -13.75, 1.55], target=[4.9, -15.63, 1.35], lens=45, move="static",
                  framing="insert", follow="none", lm=["coat", "coat_rack"], exempt="no dancer in frame: her coat "
                  "(decisions 84 C11)", subject="her coat on the rack, thick with dust", side="the -Y end",
                  why="a close of the coat where A20 moved it (decisions 103, 114 A30); the envelope's corner at its "
                      "pocket in frame, the dust staged"),
    "S11.6a": dict(kind="orbit", track="couple", yside=-1, favour="lead", az=30, dist=3.0, height=1.45, aim_z=1.05,
                   lens=50, move="track", smooth_s=0.8, framing="medium", follow="figure", montage=True,
                   subject="the montage again (Lead 2, lane 6's lead)", side="-Y side of each slot's lane",
                   why="as S11.1"),
    "S11.7": dict(kind="fixed", loc=[-1.75, -13.4, 5.8], target=[-4.99, 5.97, 2.02], lens=28, move="static",
                  framing="wide", follow="figure", lm=["clock"], subject="the whole floor in unison as the choir swells",
                  side="the south mezzanine", why="M4's balcony_28, as S1.2 and S8.2: camera-real (decisions 68)"),
    "S11.7a": dict(kind="fixed", preset="mezzanine_down", move="static", framing="wide", follow="figure",
                   subject="the floor in unison, every couple the same couple", side="the -X mezzanine",
                   why="the ballroom's mezzanine_down"),
    "S11.8": dict(kind="facing", person="follow3", phi=-10, dist=2.7, height=1.5, aim="head", aim_dz=0.04, lens=135,
                  aim_off_partner=0.18, move="static", framing="close", follow="face", face_beat=351.0,
                  provisional="rig round 34 changes the reel at 348 (decisions 102 Q136): re-run after it",
                  subject="a lead's lips at her ear (the reel to her ear)", side="her front",
                  why="a static close on the reel's held compression, his face toward her right ear"),
    "S11.8a": dict(kind="fixed", loc=[0.504, -9.881, 3.663], target=[-0.003, -5.058, 0.863], lens=250, move="static",
                   framing="insert", follow="none", hide="none", exempt="no dancer's face in frame: his hip and pocket "
                   "(decisions 120)", subject="folded notes spilling from his pocket, all unopened",
                   side="-Y of lane 1, raised (S11.8's side)", why="decisions 120: his right hip pocket, 20 of 20 frames clear in "
                   "the raster, no face in frame; a long lens from where the crew's 2 m holds; the notes are staged "
                   "(log/drafts/m5_cameras9.md)"),
    "S12.1": dict(kind="fixed", loc=[2.437, -6.701, 1.35], target=[-0.206, -4.863, 1.35], lens=33.3, move="static",
                  framing="medium", follow="face", clear_crowd=True, subject="a slow sugar push",
                  side="-Y of lane 1, eye level (S11.8's side)",
                  why="the coordinator's re-render notes (C60, candidate A of scratch/m5_s12_1_candidates): his mouth outside "
                      "her 13 cm outline from 7079 to 7100, both heads in frame, her face from 7110; the crew's clones cleared"),
    "S12.2": dict(kind="orbit", track="couple", yside=-1, favour="follow", az=25, dist=4.2, height=1.4, aim_z=1.0,
                  lens=40, move="static", framing="medium", follow="figure",
                  subject="she anchors at the end of the slot", side="-Y side of lane 1",
                  why="full figures, static, as she reaches the slot's end"),
    "S12.2a": dict(kind="orbit", track="hands", yside=1, favour="both", az=0, dist=2.45, height=1.15, aim_z="hands",
                   aim_dz=0.0, lens=100, move="static", framing="insert", follow="part",
                   subject="her hand in the lead's; his face changes on every beat above it", side="+Y side of lane 1",
                   why="close on the held connection"),
    "S12.3": dict(kind="fixed", loc=[-4.0, -3.6, 1.6], target=[6.0, -4.72, 1.5], lens=45, move="static",
                  framing="medium", follow="figure", aim_search=True, req={"apartment_window": "in"},
                  subject="the freeze: her hand fused to whoever is there; the blue window across the street still lit",
                  side="lane 1's -X end, through the couple to the street window",
                  why="the frozen couple in the foreground and, through the +X street window, the apartment's blue "
                      "light still on (the guardrail: lit to the end)"),
    "S7.6": dict(kind="facing", person="follow3", phi=-20, dist=2.4, height=1.32, aim="head", aim_dz=0.05, lens=100,
                 move="follow_face", framing="close", follow="face", face_beat=221.0,
                 subject="her face, lit blue from below", side="her front, low",
                 why="close, just under her eyeline: the blue light from below (staged at the render)"),
}

# paper: intent, a stand-in camera, stand-in positions; "pending rig" until the rig covers them
PAPER = {
    "S9.1": dict(loc=[34.0, -4.0, 2.2], target=[10.2, -1.0, 4.0], lens=35, framing="wide",
                 subject="the hall from outside, rain on the windows", side="the street (+X)", move="static",
                 exempt="no dancer in frame", pending="the exterior (ballroom.exterior)"),
    "S9.3": dict(framing="wide", subject="a windowless building on the horizon", side="outside", move="static",
                 exempt="no dancer in frame", pending="an exterior not built (the data centre on the horizon)"),
    "S9.4": dict(framing="wide", subject="the building's lights pulse with the bass", side="outside",
                 move="static", exempt="no dancer in frame", pending="as S9.3"),
    "S9.6": dict(preset="dj_face", framing="medium", subject="the DJ's face lit green by the status page",
                 side="the floor below the stage", move="static", lm=["dj_booth"], exempt="the DJ alone",
                 pending="the DJ (not cast)"),
    "S10.1": dict(preset="folding_chair", framing="medium", subject="the bridge: a clean vector chair (rendered)",
                  side="the slot's -X edge", move="static", lm=["folding_chair"], exempt="no generated picture",
                  pending="overlay only (Remotion)"),
    "S10.2": dict(framing="close", subject="the rendered figure's hands tremble", side="—", move="static",
                  exempt="no generated picture", pending="overlay only"),
    "S10.3": dict(framing="medium", subject="the rendered figure answers a phone", side="—", move="static",
                  exempt="no generated picture", pending="overlay only"),
    "S10.4": dict(framing="insert", subject="her laced dance shoes (rendered)", side="—", move="static",
                  exempt="no generated picture", pending="overlay only"),
    "S10.5": dict(framing="insert", subject="her foot taps 1, 2 (rendered)", side="—", move="static",
                  exempt="no generated picture", pending="overlay only"),
    "S10.6": dict(framing="insert", subject="a generated hand reaches into the clean frame, palm up", side="—",
                  move="static", exempt="a hand alone", pending="the hand: a still through route (b)"),
    "S11.5": dict(preset="prop_door", framing="medium", subject="the exit door at the end of a corridor that "
                  "wasn't there", side="the -Y end", move="static", lm=["door", "exit_sign"],
                  exempt="no dancer in frame", pending="the corridor (a set change not built)"),
    "S12.4": dict(framing="insert", subject="the end card", side="—", move="static", exempt="no picture",
                  pending="overlay only"),
}
# the plan's lettered inserts and the list's shots, every one placed
ALL_SHOTS = []
for _s in SEQ["shots"]:
    if _s not in EDIT_INSERTS:
        ALL_SHOTS.append(_s)
        ALL_SHOTS += [k for k, e in EDIT_INSERTS.items() if e["from"] == _s]


# ---------------------------------------------------------------- the camera from a spec


def mean_facing(k18s):
    """Horizontal facing (unit 2-vector) of a person over frames: nose ahead of the ears' midpoint."""
    v = np.array([k[0, :2] - (k[16, :2] + k[17, :2]) / 2 for k in k18s]).mean(0)
    return v / (np.linalg.norm(v) + 1e-9)


def head_c(k):
    return (k[16] + k[17]) / 2


def track_points(spec, P, main, frames_rf, R):
    """The tracked point per frame (n x 3) for a spec, and the subject people (for the hidden rule)."""
    fol, lead = main
    tr = spec.get("track", "couple")
    who = [fol, lead]
    pts = []
    for k, rf in enumerate(frames_rf):
        kf, kl = P[fol][k], P[lead][k]
        if tr == "couple":
            p = (M4.pelvis(kf[None])[0] + M4.pelvis(kl[None])[0]) / 2
        elif tr == "follow":
            p = M4.pelvis(kf[None])[0]
        elif tr == "lead":
            p = M4.pelvis(kl[None])[0]
        elif tr == "hands":
            p = (kf[4] + kf[7] + kl[4] + kl[7]) / 4
        elif tr == "feet":
            p = (kf[10] + kf[13] + kl[10] + kl[13]) / 4
        elif tr == "heads":
            p = (head_c(kf) + head_c(kl)) / 2
        elif tr == "lanes34":
            p = np.mean([M4.pelvis(P[n][k][None])[0] for n in (fol, lead, "lead4", spec["_l4f"])], 0)
        elif tr == "instructor_line":
            p = np.array([0.0, 2.0, 1.0])
        elif tr == "leads":
            p = np.mean([M4.pelvis(P[f"lead{i}"][k][None])[0] for i in range(7)], 0)
        elif tr == "point":
            p = np.array(spec["point"], float)
        elif tr in P:
            p = M4.pelvis(P[tr][k][None])[0]
            who = [tr]
        else:
            raise SystemExit(f"track {tr}?")
        pts.append(p)
    if tr == "lanes34":
        who = [fol, lead, "lead4", spec["_l4f"]]
    return np.array(pts), who


def aim_height(spec, P, main):
    a = spec.get("aim_z", 1.1)
    if isinstance(a, (int, float)):
        return float(a)
    fol, lead = main
    zs = []
    for k in range(len(P[fol])):
        kf, kl = P[fol][k], P[lead][k]
        zs.append({"hands": (kf[4, 2] + kf[7, 2] + kl[4, 2] + kl[7, 2]) / 4,
                   "feet": (kf[10, 2] + kf[13, 2] + kl[10, 2] + kl[13, 2]) / 4,
                   "head": (head_c(kf)[2] + head_c(kl)[2]) / 2}[a])
    return float(np.mean(zs)) + spec.get("aim_dz", 0.0)


def overhead_matrix(loc, rot_z=0.0):
    M = np.eye(4)
    c, s = math.cos(math.radians(rot_z)), math.sin(math.radians(rot_z))
    M[:3, 0] = [c, s, 0.0]
    M[:3, 1] = [-s, c, 0.0]
    M[:3, 2] = [0.0, 0.0, 1.0]
    M[:3, 3] = loc
    return M


def drift_noise(n, sid, amp):
    """Handheld drift: a smooth random walk (seeded: config/seeds.json, the shot's name as the stream)."""
    rng = np.random.default_rng([SEED, zlib.crc32(sid.encode())])
    w = rng.normal(size=(n + 60, 6))
    k = np.ones(31) / 31
    sm = np.stack([np.convolve(w[:, j], k, "same") for j in range(6)], 1)[30:30 + n]
    sm /= (np.abs(sm).max(0) + 1e-9)
    return sm * amp


def in_frame(px, z, size, margin=0.03):
    W, H = size
    return (z > 0.05) & (px[:, 0] >= margin * W) & (px[:, 0] < (1 - margin) * W) & (px[:, 1] >= margin * H) & \
        (px[:, 1] < (1 - margin) * H)


def through_window(loc, pt):
    """The apartment across the street seen from inside only through a +X street window's opening."""
    x0 = 10.15
    if loc[0] >= x0 or pt[0] <= x0:
        return True
    t = (x0 - loc[0]) / (pt[0] - loc[0])
    y, z = loc[1] + t * (pt[1] - loc[1]), loc[2] + t * (pt[2] - loc[2])
    zr = STREET_WINDOWS["z"]
    return zr[0] <= z <= zr[1] and any(abs(y - wy) <= STREET_WINDOWS["width"] / 2 for wy in STREET_WINDOWS["E"])


BACKROOM = {"x": 10.0, "y": (13.95, 14.85), "z": (0.2, 2.25)}     # the back-room door's opening (props.backroom_door)


def through_door(loc, pt):
    """The tapes (in the back room, x 12) seen only through the back-room door's opening in the +X wall at x 10."""
    x0 = BACKROOM["x"]
    if loc[0] >= x0 or pt[0] <= x0:
        return True
    t = (x0 - loc[0]) / (pt[0] - loc[0])
    y, z = loc[1] + t * (pt[1] - loc[1]), loc[2] + t * (pt[2] - loc[2])
    return BACKROOM["y"][0] <= y <= BACKROOM["y"][1] and BACKROOM["z"][0] <= z <= BACKROOM["z"][1]


def dyn_points(sh, k):
    """Landmarks that move: Partner 4's box (verse3/box.json), the main couple's own slot line (decisions 101)."""
    d = {}
    f = sh["frames"][k]
    box = RIG_CACHE["R"]["box"] if RIG_CACHE.get("R") else {}
    if box:
        near = min(box, key=lambda x: abs(x - f))
        if abs(near - f) <= 2:
            d["box"] = tuple(box[near])
    if sh["spec"].get("_slot_line"):
        d["slot_line"] = sh["spec"]["_slot_line"]
    return d


def landmarks_seen(M, lens, size=TAKE, names=None, P_inst=None, dyn=None):
    out = {}
    pts = dict(LANDMARKS)
    pts.update(dyn or {})
    if P_inst is not None:
        pts["instructor"] = tuple(P_inst)
    for k in (pts if names is None else names):
        if "|" in k:
            alts = k.split("|")
            out[k] = any(landmarks_seen(M, lens, size, [x], P_inst).get(x, False) for x in alts)
            continue
        if k not in pts:
            continue
        pp = pts[k] if isinstance(pts[k], list) else [pts[k]]
        px, z = M4.project(np.array(pp, float), M, lens, size)
        ok = bool(in_frame(px, z, size).all())
        if ok and k == "apartment_window":
            ok = through_window(M[:3, 3], pts[k])
        if ok and k == "tapes":
            ok = through_door(M[:3, 3], pts[k])
        out[k] = ok
    return out


def search_facing(spec, P, who, names, n):
    """facing: the phi (degrees from her facing, nearest the spec's) and distance (the spec's, x1.25, x1.5, the lens
    scaled to keep her size) whose camera keeps the crew's 2 m from everyone it doesn't hide (M4's rule), sees her face
    at both keys (under 80 degrees, unless the spec wants her from behind) and holds the `toward` landmark in frame at
    the middle frame; failing all of them, the one nearest."""
    base, d0, l0 = spec["phi"], spec["dist"], spec["lens"]
    W, H = TAKE
    best, bestscore = None, 1e18
    person = spec["person"]
    for dm in spec.get("_dms", (1.0, 1.1, 1.25, 1.5)):
        for dphi in sorted(range(-90, 91, 5), key=abs):
            s2 = dict(spec, phi=base + dphi, dist=d0 * dm, lens=round(l0 * dm, 1))
            mats, _ = facing_mats(s2, P, who, n)
            sub = list(range(0, n, 3)) + [n - 1]
            hid = hidden_people(mats[sub], s2["lens"], {k: v[sub] for k, v in P.items()}, names, who)
            crew = min((float(np.linalg.norm(P[m][k, [8, 10, 11, 13], :2] - mats[k][:3, 3][:2], axis=1).min())
                        for m in names if m not in hid and not (spec.get("clear_crowd") and META[m]["crowd"])
                        for k in sub if np.isfinite(P[m][k, 0, 0])), default=99.0)
            pen = max(0.0, CREW_M + 0.15 - crew) * 5000     # a margin for the check's denser frames
            pen += 0 if all(inside_hall(mats[k][:3, 3]) for k in sub) else 20000
            if not spec.get("from_behind"):
                for k in (0, n - 1):
                    a = head_measure(P[person][k], mats[k], s2["lens"])["face_deg"]
                    pen += max(0.0, a - 80) * 10
                    if spec.get("key_face_max") and a > spec["key_face_max"]:
                        pen += 8000 + (a - spec["key_face_max"]) * 50     # her face at the key over the motif
            for k in (0, n - 1):
                dk, back = False, 0
                for m in names:
                    if m in hid or m == person or not np.isfinite(P[m][k, 0, 0]):
                        continue
                    hm = head_measure(P[m][k], mats[k], s2["lens"])
                    if hm["z"] <= 0.3 or not (0 <= hm["px"][0] < W and 0 <= hm["px"][1] < H):
                        continue
                    if META[m]["dark"] and (not META[m]["crowd"] or hm["r"] >= 20):
                        dk = True
                    if hm["face_deg"] > BEHIND_DEG and is_flag_person(m, spec.get("_bmid", 0)) and hm["r"] >= 20:
                        back += 1
                pen += (0 if dk or spec.get("exempt") or spec.get("dark_soft") else 3000) + 60 * back
            if spec.get("toward"):
                px, z = M4.project(np.array([LANDMARKS[spec["toward"]]], float), mats[n // 2], s2["lens"], TAKE)
                pen += (max(0.0, abs(px[0, 0] - W / 2) - 0.45 * W) + max(0.0, abs(px[0, 1] - H / 2) - 0.45 * H)
                        if z[0] > 0 else 5000)
            for rq in spec.get("req", {}):
                pen += 0 if landmarks_seen(mats[n // 2], s2["lens"], TAKE, [rq]).get(rq) else 2000
            score = pen + abs(dphi) * 0.5 + (dm - 1) * 20
            if pen == 0:
                return base + dphi, d0 * dm, round(l0 * dm, 1)
            if score < bestscore:
                best, bestscore = (base + dphi, d0 * dm, round(l0 * dm, 1)), score
    return best


def facing_mats(spec, P, who, n):
    person = spec["person"]
    ks = P[person]
    fb = spec.get("_face_k")
    sel = ks if fb is None else ks[max(0, fb - 6):fb + 7]
    f2 = mean_facing(sel)
    phi = math.radians(spec["phi"])
    # +phi toward her right: her right is the facing rotated -90 degrees (z up)
    c, s = math.cos(-phi), math.sin(-phi)
    d2 = np.array([c * f2[0] - s * f2[1], s * f2[0] + c * f2[1]])
    hc = np.array([head_c(k) for k in ks])
    if spec.get("move") == "follow_face":
        # a Steadicam round with her: the camera keeps its angle to her smoothed facing (the whip's turn, her spin)
        fv = np.array([k[0, :2] - (k[16, :2] + k[17, :2]) / 2 for k in ks])
        fv = M4.smooth(fv / (np.linalg.norm(fv, axis=1, keepdims=True) + 1e-9), FPS, spec.get("smooth_s", 0.8))
        fv /= np.linalg.norm(fv, axis=1, keepdims=True) + 1e-9
        D2 = np.stack([c * fv[:, 0] - s * fv[:, 1], s * fv[:, 0] + c * fv[:, 1]], 1)
        hcs = np.concatenate([M4.smooth(hc[:, :2], FPS, spec.get("smooth_s", 0.8)), hc[:, 2:]], 1)
    else:
        D2 = np.repeat(d2[None], n, 0)
    if spec.get("move", "static") in ("static", "follow_face") and spec.get("move") != "follow_face":
        hcs = np.repeat(hc.mean(0)[None], n, 0)
    elif spec.get("move") != "follow_face":
        hcs = np.concatenate([M4.smooth(hc[:, :2], FPS, spec.get("smooth_s", 1.0)), hc[:, 2:]], 1)
    zaim = hc[:, 2].mean() + spec.get("aim_dz", 0.0)
    mats = []
    for k in range(n):
        loc = np.array([hcs[k, 0] + D2[k, 0] * spec["dist"], hcs[k, 1] + D2[k, 1] * spec["dist"], spec["height"]])
        tgt = np.array([hcs[k, 0], hcs[k, 1], zaim])
        if spec.get("aim_off_partner"):
            pv = spec["_partner_head"][k] - hc[k]
            pv[2] = 0.0
            pv /= np.linalg.norm(pv) + 1e-9
            tgt = tgt - pv * spec["aim_off_partner"]
        if spec.get("offset_deg"):
            # over a shoulder: the aim swung off the person toward the frame's other side
            v = tgt - loc
            a = math.radians(spec["offset_deg"])
            v[:2] = [math.cos(a) * v[0] - math.sin(a) * v[1], math.sin(a) * v[0] + math.cos(a) * v[1]]
            tgt = loc + v
        if spec.get("toward") and spec.get("toward_split"):
            L = np.array(LANDMARKS[spec["toward"]], float)
            v1 = (tgt - loc) / np.linalg.norm(tgt - loc)
            v2 = (L - loc) / np.linalg.norm(L - loc)
            v = v1 * (1 - spec["toward_split"]) + v2 * spec["toward_split"]
            tgt = loc + v / np.linalg.norm(v) * np.linalg.norm(tgt - loc)
        mats.append(M4.look_at(loc, tgt))
    return np.array(mats), d2


def inside_hall(loc, margin=0.4):
    ix, iy = WORLD["hall"]["interior_x"], WORLD["hall"]["interior_y"]
    return ix[0] + margin <= loc[0] <= ix[1] - margin and iy[0] + margin <= loc[1] <= iy[1] - margin


def aim_search(spec, loc, tgt0, lens):
    """A fixed camera's aim turned (yaw, pitch) and its lens widened (to 0.75x) until every required landmark is in
    frame, nearest the spec's aim; the plan's other landmarks kept where they can be."""
    dyn = {"slot_line": spec["_slot_line"]} if spec.get("_slot_line") else {}
    v = np.asarray(tgt0, float) - loc
    r_ = np.linalg.norm(v)
    yaw0, pit0 = math.atan2(v[1], v[0]), math.asin(v[2] / r_)
    req = list(spec.get("req", {}))
    lm = [x for x in spec.get("lm", []) if x not in req]
    best = None
    for lm_scale in (1.0, 0.86, 0.75, 0.65):
        L_ = round(lens * lm_scale, 1)
        for dy in sorted(np.arange(-30, 30.1, 1.5), key=abs):
            for dp in sorted(np.arange(-45, 15.1, 1.5), key=abs):
                yw, pt = yaw0 + math.radians(dy), pit0 + math.radians(dp)
                t = loc + r_ * np.array([math.cos(pt) * math.cos(yw), math.cos(pt) * math.sin(yw), math.sin(pt)])
                M = M4.look_at(loc, t)
                seen = landmarks_seen(M, L_, TAKE, req + lm, dyn=dyn)
                if not all(seen.get(x) for x in req):
                    continue
                score = (-sum(bool(seen.get(x)) for x in lm), lm_scale != 1.0, abs(dy) + abs(dp))
                if best is None or score < best[0]:
                    best = (score, t, L_)
        if best is not None and best[0][0] == -len(lm):
            break
    if best is None:
        return np.asarray(tgt0, float), lens, False
    return best[1], best[2], True


def camera_path(sid, spec, P, main, frames_rf, R):
    """The camera matrices (n x 4 x 4) for a spec over the shot's frames."""
    n = len(frames_rf)
    kind = spec["kind"]
    fol, lead = main
    who = [fol, lead]
    if spec.get("montage") and any(spec.get("_slot_lead") or []):
        # the montage: a camera per slot on that slot's couple (her lead changes at each cut; montage.json)
        sl = [x or lead for x in spec["_slot_lead"]]
        mats_all, k0 = [], 0
        for k in range(1, n + 1):
            if k == n or sl[k] != sl[k0]:
                sub = {nm: A[k0:k] for nm, A in P.items()}
                s2 = {kk: vv for kk, vv in spec.items() if kk not in ("montage", "_slot_lead")}
                m_, _ = camera_path(sid, s2, sub, (fol, sl[k0]), frames_rf[k0:k], R)
                spec["lens"] = s2["lens"]
                if s2.get("_cam_lane_y") is not None:
                    for nm, A in sub.items():
                        if nm in (fol, sl[k0]) or META[nm]["crowd"] or nm == "instructor":
                            continue
                        y = A[:, [8, 11], 1]
                        y = y[np.isfinite(y)]
                        if len(y) and abs(float(np.median(y)) - s2["_cam_lane_y"]) < 0.8:
                            spec.setdefault("hide_also", [])
                            if nm not in spec["hide_also"]:
                                spec["hide_also"].append(nm)
                mats_all.append(m_)
                k0 = k
        spec["_slot_segments"] = sorted(set(sl), key=sl.index)
        return np.concatenate(mats_all), [fol] + sorted(set(sl))
    if kind == "fixed":
        if spec.get("preset"):
            B = BALL["cameras"][spec["preset"]]
            spec.setdefault("loc", B["loc"])
            spec.setdefault("target", B.get("target"))
            spec.setdefault("lens", B["lens"])
        loc = np.array(spec["loc"], float)
        tgt0 = np.array(spec["target"], float)
        if spec.get("aim_search"):
            tgt0, spec["lens"], spec["_aim_found"] = aim_search(spec, loc, tgt0, spec["lens"])
            spec["target"] = [round(float(v), 3) for v in tgt0]
            spec["aim_search"] = False
        if spec.get("move") == "pan" and spec.get("track") not in (None, "instructor_line"):
            pts, who = track_points(spec, P, main, frames_rf, R)
            sm = M4.smooth(pts[:, :2], FPS, spec.get("smooth_s", 1.5))
            # pan: the aim follows the tracked point's floor position, from the spec's target's direction and height
            mats = []
            off = tgt0[:2] - sm.mean(0)
            for k in range(n):
                t = np.array([sm[k, 0] + off[0] * 0.0, sm[k, 1] + off[1] * 0.0, tgt0[2]])
                # keep the spec's framing: the aim's direction from the camera eased 70% toward the tracked point
                d0 = (tgt0 - loc) / np.linalg.norm(tgt0 - loc)
                d1 = (t - loc) / np.linalg.norm(t - loc)
                d = 0.3 * d0 + 0.7 * d1
                mats.append(M4.look_at(loc, loc + d / np.linalg.norm(d) * 10))
            return np.array(mats), who
        M = M4.look_at(loc, tgt0)
        if spec.get("move") == "drift":
            nz = drift_noise(n, sid, spec.get("drift_m", 0.03))
            return np.array([M4.look_at(loc + nz[k, :3], tgt0 + nz[k, 3:] * 3) for k in range(n)]), who
        return np.repeat(M[None], n, 0), who
    if kind == "overhead":
        pts, who = track_points(spec, P, main, frames_rf, R)
        if spec.get("move") == "static":
            c = pts.mean(0)
            M = overhead_matrix([c[0], c[1], spec["z"]], spec.get("rot_z", 0.0))
            return np.repeat(M[None], n, 0), who
        sm = M4.smooth(pts[:, :2], FPS, spec.get("smooth_s", 1.5))
        return np.array([overhead_matrix([p[0], p[1], spec["z"]], spec.get("rot_z", 0.0)) for p in sm]), who
    if kind == "arc":
        # a slow arc round the couple (S12.1, decisions 124 A36): from az0 to az1 (degrees from +X, the couple's centre),
        # eased, so the Follow isn't covered as she turns round him; the rest as orbit's track
        pf = np.array([M4.pelvis(P[fol][k][None])[0] for k in range(n)])
        pl = np.array([M4.pelvis(P[lead][k][None])[0] for k in range(n)])
        tgt = M4.smooth(((pf + pl) / 2)[:, :2], FPS, spec.get("smooth_s", 1.2))
        mats = []
        for k in range(n):
            t = k / max(n - 1, 1)
            az = math.radians(spec["az0"] + (spec["az1"] - spec["az0"]) * t * t * (3 - 2 * t))
            loc = np.array([tgt[k, 0] + spec["dist"] * math.cos(az), tgt[k, 1] + spec["dist"] * math.sin(az), spec["height"]])
            mats.append(M4.look_at(loc, np.array([tgt[k, 0], tgt[k, 1], spec.get("aim_z", 1.15)])))
        return np.array(mats), [fol, lead]
    if kind == "orbit":
        pts, who = track_points(spec, P, main, frames_rf, R)
        pf = np.array([M4.pelvis(P[fol][k][None])[0] for k in range(n)])
        pl = np.array([M4.pelvis(P[lead][k][None])[0] for k in range(n)])
        tgt = M4.smooth(pts[:, :2], FPS, spec.get("smooth_s", 1.2))
        s_lead = float(np.sign(np.mean(pl[:, 0] - pf[:, 0])) or 1.0)
        fav = spec.get("favour", "follow")
        s = s_lead if fav in ("follow", "both") else -s_lead
        az = math.radians(spec["az"])
        ys = spec.get("yside", -1)
        if spec.get("lane_lock", True) and abs(math.cos(az)) > 0.3:
            # the camera stands in a lane (the next one over by default, its couple hidden, M4's way), never between
            # lanes: the distance set so the lens lands on that lane's line, the lens scaled to keep the framing
            ly = min(LANE_Y, key=lambda y: abs(y - pf[:, 1].mean()))
            gap = abs(ly + ys * 2.4 * spec.get("lanes_over", 1) - tgt[:, 1].mean())
            d_new = gap / abs(math.cos(az))
            spec["_dist_spec"], spec["_lens_spec"] = spec["dist"], spec["lens"]
            spec["lens"] = round(spec["lens"] * d_new / spec["dist"], 1)
            spec["dist"] = round(d_new, 3)
            spec["_cam_lane_y"] = ly + ys * 2.4 * spec.get("lanes_over", 1)
        off = np.array([s * math.sin(az), ys * math.cos(az)]) * spec["dist"]
        zaim = aim_height(spec, P, main)
        if spec.get("move") == "static":
            tgt = np.repeat(tgt.mean(0)[None], n, 0)
        mats = []
        for t in tgt:
            loc = np.array([t[0] + off[0], t[1] + off[1], spec["height"]])
            aim = np.array([t[0], t[1], zaim])
            if spec.get("toward") and spec.get("toward_split"):
                L = np.array(LANDMARKS[spec["toward"]], float)
                v1 = (aim - loc) / np.linalg.norm(aim - loc)
                v2 = (L - loc) / np.linalg.norm(L - loc)
                v = v1 * (1 - spec["toward_split"]) + v2 * spec["toward_split"]
                aim = loc + v / np.linalg.norm(v) * np.linalg.norm(aim - loc)
            mats.append(M4.look_at(loc, aim))
        mats = np.array(mats)
        if spec.get("move") == "drift":
            nz = drift_noise(n, sid, spec.get("drift_m", 0.03))
            mats = np.array([M4.look_at(m[:3, 3] + nz[k, :3], [tgt[k, 0], tgt[k, 1], zaim] + nz[k, 3:])
                             for k, m in enumerate(mats)])
        spec["_side_along_slot"] = int(s)
        return mats, who
    if kind == "endslot":
        pts, who = track_points(spec, P, main, frames_rf, R)
        pf = np.array([M4.pelvis(P[fol][k][None])[0] for k in range(n)])
        pl = np.array([M4.pelvis(P[lead][k][None])[0] for k in range(n)])
        e = spec["end"]
        if e in ("lead", "follow"):
            sx = float(np.sign(np.mean((pl if e == "lead" else pf)[:, 0] - (pf if e == "lead" else pl)[:, 0])) or 1)
        else:
            sx = float(e)
        lane = spec["lane"]
        ly = np.interp(lane, range(7), LANE_Y)
        loc = np.array([sx * spec["x"], ly + spec.get("dy", 0.0), spec["height"]])
        sm = M4.smooth(pts[:, :2], FPS, spec.get("smooth_s", 1.5))
        zaim = aim_height(spec, P, main)
        if spec.get("move") == "static":
            sm = np.repeat(sm.mean(0)[None], n, 0)
        spec["_end_x_sign"] = int(sx)
        return np.array([M4.look_at(loc, [p[0], p[1], zaim]) for p in sm]), who
    if kind == "line":
        # static on the line from a landmark through the subject's mean point, `dist` beyond it (decisions 84 C13)
        pts, who = track_points(spec, P, main, frames_rf, R)
        c = pts.mean(0)
        L = np.array(LANDMARKS[spec["toward"]], float)
        u = c[:2] - L[:2]
        u /= np.linalg.norm(u)
        a = math.radians(spec.get("off_deg", 0.0))
        u = np.array([math.cos(a) * u[0] - math.sin(a) * u[1], math.sin(a) * u[0] + math.cos(a) * u[1]])
        zaim = aim_height(spec, P, main)
        loc = np.array([c[0] + u[0] * spec["dist"], c[1] + u[1] * spec["dist"], spec["height"]])
        M = M4.look_at(loc, [c[0], c[1], zaim])
        return np.repeat(M[None], n, 0), who
    if kind == "facing":
        who = sorted({spec["person"], fol, lead})
        partner = lead if spec["person"] == fol else fol
        spec["_partner_head"] = np.array([head_c(P[partner][k]) for k in range(n)])
        if spec.get("search", True):
            spec["_spec_phi_dist_lens"] = [spec["phi"], spec["dist"], spec["lens"]]
            spec["phi"], spec["dist"], spec["lens"] = search_facing(spec, P, who, list(P), n)
            spec["_phi_searched"] = spec["phi"]
        mats, _ = facing_mats(spec, P, who, n)
        return mats, who
    raise SystemExit(kind)


# ---------------------------------------------------------------- the hidden rule (M4's), the raster, the measures


def hidden_people(mats, lens, P, names, who, sub_pts=None):
    """M4's rule: anyone with a body joint inside the frame (10% margin) nearer the camera than the subject by over
    0.6 m, or within 1.2 m of the lens, at any frame. The subject: its people's pelvises (or sub_pts, a prop)."""
    W, H = TAKE
    hid = []
    near_only = who is names
    for n in names:
        if n in who and not near_only:
            continue
        for k in range(0, len(mats), 2):
            M = mats[k]
            px, z = M4.project(P[n][k, :18], M, lens, TAKE)
            if near_only:
                zc = np.array([1e9])
            else:
                sp = np.vstack([M4.pelvis(P[w][k][None])[0] for w in who]) if sub_pts is None else sub_pts[k][None]
                _, zc = M4.project(sp, M, lens, TAKE)
            inside = (z > 0.05) & (px[:, 0] > -0.1 * W) & (px[:, 0] < 1.1 * W) & (px[:, 1] > -0.1 * H) & \
                (px[:, 1] < 1.1 * H)
            close = np.linalg.norm(P[n][k, :18] - M[:3, 3], axis=1) < 1.2
            if close.any() or (not near_only and (inside & (z < zc.min() - 0.6)).any()):
                hid.append(n)
                break
    return hid


SEGS = [("c", 1, 0.06), (1, "p", 0.15), (2, 5, 0.07), (8, 11, 0.10), (2, 3, 0.05), (3, 4, 0.045), (5, 6, 0.05),
        (6, 7, 0.045), (8, 9, 0.08), (9, 10, 0.06), (11, 12, 0.08), (12, 13, 0.06)]
SPH = [(4, 0.055), (7, 0.055), (10, 0.06), (13, 0.06)]


def raster(Pk, names, M, lens, ib_out=None):
    """A capsule z-buffer of everyone drawn at 320x176: per person their visible pixels, their in-frame pixels, and
    their head disc's visible pixels (x16 for 1280x704 pixels)."""
    W, H = TAKE[0] // RS, TAKE[1] // RS
    zb = np.full((H, W), np.inf)
    ib = np.full((H, W), -1, np.int16)
    masks, hmasks = [], []
    f = lens / M4.SENSOR * W
    Mi = np.linalg.inv(M)
    for pid, n in enumerate(names):
        k = Pk[n]
        mask = np.zeros((H, W), bool)
        hmask = np.zeros((H, W), bool)
        # cull: anyone absent (off the floor: NaN), behind the lens or wholly outside the frame draws nothing
        pc0 = ((k[8] + k[11]) / 2) @ Mi[:3, :3].T + Mi[:3, 3]
        if not np.isfinite(pc0).all() or -pc0[2] < 0.1 and np.linalg.norm(pc0) > 2.5:
            masks.append(mask)
            hmasks.append(hmask)
            continue
        z0 = max(-pc0[2], 0.1)
        u0 = W / 2 + f * pc0[0] / z0
        v0 = H / 2 - f * pc0[1] / z0
        reach = 1.4 * f / z0
        if -pc0[2] > 0.1 and (u0 < -reach or u0 > W + reach or v0 < -reach or v0 > H + reach):
            masks.append(mask)
            hmasks.append(hmask)
            continue
        pts = {i: k[i] for i in range(18)}
        pts["c"] = head_c(k)
        pts["p"] = (k[8] + k[11]) / 2
        prims = [(a, b, r, False) for a, b, r in SEGS] + [(a, a, r, False) for a, r in SPH] + [("c", "c", 0.115, True)]
        for a, b, r, is_head in prims:
            A, B = pts[a], pts[b]
            pc = np.vstack([A, B]) @ Mi[:3, :3].T + Mi[:3, 3]
            z = -pc[:, 2]
            if (z < 0.1).any():
                continue
            ua = np.array([W / 2 + f * pc[0, 0] / z[0], H / 2 - f * pc[0, 1] / z[0]])
            ub = np.array([W / 2 + f * pc[1, 0] / z[1], H / 2 - f * pc[1, 1] / z[1]])
            ra, rb = r * f / z[0], r * f / z[1]
            x0 = int(max(0, math.floor(min(ua[0] - ra, ub[0] - rb))))
            x1 = int(min(W, math.ceil(max(ua[0] + ra, ub[0] + rb)) + 1))
            y0 = int(max(0, math.floor(min(ua[1] - ra, ub[1] - rb))))
            y1 = int(min(H, math.ceil(max(ua[1] + ra, ub[1] + rb)) + 1))
            if x0 >= x1 or y0 >= y1:
                continue
            ys, xs = np.mgrid[y0:y1, x0:x1]
            xs = xs + 0.5
            ys = ys + 0.5
            d = ub - ua
            L2 = float(d @ d)
            t = np.clip(((xs - ua[0]) * d[0] + (ys - ua[1]) * d[1]) / L2, 0, 1) if L2 > 1e-9 else np.zeros_like(xs)
            qx, qy = ua[0] + t * d[0], ua[1] + t * d[1]
            rad = ra + t * (rb - ra)
            inside = np.hypot(xs - qx, ys - qy) <= np.maximum(rad, 0.5)
            depth = z[0] + t * (z[1] - z[0]) - (r if is_head else 0.0)
            sub = zb[y0:y1, x0:x1]
            upd = inside & (depth < sub)
            sub[upd] = depth[upd]
            ib[y0:y1, x0:x1][upd] = pid
            mask[y0:y1, x0:x1] |= inside
            if is_head:
                hmask[y0:y1, x0:x1] |= inside
        masks.append(mask)
        hmasks.append(hmask)
    if ib_out is not None:
        ib_out.append((ib, zb))
    out = {}
    s2 = RS * RS
    for pid, n in enumerate(names):
        own = ib == pid
        out[n] = {"vis_px": int(own.sum()) * s2, "inframe_px": int(masks[pid].sum()) * s2,
                  "head_vis_px": int((own & hmasks[pid]).sum()) * s2}
    return out


def head_measure(k, M, lens):
    """Head centre in pixels (1280x704), its 13 cm radius in pixels, the face's angle from the lens and the lens's
    elevation seen from the head."""
    c = head_c(k)
    right = M[:3, 0]
    px, z = M4.project(np.vstack([c, c + HEAD_R_M * right]), M, lens, TAKE)
    r = float(np.hypot(*(px[1] - px[0]))) if z[0] > 0.05 else 0.0
    fwd = k[0] - c
    fwd /= np.linalg.norm(fwd) + 1e-9
    v = M[:3, 3] - c
    dist = float(np.linalg.norm(v))
    v /= dist + 1e-9
    ang = math.degrees(math.acos(max(-1.0, min(1.0, float(fwd @ v)))))
    elev = math.degrees(math.asin(max(-1.0, min(1.0, float(v[2])))))
    return {"px": [round(float(px[0, 0]), 1), round(float(px[0, 1]), 1)], "z": round(float(z[0]), 2),
            "r": round(r, 1), "face_deg": round(ang, 1), "elev_deg": round(elev, 1), "dist": round(dist, 2)}


def view_class(rr, hm):
    """head: the head disc at least half clear and in frame; body: a quarter of what's in frame clear and 1500 px;
    part: 150 px; out."""
    disc = math.pi * max(hm["r"], 0.1) ** 2
    if hm["z"] > 0.05 and rr["head_vis_px"] >= 0.5 * disc and hm["r"] >= 2.0:
        return "head"
    if rr["vis_px"] >= 1500 and rr["vis_px"] >= 0.25 * max(rr["inframe_px"], 1):
        return "body"
    if rr["vis_px"] >= 150:
        return "part"
    return "out"


def facing_class(hm):
    if hm["elev_deg"] > ABOVE_DEG:
        return "above"
    a = hm["face_deg"]
    return "front" if a < 45 else "three-quarter" if a < 80 else "profile" if a < BEHIND_DEG else "behind"


# ---------------------------------------------------------------- one shot, end to end


def main_couple(b):
    for p in SEQ["partners"]:
        if p["b0"] <= b < p["b1"] and p.get("who") not in (None, "rotation"):
            return ("follow3", p["who"])
    return ("follow3", partner_of("follow3", b, META))


def turn_window(b0, b1):
    """The Follow's turn beats inside [b0, b1) from the plan's main items (the vocabulary's turn)."""
    out = []
    for it in SEQ["main"]["items"]:
        v = SEQ["vocabulary"].get(it.get("name") or "", {})
        if it["kind"] == "pattern" and v.get("turn"):
            t0, t1 = it["b0"] + v["turn"][0], it["b0"] + v["turn"][1]
            if t0 < b1 and t1 > b0:
                out.append([round(t0, 2), round(t1, 2)])
    return out


NOT_CLONE = set()       # the montage's slot leads in the shot being computed (the class's own faces, decisions 71 Q17)


def montage_slot(beat, R):
    """The montage variant (k) and its lead at a beat, from montage.json's cuts; None on D."""
    for c in R["montage"]["cuts"]:
        if c.get("to", "D") != "D" and c["b"] <= beat < c.get("b_end", c["b"]):
            return c["to"], c["lead"]
    return None, None


def apply_sources(sid, spec, P, rfs, R):
    """Swap in the joints a shot's frames take from elsewhere: a scene on its own clock (the door scene, S1.3: the
    Follow and the third dancer there, not on the floor), or the montage's variant at each slot (the class)."""
    global NOT_CLONE
    NOT_CLONE = set()
    sc = spec.get("scene")
    if sc:
        S_ = R["scenes"][sc]
        for n, (nf0, A) in S_["kp"].items():
            ok = np.nonzero(np.isfinite(A[:, 0, 0]))[0]
            if not len(ok):
                continue
            col = []
            for rf in rfs:
                x = rf - nf0
                if -9 <= x <= len(A) + 8:          # the LTX window's padding holds the scene's first or last frame
                    i = int(min(max(round(x), 0), len(A) - 1))
                    i = int(ok[np.argmin(np.abs(ok - i))])          # the scene's nearest finite frame (she walks out)
                    col.append(A[i].astype(np.float64))
                else:
                    col.append(np.full((66, 3), np.nan))
            P[n] = np.array(col)
    leads = []
    for k, rf in enumerate(rfs):
        b = G.beat_at(rf / FPS)
        # the variants are the montage shots' own (the edit cuts to them inside S11.1-S11.3, S11.6a); every other shot
        # is solve D, even a first frame a hair before the cut back
        v, lead = montage_slot(b, R) if spec.get("montage") else (None, None)
        if spec.get("montage") and k == 0 and len(rfs) > 1:
            # the first frame can fall a hair before the cut beat: it opens on its own slot, as the second frame
            v, lead = montage_slot(G.beat_at(rfs[1] / FPS), R)
        if v is None:
            leads.append(None)
            continue
        V = R["variants"][v]
        i = int(round(rf)) - V["f0"]
        if 0 <= i < len(next(iter(V["kp"].values()))):
            for n, A in V["kp"].items():
                P[n][k] = A[i]
        leads.append(lead)
        NOT_CLONE.add(lead)
    spec["_slot_lead"] = leads


DOORMAN_XY = (7.45, -14.55)       # config/ballroom.json props.doorman; a staged person (decisions 115 C45)


def doorman_kp(R):
    """A standing person's joints at the doorman's mark (the instructor's stance, moved there): he isn't in the rig's
    joints, and the crew's 2 m and the raster count him as a person."""
    a0, A = R["kp"]["instructor"]
    K = A[0].astype(np.float64).copy()
    c = (K[8] + K[11]) / 2
    K[:, 0] += DOORMAN_XY[0] - c[0]
    K[:, 1] += DOORMAN_XY[1] - c[1]
    return K


def joined_hands(P, drawn, present, mats, lens, ks, bmid, last_k):
    """Each couple's joined hands in frame: the hand's 18 cm in pixels at 1280x704 where a lead's and his follow's
    wrists are within 25 cm (a joined hold's wrists sit 11-16 cm apart; the grip moves them by up to 10 cm, so the
    list is generous). -> the largest, and the couples at 12 px or more (decisions 110 A27, the grip's re-render)."""
    best, couples = 0.0, set()
    f = lens / M4.SENSOR * TAKE[0]
    leads = [n for n in drawn if META[n]["role"] == "lead"]
    for k in ks:
        if k > last_k:
            continue
        M = mats[k]
        for L in leads:
            F = partner_of(L, bmid, META)
            if F is None or F not in P or not present[L][k] or not (F in present and present[F][k]):
                continue
            wl, wf = P[L][k][[4, 7]], P[F][k][[4, 7]]
            d = np.linalg.norm(wl[:, None] - wf[None], axis=2)
            i, j = np.unravel_index(np.argmin(d), d.shape)
            if d[i, j] > 0.25:
                continue
            mid = (wl[i] + wf[j]) / 2
            px, z = M4.project(mid[None], M, lens, TAKE)
            if z[0] <= 0.1 or not (0 <= px[0, 0] < TAKE[0] and 0 <= px[0, 1] < TAKE[1]):
                continue
            s_ = 0.18 * f / z[0]
            best = max(best, s_)
            if s_ >= 12:
                couples.add(f"{L}+{F}")
    return {"max_px": round(best, 1), "couples_12px": sorted(couples)}


def compute(sid, R, spec=None, step=2, write=True, variant=None):
    spec = json.loads(json.dumps(spec or SPECS[sid]))
    a, b_last, w = shot_window(sid)
    frames = list(range(a, w + 1))
    held = spec.get("held")
    rfs = [float(R["f0"]) if held else min(rig_frame(f, sid), float(R["f1"])) for f in frames]
    names = list(R["names"])
    P = {n: np.array([sample(R, n, rf) for rf in rfs]) for n in names}
    apply_sources(sid, spec, P, rfs, R)
    if spec.get("scene") == "door":
        P["doorman"] = np.repeat(doorman_kp(R)[None], len(frames), 0)
    names = [n for n in P if n in META]
    bmid = G.beat_at((a + b_last) / 2 / FPS)
    main = main_couple(bmid)
    spec["_l4f"] = partner_of("lead4", bmid, META)
    spec["_bmid"] = bmid
    if spec.get("face_beat") is not None:
        fk = int(round(G.time(spec["face_beat"]) * FPS)) - a
        spec["_face_k"] = max(0, min(len(frames) - 1, fk))
    pf_ = np.array([M4.pelvis(P[main[0]][k][None])[0] for k in range(len(frames)) if np.isfinite(P[main[0]][k, 0, 0])])
    pl_ = np.array([M4.pelvis(P[main[1]][k][None])[0] for k in range(len(frames)) if np.isfinite(P[main[1]][k, 0, 0])])
    if len(pf_) and len(pl_):
        xs = np.concatenate([pf_[:, 0], pl_[:, 0]])
        y_ = float(np.median(np.concatenate([pf_[:, 1], pl_[:, 1]])))
        spec["_slot_line"] = [(float(xs.min()) - 0.3, y_, 0.01), (float((xs.min() + xs.max()) / 2), y_, 0.01),
                              (float(xs.max()) + 0.3, y_, 0.01)]
    mats, who = camera_path(sid, spec, P, main, rfs, R)
    lens = float(spec["lens"])
    sub_pts = None
    if spec.get("subject_point"):
        sp_ = spec["subject_point"]
        sp_ = LANDMARKS[sp_] if isinstance(sp_, str) else sp_
        sub_pts = np.repeat(np.array(sp_, float)[None], len(frames), 0)
    # the hidden rule: M4's for a close or medium on its subject; for a wide or an overhead only the lens's 1.2 m
    if spec.get("_cam_lane_y") is not None:
        # the couple of the lane the camera stands in is cleared for the shot (M4's way: the crew's space)
        lane = int(np.argmin([abs(y - spec["_cam_lane_y"]) for y in LANE_Y]))
        if abs(LANE_Y[lane] - spec["_cam_lane_y"]) < 0.5:
            spec["hide_also"] = sorted(set(spec.get("hide_also", [])) |
                                       {c for c in couples_at(bmid, META)[lane][:2] if c not in main})
    # a door insert must be clear of the third dancer and the leaving couple by its camera, never by removing them: they
    # are the scene's own people, in the picture on either side of it (decisions 110 A23, 111, 113)
    keep_drawn = {n for n in names if n == "stranger" or n in R["scenes"].get(spec.get("scene"), {}).get("kp", {})} \
        if spec.get("clear_of") else set()
    if spec.get("scene") == "door":
        keep_drawn |= {"doorman", "rackside", "stranger"} & set(names)
    if spec.get("clear_crowd"):
        # the crowd's couples that come within the crew's 2 m of a floor camera are cleared for the shot, as the
        # crowd's layout kept a crew's space round its cameras (decisions 43; scripts/m4/crowd_layout.py)
        clr = set()
        for n in names:
            if not META[n]["crowd"] or n in keep_drawn:
                continue
            for k in range(0, len(frames), 2):
                J = P[n][k, [8, 10, 11, 13]]
                if not np.isfinite(J).all() or mats[k][2, 3] >= 3.5:
                    continue
                if np.linalg.norm(J[:, :2] - mats[k][:3, 3][:2], axis=1).min() < CREW_M:
                    clr |= {n, META[n].get("partner")}
                    break
        clr.discard(None)
        clr -= keep_drawn
        spec["_cleared_crowd"] = sorted(clr)
        spec["hide_also"] = sorted(set(spec.get("hide_also", [])) | clr)
    hide = spec.get("hide") or ("near" if spec["framing"] == "wide" or spec["kind"] == "overhead" else "auto")
    spec["hide"] = hide
    if hide == "none":
        hidden = []
    elif hide == "near":
        hidden = hidden_people(mats, lens, P, names, names, sub_pts)
    elif hide == "auto_class":
        cls = [n for n in names if not META[n]["crowd"]]
        hidden = hidden_people(mats, lens, {n: P[n] for n in cls}, cls, who, sub_pts)
    else:
        hidden = hidden_people(mats, lens, P, names, who, sub_pts)
    hidden = sorted((set(hidden) | set(spec.get("hide_also", []))) - keep_drawn)
    drawn = [n for n in names if n not in hidden]
    # the stranger's stand-in (S5.1): a shadow track at her right shoulder, 0.35 m behind and 0.25 m out
    stranger = None
    if spec.get("stranger"):
        stranger = []
        for k in range(len(frames)):
            kf = P["follow3"][k]
            c = head_c(kf)
            f2 = kf[0, :2] - c[:2]
            f2 /= np.linalg.norm(f2) + 1e-9
            rgt = np.array([f2[1], -f2[0]])
            stranger.append([c[0] - 0.35 * f2[0] + 0.25 * rgt[0], c[1] - 0.35 * f2[1] + 0.25 * rgt[1], c[2]])
        stranger = np.array(stranger)
    # per frame measures (every step-th frame and both keys)
    ks = sorted(set(range(0, len(frames), step)) | {0, len(frames) - 1, (b_last - a) // 2})
    per = {}
    present = {n: np.isfinite(P[n][:, 0, 0]) for n in drawn}
    for k in ks:
        M = mats[k]
        here = [n for n in drawn if present[n][k]]
        Pk = {n: P[n][k] for n in here}
        rr = raster(Pk, here, M, lens)
        row = {}
        for n in here:
            hm = head_measure(P[n][k], M, lens)
            vc = view_class(rr[n], hm)
            row[n] = dict(view=vc, facing=facing_class(hm), **hm, vis_px=rr[n]["vis_px"],
                          vis_frac=round(rr[n]["vis_px"] / max(1, rr[n]["inframe_px"]), 2))
            if n in ("follow3",) + tuple(main):
                kk = P[n][k]
                px, z = M4.project(kk[:24], M, lens, TAKE)
                inf = in_frame(px, z, TAKE, 0.0)
                row[n]["hands_in"] = bool(inf[4] and inf[7])
                row[n]["hand_any"] = bool(inf[4] or inf[7])
                row[n]["feet_in"] = bool(inf[10] and inf[13])
                row[n]["eyes_in"] = bool(inf[14] and inf[15])
                row[n]["eye_any_in"] = bool(inf[14] or inf[15])
        per[k] = row
    # crew space
    crew = []
    for k in range(0, len(frames), step):
        M = mats[k]
        loc = M[:3, 3]
        for n in drawn:
            if not present[n][k]:
                continue
            J = P[n][k, [8, 10, 11, 13]]
            J = np.vstack([J, (J[0] + J[2]) / 2])
            d = np.linalg.norm(J[:, :2] - loc[:2], axis=1) if loc[2] < 3.5 else np.linalg.norm(P[n][k, :18] - loc,
                                                                                                axis=1)
            crew.append((float(d.min()), n, k))
    crew.sort()
    cm = crew[0] if crew else (99.0, None, 0)
    # the crowd's occlusion of the class: each class dancer's view drawn without and with the crowd (keys, middle)
    km = (b_last - a) // 2
    rank = {"head": 3, "body": 2, "part": 1, "out": 0}
    occl = []
    for tag, k in (("first", 0), ("mid", km), ("last", len(frames) - 1)):
        cl = [n for n in drawn if not META[n]["crowd"] and present[n][k]]
        if len(cl) == len([n for n in drawn if present[n][k]]):
            continue
        rr = raster({n: P[n][k] for n in cl}, cl, mats[k], lens)
        for n in cl:
            v0 = view_class(rr[n], head_measure(P[n][k], mats[k], lens))
            v1 = per[k][n]["view"] if n in per[k] else "out"
            if rank[v1] < rank[v0]:
                occl.append({"who": n, "at": tag, "without_crowd": v0, "with_crowd": v1})
    # crowd dancers a medium or close sees at 40 px or more (decisions 86 question 118: polished at the animatic)
    seen = {}
    if spec.get("framing") in ("medium", "close", "insert"):
        for k in ks:
            if k > b_last - a:
                continue
            for n, x in per[k].items():
                if META[n]["crowd"] and x["view"] in ("head", "body") and x["r"] >= 40:
                    e = seen.setdefault(n, {"frames": [frames[k], frames[k]], "samples": 0, "max_r": 0.0,
                                            "dark": META[n]["dark"], "slot": META[n].get("slot")})
                    e["frames"][1] = frames[k]
                    e["samples"] += 1
                    e["max_r"] = max(e["max_r"], x["r"])
    P_mid = {n: P[n][km, :24] for n in drawn if present[n][km]}
    # decisions 110 A23: the third dancer (or anyone but her) never between the lens and her hands, the coat or the
    # handle: each target projected, and the raster's front person at that pixel checked
    clear = {}
    if spec.get("clear_of") and spec.get("scene"):
        meta = R["scenes"][spec["scene"]]["meta"]
        coat = {int(c["frame"]): c for c in meta.get("coat", [])}
        palms = meta.get("palms", {})
        pf0 = meta["frames"][0]
        rack = meta["props"]["rack"]
        handle = meta["props"]["door"]["handle"]
        for k in ks:
            if k > b_last - a:
                continue
            f = frames[k]
            here = [n for n in drawn if present[n][k]]
            ibl = []
            raster({n: P[n][k] for n in here}, here, mats[k], lens, ib_out=ibl)
            ib, zb = ibl[0]
            pts = {}
            if "hands" in spec["clear_of"]:
                pts["hands_R"] = P["follow3"][k][4]
                pts["hands_L"] = P["follow3"][k][7]
            if "coat" in spec["clear_of"]:
                c = coat.get(f, {})
                if c.get("on") == "hand" and palms.get("Right") and 0 <= f - pf0 < len(palms["Right"]):
                    pts["coat"] = np.array(palms["Right"][f - pf0], float)
                else:
                    pts["coat"] = np.array([rack["xy"][0], rack["xy"][1] + 0.13, rack["hook_z"] - 0.35])
            if "handle" in spec["clear_of"]:
                pts["handle"] = np.array(handle, float)
            fid = here.index("follow3") if "follow3" in here else -9
            for t_, pt in pts.items():
                px, z = M4.project(np.asarray(pt, float)[None], mats[k], lens, TAKE)
                x, y = px[0]
                if not (z[0] > 0.05 and 0 <= x < TAKE[0] and 0 <= y < TAKE[1]):
                    clear.setdefault(t_, []).append("out")
                    continue
                o = int(ib[int(y // RS), int(x // RS)])
                blocked = o >= 0 and o != fid and zb[int(y // RS), int(x // RS)] < z[0] - 0.05
                own = o == fid and t_ != "coat" and zb[int(y // RS), int(x // RS)] < z[0] - 0.15
                clear.setdefault(t_, []).append(here[o] if blocked else ("own body" if own else "clear"))
    sh = dict(sid=sid, spec=spec, frames=frames, shot_frames=[a, b_last], rfs=rfs, mats=mats, lens=lens,
              crowd_occl=occl, crowd_seen=seen, P_mid=P_mid, clear=clear, hands=joined_hands(P, drawn, present,
                                                                                          mats, lens, ks, bmid,
                                                                                          b_last - a),
              hidden=hidden, drawn=drawn, who=who, main=main, per=per, ks=ks, crew=cm, P=P, stranger=stranger,
              bmid=bmid, variant=variant)
    sh["checks"] = checks(sh)
    if write:
        save(sh)
    return sh


# ---------------------------------------------------------------- the checks


def is_clone(n, b):
    """A clone at beat b: the crowd's clone builds, and every class dancer but the Follow from 223 (decisions 69);
    not the montage's slot leads (the class's own faces drifting, decisions 71 Q17)."""
    if n in NOT_CLONE:
        return False
    return bool(META[n].get("clone")) or (not META[n]["crowd"] and n != "follow3" and b >= CLONE_FROM)


def is_flag_person(n, b):
    """dark-skinned, or a dancer of a mixed-role couple at beat b; never a clone (exempt: decisions 69, 84), never the
    third dancer (no look of his own)."""
    if is_clone(n, b) or META[n].get("role") in ("stranger", "doorman"):
        return False
    if META[n]["dark"]:
        return True
    p = partner_of(n, b, META)
    if p is None:
        return False
    L, F = (n, p) if META[n]["role"] == "lead" else (p, n)
    return META[L]["role"] == "lead" and mixed(L, F, META)


def checks(sh):
    sid, spec, per, ks = sh["sid"], sh["spec"], sh["per"], sh["ks"]
    S = SEQ["shots"][sid]
    k0, k1 = 0, len(sh["frames"]) - 1
    km = (sh["shot_frames"][1] - sh["shot_frames"][0]) // 2
    shot_ks = [k for k in ks if k <= sh["shot_frames"][1] - sh["shot_frames"][0]]
    C = {}
    # 1 the Follow
    mode = spec.get("follow", "figure")
    fr = [per[k].get("follow3") for k in shot_ks]
    fr = [x for x in fr if x is not None]

    def ok_f(x):
        if x is None:
            return False
        if mode == "face":
            return x["view"] == "head" and x["facing"] != "behind" and x["r"] >= 25
        if mode == "figure":
            return x["view"] in ("head", "body") and x["vis_frac"] >= 0.6
        if mode == "part":
            return x["view"] != "out"
        if mode == "inview":
            return x["view"] in ("head", "body")
        return True
    share = float(np.mean([ok_f(x) for x in fr])) if fr else 0.0
    fk = [per[k].get("follow3") for k in (k0, k1)]
    C["1_follow"] = {"mode": mode, "share": round(share, 2), "keys": [None if x is None else
                                                                       f"{x['view']}/{x['facing']}/{x['r']:.0f}px"
                                                                       for x in fk],
                     "pass": mode == "none" or (share >= spec.get("follow_share", 0.8) and all(ok_f(x) for x in fk)
                                                and all(x is not None and x["face_deg"] < spec.get("key_face_max", 999)
                                                        for x in fk)),
                     "keys_face_deg": [None if x is None else x["face_deg"] for x in fk],
                     "hidden": "follow3" in sh["hidden"]}
    # 2 a dark-skinned dancer in view
    if shot_beats(sid)[0] >= CLONE_FROM and not spec.get("exempt"):
        spec["exempt"] = "the clones: everyone but the Follow is a clone (decisions 69)"
    if spec.get("exempt"):
        C["2_dark"] = {"pass": True, "exempt": spec["exempt"]}
    else:
        ok_views = ("head", "body", "part") if spec.get("framing") == "insert" else ("head", "body")

        def dark_in(k):
            out = []
            for n, x in per[k].items():
                if not META[n]["dark"]:
                    continue
                if META[n]["crowd"]:
                    # a crowd dancer counts as an adult in view at 20 px or more (decisions 84's second pass)
                    if META[n].get("adult", True) and x["view"] in ("head", "body") and x["r"] >= 20:
                        out.append(n)
                elif x["view"] in ok_views:
                    out.append(n)
            return sorted(out)
        share = float(np.mean([bool(dark_in(k)) for k in shot_ks]))
        C["2_dark"] = {"share": round(share, 2), "keys": [dark_in(k0), dark_in(k1)],
                       "pass": share >= 0.9 and bool(dark_in(k0)) and bool(dark_in(k1)),
                       "hidden_dark": [n for n in sh["hidden"] if META[n]["dark"]]}
    # 3 the cameras' rule at the keys
    b0 = S["b"][0]
    fails, above, small = [], [], []
    for k in (k0, k1):
        for n, x in per[k].items():
            if x["view"] in ("head", "body") and is_flag_person(n, sh["bmid"]):
                if x["facing"] == "behind":
                    (fails if x["r"] >= 20 else small).append(f"{n}@{'first' if k == k0 else 'last'} "
                                                              f"({x['face_deg']:.0f} deg, {x['r']:.0f} px)")
                elif x["facing"] == "above":
                    above.append(f"{n}@{'first' if k == k0 else 'last'}")
    C["3_behind"] = {"pass": not fails, "behind": fails, "behind_small": small, "above": sorted(set(above))}
    # 4 question 19
    q = {}
    for k in (k0, k1):
        for n, x in per[k].items():
            if x["view"] in ("head", "body") and is_flag_person(n, sh["bmid"]):
                q.setdefault(n, {})["first" if k == k0 else "last"] = x["r"]
    mins = {}
    for k in shot_ks:
        for n, x in per[k].items():
            if x["view"] in ("head", "body") and is_flag_person(n, sh["bmid"]):
                mins[n] = min(mins.get(n, 1e9), x["r"])
    rows = []
    for n, d in q.items():
        r = min(d.values())
        rows.append({"who": n, "dark": META[n]["dark"], "mixed": mixed_any(n, sh["bmid"]),
                     "r_1280": r, "r_1920": round(r * 1.5, 1), "keys": d, "min_in_shot": round(mins.get(n, r), 1),
                     "flag": r < Q19_PX})
    rows.sort(key=lambda x: x["r_1280"])
    C["4_q19"] = {"rows": rows, "flagged": [x["who"] for x in rows if x["flag"]]}
    # 5 crew space
    d, n, k = sh["crew"]
    C["5_crew"] = {"min_m": round(d, 2), "who": n, "pass": d >= CREW_M,
                   "hidden_within_2m": hidden_near(sh)}
    # 6 the cut
    C["6_cut"] = cut_check(sid)
    # 7 the plan's needs
    C["7_needs"] = needs_check(sh)
    # landmarks
    must = must_show(sid)
    lm = {}
    for kk in (k0, km, k1):
        inst = head_c(sh["P"]["instructor"][kk]) if "instructor" in sh["P"] else None
        seen = landmarks_seen(sh["mats"][kk], sh["lens"], TAKE, must, inst, dyn=dyn_points(sh, kk))
        for key, v in seen.items():
            lm.setdefault(key, []).append(v)
    C["landmarks"] = {key: ("in" if all(v) else "part" if any(v) else "out") for key, v in lm.items()}
    C["landmarks_pass"] = all(v != "out" for v in C["landmarks"].values())
    C["banned_figs"] = sorted({n for k in shot_ks for n, x in per[k].items()
                               if x["view"] != "out" and META[n].get("fig") in BANNED_FIGS})
    if sh.get("clear"):
        C["clear_of"] = {t_: {"blocked": sum(1 for v in vs if v not in ("clear", "out", "own body")),
                              "own_body": sum(1 for v in vs if v == "own body"), "out": sum(1 for v in vs if v == "out"), "n": len(vs),
                              "by": sorted({v for v in vs if v not in ("clear", "out", "own body")})}
                         for t_, vs in sh["clear"].items()}
        C["clear_pass"] = all(v["blocked"] == 0 and v["out"] <= 0.2 * v["n"] for v in C["clear_of"].values())
    C["hands"] = sh.get("hands")
    req = spec.get("req", {})
    C["required"] = {key: {"want": want, "got": C["landmarks"].get(key, "out")} for key, want in req.items()}
    C["required_pass"] = all((r["got"] == "in") if r["want"] == "in" else (r["got"] != "out")
                             for r in C["required"].values())
    if sh["stranger"] is not None:
        st = []
        for kk in (k0, km, k1):
            px, z = M4.project(sh["stranger"][kk][None], sh["mats"][kk], sh["lens"], TAKE)
            st.append(bool(in_frame(px, z, TAKE)[0]))
        C["stranger_standin_in_frame"] = st
    return C


def mixed_any(n, b):
    p = partner_of(n, b, META)
    if p is None:
        return False
    L, F = (n, p) if META[n]["role"] == "lead" else (p, n)
    return mixed(L, F, META)


def hidden_near(sh):
    out = []
    for n in sh["hidden"]:
        d = float(np.nanmin([np.nanmin(np.linalg.norm(sh["P"][n][k, :18, :2] - sh["mats"][k][:3, 3][:2], axis=1))
                             for k in range(0, len(sh["frames"]), 3)] + [99.0]))
        if d < CREW_M:
            out.append(f"{n} {d:.2f} m")
    return out


def must_show(sid):
    m = [LM_ALIAS.get(x, x) for x in PROP_SHOTS.get(sid, [])]
    m = [x for x in m if x in LANDMARKS or x in ("instructor", "box", "slot_line") or "|" in x]
    sp = SPECS.get(sid) or PAPER.get(sid) or {}
    for x in list(sp.get("lm", [])) + list(sp.get("req", {})):
        if x not in m:
            m.append(x)
    return m


def cut_check(sid):
    S = SEQ["shots"][sid]
    b = shot_beats(sid)[0]
    tol = 0.26
    items = SEQ["main"]["items"]
    res = {"beat": round(b, 2), "count8": int(G.count8[int(round(b))]) if 0 <= round(b) < len(G.count8) else None}
    for it in items:
        if it["kind"] == "rotate" and it["b0"] - tol <= b <= it["b1"] + tol:
            res.update(lands="rotation", item=f"rotate {it['b0']}-{it['b1']}")
            return res
    for it in items:
        if it.get("anchor") and it["anchor"][0] - tol <= b <= it["anchor"][1] + tol:
            res.update(lands="anchor", item=f"{it['name']} {it['b0']} (5&6 at {it['anchor'][0]}-{it['anchor'][1]})")
            return res
        if it["kind"] == "hold" and it["b0"] - tol <= b <= it["b1"] - 1 + tol:
            res.update(lands="anchor", item=f"hold {it['b0']}-{it['b1']} (an extended anchor)")
            return res
    for r in SEQ["rotations"]:
        if abs(b - r["call_beat"]) <= 1.0:
            res.update(lands="rotation", item=f"the call at {r['call_beat']}")
            return res
    cur = [it for it in items if it["b0"] - tol <= b < it["b1"]]
    it = cur[0] if cur else None
    if it and abs(b - it["b0"]) <= tol:
        res.update(lands="one", item=f"{it.get('name') or it['kind']} {it['b0']}: its 1")
        return res
    if res["count8"] == 1 and abs(b - round(b)) <= tol:
        res.update(lands="one", item="the phrase's 1")
        return res
    if it:
        pos = b - it["b0"]
        res.update(lands="off", item=f"{it.get('name') or it['kind']} {it['b0']}: beat {pos:.2f} in")
    else:
        res.update(lands="off", item="before the dance" if b < 16 else "?")
    return res


def needs_check(sh):
    sid, per = sh["sid"], sh["per"]
    S = SEQ["shots"][sid]
    fol, lead = sh["main"]
    shot_ks = [k for k in sh["ks"] if k <= sh["shot_frames"][1] - sh["shot_frames"][0]]
    out = []

    def frac(fn):
        v = [fn(per[k]) for k in shot_ks]
        return round(float(np.mean(v)), 2) if v else 0.0
    inview = lambda r, n: n in r and r[n]["view"] in ("head", "body")  # noqa: E731
    for nd in S.get("needs", []):
        c = nd["check"]
        res = {"check": c, "what": nd["what"], "plan": nd.get("expect")}
        if c == "partner":
            p = lead
            f = frac(lambda r: inview(r, p))
            res.update(measure=f"{p} in view {f:.0%}", ok=f >= 0.5)
        elif c in ("push", "travel", "anchor", "turn"):
            f = frac(lambda r: inview(r, fol) and inview(r, lead))
            extra = ""
            if c == "anchor":
                ff = frac(lambda r: r.get(fol, {}).get("feet_in", False))
                extra = f", her feet in frame {ff:.0%}"
                f = max(f, ff) if sh["spec"].get("framing") == "insert" else f
            if c == "turn":
                tw = turn_window(*S["b"])
                extra = f", her turn in the shot: {tw or 'none'}"
                ok = f >= 0.6 and bool(tw)
                if not tw and sid == "S2.7":
                    l4 = frac(lambda r: inview(r, "lead4"))
                    extra += f"; lane 4's spin (49-51.5) in view {l4:.0%}"
                    ok = l4 >= 0.6
                res.update(measure=f"the couple in view {f:.0%}{extra}", ok=ok)
                out.append(res)
                continue
            res.update(measure=f"the couple in view {f:.0%}{extra}", ok=f >= 0.6)
        elif c in ("hands_joined", "hands_taken"):
            f = frac(lambda r: r.get(fol, {}).get("hands_in", False) and r.get(lead, {}).get("hands_in", False))
            f1 = frac(lambda r: r.get(fol, {}).get("hand_any", False) and r.get(lead, {}).get("hand_any", False))
            res.update(measure=f"both pairs of hands in frame {f:.0%}, a hand of each {f1:.0%}",
                       ok=(f1 if c == "hands_taken" or sh["spec"].get("framing") == "insert" else f) >= 0.8)
            if c == "hands_taken":
                res["note"] = "the hands are taken before the shot (plan: 58.4-59.4)" if sid == "S3.2" else \
                    res.get("note", "")
        elif c == "ear":
            fh = frac(lambda r: r.get(fol, {}).get("view") == "head")
            le = frac(lambda r: r.get(lead, {}).get("eyes_in", False))
            want_out = "out of frame" in nd["what"] or sid in ("S6.9", "S4.7b")
            res.update(measure=f"her face in view {fh:.0%}, his eyes in frame {le:.0%}",
                       ok=fh >= 0.7 and (le <= 0.3 if want_out else True))
        elif c == "rotation":
            fi = frac(lambda r: inview(r, "instructor"))
            nf = frac(lambda r: sum(inview(r, f"follow{i}") for i in range(7)) >= 4)
            res.update(measure=f"the instructor in view {fi:.0%}, 4+ follows in view {nf:.0%}",
                       ok=fi >= 0.6 and nf >= 0.6)
        elif c == "class_push":
            nc = frac(lambda r: sum(inview(r, f"lead{i}") for i in range(7)) >= 5)
            res.update(measure=f"5+ class leads in view {nc:.0%}", ok=nc >= 0.6)
        elif c == "cards":
            res.update(measure="the counts are the edit's (timing, not frame)", ok=True)
        else:
            res.update(measure="by eye", ok=None)
        out.append(res)
    return out


# ---------------------------------------------------------------- output


def framing_report(sh):
    a, b = sh["shot_frames"]
    C = sh["checks"]
    cam = sh["mats"][:, :3, 3]
    per = sh["per"]
    k0, k1 = 0, len(sh["frames"]) - 1
    keys = {}
    for tag, k in (("first", k0), ("mid", (b - a) // 2), ("last", k1)):
        keys[tag] = {"frame": sh["frames"][k], "rig_frame": round(sh["rfs"][k], 2),
                     "people": {n: {kk: v for kk, v in x.items() if kk in ("view", "facing", "r", "face_deg", "px",
                                                                          "dist", "vis_frac")}
                                for n, x in per[k].items() if x["view"] != "out"}}
    return {"shot": sh["sid"], "variant": sh["variant"], "year": SEQ["shots"][sh["sid"]]["year"],
            "frames": [a, b], "ltx_window": [sh["frames"][0], sh["frames"][-1]], "n_frames": len(sh["frames"]),
            "lens_mm": sh["lens"], "camera_first": [round(float(v), 3) for v in cam[0]],
            "camera_last": [round(float(v), 3) for v in cam[-1]],
            "camera_path_m": round(float(np.sum(np.linalg.norm(np.diff(cam, axis=0), axis=1))), 3),
            "main_couple": list(sh["main"]), "hidden": sh["hidden"], "keys": keys, "checks": C}


def save(sh):
    out = OUT / sh["sid"] if sh["variant"] is None else OUT / "_variants" / f"{sh['sid']}_{sh['variant']}"
    out.mkdir(parents=True, exist_ok=True)
    np.savez(out / "camera.npz", frames=np.array(sh["frames"]), matrix_world=sh["mats"], lens=sh["lens"],
             sensor_width=M4.SENSOR, size=np.array(TAKE), rig_frames=np.array(sh["rfs"]))
    (out / "hidden.json").write_text(json.dumps({"hidden": sh["hidden"], "rule": M4.CFG["hidden_rule"] +
                                                 " (scripts/m4_camera.py's rule; M5: any joint, the shot's subject)"},
                                                indent=1))
    (out / "framing.json").write_text(json.dumps(framing_report(sh), indent=1))


def still_job(sh):
    """What blender/m5_camera_stills.py draws: the middle frame's camera and every person drawn, by category."""
    a, b = sh["shot_frames"]
    k = (b - a) // 2
    people = {}
    for n, kp in sh["P_mid"].items():
        mx = mixed_any(n, sh["bmid"])
        cat = "follow" if n == "follow3" else "instructor" if n == "instructor" else \
            ("dark_mixed" if META[n]["dark"] else "mixed") if mx else \
            ("crowd_dark" if META[n]["dark"] else "crowd") if META[n]["crowd"] else \
            "dark" if META[n]["dark"] else "light"
        people[n] = {"cat": cat, "role": META[n]["role"], "kp": np.round(kp, 4).tolist()}
    year = SEQ["shots"][sh["sid"]]["year"]
    year = "2025" if year.startswith("2019") else year
    st = None if sh["stranger"] is None else np.round(sh["stranger"][k], 3).tolist()
    return {"shot": sh["sid"], "frame": sh["frames"][k], "year": year, "matrix": np.round(sh["mats"][k], 6).tolist(),
            "door_open": sh["spec"].get("door_open", 0.0), "backroom_door": sh["spec"].get("backroom_door"),
            "lens": sh["lens"], "people": people, "stranger": st,
            "out": str((OUT / sh["sid"] / "still.png").relative_to(ROOT))}


def paper_entry(sid):
    P_ = PAPER[sid]
    S = SEQ["shots"][sid]
    e = {k: v for k, v in P_.items()}
    cam = None
    if P_.get("preset"):
        B = BALL["cameras"][P_["preset"]]
        cam = {"loc": B["loc"], "target": B.get("target"), "rot_deg": B.get("rot_deg"), "lens": B["lens"]}
    elif P_.get("loc"):
        cam = {"loc": P_["loc"], "target": P_["target"], "lens": P_["lens"]}
    elif P_.get("orbit"):
        o = P_["orbit"]
        ly = LANE_Y[o["lane"]]
        loc = [round(math.sin(math.radians(o["az"])) * o["dist"], 3),
               round(ly + o["yside"] * math.cos(math.radians(o["az"])) * o["dist"], 3), o["height"]]
        cam = {"loc": loc, "target": [0.0, ly, 1.1], "lens": o["lens"], "_standin": "the couple at the slot's "
               "centre (x 0) in lane " + str(o["lane"])}
        if sid == "S11.4":
            pass
    if sid == "S11.4" and cam:
        cam = dict(cam, loc=[0.0, -4.8, 8.75])
    lm = {}
    if cam and cam.get("target") is not None:
        M = M4.look_at(np.array(cam["loc"], float), cam["target"])
        lm = landmarks_seen(M, cam["lens"], TAKE, must_show(sid))
        # stand-in head sizes (Q19's estimate) for the paper's orbit shots: the lead at the slot's centre
        if P_.get("orbit"):
            hm = M4.project(np.array([[0.4, LANE_Y[P_["orbit"]["lane"]], 1.62]]), M, cam["lens"], TAKE)
            e["_standin_head_r_1280"] = round(float(cam["lens"] / M4.SENSOR * TAKE[0] * HEAD_R_M /
                                                    max(hm[1][0], 0.1)), 1)
    elif cam and cam.get("rot_deg") is not None:
        lm = {k: None for k in must_show(sid)}
    e.update(status="paper", pending_rig=P_.get("pending"), stand_in_camera=cam, landmarks_standin=lm,
             beats=S["b"], t=S["t"], year=S["year"], couples=S["couples"], clones=S["clones"],
             picture=S["picture"] or CUT.get(sid, {}).get("picture"), overlay=S["overlay"],
             undercurrent=CUT.get(sid, {}).get("undercurrent"), cut=cut_check(sid),
             dark_rule="exempt: clones (decisions 69)" if P_.get("clones") else
             ("exempt: " + P_["exempt"]) if P_.get("exempt") else
             "montage: the class's own leads, framed as S6.3 (lead5 and lead4 at about 75 px)" if P_.get("montage")
             else "to check when the rig covers it")
    e.pop("orbit", None)
    return e


def write_config(results, R, variants):
    shots = {}
    for sid in ALL_SHOTS:
        S = SEQ["shots"][sid]
        if sid in results:
            sh = results[sid]
            sp = {k: v for k, v in sh["spec"].items() if not k.startswith("_") and k not in ("why",)}
            for k in ("_phi_searched", "_side_along_slot", "_end_x_sign", "_dist_spec", "_lens_spec",
                      "_spec_phi_dist_lens", "_cleared_crowd"):
                if k in sh["spec"]:
                    sp[k[1:]] = sh["spec"][k]
            cam = sh["mats"][:, :3, 3]
            shots[sid] = {
                "status": "computed" + (" (the start pose held)" if sh["spec"].get("held") else ""),
                "beats": list(shot_beats(sid)), "t": [round(x, 3) for x in shot_times(sid)],
                "beats_cued": S["b"], "frames": sh["shot_frames"],
                "ltx_window": [sh["frames"][0], sh["frames"][-1]], "year": S["year"],
                "couples_plan": S["couples"],
                "crowd_now": "the class's 7 couples and the instructor (the plan's crowd comes with the solved crowd)",
                "picture": S["picture"], "overlay": S["overlay"], "undercurrent": CUT.get(sid, {}).get("undercurrent"),
                "subject": sh["spec"]["subject"], "framing": sh["spec"]["framing"], "lens_mm": sh["lens"],
                "height_m": round(float(cam[:, 2].mean()), 2),
                "distance_m": round(float(np.mean([np.linalg.norm(cam[k] - head_c(sh["P"][sh["main"][0]][k]))
                                                   for k in range(len(cam))])), 2),
                "side": sh["spec"].get("side"), "move": sh["spec"].get("move"), "why": sh["spec"].get("why"),
                "camera": sp, "must_show": must_show(sid), "main_couple": list(sh["main"]),
                "path": str((OUT / sid / "camera.npz").relative_to(ROOT)), "hidden": sh["hidden"],
                "camera_first": [round(float(v), 3) for v in cam[0]], "camera_last": [round(float(v), 3) for v in cam[-1]],
                "checks": sh["checks"], "q19_variants": variants.get(sid),
                "repair": REPAIRS.get(sid, {}).get("chosen"),
                "repair_tried": [t.get("name") for t in REPAIRS.get(sid, {}).get("tried", [])] or None,
                "camera_real": sid in (CAMERA_REAL or set()),
                "crowd_in_view_keys": sorted({n for k in (0, len(sh["frames"]) - 1) for n, x in sh["per"][k].items()
                                              if META[n]["crowd"] and x["view"] in ("head", "body")}),
                "class_covered_by_crowd": sh["crowd_occl"], "crowd_seen_40px": sh["crowd_seen"],
                "crowd_cleared_for_crew": sh["spec"].get("_cleared_crowd")}
        elif sid in PAPER:
            shots[sid] = paper_entry(sid)
        else:
            shots[sid] = {"status": "missing"}
    doc = {
        "_doc": "M5 stage 2's camera plan (decisions 68): a camera for every shot. Generated by "
                "scripts/m5/camera_plan.py from its tables (SPECS: the computed shots; PAPER: the shots pending the "
                "rig): edit the script, not this file, then rerun it. Computed shots carry their camera path "
                "(renders/m5/cameras/<shot>/camera.npz: frames, matrix_world, lens, sensor_width, size, rig_frames: "
                "the rig's camera format, keyed matrix for matrix by Blender), the hidden dancers (M4's rule), and the "
                "seven checks; paper shots carry intent, a stand-in camera and stand-in positions.",
        "generated_by": "scripts/m5/camera_plan.py", "generated": time.strftime("%Y-%m-%d %H:%M"),
        "inputs": {"rig": R["src"], "crowd": str(CROWD.relative_to(ROOT)) + (" (read)" if CROWD.exists() else
                                                                             " (absent: the class only)"),
                   "sequence": "config/m5_sequence.json", "cast": "config/m5_cast.json", "seed": SEED},
        "conventions": {"size": TAKE, "full": FULL, "sensor_mm": M4.SENSOR, "fps": FPS,
                        "keys": "route (b)'s keyframes: the first and last frames of ltx_window (the shot padded at "
                                "its end to 8k+1)", "q19_px": Q19_PX, "crew_m": CREW_M, "behind_deg": BEHIND_DEG,
                        "above_deg": ABOVE_DEG, "head_radius_m": HEAD_R_M,
                        "dark_skinned": sorted(n for n, d in META.items() if d["dark"]),
                        "east_asian": sorted(EAST_ASIAN),
                        "women_who_lead": sorted(n for n, d in META.items() if d["role"] == "lead" and d["woman"])},
        "pass": 8,
        "_pass": "second pass (decisions 84): round 28's class (renders/m3/dance) and the solved crowd (round 29); rule 2 "
                 "(a dark-skinned dancer in view; a crowd adult at 20 px or more counts) and the 2 m crew space hard, "
                 "repaired by the script's candidates where the planned camera misses them (repair); the motifs "
                 "required (spec req); C5, C12 (edit_cuts) and C13. Pass 1 is renders/m5/cameras/_pass1/.",
        "edit_cuts": EDIT_CUTS,
        "edit_inserts": EDIT_INSERTS,
        "_pass3": "third pass (decisions 88, 89): the crowd's figure, skin, age and sex from config/m5_crowd_cast.json; "
                  "C16 (S4.7, S4.7b static long-lens closes), C20 (S4.2 a profile close, crowd cleared), C21 (S3.2b "
                  "raised until the Follow is in view), S6.9a; figs 8, 23, 43 flagged (banned_figs)",
        "camera_real": sorted(CAMERA_REAL or [], key=ALL_SHOTS.index),
        "shots": shots,
    }
    CFG_OUT.write_text(json.dumps(doc, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)))


# ---------------------------------------------------------------- the table


def table(results):
    hdr = ("| Shot | Cam | 1 Follow | 2 Dark in view | 3 Behind at keys | 4 Q19 (<40 px at 1280) | 5 Crew | "
           "6 Cut | 7 Needs | Landmarks |")
    lines = [hdr, "| " + " | ".join(["---"] * 10) + " |"]
    for sid in ALL_SHOTS:
        if sid not in results:
            continue
        sh = results[sid]
        C = sh["checks"]
        sp = sh["spec"]
        cam = f"{sp['framing']} {sh['lens']:.0f}mm {sp.get('move')}" + (f" (repair: {sh['repair']})"
                                                                          if sh.get("repair") else "")
        f1 = C["1_follow"]
        c1 = ("n/a" if f1["mode"] == "none" else ("ok" if f1["pass"] else "FAIL") + f" {f1['mode']} {f1['share']:.0%}"
              + (" (hidden)" if f1["hidden"] else ""))
        d2 = C["2_dark"]
        if d2.get("exempt"):
            c2 = "exempt"
        else:
            kk = sorted(set(d2["keys"][0]) | set(d2["keys"][1]))
            cls = [n for n in kk if not META[n]["crowd"]]
            ncr = len(kk) - len(cls)
            hd = [n for n in d2.get("hidden_dark", []) if not META[n]["crowd"]]
            c2 = ("ok" if d2["pass"] else "FAIL") + f" {d2['share']:.0%} [{', '.join(cls)}" + \
                (f"{' + ' if cls else ''}{ncr} crowd" if ncr else "") + "]" + (f" hid {','.join(hd)}" if hd else "")
        b3 = C["3_behind"]
        c3 = ("ok" if b3["pass"] else "FAIL " + "; ".join(b3["behind"])) + \
            (f"; small (<20 px): {len(b3['behind_small'])}" if b3["behind_small"] else "") + \
            (f"; above: {len(set(x.split('@')[0] for x in b3['above']))} dancers" if b3["above"] else "")
        q = C["4_q19"]
        qc = [r for r in q["rows"] if not META[r["who"]]["crowd"]]
        qk = [r for r in q["rows"] if META[r["who"]]["crowd"]]
        c4 = "; ".join(f"{'**' if r['flag'] else ''}{r['who']} {r['r_1280']:.0f}/{r['r_1920']:.0f}"
                       f"{'**' if r['flag'] else ''}" for r in qc) or "no class"
        if qk:
            c4 += f"; crowd {sum(r['flag'] for r in qk)} of {len(qk)} under 40" + \
                (" (camera-real)" if sid in (CAMERA_REAL or set()) else "")
        elif sid in (CAMERA_REAL or set()):
            c4 += " (camera-real)"
        cr = C["5_crew"]
        c5 = ("ok" if cr["pass"] else "FAIL") + f" {cr['min_m']:.1f} m ({cr['who']})"
        ct = C["6_cut"]
        c6 = f"{ct['lands']} @{ct['beat']}" + ("" if ct["lands"] in ("anchor", "rotation") else f" ({ct['item']})")
        nd = C["7_needs"]
        c7 = "; ".join(f"{n['check']} {'ok' if n['ok'] else 'eye' if n['ok'] is None else 'FAIL'}" for n in nd)
        lmk = ", ".join(f"{k} {v}" for k, v in C["landmarks"].items()) or "—"
        lines.append(f"| {sid} | {cam} | {c1} | {c2} | {c3} | {c4} | {c5} | {c6} | {c7} | {lmk} |")
    return "\n".join(lines)


def summary(results):
    """Pass counts per check over the computed shots (exempt and n/a counted apart)."""
    S = {"computed": len(results), "paper": len([s for s in ALL_SHOTS if s in PAPER])}
    C = [results[s]["checks"] for s in ALL_SHOTS if s in results]
    S["1_follow"] = {"pass": sum(c["1_follow"]["pass"] and c["1_follow"]["mode"] != "none" for c in C),
                     "fail": sum(not c["1_follow"]["pass"] for c in C),
                     "n/a": sum(c["1_follow"]["mode"] == "none" for c in C)}
    S["2_dark"] = {"pass": sum(c["2_dark"]["pass"] and not c["2_dark"].get("exempt") for c in C),
                   "fail": sum(not c["2_dark"]["pass"] for c in C), "exempt": sum(bool(c["2_dark"].get("exempt"))
                                                                                  for c in C)}
    S["3_behind"] = {"pass": sum(c["3_behind"]["pass"] for c in C), "fail": sum(not c["3_behind"]["pass"] for c in C),
                     "small_only": sum(c["3_behind"]["pass"] and bool(c["3_behind"]["behind_small"]) for c in C),
                     "overheads_above": sum(bool(c["3_behind"]["above"]) for c in C)}
    S["5_crew"] = {"pass": sum(c["5_crew"]["pass"] for c in C), "fail": sum(not c["5_crew"]["pass"] for c in C)}
    S["6_cut"] = {k: sum(c["6_cut"]["lands"] == k for c in C) for k in ("anchor", "rotation", "one", "off")}
    nd = [n for c in C for n in c["7_needs"]]
    S["7_needs"] = {"ok": sum(n["ok"] is True for n in nd), "fail": sum(n["ok"] is False for n in nd),
                    "by_eye": sum(n["ok"] is None for n in nd)}
    S["landmarks"] = {"pass": sum(c["landmarks_pass"] for c in C), "fail": sum(not c["landmarks_pass"] for c in C)}
    S["required"] = {"pass": sum(c["required_pass"] for c in C if c["required"]),
                     "fail": [s for s in ALL_SHOTS if s in results and not results[s]["checks"]["required_pass"]]}
    S["hard_fail"] = [s for s in ALL_SHOTS if s in results and not hard_ok(results[s])]
    S["repaired"] = {s: r["chosen"] for s, r in REPAIRS.items() if r["chosen"]}
    S["unrepaired"] = [s for s, r in REPAIRS.items() if not r["chosen"]]
    return S


def q19_summary(results):
    shots, dancers, rows = [], set(), []
    for sid in ALL_SHOTS:
        if sid not in results:
            continue
        fl = [r for r in results[sid]["checks"]["4_q19"]["rows"] if r["flag"]]
        if fl:
            shots.append(sid)
            for r in fl:
                dancers.add(r["who"])
                rows.append((sid, r["who"], r["r_1280"], r["r_1920"]))
    rb = [r for r in rows if r[0] not in (CAMERA_REAL or set())]
    rb_shots = sorted({r[0] for r in rb}, key=ALL_SHOTS.index)
    return {"shots": shots, "n_shots": len(shots), "dancers": sorted(dancers), "n_dancer_shots": len(rows),
            "camera_real_exempt": sorted(CAMERA_REAL or [], key=ALL_SHOTS.index),
            "routeb_shots": rb_shots, "n_routeb_shots": len(rb_shots), "n_routeb_dancer_shots": len(rb),
            "routeb_class_dancer_shots": sum(1 for r in rb if not META[r[1]]["crowd"]),
            "routeb_crowd_dancer_shots": sum(1 for r in rb if META[r[1]]["crowd"]),
            "routeb_dancers": sorted({r[1] for r in rb}),
            "routeb_wides": [x for x in rb_shots if SPECS[x]["framing"] == "wide"], "rows": rows}


# ---------------------------------------------------------------- Q19 variants


def variant_specs(sid):
    """Cameras that still serve the picture: the same subject size from further back on a longer lens (the background
    magnified against it), the other side of the slot, the azimuth turned, or a tighter lens from the same place."""
    sp = SPECS[sid]
    out = {}
    k = sp["kind"]
    if k in ("orbit", "facing"):
        for m in (1.5, 2.0):
            out[f"long{m:g}"] = dict(sp, lens=sp["lens"] * m, dist=sp["dist"] * m)
        if k == "orbit":
            out["otherside"] = dict(sp, yside=-sp.get("yside", -1))
            out["otherside_long1.5"] = dict(sp, yside=-sp.get("yside", -1), lens=sp["lens"] * 1.5,
                                            dist=sp["dist"] * 1.5)
            for d in (-20, 20):
                out[f"az{d:+d}"] = dict(sp, az=sp["az"] + d)
        else:
            for d in (-30, 30):
                out[f"phi{d:+d}"] = dict(sp, phi=sp["phi"] + d)
        out["tight1.5"] = dict(sp, lens=sp["lens"] * 1.5)
    elif k in ("fixed", "endslot"):
        out["tight1.5"] = dict(sp, lens=(sp.get("lens") or BALL["cameras"].get(sp.get("preset", ""), {})
                                         .get("lens", 30)) * 1.5)
        out["tight2"] = dict(sp, lens=(sp.get("lens") or BALL["cameras"].get(sp.get("preset", ""), {})
                                       .get("lens", 30)) * 2.0)
        if k == "endslot":
            out["near_x4.6"] = dict(sp, x=4.6)
    elif k == "overhead":
        out["low_z6"] = dict(sp, z=6.0)
    return out


def judge_variant(base, v):
    """A variant serves when the subject stays readable (the Follow's check as the shot's, the main couple's head size
    within 25% for a shot about them), crew space holds, a dark-skinned dancer is still in view (unless exempt), and
    every dancer the base flagged is now over 40 px or out of frame (and no new one is flagged)."""
    Cb, Cv = base["checks"], v["checks"]
    flagged = set(Cb["4_q19"]["flagged"])
    rows = {r["who"]: r for r in Cv["4_q19"]["rows"]}
    fixed = all((n not in rows) or not rows[n]["flag"] for n in flagged)
    new = [r["who"] for r in Cv["4_q19"]["rows"] if r["flag"] and r["who"] not in flagged]
    hb = [base["per"][0].get(n, {}).get("r", 0) for n in base["main"]]
    hv = [v["per"][0].get(n, {}).get("r", 0) for n in base["main"]]
    size_ok = all(b_ == 0 or 0.75 <= (v_ / b_) <= 1.33 for b_, v_ in zip(hb, hv)) if \
        base["spec"]["kind"] in ("orbit", "facing", "endslot") else True
    serves = Cv["1_follow"]["pass"] and Cv["5_crew"]["pass"] and Cv["2_dark"]["pass"] and size_ok and \
        Cv["landmarks_pass"]
    how = "over 40 px" if fixed and all(n in rows for n in flagged) else \
        "out of frame" if fixed and not any(n in rows for n in flagged) else "mixed" if fixed else "no"
    return {"fixes": fixed and not new, "serves": bool(serves), "how": how, "new_flags": new,
            "follow": Cv["1_follow"]["pass"], "crew": Cv["5_crew"]["min_m"], "dark": Cv["2_dark"]["pass"],
            "behind_ok": Cv["3_behind"]["pass"], "size_ok": size_ok, "landmarks": Cv["landmarks_pass"],
            "rows": [(r["who"], r["r_1280"]) for r in Cv["4_q19"]["rows"]]}


# ---------------------------------------------------------------- the hard constraints (decisions 84): repair


CAMERA_REAL = None   # the 2015 packed wides (decisions 68, 84 C2): set in main


def hard_ok(sh):
    C = sh["checks"]
    return C["2_dark"]["pass"] and C["5_crew"]["pass"] and C["required_pass"] and C.get("clear_pass", True) and \
        (C["1_follow"]["pass"] or not sh["spec"].get("follow_hard"))


def serves(base, v):
    """A repair still serves the picture: the Follow's check kept, the subject's size within 25% (not for a wide),
    and no landmark the plan shows lost."""
    Cb, Cv = base["checks"], v["checks"]
    if Cb["1_follow"]["pass"] and not Cv["1_follow"]["pass"]:
        return False
    if base["spec"]["framing"] != "wide" and Cb["1_follow"]["pass"]:
        hb = [base["per"][0].get(n, {}).get("r", 0) for n in base["main"]]
        hv = [v["per"][0].get(n, {}).get("r", 0) for n in base["main"]]
        if not all(b_ == 0 or 0.75 <= (v_ / b_) <= 1.33 for b_, v_ in zip(hb, hv)):
            return False
    lost = [k for k, x in Cb["landmarks"].items() if x != "out" and Cv["landmarks"].get(k, "out") == "out"]
    return not lost


def main_lane(sid):
    b = shot_beats(sid)[0]
    return 3 if b < 54 else 2 if b < 150 else 1


def candidates(sid, sp):
    """Cameras that keep the picture, in order of change: decisions 84 C4 (raised, the slot's end, or keep the couple
    and step back), C5 (step back about 10%, the lens scaled), the azimuth or side turned."""
    k = sp["kind"]
    out = []
    if k == "orbit" and sp.get("req"):
        rq = list(sp["req"])[0]
        for d in (0, -10, -20, 10):
            for split in (0.3, 0.45, 0.6):
                out.append((f"toward_{rq}_{split:g}_az{d:+d}", dict(sp, az=sp["az"] + d, toward=rq,
                                                                     toward_split=split)))
        for d in (0, -10, -20):
            for split in (0.35, 0.45, 0.55):
                out.append((f"toward_{rq}_{split:g}_az{d:+d}_lens0.8", dict(sp, az=sp["az"] + d, toward=rq,
                                                                             toward_split=split,
                                                                             lens=sp["lens"] * 0.8)))
    if k == "orbit":
        for d in (10, -10, 20, -20):
            out.append((f"az{d:+d}", dict(sp, az=sp["az"] + d)))
        out.append(("otherside", dict(sp, yside=-sp.get("yside", -1))))
        for d in (10, -10, 20, -20):
            out.append((f"otherside_az{d:+d}", dict(sp, yside=-sp.get("yside", -1), az=sp["az"] + d)))
        for h in (2.4, 2.9):
            out.append((f"raised{h}", dict(sp, height=h)))
        out.append(("keep_couple_step_back", dict(sp, lanes_over=2, hide="near")))
        out.append(("keep_couple_step_back_raised", dict(sp, lanes_over=2, hide="near", height=2.5)))
        for side in (() if sp.get("no_slot_end") or sp.get("montage") else ("+", "-")):
            dist_end = 5.6
            out.append((f"slot_end{side}", dict(kind="endslot", lane=main_lane(sid), x=dist_end,
                                                dy=(1.2 if side == "+" else -1.2),
                                                end="lead" if sp.get("favour", "follow") != "lead" else "follow",
                                                height=max(1.5, sp["height"]), aim_z=sp.get("aim_z", 1.1),
                                                aim_dz=sp.get("aim_dz", 0.0), lens=round(sp["lens"] * dist_end /
                                                                                          sp["dist"], 1),
                                                move="pan", track=sp.get("track", "couple"),
                                                framing=sp["framing"], follow=sp.get("follow"),
                                                subject=sp["subject"], side=f"the slot's end, dy {side}1.2",
                                                why=sp.get("why"), req=sp.get("req", {}))))
    elif k == "facing":
        out.append(("search_wider", dict(sp, _dms=(1.0, 1.1, 1.25, 1.5, 1.75, 2.0))))
        out.append(("search_wider_raised", dict(sp, _dms=(1.0, 1.1, 1.25, 1.5, 1.75, 2.0), height=sp["height"] + 0.5)))
        if sp.get("toward") and not sp.get("req"):
            s2 = dict(sp, _dms=(1.0, 1.1, 1.25, 1.5, 1.75, 2.0))
            s2.pop("toward")
            out.append(("search_without_toward", s2))
    elif k == "line":
        for m in (1.1, 1.25, 1.5):
            out.append((f"back{m:g}", dict(sp, dist=sp["dist"] * m, lens=round(sp["lens"] * m, 1))))
        for d in (8, -8, 15, -15):
            out.append((f"off{d:+d}", dict(sp, off_deg=d)))
            out.append((f"off{d:+d}_back1.25", dict(sp, off_deg=d, dist=sp["dist"] * 1.25,
                                                     lens=round(sp["lens"] * 1.25, 1))))
    elif k == "fixed":
        loc = np.array(sp.get("loc") or BALL["cameras"][sp["preset"]]["loc"], float)
        tgt = np.array(sp.get("target") or BALL["cameras"][sp["preset"]]["target"], float)
        lens = sp.get("lens") or BALL["cameras"][sp["preset"]]["lens"]
        v = tgt - loc
        for m in (0.1, 0.2):
            l2 = loc - v / np.linalg.norm(v) * m * min(np.linalg.norm(v), 12.0)
            out.append((f"back{m:g}", dict(sp, loc=l2.round(3).tolist(), target=tgt.tolist(),
                                           lens=round(lens * (1 + m), 1))))
        side = np.array([-v[1], v[0], 0.0]) / (np.linalg.norm(v[:2]) + 1e-9)
        for sh_ in (0.6, -0.6, 1.2, -1.2) if sp.get("clear_of") else ():      # only to see past someone (A23)
            out.append((f"side{sh_:+g}", dict(sp, loc=(loc + side * sh_).round(3).tolist(), target=tgt.tolist(),
                                              lens=lens)))
        for dz in (0.75, 1.5, 2.25, 3.0):
            for m in (0.0, 0.1):
                l2 = loc - v / np.linalg.norm(v) * m * min(np.linalg.norm(v), 12.0) + np.array([0, 0, dz])
                out.append((f"raised{dz:g}" + (f"_back{m:g}" if m else ""),
                            dict(sp, loc=l2.round(3).tolist(), target=tgt.tolist(), lens=round(lens * (1 + m), 1))))
        for yaw in (6, -6, 12, -12):
            a = math.radians(yaw)
            v2 = np.array([math.cos(a) * v[0] - math.sin(a) * v[1], math.sin(a) * v[0] + math.cos(a) * v[1], v[2]])
            out.append((f"yaw{yaw:+d}", dict(sp, loc=loc.tolist(), target=(loc + v2).round(3).tolist(), lens=lens)))
    elif k == "endslot":
        for dy in (sp.get("dy", 0) + 0.6, sp.get("dy", 0) - 0.6):
            out.append((f"dy{dy:+.1f}", dict(sp, dy=dy)))
    return out


def repair_one(sid):
    R = RIG_CACHE["R"]
    base = compute(sid, R, write=False, step=4)
    tried = []
    if hard_ok(base):
        return sid, None, tried
    cands = candidates(sid, SPECS[sid])
    # last: the same cameras with the crowd cleared from the crew's space (the base first)
    cands += [("clear_crowd", dict(SPECS[sid], clear_crowd=True))] + \
        [(n + "+clear_crowd", dict(sp, clear_crowd=True)) for n, sp in cands]
    for name, sp in cands:
        try:
            v = compute(sid, R, spec=sp, write=False, step=4, variant=name)
        except Exception as e:      # a candidate the geometry can't build (reported, not fatal)
            tried.append({"name": name, "error": str(e)[:120]})
            continue
        C = v["checks"]
        ok_h, ok_s = hard_ok(v), serves(base, v)
        tried.append({"name": name, "dark_share": C["2_dark"].get("share"), "crew_m": C["5_crew"]["min_m"],
                      "cleared_crowd": len(v["spec"].get("_cleared_crowd", [])),
                      "required": {k: x["got"] for k, x in C["required"].items()}, "follow": C["1_follow"]["pass"],
                      "serves": ok_s, "hard": ok_h})
        if ok_h and ok_s:
            return sid, (name, sp), tried
    return sid, None, tried


# ---------------------------------------------------------------- S4.7 and S4.7b's whisper (decisions 92, C25)

WHISPER_R = 110.0      # her head radius aimed for at 1280x704: a close of her face with his mouth at her ear
WHISPER_WORDS = {"S4.7": (100.97, 102.9), "S4.7b": (109.9, 112.1), "S6.9": (196.99, 199.0), "S7.2": (204.3, 206.2),
                 "S11.8": (349.98, 351.9)}
WHISPER_REQ = {}               # decisions 115 C39: S4.7 is kept kiss-free; the camcorder goes to S4.7a
if __import__("os").environ.get("CP_WHISPER_NOREQ"):  # a feasibility run for C32 alone (the camcorder not required)
    WHISPER_REQ = {}
WHISPER_EYES_OUT = set()       # decisions 115 C39, 116: his eyes in frame are allowed
if __import__("os").environ.get("CP_WHISPER_NOEYES"):  # the fallback: the eyes not required out
    WHISPER_EYES_OUT = set()
WHISPER_KISS_HARD = {"S4.7", "S4.7b", "S6.9", "S7.2", "S11.8"}   # decisions 105: every whisper, never a kiss
WHISPER_CROPS = {"S4.7b": (150.0, 200.0, 260.0)}       # decisions 115 C41: a tight close (her head radius in px)
WHISPER_DEPTH_M = 0.10         # decisions 116: his mouth's depth from the lens within 10 cm of her head middle's
WHISPER_HEAD_R = 0.13          # decisions 116: and outside her head's outline with hair: a 13 cm disc at her depth
WHISPER_HEAD_LIFT = 0.015      # centred between her ears, lifted 1.5 cm
WHISPER_HIDE = {"S11.8": ["clone_follow_E02a", "clone_follow_E03a", "clone_lead_E02a", "clone_lead_E03a"]}
# decisions 115 C42: the clones whose heads are in front of hers are cleared (her partner is lead1)
WHISPER_CLEAR_CROWD = {"S4.7"}                 # decisions 88 C18: crowd couples inside the crew's 2 m cleared
WHISPER_DIR = "_whisper7"      # decisions 116's tests (depth, outline); _whisper5/_whisper6 the earlier searches


def mouth_of(K):
    """A face's mouth from its joints (n x 66 x 3): the nose plus 4.5 cm along the line from the eyes' midpoint to the
    nose (decisions 116)."""
    mid = (K[:, 14] + K[:, 15]) / 2
    u = K[:, 0] - mid
    u = u / (np.linalg.norm(u, axis=1)[:, None] + 1e-9)
    return K[:, 0] + 0.045 * u


def whisper_tests(ctx, k, M, lens):
    """Decisions 116's tests at one sampled frame, in the camera's own geometry: his mouth's depth against her head
    middle's, his mouth's offset from her head's outline (in its radius), and what he projects to. Plus the two kiss
    tests: (a) his mouth against her mouth and (b) her ear."""
    P, fol, lead = ctx["P"], ctx["fol"], ctx["lead"]
    pts = np.vstack([ctx["mouth"][k], ctx["head_mid"][k], ctx["her_mouth"][k], ctx["ear"][k]])
    px, z = M4.project(pts, M, lens, TAKE)
    r = max(WHISPER_HEAD_R * (lens / M4.SENSOR * TAKE[0]) / z[1], 1.0)            # the outline disc's radius in px
    hf = head_measure(P[fol][k], M, lens)
    hl = head_measure(P[lead][k], M, lens)
    r_her = max(hf["r"], 1.0)
    d_mm = float(np.hypot(*(px[0] - px[2]))) / r_her
    d_me = float(np.hypot(*(px[0] - px[3]))) / r_her
    overlap = float(np.hypot(hf["px"][0] - hl["px"][0], hf["px"][1] - hl["px"][1])) < 0.8 * (hf["r"] + hl["r"])
    W, H = TAKE
    inn = bool(all(0.03 * W <= q[0] <= 0.97 * W and 0.03 * H <= q[1] <= 0.97 * H for q in (px[0], px[3])))
    return {"depth_cm": round(100 * float(z[0] - z[1]), 1), "depth_ok": bool(abs(z[0] - z[1]) <= WHISPER_DEPTH_M),
            "outline": round(float(np.hypot(*(px[0] - px[1]))) / r, 2), "outline_ok":
            bool(np.hypot(*(px[0] - px[1])) > r), "mouth_to_mouth": round(d_mm, 2), "mouth_to_ear": round(d_me, 2),
            "kiss": bool(d_mm < 0.9 or d_me >= d_mm or (hl["face_deg"] > BEHIND_DEG and overlap)), "in_frame": inn,
            "hl_deg": round(float(hl["face_deg"]), 1), "px_mouth": [round(float(v), 1) for v in px[0]]}


def whisper_eval(sid, loc, tgt, lens, ctx, crew_min, clear_nearest):
    """One static camera's scores over the sampled frames: her face share, his head hidden behind hers, his eyes seen,
    the mouth-to-ear distance in frame, crowd heads crossing her face, crew space, rule 2."""
    P, samp, fol, lead, names, mouth, ear = ctx["P"], ctx["samp"], ctx["fol"], ctx["lead"], ctx["names"], \
        ctx["mouth"], ctx["ear"]
    M = M4.look_at(np.asarray(loc, float), tgt)
    req = WHISPER_REQ.get(sid, [])
    if req:
        seen_r = landmarks_seen(M, lens, TAKE, req)
        if not all(seen_r.get(x) for x in req):
            return {"crew": None, "hard": False, "req_fail": [x for x in req if not seen_r.get(x)]}
    mats = np.repeat(M[None], len(samp), 0)
    cls = [n for n in names if not META[n]["crowd"]]
    hid = set(hidden_people(mats, lens, {n: P[n] for n in cls}, cls, [fol, lead]))
    cleared = []
    if sid in WHISPER_CLEAR_CROWD:
        for n in names:
            if META[n]["crowd"]:
                fp = P[n][:, [8, 10, 11, 13], :2]
                ok_ = np.isfinite(fp[:, 0, 0])
                if loc[2] < 3.5 and ok_.any() and float(np.linalg.norm(fp[ok_] - np.asarray(loc)[:2],
                                                                       axis=2).min()) < CREW_M:
                    cleared += [n, META[n].get("partner")]
        cleared = sorted(set(cleared) - {None})
    if clear_nearest:
        dmin = {}
        for n in names:
            if META[n]["crowd"]:
                fp = P[n][:, [8, 10, 11, 13], :2]
                ok = np.isfinite(fp[:, 0, 0])
                if ok.any():
                    dmin[n] = float(np.linalg.norm(fp[ok] - np.asarray(loc)[:2], axis=2).min())
        if dmin:
            nn = min(dmin, key=dmin.get)
            cleared = sorted({nn, META[nn].get("partner")} - {None})
    hid |= {n for n in WHISPER_HIDE.get(sid, [])}
    drawn = [n for n in names if n not in hid and n not in cleared]
    crew = 99.0
    loc3 = np.asarray(loc, float)
    for k in range(len(samp)):
        for n in drawn:
            fp = P[n][k, [8, 10, 11, 13], :2]
            if np.isfinite(fp).all():
                d_ = np.linalg.norm(fp - loc3[:2], axis=1) if loc3[2] < 3.5 else \
                    np.linalg.norm(P[n][k, :18] - loc3, axis=1)
                crew = min(crew, float(d_.min()))
    if crew < crew_min:
        return {"crew": round(crew, 2), "hard": False}
    W, H = TAKE
    face = eyes = cross = 0
    dme, hisvis, darks, wflags = [], [], [], []
    kiss_w = eyes_w = depth_w = out_w = in_w_ = ear_w = 0
    for k in range(len(samp)):
        here = [n for n in drawn if np.isfinite(P[n][k, 0, 0])]
        ibl = []
        rr = raster({n: P[n][k] for n in here}, here, M, lens, ib_out=ibl)
        ib, zb = ibl[0]
        hf = head_measure(P[fol][k], M, lens)
        disc = math.pi * max(hf["r"], 0.1) ** 2
        if rr[fol]["head_vis_px"] >= 0.6 * disc and hf["face_deg"] < 100:
            face += 1
        hl = head_measure(P[lead][k], M, lens)
        hisvis.append(rr[lead]["head_vis_px"] / (math.pi * max(hl["r"], 0.1) ** 2))
        pe, ze = M4.project(P[lead][k][[14, 15]], M, lens, TAKE)
        lid = here.index(lead)
        seen = False
        for (x, y), z in zip(pe, ze):
            if z > 0 and 0 <= x < W and 0 <= y < H and ib[int(y // RS), int(x // RS)] == lid:
                seen = True
        eyes += seen
        pm, _ = M4.project(np.vstack([mouth[k], ear[k]]), M, lens, TAKE)
        dme.append(float(np.hypot(*(pm[0] - pm[1]))) / max(hf["r"], 1.0))      # in her head radii
        reads = rr[fol]["head_vis_px"] >= 0.6 * disc and hf["face_deg"] < 100
        # decisions 105's test (never a kiss from any side) and 116's: his mouth's depth within 10 cm of her head
        # middle's, and outside her head's outline (whisper_tests)
        T = whisper_tests(ctx, k, M, lens)
        if ctx["in_words"][k]:
            kiss_w += T["kiss"]
            depth_w += not T["depth_ok"]
            out_w += not T["outline_ok"]
            in_w_ += T["in_frame"]
            eyes_w += seen
            hard_f = T["kiss"] or not T["depth_ok"] or not T["outline_ok"]
            at_ear = T["mouth_to_ear"] <= 1.0 and T["in_frame"]
            ear_w += at_ear and not hard_f
            ok_w = at_ear and reads and not hard_f and not (ctx["eyes_out"] and seen)
            wflags.append(bool(ok_w))
        # a crossing: anyone but the couple covering more than 3% of a disc twice her head round her face
        yy, xx = np.mgrid[0:H // RS, 0:W // RS]
        cx, cy, rad = hf["px"][0] / RS, hf["px"][1] / RS, 2 * hf["r"] / RS
        dmask = (xx - cx) ** 2 + (yy - cy) ** 2 <= rad ** 2
        # a crossing: anyone else's head in frame (its disc at least a third inside) nearer the lens than hers by
        # more than 0.3 m: a foreground head anywhere in the frame, not only over her face
        crossed = False
        for n in here:
            if n in (fol, lead):
                continue
            ho = head_measure(P[n][k], M, lens)
            if 0.05 < ho["z"] < hf["z"] - 0.3:
                x, y, r_ = ho["px"][0], ho["px"][1], ho["r"]
                if -0.33 * r_ <= x <= W + 0.33 * r_ and -0.33 * r_ <= y <= H + 0.33 * r_:
                    crossed = True
                    break
        cross += crossed
        dk = False
        for n in here:
            if META[n]["dark"]:
                hm = head_measure(P[n][k], M, lens)
                vc = view_class(rr[n], hm)
                if vc in ("head", "body") and (not META[n]["crowd"] or hm["r"] >= 20):
                    dk = True
        darks.append(dk)
    nk = len(samp)
    keys_ok = darks[0] and darks[-1]
    return {"crew": round(crew, 2), "face_share": round(face / nk, 2), "his_eyes_seen": round(eyes / nk, 2),
            "his_head_visible": round(float(np.mean(hisvis)), 2),
            "mouth_ear_r_median": round(float(np.median(dme)), 2), "mouth_ear_r_min": round(float(np.min(dme)), 2),
            "mouth_at_ear_share": round(float(np.mean(np.array(dme) <= 1.0)), 2),
            "words_share": round(float(np.mean(wflags)), 2) if wflags else None,
            "words_ear_frames": int(ear_w), "words_depth_fail": int(depth_w), "words_outline_fail": int(out_w),
            "words_in_frame": int(in_w_), "words_kiss_frames": int(kiss_w), "words_eyes_seen": int(eyes_w), "words_n": len(wflags),
            "crossings": int(cross), "dark_share": round(float(np.mean(darks)), 2), "dark_keys": bool(keys_ok),
            "hard": bool(crew >= crew_min and keys_ok and np.mean(darks) >= 0.9 and
                         (kiss_w + depth_w + out_w == 0 or sid not in WHISPER_KISS_HARD)), "cleared": cleared,
            "class_hidden": sorted(hid)}


def whisper_setup(sid, dense=False):
    """A whisper shot's joints, words window, targets and samples: every 6th frame, the keys and middle, and the words'
    frames (every second, or every one when dense)."""
    R = RIG_CACHE["R"]
    a, b_last, w = shot_window(sid)
    frames = list(range(a, w + 1))
    n = len(frames)
    w0, w1 = WHISPER_WORDS.get(sid, (shot_beats(sid)[0], shot_beats(sid)[1]))
    in_w = [k for k in range(n) if w0 <= G.beat_at(frames[k] / FPS) <= w1]
    samp = sorted(set(list(range(0, b_last - a + 1, 6)) + [0, (b_last - a) // 2, n - 1] +
                      (in_w if dense else in_w[::2])))
    rfs = [min(rig_frame(frames[k], sid), float(R["f1"])) for k in samp]
    names = list(R["names"])
    P = {nm: np.array([sample(R, nm, rf) for rf in rfs]) for nm in names}
    in_words = [k in set(in_w) for k in samp]
    bmid = G.beat_at((a + b_last) / 2 / FPS)
    fol, lead = main_couple(bmid)
    mouth, her_mouth = mouth_of(P[lead]), mouth_of(P[fol])
    e16, e17 = P[fol][:, 16], P[fol][:, 17]
    near16 = np.linalg.norm(e16 - mouth, axis=1) < np.linalg.norm(e17 - mouth, axis=1)
    ear = np.where(near16[:, None], e16, e17)
    hc = np.array([head_c(k) for k in P[fol]])
    tgt = (0.5 * hc + 0.25 * ear + 0.25 * mouth).mean(0)
    ctx = dict(P=P, samp=samp, fol=fol, lead=lead, names=names, mouth=mouth, ear=ear, in_words=in_words,
               her_mouth=her_mouth, eyes_out=sid in WHISPER_EYES_OUT,
               head_mid=(P[fol][:, 16] + P[fol][:, 17]) / 2 + np.array([0, 0, WHISPER_HEAD_LIFT]))
    if dense:
        return ctx, tgt
    return ctx, tgt, hc, frames, samp
def whisper_search(sid, crew_min=2.0, clear_nearest=False):
    ctx, tgt, hc, frames, samp = whisper_setup(sid)
    return _whisper_search_body(sid, crew_min, clear_nearest, ctx, tgt, hc, frames, samp)


def whisper_refine(sid, cand_list, crew_min=2.0):
    """Re-measure a search's best cameras at every frame of the words: each candidate with the kiss test and (S4.7) his
    eyes at full resolution, the words' share re-counted; the kiss rule hard. The best first."""
    ctx, tgt = whisper_setup(sid, dense=True)
    out = []
    for b in cand_list:
        r = whisper_eval(sid, b["loc"], np.asarray(b["target"], float), b["lens"], ctx, crew_min, b.get("clear_nearest", False))
        r.update({k: b.get(k) for k in ("loc", "target", "lens", "theta", "d", "h", "crop")})
        r["dense"] = True
        out.append(r)
    ok = [r for r in out if r.get("hard") and r.get("words_kiss_frames", 9) == 0]
    ok.sort(key=lambda r: (r["crossings"], -(r["words_share"] or 0), -r["face_share"], r["his_eyes_seen"]))
    return ok, out


def _whisper_search_body(sid, crew_min, clear_nearest, ctx, tgt, hc, frames, samp):
    w0, w1 = WHISPER_WORDS.get(sid, (shot_beats(sid)[0], shot_beats(sid)[1]))
    lead = ctx["lead"]
    P = ctx["P"]
    # where a landmark is required (S4.7's camcorder), the camera stands in a cone on the far side of the couple from it
    cone = None
    if WHISPER_REQ.get(sid):
        Lp = np.array(LANDMARKS[WHISPER_REQ[sid][0]], float)
        phi0 = math.degrees(math.atan2(tgt[1] - Lp[1], tgt[0] - Lp[0]))
        cone = [phi0 + d_ for d_ in range(-20, 21, 4)]
    # crops for his eyes out of frame: tighter, and the aim moved off his head toward her far side and down a little
    u = (hc - np.array([head_c(k) for k in P[lead]])).mean(0)
    u[2] = 0.0
    u /= np.linalg.norm(u) + 1e-9
    crops = [(WHISPER_R, 0.0, 0.0)]
    heights, dists = (1.6, 1.9, 2.3, 2.6), (3.5, 4.5, 5.5, 7.0, 9.0, 11.0)
    if sid in WHISPER_EYES_OUT:
        # the frame's top edge brought down between his mouth and his eyes: tighter, aimed lower (low cameras only:
        # the camcorder 28 m off needs a near-level line)
        crops = [(r_, s_, dz) for r_ in (140.0, 170.0, 200.0, 240.0) for s_ in (0.0, 0.07, 0.14)
                 for dz in (-0.06, -0.10, -0.14)]
        heights, dists = (1.6, 1.9), (7.0, 9.0, 11.0, 13.0, 15.0)
        if not WHISPER_REQ.get(sid):
            crops = [(r_, s_, dz) for r_ in (140.0, 200.0) for s_ in (0.07, 0.14) for dz in (-0.06, -0.12)]
            heights, dists = (1.6, 2.3), (4.5, 7.0, 9.0, 11.0)
    res = []
    for h in heights:
        for d in dists:
            for th in (cone or range(0, 360, 10 if sid in WHISPER_EYES_OUT else 5)):
                loc = [tgt[0] + d * math.cos(math.radians(th)), tgt[1] + d * math.sin(math.radians(th)), h]
                ix, iy = WORLD["hall"]["interior_x"], WORLD["hall"]["interior_y"]
                if not (ix[0] + 0.4 <= loc[0] <= ix[1] - 0.4 and iy[0] + 0.4 <= loc[1] <= iy[1] - 0.4):
                    continue        # inside the hall's walls (the search doesn't see the set otherwise)
                dist = math.hypot(d, h - tgt[2])
                for r_t, s_, dz in crops:
                    lens = round(r_t * dist * M4.SENSOR / (HEAD_R_M * TAKE[0]), 1)
                    t_ = np.asarray(tgt, float) + u * s_ + np.array([0, 0, dz])
                    r = whisper_eval(sid, loc, t_, lens, ctx, crew_min, clear_nearest)
                    r.update(loc=[round(v, 3) for v in loc], target=[round(float(v), 3) for v in t_], lens=lens,
                             theta=round(th, 1), d=d, h=h, crop=[r_t, s_, dz])
                    res.append(r)
    ok = [r for r in res if r.get("hard")]
    # the brief's order: no crowd head across her face, his mouth at her ear in frame, her face reading
    ok.sort(key=lambda r: (r["crossings"], -(r["words_share"] or 0), r.get("words_kiss_frames", 0),
                           -r["mouth_at_ear_share"], -r["face_share"], r["his_eyes_seen"], r["mouth_ear_r_median"]))
    # the near misses: every camera with the required landmark in frame, by why it fails the hard rules
    reqok = [r for r in res if not r.get("req_fail")]
    near = sorted([r for r in reqok if not r.get("hard")],
                  key=lambda r: (-(r.get("words_share") or 0), -(r.get("crew") or 0)))[:12]
    why = {"crew": sum(1 for r in reqok if (r.get("crew") or 0) < crew_min),
           "rule2": sum(1 for r in reqok if r.get("crew") is not None and r.get("crew") >= crew_min and
                        not (r.get("dark_keys") and (r.get("dark_share") or 0) >= 0.9)),
           "kiss": sum(1 for r in reqok if r.get("words_kiss_frames") and sid in WHISPER_KISS_HARD)}
    return {"near": near, "why_not_hard": why, "n_req_ok": len(reqok),
            "sid": sid, "crew_min": crew_min, "clear_nearest": clear_nearest, "n": len(res), "n_hard": len(ok),
            "samples": [frames[k] for k in samp], "words": [w0, w1], "best": ok[:200],
            "req_fail": sum(1 for r in res if r.get("req_fail")), "req": WHISPER_REQ.get(sid),
            "best_crew_overall": max((r["crew"] for r in res if r.get("crew") is not None), default=None)}




# ------------------------------------------------ the whispers on decisions 116's tests (depth, outline), wide search

def whisper_geometry(ctx, loc, tgt, lens):
    """A static camera's words frames in one pass, without the raster: frames failing depth, outline, kiss; frames with
    his mouth at her ear; frames with mouth and ear in frame."""
    w = ctx["words_k"]
    M = M4.look_at(np.asarray(loc, float), np.asarray(tgt, float))
    P, fol, lead = ctx["P"], ctx["fol"], ctx["lead"]
    n = len(w)
    f = lens / M4.SENSOR * TAKE[0]
    arr = [ctx["mouth"][w], ctx["head_mid"][w], ctx["her_mouth"][w], ctx["ear"][w]]
    hf = np.array([head_c(P[fol][k]) for k in w])
    hl = np.array([head_c(P[lead][k]) for k in w])
    px, z = M4.project(np.vstack(arr + [hf, hl]), M, lens, TAKE)
    px = px.reshape(6, n, 2)
    z = z.reshape(6, n)
    R_out = np.maximum(WHISPER_HEAD_R * f / z[1], 1.0)
    r_her = np.maximum(HEAD_R_M * f / z[4], 1.0)
    r_him = np.maximum(HEAD_R_M * f / z[5], 1.0)
    d = lambda i, j: np.linalg.norm(px[i] - px[j], axis=1)
    depth_bad = np.abs(z[0] - z[1]) > WHISPER_DEPTH_M
    out_bad = d(0, 1) <= R_out
    d_mm, d_me = d(0, 2) / r_her, d(0, 3) / r_her
    L = P[lead][w]
    face = L[:, 0] - hl
    face /= np.linalg.norm(face, axis=1)[:, None] + 1e-9
    to = np.asarray(loc, float) - hl
    to /= np.linalg.norm(to, axis=1)[:, None]
    back = (face * to).sum(1) < math.cos(math.radians(BEHIND_DEG))
    overlap = d(4, 5) < 0.8 * (r_her + r_him)
    kiss = (d_mm < 0.9) | (d_me >= d_mm) | (back & overlap)
    W, H = TAKE
    inn = np.ones(n, bool)
    for i in (0, 3):
        inn &= (px[i][:, 0] >= 0.03 * W) & (px[i][:, 0] <= 0.97 * W) & (px[i][:, 1] >= 0.03 * H) & (px[i][:, 1] <= 0.97 * H)
    inn &= (z[0] > 0.1)
    bad = depth_bad | out_bad | kiss
    return {"depth": int(depth_bad.sum()), "outline": int(out_bad.sum()), "kiss": int(kiss.sum()), "bad": int(bad.sum()),
            "ear": int((~bad & (d_me <= 1.0) & inn).sum()), "in": int(inn.sum()), "n": n}


def whisper_candidates(sid, ctx, crops):
    w = ctx["words_k"]
    aim = np.mean([0.5 * ctx["mouth"][k] + 0.5 * ctx["ear"][k] for k in w], 0)
    ix, iy = WORLD["hall"]["interior_x"], WORLD["hall"]["interior_y"]
    out = []
    for el in (-6, 0, 6, 12, 18, 24, 30, 33, 36, 39, 42, 45, 48, 51, 54, 57, 60, 66, 72, 78):
        for th in range(0, 360, 4):
            for d in (2.6, 3.0, 3.4, 4.0, 4.6, 5.4, 6.4, 8.0, 11.0):
                e = math.radians(el)
                loc = np.array([aim[0] + d * math.cos(e) * math.cos(math.radians(th)),
                                aim[1] + d * math.cos(e) * math.sin(math.radians(th)), aim[2] + d * math.sin(e)])
                if not (ix[0] + 0.4 <= loc[0] <= ix[1] - 0.4 and iy[0] + 0.4 <= loc[1] <= iy[1] - 0.4 and
                        1.2 <= loc[2] <= 8.9):
                    continue
                out.append(([round(float(v), 3) for v in loc], [round(float(v), 3) for v in aim], el, th, d))
    return out, crops


def support_of(loc):
    """What a camera at loc stands on: the floor, a mezzanine (config/ballroom.json layout), a rig overhead, or air."""
    x, y, z = loc
    if z <= 3.2:
        return "floor"
    for m in ("W", "E", "S"):
        b = BALL["layout"]["mezzanine"][m]
        if b["x"][0] <= x <= b["x"][1] and b["y"][0] <= y <= b["y"][1] and 5.2 <= z <= 6.6:
            return "mezzanine"
    return "overhead" if z >= 6.5 else "air"


def whisper7_one(a):
    sid, c, rts, want_best = a
    ctx = RIG_CACHE.setdefault("w7", {}).get(sid)
    if ctx is None:
        ctx, _ = whisper_setup(sid, dense=True)
        ctx["words_k"] = [k for k in range(len(ctx["samp"])) if ctx["in_words"][k]]
        RIG_CACHE["w7"][sid] = ctx
    loc, aim, el, th, d = c
    out = []
    for rt in sorted(rts, reverse=True):
        lens = round(rt * float(np.linalg.norm(np.array(loc) - np.array(aim))) * M4.SENSOR / (HEAD_R_M * TAKE[0]), 1)
        g = whisper_geometry(ctx, loc, aim, lens)
        if g["in"] == g["n"]:
            out.append(dict(loc=loc, target=aim, lens=lens, crop=[rt, 0.0, 0.0], el=el, theta=th, d=d, h=round(loc[2], 2),
                            support=support_of(loc),
                            **{k: g[k] for k in ("depth", "outline", "kiss", "bad", "ear", "in", "n")}))
            if len(out) == 2:
                break
    return out


def whisper7(sid, rts, procs=6, cap=60):
    """Every camera in the hall on decisions 116's tests: the geometry over all words frames, then the raster, crew
    space and rule 2 (whisper_eval) on the best cap of the clean ones, or of the fewest-failing ones if none is clean."""
    from multiprocessing import Pool
    ctx, _ = whisper_setup(sid, dense=True)
    ctx["words_k"] = [k for k in range(len(ctx["samp"])) if ctx["in_words"][k]]
    cands, _ = whisper_candidates(sid, ctx, rts)
    with Pool(procs, initializer=init_worker) as pool:
        geo = [g for L in pool.map(whisper7_one, [(sid, c, rts, True) for c in cands], chunksize=24) for g in (L or [])]
        clean = [g for g in geo if g["bad"] == 0]
        pref = {"floor": 0, "mezzanine": 0, "overhead": 1, "air": 1}
        pool_ = []
        bands = ((-90, 31), (31, 46), (46, 61), (61, 90))
        for lo, hi in bands:          # each elevation band's best, so the lower ones aren't crowded out by the steep ones
            b = [g for g in geo if lo <= g["el"] < hi]
            b.sort(key=lambda g: (g["bad"], -g["ear"], g["crop"][0]))
            pool_ += b[:cap]
        res = pool.map(whisper7_full, [(sid, g) for g in pool_], chunksize=1)
    ok = [r for r in res if r.get("hard")]
    band = lambda r: next(i for i, (lo, hi) in enumerate(((-90, 31), (31, 46), (46, 61), (61, 90))) if lo <= r["el"] < hi)
    ok.sort(key=lambda r: (band(r), r["crossings"], -r["words_ear_frames"], -(r["words_share"] or 0)))
    near = sorted([r for r in res if not r.get("hard")], key=lambda r: ((r.get("bad") or 0), -(r.get("ear") or 0)))[:15]
    best_geo = sorted(geo, key=lambda g: (g["bad"], -g["ear"]))[:5]
    n_w = len(ctx["words_k"])
    return {"sid": sid, "words": [WHISPER_WORDS[sid][0], WHISPER_WORDS[sid][1]], "n": len(cands), "n_geo": len(geo),
            "n_clean": len(clean), "evaluated": len(res), "n_hard": len(ok), "best": ok[:40], "near": near, "bands": {f"{lo}_{hi}": {
                "evaluated": sum(lo <= r["el"] < hi for r in res), "hard": sum(lo <= r["el"] < hi for r in ok),
                "best_bad": min((g["bad"] for g in geo if lo <= g["el"] < hi), default=None)}
                for lo, hi in ((-90, 31), (31, 46), (46, 61), (61, 90))},
            "best_geo": best_geo, "req": [], "words_n": n_w, "supports_clean": {k: sum(g["support"] == k for g in clean)
                                                                              for k in pref}}


def whisper7_full(a):
    sid, g = a
    ctx = RIG_CACHE["w7"][sid] if sid in RIG_CACHE.get("w7", {}) else None
    if ctx is None:
        ctx, _ = whisper_setup(sid, dense=True)
        ctx["words_k"] = [k for k in range(len(ctx["samp"])) if ctx["in_words"][k]]
        RIG_CACHE.setdefault("w7", {})[sid] = ctx
    r = whisper_eval(sid, g["loc"], np.asarray(g["target"], float), g["lens"], ctx, CREW_M, False)
    r.update({k: g[k] for k in ("loc", "target", "lens", "crop", "el", "theta", "d", "h", "support", "bad", "ear")})
    return r


def whisper_frames_table(sid, spec, cleared=()):
    """The words frames' test values for a static camera (decisions 116: print them for the shots kept)."""
    ctx, _ = whisper_setup(sid, dense=True)
    M = M4.look_at(np.asarray(spec["loc"], float), np.asarray(spec["target"], float))
    a = shot_window(sid)[0]
    rows = []
    for k in range(len(ctx["samp"])):
        if ctx["in_words"][k]:
            t = whisper_tests(ctx, k, M, float(spec["lens"]))
            f = a + ctx["samp"][k]
            rows.append({"frame": f, "beat": round(float(G.beat_at(f / FPS)), 3), **t})
    return rows


# ---------------------------------------------------------------- stills, sheets


def run_stills(results, only=None):
    job = [still_job(results[s]) for s in ALL_SHOTS if s in results and (not only or s in only)]
    jp = OUT / "stills_job.json"
    jp.write_text(json.dumps({"size": STILL, "landmarks": LANDMARKS, "shots": job}))
    cmd = ["blender", "-b", "--factory-startup", "-t", "4", "--python", str(ROOT / "blender" / "m5_camera_stills.py"),
           "--", "--job", str(jp)]
    print(" ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)


def sheet(results, q19_only=False):
    from PIL import Image, ImageDraw
    tw, th = STILL
    cap = 64
    ids = [s for s in ALL_SHOTS if s in results and (OUT / s / "still.png").exists()]
    if q19_only:
        ids = [s for s in ids if results[s]["checks"]["4_q19"]["flagged"] and s not in (CAMERA_REAL or set())]
    cols = 4 if not q19_only else 3
    rows_n = math.ceil(len(ids) / cols)
    im = Image.new("RGB", (tw * cols, (th + cap) * rows_n + 40), (16, 16, 18))
    d = ImageDraw.Draw(im)
    title = ("M5 cameras: workbench stills at each computed shot's middle frame (mannequins from the rig's joints; the "
             "Follow red, dark-skinned skin brown, mixed-role couples violet, the instructor teal, the crowd slate; "
             "hidden dancers not drawn; second pass, with the solved crowd)") if not q19_only else \
        ("Question 19, second pass: the route (b) shots (the 2015 packed wides exempt, camera-real) with a "
         "dark-skinned or mixed-role dancer, class or crowd, under 40 px head radius at a key (1280x704); rings: each "
         "flagged dancer at the middle frame, with the key's radius")
    d.text((8, 12), title, fill=(235, 235, 235))
    for i, sid in enumerate(ids):
        sh = results[sid]
        C = sh["checks"]
        x0, y0 = (i % cols) * tw, 40 + (i // cols) * (th + cap)
        st = Image.open(OUT / sid / "still.png").convert("RGB").resize((tw, th))
        dd = ImageDraw.Draw(st)
        a, b = sh["shot_frames"]
        km = (b - a) // 2
        sx = tw / TAKE[0]
        for n, x in sh["per"][km].items():
            if x["view"] == "out" or not is_flag_person(n, sh["bmid"]):
                continue
            r = max(4, x["r"] * sx * 1.6)
            flag = n in C["4_q19"]["flagged"]
            col = (255, 220, 0) if flag else (170, 120, 255) if mixed_any(n, sh["bmid"]) else (255, 150, 60)
            if q19_only and not flag:
                continue
            cx, cy = x["px"][0] * sx, x["px"][1] * sx
            dd.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=2)
            if q19_only:
                kr = next((rr["r_1280"] for rr in C["4_q19"]["rows"] if rr["who"] == n), x["r"])
                dd.text((cx + r + 2, cy - 6), f"{n} {kr:.0f}px", fill=col)
        im.paste(st, (x0, y0))
        f1, d2, b3, cr, ct = C["1_follow"], C["2_dark"], C["3_behind"], C["5_crew"], C["6_cut"]
        l1 = f"{sid} {sh['spec']['framing']} {sh['lens']:.0f}mm {sh['spec'].get('move')}  f{sh['frames'][0]}-" \
             f"{sh['frames'][-1]}  {SEQ['shots'][sid]['year']}"
        flags = []
        if f1["mode"] != "none" and not f1["pass"]:
            flags.append("1")
        if not d2["pass"]:
            flags.append("2")
        if not b3["pass"]:
            flags.append("3")
        if C["4_q19"]["flagged"]:
            flags.append("Q19")
        if not cr["pass"]:
            flags.append("5")
        if ct["lands"] not in ("anchor", "rotation"):
            flags.append(f"6:{ct['lands']}")
        if any(n["ok"] is False for n in C["7_needs"]):
            flags.append("7")
        if not C["landmarks_pass"]:
            flags.append("lm")
        if not C["required_pass"]:
            flags.append("MOTIF")
        if sh.get("repair"):
            flags.append(f"R:{sh['repair']}")
        l2 = f"hidden: {', '.join(sh['hidden']) or 'none'}; crew {cr['min_m']:.1f} m"
        l3 = "Q19: " + ("; ".join(f"{r['who']} {r['r_1280']:.0f}" for r in C["4_q19"]["rows"]) or "—")
        l4 = "flags: " + (" ".join(flags) or "none")
        for j, t in enumerate((l1, l2, l3[:100], l4)):
            d.text((x0 + 4, y0 + th + 2 + j * 15), t, fill=(255, 200, 120) if (j == 3 and flags) else (220, 220, 220))
    path = ROOT / "review" / (f"m5_cameras{SHEET_TAG}_q19.jpg" if q19_only else f"m5_cameras{SHEET_TAG}.jpg")
    im.save(path, quality=88)
    return path


# ---------------------------------------------------------------- main

META = None


def run_one(args):
    sid, spec, variant = args
    R = RIG_CACHE["R"]
    sh = compute(sid, R, spec=spec, variant=variant, write=False, step=2 if variant is None else 4)
    keep = {k: sh[k] for k in ("sid", "spec", "frames", "shot_frames", "lens", "hidden", "drawn", "main", "per",
                               "ks", "crew", "checks", "bmid", "variant", "rfs", "crowd_occl", "crowd_seen", "P_mid")}
    keep["mats"] = sh["mats"]
    keep["P"] = {n: sh["P"][n] for n in set(sh["main"]) | {"instructor"}} if variant is None else {}
    keep["stranger"] = sh["stranger"]
    keep["repair"] = None
    return keep


RIG_CACHE = {}


def init_worker():
    global META
    RIG_CACHE["R"] = load_rig()
    META = people_meta(RIG_CACHE["R"]["crowd"])
    WHISPERS_TAKEN.update(adopt_whispers())


REPAIRS = {}
WHISPERS_TAKEN = {}


def changes_vs_pass1(results):
    """Against pass 1 (renders/m5/cameras/_pass1, round 27's class without the crowd): the class dancers in view at the
    keys and the middle (head or body) lost and gained, the crowd now in view, hidden, or covering the class."""
    out = {}
    for sid, sh in results.items():
        p1 = OUT / "_pass1" / sid / "framing.json"
        f1 = json.loads(p1.read_text()) if p1.exists() else None
        inv1 = set()
        if f1:
            for kk in f1["keys"].values():
                inv1 |= {n for n, x in kk["people"].items() if x["view"] in ("head", "body")}
        a, b = sh["shot_frames"]
        inv2, crowd2 = set(), set()
        for k in (0, (b - a) // 2, len(sh["frames"]) - 1):
            for n, x in sh["per"][k].items():
                if x["view"] in ("head", "body"):
                    (crowd2 if META[n]["crowd"] else inv2).add(n)
        out[sid] = {"class_lost": sorted(inv1 - inv2), "class_gained": sorted(inv2 - inv1),
                    "crowd_in_view": len(crowd2), "crowd_dark_in_view": sum(META[n]["dark"] for n in crowd2),
                    "crowd_hidden_by_rule": [n for n in sh["hidden"] if META[n]["crowd"]],
                    "class_covered_by_crowd": sh["crowd_occl"], "repair": (REPAIRS.get(sid) or {}).get("chosen"),
                    "camera_moved_m": round(float(np.linalg.norm(np.array(f1["camera_first"]) -
                                                                 sh["mats"][0][:3, 3])), 2) if f1 else None,
                    "lens_pass1": f1["lens_mm"] if f1 else None, "lens": sh["lens"]}
    return out


WHISPER_PLAN = {
    # S4.7 and S4.7b: the accepted positions, a wider lens (97.4 -> 60 mm, both) and the aim tilted and panned (S4.7b panned 7.5 deg and tilted
    # 1.5; S4.7 tilted 3 and panned 3) so a dark-skinned dancer's face is in frame (C47, the coordinator's re-render notes); same perspective
    "S4.7": dict(cand="B", loc=[2.733, -5.566, 4.363], target=[-0.265, -2.567, 1.713], lens=60.0, cleared=[]),
    "S4.7b": dict(cand="B", loc=[3.771, -0.854, 4.36], target=[0.216, -3.032, 1.6], lens=60.0, cleared=[]),
    "S6.9": dict(cand="A", loc=[2.941, -6.128, 3.205], target=[0.224, -4.919, 1.557], lens=99.3, cleared=[]),
    "S7.2": dict(cand="A", loc=[4.198, -6.347, 3.981], target=[0.088, -4.851, 1.557], lens=97.4, cleared=[]),
    "S11.8": dict(cand="A", loc=[4.122, -6.703, 3.982], target=[0.127, -4.925, 1.558], lens=146.0,
                  cleared=["clone_follow_E02a", "clone_follow_E03a", "clone_lead_E02a", "clone_lead_E03a"])}


def adopt_whispers():
    """The whisper shots take --whisper's best camera where it shows his mouth at her ear with her face reading during
    the words (its words_share over 0); otherwise the planned camera stays and the search is reported."""
    found = {}
    for d in ("_whisper5", "_whisper6", WHISPER_DIR):        # pass 5's and 6's searches, then this one's where re-run
        p = OUT / d / "search.json"
        if p.exists():
            for o in json.loads(p.read_text()):
                found[o["sid"]] = o
    took = {}
    for o in found.values():
        b = o["best"][0] if o["best"] else None
        sid = o["sid"]
        if b and (b.get("words_ear_frames") or b.get("words_share") or 0) > 0:
            SPECS[sid] = dict(kind="fixed", loc=b["loc"], target=b["target"], lens=b["lens"], move="static",
                              framing="close", follow="face", hide="auto_class", hide_also=sorted(set(b.get("cleared", [])) | set(WHISPER_HIDE.get(sid, []))),
                              subject=SPECS[sid]["subject"], side=f"static, {b['h']} m high, {b['d']} m off",
                              why=(f"decisions 116: --whisper7; depth and outline clean at every words frame, his mouth "
                                   f"at her ear in {b['words_ear_frames']} of {b['words_n']}" if "words_ear_frames" in b else
                                   f"decisions 102: --whisper on round 33's leaned joints; his mouth at her ear with her "
                                   f"face reading in {b['words_share']:.0%} of the words' frames"),
                              req={x: "in" for x in (o.get("req") or [])},
                              whisper={k: b.get(k) for k in ("words_share", "mouth_at_ear_share", "face_share",
                                                             "his_eyes_seen", "crossings", "crew", "words_kiss_frames",
                                                             "words_eyes_seen", "words_n", "crop", "words_ear_frames",
                                                             "words_depth_fail", "words_outline_fail", "support")})
            if sid == "S11.8":
                SPECS[sid]["provisional"] = None
            took[sid] = b
    # decisions 120: the cameras the human accepted (human interventions 44), from scratch/m5_whisper_candidates/ (their
    # positions and lists copied here so the plan doesn't depend on scratch): the last word on these five shots
    for sid, t in WHISPER_PLAN.items():
        SPECS[sid] = dict(kind="fixed", loc=list(t["loc"]), target=list(t["target"]), lens=t["lens"], move="static",
                          framing="close", follow="face", hide="auto_class", hide_also=list(t["cleared"]),
                          _cleared_crowd=list(t["cleared"]), subject=SPECS[sid]["subject"],
                          side=f"static, {t['loc'][2]:.1f} m high (candidate {t['cand']})", req={},
                          why=f"decisions 120, human interventions 44: candidate {t['cand']} of "
                              f"scratch/m5_whisper_candidates (scripts/m5/whisper_candidates.py; log/drafts/m5_cameras8.md)")
        SPECS[sid]["provisional"] = None
    return took


def main():
    global META, CAMERA_REAL
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", default="")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--variants", action="store_true")
    ap.add_argument("--no-repair", action="store_true")
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--still-shots", default="", help="render only these shots' stills (the rest kept)")
    ap.add_argument("--sheet", action="store_true")
    ap.add_argument("--procs", type=int, default=4)
    ap.add_argument("--whisper", default="", help="decisions 92 C25: the raised whisper search on these shots")
    ap.add_argument("--whisper7", default="", help="decisions 116's tests: the wide search on these whisper shots")
    ap.add_argument("--whisper-refine", default="", help="re-rank a search's best 30 at every frame of the words")
    a = ap.parse_args()
    t0 = time.time()
    init_worker()
    R = RIG_CACHE["R"]
    if a.whisper7:
        wd = OUT / WHISPER_DIR
        wd.mkdir(parents=True, exist_ok=True)
        p7 = wd / "search.json"
        have = {o["sid"]: o for o in json.loads(p7.read_text())} if p7.exists() else {}
        for sid in a.whisper7.split(","):
            o = whisper7(sid, WHISPER_CROPS.get(sid, (90.0, 110.0, 150.0)), a.procs)
            have[sid] = o
            p7.write_text(json.dumps(list(have.values()), indent=1, default=str))
            b = o["best"][0] if o["best"] else None
            print(sid, "cands", o["n"], "clean on every test", o["n_clean"], o["supports_clean"], "hard", o["n_hard"],
                  "best", json.dumps({k: b[k] for k in ("loc", "lens", "support", "words_ear_frames", "words_n", "crew",
                                                          "crossings", "dark_share", "face_share")} if b else None), flush=True)
        print(f"done in {time.time() - t0:.0f} s")
        return
    if a.whisper_refine:
        from multiprocessing import Pool
        wd = OUT / WHISPER_DIR
        S_ = json.loads((wd / "search.json").read_text())
        todo = [o for o in S_ if o["sid"] in a.whisper_refine.split(",") and o["best"]]
        with Pool(min(a.procs, len(todo)), initializer=init_worker) as pool:
            res = pool.starmap(whisper_refine, [(o["sid"], o["best"]) for o in todo])
        for o, (ok, allr) in zip(todo, res):
            o["refined"] = {"n": len(allr), "kiss_free": len(ok), "crossings": min((r["crossings"] for r in ok), default=None)}
            if ok:
                o["best"] = ok + [b for b in o["best"] if b["loc"] not in [x["loc"] for x in ok]]
            print(o["sid"], "refined", len(allr), "kiss-free and hard", len(ok), json.dumps(ok[0] if ok else {}, default=str)[:400])
        (wd / "search.json").write_text(json.dumps(S_, indent=1, default=str))
        print(f"done in {time.time() - t0:.0f} s")
        return
    if a.whisper:
        from multiprocessing import Pool
        jobs = [(s, 2.0, False) for s in a.whisper.split(",")]
        with Pool(min(a.procs, len(jobs)), initializer=init_worker) as pool:
            out = pool.starmap(whisper_search, jobs)
        wd = OUT / (WHISPER_DIR + ("_noreq" if __import__("os").environ.get("CP_WHISPER_NOREQ") else "") +
                    ("_noeyes" if __import__("os").environ.get("CP_WHISPER_NOEYES") else ""))
        wd.mkdir(parents=True, exist_ok=True)
        (wd / "search.json").write_text(json.dumps(out, indent=1, default=str))
        for o in out:
            print(o["sid"], o["crew_min"], o["clear_nearest"], o["n_hard"], "of", o["n"], json.dumps(o["best"][:1], default=str))
        print(f"done in {time.time() - t0:.0f} s")
        return
    WHISPERS_TAKEN.update(adopt_whispers())
    CAMERA_REAL = {s for s in SPECS if SEQ["shots"][s]["year"] == "2015" and
                   (SPECS[s]["framing"] == "wide" or s == "S1.4")} | ({"S8.2", "S11.7"} & set(SPECS))  # decisions 68
    ids = [s for s in (a.shots.split(",") if a.shots else ALL_SHOTS) if s in SPECS]
    from multiprocessing import Pool
    with Pool(a.procs, initializer=init_worker) as pool:
        res = pool.map(run_one, [(s, SPECS[s], None) for s in ids])
        results = {r["sid"]: r for r in res}
        print(f"computed {len(results)} shots in {time.time() - t0:.0f} s", flush=True)
        if not a.no_repair:
            failing = [s for s in ids if not hard_ok(results[s])]
            print(f"repairing {len(failing)}: {failing}", flush=True)
            rep = pool.map(repair_one, failing)
            redo = []
            for sid, chosen, tried in rep:
                REPAIRS[sid] = {"chosen": chosen[0] if chosen else None, "tried": tried,
                                "base_fails": [k for k, ok in (("2_dark", results[sid]["checks"]["2_dark"]["pass"]),
                                                               ("5_crew", results[sid]["checks"]["5_crew"]["pass"]),
                                                               ("required", results[sid]["checks"]["required_pass"]))
                                               if not ok]}
                if chosen:
                    redo.append((sid, chosen[1], None))
            for r in pool.map(run_one, redo):
                r["repair"] = REPAIRS[r["sid"]]["chosen"]
                results[r["sid"]] = r
            print(f"repaired {len(redo)} of {len(failing)} in {time.time() - t0:.0f} s", flush=True)
    for s in ids:
        save_min(results[s])
    variants = {}
    if a.variants:
        jobs = []
        for s in ids:
            if results[s]["checks"]["4_q19"]["flagged"]:
                for vn, vs in variant_specs(s).items():
                    jobs.append((s, vs, vn))
        with Pool(a.procs, initializer=init_worker) as pool:
            vres = pool.map(run_one, jobs)
        for (s, _, vn), v in zip(jobs, vres):
            variants.setdefault(s, {})[vn] = judge_variant(results[s], v)
        (OUT / "q19_variants.json").write_text(json.dumps(variants, indent=1))
    if not a.shots:
        write_config(results, R, variants)
    tb = table(results)
    (OUT / "checks.md").write_text(tb + "\n")
    q = q19_summary(results)
    (OUT / "q19.json").write_text(json.dumps(q, indent=1))
    sm = summary(results)
    (OUT / "summary.json").write_text(json.dumps(sm, indent=1))
    ch = changes_vs_pass1(results)
    (OUT / "changes_vs_pass1.json").write_text(json.dumps(ch, indent=1))
    seen = {s: results[s]["crowd_seen"] for s in ids if results[s]["crowd_seen"]}
    (OUT / "crowd_seen.json").write_text(json.dumps(seen, indent=1))
    (OUT / "repairs.json").write_text(json.dumps(REPAIRS, indent=1, default=str))
    if a.check:
        print(tb)
        print(json.dumps(sm))
        print(json.dumps({k: v for k, v in q.items() if k != "rows"}))
    if a.stills:
        run_stills(results, set(a.still_shots.split(",")) if a.still_shots else None)
    if a.sheet:
        print(sheet(results), sheet(results, q19_only=True))
    pj = CROWD / "people.json"
    print("crowd people.json", time.strftime("%H:%M:%S", time.localtime(pj.stat().st_mtime)) if pj.exists() else None)
    print(f"done in {time.time() - t0:.0f} s", flush=True)


def save_min(sh):
    """The main process's copy of a shot's outputs (the workers computed them; write them once here)."""
    out = OUT / sh["sid"]
    out.mkdir(parents=True, exist_ok=True)
    np.savez(out / "camera.npz", frames=np.array(sh["frames"]), matrix_world=sh["mats"], lens=sh["lens"],
             sensor_width=M4.SENSOR, size=np.array(TAKE), rig_frames=np.array(sh["rfs"]))
    (out / "hidden.json").write_text(json.dumps({"hidden": sh["hidden"], "rule": M4.CFG["hidden_rule"] +
                                                 " (scripts/m4_camera.py's rule; M5: any joint, the shot's subject)"},
                                                indent=1))
    (out / "framing.json").write_text(json.dumps(framing_report(sh), indent=1))


if __name__ == "__main__":
    main()
