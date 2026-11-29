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
CAST = jload("config/m5_cast.json")
SKINS = jload("config/m5_figure_skins.json")["figures"]
WORLD = jload("config/world.json")
BALL = jload("config/ballroom.json")
SEEDS = jload("config/seeds.json")
G = Grid()
FPS = 30
RIG = ROOT / "renders" / "m3" / "dance"
SPANS = ["verse1", "rotation1", "chorus1", "chorus1_tail", "verse2", "rotation2", "chorus2", "verse3"]
CROWD = ROOT / "renders" / "m5" / "crowd_solved"
OUT = ROOT / "renders" / "m5" / "cameras"
CFG_OUT = ROOT / "config" / "m5_cameras.json"
TAKE, FULL, STILL = (1280, 704), (1920, 1080), (640, 352)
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
    "coat": tuple(_P["coat"]), "coat_rack": (4.55, -15.5, 1.2), "camcorder": (8.4, 12.8, 1.35),
    "backroom_door": (10.0, 14.4, 1.2), "tapes": (12.0, 14.3, 1.2), "dj_booth": (-3.4, 17.15, 1.75),
    "dj_monitor": (-4.05, 17.2, 2.17), "hall_window": tuple(_P["hall_window"]),
    "apartment_window": tuple(_P["apartment_window"]), "banner": tuple(_P["banner"]),
    "folding_chair": (-6.35, 0.85, 0.5), "string_lights": (0.0, 3.6, 4.5), "doorman": (7.45, -14.55, 1.6),
    "corner_table": (-8.55, -8.4, 0.9), "chair_w1": (-7.9, -4.2, 0.5), "chair_e1": (7.9, -4.2, 0.5),
    "corner_table_e": (8.55, -8.4, 0.9),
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
        P[n] = {"role": d.get("role", "lead"), "dark": d.get("skin") == "dark", "skin": d.get("skin", "light"),
                "east_asian": bool(d.get("east_asian")), "woman": bool(d.get("woman")), "lane": None,
                "fig": d.get("fig"), "crowd": True, "partner": d.get("partner")}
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


def partner_of(who, b, meta):
    for L, F, _ in couples_at(b, meta):
        if who == F:
            return L
        if who == L:
            return F
    return None


# ---------------------------------------------------------------- the rig's joints on one timeline


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:16]


def load_rig():
    frames, kp, src = [], {}, {}
    for s in SPANS:
        J = np.load(RIG / s / "joints.npz")
        names = [str(n) for n in J["names"]]
        frames.append(np.asarray(J["frames"], int))
        for n in names:
            kp.setdefault(n, []).append(J[f"kp_{n}"].astype(np.float32))
        src[s] = {"frames": [int(J["frames"][0]), int(J["frames"][-1])], "sha256_16": sha(RIG / s / "joints.npz")}
    fr = np.concatenate(frames)
    if not np.all(np.diff(fr) == 1):
        raise SystemExit("the rig's spans are not contiguous")
    kp = {n: np.concatenate(v) for n, v in kp.items()}
    crowd = {}
    if CROWD.exists():
        pj = CROWD / "people.json"
        crowd = json.loads(pj.read_text()) if pj.exists() else {}
        for s in SPANS:
            p = CROWD / s / "joints.npz"
            if not p.exists():
                continue
            J = np.load(p)
            i0 = int(J["frames"][0]) - int(fr[0])
            for k in J.files:
                if k.startswith("kp_"):
                    n = k[3:]
                    if n not in kp:
                        kp[n] = np.full((len(fr), 66, 3), np.nan, np.float32)
                    kp[n][i0:i0 + len(J[k])] = J[k]
            src["crowd:" + s] = {"sha256_16": sha(p)}
    return {"f0": int(fr[0]), "f1": int(fr[-1]), "kp": kp, "names": list(kp), "src": src, "crowd": crowd}


def sample(R, name, rf):
    """A person's 66 points at a (fractional) rig frame, clamped to the rig's span (the start pose held before it)."""
    A = R["kp"][name]
    x = min(max(rf - R["f0"], 0.0), len(A) - 1.0)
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


def shot_window(sid):
    S = SEQ["shots"][sid]
    a = int(round(S["t"][0] * FPS))
    b = int(round(S["t"][1] * FPS)) - 1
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
    "S1.1": dict(kind="fixed", preset="prop_door_open", move="static", framing="wide", follow="none", held=True,
                 door_open=0.7,
                 subject="the hall seen from the dark lobby as the door opens", side="the door (-Y end)",
                 why="the ballroom's prop_door_open (door 0.7): from the lobby through the door onto the warm hall; "
                     "the class far off in its lanes, the crowd's 2015 floor (64 couples) to come"),
    "S1.2": dict(kind="fixed", loc=[-1.75, -13.4, 5.8], target=[-4.99, 5.97, 2.02], lens=28, move="static",
                 framing="wide", follow="figure", held=True, subject="the 2015 floor, the class in its lanes",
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
                 lens=50, move="track", smooth_s=1.2, framing="medium", follow="face",
                 subject="the clean sugar push, Lead 1 and the Follow", side="-Y side of lane 3",
                 why="M4's S2.2 framing (thighs up, 25 degrees toward his back so her face reads), its camera moved 0.5 m "
                     "onto lane 2's line by the lane lock (M4's stood 1.6 m from follow1) with the lens scaled to keep "
                     "the framing; his glance at the camcorder (27.5-28.5) turns his head toward the +X/+Y corner"),
    "S2.3": dict(kind="facing", person="follow3", phi=20, dist=2.3, height=1.05, aim="head", aim_dz=0.0, lens=40,
                 move="follow_face", framing="close", follow="face", toward="string_lights", toward_split=0.3,
                 subject="the Follow's face, smiling", side="her front, below her eyeline",
                 why="close from just under her eyeline so the string lights hang in the top of the frame; lane 4's "
                     "couple soft behind her"),
    "S2.4": dict(kind="overhead", track="couple", z=8.75, lens=24, move="static", framing="wide",
                 follow="figure", subject="the couple travelling the slot, from above", side="overhead",
                 why="the ballroom's overhead over lane 3, static so the travel crosses the frame; lanes 2 and 4 in "
                     "the frame's top and bottom"),
    "S2.5": dict(kind="facing", person="follow3", phi=-20, dist=3.0, height=1.5, aim="head", aim_dz=0.0, lens=85,
                 move="follow_face", framing="close", follow="face", toward="dj_booth", face_beat=43.5,
                 subject="Lead 1 at her ear in the whip's closed hold", side="-Y side of lane 3",
                 lm=["dj_booth", "dj_monitor"],
                 why="close two-shot of their heads on the line to the DJ booth, so the DJ and his monitor sit in "
                     "the background over her shoulder"),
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
                 track="follow", smooth_s=2.0, framing="wide", follow="figure",
                 subject="the instructor's raised hand, the line of couples beyond it", side="the stage end (+Y), "
                 "behind the instructor", lm=["instructor"],
                 why="from behind and above the instructor's left shoulder down the class line: her raised hand in "
                     "the foreground, the follows walking one lane toward -Y, follow0 walking round the +X end"),
    "S3.2": dict(kind="orbit", track="hands", yside=1, favour="both", az=0, dist=2.45, height=1.15, aim_z="hands",
                 aim_dz=0.05, lens=100, move="track", smooth_s=0.8, framing="insert", follow="part",
                 subject="Lead 2's hand and hers, the signet ring", side="+Y side of lane 2 (in lane 3)",
                 why="close on the connection in profile; lane 1's couple (both dark-skinned) soft behind"),
    "S3.2a": dict(kind="fixed", loc=[1.6, -11.8, 1.62], target=[-0.2, 3.0, 1.45], lens=85, move="pan",
                  track="leads", framing="medium", follow="none", hide="near",
                  subject="the line of leads, one behind another", side="the -Y end, along the line",
                  why="long lens along the line of leads (each in profile, facing his slot), the follows passing "
                      "between them"),
    "S3.2b": dict(kind="fixed", loc=[5.2, -10.6, 1.25], target=[-0.4, 3.0, 1.0], lens=28, move="static",
                  framing="wide", follow="figure", subject="every couple's hands joined down the floor",
                  side="the -Y/+X corner, at hand height",
                  why="low diagonal across the lanes so each couple's joined hands stand in a row"),
    "S4.1": dict(kind="orbit", track="couple", yside=-1, favour="follow", az=12, dist=4.8, height=1.9, aim_z=1.0,
                 lens=32, lanes_over=2, move="track", smooth_s=1.5, framing="wide", follow="figure", hide="auto",
                 subject="the sugar push begins; the arrow from his side", side="-Y side of lane 2 (in lane 0)",
                 why="full figures from two lanes over, a little raised so lane 1 stays below them: the walk in, the "
                     "tape's pause, and room on his side of the frame for the arrow"),
    "S4.2": dict(kind="orbit", track="hands", yside=-1, favour="both", az=0, dist=2.45, height=1.1, aim_z="hands",
                 aim_dz=0.0, lens=100, move="track", smooth_s=0.6, framing="insert", follow="part",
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
                 aim_off_partner=0.18,
                 move="follow_face", framing="close", follow="face", toward="camcorder", face_beat=102.0,
                 subject="Lead 2's lips at her ear, his face out of frame", side="her front",
                 lm=["camcorder"],
                 why="close on her face in the closed hold, his jaw at the frame edge, the camcorder's red light in "
                     "the background"),
    "S4.7a": dict(kind="fixed", preset="mezzanine_down", move="static", framing="wide", follow="figure",
                  subject="the whole floor in sugar pushes", side="the -X mezzanine rail",
                  why="the ballroom's mezzanine_down"),
    "S4.7b": dict(kind="facing", person="follow3", phi=12, dist=2.7, height=1.5, aim="head", aim_dz=0.04, lens=135,
                  aim_off_partner=0.18,
                  move="follow_face", framing="close", follow="face", toward="arch", face_beat=110.5,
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
                 aim_dz=0.0, lens=100, move="track", smooth_s=0.6, framing="insert", follow="part",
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
                 track="lead0", framing="medium", follow="none", hide="near",
                 subject="Partner 4 walks off the floor with a box; his follow left standing",
                 side="the middle of the floor, looking to the -Y edge",
                 why="panning with lead0 from his slot toward the floor's -Y edge, follow2 standing in lane 0"),
    "S7.4": dict(kind="fixed", preset="apartment", move="static", framing="insert", follow="none",
                 exempt="no dancer in frame: through the window", subject="the apartment window across the street",
                 side="the +X street window", lm=["apartment_window", "hall_window"],
                 why="the ballroom's apartment camera: lit blue, one silhouette"),
    "S7.5": dict(kind="endslot", lane=1, x=5.6, dy=1.3, end="follow", height=1.45, aim_z=1.1, lens=50, move="pan",
                 track="couple", framing="medium", follow="figure",
                 subject="a sugar push; her phone on a chair at the floor's edge", side="the +X end, behind her",
                 lm=["chair_w1|chair_e1"],
                 why="along the slot from behind her, Partner 3 facing the lens; the -X perimeter's table and chairs "
                     "behind him, her phone buzzing on a chair"),
    "S7.6": dict(kind="facing", person="follow3", phi=-20, dist=2.4, height=1.32, aim="head", aim_dz=0.05, lens=100,
                 move="follow_face", framing="close", follow="face", face_beat=221.0,
                 subject="her face, lit blue from below", side="her front, low",
                 why="close, just under her eyeline: the blue light from below (staged at the render)"),
}

# paper: intent, a stand-in camera, stand-in positions; "pending rig" until the rig covers them
PAPER = {
    "S1.3": dict(preset="door_coat", framing="medium", subject="the Follow hangs her coat on the rack by the door",
                 side="the floor's -Y edge, looking to the door", move="static", lm=["coat_rack", "coat", "door"],
                 stand_in={"follow3": [4.75, -15.0]}, pending="the door scene's clock (S1.3 on its own clock)"),
    "S2.6": dict(loc=[9.35, -2.6, 1.8], target=[10.15, -2.0, 1.7], lens=50, framing="insert",
                 subject="her fingertips on the fogged window; the dark window across the street",
                 side="inside the +X street window", move="static", lm=["hall_window", "apartment_window"],
                 exempt="no dancer in frame: her hand on the glass", stand_in={"follow3_hand": [10.05, -2.05, 1.75]},
                 pending="an acting insert, off the floor's clock (the rig has her in the whip)"),
    "S5.2": dict(preset="prop_door", framing="medium", subject="the door sign; she passes the doorman",
                 side="the -Y end", move="pan", lm=["door_sign", "door", "doorman"],
                 stand_in={"follow3": [6.4, -14.6], "doorman": [7.45, -14.55], "stranger": [6.7, -14.4]},
                 pending="the door scene (acting, keyed poses: rig_new rank 2)"),
    "S5.3": dict(preset="prop_coat", framing="close", subject="she lifts her coat off the rack",
                 side="the -Y end", move="static", lm=["coat", "coat_rack"], stand_in={"follow3": [4.6, -14.95]},
                 pending="the door scene"),
    "S5.4": dict(preset="prop_coat", framing="close", subject="she hangs it back (dust on its shoulders)",
                 side="the -Y end", move="static", lm=["coat", "coat_rack"], stand_in={"follow3": [4.6, -14.95]},
                 pending="the door scene"),
    "S5.5": dict(loc=[4.3, -13.7, 1.5], target=[6.25, -15.9, 1.05], lens=50, framing="insert",
                 subject="her hand on the exit door's handle; her phone buzzing in the other", side="the -Y end",
                 move="static", lm=["door"], stand_in={"follow3": [5.9, -15.4]}, pending="the door scene"),
    "S5.6": dict(loc=[3.7, -13.9, 1.6], target=[5.75, -15.25, 1.5], lens=60, framing="close",
                 subject="the third dancer at her ear", side="her right, the door at the frame edge", move="static",
                 lm=["door"], stand_in={"follow3": [5.85, -15.35], "stranger": [6.05, -15.0]},
                 pending="the door scene; the stranger's shadow track (rig_new)"),
    "S5.7": dict(loc=[4.2, -10.2, 1.6], target=[5.8, -15.4, 1.4], lens=35, framing="medium",
                 subject="she turns back toward the floor", side="the floor side, looking to the door",
                 move="static", lm=["door", "exit_sign"], stand_in={"follow3": [5.8, -15.2]},
                 pending="the door scene"),
    "S8.1": dict(preset="wide_entrance", framing="wide", subject="cloned couples fill the floor, one face",
                 side="the entrance end", move="static", lm=["clock", "arch"], clones=True,
                 pending="the clone floor (64 couples in unison)"),
    "S8.2": dict(loc=[-1.75, -13.4, 5.8], target=[-4.99, 5.97, 2.02], lens=28, framing="wide",
                 subject="the floor warps; the slot line stays crisp", side="the south mezzanine", move="static",
                 lm=["clock"], clones=True, pending="the clone floor; camera-real Blender (decisions 68)"),
    "S8.3": dict(orbit=dict(lane=1, yside=-1, favour="lead", az=30, dist=3.0, height=1.45, lens=50),
                 framing="medium", subject="the leads' faces melt into each other; 'Partner 5'",
                 side="-Y side of lane 1", move="track", clones=True, pending="the clone floor"),
    "S8.3a": dict(loc=[1.0, -4.5, 1.5], target=[-7.6, -2.0, 5.2], lens=35, framing="medium",
                  subject="the mezzanine rail: rows of the same face looking down", side="the floor, looking up "
                  "at the -X mezzanine", move="static", clones=True,
                  pending="the clone floor and the mezzanine's watchers (not_rig)"),
    "S8.4": dict(orbit=dict(lane=1, yside=-1, favour="follow", az=30, dist=4.0, height=1.45, lens=36),
                 framing="medium", subject="the Follow, the only stable figure, mid-turn", side="-Y side of lane 1",
                 move="track", clones=True, pending="the clone floor (M4's S8.4 camera on the real verse 4)"),
    "S9.1": dict(loc=[34.0, -4.0, 2.2], target=[10.2, -1.0, 4.0], lens=35, framing="wide",
                 subject="the hall from outside, rain on the windows", side="the street (+X)", move="static",
                 exempt="no dancer in frame", pending="the exterior (ballroom.exterior)"),
    "S9.2": dict(preset="camcorder_corner", framing="medium", subject="inside, the floor keeps dancing; the camera "
                 "still recording", side="+X/+Y corner", move="static", lm=["camcorder"], clones=True,
                 pending="the clone floor"),
    "S9.3": dict(framing="wide", subject="a windowless building on the horizon", side="outside", move="static",
                 exempt="no dancer in frame", pending="an exterior not built (the data centre on the horizon)"),
    "S9.4": dict(framing="wide", subject="the building's lights pulse with the bass", side="outside",
                 move="static", exempt="no dancer in frame", pending="as S9.3"),
    "S9.5": dict(preset="cut_silhouette", framing="wide", subject="lights cut; the floor freezes mid-push",
                 side="low across the lanes toward the street windows", move="static", clones=True,
                 pending="the freeze (266.5)"),
    "S9.6": dict(preset="dj_face", framing="medium", subject="the DJ's face lit green by the status page",
                 side="the floor below the stage", move="static", lm=["dj_booth"], exempt="the DJ alone",
                 pending="the DJ (not cast)"),
    "S9.7": dict(preset="cut_silhouette", framing="wide", subject="silhouettes, frozen, hands joined",
                 side="low across the lanes", move="static", clones=True, pending="the freeze"),
    "S9.8": dict(orbit=dict(lane=1, yside=-1, favour="both", az=0, dist=2.45, height=1.1, lens=100),
                 framing="insert", subject="fused hands in the dark", side="-Y side of lane 1", move="static",
                 clones=True, pending="the freeze"),
    "S9.9": dict(preset="break_dark", framing="close", subject="darkness; her phone's glow on her face",
                 side="her front", move="static", clones=True, pending="the freeze; her phone"),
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
    "S11.1": dict(orbit=dict(lane=1, yside=-1, favour="lead", az=30, dist=3.0, height=1.45, lens=50),
                  framing="medium", subject="the rotation montage: a new lead every 2 counts", side="-Y side of the "
                  "montage lane", move="track", montage=True,
                  pending="solve D and its variants D_k (lead0, lead6 here)"),
    "S11.2": dict(orbit=dict(lane=1, yside=-1, favour="lead", az=30, dist=3.0, height=1.45, lens=50),
                  framing="medium", subject="the montage: lead5 then lead4 (a woman leading)", side="-Y side of "
                  "the montage lane", move="track", montage=True, pending="D_k (lanes 5, 4)"),
    "S11.3": dict(orbit=dict(lane=1, yside=-1, favour="lead", az=30, dist=3.0, height=1.45, lens=50),
                  framing="medium", subject="a lead mid-drift (Lead 1)", side="-Y side of the montage lane",
                  move="track", montage=True, pending="D_k (lane 3)"),
    "S11.4": dict(preset="overhead", framing="wide", subject="overhead: the slot", side="overhead",
                  move="static", clones=True, pending="solve D (over lane 1: the preset moved to y -4.8)"),
    "S11.5": dict(preset="prop_door", framing="medium", subject="the exit door at the end of a corridor that "
                  "wasn't there", side="the -Y end", move="static", lm=["door", "exit_sign"],
                  exempt="no dancer in frame", pending="the corridor (a set change not built)"),
    "S11.6": dict(preset="prop_coat", framing="close", subject="her coat on the rack, thick with dust",
                  side="the -Y end", move="static", lm=["coat", "coat_rack"], exempt="no dancer in frame",
                  pending="the 2026 coat (dust)"),
    "S11.6a": dict(orbit=dict(lane=1, yside=-1, favour="lead", az=30, dist=3.0, height=1.45, lens=50),
                   framing="medium", subject="the montage again (Lead 2, lane 6's lead)", side="-Y side of the "
                   "montage lane", move="track", montage=True, pending="D_k (lanes 2, 6)"),
    "S11.7": dict(loc=[-1.75, -13.4, 5.8], target=[-4.99, 5.97, 2.02], lens=28, framing="wide",
                  subject="the whole floor in unison as the choir swells", side="the south mezzanine",
                  move="static", lm=["clock"], clones=True, pending="solve D; camera-real Blender (decisions 68)"),
    "S11.7a": dict(preset="mezzanine_down", framing="wide", subject="the floor in unison, every couple the same "
                   "couple", side="the -X mezzanine", move="static", clones=True, pending="solve D"),
    "S11.8": dict(orbit=dict(lane=1, yside=-1, favour="follow", az=-10, dist=2.7, height=1.5, lens=85),
                  framing="close", subject="a lead's lips at her ear (the reel to her ear, question 15)",
                  side="her front", move="static", clones=True, pending="SPH 348's reel to her ear (rig_new rank 1)"),
    "S12.1": dict(orbit=dict(lane=1, yside=-1, favour="follow", az=20, dist=3.2, height=1.35, lens=50),
                  framing="medium", subject="a slow sugar push", side="-Y side of lane 1", move="track",
                  clones=True, pending="solve D (SPH 348)"),
    "S12.2": dict(orbit=dict(lane=1, yside=-1, favour="follow", az=25, dist=4.2, height=1.4, lens=40),
                  framing="medium", subject="she anchors at the end of the slot", side="-Y side of lane 1",
                  move="static", clones=True, pending="solve D"),
    "S12.2a": dict(orbit=dict(lane=1, yside=1, favour="both", az=0, dist=2.45, height=1.15, lens=100),
                   framing="insert", subject="her hand in the lead's; his face changes on every beat above it",
                   side="+Y side of lane 1", move="static", clones=True, pending="solve D's hold (358-365)"),
    "S12.3": dict(preset="hall_window", framing="medium", subject="the freeze: her hand fused to whoever is there; "
                  "the blue window across the street still lit", side="from the street window back to the floor "
                  "and out", move="static", lm=["apartment_window", "hall_window"], clones=True,
                  pending="the freeze (365); the shot that ends the film: the window lit to the end"),
    "S12.4": dict(framing="insert", subject="the end card", side="—", move="static", exempt="no picture",
                  pending="overlay only"),
}
# the plan's lettered inserts and the list's shots, every one placed
ALL_SHOTS = list(SEQ["shots"])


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


def landmarks_seen(M, lens, size=TAKE, names=None, P_inst=None):
    out = {}
    pts = dict(LANDMARKS)
    if P_inst is not None:
        pts["instructor"] = tuple(P_inst)
    for k in (pts if names is None else names):
        if "|" in k:
            alts = k.split("|")
            out[k] = any(landmarks_seen(M, lens, size, [x], P_inst).get(x, False) for x in alts)
            continue
        if k not in pts:
            continue
        px, z = M4.project(np.array([pts[k]], float), M, lens, size)
        ok = bool(in_frame(px, z, size)[0])
        if ok and k == "apartment_window":
            ok = through_window(M[:3, 3], pts[k])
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
    for dm in (1.0, 1.25, 1.5):
        for dphi in sorted(range(-90, 91, 5), key=abs):
            s2 = dict(spec, phi=base + dphi, dist=d0 * dm, lens=round(l0 * dm, 1))
            mats, _ = facing_mats(s2, P, who, n)
            sub = list(range(0, n, 6)) + [n - 1]
            hid = hidden_people(mats[sub], s2["lens"], {k: v[sub] for k, v in P.items()}, names, who)
            crew = min(float(np.linalg.norm(P[m][k, :18, :2] - mats[k][:3, 3][:2], axis=1).min())
                       for m in names if m not in hid for k in sub)
            pen = max(0.0, CREW_M - crew) * 1000
            if not spec.get("from_behind"):
                for k in (0, n - 1):
                    a = head_measure(P[person][k], mats[k], s2["lens"])["face_deg"]
                    pen += max(0.0, a - 80) * 10
            for k in (0, n - 1):
                dk, back = False, 0
                for m in names:
                    if m in hid or m == person:
                        continue
                    hm = head_measure(P[m][k], mats[k], s2["lens"])
                    if hm["z"] <= 0.3 or not (0 <= hm["px"][0] < W and 0 <= hm["px"][1] < H):
                        continue
                    if META[m]["dark"]:
                        dk = True
                    if hm["face_deg"] > BEHIND_DEG and is_flag_person(m, spec.get("_bmid", 0)) and hm["r"] >= 20:
                        back += 1
                pen += (0 if dk or spec.get("exempt") else 300) + 60 * back
            if spec.get("toward"):
                px, z = M4.project(np.array([LANDMARKS[spec["toward"]]], float), mats[n // 2], s2["lens"], TAKE)
                pen += (max(0.0, abs(px[0, 0] - W / 2) - 0.45 * W) + max(0.0, abs(px[0, 1] - H / 2) - 0.45 * H)
                        if z[0] > 0 else 5000)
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


def camera_path(sid, spec, P, main, frames_rf, R):
    """The camera matrices (n x 4 x 4) for a spec over the shot's frames."""
    n = len(frames_rf)
    kind = spec["kind"]
    fol, lead = main
    who = [fol, lead]
    if kind == "fixed":
        if spec.get("preset"):
            B = BALL["cameras"][spec["preset"]]
            spec.setdefault("loc", B["loc"])
            spec.setdefault("target", B.get("target"))
            spec.setdefault("lens", B["lens"])
        loc = np.array(spec["loc"], float)
        tgt0 = np.array(spec["target"], float)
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
        mats = [M4.look_at(np.array([t[0] + off[0], t[1] + off[1], spec["height"]]), [t[0], t[1], zaim]) for t in tgt]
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


def raster(Pk, names, M, lens):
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


def compute(sid, R, spec=None, step=2, write=True, variant=None):
    spec = json.loads(json.dumps(spec or SPECS[sid]))
    S = SEQ["shots"][sid]
    a, b_last, w = shot_window(sid)
    frames = list(range(a, w + 1))
    held = spec.get("held")
    rfs = [float(R["f0"]) if held else min(rig_frame(f, sid), float(R["f1"])) for f in frames]
    names = list(R["names"])
    P = {n: np.array([sample(R, n, rf) for rf in rfs]) for n in names}
    bmid = G.beat_at((a + b_last) / 2 / FPS)
    main = main_couple(bmid)
    spec["_l4f"] = partner_of("lead4", bmid, META)
    spec["_bmid"] = bmid
    if spec.get("face_beat") is not None:
        fk = int(round(G.time(spec["face_beat"]) * FPS)) - a
        spec["_face_k"] = max(0, min(len(frames) - 1, fk))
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
    hide = spec.get("hide") or ("near" if spec["framing"] == "wide" or spec["kind"] == "overhead" else "auto")
    spec["hide"] = hide
    if hide == "none":
        hidden = []
    elif hide == "near":
        hidden = hidden_people(mats, lens, P, names, names, sub_pts)
    else:
        hidden = hidden_people(mats, lens, P, names, who, sub_pts)
    hidden = sorted(set(hidden) | set(spec.get("hide_also", [])))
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
    for k in ks:
        M = mats[k]
        Pk = {n: P[n][k] for n in drawn}
        rr = raster(Pk, drawn, M, lens)
        row = {}
        for n in drawn:
            hm = head_measure(P[n][k], M, lens)
            vc = view_class(rr[n], hm)
            row[n] = dict(view=vc, facing=facing_class(hm), **hm, vis_px=rr[n]["vis_px"],
                          vis_frac=round(rr[n]["vis_px"] / max(1, rr[n]["inframe_px"]), 2))
            if n in ("follow3",) + tuple(main):
                kk = P[n][k]
                px, z = M4.project(kk[:24], M, lens, TAKE)
                inf = in_frame(px, z, TAKE, 0.0)
                row[n]["hands_in"] = bool(inf[4] and inf[7])
                row[n]["feet_in"] = bool(inf[10] and inf[13])
                row[n]["eyes_in"] = bool(inf[14] and inf[15])
        per[k] = row
    # crew space
    crew = []
    for k in range(0, len(frames), step):
        M = mats[k]
        loc = M[:3, 3]
        for n in drawn:
            J = P[n][k, [8, 10, 11, 13]]
            J = np.vstack([J, (J[0] + J[2]) / 2])
            d = np.linalg.norm(J[:, :2] - loc[:2], axis=1) if loc[2] < 3.5 else np.linalg.norm(P[n][k, :18] - loc,
                                                                                                axis=1)
            crew.append((float(d.min()), n, k))
    crew.sort()
    cm = crew[0] if crew else (99.0, None, 0)
    sh = dict(sid=sid, spec=spec, frames=frames, shot_frames=[a, b_last], rfs=rfs, mats=mats, lens=lens,
              hidden=hidden, drawn=drawn, who=who, main=main, per=per, ks=ks, crew=cm, P=P, stranger=stranger,
              bmid=bmid, variant=variant)
    sh["checks"] = checks(sh)
    if write:
        save(sh)
    return sh


# ---------------------------------------------------------------- the checks


def is_flag_person(n, b):
    """dark-skinned, or a dancer of a mixed-role couple at beat b."""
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
        return True
    share = float(np.mean([ok_f(x) for x in fr])) if fr else 0.0
    fk = [per[k].get("follow3") for k in (k0, k1)]
    C["1_follow"] = {"mode": mode, "share": round(share, 2), "keys": [None if x is None else
                                                                       f"{x['view']}/{x['facing']}/{x['r']:.0f}px"
                                                                       for x in fk],
                     "pass": mode == "none" or (share >= 0.8 and all(ok_f(x) for x in fk)),
                     "hidden": "follow3" in sh["hidden"]}
    # 2 a dark-skinned dancer in view
    if spec.get("exempt"):
        C["2_dark"] = {"pass": True, "exempt": spec["exempt"]}
    else:
        ok_views = ("head", "body", "part") if spec.get("framing") == "insert" else ("head", "body")

        def dark_in(k):
            return sorted(n for n, x in per[k].items() if META[n]["dark"] and x["view"] in ok_views)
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
        seen = landmarks_seen(sh["mats"][kk], sh["lens"], TAKE, must, inst)
        for key, v in seen.items():
            lm.setdefault(key, []).append(v)
    C["landmarks"] = {key: ("in" if all(v) else "part" if any(v) else "out") for key, v in lm.items()}
    C["landmarks_pass"] = all(v != "out" for v in C["landmarks"].values())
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
        d = min(float(np.linalg.norm(sh["P"][n][k, :18, :2] - sh["mats"][k][:3, 3][:2], axis=1).min())
                for k in range(0, len(sh["frames"]), 3))
        if d < CREW_M:
            out.append(f"{n} {d:.2f} m")
    return out


def must_show(sid):
    m = [LM_ALIAS.get(x, x) for x in PROP_SHOTS.get(sid, [])]
    m = [x for x in m if x in LANDMARKS or x == "instructor" or "|" in x]
    sp = SPECS.get(sid) or PAPER.get(sid) or {}
    for x in sp.get("lm", []):
        if x not in m:
            m.append(x)
    return m


def cut_check(sid):
    S = SEQ["shots"][sid]
    b = float(S["b"][0])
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
            res.update(measure=f"both pairs of hands in frame {f:.0%}", ok=f >= 0.8)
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
    for n in sh["drawn"]:
        cat = "follow" if n == "follow3" else "instructor" if n == "instructor" else \
            "mixed" if is_flag_person(n, sh["bmid"]) and not META[n]["dark"] else \
            ("dark_mixed" if mixed_any(n, sh["bmid"]) else "dark") if META[n]["dark"] else "light"
        people[n] = {"cat": cat, "role": META[n]["role"], "kp": np.round(sh["P"][n][k, :24], 4).tolist()}
    year = SEQ["shots"][sh["sid"]]["year"]
    year = "2025" if year.startswith("2019") else year
    st = None if sh["stranger"] is None else np.round(sh["stranger"][k], 3).tolist()
    return {"shot": sh["sid"], "frame": sh["frames"][k], "year": year, "matrix": np.round(sh["mats"][k], 6).tolist(),
            "door_open": sh["spec"].get("door_open", 0.0),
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
                      "_spec_phi_dist_lens"):
                if k in sh["spec"]:
                    sp[k[1:]] = sh["spec"][k]
            cam = sh["mats"][:, :3, 3]
            shots[sid] = {
                "status": "computed" + (" (the start pose held)" if sh["spec"].get("held") else ""),
                "beats": S["b"], "t": S["t"], "frames": sh["shot_frames"],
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
                "checks": sh["checks"], "q19_variants": variants.get(sid)}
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
        cam = f"{sp['framing']} {sh['lens']:.0f}mm {sp.get('move')}"
        f1 = C["1_follow"]
        c1 = ("n/a" if f1["mode"] == "none" else ("ok" if f1["pass"] else "FAIL") + f" {f1['mode']} {f1['share']:.0%}"
              + (" (hidden)" if f1["hidden"] else ""))
        d2 = C["2_dark"]
        c2 = ("exempt" if d2.get("exempt") else ("ok" if d2["pass"] else "FAIL") +
              f" {d2['share']:.0%} [{', '.join(sorted(set(d2['keys'][0]) | set(d2['keys'][1])))}]" +
              (f" hid {','.join(d2['hidden_dark'])}" if d2.get("hidden_dark") else ""))
        b3 = C["3_behind"]
        c3 = ("ok" if b3["pass"] else "FAIL " + "; ".join(b3["behind"])) + \
            (f"; small (<20 px): {len(b3['behind_small'])}" if b3["behind_small"] else "") + \
            (f"; above: {len(set(x.split('@')[0] for x in b3['above']))} dancers" if b3["above"] else "")
        q = C["4_q19"]
        c4 = "; ".join(f"{'**' if r['flag'] else ''}{r['who']} {r['r_1280']:.0f}/{r['r_1920']:.0f}"
                       f"{'**' if r['flag'] else ''}" for r in q["rows"]) or "none in view"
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
    return {"shots": shots, "n_shots": len(shots), "dancers": sorted(dancers), "n_dancer_shots": len(rows),
            "rows": rows}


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


# ---------------------------------------------------------------- stills, sheets


def run_stills(results):
    job = [still_job(results[s]) for s in ALL_SHOTS if s in results]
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
        ids = [s for s in ids if results[s]["checks"]["4_q19"]["flagged"]]
    cols = 4 if not q19_only else 3
    rows_n = math.ceil(len(ids) / cols)
    im = Image.new("RGB", (tw * cols, (th + cap) * rows_n + 40), (16, 16, 18))
    d = ImageDraw.Draw(im)
    title = ("M5 cameras: workbench stills at each computed shot's middle frame (mannequins from the rig's joints; the "
             "Follow red, dark-skinned dancers brown, the mixed-role couple's dancers ringed violet, the instructor "
             "teal; hidden dancers not drawn)") if not q19_only else \
        ("Question 19: the computed shots with a dark-skinned or mixed-role dancer under 40 px head radius at a key "
         "(1280x704); rings: each flagged dancer at the middle frame, with the key's radius")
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
        l2 = f"hidden: {', '.join(sh['hidden']) or 'none'}; crew {cr['min_m']:.1f} m"
        l3 = "Q19: " + ("; ".join(f"{r['who']} {r['r_1280']:.0f}" for r in C["4_q19"]["rows"]) or "—")
        l4 = "flags: " + (" ".join(flags) or "none")
        for j, t in enumerate((l1, l2, l3[:100], l4)):
            d.text((x0 + 4, y0 + th + 2 + j * 15), t, fill=(255, 200, 120) if (j == 3 and flags) else (220, 220, 220))
    path = ROOT / "review" / ("m5_cameras_q19.jpg" if q19_only else "m5_cameras.jpg")
    im.save(path, quality=88)
    return path


# ---------------------------------------------------------------- main

META = None


def run_one(args):
    sid, spec, variant = args
    R = RIG_CACHE["R"]
    sh = compute(sid, R, spec=spec, variant=variant, write=False, step=2 if variant is None else 4)
    keep = {k: sh[k] for k in ("sid", "spec", "frames", "shot_frames", "lens", "hidden", "drawn", "main", "per",
                               "ks", "crew", "checks", "bmid", "variant", "rfs")}
    keep["mats"] = sh["mats"]
    keep["P"] = {n: sh["P"][n] for n in set(sh["drawn"]) | set(sh["main"]) | {"instructor"}} if variant is None else {}
    keep["stranger"] = sh["stranger"]
    return keep


RIG_CACHE = {}


def init_worker():
    global META
    RIG_CACHE["R"] = load_rig()
    META = people_meta(RIG_CACHE["R"]["crowd"])


def main():
    global META
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", default="")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--variants", action="store_true")
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--sheet", action="store_true")
    ap.add_argument("--procs", type=int, default=4)
    a = ap.parse_args()
    t0 = time.time()
    init_worker()
    R = RIG_CACHE["R"]
    ids = [s for s in (a.shots.split(",") if a.shots else ALL_SHOTS) if s in SPECS]
    from multiprocessing import Pool
    with Pool(a.procs, initializer=init_worker) as pool:
        res = pool.map(run_one, [(s, None, None) for s in ids])
    results = {r["sid"]: r for r in res}
    for s in ids:
        save_min(results[s])
    print(f"computed {len(results)} shots in {time.time() - t0:.0f} s", flush=True)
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
        print(f"variants: {len(jobs)} in {time.time() - t0:.0f} s", flush=True)
    elif (OUT / "q19_variants.json").exists():
        variants = json.loads((OUT / "q19_variants.json").read_text())
    if not a.shots:
        write_config(results, R, variants)
    tb = table(results)
    (OUT / "checks.md").write_text(tb + "\n")
    q = q19_summary(results)
    (OUT / "q19.json").write_text(json.dumps(q, indent=1))
    sm = summary(results)
    (OUT / "summary.json").write_text(json.dumps(sm, indent=1))
    if a.check:
        print(tb)
        print(json.dumps(sm))
        print(json.dumps({k: v for k, v in q.items() if k != "rows"}))
    if a.stills:
        run_stills(results)
    if a.sheet:
        print(sheet(results), sheet(results, q19_only=True))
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
