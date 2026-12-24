"""M3 dance rig: West Coast Swing dancers on the beat grid, in config/world.json's frame (decisions 8). Second pass
(human interventions 9, decisions 12): the connection drives the dance (blender/dance_steps.py simulates it); this
file poses the library rigs from the simulated centres of mass and the feet derived from them.

API (for the lead agent, to put the dancers into the ballroom without resetting it):
    import sys; sys.path.insert(0, "blender"); import dance
    info = dance.add_dancers(span=("14.3", "19.1"), lanes=None, into_current=True)
  span: (bar_a, bar_b) in bar.beat ("14.3" = bar 14 beat 3); an integer end bar runs through that bar (19, 24 =
  47.88-63.86 s). lanes: lane indices (world.json lane_y order, -Y first) or None for all seven and the instructor.
  into_current: add to the open scene (True) or a new empty one. Returns a dict: the collection, the frame range,
  each person's rig and role, the Follow's and her partner's track per frame (for cameras), the check numbers and
  the joints per frame (for pose guides). Frames are song frames at 30 fps (frame = round(seconds x 30); world.json
  "time"); the scene's frame range is widened to cover them, nothing else in the scene is touched. Any frame can be
  solved alone: the physics runs once per call over the whole plan (to config "horizon_beat" plus two bars, whatever
  the span; bar 31 to round 24), so the same frame comes out the same from any span (deterministic: config/seeds.json
  through named streams).

CLI (a plain floor with the lane marks, the cameras, previews, guides, checks):
    blender -b --factory-startup --python blender/dance.py -- --span chorus1 [--what solve,preview,guides,stills]
  --span: a name in config/dance.json "spans" (verse1, rotation1, chorus1; from round 25 chorus1_tail, verse2,
  rotation2, from the whole-song plan; from round 27 chorus2, verse3) or "bar_a:bar_b".
  Writes renders/m3/dance/<span>/: preview frames per camera, guides/<kind>/ (depth PNGs; pose joints and camera
  as npz for blender/dance_post.py, which draws the OpenPose skeletons, makes the MP4s, the contact sheets and the
  plots), checks.json (with, since the third round, "signals": every lead signal against the follow's response,
  blender/dance_audit.py, and "yaw": everyone's peak turning rate and acceleration), plan.txt, steps.json (every
  step's landing against its count), connection.npz (the main couple's partner distance, rest distance and spring
  force over the whole plan).
Posing per frame: the pelvis is the simulated CoM plus the hips' sway toward the standing foot and the hips' twist
(contra-body in the chest, which turns toward the partner, fading as he goes behind her or while she turns fast);
the lean is away from the partner, from the connection's stretch (counter-leaning in the stretch, into the
compression); the hands meet where his steady frame (his arm a little less extended than hers
until the full stretch) and her arm span the distance, or, in the whip's closed position, his right hand on her back
and her left on his arm; turning steps pivot on the ball; free arms hang, swing or are styled (the follow's sweep,
a hand at the hip; the lead's hand at his waist).
Choreography and physics: blender/dance_steps.py; posing helpers: blender/dance_body.py. Seeds: config/seeds.json
main 41 through the named streams listed in dance_steps.py.
"""
import argparse
import json
import os
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import dance_body as DB  # noqa: E402
import dance_steps as DS  # noqa: E402

ROOT = HERE.parent
Z = Vector((0, 0, 1))


def cfg_load():
    return DS.load_json("config/dance.json")


def v3(xy, z=0.0):
    return Vector((float(xy[0]), float(xy[1]), z))


def clamp(x, a, b):
    return a if x < a else b if x > b else x


# ---------------------------------------------------------------- one dancer

HAND_TAU_S = 0.035
# a follow's free hand no faster than this against her chest, from this beat on: (beat, m/s; None: off). Round 28, off: follow0's
# "free" hand at 1.42 m/s in the underarm pass at 191 is her right hand still joined with his (13 cm from his wrist), her body
# travelling 1.1 m/s away under it on 4, and (168, 1.1) left it as it was and took two of verse 3's free hands to 1.34 m/s
FREE_HAND_VMAX = None
ARM_PASSES = 8               # the arm's passes to put the palm on its target (Dancer.arm)
# the whip's joined hands in the closed turn (his left, her right): from his left shoulder this far forward, this far
# in toward his middle, and this far under her shoulder (round 11)
# the whip's joined hands (his left, her right) between the two of them, in front of both, this far over her pelvis (her waist
# to chest) and this far off the line between them on the hold's open side, his left and her right (round 17: low in front of
# him, as a social whip holds them, they were behind her side line by a median 55 degrees through the closed turn, her
# shoulder past its range; on the line, their fingers went into each other's waists; 22 cm off it, behind her again)
WHIP_HANDS_UP, WHIP_HANDS_SIDE = 0.34, 0.14
# (round 17, human interventions 18: "the partners should still be pulling away from each other") each leans back from the
# other this far in the whip's closed turn, the chest with the hips (elsewhere the chest stays over the hips in a stretch)
WHIP_LEAN_DEG, WHIP_LEAN_SPINE = 8.0, 0.6
# a raised hand (the tuck turn's, a spin's) once all the way up: straight over her head, this share of the way toward his
# shoulder (0.22 as it rises, so the tuck reads), and this far over her head top
RAISED_TOWARD, RAISED_OVER_M = 0.05, 0.11
UAP_ELBOW_AHEAD = 0.42        # her raised elbow this far ahead under the arch (round 17; 0.3, her arm went 42 degrees behind)
LEAD_RAISED_POLE_UP = 0.1     # his elbow's pole under a raised hand: up this much of 0.35 below his shoulder (round 17; 0.3)
HELD_RAISED_MS = 1.14         # the same for a raised hand in a pass: her wrist swings round the joined point, so it runs faster
HELD_MAX_MS = 1.05            # the joined hands' point, in the world, frame to frame (held hands stay under 1.3 m/s)
WHIP_HANDS_CLEAR_AFTER_PAIR = {}  # a couple's own, by "lead/follow" (m; round 22)
WHIP_HANDS_CLEAR_AFTER_LAG_S = 0.2   # that push weighted by the hold this long after (s; None: from a second before it.
# Round 22: from a second before, it took the held hands to 1.31 m/s as the hold formed)
WHIP_HANDS_CLEAR_MAX_MS = 1.27  # and the hands' point no faster than this after that push (m/s; 0: off. Round 22: 1.2 and 1.25
# pressed her fingers 0.4 to 0.5 cm further into his chest in verse 1; 1.3, a held hand still 1.31 m/s)
WHIP_HANDS_CLEAR_AFTER_LIMIT = 0.255 # the whip's joined hands this far from either torso's axis again after that limit (m; 0: off;
# round 21: held back by the limit as he turned into the J's hold, the hands came 18 to 21 cm from his axis and her fingers
# went 4 to 5 cm into his chest; at 0.28 again, the held hands 1.6 m/s, at 0.24 her fingers still 3.9 cm)
# (round 20: 1.18, was; the J's draw and the hands' way back between them on 2.6 to 3 took the wrists to 1.31-1.44 m/s)
CLOSED_PALM_DEEP = 0.007      # how far his palm and fingers may press into her back in the hold
CLOSED_PALM_RISE = 0.03       # how much further out his hand may be taken from one frame to the next (round 21: 0.018; his
# fingers went 2.1 cm into her back as the hold let go at 5.5, 1.6 at 0.03)
# her elbow turned off his forearm as one smooth turn round her shoulder-to-wrist line, low-passed over this (s; 0: off), keeping
# the two lines CLOSED_UA_FA_MIN_M apart (`Floor._ua_fa_smooth`; round 23, question 80: his forearm in her upper arm's mesh
# 2.4 -> 2.0 cm at the median, 5.4 -> 3.5 at most, her elbow steady. By her armpit the closest point is her shoulder joint,
# which her elbow's turn can't move: his hand 13 cm across her back took the median to 1.2-1.9 but his forearm 6.3 cm into her
# torso's capsule, and less lift on his forearm's push put his upper arm into hers)
CLOSED_UA_FA_TAU_S = 0.15
CLOSED_UA_FA_MAX_DEG = 60.0    # the most it turns her elbow round her shoulder-to-wrist line (degrees)
CLOSED_UA_FA_MIN_M = 0.08      # her upper arm's line this far off his forearm's in the hold (m; 0: off. Round 22 tried 0.07
# as a push a frame at a time:
# his forearm in her upper arm's mesh 2.4 -> 1.7 to 2.2 cm at the median, but her elbow stepped over 6 cm in 12 frames)
CLOSED_UA_MIN_M, CLOSED_UA_RISE_M = 0.018, 0.05   # her upper arm's line off his in the hold; the push on her elbow, a frame
CLOSED_PALM_AFTER_FA = 1       # 1: his palm and fingers checked again after the forearm's push (round 21)
CLOSED_PALM_KEEP = 0.85       # how much of last frame's push is kept
WHIP_ELBOW_OUT, WHIP_ELBOW_BACK, WHIP_ELBOW_DOWN = 0.16, 0.30, 0.10   # her right elbow's pole in the whip (m)
SWIVEL_N, SWIVEL_CLEAR_M, SWIVEL_W_STEP = 36, 0.01, 0.25   # the raised elbow's plan: grid, room off the head, smoothness
OWN_POSE_THIGH_M, OWN_POSE_SHIN_M, OWN_POSE_CROSS_M = 0.19, 0.095, 0.105   # a dancer's own legs, joint lines: where the skin starts to meet (lower thighs; shins; a shin and the other thigh)
# (round 15: thighs 0.16 left hers through by up to 3 cm in the whip's turn: 42 -> 33 frames at 0.175)
# (round 16: 0.175 left the leads' thighs through on 3 of the side pass, 12 frames, and hers in the underarm pass, 3; 0.19)
OWN_POSE_WHIP_CUT = 0.05      # the share of that room not given in the whip's closed turn, where the knees are to stay over the feet
# (round 14: 0.2; at 0.05 her legs through in the whips 33 -> 13 frames, her knees over 10 cm off the foot 17 -> 26; round 15)
SWIVEL_NOSE_NEED = 0.28       # the plan keeps her forearm off his nose only in a stretch that would come nearer than this
# (round 15: at 0.26 chorus 1's pass at beat 76 was planned clear and came to 24.8 cm)
SWIVEL_NOSE_EASE = 12.0       # frames
SWIVEL_NOSE_M = 0.29         # her raised forearm from his nose
SWIVEL_PAD, LEAD_IN_FRAMES = 20, int(os.environ.get("DANCE_LEAD_IN", "12"))    # frames either side of a stretch near the head; frames solved ahead of a span
SWIVEL_MIN_REACH, SWIVEL_RAISED_M, SWIVEL_JUMP_DEG = 0.45, 0.05, 25.0   # an arm the plan takes; where the elbow would jump
DB_OWN_CLIP_M, OWN_MESH_NEAR_M, OWN_THIGH_SKIP_M = 0.005, 0.15, 0.16   # own legs: mesh depth that counts; lines near; thigh top
KNEE_PLAN_PASSES = 1          # the plan refined from itself this many times
KNEE_TURN_WIDE = 120.0        # outside the whips' closed turns, and in a whip whose steps can't clear the legs
KNEE_TURN_MAX = 35.0          # the most a knee is turned off the way its foot points in a whip's closed turn (deg)
HIP_RISE_M = 0.008            # the most the planned hip height changes from one frame to the next
KNEE_PLAN_STEP = 8.0          # most a knee's planned turn off its own line changes from one frame to the next (deg)
KNEE_RESID = 12.0             # and how far from that plan a frame's own clearing may take it (deg)
ARCH_Z_TAU_S = 0.05           # the arch's height, low-passed: under the edge of both arms' reach it falls steeply
SURFACE_TAU_S = 0.08          # a correction onto her back's surface, low-passed in her chest's frame
WHIP_J_DRAW_M = 0.33          # the whip's J: his left hand drawn this far to his left on 2 (round 20)
WHIP_J_DRAW = (1.57, 2.42, 2.6, 3.6)   # and when: in from, in by, out from, out by (counts, his timing; minimum jerk)
# a couple's own size of draw (m) and its timing (counts later; - sooner), by "lead/follow". Round 22: chorus 1's whip at 72,
# Lead 1 with follow2 (22 cm shorter): his wrist went out to his left sooner and his centre of mass later than in the other
# whips, and the draw read 0.6 ahead of her curve; later alone (+0.15) took his held hand to 1.4-1.5 m/s as he turned into the
# hold, smaller alone (0.20) read at 1.83. Round 23: "lead/follow@beat" for one whip; with her way out changed, verse 1's
# whips at 40 (Lead 1) and 34 (Lead 5) and chorus 1's at 88 read 0.45 to 0.5 ahead, her curve late there; later alone their
# held hands went 1.34 to 1.58 m/s, smaller alone (0.25) never read)
WHIP_J_DRAW_M_PAIR = {"lead1/follow2@72": 0.23, "lead1/follow1@40": 0.25, "lead5/follow5@34": 0.28, "lead3/follow4@88": 0.28}
WHIP_J_DRAW_SHIFT_PAIR = {"lead1/follow2@72": 0.09, "lead1/follow1@40": 0.06, "lead5/follow5@34": 0.04, "lead3/follow4@88": 0.04,
                          "lead2/follow3@99": 0.05, "lead1/follow3@203": 0.085}
# (round 25: Lead 1 with follow2's draw by "@72", their whip in chorus 1, not their whip at 142 in verse 2, whose draw it kept
# under 5 cm, never readable; Lead 2's two whips in chorus 1's tail, after the held anchor and after a whip, drawn 0.05 count
# later: read 0.40 and 0.45 beat ahead of her curve, now 0.30 and 0.35, still before his turn. Round 26: the whip at 107's
# draw as the rest, her shorter step of 2 there (WHIP_AFTER_WHIP_FOL_FEET) taking its curve 0.35 behind it, before his turn.
# Round 27: Partner 3's whip at 203, straight after his whip at 195, her step of 2 there further left (WHIP_AFTER_WHIP_TALL_FEET):
# drawn as the rest it read 0.55 ahead of her curve; 0.07 later 0.35 (0.1 before his turn), 0.085 later 0.30 (0.05 before),
# 0.10 later 0.25 with his turn, 0.16 after his turn and his held hand 1.31 m/s)
WHIP_J_DRAW_CARRY = 0.0       # and carried with this share of his centre of mass's move across the slot (round 21)
WHIP_J_DRAW_COM = 0.0         # the joined hands across the slot against his centre of mass, by this share of his sway (round 21)
WHIP_J_DRAW_FIT = 0.12        # his draw up to this much sooner (counts) where her path curves sooner than WHIP_J_CURVE_REF
WHIP_J_CURVE_REF = 2.15       # (round 21; 0: the draw on WHIP_J_DRAW in every whip)
WHIP_J_DRAW_SLOT = 0          # 1: drawn to his left as he faced her on 1 (across the slot), not his body's turning left (round
# 20 tried it: his own left arm went behind his side line as he turned, 59 arm-frames)
WHIP_OPEN_CLOSE_LAG_S = 0.0    # his open right arm closes onto her back this much later (s; 0: as the plan keys it. Round 20
# tried 0.1 and 0.2 s with the hold taken later: no change)
WHIP_HANDS_AHEAD_NOT_TO_HIM = 0   # 1: that push taken off the line toward him (round 20 tried it: her arm 20 arm-frames over the
# gate and her fingers 4 cm into his chest at 3.4 all the same. With the push along her facing, her arm 0 over, her fingers on
# his chest 3.0 -> 4.5 cm; at 0.15 her arm 8 over; with the hands kept 0.33 m from his axis, 17 over and 2.6 cm)
WHIP_HANDS_AHEAD_M = 0.24      # the whip's joined hands at least this far ahead of her shoulder line in the hold (0: off; round 20)
WHIP_HANDS_CLEAR_HIM_M = None  # and from his torso's axis, if different (round 21 tried 0.32 and 0.36 for her fingers 4.5 cm
# on his chest at 3.4: 4.3 cm, and her held arm 11 and 175 arm-frames over the gate)
WHIP_HANDS_CLEAR_M = 0.28    # and at least this far across the floor from either's torso axis (their fingers; 0.29 in the close hold)
CLOSED_HAND_ACROSS = 0.155   # his right hand on her back (the whip's closed hold): this far to her left of her spine,
CLOSED_HAND_BEHIND = 0.05    # this far behind it (and 2 cm for each 1 m of hip width), and this far below Spine2's head, before
CLOSED_HAND_DOWN = 0.04      # it goes to her back's surface. Round 18: at the edge of her shoulder blade by her side (in the
# open hold his arm was at its full reach to the middle of her shoulder blade, and his forearm went through her side). Round
# 19 (decisions 29): on the outer part of her shoulder blade, the wrist bent round the edge of her back (WRIST_HOLD) and the
# fingers across her back toward her spine (CLOSED_FINGERS_SPINE); at 20 cm the hand lay beside her waist, fingers past her
# (round 21: 15.5 cm across and 5 behind, was 14 and 6: the forearm's capsule in her torso's 5.5 -> 2.5 cm with the J's hold,
# none of his upper arm in her torso; the fingers checked again after the forearm's push, CLOSED_PALM_AFTER_FA)
CLOSED_FINGERS_SPINE = 1.0   # his fingers turned this share toward her spine, along her back
WRIST_HOLD = {"flex": 75.0, "ext": 40.0, "uln": 30.0, "rad": 20.0}   # his right wrist's limits in the hold (dance_body.WRIST
# elsewhere, 25/25/15/10: within them the hand went on straight past her back)
# his right wrist's limits eased from the free hand's (dance_body.WRIST) to WRIST_HOLD as the hold's weight goes from
# WRIST_HOLD_BLEND[0] to [1], in whips from beat WRIST_HOLD_BLEND_FROM (round 27: switched at 0.5, the hand turned within its
# new range in a frame and his wrist and elbow jumped 3.5 to 5 cm as the hold formed, Partner 3's whips at 195 and 203 and
# lane 0's at 189; None: switched at 0.5, as before)
WRIST_HOLD_BLEND = (0.25, 0.75)
WRIST_HOLD_BLEND_FROM = 168
# the ground beyond the dance floor (round 32): the perimeter one step up (config/world.json hall.perimeter z) on every side
# but the stage end; a foot there stands that high, the hips rise with the weight on it, and a foot stepping up lifts early
# to clear the riser (GROUND_STEP_RISE: the share of its swing by which it is up), stepping down late. Inside the floor's
# rectangle nothing changes (0.0 added nowhere). None: no perimeter
_HALL = json.loads((Path(__file__).resolve().parent.parent / "config" / "world.json").read_text())["hall"]
GROUND = {"x": _HALL["dance_floor"]["x"], "y": _HALL["dance_floor"]["y"], "z": _HALL["perimeter"]["z"], "open_side": "+Y"}
GROUND_STEP_RISE = 0.3
GROUND_STEP_CLEAR = 0.05      # the swing's extra height over the step's (m), as it crosses
# hand targets from outside the dance (round 32: Partner 4's box; the door scene's props): a function (dancer, side, t) ->
# None or (weight, P, y, n, pole) the free hand is taken to (dance_box.py, door scene); None: none
HAND_TARGETS = None
_BOXP = Path(os.environ.get("BOX_RIG", str(Path(__file__).resolve().parent.parent / "config" / "box_rig.json")))
BOX = json.loads(_BOXP.read_text()) if _BOXP.exists() else None


def box_pose(tr, t, grid):
    """Partner 4's box at time t (config/box_rig.json): (centre, yaw degrees, phase) from his plan (pelvis, facing): on
    the table until the lift, lifted to the carry, carried square to his facing. None outside the box's beats."""
    if BOX is None:
        return None
    b = grid.beat_at(t)
    Bx = BOX["beats"]
    if b < Bx["reach"][0] or b >= Bx["until"]:
        return None
    ts = grid.time(BOX["table"]["stand_beat"])
    p0 = tr.pelvis(ts)
    y0 = float(tr.yaw(ts)[0])
    f0 = Vector((math.cos(math.radians(y0)), math.sin(math.radians(y0)), 0.0))
    S_, T_ = BOX["size_m"], BOX["table"]
    on_table = Vector((p0[0], p0[1], 0.0)) + f0 * (T_["near_edge_m"] + 0.02 + S_["d"] / 2.0) + Z * (T_["top_z"] + S_["h"] / 2.0)
    pel = tr.pelvis(t)
    yaw = float(tr.yaw(t)[0])
    f = Vector((math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), 0.0))
    hips_z = getattr(tr, "_box_hips_z", 0.95)
    C = BOX["carry"]
    # (the ground under him as his hips take it: each foot's, shared by the weight on it; under the pelvis alone, the box
    # rose the step's 18 cm in a frame as his pelvis crossed the edge)
    gL_ = ground_z(*[float(x) for x in tr.foot_at("L", t)[0][:2]])
    gR_ = ground_z(*[float(x) for x in tr.foot_at("R", t)[0][:2]])
    w_ = float(tr.weight(t)) if hasattr(tr, "weight") else 0.5
    carry = Vector((pel[0], pel[1], 0.0)) + f * C["ahead_m"] + Z * (hips_z + C["above_hips_m"] + w_ * gL_ + (1.0 - w_) * gR_)
    a0, a1 = Bx["lift"]
    if b < a0:
        return on_table, y0, "table"
    if b < a1:
        u = smooth01((b - a0) / (a1 - a0))
        return on_table.lerp(carry, u), y0 + u * (((yaw - y0 + 180.0) % 360.0) - 180.0), "lift"
    return carry, yaw, "carry"


def box_targets(d, side, t):
    """The box's hand targets for its carrier (HAND_TARGETS): each palm on its side face, the fingers forward and down
    along it, the palm toward the box, the elbow out and down; weighted in over the reach."""
    if BOX is None or d.name != BOX["who"]:
        return None
    tr = d.track
    if not hasattr(tr, "_box_hips_z"):
        tr._box_hips_z = d.body.rest[DB.bn("Hips")].translation.z - d.cfg["body"]["knee_drop"]
    bp = box_pose(tr, t, d.plan.grid)
    if bp is None:
        return None
    Cx, yaw, _ph = bp
    f = Vector((math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), 0.0))
    l = Vector((-f.y, f.x, 0.0))
    sg = 1.0 if side == "Left" else -1.0
    G_ = BOX.get("grip", {})
    P = Cx + l * sg * (BOX["size_m"]["w"] / 2.0 + BOX["palm_out_m"]) + Z * (G_.get("palm_up_m", 0.0) - BOX["size_m"]["h"] / 2.0 * G_.get("low", 0.0))
    y = (f * G_.get("fingers_fwd", 0.75) - Z * G_.get("fingers_down", 0.66)).normalized()
    n = (-l * sg).normalized()
    S = d.body.head(f"{side}Arm")
    pole = S + l * sg * 0.20 - Z * 0.35 - f * 0.10
    b = d.plan.grid.beat_at(t)
    r0, r1 = BOX["beats"]["reach"]
    w = smooth01((b - r0) / (r1 - r0))
    return w, P, y, n, pole


if BOX is not None:
    HAND_TARGETS = box_targets

# the whispers' lean (round 33, decisions 93-95, human interventions 35: "the lead does all of the leaning"): after a frame
# is solved, the lead's chest, upper chest and neck lean so his face comes beside her ear, his head kept upright and turned
# to it, and his arms brought back to the hands they had (his hands where they were, the joined hands and her body as the
# frame left them: she dances what she danced). config/whispers_rig.json; a solve can set WHISPERS itself (the clone floor)
_WHP = Path(__file__).resolve().parent.parent / "config" / "whispers_rig.json"
WHISPER_CFG = json.loads(_WHP.read_text()) if _WHP.exists() else None
WHISPERS = list(WHISPER_CFG["whispers"]) if WHISPER_CFG else []


def _ramp_w(b, a0, a1, z0, z1):
    if b <= a0 or b >= z1:
        return 0.0
    if b < a1:
        return smooth01((b - a0) / (a1 - a0))
    if b <= z0:
        return 1.0
    return 1.0 - smooth01((b - z0) / (z1 - z0))


def _chest_frame(fd):
    """Her chest's own level frame (round 41e): the middle of her Spine1's head, left (from her right shoulder blade's root to
    her left, level) and ahead."""
    l_ = fd.body.head("LeftShoulder") - fd.body.head("RightShoulder")
    l_ = Vector((l_.x, l_.y, 0.0))
    l_ = l_.normalized() if l_.length > 1e-5 else Vector(fd.state["l"])
    return fd.body.head("Spine1"), l_, l_.cross(Vector((0.0, 0.0, 1.0)))


def _under_place(fd, k, UN, arm, tall=None):
    """A place in her chest frame, in the under-arm hold's config (left, ahead, up from her Spine1; metres on a 0.571 arm,
    the level part scaled by the arm's length)."""
    o_, l_, f_ = _chest_frame(fd)
    q_ = UN[k]
    sc_ = arm / 0.571
    if tall is not None and UN.get(k + "_tall"):
        # (over a taller lead's higher arm, crossed further out: added by his arm's length over 0.571)
        tt_ = max(0.0, tall / 0.571 - 1.0) / 0.1
        q_ = [a + b * tt_ for a, b in zip(q_, UN[k + "_tall"])]
    return o_ + l_ * (q_[0] * sc_) + f_ * (q_[1] * sc_) + Vector((0.0, 0.0, q_[2]))


def _keep_arms(ld):
    """Each arm as the frame has it, for _arm_back: the hand's matrix, the wrist, the elbow, the upper arm's and the
    forearm's matrices, and the wrist's angles as the dance had them (before any of this frame's leaning or stepping)."""
    B = ld.body
    w0 = getattr(ld, "_wrist0", None) or {}
    return {s: (B.M(f"{s}Hand").copy(), B.head(f"{s}Hand").copy(), B.head(f"{s}ForeArm").copy(), B.M(f"{s}Arm").copy(),
                B.M(f"{s}ForeArm").copy(), w0.get(s) or B.wrist_angles(s)) for s in ("Left", "Right")}


_SWIVEL_PREV = {}
SWIVEL_TO_DANCE = False   # (set from the grip config's swivel_to_dance; round 38)


_TWIST_PREV = {}
_AVOID_PEN = [0.0]  # (stage 3i: the arm solve's last placement's capsule overlap, m)
_AVOID_OPT = {}     # (stage 3j: an avoid list's options by its id: weight (per m), arm_pad (m), fa_frac (her forearm's share tested))
_ELBOW_PATHS = {}   # (stage 3q: loaded elbow paths by file)
_ELBOW_TGT = {}     # (stage 3q: a hold key's elbow target for the frame: (t, world point, weight), from a tuck's elbow_path; the swivel scan's best is the circle's point nearest it)
_SWIVEL_ACC = {}    # (stage 3j: a hold key's swing acceleration limit, degrees a second a second, set by its caller)
_SWIVEL_EASE = {}   # (stage 3s: a hold key's eased return after its arm solve ends: (t, eased fraction 0..1, swivel at the end (rad), twist at the end (deg)))
_EP_LAST = {}       # (stage 3s: a hold key's last elbow-path target: (t, path id, point in his hand bone's frame), and a hand-over under way)
_EPL_ACC = set()    # (stage 3z: his arm's keys whose swing acceleration his elbow path set, cleared when the path isn't playing)
_FA_ZERO = {}       # (stage 3s: a hold key's forearm at zero twist this frame (the dance's own forearm turned by the least rotation onto the solved elbow-to-wrist line), (t, 3x3 rows))
_ROLL_RULE = {}     # (stage 3s: a hold key's roll rule this frame: (t, {"range": deg, "dps": deg/s})): her forearm takes her hand's roll
_ROLL_DIAG = {}
_ROLL_SOFT = {}     # (stage 3s: a hold key's soft roll cost this frame: (t, {"weight", "near", "dps"})): the twist search weighs her hand's roll on her forearm     # (stage 3s: (t, roll before, roll after, twist played, clamped by range or rate))
_SWIVEL_VEL = {}    # (stage 3j: a hold key's last swing speed: (t, rad/s, the entry before it this frame))
_ARM_DIAG = {}      # (stage 3i: the last arm solve per hold key: the swivel scan's best and played degrees, the scan's best cost, the twist's
                    # best and played degrees, the final cost; cost 1.0 is at the limits)


def _seg_dist(p1, q1, p2, q2):
    """Stage 3i: the least distance between segments p1q1 and p2q2 (mathutils Vectors)"""
    d1, d2, r = q1 - p1, q2 - p2, p1 - p2
    a, e, f = d1.dot(d1), d2.dot(d2), d2.dot(r)
    c, b = d1.dot(r), d1.dot(d2)
    den = a * e - b * b
    s = min(1.0, max(0.0, (b * f - c * e) / den)) if den > 1e-12 else 0.0
    t = (b * s + f) / e if e > 1e-12 else 0.0
    if t < 0.0:
        t, s = 0.0, (min(1.0, max(0.0, -c / a)) if a > 1e-12 else 0.0)
    elif t > 1.0:
        t, s = 1.0, (min(1.0, max(0.0, (b - c) / a)) if a > 1e-12 else 0.0)
    return ((p1 + d1 * s) - (p2 + d2 * t)).length


_JOINTS = []


def _joint_cost(B, side, who, opt, S, E1, W1):
    """stage 3v (decisions 198): the joint check of record (scripts/m5/joints.py) for this arm as placed: a cost per injury reason (opt
    "injury", each) and per 30 degrees of natural-tier excess (opt "natural"); the arm's points as the rig's keypoints (dance_body.keypoints)"""
    if not _JOINTS:
        sys.path.insert(0, str(ROOT / "scripts" / "m5")); import joints as J_; _JOINTS.append(J_)
    J_ = _JOINTS[0]; H_ = lambda b_: np.array(tuple(B.head(b_)))
    rsh, lsh = H_("RightArm"), H_("LeftArm"); neck = (rsh + lsh) / 2 * 0.6 + H_("Neck") * 0.4
    T_, _ = J_.thorax(rsh, lsh, neck, H_("RightUpLeg"), H_("LeftUpLeg"))
    m_ = J_.arm_frame(side, T_, np.array(tuple(S)), np.array(tuple(E1)), np.array(tuple(W1)), H_(f"{side}HandIndex1"), H_(f"{side}HandMiddle1"), H_(f"{side}HandPinky1"))
    t_ = J_.tiers(m_, who)
    _JOINT_LAST[0] = (len(t_.get("injury") or []), dict(t_.get("natural") or {}))
    return opt.get("injury", 5.0) * len(t_.get("injury") or []) + opt.get("natural", 1.0) * sum(float(v) for v in (t_.get("natural") or {}).values()) / 30.0


_JOINT_LAST = [None]


# stage 6 (human interventions 88, decisions 216): her hand turns in his loosely closed fingers, about her palm's normal through where
# her hand meets his, wherever her joined arm would pass joints.py's injury line as she turns; by how much and when falls out of keeping
# her arm inside the line, the natural tier preferred; nowhere else (the table's own hand stands)
_GT_NONE = object()
_GT_DICTS = ("_SWIVEL_PREV", "_SWIVEL_VEL", "_ARM_DIAG", "_FA_ZERO", "_ROLL_DIAG")
_GT_FING = ("Index", "Middle", "Ring", "Pinky")


def _gt_snap(key):
    """stage 6: her arm solve's per-key state, so a trial solve leaves none behind"""
    g_ = globals()
    return ({d: g_[d].get(key, _GT_NONE) for d in _GT_DICTS}, _TWIST_PREV.get((key, "tw"), _GT_NONE), _AVOID_PEN[0], _JOINT_LAST[0])


def _gt_restore(key, s):
    g_ = globals()
    for d, v in s[0].items():
        if v is _GT_NONE:
            g_[d].pop(key, None)
        else:
            g_[d][key] = v
    if s[1] is _GT_NONE:
        _TWIST_PREV.pop((key, "tw"), None)
    else:
        _TWIST_PREV[(key, "tw")] = s[1]
    _AVOID_PEN[0] = s[2]
    _JOINT_LAST[0] = s[3]


def _gt_read(B, side, who, carry=None):
    """stage 6: the joint check of record (scripts/m5/joints.py) on an arm as placed, the rig's keypoints: (injury reasons, natural
    excess summed (deg), the reading); a straight elbow's forearm turn carried from the last bent frame, as read_kp does"""
    if not _JOINTS:
        sys.path.insert(0, str(ROOT / "scripts" / "m5")); import joints as J_; _JOINTS.append(J_)
    J_ = _JOINTS[0]; H_ = lambda b_: np.array(tuple(B.head(b_)))
    rsh, lsh = H_("RightArm"), H_("LeftArm"); neck = (rsh + lsh) / 2 * 0.6 + H_("Neck") * 0.4
    T_, _ = J_.thorax(rsh, lsh, neck, H_("RightUpLeg"), H_("LeftUpLeg"))
    m_ = J_.arm_frame(side, T_, H_(f"{side}Arm"), H_(f"{side}ForeArm"), H_(f"{side}Hand"), H_(f"{side}HandIndex1"), H_(f"{side}HandMiddle1"),
                      H_(f"{side}HandPinky1"), carry_pron=carry)
    m_.update(J_.tiers(m_, who))
    return list(m_.get("injury") or []), float(sum(float(v) for v in (m_.get("natural") or {}).values())), m_


def _gt_pt_seg(p, a, b):
    ab = b - a
    L2 = ab.dot(ab)
    u = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, (p - a).dot(ab) / L2))
    return (a + ab * u - p).length


def _gt_pivot(B, ls, Bf, fs, Hb, soft=0.01):
    """stage 6: where her hand meets his, her hand as it will be at Hb: her wrist, finger joints and tips, each weighed by how near it
    is to his hand's bones (his palm, from his wrist to each finger's root, his fingers and thumb), the nearest counting most"""
    X = Hb @ Bf.M(f"{fs}Hand").inverted()
    hers = [Bf.head(f"{fs}Hand")] + [Bf.head(f"{fs}Hand{f}{j}") for f in _GT_FING for j in (1, 2, 3)] + [Bf.tail(f"{fs}Hand{f}3") for f in _GT_FING]
    hers = [X @ p for p in hers]
    hers.append((hers[0] + hers[4]) * 0.5)     # (her palm's middle: her wrist to her middle finger's root)
    w0 = B.head(f"{ls}Hand")
    segs = []
    for f in _GT_FING:
        p_ = [w0] + [B.head(f"{ls}Hand{f}{j}") for j in (1, 2, 3)] + [B.tail(f"{ls}Hand{f}3")]
        segs += list(zip(p_[:-1], p_[1:]))
    p_ = [B.head(f"{ls}HandThumb{j}") for j in (1, 2, 3)] + [B.tail(f"{ls}HandThumb3")]
    segs += list(zip(p_[:-1], p_[1:]))
    d_ = [min(_gt_pt_seg(p, a, b) for a, b in segs) for p in hers]
    dm_ = min(d_)
    w_ = [math.exp(-(d - dm_) / soft) for d in d_]
    sw_ = sum(w_)
    P = Vector((0.0, 0.0, 0.0))
    for p, w in zip(hers, w_):
        P += p * (w / sw_)
    return P, dm_


_SBIAS9 = {}


def _gt_rel_mark(h):
    """E6: the hold letting go as the table has it: its exit ("exit 0.23", two places) or its hand going back to his own dance's ("xown"); not
    the hold agent's exit chain ("exit 33.9", one place: at 84 the hand stays in his, and E5 held her hand unturned there, 14 injury frames)"""
    tk_ = h.split()
    if "xown" in tk_:
        return True
    for i_, w_ in enumerate(tk_[:-1]):
        if w_ == "exit" and len(tk_[i_ + 1].split(".")[-1]) == 2 and tk_[i_ + 1].replace(".", "", 1).isdigit():
            return True
    return False


def _gt_sbias(path):
    """E5: calib6.py's per-frame seat bias, read once"""
    if path not in _SBIAS9:
        _SBIAS9[path] = json.load(open(path)) if os.path.exists(path) else {}
    return _SBIAS9[path]


def _leak_plain(v, fl, depth=0):
    """stage 6 step 6 diagnostic: a state as plain numbers and strings (Blender matrices and vectors as rounded lists), for _leak_dump"""
    if depth > 5:
        return "..."
    if isinstance(v, (Matrix, Vector, Quaternion)):
        return [round(float(x), 6) for x in (sum((list(r) for r in v), []) if isinstance(v, Matrix) else list(v))]
    if isinstance(v, np.ndarray):
        return [round(float(x), 6) for x in v.ravel()[:400]] if v.dtype.kind in "fiu" else repr(v)[:200]
    if isinstance(v, (float, np.floating)):
        return round(float(v), 6)
    if isinstance(v, (bool, int, str, type(None), np.integer)):
        return v if not isinstance(v, np.integer) else int(v)
    if isinstance(v, dict):
        return {_leak_key(k_, fl): _leak_plain(x_, fl, depth + 1) for k_, x_ in list(v.items())[:5000]}
    if isinstance(v, (list, tuple, set)):
        return [_leak_plain(x_, fl, depth + 1) for x_ in list(v)[:5000]]
    return "<%s>" % type(v).__name__


def _leak_key(k, fl):
    return repr(k).replace(str(id(fl)), "FL")


_SA_MOD = ("_SWIVEL_PREV", "_TWIST_PREV", "_AVOID_PEN", "_AVOID_OPT", "_ELBOW_TGT", "_SWIVEL_ACC", "_SWIVEL_EASE", "_EP_LAST", "_FA_ZERO",
           "_ROLL_RULE", "_ROLL_DIAG", "_ROLL_SOFT", "_SWIVEL_VEL", "_ARM_DIAG", "_JOINT_LAST")
_SA_BODY_STATIC = {"rest", "rinv", "par", "len", "base", "S", "Sinv", "noinh", "slen", "bscale", "memo_static", "rig"}


def _sa_c1(x):
    """stage 6 step 6: one level of copy (Blender maths copied, containers shallow)"""
    if isinstance(x, (Matrix, Vector, Quaternion)):
        return x.copy()
    if isinstance(x, dict):
        return dict(x)
    if isinstance(x, list):
        return list(x)
    if isinstance(x, set):
        return set(x)
    return x


def _sa_c2(v):
    """stage 6 step 6: two levels of copy, so a state written into in place or replaced is put back either way"""
    if isinstance(v, dict):
        return {k_: _sa_c1(x_) for k_, x_ in v.items()}
    if isinstance(v, list):
        return [_sa_c1(x_) for x_ in v]
    if isinstance(v, set):
        return set(v)
    return _sa_c1(v)


def _sa_put(D, v):
    """put a container back in place (the same object, so every reference to it sees the old content)"""
    if isinstance(D, dict):
        D.clear(); D.update(_sa_c2(v))
    elif isinstance(D, list):
        D[:] = _sa_c2(v)
    elif isinstance(D, set):
        D.clear(); D.update(v)


def _sa_snap_body(B):
    return {a_: _sa_c2(x_) for a_, x_ in B.__dict__.items() if a_ not in _SA_BODY_STATIC}


def _sa_put_body(B, s):
    for a_ in [a_ for a_ in B.__dict__ if a_ not in _SA_BODY_STATIC and a_ not in s]:
        delattr(B, a_)
    for a_, x_ in s.items():
        setattr(B, a_, _sa_c2(x_))


def _gt_snap_all(Bf):
    """stage 6 step 6 (snap_all): everything a trial solve of her arm can write: the arm solve's module states (every key, not only
    this one's) and her whole body's state (every bone, the solve's memo, the forearm twist and wrist carried to the next frame)"""
    g_ = globals()
    return ({d_: _sa_c2(g_[d_]) for d_ in _SA_MOD}, _sa_snap_body(Bf))


def _gt_restore_all(Bf, s, keep_key=None):
    """(keep_key: a state key whose entries stay as the solve left them, the reference solve's own ht0 key, carried frame to frame)"""
    g_ = globals()
    kept_ = {}
    if keep_key is not None:
        for d_ in s[0]:
            for kk_ in (keep_key, (keep_key, "tw")):
                if isinstance(g_[d_], dict) and kk_ in g_[d_]:
                    kept_[(d_, kk_)] = g_[d_][kk_]
    for d_, v_ in s[0].items():
        _sa_put(g_[d_], v_)
        if keep_key is not None and isinstance(g_[d_], dict):
            for kk_ in (keep_key, (keep_key, "tw")):
                g_[d_].pop(kk_, None)
    for (d_, kk_), v_ in kept_.items():
        g_[d_][kk_] = v_
    _sa_put_body(Bf, s[1])


_LR_FL_PLAN = {"_gt", "_all_frames", "_grip_raw", "_grip_plan", "_grip_raw2", "_grip_touch", "_grip_touch_raw", "_grip_raw3", "_arms_plan",
               "_grip_raw3u", "_grip_low3", "_tup_ev", "_leak_t", "_leak_n", "_leak_s0", "_leak_trace", "_mesh_hold", "_grip_recording"}
_LR_MOD_SKIP = {"_ELBOW_PATHS", "_SBIAS9", "_HT_CACHE", "_JOINTS", "_UAP_STATES", "_UAP_THUMB", "_LR_FL_PLAN", "_LR_MOD_SKIP", "_SA_MOD",
                "_SA_BODY_STATIC", "_GT_DICTS", "_GT_FING"}
_LR_D_SKIP = {"body", "rec", "track", "cfg"}


def _lr_items(fl):
    """stage 6 step 6 (LEAKRESET): the states carried from pass to pass, by name: mod:<global>, fl:<attr>, body:<dancer>, dattr:<dancer>:<attr>;
    the plans the passes build for the next (_LR_FL_PLAN, the turn table and its memories in _gt) are not among them"""
    out_ = {}
    for nm_, v_ in list(globals().items()):
        if nm_.startswith("_") and not nm_.startswith("__") and isinstance(v_, (dict, list, set)) and nm_ not in _LR_MOD_SKIP:
            out_["mod:" + nm_] = ("mod", nm_)
    for nm_, v_ in list(fl.__dict__.items()):
        if nm_.startswith("_") and nm_ not in _LR_FL_PLAN:
            out_["fl:" + nm_] = ("fl", nm_)
    for dn_, d_ in fl.dancers.items():
        out_["body:" + dn_] = ("body", dn_)
        for a_ in list(d_.__dict__):
            if a_ not in _LR_D_SKIP and (a_.startswith("_") or a_ == "state"):
                out_["dattr:%s:%s" % (dn_, a_)] = ("dattr", dn_, a_)
    return out_


def _lr_snap(fl):
    S_ = {"mod": {}, "fl": {}, "body": {}, "dattr": {}}
    for nm_, v_ in list(globals().items()):
        if nm_.startswith("_") and not nm_.startswith("__") and isinstance(v_, (dict, list, set)) and nm_ not in _LR_MOD_SKIP:
            S_["mod"][nm_] = _sa_c2(v_)
    for nm_, v_ in list(fl.__dict__.items()):
        if nm_.startswith("_") and nm_ not in _LR_FL_PLAN:
            S_["fl"][nm_] = _sa_c2(v_)
    for dn_, d_ in fl.dancers.items():
        S_["body"][dn_] = _sa_snap_body(d_.body)
        S_["dattr"][dn_] = {a_: _sa_c2(x_) for a_, x_ in d_.__dict__.items() if a_ not in _LR_D_SKIP and (a_.startswith("_") or a_ == "state")}
    return S_


def _lr_restore(fl, S_, spec):
    """put back, at a pass's start, the states spec names (comma-separated name prefixes, 'all' for every one; '-prefix' leaves one out)
    to what they were at the first pass's start; a state that wasn't there then is removed"""
    inc_ = [x_ for x_ in spec.split(",") if x_ and not x_.startswith("-")]
    exc_ = [x_[1:] for x_ in spec.split(",") if x_.startswith("-")]
    done_ = []
    for nm_, it_ in sorted(_lr_items(fl).items()):
        if not (("all" in inc_) or any(nm_.startswith(p_) for p_ in inc_)) or any(nm_.startswith(p_) for p_ in exc_):
            continue
        if it_[0] == "mod":
            if it_[1] in S_["mod"]:
                _sa_put(globals()[it_[1]], S_["mod"][it_[1]])
            else:
                continue
        elif it_[0] == "fl":
            if it_[1] in S_["fl"]:
                fl.__dict__[it_[1]] = _sa_c2(S_["fl"][it_[1]])
            else:
                del fl.__dict__[it_[1]]
        elif it_[0] == "body":
            _sa_put_body(fl.dancers[it_[1]].body, S_["body"][it_[1]])
        else:
            s0_ = S_["dattr"][it_[1]]
            if it_[2] in s0_:
                setattr(fl.dancers[it_[1]], it_[2], _sa_c2(s0_[it_[2]]))
            else:
                delattr(fl.dancers[it_[1]], it_[2])
        done_.append(nm_)
    return done_


def _leak_dump(fl, tag):
    """stage 6 step 6 diagnostic (LEAKDBG=1): every module-level dict and list of this module, the floor's own dicts and lists and each
    dancer's state and arm bones, as they stand at a pass's start, pickled to $OUT/leak/<tag>.pkl, to diff between runs"""
    import pickle
    out_ = {"mod": {}, "fl": {}, "dancer": {}}
    for nm_, v_ in list(globals().items()):
        if nm_.startswith("_") and isinstance(v_, (dict, list)) and not nm_.startswith("__"):
            out_["mod"][nm_] = _leak_plain(v_, fl)
    for nm_, v_ in list(fl.__dict__.items()):
        if nm_.startswith("_") and isinstance(v_, (dict, list)) and nm_ not in ("_all_frames",):
            out_["fl"][nm_] = _leak_plain(v_, fl)
    for nm_, d_ in fl.dancers.items():
        bb_ = {b_: _leak_plain(d_.body.basis[b_], fl) for b_ in d_.body.basis.keys() if any(x_ in b_ for x_ in ("Arm", "Hand", "Shoulder", "Spine", "Hips"))}
        out_["dancer"][nm_] = {"state": _leak_plain(getattr(d_, "state", {}), fl), "basis": bb_,
                               "attrs": {a_: _leak_plain(x_, fl) for a_, x_ in d_.__dict__.items() if a_.startswith("_") and isinstance(x_, (dict, list, float, int))}}
    od_ = os.path.join(os.environ.get("OUT", "/nonexistent"), "leak")
    os.makedirs(od_, exist_ok=True)
    import gzip
    with gzip.open(os.path.join(od_, f"{tag}.pkl.gz"), "wb", compresslevel=6) as fh_:
        pickle.dump(out_, fh_)
    print(f"LEAKDBG dumped {tag}", flush=True)


def _gt_plan(fl, G, GT):
    """stage 6: from a pass's record, each held pair's turn for the next pass: her best turn where the table's own hand would take her
    arm past the natural tier, near the turn already made elsewhere (a whole turn is the same hand), pinned to the table's own where
    told (beat 60's D29); smoothed (weighted second differences, lam), then no faster than dps"""
    dt = 1.0 / fl.fps
    lam = GT.get("lam", 200.0)
    mx = math.radians(GT.get("dps", 360.0)) * dt
    wf = GT.get("w_free", 0.02)
    plan = {}
    if GT.get("need_memory"):
        # (stage 6 step 4: a frame whose unturned hand took her arm past the injury line in any pass before keeps that pass's turn as its
        # anchor (its best, its scan's candidates) where this pass found it clear: the anchors flipped pass to pass with her arm's own
        # state, and E11's last pass played no turn at follow5's 3485-3488 at 171 and follow1's 1738-1740 at 84 (XG's own injury frames,
        # A21 turned them) where the pass before had found them clear)
        MEM9_ = G.setdefault("raw_mem", {})
        for k, raw in G["raw"].items():
            mk_ = MEM9_.setdefault(k, {})
            for f, r_ in list(raw.items()):
                m_ = mk_.get(f)
                if r_.get("ni0", 0) > 0 and not r_.get("pin"):
                    mk_[f] = r_
                elif m_ is not None and GT.get("mem_drop_harm") and r_.get("ni0", 0) == 0 and r_.get("inj_played", 0) > 0:
                    # (E16: a remembered turn forgotten where her arm as played this pass was past the line and her unturned hand was
                    # clear: the turn itself harmed her (E15: follow6 at 84, a 140-160 degree turn held by remembered anchors, supination
                    # 90 to 115 past 80 at 1804-1810))
                    mk_.pop(f, None)
                elif m_ is not None and not r_.get("pin") and not r_.get("rpin") and r_.get("ni0", 0) == 0:
                    raw[f] = dict(r_, b=m_["b"], need=True, ni0=m_["ni0"], c=m_.get("c"), mem=True)
    if GT.get("harm_free"):
        # (stage 6 step 5: a frame where her arm as played went past the injury line and her unturned hand was clear, in any pass, is held
        # at the table's own hand from then on (harm_w): E17's turn came up to 22-26 degrees at 1713-1714 (follow6 at 84, the hold letting
        # go into 1715's need) with her wrist 34 past its ulnar line where the table's own hand is clear; a frame nothing needs is planned
        # at the table's own hand only at w_free, or nat_free_w where it needs the natural tier, and the turn either side carried it)
        HM9_ = G.setdefault("harm_mem", {})
        for k, raw in G["raw"].items():
            hk_ = HM9_.setdefault(k, set())
            for f, r_ in raw.items():
                if r_.get("inj_played", 0) > 0 and r_.get("ni0", 0) == 0 and not r_.get("pin") and not r_.get("rpin"):
                    hk_.add(f)
    for k, raw in G["raw"].items():
        frs = sorted(raw)
        runs, cur = [], []
        for f in frs:
            if cur and f - cur[-1] > 1:
                runs.append(cur); cur = []
            cur.append(f)
        if cur:
            runs.append(cur)
        pk = {}
        for run in runs:
            n = len(run)
            u = np.zeros(n); w = np.zeros(n)
            pe9_ = set()
            nd9_ = set()        # (step 4: the run's needing and pinned frames, for free_no_cross)
            st9_ = set()        # (step 5: the run's start pin, when start_ramp keeps it)
            sr9_ = set()        # (step 5, start_reach: needing frames at the run's start that the ramp can't reach, held unturned)
            sro9_ = True
            ed9_ = set()
            if GT.get("end_reach"):
                # (stage 6 step 6 (decisions 220): a need at a held run's last frames, in a run that ends in the span, that the ramp can reach
                # only by turning a frame whose unturned hand is clear past the line (its arm as played past it, ni0 0), is dropped: the
                # frame keeps the table's own hand (XG's own) and is left out of the pull, and stays dropped in the passes after. E22's
                # turn ran up at 12 a frame from 1708 toward 1715's need (follow6 at 84, the hold's last frame, XG's own pronation there),
                # her wrist 33 past its ulnar line at 1714, where XG is clear)
                EM9_ = G.setdefault("end_mem", {}).setdefault(k, set())
                fl9e_ = (getattr(fl, "_all_frames", None) or [run[-1]])[-1]
                if run[-1] < fl9e_ and mx > 0.0:
                    for ie_ in range(max(0, n - int(GT.get("end_reach_frames", 15))), n):
                        re_ = raw[run[ie_]]
                        if not (re_.get("need") and re_.get("ni0", 0) > 0) or re_.get("pin") or re_.get("rpin"):
                            continue
                        cl8e_ = [c_[0] for c_ in (re_.get("c") or []) if c_[1] == 0]
                        rq8e_ = min((abs(math.atan2(math.sin(c_), math.cos(c_))) for c_ in cl8e_), default=abs(math.atan2(math.sin(re_["b"]), math.cos(re_["b"]))))
                        for j_ in range(1, int(rq8e_ / mx) + 1):
                            if ie_ - j_ < 0:
                                break
                            rj_ = raw[run[ie_ - j_]]
                            if rj_.get("ni0", 1) == 0 and rj_.get("inj_played", 0) > 0:
                                EM9_.add(run[ie_])
                                if os.environ.get("GTPLANDBG"):
                                    print("GTPLANDBG pass %d %s end %d dropped (needs %.1f; %d harmed %d frames before)" % (
                                        G.get("npass", 0), k[0] + "/" + k[2], run[ie_], math.degrees(rq8e_), run[ie_ - j_], j_), flush=True)
                                break
                ed9_ = {i_ for i_, f_ in enumerate(run) if f_ in EM9_}
            prev = 0.0
            f00_ = (getattr(fl, "_all_frames", None) or [run[0]])[0]
            for i, f in enumerate(run):
                b, need, pin = raw[f]["b"], raw[f]["need"], raw[f]["pin"]
                b = prev + math.atan2(math.sin(b - prev), math.cos(b - prev))      # (the near way from the frame before)
                if raw[f].get("rpin"):
                    pin = True      # (E5: letting go, her hand unturned (a whole turn))
                    pe9_.add(i)
                if i == 0 and run[0] > f00_:
                    pin = True      # (a hold that starts in the span starts from the table's own hand: her hand comes into his unturned)
                    if GT.get("start_ramp"):
                        # (stage 6 step 5 (decisions 219): and keeps it, as the release's pins do: the feasibility pull below skipped only
                        # raw pins and pe9_ (the end and release pins, E4), so it gave this frame's 1e4 weight the scan's best turn at
                        # feas_w and the smoothing played it there, the frame before unturned (her hand flipping 61-167 degrees in one frame
                        # at four hold starts since A21: 1723, 1802, 3387, 3568); held here, the rate clamp brings the turn in from it)
                        pe9_.add(i)
                        st9_.add(i)
                if GT.get("pin_end") and i == n - 1 and run[-1] < (getattr(fl, "_all_frames", None) or [run[-1]])[-1]:
                    pin = True      # (E3: and a hold that ends in the span ends there: the turn unwound to a whole turn by its last frame)
                    pe9_.add(i)
                if pin:
                    b = 2.0 * math.pi * round(prev / (2.0 * math.pi))
                if i in ed9_ and not pin:
                    b = 2.0 * math.pi * round(prev / (2.0 * math.pi))
                    u[i] = b
                    w[i] = GT.get("start_hold_w", 50.0)
                    sr9_.add(i)
                    nd9_.add(i)
                    prev = b
                    continue
                if GT.get("start_reach") and st9_ and sro9_ and i > 0 and not pin:
                    # (stage 6 step 5: a frame just after a hold's start in the span that needs a turn the ramp from the table's own hand can't
                    # reach by then (its nearest clear turn past mx a frame since the start) is held at the table's own hand (start_hold_w) and
                    # left to the pull: E19's ramp ran up toward 3388's need (30 degrees one frame in) and the smoothing carried a 73-degree
                    # turn on through 3389-3422, where nothing needed it, her hand sandwiched at 3417-3420 and her wrist past the line at 3390-3391)
                    if need and raw[f].get("ni0", 1) > 0:
                        cl8_ = [c_[0] for c_ in (raw[f].get("c") or []) if c_[1] == 0]
                        rq8_ = min((abs(math.atan2(math.sin(c_), math.cos(c_))) for c_ in cl8_), default=abs(math.atan2(math.sin(b), math.cos(b))))
                        if rq8_ > mx * i + 1e-9:
                            b = 2.0 * math.pi * round(prev / (2.0 * math.pi))
                            u[i] = b
                            w[i] = GT.get("start_hold_w", 50.0)
                            sr9_.add(i)
                            nd9_.add(i)
                            prev = b
                            continue
                        sro9_ = False
                    elif not need:
                        sro9_ = False
                if GT.get("harm_free") and not pin and f in G["harm_mem"].get(k, ()) and raw[f].get("ni0", 1) == 0:
                    b = 2.0 * math.pi * round(prev / (2.0 * math.pi))
                    u[i] = b
                    w[i] = GT.get("harm_w", 50.0)
                    nd9_.add(i)     # (an anchor for free_no_cross too)
                    prev = b
                    continue
                if need and not pin and raw[f].get("ni0", 1) == 0 and GT.get("nat_as_free"):
                    # (A17: a frame that needs the turn only for the natural tier is planned as one that doesn't: the table's own hand (the
                    # nearest whole turn), at w_free. A16's w_nat 0 left those frames with no anchor at all, and the plan swung to -31 there)
                    b = 2.0 * math.pi * round(prev / (2.0 * math.pi))
                    need = False
                    u[i] = b
                    w[i] = GT.get("nat_free_w", wf)     # (A18: held there as strongly as a needed frame; A17's w_free let the plan swing to -24)
                    prev = b
                    continue
                u[i] = b
                # (A12: a frame that needs the turn only for the natural tier (her arm inside the injury line unturned) weighs w_nat, not 1:
                # A10's turn for it, 7 to 18 degrees at 1682-1697, came in the hand-off where her fingers are between his, sandwiched there)
                w[i] = 1e4 if pin else ((1.0 if raw[f].get("ni0", 1) > 0 else GT.get("w_nat", 1.0)) if need else wf)
                if pin or need:
                    nd9_.add(i)
                prev = b
            if n >= 3:
                Dm = np.diff(np.eye(n), 2, axis=0)
                A_ = lam * Dm.T @ Dm
                x = np.linalg.solve(np.diag(w) + A_, w * u)
                for _it in range(int(GT.get("feas_iter", 4))):
                    # (the smoothed turn drawn into each needing frame's set of turns that keep her arm inside the line (the scan's), the
                    # nearest of them, a natural one preferred by feas_nat_deg; then smoothed again)
                    moved_ = 0
                    for i, f in enumerate(run):
                        cl_ = raw[f].get("c")
                        if os.environ.get("GTPLANDBG") and _it == 0 and i == 0 and run[0] > f00_ and cl_ and not raw[f]["pin"]:
                            # (step 5 diagnostic: at a hold's start in the span, the turn the pull takes or would take there)
                            cf_ = [c_[0] for c_ in cl_ if c_[1] == 0]
                            bw_ = min(cf_, key=lambda b_: abs(x[0] + math.atan2(math.sin(b_ - x[0]), math.cos(b_ - x[0])) - x[0])) if cf_ else None
                            print("GTPLANDBG pass %d %s start %d: raw b %.1f need %s ni0 %s, smoothed %.1f, the pull's nearest clear turn %s, %s" % (
                                G.get("npass", 0), k[0] + "/" + k[2], f, math.degrees(raw[f]["b"]), raw[f]["need"], raw[f].get("ni0"), math.degrees(x[0]),
                                ("%.1f" % math.degrees(bw_)) if bw_ is not None else None, "held (start_ramp)" if i in pe9_ else "pulled"), flush=True)
                        if not cl_ or raw[f]["pin"] or i in pe9_ or i in sr9_:
                            continue        # (E4: E3's end pin was undone here: the feasible turn's pull took its weight)
                        if GT.get("feas_inj_only") and raw[f].get("ni0", 1) == 0:
                            continue        # (A12: the pull into the safe set only where the unturned hand is past the injury line)
                        best_ = None
                        for (b_, ni_, na_) in cl_:
                            if ni_ > 0:
                                continue
                            b_ = x[i] + math.atan2(math.sin(b_ - x[i]), math.cos(b_ - x[i]))
                            sc_ = abs(b_ - x[i]) + (0.0 if na_ <= GT.get("nat_tol", 0.5) else math.radians(GT.get("feas_nat_deg", 20.0)))
                            if best_ is None or sc_ < best_[0]:
                                best_ = (sc_, b_)
                        if best_ is not None and abs(best_[1] - x[i]) > math.radians(2.0):
                            u[i] = best_[1]; w[i] = GT.get("feas_w", 5.0); moved_ += 1
                    if not moved_:
                        break
                    x = np.linalg.solve(np.diag(w) + A_, w * u)
            else:
                x = u.copy()
            if GT.get("free_no_cross") and nd9_:
                # (stage 6 step 4: a free frame's turn (nothing needed there) kept between the table's own hand (the nearest whole turn) and the
                # turns of the needing frames either side of it: the smoothing's second differences carried a needed turn's slope on past the
                # table's own hand, follow4 at 84 needing 50.7 to 5.7 at 1723-1725 and played -73 at 1734 where nothing was needed: her
                # pronation 87 past 80 at 1730-1751, XG none, in A21 and every E run)
                ndl_ = sorted(nd9_)
                for i in range(n):
                    if i in nd9_:
                        continue
                    jl_ = max((j for j in ndl_ if j < i), default=None)
                    jr_ = min((j for j in ndl_ if j > i), default=None)
                    vs_ = [x[j] for j in (jl_, jr_) if j is not None]
                    z_ = 2.0 * math.pi * round(vs_[0] / (2.0 * math.pi))
                    x[i] = min(max(vs_ + [z_]), max(min(vs_ + [z_]), x[i]))
            for _ in range(3):
                for i in range(1, n):
                    if i in pe9_ and GT.get("pin_hold_rate"):
                        continue        # (E5: a pinned end or release frame keeps its whole turn: the rate clamp's forward pass took E4's
                                        # end pin from 0 to -131 at 3560; the turn unwinds before it, on the backward pass)
                    x[i] = max(x[i - 1] - mx, min(x[i - 1] + mx, x[i]))
                for i in range(n - 2, -1, -1):
                    if i in pe9_ and GT.get("pin_hold_rate"):
                        continue
                    x[i] = max(x[i + 1] - mx, min(x[i + 1] + mx, x[i]))
            if mx <= 0.0:
                x[:] = 0.0      # (no turn allowed: the table's own hand throughout)
            for i, f in enumerate(run):
                pk[f] = float(0.0 if raw[f]["pin"] and abs(x[i]) < 1e-9 else x[i])
        plan[k] = pk
    G["plan"] = plan
    SP_ = GT.get("seat_plan")
    if SP_:
        # (A11: the seat for the next pass: the pass's seats, run by run, smoothed (second differences, lam) and no faster than rate_m a frame)
        spl_ = {}
        for k, raw in (G.get("sraw") or {}).items():
            frs = sorted(raw)
            runs, cur = [], []
            for f in frs:
                if cur and f - cur[-1] > 1:
                    runs.append(cur); cur = []
                cur.append(f)
            if cur:
                runs.append(cur)
            pk = {}
            if raw and all(isinstance(raw[f], tuple) and len(raw[f]) >= 4 for f in frs):
                # (E1: the seat as a move (world), each frame's surface normal: smoothed component by component (lam, found_w), deeper than
                # the frame's exact seat along its own normal costing press_w, no faster than rate_m a frame (as a length), never deeper
                # than the exact seat by press_tol_m along its normal)
                for run in runs:
                    n = len(run)
                    U_ = np.array([raw[f][2] for f in run], float)
                    N_ = np.array([raw[f][3] for f in run], float)
                    ex_ = np.array([raw[f][1] for f in run], float) < SP_.get("exact_m", 0.0005)
                    if n >= 3:
                        Dm = np.diff(np.eye(n), 2, axis=0)
                        A2_ = SP_.get("lam", 20.0) * Dm.T @ Dm
                        fw_ = np.array([raw[f][1] for f in run], float) > SP_.get("found_m", 1.0)
                        w0_ = np.where(fw_, SP_.get("found_w", 1.0), 1.0)
                        w_ = w0_.copy()
                        X_ = np.linalg.solve(np.diag(w_) + A2_, w_[:, None] * U_)
                        for _ in range(int(SP_.get("irls", 0))):
                            dp_ = ((X_ - U_) * N_).sum(1)
                            w_ = np.where(ex_ & (dp_ < -0.0005), SP_.get("press_w", 30.0), w0_)
                            X_ = np.linalg.solve(np.diag(w_) + A2_, w_[:, None] * U_)
                    else:
                        X_ = U_.copy()
                    rm_ = SP_.get("rate_m", 0.004)
                    for _ in range(3):
                        for i in range(1, n):
                            d_ = X_[i] - X_[i - 1]; L_ = np.linalg.norm(d_)
                            if L_ > rm_:
                                X_[i] = X_[i - 1] + d_ * (rm_ / L_)
                        for i in range(n - 2, -1, -1):
                            d_ = X_[i] - X_[i + 1]; L_ = np.linalg.norm(d_)
                            if L_ > rm_:
                                X_[i] = X_[i + 1] + d_ * (rm_ / L_)
                    if SP_.get("press_tol_m") is not None:
                        dp_ = ((X_ - U_) * N_).sum(1)
                        lift_ = np.where(ex_, np.maximum(0.0, -dp_ - SP_["press_tol_m"]), 0.0)
                        X_ = X_ + N_ * lift_[:, None]
                    for i, f in enumerate(run):
                        pk[f] = tuple(float(v) for v in X_[i])
                spl_[k] = pk
                continue
            for run in runs:
                n = len(run)
                u = np.array([(raw[f][0] if isinstance(raw[f], tuple) else raw[f]) for f in run], float)
                ex_ = np.array([(raw[f][1] if isinstance(raw[f], tuple) else 1.0) for f in run], float) < SP_.get("exact_m", 0.0005)
                if n >= 3:
                    Dm = np.diff(np.eye(n), 2, axis=0)
                    A2_ = SP_.get("lam", 20.0) * Dm.T @ Dm
                    # (A20: a frame whose search found no seat within found_m of the target weighs found_w: its seat comes from the frames
                    # around it (A19: the searches that failed at 1701-1703 and 1773-1777 left seats of -18 to -25 mm, weighed as found ones)
                    fw_ = np.array([(raw[f][1] if isinstance(raw[f], tuple) else 0.0) for f in run], float) > SP_.get("found_m", 1.0)
                    w0_ = np.where(fw_, SP_.get("found_w", 1.0), 1.0)
                    w_ = w0_.copy()
                    x = np.linalg.solve(np.diag(w_) + A2_, w_ * u)
                    for _ in range(int(SP_.get("irls", 0))):
                        # (A15: deeper than the skin's own seat costs press_w times what a gap does: the seat smoothed off the skin's
                        # pressed her hand 3 to 8 mm into his on A13's 9 frames)
                        w_ = np.where(ex_ & (x < u - 0.0005), SP_.get("press_w", 30.0), w0_)
                        x = np.linalg.solve(np.diag(w_) + A2_, w_ * u)
                else:
                    x = u.copy()
                rm_ = SP_.get("rate_m", 0.004)
                for _ in range(3):
                    for i in range(1, n):
                        x[i] = max(x[i - 1] - rm_, min(x[i - 1] + rm_, x[i]))
                    for i in range(n - 2, -1, -1):
                        x[i] = max(x[i + 1] - rm_, min(x[i + 1] + rm_, x[i]))
                if SP_.get("press_tol_m") is not None:
                    x = np.where(ex_, np.maximum(x, u - SP_["press_tol_m"]), x)     # (never deeper than the skin's exact seat by more)
                for i, f in enumerate(run):
                    pk[f] = float(x[i])
            spl_[k] = pk
        G["splan"] = spl_
        G["sraw"] = {}
    G["npass"] = G.get("npass", 0) + 1
    G["raw"] = {}


def _gt_hand_parts(fl, name, side):
    """stage 6, A7: one dancer's hand skin as rigid parts riding the hand's and fingers' bones (dance_body.body_parts, the body mesh
    alone), cached"""
    c_ = fl.__dict__.setdefault("_gt_hparts", {})
    if (name, side) not in c_:
        tb_ = {f"{side}Hand": f"{side}Hand"}
        for f_ in ("Thumb",) + tuple(DB.FING):
            for k_ in (1, 2, 3):
                tb_[f"{side}Hand{f_}{k_}"] = f"{side}Hand{f_}{k_}"
        d_ = fl.dancers[name]
        c_[(name, side)] = DB.body_parts(d_.coll, d_.body, tb_, skin_only=True)
        print(f"GT hand parts {name} {side}: {len(c_[(name, side)])} parts, {sum(len(p_.V) for p_ in c_[(name, side)])} vertices", flush=True)
    return c_[(name, side)]


def _grip_turn(fl, k, t, B, ls, Bf, fs, Hb, look, solve, GT):
    """stage 6: her hand at Hb (the table's) turned in his about her palm's normal through where they meet, by the planned turn (from the
    pass before) or, the first pass, by the best turn reached no faster than dps; the best turn for this frame recorded for the next
    pass's plan: the table's own hand where it keeps her arm inside the natural tier, else the turn (scanned in step_deg steps either
    way of the last frame's best, to span_deg) with the fewest injury reasons, then the least natural excess, then the nearest the last
    frame's best and the table's own. Returns (her hand, the look-ahead hand, the frame's record)."""
    CVR9t_ = []     # (E26c: the crevice's record: her hand's depth in his finger gaps after the seat fix, the table's, before it; seat_fix_mm)
    ln, _ls, fn, _fs = k
    fr = int(round(t * fl.fps))
    G = fl.__dict__.setdefault("_gt", {"raw": {}, "plan": {}, "t": None, "play": {}, "cp": {}, "rep": {}})
    if G["t"] is not None and t < G["t"] - 1e-6:
        _gt_plan(fl, G, GT)         # (a new pass over the frames: plan from the last one's record)
        G["play"] = {}
    G["t"] = t
    pin = any(sk[0] == ln and sk[1] == fn and sk[2] <= fr <= sk[3] for sk in (GT.get("skip") or []))
    # (E5: where the hold is letting go (the table's exit or its hand going back to his own dance's), the plan holds her hand unturned: E4's
    # turn ran on into the release, -14 to -121 degrees at 3540-3549 and 3580-3589, her hand 20 mm through his at 3543 and 3583 and 60 to
    # 87 mm off his as they parted)
    rpin9_ = bool(GT.get("pin_release") and solve.get("rel") and not pin)
    rel9_ = bool(GT.get("rel_seat_c0") and solve.get("rel"))       # (E8: letting go, her turned hand kept as far from his as the table's own)
    co9v_ = None
    CO9_ = GT.get("cup_open")
    if CO9_ and CO9_.get("on", True):
        # (stage 6 step 10, E26: his fingers loosen as her hand turns in them, the pencil in a loose fist kept loose enough for her turned
        # hand: each of his fingers' and thumb's joints turned from the table's curl toward the rig's rest (straight) by the open fraction,
        # a smooth step of her hand's turn as this frame will play it (the plan's, else the frame before's; folded to 0-180 degrees, or
        # to 0-90 with shape "edge"), no faster than rate a frame; before the seat reads his skin, so the seat and its check read the loosened
        # hand. E25n's turned hand read his curled fingers as the table set them for her unturned hand: 1500 new sandwiched frames, his
        # fingers on both sides of her hand (part 19))
        pl0_ = G["plan"].get(k)
        lp0_ = G["play"].get(k)
        if pin:
            be0_ = 0.0
        elif pl0_ is not None and fr in pl0_:
            be0_ = pl0_[fr]
        elif lp0_ is not None and 0.0 < t - lp0_[0] <= 0.05:
            be0_ = lp0_[1]
        else:
            be0_ = 0.0
        xd0_ = abs(math.degrees(math.atan2(math.sin(be0_), math.cos(be0_))))
        if CO9_.get("shape") == "edge":
            xd0_ = min(xd0_, 180.0 - xd0_)
        lo0_, hi0_ = CO9_.get("lo_deg", 10.0), CO9_.get("hi_deg", 60.0)
        o0_ = CO9_.get("open", 0.8) * DS.smoother(min(1.0, max(0.0, (xd0_ - lo0_) / max(1e-6, hi0_ - lo0_))))
        co0_ = G.setdefault("co", {})
        pv0_ = co0_.get(k)
        if pv0_ is not None and 0.0 < t - pv0_[0] <= 0.05:
            r0_ = CO9_.get("rate", 0.15)
            o0_ = pv0_[1] + max(-r0_, min(r0_, o0_ - pv0_[1]))
        co0_[k] = (t, o0_)
        co9v_ = o0_
        if o0_ > 1e-6:
            sv0_ = {}
            lev0_ = CO9_.get("lev", [1.0, 1.0, 1.0])
            for f0_ in ("Thumb",) + _GT_FING:
                for j0_ in (1, 2, 3):
                    bb0_ = DB.bn(f"{ls}Hand{f0_}{j0_}")
                    if bb0_ not in B.basis:
                        continue
                    m00_ = B.basis[bb0_]
                    sv0_[bb0_] = m00_.copy()
                    a0_ = o0_ * lev0_[j0_ - 1] * (CO9_.get("thumb", 0.5) if f0_ == "Thumb" else 1.0)
                    q0_ = Quaternion().slerp(m00_.to_quaternion(), 1.0 - a0_)
                    m01_ = q0_.to_matrix().to_4x4()
                    m01_.translation = m00_.translation
                    B.basis[bb0_] = m01_
                    B._dirty(bb0_)
            # (his fingers as the table had them, for the cup's meeting (cup_meet) where meet_ref reads the table's hands)
            fl.__dict__.setdefault("_gt_his_ref_fing", {})[(ln, ls)] = (t, sv0_)
    fc9v_ = None
    FT9_ = GT.get("fingers_together")
    if FT9_ and FT9_.get("on", True):
        # (stage 6 step 11, E27b: his index, ring and pinky close their spread toward his middle finger where her hand turns, by abduction
        # alone (each finger's root turned about his palm's normal through its knuckle, the finger rigid with it; no curl, his hand stays
        # open, human interventions 91): each until its skin is gap_m from its neighbour's (index and ring against the middle, then the
        # pinky against the ring as closed), no more than max_deg, by a smooth step of her hand's turn as this frame will play it (as
        # cup_open's) from lo_deg to hi_deg, the step no faster than rate a frame and each finger's angle no faster than rate_deg a frame;
        # before the seat reads his skin. E26 (part 20): her turned hand's edge dropped into the gaps of his open, spread hand)
        pl1_ = G["plan"].get(k)
        lp1_ = G["play"].get(k)
        if pin:
            be1_ = 0.0
        elif pl1_ is not None and fr in pl1_:
            be1_ = pl1_[fr]
        elif lp1_ is not None and 0.0 < t - lp1_[0] <= 0.05:
            be1_ = lp1_[1]
        else:
            be1_ = 0.0
        xd1_ = abs(math.degrees(math.atan2(math.sin(be1_), math.cos(be1_))))
        if FT9_.get("shape") == "edge":
            xd1_ = min(xd1_, 180.0 - xd1_)
        lo1_, hi1_ = FT9_.get("lo_deg", 3.0), FT9_.get("hi_deg", 25.0)
        o1_ = FT9_.get("weight", 1.0) * DS.smoother(min(1.0, max(0.0, (xd1_ - lo1_) / max(1e-6, hi1_ - lo1_))))
        fc1_ = G.setdefault("fc", {})
        pv1_ = fc1_.get(k)
        if pv1_ is not None and 0.0 < t - pv1_[0] <= 0.05:
            r1_ = FT9_.get("rate", 0.1)
            o1_ = pv1_[1] + max(-r1_, min(r1_, o1_ - pv1_[1]))
        fc1_[k] = (t, o1_)
        th1_ = {}
        ft1_ = G.setdefault("fct", {})
        if o1_ > 1e-6 or any((ft1_.get((k, f1_)) or (0.0, 0.0))[1] > 1e-9 for f1_ in ("Index", "Ring", "Pinky")):
            pr1_ = {pt_.name: pt_ for pt_ in _gt_hand_parts(fl, ln, ls)}

            def wv1_(f_):
                # (the finger's skin past the middle of its first phalanx: at the knuckles his fingers' skins meet whatever the spread)
                out_ = []
                for j_ in (1, 2, 3):
                    pt_ = pr1_.get(f"{ls}Hand{f_}{j_}")
                    if pt_ is None:
                        continue
                    M_ = np.array(B.M(pt_.bone))
                    V_ = pt_.V
                    if j_ == 1:
                        V_ = V_[V_[:, 1] > FT9_.get("root_frac", 0.5) * B.len[DB.bn(pt_.bone)]] if len(V_) else V_
                    out_.append(V_ @ M_[:3, :3].T + M_[:3, 3])
                return np.concatenate(out_) if out_ else np.zeros((0, 3))
            V1_ = {f_: wv1_(f_) for f_ in _GT_FING}
            _y1, nh1_, _t1 = B.palm(ls)
            gm1_ = FT9_.get("gap_m", 0.0015)
            tmx1_ = math.radians(FT9_.get("max_deg", 20.0))
            sv1_ = {}

            def rotm1_(ax_, th_):
                return np.array(Matrix.Rotation(th_, 3, ax_))
            for f1_, g1_ in (("Index", "Middle"), ("Ring", "Middle"), ("Pinky", "Ring")):
                if len(V1_[f1_]) == 0 or len(V1_[g1_]) == 0:
                    continue
                h1_ = np.array(tuple(B.head(f"{ls}Hand{f1_}1")))
                df1_ = B.tail(f"{ls}Hand{f1_}1") - B.head(f"{ls}Hand{f1_}1")
                dg1_ = B.tail(f"{ls}Hand{g1_}1") - B.head(f"{ls}Hand{g1_}1")
                # (closing: the finger's far end toward the neighbour's (its second joint), so a finger already turned toward its neighbour
                # still closes on it; and no further than the two first phalanges' angle in his palm's plane less min_spread_deg, so no
                # finger crosses its neighbour: the smoke test (XG6E27c_smoke2_t126) closed lead6's pinky the full 20 degrees, from 10.2
                # degrees off his ring finger to 9.6 past it, the skins never nearer than 1.5 mm, the pinky curled under the ring)
                lt1_ = (B.head(f"{ls}Hand{g1_}2") - B.head(f"{ls}Hand{f1_}2"))
                lt1_ = lt1_ - nh1_ * lt1_.dot(nh1_)
                ax1_ = nh1_ * (1.0 if nh1_.dot(df1_.cross(lt1_)) > 0.0 else -1.0)
                pf1_ = df1_ - nh1_ * df1_.dot(nh1_)
                pg1_ = dg1_ - nh1_ * dg1_.dot(nh1_)
                sp1_ = math.atan2(pf1_.cross(pg1_).dot(ax1_), pf1_.dot(pg1_))
                tmf1_ = max(0.0, min(tmx1_, sp1_ - math.radians(FT9_.get("min_spread_deg", 2.0))))
                Vf1_, Vg1_ = V1_[f1_], V1_[g1_]

                def gap1_(th_):
                    Q_ = (Vf1_ - h1_) @ rotm1_(ax1_, th_).T + h1_ if th_ != 0.0 else Vf1_
                    return float(np.sqrt(((Q_[:, None, :] - Vg1_[None, :, :]) ** 2).sum(-1).min()))
                if tmf1_ <= 1e-6 or gap1_(0.0) <= gm1_:
                    thf_ = 0.0
                elif gap1_(tmf1_) >= gm1_:
                    thf_ = tmf1_
                else:
                    lo_, hi_ = 0.0, tmf1_
                    for _i in range(int(FT9_.get("iters", 9))):
                        md_ = 0.5 * (lo_ + hi_)
                        if gap1_(md_) >= gm1_:
                            lo_ = md_
                        else:
                            hi_ = md_
                    thf_ = lo_
                tha_ = o1_ * thf_
                pt1_ = ft1_.get((k, f1_))
                if pt1_ is not None and 0.0 < t - pt1_[0] <= 0.05:
                    rr_ = math.radians(FT9_.get("rate_deg", 4.0))
                    tha_ = pt1_[1] + max(-rr_, min(rr_, tha_ - pt1_[1]))
                ft1_[(k, f1_)] = (t, tha_)
                th1_[f1_] = tha_
                if abs(tha_) > 1e-9:
                    V1_[f1_] = (Vf1_ - h1_) @ rotm1_(ax1_, tha_).T + h1_
                    bb1_ = DB.bn(f"{ls}Hand{f1_}1")
                    Mb1_ = B.M(bb1_)
                    axl1_ = (Mb1_.to_3x3().normalized().inverted() @ ax1_).normalized()
                    sv1_[bb1_] = B.basis[bb1_].copy()
                    B.basis[bb1_] = B.basis[bb1_] @ Matrix.Rotation(tha_, 4, axl1_)
                    B._dirty(bb1_)
            if sv1_:
                # (his fingers as the table had them, for the cup's meeting (cup_meet) where meet_ref reads the table's hands)
                rf1_ = fl.__dict__.setdefault("_gt_his_ref_fing", {})
                pr0_ = rf1_.get((ln, ls))
                mg1_ = dict(pr0_[1]) if (pr0_ is not None and abs(pr0_[0] - t) < 1e-9) else {}
                for bb_, m_ in sv1_.items():
                    mg1_.setdefault(bb_, m_)
                rf1_[(ln, ls)] = (t, mg1_)
        fc9v_ = [round(o1_, 3)] + [round(math.degrees(th1_.get(f_, 0.0)), 2) for f_ in ("Index", "Ring", "Pinky")]
    _, nl_, _ = Bf.hand_axes(fs)
    n = (Hb.to_3x3().normalized() @ nl_).normalized()
    P, dmin = _gt_pivot(B, ls, Bf, fs, Hb, GT.get("soft_m", 0.01))

    AX = GT.get("axis", "n")
    SEAT = [0.0]
    SEATV = [Vector((0.0, 0.0, 0.0)), None, None]     # (E1: the seat as a move (world), the seat surface's normal, its part)
    if AX == "y":
        # (stage 6, A (human interventions 90, decisions 217): her hand turns about its own length, like a pencil in a loose fist: about her
        # hand bone's own line through her hand's middle (her wrist to her middle finger's root), then moved along the line from his palm's
        # middle to hers until it clears his hand by what the table's own hand clears it (the hands' spheres, dance_body.arm_spheres' less
        # the forearm), so the contact is as the table has it, and the turn neither sinks her hand into his nor leaves it)
        Mi_ = Bf.M(f"{fs}Hand").inverted()
        sh_ = [(p_, r_) for p_, r_, part_ in DB.arm_spheres(Bf, fs) if part_ != "forearm"]
        loc_ = np.array([tuple(Mi_ @ p_) + (1.0,) for p_, _r in sh_]); rh_ = np.array([r_ for _p, r_ in sh_])
        sl_ = [(p_, r_) for p_, r_, part_ in DB.arm_spheres(B, ls) if part_ != "forearm"]
        PL_ = np.array([tuple(p_) for p_, _r in sl_]); RL_ = np.array([r_ for _p, r_ in sl_])

        def clear(H):
            Q_ = (np.array(H) @ loc_.T).T[:, :3]
            return float((np.linalg.norm(Q_[:, None, :] - PL_[None, :, :], axis=2) - rh_[:, None] - RL_[None, :]).min())
        yv_ = (Hb.to_3x3().normalized() @ Vector((0.0, 1.0, 0.0))).normalized()
        C_ = Hb @ (Mi_ @ ((Bf.head(f"{fs}Hand") + Bf.head(f"{fs}HandMiddle1")) * 0.5))
        dv_ = C_ - (B.head(f"{ls}Hand") + B.head(f"{ls}HandMiddle1")) * 0.5
        dv_ = dv_.normalized() if dv_.length > 1e-6 else n
        c0_ = clear(Hb)
        smax_ = GT.get("seat_max_m", 0.06)

        if GT.get("seat", "ellipse") in ("ellipse", "mesh"):
            # (stage 6, A5: her hand's cross-section as an ellipse, half its width (index root to pinky root, plus a finger's radius) by half
            # its thickness: turned by b about its length, the side facing his palm stands out by sqrt((a sin b)^2 + (t cos b)^2) - t, and her
            # hand moves back by that along his palm's normal (toward her, square to her hand's length): the table's own contact, edge or back
            # of her hand on his palm as on her palm, smooth in the turn)
            _p0, nL_, _t0 = B.palm(ls)
            hc_ = (B.head(f"{ls}Hand") + B.head(f"{ls}HandMiddle1")) * 0.5
            if (C_ - hc_).dot(nL_) < 0.0:
                nL_ = -nL_
            dv_ = nL_ - yv_ * nL_.dot(yv_)
            dv_ = dv_.normalized() if dv_.length > 1e-6 else nL_
            ea_ = 0.5 * (Bf.head(f"{fs}HandIndex1") - Bf.head(f"{fs}HandPinky1")).length + GT.get("edge_r_m", 0.009)
            et_ = GT.get("half_thick_m", 0.013)
        RO9_ = GT.get("roll")
        RC9_ = GT.get("roll_cut")

        def rcut9_():
            # (stage 6 step 12, E28: the roll taken out where it takes her arm past the injury line on a frame where XG's is clear: the
            # listed frames [lead, follow, f0, f1, her side] of this couple turn her hand about its middle again (E25n's pivot), faded back
            # to the full roll over fade_frames either side by a smooth step; 1 elsewhere, and when the switch is off)
            if not (RC9_ and RC9_.get("on", True)):
                return 1.0
            fd9_ = float(RC9_.get("fade_frames", 4))
            m9_ = 1.0
            for e9_ in RC9_.get("frames") or []:
                if e9_[0] != ln or e9_[1] != fn or (len(e9_) > 4 and e9_[4] and e9_[4] != fs):
                    continue
                d9_ = max(e9_[2] - fr, fr - e9_[3], 0)
                c9_ = (1.0 - DS.smoother(min(1.0, d9_ / fd9_))) if fd9_ > 0 else (1.0 if d9_ == 0 else 0.0)
                m9_ = min(m9_, 1.0 - c9_)
            return m9_

        eI9r_ = Hb @ (Mi_ @ Bf.head(f"{fs}HandIndex1"))
        eP9r_ = Hb @ (Mi_ @ Bf.head(f"{fs}HandPinky1"))

        def piv9_(b):
            # (stage 6 step 11, E27a: her hand turns about its length through the edge that stays on his fingers, not its middle: of her
            # palm's two edges (index root and pinky root, out by edge_pad_m, at her palm's face toward him, half_thick_m from her hand's
            # line), the one that drops toward him when turned about the middle; the other edge lifts off. Full to full_deg of turn (folded
            # to 0-180), back to the middle by zero_deg. E25n's turn about her hand's middle dropped one edge by half her hand's width times
            # the sine of the turn (10 mm at 15 degrees) into the gaps of his open hand)
            if not (RO9_ and RO9_.get("on", True)) or abs(b) < 1e-12:
                return C_
            bd_ = abs(math.degrees(math.atan2(math.sin(b), math.cos(b))))
            f0_, z0_ = RO9_.get("full_deg", 35.0), RO9_.get("zero_deg", 70.0)
            wr_ = 1.0 - DS.smoother(min(1.0, max(0.0, (bd_ - f0_) / max(1e-6, z0_ - f0_))))
            wr_ *= rcut9_()
            if wr_ <= 1e-9:
                return C_
            nT_ = -(dv_ - yv_ * dv_.dot(yv_))
            nT_ = nT_.normalized() if nT_.length > 1e-9 else -dv_
            R_ = Matrix.Rotation(b, 3, yv_)
            best_ = None
            for e_ in (eI9r_, eP9r_):
                o_ = e_ - C_
                o_ = o_ - yv_ * o_.dot(yv_)
                o_ = o_ - nT_ * o_.dot(nT_)
                if o_.length < 1e-6:
                    continue
                o_ = o_ + o_.normalized() * RO9_.get("edge_pad_m", 0.009) + nT_ * RO9_.get("half_thick_m", 0.013)
                ds_ = (R_ @ o_ - o_).dot(nT_)
                if best_ is None or ds_ > best_[0]:
                    best_ = (ds_, o_)
            if best_ is None:
                return C_
            return C_ + best_[1] * wr_
        if GT.get("seat", "ellipse") == "mesh":
            # (stage 6, A7: the seat on the skins: her hand's skin (the body mesh's vertices whose strongest weight is her hand's or a
            # finger's bone, every mesh_step-th, riding her hand bone with her fingers as they are) against his hand's skin (each part riding
            # its bone, dance_body.body_parts), signed by the nearest face's normal; her hand moved along his palm's normal, square to her
            # hand's length, until her deepest point into his (or her nearest to his) is where the table's own hand has it, Newton steps on
            # the nearest face's normal, at most 8, the step no more than 15 mm, no further than seat_max_m in all)
            HPf_, HPl_ = _gt_hand_parts(fl, fn, fs), _gt_hand_parts(fl, ln, ls)
            st_m_ = int(GT.get("mesh_step", 2))
            Mhi_ = np.array(Bf.M(f"{fs}Hand").inverted())
            # (A9: her fingers as the table will set them this frame (its finger set for her, in full), not the dance's own as they are
            # before the table's fingers: A8's target read her palm 24 mm off his where her table fingers touch him at -0.9 mm)
            sv9f_ = {}
            for b9f_, q9f_ in ((solve.get("jh") or {}).items() if GT.get("mesh_table_fingers", True) else ()):
                bb9f_ = DB.bn(b9f_)
                if bb9f_ in Bf.basis:
                    sv9f_[bb9f_] = Bf.basis[bb9f_].copy()
                    m9f_ = q9f_.to_matrix().to_4x4()
                    m9f_.translation = sv9f_[bb9f_].translation
                    Bf.basis[bb9f_] = m9f_
                    Bf._dirty(bb9f_)
            Lh_ = []
            Rpf9_ = []      # (E7: her parts as placed in her hand, for his skin against hers)
            for pt_ in HPf_:
                R_ = Mhi_ @ np.array(Bf.M(pt_.bone))
                Lh_.append(pt_.V[::st_m_] @ R_[:3, :3].T + R_[:3, 3])
                Rpf9_.append((pt_, R_.copy()))
            Lh_ = np.concatenate(Lh_) if Lh_ else np.zeros((0, 3))
            for bb9f_, m9f_ in sv9f_.items():
                Bf.basis[bb9f_] = m9f_
                Bf._dirty(bb9f_)
            Pl_ = [(pt_, np.array(B.M(pt_.bone).inverted()), np.array(B.M(pt_.bone).to_3x3())) for pt_ in HPl_]
            rch_ = GT.get("mesh_reach_m", 0.025)
            Wh9_ = np.zeros((0, 3))
            if GT.get("mesh_sym"):
                Wh9_ = np.concatenate([pt_.V[::st_m_] @ np.array(B.M(pt_.bone))[:3, :3].T + np.array(B.M(pt_.bone))[:3, 3] for pt_ in HPl_]) if HPl_ else Wh9_

            def fmesh(H):
                Hn_ = np.array(H)
                W_ = Lh_ @ Hn_[:3, :3].T + Hn_[:3, 3]
                best_ = (rch_, None)
                for pt_, Mbi_, R3_ in Pl_:
                    Q_ = W_ @ Mbi_[:3, :3].T + Mbi_[:3, 3]
                    for q_ in Q_[np.all((Q_ > pt_.lo + 0.06 - rch_) & (Q_ < pt_.hi - 0.06 + rch_), axis=1)]:
                        v_ = Vector(q_)
                        loc_q, nrm_q, _i, d_q = pt_.bvh.find_nearest(v_, rch_)
                        if loc_q is None:
                            continue
                        sd_ = d_q if (v_ - loc_q).dot(nrm_q) >= 0.0 else -d_q
                        if sd_ < -0.0005 and not DB.inside(pt_.bvh, v_, 0.15):
                            # (A10: the nearest face's normal said inside, but the point isn't inside the part: each finger part is open
                            # where it was cut from the next, and a point off the open end read as 25 mm deep (A9: -24.9 at 1685-1697))
                            sd_ = d_q
                        if sd_ < -GT.get("inside_max_m", 1.0) and not (GT.get("palm_inside_any") and pt_.name == f"{ls}Hand"):
                            # (E4: not for his palm, where the inside test holds: E3 read her palm 21 mm into his as 0.8 mm off, 171)
                            # (A20: no point of hers is deeper in a part of his than inside_max_m (a finger's or the palm's half thickness);
                            # deeper, the inside test is wrong (a point in the curl of his fingers): A19's seat search jumped from 17 mm apart
                            # to inside between -22 and -30 mm at 1773-1777 and stopped there, her hand 13-17 mm off his)
                            sd_ = d_q
                        if sd_ < best_[0]:
                            best_ = (sd_, Vector(tuple(R3_ @ np.array(tuple(nrm_q)))).normalized())
                if len(Wh9_):
                    # (E7: his skin's points against her parts too, the deeper of the two read: at 171 (3530-3536) his palm was 19 mm into
                    # her hand where none of her points was in his, and the seat read her 0.3 mm off; the way out for her hand is back along
                    # her own face's normal)
                    for pt_, Rp_ in Rpf9_:
                        Mw_ = Hn_ @ Rp_
                        Mi_ = np.linalg.inv(Mw_)
                        Q_ = Wh9_ @ Mi_[:3, :3].T + Mi_[:3, 3]
                        for q_ in Q_[np.all((Q_ > pt_.lo + 0.06 - rch_) & (Q_ < pt_.hi - 0.06 + rch_), axis=1)]:
                            v_ = Vector(q_)
                            loc_q, nrm_q, _i, d_q = pt_.bvh.find_nearest(v_, rch_)
                            if loc_q is None:
                                continue
                            sd_ = d_q if (v_ - loc_q).dot(nrm_q) >= 0.0 else -d_q
                            if sd_ < -0.0005 and not DB.inside(pt_.bvh, v_, 0.15):
                                sd_ = d_q
                            if sd_ < -GT.get("inside_max_m", 1.0) and not (GT.get("palm_inside_any") and pt_.name == f"{fs}Hand"):
                                sd_ = d_q
                            if sd_ < best_[0]:
                                best_ = (sd_, -Vector(tuple(Mw_[:3, :3] @ np.array(tuple(nrm_q)))).normalized())
                return best_
            c0m_ = fmesh(Hb)[0]
            if not (abs(c0m_) < rch_ - 1e-4):
                c0m_ = None                 # (the table's own hand isn't within reach of his: the seat is the ellipse's)
            if rpin9_ and GT.get("rel_part_m") is not None and (c0m_ is None or c0m_ > GT["rel_part_m"]):
                rpin9_ = False      # (E6: once the table's own hand is off his, letting go, the turn is free again: E5's unturned release took
                                    # her right forearm past its limit from 3545 to 3600 (follow2 195 injury frames against A21's 171))
            SEAT.append(None)
            cv9_ = math.cos(math.radians(GT.get("seat_face_deg", 60.0)))
            SPN9_ = {f"{ls}Hand"} | {f"{ls}Hand{f9_}{j9_}" for f9_ in _GT_FING for j9_ in (1, 2, 3)}
            rch9_ = GT.get("seat_reach_m", 0.06)

            def fnear(H):
                # (E1, the coordinator after D: her turned hand seated on the nearest surface of his open hand as the skins read it: his palm,
                # his finger roots or a finger's flat, the faces of his hand's skin that face her (their normal within seat_face_deg of his
                # palm's, out of his palm toward her hand), within seat_reach_m: (the least clearance, that face's normal (out of his skin,
                # toward her), the part). A21 seated her along his palm's normal alone, and at 1772-1773 the root on the frame before's
                # side went away (+12 mm, then -25))
                Hn_ = np.array(H)
                W_ = Lh_ @ Hn_[:3, :3].T + Hn_[:3, 3]
                best_ = (rch9_, None, None)
                for pt_, Mbi_, R3_ in Pl_:
                    if GT.get("seat_parts", "palm_fingers") == "palm_fingers" and pt_.name not in SPN9_:
                        continue        # (E2: his palm, finger roots and fingers' flats, not his thumb: E1 seated her on his thumb's tip, 1774-1785)
                    Q_ = W_ @ Mbi_[:3, :3].T + Mbi_[:3, 3]
                    for q_ in Q_[np.all((Q_ > pt_.lo + 0.06 - rch9_) & (Q_ < pt_.hi - 0.06 + rch9_), axis=1)]:
                        v_ = Vector(q_)
                        loc_q, nrm_q, _i, d_q = pt_.bvh.find_nearest(v_, rch9_)
                        if loc_q is None:
                            continue
                        nw_ = Vector(tuple(R3_ @ np.array(tuple(nrm_q)))).normalized()
                        if nw_.dot(nL_) < cv9_:
                            continue
                        sd_ = d_q if (v_ - loc_q).dot(nrm_q) >= 0.0 else -d_q
                        if sd_ < -0.0005 and not DB.inside(pt_.bvh, v_, 0.15):
                            sd_ = d_q
                        if sd_ < -GT.get("inside_max_m", 1.0) and not (GT.get("palm_inside_any") and pt_.name == f"{ls}Hand"):
                            sd_ = d_q
                        if sd_ < best_[0]:
                            best_ = (sd_, nw_, pt_.name)
                return best_

        def tgt(b):
            # (A12: the turned hand's target no deeper than seat_floor_m into his skin, plus seat_margin_m: the rigid parts read 1 to 2 mm
            # shallower than contact.py on the baked skins (A10: 25 frames past 3 mm where the target was -0.9 to -2.1); A13: eased in over
            # the turn's first seat_ramp_deg, so a small turn keeps the table's own contact (A12 moved her hand 16 to 24 mm off the table's at
            # 1679-1697 for turns of -5 to 6 degrees))
            if GT.get("seat", "ellipse") != "mesh" or c0m_ is None:
                return None
            if GT.get("seat_margin_m") is None:
                return c0m_
            if rel9_:
                # (E8: letting go, the turned hand as far from his as the table's own hand is, no nearer: E4's join cap pulled her onto his
                # hand as the table's left it, the seat failed (23 mm off), and the hands were 60 to 87 mm apart at 3548-3550)
                return c0m_
            a_ = max(c0m_, -GT.get("seat_floor_m", 0.001))
            if GT.get("seat_join_m") is not None:
                a_ = min(a_, GT["seat_join_m"])     # (E1: joined where she turns, where the table's own hand is apart too (XG 12 mm at 1699-1704))
            a_ = a_ + GT["seat_margin_m"]
            rp_ = math.radians(GT.get("seat_ramp_deg", 0.0))
            rw9_ = (min(1.0, abs(b) / rp_) if rp_ > 0.0 else 1.0)
            v9_ = c0m_ + (a_ - c0m_) * rw9_
            if GT.get("seat_secant") and GT.get("seat_bias_file"):
                # (E8: the target from the runs before's readings at this frame (calib6.py: the parts' reading and the skins', E4-E7), at a
                # turn within seat_bias_deg: the skins' reading against the parts', a line through them (its slope held to 0.5-3; one
                # reading, slope 1), and the parts' reading at which the skins read seat_ct_des_m; no more than seat_bias_max_m from the
                # target as it was. E7's single nearest reading had the other sign from the run before's at the same turn (1776: -1.0 at
                # E6's -3.9 mm target, +3.1 at E4's 0.4))
                sl9_ = (_gt_sbias(GT["seat_bias_file"]).get(f"{ln}:{k[1]}/{fn}:{k[3]}") or {}).get(str(fr)) or []
                pts9_ = [x9_ for x9_ in sl9_ if isinstance(x9_, list) and len(x9_) >= 4 and abs(math.degrees(b) - x9_[1]) <= GT.get("seat_bias_deg", 5.0)]
                if pts9_:
                    cd9_ = GT.get("seat_ct_des_m", -0.0008)
                    xs9_ = np.array([x9_[2] for x9_ in pts9_]); ys9_ = np.minimum(np.array([x9_[3] for x9_ in pts9_]), GT.get("seat_ct_cap_m", 0.01))
                    if len(pts9_) >= 2 and float(xs9_.max() - xs9_.min()) > 0.0003:
                        s9_, a9_ = np.polyfit(xs9_, ys9_, 1)
                        s9_ = max(0.5, min(3.0, float(s9_)))
                        a9_ = float(np.mean(ys9_ - s9_ * xs9_))
                        fm9_ = (cd9_ - a9_) / s9_
                    else:
                        j9_ = int(np.argmin([abs(math.degrees(b) - x9_[1]) for x9_ in pts9_]))
                        fm9_ = float(xs9_[j9_]) + (cd9_ - float(ys9_[j9_]))
                    mb9_ = GT.get("seat_bias_max_m", 0.006)
                    v9_ = v9_ + max(-mb9_, min(mb9_, fm9_ - v9_)) * rw9_
                return v9_
            if GT.get("seat_bias_file"):
                # (E5: the target less what the baked skins read beyond the rigid parts here, the run before (calib6.py): the parts read her
                # turned palm 0.3 to 0.9 mm off his where the skins had it 2.5 to 5 mm into his (171), and 0.6 mm off where they were 6 mm
                # apart (1778)); only where the turn is within seat_bias_deg of the one it was read at, no more than seat_bias_max_m)
                sb9_ = (_gt_sbias(GT["seat_bias_file"]).get(f"{ln}:{k[1]}/{fn}:{k[3]}") or {}).get(str(fr))
                if sb9_ is not None and len(sb9_) and isinstance(sb9_[0], list):
                    # (E6: several runs' readings, newest first: the first read at a turn within seat_bias_deg of this one)
                    sb9_ = min(sb9_, key=lambda x9_: abs(math.degrees(b) - x9_[1]))       # (E7: the reading at the nearest turn: E6 took E5's at
                                                                                            # 17.6 for 11.3 at 1771, the other sign from E4's there)
                if sb9_ is not None and abs(math.degrees(b) - sb9_[1]) <= GT.get("seat_bias_deg", 20.0):
                    mb9_ = GT.get("seat_bias_max_m", 0.006)
                    v9_ -= max(-mb9_, min(mb9_, sb9_[0])) * rw9_
            return v9_

        def turned(b, fine=False):
            # (A8: fine, the played hand, seated on the skins; the scan's trials on the ellipse, 30 times cheaper)
            SEAT[0] = 0.0
            SEATV[0] = Vector((0.0, 0.0, 0.0)); SEATV[1] = None; SEATV[2] = None
            if abs(b) < 1e-12:
                return Hb, look
            P9r_ = piv9_(b)
            if not fine and RO9_ and RO9_.get("scan_unrolled", False):
                # (stage 6 step 13, E27e: the scan's trials turn her hand about its middle, as E25n's did, so the plan picks E25n's turns; the
                # roll stays on the played hand only (fine) and at the seat blend. E27a's trials turned the rolled hand and picked other turns
                # on most frames: part 22. Off by default)
                P9r_ = C_
            X = Matrix.Translation(P9r_) @ Matrix.Rotation(b, 4, yv_) @ Matrix.Translation(-P9r_)
            H1 = X @ Hb
            if rel9_ and GT.get("seat", "ellipse") == "mesh" and (c0m_ is None or GT.get("rel_noseat")):
                # (E10: with rel_noseat, every letting-go frame turned only, her hand's middle where the table's is: E9's seat there failed at
                # the turn's edge-on frames (3547: 50 mm of steps toward faces of his that had turned away) and left her 27 to 84 mm off)
                if len(SEAT) > 1 and GT.get("rel_exact"):
                    SEAT[1] = 0.0       # (E9: and that no-seat counted as found, so the seat plan comes to it: E8's plan carried the frames
                                        # before's 10 to 17 mm moves through 3547-3552, weighing these as failed searches)
                return H1, (X @ look if look is not None else None)     # (E8: letting go, the table's own hand out of reach of his: turned only)
            dvs_ = dv_
            if GT.get("seat", "ellipse") == "mesh" and c0m_ is not None and fine and GT.get("seat_dir") == "nearest":
                fn9_ = fnear(H1)
                if fn9_[1] is not None:
                    dvs_ = fn9_[1]
                    SEATV[1] = fn9_[1].copy(); SEATV[2] = fn9_[2]
            if GT.get("seat", "ellipse") == "mesh" and c0m_ is not None and fine and GT.get("seat_dir") == "newton":
                # (E2: her turned hand brought onto the nearest surface of his open hand (fnear: his palm, finger roots, fingers' flats,
                # facing her) and pushed out of his skin anywhere it goes in (fmesh: the deepest point, along its face's normal): steps of at
                # most seat_step_m, newton_iter of them, until the nearest is at the target (within 0.3 mm) and nothing is deeper; no
                # further than seat_max_m in all. E1's search along the nearest face's normal found no root on 1699-1701 and ran to 40 mm)
                ct_ = tgt(b)
                tv_ = Vector((0.0, 0.0, 0.0))
                stp_ = GT.get("seat_step_m", 0.015)
                nf_ = None
                tl9_ = GT.get("seat_tol_m", 0.0003) if GT.get("newton_tol0", True) else 0.0003
                for _it in range(int(GT.get("newton_iter", 10))):
                    Ht_ = Matrix.Translation(tv_) @ H1
                    da_, na_ = fmesh(Ht_)
                    df_, nfa_, pf_ = fnear(Ht_)
                    if nfa_ is not None:
                        nf_ = (nfa_.copy(), pf_)
                    if _it == 0 and abs(da_ - ct_) <= tl9_:
                        break       # (E3: within seat_tol_m at the turned hand the table's own contact stands, as A19-A21's search had it)
                    if na_ is not None and da_ < ct_ - 0.0003:
                        mv_ = na_ * min(stp_, ct_ - da_)
                    elif nfa_ is not None and da_ > ct_ + 0.0003:
                        # (E3: pulled onto his nearest palm or finger surface only while her hand is apart from his anywhere: E2 pulled her
                        # onto his fingers' flats where she already touched his thumb, in the hand-off (1683-1697, sandwiched 12))
                        mv_ = -nfa_ * min(stp_, da_ - ct_)
                    else:
                        break
                    tv_ = tv_ + mv_
                    if tv_.length > smax_:
                        tv_ = tv_ * (smax_ / tv_.length)
                Ht_ = Matrix.Translation(tv_) @ H1
                da_ = fmesh(Ht_)[0]
                nrm_ = nf_[0] if nf_ is not None else dv_
                SEAT[0] = tv_.length * (1.0 if tv_.dot(nrm_) >= 0.0 else -1.0)
                SEAT[1] = round(1000.0 * (da_ - ct_), 2)
                SEATV[0] = tv_.copy(); SEATV[1] = nrm_.copy(); SEATV[2] = (nf_[1] if nf_ is not None else None)
                Y = Matrix.Translation(tv_) @ X
                return Y @ Hb, (Y @ look if look is not None else None)
            if GT.get("seat", "ellipse") == "mesh" and c0m_ is not None and fine:
                # (A10: a search along his palm's normal, not Newton steps (A9's steps went the wrong way where the nearest face switched
                # sides): her deepest point into his skin (or nearest) at seats from -20 to +40 mm, the nearest to the table's own taken,
                # then halved between it and the neighbour on the other side of the target, 5 times)
                sg_ = [x for x in (GT.get("seat_grid") or (-0.02, -0.01, -0.005, 0.0, 0.005, 0.01, 0.02, 0.03, 0.04)) if abs(x) <= smax_ + 1e-9]
                ct_ = tgt(b)
                rs_ = [fmesh(Matrix.Translation(dvs_ * x) @ H1)[0] - ct_ for x in sg_]
                # (A15: the root nearest the table's own seat (0): the bracket where the residual changes sign nearest 0, halved; with none,
                # the least residual less a tenth of the seat's size. A10-A14 took the least residual anywhere on the grid, and where the
                # skins' clearance isn't monotonic along his palm's normal the seat jumped between roots (-10 mm at a 0.3 degree turn, 1683))
                i_ = min(range(len(sg_)), key=lambda j_: abs(rs_[j_]) + 0.1 * abs(sg_[j_]))
                bs_ = (sg_[i_], rs_[i_])
                br_ = sorted([j_ for j_ in range(len(sg_) - 1) if rs_[j_] * rs_[j_ + 1] < 0.0], key=lambda j_: min(abs(sg_[j_]), abs(sg_[j_ + 1])))
                z0_ = sg_.index(0.0) if 0.0 in sg_ else None
                if z0_ is not None and abs(rs_[z0_]) <= GT.get("seat_tol_m", 0.0003):
                    # (A19: seat_tol_m: within it the table's own seat stands; A18's 1 degree turns found a root 5 mm toward him where the
                    # clearance is flat (her fingertip along his finger), and her palm went between his index and middle, 1690-1692)
                    bs_ = (0.0, rs_[z0_])
                    br_ = []        # (A20: and no halving after: A19's halving went on from the least-residual grid point and took the root at -5 mm)
                elif br_:
                    j_ = br_[0]
                    i_ = j_ if abs(sg_[j_]) <= abs(sg_[j_ + 1]) else j_ + 1
                    bs_ = (sg_[i_], rs_[i_])
                nb_ = [br_[0] + 1 if i_ == br_[0] else br_[0]] if br_ else []
                if nb_ and abs(bs_[1]) > 0.0003:
                    a_, ra_, c_, rc_ = sg_[i_], rs_[i_], sg_[nb_[0]], rs_[nb_[0]]
                    for _ in range(5):
                        m_ = 0.5 * (a_ + c_)
                        rm_ = fmesh(Matrix.Translation(dvs_ * m_) @ H1)[0] - ct_
                        if abs(rm_) < abs(bs_[1]):
                            bs_ = (m_, rm_)
                        if rm_ * ra_ < 0.0:
                            c_, rc_ = m_, rm_
                        else:
                            a_, ra_ = m_, rm_
                s_ = bs_[0]
                SEAT[0] = s_
                SEAT[1] = round(1000.0 * bs_[1], 2)
                SEATV[0] = dvs_ * s_
                Y = Matrix.Translation(dvs_ * s_) @ X
                return Y @ Hb, (Y @ look if look is not None else None)
            if GT.get("seat", "ellipse") == "project":
                # (stage 6, A6: her turned hand moved onto his as the table's own touches it: the nearest of her contact spheres to his
                # (dance_body.arm_spheres, less the forearms), moved along the line between them until their clearance is the table's own
                # hand's nearest clearance, again from the new nearest, up to 8 times, no further than seat_max_m in all)
                tv_ = Vector((0.0, 0.0, 0.0))
                Hn1_ = np.array(H1)
                for _ in range(8):
                    Q_ = (Hn1_ @ loc_.T).T[:, :3] + np.array(tuple(tv_))
                    Dm_ = np.linalg.norm(Q_[:, None, :] - PL_[None, :, :], axis=2) - rh_[:, None] - RL_[None, :]
                    i_, j_ = np.unravel_index(int(np.argmin(Dm_)), Dm_.shape)
                    c_ = float(Dm_[i_, j_])
                    if abs(c_ - c0_) < 0.0003:
                        break
                    u_ = Q_[i_] - PL_[j_]
                    u_ = u_ / max(np.linalg.norm(u_), 1e-9)
                    tv_ = tv_ + Vector(tuple(u_ * (c0_ - c_)))
                    if tv_.length > smax_:
                        tv_ = tv_ * (smax_ / tv_.length)
                SEAT[0] = tv_.length * (1.0 if tv_.dot(dv_) >= 0.0 else -1.0)
                Y = Matrix.Translation(tv_) @ X
                return Y @ Hb, (Y @ look if look is not None else None)
            if GT.get("seat", "ellipse") in ("ellipse", "mesh"):
                s_ = math.sqrt((ea_ * math.sin(b)) ** 2 + (et_ * math.cos(b)) ** 2) - et_
            else:
                s_ = 0.0
                for _ in range(5):
                    c_ = clear(Matrix.Translation(dv_ * s_) @ H1)
                    if abs(c_ - c0_) < 0.0003:
                        break
                    s_ = max(-smax_, min(smax_, s_ + (c0_ - c_)))
            SEAT[0] = s_
            Y = Matrix.Translation(dv_ * s_) @ X
            return Y @ Hb, (Y @ look if look is not None else None)
    else:
        def turned(b):
            if abs(b) < 1e-12:
                return Hb, look
            X = Matrix.Translation(P) @ Matrix.Rotation(b, 4, n) @ Matrix.Translation(-P)
            return X @ Hb, (X @ look if look is not None else None)

    key = (id(fl), "ht", fn, fs)
    kf_ = solve["kf"]
    cp_ = G["cp"].get(k)
    cp_ = cp_[1] if (cp_ is not None and 0.0 < t - cp_[0] <= 0.05) else None
    tol = GT.get("nat_tol", 0.5)

    BB_ = [DB.bn(f"{fs}{b_}") for b_ in ("Arm", "ForeArm", "Hand")]

    def trial(b):
        snap = _gt_snap(key)
        sa9_ = _gt_snap_all(Bf) if GT.get("snap_all") else None      # (stage 6 step 6: everything the trial can write, put back after it)
        bsnap_ = {b_: Bf.basis[b_].copy() for b_ in BB_}      # (her arm's bones as they were, put back after the trial)
        Hm, lk = turned(b)
        if os.environ.get("GT_BISECT") != "noab":
            _arm_back(Bf, fs, (Hm, Hm.translation.copy(), kf_[2], kf_[3], kf_[4], (0.0, 0.0, 0.0)), "limit", 0.0, solve["sw"],
                      twist_search=solve["ts"], lim_override=solve["lo"], avoid=solve["av"], sw_max_steps=solve["sws"], look=lk, joints_who=solve.get("jw"))
        if solve.get("tw") and os.environ.get("GT_BISECT") != "notw":
            _ht_twist(Bf, fs, solve["tw"])
        inj, nat, _m = _gt_read(Bf, fs, "her", cp_)
        _gt_restore(key, snap)
        if os.environ.get("GT_BISECT") != "nobody":
            for b_, m_ in bsnap_.items():
                Bf.basis[b_] = m_
            Bf._dirty(BB_[0])
        if sa9_ is not None:
            _gt_restore_all(Bf, sa9_)
        return len(inj), nat

    rk = G["raw"].setdefault(k, {})
    bl_ = rk.get(fr - 1)
    bref = bl_["b"] if bl_ is not None else ((G["plan"].get(k) or {}).get(fr, 0.0))
    if os.environ.get("GT_BISECT") == "notrial":
        ni0, na0 = 0, 0.0       # (stage 6 test only: no trial solves at all)
    else:
        ni0, na0 = trial(0.0)
    need = ni0 > 0 or na0 > tol
    best = (0.0, ni0, na0)
    nscan = 1
    cl9_ = None
    if need and not pin and not rpin9_:
        st_ = math.radians(GT.get("step_deg", 15.0))
        J = int(GT.get("span_deg", 180.0) // GT.get("step_deg", 15.0))
        wn, wz = GT.get("w_near", 0.3), GT.get("w_zero", 0.1)

        def sc(b, ni, na):
            return 100.0 * ni + na / 30.0 + wn * abs(b - bref) / (0.5 * math.pi) + wz * abs(math.atan2(math.sin(b), math.cos(b))) / (0.5 * math.pi)
        cands = [(0.0, ni0, na0)]
        for j in range(-J, J + 1):
            b = bref + st_ * j
            if abs(math.atan2(math.sin(b), math.cos(b))) < 1e-6:
                continue
            cands.append((b,) + trial(b))
        nscan += len(cands) - 1
        bb = min(cands, key=lambda c: sc(*c))
        for b in (bb[0] - 0.5 * st_, bb[0] + 0.5 * st_):
            c = (b,) + trial(b)
            nscan += 1
            cands.append(c)
            if sc(*c) < sc(*bb):
                bb = c
        best = bb
        cl9_ = [(round(c_[0], 4), c_[1], round(c_[2], 1)) for c_ in cands]
    if os.environ.get("GTDBG") and getattr(fl, "_mesh_hold", False) and os.environ["GTDBG"].split(":")[0] == f"{ln}/{fn}" and str(fr) in os.environ["GTDBG"].split(":")[1].split(","):
        # (stage 6 diagnostic, not played: her arm's reading at every turn about each of three axes through the pivot: her palm's normal (n),
        # her hand's length (y, wrist to her middle finger's root) and the world's up (z))
        yax_ = (Hb.to_3x3().normalized() @ Vector((0.0, 1.0, 0.0))).normalized()
        for anm_, ax_ in (("n", n), ("y", yax_), ("z", Vector((0.0, 0.0, 1.0)))):
            out_ = []
            for j_ in range(-12, 12):
                b_ = math.radians(15.0 * j_)
                X_ = Matrix.Translation(P) @ Matrix.Rotation(b_, 4, ax_) @ Matrix.Translation(-P)
                snap_ = _gt_snap(key)
                Hm_ = X_ @ Hb
                _arm_back(Bf, fs, (Hm_, Hm_.translation.copy(), kf_[2], kf_[3], kf_[4], (0.0, 0.0, 0.0)), "limit", 0.0, solve["sw"], twist_search=solve["ts"],
                          lim_override=solve["lo"], avoid=solve["av"], sw_max_steps=solve["sws"], look=(X_ @ look if look is not None else None), joints_who=solve.get("jw"))
                if solve.get("tw"):
                    _ht_twist(Bf, fs, solve["tw"])
                inj_, nat_, m_ = _gt_read(Bf, fs, "her", cp_)
                _gt_restore(key, snap_)
                out_.append(f"{15 * j_}:{len(inj_)}/{nat_:.0f}/p{m_['pronation']:.0f}/a{m_['shoulder_axial']:.0f}/e{m_['shoulder_elevation']:.0f}")
            print(f"GTDBG {fr} axis {anm_} ts {solve['ts'][2] if solve['ts'] and len(solve['ts']) > 2 else solve['ts']} " + " ".join(out_), flush=True)
    rk[fr] = {"b": best[0], "need": bool(need), "pin": bool(pin), "ni": best[1], "na": round(best[2], 1), "ni0": ni0, "na0": round(na0, 1),
              "c": (cl9_ if (need and not pin and not rpin9_) else None), "rpin": rpin9_}
    pl_ = G["plan"].get(k)
    lp_ = G["play"].get(k)
    if pin:
        b = 0.0 if (lp_ is None or not (0.0 < t - lp_[0] <= 0.05)) else 2.0 * math.pi * round(lp_[1] / (2.0 * math.pi))
    elif pl_ is not None and fr in pl_:
        b = pl_[fr]
    else:
        b0 = lp_[1] if (lp_ is not None and 0.0 < t - lp_[0] <= 0.05) else 0.0
        tg = b0 + math.atan2(math.sin(best[0] - b0), math.cos(best[0] - b0))
        mx = math.radians(GT.get("dps", 360.0)) * (t - lp_[0] if (lp_ is not None and 0.0 < t - lp_[0] <= 0.05) else 1.0 / fl.fps)
        b = b0 + max(-mx, min(mx, tg - b0))
    G["play"][k] = (t, b)
    if len(SEAT) > 1:
        SEAT[1] = None
    if GT.get("b_dead_deg"):
        # (A13: a soft dead band: a turn under b_dead_deg played as b (|b| / b_dead_deg)^2, so the plan's few degrees either way of the table's
        # own hand (A12: -5 to 6 at 1679-1697, in the hand-off where her fingers are between his) leave the table's hand as it is)
        bd_ = math.radians(GT["b_dead_deg"])
        b = b * min(1.0, abs(b) / bd_) ** 2
        if GT.get("dead_rate"):
            # (E6: the turn as played no faster than dps after the dead band too: through zero the band took 1.1 degrees to 0.1 and the next
            # frame stepped 13 (E4, 3445-3446, 390 deg/s))
            lpd9_ = G.setdefault("playd", {}).get(k)
            if lpd9_ is not None and 0.0 < t - lpd9_[0] <= 0.05:
                mxd9_ = math.radians(GT.get("dps", 360.0)) * (t - lpd9_[0])
                b = lpd9_[1] + max(-mxd9_, min(mxd9_, b - lpd9_[1]))
            G["playd"][k] = (t, b)
    tfm9_ = None
    if AX == "y" and (GT.get("roll") or {}).get("turn_from", False):
        # (stage 6 step 13, E27f: the turn played is another run's, frame by frame (TURN_FROM: its table_hold.json, gt b to 0.1 degree):
        # E25n's, so the roll plays on E25n's turns. E27e's trials on the unrolled hand (scan_unrolled) still left 87 of r's 115 turned
        # frames off E25n's: the plan reads her arm as played (inj_played, the carried pronation, the swivel's state) and his hand reads hers.
        # A pair-frame the file hasn't keeps this run's own turn and is marked turn_from_miss. Off by default)
        tf9_ = G.get("turn_from")
        if tf9_ is None:
            if not os.environ.get("TURN_FROM"):
                raise RuntimeError("roll.turn_from is on but TURN_FROM is not set")
            tf9_ = G["turn_from"] = json.load(open(os.environ["TURN_FROM"]))
        g9tf_ = (((tf9_.get(f"{ln}:{ls}/{fn}:{fs}") or {}).get(str(fr)) or {}).get("gt") or {})
        if g9tf_.get("b") is not None:
            b = math.radians(float(g9tf_["b"]))
        else:
            tfm9_ = True
    Hm, lk = turned(b, True) if AX == "y" else turned(b)
    sraw_ = SEAT[0]
    if AX == "y" and GT.get("seat_plan"):
        # (A11: the seat as played, smoothed across the pass before's (_gt_plan, seat_plan's lam and rate_m): A10's seat, found frame by
        # frame on the skins, stepped 10 to 15 mm between frames and back, her wrist kinked 26 to 29 times at 171)
        SV9_ = GT.get("seat_dir") in ("nearest", "newton")
        if SV9_:
            # (E1: the seat planned as a move, smoothed component by component, the depth read along each frame's own surface normal)
            G.setdefault("sraw", {}).setdefault(k, {})[fr] = (sraw_, abs(SEAT[1]) / 1000.0 if (len(SEAT) > 1 and SEAT[1] is not None) else 1.0,
                                                              tuple(SEATV[0]), tuple(SEATV[1] if SEATV[1] is not None else dv_))
        else:
            G.setdefault("sraw", {}).setdefault(k, {})[fr] = (sraw_, abs(SEAT[1]) / 1000.0 if (len(SEAT) > 1 and SEAT[1] is not None) else 1.0)
        sp_ = (G.get("splan") or {}).get(k, {}).get(fr)
        if sp_ is not None:
            if SV9_ and isinstance(sp_, tuple):
                Y_ = Matrix.Translation(Vector(sp_) - SEATV[0])
                sp_ = Vector(sp_).length * (1.0 if Vector(sp_).dot(SEATV[1] if SEATV[1] is not None else dv_) >= 0.0 else -1.0)
            else:
                Y_ = Matrix.Translation(dv_ * (sp_ - sraw_))
            Hm, lk = Y_ @ Hm, (Y_ @ lk if lk is not None else None)
            SEAT[0] = sp_
            SF9_ = GT.get("seat_fix")
            CVR9o_ = CVR9t_
            if SF9_ and GT.get("seat") == "mesh" and c0m_ is not None and abs(b) >= math.radians(SF9_.get("min_deg", 4.0)) and not (rel9_ and GT.get("rel_noseat")):
                # (E3: the planned seat checked on the skins as played: pushed out where her hand is deeper than the target by more than
                # push_m, pulled in (onto his nearest palm or finger surface) where it is apart by more than pull_m, steps of at most step_m,
                # iters of them. E2's smoothed seat left her 6 mm into his thumb at 1783 and 7 mm apart at 1702)
                ct9_ = tgt(b)
                CV9_ = GT.get("crevice")
                CVR9_ = CVR9o_
                fm9c_ = fmesh
                if CV9_ and CV9_.get("on", True):
                    # (stage 6 step 10, E26: her turned hand kept out of the crevices between his fingers: the gap between two of his
                    # neighbouring fingers (index-middle, middle-ring, ring-pinky; each phalanx) read as a slab as thick as the fingers
                    # (r_m, a finger's half thickness by phalanx, times r_scale), between the two fingers' axes (v from v[0] to v[1] of the
                    # way across) and along them; a point of her hand's skin inside the slab is that far inside, pushed out along the slab's
                    # normal toward her hand's middle. The seat's check reads the deeper of his skin and the slabs, each against its own
                    # target: the slabs' is no deeper than the table's own hand there (zero where it is clear of them). E25n's small turns
                    # (5 to 30 degrees) tilted her hand's edge into the gap between his index and middle fingers: his index on the back of
                    # her hand, his middle finger on her palm, sandwiched (part 20, 7 development pairs: 267 of 274 new sandwiched frames
                    # between two of his fingers, 235 at 5-30 degrees; the count first written here, 245 of 286 and 246, was a slip))
                    Hb9v_ = Hb.inverted() @ C_
                    rd9v_ = [x_ * CV9_.get("r_scale", 1.0) for x_ in CV9_.get("r_m", [0.0095, 0.0085, 0.0075])]
                    vb9v_ = CV9_.get("v", [0.1, 0.9])
                    wb9v_ = []
                    for fa9v_, fb9v_ in (("Index", "Middle"), ("Middle", "Ring"), ("Ring", "Pinky")):
                        for j9v_ in (1, 2, 3):
                            def ends9v_(f9v_):
                                return (np.array(tuple(B.head(f"{ls}Hand{f9v_}{j9v_}"))),
                                        np.array(tuple(B.head(f"{ls}Hand{f9v_}{j9v_ + 1}") if j9v_ < 3 else B.tail(f"{ls}Hand{f9v_}3"))))
                            wb9v_.append(ends9v_(fa9v_) + ends9v_(fb9v_) + (rd9v_[j9v_ - 1],))

                    def crev(H):
                        Hn_ = np.array(H)
                        W_ = Lh_ @ Hn_[:3, :3].T + Hn_[:3, 3]
                        cw_ = np.array(tuple(H @ Hb9v_))
                        best_ = (0.0, None)
                        for a0_, a1_, b0_, b1_, r_ in wb9v_:
                            ax_ = (a1_ - a0_) + (b1_ - b0_)
                            la_ = np.linalg.norm(ax_)
                            if la_ < 1e-6:
                                continue
                            ax_ = ax_ / la_
                            m0_ = (a0_ + b0_) * 0.5
                            ln_ = 0.5 * (np.linalg.norm(a1_ - a0_) + np.linalg.norm(b1_ - b0_))
                            u_ = ((W_ - m0_) @ ax_) / max(ln_, 1e-6)
                            uc_ = np.clip(u_, 0.0, 1.0)[:, None]
                            pa_ = a0_[None] + uc_ * (a1_ - a0_)[None]
                            dd_ = (b0_[None] + uc_ * (b1_ - b0_)[None]) - pa_
                            v_ = np.einsum("ij,ij->i", W_ - pa_, dd_) / np.maximum(np.einsum("ij,ij->i", dd_, dd_), 1e-12)
                            n_ = np.cross(np.broadcast_to(ax_, dd_.shape), dd_)
                            n_ = n_ / np.maximum(np.linalg.norm(n_, axis=1, keepdims=True), 1e-12)
                            q_ = pa_ + v_[:, None] * dd_
                            h_ = np.einsum("ij,ij->i", W_ - q_, n_)
                            sg_ = np.sign(np.einsum("ij,ij->i", cw_[None] - q_, n_))
                            sg_[sg_ == 0.0] = 1.0
                            hs_ = h_ * sg_
                            ok_ = (u_ >= 0.0) & (u_ <= 1.0) & (v_ >= vb9v_[0]) & (v_ <= vb9v_[1]) & (hs_ < r_) & (hs_ > -r_)
                            if not ok_.any():
                                continue
                            pn_ = hs_[ok_] - r_
                            i_ = int(np.argmin(pn_))
                            if pn_[i_] < best_[0]:
                                best_ = (float(pn_[i_]), Vector(tuple(n_[ok_][i_] * sg_[ok_][i_])).normalized())
                        return best_
                    crt9v_ = min(0.0, crev(Hb)[0]) - CV9_.get("tol_m", 0.0005)

                    def fm9c_(H):
                        d_, nn_ = fmesh(H)
                        pc_, nc_ = crev(H)
                        if CV9_.get("prefer") and nc_ is not None and pc_ < crt9v_ - CV9_.get("engage_m", 0.001):
                            # (E26c: in a gap between his fingers deeper than the table's hand by over engage_m, the push goes out of the gap
                            # (the slab's normal), by the deeper of the two: E26a's seat fix pushed off one finger into the next, ending 4 to 5 mm
                            # deep (seat_res_mm, t126 2502-2548) with the crevice never the deeper read)
                            return min(d_, (pc_ - crt9v_) + ct9_), nc_
                        if nc_ is not None and (pc_ - crt9v_) + ct9_ < d_:
                            return (pc_ - crt9v_) + ct9_, nc_
                        return d_, nn_
                fx9_ = Vector((0.0, 0.0, 0.0))
                pn9_ = []       # (E5: the pushes' normals: a pull goes square to them, not back into what it was pushed out of (E4 at 1772: pushed
                                # off his index's tip, pulled back onto it, 16.7 mm of moves, 4 mm in at the end))
                for _it in range(int(SF9_.get("iters", 4))):
                    Hf_ = Matrix.Translation(fx9_) @ Hm
                    da9_, na9_ = fm9c_(Hf_)
                    if na9_ is not None and da9_ < ct9_ - SF9_.get("push_m", 0.001):
                        fx9_ = fx9_ + na9_ * min(SF9_.get("step_m", 0.01), ct9_ - SF9_.get("push_m", 0.001) - da9_ + 0.0002)
                        if SF9_.get("pull_square"):
                            pn9_.append(na9_.copy())
                    elif da9_ > ct9_ + SF9_.get("pull_m", 0.002):
                        df9_, nf9_, _p9 = fnear(Hf_)
                        if nf9_ is None:
                            break
                        dr9_ = -nf9_
                        for q9_ in pn9_:
                            if dr9_.dot(q9_) < 0.0:
                                dr9_ = dr9_ - q9_ * dr9_.dot(q9_)
                        if dr9_.length < 0.3:
                            break
                        fx9_ = fx9_ + dr9_.normalized() * min(SF9_.get("step_m", 0.01), da9_ - ct9_ - SF9_.get("pull_m", 0.002) + 0.0002)
                    else:
                        break
                for _it in range(int(SF9_.get("push_final", 0))):
                    # (E7: then pushes alone, so the seat never ends on a pull back in: E6 at 1772, 3.6 mm deeper than the target after 15 mm
                    # of moves)
                    Hf_ = Matrix.Translation(fx9_) @ Hm
                    da9_, na9_ = fm9c_(Hf_)
                    if na9_ is not None and da9_ < ct9_ - SF9_.get("push_m", 0.001):
                        fx9_ = fx9_ + na9_ * min(SF9_.get("step_m", 0.01), ct9_ - SF9_.get("push_m", 0.001) - da9_ + 0.0002)
                    else:
                        break
                if CV9_ and CV9_.get("on", True) and CV9_.get("record"):
                    CVR9_[:] = [round(1000.0 * crev(Matrix.Translation(fx9_) @ Hm)[0], 2), round(1000.0 * crt9v_, 2), round(1000.0 * crev(Hm)[0], 2)]
                mx9f_ = SF9_.get("max_m")
                if rel9_ and SF9_.get("max_m_rel") is not None:
                    mx9f_ = SF9_["max_m_rel"]       # (stage 6 step 4: a wider cap held, letting go, to E9's)
                if mx9f_ and fx9_.length > mx9f_:
                    fx9_ = fx9_ * (mx9f_ / fx9_.length)     # (E9: the check moves her hand no more than max_m: E8 moved it 49 mm at 3547)
                if fx9_.length > 1e-6:
                    Yf_ = Matrix.Translation(fx9_)
                    Hm, lk = Yf_ @ Hm, (Yf_ @ lk if lk is not None else None)
                SEATV.append(round(1000.0 * fx9_.length, 1))
            if GT.get("seat") == "mesh" and c0m_ is not None and len(SEAT) > 1:
                SEAT[1] = round(1000.0 * (fmesh(Hm)[0] - tgt(b)), 2)
    wb9_ = None
    if AX == "y" and GT.get("seat_blend_deg"):
        # (stage 6 step 4: the seat blended in by the turn's size: under lo degrees the table's own seat exactly (her hand where the table puts
        # it, turned only), full by hi; E9's seat moved her hand 2 to 6 mm at turns of 0 to 1.4 degrees (171's hand-in, 3413-3423), where
        # lead0 was sandwiched at 3417-3419 and XG has nothing)
        lo9b_, hi9b_ = GT["seat_blend_deg"]
        wb9_ = DS.smoother(min(1.0, max(0.0, (abs(math.degrees(b)) - lo9b_) / max(1e-6, hi9b_ - lo9b_))))
        if wb9_ < 1.0 - 1e-9:
            P9b_ = piv9_(b)
            Xb9_ = Matrix.Translation(P9b_) @ Matrix.Rotation(b, 4, yv_) @ Matrix.Translation(-P9b_)
            Yb9_ = Matrix.Translation(((Xb9_ @ Hb).translation - Hm.translation) * (1.0 - wb9_))
            Hm, lk = Yb9_ @ Hm, (Yb9_ @ lk if lk is not None else None)
            if GT.get("seat") == "mesh" and c0m_ is not None and len(SEAT) > 1:
                SEAT[1] = round(1000.0 * (fmesh(Hm)[0] - tgt(b)), 2)
    if CVR9t_:
        CVR9t_.append(SEATV[3] if len(SEATV) > 3 else None)
    rec = {"crev_mm": (list(CVR9t_) if CVR9t_ else None), "axis": AX, "seat_blend": (round(wb9_, 3) if wb9_ is not None else None), "seat_part": SEATV[2], "seat_fix_mm": (SEATV[3] if len(SEATV) > 3 else None), "seat_dev_deg": (round(math.degrees(SEATV[1].angle(dv_)), 1) if (AX == "y" and SEATV[1] is not None) else None),
           "seat_mm": round(1000 * SEAT[0], 1), "seat_raw_mm": round(1000 * sraw_, 1), "seat_res_mm": (SEAT[1] if len(SEAT) > 1 else None),
           "seat_c0_mm": (round(1000.0 * c0m_, 2) if (AX == "y" and GT.get("seat") == "mesh" and c0m_ is not None) else None),
           "seat_tgt_mm": (round(1000.0 * tgt(b), 2) if (AX == "y" and GT.get("seat") == "mesh" and c0m_ is not None) else None), "b": round(math.degrees(b), 1), "best": round(math.degrees(best[0]), 1), "need": bool(need), "pin": bool(pin), "ni0": ni0, "na0": round(na0, 1),
           "ni_best": best[1], "na_best": round(best[2], 1), "scan": nscan, "pivot_gap_mm": round(1000 * dmin, 1),
           "pass": G.get("npass", 0), "P": [round(v, 4) for v in P], "n": [round(v, 4) for v in n]}
    if co9v_ is not None:
        rec["cup_open"] = round(co9v_, 3)
    if fc9v_ is not None:
        rec["fingers_together"] = fc9v_       # (E27b: the step's weight, then index, ring and pinky's closing, degrees)
    if AX == "y" and (GT.get("roll") or {}).get("on", False):
        rec["roll_mm"] = round(1000.0 * (piv9_(b) - C_).length, 1)      # (E27a: the pivot's distance from her hand's middle line)
        if (GT.get("roll_cut") or {}).get("on", False):
            rec["roll_cut"] = round(rcut9_(), 3)       # (E28: the roll's weight left by roll_cut, 1 where it isn't cut)
    if tfm9_:
        rec["turn_from_miss"] = True
    return Hm, lk, rec


def _w14_quat64(R):
    """a 3x3 rotation's quaternion (w, x, y, z), double precision (roll14c.py's _quat64)"""
    R = np.asarray(R, float); t = np.trace(R)
    if t > 0:
        s_ = math.sqrt(t + 1.0) * 2; return (0.25 * s_, (R[2, 1] - R[1, 2]) / s_, (R[0, 2] - R[2, 0]) / s_, (R[1, 0] - R[0, 1]) / s_)
    i = int(np.argmax([R[0, 0], R[1, 1], R[2, 2]]))
    if i == 0:
        s_ = math.sqrt(1.0 + R[0, 0] - R[1, 1] - R[2, 2]) * 2; return ((R[2, 1] - R[1, 2]) / s_, 0.25 * s_, (R[0, 1] + R[1, 0]) / s_, (R[0, 2] + R[2, 0]) / s_)
    if i == 1:
        s_ = math.sqrt(1.0 + R[1, 1] - R[0, 0] - R[2, 2]) * 2; return ((R[0, 2] - R[2, 0]) / s_, (R[0, 1] + R[1, 0]) / s_, 0.25 * s_, (R[1, 2] + R[2, 1]) / s_)
    s_ = math.sqrt(1.0 + R[2, 2] - R[0, 0] - R[1, 1]) * 2; return ((R[1, 0] - R[0, 1]) / s_, (R[0, 2] + R[2, 0]) / s_, (R[1, 2] + R[2, 1]) / s_, 0.25 * s_)


def _w14_Ry(a):
    c, s_ = math.cos(a), math.sin(a)
    return np.array([[c, 0, s_], [0, 1, 0], [-s_, 0, c]], float)


def _w14_tw64(m):
    w_, x_, y_, z_ = _w14_quat64(m)
    a_ = 2.0 * math.degrees(math.atan2(y_, w_))
    return (a_ + 180.0) % 360.0 - 180.0


def _w14_twist(M):
    q = M.to_3x3().to_quaternion()
    a = 2.0 * math.degrees(math.atan2(q.y, q.w))
    return (a + 180.0) % 360.0 - 180.0


def _w14c_frame(fl):
    """stage 6 step 15, E29 (decisions 229-230): roll14c.py's fix (W14c) built into the solve. Every arm of every dancer whose hand bone is
    twisted about its length by more than L degrees against the forearm (the basis's twist about Y: 2 atan2(qy, qw)) gives the excess to the
    forearm: the forearm's basis turned about its own long axis (head and tail fixed: the elbow and wrist stay), the theta refined to 0.001
    degree in double precision, the basis rounded to single precision, and the hand's armature-space matrix put back by Body.set_M, so the
    hand and fingers stay put; no keypoint moves. Called at each frame's end in the last pass, before the frame is recorded."""
    W = (GRIP or {}).get("w14c") or {}
    L = float(W.get("L", 60.0))
    n_ = fl.__dict__.setdefault("_w14c_n", [0, 0.0])
    for nm_, d_ in fl.dancers.items():
        B = d_.body
        for side in ("Left", "Right"):
            fa, h = DB.bn(f"{side}ForeArm"), DB.bn(f"{side}Hand")
            if fa not in B.basis or h not in B.basis:
                continue
            th = _w14_twist(B.basis[h])
            if abs(th) <= L:
                continue
            Hk = B.M(h).copy()
            target = math.copysign(L, th)
            offs = np.array(B.rinv[fa], float) @ np.array(B.rest[h], float)
            Ro = offs[:3, :3]
            bf0 = np.array(B.basis[fa], float)
            bh0 = np.array(B.basis[h], float)
            tot = 0.0
            for _ in range(6):
                bh_ = np.linalg.inv(Ro) @ _w14_Ry(-math.radians(tot)) @ Ro @ bh0[:3, :3]
                dt = _w14_tw64(bh_) - target
                if abs(dt) < 0.001:
                    break
                tot += dt
            bf = bf0.copy()
            bf[:3, :3] = bf0[:3, :3] @ _w14_Ry(math.radians(tot))
            B.basis[fa] = Matrix(np.asarray(bf, np.float32).astype(float).tolist())
            B._dirty(fa)
            B.set_M(h, Hk)
            n_[0] += 1
            n_[1] = max(n_[1], abs(th - target))


def _gt_after(fl, k, t, B, ls, Bf, fs, rec):
    """stage 6: her arm and his as played, read by the joint check; her forearm's turn carried for a straight elbow next frame"""
    G = fl._gt
    cp_ = G["cp"].get(k)
    cp_ = cp_[1] if (cp_ is not None and 0.0 < t - cp_[0] <= 0.05) else None
    inj, nat, m_ = _gt_read(Bf, fs, "her", cp_)
    if not m_.get("straight"):
        G["cp"][k] = (t, m_["pronation"])
    elif cp_ is not None:
        G["cp"][k] = (t, cp_)
    hi_, hn_, _hm = _gt_read(B, ls, "him")
    rr9_ = (G.get("raw") or {}).get(k, {}).get(int(round(t * fl.fps)))
    if rr9_ is not None:
        rr9_["inj_played"] = len(inj)       # (stage 6 step 4: her arm as played past the injury line, for need_memory's mem_drop_harm)
    rec.update({"her_inj": inj, "her_nat": round(nat, 1), "her_pron": m_.get("pronation"), "his_inj": hi_, "his_nat": round(hn_, 1)})


def _arm_back(B, side, keep, swivel_scan=True, turn_deg=0.0, sw_state=None, turn_at_wrist=False, sw_w=1.0, twist_search=None, lim_override=None,
              avoid=None, sw_max_steps=15, look=None, joints_who=None):
    """His arm brought back to the hand it had: the elbow on the circle the moved shoulder and the kept wrist allow (with
    swivel_scan, turned to where the wrist bends least against its limits, measured as the rig's; without, the circle's
    point nearest where the dance had the elbow), each bone turned from its world orientation before the lean by the least
    rotation onto its new line, and the hand's own world matrix restored. With turn_deg (round 34, question 137), where
    the wrist still bends past the rig's limits and past what the dance had, the hand turns up to turn_deg about the
    palm's middle (the palm's contact kept) toward the forearm, and the arm is solved to it again. Returns how far the
    wrist is left from where it was (m)."""
    Hm, W, E0, MA, MF = keep[:5]
    wr0 = keep[5] if len(keep) > 5 else None
    lim = lim_override or DB.WRIST      # (stage 3i: a tuck's palms solve her arm against the palms' wider limits)

    HSC_ = [look]       # (stage 3j: the swing scan weighs the wrist against this hand turn (a look ahead), the hand placed as Hm in the end)

    def solve_to(Hm, W):
        S = B.head(f"{side}Arm")
        Lu = (B.tail(f"{side}Arm") - S).length
        Lf = (B.tail(f"{side}ForeArm") - B.head(f"{side}ForeArm")).length
        d = W - S
        dist = min(d.length, (Lu + Lf) * 0.9999)
        dr = d.normalized()
        a = (Lu * Lu - Lf * Lf + dist * dist) / (2.0 * dist)
        h = math.sqrt(max(Lu * Lu - a * a, 0.0))
        e1 = (E0 - S) - dr * (E0 - S).dot(dr)
        if e1.length < 1e-6:
            e1 = Vector((0.0, 0.0, -1.0)) - dr * (-dr.z)
        e1.normalize()
        e2 = dr.cross(e1)

        def place(th):
            E1 = S + dr * a + (e1 * math.cos(th) + e2 * math.sin(th)) * h
            for bone, M0, d_ in ((f"{side}Arm", MA, E1 - S), (f"{side}ForeArm", MF, None)):
                if d_ is None:
                    d_ = (S + dr * dist) - B.head(bone)
                q = M0.col[1].xyz.normalized().rotation_difference(d_.normalized())
                m = (q.to_matrix() @ M0.to_3x3()).to_4x4()
                m.translation = B.head(bone)
                B.set_M(bone, m)
            M_ = (HSC_[0] if HSC_[0] is not None else Hm).copy()
            M_.translation = B.tail(f"{side}ForeArm")
            B.set_M(f"{side}Hand", M_)
            f, dv, _r = B.wrist_angles(side)
            cw_ = max(f / lim["flex"], -f / lim["ext"], dv / lim["rad"], -dv / lim["uln"])
            if joints_who:
                # (stage 3v, decisions 198: the joint check's cost, so the elbow's swing picks a pose the joints allow)
                cw_ += _joint_cost(B, side, joints_who[0], joints_who[1], S, E1, S + dr * dist)
            if avoid:
                # (stage 3i: her arm kept off bodies by the rig's capsules (dance_body.capsules): her upper arm, and her forearm short of
                # the wrist, against avoid's (from, to, radius) segments; 1 cm through costs as much as the wrist at its limit)
                W1_ = S + dr * dist
                pen_ = 0.0
                AO_ = _AVOID_OPT.get(id(avoid), {})
                pad_ = AO_.get("arm_pad", 0.0)
                for (a1_, b1_, r1_) in ((S + (E1 - S) * 0.15, E1, 0.045 + pad_), (E1, E1 + (W1_ - E1) * AO_.get("fa_frac", 0.7), 0.035 + pad_)):
                    for (a2_, b2_, r2_) in avoid:
                        pen_ += max(0.0, r1_ + r2_ - _seg_dist(a1_, b1_, a2_, b2_))
                cw_ += AO_.get("weight", 100.0) * pen_
                _AVOID_PEN[0] = pen_
            return cw_

        if not swivel_scan:
            # (the circle's point nearest where the dance had the elbow)
            place(0.0)
        elif swivel_scan == "limit":
            # (round 37, the grip: the dance's own elbow unless the wrist would bend past its limits there; then the
            # nearest swivel, either way in 5-degree steps up to 75, that brings it within them, else the least past;
            # with sw_state (key, t, deg/s), nearest to the last frame's swivel and no faster than deg/s from it, so the
            # elbow doesn't hop between frames)
            th0_ = 0.0
            pv_ = None
            if sw_state is not None:
                st5_ = _SWIVEL_PREV.get(sw_state[0])
                if st5_ is not None and abs(st5_[0] - sw_state[1]) < 1e-6:
                    pv_ = st5_[2]  # (solved again this frame: from the same last frame)
                elif st5_ is not None and 0.0 < sw_state[1] - st5_[0] <= 0.05:
                    pv_ = (st5_[0], st5_[1])
                if pv_ is not None:
                    th0_ = pv_[1]
            best = None
            if sw_state is not None and len(sw_state) > 3 and sw_state[3]:
                best = (0.0, 0.0)   # (a hand let go: back to the dance's own elbow)
            elif sw_state is not None and SWIVEL_TO_DANCE:
                # (round 38: the within-limits swivel nearest the dance's own elbow, whatever the last frame's; the move
                # to it at the rate below. Nearest the last frame's, it never came back while held and snapped back at
                # the hand-off)
                for k in sorted(range(-15, 16), key=abs):
                    c = place(math.radians(5.0 * k))
                    if c <= 1.0:
                        best = (c, math.radians(5.0 * k))
                        break
                    if best is None or c < best[0] - 1e-9:
                        best = (c, math.radians(5.0 * k))
            else:
                th0n_ = math.atan2(math.sin(th0_), math.cos(th0_))     # (stage 3s: the last frame's swivel as an angle within a half turn, for the nearest step)
                for k in sorted(range(-sw_max_steps, sw_max_steps + 1), key=lambda k_: (abs(math.radians(5.0 * k_) - th0n_), abs(k_))):
                    c = place(math.radians(5.0 * k))
                    if c <= 1.0:
                        best = (c, math.radians(5.0 * k))
                        break
                    if best is None or c < best[0] - 1e-9:
                        best = (c, math.radians(5.0 * k))
            et9_ = _ELBOW_TGT.get(sw_state[0]) if sw_state is not None else None
            if et9_ is not None and abs(et9_[0] - sw_state[1]) < 1e-6 and not (len(sw_state) > 3 and sw_state[3]):
                # (stage 3q: her elbow steered toward a given path (the hold agent's, per frame in his hand bone's frame): the swivel on the
                # elbow's circle nearest the target point, blended with the scan's best by the path's weight; the rate limits below still hold)
                pe9_ = et9_[1] - (S + dr * a)
                th9t_ = math.atan2(pe9_.dot(e2), pe9_.dot(e1))
                th9b_ = best[1] + math.atan2(math.sin(th9t_ - best[1]), math.cos(th9t_ - best[1])) * et9_[2]
                if pv_ is not None:
                    # (stage 3s: the same point on the circle the near way from the last frame's swivel: past 180 degrees the target read
                    # -201 against a played 102 and the rate limit swung her elbow the long way round, 50 degrees a frame (S3.2's 1254 to 1273))
                    th9b_ = pv_[1] + math.atan2(math.sin(th9b_ - pv_[1]), math.cos(th9b_ - pv_[1]))
                cp9y_ = place(th9b_)
                if joints_who and joints_who[1].get("path_yield") is not None and cp9y_ > best[0] + joints_who[1]["path_yield"]:
                    # (stage 6, B: her elbow's path yields to the joint check's swing where the path's would cost more by path_yield (an injury
                    # reason costs its weight, 30 degrees of natural excess 1))
                    place(best[1])
                else:
                    best = (cp9y_, th9b_)
            th_ = best[1]
            if pv_ is not None:
                # (stage 3s: every swivel the near way round from the last frame's: the swivel had wound to 733 degrees through the tuck and
                # its exit, and the return to 0 unwound two turns at the return rate (S3.2's 1356 on); the scan's steps (within 75 degrees of
                # the dance's own) also read against a wound 343 and swung the long way, 4 degrees a frame through the next move)
                th_ = pv_[1] + math.atan2(math.sin(th_ - pv_[1]), math.cos(th_ - pv_[1]))
            se9_ = _SWIVEL_EASE.get(sw_state[0]) if sw_state is not None else None
            if se9_ is not None and abs(se9_[0] - sw_state[1]) < 1e-6 and se9_[2] is not None:
                # (stage 3s: after the arm solve ends her elbow eases from where the solve left it to the dance's own (the scan's best, the
                # near way) over a few frames, smoother in and out: at the return rate the step was 4.0 and 4.6 cm a frame at 1355-1356)
                ts9e_ = se9_[2] + math.atan2(math.sin(th_ - se9_[2]), math.cos(th_ - se9_[2]))
                th_ = se9_[2] + (ts9e_ - se9_[2]) * se9_[1]
                if pv_ is not None:
                    th_ = pv_[1] + math.atan2(math.sin(th_ - pv_[1]), math.cos(th_ - pv_[1]))
            if pv_ is not None:
                mx_ = math.radians(sw_state[2]) * (sw_state[1] - pv_[0])
                th_ = pv_[1] + max(-mx_, min(mx_, th_ - pv_[1]))
            elif sw_state is not None:
                # (a hand just taken: from the dance's own elbow)
                mx_ = math.radians(sw_state[2]) / 30.0
                th_ = max(-mx_, min(mx_, th_))
            acc_ = _SWIVEL_ACC.get(sw_state[0]) if sw_state is not None else None
            if acc_:
                # (stage 3j: the swing's speed changes by no more than acc_ degrees a second a second, so the elbow eases into and out of
                # a swing instead of starting and stopping at full rate: those starts and stops were the arm solve's elbow kinks)
                vs_ = _SWIVEL_VEL.get(sw_state[0])
                t9a_ = sw_state[1]
                if vs_ is not None and abs(vs_[0] - t9a_) < 1e-6:
                    vs_ = vs_[2]       # (solved again this frame: from the last frame's)
                if pv_ is not None and vs_ is not None and 0.0 < t9a_ - vs_[0] <= 0.05:
                    dt9a_ = t9a_ - pv_[0]
                    v0_ = vs_[1]
                    dv_ = math.radians(acc_) * dt9a_
                    v_ = max(v0_ - dv_, min(v0_ + dv_, (th_ - pv_[1]) / max(dt9a_, 1e-6)))
                    th_ = pv_[1] + v_ * dt9a_
                v9n_ = (th_ - pv_[1]) / max(t9a_ - pv_[0], 1e-6) if pv_ is not None else 0.0
                old9_ = _SWIVEL_VEL.get(sw_state[0])
                prev9_ = old9_[2] if (old9_ is not None and abs(old9_[0] - t9a_) < 1e-6) else old9_
                _SWIVEL_VEL[sw_state[0]] = (t9a_, v9n_, prev9_)
            fc_ = None
            if twist_search and sw_state is not None and os.environ.get("ARM_DIAG_FULL"):
                # (stage 3i diagnostic, not played: the least wrist cost anywhere on the elbow's whole circle, her shoulder and wrist
                # where they are, to tell whether the elbow's swing range or her shoulder binds)
                fc_ = min((place(math.radians(5.0 * k)), 5.0 * k) for k in range(-36, 36))
            HSC_[0] = None
            c_fin_ = place(th_)
            if sw_state is not None:
                _SWIVEL_PREV[sw_state[0]] = (sw_state[1], th_, pv_)
                _ARM_DIAG[sw_state[0]] = [round(math.degrees(best[1]), 1), round(math.degrees(th_), 1), round(best[0], 3), None, None, round(c_fin_, 3)] + \
                    ([round(fc_[0], 3), fc_[1]] if fc_ is not None else [None, None]) + ([round(100 * _AVOID_PEN[0], 2)] if avoid else [])
            if twist_search:
                # (stage 3i: her forearm turning with the hand: where the wrist is still past its limits, the forearm turns about its own
                # line (pronation or supination, the hand's world matrix kept, so the hands' contact is unchanged) by the nearest offset,
                # 5 degrees a step up to twist_search[0], that brings the wrist within its limits, else the least past; no faster than
                # twist_search[1] degrees a second, back toward none as it is no longer needed)
                MFa_ = B.M(f"{side}ForeArm").copy()
                ax_ = MFa_.col[1].xyz.normalized()
                if sw_state is not None:
                    _FA_ZERO[sw_state[0]] = (sw_state[1], [[round(v, 6) for v in r_] for r_ in MFa_.to_3x3().normalized()])

                def twist_to(dg):
                    q_ = Quaternion(ax_, math.radians(dg))
                    m_ = (q_.to_matrix() @ MFa_.to_3x3()).to_4x4()
                    m_.translation = MFa_.translation
                    B.set_M(f"{side}ForeArm", m_)
                    M2_ = Hm.copy()
                    M2_.translation = B.tail(f"{side}ForeArm")
                    B.set_M(f"{side}Hand", M2_)
                    f2, d2, _r2 = B.wrist_angles(side)
                    return max(f2 / lim["flex"], -f2 / lim["ext"], d2 / lim["rad"], -d2 / lim["uln"])
                kT_ = (sw_state[0], "tw") if sw_state is not None else None
                pT_ = _TWIST_PREV.get(kT_) if kT_ is not None else None
                g0_ = pT_[1] if (pT_ is not None and 0.0 < sw_state[1] - pT_[0] <= 0.05) else 0.0
                bT_ = None
                nmax_ = int(twist_search[0] // 5)
                if len(twist_search) > 2 and twist_search[2] == "return":
                    bT_ = (0.0, 0.0)        # (stage 3i: the hold's arm solve over: the forearm's turn eased back to the dance's own)
                elif len(twist_search) > 3 and twist_search[2] == "matrix":
                    # (stage 3s: steer her forearm to a given forearm frame (world 3x3): the twist that turns the zero frame's x onto the target's x
                    # about the forearm's line, so the zero frame's own spin doesn't count)
                    TM9_ = twist_search[3]
                    x0m_ = MFa_.col[0].xyz.normalized()
                    xtm_ = Vector(TM9_.col[0])
                    xtm_ = (xtm_ - ax_ * xtm_.dot(ax_))
                    if xtm_.length > 1e-6:
                        xtm_.normalize()
                        bT_ = (0.0, math.degrees(math.atan2(x0m_.cross(xtm_).dot(ax_), max(-1.0, min(1.0, x0m_.dot(xtm_))))))
                    else:
                        bT_ = (0.0, g0_)
                elif len(twist_search) > 3 and twist_search[2] == "target":
                    bT_ = (0.0, float(twist_search[3]))     # (stage 3s: a path's own forearm turn for the frame, followed at the path's rate)
                elif sw_state is not None and _ROLL_SOFT.get(sw_state[0]) is not None and abs(_ROLL_SOFT[sw_state[0]][0] - sw_state[1]) < 1e-6:
                    # (stage 3s: the soft roll cost: every 5-degree twist within the range scored by the wrist past its limits, her hand's roll on
                    # her forearm (weight per 90 degrees) and the distance from the last frame's twist (near per 90 degrees); the least kept)
                    RS9c_ = _ROLL_SOFT[sw_state[0]][1]
                    for kk_ in range(-nmax_, nmax_ + 1):
                        cT_ = twist_to(5.0 * kk_)
                        rT_ = B.wrist_angles(side)[2]
                        sc_ = 10.0 * max(0.0, cT_ - 1.0) + RS9c_.get("weight", 1.0) * abs(rT_) / 90.0 + RS9c_.get("near", 0.2) * abs(5.0 * kk_ - g0_) / 90.0
                        if bT_ is None or sc_ < bT_[0] - 1e-9:
                            bT_ = (sc_, 5.0 * kk_)
                else:
                    for kk_ in sorted(range(-nmax_, nmax_ + 1), key=lambda k_: (abs(5.0 * k_ - g0_), abs(k_))):
                        cT_ = twist_to(5.0 * kk_)
                        if cT_ <= 1.0:
                            bT_ = (cT_, 5.0 * kk_)
                            break
                        if bT_ is None or cT_ < bT_[0] - 1e-9:
                            bT_ = (cT_, 5.0 * kk_)
                gT_ = bT_[1]
                if sw_state is not None:
                    dps9s_ = twist_search[1]
                    if _ROLL_SOFT.get(sw_state[0]) is not None and abs(_ROLL_SOFT[sw_state[0]][0] - sw_state[1]) < 1e-6:
                        dps9s_ = _ROLL_SOFT[sw_state[0]][1].get("dps", dps9s_)
                    mT_ = dps9s_ * ((sw_state[1] - pT_[0]) if (pT_ is not None and 0.0 < sw_state[1] - pT_[0] <= 0.05) else 1.0 / 30.0)
                    gT_ = g0_ + max(-mT_, min(mT_, gT_ - g0_))
                    se9t_ = _SWIVEL_EASE.get(sw_state[0])
                    if se9t_ is not None and abs(se9t_[0] - sw_state[1]) < 1e-6 and se9t_[3] is not None and len(twist_search) > 2 and twist_search[2] == "return":
                        gT_ = se9t_[3] * (1.0 - se9t_[1])     # (stage 3s: and her forearm's turn eased back with it)
                    _TWIST_PREV[kT_] = (sw_state[1], gT_)
                c_tw_ = twist_to(gT_)
                rr9_ = _ROLL_RULE.get(sw_state[0]) if sw_state is not None else None
                if rr9_ is not None and abs(rr9_[0] - sw_state[1]) < 1e-6:
                    # (stage 3s, human interventions 66 follow-up: her forearm takes her hand's roll, so the wrist never rolls (a wrist can't):
                    # the twist that brings the hand's roll on the forearm (wrist_angles' third) to 0, refined once, within the forearm's range
                    # and no faster than the roll rule's rate; the twist search had traded the roll for flexion and deviation, up to 82 degrees)
                    RRc_ = rr9_[1]
                    r0_ = B.wrist_angles(side)[2]
                    g1_ = gT_ + r0_
                    twist_to(g1_)
                    g1_ = g1_ + B.wrist_angles(side)[2]
                    cl_ = False
                    rg_ = RRc_.get("range", 170.0)
                    if abs(g1_) > rg_:
                        g1_ = max(-rg_, min(rg_, g1_)); cl_ = True
                    if pT_ is not None and 0.0 < sw_state[1] - pT_[0] <= 0.05:
                        # (no faster than the rule's rate from the last frame's played twist, g0_)
                        mR_ = RRc_.get("dps", 1800.0) * (sw_state[1] - pT_[0])
                        g2_ = g0_ + max(-mR_, min(mR_, g1_ - g0_))
                        if abs(g2_ - g1_) > 1e-6:
                            cl_ = True
                        g1_ = g2_
                    gT_ = g1_
                    c_tw_ = twist_to(gT_)
                    _TWIST_PREV[kT_] = (sw_state[1], gT_)
                    _ROLL_DIAG[sw_state[0]] = (sw_state[1], round(r0_, 1), round(B.wrist_angles(side)[2], 1), round(gT_, 1), cl_)
                if sw_state is not None and sw_state[0] in _ARM_DIAG:
                    _ARM_DIAG[sw_state[0]][3:6] = [bT_[1], round(gT_, 1), round(c_tw_, 3)]
        else:
            # the least bend near the dance's own elbow (within 75 degrees of it; ties to the nearer)
            best = None
            for k in range(-15, 16):
                th = math.radians(5.0 * k)
                c = place(th) + 0.002 * abs(k)
                if best is None or c < best[0]:
                    best = (c, th)
            lo, hi = best[1] - math.radians(5.0), best[1] + math.radians(5.0)
            for _ in range(12):
                m1, m2 = lo + (hi - lo) / 3.0, hi - (hi - lo) / 3.0
                if place(m1) <= place(m2):
                    hi = m2
                else:
                    lo = m1
            place(0.5 * (lo + hi) * sw_w)     # (sw_w < 1, round 41d: that share of the scanned swivel, eased in with a lean)

    solve_to(Hm, W)
    if turn_deg > 0.0 and wr0 is not None:
        # (round 38, turn_at_wrist: the hand turns about the wrist, so the turn doesn't move the wrist itself)
        P = B.head(f"{side}Hand") if turn_at_wrist else B.palm_point(side)
        used = 0.0
        for _ in range(3):
            f, dv, _r = B.wrist_angles(side)
            fc = clamp(f, -max(lim["ext"], -wr0[0]), max(lim["flex"], wr0[0]))
            dc = clamp(dv, -max(lim["uln"], -wr0[1]), max(lim["rad"], wr0[1]))
            if abs(fc - f) < 0.05 and abs(dc - dv) < 0.05:
                break
            y0, n0, t0, _R0 = B.neutral(side)
            y = B.palm(side)[0]
            yt = (y0 + n0 * math.tan(math.radians(fc)) + t0 * math.tan(math.radians(dc))).normalized()
            q = y.rotation_difference(yt)
            room = math.radians(turn_deg) - used
            if room <= 1e-4:
                break
            if q.angle > room:
                q = Quaternion().slerp(q, room / q.angle)
            used += q.angle
            Hm = Matrix.Translation(P) @ q.to_matrix().to_4x4() @ Matrix.Translation(-P) @ Hm
            W = Hm.translation.copy()
            solve_to(Hm, W)
    return (B.head(f"{side}Hand") - W).length


# the reel's half step (round 34, question 136 (a)): after a frame is solved and before the lean, the lead's free foot
# steps in toward her right side and his hips take part of his weight over it; his other foot stays planted where the dance
# has it, his arms are brought back to the hands they had. Her body is untouched. Set by the clone floor (config/
# clone_rig_D.json half_step)
HALF_STEPS = []


def half_steps(fl, t):
    if not HALF_STEPS:
        return
    b = fl.grid.beat_at(t)
    for E in HALF_STEPS:
        if not (E["foot_in"][0] < b < E["foot_out"][1]):
            continue
        d = fl.dancers.get(E["lead"])
        if d is not None:
            _half_step(d, E, b)


def _half_step(d, E, b):
    B = d.body
    sF = E["foot"]
    fi, fo, pi_, po = E["foot_in"], E["foot_out"], E["pelvis_in"], E["pelvis_out"]
    wf = _ramp_w(b, fi[0], fi[1], fo[0], fo[1])
    wp = _ramp_w(b, pi_[0], pi_[1], po[0], po[1]) * E["weight"]
    # (the hips go to her side before they go in, and come back out before they go back across: so his head, leaning at
    # her ear, never passes before her face; pelvis_order [lateral lead in, forward lead out] in beats)
    lo_in, fo_out = E.get("pelvis_order", [0.0, 0.0])
    wp_l = _ramp_w(b, pi_[0], pi_[1] - lo_in, po[0] + fo_out, po[1]) * E["weight"]
    wp_f = _ramp_w(b, pi_[0] + lo_in, pi_[1], po[0], po[1] - fo_out) * E["weight"]
    arc = 0.0
    for a0, a1 in (fi, fo):
        if a0 < b < a1:
            arc = math.sin(math.pi * (b - a0) / (a1 - a0))
    f, l = d.state["f"], d.state["l"]
    S = f * E["step_m"][0] + l * E["step_m"][1]
    keep = _keep_arms(d)
    feet = {x: (B.head(f"{x}Foot").copy(), B.M(f"{x}Foot").copy(), B.M(f"{x}ToeBase").copy()) for x in ("Left", "Right")}
    tgt = {x: feet[x][0] + ((S * wf + Z * (E["lift_m"] * arc)) if x == sF else Vector((0.0, 0.0, 0.0))) for x in feet}
    # (on the way out, while his hips come back across, they pass a little further back than the dance's, so his body goes
    # behind her hand in his, not through it: pelvis_back_m, a sine bump over the hips' sideways return)
    bk = 0.0
    if E.get("pelvis_back_m") and po[0] + fo_out < b < po[1]:
        bk = E["pelvis_back_m"] * math.sin(math.pi * (b - po[0] - fo_out) / (po[1] - po[0] - fo_out))
    Mh = B.M("Hips").copy()
    Mh.translation = Mh.translation + f * (E["step_m"][0] * wp_f - bk) + l * (E["step_m"][1] * wp_l)
    B.set_M("Hips", Mh)
    # (the hips as high as both legs reach, as the rig's lower() has them)
    kL = d.cfg["body"]["leg_reach"] * d.dims["leg"]
    drop = 0.0
    for x in ("Left", "Right"):
        hj, a = B.head(f"{x}UpLeg"), tgt[x]
        dxy = math.hypot(hj.x - a.x, hj.y - a.y)
        zmax = a.z + math.sqrt(max(kL * kL - dxy * dxy, 0.0))
        drop = max(drop, hj.z - zmax)
    if drop > 0.0:
        Mh.translation.z -= drop
        B.set_M("Hips", Mh)
    d.state["half_step_drop"] = drop
    for x in ("Left", "Right"):
        ank0, Mf, Mt = feet[x]
        ank = tgt[x]
        fy = Mf.to_3x3() @ B.rest[DB.bn(f"{x}Foot")].to_3x3().inverted() @ Vector((0, -1, 0))
        fy.z = 0
        fy = fy.normalized() if fy.length > 1e-6 else f
        hip = B.head(f"{x}UpLeg")
        sd = 1 if x == "Left" else -1
        pole = (hip + ank) / 2 + fy * 0.6 + l * sd * 0.06
        B.two_bone(f"{x}UpLeg", f"{x}Leg", ank, pole, reach=1.0)
        Mf2 = Mf.copy()
        Mf2.translation = B.head(f"{x}Foot")
        B.set_M(f"{x}Foot", Mf2)
        Mt2 = Mt.copy()
        Mt2.translation = B.head(f"{x}ToeBase")
        B.set_M(f"{x}ToeBase", Mt2)
    for x in ("Left", "Right"):
        _arm_back(B, x, keep[x], True, E.get("turn_hand_deg", 0.0))


def _shk_set(B, s, M_):
    """The kept shoulder blade, its world matrix as the lean's own yaw is measured against."""
    B.set_M(f"{s}Shoulder", M_)


def _shk_settle(B, s):
    """(lean_shoulder, round 41d) The kept shoulder blade's turn, without the translation it took to keep its place: the keyed rig
    has no such translation, so the rendered right arm was 9 to 17 cm from the solved one; only rotations, as the rig keys."""
    if GRIP is not None and GRIP.get("lean_shoulder"):
        b = DB.bn(f"{s}Shoulder")
        m = B.basis[b].copy()
        m.translation = (0.0, 0.0, 0.0)
        B.basis[b] = m
        B._dirty(b)


def _sh_yaw(B):
    v = B.head("LeftArm") - B.head("RightArm")
    return math.atan2(v.y, v.x)


def whisper_lean(fl, t):
    """The whispers' lean for this frame, after it is solved (Floor.solve_frame): each active WHISPERS entry's lead."""
    if not WHISPERS:
        return
    b = fl.grid.beat_at(t)
    D = fl.dancers
    for E in WHISPERS:
        if not (E["in"][0] < b < E["out"][1]):
            continue
        ld, fd = D.get(E["lead"]), D.get(E["follow"])
        if ld is None or fd is None:
            continue
        w = _ramp_w(b, E["in"][0], E["in"][1], E["out"][0], E["out"][1])
        if w <= 0.0:
            continue
        _lean_to_ear(ld, fd, E, w, b > E["out"][0], b)


def _lean_to_ear(ld, fd, E, w, out_phase=False, b=None):
    C = WHISPER_CFG["lean"] if WHISPER_CFG else E
    G = dict(C, **{k: v for k, v in E.items() if k in C or k in ("solver", "side_first", "caps_deg", "iters", "nn_min",
                                                                   "look_past", "look_w", "interp_joints", "keep_yaw",
                                                                   "keep_yaw_beats", "swivel_sides", "turn_hand_deg",
                                                                   "turn_hand_sides", "nn_backoff", "freeze_out")})
    if G.get("interp_joints"):
        # the full lean solved for this frame, then each leaning bone's own rotation taken that share of the way from the
        # dance's (eased in and out by the same weight: he leans in and comes back out along the same path)
        B = ld.body
        bones = [DB.bn(b_) for b_, _ in G["chain"]] + [DB.bn("Head")]
        saved = dict(B.basis)
        twist = (dict(getattr(B, "twist_now", {})), dict(getattr(B, "wrist_now", {})))
        keep = _keep_arms(ld)
        shk = {s: B.M(f"{s}Shoulder").copy() for s in G.get("keep_shoulders", [])}
        s0_ = {s: B.head(f"{s}Arm").copy() for s in shk}
        y0 = _sh_yaw(B)
        st0 = getattr(ld, "_lean_state", None)
        if G.get("freeze_out") and out_phase and st0 is not None and st0["id"] == E["id"]:
            # (round 34: on the way out the full lean is the last one held, taken back by the ease alone, so he comes out
            # along the path he went in by while his feet step back under him)
            full = {b_: (st0["dq"][b_] @ saved[b_].to_quaternion()).to_matrix().to_4x4() for b_ in bones}
        else:
            _lean_full(ld, fd, E, dict(G, keep_yaw=None), 1.0, False)
            full = {b_: B.basis[b_].copy() for b_ in bones}
        # (each bone's full lean, as a turn from the dance's, smoothed from frame to frame: the full lean is solved afresh
        # each frame, and where the solve's answer steps, the step is spread over a few frames)
        a_s = G.get("smooth", 0.0)
        st = getattr(ld, "_lean_state", None)
        dq = {b_: full[b_].to_quaternion() @ saved[b_].to_quaternion().inverted() for b_ in bones}
        if G.get("freeze_out") and out_phase and st is not None and st["id"] == E["id"]:
            dq = dict(st["dq"])
        elif a_s > 0.0 and st is not None and st["id"] == E["id"]:
            for b_ in bones:
                dq[b_] = st["dq"][b_].slerp(dq[b_], 1.0 - a_s)
        ld._lean_state = {"id": E["id"], "dq": dq}
        for b_ in bones:
            m = (dq[b_] @ saved[b_].to_quaternion()).to_matrix().to_4x4()
            m.translation = saved[b_].translation
            full[b_] = m
        B.basis = dict(saved)
        B.memo = {}
        B.twist_now, B.wrist_now = twist
        for b_ in bones:
            q = saved[b_].to_quaternion().slerp(full[b_].to_quaternion(), w)
            m = q.to_matrix().to_4x4()
            m.translation = saved[b_].translation
            B.basis[b_] = m
            B._dirty(b_)
        for s, M_ in shk.items():
            _shk_set(B, s, M_)
        kyw = 0.0
        if G.get("keep_yaw"):
            kb = E.get("keep_yaw_beats")
            kyw = 1.0 if not kb or b is None else 1.0 - smooth01((b - kb[0]) / (kb[1] - kb[0]))
        if kyw > 0.0:
            # (his shoulder line kept square to where the dance had it through the whip's entry, then let go: the lean
            # tilts his chest without turning it until his own turn has begun, so the entry reads as it did)
            for _ in range(2):
                dy = (_sh_yaw(B) - y0 + math.pi) % (2.0 * math.pi) - math.pi
                B.turn(G["keep_yaw"], Quaternion(Z, -dy * kyw))
                for s, M_ in shk.items():
                    _shk_set(B, s, M_)
        for s in shk:
            _shk_settle(B, s)
            if GRIP is not None and GRIP.get("lean_clav_deg"):
                # (round 41f: his shoulder blade as the dance had it, riding the leaned chest, then turned by rotation alone, at most
                # lean_clav_deg, so that his shoulder joint stays as near where it was as the collarbone lets it)
                b_ = DB.bn(f"{s}Shoulder")
                m_ = saved[b_].copy()
                m_.translation = (0.0, 0.0, 0.0)
                B.basis[b_] = m_
                B._dirty(b_)
                r_, a_ = B.head(f"{s}Shoulder"), B.head(f"{s}Arm")
                q_ = (a_ - r_).rotation_difference(s0_[s] - r_)
                if GRIP.get("lean_clav_step_deg"):
                    # (carried in his chest's frame from frame to frame and changed by no more than lean_clav_step_deg: where the place
                    # it aims at came near its own root the turn went over in a few frames, his shoulder 7 cm a frame; round 41h)
                    R3_ = B.M("Spine2").to_3x3().normalized()
                    v_ = (R3_.inverted() @ q_.axis) * min(q_.angle, math.radians(GRIP["lean_clav_deg"])) if q_.angle > 1e-5 else Vector()
                    cs_ = ld.__dict__.setdefault("_clav_prev", {})
                    pv_ = cs_.get(s)
                    v0_ = pv_[2] if pv_ is not None and pv_[0] == E["id"] and b is not None and 0.0 <= b - pv_[1] < 0.12 else Vector()
                    st_ = math.radians(GRIP["lean_clav_step_deg"])
                    if (v_ - v0_).length > st_:
                        v_ = v0_ + (v_ - v0_) * (st_ / (v_ - v0_).length)
                    cs_[s] = (E["id"], b, v_.copy())
                    if v_.length > 1e-5:
                        B.turn(f"{s}Shoulder", Quaternion(R3_ @ v_.normalized(), v_.length))
                elif q_.angle > 1e-5:
                    B.turn(f"{s}Shoulder", Quaternion(q_.axis, min(q_.angle, math.radians(GRIP["lean_clav_deg"]))))
                m_ = B.basis[b_].copy()
                m_.translation = (0.0, 0.0, 0.0)
                B.basis[b_] = m_
                B._dirty(b_)
            if GRIP is not None and GRIP.get("lean_shoulder"):
                # (the elbow's place before the lean moved as his shoulder did, so the elbow's plane about the new shoulder to
                # hand line goes on smoothly: the old place, 9 to 17 cm behind the new shoulder, turned it over in a frame)
                kp_ = keep[s]
                keep[s] = (kp_[0], kp_[1], kp_[2] + (B.head(f"{s}Arm") - s0_[s]) * GRIP.get("lean_elbow_k", 1.0)) + tuple(kp_[3:])
        # (round 41d, lean_ease: the scanned swivel and the hand's turn by the lean's own weight: at the first and last frames of
        # the lean the scan took a better swivel than the dance's all at once, the elbow 6 to 12 cm in a frame)
        ew_ = w if GRIP is not None and GRIP.get("lean_ease") else 1.0
        for s in ("Left", "Right"):
            _arm_back(B, s, keep[s], s in G.get("swivel_sides", ["Left", "Right"]),
                      (G.get("turn_hand_deg", 0.0) if s in G.get("turn_hand_sides", []) and not (GRIP is not None and s in GRIP.get("lean_hold_sides", [])) else 0.0) * ew_, sw_w=ew_)
        return
    _lean_full(ld, fd, E, G, w, out_phase)


def _lean_full(ld, fd, E, G, w, out_phase):
    B = ld.body
    ear = fd.body.M("Head") @ Vector(fd.dims["face"][E.get("ear", "REar")])
    hc = fd.body.mid("Head")
    out_ = Vector((ear.x - hc.x, ear.y - hc.y, 0.0))
    nose_l = B.M("Head") @ Vector(ld.dims["face"]["Nose"])
    tow_ = Vector((nose_l.x - ear.x, nose_l.y - ear.y, 0.0))
    u = (out_.normalized() * G["out_w"] + tow_.normalized() * (1.0 - G["out_w"]))
    u = Vector((u.x, u.y, 0.0)).normalized()
    want = ear + u * (G["d_ear"] + G["nose_ahead"]) - Vector((0.0, 0.0, G["nose_up"]))
    if out_phase:
        # (on the way back he straightens out along the same line, away from her ear, not back across her face: round 31)
        want = want + u * (1.0 - w) * G.get("out_away_m", 0.0)
    keep = _keep_arms(ld)

    def head_rot():
        return (B.M("Head").to_3x3() @ B.rest[DB.bn("Head")].to_3x3().inverted()).to_quaternion()
    q0 = head_rot()
    shk = {s: B.M(f"{s}Shoulder").copy() for s in G.get("keep_shoulders", [])}
    if G.get("solver") == "ccd":
        _lean_ccd(ld, fd, G, w, want, ear, q0, head_rot)
    else:
        def sh_yaw():
            v = B.head("LeftArm") - B.head("RightArm")
            return math.atan2(v.y, v.x)
        y0 = sh_yaw()
        for _ in range(G.get("iters", 3)):
            D_ = want - B.head("Head")
            if D_.length > G["max_lean_m"]:
                D_ = D_ * (G["max_lean_m"] / D_.length)
            D_ = D_ * w
            if D_.length < 1e-4:
                break
            for bname, share in G["chain"]:
                pv = B.head(bname)
                r = B.head("Head") - pv
                if r.length < 1e-6:
                    continue
                B.turn(bname, r.rotation_difference(r + D_ * share))
            if G.get("keep_yaw"):
                # (his shoulder line kept square to where the dance had it: the lean tilts his chest, it does not turn it,
                # so the whip's entry reads as it did, his turn after the draw)
                dy = (sh_yaw() - y0 + math.pi) % (2.0 * math.pi) - math.pi
                B.turn(G["keep_yaw"], Quaternion(Z, -dy))
            B.turn(G["upright_bone"], q0 @ head_rot().inverted())
        # his face to her ear, eased in with the lean (the rig's look, from where his head now faces); it lets go as her
        # ear goes round behind him (past 120 degrees, gone by 160), so it never flips across his back
        Rh = B.M("Head").to_3x3() @ B.rest[DB.bn("Head")].to_3x3().inverted()
        fwd = Rh @ Vector((0, -1, 0))
        fwd_pt = B.head("Head") + fwd * 3.0
        de = ear - B.head("Head")
        yaw_e = math.degrees(Vector((fwd.x, fwd.y)).angle(Vector((de.x, de.y)), 0.0))
        k_ = min(max((160.0 - yaw_e) / 40.0, 0.0), 1.0)
        ld.look(fwd_pt.lerp(ear, w * k_))
    for s, M_ in shk.items():
        _shk_set(B, s, M_)
        _shk_settle(B, s)
    for s in ("Left", "Right"):
        _arm_back(B, s, keep[s])


def _ccd_pass(B, G, tgt, pre, caps):
    """The chest, upper chest and neck turned toward tgt by cyclic coordinate descent, each its share a pass, each within
    its cap of where the dance had it."""
    for _ in range(G.get("iters", 8)):
        for bname, share in G["chain"]:
            bb = DB.bn(bname)
            pv = B.head(bname)
            r, rr = B.head("Head") - pv, tgt - pv
            if r.length < 1e-6 or rr.length < 1e-6:
                continue
            B.turn(bname, Quaternion().slerp(r.rotation_difference(rr), share))
            ql = B.basis[bb].to_quaternion()
            dq = ql @ pre[bb].inverted()
            if dq.angle > caps[bb]:
                qc = pre[bb].slerp(ql, caps[bb] / dq.angle)
                m = qc.to_matrix().to_4x4()
                m.translation = B.basis[bb].translation
                B.basis[bb] = m
                B._dirty(bb)


def _lean_ccd(ld, fd, G, w, want, ear, q0, head_rot):
    """The lean for a couple face to face (the reel at 348): his head joint led to the target along a path that goes to
    her side first (side_first: the share of the ease by which the sideways part is done, and from which the rest starts),
    the chest, upper chest and neck turned by cyclic coordinate descent within caps_deg of where the dance had them (each
    its share per pass), his head upright and turned toward her ear; if his nose comes within nn_min of hers, the target
    is moved out to her side and the lean solved again (up to five passes), so the noses keep their distance."""
    B = ld.body
    H0 = B.head("Head").copy()
    hc = fd.body.mid("Head")
    nose_f = fd.body.M("Head") @ Vector(fd.dims["face"]["Nose"])
    side = Vector((ear.x - hc.x, ear.y - hc.y, 0.0)).normalized()
    D = want - H0
    if D.length > G["max_lean_m"]:
        D = D * (G["max_lean_m"] / D.length)
    sf = G.get("side_first")
    D_lat = side * D.dot(side)
    D_rest = D - D_lat
    if sf:
        a_, b_ = sf
        tgt0 = H0 + D_lat * smooth01(w / a_) + D_rest * smooth01((w - b_) / (1.0 - b_))
    else:
        tgt0 = H0 + D * w
    saved = dict(B.basis)
    pre = {DB.bn(b): B.basis[DB.bn(b)].to_quaternion() for b, _ in G["chain"]}
    caps = {DB.bn(b): math.radians(c) for (b, _), c in zip(G["chain"], G.get("caps_deg", [25.0] * len(G["chain"])))}
    push = Vector((0.0, 0.0, 0.0))
    nn_min = G.get("nn_min", 0.0)
    scale = 1.0
    lo_, hi_ = 0.0, 1.0
    for attempt in range(5 + (G.get("nn_backoff", 0) or 0)):
        B.basis = dict(saved)
        B.memo = {}
        tgt = H0 + (tgt0 + push - H0) * scale
        _ccd_pass(B, G, tgt, pre, caps)
        B.turn(G["upright_bone"], q0 @ head_rot().inverted())
        Rh = B.M("Head").to_3x3() @ B.rest[DB.bn("Head")].to_3x3().inverted()
        fwd_pt = B.head("Head") + (Rh @ Vector((0, -1, 0))) * 3.0
        look_at = ear if not G.get("look_past") else ear + (ear - B.head("Head")) * G["look_past"]
        fwd = Rh @ Vector((0, -1, 0))
        de = ear - B.head("Head")
        yaw_e = math.degrees(Vector((fwd.x, fwd.y)).angle(Vector((de.x, de.y)), 0.0))
        k_ = min(max((160.0 - yaw_e) / 40.0, 0.0), 1.0)
        ld.look(fwd_pt.lerp(look_at, w * k_ * G.get("look_w", 1.0)))
        nose_l = B.M("Head") @ Vector(ld.dims["face"]["Nose"])
        gap = (nose_l - nose_f).length
        if attempt < 4:
            if gap >= nn_min:
                break
            push = push + side * (nn_min - gap) * 1.3
            continue
        # (round 34, nn_backoff: where moving the target out to her side can't keep the noses apart, the lean is taken
        # back toward the dance's, by halves, to the most of it that keeps them nn_min apart)
        nb_ = G.get("nn_backoff", 0) or 0
        if not nb_ or (attempt == 4 and gap >= nn_min):
            break
        if attempt > 4:
            if gap >= nn_min:
                lo_ = scale
            else:
                hi_ = scale
        if attempt == 4 + nb_:
            if gap < nn_min and lo_ != scale:
                # (end on the last scale that kept them apart)
                scale = lo_
                B.basis = dict(saved)
                B.memo = {}
                _ccd_pass(B, G, H0 + (tgt0 + push - H0) * scale, pre, caps)
                B.turn(G["upright_bone"], q0 @ head_rot().inverted())
                Rh = B.M("Head").to_3x3() @ B.rest[DB.bn("Head")].to_3x3().inverted()
                fwd_pt = B.head("Head") + (Rh @ Vector((0, -1, 0))) * 3.0
                fwd = Rh @ Vector((0, -1, 0))
                de = ear - B.head("Head")
                yaw_e = math.degrees(Vector((fwd.x, fwd.y)).angle(Vector((de.x, de.y)), 0.0))
                k_ = min(max((160.0 - yaw_e) / 40.0, 0.0), 1.0)
                ld.look(fwd_pt.lerp(look_at, w * k_ * G.get("look_w", 1.0)))
            break
        scale = 0.5 * (lo_ + hi_) if attempt > 4 else 0.5


# the grip (round 36, human interventions 41, decisions 108): config/grip_rig.json
_GRP = Path(os.environ.get("GRIP_JSON", str(Path(__file__).resolve().parent.parent / "config" / "grip_rig.json")))
GRIP = json.loads(_GRP.read_text()) if _GRP.exists() else None
if GRIP is not None and GRIP.get("swivel_to_dance"):
    SWIVEL_TO_DANCE = True
_FING = ("Index", "Middle", "Ring", "Pinky")


def DB_clamp(x, a, b):
    """x softly between a and b (a smooth min and max, 2 cm wide)."""
    h_ = 0.02
    x = a + h_ * math.log1p(math.exp(max(-50.0, min(50.0, (x - a) / h_))))
    return b - h_ * math.log1p(math.exp(max(-50.0, min(50.0, (b - x) / h_))))


def _slerp_yn(y0, n0, y1, n1, w):
    """A hand's fingers' direction and palm normal turned from (y0, n0) to (y1, n1) by w the shortest way."""
    def q_(y, n):
        y = y.normalized()
        n = (n - y * n.dot(y))
        n = n.normalized() if n.length > 1e-6 else Vector((0.0, 0.0, 1.0))
        return Matrix((y, n, y.cross(n))).transposed().to_quaternion()
    R = q_(y0, n0).slerp(q_(y1, n1), w).to_matrix()
    return R.col[0].normalized(), R.col[1].normalized()


class _UpCurve:
    """A link's raise with a tuck's lead brought lower (round 42, G): in each window [a, b, c, d] (times) the raise goes up to r only, over
    a to b, and from there to the plan's own over c to d."""

    def __init__(self, base, iv, r):
        self._b, self._iv, self._r = base, iv, r

    def sample(self, ts, deriv=False):
        ts = np.asarray(ts, float)
        v = np.array(self._b.sample(ts), float)
        sm = lambda x: np.array([DS.smoother(float(q)) for q in np.clip(x, 0.0, 1.0)])
        for iv_ in self._iv:
            # (stage 3w: a 5-tuple (a0, a, b, c, d) holds the raise at 0 from a0 until a: his hand stays with hers in the low hold)
            a0, a, b, c, d = iv_ if len(iv_) == 5 else (iv_[0],) + tuple(iv_)
            in_ = (ts >= a0) & (ts <= d)
            low_ = self._r * sm((ts - a) / (b - a))
            e_ = sm((ts - c) / (d - c))
            v[in_, 0] = (low_ + (v[:, 0] - low_) * e_)[in_]
        return (v, np.gradient(v, axis=0)) if deriv else v

    def __call__(self, t):
        return self.sample(np.array([float(t)]))[0]

    def __getattr__(self, k):
        return getattr(self._b, k)


class _FsCurve:
    """A link's weight (up None) with the free spin's windows taken out, or its raise replaced inside them (round 41, part F)."""

    def __init__(self, base, iv, up):
        self._b, self._iv, self._up = base, iv, up

    def sample(self, ts, deriv=False):
        ts = np.asarray(ts, float)
        v = np.array(self._b.sample(ts), float)
        sm = lambda x: np.array([DS.smoother(float(q)) for q in np.clip(x, 0.0, 1.0)])
        for iv in self._iv:
            if self._up is None:
                a, b, c, d = iv
                v[:, 0] *= 1.0 - sm((ts - a) / (b - a)) * (1.0 - sm((ts - c) / (d - c)))
            else:
                t0, t1, a, b, c, d = iv
                in_ = (ts >= t0) & (ts <= t1)
                v[in_, 0] = (self._up * sm((ts - a) / (b - a)) * (1.0 - sm((ts - c) / (d - c))))[in_]
        return (v, np.gradient(v, axis=0)) if deriv else v

    def __call__(self, t):
        return self.sample(np.array([float(t)]))[0]

    def __getattr__(self, k):
        return getattr(self._b, k)


def _set_fingers(d, side, spec, w, base):
    """A hand's fingers toward spec (absolute flexion per joint, degrees) from the rig's static curl base (fingers, thumb),
    by w; the thumb's base turned about its own X by spec thumb1_x."""
    B = d.body
    for f in _FING:
        for k in (1, 2, 3):
            B.flex(side, f, k, w * (spec[f][k - 1] - base[0]))
    for k in (2, 3):
        B.flex(side, "Thumb", k, w * (spec["Thumb"][k - 1] - (base[1] or 0.0)))
    for f_, deg_ in (spec.get("spread") or {}).items():
        # (the fingers' own spread at the knuckles, toward the middle one: about their X; round 41g)
        b_ = DB.bn(f"{side}Hand{f_}1")
        B.basis[b_] = B.basis[b_] @ Matrix.Rotation(math.radians(w * deg_), 4, "X")
        B._dirty(b_)
    for ax_, deg_ in spec.get("thumb1", []):
        b_ = DB.bn(f"{side}HandThumb1")
        B.basis[b_] = B.basis[b_] @ Matrix.Rotation(math.radians(w * deg_), 4, ax_)
        B._dirty(b_)
    tx = spec.get("thumb1_x", 0.0)
    if tx:
        b_ = DB.bn(f"{side}HandThumb1")
        B.basis[b_] = B.basis[b_] @ Matrix.Rotation(math.radians(w * tx), 4, "X")
        B._dirty(b_)


def _seg_d(p, a, b):
    ab = b - a
    u_ = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-12)))
    return (p - (a + ab * u_)).length


def _segs(B, side, fingers):
    out = []
    for f in fingers:
        pts = [B.head(f"{side}Hand{f}1"), B.head(f"{side}Hand{f}2"), B.head(f"{side}Hand{f}3"), B.tail(f"{side}Hand{f}3")]
        out += [(f, k, pts[k], pts[k + 1]) for k in range(3)]
    return out


def _palm_segs(B, side):
    """His palm as bones for the fingers to rest on: the wrist to each finger's knuckle."""
    W_ = B.head(f"{side}Hand")
    return [("Palm", 0, W_, B.head(f"{side}Hand{f}1")) for f in _FING]


def _seg_seg(a, b, c, e):
    """The distance between segments a-b and c-e (round 39: exact. Rounds 36 to 38 took the least of the ends' and one middle's
    distances, which is never less than it: fingers crossing between those points were measured further apart than they are)."""
    d1, d2, r = b - a, e - c, a - c
    A, E, F = d1.dot(d1), d2.dot(d2), d2.dot(r)
    C, B_ = d1.dot(r), d1.dot(d2)
    den = A * E - B_ * B_
    s_ = min(1.0, max(0.0, (B_ * F - C * E) / den)) if den > 1e-14 else 0.0
    t_ = min(1.0, max(0.0, (B_ * s_ + F) / E)) if E > 1e-14 else 0.0
    s_ = min(1.0, max(0.0, (B_ * t_ - C) / A)) if A > 1e-14 else 0.0
    return (a + d1 * s_ - c - d2 * t_).length


def _finger_clear(Bf, fs, f, k0, others, r2):
    """How far the finger f's bones from joint k0 on are clear of the other hand's bones (m; negative: into them)."""
    pts = [Bf.head(f"{fs}Hand{f}1"), Bf.head(f"{fs}Hand{f}2"), Bf.head(f"{fs}Hand{f}3"), Bf.tail(f"{fs}Hand{f}3")]
    best = 9.0
    for k in range(k0 - 1, 3):
        a, b = pts[k], pts[k + 1]
        for _g, _j, c, e in others:
            best = min(best, _seg_seg(a, b, c, e) - r2)
    return best


def _curl_to_contact(Bf, fs, f, others, spec, r2, step):
    """Her finger f curled joint by joint, from the knuckle out, each joint as far as spec's most allows without going into
    the other hand (round 37): it comes to rest on his fingers or his palm where they are in its way."""
    lo, hi = spec["open"], spec["most"]
    for k in (1, 2, 3):
        Bf.flex(fs, f, k, lo[k - 1])
    for k in (1, 2, 3):
        done_ = lo[k - 1]
        while done_ + step <= hi[k - 1] + 1e-6:
            Bf.flex(fs, f, k, step)
            if _finger_clear(Bf, fs, f, k, others, r2) < -0.002:
                Bf.flex(fs, f, k, -step)
                break
            done_ += step


def _ease_step(prev, vel, target, rate, acc):
    """A move's next value toward target: no faster than rate and its speed changing by no more than acc (each per frame),
    slowing in time to stop there (round 39)."""
    d = target - prev
    n = d.length
    if n < 1e-9:
        want = Vector()
    else:
        want = d * (min(n, rate, math.sqrt(2.0 * acc * n) + 0.5 * acc) / n)
    dv = want - vel
    if dv.length > acc:
        want = vel + dv * (acc / dv.length)
    return prev + want


def _grip_guard(fl, key, t, B, side, dlt, vmax):
    """Her wrist's move for the grip held so the wrist goes no faster than vmax, or than the dance's own wrist went this
    frame where that's faster (the dance's own speed is the dance's), from where it was last frame: in the world and
    against her hips, the audit's two frames for a held hand (round 37). Returns the move and the wrist's own places."""
    st = fl.__dict__.setdefault("_grip_wprev", {})
    own = {f_: B.head(f"{side}Hand") - (B.head("Hips") if f_ == "hips" else Vector()) for f_ in ("world", "hips")}
    to_ = getattr(fl, "_grip_toff", {}).get(key)
    if GRIP["seat"].get("guard_dance_ref") and to_ is not None and abs(to_[0] - t) < 1e-6:
        # (round 38: the dance's own wrist, the grip's move of the arm solve's target taken off: the grip's own moves of
        # the target count against the limit as the seat's do)
        own = {f_: v_ - to_[1] for f_, v_ in own.items()}
    for _it in range(3):
        for f_ in ("world", "hips"):
            pq = st.get(key + (f_,))
            if pq is None or not (0.0 < t - pq[0] <= 0.05):
                continue
            fin = own[f_] + dlt - pq[1] + ((to_[1] if (GRIP["seat"].get("guard_dance_ref") and to_ is not None and abs(to_[0] - t) < 1e-6) else Vector()))
            if GRIP["seat"].get("guard_lag_m") is not None:
                # (round 38: no faster than vmax, unless the hand would fall more than guard_lag_m behind where it's going)
                allow = max(vmax * (t - pq[0]), fin.length - GRIP["seat"]["guard_lag_m"])
            elif GRIP["seat"].get("guard_hard"):
                allow = vmax * (t - pq[0])
            else:
                allow = max(vmax * (t - pq[0]), (own[f_] - pq[2]).length)
                if GRIP["seat"].get("guard_cap_mps"):
                    # (round 38: never past guard_cap_mps: the dance's own wrist measured after the arm solve has some of
                    # the grip's own turning in it)
                    allow = min(allow, max(vmax, GRIP["seat"]["guard_cap_mps"]) * (t - pq[0]))
            if os.environ.get("GRIP_SPEED") and f"{key[0]}:{key[1]}" == os.environ["GRIP_SPEED"]:
                print(f"GRIPSPD t={t:.3f} {f_} own_step {(own[f_] - pq[2]).length * 30:.2f} fin {fin.length * 30:.2f} allow {allow * 30:.2f}", flush=True)
            if fin.length > allow:
                dlt = pq[1] + fin * (allow / fin.length) - own[f_] - ((to_[1] if (GRIP["seat"].get("guard_dance_ref") and to_ is not None and abs(to_[0] - t) < 1e-6) else Vector()))
    return dlt, own


def _grip_guard_store(fl, key, t, B, side, own):
    st = fl.__dict__.setdefault("_grip_wprev", {})
    for f_ in ("world", "hips"):
        st[key + (f_,)] = (t, B.head(f"{side}Hand") - (B.head("Hips") if f_ == "hips" else Vector()), own[f_].copy())


def _seg_seg_np(A0, A1, B0, B1):
    """Segment to segment distances, broadcast (numpy)."""
    d1, d2, r = A1 - A0, B1 - B0, A0 - B0
    a, e = (d1 * d1).sum(-1), (d2 * d2).sum(-1)
    f, c, b = (d2 * r).sum(-1), (d1 * r).sum(-1), (d1 * d2).sum(-1)
    den = a * e - b * b
    s_ = np.where(den > 1e-12, np.clip((b * f - c * e) / np.where(den > 1e-12, den, 1.0), 0, 1), 0.0)
    t_ = np.clip((b * s_ + f) / np.maximum(e, 1e-12), 0, 1)
    s_ = np.clip((b * t_ - c) / np.maximum(a, 1e-12), 0, 1)
    return np.linalg.norm(A0 + d1 * s_[..., None] - B0 - d2 * t_[..., None], axis=-1)


_UAP_GRID = np.array([(a_, o_, c_) for a_ in np.arange(-0.045, 0.061, 0.015) for o_ in np.arange(-0.015, 0.076, 0.015)
                      for c_ in np.arange(-0.03, 0.046, 0.015)])


def _uap_seat(fl, key, t, B, ls, tabs, palm, base_d, axes, r2, arm, head, W0, w):
    """An underarm pass's seat (round 39): where, within a few cm of base_d, her hooked hand goes, and how curled each finger,
    so that her fingers and palm keep out of his hand and her middle and ring fingertips rest on his middle and ring fingers.
    tabs: {finger: {curl scale: [(a, b) x 3]}}; axes: along his fingers, out of his palm, toward the cup's opening. The same
    weights on every frame and instance. The pass that looks ahead notes every place's cost, grip_plan finds the least-cost
    path through them at the hand's and fingers' speeds, and the last pass goes by that, adjusted by up to 5 mm. Returns
    (offset, {finger: scale})."""
    ms = _segs(B, ls, _FING + ("Thumb",)) + _palm_segs(B, ls)
    B0 = np.array([tuple(x[2]) for x in ms]); B1 = np.array([tuple(x[3]) for x in ms])
    mr = np.array([x[0] in ("Middle", "Ring") for x in ms])
    ax = np.array([tuple(v) for v in axes])
    bd = np.array(tuple(base_d))
    UA = GRIP["cup"]["uap"]
    mg, pw = UA.get("seat_margin_m", -0.002), UA.get("seat_pen_weight", 1.0)
    ss = sorted(next(iter(tabs.values())))
    P0 = np.array([tuple(x[2]) for x in palm]); Q0 = np.array([tuple(x[3]) for x in palm])
    F0 = {f: (np.array([[tuple(x[0]) for x in tab[sc]] for sc in ss]), np.array([[tuple(x[1]) for x in tab[sc]] for sc in ss])) for f, tab in tabs.items()}

    def score(g):
        off = bd[None] + g @ ax
        D = _seg_seg_np(P0[None, :, None] + off[:, None, None], Q0[None, :, None] + off[:, None, None], B0[None, None], B1[None, None])
        cost = pw * np.maximum(0.0, (r2 + mg) - D.min(axis=(1, 2))) + 0.05 * np.linalg.norm(g, axis=1)
        if UA.get("seat_head_weight", 1.0) > 0.0:
            # (her forearm clear of her own head)
            dh = _seg_seg_np(np.array(tuple(arm[0]))[None] + 0.0 * off, np.array(tuple(arm[1]))[None] + off,
                             np.array(tuple(head[0]))[None], np.array(tuple(head[1]))[None])
            cost = cost + UA.get("seat_head_weight", 1.0) * np.maximum(0.0, UA.get("seat_head_m", 0.15) - dh)
            if UA.get("seat_his_m"):
                # (and of his chest and head)
                dh = _seg_seg_np(np.array(tuple(arm[0]))[None] + 0.0 * off, np.array(tuple(arm[1]))[None] + off,
                                 np.array(tuple(B.head("Spine1")))[None], np.array(tuple(B.tail("Head")))[None])
                cost = cost + UA.get("seat_head_weight", 1.0) * np.maximum(0.0, UA["seat_his_m"] - dh)
        fc, pn_, td_ = {}, [np.maximum(0.0, r2 - D.min(axis=(1, 2)))], {}
        for f, (P, Q) in F0.items():
            # (curls x places)
            D = _seg_seg_np(P[:, None, :, None] + off[None, :, None, None], Q[:, None, :, None] + off[None, :, None, None],
                            B0[None, None, None], B1[None, None, None]).min(axis=(2, 3))
            td_[f] = [np.maximum(0.0, r2 - D), None]
            c = pw * np.maximum(0.0, (r2 + mg) - D) + 0.0015 * np.abs(np.array(ss) - 1.0)[:, None]
            if f in ("Middle", "Ring"):
                tip = Q[:, 2][:, None] + off[None]                      # curls x places x 3
                d2 = B1[mr] - B0[mr]
                tt = np.clip(((tip[:, :, None] - B0[mr][None, None]) * d2[None, None]).sum(-1) / np.maximum((d2 * d2).sum(-1), 1e-12), 0, 1)
                dd = np.linalg.norm(tip[:, :, None] - B0[mr][None, None] - d2[None, None] * tt[..., None], axis=-1).min(axis=2)
                c = c + UA.get("seat_tip_weight", 0.6) * np.maximum(0.0, dd - 0.020)
                if UA.get("inside_at"):
                    # (and inside his cup, between his palm and his curled fingers: near the place inside_at, along his
                    # fingers and out of his palm, with inside_r_m round it; by his fingers alone, the fingertips met from
                    # the outside of the cup)
                    rel = tip - np.array(tuple(B.palm_point(ls, 0.0)))[None, None]
                    u3 = (rel[..., None, :] * ax[None, None]).sum(-1)
                    ip = np.linalg.norm(u3[..., :2] - np.array(UA["inside_at"])[None, None], axis=-1)
                    c = c + UA.get("inside_weight", 1.0) * (np.maximum(0.0, ip - UA.get("inside_r_m", 0.015)) + np.maximum(0.0, np.abs(u3[..., 2] + 0.0) - UA.get("inside_side_m", 0.025)))
                td_[f][1] = dd
            fc[f] = c
        if os.environ.get("GRIP_DEBUG") == "4" and len(g) > 100:
            ok_ = pn_[0] <= 0.004
            bt_ = np.zeros(len(g))
            for f, (pp, dd) in td_.items():
                ok_ = ok_ & (pp.min(axis=0) <= 0.004)
                if dd is not None:
                    bt_ = np.maximum(bt_, np.where(pp <= 0.004, dd, 9.0).min(axis=0))
            k_ = int(np.where(ok_, bt_, 9.0).argmin())
            print(f"UAPBEST {key[0]} t={t:.3f} b={fl.grid.beat_at(t):.2f} clear places {int(ok_.sum())} best tips {100 * float(np.where(ok_, bt_, 9.0).min()):.1f} cm at {np.round(100 * g[k_], 1)}", flush=True)
        return cost, fc
    fr_ = int(round(t * fl.fps))
    if getattr(fl, "_grip_recording", False):
        cost, fc = score(_UAP_GRID)
        fl._grip_raw.setdefault(("uap",) + key, {})[fr_] = {"cost": cost, "fc": fc, "curls": ss, "d": bd[None] + _UAP_GRID @ ax,
                                                            "W0": np.array(tuple(W0)), "w": w, "bd": bd, "ax": ax}
        k = int((cost + sum(c.min(axis=0) for c in fc.values())).argmin())
        sc_ = {f: ss[int(c[:, k].argmin())] for f, c in fc.items()}
        st = fl.__dict__.setdefault("_grip_uoff", {})
        return Vector(tuple(_UAP_GRID[k] @ ax)), sc_
    if getattr(fl, "_grip_raw2", None) is not None:
        # (the second pass: costs again, on her hand as it's turned on the first plan's path)
        cost, fc = score(_UAP_GRID)
        fl._grip_raw2.setdefault(("uap",) + key, {})[fr_] = {"cost": cost, "fc": fc, "curls": ss, "d": bd[None] + _UAP_GRID @ ax,
                                                             "W0": np.array(tuple(W0)), "w": w, "bd": bd, "ax": ax}
    pl = (getattr(fl, "_grip_plan", None) or {}).get(("uap",) + key, {}).get(fr_)
    if pl is None:
        return Vector(), {}
    g0, sc_ = pl
    g = g0[None] + np.array([(a_, o_, c_) for a_ in (-0.005, 0.0, 0.005) for o_ in (-0.005, 0.0, 0.005) for c_ in (-0.005, 0.0, 0.005)])
    cost, fc = score(g)
    cost = cost + sum((c + 0.004 * np.abs(np.array(ss) - sc_[f])[:, None]).min(axis=0) for f, c in fc.items()) + 0.3 * np.linalg.norm(g - g0[None], axis=1)
    k = int(cost.argmin())
    if os.environ.get("GRIP_DEBUG") == "4":
        pen_ = {}
        for f, (P_, Q_) in F0.items():
            D_ = _seg_seg_np((P_ + bd + g[k] @ ax)[:, :, None], (Q_ + bd + g[k] @ ax)[:, :, None], B0[None, None], B1[None, None]).min(axis=(1, 2))
            pen_[f] = round(1000 * float(max(0.0, r2 - np.interp(sc_[f], ss, D_))), 1)
        print(f"UAPSEAT {key[0]} t={t:.3f} offs {np.round(g[k] * 100, 1)} cost {cost[k] * 1000:.1f} curls { {f: round(v, 1) for f, v in sc_.items()} } pen {max(pen_.values())} {pen_}"
              f"{' PASS2' if getattr(fl, '_grip_raw2', None) is not None else ''}", flush=True)
    return Vector(tuple(g[k] @ ax)), sc_


def _uap_path(fl, rec):
    """The least-cost path of an underarm pass's seat through one run of frames (each {cost, fc, curls, d, W0, w}): places at
    the move's and the wrist's speeds and each finger's curls at finger_dps, the two in turn until they settle. [(place,
    {finger: scale})]."""
    UA = GRIP["cup"]["uap"]
    rate = UA.get("seat_rate_mps", GRIP["seat"].get("rate_mps", 0.35)) / fl.fps
    vmx = 0.95 * GRIP["seat"].get("wrist_vmax_mps", 1.15) / fl.fps
    N = len(rec)
    ss = np.array(rec[0]["curls"])
    fine = np.linspace(ss[0], ss[-1], 4 * (len(ss) - 1) + 1)     # (the curls between the table's)
    lo = np.clip(np.searchsorted(ss, fine) - 1, 0, len(ss) - 2)
    u_ = (fine - ss[lo]) / (ss[lo + 1] - ss[lo])
    FC = [{f: c[lo] * (1.0 - u_)[:, None] + c[lo + 1] * u_[:, None] for f, c in x["fc"].items()} for x in rec]
    fngs = list(rec[0]["fc"])
    mxs = UA.get("finger_dps", GRIP["follow"].get("finger_dps", 350.0)) * 0.9 / fl.fps / max(UA["hook"])
    dS = np.abs(fine[:, None] - fine[None])
    trS = 0.002 * dS + 1.0 * np.maximum(0.0, dS - mxs)
    trP = []
    for i in range(1, N):
        x, y = rec[i - 1], rec[i]
        da, db = x["d"] * x["w"], y["d"] * y["w"]
        st = np.linalg.norm(db[:, None] - da[None], axis=-1)
        dv = y["W0"] - x["W0"]
        wv = np.linalg.norm(db[:, None] - da[None] + dv[None, None], axis=-1)
        trP.append(0.15 * st + 6.0 * np.maximum(0.0, st - rate) + 6.0 * np.maximum(0.0, wv - max(vmx, np.linalg.norm(dv))))

    def viterbi(C, trs):
        acc, bk = C[0], []
        for i in range(1, N):
            c = acc[None] + (trs[i - 1] if isinstance(trs, list) else trs)
            j = c.argmin(axis=1)
            bk.append(j)
            acc = c[np.arange(len(j)), j] + C[i]
        k = int(acc.argmin())
        q = [k]
        for j in reversed(bk):
            k = int(j[k])
            q.append(k)
        return q[::-1], float(acc.min())
    cur = None
    best = None
    for it in range(UA.get("path_iters", 4)):
        # (the places, each with the best curls it could have, or, after the first time, those near the curls just found)
        tot = []
        for i, x in enumerate(rec):
            c = x["cost"].copy()
            for f in fngs:
                F = FC[i][f]
                if cur is None:
                    c = c + F.min(axis=0)
                else:
                    c = c + (F + 1.0 * np.maximum(0.0, np.abs(fine - fine[cur[f][i]]) - mxs)[:, None]).min(axis=0)
            tot.append(x["w"] * c)
        path, e = viterbi(tot, trP)
        cur = {}
        for f in fngs:
            cur[f], e1 = viterbi([FC[i][f][:, path[i]] for i in range(N)], trS)
            e += e1
        # (the whole path's own cost)
        E = sum(rec[i]["w"] * (rec[i]["cost"][path[i]] + sum(FC[i][f][cur[f][i], path[i]] for f in fngs)) for i in range(N)) + \
            sum(trP[i][path[i + 1], path[i]] for i in range(N - 1)) + sum(trS[cur[f][i + 1], cur[f][i]] for f in fngs for i in range(N - 1))
        if best is None or E < best[0]:
            best = (E, list(path), {f: list(v) for f, v in cur.items()})
    _E, path, cur = best
    if os.environ.get("GRIP_DEBUG") == "4":
        pn_ = np.array([max(max(0.0, float(x["pens"][f][:, path[i]][np.clip(int(round((fine[cur[f][i]] - ss[0]) / (ss[1] - ss[0]))), 0, len(ss) - 1)])) for f in fngs) for i, x in enumerate(rec)]) if "pens" in rec[0] else np.zeros(N)
        print(f"UAPPATH N {N} E {_E:.3f} seat cost {sum(rec[i]['w'] * rec[i]['cost'][path[i]] for i in range(N)):.3f} fingers {sum(rec[i]['w'] * sum(FC[i][f][cur[f][i], path[i]] for f in fngs) for i in range(N)):.3f} "
              f"moves {sum(trP[i][path[i + 1], path[i]] for i in range(N - 1)):.3f} turns {sum(trS[cur[f][i + 1], cur[f][i]] for f in fngs for i in range(N - 1)):.3f}", flush=True)
    G = np.array([_UAP_GRID[k_] for k_ in path])
    kw = int(UA.get("seat_smooth_k", 1))   # (her wrist's own path through the places eased)
    if kw and N > 2:
        ker = np.concatenate([np.arange(1, kw + 2), np.arange(kw, 0, -1)]).astype(float)
        ker /= ker.sum()
        Wp = np.array([x["W0"] + x["bd"] + G[i] @ x["ax"] for i, x in enumerate(rec)])
        Wq = np.pad(Wp, ((kw, kw), (0, 0)), mode="edge")
        Ws = np.stack([np.convolve(Wq[:, q], ker, mode="valid") for q in range(3)], axis=1)
        G = np.array([np.linalg.lstsq(x["ax"].T, Ws[i] - x["W0"] - x["bd"], rcond=None)[0] for i, x in enumerate(rec)])
    return [(G[i], {f: float(fine[cur[f][i]]) for f in fngs}) for i in range(N)]


_UAP_STATES = [round(-0.2 + 0.1 * i_, 2) for i_ in range(19)]        # a finger's curl, as a share of the hook's
_UAP_THUMB = [-60.0, -45.0, -30.0, -15.0, 0.0, 15.0]             # her thumb's turn at its base (degrees on top of follow.thumb1_x,
                                                                      # 45 from a free hand's: at most 60, question 169)


def _uap_rec(B, ls, tabs, thumb, palm, base_d, axes, r2, arm, head, W0, H0, w):
    """One frame of an underarm pass's geometry (round 40): her fingers' bones at each curl, her thumb's at each turn, her palm,
    his fingers, thumb and palm, the axes of her seat, her wrist and hips; what the pass's path is planned on."""
    ms = _segs(B, ls, _FING + ("Thumb",)) + _palm_segs(B, ls)
    F = {f: (np.array([[tuple(x[0]) for x in tabs[f][sc]] for sc in _UAP_STATES]),
             np.array([[tuple(x[1]) for x in tabs[f][sc]] for sc in _UAP_STATES])) for f in tabs}
    F["Thumb"] = (np.array([[tuple(x[0]) for x in thumb[d]] for d in _UAP_THUMB]),
                  np.array([[tuple(x[1]) for x in thumb[d]] for d in _UAP_THUMB]))
    v_ = lambda a: np.array(tuple(a))
    return {"B0": np.array([tuple(x[2]) for x in ms]), "B1": np.array([tuple(x[3]) for x in ms]),
            "mr": np.array([x[0] in ("Middle", "Ring") for x in ms]), "F": F,
            "P0": np.array([tuple(x[2]) for x in palm]), "Q0": np.array([tuple(x[3]) for x in palm]),
            "bd": v_(base_d), "ax": np.array([tuple(a) for a in axes]), "o": v_(B.palm_point(ls, 0.0)), "r2": r2,
            "arm": (v_(arm[0]), v_(arm[1])), "head": (v_(head[0]), v_(head[1])), "his": (v_(B.head("Spine1")), v_(B.tail("Head"))),
            "W0": v_(W0), "H0": v_(H0), "w": w}


def _uap_cost(x, g, sub=1, near=None):
    """A frame's cost at places g (n x 3, along his fingers, out of his palm, toward the opening): the hand's own (n), and each
    finger's by state (states x n)."""
    UA = GRIP["cup"]["uap"]
    pw, pq, m1 = UA.get("pen_weight", 4.0), UA.get("pen_hard", 30.0), UA.get("pen_free_m", 0.001)
    mh = UA.get("pen_hard_m", 0.004)
    pc = lambda q_: pw * np.maximum(0.0, q_ - m1) + pq * np.maximum(0.0, q_ - mh)
    # (the move as made: by the seat's weight; the contact wanted by it too, the overlaps not)
    w_ = x["w"]
    off = (x["bd"][None] + g @ x["ax"]) * w_
    B0, B1, r2 = x["B0"], x["B1"], x["r2"]
    D = _seg_seg_np(x["P0"][None, :, None] + off[:, None, None], x["Q0"][None, :, None] + off[:, None, None], B0[None, None], B1[None, None])
    cost = pc(r2 - D.min(axis=(1, 2))) + 0.05 * np.linalg.norm(g, axis=1)
    hw = UA.get("seat_head_weight", 1.0)
    if hw > 0.0:
        a0, a1 = x["arm"][0][None] + 0.0 * off, x["arm"][1][None] + off
        cost = cost + hw * np.maximum(0.0, UA.get("seat_head_m", 0.15) - _seg_seg_np(a0, a1, x["head"][0][None], x["head"][1][None]))
        if UA.get("seat_his_m"):
            cost = cost + hw * np.maximum(0.0, UA["seat_his_m"] - _seg_seg_np(a0, a1, x["his"][0][None], x["his"][1][None]))
    fc = {}
    M0, M1 = B0[x["mr"]], B1[x["mr"]]
    d2 = M1 - M0
    for f, (P, Q) in x["F"].items():
        P, Q = P[::sub if f != "Thumb" else 1], Q[::sub if f != "Thumb" else 1]
        full_ = None
        if near is not None and f != "Thumb":
            # (only the curls within 4 states of where the finger is)
            lo_, hi_ = max(0, near[f] - 4), min(len(P), near[f] + 5)
            full_, P, Q = (len(P), lo_, hi_), P[lo_:hi_], Q[lo_:hi_]
        D = _seg_seg_np(P[:, None, :, None] + off[None, :, None, None], Q[:, None, :, None] + off[None, :, None, None],
                        B0[None, None, None], B1[None, None, None]).min(axis=(2, 3))
        if f == "Thumb":
            c = pc(r2 - D) + UA.get("thumb_weight", 0.00003) * np.abs(np.array(_UAP_THUMB))[:, None]
        else:
            st = np.array(_UAP_STATES[::sub])
            st = st if full_ is None else st[full_[1]:full_[2]]
            rest = UA.get("rest", {}).get(f, 1.0)
            c = pc(r2 - D) + UA.get("curl_weight", 0.0015) * np.abs(st - rest)[:, None]
        if f in ("Middle", "Ring"):
            tip = Q[:, 2][:, None] + off[None]
            tt = np.clip(((tip[:, :, None] - M0[None, None]) * d2[None, None]).sum(-1) / np.maximum((d2 * d2).sum(-1), 1e-12), 0, 1)
            dd = np.linalg.norm(tip[:, :, None] - M0[None, None] - d2[None, None] * tt[..., None], axis=-1).min(axis=2)
            c = c + w_ * UA.get("seat_tip_weight", 0.6) * np.maximum(0.0, dd - UA.get("tip_free_m", 0.020))
            u3 = ((tip - x["o"][None, None])[..., None, :] * x["ax"][None, None]).sum(-1)
            ip = np.linalg.norm(u3[..., :2] - np.array(UA["inside_at"])[None, None], axis=-1)
            c = c + w_ * UA.get("inside_weight", 1.0) * (np.maximum(0.0, ip - UA.get("inside_r_m", 0.015)) + np.maximum(0.0, np.abs(u3[..., 2]) - UA.get("inside_side_m", 0.025)))
        if full_ is not None:
            c9_ = np.full((full_[0], c.shape[1]), 9.0)
            c9_[full_[1]:full_[2]] = c
            c = c9_
        fc[f] = c
    return cost, fc


def _uap_viterbi(C, trs):
    N = len(C)
    acc, bk = C[0], []
    for i in range(1, N):
        c = acc[None] + (trs[i - 1] if isinstance(trs, list) else trs)
        j = c.argmin(axis=1)
        bk.append(j)
        acc = c[np.arange(len(j)), j] + C[i]
    k = int(acc.argmin())
    q = [k]
    for j in reversed(bk):
        k = int(j[k])
        q.append(k)
    return q[::-1]


def _uap_path2(fl, rec, init=None, stage="fine3"):
    """_uap_path2_one, from more than one start in the second pass (round 40: uap.starts, each the coarse stage with some of
    its weights changed), the least-cost of them kept."""
    UA = GRIP["cup"]["uap"]
    sts_ = UA.get("starts") if (init is None and getattr(fl, "_grip_raw2", None) is not None) else None
    if not sts_:
        return _uap_path2_one(fl, rec, init, stage)[1]
    best = None
    for k, st_ in enumerate([{}] + list(sts_)):
        E, out = _uap_path2_one(fl, rec, None, stage, st_)
        if os.environ.get("GRIP_DEBUG") == "4":
            print(f"UAPSTART {k} {st_} E {E:.3f}", flush=True)
        if best is None or E < best[0]:
            best = (E, out)
    return best[1]


def _uap_path2_one(fl, rec, init=None, stage="fine3", start=None):
    """The path of an underarm pass's seat through one run of frames (round 40): the places first on a coarse grid with each
    finger's best curl, then, the wrist's way through them eased, on a fine grid round it with the exact overlaps, and each
    finger's and the thumb's curls at their speeds on it. [(place, {finger: state})]."""
    UA = GRIP["cup"]["uap"]
    rate = UA.get("seat_rate_mps", GRIP["seat"].get("rate_mps", 0.35)) / fl.fps
    vmx = UA.get("wrist_mps", 0.95 * GRIP["seat"].get("wrist_vmax_mps", 1.15)) / fl.fps
    N = len(rec)
    fngs = list(rec[0]["F"])
    sts = {f: np.array(_UAP_THUMB if f == "Thumb" else _UAP_STATES) for f in fngs}
    mxs = {f: (UA.get("thumb_dps", 300.0) if f == "Thumb" else UA.get("finger_dps", 350.0) / max(UA["hook"])) * 0.9 / fl.fps for f in fngs}
    unit = {f: 1.0 if f != "Thumb" else 1.0 / 85.0 for f in fngs}
    trS = {}
    for f in fngs:
        dS = np.abs(sts[f][:, None] - sts[f][None])
        trS[f] = 0.002 * dS * unit[f] + 0.004 * (dS * unit[f]) ** 2 + UA.get("turn_hard", 1.5) * np.maximum(0.0, dS - mxs[f] - 1e-6) * unit[f]

    sw_ = UA.get("speed_weight", 6.0)

    def moves(Ga, Gb, i, ref=None):
        """transition costs between places of frame i (Ga) and i + 1 (Gb); ref: the eased path's own step of her wrist"""
        x, y = rec[i], rec[i + 1]
        wa = x["W0"] + x["w"] * (x["bd"] + Ga @ x["ax"])
        wb = y["W0"] + y["w"] * (y["bd"] + Gb @ y["ax"])
        step = wb[:, None] - wa[None]
        own = y["W0"] - x["W0"]
        st = np.linalg.norm(step - own, axis=-1)
        wv = np.linalg.norm(step, axis=-1)
        hv = np.linalg.norm(step - (y["H0"] - x["H0"])[None, None], axis=-1)
        go = np.linalg.norm(Gb[:, None] - Ga[None], axis=-1)
        c = 0.15 * go + 2.0 * go ** 2 + 4.0 * np.maximum(0.0, st - rate) + sw_ * np.maximum(0.0, wv - vmx) + sw_ * np.maximum(0.0, hv - vmx)
        if ref is not None:
            dv = np.linalg.norm(step - ref[None, None], axis=-1)
            c = c + UA.get("jitter_weight", 0.0) * dv + UA.get("jitter_sq", 0.0) * dv ** 2
        return c
    def ease(G, kw):
        if not kw or N < 3:
            return G
        ker = np.concatenate([np.arange(1, kw + 2), np.arange(kw, 0, -1)]).astype(float)
        ker /= ker.sum()
        Wp = np.array([x["W0"] + x["w"] * (x["bd"] + G[i] @ x["ax"]) for i, x in enumerate(rec)])
        Wq = np.pad(Wp, ((kw, kw), (0, 0)), mode="edge")
        Ws = np.stack([np.convolve(Wq[:, q], ker, mode="valid") for q in range(3)], axis=1)
        return np.array([np.linalg.lstsq(x["ax"].T, (Ws[i] - x["W0"]) / max(x["w"], 0.2) - x["bd"], rcond=None)[0] for i, x in enumerate(rec)])
    real_ = UA
    if start:
        GRIP["cup"]["uap"] = dict(UA, **start)
        UA = GRIP["cup"]["uap"]
    if init is None:
        # 1. coarse
        sub = 3
        ix = {f: (np.clip(np.arange(len(sts[f])) // sub, 0, len(sts[f][::sub]) - 2) if f != "Thumb" else None) for f in fngs}
        co = []
        for x in rec:
            c, fc = _uap_cost(x, _UAP_GRID, sub)
            fl_ = {}
            for f, v in fc.items():
                if f == "Thumb":
                    fl_[f] = v
                else:
                    u_ = (np.arange(len(sts[f])) - ix[f] * sub) / float(sub)
                    fl_[f] = v[ix[f]] * (1.0 - u_)[:, None] + v[ix[f] + 1] * u_[:, None]
            co.append((c, fl_))
        trP = [moves(_UAP_GRID, _UAP_GRID, i) for i in range(N - 1)]
        cur, path = None, None
        for it in range(UA.get("path_iters", 4)):
            tot = []
            for i, (c, fc) in enumerate(co):
                c = c.copy()
                for f in fngs:
                    F_ = fc[f] if cur is None else fc[f] + 1.0 * (np.maximum(0.0, np.abs(sts[f] - sts[f][cur[f][i]]) - 2 * mxs[f]) * unit[f])[:, None]
                    c = c + F_.min(axis=0)
                tot.append(c)
            path = _uap_viterbi(tot, trP)
            cur = {f: _uap_viterbi([co[i][1][f][:, path[i]] for i in range(N)], trS[f]) for f in fngs}
        G = np.array([_UAP_GRID[k] for k in path])

        G = ease(G, int(UA.get("seat_smooth_k", 2)))
    else:
        # (from an earlier plan: her wrist where it had it, on this pass's hand)
        G = np.array([np.linalg.lstsq(x["ax"].T, (init[i][2] - x["W0"]) / max(x["w"], 0.2) - x["bd"], rcond=None)[0] for i, x in enumerate(rec)])
        cur = {f: [int(np.argmin(np.abs(sts[f] - init[i][1].get(f, 1.0 if f != "Thumb" else 0.0)))) for i in range(N)] for f in fngs}
    GRIP["cup"]["uap"] = UA = real_
    # 2. fine, round the eased path, exact
    for n_, d_, kw in (UA.get(stage, {"fine3": [[5, 0.003, 1], [5, 0.002, 0]], "fine4": [[3, 0.002, 0]]}[stage]) if init is not None else
                       (UA.get("fine", [[5, 0.004, 1], [3, 0.0025, 1]]) if getattr(fl, "_grip_raw2", None) is not None else UA.get("fine1", [[3, 0.005, 1]]))):
        n_ = int(n_)
        r_ = (np.arange(n_) - (n_ - 1) / 2.0) * d_
        of = np.array([(a_, b_, c_) for a_ in r_ for b_ in r_ for c_ in r_])
        fi = [_uap_cost(x, G[i][None] + of, 1, {f: cur[f][i] for f in fngs}) for i, x in enumerate(rec)]
        for tl_ in UA.get("fine_tol", [2.0, 2.0]):
            # (each finger within tl_ of a frame's turn of where it is, then the curls again on the new places, in turn)
            tot = []
            for i, (c, fc) in enumerate(fi):
                c = c.copy()
                for f in fngs:
                    c = c + (fc[f] + UA.get("tol_hard", 1.0) * (np.maximum(0.0, np.abs(sts[f] - sts[f][cur[f][i]]) - tl_ * mxs[f] - 1e-6) * unit[f])[:, None]).min(axis=0)
                tot.append(c)
            Ge_ = ease(G, 2)
            Wp_ = np.array([x["W0"] + x["w"] * (x["bd"] + Ge_[i] @ x["ax"]) for i, x in enumerate(rec)])
            path = _uap_viterbi(tot, [moves(G[i][None] + of, G[i + 1][None] + of, i, Wp_[i + 1] - Wp_[i]) for i in range(N - 1)])
            cur = {f: _uap_viterbi([fi[i][1][f][:, path[i]] for i in range(N)], trS[f]) for f in fngs}
        G = ease(np.array([G[i] + of[path[i]] for i in range(N)]), int(kw))
    ex = [_uap_cost(x, G[i][None], 1) for i, x in enumerate(rec)]
    cur = {f: _uap_viterbi([ex[i][1][f][:, 0] for i in range(N)], trS[f]) for f in fngs}
    if os.environ.get("GRIP_DEBUG") == "4":
        pn = []
        for i, x in enumerate(rec):
            o_ = (x["bd"] + G[i] @ x["ax"]) * x["w"]
            pn.append(max(x["r2"] - _seg_seg_np((x["F"][f][0][cur[f][i]] + o_)[:, None], (x["F"][f][1][cur[f][i]] + o_)[:, None], x["B0"][None], x["B1"][None]).min() for f in fngs))
        pn = np.array(pn)
        print(f"UAPPATH2 N {N} planned pen over 4 mm {100 * (pn > 0.004).mean():.0f}% max {1000 * pn.max():.1f} mm", flush=True)
    E_ = sum(float(ex[i][0][0]) + sum(float(ex[i][1][f][cur[f][i], 0]) for f in fngs) for i in range(N)) + \
        sum(float(trS[f][cur[f][i + 1], cur[f][i]]) for f in fngs for i in range(N - 1))
    Ge_ = ease(G, 2)
    Wp_ = np.array([x["W0"] + x["w"] * (x["bd"] + Ge_[i] @ x["ax"]) for i, x in enumerate(rec)])
    E_ += sum(float(moves(G[i][None], G[i + 1][None], i, Wp_[i + 1] - Wp_[i])[0, 0]) for i in range(N - 1))
    return E_, [(G[i], {f: float(sts[f][cur[f][i]]) for f in fngs}, x["W0"] + x["w"] * (x["bd"] + G[i] @ x["ax"]), x["bd"] + G[i] @ x["ax"]) for i, x in enumerate(rec)]


def _uap_seat2(fl, key, t, rec):
    """An underarm pass's seat by its planned path (round 40; grip_plan): (offset, {finger: state})."""
    fr_ = int(round(t * fl.fps))
    if getattr(fl, "_grip_recording", False):
        fl._grip_raw.setdefault(("uap",) + key, {})[fr_] = rec
        c, fc = _uap_cost(rec, _UAP_GRID, 3)
        k = int((c + sum(v.min(axis=0) for v in fc.values())).argmin())
        return Vector(tuple(_UAP_GRID[k] @ rec["ax"])), {f: (float(_UAP_THUMB[int(v[:, k].argmin())]) if f == "Thumb" else float(_UAP_STATES[::3][int(v[:, k].argmin())])) for f, v in fc.items()}
    if getattr(fl, "_grip_raw2", None) is not None:
        fl._grip_raw2.setdefault(("uap",) + key, {})[fr_] = rec
    if getattr(fl, "_grip_raw3u", None) is not None:
        fl._grip_raw3u.setdefault(("uap",) + key, {})[fr_] = rec
    if (getattr(fl, "_grip_raw2", None) is not None or getattr(fl, "_grip_raw3u", None) is not None) and os.environ.get("GRIP_DEBUG") == "4":
        fl._grip_raw.setdefault(("uapdbg",) + key, {})[fr_] = rec
    pl = (getattr(fl, "_grip_plan", None) or {}).get(("uap",) + key, {}).get(fr_)
    if pl is None:
        return Vector(), {}
    return Vector(tuple(pl[0] @ rec["ax"])), pl[1]


def _top_pairs(ws, n=4):
    """The commonest (her finger, joint, his finger, joint) overlaps, with how many frames."""
    c = {}
    for w in ws:
        if w:
            c[str(tuple(w))] = c.get(str(tuple(w)), 0) + 1
    return sorted(c.items(), key=lambda kv: -kv[1])[:n]


def grip_plan(fl):
    """Round 39 (question 160): from one solve of the span's frames, each of her finger joints' curl as the grip wants it (the
    straightening off his hand in), the lower envelope that turns no faster than finger_dps either way: a finger that will
    need straightening starts before it does. And the upper envelopes of her hand's lift off his (lift_rate_mps) and of his
    hand's push off his body (body_clear_rate_mps)."""
    out = {}
    fr_all = list(fl._all_frames)
    L_ = GRIP["lookahead"]
    for key, fr in fl._grip_raw.items():
        if key[0] == "low":
            out[key] = _low_paths(fl, fr)
        elif key[0] == "uap":
            fs_ = sorted(fr)
            runs, o_ = [[fs_[0]]], {}
            for f in fs_[1:]:
                if f == runs[-1][-1] + 1:
                    runs[-1].append(f)
                else:
                    runs.append([f])
            for rn in runs:
                for f, v in zip(rn, (_uap_path2 if GRIP["cup"]["uap"].get("planner") == 2 else _uap_path)(fl, [fr[f] for f in rn])):
                    o_[f] = v
            out[key] = o_
        elif key[0] == "fing":
            R_ = GRIP["follow"]["finger_dps"] / fl.fps * L_.get("finger_share", 0.9)
            joints = sorted({k for v in fr.values() for k in v})
            tab = {f: {} for f in fr}
            for j in joints:
                # (a frame the hand isn't held says nothing)
                a = np.array([fr[f].get(j, 0.0) if f in fr else 1e6 for f in fr_all])
                for i in range(1, len(a)):
                    a[i] = min(a[i], a[i - 1] + R_)
                for i in range(len(a) - 2, -1, -1):
                    a[i] = min(a[i], a[i + 1] + R_)
                kw_ = int(L_.get("smooth_k", 0))
                if kw_:
                    # (and eased: the least within kw_ frames either way, then the mean of that over as many, which is never
                    # more curled than the plan, and starts and ends a straightening gradually)
                    held_ = np.array([f in fr for f in fr_all])
                    b_ = a.copy()
                    for i in np.nonzero(held_)[0]:
                        j0, j1 = max(0, i - kw_), min(len(a), i + kw_ + 1)
                        b_[i] = a[j0:j1][held_[j0:j1]].min()
                    c_ = b_.copy()
                    for i in np.nonzero(held_)[0]:
                        j0, j1 = max(0, i - kw_), min(len(a), i + kw_ + 1)
                        c_[i] = b_[j0:j1][held_[j0:j1]].mean()
                    a = c_
                for i, f in enumerate(fr_all):
                    if f in tab:
                        tab[f][j] = float(a[i])
            out[key] = tab
        else:
            R_ = (L_.get("lift_rate_mps", 0.25) if key[0] == "lift" else GRIP["cup"].get("body_clear_rate_mps", 0.15)) / fl.fps
            if key[0] == "front":
                R_ = GRIP["cup"]["front_clear"].get("rate_mps", 0.15) / fl.fps
            if key[0] in ("armout", "armup"):
                R_ = GRIP["cup"]["uap"]["arm_out" if key[0] == "armout" else "arm_up"].get("rate_mps", 0.12) / fl.fps
            a = np.array([fr.get(f, -1.0 if key[0] == "lift" else 0.0) for f in fr_all])
            for i in range(1, len(a)):
                a[i] = max(a[i], a[i - 1] - R_)
            for i in range(len(a) - 2, -1, -1):
                a[i] = max(a[i], a[i + 1] - R_)
            if key[0] in ("armout", "armup"):
                a = np.minimum(a, GRIP["cup"]["uap"]["arm_out" if key[0] == "armout" else "arm_up"].get("cap_m", 0.045))
            out[key] = {f: float(a[i]) for i, f in enumerate(fr_all)}
    fl._grip_plan = out


def grip_tuck(fl, t, tkw):
    """A tuck turn's raised hands (round 39; decisions 118): palm to palm as the dance has them, flat, both thumbs out of the
    way, nobody gripping; her hand moved off his palm, along his palm's normal, by the least that leaves no finger through a
    finger or a palm. tkw: {(lead, side, follow, side): weight}."""
    TK = (GRIP.get("cup") or {}).get("tuck_turn")
    if not TK or not tkw:
        return
    D = fl.dancers
    Bc = fl.cfg["body"]
    r2 = 2.0 * GRIP["checks"]["finger_r_m"]
    st = fl.__dict__.setdefault("_grip_tprev", {})
    fr_ = int(round(t * fl.fps))
    for (ln, ls, fn, fs), (w, kind) in sorted(tkw.items(), key=lambda kv: -kv[1][0]):
        ld, fd = D[ln], D[fn]
        B, Bf = ld.body, fd.body
        if kind == "tuck":
            _set_fingers(ld, ls, TK["lead"], w, Bc["curl_lead_conn"] if ld.role == "lead" else Bc["curl_follow_conn"])
            _set_fingers(fd, fs, TK["follow"], w, Bc["curl_follow_conn"] if fd.role == "follow" else Bc["curl_lead_conn"])
        n1b_ = B.palm(ls)[1]
        pu_ = getattr(fl, "_grip_updir", {}).get((ln, ls, fn, fs))
        nl_ = pu_[1] if pu_ is not None and abs(pu_[0] - t) < 1e-6 else n1b_
        xk_ = getattr(fl, "_grip_kind", {}).get((ln, ls, fn, fs))
        xk_ = xk_[3] if xk_ is not None and abs(xk_[0] - t) < 1e-6 else 1.0
        hs, hp = _segs(B, ls, _FING + ("Thumb",)), _palm_segs(B, ls)
        fs_, fp = _segs(Bf, fs, _FING + ("Thumb",)), _palm_segs(Bf, fs)
        r3 = TK.get("palm_gap_m", 0.026)

        def clr(dv):
            c_ = min(_seg_seg(a + dv, b + dv, c, e) for _f, _k, a, b in fs_ for _g, _j, c, e in hs + hp) - r2
            c_ = min(c_, min(_seg_seg(a + dv, b + dv, c, e) for _f, _k, a, b in fp for _g, _j, c, e in hs) - r2)
            return min(c_, min(_seg_seg(a + dv, b + dv, c, e) for _f, _k, a, b in fp for _g, _j, c, e in hp) - r3)
        # (palms flat on each other, as the dance has them: closer than its targets where they face, to palm_gap_m)
        up_ = -TK.get("close_m", 0.0) * DS.smoother((xk_ - 0.8) / 0.2) if kind == "tuck" and n1b_.dot(Bf.palm(fs)[1]) < -0.9 else 0.0
        up_ = round(up_ / 0.002) * 0.002
        while up_ < TK.get("max_m", 0.035) and clr(nl_ * up_) < -TK.get("tol_m", 0.002):
            up_ += 0.002
        if getattr(fl, "_grip_recording", False):
            fl._grip_raw.setdefault(("lift", "tuck", fn, fs), {})[fr_] = up_
        elif getattr(fl, "_grip_plan", None) is not None:
            up_ = max(up_, fl._grip_plan.get(("lift", "tuck", fn, fs), {}).get(fr_, -1.0))
        d_ = nl_ * (up_ * w)
        pv = st.get((fn, fs))
        mx = TK.get("rate_mps", 0.3) / fl.fps
        p0 = pv[1] if pv is not None and 0.0 < t - pv[0] <= 0.05 else Vector()
        if (d_ - p0).length > mx:
            d_ = p0 + (d_ - p0) * (mx / (d_ - p0).length)
        st[(fn, fs)] = (t, d_.copy())
        fl.__dict__.setdefault("_grip_arms", {})[(ln, ls)] = t
        fl.__dict__["_grip_arms"][(fn, fs)] = t
        if d_.length > 1e-5:
            Hm, W, E0, MA, MF, wr = _keep_arms(fd)[fs]
            H2 = Hm.copy()
            H2.translation = Hm.translation + d_
            _arm_back(Bf, fs, (H2, W + d_, E0, MA, MF, (0.0, 0.0, 0.0)), False, TK.get("wrist_fix_deg", 15.0), turn_at_wrist=True)
        if w < 0.999 or kind != "tuck":
            continue
        pen, worst = 0.0, None
        for _f, _k, a, b in _segs(Bf, fs, _FING + ("Thumb",)):
            for _g, _j, c, e in _segs(B, ls, _FING + ("Thumb",)):
                dd = r2 - _seg_seg(a, b, c, e)
                if dd > pen:
                    pen, worst = dd, (_f, _k, _g, _j)
        yl_, n1_, _t1 = B.palm(ls)
        yf_, n2_, _t2 = Bf.palm(fs)
        thp_ = max([r2 - _seg_seg(a, b, c, e) for _f, _k, a, b in _segs(Bf, fs, _FING + ("Thumb",)) for _g, _j, c, e in _palm_segs(B, ls)] +
                   [r2 - _seg_seg(a, b, c, e) for _f, _k, a, b in _palm_segs(Bf, fs) for _g, _j, c, e in _segs(B, ls, _FING + ("Thumb",))])
        fl.report.setdefault("grip_tuck_frames", {}).setdefault(f"{ln}:{ls}/{fn}:{fs}", {})[fr_] = {
            "pen": pen, "worst": worst, "palm_pen": max(0.0, thp_), "moved": d_.length, "facing": -n1_.dot(n2_),
            "palms": (B.palm_point(ls, 0.0) - Bf.palm_point(fs, 0.0)).length,
            "gap_n": (Bf.palm_point(fs, 0.0) - B.palm_point(ls, 0.0)).dot(n1_), "up": up_}
        if os.environ.get("GRIP_DEBUG") == "3":
            x_ = fl.report["grip_tuck_frames"][f"{ln}:{ls}/{fn}:{fs}"][fr_]
            rr_ = [float(L.r(t)[0]) for L in fl.plan.links if L.lead == ln and L.lside == ls and L.follow == fn and L.fside == fs] if hasattr(fl.plan, "links") else []
            print(f"TUCKDBG {ln}/{fn} t={t:.3f} b={fl.grid.beat_at(t):.2f} pen {pen:.4f} {worst} palm_pen {x_['palm_pen']:.4f} facing {x_['facing']:.2f} "
                  f"gap {x_['gap_n']:.3f} palms {x_['palms']:.3f} up {up_:.3f} his n ({n1_.x:.2f} {n1_.y:.2f} {n1_.z:.2f}) hers ({n2_.x:.2f} {n2_.y:.2f} {n2_.z:.2f})", flush=True)


_ARM_PHI = np.arange(-60.0, 60.1, 5.0)


def _chest_axes(d):
    """Her chest's up, right and forward (the shoulder check's): as the solve's report has them."""
    cl = getattr(d, "_chest_local", None)
    if cl is None:
        rs_ = d.body.rest
        hd_ = lambda b_: rs_[DB.bn(b_)].translation
        rt_ = (hd_("RightArm") - hd_("LeftArm")).normalized()
        up_ = hd_("Neck") - hd_("Hips")
        up_ = (up_ - rt_ * up_.dot(rt_)).normalized()
        R0_ = rs_[DB.bn("Spine2")].to_3x3().normalized().inverted()
        cl = d._chest_local = [R0_ @ up_, R0_ @ rt_, R0_ @ up_.cross(rt_)]
    R3_ = d.body.M("Spine2").to_3x3().normalized()
    return [tuple(R3_ @ v_) for v_ in cl]


def arms_record(fl, t, conn):
    """Round 40, the third look-ahead pass: each gripped arm as solved, and for each turn of its elbow about the shoulder-to-
    wrist line (_ARM_PHI) where the elbow is and how far the wrist would be past its range; the partner's chest and head."""
    ga_ = getattr(fl, "_grip_arms", {})
    part = {}
    for L, w in conn or []:
        if L.kind == "hand" and w > 0.05 and L.lead in fl.dancers and L.follow in fl.dancers:
            part[(L.lead, L.lside)] = L.follow
            part[(L.follow, L.fside)] = L.lead
            kd_ = getattr(fl, "_grip_kind", {}).get((L.lead, L.lside, L.follow, L.fside))
            if kd_ is not None and abs(kd_[0] - t) < 1e-6 and kd_[1] == "uap" and kd_[2] > 0.3:
                part[("uap", L.lead, L.lside)] = part[("uap", L.follow, L.fside)] = True
            if kd_ is not None and abs(kd_[0] - t) < 1e-6 and ((kd_[1] == "uap" and kd_[2] > 0.3) or (kd_[1] == "tuck" and len(kd_) > 3 and kd_[3] > 0.3)):
                part[("rai", L.lead, L.lside)] = part[("rai", L.follow, L.fside)] = True
    v_ = lambda a: np.array(tuple(a))
    fr_ = int(round(t * fl.fps))
    for (nm, s_), t_ in ga_.items():
        if nm not in fl.dancers or not (0.0 <= t - t_ <= GRIP["arms"].get("after_s", 0.5)):
            continue
        d = fl.dancers[nm]
        B = d.body
        S, E, W = B.head(f"{s_}Arm").copy(), B.head(f"{s_}ForeArm").copy(), B.head(f"{s_}Hand").copy()
        u = (W - S)
        if u.length < 1e-4:
            continue
        u = u.normalized()
        a_ = (E - S).dot(u)
        v0 = (E - S) - u * a_
        kp_ = _keep_arms(d)[s_]
        Es, ex = [], []
        for ph in _ARM_PHI:
            E1 = S + u * a_ + (Quaternion(u, math.radians(float(ph))) @ v0)
            _arm_back(B, s_, (kp_[0], kp_[1], E1, kp_[3], kp_[4]), False, 0.0)
            f, dv, _r = B.wrist_angles(s_)
            Es.append(v_(E1))
            ex.append(max(0.0, f - DB.WRIST["flex"], -f - DB.WRIST["ext"], dv - DB.WRIST["rad"], -dv - DB.WRIST["uln"]))
        _arm_back(B, s_, (kp_[0], kp_[1], E, kp_[3], kp_[4]), False, 0.0)
        rec = {"S": v_(S), "E": v_(E), "W": v_(W), "Es": np.array(Es), "ex": np.array(ex), "chest": np.array(_chest_axes(d)),
               "own": (v_(B.head("Head") + Vector((0, 0, 0.04))), v_(B.tail("Head") - Vector((0, 0, 0.06))))}
        rec["uap"] = bool(part.get(("uap", nm, s_)))
        rec["raised"] = bool(part.get(("rai", nm, s_)))
        pn = part.get((nm, s_))
        if pn:
            c_ = DB.capsules(fl.dancers[pn].body, fl.dancers[pn].dims)
            rec["partner"] = [(v_(c_[k][0]), v_(c_[k][1]), c_[k][2]) for k in ("torso", "head")]
            rec["arms"] = [(v_(c_[k][0]), v_(c_[k][1]), c_[k][2]) for k in ("LeftUpperArm", "RightUpperArm")]
        fl._grip_raw3.setdefault((nm, s_), {})[fr_] = rec


def arms_plan(fl):
    """Round 40: each gripped arm's elbow through its frames: the turn that keeps the shoulder and wrist in their ranges and the
    arm off the partner and off the dancer's own head, nearest where it is and turning slowly, and then one-frame kinks in its
    path eased."""
    import dance_audit as AU
    A_ = GRIP["arms"]
    out = {}
    phi = _ARM_PHI
    dP = np.abs(phi[:, None] - phi[None])
    tr = A_.get("turn_w", 0.0008) * dP + A_.get("turn_hard", 0.3) * np.maximum(0.0, dP - A_.get("turn_dpf", 10.0))
    for key, fr in fl._grip_raw3.items():
        nm, side = key
        fs_ = sorted(fr)
        runs = [[fs_[0]]]
        for f in fs_[1:]:
            if f == runs[-1][-1] + 1:
                runs[-1].append(f)
            else:
                runs.append([f])
        for rn in runs:
            R_ = [fr[f] for f in rn]
            N = len(R_)
            C = np.zeros((N, len(phi)))
            js, je, jw = (2, 3, 4) if side == "Right" else (5, 6, 7)
            ch = np.array([r["chest"] for r in R_])
            for q in range(len(phi)):
                k = np.zeros((N, 18, 3))
                k[:, (2, 3, 4, 5, 6, 7)] = 1.0
                k[:, js], k[:, je], k[:, jw] = [r["S"] for r in R_], [r["Es"][q] for r in R_], [r["W"] for r in R_]
                o_s, o_e, o_w = (5, 6, 7) if side == "Right" else (2, 3, 4)
                k[:, o_s], k[:, o_e], k[:, o_w] = k[:, js], k[:, js] + [0.0, 0.0, -0.3], k[:, js] + [0.1, 0.0, -0.5]
                a = AU.shoulder_angles(k, ch)["R" if side == "Right" else "L"]
                lim = np.array([next(l for top, l in AU.SHOULDER_BEHIND if e <= top) for e in a["elev"]])
                ov = np.maximum(0.0, a["behind"] - lim + A_.get("margin_deg", 1.0))
                tw = np.nan_to_num(a["twist"], nan=0.0)
                ov = np.minimum(ov, A_.get("cap_deg", 6.0))
                ov = ov + np.maximum(0.0, tw - AU.SHOULDER_ER + A_.get("margin_deg", 1.0)) + np.maximum(0.0, -tw - AU.SHOULDER_IR + A_.get("margin_deg", 1.0))
                ov = np.minimum(ov, A_.get("cap_deg", 6.0))
                C[:, q] += A_.get("shoulder_w", 0.01) * ov + A_.get("shoulder_flat", 0.02) * (ov > 0)
            for i, r in enumerate(R_):
                Es, S, W = r["Es"], r["S"], r["W"]
                if A_.get("up_w") and r["raised"]:
                    # (round 41c: in an underarm pass the elbow no higher over its shoulder than up_free_m: it stood 5 to 20 cm
                    # above the pre-grip solve's)
                    C[i] += A_["up_w"] * np.maximum(0.0, Es[:, 2] - S[2] - A_.get("up_free_m", 0.15))
                C[i] += A_.get("wrist_w", 0.1) * np.maximum(0.0, r["ex"] - (0.1 if r["uap"] else A_.get("wrist_free_deg", 0.1)))
                for c0, c1, rad in r.get("partner", []):
                    for P0, P1, ra in ((np.repeat(S[None], len(phi), 0), Es, DB.UPPER_ARM_R), (Es, np.repeat(W[None], len(phi), 0), 0.035)):
                        pen = rad + ra - _seg_seg_np(P0, P1, c0[None], c1[None])
                        C[i] += A_.get("partner_w", 3.0) * np.maximum(0.0, pen - A_.get("partner_free_m", 0.004))
                for c0, c1, rad in r.get("arms", []):
                    # (and off the partner's upper arms)
                    for P0, P1, ra in ((np.repeat(S[None], len(phi), 0), Es, DB.UPPER_ARM_R), (Es, np.repeat(W[None], len(phi), 0), 0.035)):
                        C[i] += A_.get("arms_w", 8.0) * np.maximum(0.0, rad + ra - _seg_seg_np(P0, P1, c0[None], c1[None]) - 0.004)
                pen = 0.09 + 0.035 - _seg_seg_np(Es, np.repeat(W[None], len(phi), 0), r["own"][0][None], r["own"][1][None])
                C[i] += A_.get("own_w", 1.0) * np.maximum(0.0, pen - A_.get("own_free_m", 0.0))
            if os.environ.get("ARMS_DEBUG") == f"{nm}:{side}":
                for i, r in enumerate(R_):
                    pe = np.zeros(len(phi)) - 9
                    for c0, c1, rad in r.get("partner", []):
                        for P0, P1, ra in ((np.repeat(r["S"][None], len(phi), 0), r["Es"], DB.UPPER_ARM_R), (r["Es"], np.repeat(r["W"][None], len(phi), 0), 0.035)):
                            pe = np.maximum(pe, rad + ra - _seg_seg_np(P0, P1, c0[None], c1[None]))
                    if pe[len(phi) // 2] > 0.0:
                        print(f"ARMSDBG {nm}:{side} f {rn[i]} b {fl.grid.beat_at(rn[i] / fl.fps):.2f} pen mm by turn {[int(1000 * x) for x in pe]} wrist past {[int(x) for x in r['ex']]} reach {np.linalg.norm(r['W'] - r['S']):.2f} elbow r {np.linalg.norm((r['E'] - r['S']) - (r['W'] - r['S']) * ((r['E'] - r['S']) @ (r['W'] - r['S'])) / ((r['W'] - r['S']) @ (r['W'] - r['S']))):.2f}", flush=True)
            C += A_.get("phi_w", 0.0002) * np.abs(phi)[None]
            q = _uap_viterbi([C[i] for i in range(N)], tr)
            ph = phi[q]
            ker = np.array([1.0, 2.0, 3.0, 2.0, 1.0]) / 9.0
            ph = np.convolve(np.pad(ph, 2, mode="edge"), ker, mode="valid") if N > 4 else ph

            def at(i, p_):
                S, W, E0 = R_[i]["S"], R_[i]["W"], R_[i]["E"]
                u = (W - S) / np.linalg.norm(W - S)
                a0 = (E0 - S) @ u
                v0 = E0 - S - u * a0
                c_, s_ = math.cos(math.radians(p_)), math.sin(math.radians(p_))
                return S + u * a0 + v0 * c_ + np.cross(u, v0) * s_
            E = np.array([at(i, ph[i]) for i in range(N)])
            # one-frame kinks: where a step is more than kink_m off its neighbours' mean, the path eased round it, the elbow kept
            # on its circle
            for _ in range(int(A_.get("kink_iters", 3))):
                d = np.diff(E, axis=0)
                if len(d) < 3:
                    break
                off = np.zeros(N)
                o_ = np.linalg.norm(d[1:-1] - (d[:-2] + d[2:]) / 2.0, axis=1)
                off[1:-2] = np.maximum(off[1:-2], o_)
                off[2:-1] = np.maximum(off[2:-1], o_)
                bad = off > A_.get("kink_m", 0.024)
                if not bad.any():
                    break
                wt = np.zeros(N)
                kw = int(A_.get("kink_k", 4))
                for i in np.nonzero(bad)[0]:
                    for j in range(max(0, i - kw), min(N, i + kw + 1)):
                        wt[j] = max(wt[j], 1.0 - abs(j - i) / float(kw + 1))
                Es_ = np.stack([np.convolve(np.pad(E[:, x] - np.array([r["S"][x] for r in R_]), 2, mode="edge"), ker, mode="valid") for x in range(3)], 1) + np.array([r["S"] for r in R_])
                # (not at a run's ends: the arm there is the dance's)
                edge = np.clip(np.minimum(np.arange(N), np.arange(N)[::-1]) / 2.0, 0.0, 1.0)
                for i in range(N):
                    T = E[i] + (Es_[i] - E[i]) * wt[i] * edge[i]
                    S, W, E0 = R_[i]["S"], R_[i]["W"], R_[i]["E"]
                    u = (W - S) / np.linalg.norm(W - S)
                    a0 = (E0 - S) @ u
                    rr = np.linalg.norm(E0 - S - u * a0)
                    v_ = T - S - u * ((T - S) @ u)
                    if np.linalg.norm(v_) > 1e-4:
                        E[i] = S + u * a0 + v_ / np.linalg.norm(v_) * rr
            for i, f in enumerate(rn):
                if np.linalg.norm(E[i] - R_[i]["E"]) > 5e-4:
                    out.setdefault(key, {})[f] = E[i]
    fl._arms_plan = out


def arms_apply(fl, t):
    """The planned elbows (round 40): the hand where it is, the elbow turned about the shoulder-to-wrist line to its place."""
    pl = getattr(fl, "_arms_plan", None)
    if not pl:
        return
    fr_ = int(round(t * fl.fps))
    for (nm, s_), tab in pl.items():
        e_ = tab.get(fr_)
        if e_ is None or nm not in fl.dancers:
            continue
        d = fl.dancers[nm]
        ow_ = d.state.get(f"pole_own_w_{s_}", 1.0) if d.state.get(f"pole_own_{s_}") == t else 0.0
        if ow_ >= 0.999:
            continue        # (round 41e: an arm the whip's hold has its own elbow place for)
        kp_ = _keep_arms(d)[s_]
        ev_ = Vector(tuple(e_))
        if ow_ > 0.0:
            ev_ = ev_.lerp(d.body.head(f"{s_}ForeArm"), ow_)
        _arm_back(d.body, s_, (kp_[0], kp_[1], ev_, kp_[3], kp_[4]), False, 0.0)


def wrist_last(fl, t):
    """Round 39: last, a held hand whose wrist is still past its range turned back toward it about the wrist (by up to
    wrist_last_deg), the elbow where it is."""
    if GRIP is None or not GRIP.get("wrist_last_deg"):
        return
    ga_ = getattr(fl, "_grip_arms", {})
    cap_ = fl.__dict__.setdefault("_wrist_last", {})   # (the turn allowed, growing by wrist_last_dpf a frame while it's needed)
    for (nm, s_), t_ in ga_.items():
        if abs(t - t_) > 1e-6 or nm not in fl.dancers:
            continue
        d = fl.dancers[nm]
        if d.state.get(f"wrist_own_{s_}") == t:
            continue        # (a palm laid on a palm has its own range: round 41i)
        B = d.body
        fa_, da_, _r = B.wrist_angles(s_)
        if fa_ > DB.WRIST["flex"] or -fa_ > DB.WRIST["ext"] or da_ > DB.WRIST["rad"] or -da_ > DB.WRIST["uln"]:
            kp_ = _keep_arms(d)[s_]
            pc_ = cap_.get((nm, s_))
            up_ = GRIP.get("wrist_last_dpf", 4.0)
            al_ = min(GRIP["wrist_last_deg"], (pc_[1] if pc_ is not None and 0.0 < t - pc_[0] <= 0.05 else 0.0) + up_)
            cap_[(nm, s_)] = (t, al_)
            if os.environ.get("GRIP_DEBUG") in ("4", "6") and getattr(fl, "_grip_plan", None) is not None:
                print(f"WRISTLAST {nm}:{s_} f {int(round(t * fl.fps))} b {fl.grid.beat_at(t):.2f} flex {fa_:.1f} dev {da_:.1f} allowed {al_:.0f} arms {getattr(fl, '_arms_plan', None) is not None}", flush=True)
            _arm_back(B, s_, (kp_[0], kp_[1], kp_[2], kp_[3], kp_[4], (0.0, 0.0, 0.0)), False, al_, turn_at_wrist=True)


def _closed_iv(fl, L):
    """The closed hold's keys of a link (round 42): [(beat it starts, beat it is all there, beat it starts to go, beat it is gone)]."""
    tab = fl.__dict__.setdefault("_closed_ivs", {})
    iv = tab.get(id(L))
    if iv is None:
        k_ = sorted(((float(a), float(np.atleast_1d(v)[0])) for a, v in L.w.k), key=lambda x: x[0])
        iv = []
        for i in range(len(k_) - 1):
            if k_[i][1] <= 0.001 and k_[i + 1][1] >= 0.999:
                off_ = next((j for j in range(i + 1, len(k_) - 1) if k_[j][1] >= 0.999 and k_[j + 1][1] <= 0.5), None)
                iv.append((fl.grid.beat_at(k_[i][0]), fl.grid.beat_at(k_[i + 1][0]),
                           fl.grid.beat_at(k_[off_][0]) if off_ is not None else 1e9,
                           fl.grid.beat_at(k_[off_ + 1][0]) if off_ is not None else 1e9))
        tab[id(L)] = iv
    return iv


def _way_bump(x, r):
    return DS.smoother((x - r[0]) / max(r[1] - r[0], 1e-6)) * (1.0 - DS.smoother((x - r[2]) / max(r[3] - r[2], 1e-6)))


def _hand_ang(B, l, f):
    """His right hand's attitude in her chest's level frame (l her left, f ahead): azimuth of the fingers from straight back (-f) toward her left,
    their pitch (up +), and the palm's roll about them (0 toward her left, 90 down, 180 toward her right, degrees, -60 to 300)."""
    y, n, _t = B.palm("Right")
    az = math.degrees(math.atan2(y.dot(l), -y.dot(f)))
    p = math.degrees(math.asin(max(-1.0, min(1.0, y.z))))
    e1 = l - y * l.dot(y)
    e1 = e1.normalized() if e1.length > 1e-6 else Vector((1.0, 0.0, 0.0))
    e2 = y.cross(e1)
    e2 = e2 if e2.z < 0.0 else -e2
    r = math.degrees(math.atan2(n.dot(e2), n.dot(e1))) % 360.0
    return az, p, (r if r < 300.0 else r - 360.0)


def _hand_yn(az, p, r, l, f):
    """The fingers' direction and the palm's normal (world) for an attitude of _hand_ang."""
    az, p, r = math.radians(az), math.radians(p), math.radians(r)
    y = (l * math.sin(az) - f * math.cos(az)) * math.cos(p) + Vector((0.0, 0.0, 1.0)) * math.sin(p)
    e1 = l - y * l.dot(y)
    e1 = e1.normalized() if e1.length > 1e-6 else Vector((1.0, 0.0, 0.0))
    e2 = y.cross(e1)
    e2 = e2 if e2.z < 0.0 else -e2
    return y.normalized(), (e1 * math.cos(r) + e2 * math.sin(r)).normalized()


def _hand_R(B, y, n):
    """The right hand bone's world orientation (3x3) with the fingers along y and the palm's normal n."""
    n = (n - y * n.dot(y)).normalized()
    t = y.cross(n)
    _rel, n_loc, t_loc = B.hand_axes("Right")
    W = Matrix((y, n, t)).transposed()
    Ll = Matrix((Vector((0.0, 1.0, 0.0)), n_loc, t_loc)).transposed()
    return W @ Ll.transposed()


def whip_way(fl, t, plan=True):
    """Round 42: his right hand's way into and out of the whip's closed hold, low and round her side under her arm (it went through her
    upper arm at shoulder height). Two parts, because the lean goes between: with plan (before the lean) where his hand goes and how it is
    turned, from the dance's own arm: the hand taken down, by beats about the hold's on, to a height in her chest's frame where it is
    higher (never past a share of his arm), and turned in ONE smooth turn from where it is when the window opens (its attitude in her
    chest's frame kept from there; the installed reach flips the palm out and back) to the hold's attitude, level until it reaches her
    back; on the way out, a drop and a move out from her side. Without (after the lean): his arm solved to that hand, so the hand is the
    same with and without the lean, the forearm's twist following the palm; and his thumb folded along his index finger, opened when the
    hand is on her back (the thumb left along it where it would be in her). Only his right arm and thumb are touched, in the last pass."""
    C = (((GRIP or {}).get("cup") or {}).get("back_hand") or {}).get("way")
    if not C:
        return
    b = fl.grid.beat_at(t)
    pl = fl.__dict__.setdefault("_way_plan", {})
    st = fl.__dict__.setdefault("_way_start", {})
    T = C["turn_to"]
    if plan:
        pl.clear()
    for L in fl.plan.links:
        if L.kind != "closed" or L.lead not in fl.dancers or L.follow not in fl.dancers:
            continue
        for ki, iv in enumerate(_closed_iv(fl, L)):
            on, off = iv[1], iv[2]
            if not (on - 3.0 < b < (off if off < 1e8 else on + 3.0) + 3.0):
                continue
            x_ = b - on
            y_ = b - (off if off < 1e8 else 1e9)
            w_in, w_out = _way_bump(x_, C["down_in"]), _way_bump(y_, C["down_out"])
            t_w = max(_way_bump(x_, C["thumb_in"]), _way_bump(y_, C["thumb_out"]))
            # (the thumb kept along the index through the hold where the config lists the couple: where open it is in her skin)
            if any(q[0] == L.lead and q[1] == L.follow and abs(q[2] - on) < 2.0 for q in C.get("thumb_shut") or ()) and x_ > C["thumb_in"][1]:
                t_w = 1.0 if y_ < 0.0 else max(t_w, _way_bump(y_, C["thumb_out"])) if y_ < C["thumb_out"][3] else 0.0
            turning = T["from"] <= x_ <= T["to_end"]
            key = (id(L), ki)
            if plan and x_ < T["from"] - 1e-9:
                st.pop(key, None)
            if max(w_in, w_out, t_w) <= 1e-6 and not turning:
                continue
            ld, fd = fl.dancers[L.lead], fl.dancers[L.follow]
            B = ld.body
            if plan:
                o, _l, _f = _chest_frame(fd)
                W = B.head("RightHand")
                S = B.head("RightArm")
                A = ld.dims["arm"]
                e_ = C["z_e"]
                q_ = (W - o).z - C["z_in"]
                d = -Vector((0.0, 0.0, 1.0)) * (0.5 * (q_ + math.sqrt(q_ * q_ + e_ * e_)) * w_in + C["down_out_m"] * w_out)
                if C.get("side_in_m"):
                    # (on the way in, out from her ribs while the fingers come along her side)
                    d = d + _l * (C["side_in_m"] * _way_bump(x_, C["side_in"]))
                if C.get("side_out_m"):
                    # (on the way out, out from her side while he comes round it)
                    d = d + _l * (C["side_out_m"] * _way_bump(y_, C["side_out"]))
                soft_, lim_ = C["reach_soft"] * A, C["reach_max"] * A
                if (W + d - S).length > soft_ > (W - S).length:
                    r_, k_ = (W + d - S).length, lim_ - soft_
                    tgt_ = soft_ + k_ * math.tanh((r_ - soft_) / k_)
                    lo_, hi_ = 0.0, 1.0
                    for _ in range(24):
                        m_ = 0.5 * (lo_ + hi_)
                        if (W + d * m_ - S).length > tgt_:
                            hi_ = m_
                        else:
                            lo_ = m_
                    d = d * lo_
                if not turning and d.length <= 1e-5:
                    continue
                k = _keep_arms(ld)["Right"]
                Hm = B.M("RightHand").copy()
                tw_ = 0.0
                if turning:
                    if key not in st:
                        st[key] = _hand_ang(B, _l, _f)
                    a0, p0, r0 = st[key]
                    sx = lambda r_: DS.smoother((x_ - r_[0]) / max(r_[1] - r_[0], 1e-6))
                    az = a0 + (T["az_mid"] - a0) * sx(T["az_mid_b"]) + (T["az"] - T["az_mid"]) * sx(T["az_b"])
                    pt = p0 + (T["pitch_mid"] - p0) * sx(T["level_b"]) + (T["pitch"] - T["pitch_mid"]) * sx(T["pitch_b"])
                    rl = r0 + (T["roll_mid"] - r0) * sx(T["roll_mid_b"]) + (T["roll"] - T["roll_mid"]) * sx(T["roll_b"])
                    v_ = DS.smoother((x_ - T["join_b"][0]) / (T["join_b"][1] - T["join_b"][0]))
                    yw, nw = _hand_yn(az, pt, rl, _l, _f)
                    Rw = _hand_R(B, yw, nw)
                    qi = Hm.to_3x3().normalized().to_quaternion()
                    qq = Rw.to_quaternion().slerp(qi, v_)
                    Hm = qq.to_matrix().to_4x4()
                    Hm.translation = B.head("RightHand")
                    tw_ = DS.smoother((x_ - T["from"]) / 0.4) * (1.0 - v_)
                saved = {n_: B.basis[DB.bn(n_)].copy() for n_ in ("RightShoulder", "RightArm", "RightForeArm", "RightHand")}
                W1 = k[1] + d
                de_ = d * C["el"] - Vector((0.0, 0.0, 1.0)) * (C.get("el_down", 0.0) * w_in)
                _way_arm(B, Hm, W1, k, de_, tw_)
                used, wr0_ = 0.0, tuple(round(x) for x in B.wrist_angles("Right")[:2])
                pl[key] = (B.M("RightHand").copy(), B.head("RightHand").copy(), de_.copy(), tw_)
                for n_, m_ in saved.items():
                    B.basis[DB.bn(n_)] = m_
                B._dirty(DB.bn("RightShoulder"))
                continue
            if key in pl:
                Hm, W1, de_, tw_ = pl[key]
                k = _keep_arms(ld)["Right"]
                _way_arm(B, Hm, W1, k, de_, tw_)
                fl.__dict__.setdefault("_way_wr", {})[(L.lead, round(t * fl.fps))] = tuple(round(x) for x in B.wrist_angles("Right")[:2])
                wl, used = C["wlim"], 0.0
                for _ in range(4):
                    fx_, dv_, _r = B.wrist_angles("Right")
                    fc = max(-wl["ext"], min(wl["flex"], fx_))
                    dc = max(-wl["uln"], min(wl["rad"], dv_))
                    if abs(fc - fx_) < 0.05 and abs(dc - dv_) < 0.05:
                        break
                    y0, n0, t0, _R0 = B.neutral("Right")
                    y = B.palm("Right")[0]
                    yt = (y0 + n0 * math.tan(math.radians(fc)) + t0 * math.tan(math.radians(dc))).normalized()
                    q = y.rotation_difference(yt)
                    room = math.radians(C["turn"]) - used
                    if room <= 1e-4:
                        break
                    if q.angle > room:
                        q = Quaternion().slerp(q, room / q.angle)
                    used += q.angle
                    P = B.head("RightHand")
                    Hm = Matrix.Translation(P) @ q.to_matrix().to_4x4() @ Matrix.Translation(-P) @ B.M("RightHand")
                    _way_arm(B, Hm, P, k, de_, tw_)
                fl.__dict__.setdefault("_way_dbg", {})[(L.lead, round(t * fl.fps))] = (math.degrees(used), tw_, fl._way_wr[(L.lead, round(t * fl.fps))])
            if t_w > 1e-6:
                for n, qa in C["thumb"].items():
                    bn_ = DB.bn(n)
                    m = B.basis[bn_]
                    mm = m.to_quaternion().slerp(Quaternion(qa), t_w).to_matrix().to_4x4()
                    mm.translation = m.translation
                    B.basis[bn_] = mm
                    B._dirty(bn_)


def _way_arm(B, Hm, W1, k, de, tw):
    """His right arm solved to the hand Hm at wrist W1 (as _arm_back), the forearm's own twist turned by tw (0 to 1) to the palm's."""
    _arm_back(B, "Right", (Hm, W1, k[2] + de, k[3], k[4], k[5]), False, 0.0)
    if tw > 1e-6:
        fa = DB.bn("RightForeArm")
        a = B.M(fa).col[1].xyz.normalized()
        _y0, n0, _t0, _R0 = B.neutral("Right")
        nd = B.palm("Right")[1]
        p0 = n0 - a * n0.dot(a)
        p1 = nd - a * nd.dot(a)
        if p0.length > 1e-6 and p1.length > 1e-6:
            ang = p0.angle(p1)
            if p0.cross(p1).dot(a) < 0:
                ang = -ang
            M_ = B.M("RightHand").copy()
            B.basis[fa] = B.basis[fa] @ Matrix.Rotation(ang * tw, 4, "Y")
            B._dirty(fa)
            M2 = Hm.copy()
            M2.translation = B.tail("RightForeArm")
            B.set_M("RightHand", M2)


def _lean_weight(L, b):
    """How much the lead of the closed hold L leans at beat b (the whispers' own ramp), 0 where he doesn't."""
    w = 0.0
    for E in WHISPERS:
        if E["lead"] == L.lead and E.get("follow", L.follow) == L.follow and E["in"][0] < b < E["out"][1]:
            w = max(w, _ramp_w(b, E["in"][0], E["in"][1], E["out"][0], E["out"][1]))
    return w


_HERS = ("Index", "Middle", "Ring", "Pinky")


def lean_hand_dist(B, Bf):
    """The distances (m) of her left palm's middle and each finger's joints and tip to his right upper arm's and forearm's bones."""
    a0, a1, a2 = B.head("RightArm"), B.head("RightForeArm"), B.head("RightHand")
    out = []
    for p in [Bf.palm_point("Left")] + [q for f_ in _HERS for q in (Bf.head(f"LeftHand{f_}2"), Bf.head(f"LeftHand{f_}3"), Bf.tail(f"LeftHand{f_}3"))]:
        out.append(min(_seg_d(p, a0, a1), _seg_d(p, a1, a2)))
    return out


def lean_swivel(fl, t, plan=True):
    """Round 42: while a lead leans, his right elbow turned about the line from his shoulder to his wrist (the hand, its turn and everything
    of hers as they are) to where his arm lies under her hand as it does without the lean: the swivel that keeps her palm and her fingers as
    far from his arm's bones as they were before he leaned, the least that does it; eased in and out with the lean, and from frame to frame.
    Two parts, as whip_way: the distances taken before the lean, the swivel after it."""
    C = ((((GRIP or {}).get("cup") or {}).get("back_hand") or {}).get("way") or {}).get("swivel")
    if not C:
        return
    st = fl.__dict__.setdefault("_swv42", {})
    b = fl.grid.beat_at(t)
    for L in fl.plan.links:
        if L.kind != "closed" or L.lead not in fl.dancers or L.follow not in fl.dancers:
            continue
        key = id(L)
        w = _lean_weight(L, b)
        if w <= 1e-4:
            st.pop((key, "th"), None)
            continue
        B, Bf = fl.dancers[L.lead].body, fl.dancers[L.follow].body
        if plan:
            st[(key, "d0")] = (t, lean_hand_dist(B, Bf))
            continue
        d0 = st.get((key, "d0"))
        if d0 is None or abs(d0[0] - t) > 1e-6:
            continue
        kp_ = _keep_arms(fl.dancers[L.lead])["Right"]
        S, W, E0 = B.head("RightArm"), B.head("RightHand"), B.head("RightForeArm")
        u = (W - S).normalized()
        e0 = (E0 - S) - u * (E0 - S).dot(u)
        c0 = S + u * (E0 - S).dot(u)
        e1 = u.cross(e0.normalized()) if e0.length > 1e-4 else None
        if e1 is None:
            continue
        pts = [Bf.palm_point("Left")] + [q for f_ in _HERS for q in (Bf.head(f"LeftHand{f_}2"), Bf.head(f"LeftHand{f_}3"), Bf.tail(f"LeftHand{f_}3"))]
        safe = C["safe_m"]

        def cost(th):
            E = c0 + e0 * math.cos(th) + e1 * e0.length * math.sin(th)
            j_ = 0.0
            for p, x in zip(pts, d0[1]):
                h_ = max(0.0, min(x, safe) - min(_seg_d(p, S, E), _seg_d(p, E, W)))
                j_ += h_ * h_
            return 1e4 * j_ + C["lam"] * math.degrees(th) ** 2
        # (a local descent from the last frame's angle, no more than rate degrees a frame, so it can't hop between two best angles)
        pv = st.get((key, "th"))
        th = pv[1] if pv is not None and 0.0 < t - pv[0] <= 0.05 else 0.0
        mx = math.radians(C["rate_deg"])
        ct = cost(th)
        for step_ in (mx, mx / 2.0, mx / 4.0):
            for sg_ in (1.0, -1.0):
                c_ = max(-math.radians(C["max_deg"]), min(math.radians(C["max_deg"]), th + sg_ * step_))
                if abs(c_ - (pv[1] if pv is not None and 0.0 < t - pv[0] <= 0.05 else 0.0)) <= mx + 1e-9:
                    v_ = cost(c_)
                    if v_ < ct - 1e-9:
                        ct, th = v_, c_
        st[(key, "th")] = (t, th)
        fl.__dict__.setdefault("_swv42_dbg", {})[(L.lead, round(t * fl.fps))] = (round(math.degrees(th), 1), round(float(w), 2))
        th = th * DS.smoother(min(1.0, w / 0.3))
        E = c0 + e0 * math.cos(th) + e1 * e0.length * math.sin(th)
        _arm_back(B, "Right", (kp_[0], W, E, kp_[3], kp_[4], kp_[5]), False, 0.0)


def _grid_at(tab, x):
    """A value of a table on an even grid ([[x, v], ...], zero outside), as a Catmull-Rom curve."""
    if len(tab) < 4 or x <= tab[0][0] or x >= tab[-1][0]:
        return 0.0
    h = (tab[-1][0] - tab[0][0]) / (len(tab) - 1)
    q = (x - tab[0][0]) / h
    i = int(q)
    u = q - i
    v = lambda k: tab[max(0, min(len(tab) - 1, k))][1]
    p0, p1, p2, p3 = v(i - 1), v(i), v(i + 1), v(i + 2)
    return max(0.0, 0.5 * ((2.0 * p1) + (-p0 + p2) * u + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * u * u + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * u ** 3))


def her_hand(fl, t):
    """Round 42: her left hand laid on his upper arm's sleeve in the whip's hold: the fingers straight along it (absolute flexion per joint,
    knuckle first, degrees; minus straightens past the rest), and the wrist lifted out from his arm's line by up to lift (m), by beats
    about the hold's on (and off). Before the lean, from his arm as the dance has it; the lean never changes it."""
    C = (((GRIP or {}).get("cup") or {}).get("back_hand") or {}).get("her_hand")
    if not C:
        return
    b = fl.grid.beat_at(t)
    for L in fl.plan.links:
        if L.kind != "closed" or L.lead not in fl.dancers or L.follow not in fl.dancers:
            continue
        for iv in _closed_iv(fl, L):
            on, off = iv[1], iv[2]
            if not (on - 3.0 < b < (off if off < 1e8 else on + 3.0) + 3.0):
                continue
            x_ = b - on
            r_ = C["fin"]
            if any(q[0] == L.lead and q[1] == L.follow and abs(q[2] - on) < 2.0 for q in C.get("fin_late") or ()):
                r_ = C["fin_late_b"]
            w = DS.smoother((x_ - r_[0]) / max(r_[1] - r_[0], 1e-6)) * (
                1.0 - DS.smoother((b - (off if off < 1e8 else on + 99.0) - r_[2]) / max(r_[3] - r_[2], 1e-6)))
            ld, fd = fl.dancers[L.lead], fl.dancers[L.follow]
            B = fd.body
            fsc_ = next((q[3] for q in C.get("fin_scale") or () if q[0] == L.lead and q[1] == L.follow and abs(q[2] - on) < 2.0), 1.0)
            for f_, dg in (C["deg"].items() if w > 1e-6 else ()):
                dg = [x * fsc_ for x in dg]
                for k in (1, 2, 3):
                    bn_ = DB.bn(f"LeftHand{f_}{k}")
                    m = B.basis[bn_]
                    mm = m.to_quaternion().slerp(DB.flex_matrix("Left", f_, dg[k - 1]).to_quaternion(), w).to_matrix().to_4x4()
                    mm.translation = m.translation
                    B.basis[bn_] = mm
                    B._dirty(bn_)
            lf = 0.0
            for x in C.get("lift") or ():      # [lead, follow, beat of the hold's on, m, [from, to, from, to] in beats about the on]
                if x[0] == L.lead and x[1] == L.follow and abs(x[2] - on) < 2.0:
                    lf = max(lf, x[3] * _way_bump(x_, x[4]))
            for x in C.get("lift_tab") or ():      # [lead, follow, beat of the on, [[beats about the on, m], ...] on an even grid]
                if x[0] == L.lead and x[1] == L.follow and abs(x[2] - on) < 2.0:
                    lf = max(lf, _grid_at(x[3], x_))
            if lf > 1e-5:
                a0, a1 = ld.body.head("RightArm"), ld.body.head("RightForeArm")
                u = (a1 - a0).normalized()
                v = B.palm_point("Left") - a0
                r = v - u * v.dot(u)
                if r.length > 1e-5:
                    k = _keep_arms(fd)["Left"]
                    _arm_back(B, "Left", (k[0], k[1] + r.normalized() * lf, k[2], k[3], k[4], k[5]), False, 0.0)


def back_fingers(fl, t):
    """Round 41g: his fingers laid on her back in the whip's closed hold: each one's knuckle straightened or bent, by the hold's weight and
    a few degrees a frame, until its nearest joint or tip is a finger's thickness off her clothes (by rays straight ahead in her chest's
    frame); the hand itself isn't moved."""
    BH_ = GRIP["cup"]["back_hand"]
    FF_ = BH_["finger_fit"]          # {"off_m": a finger's bone off the cloth, "ext": most straightened, "flex": most bent (deg), "step": a frame}
    st = fl.__dict__.setdefault("_bfing", {})
    for (ln, fn), curve in fl._whip_pairs.items():
        w = DS.smoother(min(1.0, fl._pose_w(curve, t, half=0.45) / 0.9))
        if w <= 0.02 or ln not in fl.dancers or fn not in fl.dancers:
            for f_ in _FING:
                st.pop((ln, f_), None)
            continue
        ld, fd = fl.dancers[ln], fl.dancers[fn]
        B = ld.body
        trees = fl._mesh_trees(fd, t)
        if not trees:
            continue
        f9 = _chest_frame(fd)[2]

        def clear(f_):
            best = None
            for p_ in (B.head(f"RightHand{f_}2"), B.head(f"RightHand{f_}3"), B.tail(f"RightHand{f_}3")):
                hit = None
                for bv, _mw, _mi in trees:
                    h_ = bv.ray_cast(p_ - f9 * 0.4, f9, 0.8)
                    if h_[0] is not None and (hit is None or h_[3] < hit[0]):
                        hit = (h_[3], h_[1])
                if hit is not None:
                    c_ = (hit[0] - 0.4) * max(0.35, abs(hit[1].dot(f9)))
                    best = c_ if best is None else min(best, c_)
            return best
        for f_ in _FING:
            b1 = DB.bn(f"RightHand{f_}1")
            base = B.basis[b1].copy()
            pv = st.get((ln, f_))
            d0 = pv[1] if pv is not None and 0.0 < t - pv[0] <= 0.05 else 0.0
            d_ = d0
            for _ in range(5):
                B.basis[b1] = base @ DB.flex_matrix("Right", f_, d_ * w)
                B._dirty(b1)
                c_ = clear(f_)
                if c_ is None or abs(c_ - FF_["off_m"]) < 0.001:
                    break
                d_ = max(-FF_["ext"], min(FF_["flex"], d_ + (c_ - FF_["off_m"]) / 0.065 * 57.3 * 0.8))
            d_ = d0 + max(-FF_["step"], min(FF_["step"], d_ - d0))
            B.basis[b1] = base @ DB.flex_matrix("Right", f_, d_ * w)
            B._dirty(b1)
            st[(ln, f_)] = (t, d_)


def cup_meet(fl, t):
    """Round 41e: in the whip's closed hold his left hand comes up to her fingers (the joined hands' own meeting, her hand left where the
    arm wants it): moved, never turned, by the vector from the nearest of his fingers to her middle or ring finger, less the skin's
    distance, low-passed; by the hold's weight; the hand's own speed kept."""
    C_ = GRIP["cup"]["meet"]
    st = fl.__dict__.setdefault("_cup_meet", {})
    for (ln, fn), curve in (fl._whip_pairs or {}).items():
        w = DS.smoother(min(1.0, fl._pose_w(curve, t, half=0.4) / 0.6))
        key = (ln, fn)
        if w <= 1e-3 or ln not in fl.dancers or fn not in fl.dancers:
            st.pop(key, None)
            continue
        B, Bf = fl.dancers[ln].body, fl.dancers[fn].body
        hers = [(a, b) for f_ in ("Middle", "Ring") for _k, _g, a, b in _segs(Bf, "Right", (f_,))]
        GTm9_ = ((GRIP.get("hold_table") or {}).get("grip_turn") or {})
        if GTm9_.get("meet_ref"):
            # (stage 6 step 6, meet_ref: where the grip turned her hand this frame, his hand meets her fingers as the table had her hand (the
            # reference solve's, his_ref_arm), her fingers carried from her played hand onto it; nowhere else)
            S9m_ = (fl.__dict__.get("_ht_state") or {}).get((ln, "Left", fn, "Right"))
            R9m_ = (fl.__dict__.get("_gt_ref_hand") or {}).get((fn, "Right"))
            if S9m_ is not None and abs(S9m_.get("t", -1.0) - t) < 1e-6 and (S9m_.get("gt_off") is not None or (GTm9_.get("meet_ref_any") and S9m_.get("gt_moved"))) and R9m_ is not None and abs(R9m_[0] - t) < 1e-6:
                Z9m_ = R9m_[1] @ Bf.M("RightHand").inverted()
                hers = [(tuple(Z9m_ @ Vector(tuple(a))), tuple(Z9m_ @ Vector(tuple(b)))) for a, b in hers]
        RF9m_ = (fl.__dict__.get("_gt_his_ref_fing") or {}).get((ln, "Left")) if (GTm9_.get("meet_ref") and (GTm9_.get("cup_open") or {}).get("meet_ref", True)) else None
        sv9m_ = {}
        if RF9m_ is not None and abs(RF9m_[0] - t) < 1e-6 and RF9m_[1]:
            # (stage 6 step 10, E26: his fingers read as the table had them, before cup_open loosened them for her turned hand)
            for bb9m_, m9m_ in RF9m_[1].items():
                sv9m_[bb9m_] = B.basis[bb9m_].copy()
                B.basis[bb9m_] = m9m_
                B._dirty(bb9m_)
        his = [(a, b) for f_ in _FING for _k, _g, a, b in _segs(B, "Left", (f_,))]
        for bb9m_, m9m_ in sv9m_.items():
            B.basis[bb9m_] = m9m_
            B._dirty(bb9m_)
        best = None
        for a0, a1 in his:
            for b0, b1 in hers:
                d_, pa, pb = DB.seg_closest(np.array(a0), np.array(a1), np.array(b0), np.array(b1))
                if best is None or d_ < best[0]:
                    best = (d_, pa, pb)
        s_ = Vector((0.0, 0.0, 0.0))
        if best is not None and best[0] < C_["far_m"]:
            over = best[0] - C_["skin_m"]
            v_ = Vector(tuple(best[2])) - Vector(tuple(best[1]))
            if abs(over) > 1e-5 and v_.length > 1e-6:
                s_ = v_.normalized() * min(max(over, -C_["back_m"]), C_["most_m"])
        pv = st.get(key)
        if pv is not None and 0.0 < t - pv[0] <= 0.05:
            s_ = pv[1].lerp(s_, 1.0 - math.exp(-(t - pv[0]) / C_["tau"]))
            if C_.get("rate_m") and (s_ - pv[1]).length > C_["rate_m"]:
                # (no more than rate_m a frame: where the nearest fingers changed his hand stepped 2 to 3 cm; round 41h)
                s_ = pv[1] + (s_ - pv[1]) * (C_["rate_m"] / (s_ - pv[1]).length)
        st[key] = (t, s_.copy())
        m_ = s_ * w
        if m_.length > 2e-4:
            kp_ = _keep_arms(fl.dancers[ln])["Left"]
            _arm_back(B, "Left", (kp_[0], kp_[1] + m_, kp_[2] + m_ * 0.5, kp_[3], kp_[4], kp_[5]), False, 0.0)


def elbow_rate(fl, t, state="_elbow_prev", only=None, sides=("Left", "Right"), force=False, step=None):
    """Round 38: every arm's elbow turns round its shoulder-to-wrist line no more than GRIP["elbow_dpf"] degrees from the
    last frame's (the hand where the frame has it). The arm solve's planned elbow path changed branch in one frame where the
    grip turned the hand (his elbow 9 to 19 cm in a frame); the dance's own fast turns of the elbow are kept up to the cap."""
    if GRIP is None or not (GRIP.get("elbow_dpf") or GRIP.get("elbow_step_m") or step):
        return
    st = fl.__dict__.setdefault(state, {})
    cap = math.radians(GRIP.get("elbow_dpf") or 0.0)
    ga_ = getattr(fl, "_grip_arms", {})
    for nm, d in fl.dancers.items():
        if only is not None and nm not in only:
            continue
        B = d.body
        for s_ in sides:
            if GRIP.get("elbow_roles") and not any(nm.startswith(r_) for r_ in GRIP["elbow_roles"]):
                continue
            # (only an arm the grip has had in the last half second: the others are the dance's own; force: round 41d, a
            # leaning lead's right arm, step: its own cap)
            if not force and not (0.0 <= t - ga_.get((nm, s_), -9.0) <= 0.5):
                st.pop((nm, s_), None)
                continue
            S = B.head(f"{s_}Arm")
            W = B.head(f"{s_}Hand")
            E = B.head(f"{s_}ForeArm")
            ax = W - S
            key = (nm, s_)
            pv = st.get(key)
            if ax.length > 1e-4 and pv is not None and 0.0 < t - pv[0] <= 0.05:
                u = ax.normalized()
                v = (E - S) - u * (E - S).dot(u)
                vp = pv[1] - u * pv[1].dot(u)
                if v.length > 0.02 and vp.length > 1e-4:
                    ang = math.atan2(vp.cross(v).dot(u), vp.dot(v))
                    if step:
                        cap = step / max(v.length, 1e-4)
                    elif GRIP.get("elbow_step_m"):
                        # (round 38: the elbow moves no more than elbow_step_m about the shoulder-to-wrist line from the
                        # last frame's, so a snap is spread over frames; the dance's own slower swivels aren't touched)
                        cap = max(math.radians(GRIP["elbow_dpf"]) if GRIP.get("elbow_dpf") else 0.0,
                                  GRIP["elbow_step_m"] / max(v.length, 1e-4))
                    if abs(ang) > max(cap, math.radians(GRIP.get("elbow_snap_deg", 0.0)) if not (GRIP.get("elbow_step_m") or step) else cap):
                        # (round 38: only past elbow_snap_deg, a snap; brought on at elbow_dpf a frame: a faster elbow
                        # turn of the dance's own is the dance's)
                        q = Quaternion(u, math.copysign(cap, ang))
                        v_new = (q @ vp.normalized()) * v.length
                        a_ = (E - S).dot(u)
                        kp_ = _keep_arms(d)[s_]
                        wf_ = GRIP.get("wrist_fix_deg") if GRIP.get("elbow_wrist_fix") else None
                        _arm_back(B, s_, (kp_[0], kp_[1], S + u * a_ + v_new, kp_[3], kp_[4], (0.0, 0.0, 0.0) if wf_ else B.wrist_angles(s_)),
                                  False, wf_ or GRIP.get("turn_hand_deg", 0.0), turn_at_wrist=bool(GRIP.get("turn_at_wrist")))
                        E = B.head(f"{s_}ForeArm")
            st[key] = (t, (E - S).copy())


def _low_paths(fl, fr):
    """The low hold's curls, planned: from each frame's clearance per finger and curl, the path through each run of held
    frames that keeps the fingers out of his hand and nearest the hook, at no more than finger_dps."""
    fs_ = sorted(fr)
    runs, out = [[fs_[0]]], {}
    for f in fs_[1:]:
        if f == runs[-1][-1] + 1:
            runs[-1].append(f)
        else:
            runs.append([f])
    cs = np.array(fr[fs_[0]]["curls"])
    fine = np.linspace(cs[0], cs[-1], 4 * (len(cs) - 1) + 1)
    mxs = GRIP["follow"].get("finger_dps", 300.0) * 0.9 / fl.fps / max(GRIP["cup"]["hook"])
    dS = np.abs(fine[:, None] - fine[None])
    tr = 0.0015 * dS + 0.01 * dS ** 2 + 1.0 * np.maximum(0.0, dS - mxs)
    for rn in runs:
        cur = [{} for _ in rn]
        for fg in fr[rn[0]]["pen"]:
            cg_ = (GRIP["cup"].get("low_contact") or {}).get(fg, 0.0)   # (round 41: her fingers on his, where a curl brings them there)
            C = np.array([4.0 * np.interp(-fine, -cs, fr[f]["pen"][fg]) + 0.0012 * np.abs(fine - 1.0) + (cg_ * np.interp(-fine, -cs, fr[f]["gap"][fg]) * (1.0 if fr[f]["w"] >= 0.999 else 0.0) * min(1.0, max(0.0, (min(f - rn[0], rn[-1] - f) - 8) / 8.0)) if cg_ else 0.0) for f in rn])
            acc, bk = C[0], []
            for i in range(1, len(rn)):
                c = acc[None] + tr
                j = c.argmin(axis=1)
                bk.append(j)
                acc = c[np.arange(len(j)), j] + C[i]
            k = int(acc.argmin())
            q = [k]
            for j in reversed(bk):
                k = int(j[k])
                q.append(k)
            v = np.array([fine[x] for x in reversed(q)])
            v = np.convolve(np.pad(v, 1, mode="edge"), np.array([0.25, 0.5, 0.25]), mode="valid")
            for i in range(len(rn)):
                cur[i][fg] = float(v[i])
        for i, f in enumerate(rn):
            out[f] = cur[i]
    return out


def grip_touch(fl):
    """Round 41: the move that brings her fingers onto his hand in the low hold, from a look-ahead pass: what was left between
    them, smoothed over a few frames, added to what earlier passes asked for."""
    T_ = GRIP["seat"]["touch"]
    tab = fl.__dict__.setdefault("_grip_touch", {})
    kw = int(T_.get("smooth_k", 3))
    ker = np.concatenate([np.arange(1, kw + 2), np.arange(kw, 0, -1)]).astype(float)
    ker /= ker.sum()
    for key, fr in fl._grip_touch_raw.items():
        fs_ = sorted(fr)
        runs = [[fs_[0]]]
        for f in fs_[1:]:
            if f == runs[-1][-1] + 1:
                runs[-1].append(f)
            else:
                runs.append([f])
        old = tab.get(key, {})
        new = {}
        for rn in runs:
            V = np.array([fr[f] for f in rn])
            n_ = np.linalg.norm(V, axis=1)
            V = V * np.minimum(1.0, T_.get("step_m", 0.02) / np.maximum(n_, 1e-9))[:, None]
            O = np.array([old.get(f, np.zeros(3)) for f in rn]) + V * T_.get("gain", 0.9)
            if len(rn) > 2 * kw:
                P = np.pad(O, ((kw, kw), (0, 0)), mode="edge")
                O = np.stack([np.convolve(P[:, q], ker, mode="valid") for q in range(3)], 1)
            m_ = np.linalg.norm(O, axis=1)
            O = O * np.minimum(1.0, T_.get("max_m", 0.04) / np.maximum(m_, 1e-9))[:, None]
            if T_.get("taper"):
                # (on and off over the hold's first and last frames, where her hand is already on its fastest)
                n9_ = len(rn)
                ed_ = np.minimum(np.arange(n9_), np.arange(n9_)[::-1]) / float(T_["taper"])
                O = O * np.clip(ed_, 0.0, 1.0)[:, None]
            for f, v in zip(rn, O):
                new[f] = v
        tab[key] = new


def grip_plan2(fl):
    """Round 39: from a second look-ahead pass, made on grip_plan's plan: her fingers' curls smoothed over five frames, or
    ("median") each the middle of three frames' (a finger toggled between two curls each clear of him, 2 to 4 cm at the tip in one frame), and his hand's push off his own chest
    raised by what her hand is still into it."""
    ker = np.array([1.0, 2.0, 3.0, 2.0, 1.0]) / 9.0
    pl = fl._grip_plan
    if os.environ.get("GRIP_DUMP_UAP"):
        import pickle
        pickle.dump({"fps": fl.fps, "uap": {k: v for k, v in fl._grip_raw2.items() if k[0] == "uap"}}, open(os.environ["GRIP_DUMP_UAP"], "wb"))
    for key, fr in fl._grip_raw2.items():
        fs_ = sorted(fr)
        if key[0] == "low":
            pl[key] = _low_paths(fl, fr)
        elif key[0] == "uap":
            runs, o_ = [[fs_[0]]], {}
            for f in fs_[1:]:
                if f == runs[-1][-1] + 1:
                    runs[-1].append(f)
                else:
                    runs.append([f])
            for rn in runs:
                for f, v in zip(rn, (_uap_path2 if GRIP["cup"]["uap"].get("planner") == 2 else _uap_path)(fl, [fr[f] for f in rn])):
                    o_[f] = v
            pl[key] = o_
        elif key[0] == "fing2":
            runs = [[fs_[0]]]
            for f in fs_[1:]:
                if f == runs[-1][-1] + 1:
                    runs[-1].append(f)
                else:
                    runs.append([f])
            joints = sorted({k for v in fr.values() for k in v})
            tab = {f: {} for f in fs_}
            for rn in runs:
                for j in joints:
                    a = np.array([fr[f].get(j, 0.0) for f in rn])
                    if GRIP["lookahead"].get("second_pass") == "median":
                        q_ = np.pad(a, 1, mode="edge")
                        b = np.median(np.stack([q_[:-2], q_[1:-1], q_[2:]]), axis=0)
                    else:
                        b = np.convolve(np.pad(a, 2, mode="edge"), ker, mode="valid")
                    for f, v in zip(rn, b):
                        tab[f][j] = float(v)
            pl[key] = tab
        elif key[0] in ("front2", "armout2", "armup2"):
            k0 = (key[0][:-1],) + key[1:]
            raw = fl._grip_raw.get(k0, {})
            for f, v in fr.items():
                raw[f] = raw.get(f, 0.0) + v
            fr_all = list(fl._all_frames)
            R_ = (GRIP["cup"]["front_clear"].get("rate_mps", 0.15) if key[0] == "front2" else GRIP["cup"]["uap"]["arm_out" if key[0] == "armout2" else "arm_up"].get("rate_mps", 0.12)) / fl.fps
            a = np.array([raw.get(f, 0.0) for f in fr_all])
            for i in range(1, len(a)):
                a[i] = max(a[i], a[i - 1] - R_)
            for i in range(len(a) - 2, -1, -1):
                a[i] = max(a[i], a[i + 1] - R_)
            if key[0] in ("armout2", "armup2"):
                a = np.minimum(a, GRIP["cup"]["uap"]["arm_out" if key[0] == "armout2" else "arm_up"].get("cap_m", 0.045))
            pl[k0] = {f: float(a[i]) for i, f in enumerate(fr_all)}


def grip_plan3(fl, stage="fine3"):
    """Round 40: the underarm passes' paths once more, from the second plan's, on the hands as they're turned on it."""
    for key, fr in fl._grip_raw3u.items():
        old = fl._grip_plan.get(key, {})
        fs_ = sorted(f for f in fr if f in old and len(old[f]) > 3)
        if not fs_:
            continue
        runs = [[fs_[0]]]
        for f in fs_[1:]:
            if f == runs[-1][-1] + 1:
                runs[-1].append(f)
            else:
                runs.append([f])
        o_ = dict(old)
        for rn in runs:
            for f, v in zip(rn, _uap_path2(fl, [fr[f] for f in rn], [old[f] for f in rn], stage)):
                o_[f] = v
        fl._grip_plan[key] = o_


# ---------------------------------------------------------------------------------------------------------------------
# Stage 3 (round 42): the low open hold from the table (decisions 151 to 154): one fixed relative pose of her hand in his hand
# bone's frame and both hands' finger rotations, M (her fingers on his middle) or I (on his index), blended between the stretch
# and the compression by the connection's spring, his hand's yaw and pitch chosen for both wrists, her arm solved to it.
_HT_CACHE = {}


def _ht_table():
    HT = (GRIP or {}).get("hold_table") or {}
    p = HT.get("file")
    if not p:
        return None
    if p in _HT_CACHE:
        return _HT_CACHE[p]
    T = json.loads(Path(p).read_text())
    out = {}
    if "pairs" in T:
        # (rig_table3: lead -> follow -> pairs -> main/other -> M/I -> stretch/compress, and "use" per pair and tension: stage 3b)
        use = {}
        for ln_, fv in T["pairs"].items():
            for fn_, pv in fv.items():
                for pr_, hv in (pv.get("pairs") or {}).items():
                    for ten_, u_ in (hv.get("use") or {}).items():
                        use[(ln_, fn_, pr_, ten_)] = str(u_).strip()[:1]
                    for hold_ in ("M", "I"):
                        for ten_, row in (hv.get(hold_) or {}).items():
                            R = Matrix([list(r) for r in row["her_hand_in_his_hand_bone"]])
                            J = {"his": {}, "hers": {}}
                            for jn, v in row["joints"].items():
                                who, b = jn.split(":")
                                J[who][b] = Quaternion(v["quat_wxyz"])
                            out[(ln_, fn_, pr_, hold_, ten_)] = (R, J, float(row.get("his_palm_up_deg", 15.0)))
        # (stage 3i: a right-to-right hold where the table has one (rig_table6's lead6/follow1 open handshake): pair "rr", the same entry
        # at stretch and compression, her right hand in his RightHand bone's frame)
        for ln_, fv in T["pairs"].items():
            for fn_, pv in fv.items():
                rr_ = pv.get("right_to_right") if isinstance(pv, dict) else None
                if rr_ and rr_.get("her_hand_in_his_hand_bone"):
                    R = Matrix([list(r) for r in rr_["her_hand_in_his_hand_bone"]])
                    J = {"his": {}, "hers": {}}
                    for jn, v in rr_["joints"].items():
                        who, b = jn.split(":")
                        J[who][b] = Quaternion(v["quat_wxyz"])
                    for ten_ in ("stretch", "compress"):
                        out[(ln_, fn_, "rr", "M", ten_)] = (R, J, float(rr_.get("his_palm_up_deg", 15.0)))
                        use[(ln_, fn_, "rr", ten_)] = "M"
        out["_use"] = use
        _HT_CACHE[p] = out
        return out
    for key, row in T.items():
        if "her_hand_in_his_hand_bone" not in row:
            continue
        hold, ten, pair = key.split()
        R = Matrix([list(r) for r in row["her_hand_in_his_hand_bone"]])
        J = {"his": {}, "hers": {}}
        for jn, v in row["joints"].items():
            who, b = jn.split(":")
            J[who][b] = Quaternion(v["quat_wxyz"])
        out[(hold, ten, pair)] = (R, J, float(row.get("his_palm_up_deg", 15.0)))
    _HT_CACHE[p] = out
    return out


def _ht_lerp_m(A, B, s):
    """two rigid 4x4s blended: the translation straight, the rotation by slerp"""
    if s <= 0.0:
        return A.copy()
    if s >= 1.0:
        return B.copy()
    q = A.to_quaternion().slerp(B.to_quaternion(), s)
    m = q.to_matrix().to_4x4()
    m.translation = A.translation.lerp(B.translation, s)
    return m


def _ht_pose(pair, s, mi):
    """her hand in his hand bone's frame and the finger rotations, bilinear in s (0 stretch, 1 compression) and mi (0 M, 1 I)"""
    T = _ht_table()
    rows = {}
    for hold in ("M", "I"):
        a, b = T[(hold, "stretch", pair)], T[(hold, "compress", pair)]
        J = {w: {k: a[1][w][k].slerp(b[1][w][k], s) for k in a[1][w]} for w in ("his", "hers")}
        rows[hold] = (_ht_lerp_m(a[0], b[0], s), J, a[2] + (b[2] - a[2]) * s)
    R = _ht_lerp_m(rows["M"][0], rows["I"][0], mi)
    J = {w: {k: rows["M"][1][w][k].slerp(rows["I"][1][w][k], mi) for k in rows["M"][1][w]} for w in ("his", "hers")}
    return R, J, rows["M"][2] + (rows["I"][2] - rows["M"][2]) * mi


def _ht_switch_keys(ln, fn, pair):
    """Stage 3c: the switch's keys for a pairing and pair from the table, if it has them: a list of (u, her hand 4x4 in his hand bone,
    joints) from M (u 0) to I (u 1). Reads rig_table4's field when it comes ("switch" under the pair; to be adapted to its documented
    format); None where there are none (rig_table3)."""
    HT = (GRIP or {}).get("hold_table") or {}
    p = HT.get("file")
    if not p:
        return None
    ck = ("sw", p, ln, fn, pair)
    if ck in _HT_CACHE:
        return _HT_CACHE[ck]
    T = _HT_CACHE.setdefault(("raw", p), json.loads(Path(p).read_text()))
    sw = ((((T.get("pairs") or {}).get(ln) or {}).get(fn) or {}).get("pairs") or {}).get(pair, {}).get(HT.get("switch_field", "switch"))
    out = None
    if isinstance(sw, dict) and sw.get("keys"):
        out = []
        for kk in sw["keys"]:
            R = Matrix([list(r) for r in kk["her_hand_in_his_hand_bone"]])
            J = {"his": {}, "hers": {}}
            for jn, v in kk["joints"].items():
                who, b = jn.split(":")
                J[who][b] = Quaternion(v["quat_wxyz"])
            out.append((float(kk["u"] if "u" in kk else kk["s"]), R, J))
        out.sort(key=lambda x: x[0])
        if HT.get("switch_field") == "switch_down":
            # (stage 3e: rig_table4's chain holds the keys between; its ends are the pair's two compress_down entries, M at 0 and I at 1)
            Tt = _ht_table()
            eM, eI = Tt.get((ln, fn, pair, "M", "compress_down")), Tt.get((ln, fn, pair, "I", "compress_down"))
            if eM is None or eI is None:
                out = None
            else:
                if out[0][0] > 1e-6:
                    out.insert(0, (0.0, eM[0], eM[1]))
                if out[-1][0] < 1.0 - 1e-6:
                    out.append((1.0, eI[0], eI[1]))
    _HT_CACHE[ck] = out
    return out


def _ht_switch_pose(keys, u):
    """the switch's pose at progress u (0 M, 1 I), between its two nearest keys"""
    if u <= keys[0][0]:
        return keys[0][1], keys[0][2]
    for (u0, R0, J0), (u1, R1, J1) in zip(keys, keys[1:]):
        if u <= u1:
            a = (u - u0) / max(u1 - u0, 1e-9)
            return _ht_lerp_m(R0, R1, a), {w: {k: J0[w][k].slerp(J1[w][k], a) for k in J0[w] if k in J1[w]} for w in ("his", "hers")}
    return keys[-1][1], keys[-1][2]


def _ht_chain(ln, fn, pair, spec):
    """Stage 3h: a pair's M down_chain (level M at the closest to angled M), from rig_table7's pair entry or a separate chain file
    (spec["file"]), as [(u, her hand 4x4 in his hand bone, joints)], the table's compress and compress_down entries at its ends; u by the
    motion between poses (her hand's move in cm, plus her hand's turn and the largest finger joint's turn at 5 degrees to the cm); the
    stages in spec["drop"] left out (round 7's B where nothing moves); and u where the zone (spec["zone_from"], the slide) starts"""
    HT = (GRIP or {}).get("hold_table") or {}
    p = HT.get("file")
    ck = ("chain", p, ln, fn, pair, json.dumps(spec, sort_keys=True))
    if ck in _HT_CACHE:
        return _HT_CACHE[ck]
    T = _ht_table()
    if spec.get("file"):
        C = json.loads(Path(spec["file"]).read_text())
    else:
        TR = _HT_CACHE.setdefault(("raw", p), json.loads(Path(p).read_text()))
        C = TR["pairs"][ln][fn]["pairs"][pair]["down_chain"]["M"]
    a, b = T.get((ln, fn, pair, "M", "compress")), T.get((ln, fn, pair, "M", "compress_down"))
    if a is None or b is None:
        _HT_CACHE[ck] = None
        return None
    P = [("start", a[0], a[1])]
    for kk in C["keys"]:
        if kk.get("stage") in (spec.get("drop") or []):
            continue
        R = Matrix([list(r) for r in kk["her_hand_in_his_hand_bone"]])
        J = {"his": {}, "hers": {}}
        for jn, v in kk["joints"].items():
            who, bb = jn.split(":")
            J[who][bb] = Quaternion(v["quat_wxyz"])
        P.append((kk.get("stage") or "", R, J))
    P.append(("end", b[0], b[1]))
    d = [0.0]
    for (_, R0, J0), (_, R1, J1) in zip(P, P[1:]):
        dt_ = 100.0 * (R1.translation - R0.translation).length
        da_ = math.degrees(R0.to_quaternion().rotation_difference(R1.to_quaternion()).angle)
        dj_ = max([math.degrees(J0[w][k].rotation_difference(J1[w][k]).angle) for w in ("his", "hers") for k in J0[w] if k in J1[w]] or [0.0])
        d.append(d[-1] + dt_ + da_ / 5.0 + dj_ / 5.0)
    L = max(d[-1], 1e-9)
    keys = [(d[i] / L, P[i][1], P[i][2]) for i in range(len(P))]
    zf = spec.get("zone_from", "A")
    uz = next((d[i] / L for i in range(len(P)) if P[i][0] == zf), 1.0)
    out = {"keys": keys, "uz": uz, "labels": [P[i][0] for i in range(len(P))], "up": (a[2], b[2])}
    _HT_CACHE[ck] = out
    return out


def _ht_pivot_chain(ln, fn, spec):
    """Stage 3h: a couple's tuck pivot as the hold agent made it (spec["file"], m8/pivot): the table's tuck_palms entry, the chain's keys,
    the table's tuck_turned entry, as [(u, her hand 4x4 in his hand bone, joints)], u by the motion between poses as in _ht_chain"""
    HT = (GRIP or {}).get("hold_table") or {}
    p = HT.get("file")
    ck = ("pivot", p, ln, fn, json.dumps(spec, sort_keys=True))
    if ck in _HT_CACHE:
        return _HT_CACHE[ck]
    TR = _HT_CACHE.setdefault(("raw", p), json.loads(Path(p).read_text()))
    m = TR["pairs"][ln][fn]["pairs"]["main"]
    C = json.loads(Path(spec["file"]).read_text())

    def ent(e):
        R = Matrix([list(r) for r in e["her_hand_in_his_hand_bone"]])
        J = {"his": {}, "hers": {}}
        for jn, v in e["joints"].items():
            who, bb = jn.split(":")
            J[who][bb] = Quaternion(v["quat_wxyz"])
        return R, J
    P = [ent(m["tuck_palms"])] + [ent(kk) for kk in C["keys"]] + [ent(m["tuck_turned"])]
    d = [0.0]
    for (R0, J0), (R1, J1) in zip(P, P[1:]):
        d.append(d[-1] + 100.0 * (R1.translation - R0.translation).length + math.degrees(R0.to_quaternion().rotation_difference(R1.to_quaternion()).angle) / 5.0)
    L = max(d[-1], 1e-9)
    out = [(d[i] / L, P[i][0], P[i][1]) for i in range(len(P))]
    _HT_CACHE[ck] = out
    return out


def _ht_handoff_chain(path, respace=False, apart_max_u=0.25):
    """Stage 3j: the hold agent's hand-off chain (m10/handoff_c: the level I to the tuck's palms entry) as [(u, her hand 4x4 in his hand
    bone, joints)], u its own u_time (0 to its end, 0.74), the start (W0, the level I) from its "from" entry"""
    ck = ("handoff", path, bool(respace), apart_max_u)
    if ck in _HT_CACHE:
        return _HT_CACHE[ck]
    C = json.loads(Path(path).read_text())

    def ent(e):
        R = Matrix([list(r) for r in e["her_hand_in_his_hand_bone"]])
        J = {"his": {}, "hers": {}}
        for jn, v in e["joints"].items():
            who, bb = jn.split(":")
            J[who][bb] = Quaternion(v["quat_wxyz"])
        return R, J
    W0 = json.loads(Path(C["from"]).read_text())
    if "joints" not in W0 and C.get("keys"):
        # (stage 3p: a start taken from the rig's own hand (round 14's b60: its "from" has her hand in his and the grip's pose
        # parameters, not joints): the fingers of the chain's first key (unhook 1/6, its hand the start's own; within 3 degrees of the
        # level I's fingers, which the start's note names)
        W0 = dict(W0, joints=sorted(C["keys"], key=lambda z: float(z["u_time"]))[0]["joints"])
    out = [(0.0,) + ent(W0)] + [(float(k["u_time"]),) + ent(k) for k in C["keys"]]
    out.sort(key=lambda x: x[0])
    if respace:
        # (stage 3j: u re-spaced by how far her hand travels between keys (her middle knuckle, 9 cm out along her hand bone, in cm, plus
        # her hand's turn at 5 degrees to the cm), over the chain's own span (0 to its last key's u); the apart stretch (its "apart" keys
        # and half the steps either side) then kept to apart_max_u of the hand-off (7 frames of S3.2's 28) by compressing its own u
        # range, the touching parts taking the rest)
        kinds = ["touch"] + [k.get("leg_kind", "") for k in sorted(C["keys"], key=lambda z: float(z["u_time"]))]
        kn = Vector((0.0, 0.09, 0.0))
        d = [0.0]
        for (u0, R0, J0), (u1, R1, J1) in zip(out, out[1:]):
            d.append(d[-1] + 100.0 * ((R1 @ kn) - (R0 @ kn)).length + math.degrees(R0.to_quaternion().rotation_difference(R1.to_quaternion()).angle) / 5.0)
        U = out[-1][0]
        pos = [U * x / max(d[-1], 1e-9) for x in d]
        ia = [i for i, kd in enumerate(kinds) if kd == "apart"]
        if ia:
            a0, a1 = ia[0], ia[-1]
            s0 = 0.5 * (pos[a0 - 1] + pos[a0]) if a0 > 0 else pos[a0]
            s1 = 0.5 * (pos[a1] + pos[a1 + 1]) if a1 + 1 < len(pos) else pos[a1]
            if s1 - s0 > apart_max_u:
                # (compress the apart stretch to apart_max_u about its middle; the parts before and after stretched to fill)
                f_ = apart_max_u / (s1 - s0)
                n0, n1 = s0 * (U - apart_max_u) / max(U - (s1 - s0), 1e-9), None
                n1 = n0 + apart_max_u
                def remap(x):
                    if x <= s0:
                        return x * n0 / max(s0, 1e-9)
                    if x >= s1:
                        return n1 + (x - s1) * (U - n1) / max(U - s1, 1e-9)
                    return n0 + (x - s0) * f_
                pos = [remap(x) for x in pos]
        out = [(pos[i], out[i][1], out[i][2]) for i in range(len(out))]
        _HT_CACHE[("handoff_pos", path)] = [(round(out[i][0], 4), kinds[i]) for i in range(len(out))]
    _HT_CACHE[ck] = out
    return out


def _ht_swivel_chain(path, field=None, from_key=None):
    """Stage 3k: the hold agent's swivel chain as [(turn degrees, her hand 4x4 in his hand bone, joints)], keyed by its keys' turn field
    (field, else the first of turn_deg, degrees, angle_deg, angle that its keys have), sorted by turn; (stage 3z) its "from" start keyed at
    from_key, where given, not 0 (a chain keyed by count whose start is the hold at a count: the cup at the push, 2.75)"""
    ck = ("swivel", path, field, from_key)
    if ck in _HT_CACHE:
        return _HT_CACHE[ck]
    C = json.loads(Path(path).read_text())
    ks = C.get("keys") or []
    fld = field or next((f for f in ("turn_deg", "degrees", "angle_deg", "angle") if ks and f in ks[0]), None)

    def ent(e):
        R = Matrix([list(r) for r in e["her_hand_in_his_hand_bone"]])
        J = {"his": {}, "hers": {}}
        for jn, v in e["joints"].items():
            who, bb = jn.split(":")
            J[who][bb] = Quaternion(v["quat_wxyz"])
        return R, J
    out = sorted([(float(k[fld]),) + ent(k) for k in ks], key=lambda x: x[0])
    fk_ = 0.0 if from_key is None else float(from_key)
    if out and out[0][0] > fk_ + 1e-6 and C.get("from"):
        # (its start, at 0 degrees: the palms entry it turns from, when the chain's keys begin after 0)
        pf_ = Path(C["from"])
        if not pf_.exists():
            # (stage 3z: an exported chain whose "from" names the hold agent's working path (round 28 b's: grip2/m20/palm_hs28/..., not
            # there) read from the start file beside the chain itself (<chain>__start.json, as the export ships it), said in the log)
            pb_ = Path(path).with_name(Path(path).stem + "__start.json")
            if not pb_.exists():
                raise FileNotFoundError(f"chain {path}: its from {pf_} is missing, and so is {pb_}")
            print(f"CHAINFROM {path}: from {pf_} missing; reading {pb_}")
            pf_ = pb_
        F = json.loads(pf_.read_text())
        if "her_hand_in_his_hand_bone" in F and "joints" in F:
            out = [(fk_,) + ent(F)] + out
        # (stage 3r: a "from" in another layout (the drape's start pose, m17/pivot_dg): the chain's first key holds from 0)
    _HT_CACHE[ck] = out
    return out


def _ht_palms_entry(ln, fn):
    """Stage 3i: a couple's tuck palms entry as the table has it (pairs[ln][fn].pairs.main.tuck_palms: her hand's 4x4 in his hand bone, both
    hands' joints) and the axis the hold agent's pivot chain turns her hand about (his hand bone's frame, from its key nearest 45 degrees);
    None where the table has no entry"""
    HT = (GRIP or {}).get("hold_table") or {}
    # (stage 3n: a couple's own entry file, where the hold agent has built its entry in a later table: lead4/follow5's and lead4/follow6's
    # are in rig_table12, not rig_table8)
    p = ((HT.get("tuck_palms") or {}).get("entry_files") or {}).get(f"{ln}/{fn}") or (HT.get("tuck_palms") or {}).get("entry_file") or HT.get("file")
    ck = ("palms_entry", p, ln, fn)
    if ck in _HT_CACHE:
        return _HT_CACHE[ck]
    TR = _HT_CACHE.setdefault(("raw", p), json.loads(Path(p).read_text()))
    m = ((((TR.get("pairs") or {}).get(ln) or {}).get(fn) or {}).get("pairs") or {}).get("main") or {}
    e = m.get("tuck_palms")
    if not e:
        _HT_CACHE[ck] = None
        return None
    R = Matrix([list(r) for r in e["her_hand_in_his_hand_bone"]])
    J = {"his": {}, "hers": {}}
    for jn, v in e["joints"].items():
        who, bb = jn.split(":")
        J[who][bb] = Quaternion(v["quat_wxyz"])
    ax = None
    ks = (m.get("chain_pivot") or {}).get("keys") or []
    if ks:
        k45 = min(ks, key=lambda kk: abs(abs(float(kk.get("degrees") or 0.0)) - 45.0))
        yE = R.to_3x3() @ Vector((0.0, 1.0, 0.0))
        y45 = Matrix([list(r) for r in k45["her_hand_in_his_hand_bone"]]).to_3x3() @ Vector((0.0, 1.0, 0.0))
        a = yE.cross(y45)
        if a.length > 1e-6:
            ax = a.normalized()
    out = (R, J, ax)
    _HT_CACHE[ck] = out
    return out


def _ht_level(ln, fn, pair, hold, s):
    """Stage 3e: one hold's level entries (rig_table3's stretch and compress) blended by s; None where either is missing"""
    T = _ht_table()
    a, b = T.get((ln, fn, pair, hold, "stretch")), T.get((ln, fn, pair, hold, "compress"))
    if a is None or b is None:
        return None
    J = {w: {k: a[1][w][k].slerp(b[1][w][k], s) for k in a[1][w] if k in b[1][w]} for w in ("his", "hers")}
    return _ht_lerp_m(a[0], b[0], s), J, a[2] + (b[2] - a[2]) * s


def _ht_blend(P, Q, a):
    """Stage 3e: two (her hand 4x4, joints, his palm up) poses blended by a"""
    if a <= 0.0:
        return P
    if a >= 1.0:
        return Q
    J = {w: {k: P[1][w][k].slerp(Q[1][w][k], a) for k in P[1][w] if k in Q[1][w]} for w in ("his", "hers")}
    return _ht_lerp_m(P[0], Q[0], a), J, P[2] + (Q[2] - P[2]) * a


def _ht_down(ln, fn, pair):
    """Stage 3e: rig_table4's angled hold at the closest for the pair (the hold its use.compress_down names, or use_override's):
    (hold, (her hand 4x4, joints, his palm up)); None where there is none"""
    T = _ht_table()
    OV = (((GRIP or {}).get("hold_table") or {}).get("use_override") or {}).get(f"{ln}/{fn}/{pair}")
    h = OV or T.get("_use", {}).get((ln, fn, pair, "compress_down"))
    e = T.get((ln, fn, pair, h, "compress_down")) if h else None
    return (h, e) if e is not None else None


def _ht_pose3(ln, fn, pair, s):
    """rig_table3: the pairing's own entries, the hold each tension's "use" names, blended stretch (s 0) to compression (s 1); None where
    the pairing has none"""
    T = _ht_table()
    U = T.get("_use", {})
    ends = []
    OV = (((GRIP or {}).get("hold_table") or {}).get("use_override") or {}).get(f"{ln}/{fn}/{pair}")
    for ten in ("stretch", "compress"):
        h = OV or U.get((ln, fn, pair, ten))     # (stage 3c: a pairing made whole M or whole I where its tensions' holds differ)
        e = T.get((ln, fn, pair, h, ten)) if h else None
        if e is None:
            return None
        ends.append((h, e))
    (h0, a), (h1, b) = ends
    J = {w: {k: a[1][w][k].slerp(b[1][w][k], s) for k in a[1][w] if k in b[1][w]} for w in ("his", "hers")}
    return _ht_lerp_m(a[0], b[0], s), J, a[2] + (b[2] - a[2]) * s, h0 + h1


def _ht_stretch(fl, ln, fn, t):
    """0 at the pattern's full stretch, 1 at its compression's peak, from the plan's partner distance (the spring's)"""
    P = getattr(fl, "plan", None)
    try:
        sim = P.sim
        i = P.tracks[fn].idx
    except Exception:
        return 0.0
    cache = fl.__dict__.setdefault("_ht_ins", {})
    ins = None
    for c in P.couples:
        for x in c.instances:
            if x.get("follow") == fn and x["t0"] - 1e-6 <= t <= x["t1"] + 1e-6:
                ins = x
                break
        if ins is not None:
            break
    si = int(np.clip((t - P.sim_t0) / P.sim_h, 0, P.sim_n - 1))
    d = float(sim["D"][i, si])
    if ins is None or d <= 0.0:
        return None
    k = (fn, ins["t0"])
    if k not in cache:
        ts = P.sim_t0 + P.sim_h * np.arange(P.sim_n)
        m1 = (ts >= ins["t_stretch"] - 0.15) & (ts <= ins["t_stretch"] + 0.35)
        m2 = (ts >= ins["t_comp"] - 0.35) & (ts <= ins["t_comp"] + 0.4)
        d1, d2 = sim["D"][i, m1], sim["D"][i, m2]
        d2 = d2[d2 > 0]
        cache[k] = (float(d1.max()), float(d2.min())) if len(d1) and len(d2) else None
    ds = cache[k]
    if ds is None or ds[0] - ds[1] < 0.02:
        return None
    return float(np.clip((ds[0] - d) / (ds[0] - ds[1]), 0.0, 1.0))


def _ht_frame(y, n, side):
    """the hand's world axes (fingers y, palm out n, thumb t) as a 3x3, t as the rig's: n x y on the left, y x n on the right"""
    y = y.normalized()
    n = (n - y * n.dot(y)).normalized()
    t = n.cross(y) if side == "Left" else y.cross(n)
    return Matrix((y, n, t)).transposed()


def _ht_elbow(S, E0, W, L1, L2):
    """the elbow a two-bone solve would put for the wrist at W, the shoulder at S, on the side of E0 (stage 3c's cost)"""
    d = W - S
    dist = min(max(d.length, abs(L1 - L2) + 1e-3), (L1 + L2) * 0.9999)
    u = d.normalized()
    a = (L1 * L1 - L2 * L2 + dist * dist) / (2.0 * dist)
    h = math.sqrt(max(L1 * L1 - a * a, 0.0))
    e1 = (E0 - S) - u * (E0 - S).dot(u)
    e1 = e1.normalized() if e1.length > 1e-6 else Vector((0.0, 0.0, -1.0))
    return S + u * a + e1 * h


def _ht_tf(y0, R3, nl, tl):
    """twist-free wrist flexion and deviation (deg), the forearm's line y0 against the hand's own axes (R3 its world 3x3, nl tl its
    palm normal and thumb axis in the bone's frame): the roll is the forearm's, so only the swing counts"""
    y0 = y0.normalized()
    y, n, t_ = R3.col[1].normalized(), (R3 @ nl).normalized(), (R3 @ tl).normalized()
    return math.degrees(math.atan2(-y0.dot(n), y0.dot(y))), math.degrees(math.atan2(-y0.dot(t_), y0.dot(y)))


def _ht_bend(R0, y):
    """wrist flexion and deviation (deg) of a hand whose fingers point along y, against a neutral (y0 n0 t0) 3x3"""
    y0, n0, t0 = R0.col[0], R0.col[1], R0.col[2]
    return math.degrees(math.atan2(y.dot(n0), y.dot(y0))), math.degrees(math.atan2(y.dot(t0), y.dot(y0)))


def _ht_twist(Bd, side, frac=1.0, cap=70.0):
    """the wrist's roll moved into the forearm's twist (frac of it, at most cap degrees), the hand's world matrix kept"""
    r = Bd.wrist_angles(side)[2]
    if abs(r) < 0.5:
        return r
    Hk = Bd.M(f"{side}Hand").copy()
    fa = DB.bn(f"{side}ForeArm")
    ax = Bd.M(fa).col[1].xyz.normalized()
    m0 = Bd.basis[fa].copy()
    ang = math.radians(max(-cap, min(cap, r * frac)))
    best = None
    for sg in (1.0, -1.0):
        Bd.basis[fa] = m0.copy()
        Bd._dirty(fa)
        Bd.turn(fa, Quaternion(ax, sg * ang))
        Bd.set_M(f"{side}Hand", Hk)
        r2 = Bd.wrist_angles(side)[2]
        if best is None or abs(r2) < abs(best[0]):
            best = (r2, Bd.basis[fa].copy(), Bd.basis[DB.bn(f"{side}Hand")].copy())
    Bd.basis[fa] = best[1]
    Bd._dirty(fa)
    Bd.basis[DB.bn(f"{side}Hand")] = best[2]
    Bd._dirty(DB.bn(f"{side}Hand"))
    return best[0]


def table_hold(fl, t, conn):
    """Stage 3: each joined pair in the low open hold, by the hold's weight (the connection's, less a raise, an underarm pass
    and the whip's closed hold): his hand turned to the pair's yaw and pitch (his palm up as the table has it, his thumb up),
    his fingers and thumb as the table has them, her hand placed in his by the table and her arm solved to it (her elbow
    within the wrist's limits where it can be, no faster than swivel_dps), her fingers and thumb as the table has them; her
    hand's offset from where the dance had it changes no faster than her_rate_mps, the fingers no faster than finger_dps."""
    HT = (GRIP or {}).get("hold_table") or {}
    if not HT.get("on") or _ht_table() is None:
        return
    if getattr(fl, "_sw_marks", None) is None:
        fl._sw_marks = fl._switch_marks()
        fl.report["switch_marks"] = fl._sw_marks
    D = fl.dancers
    rtd_ = (GRIP.get("cup") or {}).get("raised_to_dance")
    st = fl.__dict__.setdefault("_ht_state", {})
    rep_ = fl.report.setdefault("table_hold", {})
    fr_ = int(round(t * fl.fps))
    Z = Vector((0.0, 0.0, 1.0))
    seen = set()
    TPh_ = HT.get("tuck_palms") or {}
    for L, w in (conn or []):
        if TPh_.get("hold_through") and L.kind == "hand" and L.lside == "Left" and w < 1.0 and GRIP.get("tuck_up"):
            # (stage 3s, human interventions 65: through a tuck the hands don't part: where the dance's own link lets go before the
            # hand-back (48: lead3/follow3's and lead6/follow6's after her turn), the table keeps the link at full weight to the hand-back's
            # start; a tuck that releases into a free spin lets go by its own release)
            EGh_ = next((E for E in (getattr(fl, "_tup_ev", None) or []) if E["lead"] == L.lead and E["follow"] == L.follow
                         and E["T"](TPh_.get("from", 1.0)) < t < E["T"]((TPh_.get("until_by_key") or {}).get(f"{L.lead}/{L.follow}@{int(round(E['b0']))}") or (TPh_.get("part") or [7.0])[0])), None)
            if EGh_ is not None and f"{L.lead}/{L.follow}@{int(round(EGh_['b0']))}" not in ((TPh_.get("part_turn") or {}).get("keys") or []):
                w = 1.0
        if L.kind != "hand" or w <= 1e-3 or L.lead not in D or L.follow not in D:
            continue
        ln, ls, fn, fs = L.lead, L.lside, L.follow, L.fside
        k = (ln, ls, fn, fs)
        LT9p_ = fl.__dict__.setdefault("_ht_last_t", {})
        if LT9p_.get(k) is not None and t < LT9p_[k] - 1e-6:
            # (stage 3s: a new pass over the frames (the look-ahead passes run first): the exit turn's start, the arm solve's eased end and the
            # elbow path's hand-over are per pass: kept from the look-ahead pass, the eased end started from its forearm turn, 64 degrees against
            # the played 5 at S3.2's 1323)
            (fl.__dict__.get("_ht_exit") or {}).pop(k, None)
            (fl.__dict__.get("_ht_end_ease") or {}).pop(k, None)
            (fl.__dict__.get("_ht_lean") or {}).pop(k, None)
            (fl.__dict__.get("_ht_exit_hold") or {}).pop(k, None)
            _EP_LAST.pop(((id(fl), "ht", fn, fs), "ho"), None)
            _EP_LAST.pop((id(fl), "ht", fn, fs), None)
        LT9p_[k] = t
        if os.environ.get("LINKDBG") == f"{ln}:{fn}":
            print(f"LINKDBG {fr_} {ls}/{fs} w {w:.3f}", flush=True)       # (stage 3i debug: the dance's hand links for a couple)
        kd_ = getattr(fl, "_grip_kind", {}).get(k)
        kd_ = kd_ if kd_ is not None and abs(kd_[0] - t) < 1e-6 else None
        wc = min(1.0, w)
        tw = wc
        rb_ = 0.0
        if rtd_:
            rb_ = DS.smoother(min(1.0, float(np.clip(L.r(t)[0], 0.0, 1.0)) / rtd_))
        ru_ = 0.0
        cw9_ = 0.0
        gp9_, th9_, EG9_ = 0.0, 0.0, None
        TPm_ = HT.get("tuck_palms")
        chu9_, chz9_ = None, False
        chon9_ = False      # (stage 3h: the chain playing now, or within its tail's 0.3 s)
        pvp9_, pve9_, pcw9_ = 0.0, 0.0, 0.0
        tc9_ = None         # (stage 3i: the tuck's count while the table plays its palms)
        rfI9_ = False       # (stage 3l: the tuck's re-form, where it re-forms in I)
        own9_ = True        # (stage 3m: this tuck takes the couple's own chains and re-form (tuck_palms.chain_beats))
        bk9_ = None         # (stage 3n: this tuck's own key, "lead/follow@beat": a chain built for one of a couple's tucks)
        hco9_ = None        # (stage 3l: the hold agent's chain playing this frame ("handoff" or "swivel"), for its fingers' speed)
        pew9_, phE9_ = 0.0, None    # (stage 3i: the table's palms entry's weight and its turn through the pivot)
        rlk9_ = None                # (stage 3j: the hand-off's look-ahead hand, in his hand bone's frame, for her arm's swing)
        ptr9_ = None                # (stage 3o: a tuck whose table lets go by her forearm's turn: its release this frame, applied once the turn is known)
        cd9_ = None                 # (stage 3o: the count that release ended at)
        XTf9_ = False               # (stage 3s: the tuck's exit turn under way: his hand straight from the tuck's last turn to the next hold's)
        RHq9_ = (TPm_ or {}).get("return_hold") if TPm_ else None
        ru9_ = False        # (stage 3q: her arm solve's return still under way: her elbow's swivel or her forearm's twist off the dance's own)
        if RHq9_ and ls == "Left":
            sp9r_ = _SWIVEL_PREV.get((id(fl), "ht", fn, fs)); tp9r_ = _TWIST_PREV.get(((id(fl), "ht", fn, fs), "tw"))
            ru9_ = bool((sp9r_ is not None and 0.0 < t - sp9r_[0] <= 0.05 and abs(math.degrees(sp9r_[1])) > RHq9_.get("eps_deg", 2.0))
                        or (tp9r_ is not None and 0.0 < t - tp9r_[0] <= 0.05 and abs(tp9r_[1]) > RHq9_.get("eps_deg", 2.0)))
        if TPm_ and ls == "Left" and GRIP.get("tuck_up"):
            _unt9 = lambda E_: (TPm_.get("until_by_key") or {}).get(f"{ln}/{fn}@{int(round(E_['b0']))}", TPm_.get("until", 8.0))     # (stage 3s: a tuck's own end, where its exit plays on into the next move)
            EG9_ = next((E for E in (getattr(fl, "_tup_ev", None) or []) if E["lead"] == ln and E["follow"] == fn and E["T"](TPm_.get("from", 1.0)) < t < E["T"](_unt9(E))), None)
            EGL9_ = fl.__dict__.setdefault("_ht_eg_last", {})
            if EG9_ is None and ru9_:
                # (stage 3q: no tuck stops playing its hold while her arm's return is unfinished: the tuck plays on, up to max_counts
                # more, until her elbow and forearm are back on the dance's own; cut at 48's 1066 her elbow went 48 degrees back in a frame.
                # Only a tuck played the frame before plays on: the arm solve's state is shared with the later holds, and a tuck taken up
                # again after a gap replayed its release from nothing, its keep-apart pushing her hand 2.7 cm in a frame)
                eg0_ = EGL9_.get(k)
                if eg0_ is not None and 0.0 < t - eg0_[0] <= 0.05:
                    EG9_ = next((E for E in (getattr(fl, "_tup_ev", None) or []) if E["lead"] == ln and E["follow"] == fn and E["b0"] == eg0_[1] and E["T"](TPm_.get("from", 1.0)) < t < E["T"](_unt9(E) + RHq9_.get("max_counts", 2.0))), None)
            if EG9_ is not None:
                EGL9_[k] = (t, EG9_["b0"])
        if EG9_ is not None:
            # (stage 3f, item G: through an upright tuck the table holds her hand palm to palm on his, his hand the dance's own upright
            # one; her hand goes over from the low hold to the palms as the tuck's palms come in, turns on his palm by the dance's
            # pivot as she turns under, and stays until the link lets go (no reduction for the tuck or its raise))
            TU9_ = GRIP["tuck_up"]
            cu9_ = fl.grid.beat_at(t - EG9_["off"]) - EG9_["b0"] + 1.0
            CB9_ = (TPm_.get("chain_beats") or {}).get(f"{ln}/{fn}")
            # (stage 3m: the couple's chains, I re-form and own re-form counts only for the tucks at these beats: keyed by the couple alone,
            # S3.2's (beat 60) played at lead2/follow3's second upright tuck too (chorus1, beat 84), sandwiched and over at 1684 to 1689)
            own9_ = CB9_ is None or any(abs(EG9_["b0"] - b_) < 0.5 for b_ in CB9_)
            bk9_ = f"{ln}/{fn}@{int(round(EG9_['b0']))}"
            BK9o_ = (TPm_.get("by_key") or {}).get(bk9_)
            if BK9o_:
                # (stage 3r: one tuck's own settings over the table's (a dict setting merged one level down), e.g. lead2/follow3's drape let
                # go at the end of turn 183 with a small lift toward her)
                TPm_ = dict(TPm_, **{k_: (dict(TPm_.get(k_) or {}, **v_) if (isinstance(v_, dict) and isinstance(TPm_.get(k_), dict)) else v_) for k_, v_ in BK9o_.items()})
            I9_ = TPm_.get("in") or TU9_["in"]
            gp9_ = DS.smoother((cu9_ - I9_[0]) / (I9_[1] - I9_[0]))
            cw9_ = DS.smoother((cu9_ - I9_[0]) / (I9_[1] - I9_[0]) * TPm_.get("his_lead", 1.5))
            XC9h_ = (TPm_.get("exit_chains") or {}).get(bk9_)
            if XC9h_ and XC9h_.get("his_table_from_frame") is not None and fr_ >= XC9h_["his_table_from_frame"]:
                # (stage 3s: while the hold agent's exit plays on past the tuck's own end, his hand is the next hold's (the table's turn at
                # full weight) from the frame QH4 gave it to the next hold, as the exit was built against)
                cw9_ = 0.0
            TP9_ = TU9_["pivot"]
            th9_ = math.pi * DS.smoother((cu9_ - TP9_[0]) / (TP9_[1] - TP9_[0])) * TP9_[2] * TPm_.get("pivot_sign", 1.0)
            pvp9_ = DS.smoother((cu9_ - TP9_[0]) / (TP9_[1] - TP9_[0]))
            tc9_ = cu9_
            pve9_ = DS.smoother((cu9_ - ((TPm_.get("pivot_chains") or {}).get("_entry") or [2.8, 3.4])[0]) / max(1e-6, ((TPm_.get("pivot_chains") or {}).get("_entry") or [2.8, 3.4])[1] - ((TPm_.get("pivot_chains") or {}).get("_entry") or [2.8, 3.4])[0]))
            if TPm_.get("exit_turn") and not TPm_.get("part") and (TPm_.get("exit_chains") or {}).get(bk9_):
                # (stage 3s: a tuck whose exit chain plays in place of the hand-back (no part): his hand's exit turn still runs, as on the
                # stand-in the exit was built against)
                XT9e_ = TPm_["exit_turn"]
                if cu9_ >= (XT9e_.get("counts") or [6.9, 7.5])[0]:
                    XTf9_ = True
            if TPm_.get("part"):
                # (the hands part after the turn, as the dance's own do, between these counts: the table lets go (her fingers open, her
                # hand off his palm); the low hold forms again after the tuck as before)
                PA9_ = TPm_["part"]
                PT9_ = TPm_.get("part_turn")
                if PT9_ and bk9_ in (PT9_.get("keys") or []):
                    # (stage 3o, decisions 179: where the tuck's swivel lifts past 195 degrees, the table lets go by her forearm's turn
                    # (part_turn.deg, about 225 to 260), not by these counts: by count it had let go half way as her turn passed 195, so the
                    # lift played at 38 per cent or less (192) or not at all (74, 84). Never earlier than the counts; where her turn doesn't get
                    # there, by the later counts part_turn.late. The release only grows; the re-form waits for it and moves back with it)
                    PTS9_ = fl.__dict__.setdefault("_ht_pt_st", {})
                    s09_ = PTS9_.get(k)
                    if s09_ is not None and s09_["b0"] == EG9_["b0"] and s09_["t"] == t:
                        rp9_, cd9_, cp9_ = s09_["r_before"], s09_["cd_before"], s09_["cu_before"]
                    elif s09_ is not None and s09_["b0"] == EG9_["b0"] and 0.0 < t - s09_["t"] <= 0.05:
                        rp9_, cd9_, cp9_ = s09_["r"], s09_["cd"], s09_["cu"]
                    else:
                        rp9_, cd9_, cp9_ = 0.0, None, None
                    LT9_ = PT9_.get("late") or [PA9_[1], PA9_[1] + 0.4]
                    ptr9_ = {"rc": DS.smoother((cu9_ - PA9_[0]) / (PA9_[1] - PA9_[0])), "rl": DS.smoother((cu9_ - LT9_[0]) / (LT9_[1] - LT9_[0])),
                             "rp": rp9_, "r": rp9_, "done": False,
                             # (min_counts: the release takes at least this many counts once it starts: her turn crosses 225 to 260 in one
                             # or two frames as they part, and let go in a frame her wrist jumped 6 to 14 cm (1289, 1569, 3935))
                             "rmax": (rp9_ + max(0.0, cu9_ - cp9_) / PT9_["min_counts"]) if (PT9_.get("min_counts") and cp9_ is not None) else 1.0}
                    if os.environ.get("PT_DBG"):
                        print("PTDBG", round(t * fl.fps, 2), k[0], k[3], round(cu9_, 3), round(rp9_, 3), cd9_ and round(cd9_, 3), (s09_ or {}).get("t") and round(s09_["t"] * fl.fps, 2), flush=True)
                    PTS9_[k] = {"t": t, "b0": EG9_["b0"], "r_before": rp9_, "cd_before": cd9_, "cu_before": cp9_, "r": rp9_, "cd": cd9_, "cu": cu9_}
                    if cd9_ is not None and cu9_ >= PA9_[1]:
                        ptr9_ = None
                        if not TPm_.get("reform"):
                            # (stage 3s: let go for good where nothing re-forms (a free spin): the base weight came back as the release ended,
                            # her hand half back on his for 8 frames, verse1 1062 to 1069)
                            tw = 0.0
                else:
                    tw *= 1.0 - DS.smoother((cu9_ - PA9_[0]) / (PA9_[1] - PA9_[0]))
                    cd9_ = None
                    # (stage 3s: with handback_standin this is the stand-in hand-back at the next move's first count; flagged in the config's
                    # doc, not in the table's row: the row's text isn't started yet here)
                XT9c_ = TPm_.get("exit_turn")
                if XT9c_ and cu9_ >= (XT9c_.get("counts") or [6.9, 7.5])[0] and not (PT9_ and bk9_ in (PT9_.get("keys") or [])):
                    XTf9_ = True
                if TPm_.get("reform") and cu9_ >= PA9_[1] and ptr9_ is None:
                    # (stage 3g: after they part, the low hold forms again by the table from these counts (and the near gate), not from
                    # wherever the dance's own grip brings the hands together: at S3.2's 1299 and verse1's 1055 that grip already had her
                    # hand 12 to 18 mm into his before the table took it)
                    RF9_ = ((TPm_.get("reform_by_couple") or {}).get(f"{ln}/{fn}") if own9_ else None) or TPm_["reform"]     # (stage 3l: a couple's own re-form counts)
                    if cd9_ is not None and cd9_ > PA9_[1]:
                        RF9_ = [RF9_[0] + (cd9_ - PA9_[1]), RF9_[1] + (cd9_ - PA9_[1])]     # (stage 3o: after a release by the turn, as late as it came)
                    gp9_, cw9_, th9_ = 0.0, 0.0, 0.0
                    tw = wc * DS.smoother((cu9_ - RF9_[0]) / (RF9_[1] - RF9_[0]))
                    if cd9_ is not None and PT9_ and PT9_.get("reform_floor"):
                        # (stage 3o: after a release by her turn the re-form's first frames keep a little weight, so no frame is skipped
                        # (her arm solve's return runs on): at no weight her wrist went to the dance's own for a frame, 3.8 to 5 cm at 1300 to 1303)
                        tw = max(tw, PT9_["reform_floor"] * wc)
                    RI9_ = TPm_.get("reform_I") if own9_ else None
                    if RI9_ is True or (isinstance(RI9_, list) and f"{ln}/{fn}" in RI9_):
                        # (stage 3l, decisions 174: the low hold re-forms in I (her fingers on his index), as it formed before the tuck
                        # (decisions 161): re-formed in M, S3.2's had his index over the back of her fingers as they came down, 1310 to
                        # 1313; where M can't hold, his index goes under, in I (human interventions 55))
                        rfI9_ = True
        elif kd_ is not None and kd_[1] == "uap":
            ru_ = kd_[2]
            tw *= 1.0 - DS.smoother(ru_ / HT.get("uap_off", 0.35))
        elif kd_ is not None and kd_[1] == "tuck":
            TC_ = HT.get("tuck_carry")
            E9_ = None
            if TC_ and ls == "Left":
                E9_ = next((E for E in (getattr(fl, "_tup_ev", None) or []) if E["lead"] == ln and E["follow"] == fn and E["T"](1.0) < t < E["T"](TC_["out"][1] + 0.5)), None)
            if E9_ is not None:
                # (stage 3e: into a tuck the table keeps her hand on his as it is (I), his hand going to the tuck's own upright one by the
                # tuck's palms (cw9_); the table lets go only between the tuck's counts out[0] and out[1])
                cu9_ = fl.grid.beat_at(t - E9_["off"]) - E9_["b0"] + 1.0
                cw9_ = DS.smoother(kd_[3] / TC_.get("in", 0.35))
                tw *= 1.0 - DS.smoother((cu9_ - TC_["out"][0]) / (TC_["out"][1] - TC_["out"][0]))
            else:
                tw *= 1.0 - DS.smoother(kd_[3] / 0.35)
        else:
            tw *= 1.0 - rb_
        if fl._whip_pairs and (ln, fn) in fl._whip_pairs:
            ww_ = fl._pose_w(fl._whip_pairs[(ln, fn)], t, half=0.8)
            tw *= 1.0 - DS.smoother(ww_ / HT.get("whip_off", 0.5))
        if (ls, fs) == ("Right", "Right") and f"{ln}/{fn}" in (HT.get("right_to_right") or []):
            pair = "rr"     # (stage 3i: a right-to-right hold, where the table has one)
        elif (ls, fs) not in (("Left", "Right"), ("Right", "Left")):
            continue
        else:
            pair = "main" if ls == "Left" else "other"
        ps_ = st.get(k)
        ps_ = ps_ if ps_ is not None and 0.0 < t - ps_["t"] <= 0.05 else None
        _D9 = os.environ.get("RET_DBG")
        if _D9 and k[0] == _D9.split(":")[0] and k[2] == _D9.split(":")[1] and k[1] == "Left" and int(_D9.split(":")[2]) <= fr_ <= int(_D9.split(":")[3]):
            _sp9 = _SWIVEL_PREV.get((id(fl), "ht", k[2], k[3])); _tp9 = _TWIST_PREV.get(((id(fl), "ht", k[2], k[3]), "tw"))
            print("RETDBG", fr_, k[3], "%s" % 'skipA', "tw %.4f" % tw, "tc", tc9_ is not None and round(tc9_, 3), "sw", _sp9 and round(math.degrees(_sp9[1]), 1), "tw_deg", _tp9 and round(_tp9[1], 1), flush=True)
        if tw <= 1e-3 and (ru9_ or XTf9_) and EG9_ is not None:
            tw = (RHq9_ or {}).get("floor", 0.006)       # (stage 3q: the hold played on at a little weight while her arm returns; stage 3s: and through the exit turn)
        if tw <= 1e-3 and ps_ is None:
            continue
        seen.add(k)
        dt = (t - ps_["t"]) if ps_ is not None else 1.0 / fl.fps
        # (the stretch blend: the spring's, eased, no faster than s_rate a second)
        s_ = _ht_stretch(fl, ln, fn, t)
        if s_ is None:
            s_ = ps_["s"] if ps_ is not None else HT.get("s_default", 0.0)
        s_ = DS.smoother(s_)
        if ps_ is not None:
            ds_ = HT.get("s_rate", 3.0) * dt
            s_ = ps_["s"] + max(-ds_, min(ds_, s_ - ps_["s"]))
        # (M or I: I throughout for the listed leads; else I while her hand turns in his (a tuck's pivot, an underarm pass)
        # and while the hold forms or lets go (a hand-off, a free spin's let-go and catch), M when it's whole)
        if HT.get("per_couple"):
            mi_ = 0.0       # (no switch: the hold is the table's "use", stage 3b)
        elif ln in HT.get("I_leads", []):
            mi_ = 1.0
        else:
            mi_ = 1.0 - DS.smoother((wc - HT.get("mi_form", [0.4, 0.95])[0]) / (HT.get("mi_form", [0.4, 0.95])[1] - HT.get("mi_form", [0.4, 0.95])[0]))
            if kd_ is not None and kd_[1] == "tuck":
                mi_ = max(mi_, DS.smoother(kd_[3] / 0.2))
            if kd_ is not None and kd_[1] == "uap":
                mi_ = max(mi_, DS.smoother(ru_ / 0.15))
            mi_ = max(mi_, DS.smoother(rb_ / 0.3))
        if ps_ is not None:
            dm_ = HT.get("mi_rate", 4.0) * dt
            mi_ = ps_["mi"] + max(-dm_, min(dm_, mi_ - ps_["mi"]))
        _D9 = os.environ.get("RET_DBG")
        if _D9 and k[0] == _D9.split(":")[0] and k[2] == _D9.split(":")[1] and k[1] == "Left" and int(_D9.split(":")[2]) <= fr_ <= int(_D9.split(":")[3]):
            _sp9 = _SWIVEL_PREV.get((id(fl), "ht", k[2], k[3])); _tp9 = _TWIST_PREV.get(((id(fl), "ht", k[2], k[3]), "tw"))
            print("RETDBG", fr_, k[3], "%s" % 'skipB', "tw %.4f" % tw, "tc", tc9_ is not None and round(tc9_, 3), "sw", _sp9 and round(math.degrees(_sp9[1]), 1), "tw_deg", _tp9 and round(_tp9[1], 1), flush=True)
        if tw <= 1e-3 and (ru9_ or XTf9_) and EG9_ is not None:
            tw = (RHq9_ or {}).get("floor", 0.006)       # (stage 3q: the hold played on at a little weight while her arm returns; stage 3s: and through the exit turn)
        if tw <= 1e-3:
            if not _ht_ease_out(fl, k, ps_, t, HT):
                st.pop(k, None)
            continue
        holds_ = "MM"
        aw_, D9_, fI9_, awT_, yT9s_ = 0.0, None, None, 0.0, None
        if HT.get("per_couple"):
            P3_ = _ht_pose3(ln, fn, pair, s_)
            if P3_ is None:
                fl.report.setdefault("table_missing", {}).setdefault(f"{ln}:{ls}/{fn}:{fs}", []).append(fr_)
                if not _ht_ease_out(fl, k, ps_, t, HT):
                    st.pop(k, None)
                continue
            Rel, J, up_deg, holds_ = P3_
            mi_ = 0.0 if holds_ == "MM" else (1.0 if holds_ == "II" else 0.5)
            # (stage 3c: the switch, M to I over a marked move and back, where the table has keys for it; rig_table3 has none)
            mk_ = None
            bt_ = fl.grid.beat_at(t)
            for M9_ in getattr(fl, "_sw_marks", None) or []:
                if M9_["lead"] == ln and M9_["follow"] == fn and M9_["pair"] == pair and M9_["beats"][0] - HT.get("switch_ramp_b", 0.5) <= bt_ <= M9_["beats"][1] + HT.get("switch_ramp_b", 0.5):
                    mk_ = M9_
                    break
            AT_ = HT.get("angle_table")
            aw_ = 0.0
            D9_ = _ht_down(ln, fn, pair) if AT_ else None
            if D9_ is not None:
                # (stage 3e: the angled hold from rig_table4 by the closeness and the settling: level at stretch, while forming and while
                # letting go; fully angled at the closest)
                aw_ = s_ * (ps_.get("w_set", 0.0) if ps_ is not None else 0.0)
                awT_ = aw_
                AN9_ = HT.get("angle") or {}
                if AT_.get("follow_slope") and ps_ is not None and ps_.get("sl") is not None and ps_.get("sl0") is not None and AN9_.get("deg"):
                    # (stage 3e: the hands angle as far as the forearms have sloped, within follow_slope either way: angled ahead of the
                    # arms, or level while the arms are still down, put her wrist 8 to 15 degrees past its limit)
                    ach_ = max(0.0, (ps_["sl0"] - ps_["sl"]) / AN9_["deg"])
                    if AT_.get("follow_hers") and ps_.get("slh") is not None and ps_.get("sl0h") is not None:
                        # (her forearm's own slope too: her elbow comes back slower than the hands, and the hands going level ahead of
                        # it bent her wrist back 9 to 11 degrees past its limit)
                        ach_ = max(ach_, (ps_["sl0h"] - ps_["slh"]) / AN9_["deg"])
                    lf_ = AT_["follow_slope"]
                    aw_ = min(max(aw_, ach_ - lf_), ach_ + lf_, 1.0)
                if AT_.get("wrist_back") and ps_ is not None and ps_.get("ew", 0.0) > 0.0:
                    # (and less where a wrist was past its limit last frame)
                    aw_ = max(0.0, aw_ - AT_["wrist_back"] * ps_["ew"])
                if AT_.get("rate") and ps_ is not None and ps_.get("aw") is not None:
                    r9_ = AT_["rate"] * dt
                    aw_ = ps_["aw"] + max(-r9_, min(r9_, aw_ - ps_["aw"]))
            sw9_ = 0.0
            fI_ = ps_.get("formI") if ps_ is not None else None
            if rfI9_ and not fI_:
                fI_ = True      # (stage 3l: the tuck's re-form in I; kept in I to the hold's end, as a hold formed in I is)
            if fI_ is None:
                fI_ = False
                XB_ = HT.get("form_I_before_mark_b")
                if XB_ and holds_ == "MM":
                    # (stage 3e: a hold that forms with a turn's switch due within XB_ beats forms in I and stays in I to its end: there is
                    # no time to settle in M and switch)
                    for M9_ in getattr(fl, "_sw_marks", None) or []:
                        if (M9_["lead"] == ln and M9_["follow"] == fn and M9_["pair"] == pair and M9_["beats"][1] > bt_
                                and M9_["beats"][0] - HT.get("switch_ramp_b", 0.5) <= bt_ + XB_):
                            fI_ = True
                            break
            fI9_ = fI_
            if fI_:
                LI9_ = _ht_level(ln, fn, pair, "I", s_)
                DI9_ = _ht_table().get((ln, fn, pair, "I", "compress_down"))
                if LI9_ is not None:
                    Rel, J, up_deg = LI9_
                    holds_ = "II"
                    mi_ = 1.0
                    D9_ = ("I", DI9_) if (DI9_ is not None and D9_ is not None) else None
                    if D9_ is None:
                        aw_ = 0.0
            if mk_ is not None and HT.get("switch_on") and holds_ == "MM":
                K9_ = _ht_switch_keys(ln, fn, pair)
                if K9_ and D9_ is not None and D9_[0] == "M":
                    rb9_ = HT.get("switch_ramp_b", 0.5)
                    p9_ = min(1.0, max(0.0, (bt_ - (mk_["beats"][0] - rb9_)) / rb9_)) * (1.0 - min(1.0, max(0.0, (bt_ - mk_["beats"][1]) / rb9_)))
                    ap9_ = AT_.get("switch_angle_part", 0.0) if AT_ else 0.0
                    if ap9_ > 0.0:
                        # (stage 3e, where the switch plays away from the closest: the hold angles down first, then the chain plays)
                        aw_ = max(aw_, DS.smoother(min(1.0, p9_ / ap9_)) * (ps_.get(AT_.get("switch_angle_by", "w_set"), 0.0) if ps_ is not None else 0.0))
                    u9_ = DS.smoother(max(0.0, (p9_ - ap9_) / max(1e-6, 1.0 - ap9_)))
                    if u9_ > 0.0:
                        # (the switch: the level hold blended straight from M to I, the angled one along rig_table4's chain; the two
                        # blended by the angle's weight)
                        LM9_, LI9_ = _ht_level(ln, fn, pair, "M", s_), _ht_level(ln, fn, pair, "I", s_)
                        Rc9_, Jc9_ = _ht_switch_pose(K9_, u9_)
                        lev9_ = _ht_blend(LM9_, LI9_, u9_) if (LM9_ is not None and LI9_ is not None) else (Rel, J, up_deg)
                        if AT_ and AT_.get("switch_level") == "transfer" and LM9_ is not None:
                            # (stage 3e trial: the chain's own motion, from the angled M, carried onto the level M: her hand and each joint
                            # moved from level M as the chain moves from angled M)
                            DM9_ = D9_[1]
                            Rt9_ = LM9_[0] @ DM9_[0].inverted() @ Rc9_
                            Jt9_ = {w: {k: (LM9_[1][w][k] @ DM9_[1][w][k].inverted() @ Jc9_[w][k]) for k in LM9_[1][w] if (k in DM9_[1][w] and k in Jc9_[w])} for w in ("his", "hers")}
                            lev9_ = (Rt9_, Jt9_, LM9_[2])
                        dn9_ = (Rc9_, Jc9_, D9_[1][2])
                        Rel, J, up_deg = _ht_blend(lev9_, dn9_, aw_)
                        sw9_ = u9_
                        holds_ = "M>I %.2f" % u9_
            CHS_ = (HT.get("chains") or {}).get(f"{ln}/{fn}/{pair}")
            if CHS_ and holds_ == "MM" and sw9_ <= 0.0 and not fI_:
                # (stage 3h: M closes in by its down_chain, level M at the closest to angled M (decisions 158, 162, 165): the keys before the
                # slide by the closeness, eased in from s0 to s_in; the slide itself (the zone, from its first stage on) played through at a
                # fixed speed once the partners are at the closest (closeness s_in and over, still closing, the hold settled), and back the
                # same way as they part (closeness under s_out, opening), so it never parks part way; easing out, the reverse)
                CK9_ = _ht_chain(ln, fn, pair, CHS_)
                if CK9_ is not None:
                    uz9_ = CK9_["uz"]
                    wsp9_ = ps_.get("w_set", 0.0) if ps_ is not None else 0.0
                    s09_, si9_, so9_ = CHS_.get("s0", 0.2), CHS_.get("s_in", 0.95), CHS_.get("s_out", 0.985)
                    pre9_ = uz9_ * DS.smoother(max(0.0, min(1.0, (s_ - s09_) / max(si9_ - s09_, 1e-6)))) * wsp9_
                    cu0_ = ps_.get("chu", 0.0) if ps_ is not None else 0.0
                    sp9_ = ps_.get("chs") if ps_ is not None else None
                    zin_ = ps_.get("chzin", False) if ps_ is not None else False
                    if wsp9_ >= CHS_.get("settled", 0.99) and s_ >= si9_ and (sp9_ is None or s_ >= sp9_ - 1e-4):
                        zin_ = True
                    if wsp9_ < CHS_.get("settled", 0.99) or (s_ < so9_ and sp9_ is not None and s_ < sp9_ - 1e-4) or s_ < si9_ - 0.05:
                        zin_ = False
                    want9_ = 1.0 if zin_ else pre9_
                    dz9_ = (1.0 - uz9_) / max(CHS_.get("zone_frames", 5.0), 1.0) * dt * 30.0
                    dp9_ = uz9_ / max(CHS_.get("pre_frames", 6.0), 1.0) * dt * 30.0
                    if want9_ >= cu0_:
                        cu9c_ = min(want9_, cu0_ + (dz9_ if (cu0_ >= uz9_ - 1e-6 or want9_ > uz9_) else dp9_))
                    else:
                        cu9c_ = max(want9_, cu0_ - (dz9_ if cu0_ > uz9_ + 1e-6 else dp9_))
                    Rc9_, Jc9_ = _ht_switch_pose(CK9_["keys"], cu9c_)
                    K09_ = CK9_["keys"][0]
                    # (the chain's motion from its start carried onto the level hold as it is now: at the closest the two are the same)
                    Rel = Rel @ K09_[1].inverted() @ Rc9_
                    J = {w: {k9: (J[w][k9] @ K09_[2][w][k9].inverted() @ Jc9_[w][k9]) if (k9 in K09_[2][w] and k9 in Jc9_[w]) else J[w][k9] for k9 in J[w]} for w in ("his", "hers")}
                    up_deg = up_deg + (CK9_["up"][1] - CK9_["up"][0]) * cu9c_
                    chu9_, chz9_ = cu9c_, bool(cu9c_ > uz9_ + 1e-6)
                    chon9_ = cu9c_ > 0.0 or (ps_ is not None and ps_.get("chlt") is not None and t - ps_["chlt"] < CHS_.get("tail_s", 0.3))
                    holds_ = holds_ + " chain %.2f%s" % (cu9c_, " zone" if chz9_ else "")
                    st_chain_ = {"chu": cu9c_, "chs": s_, "chzin": zin_}
                    fl.__dict__.setdefault("_ht_chain_st", {})[k] = st_chain_
            if D9_ is not None and sw9_ <= 0.0 and aw_ > 0.0:
                Rel, J, up_deg = _ht_blend((Rel, J, up_deg), D9_[1], aw_)
                holds_ = holds_ + ">" + D9_[0]
        else:
            Rel, J, up_deg = _ht_pose(pair, s_, mi_)
        ld, fd = D[ln], D[fn]
        B, Bf = ld.body, fd.body
        _, nl_, tl_ = B.hand_axes(ls)
        Hc = B.M(f"{ls}Hand").copy()
        PH9_ = (TPm_ or {}).get("push_hold") if (TPm_ and EG9_ is not None and tc9_ is not None and pair == "main") else None
        if PH9_:
            # (stage 3s, human interventions 65: his push is his step forward on 4, his arm holding its frame: over counts c0 to c1 his
            # hand kept where it was in his chest's frame (Spine2) at c0, eased in and out over ease counts; his own dance's arm drifted 6 to
            # 10 cm across his chest there)
            c09h_, c19h_ = PH9_.get("counts", [3.5, 4.5]); e9h_ = PH9_.get("ease", 0.2)
            SH9_ = fl.__dict__.setdefault("_ht_push_hold", {})
            Ch9_ = B.M("Spine2")
            EO9h_ = PH9_.get("ease_out")       # (stage 3s: [from, to] counts: back to his own dance's arm over these, about 1 cm a frame)
            if tc9_ >= c09h_ and tc9_ <= (EO9h_[1] if EO9h_ else c19h_):
                sh0_ = SH9_.get(k)
                if sh0_ is None or sh0_[0] != EG9_["b0"]:
                    sh0_ = (EG9_["b0"], Ch9_.inverted() @ Hc)
                    SH9_[k] = sh0_
                w9h_ = DS.smoother((tc9_ - c09h_) / e9h_) * (1.0 - (DS.smoother((tc9_ - EO9h_[0]) / max(1e-6, EO9h_[1] - EO9h_[0])) if EO9h_ else DS.smoother((tc9_ - (c19h_ - e9h_)) / e9h_)))
                if w9h_ > 1e-4:
                    Hc = _ht_lerp_m(Hc, Ch9_ @ sh0_[1], w9h_)
                    B.set_M(f"{ls}Hand", Hc)
        EH9_ = (TPm_ or {}).get("exit_hold") if (TPm_ and EG9_ is not None and tc9_ is not None and pair == "main") else None
        if EH9_:
            # (stage 3s: his hand held at its place in his chest's frame (Spine2) from counts[0] (the inverted hold's end) to counts[1] (the
            # release, where his exit turn takes over), eased in over ease: the tuck's raise easing out (7.0 to 7.4) took his hand away while
            # the exit still held the inverted hold, and her hand was out of reach at the release)
            c0h9_, c1h9_ = EH9_.get("counts", [6.9, 7.85]); eh9_ = EH9_.get("ease", 0.1)
            eo9h_ = EH9_.get("ease_out", 0.7)
            if c0h9_ <= tc9_ <= c1h9_ + eo9h_:
                SE9_ = fl.__dict__.setdefault("_ht_exit_hold", {})
                se0_ = SE9_.get(k)
                Ch9e_ = B.M("Spine2")
                if se0_ is None or se0_[0] != EG9_["b0"] or not (0.0 < t - se0_[2] <= 0.05):
                    if se0_ is None or se0_[0] != EG9_["b0"]:
                        se0_ = (EG9_["b0"], Ch9e_.inverted() @ Hc, t)
                se0_ = (se0_[0], se0_[1], t)
                SE9_[k] = se0_
                w9eh_ = DS.smoother((tc9_ - c0h9_) / max(1e-6, eh9_)) * (1.0 - DS.smoother((tc9_ - c1h9_) / max(1e-6, eo9h_)))
                if w9eh_ > 1e-4:
                    Hc = _ht_lerp_m(Hc, Ch9e_ @ se0_[1], w9eh_)
                    B.set_M(f"{ls}Hand", Hc)
                    holds_ += " ehold %.2f" % w9eh_
        HR9_ = ((TPm_ or {}).get("his_rot_by_key") or {}).get(bk9_) if (TPm_ and EG9_ is not None and tc9_ is not None and pair == "main") else None
        hrx9_ = None       # (stage 3z: his hand as the rows have it this frame, and its weight, when the rows are played exactly)
        hon9x_ = False     # (stage 3z: a hold-on chain with over_handoff playing this frame: the hand-off chain and the in-blend give way to it)
        if HR9_:
            # (stage 3v: his hand's turn from the hold agent's rows by count, in his chest's frame (Spine2), in place of the exit hold and the
            # exit turn: the inverted hold exited by rotating his hand (the joint check left her no free elbow with his hand held); rows'
            # rotations slerped by count, eased in and out over ease counts at the rows' ends; his hand's place as the table has it, or the rows'
            # (pos_field, in his chest's frame) where they carry one)
            HRc9_ = fl.__dict__.setdefault("_ht_his_rot", {})
            if HR9_["file"] not in HRc9_:
                jr9_ = json.load(open(HR9_["file"]))
                for kp_ in (HR9_.get("key_path") or ([HR9_["key"]] if HR9_.get("key") else [])):
                    jr9_ = jr9_[kp_]
                rr9_ = sorted(jr9_[HR9_.get("list", "rows")], key=lambda r_: float(r_[HR9_.get("count_field", "count")]))
                HRc9_[HR9_["file"]] = [(float(r_[HR9_.get("count_field", "count")]), Matrix([list(x_) for x_ in r_[HR9_.get("rot_field", "his_hand_in_chest_3x3")]]).to_quaternion(),
                                        (Vector(r_[HR9_["pos_field"]]) if HR9_.get("pos_field") and r_.get(HR9_["pos_field"]) is not None else None)) for r_ in rr9_]
            RR9_ = HRc9_[HR9_["file"]]
            if HR9_.get("mode") == "delta" and RR9_ and tc9_ >= RR9_[0][0]:
                # (the hold agent's exit turn as a delta in his chest's frame on the hand the exit hold plays (new = delta @ hand, in Spine2's
                # frame), slerped by count over its rows, the last held to fade[0] and eased out over fade (into the exit turn))
                FD9r_ = HR9_.get("fade", [7.85, 8.55])
                if tc9_ <= RR9_[-1][0]:
                    j9r_ = next((i_ for i_ in range(1, len(RR9_)) if RR9_[i_][0] >= tc9_), len(RR9_) - 1)
                    a9r_ = (tc9_ - RR9_[j9r_ - 1][0]) / max(1e-6, RR9_[j9r_][0] - RR9_[j9r_ - 1][0])
                    qd9r_ = RR9_[j9r_ - 1][1].slerp(RR9_[j9r_][1], max(0.0, min(1.0, a9r_))); wd9r_ = 1.0
                else:
                    qd9r_ = RR9_[-1][1]; wd9r_ = 1.0 - DS.smoother((tc9_ - FD9r_[0]) / max(1e-6, FD9r_[1] - FD9r_[0]))
                if wd9r_ > 1e-4:
                    qd9r_ = Quaternion().slerp(qd9r_, wd9r_)
                    C9r_ = B.M("Spine2").to_3x3().normalized()
                    R9r_ = (C9r_ @ qd9r_.to_matrix() @ C9r_.inverted() @ Hc.to_3x3().normalized()).to_4x4(); R9r_.translation = Hc.translation
                    Hc = R9r_; B.set_M(f"{ls}Hand", Hc)
                    holds_ += " hrotd %.2f" % wd9r_
            elif RR9_ and RR9_[0][0] <= ((t * fl.fps) if HR9_.get("by_frame") else tc9_) <= RR9_[-1][0]:
                # (stage 3z, by_frame: the rows keyed by their dance frame (count_field "frame") and read at this frame, t * fps, not by the rig's
                # count, which runs -0.01 to +0.02 count (up to 0.4 frame) off (frame - 1177) / 20 through the tuck)
                x9r_ = (t * fl.fps) if HR9_.get("by_frame") else tc9_
                j9r_ = next((i_ for i_ in range(1, len(RR9_)) if RR9_[i_][0] >= x9r_), len(RR9_) - 1)
                a9r_ = (x9r_ - RR9_[j9r_ - 1][0]) / max(1e-6, RR9_[j9r_][0] - RR9_[j9r_ - 1][0])
                q9r_ = RR9_[j9r_ - 1][1].slerp(RR9_[j9r_][1], max(0.0, min(1.0, a9r_)))
                Ch9r_ = B.M("Spine2"); R9r_ = (Ch9r_.to_3x3().normalized() @ q9r_.to_matrix()).to_4x4()
                if RR9_[j9r_][2] is not None and RR9_[j9r_ - 1][2] is not None:
                    R9r_.translation = Ch9r_ @ RR9_[j9r_ - 1][2].lerp(RR9_[j9r_][2], max(0.0, min(1.0, a9r_)))
                else:
                    R9r_.translation = Hc.translation
                er9_ = HR9_.get("ease", 0.1)
                # (stage 3z: ease_in and ease_out apart (in the rows' own units: frames when by_frame), 0 for none)
                ei9r_, eo9r_ = HR9_.get("ease_in", er9_), HR9_.get("ease_out", er9_)
                w9r_ = (DS.smoother((x9r_ - RR9_[0][0]) / ei9r_) if ei9r_ > 0.0 else 1.0) * ((1.0 - DS.smoother((x9r_ - (RR9_[-1][0] - eo9r_)) / eo9r_)) if eo9r_ > 0.0 else 1.0)
                if w9r_ > 1e-4:
                    Hc = _ht_lerp_m(Hc, R9r_, w9r_)
                    B.set_M(f"{ls}Hand", Hc)
                    holds_ += " hrot %.2f" % w9r_
                    if HR9_.get("exact"):
                        hrx9_ = (R9r_.copy(), w9r_)
        HO9_ = ((TPm_ or {}).get("his_offset_by_key") or {}).get(bk9_) if (TPm_ and EG9_ is not None and tc9_ is not None and pair == "main") else None
        if HO9_:
            # (stage 3s, human interventions 66-67: his hand's target moved by an offset in his chest's frame (Spine2) by the tuck's count, from
            # the hold agent's rows (linear between rows, held past the last), his arm solve following: raised about 15 cm and about 10 cm toward
            # her right from count 5.65, so her elbow can stay out in the inverted hold)
            HOc9_ = fl.__dict__.setdefault("_ht_his_off", {})
            if HO9_["file"] not in HOc9_:
                jo9_ = json.load(open(HO9_["file"]))
                if HO9_.get("key"):
                    jo9_ = jo9_[HO9_["key"]]
                rw9o_ = jo9_ if isinstance(jo9_, list) else jo9_.get(HO9_.get("list", "rows"), [])
                HOc9_[HO9_["file"]] = sorted(((float(r_[HO9_.get("count_field", "count")]), Vector(r_[HO9_.get("offset_field", "offset_chest_m")])) for r_ in rw9o_), key=lambda x_: x_[0])
            RO9_ = HOc9_[HO9_["file"]]
            if RO9_ and tc9_ >= RO9_[0][0] and not (HO9_.get("zero_after_last") and tc9_ > RO9_[-1][0]):
                if tc9_ >= RO9_[-1][0]:
                    of9_ = RO9_[-1][1]
                else:
                    j9o_ = next(i_ for i_ in range(1, len(RO9_)) if RO9_[i_][0] >= tc9_)
                    a9o_ = (tc9_ - RO9_[j9o_ - 1][0]) / max(1e-6, RO9_[j9o_][0] - RO9_[j9o_ - 1][0])
                    of9_ = RO9_[j9o_ - 1][1].lerp(RO9_[j9o_][1], a9o_)
                if of9_.length > 1e-6:
                    Hc = Hc.copy()
                    Hc.translation = Hc.translation + (of9_ if HO9_.get("space") == "world" else B.M("Spine2").to_3x3().normalized() @ of9_)
                    B.set_M(f"{ls}Hand", Hc)
                    holds_ += " hoff %.1f" % (100 * of9_.length)
        FH9_ = (TPm_ or {}).get("follow_her") if (TPm_ and EG9_ is not None and tc9_ is not None and pair == "main") else None
        if FH9_ and tc9_ >= FH9_.get("from", 6.0) and tc9_ < FH9_.get("to", 99.0) and cd9_ is None and (ptr9_ is None or ptr9_.get("r", 0.0) <= 0.0):
            # (stage 3s: after her turn she backs away with the hands still joined (no free spin): his hand follows her, eased in from
            # "from", so her shoulder is never more than reach_m from his hand (48: her shoulder 88 to 98 cm from his hand by count 6.85); his
            # arm extends to it as far as it reaches)
            w9f_ = DS.smoother((tc9_ - FH9_.get("from", 6.0)) / max(1e-6, FH9_.get("ease", 0.3)))
            d9f_ = Bf.head(f"{fs}Arm") - Hc.translation
            x9f_ = d9f_.length - FH9_.get("reach_m", 0.65)
            if x9f_ > 0.0 and w9f_ > 1e-4:
                Hc = Hc.copy()
                Hc.translation = Hc.translation + d9f_.normalized() * (x9f_ * w9f_)
                B.set_M(f"{ls}Hand", Hc)
            OU9f_ = FH9_.get("out", [6.9, 7.3])
            wo9f_ = w9f_ * (1.0 - DS.smoother((tc9_ - OU9f_[0]) / max(1e-6, OU9f_[1] - OU9f_[0])))
            if FH9_.get("raise_m") and wo9f_ > 1e-4:
                # (stage 3s: 48's lead3/follow3: the joined hands a little higher while he reaches, eased in from "from" and out over the
                # hand-back: his hand 16 to 18 cm below her shoulder needed 108 per cent of his arm)
                Hc = Hc.copy()
                Hc.translation = Hc.translation + Vector((0.0, 0.0, FH9_["raise_m"] * wo9f_))
                B.set_M(f"{ls}Hand", Hc)
                holds_ = holds_ + " fhr %.2f" % wo9f_
            LL9_ = FH9_.get("lead_lean")
            if LL9_ and DB.bn("Spine") in B.basis:
                # (stage 3s, decisions 94's lead-only lean: where his hand's place is further from his shoulder than arm_frac of his arm, his
                # chest leans toward her (about his lower spine, across his line to her) by the angle that moves his shoulder the rest of the
                # way, at most max_deg, eased as the raise and no faster than dps; his hand kept where it is)
                LS9_ = fl.__dict__.setdefault("_ht_lean", {})
                sh9l_ = B.head(f"{ls}Arm")
                la9l_ = (B.head(f"{ls}ForeArm") - sh9l_).length + (B.head(f"{ls}Hand") - B.head(f"{ls}ForeArm")).length
                sc9l_ = (Hc.translation - sh9l_).length - LL9_.get("arm_frac", 0.95) * la9l_
                u9l_ = Bf.head(f"{fs}Arm") - sh9l_
                u9l_.z = 0.0
                pv9l_ = B.head(DB.bn("Spine"))
                hh9l_ = max(0.2, sh9l_.z - pv9l_.z)
                th9l_ = math.degrees(math.asin(max(0.0, min(1.0, sc9l_ / hh9l_)))) * wo9f_ if sc9l_ > 0.0 else 0.0
                th9l_ = min(th9l_, LL9_.get("max_deg", 5.0))
                l09_ = LS9_.get(k)
                if l09_ is not None and 0.0 < t - l09_[0] <= 0.05:
                    mx9l_ = LL9_.get("dps", 30.0) * (t - l09_[0])
                    th9l_ = l09_[1] + max(-mx9l_, min(mx9l_, th9l_ - l09_[1]))
                LS9_[k] = (t, th9l_)
                if th9l_ > 1e-3 and u9l_.length > 1e-6:
                    ax9l_ = Vector((0.0, 0.0, 1.0)).cross(u9l_.normalized()).normalized()
                    B.turn(DB.bn("Spine"), Quaternion(ax9l_, math.radians(th9l_)))
                    B.set_M(f"{ls}Hand", Hc)
                    holds_ = holds_ + " lean %.1f" % th9l_
        if gp9_ > 0.0:
            # (item G: her hand in his hand bone's frame palm to palm: her fingers along his (turned about his palm's normal by the
            # pivot), her palm facing his, her palm's centre gap_m out along his palm's normal from his (bone line to bone line),
            # along_m up his fingers; her fingers leaning off his by open_deg about the line across the palms)
            Yv9_ = Vector((0.0, 1.0, 0.0))
            _, nfg_, _t9 = Bf.hand_axes(fs)
            nL9_ = nl_.normalized()
            yL9_ = (Yv9_ - nL9_ * Yv9_.dot(nL9_)).normalized()
            yT9_ = (Quaternion(nL9_, th9_ + math.radians(TPm_.get("turn_deg", 0.0))) @ yL9_).normalized()
            if TPm_.get("fingers") == "forearm":
                # (her fingers on along her forearm's line in the palms' plane, so her wrist only bends, never turns sideways: her
                # hand turning on his palm as her arm turns under, not by the counts; the dance's own forearm this frame)
                R3h_ = Hc.to_3x3()
                nW9_ = (R3h_ @ nL9_).normalized()
                fa9_ = Bf.head(f"{fs}Hand") - Bf.head(f"{fs}ForeArm")
                fi9_ = fa9_ - nW9_ * fa9_.dot(nW9_)
                if fi9_.length > 0.25 * fa9_.length:
                    yl9_ = R3h_.inverted() @ fi9_.normalized()
                    yl9_ = (yl9_ - nL9_ * yl9_.dot(nL9_)).normalized()
                    yT9_ = (yT9_ * (1.0 - TPm_.get("follow", 1.0)) + yl9_ * TPm_.get("follow", 1.0)).normalized()
            if TPm_.get("fingers_dps") and ps_ is not None and ps_.get("yT") is not None:
                # (stage 3g: her fingers' line on his palm turns no faster than fingers_dps: at S3.2's hand-off start her forearm's line in
                # the palms' plane swung, and her hand turned 11 degrees in his in a frame at 1210)
                yp9_ = ps_["yT"]
                a9_ = yp9_.angle(yT9_, 0.0)
                m9_ = math.radians(TPm_["fingers_dps"]) * dt
                if a9_ > m9_:
                    ax9_ = yp9_.cross(yT9_)
                    if ax9_.length > 1e-9:
                        yT9_ = (Quaternion(ax9_.normalized(), m9_) @ yp9_).normalized()
                    yT9_ = (yT9_ - nL9_ * yT9_.dot(nL9_)).normalized()
            yT9s_ = yT9_.copy()
            nT9_ = -nL9_
            tT9_ = yT9_.cross(nT9_) if fs == "Right" else nT9_.cross(yT9_)
            nF9_ = nfg_.normalized()
            yF9_ = (Yv9_ - nF9_ * Yv9_.dot(nF9_)).normalized()
            tF9_ = yF9_.cross(nF9_) if fs == "Right" else nF9_.cross(yF9_)
            R9_ = Matrix((yT9_, nT9_, tT9_)).transposed() @ Matrix((yF9_, nF9_, tF9_.normalized())).transposed().transposed()
            pcL9_ = Hc.inverted() @ B.palm_point(ls, 0.0)
            pcF9_ = Bf.M(f"{fs}Hand").inverted() @ Bf.palm_point(fs, 0.0)
            tL9_ = (tl_ - nL9_ * tl_.dot(nL9_)).normalized()
            tgt9_ = pcL9_ + nL9_ * TPm_.get("gap_m", 0.03) + yT9_ * TPm_.get("along_m", 0.0) - tL9_ * TPm_.get("side_m", 0.0)
            if TPm_.get("open_deg"):
                ax9_ = yT9_.cross(nL9_).normalized()
                qo9_ = Quaternion(ax9_, math.radians(TPm_["open_deg"]))
                R9_ = qo9_.to_matrix() @ R9_
                tgt9_ = pcL9_ + nL9_ * (TPm_.get("gap_m", 0.03)) + (qo9_ @ (yT9_ * TPm_.get("along_m", 0.0))) - tL9_ * TPm_.get("side_m", 0.0)
            if TPm_.get("adj"):
                # (a rigid fit's correction, as round 42's palmfit2 gives it: mm along and degrees about his palm's normal, his fingers'
                # line and his thumb's side, about her palm's centre)
                A9_ = TPm_["adj"]
                R09_ = Matrix((nL9_, yL9_, tL9_)).transposed()
                rv9_ = Vector((math.radians(A9_[3]), math.radians(A9_[4]), math.radians(A9_[5])))
                Rr9_ = Quaternion(rv9_.normalized(), rv9_.length).to_matrix() if rv9_.length > 1e-9 else Matrix.Identity(3)
                R9_ = (R09_ @ Rr9_ @ R09_.transposed()) @ R9_
                tgt9_ = tgt9_ + R09_ @ (Vector(A9_[:3]) / 1000.0)
            if TPm_.get("adj_her"):
                # (her own palm's skin against her hand bone's normal: her hand rolled about her own fingers' line and tipped about her
                # own thumb's side, in her frame, so the correction turns with her hand in the pivot)
                AH9_ = TPm_["adj_her"]
                R9_ = R9_ @ Quaternion(yF9_, math.radians(AH9_[0])).to_matrix() @ Quaternion(tF9_.normalized(), math.radians(AH9_[1])).to_matrix()
            RG9_ = R9_.to_4x4()
            RG9_.translation = tgt9_ - R9_ @ pcF9_
            PE9_ = _ht_palms_entry(ln, fn) if (TPm_.get("entry") and pair == "main") else None
            if PE9_ is not None:
                # (stage 3i: the table's own palms entry (rig_table8's tuck_palms: palm to palm, 4 to 5 cm2, at most 1.65 mm), not 3f's
                # construction, both hands' fingers the entry's; through the pivot the entry turned whole about the hold agent's pivot axis
                # through her palm's centre by the dance's pivot counts: a stand-in, the hold agent's pivot poses not played this stage)
                RE9_, JE9_, axE9_ = PE9_
                if axE9_ is None:
                    # (stage 3n: an entry with no pivot chain in its table (rig_table12's for lead4/follow5 and lead4/follow6) has no axis for
                    # her forearm's turn, so her hand never turned on his and her arm wound through her head as she turned (41.7 mm at 1935):
                    # the axis from the tuck's own swivel chain instead, as the pivot chain's is taken (her fingers' line at 0 and at 45 degrees))
                    SWa9_ = (TPm_.get("swivel_chains") or {}).get(bk9_) or ((TPm_.get("swivel_chains") or {}).get(f"{ln}/{fn}") if own9_ else None)
                    if SWa9_:
                        KSa9_ = _ht_swivel_chain(SWa9_, TPm_.get("swivel_key_field"))
                        R45a9_, _j45 = _ht_switch_pose(KSa9_, 45.0)
                        yEa9_ = RE9_.to_3x3() @ Vector((0.0, 1.0, 0.0))
                        y45a9_ = R45a9_.to_3x3() @ Vector((0.0, 1.0, 0.0))
                        aa9_ = yEa9_.cross(y45a9_)
                        if aa9_.length > 1e-6:
                            axE9_ = aa9_.normalized()
                if TPm_.get("entry_axis") == "fingers":
                    # (stage 3r, human interventions 60 and 61: as she turns under, her fingers pivot round his, about the line his fingers
                    # point along (his hand bone's y), by her own turn)
                    axE9_ = Vector((0.0, TPm_.get("entry_axis_sign", 1.0), 0.0))     # (sign: her turn under reads negative about +y)
                phE9_ = abs(th9_) if TPm_.get("entry") == "counts" else 0.0
                if TPm_.get("entry") == "forearm" and axE9_ is not None:
                    # (the entry turned by her forearm's own turn about the pivot axis since the pivot began (the dance's forearm this
                    # frame, its line across the axis in his hand bone's frame, the turn added up frame to frame), 0 to 180 degrees)
                    fa9e_ = Hc.to_3x3().inverted() @ (Bf.head(f"{fs}Hand") - Bf.head(f"{fs}ForeArm"))
                    fp9e_ = fa9e_ - axE9_ * fa9e_.dot(axE9_)
                    ok9e_ = fp9e_.length > 0.2 * fa9e_.length
                    PS9e_ = fl.__dict__.setdefault("_ht_pe_st", {})
                    pe0_ = PS9e_.get(k)
                    acc9e_ = 0.0
                    st9e_ = 0.0
                    if pe0_ is not None and 0.0 < t - pe0_[0] <= 0.05:
                        acc9e_ = pe0_[2]
                        if pvp9_ > 0.0 and ok9e_ and pe0_[1] is not None:
                            st9e_ = math.atan2(pe0_[1].cross(fp9e_).dot(axE9_), pe0_[1].dot(fp9e_))
                            SC9e_ = TPm_.get("turn_step_cap_deg")
                            if SC9e_ and abs(math.degrees(st9e_)) > SC9e_:
                                # (stage 3p: a step past the cap is the projection of her forearm on the turn's plane swinging, not her turn:
                                # 48's went 227 to 365 degrees in a frame at 1051 (her forearm near the axis); the step before it goes on instead)
                                st9e_ = pe0_[3] if len(pe0_) > 3 else 0.0
                            acc9e_ += st9e_
                    PS9e_[k] = (t, fp9e_.normalized() if ok9e_ else (pe0_[1] if pe0_ is not None else None), acc9e_, st9e_)
                    TS9_ = (TPm_.get("turn_smooth_by_couple") or {}).get(f"{ln}/{fn}")
                    if TS9_:
                        # (stage 3o: her hand's turn on his played smoothed: the turn's rate eased toward her forearm's (alpha a frame), the
                        # angle drawn back toward hers (beta): her forearm's rate jumps 4 to 6 degrees a frame in lead6/follow6's pivots (13 to
                        # 17 to 11 at 514 to 517), and her elbow and wrist snapped there with the hand held on his)
                        SS9_ = fl.__dict__.setdefault("_ht_ts_st", {})
                        q0_ = SS9_.get(k)
                        if q0_ is not None and q0_[4] == t:
                            q0_ = q0_[5]
                        if q0_ is not None and 0.0 < t - q0_[0] <= 0.05:
                            rt0_ = acc9e_ - q0_[3]
                            rp0_ = q0_[2] + TS9_.get("alpha", 0.5) * (rt0_ - q0_[2])
                            pl0_ = q0_[1] + rp0_
                            pl0_ = pl0_ + TS9_.get("beta", 0.3) * (acc9e_ - pl0_)
                            SS9_[k] = (t, pl0_, pl0_ - q0_[1], acc9e_, t, q0_)
                            acc9e_ = pl0_
                        else:
                            SS9_[k] = (t, acc9e_, 0.0, acc9e_, t, None)
                        holds_ = holds_ + " ts"
                    if (TPm_.get("turn_key_by_key") or {}).get(bk9_, TPm_.get("turn_key")) == "turn_body_deg":
                        # (stage 3r: this tuck keyed by her shoulders' own turn, not her forearm's about his fingers' line: there her forearm
                        # passes near that line and its turn winds back (48: to 134 and back to -66) while her body turns a full circle;
                        # her shoulders' yaw about the vertical, unwrapped from the tuck's start, clockwise from above as turn_deg; below 0
                        # (her counter-turn) the chain's turn-0 pose)
                        v9b_ = Bf.head("LeftArm") - Bf.head("RightArm")
                        y9b_ = math.degrees(math.atan2(v9b_.y, v9b_.x))
                        BY9_ = fl.__dict__.setdefault("_ht_body_yaw", {})
                        by0_ = BY9_.get(k)
                        if by0_ is not None and by0_[3] == EG9_["b0"] and 0.0 < t - by0_[0] <= 0.05:
                            dy9b_ = (y9b_ - by0_[1] + 180.0) % 360.0 - 180.0
                            ac9b_ = by0_[2] - dy9b_
                            mn9b_ = by0_[4] if len(by0_) > 4 else 0.0
                        else:
                            ac9b_, mn9b_ = 0.0, 0.0
                            SDb9_ = TPm_.get("turn_body_seed")
                            if SDb9_:
                                # (stage 3s: a window that starts inside a tuck (the tucks at 92 and 93 run on from chorus1 into chorus1_tail at 1916)
                                # takes her turn so far from a reach file's turn_body_deg (her torso is the dance's own, the same in every config);
                                # measured from the window's first frame, 92's turn read 332 at most against 410)
                                SDc9_ = fl.__dict__.setdefault("_ht_tb_seed", {})
                                if SDb9_ not in SDc9_:
                                    try:
                                        js9s_ = json.load(open(SDb9_))
                                        SDc9_[SDb9_] = {kk_: {int(r_["frame"]): float(r_["turn_body_deg"]) for r_ in vv_.get("rows", []) if r_.get("turn_body_deg") is not None}
                                                        for kk_, vv_ in js9s_.items() if isinstance(vv_, dict)}
                                    except Exception:
                                        SDc9_[SDb9_] = {}
                                sv9_ = SDc9_[SDb9_].get(f"{ln}/{fn} at {int(round(EG9_['b0']))}", {}).get(fr_)
                                if sv9_ is not None and sv9_ > 0.0:
                                    ac9b_, mn9b_ = sv9_, 0.0
                                    holds_ = holds_ + " seed"
                        if TPm_.get("turn_body_from_min", True) and ac9b_ - mn9b_ <= 90.0:
                            # (stage 3s: 0 at her turn's start, the lowest point of her counter-turn (as reach_QG0's turn_body_deg), held at 0
                            # before it: the lowest so far, until she has turned a quarter past it)
                            mn9b_ = min(mn9b_, ac9b_)
                        BY9_[k] = (t, y9b_, ac9b_, EG9_["b0"], mn9b_)
                        acc9e_ = math.radians(max(0.0, ac9b_ - (mn9b_ if TPm_.get("turn_body_from_min", True) else 0.0)))
                        holds_ = holds_ + " body"
                    phE9_ = max(0.0, min(math.radians(TPm_.get("entry_max_deg", 180.0)), acc9e_))
                    holds_ = holds_ + " fa %.0f" % math.degrees(acc9e_)
                    if ptr9_ is not None:
                        # (stage 3o: the release by her turn, now it's known)
                        PT9_ = TPm_["part_turn"]
                        rt9_ = DS.smoother((math.degrees(acc9e_) - PT9_["deg"][0]) / (PT9_["deg"][1] - PT9_["deg"][0]))
                        ptr9_["r"] = max(ptr9_["rp"], min(ptr9_["rc"], max(rt9_, ptr9_["rl"]), ptr9_["rmax"]))
                        ptr9_["done"] = True
                SWP9_ = (TPm_.get("swivel_chains") or {}).get(bk9_) or ((TPm_.get("swivel_chains") or {}).get(f"{ln}/{fn}") if own9_ else None)
                RIS9_ = (TPm_.get("rise_chains") or {}).get(bk9_)
                rz9_ = None       # (stage 3s: the rise's phase: "before" its counts, "rise" in them, else None (the chain by her turn))
                if RIS9_ and tc9_ is not None and RIS9_.get("by_count_only"):
                    # (stage 3s: by count alone, not by her turn: before counts[0] the palms entry, from counts[0] to counts[1] the rise, then
                    # the chain by her turn; her shoulders' turn wobbles a fraction of a degree above 0 in her counter-turn, and the chain's
                    # turn-0 pose (the rise's end) flickered in before the rise had started (S3.2's 1231 to 1238))
                    RC9z_ = RIS9_.get("counts", [2.8, 3.5])
                    rz9_ = "before" if tc9_ < RC9z_[0] else ("rise" if tc9_ < RC9z_[1] else None)
                if RIS9_ and tc9_ is not None and RIS9_.get("by_count_only") and rz9_ is None and (phE9_ is None or phE9_ <= 1e-6) and not ((TPm_.get("exit_chains") or {}).get(bk9_) and tc9_ >= (TPm_.get("exit_chains") or {}).get(bk9_, {}).get("from", 6.9)):
                    # (stage 3s: past the rise's counts but before her turn has moved off 0, the rise's end held (the chain's turn-0 pose):
                    # neither playing, the palms entry came back for a frame, sandwiched at each class tuck's turn start (1007, 1524, 1884, 1905,
                    # 2566 7.8 mm, 3469, 3628, 4233))
                    rz9_ = "rise"
                if RIS9_ and tc9_ is not None and ((rz9_ == "rise") if RIS9_.get("by_count_only") else (phE9_ is None or phE9_ <= 1e-6)):
                    # (stage 3r: the hold agent's rise, keyed by count before her turn (its keys' u from 0 at counts[0] to 1 at counts[1]),
                    # held at its end until her turn starts; then the drape by her turn)
                    RC9_ = RIS9_.get("counts", [2.8, 3.5])
                    ur9_ = max(0.0, min(1.0, (tc9_ - RC9_[0]) / max(1e-6, RC9_[1] - RC9_[0])))
                    if tc9_ >= RC9_[0]:
                        KR9_ = _ht_swivel_chain(RIS9_["file"], RIS9_.get("key", "u"))
                        RE9_, JE9_ = _ht_switch_pose(KR9_, ur9_)
                        holds_ = holds_ + " rise %.2f" % ur9_
                        hco9_ = "swivel"
                XC9_ = (TPm_.get("exit_chains") or {}).get(bk9_)
                if XC9_ and tc9_ is not None and tc9_ >= XC9_.get("from", 6.9):
                    # (stage 3s: the hold agent's exit from the inverted hold (a brief release, then the hook into the next hold), keyed by count
                    # (its keys' turn_deg is (count - from) x per_count), in place of the stand-in hand-back; both hands' fingers its, her place
                    # following it as the swivel's)
                    KX9_ = _ht_swivel_chain(XC9_["file"], XC9_.get("key", "turn_deg"))
                    kx9_ = (tc9_ - XC9_.get("from", 6.9)) * XC9_.get("per_count", 100.0)
                    RE9_, JE9_ = _ht_switch_pose(KX9_, max(KX9_[0][0], min(kx9_, KX9_[-1][0])))
                    holds_ = holds_ + " exit %.1f" % kx9_
                    if kx9_ > KX9_[-1][0]:
                        # (stage 3s: past the exit's last key, while the tuck plays on for her arm's return, her hand goes over to the table's own
                        # hold as it is now (its chain running), over hand_to_table counts: held at the exit's last pose, the sugar push's
                        # compression ran on without her to 1844 and she caught up in a frame, sandwiched at 1845 and 1846)
                        wx9_ = DS.smoother((kx9_ - KX9_[-1][0]) / XC9_.get("per_count", 100.0) / max(1e-6, XC9_.get("hand_to_table", 0.25)))
                        RE9_ = _ht_lerp_m(RE9_, Rel, wx9_)
                        JE9_ = {w9: {k9: (q9_.slerp(J[w9][k9], wx9_) if k9 in J[w9] else q9_) for k9, q9_ in JE9_[w9].items()} for w9 in ("his", "hers")}
                        holds_ = holds_ + " >table %.2f" % wx9_
                    hco9_ = "swivel"
                    rz9_ = "exit"
                HN9_ = (TPm_.get("holdon_chains") or {}).get(bk9_)
                # (stage 3z, value "frame": the chain read at this frame's own count, (t * fps - frame0) / frames_per_count (the hold agent's
                # counts: 1232 is 2.75), not the rig's (up to 0.02 count, 0.4 frame, off it through the tuck); its start judged the same way)
                hc9f_ = ((t * fl.fps - HN9_.get("frame0", 1177.0)) / HN9_.get("frames_per_count", 20.0)) if (HN9_ and HN9_.get("value") == "frame") else tc9_
                if HN9_ and tc9_ is not None and hc9f_ >= HN9_.get("counts", [5.75, 6.2])[0] - 1e-6 and rz9_ is None:
                    # (stage 3s, chain C2: the hold agent's hold-on, keyed by its u from 0 at counts[0] to 1 at counts[1], held at its end after,
                    # taking over from the swivel chain at counts[0] until the exit's chain)
                    KH9o_ = _ht_swivel_chain(HN9_["file"], HN9_.get("key", "u"), HN9_.get("from_key"))
                    CN9o_ = HN9_.get("counts", [5.75, 6.2])
                    uh9o_ = max(0.0, min(1.0, (tc9_ - CN9o_[0]) / max(1e-6, CN9o_[1] - CN9o_[0])))
                    if HN9_.get("value") == "count":
                        uh9o_ = tc9_      # (stage 3v: a hand keyed by count itself (palm_hd6: rise, turn and hold in one, 2.75-7.45))
                    elif HN9_.get("value") == "frame":
                        uh9o_ = hc9f_
                    if HN9_.get("over_handoff"):
                        # (stage 3z: a chain that starts inside the hand-off (D29's lead-in from 1225, count 2.4, into the cup at the push) plays
                        # from its first count at full weight: the hand-off chain (to in[1], 2.8) and the low hold's blend into the palms give way)
                        hon9x_ = True
                        holds_ = holds_ + " hon>ho"
                    RE9_, JE9_ = _ht_switch_pose(KH9o_, max(KH9o_[0][0], min(uh9o_, KH9o_[-1][0])))
                    holds_ = holds_ + " holdon %.2f" % uh9o_
                    hco9_ = "swivel"
                    rz9_ = "holdon"
                if SWP9_ and phE9_ is not None and phE9_ > 1e-6 and rz9_ is None:
                    # (stage 3k: the hold agent's swivel chain, keyed by her hand's turn on his palm, played by her forearm's own turn
                    # (phE9_, the stand-in's angle): its pose at that angle in place of the entry turned whole; both hands' fingers its)
                    KS9_ = _ht_swivel_chain(SWP9_, TPm_.get("swivel_key_field"))
                    SX9_ = (TPm_.get("swivel_exit") or {}).get(bk9_)
                    if SX9_ and math.degrees(phE9_) >= SX9_.get("from_deg", 183.0):
                        # (stage 3r: the hold agent's exit (eb: her fingers open, her hand unwinds back round his fingers' side to her own),
                        # keyed by her turn from from_deg on, in place of the pivot chain)
                        KS9_ = _ht_swivel_chain(SX9_["file"], SX9_.get("key", TPm_.get("swivel_key_field")))
                        holds_ = holds_ + " exit"
                    # (swivel_cap_deg: the chain held at that angle beyond it (her forearm turns on to 225 as they part at S3.2))
                    RS9_, JS9_ = _ht_switch_pose(KS9_, min(math.degrees(phE9_), KS9_[-1][0], TPm_.get("swivel_cap_deg", 1e9)))
                    RE9_ = RS9_
                    JE9_ = JS9_
                    holds_ = holds_ + " swivel %.0f" % math.degrees(phE9_)
                    hco9_ = "swivel"
                elif TPm_.get("standin_ontop") and axE9_ is not None:
                    # (stage 3r stand-in, rigid, until the hold agent's pivot chains: her hand on top of his fingertips, her palm down on them
                    # and her fingers over them toward his side, turned about his fingers' line through his middle fingertip by her turn;
                    # rolled over from the palms entry within blend_deg of turn)
                    SO9_ = TPm_["standin_ontop"]
                    tip9s_ = Hc.inverted() @ B.tail(f"{ls}HandMiddle3")
                    TT9s_ = fl.__dict__.setdefault("_ht_tips", {}).get(k)
                    if SO9_.get("played_tips") and TT9s_ is not None and 0.0 < t - TT9s_[0] <= 0.05:
                        # (his fingertips as played the frame before: her palm over the highest of them along his fingers)
                        tip9s_ = TT9s_[1][1].copy()
                        tip9s_.y = max(v9_.y for v9_ in TT9s_[1])
                    tip9s_ = Vector((0.0, tip9s_.y, 0.0)) if SO9_.get("on_axis", True) else tip9s_
                    Mf9s_ = Bf.M(f"{fs}Hand")
                    yw9s_, nw9s_, _tw9s = Bf.palm(fs)
                    yh9s_ = (Mf9s_.to_3x3().inverted() @ yw9s_).normalized()
                    nh9s_ = (Mf9s_.to_3x3().inverted() @ nw9s_)
                    nh9s_ = (nh9s_ - yh9s_ * nh9s_.dot(yh9s_)).normalized()
                    Fh9s_ = Matrix((yh9s_, nh9s_, yh9s_.cross(nh9s_))).transposed()
                    yt9s_ = (-nL9_).normalized()
                    FD9s_ = None
                    if SO9_.get("dir") == "forearm" and TPm_.get("entry") == "forearm":
                        # (her fingers over his fingertips the way her forearm leans (the dance's own forearm this frame, across his fingers'
                        # line), so her wrist bends over his fingers without turning sideways; the turn about his fingers' line comes with her
                        # forearm's own; the last frame's where her forearm is near that line)
                        SD9s_ = fl.__dict__.setdefault("_ht_so_dir", {})
                        sd0_ = SD9s_.get(k)
                        if ok9e_:
                            FD9s_ = fp9e_.normalized()
                        elif sd0_ is not None and 0.0 < t - sd0_[0] <= 0.05:
                            FD9s_ = sd0_[1]
                        if FD9s_ is not None:
                            if sd0_ is not None and 0.0 < t - sd0_[0] <= 0.05 and SO9_.get("dir_dps"):
                                a9s_ = sd0_[1].angle(FD9s_, 0.0)
                                mx9s_ = math.radians(SO9_["dir_dps"]) * dt
                                if a9s_ > mx9s_:
                                    FD9s_ = sd0_[1].slerp(FD9s_, mx9s_ / a9s_) if hasattr(sd0_[1], "slerp") else FD9s_
                            SD9s_[k] = (t, FD9s_.copy())
                            yt9s_ = FD9s_
                    nt9s_ = Vector((0.0, -1.0, 0.0))
                    nt9s_ = (nt9s_ - yt9s_ * nt9s_.dot(yt9s_)).normalized()
                    Ft9s_ = Matrix((yt9s_, nt9s_, yt9s_.cross(nt9s_))).transposed()
                    Rr9s_ = Ft9s_ @ Fh9s_.transposed()
                    Pt9s_ = tip9s_ + Vector((0.0, SO9_.get("gap_m", 0.012), 0.0)) + nL9_ * SO9_.get("toward_her_m", 0.01)
                    if FD9s_ is not None:
                        Pt9s_ = tip9s_ + Vector((0.0, SO9_.get("gap_m", 0.012), 0.0)) - FD9s_ * SO9_.get("back_m", 0.02)
                    Ms9_ = Rr9s_.to_4x4()
                    Ms9_.translation = Pt9s_ - Rr9s_ @ pcF9_
                    if FD9s_ is None:
                        Ms9_ = Matrix.Translation(tip9s_) @ Quaternion(axE9_, phE9_).to_matrix().to_4x4() @ Matrix.Translation(-tip9s_) @ Ms9_
                    wb9s_ = DS.smoother(min(1.0, math.degrees(phE9_) / SO9_.get("blend_deg", 45.0)))
                    RE9_ = _ht_lerp_m(RE9_, Ms9_, wb9s_) if wb9s_ < 1.0 else Ms9_
                    holds_ = holds_ + " ontop %.2f" % wb9s_
                elif axE9_ is not None and phE9_ > 1e-6 and rz9_ is None:
                    c9_ = RE9_ @ pcF9_
                    if TPm_.get("entry_axis") == "fingers":
                        c9_ = Vector((0.0, c9_.y, 0.0))      # (stage 3r: the axis on his fingers' line)
                    RE9_ = Matrix.Translation(c9_) @ Quaternion(axE9_, phE9_).to_matrix().to_4x4() @ Matrix.Translation(-c9_) @ RE9_
                EI9_ = TPm_.get("entry_in")
                HC9_ = (TPm_.get("handoff_chains") or {}).get(bk9_) or ((TPm_.get("handoff_chains") or {}).get(f"{ln}/{fn}") if own9_ else None)
                if HC9_:
                    EI9_ = None     # (stage 3j: the hand-off chain lands on the entry itself; no blend from 3f's palms)
                if EI9_ and tc9_ is not None:
                    # (the hand-off as before, to 3f's palms; from there to the entry between these counts)
                    ewt9_ = DS.smoother((tc9_ - EI9_[0]) / (EI9_[1] - EI9_[0]))
                    RG9_ = _ht_lerp_m(RG9_, RE9_, ewt9_) if ewt9_ < 1.0 else RE9_.copy()
                    if TPm_.get("entry_lift_m") and 0.0 < ewt9_ < 1.0:
                        # (stage 3j: off his palm along its normal while it goes from 3f's palms to the entry, so the two hands' fingers
                        # don't pass through each other in the blend: chorus1 1513 to 1514)
                        RG9_ = RG9_.copy()
                        RG9_.translation = RG9_.translation + nL9_ * (TPm_["entry_lift_m"] * math.sin(math.pi * ewt9_))
                    J = {w9: dict([(k9, J[w9][k9].slerp(JE9_[w9][k9], ewt9_) if k9 in J[w9] else JE9_[w9][k9]) for k9 in JE9_[w9]]
                                  + [(k9, J[w9][k9]) for k9 in J[w9] if k9 not in JE9_[w9]]) for w9 in ("his", "hers")}
                    pew9_ = gp9_ * ewt9_
                    holds_ = holds_ + " in %.2f" % ewt9_
                else:
                    RG9_ = RE9_.copy()
                    gw9x_ = 1.0 if hon9x_ else gp9_
                    J = {w9: dict([(k9, J[w9][k9].slerp(JE9_[w9][k9], gw9x_) if k9 in J[w9] else JE9_[w9][k9]) for k9 in JE9_[w9]]
                                  + [(k9, J[w9][k9]) for k9 in J[w9] if k9 not in JE9_[w9]]) for w9 in ("his", "hers")}
                    pew9_ = gw9x_
                holds_ = holds_ + " entry %.0f" % math.degrees(phE9_)
                if ptr9_ is not None:
                    if not ptr9_["done"]:
                        ptr9_["r"] = max(ptr9_["rp"], min(ptr9_["rc"], ptr9_["rl"], ptr9_["rmax"]))     # (no turn known: the later counts)
                    # (r_cap: the last frame of the release keeps a little weight, so the table's path (and her arm solve) runs on into the
                    # re-form with no frame skipped: at no weight her elbow went to the dance's own for a frame and back, 10 to 15 cm)
                    # (smooth: the release eased in and out (smoothstep of the ramp), not a straight ramp that starts and stops at full
                    # rate: her wrist stepped 4 to 5.6 cm at its ends)
                    ptr9_["rw"] = DS.smoother(ptr9_["r"]) if TPm_["part_turn"].get("smooth") else ptr9_["r"]
                    LF9_ = TPm_["part_turn"].get("lift_first")
                    if LF9_:
                        # (stage 3q, decisions 181 (a): the release's first part lifts her hand straight off his palm along his palm's normal,
                        # at full table weight, to part_turn.lift_m; only then does the weight go, over the rest of the release: as it was the
                        # weight went from the start, and her hand, dragged back toward the dance's own, crossed his)
                        ptr9_["lift"] = min(1.0, ptr9_["r"] / LF9_)
                        ptr9_["rw"] = max(0.0, (ptr9_["r"] - LF9_) / max(1e-6, 1.0 - LF9_))
                        if TPm_["part_turn"].get("smooth"):
                            ptr9_["rw"] = DS.smoother(ptr9_["rw"])
                    tw *= 1.0 - min(ptr9_["rw"], TPm_["part_turn"].get("r_cap", 1.0))
                    sP9_ = fl.__dict__["_ht_pt_st"][k]
                    sP9_["r"] = ptr9_["r"]
                    if ptr9_["r"] >= 0.997 and sP9_["cd"] is None:
                        sP9_["cd"] = cu9_
                    holds_ = holds_ + " rel %.2f" % ptr9_["r"]
                if TPm_.get("part_lift_m") and TPm_.get("part") and tc9_ is not None and tc9_ > TPm_["part"][0]:
                    # (stage 3j: as they part, her hand comes off his palm along its normal before the dance's own hands take over, so
                    # the fingers don't pass through each other: verse1 1048)
                    pl9_ = DS.smoother((tc9_ - TPm_["part"][0]) / max(1e-6, TPm_["part"][1] - TPm_["part"][0]))
                    lm9_ = TPm_["part_lift_m"]
                    if ptr9_ is not None:
                        pl9_ = ptr9_.get("rw", ptr9_["r"])       # (stage 3o: off his palm as the table lets go, by her turn)
                        if ptr9_.get("lift") is not None:
                            pl9_ = DS.smoother(ptr9_["lift"])    # (stage 3q: the lift first, by the release's first part)
                            lm9_ = TPm_["part_turn"].get("lift_m", lm9_)
                    elif cd9_ is not None and (TPm_.get("part_turn") or {}).get("lift_first"):
                        lm9_ = TPm_["part_turn"].get("lift_m", lm9_)      # (stage 3q: after a release by her turn, the lift as it ended)
                    RG9_ = RG9_.copy()
                    ld9_ = Vector((0.0, 1.0, 0.0)) if (TPm_.get("part_turn") or {}).get("lift_dir") == "fingers" else nL9_     # (stage 3r: up off his fingertips)
                    if bk9_ in ((TPm_.get("part_turn") or {}).get("lift_off_keys") or []):
                        lm9_ = 0.0      # (stage 3r: the chain lifts her hand itself (dj, toward her shoulder from about 190): no lift on top)
                    LT2_ = (TPm_.get("part_turn") or {}).get("lift_two")
                    if LT2_:
                        # (stage 3r (b): up off his fingertips first (his fingers' line), then toward her (his palm's normal), each over half the lift)
                        l9t_ = pl9_
                        RG9_.translation = (RG9_.translation + Vector((0.0, 1.0, 0.0)) * (LT2_.get("up_m", 0.015) * DS.smoother(min(1.0, 2.0 * l9t_)))
                                            + nL9_ * (LT2_.get("her_m", 0.015) * DS.smoother(max(0.0, 2.0 * l9t_ - 1.0))))
                    else:
                        RG9_.translation = RG9_.translation + ld9_ * (lm9_ * pl9_)
            HCP9_ = ((TPm_.get("handoff_chains") or {}).get(bk9_) or ((TPm_.get("handoff_chains") or {}).get(f"{ln}/{fn}") if own9_ else None)) if pair == "main" else None
            if HCP9_ and tc9_ is not None and tc9_ < I9_[1] and not hon9x_:
                # (stage 3j, human interventions 59: the hold agent's hand-off chain over the hand-off's counts, u by the counts (0 at in[0],
                # 1 at in[1]; the chain lands on the palms entry at its last key's u and holds it); the low hold as the rig has it at the
                # start carried onto the chain's start and faded out by its end; both hands' fingers the chain's)
                KH9_ = _ht_handoff_chain(HCP9_, TPm_.get("handoff_respace", False), TPm_.get("handoff_apart_max_u", 0.25))
                uH9_ = max(0.0, min(1.0, (tc9_ - I9_[0]) / (I9_[1] - I9_[0])))
                RH9_, JH9_ = _ht_switch_pose(KH9_, min(uH9_, KH9_[-1][0]))
                PS9h_ = fl.__dict__.setdefault("_ht_hc_st", {})
                if k not in PS9h_ or uH9_ <= 0.0 or not (0.0 < t - PS9h_[k][0] <= 0.05):
                    PS9h_[k] = (t, Rel.copy() @ KH9_[0][1].inverted())  # (the rig's low hold against the chain's start, kept from the start)
                PS9h_[k] = (t, PS9h_[k][1])
                RC9_ = PS9h_[k][1] @ RH9_
                Rel = _ht_lerp_m(RC9_, RH9_, DS.smoother(min(1.0, uH9_ / max(TPm_.get("handoff_carry_u", KH9_[-1][0]), 1e-6))))
                if TPm_.get("handoff_look_u"):
                    # (stage 3j: her forearm leads: her arm's swing is chosen for where the chain will have her hand handoff_look_u ahead)
                    uL9_ = min(1.0, uH9_ + TPm_["handoff_look_u"])
                    RL9_, _jl9 = _ht_switch_pose(KH9_, min(uL9_, KH9_[-1][0]))
                    rlk9_ = _ht_lerp_m(PS9h_[k][1] @ RL9_, RL9_, DS.smoother(min(1.0, uL9_ / max(TPm_.get("handoff_carry_u", KH9_[-1][0]), 1e-6))))
                J = {w9: dict([(k9, JH9_[w9][k9]) for k9 in JH9_[w9]] + [(k9, J[w9][k9]) for k9 in J[w9] if k9 not in JH9_[w9]]) for w9 in ("his", "hers")}
                pew9_ = 1.0
                holds_ = holds_ + " handoff %.2f" % uH9_
                hco9_ = "handoff"
            elif hon9x_:
                Rel = RG9_.copy()     # (stage 3z: the hold-on chain over the hand-off, at full weight from its first count)
            elif TPm_.get("fingers_dps") and 0.0 < gp9_ < 1.0:
                # (the turn from the low hold's pose to the palms' the short way, and kept on the same side frame to frame)
                qa9_, qb9_ = Rel.to_quaternion(), RG9_.to_quaternion()
                if qa9_.dot(qb9_) < 0.0:
                    qb9_.negate()
                qm9_ = qa9_.slerp(qb9_, gp9_)
                Rm9_ = qm9_.to_matrix().to_4x4()
                Rm9_.translation = Rel.translation.lerp(RG9_.translation, gp9_)
                Rel = Rm9_
            else:
                Rel = _ht_lerp_m(Rel, RG9_, gp9_)
            PVS_ = (TPm_.get("pivot_chains") or {}).get(f"{ln}/{fn}")
            if PVS_ and pair == "main" and gp9_ > 0.0 and (pve9_ > 0.0 or pvp9_ > 0.0):
                # (stage 3h: the palms as the table has them (the hold agent's tuck_palms), from the end of the hand-off; then the pivot by the
                # hold agent's chain (m8/pivot: palms to tuck_turned) by the dance's pivot counts, both hands' fingers the chain's; the turned
                # pose held to the parting)
                PK9_ = _ht_pivot_chain(ln, fn, PVS_)
                if PVS_.get("by_forearm"):
                    # (stage 3h: the chain played by her forearm's own turn on his palm, not by the counts: by the counts her hand turned
                    # ahead of her forearm and her wrist bent to 137 degrees at S3.2's 1260, her palm in his fingers; here her fingers'
                    # line on his palm as her forearm sets it (yT9s_), its turn since the pivot began added up frame to frame, against the
                    # chain's own direction of turn)
                    def pl9(v):
                        return (v - nL9_ * v.dot(nL9_)).normalized()
                    ya9_, yb9_ = pl9(PK9_[0][1].to_3x3() @ Vector((0.0, 1.0, 0.0))), pl9(PK9_[1][1].to_3x3() @ Vector((0.0, 1.0, 0.0)))
                    sc9_ = 1.0 if ya9_.cross(yb9_).dot(nL9_) >= 0.0 else -1.0
                    yc9_ = pl9(yT9s_)
                    acc9_ = 0.0
                    if pvp9_ > 0.0 and ps_ is not None and ps_.get("pvy") is not None:
                        yp9_ = ps_["pvy"]
                        d9_ = math.atan2(yp9_.cross(yc9_).dot(nL9_), max(-1.0, min(1.0, yp9_.dot(yc9_))))
                        acc9_ = (ps_.get("pva") or 0.0) + d9_
                    pvf9_ = max(0.0, min(1.0, sc9_ * acc9_ / math.pi))
                    if ps_ is not None and ps_.get("pvf") is not None and pvp9_ > 0.0:
                        pvf9_ = max(pvf9_, ps_["pvf"]) if PVS_.get("monotone", True) else pvf9_
                    pv_st9_ = {"pvy": yc9_.copy(), "pva": acc9_, "pvf": pvf9_ if pvp9_ > 0.0 else 0.0}
                    fl.__dict__.setdefault("_ht_pv_st", {})[k] = pv_st9_
                    pvp9_ = pvf9_
                Rp9_, Jp9_ = _ht_switch_pose(PK9_, pvp9_)
                pcw9_ = pve9_ * gp9_
                Rel = _ht_lerp_m(Rel, Rp9_, pcw9_)
                J = Jp9_
                holds_ = holds_ + " pivot %.2f/%.2f" % (pve9_, pvp9_)
            if TPm_.get("handoff_lift_m") and 0.0 < gp9_ < 1.0 and not (HCP9_ and tc9_ is not None and tc9_ < I9_[1]) and not hon9x_:
                # (the hand-off: her hand comes off his a little as it turns over from the low hold to the palms, and lands palm to
                # palm: straight through, her fingers went between his)
                pB9_ = Rel @ pcF9_
                dB9_ = pB9_ - pcL9_
                lf9_ = math.sin(math.pi * gp9_)
                if TPm_.get("handoff_dorsal"):
                    # (off along the back of her own hand as it is in the blend, at full lift from a quarter of the way to three quarters)
                    dB9_ = -(Rel.to_3x3() @ nfg_)
                    lf9_ = DS.smoother(min(1.0, gp9_ / 0.25)) * DS.smoother(min(1.0, (1.0 - gp9_) / TPm_.get("handoff_land", 0.25)))
                if dB9_.length > 1e-4:
                    Rel = Rel.copy()
                    Rel.translation = Rel.translation + dB9_.normalized() * (TPm_["handoff_lift_m"] * lf9_)
        Wl = Hc.translation.copy()
        pre_ = (getattr(fl, "_ht_pre", {}) or {}).get(fn, {}).get(fs)
        Wf_own = pre_.translation.copy() if pre_ is not None else Bf.head(f"{fs}Hand")
        # (his hand: fingers toward her hand, the pair's yaw and pitch, the palm up_deg up from facing sideways, the thumb up)
        dv = Wf_own - Wl
        az0 = math.atan2(dv.y, dv.x)
        y0n, n0n, t0n, _R = B.neutral(ls)
        R0l = Matrix((y0n, n0n, t0n)).transposed()
        Sf = Bf.head(f"{fs}Arm")
        Lu = (Bf.tail(f"{fs}Arm") - Sf).length
        Lf_ = (Bf.tail(f"{fs}ForeArm") - Bf.head(f"{fs}ForeArm")).length
        Ef = Bf.head(f"{fs}ForeArm")
        y0f, n0f, t0f, Rf0 = Bf.neutral(fs)
        _, nfl_, tfl_ = Bf.hand_axes(fs)
        fa0 = (Bf.head(f"{fs}Hand") - Ef).normalized()

        def his_R(yaw, pitch):
            az = az0 + math.radians(yaw)
            el = math.radians(pitch)
            y = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
            h = Z.cross(y).normalized()
            if (h.cross(y) if ls == "Left" else y.cross(h)).z < 0.0:
                h = -h          # (the thumb up)
            upv = y.cross(h).normalized()
            if upv.z < 0.0:
                upv = -upv
            up9_ = up_deg + HT.get("up_extra_deg", 0.0) * s_      # (stage 3c trial: the hands' unit rolled about his fingers' line as they close)
            n = h * math.cos(math.radians(up9_)) + upv * math.sin(math.radians(up9_))
            Rw = _ht_frame(y, n, ls)
            Rl = Matrix((Vector((0.0, 1.0, 0.0)), nl_, tl_)).transposed()
            return Rw @ Rl.inverted()

        AN_ = HT.get("angle")
        pit0_ = -AN_["deg"] * s_ if AN_ else 0.0     # (stage 3c: the connection angled down as the partners close, level at stretch)
        if AN_ and AN_.get("pitch_free"):
            pit0_ = 0.0     # (the hands' unit pitched by the two wrists alone: with one fixed relative pose, his hand down is hers up)
        dz_ = -AN_.get("drop_m", 0.0) * s_ if AN_ else 0.0
        if AN_ and AN_.get("slope_fb"):
            # (stage 3c: the hands lowered until the forearms slope down into them by the angle, from the last frame's slope; level at
            # stretch)
            dz_ = -(ps_.get("drop", 0.0) if ps_ is not None else 0.0)
        Wl0_ = Wl.copy()
        El_ = B.head(f"{ls}ForeArm").copy()
        if AN_ and AN_.get("relative"):
            def slope0_(Bd, sd):
                v9 = Bd.head(f"{sd}Hand") - Bd.head(f"{sd}ForeArm")
                return math.degrees(math.asin(max(-1.0, min(1.0, v9.z / max(v9.length, 1e-9)))))
            sl0_ = slope0_(B, ls) if AN_.get("his_only") else 0.5 * (slope0_(B, ls) + slope0_(Bf, fs))
            sl0h_ = slope0_(Bf, fs)
        Sl_ = B.head(f"{ls}Arm").copy()
        Lul_ = (B.tail(f"{ls}Arm") - Sl_).length
        Lfl_ = (B.tail(f"{ls}ForeArm") - El_).length

        def cost(yaw, pitch, dl=None):
            R3 = his_R(yaw, pitch)
            H = R3.to_4x4()
            Wc = Wl0_ + Vector((0.0, 0.0, dz_)) + (dl if dl is not None else Vector())
            H.translation = Wc
            Ec_ = _ht_elbow(Sl_, El_, Wc, Lul_, Lfl_) if AN_ else El_
            fal_ = ps_.get("fa_l") if (AN_ and AN_.get("prev_forearm") and ps_ is not None) else None
            if fal_ is not None and ps_.get("w_l") is not None:
                # (last frame's forearm, its wrist end moved to this candidate's wrist, the elbow following half way)
                fal_ = (fal_ * Lfl_ + (Wc - ps_["w_l"]) * 0.5).normalized()
            if HT.get("twist"):
                f1, d1 = _ht_tf(fal_ if fal_ is not None else (Wc - Ec_), R3, nl_, tl_)
            else:
                f1, d1 = _ht_bend(R0l, R3.col[1].normalized())
            T = H @ Rel
            Wf = T.translation
            faf_ = ps_.get("fa_f") if (AN_ and AN_.get("prev_forearm") and ps_ is not None) else None
            if faf_ is not None and ps_.get("w_f") is not None:
                faf_ = (faf_ * Lf_ + (Wf - ps_["w_f"]) * 0.5).normalized()
            a = faf_ if faf_ is not None else (Wf - (_ht_elbow(Sf, Ef, Wf, Lu, Lf_) if AN_ else Ef)).normalized()
            if HT.get("twist"):
                f2, d2 = _ht_tf(a, T.to_3x3(), nfl_, tfl_)
            else:
                q = fa0.rotation_difference(a)
                R0f = q.to_matrix() @ Matrix((y0f, n0f, t0f)).transposed()
                f2, d2 = _ht_bend(R0f, T.to_3x3().col[1].normalized())
            c = 0.0
            for f_, d_ in ((f1, d1), (f2, d2)):
                c += (max(0.0, abs(f_) - 12.0) / 12.0) ** 2 + (max(0.0, abs(d_) - 8.0) / 8.0) ** 2 + (math.hypot(f_, d_) / 40.0) ** 2
                if HT.get("wrist_hard"):
                    # (past the rig's limits: flexion and extension 25, radial 10, ulnar 15, minus a margin)
                    mg_ = HT["wrist_hard"]
                    ex_ = max(0.0, f_ - (DB.WRIST["flex"] - mg_), -f_ - (DB.WRIST["ext"] - mg_)) + max(0.0, d_ - (DB.WRIST["rad"] - mg_), -d_ - (DB.WRIST["uln"] - mg_))
                    c += 40.0 * (ex_ / 2.0) ** 2
            c += 1.5 * (max(0.0, Wf.z - Wc.z - 0.033) / 0.01) ** 2
            c += (max(0.0, (Wf - Sf).length / (Lu + Lf_) - 0.985) / 0.004) ** 2
            c += (yaw / 30.0) ** 2 + ((pitch - pit0_) / (AN_.get("pitch_sd", 10.0) if AN_ else 10.0)) ** 2
            if dl is not None:
                c += (dl.length / HT.get("wrist_move_sd", 0.04)) ** 2
            if ps_ is not None:
                c += ((yaw - ps_["yaw"]) / 4.0) ** 2 + ((pitch - ps_["pitch"]) / 4.0) ** 2
            return c, (f1, d1, f2, d2)
        best = None
        YR, PR, STP = HT.get("yaw_deg", 30.0), HT.get("pitch_deg", 15.0), HT.get("step_deg", 3.0)
        for yi in range(-int(YR / STP), int(YR / STP) + 1):
            for pi in range(-int(PR / STP), int(PR / STP) + 1):
                c, a_ = cost(yi * STP, pi * STP)
                if best is None or c < best[0]:
                    best = (c, yi * STP, pi * STP, a_)
        yaw, pitch = best[1], best[2]
        if HT.get("refine"):
            # (stage 3b: the grid's best refined in 1.5 and 0.75 degree steps, then followed low-pass from the last frame: on the 3 degree
            # grid alone the yaw flipped between neighbours frame to frame and her elbow shook 4 cm a frame a frame)
            for st9_ in (1.5, 0.75):
                for dy9_ in (-st9_, 0.0, st9_):
                    for dp9_ in (-st9_, 0.0, st9_):
                        c9_, a9_ = cost(yaw + dy9_, pitch + dp9_)
                        if c9_ < best[0]:
                            best = (c9_, yaw + dy9_, pitch + dp9_, a9_)
                yaw, pitch = best[1], best[2]
            if ps_ is not None:
                al9_ = HT["refine"]
                yaw = ps_["yaw"] + al9_ * (yaw - ps_["yaw"])
                pitch = ps_["pitch"] + al9_ * (pitch - ps_["pitch"])
        if ps_ is not None:
            dy_ = HT.get("turn_dps", 90.0) * dt
            yaw = ps_["yaw"] + max(-dy_, min(dy_, yaw - ps_["yaw"]))
            pitch = ps_["pitch"] + max(-dy_, min(dy_, pitch - ps_["pitch"]))
        dlw_ = Vector()
        if HT.get("wrist_move"):
            # (stage 3c: where the hand's turn leaves a wrist past its limits, his wrist moved (and his elbow after it by the arm's
            # solve): a few centimetres each way, the turn refined about it, the least cost kept; eased from the last frame)
            def exc_(a4):
                return sum(max(0.0, f_ - DB.WRIST["flex"], -f_ - DB.WRIST["ext"]) + max(0.0, d_ - DB.WRIST["rad"], -d_ - DB.WRIST["uln"]) for f_, d_ in ((a4[0], a4[1]), (a4[2], a4[3])))
            c0_, a0_ = cost(yaw, pitch)
            bw_ = (c0_, Vector(), yaw, pitch)
            if exc_(a0_) > 0.0 or (ps_ is not None and ps_.get("dlw") is not None and ps_["dlw"].length > 1e-4):
                M9_ = HT["wrist_move"]
                for ax9_ in ((Vector((1, 0, 0)), Vector((-1, 0, 0)), Vector((0, 1, 0)), Vector((0, -1, 0)), Vector((0, 0, -1))) if AN_ else
                             (Vector((1, 0, 0)), Vector((-1, 0, 0)), Vector((0, 1, 0)), Vector((0, -1, 0)), Vector((0, 0, 1)), Vector((0, 0, -1)))):
                    for mg9_ in M9_:
                        for dy9_ in (-3.0, 0.0, 3.0):
                            for dp9_ in (-3.0, 0.0, 3.0):
                                c9_, a9_ = cost(yaw + dy9_, pitch + dp9_, ax9_ * mg9_)
                                if c9_ < bw_[0]:
                                    bw_ = (c9_, ax9_ * mg9_, yaw + dy9_, pitch + dp9_)
                if ps_ is not None and ps_.get("dlw") is not None:
                    cp9_, _a = cost(yaw, pitch, ps_["dlw"])
                    if cp9_ < bw_[0]:
                        bw_ = (cp9_, ps_["dlw"].copy(), yaw, pitch)
            dlw_, yaw, pitch = bw_[1], bw_[2], bw_[3]
            if ps_ is not None and ps_.get("dlw") is not None:
                al9_ = HT.get("wrist_move_alpha", 0.25)
                dlw_ = ps_["dlw"].lerp(dlw_, al9_)
                mv9_ = HT.get("wrist_move_mps", 0.3) * dt
                d9_ = dlw_ - ps_["dlw"]
                if d9_.length > mv9_:
                    dlw_ = ps_["dlw"] + d9_ * (mv9_ / d9_.length)
        # (his hand turned about his wrist, by the hold's weight; his arm brought to it, the elbow swung only past his wrist's limits)
        Rt = his_R(yaw, pitch)
        # (the hold forms where the hands come together: by how near her own hand already is to the table's place for it)
        pb9_ = (HT.get("pair_beats") or {}).get(f"{ln}/{fn}/{pair}")
        inb9_ = pb9_ is None or (pb9_[0] <= fl.grid.beat_at(t) <= pb9_[1])     # (stage 3m: a pair's own settings only between these beats)
        PX_ = ((HT.get("near_by_pair") or {}).get(f"{ln}/{fn}/{pair}") if inb9_ else None) or HT.get("near_m")     # (stage 3m: a pair's own nearness gate: S3.2's other
        # hands brushed at 1182, the frame before the table took them (its gate at 9 to 19 cm), his index on the back of her hand)
        if PX_:
            Hf_ = Rt.to_4x4()
            Hf_.translation = Wl
            if gp9_ > 0.0:
                Hf_ = _ht_lerp_m(Hf_, Hc, cw9_)     # (item G: his hand the dance's own)
            gap_ = ((Hf_ @ Rel).translation - Wf_own).length
            px_ = 1.0 - DS.smoother((gap_ - PX_[0]) / (PX_[1] - PX_[0]))
            if ps_ is not None:
                dp_ = HT.get("near_rate", 4.0) * dt
                px_ = ps_.get("px", px_) + max(-dp_, min(dp_, px_ - ps_.get("px", px_)))
            if HT.get("near_hold") and ps_ is not None and (ps_.get("formed") or (EG9_ is not None and ps_.get("w_set", 0.0) >= 0.9)) and (wc >= 0.98 or EG9_ is not None):
                # (stage 3b: once formed, the hold doesn't let go because the compression takes her own hand 10 to 12 cm from the table's
                # place: the gate is for the forming only)
                px_ = 1.0
            if (TPm_ or {}).get("hold_through") and EG9_ is not None and tc9_ is not None and pair == "main" and tc9_ < (TPm_.get("part") or [99.0])[0] and ptr9_ is None and cd9_ is None:
                # (stage 3s, human interventions 65: through a tuck the hands don't part (but at a free spin's release): the nearness gate
                # doesn't let go before the hand-back; it let go at 48 as she backed away (lead3/follow3 1059 to 1071))
                px_ = 1.0
            tw *= px_
        else:
            px_, gap_ = 1.0, 0.0
        _D9 = os.environ.get("RET_DBG")
        if _D9 and k[0] == _D9.split(":")[0] and k[2] == _D9.split(":")[1] and k[1] == "Left" and int(_D9.split(":")[2]) <= fr_ <= int(_D9.split(":")[3]):
            _sp9 = _SWIVEL_PREV.get((id(fl), "ht", k[2], k[3])); _tp9 = _TWIST_PREV.get(((id(fl), "ht", k[2], k[3]), "tw"))
            print("RETDBG", fr_, k[3], "%s" % 'skipC', "tw %.4f" % tw, "tc", tc9_ is not None and round(tc9_, 3), "sw", _sp9 and round(math.degrees(_sp9[1]), 1), "tw_deg", _tp9 and round(_tp9[1], 1), flush=True)
        if tw <= 1e-3 and (ru9_ or XTf9_) and EG9_ is not None:
            tw = (RHq9_ or {}).get("floor", 0.006)       # (stage 3q: past the nearness gate too: 48's 1066 was cut here, the gate at 0)
        if tw <= 1e-3:
            # (nothing moved at no weight: the state carried, so the next frame eases from here)
            # (her hand's offset as it is now, from the dance's own: what the old seat left; zero here pulled her hand back 9 cm in the
            # next frame's first step)
            st[k] = {"t": t, "s": s_, "mi": mi_, "yaw": yaw, "pitch": pitch, "off": Bf.head(f"{fs}Hand") - Wf_own, "px": px_,
                     "qoff": (Bf.M(f"{fs}Hand").to_quaternion() @ pre_.to_quaternion().inverted()) if pre_ is not None else None}
            continue
        FM_ = HT.get("form")
        if FM_ and rfI9_ and (TPm_ or {}).get("reform_form"):
            # (stage 3l: the tuck's re-form forms by its own settings where given (a nested dict merged into the form's): her hand
            # comes down from the tuck, not across from the dance's own grip, and the hover before the settle is cut)
            FM_ = dict(FM_)
            for kf9_, vf9_ in TPm_["reform_form"].items():
                FM_[kf9_] = {**FM_[kf9_], **vf9_} if (isinstance(vf9_, dict) and isinstance(FM_.get(kf9_), dict)) else vf9_
        if FM_:
            # (stage 3b: his hand offered first, at the M pose by his_full of the hold's weight; her hand then comes over it from above and
            # out of his palm, her fingers open, from her_from to her_full; the last part settles her fingers onto his middle and ring)
            w_his = DS.smoother(min(1.0, tw / FM_["his_full"]))
            w_her = DS.smoother(max(0.0, min(1.0, (tw - FM_["her_from"]) / (FM_["her_full"] - FM_["her_from"]))))
            tw_r = tw
            if FM_.get("release_lead_s"):
                # (stage 3d: letting go is the forming reversed, her fingers opening first, then her hand lifting off his, and both by
                # the link's weight release_lead_s ahead: in verse3 the dance drew the hands apart at up to 0.9 m/s while her fingers
                # were still round his, her hand lagged 3.9 cm and went through his fingers)
                wn0_ = DS.smoother(fl._pose_w(L.w, t))
                wa_ = DS.smoother(fl._pose_w(L.w, t + FM_["release_lead_s"]))
                if wa_ < wn0_ - 1e-6:
                    tw_r = tw * wa_ / max(wn0_, 1e-6)
            w_set = DS.smoother(max(0.0, min(1.0, (tw_r - FM_["settle_from"]) / (1.0 - FM_["settle_from"]))))
            if FM_.get("her_rate") and ps_ is not None and ps_.get("w_her") is not None and w_her > ps_["w_her"]:
                # (stage 3c: her approach no faster than her_rate a second: the second hand joining in a push ran it 0 to 1 in six frames,
                # her hand fell 10 cm behind and settled late, through the sandwich)
                w_her = min(w_her, ps_["w_her"] + FM_["her_rate"] * dt)
            arr_ = 1.0
            if FM_.get("arrive_m") and ps_ is not None:
                A9_ = FM_["arrive_m"]
                lg9_ = ps_.get("lag", 0.0)
                if FM_.get("arrive_lateral") and ps_.get("lagl") is not None:
                    # (stage 3h: she has arrived when she is over his hand, whatever her height: the settle starts as she arrives, not after
                    # the keep-off or the lift has run out; she was 1 to 3 cm behind across, and the settle waited 7 to 14 frames)
                    lg9_ = ps_["lagl"]
                arr_ = 1.0 - DS.smoother((lg9_ - A9_[0]) / (A9_[1] - A9_[0]))
                if FM_.get("arrive_over") and ps_.get("w_her") is not None:
                    # (stage 3h: and only once she has come over: her lag measures her against her way over, not against the hold)
                    AO9_ = FM_["arrive_over"]
                    arr_ = min(arr_, DS.smoother((ps_["w_her"] - AO9_[0]) / max(AO9_[1] - AO9_[0], 1e-6)))
                # (her lag only holds the settling back, never undoes it, and the settling goes no faster than settle_rate a second: undone
                # by the lag, the lift moved her target 4 cm, her lag grew, and the two fed each other every other frame)
                pw_ = ps_.get("w_set", 0.0)
                w_set = min(w_set, max(pw_, arr_))
                if w_set > pw_:
                    w_set = min(w_set, pw_ + FM_.get("settle_rate", 3.0) * dt)
                elif FM_.get("unsettle_rate") and w_set < pw_:
                    # (stage 3d: the opening and the lift no faster than unsettle_rate a second)
                    w_set = max(w_set, pw_ - FM_["unsettle_rate"] * dt)
        else:
            w_his = w_her = w_set = tw
        NSb9_ = (HT.get("tuck_palms") or {}).get("next_settle_by_key") if pair == "main" else None
        if NSb9_ and EG9_ is None:
            # (stage 3s: after a tuck whose exit hooks her hand into the next hold, that hold forms and settles no earlier than these counts
            # of the tuck (her hand's coming over and settling capped, his hand not): on QH6c the I and M settled by 8.7 (1351, 1829), before
            # the rebuilt exits' hook ends; as QH4, about 1356 and 1834)
            eg0n_ = (fl.__dict__.get("_ht_eg_last") or {}).get(k)
            ns9_ = NSb9_.get(f"{ln}/{fn}@{int(round(eg0n_[1]))}") if eg0n_ is not None else None
            if ns9_:
                En9_ = next((E for E in (getattr(fl, "_tup_ev", None) or []) if E["lead"] == ln and E["follow"] == fn and E["b0"] == eg0n_[1]), None)
                if En9_ is not None:
                    cn9_ = fl.grid.beat_at(t - En9_["off"]) - En9_["b0"] + 1.0
                    if cn9_ <= ns9_[1] + 1e-6:
                        cp9n_ = DS.smoother((cn9_ - ns9_[0]) / max(1e-6, ns9_[1] - ns9_[0]))
                        w_her, w_set = min(w_her, cp9n_), min(w_set, cp9n_)
                        holds_ = holds_ + " nset %.2f" % cp9n_
        clr9_, gcl9_, frm9_, out9_ = 1.0, 1.0, bool(ps_ is not None and ps_.get("formed")), False
        if FM_ and FM_.get("clear"):
            # (stage 3g: forming, her hand comes off his first (off her own place along the back of her hand and up, clear_m), his hand
            # turns to the hold only as she clears, and she comes over only then: as the dance had it, his hand turned to the hold in
            # two or three frames while hers was still where the dance's own grip had put it, and his fingers went 10 to 18 mm into her palm)
            CL9_ = FM_["clear"]
            c09_ = ps_.get("clr", 0.0) if ps_ is not None else (1.0 if tw > 0.95 else 0.0)
            if frm9_:
                c09_ = 1.0
            clr9_ = min(1.0, c09_ + CL9_.get("rate", 5.0) * dt) if tw > CL9_.get("from", 0.02) else c09_
            if CL9_.get("out_rate") and not frm9_ and ps_ is not None and ps_.get("tw9") is not None and tw < ps_["tw9"] - 1e-4 and tw < CL9_.get("out_below", 0.6):
                # (stage 3g: a hold that eases out before it settles un-clears as it goes: her hand back down from its lift and his back
                # from the hold together; as it was, her hand stayed lifted to the table's last frame and the ease-out kinked her arm)
                clr9_ = max(0.0, c09_ - CL9_["out_rate"] * dt)
                out9_ = True
            gcl9_ = DS.smoother(clr9_)
            if not frm9_:
                w_his = min(w_his, gcl9_)
                w_her = min(w_her, gcl9_ * CL9_.get("her_lead", 1.0))
        if f"{ln}/{fn}/{pair}" in (HT.get("keep_apart") or []) and inb9_:
            # (stage 3m: a hold the table doesn't form, kept apart: her own hand lifted clear by the forming's clearing, never brought
            # over his, his hand left as the dance has it: S3.2's other hands (his right, her left) brushed at 1182, his index on the
            # back of her hand, the frame before the table took them, and the table never settled them after)
            w_his, w_her, w_set = 0.0, 0.0, 0.0
        rel9_ = bool(ps_.get("rel", False)) if ps_ is not None else False
        if ps_ is not None and ps_.get("w_set") is not None:
            if w_set < ps_["w_set"] - 1e-6:
                rel9_ = True
            elif w_set > ps_["w_set"] + 1e-6:
                rel9_ = False
        wo9_ = w_his * (1.0 - cw9_)          # (stage 3e: his hand's own place and turn, the tuck's, while carrying)
        q_ = Hc.to_quaternion().slerp(Rt.to_quaternion(), wo9_)
        Hn = q_.to_matrix().to_4x4()
        Wn_ = Wl + (Vector((0.0, 0.0, dz_)) + dlw_) * wo9_
        Hn.translation = Wn_
        if hrx9_ is not None:
            # (stage 3z, his_rot "exact": his hand where the hold agent's rows put it (turn and wrist, in his chest's frame), by the rows' weight,
            # over the table's carry blend (which still had 20 per cent of the table's turn at count 2.4) and follow_her's reach: the rows are
            # his solved hand)
            Hn = _ht_lerp_m(Hn, hrx9_[0], hrx9_[1])
            Wn_ = Hn.translation.copy()
            holds_ = holds_ + " hrx %.2f" % hrx9_[1]
        XT9_ = (TPm_ or {}).get("exit_turn") if (TPm_ and pair == "main") else None
        if XT9_:
            # (stage 3s: the tuck's exit: from counts[0] (the hand-back's start) to counts[1] (the tuck's end) his hand turns and moves
            # straight from its last played place in the tuck (kept in his chest's frame) to the next hold's place at full weight (the
            # table's turn for the pair, his wrist where the dance has it), eased in and out; as it was, the hand-back sent his hand back
            # to his own dance's turn (133 to 136 degrees in six frames) and the next hold took it at full weight in one frame (32 degrees
            # at 1337, 21 at 1816): a path of 194 to 201 degrees for a net turn of 109 to 125. Then his hand's world turn no faster than
            # cap_dps from counts[0] to after_s past the tuck's end)
            EXS9_ = fl.__dict__.setdefault("_ht_exit", {})
            x09_, x19_ = XT9_.get("counts", [6.9, 7.5])
            Ch9x_ = B.M("Spine2")
            if XTf9_ and tc9_ is not None:
                ex_ = EXS9_.get(k)
                if ex_ is None or ex_.get("b0") != EG9_["b0"]:
                    ex_ = {"b0": EG9_["b0"], "rel": Ch9x_.inverted() @ Hc}
                    EXS9_[k] = ex_
                u9x_ = DS.smoother((tc9_ - x09_) / max(1e-6, x19_ - x09_))
                Tg9x_ = Rt.to_quaternion().to_matrix().to_4x4()
                Tg9x_.translation = Wl + Vector((0.0, 0.0, dz_)) + dlw_
                if XT9_.get("table_keys") is not None and bk9_ not in XT9_["table_keys"]:
                    # (stage 3s: where no low hold re-forms after the tuck (a whip, an underarm pass, the dance's own tuck, a rotation next),
                    # his hand turns to his own dance's hand as it is this frame (the tuck's raise easing out), not to the table's hold: to the
                    # table's it went there and back, the detour the exit turn removed)
                    Tg9x_ = Hc.copy()
                    holds_ = holds_ + " xown"
                Hn = _ht_lerp_m(Ch9x_ @ ex_["rel"], Tg9x_, u9x_)
                Wn_ = Hn.translation.copy()
                ex_["t_end"] = t
                holds_ = holds_ + " exit %.2f" % u9x_
            ex_ = EXS9_.get(k)
            if XT9_.get("cap_dps") and (XTf9_ or (ex_ is not None and ex_.get("t_end") is not None and 0.0 < t - ex_["t_end"] <= XT9_.get("after_s", 0.5))):
                pq9x_ = EXS9_.get(("q", k))
                if pq9x_ is not None and 0.0 < t - pq9x_[0] <= 0.05:
                    qn9x_ = Hn.to_quaternion()
                    a9x_ = pq9x_[1].rotation_difference(qn9x_).angle
                    m9x_ = math.radians(XT9_["cap_dps"]) * dt
                    if a9x_ > m9x_:
                        Hn = pq9x_[1].slerp(qn9x_, m9x_ / a9x_).to_matrix().to_4x4()
                        Hn.translation = Wn_
                        holds_ = holds_ + " xcap"
        kl_ = _keep_arms(ld)[ls]
        JC9_ = (HT.get("his_joint_cost") or {})
        # (stage 3w: his elbow's swing rate per pair (his_joint_cost "swivel_dps"), so the joint cost's swivel is reached in time: at 120 deg/s
        # his elbow lagged the 6-11 degrees that clear his pronation at 1289-1295 (60, D26's hand turn))
        swd9h_ = JC9_.get("swivel_dps") if (JC9_ and (not JC9_.get("pairs") or f"{ln}/{fn}" in JC9_["pairs"])) else None
        # (stage 3z: his elbow toward the hold agent's rows, as her elbow_path does hers: arm_solve.elbow_path_lead[couple@beat], a list of
        # {file, key_path, field, frame_of, frames, ramp_in, dps, acc_dps2, weight}; each row's point (field) in his frame_of bone's frame
        # (Spine2: his chest as posed this frame; "hand": his hand's target this frame), read at this frame (t * fps, linear between the rows'
        # whole frames); the arm solve's swivel goes to the circle's point nearest it, by the row's weight and the ramp-in)
        kL9e_ = (id(fl), "ht", ln, ls)
        _ELBOW_TGT.pop(kL9e_, None)
        if kL9e_ in _EPL_ACC:
            _SWIVEL_ACC.pop(kL9e_, None); _EPL_ACC.discard(kL9e_)
        ASl9_ = (TPm_ or {}).get("arm_solve") if (TPm_ and EG9_ is not None and pair == "main") else None
        EPl9_ = ((ASl9_ or {}).get("elbow_path_lead") or {}).get(bk9_) if ASl9_ else None
        ff9l_ = t * fl.fps
        if isinstance(EPl9_, list):
            EPl9_ = next((e_ for e_ in EPl9_ if e_.get("frames") and e_["frames"][0] <= ff9l_ <= e_["frames"][1] + 1e-6), None)
        if EPl9_:
            ck9l_ = ("lead", EPl9_["file"], tuple(EPl9_.get("key_path") or ()), EPl9_.get("field", "elbow_in_spine2_m"))
            RL9l_ = _ELBOW_PATHS.get(ck9l_)
            if RL9l_ is None:
                jl9_ = json.load(open(EPl9_["file"]))
                for kp_ in (EPl9_.get("key_path") or []):
                    jl9_ = jl9_[kp_]
                rl9_ = jl9_ if isinstance(jl9_, list) else (jl9_.get("rows") or [])
                RL9l_ = {int(r_["frame"]): (Vector(r_[ck9l_[3]]), float(r_.get("weight", 1.0))) for r_ in rl9_ if r_.get(ck9l_[3]) is not None}
                _ELBOW_PATHS[ck9l_] = RL9l_
            f0l_ = int(math.floor(ff9l_ + 1e-6)); f1l_ = f0l_ + 1; al_ = ff9l_ - f0l_
            if f0l_ in RL9l_ and f1l_ in RL9l_ and al_ > 1e-6:
                vl9_ = RL9l_[f0l_][0].lerp(RL9l_[f1l_][0], al_); wl9_ = RL9l_[f0l_][1] + al_ * (RL9l_[f1l_][1] - RL9l_[f0l_][1])
            else:
                rr9l_ = RL9l_.get(int(round(ff9l_)))
                vl9_, wl9_ = (rr9l_[0], rr9l_[1]) if rr9l_ is not None else (None, 0.0)
            if vl9_ is not None:
                fo9l_ = EPl9_.get("frame_of", "Spine2")
                Pl9_ = (Hn @ vl9_) if fo9l_ == "hand" else (B.M(fo9l_) @ vl9_)
                ri9l_ = 1.0
                if EPl9_.get("ramp_in"):
                    ri9l_ = DS.smoother(min(1.0, (ff9l_ - min(RL9l_) + 1.0) / float(EPl9_["ramp_in"])))
                _ELBOW_TGT[kL9e_] = (t, Pl9_, ri9l_ * wl9_ * EPl9_.get("weight", 1.0))
                if EPl9_.get("dps"):
                    swd9h_ = EPl9_["dps"]
                if EPl9_.get("acc_dps2"):
                    _SWIVEL_ACC[kL9e_] = EPl9_["acc_dps2"]; _EPL_ACC.add(kL9e_)
                holds_ = holds_ + " epl %.2f" % (ri9l_ * wl9_)
        _arm_back(B, ls, (Hn, Wn_, kl_[2], kl_[3], kl_[4], (0.0, 0.0, 0.0)), "limit", 0.0, ((id(fl), "ht", ln, ls), t, swd9h_ or HT.get("swivel_dps", 120.0)),
                  twist_search=((HT.get("chains") or {}).get("_twist") if (HT.get("chains") or {}).get(f"{ln}/{fn}/{pair}") else None),
                  joints_who=(("him", JC9_) if (JC9_ and (not JC9_.get("pairs") or f"{ln}/{fn}" in JC9_["pairs"])) else None))
        if JC9_ and _JOINT_LAST[0] is not None and (not JC9_.get("pairs") or f"{ln}/{fn}" in JC9_["pairs"]):
            holds_ = holds_ + " hjc%d" % _JOINT_LAST[0][0]
        if HT.get("twist"):
            _ht_twist(B, ls, HT["twist"] * w_his * (1.0 - cw9_))
        Hn = B.M(f"{ls}Hand").copy()
        if XT9_:
            fl.__dict__.setdefault("_ht_exit", {})[("q", k)] = (t, Hn.to_quaternion())     # (stage 3s: his hand's played turn, for the exit's cap)
        # (his fingers and thumb, and hers, as the table has them, by the weight, no faster than finger_dps)
        fp_ = fl.__dict__.setdefault("_ht_fing", {})
        mx_ = math.radians(HT.get("finger_dps", 300.0)) * dt

        def fingers(d_, nm_, who, wf_, open_=None):
            Bd = d_.body
            for b, qt in J[who].items():
                bb = DB.bn(b)
                if bb not in Bd.basis:
                    continue
                m0 = Bd.basis[bb]
                qc = m0.to_quaternion()
                if open_ is not None:
                    # (her fingers open as she comes over his hand, curling to the table's as they settle)
                    qt = Quaternion().slerp(qt, open_)
                qn = qc.slerp(qt, wf_)
                pv = fp_.get((nm_, bb))
                mxw_ = math.radians(HT["finger_dps_her"]) * dt if (who == "hers" and HT.get("finger_dps_her")) else mx_
                if hco9_ and (TPm_ or {}).get(f"{hco9_}_finger_mul"):
                    # (stage 3l: both hands' fingers keep up with the hold agent's chain: at 300 and 150 degrees a second they fell up to
                    # 6 frames behind in S3.2's hand-off z2, his middle finger 17 mm into her palm at 1222 and her thumb 13 mm into his at 1226)
                    mxw_ *= TPm_[f"{hco9_}_finger_mul"]
                if chon9_ and (HT.get("chains") or {}).get("_finger_mul"):
                    mxw_ *= HT["chains"]["_finger_mul"]     # (stage 3h: both hands' fingers keep up with the chain)
                cfe9_ = (TPm_ or {}).get("chain_fingers_exact")
                if hco9_ and (cfe9_ is True or (isinstance(cfe9_, (list, tuple)) and (hco9_ in cfe9_ or f"{bk9_}:{hco9_}" in cfe9_))):     # (True; or chain kinds, "handoff", "swivel"; or one tuck's chain, "lead/follow@beat:handoff")
                    # (stage 3p: while one of the hold agent's chains plays, its own finger joints exactly, both hands, no cap: its
                    # poses are the checked ones; capped at finger_dps (300 a second, his) and finger_dps_her (150, hers), 48's landing
                    # held his fingers 43 to 44 mm back of the chain's at 987 and her fingers came down between them)
                    mxw_ = 1e9
                if pv is not None and 0.0 < t - pv[0] <= 0.05:
                    ang = pv[1].rotation_difference(qn).angle
                    if ang > mxw_:
                        qn = pv[1].slerp(qn, mxw_ / ang)
                m = qn.to_matrix().to_4x4()
                m.translation = m0.translation
                Bd.basis[bb] = m
                Bd._dirty(bb)
                fp_[(nm_, bb)] = (t, qn.copy())
        fingers(ld, ln, "his", w_his * min(1.0, 1.0 - gp9_ + max(pcw9_, pew9_)))
        if (TPm_ or {}).get("standin_ontop") and pair == "main":
            # (stage 3r stand-in: his fingertips as played this frame (index, middle, ring), in his hand bone's frame, for the next frame's
            # placement of her palm over them: the dance's own fingers, curled, put her palm between his played ones)
            for b9t_ in (f"{ls}HandIndex3", f"{ls}HandMiddle3", f"{ls}HandRing3"):
                B._dirty(b9t_)
            Hi9t_ = B.M(f"{ls}Hand").inverted()
            fl.__dict__.setdefault("_ht_tips", {})[k] = (t, [Hi9t_ @ B.tail(f"{ls}Hand{f9t_}3") for f9t_ in ("Index", "Middle", "Ring")])
        # (her hand: in his by the table; from where the dance had it, by the weight; its offset no faster than her_rate_mps)
        Tg = Hn @ Rel
        if FM_:
            nH_ = (Hn.to_3x3() @ nl_).normalized()
            if FM_.get("lift_mix"):
                # (stage 3b: off his hand along the back of her own hand, toward her thumb side (away from his index), and up)
                _, nfl9_, tfl9_ = Bf.hand_axes(fs)
                R9_ = Tg.to_3x3()
                mx9_ = FM_["lift_mix"]
                if gp9_ > 0.0 and TPm_ and TPm_.get("lift_mix"):
                    # (item G: off his palm along her palm's back, as they part)
                    mx9_ = [mx9_[i9] + (TPm_["lift_mix"][i9] - mx9_[i9]) * gp9_ for i9 in range(3)]
                sp9_ = FM_.get("settle_split")
                if sp9_ and FM_.get("release_split") and rel9_:
                    # (stage 3e: letting go, the lift starts while her fingers open (her palm came 3.7 mm onto his index tip as they
                    # opened in place)
                    sp9_ = FM_["release_split"]
                lift_ = (-(R9_ @ nfl9_).normalized() * mx9_[0] + (R9_ @ tfl9_).normalized() * mx9_[1] + Z * mx9_[2]).normalized() * (FM_["lift_m"] * (1.0 - (DS.smoother(min(1.0, w_set / sp9_)) if sp9_ else w_set)))
            elif FM_.get("lift_dir") == "dorsal":
                # (stage 3b: off his hand along the back of her own hand, a little up)
                _, nfl9_, _t9 = Bf.hand_axes(fs)
                dor_ = -(Tg.to_3x3() @ nfl9_).normalized()
                lift_ = (dor_ * (1.0 - FM_.get("up", 0.3)) + Z * FM_.get("up", 0.3)).normalized() * (FM_["lift_m"] * (1.0 - (DS.smoother(min(1.0, w_set / FM_["settle_split"])) if FM_.get("settle_split") else w_set)))
            else:
                lift_ = (Z + nH_ * FM_.get("out", 0.5)).normalized() * (FM_["lift_m"] * (1.0 - (DS.smoother(min(1.0, w_set / FM_["settle_split"])) if FM_.get("settle_split") else w_set)))
            Tg = Tg.copy()
            Tg.translation = Tg.translation + lift_
        Hf = Bf.M(f"{fs}Hand").copy()
        RN9_ = (TPm_ or {}).get("release_neutral") if (TPm_ and pair == "main") else None
        RNp9_ = None
        rlt9_ = None        # (stage 3s: the release chain's forearm twist for this frame in the rig's convention, where it carries one)
        if RN9_ and ((ptr9_ is not None and ptr9_.get("r", 0.0) > 0.0) or (cd9_ is not None and w_her < RN9_.get("until_w_her", 0.99))):
            # (stage 3q: while the table lets go (and until the re-form holds her again) her hand turns toward wrist-neutral on her forearm as
            # played the frame before, not toward the dance's own hand: handed back to the dance's own turn her wrist went 24 to 69 degrees past
            # the palms' limits (S3.2's 1292 to 1296, 1771 to 1775), ulnar to -80 and -88)
            FP9n_ = fl.__dict__.setdefault("_ht_fa_played", {}).get(k)
            Rf9n_ = FP9n_[1] if (FP9n_ is not None and 0.0 < t - FP9n_[0] <= 0.05) else Bf.M(f"{fs}ForeArm").to_3x3().normalized()
            if RN9_.get("during_release") == "own_forearm" and ptr9_ is not None and ptr9_.get("r", 0.0) > 0.0:
                # (stage 3s: and while the table lets go by her turn, too: on the played forearm the neutral chased her arm solve's own turn
                # and her hand flipped, her wrist to 204 past the palms' limits through lead0/follow0's release at 48, 1056 to 1069)
                Rf9n_ = Bf.M(f"{fs}ForeArm").to_3x3().normalized()
            if RN9_.get("after_release") == "own_forearm" and cd9_ is not None:
                # (stage 3r: once the table has let go, neutral on her own dance's forearm this frame, not the last frame's played one: her
                # arm's return swings her elbow 16 degrees a frame and her forearm's turn flips, and neutral on the played forearm chased it,
                # her wrist up to 230 degrees past the palms' limits at S3.2's 1273 to 1288)
                Rf9n_ = Bf.M(f"{fs}ForeArm").to_3x3().normalized()
            rl9n_, _, _ = Bf.hand_axes(fs)
            RC9n_ = RN9_.get("chain")
            if RC9n_:
                # (stage 3s: the hold agent's release chain: her wrist (flexion, deviation as wrist_angles reads them) by her forearm's unwinding
                # (its played turn from the parting's back to 0), on her played forearm, in place of wrist-neutral)
                Rf9n_ = FP9n_[1] if (FP9n_ is not None and 0.0 < t - FP9n_[0] <= 0.05) else Bf.M(f"{fs}ForeArm").to_3x3().normalized()
                KC9n_ = fl.__dict__.setdefault("_ht_relchain", {})
                if RC9n_["file"] not in KC9n_:
                    KC9n_[RC9n_["file"]] = json.load(open(RC9n_["file"]))[RC9n_["key"]]
                CH9n_ = KC9n_[RC9n_["file"]]
                tp9n_ = _TWIST_PREV.get(((id(fl), "ht", fn, fs), "tw"))
                tw9n_ = tp9n_[1] if (tp9n_ is not None and 0.0 < t - tp9n_[0] <= 0.05) else CH9n_["from_reading"]["forearm_twist_deg"]
                t09n_ = CH9n_["from_reading"]["forearm_twist_deg"]
                un9n_ = max(0.0, min(1.0, 1.0 - tw9n_ / t09n_)) if abs(t09n_) > 1e-6 else 1.0
                if RC9n_.get("mode") == "by_frame":
                    # (stage 3s: keyed by frame: its forearm twist is in the hold agent's convention, not the rig's, so by the unwinding it read
                    # fully unwound from the first frame (QH7y's 1056))
                    BF9n_ = CH9n_[RC9n_.get("list", "by_frame")]
                    rf9n_ = min(BF9n_, key=lambda r_: abs(r_["frame"] - fr_)) if (BF9n_[0]["frame"] <= fr_ <= BF9n_[-1]["frame"]) else (BF9n_[0] if fr_ < BF9n_[0]["frame"] else {"wrist_flex_deg": 0.0, "wrist_dev_deg": 0.0})
                    fx9n_, dv9n_ = rf9n_["wrist_flex_deg"], rf9n_["wrist_dev_deg"]
                    if rf9n_.get(RC9n_.get("twist_field", "forearm_twist_rig_deg")) is not None and BF9n_[0]["frame"] <= fr_ <= BF9n_[-1]["frame"]:
                        rlt9_ = float(rf9n_[RC9n_.get("twist_field", "forearm_twist_rig_deg")])
                    un9n_ = (fr_ - BF9n_[0]["frame"]) / max(1.0, BF9n_[-1]["frame"] - BF9n_[0]["frame"])
                else:
                    KU9n_ = CH9n_["by_forearm_unwinding"]
                    j9n_ = next((i_ for i_ in range(1, len(KU9n_)) if KU9n_[i_]["unwound"] >= un9n_), len(KU9n_) - 1)
                    a9n_ = max(0.0, min(1.0, (un9n_ - KU9n_[j9n_ - 1]["unwound"]) / max(1e-6, KU9n_[j9n_]["unwound"] - KU9n_[j9n_ - 1]["unwound"])))
                    fx9n_ = KU9n_[j9n_ - 1]["wrist_flex_deg"] + a9n_ * (KU9n_[j9n_]["wrist_flex_deg"] - KU9n_[j9n_ - 1]["wrist_flex_deg"])
                    dv9n_ = KU9n_[j9n_ - 1]["wrist_dev_deg"] + a9n_ * (KU9n_[j9n_]["wrist_dev_deg"] - KU9n_[j9n_ - 1]["wrist_dev_deg"])
                R09n_ = Rf9n_ @ rl9n_
                _, nl9n_, tl9n_ = Bf.hand_axes(fs)
                y09n_ = R09n_.col[1].normalized(); n09n_ = (R09n_ @ nl9n_).normalized(); t09v_ = (R09n_ @ tl9n_).normalized()
                yw9n_ = (y09n_ + n09n_ * math.tan(math.radians(fx9n_)) + t09v_ * math.tan(math.radians(dv9n_))).normalized()
                Rw9n_ = y09n_.rotation_difference(yw9n_).to_matrix() @ R09n_
                qn9n_ = Hf.to_quaternion().slerp(Rw9n_.to_quaternion(), RN9_.get("weight", 1.0))
                holds_ += " relch %.2f" % un9n_
            else:
                qn9n_ = Hf.to_quaternion().slerp((Rf9n_ @ rl9n_).to_quaternion(), RN9_.get("weight", 1.0))
            Hf9n_ = qn9n_.to_matrix().to_4x4()
            Hf9n_.translation = Hf.translation
            Hf = Hf9n_
            holds_ += " neut"
            RNp9_ = (Rf9n_ @ rl9n_).to_quaternion()
        else:
            RNp9_ = None
        KA9p_ = f"{ln}/{fn}/{pair}" in (HT.get("keep_apart") or []) and inb9_
        if FM_ and FM_.get("clear") and not frm9_ and gcl9_ > 0.0 and not KA9p_:
            # (her own place lifted clear of his hand, to come over from there)
            _, nfc9_, tfc9_ = Bf.hand_axes(fs)
            R9c_ = Hf.to_3x3()
            mxc9_ = FM_["clear"].get("mix", [1.0, 0.0, 0.3])
            cv9_ = (-(R9c_ @ nfc9_).normalized() * mxc9_[0] + (R9c_ @ tfc9_).normalized() * mxc9_[1] + Z * mxc9_[2]).normalized()
            Hf.translation = Hf.translation + cv9_ * (FM_["clear"].get("m", 0.05) * gcl9_)
        if KA9p_ and HT.get("keep_apart_m"):
            # (stage 3m: a kept-apart pair: her hand off his, along the line from his hand to hers, by the link's own weight (not the
            # nearness gate); the clearing's lift (along the back of her hand and up) took her hand up into his index at S3.2's 1182)
            dA9_ = Hf.translation - Hn.translation
            if dA9_.length > 1e-6:
                Hf = Hf.copy()
                Hf.translation = Hf.translation + dA9_.normalized() * (HT["keep_apart_m"] * DS.smoother(wc / 0.3))
        CO9_ = (TPm_ or {}).get("part_clear") if (TPm_ and pair == "main") else None
        if CO9_ and ((ptr9_ is not None and ptr9_.get("r", 0.0) > 0.0) or (cd9_ is not None and ((w_set < CO9_["until_set"]) if CO9_.get("until_set") else not frm9_))):
            # (stage 3p, decisions 181: between the table letting go by her turn and the re-form settling, the place her hand blends
            # toward is the dance's own moved clear of his hand (on the side the table holds her, his palm's normal), never the dance's
            # own while it's inside his: as it was, the release blended her hand toward a dance's own hand already through his, 15 to 22 mm)
            sd9_ = (Hn.to_3x3() @ nl_).normalized() if 'nl_' in dir() else None
            if sd9_ is not None and (Tg.translation - Hn.translation).dot(sd9_) < 0.0:
                sd9_ = -sd9_
            dc9_ = _ht_clear_of(B, ls, Bf, fs, CO9_.get("m", 0.025), CO9_.get("heel_extra_m", 0.01), sd9_ if CO9_.get("side", True) else None)
            if CO9_.get("rate_mps"):
                # (stage 3p: the clearing comes and goes no faster than rate_mps, eased by acc_mps2: put on at once, her target jumped
                # 5 to 7 cm in a frame as the release began and back as the re-form settled, and her wrist snapped up to 7 cm at 2834)
                CS9_ = fl.__dict__.setdefault("_ht_clr_st", {})
                q9c_ = CS9_.get(k)
                if q9c_ is not None and 0.0 < t - q9c_[0] <= 0.05:
                    dd9c_ = dc9_ - q9c_[1]
                    vmax9c_ = CO9_["rate_mps"] * dt
                    if CO9_.get("acc_mps2"):
                        vmax9c_ = min(vmax9c_, q9c_[2] + CO9_["acc_mps2"] * dt * dt)
                    st9c_ = min(dd9c_.length, vmax9c_)
                    dc9_ = q9c_[1] + (dd9c_.normalized() * st9c_ if dd9c_.length > 1e-9 else Vector((0.0, 0.0, 0.0)))
                    CS9_[k] = (t, dc9_.copy(), st9c_)
                else:
                    st9c_ = min(dc9_.length, CO9_["rate_mps"] * dt)
                    dc9_ = dc9_.normalized() * st9c_ if dc9_.length > 1e-9 else dc9_
                    CS9_[k] = (t, dc9_.copy(), st9c_)
            if dc9_.length > 1e-6:
                Hf = Hf.copy()
                Hf.translation = Hf.translation + dc9_
            holds_ = holds_ + " clr %.1f" % (100 * dc9_.length)
        Hb = _ht_lerp_m(Hf, Tg, w_her)
        if RNp9_ is not None and RN9_ and (RN9_.get("chain") or {}).get("orient_full"):
            # (stage 3s: through the release her hand turns as the release chain has it on her forearm from the first frame (its place still
            # blended from the hold's by the release's weight): blended by the weight, the hold's last turn in his hand's frame held her wrist
            # at -73/+77 while the chain read 0/0 (QH7c, 1058))
            OE9_ = (RN9_.get("chain") or {}).get("orient_ease_frames")
            wo9e_ = 1.0
            if OE9_:
                # (stage 3s: eased in over orient_ease_frames from the release's first frame: at once her hand turned 126 degrees in a frame at
                # QH7c3's 1055, her hand's roll on her forearm (-58 at the parting) going to 0)
                OS9_ = fl.__dict__.setdefault("_ht_orient_st", {})
                o09_ = OS9_.get(k)
                if o09_ is None or not (0.0 < t - o09_[1] <= 0.05) or t < o09_[0]:
                    o09_ = (t, t)
                OS9_[k] = (o09_[0], t)
                wo9e_ = DS.smoother(((t - o09_[0]) * fl.fps + 1.0) / float(OE9_))
            q9oe_ = Hb.to_quaternion().slerp(Hf.to_quaternion(), wo9e_)
            Hb9o_ = q9oe_.to_matrix().to_4x4()
            Hb9o_.translation = Hb.translation.copy()
            Hb = Hb9o_
            holds_ += " ofull %.2f" % wo9e_
        if RNp9_ is not None and RN9_.get("on_played") and ptr9_ is not None and ptr9_.get("r", 0.0) > 0.0:
            # (stage 3q: and the played hand itself, by the release's progress (full by full_at), not only by the weight going: with the lift
            # first the weight holds for the release's first part, and her wrist stayed where the table had it, 13 to 53 degrees past at 1290 to 1293)
            fr9n_ = RN9_.get("from", 0.0)       # (from: the turn waits for the lift (QP turned her hand on his palm: sandwiched at 1290, 1769))
            g9n_ = DS.smoother(max(0.0, min(1.0, (ptr9_["r"] - fr9n_) / max(RN9_.get("full_at", 1.0) - fr9n_, 1e-6)))) * RN9_.get("weight", 1.0)
            if RN9_.get("dps"):
                # (stage 3q: the turn no faster than dps: at full weight the her_turn limit is off, and the release's progress jumped, turning her
                # hand 40 degrees in a frame at 1290, her middle fingertip between his middle and ring fingers, 6.9 mm)
                GN9_ = fl.__dict__.setdefault("_ht_rn_g", {})
                gp9n_ = GN9_.get(k)
                an9n_ = Hb.to_quaternion().rotation_difference(RNp9_).angle
                if gp9n_ is not None and 0.0 < t - gp9n_[0] <= 0.05 and an9n_ > 1e-6:
                    g9n_ = min(g9n_, gp9n_[1] + math.radians(RN9_["dps"]) * dt / an9n_)
                elif an9n_ > 1e-6:
                    g9n_ = min(g9n_, math.radians(RN9_["dps"]) * dt / an9n_)
                GN9_[k] = (t, g9n_)
            qb9n_ = Hb.to_quaternion().slerp(RNp9_, g9n_)
            if RN9_.get("pivot") == "palm":
                # (about her palm's middle, which lies on his palm, not her wrist: turned about her wrist her fingers swung into his)
                P9n_ = Hb @ (Bf.M(f"{fs}Hand").inverted() @ Bf.palm_point(fs, 0.0))
                dq9n_ = qb9n_ @ Hb.to_quaternion().inverted()
                Hb9n_ = Matrix.Translation(P9n_) @ dq9n_.to_matrix().to_4x4() @ Matrix.Translation(-P9n_) @ Hb
            else:
                Hb9n_ = qb9n_.to_matrix().to_4x4()
                Hb9n_.translation = Hb.translation
            Hb = Hb9n_
            holds_ += " np %.2f" % g9n_
        want_ = Hb.translation.copy()
        qo_ = None
        if HT.get("her_turn_dps") and pre_ is not None:
            # (stage 3b: her hand's turn from the dance's own no faster than her_turn_dps: let go in one frame, it spun her fingertips at 3 m/s)
            qp_ = pre_.to_quaternion()
            qo_ = Hb.to_quaternion() @ qp_.inverted()
            if ps_ is not None and ps_.get("qoff") is not None and not (HT.get("her_turn_formed_free") and w_her >= 0.999 and (ps_.get("w_her") or 0.0) >= 0.999):
                # (stage 3g: not in a formed hold, where her hand goes with his: there the limit against her own dance's turn let the
                # dance's own hand starting the tuck turn hers 7 degrees in his for a frame, S3.2's 1210)
                mxr_ = math.radians(HT["her_turn_dps"]) * dt
                if RN9_ and RN9_.get("after_dps") and cd9_ is not None and (Hb.translation - Hn.translation).length > RN9_.get("after_gap_m", 0.10):
                    # (stage 3r: after the let-go, well clear of his hand (no contact to protect), her hand turns toward neutral faster: at
                    # 240 a second her wrist stayed up to 102 past the palms' limits at S3.2's 1290 and 246 at 84's 1774)
                    mxr_ = math.radians(RN9_["after_dps"]) * dt
                ang_ = ps_["qoff"].rotation_difference(qo_).angle
                if ang_ > mxr_:
                    qo_ = ps_["qoff"].slerp(qo_, mxr_ / ang_)
            mq_ = (qo_ @ qp_).to_matrix().to_4x4()
            mq_.translation = Hb.translation
            Hb = mq_
        kp9_ = 0.0
        kv9_ = Vector((0.0, 0.0, 0.0))      # (stage 3p: the keep-off's push itself)
        if FM_ and (FM_.get("clear") or {}).get("keep_m") and (not frm9_ or (rel9_ and FM_["clear"].get("keep_release"))) and (w_her > 0.0 or FM_["clear"].get("keep_from_first")):
            # (stage 3g: forming, her hand kept off his fingers until it settles: her finger bones at least keep_m from his (bone line
            # to bone line), pushed off along the line between their nearest points; the settle then brings her down onto his as the
            # table has it)
            KP9_ = FM_["clear"]["keep_m"] * (1.0 - DS.smoother(min(1.0, w_set / FM_["clear"].get("keep_fade_w", 0.5))))
            if FM_["clear"].get("keep_until_arrived") and ps_ is not None and ps_.get("lagl") is not None:
                # (stage 3h: the keep-off stays while she is still behind her place across, whatever the settle: at S3.2's 1304 the settle
                # had faded it with her 3 to 5 cm behind, and she came down across his index (over, 1308 to 1311))
                KA9_ = FM_["clear"]["keep_until_arrived"]
                KP9_ = max(KP9_, FM_["clear"]["keep_m"] * DS.smoother((ps_["lagl"] - KA9_[0]) / max(KA9_[1] - KA9_[0], 1e-6)))
            if FM_["clear"].get("keep_env") == "out":
                if out9_:
                    KP9_ *= gcl9_   # (stage 3g: un-clearing, the keep-off goes with the clearing, so it never ends in a jump)
            elif FM_["clear"].get("keep_env"):
                KP9_ *= gcl9_       # (stage 3g: the keep-off comes and goes with the clearing, so it never ends in a jump)
            if KP9_ > 1e-4:
                fg9_ = ("Thumb", "Index", "Middle", "Ring", "Pinky")
                segH9_ = []
                for g9 in fg9_:
                    ch9_ = [f"{ls}Hand{g9}{i9}" for i9 in (1, 2, 3)]
                    pts9_ = [B.head(ch9_[0]), B.head(ch9_[1]), B.head(ch9_[2]), B.tail(ch9_[2])]
                    segH9_ += list(zip(pts9_[:-1], pts9_[1:]))
                    if (FM_["clear"].get("keep_palms") or f"{ln}/{fn}/{pair}" in (FM_["clear"].get("keep_palms_pairs") or [])) and g9 != "Thumb":
                        segH9_.append((B.head(f"{ls}Hand"), B.head(ch9_[0])))      # (his palm: the wrist to each knuckle)
                exH9_ = [0.0] * len(segH9_)
                KH9_ = FM_["clear"].get("keep_heel")
                if KH9_ and tw < KH9_.get("below_w", 2.0):
                    # (stage 3i: his palm's heel and wrist, with the hand's thickness: the Hand bone from his wrist joint to each finger's base
                    # and to his thumb's, and his thumb's own base bone, kept off by extra_m more than his fingers (verse3 4162 to 4164: her
                    # little fingertip 19 mm into the heel of his hand by his wrist, 3.1 to 3.4 cm from his nearest finger bone and joint)
                    hs9_ = [(B.head(f"{ls}Hand"), B.head(f"{ls}Hand{g9}1")) for g9 in fg9_] + [(B.head(f"{ls}HandThumb1"), B.head(f"{ls}HandThumb2"))]
                    segH9_ += hs9_
                    exH9_ += [KH9_.get("extra_m", 0.012)] * len(hs9_)
                Mx9_ = Hb @ Bf.M(f"{fs}Hand").inverted()
                ptsF9_ = [Mx9_ @ Bf.palm_point(fs, 0.0)]
                for g9 in fg9_:
                    ch9_ = [f"{fs}Hand{g9}{i9}" for i9 in (1, 2, 3)]
                    ptsF9_ += [Mx9_ @ Bf.head(ch9_[1]), Mx9_ @ Bf.head(ch9_[2]), Mx9_ @ Bf.tail(ch9_[2])]
                    if (FM_["clear"].get("keep_palms") or f"{ln}/{fn}/{pair}" in (FM_["clear"].get("keep_palms_pairs") or [])) and g9 != "Thumb":
                        # (her palm: each knuckle and halfway to it from the wrist)
                        ptsF9_ += [Mx9_ @ Bf.head(ch9_[0]), Mx9_ @ (0.5 * (Bf.head(f"{fs}Hand") + Bf.head(ch9_[0])))]
                best9_ = None
                for P9 in ptsF9_:
                    for (A9, B9), ex9_ in zip(segH9_, exH9_):
                        ab9_ = B9 - A9
                        u9_ = max(0.0, min(1.0, (P9 - A9).dot(ab9_) / max(ab9_.dot(ab9_), 1e-12)))
                        C9 = A9 + ab9_ * u9_
                        d9_ = (P9 - C9).length - (ex9_ * (KP9_ / max(FM_["clear"]["keep_m"], 1e-6)))   # (the heel's extra fades with the keep-off)
                        if best9_ is None or d9_ < best9_[0]:
                            best9_ = (d9_, P9 - C9)
                if os.environ.get("KEEPDBG") == f"{ln}:{fn}":
                    # (stage 3h debug: the keep-off's nearest pair, and her little fingertip's nearest point on his hand bones)
                    pt9d_ = Mx9_ @ Bf.tail(f"{fs}HandPinky3")
                    hb9d_ = [B.head(f"{ls}Hand")] + [B.head(f"{ls}Hand{g9}1") for g9 in fg9_]
                    dmin9_ = min((pt9d_ - q9).length for q9 in hb9d_)
                    print(f"KEEPDBG {fr_} KP {100 * KP9_:.2f} best {100 * best9_[0]:.2f} pinky-tip to his hand points {100 * dmin9_:.2f} w_her {w_her:.3f} tw {tw:.3f}"
                          f" her hand moved by Mx {100 * (Mx9_.translation - Vector()).length:.1f}", flush=True)
                sl9v_ = None
                SL9_ = FM_["clear"].get("keep_slab")
                if SL9_:
                    # (stage 3h: his palm as a slab, not lines: a fingertip sunk in the flesh of his palm is 3 to 4 cm from every bone line
                    # and joint the keep-off knows (verse3 4162 to 4164, her little fingertip 19.6 mm into his palm); her points inside his
                    # palm's outline and within half_m of its middle plane are pushed out to the nearer face, plus clr_m by the keep-off)
                    _p9, nS9_, _q9 = B.palm(ls)
                    nS9_ = nS9_.normalized()
                    c09_ = B.palm_point(ls, 0.0)
                    aS9_ = B.head(f"{ls}HandMiddle1") - B.head(f"{ls}Hand")
                    La9_ = 0.5 * aS9_.length + SL9_.get("pad_m", 0.01)
                    aS9_ = (aS9_ - nS9_ * aS9_.dot(nS9_)).normalized()
                    cS9_ = nS9_.cross(aS9_).normalized()
                    tgt9s_ = SL9_.get("half_m", 0.016) + SL9_.get("clr_m", 0.008) * (KP9_ / max(FM_["clear"]["keep_m"], 1e-6))
                    for P9 in ptsF9_:
                        r9_ = P9 - c09_
                        if abs(r9_.dot(aS9_)) < La9_ and abs(r9_.dot(cS9_)) < SL9_.get("halfw_m", 0.045):
                            dn9_ = r9_.dot(nS9_)
                            if abs(dn9_) < tgt9s_:
                                v9_ = nS9_ * ((tgt9s_ - dn9_) if dn9_ >= 0.0 else -(tgt9s_ + dn9_))
                                if sl9v_ is None or v9_.length > sl9v_.length:
                                    sl9v_ = v9_
                if best9_ is not None and best9_[0] < KP9_:
                    dir9_ = best9_[1].normalized() if best9_[1].length > 1e-6 else Z
                    kp9_ = KP9_ - best9_[0]
                    if sl9v_ is not None and sl9v_.length > kp9_:
                        dir9_, kp9_ = sl9v_.normalized(), sl9v_.length
                    Hb = Hb.copy()
                    Hb.translation = Hb.translation + dir9_ * kp9_
                    kv9_ = dir9_ * kp9_
                elif sl9v_ is not None and sl9v_.length > 1e-5:
                    kp9_ = sl9v_.length
                    Hb = Hb.copy()
                    Hb.translation = Hb.translation + sl9v_
                    kv9_ = sl9v_.copy()
        off = Hb.translation - Wf_own
        _L9 = os.environ.get("LAGDBG")
        _L9on = bool(_L9 and k[0] == _L9.split(":")[0] and k[2] == _L9.split(":")[1] and k[1] == "Left" and int(_L9.split(":")[2]) <= fr_ <= int(_L9.split(":")[3]))
        if _L9on:
            print("LAGDBG", fr_, "want-Hb before limit mm %.2f" % (1000 * (want_ - Hb.translation).length), "kp %.4f" % kp9_, "frm", frm9_, "gp %.3f" % gp9_, "hco", hco9_, "ptr", ptr9_ is not None, "cd", cd9_, "w_her %.3f w_set %.3f px %.3f" % (w_her, w_set, px_), "ps w_her", ps_ and ps_.get("w_her"), "ps w_set", ps_ and ps_.get("w_set"), flush=True)
        if ps_ is not None:
            mxo = HT.get("her_rate_mps", 0.6) * dt
            if FM_ and (FM_.get("clear") or {}).get("rate_mps") and not frm9_:
                # (stage 3g: forming, her hand keeps up with its way over: 3 to 7 cm behind it, she cut across his index)
                mxo = FM_["clear"]["rate_mps"] * dt
            if gp9_ > 0.0 and TPm_ and TPm_.get("her_rate_mul"):
                mxo *= 1.0 + (TPm_["her_rate_mul"] - 1.0) * min(1.0, 4.0 * gp9_)     # (item G: her hand keeps up with his turning upright)
            if hco9_ and TPm_ and TPm_.get(f"{hco9_}_rate_mul"):
                # (stage 3l: her hand keeps up with the hold agent's chain: its knuckle steps up to 6.8 cm a frame in hand-off z2's
                # apart stretch, and at 1.05 m/s her hand fell 0.6 to 1.3 cm behind it, his middle finger 17 mm into her palm at 1222)
                mxo *= TPm_[f"{hco9_}_rate_mul"]
            if (chz9_ or ((HT.get("chains") or {}).get("_whole") and chon9_)) and (HT.get("chains") or {}).get("_her_rate_mul"):
                mxo *= HT["chains"]["_her_rate_mul"]     # (stage 3h: her hand keeps up with the slide, or with the whole chain)
            dd = off - ps_["off"]
            fr9f_ = bool(HT.get("her_rate_formed_free") and w_her >= 0.999 and (ps_.get("w_her") or 0.0) >= 0.999 and not hco9_
                         and w_set >= 0.999 and (ps_.get("w_set") or 0.0) >= 0.999 and px_ >= 0.99
                         and (ptr9_ is None or ptr9_.get("r", 0.0) <= 0.0) and cd9_ is None and gp9_ <= 0.0)
            if fr9f_:
                # (formed and settled only, and by at most her_rate_formed_free metres a frame more: forming, her place runs up to 8 cm
                # behind on purpose (chorus1 1454))
                mxo += float(HT["her_rate_formed_free"]) * (1.0 if HT["her_rate_formed_free"] is not True else 0.01 / max(dt, 1e-6) * dt)
            if _L9on:
                print("LAGDBG", fr_, "dd mm %.2f mxo mm %.2f free" % (1000 * dd.length, 1000 * mxo), fr9f_, flush=True)
            if dd.length > mxo:
                # (stage 3q: not in a plain formed hold, where her hand rides his: there her own dance's hand stepping 1.3 cm against his
                # (verse1 567, the tuck's own steps starting) left her 1.6 mm behind her place for a frame, her pinky between his ring and middle)
                off = ps_["off"] + dd * (mxo / dd.length)
        Hb.translation = Wf_own + off
        KQ9_ = (TPm_ or {}).get("part_keep") if (TPm_ and pair == "main") else None
        if KQ9_ and ((ptr9_ is not None and ptr9_.get("r", 0.0) > 0.0) or (cd9_ is not None and ((tw < KQ9_["until_tw"]) if KQ9_.get("until_tw") else (w_set < KQ9_.get("until_set", 0.99))))):
            # (stage 3q, decisions 181 (b): from the release by her turn until the re-form settles, her hand as it's actually played (its
            # rate-limited place and turn) kept m off his finger bones, m + heel_extra_m off his palm's heel, pushed on the side the table
            # holds her, the push no faster than rate_mps; it stays in her offset, so the next frame starts from where she was kept)
            Mx9q_ = Hb @ Bf.M(f"{fs}Hand").inverted()
            sd9q_ = (Hn.to_3x3() @ nl_).normalized()
            if (Tg.translation - Hn.translation).dot(sd9q_) < 0.0:
                sd9q_ = -sd9q_
            dq9_ = _ht_clear_of(B, ls, Bf, fs, KQ9_.get("m", 0.025), KQ9_.get("heel_extra_m", 0.01), sd9q_ if KQ9_.get("side", True) else None, Mx=Mx9q_, heel=bool(KQ9_.get("heel_points")))
            mq9_ = KQ9_.get("rate_mps", 1.0) * dt
            if dq9_.length > mq9_:
                dq9_ = dq9_ * (mq9_ / dq9_.length)
            if dq9_.length > 1e-6:
                off = off + dq9_
                Hb.translation = Wf_own + off
            holds_ = holds_ + " keep %.1f" % (100 * dq9_.length)
        kf_ = _keep_arms(fd)[fs]
        _e0 = Bf.head(f"{fs}ForeArm").copy()
        _D9 = os.environ.get("RET_DBG")
        if _D9 and k[0] == _D9.split(":")[0] and k[2] == _D9.split(":")[1] and k[1] == "Left" and int(_D9.split(":")[2]) <= fr_ <= int(_D9.split(":")[3]):
            _sp9 = _SWIVEL_PREV.get((id(fl), "ht", k[2], k[3])); _tp9 = _TWIST_PREV.get(((id(fl), "ht", k[2], k[3]), "tw"))
            print("RETDBG", fr_, k[3], "%s" % 'armsolve', "tw %.4f" % tw, "tc", tc9_ is not None and round(tc9_, 3), "sw", _sp9 and round(math.degrees(_sp9[1]), 1), "tw_deg", _tp9 and round(_tp9[1], 1), flush=True)
        AS9_ = (TPm_ or {}).get("arm_solve") if (TPm_ and tc9_ is not None and pair == "main") else None
        if AS9_ and ((TPm_.get("arm_solve_by_couple") or {}).get(f"{ln}/{fn}")):
            AS9_ = dict(AS9_, **TPm_["arm_solve_by_couple"][f"{ln}/{fn}"])     # (stage 3o: a couple's own arm-solve settings)
        ts9_ = (HT.get("chains") or {}).get("_twist") if (HT.get("chains") or {}).get(f"{ln}/{fn}/{pair}") else None
        lo9_, swd9_ = None, HT.get("swivel_dps", 120.0)
        av9_, sws9_ = None, 15
        c19x9_ = (AS9_ or {}).get("counts", [1.4, 5.6])[1]
        if AS9_ and tc9_ is not None and (ptr9_ is not None or cd9_ is not None) and (TPm_.get("part_turn") or {}).get("arm"):
            # (stage 3o: where the table lets go by her turn, the arm solve runs on until it has let go, and the return starts there)
            c19x9_ = max(c19x9_, tc9_ if ptr9_ is not None else cd9_)
            if AS9_.get("end_at_release") and ((ptr9_ is not None and ptr9_.get("r", 0.0) > 0.0) or cd9_ is not None):
                # (stage 3s: her arm eases back to the dance's own from the release's first frame, with her hand's turn to neutral on her own
                # forearm, not after it: solved on to the release's end, her forearm kept the inverted hold's turn while her hand went to neutral,
                # her wrist 20 to 130 past the palms' limits through lead0/follow0's release at 48, 1056 to 1068)
                c19x9_ = min(c19x9_, tc9_ - 1e-6)
        if AS9_:
            # (stage 3i: from the hand-off into the palms through the pivot to the parting, her arm is solved to her hand: her elbow
            # swung and her forearm turned (pronation, supination) within twist[0] degrees of the dance's own, to keep her wrist inside
            # the palms' limits; the dance's own arm the start, not a constraint; after the parting the turn eases back)
            c09_, c19_ = AS9_.get("counts", [1.4, 5.6])
            c19_ = c19x9_
            if c09_ <= tc9_ <= c19_:
                ts9_ = (AS9_["twist"][0], AS9_["twist"][1], "solve")
                if AS9_.get("twist_part") and TPm_.get("part") and tc9_ >= TPm_["part"][0] - AS9_.get("twist_part_lead", 0.0):
                    # (stage 3q: through the parting her forearm may turn further and faster: at 179 and 171 its best twist flipped
                    # from +60 to the search's end at -90 as her turn passed 183 to 245, and the played twist (12 a frame) lagged 4 frames,
                    # her wrist up to 97.7 degrees past the palms' limits)
                    ts9_ = (AS9_["twist_part"][0], AS9_["twist_part"][1], "solve")
                lo9_ = AS9_.get("lim") or (GRIP.get("tuck_up") or {}).get("palms", {}).get("wrist")
                swd9_ = AS9_.get("swivel_dps", swd9_)
                if AS9_.get("swivel_dps_part") and AS9_.get("twist_part") and TPm_.get("part") and tc9_ >= TPm_["part"][0] - AS9_.get("twist_part_lead", 0.0):
                    swd9_ = AS9_["swivel_dps_part"]     # (stage 3q: and her elbow swings faster through the parting: at 171 it lagged its best by up to 46 degrees)
                if hco9_ == "handoff" and AS9_.get("handoff_swivel_dps"):
                    # (stage 3l: her elbow swings as fast as the hold agent's hand-off turns her hand: at 240 a second her wrist went up
                    # to 18 degrees past the palms' limits in hand-off z2's apart stretch, S3.2's 1219 to 1222)
                    swd9_ = AS9_["handoff_swivel_dps"]
                sws9_ = int(AS9_.get("swivel_max_deg", 75.0) // 5)
                if AS9_.get("head_tilt_deg"):
                    # (stage 3k: her head tilted a little away from her raised arm through the turn, as a dancer ducks under: up to
                    # head_tilt_deg about her facing line, at the neck, eased in and out over head_tilt_counts)
                    HTc_ = AS9_.get("head_tilt_counts", [3.5, 4.2, 5.0, 5.6])
                    hw9_ = DS.smoother((tc9_ - HTc_[0]) / max(HTc_[1] - HTc_[0], 1e-6)) * (1.0 - DS.smoother((tc9_ - HTc_[2]) / max(HTc_[3] - HTc_[2], 1e-6)))
                    if hw9_ > 1e-4:
                        fw9_ = fd.state["f"].copy()
                        fw9_.z = 0.0
                        if fw9_.length > 1e-6:
                            fw9_.normalize()
                            sh9_ = Bf.head(f"{fs}Arm")
                            nk9_ = DB.bn("Neck") if DB.bn("Neck") in Bf.basis else None
                            if nk9_ is not None:
                                m0n_ = Bf.basis[nk9_].copy()
                                best9_ = None
                                for sg9_ in (1.0, -1.0):
                                    Bf.basis[nk9_] = m0n_.copy()
                                    Bf._dirty(nk9_)
                                    Bf.turn(nk9_, Quaternion(fw9_, sg9_ * math.radians(AS9_["head_tilt_deg"]) * hw9_))
                                    dd9_ = (Bf.mid("Head") - sh9_).length
                                    if best9_ is None or dd9_ > best9_[0]:
                                        best9_ = (dd9_, Bf.basis[nk9_].copy())
                                Bf.basis[nk9_] = best9_[1]
                                Bf._dirty(nk9_)
                if AS9_.get("avoid"):
                    # (her head; his torso, head, upper arms, and forearms short of the hand; her own torso)
                    def cap9(Bd, a_, b_, r_):
                        return (Bd.head(a_), Bd.head(b_), r_)
                    hh9_ = Bf.head("Head")
                    ht9_ = Bf.tail("Head")
                    hr9_ = AS9_.get("avoid_head_r", 0.09)
                    av9_ = [(hh9_ + Vector((0.0, 0.0, 0.04)), ht9_ - Vector((0.0, 0.0, 0.06)), hr9_),
                            (Bf.head("Hips"), Bf.head("Neck"), 0.12),
                            (B.head("Hips"), B.head("Neck"), 0.12),
                            (B.head("Head") + Vector((0.0, 0.0, 0.04)), B.tail("Head") - Vector((0.0, 0.0, 0.06)), 0.09)]
                    for sd9_ in ("Left", "Right"):
                        e9_, w9_ = B.head(f"{sd9_}ForeArm"), B.head(f"{sd9_}Hand")
                        av9_ += [(B.head(f"{sd9_}Arm"), e9_, 0.045), (e9_, e9_ + (w9_ - e9_) * AS9_.get("avoid_his_fa_frac", 0.7), 0.035)]
                    _AVOID_OPT.clear()
                    _AVOID_OPT[id(av9_)] = {"weight": AS9_.get("avoid_weight", 100.0), "arm_pad": AS9_.get("avoid_arm_pad", 0.0), "fa_frac": AS9_.get("avoid_fa_frac", 0.7)}
            elif tc9_ > c19_:
                ts9_ = (AS9_["twist"][0], AS9_["twist"][1], "return")
                if AS9_.get("end_ease_frames") and EG9_ is not None:
                    # (stage 3s: her elbow and forearm eased back over end_ease_frames from the arm solve's last frame)
                    kS9_ = (id(fl), "ht", fn, fs)
                    ES9_ = fl.__dict__.setdefault("_ht_end_ease", {})
                    e09_ = ES9_.get(k)
                    if e09_ is None or e09_[0] != EG9_["b0"]:
                        sp9e_ = _SWIVEL_PREV.get(kS9_); tp9e_ = _TWIST_PREV.get((kS9_, "tw"))
                        e09_ = (EG9_["b0"], t, sp9e_[1] if sp9e_ is not None else None, tp9e_[1] if tp9e_ is not None else None)
                        ES9_[k] = e09_
                    fe9_ = DS.smoother((t - e09_[1]) * fl.fps / float(AS9_["end_ease_frames"]) + 1.0 / float(AS9_["end_ease_frames"]))
                    if fe9_ < 1.0:
                        _SWIVEL_EASE[kS9_] = (t, fe9_, e09_[2], e09_[3])
                # (stage 3k: after the tuck her elbow swings back to the dance's own no faster than this (else swivel_dps): with the
                # swivel chain her elbow ends the parting further from the dance's own, and at 120 a second the swing was still under
                # way as S3.2's hold re-formed, her hand coming onto his index from the back at 1310 to 1313)
                swd9_ = AS9_.get("return_dps", swd9_)
        if HT.get("swivel_acc_dps2"):
            _SWIVEL_ACC[(id(fl), "ht", fn, fs)] = HT["swivel_acc_dps2"]
        elif (AS9_ or {}).get("acc_dps2") and tc9_ is not None:
            # (stage 3j: only the tuck's arm solve eases its swing in and out; elsewhere the swing follows as before (a lagging swing
            # elsewhere snapped back when the table let go: follow2 9.6 cm at verse1 964))
            _SWIVEL_ACC[(id(fl), "ht", fn, fs)] = AS9_["acc_dps2"] if tc9_ <= c19x9_ else AS9_.get("acc_return_dps2", AS9_["acc_dps2"])
            if hco9_ == "handoff" and AS9_.get("handoff_acc_dps2"):
                _SWIVEL_ACC[(id(fl), "ht", fn, fs)] = AS9_["handoff_acc_dps2"]     # (stage 3l: and eases in and out of it faster)
        else:
            _SWIVEL_ACC.pop((id(fl), "ht", fn, fs), None)
        rb9_ = bool(RHq9_ and ru9_ and EG9_ is not None and (tw <= RHq9_.get("floor", 0.006) + 1e-6 or (tc9_ is not None and tc9_ >= (TPm_.get("until_by_key") or {}).get(bk9_, TPm_.get("until", 8.0)))))     # (stage 3s: a tuck's own end where its exit plays on: at the common 7.5 her elbow went back to the dance's own while the exit's hand was still on his, her wrist 77 past at 1329)
        SR9_ = (TPm_ or {}).get("shoulder_rise") if (TPm_ and pair == "main" and tc9_ is not None) else None
        if SR9_:
            # (stage 3r test: her shoulder joint raised toward the joined hands by up to m, eased in over counts[0] to counts[1] and out over
            # counts[2] to counts[3], by turning her collarbone about its inner end (a raised arm lifts the collarbone): more reach for the
            # parting, her arm at 52.7 to 54.3 of its 54.3 cm at turns 200 to 240)
            SC9r_ = SR9_.get("counts", [4.4, 4.9, 5.4, 5.9])
            w9r_ = DS.smoother((tc9_ - SC9r_[0]) / max(1e-6, SC9r_[1] - SC9r_[0])) * (1.0 - DS.smoother((tc9_ - SC9r_[2]) / max(1e-6, SC9r_[3] - SC9r_[2])))
            if w9r_ > 1e-4:
                c9r_, s9r_ = Bf.head(f"{fs}Shoulder"), Bf.head(f"{fs}Arm")
                d9r_ = Hb.translation - s9r_
                if d9r_.length > 1e-6:
                    v9r_ = s9r_ - c9r_
                    v2r_ = v9r_ + d9r_.normalized() * (SR9_.get("m", 0.03) * w9r_)
                    Bf.turn(f"{fs}Shoulder", v9r_.rotation_difference(v2r_))
                    holds_ += " sr %.1f" % (100 * (Bf.head(f"{fs}Arm") - s9r_).length)
        _ELBOW_TGT.pop((id(fl), "ht", fn, fs), None)
        EP9_ = ((AS9_ or {}).get("elbow_path") or {}).get(f"{ln}/{fn}@{int(round(EG9_['b0']))}") if (AS9_ and EG9_ is not None) else None
        if isinstance(EP9_, list):
            # (stage 3s: several paths for one tuck (the hand-off's, then the tuck's), each over its own frames ("frames": [first, last]))
            EP9_ = next((e_ for e_ in EP9_ if e_.get("frames") and e_["frames"][0] <= fr_ <= e_["frames"][1]), None)
        if EP9_:
            # (stage 3q: her elbow toward the hold agent's path: a JSON of rows with "frame" and her elbow in his hand bone's frame (the field
            # named by "field", else the first whose name has "elbow"), with an optional per-row "weight" (else 1)); frames without a row unsteered
            fn9e_ = EP9_["file"] if isinstance(EP9_, dict) else EP9_
            ky9e_ = EP9_.get("key") if isinstance(EP9_, dict) else None
            tf9e_ = (EP9_.get("twist_field") if isinstance(EP9_, dict) else None) or "twist_deg"     # (stage 3s: which per-row twist the path carries)
            ky9e_ = ky9e_ if not (isinstance(EP9_, dict) and EP9_.get("key_path")) else "/".join(EP9_["key_path"])
            trf9e_ = (EP9_.get("turn_field") if isinstance(EP9_, dict) else None) or "turn_deg"      # (stage 3s: which per-row field is her turn)
            EPc9_ = _ELBOW_PATHS.get((fn9e_, ky9e_, tf9e_))
            if EPc9_ is None:
                js9e_ = json.load(open(fn9e_))
                if isinstance(EP9_, dict) and EP9_.get("key_path"):
                    for kpth9_ in EP9_["key_path"]:
                        js9e_ = js9e_[kpth9_]     # (stage 3s: a path nested by keys, e.g. B / couple@beat / turn; its own loop name, kp9_ is the keep-off's)
                elif ky9e_:
                    js9e_ = js9e_[ky9e_]      # (a file of several paths keyed couple@beat)
                rw9e_ = js9e_ if isinstance(js9e_, list) else (js9e_.get("rows") or js9e_.get("frames") or [])
                if isinstance(rw9e_, dict):
                    rw9e_ = [dict(v, frame=int(k_)) for k_, v in rw9e_.items()]
                fd9e_ = (EP9_.get("field") if isinstance(EP9_, dict) else None) or next(k_ for k_ in rw9e_[0] if "elbow" in k_)
                EPc9_ = {int(r_["frame"]): (Vector(r_[fd9e_]), float(r_.get("weight", 1.0))) for r_ in rw9e_ if r_.get(fd9e_) is not None}
                EPtw9_ = {int(r_["frame"]): float(r_[tf9e_]) for r_ in rw9e_ if r_.get(tf9e_) is not None}     # (stage 3s: the path's forearm turn, where it carries one)
                # (stage 3r: the rows past turn 0 also keyed by her turn, each row's turn_deg, kept only where it passes every earlier row's
                # (the path's own turn stalls and steps back), for steering by her turn through the pivot)
                tl9e_, mx9e_ = [], 0.0
                for r_ in sorted(rw9e_, key=lambda r9_: int(r9_["frame"])):
                    td9_ = r_.get(trf9e_)
                    if td9_ is not None and r_.get(fd9e_) is not None and float(td9_) > mx9e_:
                        tl9e_.append((float(td9_), Vector(r_[fd9e_]))); mx9e_ = float(td9_)
                EPc9_ = dict(EPc9_)
                EPc9_["_by_turn"] = tl9e_
                EPc9_["_twist"] = EPtw9_
                EPc9_["_fmat"] = {int(r_["frame"]): Matrix([list(x_) for x_ in r_["forearm_in_his_hand_3x3"]]) for r_ in rw9e_ if r_.get("forearm_in_his_hand_3x3")}
                EPc9_["_fmat_by_turn"] = [(float(r_[trf9e_]), Matrix([list(x_) for x_ in r_["forearm_in_his_hand_3x3"]]).to_quaternion()) for r_ in sorted(rw9e_, key=lambda r9_: int(r9_["frame"]))
                                          if r_.get(trf9e_) is not None and r_.get("forearm_in_his_hand_3x3")]
                EPc9_["_twist_by_turn"] = [(float(r_[trf9e_]), float(r_[tf9e_])) for r_ in sorted(rw9e_, key=lambda r9_: int(r9_["frame"]))
                                           if r_.get(trf9e_) is not None and r_.get(tf9e_) is not None]
                _ELBOW_PATHS[(fn9e_, ky9e_, tf9e_)] = EPc9_
            e9r_ = EPc9_.get(fr_)
            pk9e_ = False
            if (e9r_ is not None and isinstance(EP9_, dict) and EP9_.get("by_turn") and EP9_.get("by_turn_until_peak") and phE9_ is not None
                    and tc9_ is not None and tc9_ >= EP9_.get("by_turn_from_count", 3.6)):
                # (stage 3s: by her turn only until it peaks; once it comes back (her turn 403 to 386 at the tuck's end), the path's own rows by
                # frame, blended in from the last by-turn target over peak_blend_frames: by turn the path ran back down its rows and her elbow
                # swung 11 cm a frame at 1299-1300 (60) and 15 at 1778 (84))
                PKs9_ = fl.__dict__.setdefault("_ht_ep_peak", {})
                kP9_ = (k, EG9_["b0"] if EG9_ is not None else None)
                pk0_ = PKs9_.get(kP9_)
                if pk0_ is not None and not (0.0 < t - pk0_["t"] <= 0.05):
                    pk0_ = None
                dgp9_ = math.degrees(phE9_)
                mxp9_ = max(dgp9_, pk0_["max"]) if pk0_ is not None else dgp9_
                past9_ = (pk0_ is not None and pk0_.get("past")) or dgp9_ < mxp9_ - EP9_.get("peak_tol_deg", 1.0)
                st9p_ = {"t": t, "max": mxp9_, "past": past9_, "t_sw": (pk0_ or {}).get("t_sw"), "pt": (pk0_ or {}).get("pt")}
                if past9_:
                    pk9e_ = True
                    if st9p_["t_sw"] is None:
                        st9p_["t_sw"] = t
                    nb9_ = float(EP9_.get("peak_blend_frames", 6))
                    w9pk_ = DS.smoother(((t - st9p_["t_sw"]) * fl.fps + 1.0) / max(1.0, nb9_))
                    if st9p_["pt"] is not None and w9pk_ < 1.0:
                        e9r_ = (st9p_["pt"].lerp(e9r_[0], w9pk_), e9r_[1])
                    holds_ += " epk %.2f" % w9pk_
                PKs9_[kP9_] = st9p_
            if (e9r_ is not None and not pk9e_ and isinstance(EP9_, dict) and EP9_.get("by_turn") and EPc9_.get("_by_turn") and phE9_ is not None
                    and math.degrees(phE9_) > 0.0 and tc9_ is not None and tc9_ >= EP9_.get("by_turn_from_count", 3.6)):
                # (stage 3r: through the pivot her elbow's target by her turn, not by frame: her turn stalled (244, 239, 244 at S3.2's 1266 to
                # 1270) while the frame rows ran on, and her elbow snapped 14 cm at 1270)
                TL9e_ = EPc9_["_by_turn"]
                dg9e_ = math.degrees(phE9_)
                if dg9e_ <= TL9e_[0][0]:
                    v9e_ = TL9e_[0][1]
                elif dg9e_ >= TL9e_[-1][0]:
                    v9e_ = TL9e_[-1][1]
                else:
                    i9e_ = next(i_ for i_ in range(1, len(TL9e_)) if TL9e_[i_][0] >= dg9e_)
                    a9e_ = (dg9e_ - TL9e_[i9e_ - 1][0]) / max(1e-6, TL9e_[i9e_][0] - TL9e_[i9e_ - 1][0])
                    v9e_ = TL9e_[i9e_ - 1][1].lerp(TL9e_[i9e_][1], a9e_)
                e9r_ = (v9e_, e9r_[1])
                holds_ += " ept"
                if EP9_.get("by_turn_until_peak"):
                    PKs9b_ = fl.__dict__.setdefault("_ht_ep_peak", {}).get((k, EG9_["b0"] if EG9_ is not None else None))
                    if PKs9b_ is not None:
                        PKs9b_["pt"] = v9e_.copy()
            if e9r_ is not None and isinstance(EP9_, dict) and EP9_.get("until_turn") is not None and ((phE9_ is not None and math.degrees(phE9_) > EP9_["until_turn"])
                                                                                     or (ptr9_ is not None and ptr9_.get("r", 0.0) > 0.0) or cd9_ is not None):
                e9r_ = None     # (stage 3r: not past the turn where the table lets go, nor once it has: the path's later rows are for a chain not played)
            HOf9_ = (AS9_ or {}).get("elbow_path_handover_frames")
            kE9_ = (id(fl), "ht", fn, fs)
            ho9_ = False
            if e9r_ is not None and HOf9_:
                # (stage 3s: from one path to the next her elbow's target blends over handover_frames from the last frame's target (in his hand
                # bone's frame), smoother: switched in a frame, her elbow stepped 5.7 and 5.0 cm at 1314-1315 and 4.5 and 3.3 at 1792-1793)
                id9e_ = (fn9e_, ky9e_, tuple((EP9_.get("frames") or ()) if isinstance(EP9_, dict) else ()))
                la9_ = _EP_LAST.get(kE9_)
                if la9_ is not None and 0.0 < t - la9_[0] <= 0.05 and la9_[1] != id9e_:
                    _EP_LAST[(kE9_, "ho")] = (t, la9_[2].copy())
                hs9_ = _EP_LAST.get((kE9_, "ho"))
                if hs9_ is not None:
                    fh9_ = DS.smoother(((t - hs9_[0]) * fl.fps + 1.0) / float(HOf9_))
                    if fh9_ < 1.0:
                        e9r_ = (hs9_[1].lerp(e9r_[0], fh9_), e9r_[1])
                        ho9_ = True
                        holds_ += " eho %.2f" % fh9_
                    else:
                        _EP_LAST.pop((kE9_, "ho"), None)
                _EP_LAST[kE9_] = (t, id9e_, e9r_[0].copy())
            if e9r_ is not None:
                ri9e_ = 1.0
                if isinstance(EP9_, dict) and EP9_.get("ramp_in") and not ho9_ and _EP_LAST.get((kE9_, "ho")) is None:
                    # (stage 3q: eased in over ramp_in frames from the path's first row: a path starting 8.8 cm from where the arm solve had her
                    # elbow (92), 10.2 (126), jumped there in a frame, 7.9 cm snaps)
                    ri9e_ = DS.smoother(min(1.0, (fr_ - min(k_ for k_ in EPc9_ if isinstance(k_, int)) + 1) / float(EP9_["ramp_in"])))
                _ELBOW_TGT[(id(fl), "ht", fn, fs)] = (t, B.M(f"{ls}Hand") @ e9r_[0], ri9e_ * e9r_[1] * ((EP9_.get("weight", 1.0)) if isinstance(EP9_, dict) else 1.0))
                holds_ += " ep"
                tw9p_ = None
                if "ept" in holds_.split()[-2:] and EPc9_.get("_twist_by_turn") and phE9_ is not None:
                    TT9p_ = EPc9_["_twist_by_turn"]; dg9p_ = math.degrees(phE9_)
                    if dg9p_ <= TT9p_[0][0]:
                        tw9p_ = TT9p_[0][1]
                    elif dg9p_ >= TT9p_[-1][0]:
                        tw9p_ = TT9p_[-1][1]
                    else:
                        j9p_ = next(i_ for i_ in range(1, len(TT9p_)) if TT9p_[i_][0] >= dg9p_)
                        a9p_ = (dg9p_ - TT9p_[j9p_ - 1][0]) / max(1e-6, TT9p_[j9p_][0] - TT9p_[j9p_ - 1][0])
                        tw9p_ = TT9p_[j9p_ - 1][1] + a9p_ * (TT9p_[j9p_][1] - TT9p_[j9p_ - 1][1])
                elif EPc9_.get("_twist") and fr_ in EPc9_["_twist"]:
                    tw9p_ = EPc9_["_twist"][fr_]
                if tw9p_ is not None and isinstance(EP9_, dict) and EP9_.get("twist_skip") and EP9_["twist_skip"][0] <= fr_ <= EP9_["twist_skip"][1]:
                    tw9p_ = None        # (stage 3s: frames where the path's twist turns faster than the rig follows (mid-turn): the twist search's own)
                if tw9p_ is not None and isinstance(EP9_, dict) and EP9_.get("follow_twist"):
                    # (the path's value nearest her twist as played, modulo 360, and within twist_max)
                    tp9w_ = _TWIST_PREV.get(((id(fl), "ht", fn, fs), "tw"))
                    if tp9w_ is not None and 0.0 < t - tp9w_[0] <= 0.05:
                        tw9p_ = tp9w_[1] + ((tw9p_ - tp9w_[1] + 180.0) % 360.0 - 180.0)
                    tmx9_ = EP9_.get("twist_max", 140.0)
                    tw9p_ = max(-tmx9_, min(tmx9_, tw9p_))
                fm9p_ = None
                if isinstance(EP9_, dict) and EP9_.get("follow_forearm") and ts9_ is not None:
                    if "ept" in holds_.split()[-2:] and EPc9_.get("_fmat_by_turn") and phE9_ is not None:
                        FB9_ = EPc9_["_fmat_by_turn"]; dgf9_ = math.degrees(phE9_)
                        if dgf9_ <= FB9_[0][0]:
                            qf9_ = FB9_[0][1]
                        elif dgf9_ >= FB9_[-1][0]:
                            qf9_ = FB9_[-1][1]
                        else:
                            jf9_ = next(i_ for i_ in range(1, len(FB9_)) if FB9_[i_][0] >= dgf9_)
                            qf9_ = FB9_[jf9_ - 1][1].slerp(FB9_[jf9_][1], (dgf9_ - FB9_[jf9_ - 1][0]) / max(1e-6, FB9_[jf9_][0] - FB9_[jf9_ - 1][0]))
                        fm9p_ = qf9_.to_matrix()
                    elif EPc9_.get("_fmat") and fr_ in EPc9_["_fmat"]:
                        fm9p_ = EPc9_["_fmat"][fr_]
                if fm9p_ is not None:
                    # (stage 3s: her forearm steered to the path's own forearm frame (in his hand bone's frame, carried to the world by his hand as
                    # played), the twist value worked out at the solve against this frame's zero; instead of the path's twist value)
                    ts9_ = (180.0, EP9_.get("forearm_dps", 1e5), "matrix", B.M(f"{ls}Hand").to_3x3().normalized() @ fm9p_)
                    holds_ += " epfm"
                    tw9p_ = None
                if tw9p_ is not None and ts9_ is not None and isinstance(EP9_, dict) and EP9_.get("follow_twist"):
                    # (stage 3s: and her forearm's turn the path's own, where the path carries it, followed no faster than twist_dps: steered by the
                    # elbow alone, the twist search lagged at 12 degrees a frame and her wrist went 9 to 23 past through 84's exit, 1821 to 1830)
                    ts9_ = (max(abs(tw9p_) + 5.0, ts9_[0]), (EP9_.get("twist_dps", 1500.0) if isinstance(EP9_, dict) else 1500.0), "target", tw9p_)
                    holds_ += " eptw"
                if isinstance(EP9_, dict):
                    # (the path is smooth already (second difference about 3 cm at most): the swing's own rate and ease limits, set for the
                    # scan's best, would hold her elbow back from it; and her forearm's turn may follow faster and further)
                    if EP9_.get("dps"):
                        swd9_ = EP9_["dps"]
                    if EP9_.get("acc_dps2"):
                        _SWIVEL_ACC[(id(fl), "ht", fn, fs)] = EP9_["acc_dps2"]
                    if EP9_.get("twist") and ts9_ is not None and (len(ts9_) < 3 or ts9_[2] != "return"):
                        ts9_ = (EP9_["twist"][0], EP9_["twist"][1], "solve")
        RS9s_ = (AS9_ or {}).get("roll_soft") if (AS9_ and tc9_ is not None) else None
        if RS9s_ and RS9s_.get("counts", [3.5, 6.0])[0] <= tc9_ <= RS9s_.get("counts", [3.5, 6.0])[1] and (ts9_ is None or len(ts9_) < 3 or ts9_[2] == "solve"):
            _ROLL_SOFT[(id(fl), "ht", fn, fs)] = (t, RS9s_)
            if ts9_ is not None:
                ts9_ = (max(ts9_[0], RS9s_.get("range", 120.0)), ts9_[1], "solve")
            holds_ += " rsoft"
        else:
            _ROLL_SOFT.pop((id(fl), "ht", fn, fs), None)
        RR9c_ = (AS9_ or {}).get("roll_rule") if AS9_ else ((HT.get("tuck_palms") or {}).get("arm_solve") or {}).get("roll_rule") if pair == "main" else None
        if RR9c_:
            _ROLL_RULE[(id(fl), "ht", fn, fs)] = (t, RR9c_)
        else:
            _ROLL_RULE.pop((id(fl), "ht", fn, fs), None)
        if rlt9_ is not None and ts9_ is not None:
            # (stage 3s: through the release her forearm's twist steered by the release chain (in the rig's convention), the nearest value modulo
            # 360, so her wrist set by the chain on it reads as the chain has it)
            tp9r2_ = _TWIST_PREV.get(((id(fl), "ht", fn, fs), "tw"))
            if tp9r2_ is not None and 0.0 < t - tp9r2_[0] <= 0.05:
                rlt9_ = tp9r2_[1] + ((rlt9_ - tp9r2_[1] + 180.0) % 360.0 - 180.0)
            ts9_ = (140.0, 600.0, "target", max(-140.0, min(140.0, rlt9_)))
            holds_ += " reltw"
        EO9_ = (AS9_ or {}).get("elbow_out") if (AS9_ and tc9_ is not None) else None
        if EO9_ and _ELBOW_TGT.get((id(fl), "ht", fn, fs)) is None:
            # (stage 3s, human interventions 66: through a tuck's turn her elbow goes OUT, to her side away from her body; where no path steers
            # it, her arm solve's swing is drawn toward a point out from her shoulder along her own side (raised up_deg), by weight, eased in
            # and out over ramp counts; the arm solve's own nearest swing took it across her body (S3.2's played elbow -0.43 of her upper arm
            # to her side through the turn against the dance's own +0.27))
            C9o_ = EO9_.get("counts", [3.5, 6.0]); r9o_ = EO9_.get("ramp", 0.25)
            w9o_ = DS.smoother((tc9_ - C9o_[0]) / max(1e-6, r9o_)) * (1.0 - DS.smoother((tc9_ - (C9o_[1] - r9o_)) / max(1e-6, r9o_)))
            if w9o_ > 1e-4:
                sh9o_ = Bf.head(f"{fs}Arm"); nk9o_ = Bf.head("Neck")
                lat9o_ = sh9o_ - nk9o_
                lat9o_.z = 0.0
                if lat9o_.length > 1e-6:
                    lu9o_ = (Bf.tail(f"{fs}Arm") - sh9o_).length
                    up9o_ = math.radians(EO9_.get("up_deg", 20.0))
                    pt9o_ = sh9o_ + lat9o_.normalized() * (lu9o_ * math.cos(up9o_)) + Vector((0.0, 0.0, lu9o_ * math.sin(up9o_)))
                    _ELBOW_TGT[(id(fl), "ht", fn, fs)] = (t, pt9o_, EO9_.get("weight", 0.7) * w9o_)
                    holds_ += " eout %.2f" % w9o_
        Hb_gt0_ = Hb        # (stage 6: the table's hand for her, before the grip turns it)
        lk9g_ = ((Hn @ rlk9_) if rlk9_ is not None else None)
        GT9_ = HT.get("grip_turn")
        ref9_ = None
        if GT9_ and GT9_.get("on") and GT9_.get("his_ref_arm"):
            # (stage 6 step 4: his side of the hold reads her arm as the table had it, before the grip turns her hand: the next frame's search
            # for his hand (prev_forearm), the drop (her forearm's slope, her wrist's excess) and the angle's wrist_back read her played arm, and
            # E9's turned arm moved his hand 1 to 5 mm at the knuckles, his elbow's swing a 5-degree step (5.8 to 11.6 mm), his shoulder 1 to 10
            # degrees past its external rotation (lead0 Left at 171, 113 to 130 frames). Her arm solved here to the table's own hand on its own
            # state key (ht0), as the table without the turn solved it (no joint cost of hers, the swing rate before her_joint_cost's), read, and
            # put back)
            kR9_ = (id(fl), "ht0", fn, fs); kH9r_ = (id(fl), "ht", fn, fs)
            for d9r_ in ("_ELBOW_TGT", "_SWIVEL_EASE", "_SWIVEL_ACC", "_ROLL_SOFT", "_ROLL_RULE"):
                g9r_ = globals()[d9r_]
                if kH9r_ in g9r_:
                    g9r_[kR9_] = g9r_[kH9r_]
                else:
                    g9r_.pop(kR9_, None)
            BB9r_ = [DB.bn(f"{fs}{b_}") for b_ in ("Arm", "ForeArm", "Hand")]
            bs9r_ = {b_: Bf.basis[b_].copy() for b_ in BB9r_}
            sa9r_ = _gt_snap_all(Bf) if GT9_.get("ref_snap_all") else None      # (stage 6 step 6: everything the reference solve can write)
            ap9r_, jl9r_ = _AVOID_PEN[0], _JOINT_LAST[0]
            _arm_back(Bf, fs, (Hb_gt0_, Hb_gt0_.translation.copy(), kf_[2], kf_[3], kf_[4], (0.0, 0.0, 0.0)), "limit", 0.0, (kR9_, t, swd9_, rb9_),
                      twist_search=ts9_, lim_override=lo9_, avoid=av9_, sw_max_steps=sws9_, look=lk9g_, joints_who=None)
            if HT.get("twist") and not HT.get("twist_debug_off_her"):
                _ht_twist(Bf, fs, HT["twist"] * w_her)
            v9r_ = Bf.head(f"{fs}Hand") - Bf.head(f"{fs}ForeArm")
            f9r_, d9r_, _r9r = Bf.wrist_angles(fs)
            ref9_ = {"fa": v9r_.normalized(), "w": Bf.head(f"{fs}Hand").copy(),
                     "sl": math.degrees(math.asin(max(-1.0, min(1.0, v9r_.z / max(v9r_.length, 1e-9))))),
                     "ew": max(0.0, f9r_ - DB.WRIST["flex"], -f9r_ - DB.WRIST["ext"]) + max(0.0, d9r_ - DB.WRIST["rad"], -d9r_ - DB.WRIST["uln"])}
            if GT9_.get("meet_ref"):
                # (stage 6 step 6, meet_ref: her hand as the table had it, for the cup's meeting in the last pass (cup_meet), which read her
                # turned hand's fingers and moved his: lead6 1.07 mm at 1800 in E22, follow0's turn 1799-1815)
                fl.__dict__.setdefault("_gt_ref_hand", {})[(fn, fs)] = (t, Bf.M(f"{fs}Hand").copy())
            for b_, m_ in bs9r_.items():
                Bf.basis[b_] = m_
            Bf._dirty(BB9r_[0])
            _AVOID_PEN[0], _JOINT_LAST[0] = ap9r_, jl9r_
            if sa9r_ is not None:
                _gt_restore_all(Bf, sa9r_, keep_key=kR9_)
        gt9_ = None
        jw9_ = None
        HJ9_ = (GT9_ or {}).get("her_joint_cost")
        if HJ9_ and HJ9_.get("on", True) and (not HJ9_.get("pairs") or f"{ln}/{fn}" in HJ9_["pairs"]) and \
                not any(sk_[0] == ln and sk_[1] == fn and sk_[2] <= fr_ <= sk_[3] for sk_ in (GT9_.get("skip") or [])):
            # (stage 6, B: her elbow's swing scored by the joint check of record, as his is by his_joint_cost; faster and wider where set;
            # never in a pinned span (beat 60's D29))
            jw9_ = ("her", HJ9_)
            swd9_ = max(swd9_, HJ9_.get("swivel_dps", swd9_))
            sws9_ = max(sws9_, int(HJ9_.get("swivel_max_deg", 5.0 * sws9_) // 5))
        if GT9_ and GT9_.get("on"):
            Hb, lk9g_, gt9_ = _grip_turn(fl, k, t, B, ls, Bf, fs, Hb, lk9g_, {"kf": kf_, "sw": ((id(fl), "ht", fn, fs), t, swd9_, rb9_), "ts": ts9_, "lo": lo9_,
                                         "av": av9_, "sws": sws9_, "jw": jw9_, "jh": (J.get("hers") if isinstance(J, dict) else None), "tw": ((HT["twist"] * w_her) if (HT.get("twist") and not HT.get("twist_debug_off_her")) else None),
                                         "rel": _gt_rel_mark(holds_)}, GT9_)
        _arm_back(Bf, fs, (Hb, Hb.translation.copy(), kf_[2], kf_[3], kf_[4], (0.0, 0.0, 0.0)), "limit", 0.0, ((id(fl), "ht", fn, fs), t, swd9_, rb9_),
                  twist_search=ts9_, lim_override=lo9_, avoid=av9_, sw_max_steps=sws9_, look=lk9g_, joints_who=jw9_)
        fl.__dict__.setdefault("_ht_fa_played", {})[k] = (t, Bf.M(f"{fs}ForeArm").to_3x3().normalized())
        if os.environ.get("HTDBG") == f"{fn}:{fs}" and getattr(fl, "_mesh_hold", False):
            print(f"HTDBG {fr_} tw {tw:.3f} her elbow before {tuple(round(100 * x, 1) for x in _e0)} after {tuple(round(100 * x, 1) for x in Bf.head(f'{fs}ForeArm'))} wrist move {100 * (Hb.translation - Hf.translation).length:.2f} cm, wrist angles {tuple(round(x, 1) for x in Bf.wrist_angles(fs))}", flush=True)
        if HT.get("twist"):
            if HT.get("twist_debug_off_her"):
                pass        # (stage 3g debug: her forearm's twist left out)
            else:
                _ht_twist(Bf, fs, HT["twist"] * w_her)
        if FM_:
            cu9_ = DS.smoother(max(0.0, (w_set - FM_["settle_split"]) / (1.0 - FM_["settle_split"]))) if FM_.get("settle_split") else w_set
            fingers(fd, fn, "hers", w_her * min(1.0, 1.0 - gp9_ + max(pcw9_, pew9_)), FM_.get("open", 0.3) + (1.0 - FM_.get("open", 0.3)) * cu9_ if max(pcw9_, pew9_) <= 0.0 else None)
        else:
            fingers(fd, fn, "hers", tw)
        if gt9_ is not None and os.environ.get("GT_BISECT") != "noafter":
            _gt_after(fl, k, t, B, ls, Bf, fs, gt9_)
        miss = (Bf.head(f"{fs}Hand") - Hb.translation).length
        if gt9_ is not None:
            # (stage 6: how far her hand as played is from the turned hand the grip asked for: the arm solve's reach)
            gt9_["miss_mm"] = round(1000.0 * miss, 1)
            gt9_["miss_deg"] = round(math.degrees(Bf.M(f"{fs}Hand").to_quaternion().rotation_difference(Hb.to_quaternion()).angle), 1)
        lag_ = (want_ - Hb_gt0_.translation).length
        if os.environ.get("LAGDBG") and k[0] == os.environ["LAGDBG"].split(":")[0] and k[2] == os.environ["LAGDBG"].split(":")[1] and k[1] == "Left" and int(os.environ["LAGDBG"].split(":")[2]) <= fr_ <= int(os.environ["LAGDBG"].split(":")[3]):
            print("LAGDBG", fr_, "final lag mm %.2f miss mm %.2f" % (1000 * lag_, 1000 * miss), flush=True)
        lv9_ = want_ - Hb_gt0_.translation
        KLp9_ = ((FM_ or {}).get("clear") or {}).get("keep_lagl_pairs") or {}
        kb9_ = KLp9_.get(f"{ln}/{fn}/{pair}")
        if kb9_ and kb9_[0] <= fl.grid.beat_at(t) <= kb9_[1]:
            # (stage 3p: her lag across measured without the keep-off's own push: at 192's start (3838 to 3858) the keep-off held her
            # 2.1 cm off, that push counted as her lag, the keep-off stayed while she "lagged", and the settle never came: her palm 11.7 to
            # 13.2 mm into his index for 17 frames)
            lv9_ = lv9_ + kv9_
        lagl9_ = Vector((lv9_.x, lv9_.y, 0.0)).length      # (stage 3h: her lag across, not up or down)
        drop_ = 0.0
        ew9_, sl9_, sl09_, slh9_, sl0h9_ = 0.0, None, None, None, None
        if AN_ and AN_.get("slope_fb"):
            # (the forearms' slope as solved, both of them, against the angle the closeness asks: the drop for the next frame)
            def slope_(Bd, sd):
                v9 = Bd.head(f"{sd}Hand") - Bd.head(f"{sd}ForeArm")
                return math.degrees(math.asin(max(-1.0, min(1.0, v9.z / max(v9.length, 1e-9)))))
            slf9r_ = ref9_["sl"] if ref9_ is not None else slope_(Bf, fs)     # (stage 6 step 4: her arm as the table had it, with his_ref_arm)
            sl_ = slope_(B, ls) if AN_.get("his_only") else 0.5 * (slope_(B, ls) + slf9r_)
            slh_ = slf9r_
            aw9_ = s_ * w_set * (1.0 - gp9_)
            if HT.get("angle_table") and HT.get("per_couple") and D9_ is not None:
                aw9_ = aw_          # (stage 3e: the arms slope by the same weight the hands angle by)
                if (HT.get("angle_table") or {}).get("follow_slope"):
                    aw9_ = max(awT_, aw_ if sw9_ > 0.0 else 0.0)   # (the arms by the closeness; the hands follow the arms)
            want9_ = -AN_["deg"] * aw9_
            if AN_.get("relative"):
                # (the angle from the forearms as the dance has them, not from level: at stretch, or letting go, nothing is lowered)
                want9_ = sl0_ - AN_["deg"] * aw9_
            d0_ = ps_.get("drop", 0.0) if ps_ is not None else 0.0
            step_ = AN_.get("gain_m_per_deg", 0.004) * (sl_ - want9_)
            if AN_.get("wrist_guard"):
                # (the wrists first: either wrist past its limit as solved pushes the hands back up)
                def exw_(Bd, sd):
                    f9, d9, _r9 = Bd.wrist_angles(sd)
                    return max(0.0, f9 - DB.WRIST["flex"], -f9 - DB.WRIST["ext"]) + max(0.0, d9 - DB.WRIST["rad"], -d9 - DB.WRIST["uln"])
                ew_ = exw_(B, ls) + (ref9_["ew"] if ref9_ is not None else exw_(Bf, fs))
                step_ -= AN_["wrist_guard"] * ew_
                ew9_ = ew_
            mx9_ = AN_.get("drop_mps", 0.2) * dt
            drop_ = min(AN_.get("drop_max_m", 0.18), max(0.0, d0_ + max(-mx9_, min(mx9_, step_))))
            sl9_, sl09_ = sl_, (sl0_ if AN_.get("relative") else 0.0)
            slh9_, sl0h9_ = slh_, (sl0h_ if AN_.get("relative") else 0.0)
        st[k] = {"t": t, "s": s_, "mi": mi_, "yaw": yaw, "pitch": pitch, "off": off.copy(), "px": px_, "lag": (max(0.0, lag_ - kp9_) if (FM_ and (FM_.get("clear") or {}).get("keep_lag")) else lag_), "lagl": lagl9_, "qoff": qo_, "w_set": w_set, "w_her": w_her, "dlw": dlw_.copy(), "drop": drop_,
                 "fa_l": (B.head(f"{ls}Hand") - B.head(f"{ls}ForeArm")).normalized(), "fa_f": (ref9_["fa"].copy() if ref9_ is not None else (Bf.head(f"{fs}Hand") - Bf.head(f"{fs}ForeArm")).normalized()),
                 "w_l": B.head(f"{ls}Hand").copy(), "w_f": (ref9_["w"].copy() if ref9_ is not None else Bf.head(f"{fs}Hand").copy()),
                 "formed": (px_ >= 0.99 and w_set >= 0.99) or bool(ps_ is not None and ps_.get("formed") and wc >= 0.98), "formI": fI9_, "rel": rel9_, "aw": aw_, "ew": ew9_, "sl": sl9_, "sl0": sl09_, "slh": slh9_, "sl0h": sl0h9_, "clr": clr9_, "yT": yT9s_, "tw9": tw, **((fl.__dict__.get("_ht_pv_st") or {}).get(k) or {}), "chlt": (t if (chu9_ or 0.0) > 0.0 else (ps_.get("chlt") if ps_ is not None else None)), "chu": (chu9_ if chu9_ is not None else 0.0), "chs": s_, "chzin": ((fl.__dict__.get("_ht_chain_st") or {}).get(k) or {}).get("chzin", False) if chu9_ is not None else False}
        if gt9_ is not None and (GT9_ or {}).get("meet_ref_any"):
            # (stage 6 step 10, E26: her hand moved by the grip turn at all this frame, for the cup's meeting (meet_ref): at e 3808 a turn
            # under a twentieth of a degree (recorded as 0.0) moved her fingers 0.01 mm, no gt_off was set, and cup_meet read her played
            # hand: lead0 0.0111 mm (part 19's F))
            st[k]["gt_moved"] = ((Hb.translation - Hb_gt0_.translation).length + Hb.to_quaternion().rotation_difference(Hb_gt0_.to_quaternion()).angle) > 1e-12
        if gt9_ is not None and abs(gt9_.get("b", 0.0)) > 1e-6:
            # (stage 6: the table's hand as the grip turned it, for the ease-out if the table lets go next frame: the table's own offset and
            # turn carried by the grip's turn, so with no turn the ease-out is the table's own)
            qY9_ = Hb.to_quaternion() @ Hb_gt0_.to_quaternion().inverted()
            st[k]["gt_off"] = off + (Hb.translation - Hb_gt0_.translation)
            st[k]["gt_qoff"] = (qY9_ @ qo_) if qo_ is not None else None
        fa1, da1, _r1 = B.wrist_angles(ls)
        fa2, da2, _r2 = Bf.wrist_angles(fs)
        ld.state[f"wrist_own_{ls}"] = t
        fd.state[f"wrist_own_{fs}"] = t
        if os.environ.get("HTREL") == f"{ln}/{fn}" and getattr(fl, "_mesh_hold", False):
            # (stage 3g debug: her hand in his as the table leaves them)
            q9d_ = (B.M(f"{ls}Hand").to_quaternion().inverted() @ Bf.M(f"{fs}Hand").to_quaternion())
            print(f"HTREL2 {fr_} his_dev_deg {math.degrees(Hn.to_quaternion().rotation_difference(B.M(f'{ls}Hand').to_quaternion()).angle):.2f} her_dev_deg {math.degrees(Hb.to_quaternion().rotation_difference(Bf.M(f'{fs}Hand').to_quaternion()).angle):.2f} tg_vs_hb_deg {math.degrees(Tg.to_quaternion().rotation_difference(Hb.to_quaternion()).angle):.2f}", flush=True)
            print(f"HTREL {fr_} {ls}/{fs} rel_q {tuple(round(x, 4) for x in q9d_)} miss_mm {1000 * (Bf.head(f'{fs}Hand') - Hb.translation).length:.2f} Rel_q {tuple(round(x, 4) for x in Rel.to_quaternion())} s {s_:.4f} gp {gp9_:.4f} holds {holds_} qo {tuple(round(x, 4) for x in qo_) if qo_ is not None else None}", flush=True)
        rep_.setdefault(f"{ln}:{ls}/{fn}:{fs}", {})[fr_] = {"w": round(tw, 3), "s": round(s_, 3), "mi": round(mi_, 3), "yaw": round(yaw, 1), "pitch": round(pitch, 1),
                                                         "his_wrist": [round(fa1, 1), round(da1, 1), round(_r1, 1)], "her_wrist": [round(fa2, 1), round(da2, 1), round(_r2, 1)], "arm_diag": _ARM_DIAG.get(((id(fl), "ht", fn, fs))),
                                                         "roll": ((_ROLL_DIAG.get((id(fl), "ht", fn, fs)) or (None,))[1:] if abs(((_ROLL_DIAG.get((id(fl), "ht", fn, fs)) or (-1.0,))[0]) - t) < 1e-6 else None),
                                                         "fa_zero": ((_FA_ZERO.get((id(fl), "ht", fn, fs)) or (None, None))[1] if abs(((_FA_ZERO.get((id(fl), "ht", fn, fs)) or (-1.0, None))[0]) - t) < 1e-6 else None),
                                                         "miss_mm": round(1000 * miss, 2), "off_cm": round(100 * off.length, 1), "near": round(px_, 3), "gap_cm": round(100 * gap_, 1),
                                                         "w_his": round(w_his, 3), "w_her": round(w_her, 3), "w_set": round(w_set, 3), "holds": holds_, "aw": round(aw_, 3), "chain_u": (round(chu9_, 3) if chu9_ is not None else None), "clr": round(clr9_, 3), "keep_cm": round(100 * kp9_, 2), "carry": round(cw9_, 3), "palms": round(gp9_, 3), "pivot_deg": round(math.degrees(th9_), 1), "mark": (mk_["kind"] if (HT.get("per_couple") and mk_ is not None) else None), "lag_cm": round(100 * lag_, 2), "dlw_cm": [round(100 * x, 1) for x in dlw_], "drop_cm": round(100 * dz_, 1), "pitch0": round(pit0_, 1), "slope": round(sl_, 1) if (AN_ and AN_.get("slope_fb")) else None, "slope_hers": round(slh_, 1) if (AN_ and AN_.get("slope_fb")) else None,
                                                         "arr": round(arr_, 3) if FM_ else None, "lag_prev_cm": round(100 * ps_.get("lag", 0.0), 2) if ps_ is not None else None}
        if gt9_ is not None:
            rep_[f"{ln}:{ls}/{fn}:{fs}"][fr_]["gt"] = gt9_      # (stage 6: the grip's turn this frame, in table_hold.json)
        ga2_ = fl.__dict__.setdefault("_grip_arms", {})
        ga2_[(ln, ls)] = t
        ga2_[(fn, fs)] = t
    for k in list(st):
        if k not in seen:
            if not (0.0 < t - st[k]["t"] <= 0.05) or not _ht_ease_out(fl, k, st[k], t, HT):
                st.pop(k, None)
    # (fingers the table held, let go this frame or before: back to the dance's own no faster than finger_dps)
    fp_ = fl.__dict__.setdefault("_ht_fing", {})
    mx_ = math.radians(HT.get("finger_dps", 300.0)) / fl.fps
    for (nm_, bb), pv in list(fp_.items()):
        if pv[0] == t:
            continue
        if not (0.0 < t - pv[0] <= 0.05) or nm_ not in D:
            fp_.pop((nm_, bb), None)
            continue
        Bd = D[nm_].body
        m0 = Bd.basis[bb]
        qc = m0.to_quaternion()
        ang = pv[1].rotation_difference(qc).angle
        if ang <= mx_:
            fp_.pop((nm_, bb), None)
            continue
        qn = pv[1].slerp(qc, mx_ / ang)
        m = qn.to_matrix().to_4x4()
        m.translation = m0.translation
        Bd.basis[bb] = m
        Bd._dirty(bb)
        fp_[(nm_, bb)] = (t, qn.copy())


def _ht_clear_of(B, ls, Bf, fs, m, ex, side=None, passes=3, Mx=None, heel=False):
    """stage 3p: how far to move her hand (whole, fingers with it) so her palm point, knuckles and finger joints are at least m from his
    finger bones and m + ex from his palm's heel and thumb base (bone to bone, as own_apart measures): pushed along the line between the
    nearest points, bent toward side (his palm's normal toward where the table holds her hand) so she clears on that side; a few passes"""
    fg_ = ("Thumb", "Index", "Middle", "Ring", "Pinky")
    segs_ = []
    for g in fg_:
        ch = [f"{ls}Hand{g}{i}" for i in (1, 2, 3)]
        pts = [B.head(ch[0]), B.head(ch[1]), B.head(ch[2]), B.tail(ch[2])]
        segs_ += [(a_, b_, 0.0) for a_, b_ in zip(pts[:-1], pts[1:])]
        segs_.append((B.head(f"{ls}Hand"), B.head(ch[0]), ex))
    segs_.append((B.head(f"{ls}HandThumb1"), B.head(f"{ls}HandThumb2"), ex))
    pf_ = [Bf.palm_point(fs, 0.0)]
    for g in fg_:
        ch = [f"{fs}Hand{g}{i}" for i in (1, 2, 3)]
        pf_ += [Bf.head(ch[1]), Bf.head(ch[2]), Bf.tail(ch[2])]
        if g != "Thumb":
            pf_ += [Bf.head(ch[0]), 0.5 * (Bf.head(f"{fs}Hand") + Bf.head(ch[0]))]
    if heel:
        # (stage 3q: her palm's heel too, from her wrist to her palm's middle: at S3.2a's 1300 his middle fingertip went 20.9 mm into
        # the heel of her palm, where none of the points above were)
        w0_ = Bf.head(f"{fs}Hand"); c0_ = Bf.palm_point(fs, 0.0)
        pf_ += [w0_ + (c0_ - w0_) * a_ for a_ in (0.0, 0.33, 0.66)]
    if Mx is not None:
        pf_ = [Mx @ P_ for P_ in pf_]       # (stage 3q: her hand where it's played, not where the dance has it)
    d_ = Vector((0.0, 0.0, 0.0))
    for _p in range(passes):
        best_ = None
        for P0 in pf_:
            P = P0 + d_
            for A_, B_, e_ in segs_:
                ab = B_ - A_
                u = max(0.0, min(1.0, (P - A_).dot(ab) / max(ab.dot(ab), 1e-12)))
                v = P - (A_ + ab * u)
                dfc = m + e_ - v.length
                if best_ is None or dfc > best_[0]:
                    best_ = (dfc, v)
        if best_ is None or best_[0] <= 1e-4:
            break
        vh_ = best_[1].normalized() if best_[1].length > 1e-6 else (side if side is not None else Vector((0.0, 0.0, 1.0)))
        u_ = (vh_ + side).normalized() if (side is not None and (vh_ + side).length > 1e-6) else vh_
        d_ = d_ + u_ * (best_[0] / max(0.3, u_.dot(vh_)))
    return d_


def own_apart(fl, t, conn):
    """Stage 3i: the dance's own contacts where the table doesn't hold the hands (its weight under table_below, or none): never through,
    never sandwiched, never over, nobody grabbing hold, whether or not the table holds them. Her hand is kept off his: her palm's point,
    her knuckles and her finger joints at least m from his finger bones, and m + heel_extra_m from his palm's heel and wrist (his Hand
    bone from his wrist joint to each finger's base, and his thumb's base bone), pushed off along the line between their nearest points;
    the push comes and goes no faster than rate_mps; her arm brought to her hand. Not in a whip's hold (its own grip)."""
    HT = (GRIP or {}).get("hold_table") or {}
    OA = HT.get("own_apart")
    if not OA or (not conn and not OA.get("table_pairs")):
        return
    D = fl.dancers
    st = fl.__dict__.setdefault("_own_apart", {})
    rep_ = fl.report.setdefault("own_apart", {})
    rth_ = fl.report.get("table_hold", {})
    fr_ = int(round(t * fl.fps))
    fg_ = ("Thumb", "Index", "Middle", "Ring", "Pinky")
    seen_ = set()
    cps_ = []
    for L, w in conn:
        if L.kind != "hand" or w <= 1e-3 or L.lead not in D or L.follow not in D:
            continue
        if OA.get("all_sides"):
            # (every side pairing of a couple holding hands at all this frame: their other hands too, linked or not; verse3's right hands
            # met at 4164 to 4171 with no link between them)
            for s1_ in ("Left", "Right"):
                for s2_ in ("Left", "Right"):
                    if (L.lead, s1_, L.follow, s2_) not in cps_:
                        cps_.append((L.lead, s1_, L.follow, s2_))
        elif (L.lead, L.lside, L.follow, L.fside) not in cps_:
            cps_.append((L.lead, L.lside, L.follow, L.fside))
    if OA.get("table_pairs"):
        # (stage 3i: also every couple the table has held at all in this span, linked this frame or not: at verse3 4085 to 4165 lead1's
        # and follow3's hands met, her palm 10 to 13 mm into his index, with no link between them)
        for kk_ in list(rth_):
            a_, b_ = kk_.split("/")
            ln_, fn_ = a_.split(":")[0], b_.split(":")[0]
            if ln_ not in D or fn_ not in D:
                continue
            for s1_ in ("Left", "Right"):
                for s2_ in ("Left", "Right"):
                    if (ln_, s1_, fn_, s2_) not in cps_:
                        cps_.append((ln_, s1_, fn_, s2_))
    FD_ = OA.get("fade")
    if FD_:
        # (stage 3j: every pairing seen in this span stays in the list, so a push never vanishes in a frame when a link drops)
        mem_ = fl.__dict__.setdefault("_own_apart_pairs", set())
        mem_.update(cps_)
        cps_ = sorted(mem_)
    for k in cps_:
        ln, ls, fn, fs = k
        if (B0_ := D[ln].body) is None:
            continue
        OAk_ = OA
        ovk_ = (OA.get("pairs") or {}).get(f"{ln}:{ls}/{fn}:{fs}")
        bts_ = (ovk_ or {}).get("beats") or []
        bts_ = [bts_] if (bts_ and isinstance(bts_[0], (int, float))) else bts_     # (one range, or a list of them)
        # (stage 3q: a range may be a dict with its own settings, {"range": [b0, b1], ...}, over the pairing's: 1926's push its own,
        # 137's NE's)
        rov_ = None
        for bb_ in bts_:
            if isinstance(bb_, dict) and bb_["range"][0] <= fl.grid.beat_at(t) <= bb_["range"][1]:
                rov_ = {kk_: vv_ for kk_, vv_ in bb_.items() if kk_ != "range"}
        bts_ = [(bb_["range"] if isinstance(bb_, dict) else bb_) for bb_ in bts_]
        if ovk_ and any(b0_ <= fl.grid.beat_at(t) <= b1_ for b0_, b1_ in bts_):
            # (stage 3n: a pairing's own distance and push rate between these beats: S3.2's free hands (his right, her left) passed
            # through each other at 1266 to 1267, her hand swinging 6 to 7 cm a frame in the turn, the push at 0.3 m/s too slow to keep up)
            OAk_ = dict(OA, **{kk_: vv_ for kk_, vv_ in ovk_.items() if kk_ != "beats"})
            if rov_:
                OAk_ = dict(OAk_, **rov_)
        fa_ = 1.0
        dh_ = (B0_.head(f"{ls}Hand") - D[fn].body.head(f"{fs}Hand")).length
        nm_ = OA.get("near_m", 0.3)
        if dh_ > nm_:
            if not (FD_ and k in st):
                continue
            fa_ = 0.0
        elif FD_:
            fa_ *= 1.0 - DS.smoother((dh_ - 0.8 * nm_) / (0.2 * nm_))
        if fl._whip_pairs and (ln, fn) in fl._whip_pairs and fl._pose_w(fl._whip_pairs[(ln, fn)], t, half=0.8) > 1e-3:
            if not (FD_ and k in st):
                continue
            fa_ = 0.0
        tw_ = ((rth_.get(f"{ln}:{ls}/{fn}:{fs}") or {}).get(fr_) or {}).get("w", 0.0) or 0.0
        if tw_ >= OAk_.get("table_below", 0.5):     # (stage 3o: a pairing's own, between its beats: 3842's hold letting go at 0.34)
            if not FD_:
                st.pop(k, None)
                continue
            if k not in st:
                continue
            fa_ = 0.0
        elif FD_:
            # (stage 3j: the push fades as the table takes the hands, instead of stopping when it reaches table_below)
            fa_ *= 1.0 - DS.smoother(tw_ / OAk_.get("table_below", 0.5))
        seen_.add(k)
        B, Bf = D[ln].body, D[fn].body
        segs_ = []
        for g in fg_:
            ch = [f"{ls}Hand{g}{i}" for i in (1, 2, 3)]
            pts = [B.head(ch[0]), B.head(ch[1]), B.head(ch[2]), B.tail(ch[2])]
            segs_ += [(a_, b_, 0.0) for a_, b_ in zip(pts[:-1], pts[1:])]
            segs_.append((B.head(f"{ls}Hand"), B.head(ch[0]), OAk_.get("heel_extra_m", 0.012)))
        segs_.append((B.head(f"{ls}HandThumb1"), B.head(f"{ls}HandThumb2"), OAk_.get("heel_extra_m", 0.012)))
        pf_ = [Bf.palm_point(fs, 0.0)]
        for g in fg_:
            ch = [f"{fs}Hand{g}{i}" for i in (1, 2, 3)]
            pf_ += [Bf.head(ch[1]), Bf.head(ch[2]), Bf.tail(ch[2])]
            if g != "Thumb":
                pf_ += [Bf.head(ch[0]), 0.5 * (Bf.head(f"{fs}Hand") + Bf.head(ch[0]))]
        best_ = None
        for P in pf_:
            for A_, B_, ex_ in segs_:
                ab = B_ - A_
                u = max(0.0, min(1.0, (P - A_).dot(ab) / max(ab.dot(ab), 1e-12)))
                v = P - (A_ + ab * u)
                dfc = OAk_.get("m", 0.022) + ex_ - v.length
                if best_ is None or dfc > best_[0]:
                    best_ = (dfc, v)
        want_ = Vector((0.0, 0.0, 0.0))
        if best_ is not None and best_[0] > 0.0:
            want_ = (best_[1].normalized() if best_[1].length > 1e-6 else Vector((0.0, 0.0, 1.0))) * best_[0]
        want_ = want_ * fa_
        if OAk_.get("keep_dir") and best_ is not None:
            # (stage 3p: the push keeps the direction it started with, so her hand stays on its own side of his as it passes: pushed along
            # the line between their nearest points, at 1926 to 1927 it flipped to his other side as her hand swung through, and a
            # stronger push brought them closer)
            KD_ = fl.__dict__.setdefault("_own_apart_dir", {})
            kd0_ = KD_.get(k)
            if kd0_ is not None and not (0.0 < t - kd0_[0] <= 0.05):
                kd0_ = None
            if want_.length > 1e-6:
                d0_ = kd0_[1] if (kd0_ is not None and kd0_[1] is not None) else want_.normalized()
                vh_ = best_[1].normalized() if best_[1].length > 1e-6 else d0_
                want_ = d0_ * (want_.length / max(0.3, d0_.dot(vh_)))
                KD_[k] = (t, d0_)
            else:
                KD_[k] = (t, kd0_[1] if kd0_ is not None else None)
        ps_ = st.get(k)
        prev_ = ps_[1] if (ps_ is not None and 0.0 < t - ps_[0] <= 0.05) else Vector((0.0, 0.0, 0.0))
        dt_ = (t - ps_[0]) if (ps_ is not None and 0.0 < t - ps_[0] <= 0.05) else 1.0 / fl.fps
        # (the push itself: up to the deficit at once if it is growing, eased off no faster than rate_mps)
        if OA.get("rate_both"):
            # (stage 3i: the push comes and goes at no more than rate_mps, so the arm doesn't jump: pushed in full at once, every
            # follower near another's hand kinked)
            push_ = prev_ + (want_ - prev_) * min(1.0, OAk_.get("rate_mps", 0.4) * dt_ / max((want_ - prev_).length, 1e-9))
        else:
            push_ = want_ if want_.length >= prev_.length else prev_ + (want_ - prev_) * min(1.0, OAk_.get("rate_mps", 0.4) * dt_ / max((want_ - prev_).length, 1e-9))
        vel_ = (push_ - prev_) / max(dt_, 1e-6)
        if OAk_.get("acc_mps2"):
            # (stage 3j: the push's speed changes by no more than acc_mps2, so it eases in and out instead of starting at full rate)
            v0_ = ps_[2] if (ps_ is not None and len(ps_) > 2 and 0.0 < t - ps_[0] <= 0.05) else Vector((0.0, 0.0, 0.0))
            dv_ = vel_ - v0_
            mdv_ = OAk_["acc_mps2"] * dt_
            if dv_.length > mdv_:
                vel_ = v0_ + dv_ * (mdv_ / dv_.length)
            push_ = prev_ + vel_ * dt_
        st[k] = (t, push_.copy(), vel_.copy())
        if push_.length < 1e-5:
            continue

        def held_(nm, sd, lead_):
            # (a hand the table holds at 0.5 or more with another hand this frame)
            for kk_, rr_ in rth_.items():
                a_, b_ = kk_.split("/")
                if (a_ if lead_ else b_) == f"{nm}:{sd}" and ((rr_.get(fr_) or {}).get("w", 0.0) or 0.0) >= OA.get("table_below", 0.5):
                    return True
            return False
        hf_, hl_ = held_(fn, fs, False), held_(ln, ls, True)
        if hf_ and hl_:
            rep_.setdefault(f"{ln}:{ls}/{fn}:{fs}", {})[fr_] = {"skipped": "both hands held", "deficit_cm": round(100 * max(0.0, best_[0]), 2)}
            continue
        if hf_:
            # (her hand is held by his other hand: his free hand is moved off hers instead; verse3 4164 to 4171, his right hand on her
            # right, which his left holds)
            Hm_ = B.M(f"{ls}Hand").copy()
            Hm_.translation = Hm_.translation - push_
            kl_ = _keep_arms(D[ln])[ls]
            _arm_back(B, ls, (Hm_, Hm_.translation.copy(), kl_[2], kl_[3], kl_[4], (0.0, 0.0, 0.0)), OA.get("swivel", "limit"), 0.0, ((id(fl), "oa", ln, ls), t, HT.get("swivel_dps", 120.0)))
        else:
            Hb = Bf.M(f"{fs}Hand").copy()
            Hb.translation = Hb.translation + push_
            kf_ = _keep_arms(D[fn])[fs]
            _arm_back(Bf, fs, (Hb, Hb.translation.copy(), kf_[2], kf_[3], kf_[4], (0.0, 0.0, 0.0)), OA.get("swivel", "limit"), 0.0, ((id(fl), "oa", fn, fs), t, HT.get("swivel_dps", 120.0)))
        rep_.setdefault(f"{ln}:{ls}/{fn}:{fs}", {})[fr_] = {"push_cm": round(100 * push_.length, 2), "deficit_cm": round(100 * max(0.0, best_[0]), 2), "table_w": round(tw_, 3)}
    for k in list(st):
        if k not in seen_ and not (0.0 < t - st[k][0] <= 0.05):
            st.pop(k, None)


def _ht_ease_out(fl, k, ps_, t, HT):
    """after the table lets a hand go: her hand's offset from the dance's own back to what the dance (and the old seat) has now, no
    faster than her_rate_mps; True while it is still easing"""
    if ps_ is None or ps_.get("off") is None or not (0.0 < t - ps_["t"] <= 0.05):
        return False
    if ps_.get("gt_off") is not None:
        # (stage 6: the table let go of a hand the grip had turned: the ease-out from her hand as played)
        ps_ = dict(ps_, off=ps_["gt_off"], qoff=(ps_.get("gt_qoff") if ps_.get("gt_qoff") is not None else ps_.get("qoff")), gt_off=None, gt_qoff=None)
    ln, ls, fn, fs = k
    fd = fl.dancers.get(fn)
    if fd is None:
        return False
    Bf = fd.body
    pre_ = (getattr(fl, "_ht_pre", {}) or {}).get(fn, {}).get(fs)
    if pre_ is None:
        return False
    Wo = pre_.translation.copy()
    cur = Bf.head(f"{fs}Hand") - Wo
    dd = cur - ps_["off"]
    mxo = HT.get("her_rate_mps", 0.6) * (t - ps_["t"])
    qc_ = Bf.M(f"{fs}Hand").to_quaternion() @ pre_.to_quaternion().inverted()
    qo_ = qc_
    turn_left_ = False
    if HT.get("her_turn_dps") and ps_.get("qoff") is not None:
        mxr_ = math.radians(HT["her_turn_dps"]) * (t - ps_["t"])
        ang_ = ps_["qoff"].rotation_difference(qc_).angle
        if ang_ > mxr_ + 1e-4:
            qo_ = ps_["qoff"].slerp(qc_, mxr_ / ang_)
            turn_left_ = True
    if dd.length <= mxo + 1e-4 and not turn_left_:
        return False
    off = ps_["off"] + dd * (mxo / dd.length) if dd.length > mxo + 1e-4 else cur
    Hc = (qo_ @ pre_.to_quaternion()).to_matrix().to_4x4()
    Hc.translation = Wo + off
    kf_ = _keep_arms(fd)[fs]
    _arm_back(Bf, fs, (Hc, Hc.translation.copy(), kf_[2], kf_[3], kf_[4], (0.0, 0.0, 0.0)), "limit", 0.0, ((id(fl), "ht", fn, fs), t, HT.get("swivel_dps", 120.0)))
    rs_ = {}
    if (HT.get("form") or {}).get("clear"):
        # (stage 3g: easing out, the hold is no longer formed: a hold that forms again from here clears first, as a new one; carried,
        # S3.2's low hold after the tuck came back formed and his hand turned into hers in two frames)
        rs_ = {"formed": False, "clr": 0.0, "w_set": 0.0, "w_her": 0.0, "formI": None, "rel": False}
    fl._ht_state[k] = dict(ps_, t=t, off=off.copy(), qoff=qo_, **rs_)
    return True


def grip_hands(fl, t, conn):
    """The grip at each joined hand this frame (round 37, decisions 111), after the arms are solved on the grip's targets:
    his hand a cup; her hand seated on it (her proximal phalanges over the ridge of his curled middle and ring fingers, her
    arm brought to it, the move eased and rate-limited); her fingers curled from the knuckles out until they rest on his
    fingers or palm; the grip's checks noted."""
    if GRIP is None:
        return
    D = fl.dancers
    jw = {}
    rtd_ = (GRIP.get("cup") or {}).get("raised_to_dance")
    raised_ = fl.report.setdefault("grip_raised_frames", {})
    rb_last_ = fl.__dict__.setdefault("_grip_rb_last", {})
    tkw_ = {}   # (tucks' raised hands, palm to palm, by their weight)
    for L, w in (conn or []):
        if L.kind != "hand" or w <= 1e-3 or L.lead not in D or L.follow not in D:
            continue
        k = (L.lead, L.lside, L.follow, L.fside)
        kd_ = getattr(fl, "_grip_kind", {}).get(k)
        kd_ = kd_ if kd_ is not None and abs(kd_[0] - t) < 1e-6 else None
        if rtd_:
            # (raised, the dance's own hands, as the arm solve's targets go back to them: round 37)
            rb_ = DS.smoother(min(1.0, float(np.clip(L.r(t)[0], 0.0, 1.0)) / rtd_))
            if kd_ is not None and kd_[1] == "uap" and (GRIP["cup"].get("uap")):
                # (round 39: an underarm pass's hand stays in the grip; between the two hooks her hand only keeps clear)
                rb_ = 0.0
                ub_ = DS.smoother((kd_[2] - 0.05) / 0.3) * (1.0 - DS.smoother((kd_[2] - 0.7) / 0.3))
                if w * ub_ > 1e-3:
                    tkw_[k] = (min(1.0, w) * ub_, "uap")
            elif kd_ is not None and kd_[1] == "tuck" and GRIP["cup"].get("tuck_turn"):
                rb_ = DS.smoother(kd_[3] / 0.35)
                tw_ = min(1.0, w) * DS.smoother((kd_[3] - 0.15) / 0.35)
                if tw_ > 1e-3:
                    tkw_[k] = (tw_, "tuck")
            if rb_ > 0.5 and w >= 0.999:
                raised_[f"{k[0]}:{k[1]}/{k[2]}:{k[3]}"] = raised_.get(f"{k[0]}:{k[1]}/{k[2]}:{k[3]}", 0) + 1
            rb_last_[k] = rb_
            if GRIP["cup"].get("raised_mode") != "pivot":
                w = w * (1.0 - rb_)
            if w <= 1e-3:
                continue
        jw[k] = max(jw.get(k, 0.0), min(1.0, w))
    Bc = fl.cfg["body"]
    r2 = 2.0 * GRIP["checks"]["finger_r_m"]
    st_ = getattr(fl, "_grip_prev", None)
    if st_ is None:
        st_ = fl._grip_prev = {}
    G0_ = GRIP["seat"]
    held_ = {(fn_, fs_) for (_l, _s, fn_, fs_) in jw}
    for (fn_, fs_), pv_ in list(st_.items()):
        # a hand let go: its move for the grip eased out at rate_mps, her arm brought to it
        swk_ = (id(fl), fn_, fs_)
        swp_ = _SWIVEL_PREV.get(swk_)
        sw_on_ = swp_ is not None and abs(swp_[1]) > 1e-3 and 0.0 < t - swp_[0] <= 0.05
        fg_ = getattr(fl, "_grip_fing", {}).get((fn_, fs_))
        fg_on_ = fg_ is not None and 0.0 < t - fg_[0] <= 0.05 and any(abs(v_) > 0.5 for v_ in fg_[1].values())
        if (fn_, fs_) in held_ or fn_ not in D or not (0.0 < t - pv_[0] <= 0.05) or \
                (pv_[1].length < 1e-5 and not sw_on_ and not fg_on_):
            continue
        mxs_ = G0_.get("rate_mps", 1.0) * (t - pv_[0])
        dlt_ = pv_[1] * max(0.0, 1.0 - mxs_ / pv_[1].length) if pv_[1].length > 1e-9 else Vector()
        if G0_.get("accel_mps2"):
            vl_ = fl.__dict__.setdefault("_grip_vel", {}).get((fn_, fs_))
            vl_ = vl_[1] if vl_ is not None and 0.0 < t - vl_[0] <= 0.05 else Vector()
            dlt_ = _ease_step(pv_[1], vl_, Vector(), mxs_, G0_["accel_mps2"] * (t - pv_[0]) ** 2)
            if dlt_.length < 2e-4:
                dlt_ = Vector()
        fl.__dict__.setdefault("_grip_vel", {})[(fn_, fs_)] = (t, dlt_ - pv_[1])
        fl.__dict__.setdefault("_grip_arms", {})[(fn_, fs_)] = t
        Bf_ = D[fn_].body
        st_[(fn_, fs_)] = (t, dlt_.copy())
        # (round 39: the move as it was applied, eased out, and no guard: guarded, a let-go hand fell behind the dance's own by
        # 6 cm and caught up in one frame)
        own_ = {f_: Bf_.head(f"{fs_}Hand") - (Bf_.head("Hips") if f_ == "hips" else Vector()) for f_ in ("world", "hips")}
        Hm_, W_, E0_, MA_, MF_, _w = _keep_arms(D[fn_])[fs_]
        Hm2_ = Hm_.copy()
        Hm2_.translation = Hm_.translation + dlt_
        _arm_back(Bf_, fs_, (Hm2_, W_ + dlt_, E0_, MA_, MF_, Bf_.wrist_angles(fs_)), GRIP.get("arm_swivel", True), GRIP.get("turn_hand_deg", 0.0),
                  (swk_, t, GRIP.get("swivel_dps", 120.0), True), turn_at_wrist=bool(GRIP.get("turn_at_wrist")))
        if fg_on_:
            # (round 38: her fingers back to the dance's own curl no faster than finger_dps: they snapped back in a
            # frame as a hand was let go)
            ms_ = GRIP["follow"].get("finger_dps", 300.0) * (t - fg_[0])
            nf2_ = {}
            for (f_, k_), v_ in fg_[1].items():
                nv_ = v_ - max(-ms_, min(ms_, v_))
                if abs(nv_) > 1e-6:
                    Bf_.flex(fs_, f_, k_, nv_)
                nf2_[(f_, k_)] = nv_
            fl._grip_fing[(fn_, fs_)] = (t, nf2_)
        if G0_.get("wrist_vmax_mps"):
            _grip_guard_store(fl, (fn_, fs_), t, Bf_, fs_, own_)
    if not jw:
        grip_tuck(fl, t, tkw_)
        return
    ga2_ = fl.__dict__.setdefault("_grip_arms", {})
    for (ln, ls, fn, fs) in jw:
        ga2_[(ln, ls)] = t
        ga2_[(fn, fs)] = t
    for E in fl._fs:
        # (round 41, part F: the inviting hand has the cup's shape before her hand is in it)
        if E["lead"] in D and E["t"][0] < t < E["t"][1]:
            c_ = fl.grid.beat_at(t - E["off"]) - E["b0"] + 1.0
            wi_ = DS.smoother((c_ - E["rel"][0]) / 0.5) * (1.0 - DS.smoother((c_ - E["take"][1] - 0.7) / 0.6))
            wl_ = max([v_ for k_, v_ in jw.items() if k_[0] == E["lead"] and k_[1] == "Left"] or [0.0])
            wt_ = max([v_[0] for k_, v_ in tkw_.items() if k_[0] == E["lead"] and k_[1] == "Left"] or [0.0])
            ex_ = max(0.0, wi_ - max(wl_, wt_))
            if ex_ > 1e-3:
                _set_fingers(D[E["lead"]], "Left", GRIP["lead"], ex_, fl.cfg["body"]["curl_lead_conn"])
    for (ln, ls, fn, fs), w in sorted(jw.items(), key=lambda kv: -kv[1]):
        ld, fd = D[ln], D[fn]
        B, Bf = ld.body, fd.body
        # his cup (a fixed shape, by the hand's weight on the connection; a little more open in an underarm pass where the
        # config gives it one)
        kl9_ = getattr(fl, "_grip_kind", {}).get((ln, ls, fn, fs))
        rl9_ = kl9_[2] if kl9_ is not None and abs(kl9_[0] - t) < 1e-6 else 0.0
        bl9_ = Bc["curl_lead_conn"] if ld.role == "lead" else Bc["curl_follow_conn"]
        sl9_ = (GRIP.get("cup") or {}).get("uap", {}).get("lead") if rl9_ > 0.0 else None
        if sl9_:
            _set_fingers(ld, ls, GRIP["lead"], w * (1.0 - rl9_), bl9_)
            _set_fingers(ld, ls, sl9_, w * rl9_, bl9_)
        else:
            _set_fingers(ld, ls, GRIP["lead"], w, bl9_)
        if GRIP["seat"].get("wrist_vmax_mps"):
            # (his wrist too no faster than wrist_vmax_mps from last frame where the grip's spread would take it past)
            wp_ = fl.__dict__.setdefault("_grip_wprev", {})
            for fr3_ in ("world", "hips"):
                o3_ = B.head("Hips") if fr3_ == "hips" else Vector()
                W1_ = B.head(f"{ls}Hand") - o3_
                pq_ = wp_.get((ln, ls, fr3_))
                if pq_ is not None and 0.0 < t - pq_[0] <= 0.05:
                    vm_ = GRIP["seat"]["wrist_vmax_mps"] * (t - pq_[0])
                    if GRIP["seat"].get("wrist_vmax_whip") and (ln, fn) in (fl._whip_pairs or {}) and fl._pose_w(fl._whip_pairs[(ln, fn)], t, half=0.8) > 0.01:
                        vm_ = GRIP["seat"]["wrist_vmax_whip"] * (t - pq_[0])     # (round 41c: as hers, in a whip's closed hold)
                    fin_ = W1_ - pq_[1]
                    if fin_.length > vm_:
                        dl_ = pq_[1] + fin_ * (vm_ / fin_.length) - W1_
                        if GRIP.get("start_held"):
                            # (round 40: by the hand's weight, so a hand let go while the guard holds it back doesn't catch
                            # up in one frame)
                            dl_ = dl_ * w
                        kl_ = _keep_arms(ld)[ls]
                        Hm_ = kl_[0].copy()
                        Hm_.translation = Hm_.translation + dl_
                        # (his elbow where the dance has it: a swivel taken only while the guard held him swung it 10 cm)
                        _arm_back(B, ls, (Hm_, kl_[1] + dl_, kl_[2], kl_[3], kl_[4], B.wrist_angles(ls)), False,
                                  GRIP.get("turn_hand_deg", 0.0))
            for fr3_ in ("world", "hips"):
                wp_[(ln, ls, fr3_)] = (t, B.head(f"{ls}Hand") - (B.head("Hips") if fr3_ == "hips" else Vector()))
        if GRIP.get("wrist_fix_deg"):
            # (round 38: his wrist back within its range where the cup's facing took it past: the hand turns up to
            # wrist_fix_deg about the palm's middle toward the forearm, the elbow where it is)
            fa_, da_, _r6 = B.wrist_angles(ls)
            if fa_ > DB.WRIST["flex"] or -fa_ > DB.WRIST["ext"] or da_ > DB.WRIST["rad"] or -da_ > DB.WRIST["uln"]:
                kw_ = _keep_arms(ld)[ls]
                wf9_ = GRIP["wrist_fix_deg"]
                if rl9_ > 0.0:
                    # (round 40: all of it here in a pass: what was left was turned after her hand was set on his)
                    wf9_ = max(wf9_, wf9_ + (((GRIP.get("cup") or {}).get("uap") or {}).get("lead_wrist_fix_deg", wf9_) - wf9_) * rl9_)
                _arm_back(B, ls, (kw_[0], kw_[1], kw_[2], kw_[3], kw_[4], (0.0, 0.0, 0.0)), False, wf9_,
                          turn_at_wrist=bool(GRIP.get("turn_at_wrist")))
        ku_ = getattr(fl, "_grip_kind", {}).get((ln, ls, fn, fs))
        ru_ = ku_[2] if ku_ is not None and abs(ku_[0] - t) < 1e-6 else 0.0
        UA_ = GRIP["cup"].get("uap") if GRIP.get("cup") else None
        upd_ = Vector((0.0, 0.0, 1.0))
        hook_ = list(GRIP["cup"]["hook"]) if GRIP.get("cup") and GRIP["cup"].get("hook") else None
        if UA_ and ru_ > 0.0:
            # (round 39: an underarm pass. Between the low hold's hook from above and the raised one's from below her hand
            # goes round his with her fingers open, out of the cup)
            pu_ = getattr(fl, "_grip_updir", {}).get((ln, ls, fn, fs))
            if pu_ is not None and abs(pu_[0] - t) < 1e-6:
                upd_ = pu_[1]
            o_lo, o_hi = UA_.get("out_by", 0.35), UA_.get("in_from", 0.65)
            w = w * max(DS.smoother((o_lo - ru_) / o_lo), DS.smoother((ru_ - o_hi) / (1.0 - o_hi)))
            if ru_ > 0.5:
                hook_ = list(UA_["hook"])
        # her hand seated on it: the point a little along her proximal phalanges over his curled middle and ring fingers'
        # middle phalanges, a finger's thickness up from them along her palm's normal (her hand's facing as the arm solve
        # set it); the move eased in by w, rate-limited and bounded
        keep_f = _keep_arms(fd)
        hw_ = GRIP.get("wrist_fix_deg") if GRIP.get("her_wrist_fix", True) else None
        if UA_ and ru_ > 0.0 and hw_:
            hw_ = hw_ + (UA_.get("wrist_fix_deg", hw_) - hw_) * ru_
        if UA_ and ru_ > 0.5 and w > 1e-3 and UA_.get("pre_turn") and hw_:
            # (round 39: her hand first turned as her arm will turn it at about where it's going, so the seat is found on
            # the hand as it'll be: found on the hand before the turn, her fingertips were up to 5 cm off it after)
            pvq_ = st_.get((fn, fs))
            pq_ = pvq_[1] if pvq_ is not None and 0.0 < t - pvq_[0] <= 0.05 else Vector()
            if UA_.get("planner") == 2:
                # (round 40: at where the plan has her hand this frame)
                plq_ = (getattr(fl, "_grip_plan", None) or {}).get(("uap", fn, fs), {}).get(int(round(t * fl.fps)))
                if plq_ is not None and len(plq_) > 3:
                    pq_ = Vector(tuple(plq_[3])) * w
            Hq_, Wq_, Eq_, MAq_, MFq_, _wq = keep_f[fs]
            Hq2_ = Hq_.copy()
            Hq2_.translation = Hq_.translation + pq_
            _arm_back(Bf, fs, (Hq2_, Wq_ + pq_, Eq_, MAq_, MFq_, (0.0, 0.0, 0.0)), GRIP.get("arm_swivel", True), hw_,
                      ((id(fl), fn, fs), t, GRIP.get("swivel_dps", 120.0)), turn_at_wrist=bool(GRIP.get("turn_at_wrist")))
            Hr_ = Bf.M(f"{fs}Hand").copy()
            Hr_.translation = Hq_.translation
            _arm_back(Bf, fs, (Hr_, Wq_, Eq_, MAq_, MFq_), False, 0.0)
            keep_f[fs] = (Hr_, Wq_, Eq_, MAq_, MFq_, _wq)
        base_f = Bc["curl_follow_conn"] if fd.role == "follow" else Bc["curl_lead_conn"]
        # (her fingers first open, as the seat is measured on them)
        ap_ = {}

        def fx_(f_, k_, deg_):
            Bf.flex(fs, f_, k_, deg_)
            ap_[(f_, k_)] = ap_.get((f_, k_), 0.0) + deg_
        for f in _FING:
            for k in (1, 2, 3):
                fx_(f, k, w * (GRIP["follow"]["open"][k - 1] - base_f[0]))
        yf_, nf_, _tf = Bf.palm(fs)
        if GRIP.get("cup") and GRIP["cup"].get("tips_at"):
            # (round 37: her fingers set to a nominal hook, her middle and ring fingertips placed at the cup's point in his
            # hand's own frame: along his fingers, out of his palm into the cup, up from his palm's surface middle)
            for f in _FING:
                for k in (1, 2, 3):
                    fx_(f, k, w * (hook_[k - 1] - GRIP["follow"]["open"][k - 1]))
            yl4_, nl4_, _t4 = B.palm(ls)
            if GRIP["cup"].get("tips_on") and not (UA_ and ru_ > 0.5):
                # (on his own bones: the middle of the named phalanges, up_m above them, toward_palm_m in toward his palm,
                # along_m along his fingers)
                TO_ = GRIP["cup"]["tips_on"]
                ridge = sum(((B.head(f"{ls}Hand{b_}") + B.tail(f"{ls}Hand{b_}")) / 2.0 for b_ in TO_["bones"]), Vector()) / len(TO_["bones"])
                ridge = ridge + Vector((0.0, 0.0, TO_["up_m"])) - nl4_ * TO_.get("toward_palm_m", 0.0) + yl4_ * TO_.get("along_m", 0.0)
            elif UA_ and ru_ > 0.5:
                # (an underarm pass's: in his hand's own frame, along his fingers, out of his palm, toward the cup's opening)
                A_, Bm_, Co_ = UA_["tips_at"]
                od_ = nl4_.cross(yl4_) if ls == "Left" else yl4_.cross(nl4_)
                ridge = B.palm_point(ls, 0.0) + yl4_ * A_ + nl4_ * Bm_ + od_ * Co_
            else:
                A_, Bm_, Cz_ = GRIP["cup"]["tips_at"]
                ridge = B.palm_point(ls, 0.0) + yl4_ * A_ + nl4_ * Bm_ + Vector((0.0, 0.0, Cz_))
            mcp = (Bf.tail(f"{fs}HandMiddle3") + Bf.tail(f"{fs}HandRing3")) / 2.0
            nf_ = -upd_ if ru_ <= 0.5 else Vector((0.0, 0.0, 1.0))
        elif GRIP.get("cup") and GRIP["cup"].get("knuckles_at"):
            # (her knuckles' place in his hand's own frame: along his fingers, out of his palm into the cup, up; from his
            # palm's surface middle; round 37, the cup measured)
            yl4_, nl4_, _t4 = B.palm(ls)
            A_, Bm_, Cz_ = GRIP["cup"]["knuckles_at"]
            ridge = B.palm_point(ls, 0.0) + yl4_ * A_ + nl4_ * Bm_ + Vector((0.0, 0.0, Cz_))
            nf_ = Vector((0.0, 0.0, -1.0))
        elif GRIP.get("cup"):
            # the cup's middle: his palm's surface middle and his curled fingers' and thumb's tips; its rim the highest of
            # his thumb's and fingers' joints
            pts_ = [B.palm_point(ls)] + [B.tail(f"{ls}Hand{f}3") for f in ("Thumb", "Index", "Middle", "Ring")]
            cc_ = sum(pts_, Vector()) / len(pts_)
            rf_ = GRIP["cup"].get("rim_from", ["Thumb", "Index", "Middle", "Ring"])
            rim_ = max(p_.z for p_ in [B.head(f"{ls}Hand{f}{k}") for f in rf_ for k in (2, 3)] +
                       [B.tail(f"{ls}Hand{f}3") for f in rf_])
            dh_ = Vector((Bf.head(f"{fs}Hand").x - cc_.x, Bf.head(f"{fs}Hand").y - cc_.y, 0.0))
            dh_ = dh_.normalized() if dh_.length > 1e-6 else Vector((1.0, 0.0, 0.0))
            ridge = Vector((cc_.x, cc_.y, rim_)) + dh_ * GRIP["cup"]["knuckles_out_m"]
            # (and in from his thumb toward the cup's open side, along his palm's normal: her fingers came down on his thumb)
            pn_ = B.palm(ls)[1]
            ridge = ridge + Vector((pn_.x, pn_.y, 0.0)) * GRIP["cup"].get("medial_m", 0.0)
            nf_ = Vector((0.0, 0.0, -1.0))
        elif GRIP["seat"].get("top"):
            # (the top of his curled middle and ring fingers, toward her palm: their joints and tips taken by how far they
            # stand out along her palm's reverse normal)
            pts_ = [B.head(f"{ls}Hand{f}{k}") for f in ("Middle", "Ring") for k in (2, 3)] + \
                [B.tail(f"{ls}Hand{f}3") for f in ("Middle", "Ring")]
            up_ = -Bf.palm(fs)[1]
            hmax_ = max(p_.dot(up_) for p_ in pts_)
            top_ = [p_ for p_ in pts_ if p_.dot(up_) > hmax_ - 0.012]
            ridge = sum(top_, Vector()) / len(top_)
        else:
            ridge = sum((B.head(f"{ls}Hand{f}{k}") for f in ("Middle", "Ring") for k in (2, 3)), Vector()) / 4.0
        if not (GRIP.get("cup") and GRIP["cup"].get("tips_at")):
            mcp = (Bf.head(f"{fs}HandMiddle1") + Bf.head(f"{fs}HandRing1")) / 2.0
        G_ = GRIP["seat"]
        uscale_ = None
        if UA_ and ru_ > 0.5 and w > 1e-3 and UA_.get("seat_search") and \
                (getattr(fl, "_grip_recording", False) or getattr(fl, "_grip_plan", None) is not None):
            # (each finger's bones at each curl, from straight to past the hook)
            tabs_ = {f: {} for f in _FING}
            was_ = 1.0
            pl2_ = UA_.get("planner") == 2
            for sc_ in (_UAP_STATES if pl2_ else UA_.get("curls", [1.0, 0.6, 0.2, -0.2, 1.4])):
                for f in _FING:
                    for k in (1, 2, 3):
                        fx_(f, k, (sc_ - was_) * w * (hook_[k - 1] - base_f[0]))
                for f in _FING:
                    tabs_[f][sc_] = [(x[2], x[3]) for x in _segs(Bf, fs, (f,))]
                was_ = sc_
            for f in _FING:
                for k in (1, 2, 3):
                    fx_(f, k, (1.0 - was_) * w * (hook_[k - 1] - base_f[0]))
            if pl2_:
                th_ = {}
                bt9_ = DB.bn(f"{fs}HandThumb1")
                b9_ = Bf.basis[bt9_].copy()
                for dg_ in _UAP_THUMB:
                    Bf.basis[bt9_] = b9_ @ Matrix.Rotation(math.radians(w * GRIP["follow"].get("thumb1_x", 0.0)), 4, "X") @ Matrix.Rotation(math.radians(w * dg_), 4, "X")
                    Bf._dirty(bt9_)
                    hp9_ = [Bf.head(f"{fs}HandThumb1"), Bf.head(f"{fs}HandThumb2"), Bf.head(f"{fs}HandThumb3"), Bf.tail(f"{fs}HandThumb3")]
                    th_[dg_] = [(hp9_[q_].copy(), hp9_[q_ + 1].copy()) for q_ in range(3)]
                Bf.basis[bt9_] = b9_
                Bf._dirty(bt9_)
                rec_ = _uap_rec(B, ls, tabs_, th_, _palm_segs(Bf, fs), ridge - mcp, (yl4_, nl4_, od_), r2,
                                (Bf.head(f"{fs}ForeArm"), Bf.head(f"{fs}Hand")), (Bf.head("Head"), Bf.tail("Head")), keep_f[fs][1], Bf.head("Hips"), w)
                o7_, uscale_ = _uap_seat2(fl, (fn, fs), t, rec_)
            else:
                o7_, uscale_ = _uap_seat(fl, (fn, fs), t, B, ls, tabs_, _palm_segs(Bf, fs), ridge - mcp, (yl4_, nl4_, od_), r2,
                                         (Bf.head(f"{fs}ForeArm"), Bf.head(f"{fs}Hand")), (Bf.head("Head"), Bf.tail("Head")),
                                         keep_f[fs][1], w)
            ridge = ridge + o7_
        Pp = mcp + (yf_ * G_["along_m"] if not GRIP.get("cup") else Vector())
        dlt = (ridge - nf_ * (0.0 if (UA_ and ru_ > 0.5 and UA_.get("seat_search")) else G_["gap_m"]) - Pp) * w
        dlt0_ = dlt.copy()
        mx_ = G_.get("max_m")
        if UA_ and ru_ > 0.5:
            mx_ = UA_.get("max_m", mx_)
        if mx_ and dlt.length > mx_:
            dlt = dlt * (mx_ / dlt.length)
        # then lifted off his hand along her palm's normal until her open fingers clear his fingers and palm (the cup's:
        # lift_against)
        others = _segs(B, ls, tuple(GRIP["seat"].get("lift_against", list(_FING) + ["Thumb"]))) + _palm_segs(B, ls)
        nk_ = GRIP["seat"].get("lift_bones", 1)
        prox = [(a_, b_) for _f, _k, a_, b_ in _segs(Bf, fs, tuple(G_.get("lift_fingers", _FING))) if _k < nk_]
        lift_ = 0.0
        # (the cup's fingertip seat: lifted only where her hooked fingers would go more than lift_tol_m into his hand)
        tips_mode_ = bool(GRIP.get("cup") and GRIP["cup"].get("tips_at"))
        tol_ = G_.get("lift_tol_m", 0.0) if tips_mode_ else 0.0
        while lift_ < G_.get("lift_max_m", 0.06) and (not tips_mode_ or G_.get("lift_tol_m") is not None) and \
                not (UA_ and ru_ > 0.5 and UA_.get("seat_search")):
            off_ = dlt - nf_ * lift_
            clr_ = min(_seg_seg(a + off_, b + off_, c, e) for a, b in prox for _g, _j, c, e in others) - (r2 - tol_)
            if clr_ >= 0.0:
                break
            lift_ += 0.003
        if getattr(fl, "_grip_recording", False):
            fl._grip_raw.setdefault(("lift", fn, fs), {})[int(round(t * fl.fps))] = lift_
        elif getattr(fl, "_grip_plan", None) is not None:
            lift_ = max(lift_, fl._grip_plan.get(("lift", fn, fs), {}).get(int(round(t * fl.fps)), 0.0))
        # (by the hand's weight, as the move is: whole at any weight, it came and went frame by frame as a hand was raised)
        dlt = dlt - nf_ * (lift_ * w if GRIP["seat"].get("lift_by_w") else lift_)
        if GRIP["seat"].get("touch") and ru_ <= 0.0:
            # (round 41: and onto his hand by what was left between them, planned ahead)
            tc_ = getattr(fl, "_grip_touch", {}).get((fn, fs), {}).get(int(round(t * fl.fps)))
            if tc_ is not None:
                dlt = dlt + Vector(tuple(tc_))
        # (her hand's whole move for the grip, per her hand, follows its target no faster than rate_mps, carried from one
        # hold to the next and eased out after a hand lets go: a new hold's move starting from nothing, or a hold's move
        # dropped as it ended, jumped her wrist up to 2.2 m/s)
        pv_ = st_.get((fn, fs))
        if G_.get("rate_mps"):
            if pv_ is not None and 0.0 < t - pv_[0] <= 0.05:
                stp_ = dlt - pv_[1]
                mxs_ = (G_["rate_mps"] + (UA_.get("seat_rate_mps", G_["rate_mps"]) - G_["rate_mps"]) * DS.smoother((ru_ - 0.5) / 0.3) if UA_ else G_["rate_mps"]) * (t - pv_[0])
                if G_.get("rate_mps_whip") and (ln, fn) in (fl._whip_pairs or {}) and fl._pose_w(fl._whip_pairs[(ln, fn)], t, half=0.8) > 0.01:
                    mxs_ = G_["rate_mps_whip"] * (t - pv_[0])
                if G_.get("accel_mps2") and not (UA_ and ru_ > 0.5):
                    vl_ = fl.__dict__.setdefault("_grip_vel", {}).get((fn, fs))
                    vl_ = vl_[1] if vl_ is not None and 0.0 < t - vl_[0] <= 0.05 else Vector()
                    dlt = _ease_step(pv_[1], vl_, dlt, mxs_, G_["accel_mps2"] * (t - pv_[0]) ** 2)
                elif stp_.length > mxs_:
                    dlt = pv_[1] + stp_ * (mxs_ / stp_.length)
            elif pv_ is None or not (0.0 < t - pv_[0] <= 0.05):
                # (round 39: an older hold's, or an earlier pass's at a later time, isn't this hold's: the whole move came on
                # in its first frame, 3 to 6 cm; a solve's very first frame, before the span's own, starts in the hold)
                if not GRIP.get("start_held") or int(round(t * fl.fps)) != fl._all_frames[0]:
                    dlt = dlt * 0.0
        fl.__dict__.setdefault("_grip_seen", set()).add((fn, fs))
        if G_.get("wrist_vmax_mps"):
            # (her wrist no faster than wrist_vmax_mps from where it was last frame, where the grip's own move would take
            # it past that: the dance's own speed is the dance's)
            vm_ = UA_.get("wrist_vmax_mps", G_["wrist_vmax_mps"]) if UA_ and ru_ > 0.5 else G_["wrist_vmax_mps"]
            if G_.get("wrist_vmax_whip") and (ln, fn) in (fl._whip_pairs or {}) and fl._pose_w(fl._whip_pairs[(ln, fn)], t, half=0.8) > 0.01:
                vm_ = G_["wrist_vmax_whip"]     # (round 41c: in a whip's closed hold, where the moved hold adds to a fast hand)
            dlt, own_ = _grip_guard(fl, (fn, fs), t, Bf, fs, dlt, vm_)
        fl.__dict__.setdefault("_grip_vel", {})[(fn, fs)] = (t, dlt - pv_[1] if pv_ is not None and 0.0 < t - pv_[0] <= 0.05 else dlt.copy())
        st_[(fn, fs)] = (t, dlt.copy())   # (the move as applied: what the next frame, or the ease-out, starts from)
        Hm, W, E0, MA, MF, _wr = keep_f[fs]
        Hm2 = Hm.copy()
        Hm2.translation = Hm.translation + dlt
        _arm_back(Bf, fs, (Hm2, W + dlt, E0, MA, MF, (0.0, 0.0, 0.0) if hw_ else Bf.wrist_angles(fs)),
                  GRIP.get("arm_swivel", True), hw_ or GRIP.get("turn_hand_deg", 0.0),
                  ((id(fl), fn, fs), t, GRIP.get("swivel_dps", 120.0)), turn_at_wrist=bool(GRIP.get("turn_at_wrist")))
        if G_.get("wrist_vmax_mps"):
            _grip_guard_store(fl, (fn, fs), t, Bf, fs, own_)
        # her thumb relaxed and away, her fingers curled until they rest on him
        tx = GRIP["follow"].get("thumb1_x", 0.0)
        if tx:
            b_ = DB.bn(f"{fs}HandThumb1")
            Bf.basis[b_] = Bf.basis[b_] @ Matrix.Rotation(math.radians(w * tx), 4, "X")
            Bf._dirty(b_)
        others = _segs(B, ls, _FING + ("Thumb",)) + _palm_segs(B, ls)
        if GRIP["follow"].get("thumb_clear"):
            # (round 38: her thumb turned out (or in) at its base, by the least that keeps it out of his hand, no faster than
            # thumb_dps: it went into his ring and middle fingers)
            bt_ = DB.bn(f"{fs}HandThumb1")
            tx_ = fl.__dict__.setdefault("_grip_thumb", {})
            pt_ = tx_.get((fn, fs))
            base_t = Bf.basis[bt_].copy()

            def _tclr(deg_):
                Bf.basis[bt_] = base_t @ Matrix.Rotation(math.radians(w * deg_), 4, "X")
                Bf._dirty(bt_)
                hp = [Bf.head(f"{fs}HandThumb1"), Bf.head(f"{fs}HandThumb2"), Bf.head(f"{fs}HandThumb3"), Bf.tail(f"{fs}HandThumb3")]
                return min(_seg_seg(hp[k_], hp[k_ + 1], c_, e_) - r2 for k_ in range(3) for _g, _j, c_, e_ in others)
            best_ = None
            tp_ = (uscale_ or {}).get("Thumb") if UA_ and UA_.get("planner") == 2 else None
            tm9_ = GRIP["follow"].get("thumb_total_max_deg")
            for dg_ in sorted([d_ for d_ in range(-60, 61, 10) if tm9_ is None or abs(tx + d_) <= tm9_], key=abs) if tp_ is None else ():
                cl_ = _tclr(float(dg_))
                if best_ is None or cl_ > best_[0] + 1e-9:
                    best_ = (cl_, float(dg_))
                if cl_ >= -0.002:
                    best_ = (cl_, float(dg_))
                    break
            want_ = best_[1] if tp_ is None else tp_
            if pt_ is not None and 0.0 < t - pt_[0] <= 0.05:
                mx_ = GRIP["follow"].get("thumb_dps", 200.0) * (t - pt_[0])
                want_ = pt_[1] + max(-mx_, min(mx_, want_ - pt_[1]))
            else:
                want_ = max(-10.0, min(10.0, want_))
            _tclr(want_)
            tx_[(fn, fs)] = (t, want_)
            if GRIP["follow"].get("thumb_total_dps"):
                # (round 41: the whole turn at her thumb's base no faster than thumb_total_dps: it came on with the hand's weight,
                # 30 degrees in a frame as a raised hand took hold)
                tt_ = fl.__dict__.setdefault("_grip_thumbtot", {})
                a_t = w * (tx + want_)
                if GRIP["follow"].get("thumb_total_max_deg"):
                    a_t = max(-GRIP["follow"]["thumb_total_max_deg"], min(GRIP["follow"]["thumb_total_max_deg"], a_t))
                p_t = tt_.get((fn, fs))
                p_t = p_t[1] if p_t is not None and 0.0 < t - p_t[0] <= 0.05 else (a_t if int(round(t * fl.fps)) == fl._all_frames[0] else 0.0)
                m_t = GRIP["follow"]["thumb_total_dps"] / fl.fps
                b_t = p_t + max(-m_t, min(m_t, a_t - p_t))
                if abs(b_t - a_t) > 1e-6:
                    Bf.basis[bt_] = base_t @ Matrix.Rotation(math.radians(w * want_ + b_t - a_t), 4, "X")
                    Bf._dirty(bt_)
                tt_[(fn, fs)] = (t, b_t)
        tips0_ = [Bf.tail(f"{fs}Hand{f}3").copy() for f in ("Middle", "Ring")]
        if GRIP.get("cup") and GRIP["cup"].get("tips_at"):
            # (her fingers from the nominal hook straightened, joint by joint from the tip, where they're into his hand)
            st6_ = GRIP["follow"].get("step_deg", 6.0)
            for f in GRIP["cup"].get("tuck", []):
                # (a finger landing on his thumb or the back of his hand tucked first: curled on, up to most, until clear)
                for _ in range(10):
                    if _finger_clear(Bf, fs, f, 1, others, r2) >= -0.002:
                        break
                    for k in (2, 3):
                        fx_(f, k, st6_)
            if UA_ and ru_ > 0.5 and w > 1e-3:
                # (round 39, an underarm pass: each finger at the curl nearest its hook, from a little past it to straight,
                # that keeps it out of his hand; nearest the last frame's where several do)
                us_ = fl.__dict__.setdefault("_grip_uscale", {})
                pus_ = uscale_ or {}
                cur_ = {}
                for f in _FING:
                    hk_ = [w * (hook_[k] - base_f[0]) for k in range(3)]
                    was_, best_u = 1.0, None
                    if UA_.get("planner") == 2 and f in pus_:
                        for k in (1, 2, 3):
                            fx_(f, k, (pus_[f] - 1.0) * hk_[k - 1])
                        cur_[f] = pus_[f]
                        if UA_.get("repair") and not getattr(fl, "_grip_recording", False) and getattr(fl, "_grip_raw2", None) is None and \
                                getattr(fl, "_grip_raw3u", None) is None and _finger_clear(Bf, fs, f, 1, others, r2) < -UA_.get("repair_m", 0.0038):
                            # (the last pass, a finger left over 3.8 mm in by the hand's own small turn off the plan: the
                            # nearest curl within repair_range of the plan's that brings it out, else the clearest)
                            was_, bst_ = pus_[f], (_finger_clear(Bf, fs, f, 1, others, r2), pus_[f])
                            for d_ in sorted([x_ * 0.05 * s_ for x_ in range(1, int(round(UA_.get("repair_range", 0.25) / 0.05)) + 1) for s_ in (1, -1)], key=abs):
                                n_ = pus_[f] + d_
                                for k in (1, 2, 3):
                                    fx_(f, k, (n_ - was_) * hk_[k - 1])
                                was_ = n_
                                cl_ = _finger_clear(Bf, fs, f, 1, others, r2)
                                if cl_ > bst_[0] + 1e-6:
                                    bst_ = (cl_, n_)
                                if cl_ >= -0.0035:
                                    break
                            for k in (1, 2, 3):
                                fx_(f, k, (bst_[1] - was_) * hk_[k - 1])
                            cur_[f] = bst_[1]
                        continue
                    c0_u = pus_.get(f, 1.0)
                    rg_u = UA_.get("curl_range", 2.0)
                    for sc_ in sorted([c0_u + x * 0.05 for x in range(-40, 41) if abs(x * 0.05) <= rg_u + 1e-6 and -0.3 - 1e-6 <= c0_u + x * 0.05 <= UA_.get("curl_most", 1.2) + 1e-6], key=lambda x: abs(x - c0_u)):
                        for k in (1, 2, 3):
                            fx_(f, k, (sc_ - was_) * hk_[k - 1])
                        was_ = sc_
                        cl_ = _finger_clear(Bf, fs, f, 1, others, r2)
                        if best_u is None or cl_ > best_u[0] + 1e-9:
                            best_u = (cl_, sc_)
                        if cl_ >= -0.002:
                            best_u = (cl_, sc_)
                            break
                    for k in (1, 2, 3):
                        fx_(f, k, (best_u[1] - was_) * hk_[k - 1])
                    cur_[f] = best_u[1]
                us_[(fn, fs)] = (t, cur_)
            low_plan_ = None
            if GRIP["cup"].get("low_search") == "path" and not (UA_ and ru_ > 0.5):
                # (round 39, the low hold: in the passes that look ahead each finger's clearance at each curl, from the hook to
                # past straight; the curls' path through the hold planned from them, in the last pass taken as planned)
                fr9_ = int(round(t * fl.fps))
                low_plan_ = (getattr(fl, "_grip_plan", None) or {}).get(("low", fn, fs), {}).get(fr9_)
                rec9_ = fl._grip_raw if getattr(fl, "_grip_recording", False) else getattr(fl, "_grip_raw2", None)
                rec9_ = getattr(fl, "_grip_low3", None) if rec9_ is None else rec9_
                if rec9_ is not None:
                    cs_ = GRIP["cup"].get("low_curls", [1.0, 0.8, 0.6, 0.4, 0.2, 0.0, -0.2, -0.4])
                    was_ = 1.0
                    P9_ = {f: [] for f in _FING}
                    for sc_ in cs_:
                        for f in _FING:
                            for k in (1, 2, 3):
                                fx_(f, k, (sc_ - was_) * w * (hook_[k - 1] - base_f[0]))
                        for f in _FING:
                            P9_[f].append([(tuple(x[2]), tuple(x[3])) for x in _segs(Bf, fs, (f,))])
                        was_ = sc_
                    for f in _FING:
                        for k in (1, 2, 3):
                            fx_(f, k, (1.0 - was_) * w * (hook_[k - 1] - base_f[0]))
                    B0_ = np.array([tuple(x[2]) for x in others]); B1_ = np.array([tuple(x[3]) for x in others])
                    tab_, gap9_ = {}, {}
                    for f in _FING:
                        A_ = np.array(P9_[f])      # curls x 3 x 2 x 3
                        D_ = _seg_seg_np(A_[:, :, 0][:, :, None], A_[:, :, 1][:, :, None], B0_[None, None], B1_[None, None]).min(axis=(1, 2))
                        r9_ = (GRIP["seat"].get("touch") or {}).get("bone_m", r2)      # (A2: skin on skin)
                        tab_[f] = np.maximum(0.0, (r9_ - 0.0015) - D_)
                        gap9_[f] = np.maximum(0.0, D_ - r9_ - 0.0005)
                    rec9_.setdefault(("low", fn, fs), {})[fr9_] = {"curls": cs_, "pen": tab_, "w": w, "gap": gap9_}
                if low_plan_ is not None:
                    for f in _FING:
                        for k in (1, 2, 3):
                            fx_(f, k, (low_plan_[f] - 1.0) * w * (hook_[k - 1] - base_f[0]))
            if GRIP["cup"].get("low_search") and low_plan_ is None and not (UA_ and ru_ > 0.5):
                # (round 39, the low hold: each finger the curl nearest its hook, from the hook to a little past straight,
                # that keeps it out of his hand, else the clearest: the step-by-step straightening went on to its end where
                # no straightening clears, and the look-ahead carried that to the frames round it)
                for f in _FING:
                    hk_ = [w * (hook_[k] - base_f[0]) for k in range(3)]
                    was_, best_u = 1.0, None
                    for sc_ in [1.0 - 0.1 * x for x in range(0, 14)]:
                        for k in (1, 2, 3):
                            fx_(f, k, (sc_ - was_) * hk_[k - 1])
                        was_ = sc_
                        cl_ = _finger_clear(Bf, fs, f, 1, others, r2)
                        if best_u is None or cl_ > best_u[0] + 0.0005:
                            best_u = (cl_, sc_)
                        if cl_ >= -0.002:
                            best_u = (cl_, sc_)
                            break
                    for k in (1, 2, 3):
                        fx_(f, k, (best_u[1] - was_) * hk_[k - 1])
            for f in _FING if not (UA_ and ru_ > 0.5) and not GRIP["cup"].get("low_search") else ():
                for _ in range(12):
                    if _finger_clear(Bf, fs, f, 1, others, r2) >= -0.002:
                        break
                    for k in (3, 2, 1):
                        fx_(f, k, -st6_ * (0.5 if k == 1 else 1.0))
            if GRIP["cup"].get("tips_curl"):
                # (then curled on from the hook, joint by joint, until they rest on his fingers)
                for f in _FING:
                    _curl_to_contact(Bf, fs, f, others, {"open": [0.0, 0.0, 0.0], "most": [
                        w * max(0.0, x - y) for x, y in zip(GRIP["follow"]["most"], GRIP["cup"]["hook"])]}, r2, st6_)
        else:
            for f in _FING:
                # (from open, curled to contact, all by w)
                spec_ = {"open": [0.0, 0.0, 0.0], "most": [w * (x - y) for x, y in zip(GRIP["follow"]["most"], GRIP["follow"]["open"])]}
                _curl_to_contact(Bf, fs, f, others, spec_, r2, GRIP["follow"].get("step_deg", 6.0))
        uap_on_ = bool(UA_ and ru_ > 0.5 and UA_.get("seat_search"))   # (its fingers have their own plan)
        if getattr(fl, "_grip_recording", False) and not uap_on_:
            fl._grip_raw.setdefault(("fing", fn, fs), {})[int(round(t * fl.fps))] = dict(ap_)
        elif getattr(fl, "_grip_plan", None) is not None and not uap_on_ and GRIP["cup"].get("low_search") != "path":
            # (round 39: her fingers no more curled than the plan has them, so one that will need straightening starts
            # before it does)
            pl9_ = fl._grip_plan.get(("fing", fn, fs), {}).get(int(round(t * fl.fps)))
            if pl9_:
                for f in _FING:
                    # (a finger at a time, and not where straight it would go further into his hand than it is)
                    c0_ = _finger_clear(Bf, fs, f, 1, others, r2)
                    mv_ = {k: pl9_[(f, k)] - ap_.get((f, k), 0.0) for k in (1, 2, 3) if (f, k) in pl9_ and pl9_[(f, k)] < ap_.get((f, k), 0.0)}
                    for k, d9_ in mv_.items():
                        fx_(f, k, d9_)
                    if mv_ and GRIP["lookahead"].get("skip", True):
                        # (as much of the plan's straightening as doesn't put it further in)
                        tol9_ = GRIP["lookahead"].get("skip_tol_m", 0.002)
                        for q9_ in (0.75, 0.5, 0.25, 0.0):
                            if _finger_clear(Bf, fs, f, 1, others, r2) >= min(c0_, -tol9_):
                                break
                            for k, d9_ in mv_.items():
                                fx_(f, k, -0.25 * d9_)
        if GRIP["follow"].get("finger_dps"):
            # (round 38: each of her finger joints no faster than finger_dps from the last frame: the straightening
            # switched on and off between frames, her fingertips 10 to 13 cm in a frame)
            fgs_ = fl.__dict__.setdefault("_grip_fing", {})
            pf_ = fgs_.get((fn, fs))
            if pf_ is None or not (0.0 < t - pf_[0] <= 0.05):
                pf_ = (t - 1.0 / fl.fps, {})   # (a hand just taken: from the dance's own curl)
                if GRIP.get("start_held") and int(round(t * fl.fps)) == fl._all_frames[0]:
                    pf_ = (t - 1.0, {})
            if True:
                ms_ = (UA_.get("finger_dps", GRIP["follow"]["finger_dps"]) if uap_on_ and (w >= 0.999 or UA_.get("planner") != 2) else GRIP["follow"]["finger_dps"]) * (t - pf_[0])
                for key2_ in set(ap_) | set(pf_[1]):
                    a_, b_ = ap_.get(key2_, 0.0), pf_[1].get(key2_, 0.0)
                    if abs(a_ - b_) > ms_:
                        cr_ = b_ + max(-ms_, min(ms_, a_ - b_)) - a_
                        Bf.flex(fs, key2_[0], key2_[1], cr_)
                        ap_[key2_] = a_ + cr_
            if getattr(fl, "_grip_raw2", None) is not None:
                fl._grip_raw2.setdefault(("fing2", fn, fs), {})[int(round(t * fl.fps))] = dict(ap_)
            else:
                p2_ = (getattr(fl, "_grip_plan", None) or {}).get(("fing2", fn, fs), {}).get(int(round(t * fl.fps)))
                if p2_ is not None and not getattr(fl, "_grip_recording", False) and GRIP["cup"].get("low_search") != "path":
                    for key2_, v2_ in p2_.items():
                        d2_ = v2_ - ap_.get(key2_, 0.0)
                        if abs(d2_) > 1e-6:
                            Bf.flex(fs, key2_[0], key2_[1], d2_)
                            ap_[key2_] = v2_
            fgs_[(fn, fs)] = (t, dict(ap_))
        if GRIP["seat"].get("touch") and ru_ <= 0.0 and w >= 0.999 and getattr(fl, "_grip_touch_raw", None) is not None:
            # (round 41: the gap left between her fingers and his hand, surface to surface, and the move that closes it, in each
            # look-ahead pass after the first)
            TC_ = GRIP["seat"]["touch"]
            if TC_.get("whip") and (ln, fn) in (fl._whip_pairs or {}) and fl._pose_w(fl._whip_pairs[(ln, fn)], t, half=0.4) > 0.02:
                TC_ = {**TC_, **TC_["whip"]}      # (round 41d: in a whip's closed hold, its own aims and stand-offs)
            hs_ = _segs(Bf, fs, _FING + ("Thumb",))
            # (round 41b: her_palm_spans, the solves that begin at these beats, as aim_spans: the clone floor's and D's only,
            # so the class and the crowd read the same config)
            hp_m = TC_.get("her_palm_m")
            if hp_m and TC_.get("her_palm_spans") is not None:
                b8_ = fl.grid.beat_at(fl.frames[0] / fl.fps)
                if not any(x0_ <= b8_ < x1_ for x0_, x1_ in TC_["her_palm_spans"]):
                    hp_m = None
            if hp_m:
                # (round 41b: her palm's bones too, pushed off his fingers only: his index tip went into her palm)
                hs_ = hs_ + _palm_segs(Bf, fs)
            ms_t = _segs(B, ls, _FING + ("Thumb",)) + _palm_segs(B, ls)
            A0_ = np.array([tuple(x[2]) for x in hs_]); A1_ = np.array([tuple(x[3]) for x in hs_])
            B0_t = np.array([tuple(x[2]) for x in ms_t]); B1_t = np.array([tuple(x[3]) for x in ms_t])
            d1_, d2_, r_0 = (A1_ - A0_)[:, None], (B1_t - B0_t)[None], A0_[:, None] - B0_t[None]
            a_s, e_s, f_s, c_s, b_s = (d1_ * d1_).sum(-1), (d2_ * d2_).sum(-1), (d2_ * r_0).sum(-1), (d1_ * r_0).sum(-1), (d1_ * d2_).sum(-1)
            den_ = a_s * e_s - b_s * b_s
            s_t = np.where(den_ > 1e-14, np.clip((b_s * f_s - c_s * e_s) / np.where(den_ > 1e-14, den_, 1.0), 0, 1), 0.0)
            t_t = np.clip((b_s * s_t + f_s) / np.maximum(e_s, 1e-14), 0, 1)
            s_t = np.clip((b_s * t_t - c_s) / np.maximum(a_s, 1e-14), 0, 1)
            pa_ = A0_[:, None] + d1_ * s_t[..., None]
            pb_t = B0_t[None] + d2_ * t_t[..., None]
            dd_t = np.linalg.norm(pa_ - pb_t, axis=-1)
            # (round 41, A2: the skins touch at about 12 mm between finger bones, farther to his palm: bone_m and palm_m)
            rt_ = np.where(np.arange(len(ms_t)) < len(ms_t) - len(_palm_segs(B, ls)), TC_.get("bone_m", 0.017), TC_.get("palm_m", TC_.get("bone_m", 0.017)))
            # (the thumb's base is thicker than a finger: its first two segments stand off by more, thumb_add_m)
            ta_ = TC_.get("thumb_add_m", [0.0, 0.0, 0.0])
            xa_ = np.array([(ta_[min(x[1], 2)] if x[0] == "Thumb" else 0.0) for x in hs_])
            xb_ = np.array([(ta_[min(x[1], 2)] if len(x) > 1 and x[0] == "Thumb" else 0.0) for x in ms_t])
            ba_ = TC_.get("base_add_m", [0.0, 0.0])       # (and his and her knuckle segments: theirs, hers)
            xa_ = xa_ + np.array([(ba_[1] if x[0] != "Thumb" and x[1] == 0 else 0.0) for x in hs_])
            xb_ = xb_ + np.array([(ba_[0] if len(x) > 1 and x[0] not in ("Thumb", "Palm") and x[1] == 0 else 0.0) for x in ms_t])
            gd_t = dd_t - rt_[None] - xa_[:, None] - xb_[None]
            fin_t = np.array([x[0] not in ("Thumb", "Palm") for x in hs_])
            if hp_m:
                pr_ = np.array([x[0] == "Palm" for x in hs_]); hx_ = np.array([x[0] in _FING for x in ms_t])
                gd_t = np.where(pr_[:, None], np.where(hx_[None], dd_t - hp_m, 9.0), gd_t)
            aim_ = TC_.get("aim")
            aimv_ = None
            if aim_ and TC_.get("aim_spans") is not None:
                # (A3: only in the spans that begin at these beats)
                b9_ = fl.grid.beat_at(fl.frames[0] / fl.fps)
                if not any(x0_ <= b9_ < x1_ for x0_, x1_ in TC_["aim_spans"]):
                    aim_ = None
            if aim_:
                # (A3: his middle and ring fingers are what hers rest on: his other fingers stand off by other_add_m more, and
                # her hand goes toward those two where they're the farther)
                oth_ = np.array([(len(x) > 1 and x[0] in _FING and x[0] not in aim_) for x in ms_t])
                gd_t = gd_t - np.where(oth_, TC_.get("other_add_m", 0.0), 0.0)[None]
                g9_ = np.where(fin_t[:, None] & np.array([x[0] in aim_ for x in ms_t])[None], gd_t, 9.0)
                i9_, j9_ = np.unravel_index(int(g9_.argmin()), g9_.shape)
                if g9_[i9_, j9_] > 0.0:
                    aimv_ = (pb_t[i9_, j9_] - pa_[i9_, j9_]) / max(float(dd_t[i9_, j9_]), 1e-6) * min(float(g9_[i9_, j9_]), TC_.get("aim_max_m", 0.012))
            i_, j_ = np.unravel_index(int(gd_t.argmin()), gd_t.shape)
            gap_t = float(gd_t[i_, j_])
            if gap_t > 0.0 and not fin_t[i_]:
                dm_ = np.where(fin_t[:, None], gd_t, 9.0)
                i_, j_ = np.unravel_index(int(dm_.argmin()), dm_.shape)
                gap_t = min(float(dm_[i_, j_]), gap_t + 0.004)
            un_ = (pb_t[i_, j_] - pa_[i_, j_]) / max(float(dd_t[i_, j_]), 1e-6)
            mv_ = un_ * (gap_t - GRIP["seat"]["touch"].get("gap_m", 0.0)) * w
            if aimv_ is not None and (TC_.get("aim_whips") is None or TC_.get("aim_here") or (L_w9 := fl._pose_w(fl._whip_pairs[(ln, fn)], t, half=0.4) if (ln, fn) in getattr(fl, "_whip_pairs", {}) else 0.0) > 0.02):
                mv_ = np.minimum(0.0, gap_t) * un_ * w + aimv_ * w
            fl._grip_touch_raw.setdefault((fn, fs), {})[int(round(t * fl.fps))] = mv_
        ap8_ = (UA_ or {}).get("arm_up", {}).get("passes") if UA_ else None
        bt8_ = fl.grid.beat_at(t)
        if UA_ and UA_.get("arm_up") and ru_ > 0.02 and (ap8_ is None or any(q_[0] == ln and q_[1] - 0.5 <= bt8_ <= q_[1] + 5.5 for q_ in ap8_)) and (getattr(fl, "_grip_recording", False) or getattr(fl, "_grip_raw2", None) is not None):
            h8_ = DB.sphere_hits([x for x in DB.arm_spheres(Bf, fs) if x[2] == "forearm"], [x for x in fl._parts_of(fn) if x.name == "Head"], Bf)
            pu_h = max([v[0] for v in h8_.values()] or [-1.0]) - UA_["arm_up"].get("free_m", 0.003)
            if pu_h > 0.0:
                (fl._grip_raw if getattr(fl, "_grip_recording", False) else fl._grip_raw2).setdefault(
                    ("armup" if getattr(fl, "_grip_recording", False) else "armup2", ln, ls), {})[int(round(t * fl.fps))] = pu_h * next((q_[2] for q_ in (ap8_ or []) if len(q_) > 2 and q_[0] == ln and q_[1] - 0.5 <= bt8_ <= q_[1] + 5.5), UA_["arm_up"].get("gain", 1.5))
        if UA_ and UA_.get("arm_out") and ru_ > 0.5 and (getattr(fl, "_grip_recording", False) or getattr(fl, "_grip_raw2", None) is not None):
            # (round 40: how far her upper arm or forearm is into his chest or head, in the first two passes)
            ca_, cb_ = DB.capsules(B, ld.dims), DB.capsules(Bf, fd.dims)
            pn9_ = max(ca_[ka][2] + cb_[kb][2] - DB.seg_dist(np.array(ca_[ka][0]), np.array(ca_[ka][1]), np.array(cb_[kb][0]), np.array(cb_[kb][1]))
                       for ka in ("torso", "head") for kb in (f"{fs}UpperArm", f"{fs}ForeArm")) + UA_["arm_out"].get("gap_m", 0.01)
            if pn9_ > 0.0:
                (fl._grip_raw if getattr(fl, "_grip_recording", False) else fl._grip_raw2).setdefault(
                    ("armout" if getattr(fl, "_grip_recording", False) else "armout2", ln, ls), {})[int(round(t * fl.fps))] = \
                    pn9_ * UA_["arm_out"].get("gain", 1.3)
        if GRIP.get("cup") and GRIP["cup"].get("front_clear") and (getattr(fl, "_grip_recording", False) or getattr(fl, "_grip_raw2", None) is not None or os.environ.get("GRIP_DEBUG") == "5") and ru_ <= 0.0:
            # (round 39: how far her hand is into his chest, in the pass that looks ahead)
            a9_, b9_ = B.head("Hips"), B.head("Neck")
            pc9_ = Bf.palm_point(fs, 0.0)
            if _seg_d(pc9_, a9_, b9_) < 0.40:
                h9_ = DB.sphere_hits([x for x in DB.arm_spheres(Bf, fs) if x[2] in ("palm", "finger")],
                                     [x for x in fl._parts_of(ln) if x.name in ("Spine", "Spine1", "Spine2")], B)
                pn9_ = max([v[0] for v in h9_.values()] or [0.0])
                if os.environ.get("GRIP_DEBUG") == "5" and pn9_ > 0.0:
                    print(f"FRONT {'rec' if getattr(fl, '_grip_recording', False) else 'fin'} {ln}:{ls} {fn} f {int(round(t * fl.fps))} b {fl.grid.beat_at(t):.2f} pen {pn9_ * 1000:.1f} mm {h9_} plan "
                          f"{(getattr(fl, '_grip_plan', None) or {}).get(('front', ln, ls), {}).get(int(round(t * fl.fps)), 0.0) * 1000:.1f} w {w:.2f}", flush=True)
                if pn9_ > 0.0 and getattr(fl, "_grip_raw2", None) is not None:
                    fl._grip_raw2.setdefault(("front2", ln, ls), {})[int(round(t * fl.fps))] = \
                        max(0.0, pn9_ + GRIP["cup"]["front_clear"].get("gap_m", 0.0)) * GRIP["cup"]["front_clear"].get("gain", 1.0) * min(1.0, w)
                if pn9_ > 0.0 and getattr(fl, "_grip_recording", False):
                    fl._grip_raw.setdefault(("front", ln, ls), {})[int(round(t * fl.fps))] = \
                        max(0.0, pn9_ + GRIP["cup"]["front_clear"].get("gap_m", 0.0)) * GRIP["cup"]["front_clear"].get("gain", 1.0) * min(1.0, w)
        if w < 0.999:
            continue
        # the grip's checks (round 36)
        C_ = GRIP["checks"]
        R_ = fl.report.setdefault("grip_frames", {})
        key_ = f"{ln}:{ls}/{fn}:{fs}"
        fr_ = int(round(t * fl.fps))
        r_ = {"frames": 1, "moved": dlt.length, "raised": ru_ > 0.5}
        his_segs = _segs(B, ls, ("Middle", "Ring"))
        tips = [Bf.tail(f"{fs}Hand{f}3") for f in ("Middle", "Ring")]
        r_["tips"] = max(min(_seg_d(p, a, b) for _f, _k, a, b in his_segs) for p in tips)
        pen = 0.0
        worst_ = None
        for _f, _k, a, b in _segs(Bf, fs, _FING + ("Thumb",)):
            for _g, _j, c, e in _segs(B, ls, _FING + ("Thumb",)):
                dd = _seg_seg(a, b, c, e)
                if r2 - dd > pen:
                    pen, worst_ = r2 - dd, (_f, _k, _g, _j)
        r_["pen"] = pen
        r_["worst"] = worst_
        th = B.tail(f"{ls}HandThumb3")
        pc = Bf.palm_point(fs, 0.0)
        yf2_, nf2_, tf2_ = Bf.palm(fs)
        q = th - pc
        r_["thumb_over"] = bool(q.dot(-nf2_) > C_["thumb_over_m"] and abs(q.dot(tf2_)) < 0.045 and -0.04 < q.dot(yf2_) < 0.11)
        if os.environ.get("GRIP_DUMP") and fr_ % 90 == 0:
            yl3_, nl3_, tl3_ = B.palm(ls)
            o_ = B.palm_point(ls, 0.0)
            loc3_ = lambda P_: "(%.3f %.3f %.3f)" % ((P_ - o_).dot(yl3_), (P_ - o_).dot(nl3_), (P_ - o_).z)
            print(f"GRIPDUMP {key_} t={t:.2f} [his frame: along his fingers, out of his palm, up] | his: thumb "
                  + " ".join(loc3_(B.head(f"{ls}HandThumb{k}")) for k in (1, 2, 3)) + " tip " + loc3_(B.tail(f"{ls}HandThumb3"))
                  + " | index " + " ".join(loc3_(B.head(f"{ls}HandIndex{k}")) for k in (1, 2, 3)) + " tip " + loc3_(B.tail(f"{ls}HandIndex3"))
                  + " | middle " + " ".join(loc3_(B.head(f"{ls}HandMiddle{k}")) for k in (1, 2, 3)) + " tip " + loc3_(B.tail(f"{ls}HandMiddle3"))
                  + " | her middle " + " ".join(loc3_(Bf.head(f"{fs}HandMiddle{k}")) for k in (1, 2, 3)) + " tip " + loc3_(Bf.tail(f"{fs}HandMiddle3"))
                  + " | her ring tip " + loc3_(Bf.tail(f"{fs}HandRing3")) + " pinky tip " + loc3_(Bf.tail(f"{fs}HandPinky3"))
                  + f" | his palm normal z {nl3_.z:.2f} fingers z {yl3_.z:.2f} worst {worst_}"
                  + " | target " + loc3_(ridge) + " her tips before " + " ".join(loc3_(p_) for p_ in tips0_)
                  + f" | move asked {dlt0_.length:.3f} made {dlt.length:.3f}", flush=True)
        if os.environ.get("GRIP_DEBUG") == "7" and fr_ % 4 == 0 and os.environ.get("GRIP_PAIR", key_) == key_ and not getattr(fl, "_grip_recording", False) \
                and getattr(fl, "_grip_raw2", None) is None and getattr(fl, "_grip_raw3", None) is None and getattr(fl, "_grip_raw3u", None) is None:
            yl3_, nl3_, tl3_ = B.palm(ls)
            o_ = B.palm_point(ls, 0.0)
            loc3_ = lambda P_: "(%.1f %.1f %.1f)" % tuple(100 * x_ for x_ in ((P_ - o_).dot(yl3_), (P_ - o_).dot(nl3_), (P_ - o_).z))
            gap_ = min(_seg_seg(a, b, c, e) for _f, _k, a, b in _segs(Bf, fs, _FING + ("Thumb",)) for _g, _j, c, e in _segs(B, ls, _FING + ("Thumb",)) + _palm_segs(B, ls)) - 0.017
            gm_ = {f: round(1000 * (min(_seg_seg(a, b, c, e) for _f, _k, a, b in _segs(Bf, fs, (f,)) for _g, _j, c, e in _segs(B, ls, _FING + ("Thumb",)) + _palm_segs(B, ls)) - 0.017)) for f in _FING}
            print(f"LOWDBG {key_} f {fr_} b {fl.grid.beat_at(t):.2f} gap {1000 * gap_:.1f} mm by finger {gm_} | asked {1000 * dlt0_.length:.0f} made {1000 * dlt.length:.0f} lift {1000 * lift_:.0f} (plan {1000 * (getattr(fl, '_grip_plan', None) or {}).get(('lift', fn, fs), {}).get(fr_, 0.0):.0f}) short of target {1000 * (ridge - (Bf.tail(f'{fs}HandMiddle3') + Bf.tail(f'{fs}HandRing3')) / 2).length:.0f} mm"
                  f" | curls { {f: round(v, 2) for f, v in (low_plan_ or {}).items()} } | target {loc3_(ridge)} her mid tip {loc3_(Bf.tail(f'{fs}HandMiddle3'))} ring {loc3_(Bf.tail(f'{fs}HandRing3'))} knuckle {loc3_(Bf.head(f'{fs}HandMiddle1'))} his mid {loc3_(B.head(f'{ls}HandMiddle2'))} {loc3_(B.head(f'{ls}HandMiddle3'))} {loc3_(B.tail(f'{ls}HandMiddle3'))}"
                  f" | her wrist {[round(x_) for x_ in Bf.wrist_angles(fs)]} his {[round(x_) for x_ in B.wrist_angles(ls)]} reach hers {(Bf.head(f'{fs}Hand') - Bf.head(f'{fs}Arm')).length:.2f} his palm n z {nl3_.z:.2f} her palm n z {Bf.palm(fs)[1].z:.2f}", flush=True)
        if os.environ.get("GRIP_DEBUG") == "4" and ru_ > 0.5 and uscale_:
            x9_ = (getattr(fl, "_grip_raw", {}) or {}).get(("uapdbg", fn, fs), {}).get(fr_)
            st9_ = {f: (_UAP_THUMB if f == "Thumb" else _UAP_STATES) for f in ("Thumb",) + tuple(_FING)}
            pn_, er_ = 0.0, {}
            if x9_ is not None:
                g9_ = fl._grip_plan[("uap", fn, fs)][fr_]
                o9_ = x9_["bd"] + g9_[0] @ x9_["ax"]
                for f in st9_:
                    i9_ = int(np.argmin(np.abs(np.array(st9_[f]) - g9_[1][f])))
                    P9_, Q9_ = x9_["F"][f][0][i9_] + o9_, x9_["F"][f][1][i9_] + o9_
                    pn_ = max(pn_, x9_["r2"] - _seg_seg_np(P9_[:, None], Q9_[:, None], x9_["B0"][None], x9_["B1"][None]).min())
                    got9_ = np.array([tuple(x[3]) for x in _segs(Bf, fs, (f,))])
                    er_[f] = round(1000 * float(np.linalg.norm(got9_ - np.array(Q9_), axis=1).max()))
                his_ = np.array([tuple(x[2]) for x in _segs(B, ls, _FING + ("Thumb",))])
                er_["his"] = round(1000 * float(np.linalg.norm(his_ - x9_["B0"][: len(his_)], axis=1).max()))
            print(f"UAPERR {key_} t={t:.3f} b={fl.grid.beat_at(t):.2f} planned pen {pn_ * 1000:.1f} got {pen * 1000:.1f} {worst_} off mm {er_} asked-made {(dlt0_ - dlt).length * 1000:.0f} "
                  f"w {w:.3f} ap_mid2 {ap_.get(('Middle', 2), 0):.0f}", flush=True)
            print(f"UAPGOT {key_} t={t:.3f} b={fl.grid.beat_at(t):.2f} pen {pen * 1000:.1f} {worst_} tips {r_['tips'] * 100:.1f} cm ru {ru_:.2f} asked {dlt0_.length:.3f} made {dlt.length:.3f} "
                  f"scale { {f: round(v, 1) for f, v in fl._grip_uscale[(fn, fs)][1].items()} if (fn, fs) in getattr(fl, '_grip_uscale', {}) else None} "
                  f"hers y ({Bf.palm(fs)[0].x:.2f} {Bf.palm(fs)[0].y:.2f} {Bf.palm(fs)[0].z:.2f}) n ({Bf.palm(fs)[1].x:.2f} {Bf.palm(fs)[1].y:.2f} {Bf.palm(fs)[1].z:.2f}) his y ({B.palm(ls)[0].x:.2f} {B.palm(ls)[0].y:.2f} {B.palm(ls)[0].z:.2f})", flush=True)
        if os.environ.get("GRIP_DEBUG") and (fr_ % 60 == 0 or (os.environ.get("GRIP_DEBUG") == "2" and pen > 0.004)):
            print(f"GRIPDBG {key_} t={t:.2f} worst {worst_} pen {pen:.4f} tips_d {r_['tips']:.3f} moved {dlt.length:.3f}"
                  f" raised {rb_last_.get((ln, ls, fn, fs), 0.0):.2f}", flush=True)
        R_.setdefault(key_, {})[fr_] = r_
    grip_tuck(fl, t, tkw_)


def box_hands_open(fl, t):
    """Partner 4's hands open on the box's faces (round 32's question 133): his fingers and thumb uncurled from the hook
    curl, by the box's reach weight, so no fingertip goes into the box."""
    if BOX is None or not BOX.get("open_hands"):
        return
    d = fl.dancers.get(BOX["who"])
    if d is None:
        return
    b = fl.grid.beat_at(t)
    r0, r1 = BOX["beats"]["reach"]
    if b < r0 or b >= BOX["beats"]["until"]:
        return
    w = smooth01((b - r0) / (r1 - r0))
    cl = d.cfg["body"]["curl_lead_conn"] if d.role == "lead" else d.cfg["body"]["curl_follow_conn"]
    O = BOX["open_hands"]
    for s in ("Left", "Right"):
        d.body.curl(s, -w * (cl[0] - O["fingers_deg"]), thumb=-w * ((cl[1] or 0.0) - O["thumb_deg"]))
        for ax, deg in O.get("thumb1", []):
            # (the thumb laid along the face: its base turned about its own axis, mirrored on the left hand but for X)
            sg = 1.0 if (s == "Right" or ax == "X") else -1.0
            b_ = DB.bn(f"{s}HandThumb1")
            d.body.basis[b_] = d.body.basis[b_] @ Matrix.Rotation(math.radians(sg * w * deg), 4, ax)
            d.body._dirty(b_)


def ground_z(x, y):
    """The ground's height at a floor point: 0 on the dance floor, the perimeter's beyond it (GROUND)."""
    if GROUND is None:
        return 0.0
    x0, x1 = GROUND["x"]
    y0, y1 = GROUND["y"]
    if x0 <= x <= x1 and y0 <= y:
        return 0.0
    if y > y1 and x0 <= x <= x1 and GROUND.get("open_side") == "+Y":
        return 0.0
    return float(GROUND["z"])
# and as the hold forms (its weight rising) in whips from that beat: his palm taken out of her back by at most this much a frame
# (CLOSED_PALM_RISE elsewhere; None: that), kept this much further off her back on its way round her while the hold's weight is
# under 0.7, easing to none by 1 (m), and that correction low-passed over FORM_TAU_S instead of SURFACE_TAU_S (s; None: that).
# Round 27: at 189 and 195 his palm came round her 4 cm a frame toward her back, reached it before the low-passed correction
# did, and was taken 3 cm out in a frame, his wrist and elbow jumping 4 to 7 cm. All off: 0.012 a frame took chorus 2's jumps
# 5 -> 3 (the most 4.9 -> 3.5 cm) but his fingers 3.4 -> 4.0 cm into her back (0.018: 4 jumps, 4.0 cm); 2 cm more room, or the
# correction over 0.03 s, made the jumps worse (7 and 6, his elbow 6.4 to 6.7 cm a frame) and brought 203's back
# Round 28: with CLOSED_PALM_DEEP_FORM and CLOSED_PALM_KEEP_FORM below, 1.2 cm a frame clears them: his palm kept 3 cm off her
# back while the hold forms, the push out starts before it reaches her and never needs more than that. Every jump at 189 and 195
# gone (5 -> 0); without the push kept whole, Partner 3's fingers at 195 3.4 -> 1.0 cm into her back, lane 0's lead's at 189 2.1
# -> 1.9, lane 5's at 209 2.0 -> 1.7. Kept 1.2 to 2 cm
# off with 1.5 cm a frame: also no jumps, his fingers 2.2 cm at 189; a faster push while his palm is in her (CLOSED_PALM_RISE_PEN
# 2 to 3 cm a frame) brought 1 to 4 jumps back; more room on the way round (FORM_ROOM_EXTRA) with it, or his fingers turning
# toward her spine only late in the hold's coming (FINGERS_SPINE_FORM), no better at 189 and his forearm into her upper arm at
# 203 3.6 -> 5.1 cm
CLOSED_PALM_RISE_FORM = 0.012
FORM_ROOM_EXTRA = 0.0
FORM_TAU_S = None
# (round 28) and as the hold forms in whips from that beat, his palm and fingers kept this far off her back instead of pressing
# CLOSED_PALM_DEEP in (m; - is clear of her; None: CLOSED_PALM_DEEP), so the push out starts before they reach her
CLOSED_PALM_DEEP_FORM = -0.03
FINGERS_SPINE_FORM = None       # (round 28) and his fingers turned toward her spine as the weight goes from [0] to [1] (None: as it is)
CLOSED_PALM_RISE_PEN = None     # and, while they are in her, out by up to this much a frame (m; None: CLOSED_PALM_RISE_FORM's)
# and this much of last frame's push kept while the hold forms (None: CLOSED_PALM_KEEP). Round 28: at 0.85 the push out, at most
# 1.2 cm a frame, levelled off near 6 cm with his fingers still up to 1.9 cm in her back (lane 0's lead at 189); kept whole, it
# builds until they are clear: his fingers at most 1.0 (189), 1.2 (195), 0.7 (203) and 0.7 cm (209), no jumps; 0.95 and 0.9: 1.8
# and 2.2 cm at 189
CLOSED_PALM_KEEP_FORM = 1.0
WHIP_FRAME_DEG = 20.0        # his chest turned to his left in the whip's closed hold, his right shoulder toward her (round 19)
FA_SMOOTH_TAU_S = 0.1         # his forearm off her back as one smooth push, low-passed over this (s; 0: the passes; round 21)
FA_SMOOTH_MAX_M, FA_SMOOTH_ITERS = 3.2, 7   # the most it pushes the pole (8 passes of 0.4 m), bisection steps
FA_SMOOTH_MARGIN_M = 0.003    # and how far off her surface it keeps the forearm's spheres (m)
FA_CAP_ALLOW_M = None         # (forearm, upper arm): how far into her torso's capsule each may go (m; None: the mesh alone.
# Round 21 tried (0.035, 0.008) and (0.025, 0): no change; with his hand on her back 14 cm from her spine the forearm's end is
# inside her torso's capsule whatever the elbow does)
FA_POLE_DEG_STEP = 0.0        # his elbow's pole in the hold turns by at most this a frame, as a direction (0: off. Round 20
# tried 4 and 8 degrees for the hand jumps at 3: no fewer; at 4 his right arm went past the shoulder gate, 253 arm-frames)
FA_POLE_STEP_M = 0.0          # the forearm passes' push on his elbow's pole changes by at most this a frame (0: off. Round 20
# tried 0.03 and 0.06 for the hand jumps at 3: no fewer, and his right arm past the shoulder gate, 68 to 104 arm-frames)
FA_PASSES = (8, 0.4, 0.5)    # his forearm off her back: passes, the elbow's pole pushed out by this much at 3 cm in, and up by
# this share of it (round 19; 4, 0.25 and none before)
SHB_HOLD_DEG = 30.0          # his right shoulder blade drawn forward round her in the closed hold, at most (degrees; 18 elsewhere)
# his raised arm off hers in the tuck (round 19): the room kept, the push added in a frame at most, the share kept a frame on
TUCK_ARMS_ROOM_M = 0.01
TUCK_ARMS_STEP_M = 0.06
TUCK_ARMS_KEEP = 0.92
TUCK_HER_TORSO_STEP_M = 0.0     # her raised arm off his chest in the tuck: the push added in a frame at most (0: off. Round 20
# tried 0.06: her arm 2.8 -> 1.5 cm into his chest, but his forearm 4.8 -> 7.3 cm into her arm and 16 elbow jumps)
TUCK_FREE_CLEAR_EXTRA_M = 0.03  # her free hand this much further from his torso than free_clear in the tuck turn
TUCK_SHB_DEG = 30.0          # her raised shoulder blade's reach in the tuck turn, at most (degrees; round 19)
HOLD_LETGO_W = 0.0      # her hand leaves his arm over the whole release (round 17: by 0.24 of the weight, as round 11 had it in
# the close hold, it came down at 1.14 m/s from the open hold's wider reach)
HOLD_HAND_KEEP, HOLD_HAND_RISE_M = 0.8, 0.015   # (that push kept from the last frame, and its rise in one)
HOLD_HAND_DEEP_M = 0.004      # her palm at most this far into his upper arm in the hold, as the audit measures
CLOSED_HAND_ON_ARM = 0.45     # where her left hand rests along his upper arm in the whip's closed hold (shoulder 0; 0.5 in the
# close hold. Round 17: in the open hold, halfway down, her elbow jumped 6 cm and her hand 36 cm more often. Round 18: with his
# elbow up, at 0.35 her hand came up by her face and jumped 3 to 6 cm as its push off her face came and went)
LEAD_FREE_CLEAR_EXTRA_M = 0.08  # a lead's free hand keeps this much further from her than free_clear (his fingers)
OWN_HEAD_CLEAR_M = 0.01       # a forearm or hand at least this clear of the dancer's own head mesh (hair included)
WHIP_LEAD_DIP_CUT = 0.7      # the share of his dip taken out in the whip's closed turn (he stands taller)
WHIP_LEAD_KNEE_CUT = 0.35    # and of his soft knees' drop (more raised him above his own standing height elsewhere)
LEG_CLEAR_M = 0.004           # a partner's legs kept this far apart (their capsules; round 10)
ARCH_LEAD_M = 0.15

def swivel_path(tab):
    """The elbow's angle round the shoulder-to-wrist line through a stretch of frames (radians, in each frame's carried
    reference), from `_scan_swivel`'s rows: the cheapest path from where the elbow would be at the stretch's start to
    where it would be at its end, changing by at most two grid steps a frame, staying near where it would be, out of
    her head, away from the partner's head and off her torso. So it takes one way round her head, and where the angle
    it would have jumps (the pole near the arm's line), it goes across at that rate."""
    n, N = len(tab), SWIVEL_N
    th = np.arange(N) * 2.0 * math.pi / N
    phi = np.array([r[2] for r in tab])
    U = np.zeros((n, N))
    Un = np.zeros((n, N))
    for i, r in enumerate(tab):
        row = r[3]
        pen = np.array([x[0] for x in row])
        dp = np.array([x[1] for x in row])
        tor = np.array([x[2] for x in row])
        dv = (th - phi[i] + math.pi) % (2.0 * math.pi) - math.pi
        U[i] = 0.4 * (dv / math.pi) ** 2 + np.where(pen > -SWIVEL_CLEAR_M, 40.0 + 400.0 * (pen + SWIVEL_CLEAR_M) / 0.01, 0.0)
        U[i] += 30.0 * np.maximum(0.0, (0.20 - dp) / 0.05) ** 2 + 20.0 * np.maximum(0.0, (0.14 - tor) / 0.04) ** 2
        U[i] += 40.0 * np.maximum(0.0, (0.10 - np.array([x[3] for x in row])) / 0.03) ** 2     # (her upper arm off his arms)
        # (her forearm off his face, eased in from the stretch's ends so the elbow isn't held out and let go in a few frames)
        Un[i] = 40.0 * DS.smoother(min(i, n - 1 - i) / SWIVEL_NOSE_EASE) * \
            np.maximum(0.0, (SWIVEL_NOSE_M - np.array([x[4] for x in row])) / 0.04) ** 2
    def way(V):
        V = V.copy()
        for i in (0, n - 1):
            k0 = int(round(phi[i] / (2.0 * math.pi / N))) % N
            keep = V[i, k0]
            V[i, :] = 1e9
            V[i, k0] = keep
        C, B_ = V[0].copy(), np.zeros((n, N), int)
        for i in range(1, n):
            cand = np.stack([C[(np.arange(N) - d) % N] + SWIVEL_W_STEP * d * d for d in range(-2, 3)])
            b = np.argmin(cand, axis=0)
            C = cand[b, np.arange(N)] + V[i]
            B_[i] = (np.arange(N) - (b - 2)) % N
        k = int(np.argmin(C))
        path = [k]
        for i in range(n - 1, 0, -1):
            k = int(B_[i, k])
            path.append(k)
        return np.array(path[::-1])
    p_ = way(U)
    # (only a stretch that would otherwise bring her forearm within SWIVEL_NOSE_NEED of his nose: the others are clear, and
    # held out for nothing the elbow had to catch up in a few frames as the stretch ended; round 14)
    if min(tab[i][3][int(k_)][4] for i, k_ in enumerate(p_)) < SWIVEL_NOSE_NEED:
        p_ = way(U + Un)
    a = th[p_]
    y = a[0] + np.r_[0.0, np.cumsum((np.diff(a) + math.pi) % (2.0 * math.pi) - math.pi)]
    y = np.convolve(np.pad(y, 2, mode="edge"), np.array([1, 4, 6, 4, 1]) / 16.0, "valid")
    # (ending exactly where the elbow would be either side of the stretch)
    d0 = (phi[0] - y[0] + math.pi) % (2.0 * math.pi) - math.pi
    d1 = (phi[-1] - y[-1] + math.pi) % (2.0 * math.pi) - math.pi
    return y + d0 + (d1 - d0) * np.linspace(0.0, 1.0, n)


def hip_curve(Z, rise):
    """The hips' height over a span (m, per frame) from the height each frame's legs allow: never higher, going down
    ahead of a low point and coming back after it at most `rise` a frame, with the corners rounded. (As a height, not
    as a drop from the standing height: that moves with the dip after each step, and carried across frames it took her
    anchor 2 cm deeper; round 13.)"""
    Z = np.asarray(Z, float)
    y = Z.copy()
    for k in range(1, len(y)):
        y[k] = min(y[k], y[k - 1] + rise)
    for k in range(len(y) - 2, -1, -1):
        y[k] = min(y[k], y[k + 1] + rise)
    y = np.convolve(np.pad(y, 2, mode="edge"), np.array([1, 4, 6, 4, 1]) / 16.0, "valid")
    return np.minimum(y, Z)


def knee_curve(A, step, cap=None):
    """A knee's turn over a span (radians, per frame) from what each frame needs alone: one direction for each stretch
    of contact (gaps up to 3 frames), rising to it ahead of the contact and coming back after, at most `step` a frame,
    with the corners rounded."""
    cap = math.radians(KNEE_TURN_MAX) if cap is None else cap
    A = np.clip(np.asarray(A, float), -cap, cap)
    on, n, i = np.abs(A) > math.radians(1.0), len(A), 0
    while i < n:
        if not on[i]:
            i += 1
            continue
        last, j = i, i
        while j + 1 < n and j + 1 - last <= 3:
            j += 1
            if on[j]:
                last = j
        sg = 1.0 if A[i:last + 1].sum() >= 0 else -1.0
        A[i:last + 1] = sg * np.maximum(sg * A[i:last + 1], 0.0)
        i = last + 1
    up, dn = np.maximum(A, 0.0), np.maximum(-A, 0.0)
    for x in (up, dn):
        for k in range(1, n):
            x[k] = max(x[k], x[k - 1] - step)
        for k in range(n - 2, -1, -1):
            x[k] = max(x[k], x[k + 1] - step)
    y = up - dn
    # (rounded twice: a knee's turn starting and stopping at the full rate was a frame jump at each corner; round 14)
    for _ in range(2):
        y = np.convolve(np.pad(y, 2, mode="edge"), np.array([1, 4, 6, 4, 1]) / 16.0, "valid")
    return y


class Dancer:
    def __init__(self, name, track, coll, rig, cfg, dims):
        self.name, self.track, self.coll, self.rig = name, track, coll, rig
        self.role = track.role
        self.cfg = cfg
        self.body = DB.Body(rig)
        self.dims = dims
        self.rec = DB.Rec(self.body)
        if GRIP is not None:
            # (the fingers keyed: they take the grip per frame; round 36)
            self.rec = DB.Rec(self.body, bones=DB.KEYED + DB.FINGERS)
        if BOX is not None and BOX.get("open_hands") and name == BOX["who"]:
            # (his fingers keyed: they open on the box; round 33)
            self.rec = DB.Rec(self.body, bones=DB.KEYED + DB.FINGERS)
        Bc = cfg["body"]
        # static finger curls (not keyed): a light hook on the connection hands, relaxed otherwise
        cl = Bc["curl_lead_conn"] if self.role == "lead" else Bc["curl_follow_conn"] if self.role == "follow" \
            else Bc["curl_free"]
        for s in ("Left", "Right"):
            self.body.curl(s, cl[0], cl[1])
        self.body.keep()
        DB.apply_static(self.body, DB.FINGERS)
        self.hip_rel = {s: self.body.rinv[DB.bn("Hips")] @ self.body.rest[DB.bn(f"{s}UpLeg")] for s in ("Left", "Right")}
        self.kp = []
        self.state = {}
        self.plan = None
        self.swv_mode, self.fps_, self.hip_plan = None, 30, {}
        self.swv_flag, self.swv_want, self.swv_tab = {"Left": {}, "Right": {}}, {"Left": set(), "Right": set()}, {"Left": {}, "Right": {}}
        self._swv_e = {}
        self.swv_plan = {"Left": {}, "Right": {}}
        self._shb_pre = {}      # each shoulder blade before this frame's first arm solve (t, matrix)


    # feet ----------------------------------------------------------------
    def foot_pose(self, side, ref, fyaw, pitch, lift):
        """Ankle position and foot / toe orientations from the choreography's floor point (between heel and ball),
        yaw (degrees), pitch (+ heel up about the ball, - toe up about the heel) and lift."""
        F = self.dims["feet"][side]
        Rz = Matrix.Rotation(math.radians(fyaw + 90.0), 3, "Z")
        Rp = Matrix.Rotation(math.radians(pitch), 3, "X")
        P = v3(ref)
        if pitch >= 0:
            piv = P + Rz @ (F["ball"] - F["ref"])
            ank = piv + Rz @ Rp @ (F["ankle"] - F["ball"])
            Rt = Rz
        else:
            piv = P + Rz @ (F["heel"] - F["ref"])
            ank = piv + Rz @ Rp @ (F["ankle"] - F["heel"])
            Rt = Rz @ Rp
        ank.z += lift
        rf = self.body.rest[DB.bn(f"{side}Foot")].to_3x3()
        rt = self.body.rest[DB.bn(f"{side}ToeBase")].to_3x3()
        return ank, Rz @ Rp @ rf, Rt @ rt

    def _foot_ground(self, F, ref, planted, key, t):
        """The ground under a foot (ground_z): planted, where it stands; swinging from one level to another, up to the
        higher early in the swing (GROUND_STEP_RISE) or down late, GROUND_STEP_CLEAR over the step as it crosses."""
        if GROUND is None:
            return 0.0
        if planted or key is None:
            return ground_z(float(ref[0]), float(ref[1]))
        tr = self.track
        ks = tr.feet[F]
        try:
            i = next(j for j, k_ in enumerate(ks) if k_ is key)
        except StopIteration:
            return ground_z(float(ref[0]), float(ref[1]))
        prev = ks[i - 1] if i > 0 else key
        g0 = ground_z(float(prev.pos[0]), float(prev.pos[1]))
        g1 = ground_z(float(key.pos[0]), float(key.pos[1]))
        if g0 == g1:
            return g0
        t_off = getattr(key, "t_off", None) or key.t
        u = min(max((t - t_off) / max(key.t - t_off, 1e-6), 0.0), 1.0)
        if g1 > g0:
            a = smooth01(u / GROUND_STEP_RISE)
        else:
            a = smooth01((u - (1.0 - GROUND_STEP_RISE)) / GROUND_STEP_RISE)
        return g0 + (g1 - g0) * a + GROUND_STEP_CLEAR * math.sin(math.pi * u)

    def lower(self, t, partner_xy=None, partner_w=1.0):
        """Hips, spine and legs for time t; returns the dancer's frame (pelvis point, forward, left)."""
        B, tr, Bc = self.body, self.track, self.cfg["body"]
        B.reset()
        if abs(t - getattr(self, "_t_low", t - 1.0 / 30.0)) > 0.05:
            B.twist_last = {}       # not the frame after the last one solved: no twist to carry over
            B.wrist_last = {}
        self._t_low = t
        yaw = float(tr.yaw(t)[0])
        lean = float(tr.lean(t)[0])
        wl_ = self.whip_w(t)
        if wl_ > 0:
            lean = lean + (WHIP_LEAN_DEG - lean) * wl_
        pel = tr.pelvis(t)
        dip = tr.dip_at(t, tr.style["dip"], Bc["dip_tau"])
        dip += float(tr.duck(t)[0]) if hasattr(tr, "duck") else 0.0      # under his arm in the underarm pass
        knee_drop = Bc["knee_drop"]
        if tr.role == "lead":
            # taller in the whip's triple: most of his dip after each step, and of his soft knees' drop, taken out
            # from 2.5 to 5.5 (round 12: with a step every half count his knees stayed bent, more than a social
            # whip's)
            ww_ = self.whip_w(t)
            if ww_ > 0:
                dip *= 1.0 - WHIP_LEAD_DIP_CUT * ww_
                knee_drop *= 1.0 - WHIP_LEAD_KNEE_CUT * ww_
        twist = float(tr.twist(t)) if hasattr(tr, "twist") else 0.0
        f = Vector((math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), 0))
        l = Vector((-f.y, f.x, 0))
        # the lean is away from the partner (counter-balance in the stretch, into the compression); alone, back
        # from the facing
        away = -f
        if partner_xy is not None:
            dd = Vector((pel[0] - partner_xy[0], pel[1] - partner_xy[1], 0))
            if dd.length > 0.05:
                # eased by how much they are still dancing together (a switch moved the whole upper body)
                away = (-f).lerp(dd.normalized(), partner_w)
                away = away.normalized() if away.length > 1e-6 else -f
        lax = Z.cross(away).normalized()
        feet = {}
        swing_w = {}
        gfeet_ = {}
        self.state["feet"] = {}
        for s, F in (("Left", "L"), ("Right", "R")):
            ref, fyaw, pitch, lift, planted, key = tr.foot_at(F, t)
            if not planted and key is not None and getattr(key, "t_off", None) is not None and key.t > key.t_off:
                # (by time, not by the share of the swing: a quick step's swing is three frames, and the hips dropped
                # 7 cm in one as the foot came to land; they let go over 0.1 s after the foot leaves, and take it
                # again over the 0.2 s before it lands)
                swing_w[s] = max(1.0 - smooth01((t - key.t_off) / 0.10), smooth01((t - (key.t - 0.20)) / 0.20))
            if planted and getattr(key, "pivot", False):
                # a turning step pivots on the ball: keep the ball where it landed
                y0 = float(tr.yaw(key.t)[0]) + key.yaw_rel
                Fd = self.dims["feet"][s]
                bl = Fd["ball"] - Fd["ref"]
                R0 = Matrix.Rotation(math.radians(y0 + 90.0), 3, "Z")
                R1 = Matrix.Rotation(math.radians(fyaw + 90.0), 3, "Z")
                ball = v3(ref) + R0 @ bl
                q = ball - R1 @ bl
                ref = (q.x, q.y)
                pitch = max(pitch, 8.0)
            feet[s] = self.foot_pose(s, ref, fyaw, pitch, lift)
            gz_ = self._foot_ground(F, ref, planted, key, t)
            if gz_:
                feet[s][0].z += gz_
            gfeet_[s] = gz_
            self.state["feet"][s] = (planted, key, feet[s][0].copy())
        # hips: the pelvis carries a third of the lean and the hips' twist; as high as both legs reach (soft
        # knees), dipping after steps
        # the stretch's counter-lean is carried by the legs (the feet ahead of the hips) and the pelvis; the chest
        # stays about over the hips (she sits back into it, the shoulders don't go back); into a compression, a
        # little forward through the spine
        lp = (0.4 if lean > 0 else 0.35) * lean
        lsp = -0.55 * lean if lean > 0 else 0.65 * lean
        if wl_ > 0:
            lsp = lsp + (WHIP_LEAN_SPINE * lean - lsp) * wl_
        R3 = Quaternion(lax, math.radians(lp)).to_matrix() @ Matrix.Rotation(math.radians(yaw + twist + 90.0), 3, "Z")
        rh = B.rest[DB.bn("Hips")]
        z0 = rh.translation.z - knee_drop - dip
        if gfeet_.get("Left") or gfeet_.get("Right"):
            # (on the perimeter: the hips as high as the ground under the foot the weight is on, shared between them)
            w_ = float(tr.weight(t)) if hasattr(tr, "weight") else 0.5
            z0 += w_ * gfeet_.get("Left", 0.0) + (1.0 - w_) * gfeet_.get("Right", 0.0)
        M = (R3 @ rh.to_3x3()).to_4x4()
        M.translation = Vector((pel[0], pel[1], z0))
        k = Bc["leg_reach"]
        L = self.dims["leg"]
        z = z0
        for s in ("Left", "Right"):
            hj = (M @ self.hip_rel[s]).translation
            a = feet[s][0]
            dxy = math.hypot(hj.x - a.x, hj.y - a.y)
            if dxy < k * L:
                zs = a.z + math.sqrt((k * L) ** 2 - dxy ** 2) + (z0 - hj.z)
                # a swinging foot holds the hips down only as it leaves the floor and as it comes to land, not in
                # the air between (the knee bends to carry it; round 7: the trailing foot kept her low after it
                # lifted)
                ws = swing_w.get(s, 1.0)
                z = min(z, z0 - (z0 - zs) * ws if zs < z0 else zs)
            pl_, key_ = self.state["feet"][s][0], self.state["feet"][s][1]
            if not pl_ and key_ is not None and key_.kind != "kick" and key_.t - 0.20 < t < key_.t:
                # coming to land: the hips take the height the leg will need where the foot lands, with the hips
                # where they will be then, over the 0.2 s before (round 9: the whip's turning step on 4 lands 36 cm
                # from her hip, and the last 13 cm of the swing took her hips down 4.5 cm in one frame)
                wa = smooth01((t - (key_.t - 0.20)) / 0.20)
                yq = float(tr.yaw(key_.t)[0])
                twq = float(tr.twist(key_.t)) if hasattr(tr, "twist") else 0.0
                pq = tr.pelvis(key_.t)
                Mq = ((Quaternion(lax, math.radians(lp)).to_matrix() @
                       Matrix.Rotation(math.radians(yq + twq + 90.0), 3, "Z")) @ rh.to_3x3()).to_4x4()
                Mq.translation = Vector((pq[0], pq[1], z0))
                hq = (Mq @ self.hip_rel[s]).translation
                fyq = yq + key_.yaw_rel if key_.pivot else key_.yaw
                aq = self.foot_pose(s, key_.pos, fyq, max(key_.pitch, 8.0) if key_.pivot else key_.pitch, 0.0)[0]
                gq_ = ground_z(float(key_.pos[0]), float(key_.pos[1]))
                if gq_:
                    aq.z += gq_
                dq = math.hypot(hq.x - aq.x, hq.y - aq.y)
                if dq < k * L:
                    zq = aq.z + math.sqrt((k * L) ** 2 - dq ** 2) + (z0 - hq.z)
                    if zq < z0:
                        z = min(z, z0 - (z0 - zq) * wa)
        # (the hips at the height planned over the span, `Floor._plan_knees`: as a far foot lifted, what it had been
        # holding down let go in one frame, the hips popping up to 4.6 cm; round 13)
        pz_ = self.hip_plan.get(int(round(t * self.fps_)))
        if pz_ is not None:
            z = min(z, pz_)
        M.translation.z = z
        self.state["hip_drop"] = z0 - z
        B.set_M("Hips", M)
        # spine: the rest of the lean, and a twist of the chest toward the partner. The twist fades out as her back
        # comes round to him (it used to flip from +50 to -50 degrees as the partner passed behind her: the 1,248
        # deg/s spike in round 2's tuck turns) and while she turns fast (a turn takes the body round as one)
        tw = 0.0
        if partner_xy is not None:
            d = Vector((partner_xy[0] - pel[0], partner_xy[1] - pel[1], 0))
            if d.length > 0.05:
                a = math.degrees(math.atan2(d.y, d.x)) - yaw
                a = (a + 180) % 360 - 180
                yr = (float(tr.yaw(t + 0.02)[0]) - float(tr.yaw(t - 0.02)[0])) / 0.04
                fade = (1 - smooth01((abs(a) - 90) / 60)) * (1 - smooth01((abs(yr) - 90) / 210))
                tw = clamp(a, -50, 50) * 0.45 * fade * partner_w
        # the chest turned against the hips on purpose: his frame in a tuck, her upper body's wind-up
        fr = float(tr.frame(t)[0]) if hasattr(tr, "frame") else 0.0
        if wl_ > 0 and tr.role == "lead":
            # (his chest turned to his left in the whip's closed hold, his right shoulder toward her, so his hand reaches
            # her shoulder blade with his arm round her; round 19)
            fr += WHIP_FRAME_DEG * wl_
        for b, kl, kt in (("Spine", 0.3, 0.3), ("Spine1", 0.35, 0.35), ("Spine2", 0.35, 0.35)):
            # the chest turns toward the partner and against the hips' twist (contra-body)
            q = (Quaternion(Z, math.radians((tw + fr) * kt - twist * kt * 1.25)) @
                 Quaternion(lax, math.radians(lsp * kl)))
            B.turn(b, q)
        # legs
        for s in ("Left", "Right"):
            ank, Rf, Rt = feet[s]
            fy = Rf @ B.rest[DB.bn(f"{s}Foot")].to_3x3().inverted() @ Vector((0, -1, 0))
            fy.z = 0
            fy.normalize()
            hip = B.head(f"{s}UpLeg")
            side = 1 if s == "Left" else -1
            pole = (hip + ank) / 2 + fy * 0.6 + l * side * 0.06
            B.two_bone(f"{s}UpLeg", f"{s}Leg", ank, pole, reach=1.0)
            B.orient(f"{s}Foot", Rf)
            B.orient(f"{s}ToeBase", Rt)
            self.state.setdefault("leg", {})[s] = (ank.copy(), pole.copy(), Rf.copy(), Rt.copy())
        self.state.update(yaw=yaw, f=f, l=l, tw=tw, fr=fr, pel=B.head("Hips"), shb_max_Right=18.0, shb_max_Left=18.0,
                          wrist_lim_Right=None, wrist_lim_Left=None)
        return self.state

    # arms ----------------------------------------------------------------
    def free_target(self, side, t, partnered):
        """A free hand's palm point, finger direction, palm normal and elbow pole; taken toward a hand target from outside
        the dance where one is given (HAND_TARGETS, round 32)."""
        own = self._free_target_own(side, t, partnered)
        if HAND_TARGETS is None:
            return own
        ht = HAND_TARGETS(self, side, t)
        if not ht or ht[0] <= 0.0:
            return own
        w, P, y, n, pole = ht
        return (own[0].lerp(P, w), own[1].lerp(y, w).normalized(), own[2].lerp(n, w).normalized(), own[3].lerp(pole, w))

    def _free_target_own(self, side, t, partnered):
        """A free hand's palm point, finger direction, palm normal and elbow pole."""
        B, st = self.body, self.state
        yaw = st["yaw"] + st["tw"] + st.get("fr", 0.0)
        f = Vector((math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), 0))
        l = Vector((-f.y, f.x, 0))
        sg = 1.0 if side == "Left" else -1.0
        Ph = st["pel"]
        S = B.head(f"{side}Arm")
        u = self.track.style["free_arm"]
        hw = self.dims["hip_w"] + 0.07
        if self.role == "instructor" and side == "Right":
            r = float(np.clip(self.track.raise_r(t)[0], 0.0, 1.0))      # keyed unhurried (minimum jerk)
            low = (Ph + sg * hw * l + 0.08 * f - 0.03 * Z, (-Z + 0.3 * f).normalized(), -sg * l)
            hi = (S + sg * 0.24 * l + 0.06 * f + 0.40 * Z, Z.copy(), f.copy())
            P = low[0].lerp(hi[0], r)
            y = low[1].lerp(hi[1], r).normalized()
            n = low[2].lerp(hi[2], r).normalized()
            pole = S + sg * l * (0.15 + 0.3 * r) - Z * (0.4 - 0.45 * r) - f * 0.2 * (1 - r)
            return P, y, n, pole
        style, amt, ease = self.plan.arm_style_at(self.track, t) if self.plan is not None else (None, 0.0, 0.0)
        if partnered and self.role == "follow":
            # the free arm in a pass or a turn: forearm forward at the waist, palm down; styled, it sweeps out to
            # the side and up (the Follow's, highest)
            P0 = Ph + sg * (hw + 0.02 * u) * l + (0.16 + 0.06 * u) * f + (0.05 + 0.05 * u) * Z
            y0 = (f + sg * 0.3 * l - 0.15 * Z).normalized()
            n0 = (-Z * 0.8 - sg * l * 0.3).normalized()
            pole0 = S + sg * l * 0.28 - Z * 0.35 - f * 0.15
            ah_ = self.state.get("arch_hold", 0.0)
            if self.plan is not None and getattr(DS, "TUCK_MODEL_ON", None):
                # (stage 3v: in the push model's tuck her free arm tucked in through the spin, him stepped in close: held as the dance's
                # turning arm, the arm-avoid lifted her elbow to her shoulder with her hand at her waist, internal rotation 88-177 and
                # forearm 90-167 past at 1256-1266 by the joint check)
                tmw_ = 0.0
                for b0_, nm_, n_ in getattr(self.track, "patterns", []):
                    if nm_ == "TUCK" and (self.track.name, int(round(b0_))) in DS.TUCK_MODEL_ON:
                        c_ = self.plan.grid.beat_at(t) - b0_ + 1.0
                        tmw_ = max(tmw_, DS.smoother((c_ - 3.2) / 0.35) * (1.0 - DS.smoother((c_ - 5.0) / 0.5)))
                if tmw_ > 0:
                    # (round 5: in, but the hand a little further out to her side and the elbow a little forward, not behind her: tucked as
                    # through the underarm pass her humerus went 63-66 behind her side with 86 of internal rotation, 1-3 past at 1263-1273)
                    P0 = P0.lerp(Ph + sg * 0.12 * l + 0.18 * f + 0.10 * Z, tmw_)
                    pole0 = pole0.lerp(S + sg * l * 0.14 - Z * 0.45 + f * 0.05, tmw_)
            if ah_ > 0:
                # through the underarm pass and her turn by his side, the free arm tucked in: the hand in front of
                # her waist near her middle, the elbow down by her side (round 9: held out at the side, her upper
                # arm went 9 to 10 cm into his body as she finished her turn by his right side)
                P0 = P0.lerp(Ph + sg * 0.07 * l + 0.17 * f + 0.10 * Z, ah_)
                pole0 = pole0.lerp(S + sg * l * 0.06 - Z * 0.45 - f * 0.08, ah_)
            # turning fast with him close, the free arm stays in (a sweep out to the side would swing through him);
            # her turning speed averaged over most of a second, so the arm comes in and goes out unhurried
            tr_ = self.track
            yr = abs(float(tr_.yaw(t + 0.6)[0]) - float(tr_.yaw(t - 0.6)[0])) / 1.2
            ease = ease * (1.0 - DS.smoother((yr - 80.0) / 220.0)) * (1.0 - self.state.get("arch_hold", 0.0))
            if style == "sweep" and amt > 0 and ease > 0:
                hgt = -0.24 + 0.16 * min(1.0, amt)
                P1 = S + sg * 0.36 * l + 0.20 * f + hgt * Z
                y1 = (sg * l * 0.9 + 0.25 * f + 0.25 * Z * min(1.0, amt)).normalized()
                n1 = (-Z * 0.85 + 0.3 * f).normalized()
                pole1 = S + sg * l * 0.15 - Z * 0.30 - f * 0.25
                e = ease
                return P0.lerp(P1, e), y0.lerp(y1, e).normalized(), n0.lerp(n1, e).normalized(), pole0.lerp(pole1, e)
            if style == "hip" and amt > 0:
                P1 = Ph + sg * (hw - 0.03) * l + 0.02 * f + 0.06 * Z
                y1 = (-Z * 0.6 - f * 0.5 + sg * 0.1 * l).normalized()
                n1 = (-sg * l).normalized()
                pole1 = S + sg * l * 0.35 - Z * 0.2 - f * 0.25
                e = ease * min(1.0, amt)
                return P0.lerp(P1, e), y0.lerp(y1, e).normalized(), n0.lerp(n1, e).normalized(), pole0.lerp(pole1, e)
            return P0, y0, n0, pole0
        if partnered:
            P = Ph + sg * hw * l + 0.14 * f + 0.02 * Z
            y = (f * 0.6 - Z * 0.7 + sg * 0.15 * l).normalized()
            n = (-sg * l * 0.8 - Z * 0.2).normalized()
            pole = S + sg * l * 0.2 - Z * 0.4 - f * 0.25
            if style == "waist" and amt > 0:
                # the lead's free hand at his waist, in front, the elbow bent
                P1 = Ph + sg * 0.15 * l + 0.25 * f + 0.15 * Z
                y1 = (-sg * l * 0.8 + 0.3 * f).normalized()
                n1 = (-f * 0.7 - Z * 0.3).normalized()
                pole1 = S + sg * l * 0.25 - Z * 0.35 - f * 0.1
                e = ease * min(1.0, amt)
                return P.lerp(P1, e), y.lerp(y1, e).normalized(), n.lerp(n1, e).normalized(), pole.lerp(pole1, e)
            return P, y, n, pole
        # relaxed, swinging against the legs when walking
        sw = 0.0
        feet = st["feet"]
        other = "Right" if side == "Left" else "Left"
        fo = feet[other][2]
        sw = clamp((fo - Ph).dot(f) / 0.3, -1, 1) * 0.11
        P = Ph + sg * hw * l + (0.07 + sw) * f - 0.11 * Z
        y = (-Z + (0.3 + sw) * f).normalized()
        n = -sg * l
        pole = S + sg * l * 0.12 - f * 0.3 - Z * 0.4
        return P, y, n, pole

    def arm(self, side, P, y, n, pole, t=None):
        """Shoulder blade toward a far target, the arm by two-bone IK so the palm point lands on P (two passes on
        the wrist target), the hand turned within the wrist limits. Returns the reach ratio (wanted distance from
        the shoulder over the arm's length; over the reach limit the arm stops short)."""
        B = self.body
        Bc = self.cfg["body"]
        # solved again in the same frame (the closed hold's touch-up), the shoulder blade starts from where it was
        # before this frame's first solve, not turned twice
        pre = self._shb_pre.get(side)
        if t is not None and pre is not None and pre[0] == t:
            B.set_M(f"{side}Shoulder", pre[1].copy())
        elif t is not None:
            self._shb_pre[side] = (t, B.M(f"{side}Shoulder").copy())
        shb = B.head(f"{side}Shoulder")
        ah = B.head(f"{side}Arm")
        Lm = self.dims["arm"]
        ratio = (P - ah).length / Lm
        # a far hand draws the shoulder blade (and the arm) forward toward it, up to 18 degrees (his right in the whip's
        # closed hold up to SHB_HOLD_DEG)
        kx = clamp((ratio - 0.72) / 0.22, 0, 1)
        if kx > 0:
            v0, v1 = ah - shb, P - shb
            q = v0.rotation_difference(v1)
            ang = min(q.angle * 0.5 * kx, math.radians(self.state.get(f"shb_max_{side}", 18.0)))
            if q.angle > 1e-4:
                B.turn(f"{side}Shoulder", Quaternion(q.axis, ang))
        W = P - y * 0.05 - n * 0.018
        r = 0.0
        # the palm onto P: the wrist target corrected by what is still missing, damped after the first pass. Where the
        # hand can't turn as asked (the wrist's limits), where the palm ends up depends on the forearm's direction, and
        # three full corrections settled into a 2-cycle: the palm 2 cm off every other frame, the wrist jumping 3 to
        # 4 cm (round 12: the whip's joined hands, low and close to her)
        for it_ in range(ARM_PASSES):
            _, r = B.two_bone(f"{side}Arm", f"{side}ForeArm", W, pole, reach=Bc["arm_reach"])
            B.hand_to(side, y, n, lim=self.state.get(f"wrist_lim_{side}"))
            e = P - B.palm_point(side)
            if e.length < 0.0015:
                break
            W = W + e * (1.0 if it_ == 0 else 0.6)
        # a raised arm goes beside or over the dancer's own head along a path planned over the span (`Floor._plan_elbows`,
        # round 13). Round 9 turned the elbow away from the head frame by frame; as the shoulder-to-wrist line swept
        # across her head, "away" changed sides in one frame and her elbow crossed her head with it, up to 36 cm
        fk = None if t is None else int(round(t * self.fps_))
        own_ = self.state.get(f"pole_own_w_{side}", 1.0) if t is not None and self.state.get(f"pole_own_{side}") == t else 0.0
        if own_ >= 0.999:
            return r        # (round 41e: the hold's own elbow places: no planned swivel, no turn off her own head)
        if self.swv_mode == "flag":
            if fk is not None:
                self.swv_flag[side][fk] = self._swivel_flag(side, W, pole)
            return r
        if self.swv_mode == "scan":
            if fk in self.swv_want[side]:
                self.swv_tab[side][fk] = self._scan_swivel(side, W, y, n, pole, fk)
            return r
        nd = self.swv_plan[side].get(fk) if fk is not None else None
        if nd is not None:
            S_ = B.head(f"{side}Arm")
            ax_ = W - S_
            u_ = ax_.normalized()
            cur = nd - u_ * nd.dot(u_)
            if own_ > 0.0 and ax_.length > 1e-4:
                # (the planned way blended with the arm's own place by that place's weight: round 41h)
                pc_ = pole - S_
                pc_ = pc_ - u_ * pc_.dot(u_)
                if pc_.length > 1e-6 and cur.length > 1e-6:
                    cur = cur.normalized().lerp(pc_.normalized(), own_)
            if ax_.length > 1e-4 and cur.length > 1e-4:
                pole = S_ + u_ * (0.5 * ax_.length) + cur.normalized() * 0.4
                for _ in range(3):
                    _, r = B.two_bone(f"{side}Arm", f"{side}ForeArm", W, pole, reach=Bc["arm_reach"])
                    B.hand_to(side, y, n, lim=self.state.get(f"wrist_lim_{side}"))
                    e = P - B.palm_point(side)
                    if e.length < 0.0015:
                        break
                    W = W + e * 0.6
            return r
        # (an arm the plan doesn't take: folded on the partner in the hold, with its hand by the shoulder, the elbow
        # turned from the head as it is needed)
        hc = B.mid("Head")
        S_ = B.head(f"{side}Arm")
        for k_ in range(4):
            need = (self.own_head_pen(side) + OWN_HEAD_CLEAR_M) * (1.0 - own_)
            if need <= 0:
                break
            ax_ = W - S_
            if ax_.length < 1e-4:
                break
            u_ = ax_.normalized()
            hv = hc - S_
            hp = hv - u_ * hv.dot(u_)
            if hp.length < 1e-4:
                break
            away = -hp.normalized()
            av = self.state.get("avoid_pt")
            if av is not None:
                v_ = av - S_
                v_ = v_ - u_ * v_.dot(u_)
                if v_.length > 1e-6:
                    v_.normalize()
                    if away.dot(v_) > 0:
                        away = away - v_ * away.dot(v_)
                        if away.length < 1e-4:
                            break
                        away.normalize()
            cur = pole - S_
            cur = cur - u_ * cur.dot(u_)
            cur = cur.normalized() if cur.length > 1e-6 else away
            g_ = min(1.0, need / 0.04)
            nn = cur.lerp(away, g_)
            if nn.length < 1e-4:
                nn = cur.lerp(away, min(1.0, g_ + 0.1))
            pole = S_ + u_ * (0.5 * ax_.length) + nn.normalized() * 0.4
            _, r = B.two_bone(f"{side}Arm", f"{side}ForeArm", W, pole, reach=Bc["arm_reach"])
            B.hand_to(side, y, n, lim=self.state.get(f"wrist_lim_{side}"))
        return r

    def _arm_head_pen(self, side):
        """How far the whole arm (the upper arm too) is into the dancer's own head mesh (m; -1 when not within 3 cm)."""
        B = self.body
        if not hasattr(self, "_head_parts"):
            self._head_parts = [pt for pt in DB.body_parts(self.coll, B) if pt.name == "Head"]
        S, E = B.head(f"{side}Arm"), B.head(f"{side}ForeArm")
        sph = DB.arm_spheres(B, side) + [(S.lerp(E, u), DB.UPPER_ARM_R, "upper") for u in (0.45, 0.7, 1.0)]
        hits = DB.sphere_hits(sph, self._head_parts, B)
        return max([v[0] for v in hits.values()] or [-1.0])

    def _swivel_flag(self, side, W, pole):
        """For `_plan_elbows`: is this arm raised and open enough for its elbow to have a place round the
        shoulder-to-wrist line, how near its head, and where the elbow would go: (raised, head pen, direction) or
        None."""
        B = self.body
        S = B.head(f"{side}Arm")
        ax = W - S
        if ax.length < SWIVEL_MIN_REACH * self.dims["arm"]:
            return None
        u = ax.normalized()
        base = pole - S
        base = base - u * base.dot(u)
        if base.length < 1e-5:
            return None
        return ax.z > SWIVEL_RAISED_M, self._arm_head_pen(side), base.normalized()

    def _scan_swivel(self, side, W, y, n, pole, fk):
        """The elbow tried all the way round the shoulder-to-wrist line, in a frame carried from the last frame along
        the moving arm (so that its angles mean the same from frame to frame): how far the arm is into her head, how
        near the partner's head and how near her own torso at each angle, and the angle it would have had. The arm is
        left as it was. Returns (reference direction, the angle it would have, rows)."""
        B, Bc = self.body, self.cfg["body"]
        S = B.head(f"{side}Arm")
        ax = W - S
        u = ax.normalized()
        base = pole - S
        base = base - u * base.dot(u)
        if ax.length < 1e-4 or base.length < 1e-6:
            return None
        base.normalize()
        pv = self._swv_e.get(side)
        e_ = base
        if pv is not None and pv[0] == fk - 1:
            q_ = pv[1] - u * pv[1].dot(u)
            if q_.length > 1e-3:
                e_ = q_.normalized()
        self._swv_e[side] = (fk, e_.copy())
        phi = math.atan2(u.dot(e_.cross(base)), e_.dot(base))
        av = self.state.get("avoid_pt")
        ab = self.state.get("avoid_body")
        arms_ = [] if ab is None else [(np.array(ab.head(f"{x_}{j0}")), np.array(ab.head(f"{x_}{j1}")))
                                       for x_ in ("Left", "Right") for j0, j1 in (("Arm", "ForeArm"), ("ForeArm", "Hand"))]
        h0, n0 = B.head("Hips"), B.head("Neck")
        rows = []
        for k in range(SWIVEL_N):
            nd = Quaternion(u, 2.0 * math.pi * k / SWIVEL_N) @ e_
            B.two_bone(f"{side}Arm", f"{side}ForeArm", W, S + u * (0.5 * ax.length) + nd * 0.4, reach=Bc["arm_reach"])
            B.hand_to(side, y, n, lim=self.state.get(f"wrist_lim_{side}"))
            E, Wr = B.head(f"{side}ForeArm"), B.head(f"{side}Hand")
            dp = 9.0
            if av is not None:
                for A0, A1 in ((S, E), (E, Wr)):
                    v_ = A1 - A0
                    q_ = A0 + v_ * max(0.0, min(1.0, (av - A0).dot(v_) / max(v_.length_squared, 1e-9)))
                    dp = min(dp, (av - q_).length)
            at_ = n0 - h0
            q_ = h0 + at_ * max(0.0, min(1.0, (E - h0).dot(at_) / max(at_.length_squared, 1e-9)))
            da = min([9.0] + [DB.seg_closest(np.array(S), np.array(E), a0_, a1_)[0] for a0_, a1_ in arms_])
            nz_ = self.state.get("avoid_nose")
            dn = 9.0
            if nz_ is not None:
                v_ = Wr - E
                dn = (nz_ - (E + v_ * max(0.0, min(1.0, (nz_ - E).dot(v_) / max(v_.length_squared, 1e-9))))).length
            rows.append((self._arm_head_pen(side), dp, (E - q_).length, da, dn))
        B.two_bone(f"{side}Arm", f"{side}ForeArm", W, pole, reach=Bc["arm_reach"])
        B.hand_to(side, y, n, lim=self.state.get(f"wrist_lim_{side}"))
        return e_.copy(), u.copy(), phi, rows

    def whip_w(self, t):
        """How much t is in a whip's closed turn (0..1: up over 2 to 2.6, down over 5 to 5.6)."""
        if self.plan is None:
            return 0.0
        w = 0.0
        for b0, name, n in self.track.patterns:
            if name != "WHIP":
                continue
            b = self.plan.grid.beat_at(t) - b0 + 1
            if 1.8 < b < 5.8:
                w = max(w, DS.smoother((b - 2.0) / 0.6) * (1.0 - DS.smoother((b - 5.0) / 0.6)))
        return w

    def _leg_axis(self, s):
        """The leg's hip-to-ankle axis and the knee's unit direction off it, or None if the leg is straight."""
        B = self.body
        ank = self.state["leg"][s][0]
        hip = B.head(f"{s}UpLeg")
        u = ank - hip
        if u.length < 1e-4:
            return None
        u = u.normalized()
        cur = B.head(f"{s}Leg") - hip
        cur = cur - u * cur.dot(u)
        return None if cur.length < 2e-3 else (u, cur.normalized())

    def _set_knee(self, s, u, nd):
        """The knee to direction nd off the hip-to-ankle line u, the foot staying where it is."""
        B = self.body
        ank, _, Rf, Rt = self.state["leg"][s]
        hip = B.head(f"{s}UpLeg")
        pole = (hip + ank) / 2 + nd * 0.6
        B.two_bone(f"{s}UpLeg", f"{s}Leg", ank, pole, reach=1.0)
        B.orient(f"{s}Foot", Rf)
        B.orient(f"{s}ToeBase", Rt)
        self.state["leg"][s] = (ank, pole, Rf, Rt)

    def knee_begin(self, plan):
        """Before a frame's legs are cleared: each knee's own direction, then its planned turn off it (radians)."""
        self._knee_base = {}
        for s in ("Left", "Right"):
            ax_ = self._leg_axis(s)
            if ax_ is None:
                continue
            u, base = ax_
            a0 = plan.get(s, 0.0)
            self._knee_base[s] = (base, a0)
            if abs(a0) > 1e-3:
                self._set_knee(s, u, Quaternion(u, a0) @ base)

    def knee_end(self, limit):
        """After: the frame's own clearing kept to within `limit` (radians) of the planned turn."""
        if limit is None:
            return
        for s, (base, a0) in self._knee_base.items():
            ax_ = self._leg_axis(s)
            if ax_ is None:
                continue
            u, nd = ax_
            b_ = (base - u * base.dot(u)).normalized()
            a = math.atan2(u.dot(b_.cross(nd)), b_.dot(nd))
            da = (a - a0 + math.pi) % (2.0 * math.pi) - math.pi
            if abs(da) > limit:
                self._set_knee(s, u, Quaternion(u, a0 + math.copysign(limit, da)) @ b_)

    def knee_turn(self, s, away, g, need=0.0):
        """Turn the knee of leg s about its hip-to-ankle line toward `away` (a direction), by g (0..1 of the way),
        the foot staying where it is."""
        B = self.body
        ank, pole, Rf, Rt = self.state["leg"][s]
        hip = B.head(f"{s}UpLeg")
        u = ank - hip
        if u.length < 1e-4:
            return
        u.normalize()
        cur = B.head(f"{s}Leg") - hip
        cur = cur - u * cur.dot(u)
        out_ = self.state["l"] * (1.0 if s == "Left" else -1.0)
        if self.role == "lead" and away.dot(out_) < 0:
            # his knees not in toward each other: they stay over his feet (round 12: on 5e to 5& they came in). Hers
            # may: her right leg stands between his, and it has to give way inward from his left knee. His only
            # where a thigh would otherwise stay inside hers (from 2 cm in, fully by 6)
            away = away - out_ * (away.dot(out_) * (1.0 - DS.smoother((need - 0.02) / 0.04)))
        aw = away - u * away.dot(u)
        if cur.length < 1e-5 or aw.length < 1e-5:
            return
        nd = cur.normalized().lerp(aw.normalized(), g)
        if nd.length < 1e-4:
            return
        pole = (hip + ank) / 2 + nd.normalized() * 0.6
        B.two_bone(f"{s}UpLeg", f"{s}Leg", ank, pole, reach=1.0)
        B.orient(f"{s}Foot", Rf)
        B.orient(f"{s}ToeBase", Rt)
        self.state["leg"][s] = (ank, pole, Rf, Rt)

    def own_head_pen(self, side):
        """How far (m) the side's forearm, hand and fingers are into the dancer's own head mesh (+ in, - clear,
        -1 when well clear)."""
        B = self.body
        if not hasattr(self, "_head_parts"):
            self._head_parts = [pt for pt in DB.body_parts(self.coll, B) if pt.name == "Head"]
        hits = DB.sphere_hits(DB.arm_spheres(B, side), self._head_parts, B)
        return max([v[0] for v in hits.values()] or [-1.0])

    def look(self, target, tilt=0.0):
        """Turn neck and head toward a world point (yaw within 65 degrees of the chest, pitch within 25)."""
        B = self.body
        H = B.head("Head")
        Rh = B.M("Head").to_3x3() @ B.rest[DB.bn("Head")].to_3x3().inverted()
        fwd = Rh @ Vector((0, -1, 0))
        d = Vector(target) - H
        fh = Vector((fwd.x, fwd.y, 0))
        dh = Vector((d.x, d.y, 0))
        if fh.length < 1e-6 or dh.length < 1e-6:
            return
        yaw = math.degrees(math.atan2(fh.x * dh.y - fh.y * dh.x, fh.dot(dh)))
        yaw = clamp(yaw, -65, 65)
        pit = math.degrees(math.atan2(d.z, dh.length)) - math.degrees(math.atan2(fwd.z, fh.length))
        pit = clamp(pit, -25, 25)
        for b, k in (("Neck", 0.4), ("Head", 0.6)):
            B.turn(b, Quaternion(Z, math.radians(yaw * k)))
        lat = Z.cross(dh.normalized())
        for b, k in (("Neck", 0.4), ("Head", 0.6)):
            B.turn(b, Quaternion(lat, -math.radians(pit * k)))
        if tilt:
            B.turn("Head", Quaternion(dh.normalized(), math.radians(tilt)))


# ---------------------------------------------------------------- the floor: plan, people, solve, checks

def smooth01(x):
    """Smoothstep on [0, 1], clamped."""
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


class Floor:
    def __init__(self, cfg, span, lanes=None, parent=None):
        self.cfg = cfg
        self.grid = DS.Grid(swing=cfg["swing"])
        g = self.grid
        a = DS.parse_barbeat(span[0])
        b = DS.parse_barbeat(span[1], end=True)
        self.b0, self.b1 = g.index(*a), g.index(*b)
        self.t0, self.t1 = g.time(self.b0), g.time(self.b1)
        fps = g.fps
        self.fps = fps
        self.frames = list(range(int(round(self.t0 * fps)), int(round(self.t1 * fps))))
        cast = cfg["cast"]
        people = sorted(set(cast["leads_by_lane"]) | set(cast["follows_by_lane"]) | {cast["instructor"]})
        self.lib = DB.link_people(people)
        self.parent = parent or bpy.context.scene.collection
        self.coll = bpy.data.collections.new("dancers")
        self.parent.children.link(self.coll)
        # local rigs first (their sizes set the couples' distances), then the plan
        tmp = {}
        dims = {}
        self.arms = {}
        for p in people:
            c, rig = DB.local_copy(self.lib[p], f"fig{p:02d}", self.coll)
            tmp[p] = (c, rig)
            # the library's arms are short: corrected to adult-average proportions on the local copy
            b0 = DB.Body(rig)
            before = (DB.arm_length(b0), b0.len[DB.bn("LeftArm")], b0.len[DB.bn("LeftForeArm")])
            scale = DB.scale_arms(rig, b0, cfg["body"]["arm_proportions"])
            body = DB.Body(rig)
            dims[p] = DB.measure(c, rig, body)
            self.arms[p] = {"height_m": round(dims[p]["height"], 3),
                            "arm_before_m": round(before[0], 3), "arm_after_m": round(dims[p]["arm"], 3),
                            "upper_before_m": round(before[1], 3), "upper_after_m": round(dims[p]["upper_arm"], 3),
                            "forearm_before_m": round(before[2], 3), "forearm_after_m": round(dims[p]["forearm"], 3),
                            "scale_upper": scale[DB.bn("LeftArm")], "scale_forearm": scale[DB.bn("LeftForeArm")]}
        if os.environ.get("DANCE_SIZES_TO"):
            # (only the bodies' sizes, for scripts/m3_dance_plan.py to build the plan outside Blender)
            Path(os.environ["DANCE_SIZES_TO"]).write_text(json.dumps({
                "end_beat": self.b1 + 4,
                "dims": {str(p): {k: float(v) for k, v in d.items() if isinstance(v, (int, float))} for p, d in dims.items()}}))
            sys.stdout.flush()
            os._exit(0)
        self.plan = DS.Plan(cfg, self.grid, dims=dims, end_beat=self.b1 + 4)
        self.dancers = {}
        keep = self._who(lanes)
        for name, tr in self.plan.tracks.items():
            c, rig = tmp[tr.person]
            if name not in keep:
                continue
            nm = self.label(name)
            c.name = f"dance_{name}_fig{tr.person:02d}"
            rig.name = f"{c.name}_rig"
            c["dance_role"], c["dance_name"], c["dance_label"] = tr.role, name, nm
            self.dancers[name] = Dancer(name, tr, c, rig, cfg, dims[tr.person])
        for p, (c, rig) in tmp.items():
            if not any(d.track.person == p for d in self.dancers.values()):
                for o in list(c.objects):
                    bpy.data.objects.remove(o)
                bpy.data.collections.remove(c)
        self.couple_of = {}
        self.report = {"frames": 0}
        self._h = {}
        self.closed_hands = set()
        self._pt_prev = {}       # each wrist's last target (t, point): a light low-pass between consecutive frames
        self._parts_cache = {}   # each dancer's body surface (DB.body_parts), for hands resting on a partner
        self._ua_fa_ang = {}     # (and its angle round her shoulder-to-wrist line)
        self._ua_fa = {}         # her elbow's smooth push off his forearm, carried frame to frame (round 23)
        self._uarm_parts = {}    # her left upper arm's mesh, for his forearm in the whip's closed hold (round 22)
        self._whip_pairs = None  # (lead, follow) -> the closed hold's weight curve
        self._held_prev, self._palm_push, self._srf_c = {}, {}, {}
        self._fa_push = {}       # his elbow's push off her back in the hold, carried (t, offset; round 20)
        self._knee_plan, self._frame_i, self._cg_z, self._ua_push = {}, {}, {}, {}
        self._hand_out = {}
        self._leg_parts = {}
        self._hold_prev = {}     # her hand's last place on his arm in the closed hold (t, point)
        self._tuck_push = {}     # his raised arm's elbow pushed off hers in the tuck turn (t, offset; round 19)
        self._hold_pq = {}       # the point on his arm it rests on (t, point)
        for d in self.dancers.values():
            d.plan = self.plan

    @property
    def _fs(self):
        """The free spins' events, found the first time they are asked for (the class's floor, the crowd's and the clones' alike)."""
        if "_fs_ev" not in self.__dict__:
            self._fs_ev = self._free_spins()
            self._tup_ev = self._tuck_ups()
        return self._fs_ev

    def _tuck_ups(self):
        """The tucks led with upright hands (round 42, G; human interventions 48): every tuck in the plan but the free spins' and the couples
        whose ears are ears_m or more apart (who keep the flat hands), and the config's own flat and up lists; the raise of their link
        lowered over the lead."""
        TU = (GRIP or {}).get("tuck_up")
        out = []
        if not TU or not TU.get("on", True):
            return out
        P = self.plan
        FS = GRIP.get("free_spin") or {}
        for fn_, tr in P.tracks.items():
            if tr.role != "follow":
                continue
            for b0_, nm_, _n in tr.patterns:
                if nm_ != "TUCK":
                    continue
                tm_ = P.T(b0_ + 2.0)
                ln_ = next((p_[2] for p_ in getattr(tr, "partners", []) if p_[0] - 0.1 <= tm_ <= p_[1] + 0.1), None)
                if ln_ is None:
                    continue
                key_ = [ln_, fn_, int(round(b0_))]
                if key_ in [list(x) for x in FS.get("tucks", [])] and not TU.get("free_spins"):
                    continue
                # (a list entry: [lead], [lead, follow] or [lead, follow, beat])
                flat_ = any(list(x) == key_[:len(x)] for x in TU.get("flat", []))
                up_ = any(list(x) == key_[:len(x)] for x in TU.get("up", []))
                d_ = self._ear_h(ln_) - self._ear_h(fn_) if ln_ in self.dancers and fn_ in self.dancers else 0.0
                if flat_ or (d_ >= TU["ears_m"] and not up_):
                    self.report.setdefault("tuck_flat", []).append([ln_, fn_, int(round(b0_)), round(d_, 3)])
                    continue
                off_ = P.tracks[ln_].style["offset"]
                E = {"lead": ln_, "follow": fn_, "b0": b0_, "off": off_, "ears": d_, "T": (lambda c_, b_=b0_, o_=off_: P.T(b_ + c_ - 1.0) + o_)}
                out.append(E)
        for L in P.links:
            ev_ = [E for E in out if L.kind == "hand" and L.lside == "Left" and (L.lead, L.follow) == (E["lead"], E["follow"])]
            if ev_ and TU.get("r_lead") is not None:
                # (stage 3v, variant a1: a tuck's raise delayed by tuck_up.delay_by_key "lead/follow/beat" counts, so his hand rises with hers after
                # the hand-off lands)
                dl_ = lambda E: float((TU.get("delay_by_key") or {}).get(f"{E['lead']}/{E['follow']}/{int(round(E['b0']))}", 0.0))
                wk_ = lambda E: (TU.get("window_by_key") or {}).get(f"{E['lead']}/{E['follow']}/{int(round(E['b0']))}")
                L.r = _UpCurve(L.r, [(tuple(E["T"](x_) for x_ in wk_(E)) if wk_(E) else (E["T"](1.1 + dl_(E)), E["T"](2.95 + dl_(E)), E["T"](TU["to"][0] + dl_(E)), E["T"](TU["to"][1] + dl_(E)))) for E in ev_], TU["r_lead"])
        return out

    def _ear_h(self, name):
        """A dancer's ears' height at rest (m): the head's own joint-guide height in the rest pose."""
        d = self.dancers[name]
        return float(d.dims["height"]) * 0.93

    def _switch_marks(self):
        """Stage 3c: every move where her hand turns in his (where M can't hold and the switch to I belongs): the tuck's start, the
        underarm pass, the side pass's pivot, the free spin's catch (and a named tuck's catch). From the plan: each follow's patterns,
        her partner at the time; [{lead, follow, kind, b0, beats (from, to), pair}], beats on the follow's pattern clock."""
        P = self.plan
        HT = (GRIP or {}).get("hold_table") or {}
        W = HT.get("mark_counts") or {"TUCK": (2.5, 4.0), "UAP": (2.5, 4.5), "LSP": (2.75, 4.5), "XLSP": (2.75, 4.5), "SPIN": (6.0, 7.5)}
        out = []
        for fn_, tr in P.tracks.items():
            if tr.role != "follow":
                continue
            for b0_, nm_, _n in tr.patterns:
                if nm_ not in W:
                    continue
                c0_, c1_ = W[nm_]
                tm_ = P.T(b0_ + c0_ - 1.0)
                ln_ = next((p_[2] for p_ in getattr(tr, "partners", []) if p_[0] - 0.1 <= tm_ <= p_[1] + 0.1), None)
                if ln_ is None:
                    continue
                kind_ = {"TUCK": "tuck start", "UAP": "underarm pass", "LSP": "side pass pivot", "XLSP": "side pass pivot", "SPIN": "free spin catch"}[nm_]
                out.append({"lead": ln_, "follow": fn_, "kind": kind_, "pattern": nm_, "b0": round(float(b0_), 2), "beats": (round(float(b0_ + c0_ - 1.0), 2), round(float(b0_ + c1_ - 1.0), 2)), "pair": "main"})
        for E in getattr(self, "_fs", None) or []:
            if E["kind"] == "TUCK":
                out.append({"lead": E["lead"], "follow": E["fn"] if "fn" in E else E["follow"], "kind": "free spin catch (tuck)", "pattern": "TUCK", "b0": round(float(E["b0"]), 2),
                            "beats": (round(float(E["b0"] + E["take"][0] - 1.0), 2), round(float(E["b0"] + E["take"][1] - 1.0), 2)), "pair": "main"})
        return out

    def _free_spins(self):
        """The free spins (round 41, part F; decisions 132): every SPIN, and the tuck turns the config names ("free_spin":
        {"tucks": [[lead, follow, beat], ...]}), as events. A named tuck's hands are let go and taken again in the posing only
        (the link's weight and raise seen by the hands): the plan, the steps, the counts, the feet and her spin don't change."""
        FS = (GRIP or {}).get("free_spin")
        out = []
        if not FS:
            return out
        P = self.plan
        for fn_, tr in P.tracks.items():
            if tr.role != "follow":
                continue
            for b0_, nm_, _n in tr.patterns:
                tm_ = P.T(b0_ + 2.0)
                ln_ = next((p_[2] for p_ in getattr(tr, "partners", []) if p_[0] - 0.1 <= tm_ <= p_[1] + 0.1), None)
                tuck_ = nm_ == "TUCK" and [ln_, fn_, int(round(b0_))] in [list(x) for x in FS.get("tucks", [])]
                if ln_ is None or not (nm_ == "SPIN" or tuck_):
                    continue
                off_ = P.tracks[ln_].style["offset"]
                rel_, tak_ = ((4.1, 4.6), (6.3, 7.3)) if nm_ == "SPIN" else (tuple(FS.get("tuck_release", (4.0, 4.5))), tuple(FS.get("tuck_take", (5.5, 6.4))))
                E = {"lead": ln_, "follow": fn_, "b0": b0_, "kind": nm_, "off": off_, "rel": rel_, "take": tak_,
                     "T": (lambda c_, b_=b0_, o_=off_: P.T(b_ + c_ - 1.0) + o_)}
                E["t"] = (E["T"](0.5), E["T"](tak_[1] + 2.0))
                CS_ = FS.get("crowd_style")
                if CS_ and ln_.startswith(CS_["prefix"]):
                    # (the crowd's styling by its own dancing levels, seeded per event)
                    for role_, nmx_ in (("lead", ln_), ("follow", fn_)):
                        if P.tracks[nmx_].style.get("level", 0.0) >= CS_["level"] and \
                                float(DS.rng(f"m3_dance_fs_style_{nmx_}_{int(round(b0_))}").random()) < CS_["share"]:
                            E.setdefault("style", {})[role_] = CS_[role_]
                out.append(E)
        for L in P.links:
            ev_ = [E for E in out if E["kind"] == "TUCK" and L.kind == "hand" and L.lside == "Left" and (L.lead, L.follow) == (E["lead"], E["follow"])]
            if ev_:
                up_ = float(FS.get("raise", 0.55))
                L.w = _FsCurve(L.w, [(E["T"](E["rel"][0]), E["T"](E["rel"][1]), E["T"](E["take"][0]), E["T"](E["take"][1])) for E in ev_], None)
                L.r = _FsCurve(L.r, [(E["T"](1.0), E["T"](6.9), E["T"](1.1), E["T"](2.95), E["T"](4.2), E["T"](5.4)) for E in ev_], up_)
        return out

    def _free_spin_arm(self, d, name, s, t, tgt):
        """A free arm through a free spin (human interventions 45): his left hand at the open position's place, the cup sideways,
        from just after he lets go until she takes it; her hands in, or one arm styled, and back; the taking hands never styled."""
        FS = GRIP["free_spin"]
        for E in self._fs:
            if name not in (E["lead"], E["follow"]) or not (E["t"][0] < t < E["t"][1]):
                continue
            on_ = E["follow"] if name == E["lead"] else E["lead"]
            if on_ not in self.dancers or d.role not in ("lead", "follow"):
                return tgt
            c = self.grid.beat_at(t - E["off"]) - E["b0"] + 1.0
            o = self.dancers[on_]
            k_ = lambda a, b: DS.smoother((c - a) / (b - a))
            f, l = d.state["f"], d.state["l"]
            Ph, sg = d.state["pel"], 1.0 if s == "Left" else -1.0
            S = d.body.head(f"{s}Arm")
            am_ = d.dims["arm"] / 0.571
            fP, fy, fn, fpole = tgt
            # (a tuck's hands come down from the raised palms over longer than they part: FS tuck_drop [from, to, his, hers (m)])
            TD_ = FS.get("tuck_drop") if E["kind"] == "TUCK" else None
            drop_ = lambda j_: TD_[j_] * (1.0 - k_(TD_[0], TD_[1])) if TD_ else 0.0
            mix = lambda A, B, e: (A[0].lerp(B[0], e), A[1].lerp(B[1], e).normalized(), A[2].lerp(B[2], e).normalized(), A[3].lerp(B[3], e))
            sty_ = {(x[0], x[1], x[2]): x[3] for x in FS.get("style", [])}.get((E["lead"], E["follow"], int(round(E["b0"]))), E.get("style") or {}).get(d.role)
            if name == E["lead"] and s == "Left":
                dh = o.state["pel"] - Ph
                dh = Vector((dh.x, dh.y, 0.0))
                dist = dh.length
                dh = dh.normalized() if dist > 1e-4 else f.copy()
                IV = FS.get("invite", {})
                ah_ = DB_clamp(dist - IV.get("off_her", 0.38), IV.get("near", 0.28), IV.get("far", 0.50))
                ah_ = self._ease_scalar((name, "fsinv"), t, ah_, 0.15)
                hd_ = f.lerp(dh, 0.5).normalized()
                P = Ph + l * (IV.get("left", 0.20) * am_) + hd_ * ah_ + Z * (IV.get("up", 0.15) + drop_(2))
                CU_ = GRIP["cup"]
                y = (hd_ + Z * CU_.get("fingers_up", 0.0)).normalized()
                n_ = -l + Z * CU_.get("lead_palm_up", 0.0)
                n = (n_ - y * n_.dot(y)).normalized()
                pole = S + l * 0.10 - Z * 0.45 - f * 0.08
                e_ = k_(E["rel"][0] - 0.7, E["rel"][0] - 0.2) * (1.0 - k_(E["take"][1] + 0.2, E["take"][1] + 0.8))
                return mix(tgt, (P, y, n, pole), e_)
            if name == E["follow"]:
                CP = FS.get("compact", {})
                P = Ph + l * (sg * CP.get("side", 0.10)) + f * CP.get("ahead", 0.21) + Z * (CP.get("up", 0.13) + (drop_(3) if s == "Right" else 0.0))
                y = (f * 0.8 - l * sg * 0.45 + Z * 0.15).normalized()
                n = (-Z * 0.6 - l * sg * 0.7)
                n = (n - y * n.dot(y)).normalized()
                pole = S + l * sg * 0.10 - Z * 0.45 - f * 0.05
                # (her left arm comes in from the wind-up's sweep, over longer than her hand comes off his)
                a_ = (E["rel"][0] - 1.9, E["rel"][0] + 0.1) if s == "Left" else (E["rel"][0] - 0.7, E["rel"][0] - 0.2)
                e_ = k_(*a_) * (1.0 - k_(E["take"][1] + 0.1, E["take"][1] + 0.9))
                tgt = mix(tgt, (P, y, n, pole), e_)
                if sty_ and s == "Left":
                    SY = FS.get("styles", {}).get(sty_)
                    if SY:
                        return self._fs_style(mix, tgt, SY, S, f, l, sg, k_, E)
                return tgt
            if name == E["lead"] and s == "Right" and sty_:
                SY = FS.get("styles", {}).get(sty_)
                if SY:
                    return self._fs_style(mix, tgt, SY, S, f, l, sg, k_, E)
            return tgt
        return tgt

    @staticmethod
    def _fs_style(mix, tgt, SY, S, f, l, sg, k_, E):
        """One arm's styling inside the free window, up and back half a beat before the take: SY p (side, ahead, up from the
        shoulder, m), elbow (same), in (beats up), from (beats after the release)."""
        a_ = E["rel"][1] + SY.get("from", -0.3)
        z_ = E["take"][0] - 0.5
        m_ = 0.5 * (a_ + z_)
        e_ = k_(a_, m_) * (1.0 - k_(m_, z_)) if SY.get("hold") is None else k_(a_, a_ + SY["in"]) * (1.0 - k_(z_ - SY["in"], z_))
        P = S + l * (sg * SY["p"][0]) + f * SY["p"][1] + Z * SY["p"][2]
        y = Vector(l * (sg * SY["y"][0]) + f * SY["y"][1] + Z * SY["y"][2]).normalized()
        n = Vector(l * (sg * SY["n"][0]) + f * SY["n"][1] + Z * SY["n"][2])
        n = (n - y * n.dot(y)).normalized()
        pole = S + l * (sg * SY["elbow"][0]) + f * SY["elbow"][1] + Z * SY["elbow"][2]
        return mix(tgt, (P, y, n, pole), e_)

    def label(self, name):
        cast = self.cfg["cast"]
        tr = self.plan.tracks[name]
        return cast["names"].get(str(tr.person), name)

    def _who(self, lanes):
        if lanes is None:
            return set(self.plan.tracks)
        lanes = set(lanes)
        keep = {f"lead{i}" for i in lanes}
        ys = [self.plan.lanes[i] for i in lanes]
        for name, tr in self.plan.tracks.items():
            if tr.role != "follow":
                continue
            for t in np.linspace(self.t0, self.t1, 40):
                p = tr.pelvis(t)
                if any(abs(p[1] - y) < 0.6 for y in ys):
                    keep.add(name)
                    break
        return keep

    # per frame ------------------------------------------------------------
    def solve_frame(self, t, checks=True):
        """One frame: the dance's own solve (_solve_frame_dance), then the reel's half step (round 34), the whispers' lean
        and the box's open hands, which touch only the stepping and leaning lead and the box's carrier (round 33)."""
        if os.environ.get("LEAKDBG") or os.environ.get("LEAKRESET") or os.environ.get("LEADTRACE"):
            # (stage 6 step 6 diagnostics: the state at each pass's start, before its first frame (LEAKDBG); every carried state put back at
            # each pass's start to what it was at the first's (LEAKRESET); a dancer's arm, as each frame left it, pass by pass (LEADTRACE))
            lt9k_ = self.__dict__.get("_leak_t")
            if lt9k_ is not None and os.environ.get("LEADTRACE"):
                nm9t_, r9t_ = os.environ["LEADTRACE"].split(":")
                f0t_, f1t_ = (int(x_) for x_ in r9t_.split("-"))
                fp9t_ = int(round(lt9k_ * self.fps))
                if f0t_ <= fp9t_ <= f1t_ and nm9t_ in self.dancers and t > lt9k_:
                    Bt_ = self.dancers[nm9t_].body
                    TR_ = self.__dict__.setdefault("_leak_trace", {})
                    TR_[(self.__dict__.get("_leak_n", 1) - 1, fp9t_)] = {b_: [round(float(c_), 7) for c_ in Bt_.head(b_)] for b_ in
                        [DB.bn(x_) for x_ in ("LeftShoulder", "LeftArm", "LeftForeArm", "LeftHand", "LeftHandIndex1", "LeftHandIndex2", "LeftHandIndex3",
                                               "LeftHandThumb2", "LeftHandMiddle1", "RightShoulder", "RightArm", "RightForeArm", "RightHand")]}
                    if fp9t_ == f1t_:
                        import pickle
                        od9t_ = os.path.join(os.environ.get("OUT", "/nonexistent"), "leak")
                        os.makedirs(od9t_, exist_ok=True)
                        with open(os.path.join(od9t_, "trace_%s.pkl" % nm9t_), "wb") as fh9t_:
                            pickle.dump(TR_, fh9t_)
            if lt9k_ is None or t < lt9k_ - 1e-6:
                n9k_ = self.__dict__.get("_leak_n", 0)
                if os.environ.get("LEAKDBG"):
                    _leak_dump(self, "pass%d_start_f%d" % (n9k_, int(round(t * self.fps))))
                if os.environ.get("LEAKRESET"):
                    if n9k_ == 0:
                        self.__dict__["_leak_s0"] = _lr_snap(self)
                    else:
                        dn9k_ = _lr_restore(self, self.__dict__["_leak_s0"], os.environ["LEAKRESET"])
                        print("LEAKRESET pass %d: %d states put back: %s" % (n9k_, len(dn9k_), " ".join(dn9k_)), flush=True)
                self.__dict__["_leak_n"] = n9k_ + 1
            self.__dict__["_leak_t"] = t
        out = self._solve_frame_dance(t, checks)
        # (round 41c, lean_last: the lean and the half step after the hands, so the joined hands and her joints are the same with
        # and without it (human interventions 35); the grip solved on a leaned lead moved her hand by 3 to 4 cm)
        ll_ = GRIP is not None and GRIP.get("lean_last")
        if (WHISPERS or HALF_STEPS) and not ll_:
            for nm_ in {E["lead"] for E in list(WHISPERS) + list(HALF_STEPS)}:
                d_ = self.dancers.get(nm_)
                if d_ is not None:
                    # (the wrists as the dance has them, before this frame's stepping and leaning: round 34)
                    d_._wrist0 = {s_: d_.body.wrist_angles(s_) for s_ in ("Left", "Right")}
        if not ll_:
            half_steps(self, t)
            whisper_lean(self, t)
        tr_ = os.environ.get("GRIP_TRACE")
        if tr_ and GRIP is not None:
            tn_, ts_ = tr_.split(":")
            W9_ = self.dancers[tn_].body.head(f"{ts_}Hand").copy() if tn_ in self.dancers else None
        if GRIP is not None and (GRIP.get("hold_table") or {}).get("on"):
            self._ht_pre = {nm_: {s_: d_.body.M(f"{s_}Hand").copy() for s_ in ("Left", "Right")} for nm_, d_ in self.dancers.items()}
        grip_hands(self, t, out[0] if isinstance(out, tuple) else None)
        elbow_rate(self, t)
        wrist_last(self, t)
        if GRIP is not None and GRIP.get("arms"):
            if getattr(self, "_grip_raw3", None) is not None:
                arms_record(self, t, out[0] if isinstance(out, tuple) else out)
            else:
                arms_apply(self, t)
                wrist_last(self, t)
        if GRIP is not None and (GRIP.get("hold_table") or {}).get("on"):
            table_hold(self, t, out[0] if isinstance(out, tuple) else None)
            own_apart(self, t, out[0] if isinstance(out, tuple) else None)
        if GRIP is not None and (GRIP.get("cup") or {}).get("meet") and self._whip_pairs and getattr(self, "_mesh_hold", False):
            cup_meet(self, t)
        BF_ = ((GRIP or {}).get("cup") or {}).get("back_hand") or {}
        if BF_.get("under") and BF_.get("finger_fit") and self._whip_pairs and getattr(self, "_mesh_hold", False):
            back_fingers(self, t)
        if GRIP is not None and GRIP.get("back_elbow_step_m") and self._whip_pairs:
            # (round 41d: in the whip's closed hold his right elbow and her left one turn round the shoulder-to-hand line no
            # more than this a frame: they stepped 3 to 8 cm as the hold formed and let go)
            on_ = [pr_ for pr_ in self._whip_pairs if self._pose_w(self._whip_pairs[pr_], t, half=0.6) > 0.01]
            if on_:
                elbow_rate(self, t, "_elbow_prev_back", {pr_[0] for pr_ in on_}, sides=("Right",), force=True, step=GRIP["back_elbow_step_m"])
                elbow_rate(self, t, "_elbow_prev_back", {pr_[1] for pr_ in on_}, sides=("Left",), force=True, step=GRIP["back_elbow_step_m"])
        if getattr(self, "_mesh_hold", False) and BF_.get("under") and BF_.get("her_hand"):
            her_hand(self, t)
        if tr_ and GRIP is not None and W9_ is not None:
            X9_ = self.dancers[tn_].body.head(f"{ts_}Hand")
            lw_ = [(L.lead, L.lside, round(w, 3), round(float(L.r(t)[0]), 2)) for L, w in (out[0] if isinstance(out, tuple) else [])
                   if L.follow == tn_ and L.fside == ts_ and L.kind == "hand"]
            print(f"GRIPTRACE {t:.3f} b {self.grid.beat_at(t):.2f} before ({W9_.x:.3f} {W9_.y:.3f} {W9_.z:.3f}) after ({X9_.x:.3f} "
                  f"{X9_.y:.3f} {X9_.z:.3f}) links {lw_} dlt {[round(x, 3) for x in getattr(self, '_grip_prev', {}).get((tn_, ts_), (0, (0, 0, 0)))[1]]}", flush=True)
        if getattr(self, "_mesh_hold", False) and BF_.get("under") and BF_.get("way"):
            whip_way(self, t, True)
            lean_swivel(self, t, True)
        if ll_ and (WHISPERS or HALF_STEPS):
            for nm_ in {E["lead"] for E in list(WHISPERS) + list(HALF_STEPS)}:
                d_ = self.dancers.get(nm_)
                if d_ is not None:
                    d_._wrist0 = {s_: d_.body.wrist_angles(s_) for s_ in ("Left", "Right")}
            half_steps(self, t)
            whisper_lean(self, t)
            if GRIP.get("lean_ease") and GRIP.get("lean_elbow_step_m"):
                # (round 41d: his right elbow no more than lean_elbow_step_m a frame round the shoulder-to-hand line while he leans)
                bl9_ = self.grid.beat_at(t)
                ons_ = {E["lead"] for E in WHISPERS if E["in"][0] < bl9_ < E["out"][1] + 0.2}
                if ons_:
                    elbow_rate(self, t, "_elbow_prev_lean", ons_, sides=("Right",), force=True, step=GRIP["lean_elbow_step_m"])
                else:
                    self.__dict__.get("_elbow_prev_lean", {}).clear()
            if not GRIP.get("lean_ease"):
                # (the leaning lead's elbows eased as the hands' solve eases its own: his hands stay where they are)
                elbow_rate(self, t, "_elbow_prev_lean", {E["lead"] for E in list(WHISPERS) + list(HALF_STEPS)})
        # (round 42: after the lean, which would otherwise choose its own elbow for the lowered hand: only his right arm and thumb)
        if getattr(self, "_mesh_hold", False) and BF_.get("under") and BF_.get("way"):
            whip_way(self, t, False)
            lean_swivel(self, t, False)
        if getattr(self, "_mesh_hold", False) and ((GRIP or {}).get("w14c") or {}).get("on"):
            # (stage 6 step 15, E29 (decisions 229-230): W14c built into the solve: the last pass, each frame's end, before it is recorded)
            _w14c_frame(self)
        box_hands_open(self, t)
        return out

    def _solve_frame_dance(self, t, checks=True):
        P, D = self.plan, self.dancers
        if self._whip_pairs is None:
            self._whip_pairs = {(L.lead, L.follow): L.w for L in P.links if L.kind == "closed"}
            self._jdraw = self._jdraw_curves()
        for d_ in D.values():
            d_.state["arch_hold"] = 0.0
            if getattr(d_.body, "palm_ext", None):
                d_.body.palm_ext = {}
        links, partner = self._lower_all(t)
        self._legs_planned(links, partner, t)
        # connection targets
        tg = {}          # (dancer, side) -> list of (w, P, y, n, pole)
        conn = []
        closed_links = []  # the whip's closed holds taken this frame (link, weight)
        both = {}
        closed_w = {}
        for L in links:
            if L.kind == "hand":
                both.setdefault((L.lead, L.follow), []).append(L)
            else:
                closed_w[(L.lead, L.follow)] = DS.smoother(self._pose_w(L.w, t))
        # the heads turn aside a little before the closed position takes hold and stay so a little after
        closed_look = {}
        for L in P.links:
            if L.kind == "closed" and L.lead in D and L.follow in D:
                v_ = DS.smoother(max(self._pose_w(L.w, t + 0.35), self._pose_w(L.w, t - 0.35)))
                if v_ > 0:
                    k_ = (L.lead, L.follow)
                    closed_look[k_] = max(closed_look.get(k_, 0.0), v_)
        g = self.cfg["geometry"]
        Bc = self.cfg["body"]
        closed_hands = set()
        link_w = {}          # each dancer's strongest hand link (posing weight): the free arms ease by it
        arch_w = {}          # the underarm pass's arch (0..1), per dancer: heads look along their paths
        for L in links:
            ld, fd = D[L.lead], D[L.follow]
            w = DS.smoother(self._pose_w(L.w, t))
            for nm_ in (L.lead, L.follow):
                link_w[nm_] = max(link_w.get(nm_, 0.0), w)
            if L.kind == "closed":
                # the hands go to the closed position once she is close (the physics closes from count 2); before
                # that his right arm opens toward her, so she sees where she is going (human interventions 11)
                pw0_ = self._pose_w(L.w, t)
                if self._pose_w(L.w, t + 0.05) < pw0_:
                    # letting go, over the whole release (5 to 6.4), not its last 70%: his hand came off her back
                    # and round her at up to 2.3 m/s (round 10). Her hand leaves his arm sooner, by about 5.9: kept
                    # on it as she walked away, her arm stretched back to it and the hand shook 3 to 4 cm a frame;
                    # but not in under a beat (round 11: it dropped 0.30 m at 1.16 m/s)
                    w = DS.smoother(pw0_)
                    wf_ = DS.smoother((pw0_ - HOLD_LETGO_W) / (1.0 - HOLD_LETGO_W))
                else:
                    w = DS.smoother((pw0_ - 0.3) / 0.7)
                    wf_ = w
                ro = float(np.clip(L.r(t)[0], 0.0, 1.0))
                if WHIP_OPEN_CLOSE_LAG_S > 0:
                    # (his open arm closes onto her back that much later, with the hold taken later; round 20)
                    ro = max(ro, float(np.clip(L.r(t - WHIP_OPEN_CLOSE_LAG_S)[0], 0.0, 1.0)))
                ro *= (1.0 - w)
                po_at = None
                if ro > 1e-3:
                    lf, ll = ld.state["f"], ld.state["l"]
                    Sl = ld.body.head("RightArm")
                    to = Vector((fd.state["pel"].x - Sl.x, fd.state["pel"].y - Sl.y, 0))
                    to = to.normalized() if to.length > 1e-6 else lf
                    # (round 6: at her waist's height and a little wider, fingers less up, so the hand comes round her
                    # left side under her face, not past it)
                    # (no further toward her than her near side: as she came in close, the opening hand reached 0.78 of
                    # his arm toward her pelvis, into her back, round 10)
                    dxy_ = math.hypot(fd.state["pel"].x - Sl.x, fd.state["pel"].y - Sl.y)
                    ra_ = min(0.78 * ld.dims["arm"], max(0.15, dxy_ - 0.22))
                    Po = Sl + (to * 0.75 + lf * 0.25).normalized() * ra_ - ll * 0.14 - Z * 0.24
                    yo = (to * 0.65 - ll * 0.2 + Z * 0.2).normalized()
                    no = (-ll * 0.3 + to * 0.7).normalized()
                    # nearing the hold, the palm faces her middle and the fingers go on round her left side, turned
                    # over the whole of the hold's coming (its weight averaged over 1.2 s), not in the few frames as
                    # she closes the last of the distance (round 12: the fingers swung 70 degrees in two frames, 4 cm
                    # wrist jumps on 2)
                    bk_ = fd.body.head("Spine2")
                    r_ = Vector((Po.x - bk_.x, Po.y - bk_.y, 0.0))
                    r_ = r_.normalized() if r_.length > 1e-4 else -fd.state["f"]
                    kh_ = DS.smoother(self._pose_w(L.w, t, half=0.6))
                    no = no.lerp(-r_, kh_).normalized()
                    yo = yo.lerp((Z.cross(r_) + Z * 0.12).normalized(), kh_).normalized()
                    polo = Sl - ll * 0.3 - Z * 0.25
                    tg.setdefault((L.lead, "Right"), []).append((ro, Po, yo, no, polo))
                    po_at = (len(tg[(L.lead, "Right")]) - 1, Po, ro)
                    # her left hand comes up toward his right shoulder with it, so it has little rising left to do
                    # when the closed position takes it to his arm
                    Sfl = fd.body.head("LeftArm")
                    tf_ = Vector((Sl.x - Sfl.x, Sl.y - Sfl.y, 0))
                    tf_ = tf_.normalized() if tf_.length > 1e-6 else fd.state["f"]
                    Pq = Sfl + tf_ * 0.32 - Z * 0.06 + fd.state["l"] * 0.04
                    yq = (tf_ * 0.8 + Z * 0.3).normalized()
                    nq = (-fd.state["l"] * 0.6 - Z * 0.4).normalized()
                    polq = Sfl + fd.state["l"] * 0.25 - Z * 0.3
                    tg.setdefault((L.follow, "Left"), []).append((ro, Pq, yq, nq, polq))
                BHg_ = (GRIP.get("cup") or {}).get("back_hand") if GRIP is not None else None
                if BHg_ and BHg_.get("under") and BHg_["under"].get("counts"):
                    # (round 41h: his fingers posed over every frame the link is in, by its own posing weight, 0 at both ends: posed
                    # only once the hold's weight had started, they changed shape in one frame)
                    wfg_ = DS.smoother(min(1.0, pw0_ / 0.3))
                    if wfg_ > 0.0:
                        _set_fingers(ld, "Right", BHg_["fingers"], wfg_, Bc["curl_lead_conn"])
                if w <= 1e-3:
                    continue
                # the whip's closed position: his right hand on her back at the left shoulder blade, her left hand on
                # his right upper arm
                ff, fl = fd.state["f"], fd.state["l"]
                lf, ll = ld.state["f"], ld.state["l"]
                bk = fd.body.head("Spine2")
                BH_ = (GRIP.get("cup") or {}).get("back_hand") if GRIP is not None else None
                # (round 6: at the lower edge of the shoulder blade, fingers across her back, not up toward her head,
                # which they reached as his hand came round her side under her turned head)
                # (round 10, in the offset hold: 12 cm to her left of her spine, nearer her side than round 9's 6.
                # At her spine, as decisions 20 asked, his forearm went across her back from her left side, a median
                # 3.9 to 5.7 cm into it; at 12 cm, 2.3 to 2.6)
                # (round 18, the open hold: his arm was at its full reach to 12 cm, 11.5 behind her spine and 8 below, and
                # his forearm went through her side, up to 8.4 cm; now at the edge of her shoulder blade by her side and
                # higher, the hand less far round her, the elbow out and up)
                Pl = bk - ff * (CLOSED_HAND_BEHIND + 0.02 * fd.dims.get("hip_w", 0.2)) + fl * CLOSED_HAND_ACROSS - Z * CLOSED_HAND_DOWN
                # resting on her back, not in it: the planned point taken to the nearest point of her back's surface
                # (her mesh, riding her spine), the palm's middle 3 cm off it so the curve of her back doesn't take
                # the heel of the hand and the fingertips in (round 9: it sat a median 6 to 7 cm in)
                # (the correction low-passed in her chest's frame: the nearest point of a mesh steps from one face or
                # band to the next, and his hand's target went up and down 4 to 7 cm from frame to frame; round 12)
                if BH_:
                    # (round 41d, the human's interventions 46 and 18: his palm flat on her back slightly above the small of
                    # it, about her Spine1's height, as near her spine as his arm lets a flat palm be)
                    a1_ = fd.body.head("Spine1")
                    Pl = a1_ - ff * BH_["behind_m"] + fl * BH_["across_m"] + Z * BH_["up_m"]
                    if BH_.get("under"):
                        ld.state["hold_under"] = (t, w)
                        o9_, l9_, f9_ = _chest_frame(fd)
                        Pl = o9_ - f9_ * BH_["behind_m"] + l9_ * BH_["across_m"] + Z * BH_["up_m"]
                    if BH_.get("reach_out"):
                        # (nearer her side where his arm is short of it, so the straight arm stays off her; by the share of his
                        # arm the place is at, reach_out [from, to, most added])
                        dsr_ = (Pl - ld.body.head("RightArm")).length / ld.dims["arm"]
                        ro9_ = BH_["reach_out"]
                        Pl = Pl + fl * (ro9_[2] * DS.smoother((dsr_ - ro9_[0]) / (ro9_[1] - ro9_[0])))
                if BH_ and BH_.get("under") and BH_.get("place_dx"):
                    # (a couple that far apart: the palm further round to her left, forming included; by whip: lead, follow, beat, m)
                    bpl_ = self.grid.beat_at(t)
                    for lx_, fx_, b0x_, dx_ in BH_["place_dx"]:
                        if L.lead == lx_ and L.follow == fx_ and b0x_ - 2.0 <= bpl_ <= b0x_ + 8.0:
                            Pl = Pl + _chest_frame(fd)[1] * dx_
                if BH_ and BH_.get("under") and BH_.get("far_x") and not any(
                        x_[0] == L.lead and x_[1] == L.follow and x_[2] - 2.0 <= self.grid.beat_at(t) <= x_[2] + 8.0 for x_ in BH_.get("place_dx") or ()):
                    # (while his arm is that near straight, the hold still forming, the palm further round to her left, sliding in as
                    # they close; by the share of his arm the place is at)
                    o9_, l9_, f9_ = _chest_frame(fd)
                    shr_ = (Pl + l9_ * 0.04 + Z * 0.025 + f9_ * 0.02 - ld.body.head("RightArm")).length / ld.dims["arm"]
                    fx_ = BH_["far_x"]                   # [from, to, most added (m)]
                    Pl = Pl + l9_ * self._ease_scalar((L.lead, "farx"), t, fx_[2] * DS.smoother((shr_ - fx_[0]) / (fx_[1] - fx_[0])), fx_[3] if len(fx_) > 3 else 0.15)
                if BH_ and BH_.get("under") and BH_.get("reach_adapt") and not any(
                        x_[0] == L.lead and x_[1] == L.follow and x_[2] - 2.0 <= self.grid.beat_at(t) <= x_[2] + 8.0 for x_ in BH_.get("place_dx") or ()):
                    # (where his arm, its shoulder blade drawn toward her, can't get a flat palm there, the place goes up and a little
                    # nearer her spine by what's missing, not in: round 41f)
                    Sr_ = ld.body.head("RightArm")
                    o9_, l9_, f9_ = _chest_frame(fd)
                    ra_ = BH_["reach_adapt"]                 # [share of the arm, the blade's allowance, most up, most nearer, gain]
                    W9_ = Pl + l9_ * 0.04 + Z * 0.025 + f9_ * 0.02
                    def_ = (W9_ - Sr_).length - ra_[0] * ld.dims["arm"] - ra_[1]
                    k9_ = max(0.0, def_) * ra_[4]
                    zz_ = self._ease_scalar((L.lead, "reachz"), t, min(k9_, ra_[2]), 0.15)
                    xn_ = self._ease_scalar((L.lead, "reachx"), t, min(k9_ * 0.5, ra_[3]), 0.15)
                    Pl = Pl + Z * zz_ - l9_ * xn_
                srf = self._surface(L.follow, Pl, ("Spine", "Spine1", "Spine2") if BH_ else ("Spine1", "Spine2"))
                msf_ = None
                if BH_ and BH_.get("under") and BH_.get("mesh") and getattr(self, "_mesh_hold", False) and w > 0.02:
                    # (the places the config gives by whip aren't kept in from her back's edge)
                    self._edge_on = not any(x_[0] == L.lead and x_[1] == L.follow and x_[2] - 2.0 <= self.grid.beat_at(t) <= x_[2] + 8.0
                                            for x_ in BH_.get("place_dx") or ())
                    msf_ = self._mesh_surface(fd, t, Pl, BH_.get("fit_m", 0.035), fit=BH_.get("fit", "lsq"))
                    if msf_ is not None:
                        srf = msf_
                if srf is not None:
                    Pl = Pl + self._steady((L.lead, "rest"), t, fd, srf[0] + srf[1] * (BH_["off_m"] if BH_ else 0.03) - Pl,
                                           **({"tau": BH_["rest_tau"]} if BH_ and BH_.get("rest_tau") else {}))
                # (the palm turned with the curve of her back at his hand, so it lies flat there, and the fingers on
                # round her the way his hand came, toward her spine, in line with his forearm. Round 12: they were
                # asked to point back toward her left side, which the wrist can't do)
                rd_ = Vector((Pl.x - bk.x, Pl.y - bk.y, 0.0))
                rd_ = rd_.normalized() if rd_.length > 1e-4 else -ff
                nl = (ff * 0.5 - rd_ * 0.5).normalized()
                yl = Z.cross(rd_) + Z * 0.12
                # (his fingers along her back toward her spine: the hand lies on her shoulder blade and his wrist comes round
                # the edge of her back; round 19)
                fsp_ = CLOSED_FINGERS_SPINE
                if FINGERS_SPINE_FORM is not None and self.grid.beat_at(t) >= WRIST_HOLD_BLEND_FROM:
                    # (his fingers turned toward her spine only as the hold's weight comes in: round 28)
                    fsp_ *= DS.smoother((w - FINGERS_SPINE_FORM[0]) / (FINGERS_SPINE_FORM[1] - FINGERS_SPINE_FORM[0]))
                yl = yl.normalized().lerp((-fl - Z * 0.1).normalized(), fsp_)
                yl = (yl - nl * yl.dot(nl)).normalized()
                if BH_ and srf is not None:
                    # (the palm's own face on her back's, its normal low-passed in her chest's frame with the point)
                    nfit_ = srf[1] if msf_ is not None else self._surface_fit(L.follow, srf, ("Spine", "Spine1", "Spine2"), BH_.get("fit_m", 0.035)) if BH_.get("under") else srf[1]
                    ns_b = self._steady((L.lead, "restn"), t, fd, nfit_, **({"tau": BH_["rest_tau"]} if BH_.get("rest_tau") else {}))
                    nl = -ns_b.normalized() if ns_b.length > 1e-6 else -srf[1]
                    ph9_ = math.radians(BH_["fingers_deg"])      # (0 across toward her spine, 90 down her back)
                    fl9_ = _chest_frame(fd)[1] if BH_.get("under") else fl
                    t09_ = (-fl9_ - nl * (-fl9_).dot(nl)).normalized()
                    t19_ = (-Z - nl * (-Z).dot(nl)).normalized()
                    yl = (t09_ * math.cos(ph9_) + t19_ * math.sin(ph9_)).normalized()
                    yl = (yl - nl * yl.dot(nl)).normalized()
                    if BH_.get("roll_deg"):
                        # (the palm's own lean about its fingers' line: its upper edge toward her back)
                        nl = (Quaternion(yl, math.radians(BH_["roll_deg"])) @ nl).normalized()
                    if not (BH_.get("under") and BH_["under"].get("counts")):
                        wfg_ = DS.smoother(min(1.0, self._pose_w(L.w, t, half=0.8) / 0.3)) if BH_.get("under") else w
                        _set_fingers(ld, "Right", BH_["fingers"], wfg_, Bc["curl_lead_conn"])
                Sl = ld.body.head("RightArm")
                # (his shoulder blade drawn further forward round her, and his elbow less low: a frame; round 18)
                ld.state["shb_max_Right"] = 18.0 + (SHB_HOLD_DEG - 18.0) * w
                if WRIST_HOLD_BLEND is not None and (BH_ or self.plan.grid.beat_at(t) >= WRIST_HOLD_BLEND_FROM):
                    # (eased in with the hold's weight: WRIST_HOLD_BLEND; round 27)
                    kw_ = DS.smoother((w - WRIST_HOLD_BLEND[0]) / (WRIST_HOLD_BLEND[1] - WRIST_HOLD_BLEND[0]))
                    if kw_ > 0.0:
                        WH9_ = BH_.get("wrist", WRIST_HOLD) if BH_ else WRIST_HOLD
                        ld.state["wrist_lim_Right"] = {k_: DB.WRIST[k_] + (WH9_[k_] - DB.WRIST[k_]) * kw_
                                                       for k_ in WH9_}
                elif w > 0.5:
                    # (his wrist bent round the edge of her back, so his palm lies on her shoulder blade with the fingers
                    # across it; round 19)
                    ld.state["wrist_lim_Right"] = BH_.get("wrist", WRIST_HOLD) if BH_ else WRIST_HOLD
                # (the elbow's pole a little more toward her than round 18's 10 cm: his arm round her; round 19)
                poll = Sl - ll * 0.35 - Z * 0.10 + lf * 0.25
                if BH_ and srf is not None:
                    # (round 41d: the elbow at a fixed angle round the line from his shoulder to his palm, so the hand lies
                    # flat with the wrist least bent)
                    ax9_ = (Pl - Sl).normalized()
                    e19_ = ax9_.cross(Z).normalized()
                    e29_ = ax9_.cross(e19_)
                    th9_ = math.radians(BH_["elbow_deg"])
                    poll = Sl + ax9_ * 0.25 + (e19_ * math.cos(th9_) + e29_ * math.sin(th9_)) * 0.5
                    if BH_.get("under"):
                        # (round 41e: under her arm: his elbow's own place in her chest's frame, low and out)
                        poll = _under_place(fd, "his_elbow", BH_["under"], ld.dims["arm"], ld.dims["arm"])
                sh = ld.body.head("RightArm")
                Pf = sh - ll * 0.06 - Z * 0.07 + lf * 0.02
                hq_ = self._hold_pq.get((L.follow, "Left"))
                if hq_ is not None and 0.0 < t - hq_[0] <= 0.05:
                    # (where her palm rested on his arm a frame ago, so as she lets go it lifts off his arm instead of
                    # passing through it toward the point planned inside it; round 10)
                    Pf = hq_[1].copy()
                yf = (-ll * 0.2 + Z * 0.5 + lf * 0.6).normalized()
                nf = (sh - ll * 0.0 - Pf).normalized() if (sh - Pf).length > 1e-4 else -lf
                nf = (-ll * 0.8 - lf * 0.2).normalized()
                Sf = fd.body.head("LeftArm")
                polf = Sf + fl * 0.3 - Z * 0.3 - ff * 0.05
                if BH_ and BH_.get("under"):
                    polf = _under_place(fd, "her_elbow", BH_["under"], fd.dims["arm"], ld.dims["arm"])
                Pl_full_ = Pl.copy()
                ld.state["hold_P"] = (t, Pl_full_.copy())
                if BH_ and BH_.get("under"):
                    ld.body.twist_wrap = ("Right",)
                if BH_ and BH_.get("turn_from") and po_at is None and w < 0.999:
                    # (letting go: the palm keeps to her side's own facing on its way, as it did coming in; round 41f)
                    pvg_ = self._pt_prev.get((L.lead, "Right"))
                    if pvg_ is not None and 0.0 < t - pvg_[0] <= 0.05:
                        rpg_ = Vector((pvg_[1].x - bk.x, pvg_[1].y - bk.y, 0.0))
                        if rpg_.length > 1e-4:
                            rpg_.normalize()
                            wng_ = DS.smoother((w - BH_["turn_from"]) / (1.0 - BH_["turn_from"]))
                            nsg_ = -rpg_
                            ysg_ = Z.cross(rpg_) + Z * 0.12
                            ysg_ = (ysg_ - nsg_ * ysg_.dot(nsg_)).normalized()
                            nl = nsg_.lerp(nl, wng_).normalized()
                            yl = ysg_.lerp(yl, wng_)
                            yl = (yl - nl * yl.dot(nl)).normalized()
                for Sx, Rx, PP in ((Sl, ld.dims["arm"], "l"), (Sf, fd.dims["arm"], "f")):
                    tgt = Pl if PP == "l" else Pf
                    dd = tgt - Sx
                    if dd.length > Bc["reach_clamp"] * Rx and not (PP == "l" and BH_ and BH_.get("under")):
                        tgt = Sx + dd * (Bc["reach_clamp"] * Rx / dd.length)
                    if PP == "l":
                        Pl = tgt
                    else:
                        Pf = tgt
                if po_at is not None:
                    # from his opening hand to her back round her left side, not through her (round 11: his palm went
                    # 6 cm into her back as the hold formed, the two places mixed straight)
                    i_, Po_, ro_ = po_at
                    if BH_:
                        # (the path to the hold's own place, not to the point his reach leaves it short at, which lies in her)
                        Pl = Pl_full_
                    Pl = self._round_her(Po_, Pl, w / max(w + ro_, 1e-6), fd, (self.__dict__.setdefault("_round_prev", {}), L.lead, t) if BH_ else None)
                    # and its palm 3 cm off her back's surface on the way, as when it rests there (round 12: her body
                    # is not round, and the heel of his hand went 3 to 4 cm into her between the two places)
                    kf_ = kh_
                    srf = self._surface(L.follow, Pl, ("Spine", "Spine1", "Spine2"))
                    if srf is not None:
                        sd_, nr_ = (Pl - srf[0]).dot(srf[1]), (Pl - srf[0]).length
                        rm_ = 0.03 if not BH_ else 0.03 + (BH_["off_m"] - 0.03) * DS.smoother((w - 0.7) / 0.3)
                        if FORM_ROOM_EXTRA and self.grid.beat_at(t) >= WRIST_HOLD_BLEND_FROM:
                            rm_ += FORM_ROOM_EXTRA * (1.0 - DS.smoother((w - 0.7) / 0.3))     # (round 27)
                        c_ = srf[1] * ((rm_ - sd_) * (1.0 - DS.smoother((nr_ - 0.06) / 0.04)) * kf_) \
                            if sd_ < rm_ else Vector()
                        Pl = Pl + self._steady((L.lead, "forming"), t, fd, c_,
                                               tau=FORM_TAU_S if self.grid.beat_at(t) >= WRIST_HOLD_BLEND_FROM else None)
                    # its palm keeps facing her middle and its fingers point on round her as it comes round her side.
                    # His open hand faces her and his hand on her back faces him, so mixed directly the palm's
                    # direction went through nothing and turned over in one frame, the wrist jumping 4 cm (round 12)
                    e_ = tg[(L.lead, "Right")][i_]
                    rp_ = Vector((Pl.x - bk.x, Pl.y - bk.y, 0.0))
                    rp_ = rp_.normalized() if rp_.length > 1e-4 else -ff
                    ns_ = -rp_
                    ys_ = Z.cross(rp_) + Z * 0.12
                    ys_ = (ys_ - ns_ * ys_.dot(ns_)).normalized()
                    # (round 41e: in the under-arm hold the palm keeps to her side's own facing until it is nearly there: turned to
                    # the hold's facing on the way, its fingers went 4 cm into her)
                    wn_ = DS.smoother((w - BH_["turn_from"]) / (1.0 - BH_["turn_from"])) if BH_ and BH_.get("turn_from") else w
                    ne_ = e_[3].lerp(ns_, kf_).lerp(nl, wn_).normalized()
                    ye_ = e_[2].lerp(ys_, kf_).lerp(yl, wn_)
                    ye_ = (ye_ - ne_ * ye_.dot(ne_)).normalized()
                    tg[(L.lead, "Right")][i_] = (e_[0], Pl.copy(), ye_, ne_, e_[4])
                    yl, nl = ye_.copy(), ne_.copy()
                    e_ = tg[(L.lead, "Right")][i_]
                    tg[(L.lead, "Right")][i_] = (e_[0], Pl.copy()) + tuple(e_[2:])
                tg.setdefault((L.lead, "Right"), []).append((w, Pl, yl, nl, poll))
                if wf_ > 1e-6 and not (BH_ and BH_.get("under") and BH_["under"].get("counts")):
                    tg.setdefault((L.follow, "Left"), []).append((wf_, Pf, yf, nf, polf))
                if w > 0.3:
                    closed_hands.add((L.lead, "Right"))
                if wf_ > 0.3:
                    closed_hands.add((L.follow, "Left"))
                conn.append((L, w))
                closed_links.append((L, w, wf_))
                continue
            r = float(np.clip(L.r(t)[0], 0.0, 1.0))      # keyed unhurried (minimum jerk)
            xe_, dh_ = 0.0, None
            Sl, Sf = ld.body.head(f"{L.lside}Arm"), fd.body.head(f"{L.fside}Arm")
            key = (ld.track.person, fd.track.person)
            if key not in self._h:
                self._h[key] = DS.distances(ld.dims, fd.dims, self.cfg)["h"]
            h = self._h[key]
            Rl, Rf = ld.dims["arm"], fd.dims["arm"]
            # where the two arms meet: his frame steady (his arm a little less extended than hers), so her arm shows
            # most of the stretch and the compression
            dpl = math.hypot(Sf.x - Sl.x, Sf.y - Sl.y)
            kap = Bc["lead_arm_share"] + (1 - Bc["lead_arm_share"]) * DS.smooth((dpl - 0.55) / 0.35)
            lo, hi = 0.0, 1.0
            for _ in range(24):
                s = (lo + hi) / 2
                C = Vector((Sl.x + s * (Sf.x - Sl.x), Sl.y + s * (Sf.y - Sl.y), h))
                if (C - Sl).length / Rl > kap * (C - Sf).length / Rf:
                    hi = s
                else:
                    lo = s
            dxy = Vector((Sf.x - Sl.x, Sf.y - Sl.y, 0))
            dvec = dxy.normalized() if dxy.length > 1e-6 else ld.state["f"].copy()
            pair = both[(L.lead, L.follow)]
            two = DS.smoother((min(self._pose_w(x.w, t) for x in pair) - 0.4) / 0.3) if len(pair) == 2 else 0.0
            if two > 0:
                # two hands: in a little toward the line between the partners (eased in and out, not switched)
                mid = (ld.state["pel"] + fd.state["pel"]) / 2
                ax = Vector((fd.state["pel"].x - ld.state["pel"].x, fd.state["pel"].y - ld.state["pel"].y, 0))
                if ax.length > 1e-6:
                    ax.normalize()
                    off = Vector((C.x - mid.x, C.y - mid.y, 0))
                    perp = off - ax * off.dot(ax)
                    if perp.length > 1e-6:
                        C = C - perp.normalized() * min(Bc["two_hand_inset"], perp.length) * two
            cw = closed_w.get((L.lead, L.follow), 0.0) if L.lside == "Left" else 0.0
            pr_ = (L.lead, L.follow)
            # (the hands go there over a longer time than the hold takes, so his hand comes down under 1.3 m/s:
            # round 12)
            cwh = DS.smoother(self._pose_w(self._whip_pairs[pr_], t, half=0.8)) \
                if (L.lside == "Left" and pr_ in self._whip_pairs) else cw
            if cwh > 0:
                # closed position: the joined hands (his left, her right) low and in front of him, between her waist
                # and chest, his elbow bent and down, as a social whip holds them (round 11, decisions 22; rounds 6
                # to 10 had them up at her shoulder and out to his left, a ballroom frame)
                # (round 17: between the two of them, in front of both, at her waist to chest; in front of him, they
                # were behind her side line by a median 55 degrees, her shoulder turned past what it allows)
                Cc = (ld.state["pel"] + fd.state["pel"]) / 2
                ul_ = Vector((fd.state["pel"].x - ld.state["pel"].x, fd.state["pel"].y - ld.state["pel"].y, 0.0))
                if ul_.length > 1e-6:
                    # (out on the open side of the offset hold, his left and her right, off the line between them: on it,
                    # their fingers went into each other's hips and waists, up to 4.4 cm)
                    ul_.normalize()
                    Cc = Cc + Vector((-ul_.y, ul_.x, 0.0)) * WHIP_HANDS_SIDE
                Cc.z = fd.state["pel"].z + WHIP_HANDS_UP
                if WHIP_HANDS_AHEAD_M > 0:
                    # (in front of her shoulder line, her held hand: with her body still turning into the hold to 3.3, the
                    # hold's place on its open side was behind her, her arm 47 to 56 degrees behind her side line; round 20)
                    sf_ = fd.body.head(f"{L.fside}Arm")
                    fw_ = fd.state["f"].copy()
                    ah_ = (Cc - sf_).dot(fw_)
                    if ah_ < WHIP_HANDS_AHEAD_M:
                        dr_ = fw_
                        if WHIP_HANDS_AHEAD_NOT_TO_HIM:
                            # (not toward him: pushed along her facing, the joined hands' fingers went 4.5 cm into his
                            # chest at 3.4)
                            tw_ = Vector((ld.state["pel"].x - fd.state["pel"].x, ld.state["pel"].y - fd.state["pel"].y, 0.0))
                            if tw_.length > 1e-6:
                                tw_.normalize()
                                if dr_.dot(tw_) > 0:
                                    dr_ = dr_ - tw_ * dr_.dot(tw_)
                            k_ = dr_.dot(fw_)
                            dr_ = dr_ / k_ if k_ > 0.2 else fw_
                        Cc = Cc + dr_ * (WHIP_HANDS_AHEAD_M - ah_)
                C = C.lerp(Cc, cwh)
            jd_ = float(np.clip(self._jdraw[id(L)][0](t)[0], 0.0, 1.0)) if id(L) in self._jdraw else 0.0
            if jd_ > 0:
                # the whip's "J" (round 20, human interventions 19): on 2 his left hand draws the joined hands to his left
                # as he goes out of the slot, before his body turns; her turn into the hold follows it through her arm.
                # (WHIP_J_DRAW_SLOT: to his left as he faced her on 1, across the slot, rather than his body's left, which
                # turns with him and by 3.2 drew her hand behind her)
                lj_ = ld.state["l"]
                if WHIP_J_DRAW_SLOT:
                    vv_ = next((Vector((vx_, vy_, 0.0)) for ta_, tb_, vx_, vy_, *_ in self._jdraw[id(L)][1] if ta_ <= t <= tb_), None)
                    if vv_ is not None:
                        lj_ = vv_
                # (a couple's own size of draw, by "lead/follow": a tall lead's reads sooner; round 22)
                b0w_ = next((w_[4] for w_ in self._jdraw[id(L)][1] if w_[0] <= t <= w_[1]), None)
                C = C + lj_ * (WHIP_J_DRAW_M_PAIR.get(f"{L.lead}/{L.follow}@{b0w_}",
                                                      WHIP_J_DRAW_M_PAIR.get(f"{L.lead}/{L.follow}", WHIP_J_DRAW_M)) * jd_)
            if WHIP_J_DRAW_COM > 0 and id(L) in self._jdraw:
                # (the joined hands across the slot against his centre of mass, not his hips' sway, from before the draw
                # to after it: `whip_entry` reads the draw so, and with his steps changed, his sway moved a whip's draw by up
                # to 0.3 beat either way; round 21)
                for ta_, tb_, vx_, vy_, *_ in self._jdraw[id(L)][1]:
                    if ta_ <= t <= tb_:
                        e_ = DS.smoother(min(1.0, (t - ta_) / 0.25, (tb_ - t) / 0.25))
                        X_ = np.asarray(self.plan.tracks[L.lead].X(t), float).ravel()
                        s_ = (ld.state["pel"].x - X_[0]) * vx_ + (ld.state["pel"].y - X_[1]) * vy_
                        C = C - Vector((vx_, vy_, 0.0)) * (WHIP_J_DRAW_COM * e_ * s_)
                        break
            if WHIP_J_DRAW_CARRY > 0 and id(L) in self._jdraw:
                # (and carried across the slot with his centre of mass as it goes out to his left: half his move was lost
                # from the draw as `whip_entry` reads it, against his centre of mass; round 21)
                for ta_, tb_, vx_, vy_, *_ in self._jdraw[id(L)][1]:
                    if ta_ <= t <= tb_:
                        e_ = DS.smoother(min(1.0, (t - ta_) / 0.25, (tb_ - t) / 0.25))
                        tr_ = self.plan.tracks[L.lead]
                        X_, X0_ = np.asarray(tr_.X(t), float).ravel(), np.asarray(tr_.X(ta_), float).ravel()
                        s_ = (X_[0] - X0_[0]) * vx_ + (X_[1] - X0_[1]) * vy_
                        C = C + Vector((vx_, vy_, 0.0)) * (WHIP_J_DRAW_CARRY * e_ * s_)
                        break
            if L.lside == "Left" and (L.lead, L.follow) in self._whip_pairs:
                # the whip's joined hands keep clear of both bodies, from as the hold forms to after it lets go, so
                # neither's fingers go into the other (round 11: lowered, his fingers went 4 cm into her side as she
                # came in, hers into his as she left)
                wj = DS.smoother(max(self._pose_w(self._whip_pairs[(L.lead, L.follow)], t + dt_)
                                     for dt_ in (-1.0, -0.5, 0.0, 0.5)))
                if wj > 0:
                    for bd_, cl_ in ((ld.body, WHIP_HANDS_CLEAR_HIM_M or WHIP_HANDS_CLEAR_M), (fd.body, WHIP_HANDS_CLEAR_M)):
                        a0_, a1_ = bd_.head("Hips"), bd_.head("Neck")
                        ax_ = a1_ - a0_
                        q_ = a0_ + ax_ * max(0.0, min(1.0, (C - a0_).dot(ax_) / max(ax_.length_squared, 1e-9)))
                        dh_ = Vector((C.x - q_.x, C.y - q_.y, 0.0))
                        if 1e-4 < dh_.length < cl_:
                            C = C + dh_.normalized() * ((cl_ - dh_.length) * wj)
            tk = float(np.clip(L.tk(t)[0], 0.0, 1.0)) if hasattr(L, "tk") else 0.0
            if tk > 0:
                # the tuck: his left hand draws her right hand across, toward her left hip and a little in front of
                # her (she feels it and sees it; human interventions 11); the raise goes up out of it
                ff, fl = fd.state["f"], fd.state["l"]
                hp = fd.state["pel"]
                # (24 cm to her left, was 22: the smallest couple's cue was 15.3 cm against the 15 it must read at)
                Ct = Vector((hp.x, hp.y, hp.z + 0.04)) + fl * 0.24 + ff * 0.30
                C0 = C.copy()
                C = C.lerp(Ct, tk)
                # the scoop: the raise goes up from the tucked hand, keeping its sideways offset while the tuck holds,
                # scaled to at most 20 cm (the full draw is about 48 cm, mostly beyond the arms' reach once raised: as
                # the tuck let go, the raised point swept that across in a third of a beat, and the hand snapped 10 cm
                # sideways in a tenth of one)
                full = Vector((Ct.x - C0.x, Ct.y - C0.y, 0.0))
                tuck_off = Vector((C.x - C0.x, C.y - C0.y, 0.0)) * min(1.0, 0.20 / max(full.length, 1e-6))
            else:
                tuck_off = Vector()
            ar = float(np.clip(L.ar(t)[0], 0.0, 1.0)) if hasattr(L, "ar") else 0.0
            ar0 = ar
            if ar0 > 0:
                arch_w[L.lead] = max(arch_w.get(L.lead, 0.0), ar0)
                arch_w[L.follow] = max(arch_w.get(L.follow, 0.0), ar0)
            if hasattr(L, "ar"):
                # her free arm stays in through the underarm pass and its turn, held a little after the arch lets go
                # (round 8: turning to her left past his right side, her free arm swept out through him)
                ah_ = max(ar0, float(np.clip(L.ar(t - 0.6)[0], 0.0, 1.0)))
                if ah_ > 0:
                    D[L.follow].state["arch_hold"] = max(D[L.follow].state.get("arch_hold", 0.0), ah_)
            if r > 0:
                top = fd.body.tail("Head")
                hc = fd.body.mid("Head")
                # over her head, a little toward him, and no lower than a raised arm's height for him or her
                # standing height (when she dips under it in a pivot, the hand stays up instead of following her
                # head down)
                k = 0.22 * (1.0 - 0.5 * ar)    # in the underarm pass, nearer straight over her head (clear of his)
                if ar <= 0:
                    # (once the hand is all the way up, straight over her head: 0.22 of the way toward him, it was behind
                    # her head as she turned her back to him under it, her shoulder 60 to 70 degrees behind her side line;
                    # taken earlier, the tuck read late; round 17)
                    k = k + (RAISED_TOWARD - k) * DS.smoother((r - 0.9) / 0.1)
                # (round 17: 0.22 of the way toward him and 11 cm over her head top, her hand was behind her head as she
                # turned her back to him under it, her shoulder 60 to 70 degrees behind her side line)
                bt_ = P.grid.beat_at(t)
                if ar <= 0 and any(nm_ == "TUCK" and b0_ <= bt_ <= b0_ + 6.0 for b0_, nm_, _n in P.tracks[L.follow].patterns):
                    # (in the tuck turn her raised shoulder blade reaches toward the joined hands further: the hand is
                    # out of his reach over her head as she turns her back to him; round 19)
                    fd.state["shb_max_" + L.fside] = 18.0 + (TUCK_SHB_DEG - 18.0) * r
                zr = max(top.z + RAISED_OVER_M, Sl.z + 0.32, fd.dims["height"] + 0.06)
                TUx_ = (GRIP or {}).get("tuck_up") or {}
                if TUx_.get("over_extra_m") and L.lside == "Left" and getattr(self, "_tup_ev", None):
                    # (stage 3k: in an upright tuck's turn the joined hands go higher over her head, so her elbow can circle above
                    # her head with her wrist in range: over_extra_m more, eased in over counts over_in and out over over_out)
                    Ex_ = next((E for E in self._tup_ev if E["lead"] == L.lead and E["follow"] == L.follow and
                                E["T"](TUx_.get("over_in", [2.8, 3.5])[0]) < t < E["T"](TUx_.get("over_out", [5.2, 5.8])[1])), None)
                    if Ex_ is not None:
                        cx_ = self.grid.beat_at(t - Ex_["off"]) - Ex_["b0"] + 1.0
                        oi_, oo_ = TUx_.get("over_in", [2.8, 3.5]), TUx_.get("over_out", [5.2, 5.8])
                        zr += TUx_["over_extra_m"] * DS.smoother((cx_ - oi_[0]) / (oi_[1] - oi_[0])) * (1.0 - DS.smoother((cx_ - oo_[0]) / (oo_[1] - oo_[0])))
                Cr = Vector((hc.x + k * (Sl.x - hc.x), hc.y + k * (Sl.y - hc.y), zr)) + tuck_off
                if ar > 0:
                    # the underarm pass's arch (round 8, human interventions 13): he keeps facing her and she passes
                    # his RIGHT side, so the joined hands carried over her head, just on his side of it (2 cm toward
                    # him) and up to 15 cm ahead of it until she is level with him, put his raised left arm across his
                    # own midline above his head to his right, elbow up; she goes under it by his right shoulder.
                    # Above his own standing height where both arms reach, and 16 cm over her head (his wrist clears
                    # her head top by 10). Rounds 6 and 7 carried the hands 6 cm beyond her head with him turned side
                    # on: she was on his left, under his hand at the end of an arm out like a flagpole
                    v = P.tracks[L.follow].Vs(t)
                    vv = Vector((float(v[0]), float(v[1]), 0.0))
                    vh = vv.normalized() if vv.length > 0.15 else fd.state["f"].copy()
                    tow = Vector((ld.state["pel"].x - hc.x, ld.state["pel"].y - hc.y, 0.0))
                    tow = tow - vh * tow.dot(vh)
                    tow = tow.normalized() if tow.length > 1e-6 else Vector((0.0, 0.0, 0.0))
                    ah_ = Vector((ld.state["pel"].x - hc.x, ld.state["pel"].y - hc.y, 0.0)).dot(vh)
                    Cg = Vector((hc.x, hc.y, 0.0)) + tow * 0.02 + vh * (ARCH_LEAD_M * DS.smoother(ah_ / ARCH_LEAD_M))
                    Cg.z = max(ld.dims["height"] + 0.03, top.z + 0.16)
                    # no higher than both arms reach over that spot (her shoulder drops as she steps): lower, rather
                    # than drawn back toward him, down to 10 cm over her head
                    kc_ = Bc["reach_clamp"] * 0.995
                    zl = Sl.z + math.sqrt(max((kc_ * Rl) ** 2 - (Cg.x - Sl.x) ** 2 - (Cg.y - Sl.y) ** 2, 0.0))
                    zf = Sf.z + math.sqrt(max((kc_ * Rf) ** 2 - (Cg.x - Sf.x) ** 2 - (Cg.y - Sf.y) ** 2, 0.0))
                    Cg.z = max(min(Cg.z, zl, zf), top.z + 0.12)
                    # (the height a reach allows falls steeply near the reach's edge: as she went past him the hands
                    # dropped 6 cm in a frame on 4.2, the biggest jump in the rotation since round 10; round 12)
                    zp_ = self._cg_z.get(id(L))
                    if zp_ is not None and 0.0 < t - zp_[0] <= 0.05:
                        Cg.z = zp_[1] + (Cg.z - zp_[1]) * (1.0 - math.exp(-(t - zp_[0]) / ARCH_Z_TAU_S))
                    self._cg_z[id(L)] = (t, Cg.z)
                    Cr = Cr.lerp(Cg, ar)
                C = C.lerp(Cr, r)
            # within both arms' reach: a raised hand points toward her head as far as his arm goes while she is
            # still on her way; when they are too far apart for both, the hands part (the checks count it)
            Cn = C.copy()
            for Sx, Rx in ((Sl, Rl), (Sf, Rf)):
                dd = Cn - Sx
                if dd.length > Bc["reach_clamp"] * Rx:
                    Cn = Sx + dd * (Bc["reach_clamp"] * Rx / dd.length)
            if r > 0:
                # a raised hand keeps its height as she travels away and comes in toward the two of them instead
                # (it used to be pulled down along his arm, so it dipped while she was still turning under it; human
                # interventions 10); lower only when no point at that height is within both arms
                # near and beyond the full stretch, the reaches are taken a little longer than the arms (by half the
                # gap between them, plus 4 cm fading out once well within reach): the hands part a few centimetres
                # there rather than the raised point appearing out of nothing when the reaches first touch (it used
                # to ease from the clamped hand over 6 cm of overlap, which she closes in two frames walking in: a
                # 10 cm snap in the tuck's scoop)
                kr_ = Bc["reach_clamp"]
                gap = (Sf - Sl).length - kr_ * (Rl + Rf)
                e_ = max(0.0, gap) / 2 + 0.04 * (1.0 - DS.smoother(-gap / 0.2))
                rq = self._raised_reach(C, Sl, Rl + e_ / kr_, Sf, Rf + e_ / kr_, kr_)
                Cq = Cn if rq is None else rq[0]
                C = Cn.lerp(Cq, r)
            else:
                C = Cn
            if r > 0:
                # a raised hand keeps clear of her head: below her head top, at least 24 cm from her head's axis
                # across the floor (his fingers reach toward her), moved toward him, the least that does it (coming
                # down at the end of the underarm pass his fingers brushed her ear). Always toward him: pushed away
                # from her head instead, it swung across as the tuck's hand passed over her head
                hcen, htop = fd.body.mid("Head"), fd.body.tail("Head")
                # (from 16 cm over her head top, fully by 4 cm over it: his palm and fingers reach below the joined
                # point; not under the underarm pass's arch, where the hands sit over and beyond her head on purpose)
                # (once the arch starts to let go, after she has passed under, it applies: his fingers touched the
                # equal-height couple's heads there; round 7)
                # (in the underarm pass, from 22 cm over her head top, fully by 10: the equal-height couple's arch
                # comes down only 5 to 10 cm over her crown, and his fingers touched it; round 7)
                arched = hasattr(L, "ar") and max(float(L.ar(t - 0.7)[0]), float(L.ar(t - 1.4)[0]), ar0) > 0
                hb_ = 0.22 if arched else 0.16
                wv = DS.smoother((htop.z + hb_ - C.z) / 0.12) * DS.smoother((C.z - (hcen.z - 0.35)) / 0.10) * \
                    (1.0 - DS.smoother((ar0 - 0.6) / 0.4))
                dh_ = Vector((C.x - hcen.x, C.y - hcen.y, 0.0))
                tl_ = Vector((Sl.x - hcen.x, Sl.y - hcen.y, 0.0))
                if wv > 0 and dh_.length < 0.24 and tl_.length > 1e-6:
                    tn_ = tl_.normalized()
                    b_ = dh_.dot(tn_)
                    s_ = -b_ + math.sqrt(max(b_ * b_ - dh_.length_squared + 0.24 ** 2, 0.0))
                    C = C + tn_ * (s_ * wv)
            if cwh > 0 or r > 0.3:
                # (and a raised hand in the passes, hers measured too: round 14) the whip's joined hands go no faster than HELD_MAX_MS in the world (round 12: 1.32 m/s as they came
                # down into the hold)
                hp_ = self._held_prev.get(id(L))
                if hp_ is not None and 0.0 < t - hp_[0] <= 0.05:
                    dC_, mC_ = C - hp_[1], (HELD_MAX_MS if cwh > 0 else HELD_RAISED_MS) * (t - hp_[0])
                    if dC_.length > mC_:
                        C = hp_[1] + dC_ * (mC_ / dC_.length)
                if WHIP_HANDS_CLEAR_AFTER_LIMIT and L.lside == "Left" and (L.lead, L.follow) in self._whip_pairs:
                    # (the whip's joined hands clear of both bodies again after the speed limit: held back by it as he
                    # turned into the hold, the hands' point came 18 to 21 cm from his axis at 3.2 to 3.8 and her fingers
                    # went 4 to 5 cm into his chest; round 21)
                    if WHIP_HANDS_CLEAR_AFTER_LAG_S is None:
                        wj_ = DS.smoother(max(self._pose_w(self._whip_pairs[(L.lead, L.follow)], t + dt_)
                                              for dt_ in (-1.0, -0.5, 0.0, 0.5)))
                    else:
                        # (as the hold itself is taken, this long after: from a second before it, the push took the held
                        # hands to 1.31 m/s as the hold formed at 2.5; round 22)
                        wj_ = DS.smoother(self._pose_w(self._whip_pairs[(L.lead, L.follow)], t - WHIP_HANDS_CLEAR_AFTER_LAG_S))
                    ca_ = WHIP_HANDS_CLEAR_AFTER_PAIR.get(f"{L.lead}/{L.follow}", WHIP_HANDS_CLEAR_AFTER_LIMIT)
                    if wj_ > 0 and ca_ > 0:
                        for bd_, cl_ in ((ld.body, ca_), (fd.body, ca_)):
                            a0_, a1_ = bd_.head("Hips"), bd_.head("Neck")
                            ax_ = a1_ - a0_
                            q_ = a0_ + ax_ * max(0.0, min(1.0, (C - a0_).dot(ax_) / max(ax_.length_squared, 1e-9)))
                            dh_ = Vector((C.x - q_.x, C.y - q_.y, 0.0))
                            if 1e-4 < dh_.length < cl_:
                                C = C + dh_.normalized() * ((cl_ - dh_.length) * wj_)
                        if WHIP_HANDS_CLEAR_MAX_MS > 0 and hp_ is not None and 0.0 < t - hp_[0] <= 0.05:
                            # (that push itself no faster than this from the last frame: alone it took the held hands to
                            # 1.31 m/s in two whips; round 22)
                            dC_, mC_ = C - hp_[1], WHIP_HANDS_CLEAR_MAX_MS * (t - hp_[0])
                            if dC_.length > mC_:
                                C = hp_[1] + dC_ * (mC_ / dC_.length)
                self._held_prev[id(L)] = (t, C.copy())
            po = Bc["palm_offset"]
            Pl, Pf = C - dvec * po, C + dvec * po
            nl = (Z + 0.35 * dvec).lerp(-Z + 0.2 * dvec, r).normalized()
            yl = (dvec + Z * (-0.25 + 0.25 * r)).normalized()
            yf = (-dvec + Z * (-0.25 + 0.95 * r)).normalized()
            if GRIP is not None and GRIP.get("raised", {}).get("on"):
                # (round 36: raised, his palm turns toward her and his fingers up, a cup her hand hangs in; her palm toward
                # him, her fingers down over his)
                nl = (Z + 0.35 * dvec).lerp(dvec + Z * 0.15, r).normalized()
                yl = (dvec + Z * (-0.25 + 1.25 * r)).normalized()
                yf = (-dvec + Z * (-0.25 - 0.75 * r)).normalized()
            nf = (-nl).normalized()
            if GRIP is not None and GRIP.get("cup"):
                # (round 37, human interventions 42: his hand sideways as if holding a cup, the palm toward the middle, the
                # thumb on top, the fingers toward her and curled round below; hers above it, palm down, her fingers toward
                # him to hook down into the cup; raised, the same cup with the hand, its fingers a little up)
                CU_ = GRIP["cup"]
                # (raised, back toward the dance's own raised hands by raised_to_dance: their facing and palm on palm,
                # where the underarm pass, the shoulders and the wrists were tuned; the seat after the arms still puts
                # her fingers in his cup)
                rb_ = DS.smoother(min(1.0, r / CU_["raised_to_dance"])) if CU_.get("raised_to_dance") else 0.0
                pivot_ = CU_.get("raised_mode") == "pivot"
                rp2_ = (DS.smoother(min(1.0, r / CU_["pivot_r"])) if CU_.get("pivot_r") else rb_) if pivot_ else 0.0
                if pivot_ and CU_.get("pivot_rate"):
                    # (round 38: the pivot taken and given back no faster than pivot_rate a second: as a raised hand came
                    # down at a tuck's end, her hand turning back to the cup at the hand's own pace took her wrist past
                    # 1.3 m/s)
                    pr7_ = self.__dict__.setdefault("_grip_pivot", {})
                    pp7_ = pr7_.get((L.follow, L.fside))
                    if pp7_ is not None and 0.0 < t - pp7_[0] <= 0.05:
                        m7_ = CU_["pivot_rate"] * (t - pp7_[0])
                        rp2_ = pp7_[1] + max(-m7_, min(m7_, rp2_ - pp7_[1]))
                    pr7_[(L.follow, L.fside)] = (t, rp2_)
                # (round 38: raised, her hand pivots in his cup, by the raise weight up to pivot_r)
                if pivot_:
                    rb_ = 0.0
                base_ = (yl.copy(), nl.copy(), yf.copy(), nf.copy())
                UA_, TK_ = CU_.get("uap"), CU_.get("tuck_turn")
                kind_ = self._raise_kind(L, t) if (UA_ or TK_) and r > 1e-4 else None
                ru_ = xt_ = 0.0
                rw_ = r
                ws_ = CU_.get("raise_window_s")
                if ws_ and (UA_ or TK_):
                    # (round 40: the hands' way round each other taken over a longer time than the raise itself, from a little
                    # before it to a little after: her wrist went past 1.3 m/s as a raised hand came down)
                    rw_ = float(np.mean([np.clip(L.r(t + d_)[0], 0.0, 1.0) for d_ in np.linspace(-ws_, ws_, 11)]))
                    if kind_ is None and rw_ > 1e-4:
                        for d_ in (ws_ * 0.5, -ws_ * 0.5, ws_, -ws_):
                            kind_ = kind_ or self._raise_kind(L, t + d_)
                if kind_ == "uap" and UA_:
                    # (round 39, human interventions 43: an underarm pass's cup stays a cup)
                    ru_ = DS.smoother(min(1.0, rw_ / UA_["r_full"]))
                    rb_ = 0.0
                elif kind_ == "tuck" and TK_:
                    # (only to the pattern's own end: a tuck right after it raises its hands by the tucks' own range, or they turned
                    # over in a frame)
                    efs_ = next((E for E in self._fs if E["lead"] == L.lead and E["follow"] == L.follow and
                                 E["t"][0] < t < E["T"](6.95 if E["kind"] == "TUCK" else 8.95)), None)
                    kfs_ = efs_["kind"] if efs_ is not None else None
                    xt_ = DS.smoother(min(1.0, rw_ / (TK_["r_full"] if kfs_ is None else GRIP["free_spin"].get("r_full", 0.45) if kfs_ == "SPIN"
                                                      else GRIP["free_spin"].get("r_full_tuck", GRIP["free_spin"].get("r_full", 0.45)))))
                    rb_ = 0.0
                # (a free spin's tuck: palm to palm by the event's own counts, not by the raise: the hands' turn over each other and
                # the dance's own facing at that height left his palm flat under hers; round 41i)
                xe_, PM_ = 0.0, (GRIP.get("free_spin") or {}).get("palms")
                efu_ = None
                if PM_ and L.lside == "Left":
                    efp_ = next((E for E in self._fs if E["kind"] == "TUCK" and E["lead"] == L.lead and E["follow"] == L.follow and E["t"][0] < t < E["t"][1]), None)
                    if efp_ is not None:
                        ce_ = self.grid.beat_at(t - efp_["off"]) - efp_["b0"] + 1.0
                        xe_ = DS.smoother((ce_ - PM_["in"][0]) / (PM_["in"][1] - PM_["in"][0])) * (1.0 - DS.smoother((ce_ - PM_["out"][0]) / (PM_["out"][1] - PM_["out"][0])))
                        if PM_["in"][0] < ce_ < PM_["out"][1]:
                            kind_, xt_, rb_ = "tuck", 0.0, 0.0
                if L.lside == "Left" and getattr(self, "_tup_ev", None):
                    TU_ = GRIP["tuck_up"]
                    efu_ = next((E for E in self._tup_ev if E["lead"] == L.lead and E["follow"] == L.follow and
                                 E["T"](TU_["in"][0]) < t < E["T"](TU_["out"][1])), None)
                    if efu_ is not None:
                        # (a tuck's lead with the hands upright, tipping over to the flat pivot as they go above her head: round 42, G)
                        PM_ = dict(PM_ or {}, **TU_["palms"])
                        cu_ = self.grid.beat_at(t - efu_["off"]) - efu_["b0"] + 1.0
                        xe_ = DS.smoother((cu_ - TU_["in"][0]) / (TU_["in"][1] - TU_["in"][0])) * (1.0 - DS.smoother((cu_ - TU_["out"][0]) / (TU_["out"][1] - TU_["out"][0])))
                        kind_, xt_, rb_ = "tuck", xt_ * (1.0 - xe_), rb_ * (1.0 - xe_)
                self.__dict__.setdefault("_grip_kind", {})[(L.lead, L.lside, L.follow, L.fside)] = (t, kind_, ru_, max(xt_, xe_))
                dh_ = Vector((dvec.x, dvec.y, 0.0))
                dh_ = dh_.normalized() if dh_.length > 1e-6 else ld.state["f"].copy()
                sgm_ = 1.0 if L.lside == "Left" else -1.0
                med_ = Vector((ld.state["l"].x, ld.state["l"].y, 0.0)) * (-sgm_)
                yl = (dh_ + Z * (CU_.get("fingers_up", 0.0) + CU_.get("fingers_up_raised", 0.4) * r)).normalized()
                if CU_.get("lead_palm_up"):
                    # (his palm toward the middle and a little up: square to the middle, his upper arm turned in past its
                    # limit in the push's compression)
                    med_ = (med_.normalized() + Z * CU_["lead_palm_up"]) if med_.length > 1e-6 else Z
                nr_ = med_ - yl * med_.dot(yl)
                if CU_.get("degenerate_to_dance") and nr_.length < 0.5:
                    # (round 38: where his palm's facing and his fingers come into line, she beside him in a whip's
                    # hold or a pass, the facing was undefined and flipped: his elbow jumped 19 cm in a frame. There it
                    # goes back toward the dance's own)
                    q_ = DS.smoother((0.5 - nr_.length) / 0.3)
                    nl = (nr_.normalized() if nr_.length > 1e-4 else base_[1]).lerp(base_[1], q_).normalized()
                else:
                    nl = nr_.normalized()
                CM_ = CU_.get("compress")
                if CM_:
                    # (round 38: in the push's compression, his arm folded, his hand turned back toward the dance's own
                    # facing, palm up: sideways there his upper arm turned in past its limit)
                    Sl_ = ld.body.head(f"{L.lside}Arm")
                    al_ = (ld.body.tail(f"{L.lside}Arm") - Sl_).length + (ld.body.tail(f"{L.lside}ForeArm") - ld.body.head(f"{L.lside}ForeArm")).length
                    ex_ = (C - Sl_).length / max(al_, 1e-6)
                    cf_ = DS.smoother((CM_["ext0"] - ex_) / max(CM_["ext0"] - CM_["ext1"], 1e-6)) * CM_.get("to_dance", 1.0) * (1.0 - r)
                    if cf_ > 0.0:
                        yl = yl.lerp(base_[0], cf_).normalized()
                        nl = nl.lerp(base_[1], cf_).normalized()
                NB_ = CU_.get("near_body")
                if NB_:
                    # (round 38: his hand beside his own hips (a low hold, the compression), the palm toward the middle
                    # faced his hips and his curled fingers went into them: there it turns back toward the dance's own)
                    a0_, a1_ = ld.body.head("Hips"), ld.body.head("Neck")
                    ax5_ = a1_ - a0_
                    q5_ = a0_ + ax5_ * max(0.0, min(1.0, (C - a0_).dot(ax5_) / max(ax5_.length_squared, 1e-9)))
                    d5_ = Vector((C.x - q5_.x, C.y - q5_.y, 0.0)).length
                    cf5_ = DS.smoother((NB_["d0"] - d5_) / max(NB_["d0"] - NB_["d1"], 1e-6)) * NB_.get("to_dance", 1.0) * (1.0 - r)
                    if cf5_ > 0.0:
                        yl = yl.lerp(base_[0], cf5_).normalized()
                        nl = nl.lerp(base_[1], cf5_).normalized()
                yf = (-dh_ + Z * CU_.get("her_fingers_down", -0.2)).normalized()
                nf = (-Z + dh_ * CU_.get("her_palm_toward_him", -0.3)).normalized()
                AC_ = CU_.get("across")
                if AC_ and r < 0.5:
                    # (round 40: by his chest in a whip, her fingers across him, not toward him: the part of their direction
                    # that points in to him is taken off, by how near the hands are to him and by the closed hold's weight)
                    a0_, a1_ = ld.body.head("Hips"), ld.body.head("Neck")
                    ax6_ = a1_ - a0_
                    q6_ = a0_ + ax6_ * max(0.0, min(1.0, (C - a0_).dot(ax6_) / max(ax6_.length_squared, 1e-9)))
                    in6_ = Vector((q6_.x - C.x, q6_.y - C.y, 0.0))
                    wc6_ = 1.0
                    if (L.lead, L.follow) in self._whip_pairs:
                        wc6_ = max(DS.smoother(self._pose_w(self._whip_pairs[(L.lead, L.follow)], t + dt_, half=AC_.get("half_s", 0.4)))
                                   for dt_ in (0.0, AC_.get("early_s", 0.5)))
                    else:
                        wc6_ = 0.0
                    f6_ = DS.smoother((AC_["d0"] - in6_.length) / max(AC_["d0"] - AC_["d1"], 1e-6)) * wc6_ * (1.0 - 2.0 * r)
                    if f6_ > 1e-3 and in6_.length > 1e-4:
                        in6_.normalize()
                        h6_ = -dh_
                        c6_ = h6_.dot(in6_)
                        out6_ = Vector((ld.state["l"].x, ld.state["l"].y, 0.0)) * sgm_       # (to the side of his joined hand)
                        out6_ = (out6_ - in6_ * out6_.dot(in6_))
                        out6_ = out6_.normalized() if out6_.length > 1e-4 else Vector((-in6_.y, in6_.x, 0.0))
                        t6_ = (h6_ - in6_ * c6_) + out6_ * max(0.0, c6_) * AC_.get("side", 1.0) - in6_ * AC_.get("away", 0.0)
                        hd6_ = h6_.lerp(t6_.normalized(), f6_)
                        hd6_ = hd6_.normalized() if hd6_.length > 1e-4 else t6_.normalized()
                        yf = (hd6_ + Z * CU_.get("her_fingers_down", -0.2)).normalized()
                        nf = (-Z - hd6_ * CU_.get("her_palm_toward_him", -0.3)).normalized()
                if rp2_ > 0.0:
                    # (raised: her hand pivots on her fingertips in his cup, turning with her own arm, not his hand: it
                    # carries on her arm's line from the shoulder, its palm as near down, and toward him, as that allows)
                    Sf_ = fd.body.head(f"{L.fside}Arm")
                    ya_ = (C - Sf_)
                    ya_ = ya_.normalized() if ya_.length > 1e-6 else Z.copy()
                    cand_ = -Z - dh_ * 0.5
                    na_ = cand_ - ya_ * cand_.dot(ya_)
                    na_ = na_.normalized() if na_.length > 1e-4 else (-dh_)
                    yf = yf.lerp(ya_, rp2_).normalized()
                    nf = nf.lerp(na_, rp2_).normalized()
                if CU_.get("her_turn_dps"):
                    # (round 38: her hand's facing turns no faster than her_turn_dps from the last frame's: the turn into
                    # and out of the pivot took her wrist past 1.3 m/s as a raised hand came down)
                    ho_ = self.__dict__.setdefault("_grip_hface", {})
                    ph_ = ho_.get((L.follow, L.fside))
                    if ph_ is not None and 0.0 < t - ph_[0] <= 0.05:
                        mx_ = math.radians(CU_["her_turn_dps"]) * (t - ph_[0])
                        for i_, (v_, pv2_) in enumerate(((yf, ph_[1]), (nf, ph_[2]))):
                            a2_ = pv2_.angle(v_, 0.0)
                            if a2_ > mx_:
                                nv_ = pv2_.slerp(v_, mx_ / a2_, pv2_)
                                if i_ == 0:
                                    yf = nv_.normalized()
                                else:
                                    nf = nv_.normalized()
                    ho_[(L.follow, L.fside)] = (t, yf.copy(), nf.copy())
                sv_ = dh_ * (CU_["sep_m"][0] * (1.0 - rp2_ * CU_.get("raised_h_cut", 0.0))) + Z * CU_["sep_m"][1]
                # (round 38: raised, her hand over his cup, not out toward her: the spread along the line between them
                # swung round with her as she turned under, and took her hand past 1.3 m/s)
                pd_ = None
                xp_ = max(ru_, xt_)
                if xp_ > 0.0:
                    # (as his arm goes up his hand turns over about his fingers' line: in an underarm pass by turn_deg, the
                    # cup's opening from up to sideways and only very slightly down; in a tuck till his palm is down, the
                    # dance's own. Hers goes round it by the opening's side, from above it to below, her palm toward his
                    # all the way)
                    mp_ = (dh_.cross(Z) if L.lside == "Left" else Z.cross(dh_)).normalized()   # his palm's side, his thumb up
                    tl_ = math.atan(CU_.get("lead_palm_up", 0.0))
                    tn_ = math.radians(UA_["turn_deg"]) if ru_ > 0.0 else tl_ + math.pi / 2.0
                    th_ = tl_ - tn_ * xp_
                    q9_ = DS.smoother(xp_ / 0.2)
                    nl = nl.lerp(mp_ * math.cos(th_) + Z * math.sin(th_), q9_).normalized()
                    yl = yl.lerp(dh_, q9_).normalized()
                    ps_ = math.radians(90.0 - 180.0 * xp_)
                    pd_ = mp_ * math.cos(ps_) + Z * math.sin(ps_)
                    nf = (-pd_ + dh_ * (CU_.get("her_palm_toward_him", -0.3) * (1.0 - xp_))).normalized()
                    yf = (-dh_ + Z * (CU_.get("her_fingers_down", -0.2) * (1.0 - xp_))).normalized()
                    e_al, e_pd = (2.0 * po, TK_.get("end_gap_m", 0.0)) if xt_ > 0.0 else tuple(UA_.get("end_m", (0.08, 0.06)))
                    sv_ = dh_ * (CU_["sep_m"][0] + (e_al - CU_["sep_m"][0]) * xp_) + pd_ * (CU_["sep_m"][1] + (e_pd - CU_["sep_m"][1]) * xp_)
                    if xt_ > 0.0:
                        qe_ = DS.smoother((xt_ - 0.7) / 0.3)
                        nl = nl.lerp(base_[1], qe_).normalized()
                        yl = yl.lerp(base_[0], qe_).normalized()
                        nf = nf.lerp(-nl, qe_).normalized()
                    self.__dict__.setdefault("_grip_updir", {})[(L.lead, L.lside, L.follow, L.fside)] = (t, pd_.copy(), mp_.copy())
                if xe_ > 0.0:
                    tp_ = math.radians(PM_.get("tilt_deg", 10.0))
                    if GRIP.get("tuck_up") and efu_ is not None:
                        # (upright palm to palm, the two hands tipping over together the shortest way: round 42, G)
                        yu_, nu_ = Z * math.cos(tp_) + dh_ * math.sin(tp_), dh_
                        dn9_ = ((GRIP["tuck_up"].get("down_by_couple") or {}).get(f"{L.lead}/{L.follow}") or 0.0)
                        if dn9_:
                            # (stage 3r, human interventions 60 and 61: his hand faces forward, palm toward her and fingers up, through the
                            # turn; it tips down only slightly, and only for a much shorter follower: his fingers leaned toward her and his palm
                            # turned down by this many degrees)
                            ax9d_ = Z.cross(dh_)
                            if ax9d_.length > 1e-6:
                                q9d_ = Quaternion(ax9d_.normalized(), math.radians(dn9_))
                                yu_, nu_ = (q9d_ @ yu_).normalized(), (q9d_ @ nu_).normalized()
                        yl, nl = _slerp_yn(yu_, nu_, yl, nl, 1.0 - xe_)
                        # (her hand by his: the palm opposite his all the way, her fingers turned on his palm from along his to against them
                        # as she turns, the dance's own flat pivot at the end)
                        TP_ = GRIP["tuck_up"]["pivot"]
                        th_ = math.radians(180.0) * DS.smoother((cu_ - TP_[0]) / (TP_[1] - TP_[0])) * TP_[2]
                        nv_ = -nl
                        yv_ = (yl - nv_ * yl.dot(nv_)).normalized()
                        yv_ = (Quaternion(nv_, th_) @ yv_).normalized()
                        yf, nf = _slerp_yn(yf, nf, yv_, nv_, DS.smoother(xe_ / 0.15))
                    else:
                        nl = nl.lerp(dh_, xe_).normalized()
                        yl = yl.lerp(Z * math.cos(tp_) + dh_ * math.sin(tp_), xe_).normalized()
                        yl = (yl - nl * yl.dot(nl)).normalized()
                        nf = nf.lerp(-dh_, xe_).normalized()
                        yf = yf.lerp(Z * math.cos(tp_) - dh_ * math.sin(tp_), xe_).normalized()
                    yf = (yf - nf * yf.dot(nf)).normalized()
                    if os.environ.get("TUDBG") == f"{L.lead}/{L.follow}" and getattr(self, "_mesh_hold", False):
                        print(f"TUDBG b {self.grid.beat_at(t):.2f} xe {xe_:.2f} xt {xt_:.2f} rb {rb_:.2f} r {r:.2f} nl z {math.degrees(math.asin(nl.z)):.0f} yl z {math.degrees(math.asin(yl.z)):.0f} nf z {math.degrees(math.asin(nf.z)):.0f} yf z {math.degrees(math.asin(yf.z)):.0f} base nf z {math.degrees(math.asin(max(-1, min(1, base_[3].z)))):.0f} yf.dh {yf.dot(dh_):.2f} nf.dh {nf.dot(dh_):.2f}", flush=True)
                    if GRIP.get("tuck_up") and efu_ is not None:
                        # (her palm off his along his palm's normal: as it tips over, not along the line between them)
                        sv_ = sv_.lerp(nl * (2.0 * po + PM_.get("gap_m", 0.0)), DS.smoother(xe_ / 0.15))
                    else:
                        sv_ = sv_.lerp(dh_ * (2.0 * po + PM_.get("gap_m", 0.0)), xe_)
                    C = C + Z * (PM_.get("up_m", 0.0) * xe_)
                    if PM_.get("toward_her_m") and efu_ is not None:
                        # (stage 3m: where the upright palms meet, moved toward her along the line between them, so her forearm rises
                        # on her own side of his as the hands go up: S3.2's 1244 to 1256, her forearm up to 3 cm into his)
                        C = C + dh_ * (PM_["toward_her_m"] * xe_)
                    if PM_.get("wrist"):
                        for dx_, sx_ in ((ld, L.lside), (fd, L.fside)):
                            dx_.state[f"wrist_lim_{sx_}"] = {k_: DB.WRIST[k_] + (PM_["wrist"][k_] - DB.WRIST[k_]) * xe_ for k_ in DB.WRIST}
                            dx_.state[f"wrist_own_{sx_}"] = t
                            dx_.body.palm_ext = dict(getattr(dx_.body, "palm_ext", None) or {}, **{sx_: xe_})
                if rb_ > 0.0:
                    yl = yl.lerp(base_[0], rb_).normalized()
                    nl = nl.lerp(base_[1], rb_).normalized()
                    yf = yf.lerp(base_[2], rb_).normalized()
                    nf = nf.lerp(base_[3], rb_).normalized()
                    sv_ = sv_.lerp(dvec * (2.0 * po), rb_)
                # (round 41, A3: a tuck's hands a little farther apart while they turn over each other on the way down, in the
                # listed tucks only: [lead, from beat, to beat, across their palms (m), along their fingers (m), up (m)])
                AP9_ = 0.0
                for ap9_ in (TK_ or {}).get("apart") or []:
                    bq_ = self.grid.beat_at(t)
                    if L.lead == ap9_[0] and ap9_[1] < bq_ < ap9_[2]:
                        AP9_ = DS.smoother(min(1.0, (bq_ - ap9_[1]) / 0.35)) * DS.smoother(min(1.0, (ap9_[2] - bq_) / 0.35))
                        sv_ = sv_ + (pd_ if pd_ is not None else Z) * (ap9_[3] * AP9_) + dh_ * (ap9_[4] * AP9_) + Z * (ap9_[5] * AP9_)
                if os.environ.get("GRIP_DEBUG") == "8" and L.lead == "lead2" and not getattr(self, "_grip_recording", False) and getattr(self, "_grip_raw2", None) is None and 1276 <= int(round(t * self.fps)) <= 1308:
                    print("TKDBG", int(round(t * self.fps)), "r %.2f xt %.2f xp %.2f" % (r, xt_, xp_), "sv", tuple(round(100 * x, 1) for x in sv_), "dh", tuple(round(x, 2) for x in dh_), "pd", tuple(round(x, 2) for x in pd_) if pd_ is not None else None, "ap %.2f" % AP9_, flush=True)
                if CU_.get("sep_rate_mps"):
                    sp_ = self.__dict__.setdefault("_grip_sep", {})
                    k_ = (L.follow, L.fside)
                    pv_ = sp_.get(k_)
                    if pv_ is not None and 0.0 < t - pv_[0] <= 0.05:
                        st_ = sv_ - pv_[1]
                        mx_ = CU_["sep_rate_mps"] * (t - pv_[0])
                        if CU_.get("sep_accel_mps2"):
                            sv_ = _ease_step(pv_[1], pv_[2] if len(pv_) > 2 else Vector(), sv_, mx_, CU_["sep_accel_mps2"] * (t - pv_[0]) ** 2)
                        elif st_.length > mx_:
                            sv_ = pv_[1] + st_ * (mx_ / st_.length)
                    elif (pv_ is None or not (0.0 < t - pv_[0] <= 0.05)) and not (GRIP.get("start_held") and int(round(t * self.fps)) == self._all_frames[0]):
                        sv_ = dvec * (2.0 * po)
                    sp_[k_] = (t, sv_.copy(), sv_ - pv_[1] if pv_ is not None and 0.0 < t - pv_[0] <= 0.05 else Vector())
                # (round 38: his share of the spread, cup.lead_share of it along the line, the rest hers, so his hand
                # isn't pushed into his own body in the compression; raised, none of the height: his hand stays as high
                # as the dance has it, to clear her)
                sh_ = CU_.get("lead_share", 0.5)
                if CU_.get("share_by_room"):
                    # (round 38: the spread goes to the side with room: his share 0 where the joined point is nearer his
                    # body than hers, up to 0.5 where it's nearer hers)
                    def _room(bd_):
                        a0_, a1_ = bd_.head("Hips"), bd_.head("Neck")
                        ax4_ = a1_ - a0_
                        q4_ = a0_ + ax4_ * max(0.0, min(1.0, (C - a0_).dot(ax4_) / max(ax4_.length_squared, 1e-9)))
                        return Vector((C.x - q4_.x, C.y - q4_.y, 0.0)).length
                    sh_ = 0.5 * max(0.0, min(1.0, 0.5 + (_room(ld.body) - _room(fd.body)) / CU_["share_by_room"]))
                if CU_.get("share_to_dance"):
                    sh_ = sh_ + (0.5 - sh_) * rb_   # (raised, the dance's own half each: round 39)
                WO_ = CU_.get("whip_off")
                if WO_ and L.lside == "Left" and (L.lead, L.follow) in self._whip_pairs:
                    # (round 40: in a whip's closed hold the joined hands a little lower and further out in front of him, by
                    # the hold's own weight over half a second or more: her hand is above his in the grip, and at his
                    # chest's height it went into it)
                    wp8_ = self._whip_pairs[(L.lead, L.follow)]
                    cq_ = self._pose_w(wp8_, t + WO_.get("early_s", 0.0), half=WO_.get("half_s", 0.8))
                    if WO_.get("late_s"):
                        # (over well before the hold is: out from him is into her once she has come round)
                        cq_ = min(cq_, self._pose_w(wp8_, t + WO_["late_s"], half=WO_.get("half_s", 0.8)))
                    cq_ = DS.smoother(cq_) * (1.0 - r)
                    f7_ = Vector((ld.state["f"].x, ld.state["f"].y, 0.0))
                    f7_ = f7_.normalized() if f7_.length > 1e-6 else Vector()
                    C = C - Z * (WO_.get("down_m", 0.0) * cq_) + f7_ * (WO_.get("fwd_m", 0.0) * cq_)
                    if WO_.get("out_m") or WO_.get("low_m"):
                        # (round 41c: out to the side of the joined hands, his left and her right, and lower, for the whole of the
                        # closed hold: the cup's spread brought her wrist up and back at her shoulder, her arm folded flat)
                        cs_ = DS.smoother(self._pose_w(wp8_, t + WO_.get("side_early_s", 0.0), half=WO_.get("side_half_s", 0.6))) * (1.0 - r)
                        o7_ = Vector((ld.state["l"].x - fd.state["l"].x, ld.state["l"].y - fd.state["l"].y, 0.0))
                        o7_ = o7_.normalized() if o7_.length > 0.2 else Vector((ld.state["l"].x, ld.state["l"].y, 0.0)).normalized()
                        # (lower by a slower, earlier ramp of its own: her hand, at 1.15 m/s, lagged the joined point by 6 cm as
                        # both came on together)
                        cl_ = cs_ if not WO_.get("low_half_s") else DS.smoother(self._pose_w(wp8_, t + WO_.get("low_early_s", 0.0), half=WO_["low_half_s"])) * (1.0 - r)
                        C = C + o7_ * (WO_.get("out_m", 0.0) * cs_) - Z * (WO_.get("low_m", 0.0) * cl_)
                    if WO_.get("draw_m"):
                        # (round 41: and a little to his left as it comes on, by draw_m, so the draw still leads her curve: out
                        # in front of him as he turns is to his right across the slot)
                        cd_ = DS.smoother(self._pose_w(wp8_, t + WO_.get("draw_early_s", 0.35), half=0.35)) * (1.0 - cq_) * (1.0 - r)
                        C = C + Vector((ld.state["l"].x, ld.state["l"].y, 0.0)) * (WO_["draw_m"] * cd_)
                    h7_ = Vector((fd.state["pel"].x - C.x, fd.state["pel"].y - C.y, 0.0))
                    if WO_.get("toward_m") and h7_.length > 0.1:
                        C = C + h7_.normalized() * (WO_["toward_m"] * cq_)   # (and toward her: her arm is drawn back as she comes by)
                svz_ = Vector((0.0, 0.0, sv_.z))
                svh_ = sv_ - svz_
                if ru_ > 0.0 and UA_.get("up_m"):
                    C = C + Z * (UA_["up_m"] * ru_)   # (her hand is under his: his up by a part of that)
                if ru_ > 0.0 and UA_.get("arm_up") and getattr(self, "_grip_plan", None) is not None:
                    # (round 41, question 168: and up where her forearm would be on her own head, planned ahead)
                    C = C + Z * self._grip_plan.get(("armup", L.lead, L.lside), {}).get(int(round(t * self.fps)), 0.0)
                if ru_ > 0.0 and UA_.get("out_m"):
                    # (round 40: and out from him: her hand under his, her wrist came 10 cm nearer him than the dance's and
                    # her elbow went through him as she turned)
                    a0_, a1_ = ld.body.head("Hips"), ld.body.head("Neck")
                    o8_ = Vector((C.x - a1_.x, C.y - a1_.y, 0.0))
                    o8_ = o8_.normalized() if o8_.length > 0.05 else Vector((dh_.x, dh_.y, 0.0))
                    ao8_ = 0.0
                    if UA_.get("arm_out") and getattr(self, "_grip_plan", None) is not None:
                        # (and further where her arm would be in him, planned ahead)
                        ao8_ = self._grip_plan.get(("armout", L.lead, L.lside), {}).get(int(round(t * self.fps)), 0.0)
                    C = C + o8_ * ((UA_["out_m"] + ao8_) * ru_)
                if xe_ > 0.0:
                    sh_ = sh_ + (0.5 - sh_) * xe_
                if xp_ > 0.0:
                    sh_ = sh_ + (0.5 - sh_) * xt_   # (a tuck's, half each as the dance has it)
                Pl = C - svh_ * sh_ - svz_ * sh_ * (1.0 - max(rp2_, xp_)) + Z * (CU_.get("raised_up_m", 0.0) * (DS.smoother((r - CU_["raised_up_r0"]) / 0.3) if CU_.get("raised_up_r0") is not None else rp2_))
                if CU_.get("lead_body_clear_m"):
                    # (round 38: his cupped hand at least lead_body_clear_m from his own hips-to-neck line, across the
                    # floor: his curled fingers went into his own hips)
                    a0_, a1_ = ld.body.head("Hips"), ld.body.head("Neck")
                    ax3_ = a1_ - a0_
                    q3_ = a0_ + ax3_ * max(0.0, min(1.0, (Pl - a0_).dot(ax3_) / max(ax3_.length_squared, 1e-9)))
                    dd3_ = Vector((Pl.x - q3_.x, Pl.y - q3_.y, 0.0))
                    cl3_ = CU_["lead_body_clear_m"]
                    pm3_ = max(0.0, (cl3_ - dd3_.length) * (1.0 - r)) if dd3_.length > 1e-4 else 0.0
                    if getattr(self, "_grip_recording", False):
                        self._grip_raw.setdefault(("clear", L.lead, L.lside), {})[int(round(t * self.fps))] = pm3_
                    elif getattr(self, "_grip_plan", None) is not None:
                        pm3_ = max(pm3_, self._grip_plan.get(("clear", L.lead, L.lside), {}).get(int(round(t * self.fps)), 0.0))
                    pu3_ = dd3_.normalized() * pm3_ if dd3_.length > 1e-4 else Vector()
                    if CU_.get("body_clear_rate_mps"):
                        # (the push no faster than body_clear_rate_mps: in the whip's hold it switched on and off with
                        # the hand's place and took her held hand past 1.3 m/s)
                        bc_ = self.__dict__.setdefault("_grip_bclear", {})
                        pb_ = bc_.get((L.lead, L.lside))
                        if pb_ is not None and 0.0 < t - pb_[0] <= 0.05:
                            m8_ = CU_["body_clear_rate_mps"] * (t - pb_[0])
                            d8_ = pu3_ - pb_[1]
                            if d8_.length > m8_:
                                pu3_ = pb_[1] + d8_ * (m8_ / d8_.length)
                        elif (pb_ is None or not (0.0 < t - pb_[0] <= 0.05)) and not (GRIP.get("start_held") and int(round(t * self.fps)) == self._all_frames[0]):
                            pu3_ = Vector()
                        bc_[(L.lead, L.lside)] = (t, pu3_.copy())
                    Pl = Pl + pu3_
                if CU_.get("front_clear") and getattr(self, "_grip_plan", None) is not None:
                    # (round 39: both hands off his chest, straight out from his spine, as far as her hand as seated would be into it)
                    fr9_ = self._grip_plan.get(("front", L.lead, L.lside), {}).get(int(round(t * self.fps)), 0.0)
                    if fr9_ > 1e-5:
                        a9_, b9_ = ld.body.head("Hips"), ld.body.head("Neck")
                        q9_ = a9_ + (b9_ - a9_) * max(0.0, min(1.0, (Pl - a9_).dot(b9_ - a9_) / max((b9_ - a9_).length_squared, 1e-9)))
                        v9_ = Vector((Pl.x - q9_.x, Pl.y - q9_.y, 0.0))
                        if v9_.length > 1e-4:
                            Pl = Pl + v9_.normalized() * (fr9_ * (1.0 - r))
                Pf = Pl + sv_
                self.__dict__.setdefault("_grip_toff", {})[(L.follow, L.fside)] = (t, Pf - (C + dvec * po))
            elif GRIP is not None and GRIP.get("sep_m"):
                # (round 36: the grip's palms apart about the joined point, her hand beyond his fingers and above his palm,
                # along his fingers and his palm's normal, so her fingers can rest in his cup instead of palm on palm)
                yl_ = (yl - nl * yl.dot(nl)).normalized()
                nls_ = nl
                if GRIP.get("sep_r_window_s") and GRIP.get("raised", {}).get("on"):
                    # (the spread's turn as a hand is raised taken over a longer window than the hand's own: the spread
                    # turning with the raise in a third of a second swung her hand round his at 1.5 m/s)
                    ws_ = GRIP["sep_r_window_s"]
                    rs_ = float(np.mean([np.clip(L.r(t + dt_)[0], 0.0, 1.0) for dt_ in np.linspace(-ws_, ws_, 9)]))
                    nls_ = (Z + 0.35 * dvec).lerp(dvec + Z * 0.15, rs_).normalized()
                    yls_ = (dvec + Z * (-0.25 + 1.25 * rs_)).normalized()
                    yl_ = (yls_ - nls_ * yls_.dot(nls_)).normalized()
                sv_ = yl_ * GRIP["sep_m"][0] + nls_ * GRIP["sep_m"][1]
                if GRIP.get("sep_rate_mps"):
                    # (round 37: the palms' spread for the grip follows its target no faster than sep_rate_mps, and starts
                    # from palm on palm when a hand is taken: where the hand's facing turns fast, as a hand is taken or
                    # raised, the spread swung her hand to 2.1 m/s)
                    sp_ = self.__dict__.setdefault("_grip_sep", {})
                    k_ = (L.follow, L.fside)
                    pv_ = sp_.get(k_)
                    if pv_ is not None and 0.0 < t - pv_[0] <= 0.05:
                        st_ = sv_ - pv_[1]
                        mx_ = GRIP["sep_rate_mps"] * (t - pv_[0])
                        if st_.length > mx_:
                            sv_ = pv_[1] + st_ * (mx_ / st_.length)
                    elif pv_ is None or not (0.0 < t - pv_[0] <= 0.05):
                        sv_ = dvec * (2.0 * po)
                    sp_[k_] = (t, sv_.copy())
                Pl, Pf = C - sv_ * 0.5, C + sv_ * 0.5
                if GRIP.get("her_along_his"):
                    # her fingers back along his line, level with it (her palm facing his), so they lie over his and hook
                    yf = -yl_
            sgl = 1.0 if L.lside == "Left" else -1.0
            sgf = 1.0 if L.fside == "Left" else -1.0
            # elbows down, a little out and in front of the body (an open frame); up and out under a raised hand
            # (under a hand all the way up his elbow out and down from the shoulder, not level with it: level, the forearm went
            # across to the hand over her head, his shoulder turned in past 90 degrees. Back up as the hand comes down from where
            # it was (from its highest in the last 1.5 s): lower then, his arm went 4 to 6 cm into her raised upper arm; round 17)
            rp_ = max(float(np.clip(L.r(t - dt_)[0], 0.0, 1.0)) for dt_ in (0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5))
            up_ = LEAD_RAISED_POLE_UP + (0.3 - LEAD_RAISED_POLE_UP) * DS.smoother((rp_ - r) / 0.15)
            poll = Sl + ld.state["l"] * sgl * (0.22 + 0.2 * r) - Z * (0.35 - up_ * r) + dvec * (0.12 - 0.06 * r)
            if ar > 0:
                # the arch: his elbow up and out over her path
                # (taken only as the hand goes up over his shoulder: from the arch's start, with the hand still at his
                # head's height in front, the elbow stood over the hand and his shoulder turned in past 150; round 17)
                poll = poll.lerp(Sl + Z * 0.45 + (C - Sl).normalized() * 0.25, ar * DS.smoother((C.z - Sl.z - 0.20) / 0.25))
            if cw > 0:
                # in the whip's closed position the joined hands are low in front of his chest, on the line from his
                # shoulder through the elbow's pole (down and toward her): the elbow's side was undefined and it went
                # 40 cm across in a frame (round 9). His elbow down by his side, a little out and back (round 11:
                # out to his side at shoulder height, the frame's elbow, was a ballroom frame)
                poll = poll.lerp(Sl + ld.state["l"] * sgl * 0.14 - ld.state["f"] * 0.06 - Z * 0.40, cw)
            polf = Sf + fd.state["l"] * sgf * (0.22 + 0.1 * r) - Z * (0.35 - 0.45 * r) - dvec * (0.12 - 0.12 * r)
            if ar > 0:
                # under the arch her raised elbow points ahead of her and up, not out to her side: that side is his,
                # and her elbow came within 8 cm of the equal-height lead's face as she passed his right shoulder
                # (round 8)
                polf = polf.lerp(Sf + fd.state["f"] * UAP_ELBOW_AHEAD + Z * 0.35, ar)
            if cwh > 0:
                # in the whip, her elbow back and a little out to her right, away from him (out at 30 cm, it stood out
                # from her like a wing on 3a to 4; round 12): the pole's usual lean toward him put
                # her right arm 10 to 13 cm into his body as she let go on 5. Not down: her hand is almost under her
                # shoulder, and a pole on that line leaves the elbow's side undefined, so it flipped 20 to 40 cm from
                # frame to frame (round 12)
                polf = polf.lerp(Sf + fd.state["l"] * sgf * WHIP_ELBOW_OUT + dvec * WHIP_ELBOW_BACK - Z * WHIP_ELBOW_DOWN,
                                 cwh)

            if xe_ > 0.0 and dh_ is not None and GRIP.get("tuck_up", {}).get("her_pole") and (efu_ is not None or not GRIP["tuck_up"].get("pole_own_only")):
                # (stage 3f: only in an upright tuck's own palms (efu_): a free spin's palms (lead0/follow1's at 60) took this pole too and
                # moved follow1's right elbow 21 cm, decisions 150's neighbour)
                # (her elbow under the hand and toward him, so her forearm rises and her fingers go up: round 42, G)
                HP_ = GRIP["tuck_up"]["her_pole"]
                polf = polf.lerp(Sf + dh_ * HP_[0] - Z * HP_[1], xe_ * HP_[2])
            if GRIP is not None and GRIP.get("cup"):
                gk_ = getattr(self, "_grip_kind", {}).get((L.lead, L.lside, L.follow, L.fside))
                gk_ = gk_ if gk_ is not None and abs(gk_[0] - t) < 1e-6 else None
                if gk_ is not None and (gk_[2] > 0.0 or gk_[3] > 0.0):
                    # (round 39: a raised hand of hers goes where her own arm leaves it, along her forearm (from the shoulder,
                    # the hands and the elbow's pole): in an underarm pass palm up, her fingers to hook up into the cup from
                    # below; in a tuck flat on his palm, her fingers along her forearm)
                    Bf_ = fd.body
                    Lu_ = (Bf_.tail(f"{L.fside}Arm") - Bf_.head(f"{L.fside}Arm")).length
                    Lf_ = (Bf_.tail(f"{L.fside}ForeArm") - Bf_.head(f"{L.fside}ForeArm")).length
                    Sx_ = Bf_.head(f"{L.fside}Arm")

                    def _fore(P_):
                        dv_ = P_ - Sx_
                        ds_ = min(max(dv_.length, 1e-4), (Lu_ + Lf_) * 0.999)
                        u_ = dv_.normalized()
                        aa_ = (Lu_ * Lu_ - Lf_ * Lf_ + ds_ * ds_) / (2.0 * ds_)
                        hh_ = math.sqrt(max(Lu_ * Lu_ - aa_ * aa_, 0.0))
                        pp_ = polf - Sx_
                        pp_ = pp_ - u_ * pp_.dot(u_)
                        return (u_ * (ds_ - aa_) - (pp_.normalized() * hh_ if pp_.length > 1e-4 else Vector())).normalized()
                    if gk_[2] > 0.0:
                        ru9_ = gk_[2]
                        UA9_ = GRIP["cup"]["uap"]
                        for _i in range(2):
                            ff_ = _fore(Pf)
                            nu_ = Z - ff_ * ff_.z
                            nu_ = nu_.normalized() if nu_.length > 0.15 else (dvec - ff_ * dvec.dot(ff_)).normalized()
                            q_ = DS.smoother((ru9_ - 0.3) / 0.7)
                            yq_ = yf.lerp(ff_, q_).normalized()
                            nq_ = nf.lerp(nu_, q_)
                            nq_ = (nq_ - yq_ * nq_.dot(yq_)).normalized()
                            # (her palm's point from where her hooked fingertips go, inside his curled fingers)
                            Pu_ = Pl + dvec * UA9_["tip_along_m"] + nl * UA9_["tip_out_m"] - yq_ * UA9_["hook_reach_m"][0] - nq_ * UA9_["hook_reach_m"][1]
                            Pf = Pf.lerp(Pu_, q_) if _i == 0 else Pf
                        yf, nf = yq_, nq_
                    else:
                        ff_ = _fore(Pf)
                        yt_ = ff_ - nl * ff_.dot(nl)
                        if yt_.length > 0.2:
                            q_ = DS.smoother((gk_[3] - 0.5) / 0.4) * DS.smoother((yt_.length - 0.2) / 0.3)
                            q_ *= 1.0 - xe_ * (1.0 if GRIP.get("tuck_up") else 0.0)       # (upright: her fingers up, not along her forearm: round 42, G)
                            yf = yf.lerp(yt_.normalized(), q_).normalized()
            tg.setdefault((L.lead, L.lside), []).append((w, Pl, yl, nl, poll))
            tg.setdefault((L.follow, L.fside), []).append((w, Pf, yf, nf, polf))
            conn.append((L, w))
        # heads (before the arms, round 9: a raised forearm kept clear of her head was then put through it as she
        # turned her head to look along her path)
        for name, d in D.items():
            tr = d.track
            pn = partner.get(name)
            lk = self.plan.look_at(tr, t)
            if pn:
                tgt = D[pn].body.mid("Head")
            elif lk and lk[0] == "partner" and lk[1] in D:
                tgt = D[lk[1]].body.mid("Head")
            elif lk and lk[0] == "point":
                tgt = v3(lk[1], 1.4)
            else:
                tgt = d.state["pel"] + d.state["f"] * 3.0 + Vector((0, 0, 0.45))
            aw = arch_w.get(name, 0.0)
            if aw > 0:
                # passing under the arm, both look along their own paths, not at each other: she where she is
                # walking, he to his left of where he faces and a little up, his face out of her way as she passes
                # his right shoulder under his arm (round 8)
                fwd = d.state["f"]
                if d.role == "lead":
                    fwd = (d.state["f"] * 0.71 + d.state["l"] * 0.71).normalized()
                if d.role == "follow":
                    v_ = P.tracks[name].Vs(t)
                    vv_ = Vector((float(v_[0]), float(v_[1]), 0.0))
                    if vv_.length > 0.2:
                        fwd = vv_.normalized()
                eye = d.body.mid("Head")
                up_ = 0.6 if d.role == "lead" else 0.0
                tgt = tgt.lerp(Vector((eye.x + fwd.x * 3.0, eye.y + fwd.y * 3.0, eye.z + up_)), aw)
            cw_ = max([v for (a_, b_), v in closed_look.items() if name in (a_, b_)] or [0.0])
            if cw_ > 0:
                # closed position: each looks past the partner's right shoulder, well to the left (cheek by cheek,
                # the faces apart: round 6, noses 25 cm apart)
                f_ = d.state["f"]
                l_ = d.state["l"]
                eye = d.body.mid("Head")
                dl_ = (f_ * 0.45 + l_ * 0.89).normalized() * 3.0
                tgt = tgt.lerp(Vector((eye.x + dl_.x, eye.y + dl_.y, eye.z)), cw_)
            d.look(tgt, tr.style["head_tilt"])
        ratios = {}
        arm_in = {}      # each arm's solved target (P, y, n, pole)
        for name, d in D.items():
            # partnered by the hands, or still dancing with someone (a free spin, a hand between patterns): the
            # free arms stay in, not hanging (a jump of 25 cm when the last hand let go)
            # partnered by the hands (eased as a hand is taken or let go), or still dancing with someone
            pw = max(link_w.get(name, 0.0), self._dancing_with(name, t))
            for s in ("Left", "Right"):
                fP, fy, fn, fpole = d.free_target(s, t, pw > 0.5)
                if 0.0 < pw < 1.0:
                    # coming to or leaving a partner: the free arm eases between hanging and held in
                    gP, gy, gn, gpole = d.free_target(s, t, pw <= 0.5)
                    e_ = pw if pw <= 0.5 else 1.0 - pw
                    fP, fy, fn, fpole = fP.lerp(gP, e_), fy.lerp(gy, e_).normalized(), fn.lerp(gn, e_).normalized(), \
                        fpole.lerp(gpole, e_)
                if self._fs:
                    fP, fy, fn, fpole = self._free_spin_arm(d, name, s, t, (fP, fy, fn, fpole))
                lst = [x for x in tg.get((name, s), []) if x[0] > 1e-6]
                w = min(1.0, sum(x[0] for x in lst))
                if lst:
                    ws = sum(x[0] for x in lst)
                    cP = sum((x[1] * x[0] for x in lst), Vector()) / ws
                    cy = sum((x[2] * x[0] for x in lst), Vector()).normalized()
                    cn = sum((x[3] * x[0] for x in lst), Vector()).normalized()
                    cpole = sum((x[4] * x[0] for x in lst), Vector()) / ws
                    Pt = fP.lerp(cP, w)
                    # turned, not lerped: two nearly opposite directions lerped pass through nothing, and the hand
                    # flipped there (a 20 cm wrist jump as the whip's closed position let go)
                    y = self._turn_dir(fy, cy, w, d.state["f"])
                    n = self._turn_dir(fn, cn, w, d.state["l"])
                    pole = fpole.lerp(cpole, w)
                else:
                    Pt, y, n, pole = fP, fy, fn, fpole
                kc = 1.0 - DS.smoother((w - 0.25) / 0.5)
                if partner.get(name) in D:
                    pn_, pw_ = partner.get(name), max(self._with_w.get(name, 0.0), self._partner_of(name, t)[1])
                else:
                    pn_, pw_ = self._partner_of(name, t)
                kc *= pw_
                if pn_ in D:
                    pb = D[pn_].body
                    a0, a1 = pb.head("Hips"), pb.head("Neck")
                    ax = a1 - a0

                    def around(X):
                        u_ = max(0.0, min(1.0, (X - a0).dot(ax) / max(ax.length_squared, 1e-9)))
                        q_ = a0 + ax * u_
                        return q_, Vector((X.x - q_.x, X.y - q_.y, 0.0))
                    if lst and 0.0 < w < 1.0:
                        # between a hand on her (or in her hand) and the free hand, it goes round her torso, not
                        # through it: angle and distance about her axis blended
                        qf, df = around(fP)
                        qc, dc = around(cP)
                        if df.length > 0.03 and dc.length > 0.03:
                            ang = math.atan2(df.x * dc.y - df.y * dc.x, df.dot(dc))
                            rr_ = df.length + (dc.length - df.length) * w
                            ca, sa = math.cos(ang * w), math.sin(ang * w)
                            dn_ = df.normalized()
                            dirn_ = Vector((ca * dn_.x - sa * dn_.y, sa * dn_.x + ca * dn_.y, 0.0))
                            qq = qf.lerp(qc, w)
                            Pt = Vector((qq.x + dirn_.x * rr_, qq.y + dirn_.y * rr_, fP.z + (cP.z - fP.z) * w))
                if kc > 0 and pn_ in D:
                    # a free hand keeps clear of the partner's torso (styling through a turn, the free arm in a pass),
                    # eased in as the hand lets go and out as the dance with that partner ends (it switched on at
                    # half weight and off with the last hand: 20 cm snaps as the whip's closed position let go)
                    q, dh = around(Pt)
                    clr = Bc["free_clear"]
                    if d.role == "lead":
                        # (his free hand's fingers too: at his side, clear of her as she passes his right side in
                        # the underarm pass; round 10, decisions 20: they were 2.5 cm into her hip)
                        clr += LEAD_FREE_CLEAR_EXTRA_M
                    elif TUCK_FREE_CLEAR_EXTRA_M > 0:
                        # (her free hand in the tuck turn, with him stepped in: her palm went 1.9 cm into his hips at 4.3;
                        # eased in over 3.2 to 3.8 and out over 5.2 to 5.8; round 20)
                        bt_ = P.grid.beat_at(t)
                        tk_ = max([DS.smoother((bt_ - b0_ - 2.2) / 0.6) * (1.0 - DS.smoother((bt_ - b0_ - 4.2) / 0.6))
                                   for b0_, nm_, _n in P.tracks[name].patterns if nm_ == "TUCK" and b0_ <= bt_ <= b0_ + 6]
                                  or [0.0])
                        clr += TUCK_FREE_CLEAR_EXTRA_M * tk_
                    if dh.length < clr:
                        dirn = dh.normalized() if dh.length > 1e-4 else d.state["l"] * (1 if s == "Left" else -1)
                        Pt = Pt + dirn * ((clr - dh.length) * kc)
                # a hand doesn't teleport: each wrist's target follows through a light low-pass between consecutive
                # frames (time constant HAND_TAU_S; a hand moving at 1 m/s trails its target by 5 cm), so a step
                # left anywhere in the targets (a reach projection changing sides, a fade crossing) is spread over a
                # few frames instead of one (round 6: frame jumps over 3 cm counted in checks.json hand_speed)
                pv = self._pt_prev.get((name, s))
                BHf9_ = (GRIP.get("cup") or {}).get("back_hand") if GRIP is not None else None
                if BHf9_ and BHf9_.get("under") and s == "Right" and d.role == "lead" and pv is not None and 0.0 < t - pv[0] <= 0.05 and \
                        (name, pn_) in self._whip_pairs:
                    # (round 41e: his hand follows her back as it turns: where it was a frame ago carried by her chest, by the hold's
                    # weight; low-passed and capped in the world it trailed her turning back by 2 to 4 cm)
                    wh9_ = min(1.0, self._pose_w(self._whip_pairs[(name, pn_)], t, half=0.45) / 0.9)
                    mh9_ = self.__dict__.setdefault("_chest_hist", {}).get(pn_)
                    M9_ = D[pn_].body.M(DB.bn("Spine2")).copy()
                    if mh9_ is not None and abs(mh9_[0] - pv[0]) < 1e-6 and wh9_ > 0.0:
                        pv = (pv[0], pv[1].lerp(M9_ @ (mh9_[1].inverted() @ pv[1]), wh9_))
                    if mh9_ is None or abs(mh9_[0] - t) > 1e-6:
                        self._chest_hist[pn_] = (t, M9_)
                if pv is not None and 0.0 < t - pv[0] <= 0.05:
                    Pt = pv[1].lerp(Pt, 1.0 - math.exp(-(t - pv[0]) / HAND_TAU_S))
                if FREE_HAND_VMAX is not None and w <= 1e-3 and d.role == "follow" and \
                        self.grid.beat_at(t) >= FREE_HAND_VMAX[0]:
                    # (a follow's free hand no faster than FREE_HAND_VMAX against her chest: round 28)
                    if not hasattr(self, "_free_rel"):
                        self._free_rel = {}
                    hp_ = d.body.head("Hips")
                    Rc_ = d.body.M(DB.bn("Spine2")).to_3x3().normalized()
                    q_ = Rc_.inverted() @ (Pt - hp_)
                    pr_ = self._free_rel.get((name, s))
                    if pr_ is not None and 0.0 < t - pr_[0] <= 0.05:
                        st_ = q_ - pr_[1]
                        mx_ = FREE_HAND_VMAX[1] * (t - pr_[0])
                        if st_.length > mx_:
                            q_ = pr_[1] + st_ * (mx_ / st_.length)
                            Pt = hp_ + Rc_ @ q_
                    self._free_rel[(name, s)] = (t, q_.copy())
                BHp_ = (GRIP.get("cup") or {}).get("back_hand") if GRIP is not None else None
                if BHp_ and BHp_.get("path_m") and s == "Right" and d.role == "lead" and getattr(self, "_mesh_hold", False) and w > 1e-3 and \
                        (name, pn_) in self._whip_pairs and pn_ in D:
                    # (round 41f: the planned way round her side kept outside her clothes by path_m, down to the hold's own place in
                    # the last 5 cm: the path moved out, not the hand pushed)
                    a0g_, a1g_ = D[pn_].body.head("Hips"), D[pn_].body.head("Neck")
                    ug_ = max(0.0, min(1.0, (Pt.z - a0g_.z) / max(a1g_.z - a0g_.z, 1e-6)))
                    qg_ = a0g_ + (a1g_ - a0g_) * ug_
                    rg_ = Vector((Pt.x - qg_.x, Pt.y - qg_.y, 0.0))
                    if rg_.length > 1e-4:
                        dg_ = rg_.normalized()
                        Rg_ = self._outline(D[pn_], t, Pt.z, dg_)
                        hpG_ = ld_hold = d.state.get("hold_P")
                        dst_ = (Pt - hpG_[1]).length if hpG_ is not None and hpG_[0] == t else 0.2
                        if Rg_ is not None:
                            cl_ = BHp_["path_m"] * DS.smoother(dst_ / 0.05) - 0.01 * (1.0 - DS.smoother(dst_ / 0.05))
                            if rg_.length < Rg_ + cl_:
                                Pt = Vector((qg_.x, qg_.y, Pt.z)) + dg_ * (rg_.length + (Rg_ + cl_ - rg_.length) * DS.smoother(w / 0.1))
                if BHp_ and BHp_.get("his_hand_vmax") and s == "Right" and d.role == "lead" and pv is not None and 0.0 < t - pv[0] <= 0.05 and \
                        (name, pn_) in self._whip_pairs and self._pose_w(self._whip_pairs[(name, pn_)], t, half=0.6) > 0.01:
                    # (round 41d: his hand on its way to and from her back no faster than this)
                    stp9_ = Pt - pv[1]
                    mx9_ = BHp_["his_hand_vmax"] * (t - pv[0])
                    ca9_ = self.__dict__.setdefault("_capped9", {})
                    if BHp_.get("arrive") and ca9_.get(name):
                        # (a hand that has been held back comes in on the last centimetres by a share of what's left, not at full speed
                        # into a dead stop; round 41h)
                        if stp9_.length * BHp_["arrive"] < mx9_:
                            mx9_ = stp9_.length * BHp_["arrive"]
                            if stp9_.length < 0.004:
                                ca9_[name] = False
                                mx9_ = stp9_.length + 1e-9
                    if stp9_.length > mx9_:
                        ca9_[name] = True
                        Pt = pv[1] + stp9_ * (mx9_ / stp9_.length)
                self._pt_prev[(name, s)] = (t, Pt.copy())
                if s == "Right" and d.role == "lead" and w > 1e-3 and (name, pn_) in self._whip_pairs:
                    # his hand on or leaving her back stays outside it, 3 cm at the palm's middle (round 12: letting
                    # go, between her back and his side, it cut 3 to 4 cm into her). Only near her surface, fading
                    # out by 10 cm from it (a point off the cut edge of one of the body's bands also reads as level
                    # with it), by the weight of his hand on the hold, so it doesn't switch on as the hold's weight
                    # starts (a 4 cm jump on 2); a little more room while it is still turning onto her back
                    srf = self._surface(pn_, Pt, ("Hips", "Spine", "Spine1", "Spine2"))
                    if srf is not None:
                        sd_, nr_ = (Pt - srf[0]).dot(srf[1]), (Pt - srf[0]).length
                        cw_ = next((c_[1] for c_ in closed_links if c_[0].lead == name), 0.0)
                        BH2_ = (GRIP.get("cup") or {}).get("back_hand") if GRIP is not None else None
                        room = 0.03 + 0.025 * (1.0 - cw_)
                        if BH2_:
                            room = BH2_["off_m"] + (0.055 - BH2_["off_m"]) * (1.0 - cw_)
                        c_ = srf[1] * ((room - sd_) * (1.0 - DS.smoother((nr_ - 0.06) / 0.04)) *
                                       DS.smoother(w / 0.5)) if sd_ < room else Vector()
                        if BH2_ and BH2_.get("guard_off") and getattr(self, "_mesh_hold", False):
                            # (round 41g: the mesh's own guards (path_m, the palm's surface) instead: the rest shape's was 4 cm
                            # outside her clothes on one figure and held the palm off them)
                            c_ = Vector()
                        Pt = Pt + self._steady((name, "guard"), t, D[pn_], c_)
                        self._pt_prev[(name, s)] = (t, Pt.copy())
                d.state["avoid_pt"] = D[pn_].body.mid("Head") if pn_ in D else None
                d.state["avoid_body"] = D[pn_].body if pn_ in D else None
                d.state["avoid_nose"] = (D[pn_].body.M("Head") @ D[pn_].dims["face"]["Nose"]) if pn_ in D else None
                arm_in[(name, s)] = (Pt, y, n, pole)
                ratios[(name, s)] = (d.arm(s, Pt, y, n, pole, t), w)
        self._tuck_arms_apart(links, t, arm_in, ratios)
        BHc_ = (GRIP.get("cup") or {}).get("back_hand") if GRIP is not None else None
        if BHc_ and BHc_.get("under") and BHc_["under"].get("lead_s") is not None:
            # (her arm's own weight comes before the hold's: the pairs whose hold has none yet)
            have_ = {id(c_[0]) for c_ in closed_links}
            for L in links:
                if L.kind == "closed" and id(L) not in have_ and BHc_["under"].get("counts"):
                    if max(self._under_w(L, t, BHc_["under"]["counts"])) > 0.0 and L.lead in D and L.follow in D:
                        self._hold_rest(L, 0.0, 0.0, t, arm_in, ratios, BHc_)
                elif L.kind == "closed" and id(L) not in have_:
                    wl_ = DS.smoother(min(1.0, self._pose_w(L.w, t + BHc_["under"]["lead_s"], half=BHc_["under"]["half_s"]) / BHc_["under"]["full"]))
                    if wl_ > 1e-4 and L.lead in D and L.follow in D:
                        self._hold_rest(L, 0.0, 0.0, t, arm_in, ratios, BHc_)
        for L, w, wf_ in closed_links:
            BHt_ = (GRIP.get("cup") or {}).get("back_hand") if GRIP is not None else None
            if BHt_ and BHt_.get("under"):
                self._hold_rest(L, w, wf_, t, arm_in, ratios, BHt_)
            else:
                self._closed_touch(L, w, wf_, t, arm_in, ratios)
        self.closed_hands = closed_hands
        return conn, ratios, partner

    def _her_curve(self, ins):
        """Where her simulated centre of mass's heading first turns 5 degrees clockwise of her walk in (its chord from 1.4 to
        1.9), counts of the whip, as `dance_audit.whip_entry` measures it (2.32 if never)."""
        P = self.plan
        b0 = ins["b0"]
        ts = np.arange(P.T(b0 + 0.4), P.T(b0 + 2.5), 1.0 / 120.0)
        X, V = P.tracks[ins["follow"]].X.many(ts), P.tracks[ins["follow"]].Vs.many(ts)
        cnt = np.array([P.grid.beat_at(x) for x in ts]) - b0 + 1
        at = lambda cc: int(np.argmin(np.abs(cnt - cc)))
        ch = X[at(1.9)] - X[at(1.4)]
        h0 = math.degrees(math.atan2(ch[1], ch[0]))
        hF = np.degrees(np.arctan2(V[:, 1], V[:, 0]))
        tn = np.where(np.linalg.norm(V, axis=1) > 0.25, -((hF - h0 + 180.0) % 360.0 - 180.0), 0.0)
        i = np.nonzero((tn >= 5.0) & (cnt >= 1.9))[0]
        return float(cnt[i[0]]) if len(i) else 2.32

    def _jdraw_curves(self):
        """The whip's "J" (round 20): per hand link (his left, her right), a 0..1 curve of his left hand's draw to his left on
        2, keyed on every whip on his timing (WHIP_J_DRAW, minimum jerk in and out). Posing only: the plan's simulation
        carries her curve into the turn."""
        P = self.plan
        ks, win = {}, {}
        for c in P.couples:
            for ins in c.instances:
                if ins["name"] != "WHIP":
                    continue
                # (the hand link of this partnership: a rotation gives each lead a new one)
                t1_ = P.T(ins["b0"])
                L = next((x for x in P.links if x.kind == "hand" and x.lside == "Left" and x.lead == ins["lead"] and
                          x.follow == ins["follow"] and float(x.w(t1_)[0]) > 0.5), None)
                if L is None:
                    continue
                off_ = P.tracks[ins["lead"]].style["offset"]
                a0, a1, b0_, b1_ = WHIP_J_DRAW
                dp_ = WHIP_J_DRAW_SHIFT_PAIR.get(f"{ins['lead']}/{ins['follow']}@{ins['b0']}",
                                                 WHIP_J_DRAW_SHIFT_PAIR.get(f"{ins['lead']}/{ins['follow']}", 0.0))
                if dp_:
                    # (a couple's draw later or sooner than the rest: chorus 1's whip at 72, Lead 1 with follow2, read 0.6
                    # ahead of her curve, which comes late for that small follow; round 22)
                    a0, a1, b0_, b1_ = a0 + dp_, a1 + dp_, b0_ + dp_, b1_ + dp_
                if WHIP_J_DRAW_FIT:
                    # (his draw that much sooner where her path, as the simulation carries her, starts to curve sooner than
                    # WHIP_J_CURVE_REF: he leads that follow earlier. Round 20: chorus 1's whip at 79 curved at 1.97 and its
                    # draw read at 2.12)
                    sh_ = max(-WHIP_J_DRAW_FIT, min(0.0, self._her_curve(ins) - WHIP_J_CURVE_REF))
                    a0, a1, b0_ = a0 + sh_, a1 + sh_, b0_ + sh_
                for lab, v in DS.ease_keys(a0, a1, 0.0, 1.0, 6) + DS.ease_keys(b0_, b1_, 1.0, 0.0, 6)[1:]:
                    ks.setdefault(id(L), []).append((P.T(ins["b0"] + float(lab) - 1.0) + off_, [v]))
                u_ = ins["u"]
                win.setdefault(id(L), []).append((P.T(ins["b0"] + a0 - 1.2) + off_, P.T(ins["b0"] + b1_ - 0.8) + off_,
                                                  -float(u_[1]), float(u_[0]), ins["b0"]))
        return {k: (DS.Curve([(-1e9, [0.0])] + sorted(v)), win.get(k, [])) for k, v in ks.items()}

    def _tuck_arms_apart(self, links, t, arm_in, ratios):
        """In the tuck turn, his raised arm kept off hers as the joined hands come down: his elbow's pole pushed away from
        her upper arm, at most TUCK_ARMS_STEP_M more in a frame and carried from frame to frame (round 19: with him stepped
        in, his left arm went up to 7.5 cm into her right upper arm at 5 to 5.3; pushed as far as it took in a frame, it
        cleared them but his elbow stepped 8.9 cm)."""
        P, D = self.plan, self.dancers
        bt_ = P.grid.beat_at(t)
        for L in links:
            if L.kind == "closed" or L.lead not in D or L.follow not in D:
                continue
            key = (L.lead, L.lside)
            pp_ = self._tuck_push.get(key)
            off_ = pp_[1] * TUCK_ARMS_KEEP if pp_ is not None and 0.0 < t - pp_[0] <= 0.05 else Vector()
            if not any(nm_ == "TUCK" and b0_ + 2.5 <= bt_ <= b0_ + 6.5 for b0_, nm_, _n in P.tracks[L.follow].patterns):
                self._tuck_push.pop(key, None)
                continue
            if key not in arm_in:
                continue
            ld, fd = D[L.lead], D[L.follow]
            P0, y0, n0, po0 = arm_in[key]
            if off_.length > 1e-4:
                ld.state["avoid_pt"] = None
                ratios[key] = (ld.arm(L.lside, P0, y0, n0, po0 + off_, t), ratios[key][1])
            added_ = 0.0
            for _ in range(4):
                fa_, fb_ = np.array(fd.body.head(f"{L.fside}Arm")), np.array(fd.body.head(f"{L.fside}ForeArm"))
                best = None
                for a_, b_, r_ in ((f"{L.lside}Arm", f"{L.lside}ForeArm", DB.UPPER_ARM_R), (f"{L.lside}ForeArm", f"{L.lside}Hand", 0.035)):
                    dd_, qa_, qb_ = DB.seg_closest(np.array(ld.body.head(a_)), np.array(ld.body.head(b_)), fa_, fb_)
                    need_ = r_ + DB.UPPER_ARM_R + TUCK_ARMS_ROOM_M - dd_
                    if best is None or need_ > best[0]:
                        best = (need_, Vector(qa_) - Vector(qb_))
                if best[0] <= 0.0 or added_ >= TUCK_ARMS_STEP_M:
                    break
                away_ = best[1].normalized() if best[1].length > 1e-4 else -ld.state["l"]
                st_ = min(best[0] * 4.0 + 0.01, TUCK_ARMS_STEP_M - added_)
                off_ = off_ + away_ * st_
                added_ += st_
                ld.state["avoid_pt"] = None
                ratios[key] = (ld.arm(L.lside, P0, y0, n0, po0 + off_, t), ratios[key][1])
            self._tuck_push[key] = (t, off_.copy())
            # (and her raised arm kept off his chest the same way, her elbow's pole pushed away from his torso's axis: with
            # him stepped in, her upper arm went 2.8 cm and her forearm 1.8 cm into his torso at 5; round 20)
            kf_ = (L.follow, L.fside)
            if TUCK_HER_TORSO_STEP_M <= 0.0 or kf_ not in arm_in:
                continue
            pf_ = self._tuck_push.get(kf_)
            offf_ = pf_[1] * TUCK_ARMS_KEEP if pf_ is not None and 0.0 < t - pf_[0] <= 0.05 else Vector()
            Pf0, yf0, nf0, pof0 = arm_in[kf_]
            if offf_.length > 1e-4:
                fd.state["avoid_pt"] = None
                ratios[kf_] = (fd.arm(L.fside, Pf0, yf0, nf0, pof0 + offf_, t), ratios[kf_][1])
            ta_, tb_ = np.array(ld.body.head("Hips")), np.array(ld.body.head("Neck"))
            addf_ = 0.0
            for _ in range(4):
                best = None
                for a_, b_, r_ in ((f"{L.fside}Arm", f"{L.fside}ForeArm", DB.UPPER_ARM_R), (f"{L.fside}ForeArm", f"{L.fside}Hand", 0.035)):
                    dd_, qa_, qb_ = DB.seg_closest(np.array(fd.body.head(a_)), np.array(fd.body.head(b_)), ta_, tb_)
                    need_ = r_ + 0.12 + TUCK_ARMS_ROOM_M - dd_
                    if best is None or need_ > best[0]:
                        best = (need_, Vector(qa_) - Vector(qb_))
                if best[0] <= 0.0 or addf_ >= TUCK_HER_TORSO_STEP_M:
                    break
                away_ = Vector((best[1].x, best[1].y, 0.0))
                away_ = away_.normalized() if away_.length > 1e-4 else fd.state["l"] * (1 if L.fside == "Left" else -1)
                st_ = min(best[0] * 4.0 + 0.01, TUCK_HER_TORSO_STEP_M - addf_)
                offf_ = offf_ + away_ * st_
                addf_ += st_
                fd.state["avoid_pt"] = None
                ratios[kf_] = (fd.arm(L.fside, Pf0, yf0, nf0, pof0 + offf_, t), ratios[kf_][1])
            self._tuck_push[kf_] = (t, offf_.copy())

    def _dancing_with(self, name, t):
        """How much a dancer has a dance partner at t (0..1; the follows' partner spans, hands joined or not), eased
        in and out over 0.8 s at each end."""
        best = 0.0
        for nm, tr in self.plan.tracks.items():
            if tr.role != "follow":
                continue
            for p_ in getattr(tr, "partners", []):
                if (nm == name or p_[2] == name) and p_[0] - 0.4 <= t < p_[1] + 0.4:
                    best = max(best, DS.smoother((t - p_[0] + 0.4) / 0.8) * DS.smoother((p_[1] + 0.4 - t) / 0.8))
        return best

    def _lower_all(self, t):
        """Every dancer's lower body at t, from the plan alone (no arm or earlier frame goes into it): (links, partner)."""
        P, D = self.plan, self.dancers
        # connected links, and a closed link whose open arm is coming (his right arm opening toward her before the
        # closed position takes hold)
        links = [L for L in P.links if L.lead in D and L.follow in D and
                 (self._pose_w(L.w, t) > 1e-3 or (L.kind == "closed" and float(L.r(t)[0]) > 1e-3))]
        partner = {}
        for E in self._fs:
            # (a free spin's partners, hands let go or not)
            if E["kind"] == "TUCK" and E["T"](1.0) < t < E["T"](7.0) and E["lead"] in D and E["follow"] in D:
                partner[E["lead"]], partner[E["follow"]] = E["follow"], E["lead"]
        for L in links:
            partner[L.lead] = L.follow
            partner[L.follow] = L.lead
        # how much each dancer is with a partner: the hands (their posing weight) or the dance (eased in and out at
        # the partner span's ends), so nothing that depends on the partner switches off in a frame as the hands let
        # go (every hand jumped 13 cm at the rotation, the chest's twist toward the partner going in one frame)
        with_w = {}
        for L in links:
            v_ = DS.smoother(self._pose_w(L.w, t))
            for nm_ in (L.lead, L.follow):
                with_w[nm_] = max(with_w.get(nm_, 0.0), v_)
        self._with_w = with_w
        for name, d in D.items():
            pn = partner.get(name)
            pw_ = max(with_w.get(name, 0.0), self._partner_of(name, t)[1]) if pn else 0.0
            if pn is None:
                pn, pw_ = self._partner_of(name, t)
            pxy = P.tracks[pn].pelvis(t) if pn else None
            d.lower(t, pxy, pw_)
        return links, partner

    def _plan_knees(self):
        """Each knee's turn off its own line over the whole span, found before the span is posed (round 12). Clearing
        a couple's legs frame by frame, the turn a frame needs comes from nothing: a knee turned on one frame and not
        on the next, flicking up to 80 cm between frames since round 10 (the hand-jump check doesn't look at knees);
        limited to a rate looking only backward, it came too late and the thighs went through each other. So: what
        each frame needs alone, one direction per stretch of contact, and a curve that rises to it ahead of the
        contact and comes back after it, at most KNEE_PLAN_STEP a frame."""
        D, n = self.dancers, len(self._all_frames)
        # the hips first: what each frame's legs need, then a curve through it
        hd = {nm: np.zeros(n) for nm in D}
        for d in D.values():
            d.fps_, d.hip_plan = self.fps, {}
        for i, f in enumerate(self._all_frames):
            self._lower_all(f / self.fps)
            for nm, d in D.items():
                hd[nm][i] = float(d.state["pel"].z)
        for nm, d in D.items():
            d.hip_plan = {int(f): float(v_) for f, v_ in zip(self._all_frames, hip_curve(hd[nm], HIP_RISE_M))}
        raw = {(nm, s): np.zeros(n) for nm in D for s in ("Left", "Right")}
        for i, f in enumerate(self._all_frames):
            links, partner = self._lower_all(f / self.fps)
            base = {(nm, s): D[nm]._leg_axis(s) for nm in D for s in ("Left", "Right")}
            self._clear_all_legs(links, partner)
            for (nm, s), ax_ in base.items():
                now = D[nm]._leg_axis(s)
                if ax_ is not None and now is not None:
                    u, b_ = ax_
                    raw[(nm, s)][i] = math.atan2(u.dot(b_.cross(now[1])), b_.dot(now[1]))
        self._frame_i = {int(f): i for i, f in enumerate(self._all_frames)}
        # (the usual limit on the turn, but for a whip whose steps can't clear the legs: `Plan.whip_wide`)
        tf_ = np.array(self._all_frames, float) / self.fps
        caps = {nm: np.full(n, math.radians(KNEE_TURN_WIDE)) for nm in D}
        for nm, d in D.items():
            for b0_, pn_, _n in d.track.patterns:
                if pn_ == "WHIP":
                    caps[nm][(tf_ >= self.plan.T(b0_ + 0.8)) & (tf_ <= self.plan.T(b0_ + 5.4))] = \
                        math.radians(KNEE_TURN_MAX)
        for fo_, ld_, ta_, tb_ in getattr(self.plan, "whip_wide", []):
            for nm in (fo_, ld_):
                if nm in caps:
                    caps[nm][(tf_ >= ta_) & (tf_ <= tb_)] = math.radians(KNEE_TURN_WIDE)
        self._knee_plan = {k_: knee_curve(v_, math.radians(KNEE_PLAN_STEP), caps[k_[0]]) for k_, v_ in raw.items()
                           if np.any(np.abs(v_) > math.radians(1.0))}
        # again from that plan: the curve rounds its peaks, and what still touches is put back into the plan (rise and
        # fall at the plan's rate) rather than left to a frame's own clearing, where it would flick (round 13)
        for _ in range(KNEE_PLAN_PASSES):
            raw = {(nm, s): np.zeros(n) for nm in D for s in ("Left", "Right")}
            for i, f in enumerate(self._all_frames):
                links, partner = self._lower_all(f / self.fps)
                for nm, d in D.items():
                    d.knee_begin({s: float(self._knee_plan[(nm, s)][i]) if (nm, s) in self._knee_plan else 0.0
                                  for s in ("Left", "Right")})
                self._clear_all_legs(links, partner)
                for nm, d in D.items():
                    for s, (b_, a0) in d._knee_base.items():
                        ax_ = d._leg_axis(s)
                        raw[(nm, s)][i] = a0
                        if ax_ is not None:
                            u, nd = ax_
                            q_ = (b_ - u * b_.dot(u)).normalized()
                            raw[(nm, s)][i] = math.atan2(u.dot(q_.cross(nd)), q_.dot(nd))
            self._knee_plan = {k_: knee_curve(v_, math.radians(KNEE_PLAN_STEP), caps[k_[0]]) for k_, v_ in raw.items()
                               if np.any(np.abs(v_) > math.radians(1.0))}

    def _plan_elbows(self):
        """Each raised arm's elbow over the span (round 13), before the span is posed. One solve finds the frames where
        an arm comes within 3 cm of its own head or where the elbow's place would jump. A second tries the elbow all
        the way round the shoulder-to-wrist line at those frames and SWIVEL_PAD either side, and `swivel_path` takes one
        continuous way round."""
        D, t0_ = self.dancers, time.time()
        for d in D.values():
            d.fps_ = self.fps
            # (hers: his arms have no such jumps, and planned at the same time as hers they moved into her raised arm)
            d.swv_mode = "flag" if d.role == "follow" else None
            d.swv_flag, d.swv_plan = {"Left": {}, "Right": {}}, {"Left": {}, "Right": {}}
            d._swv_e = {}
        for f in self._all_frames:
            self.solve_frame(f / self.fps)
        f0, f1 = self._all_frames[0], self._all_frames[-1]
        for d in D.values():
            d.swv_want, d.swv_tab = {"Left": set(), "Right": set()}, {"Left": {}, "Right": {}}
            for s in ("Left", "Right"):
                fl = d.swv_flag[s]
                for f in sorted(fl):
                    v = fl[f]
                    if v is None:
                        continue
                    pv = fl.get(f - 1)
                    jump = pv is not None and v[2].dot(pv[2]) < math.cos(math.radians(SWIVEL_JUMP_DEG))
                    if (v[0] and v[1] > -1.0) or jump:
                        d.swv_want[s].update(g_ for g_ in range(max(f0, f - SWIVEL_PAD), min(f1, f + SWIVEL_PAD) + 1)
                                             if fl.get(g_) is not None)
            d.swv_mode = "scan" if d.role == "follow" else None
        for f in self._all_frames:
            self.solve_frame(f / self.fps)
        n_ = 0
        for d in D.values():
            d.swv_mode = None
            for s in ("Left", "Right"):
                fs = [f for f in sorted(d.swv_want[s]) if d.swv_tab[s].get(f) is not None]
                d.swv_want[s] = set(fs)
                n_ += len(fs)
                i = 0
                while i < len(fs):
                    j = i
                    while j + 1 < len(fs) and fs[j + 1] == fs[j] + 1:
                        j += 1
                    run = [d.swv_tab[s][f] for f in fs[i:j + 1]]
                    if len(run) >= 3:
                        for f, r_, a_ in zip(fs[i:j + 1], run, swivel_path(run)):
                            d.swv_plan[s][f] = Quaternion(r_[1], float(a_)) @ r_[0]
                    i = j + 1
            d.swv_tab = {"Left": {}, "Right": {}}
        print(f"elbows planned: {n_} arm-frames, {time.time() - t0_:.0f} s", flush=True)

    def _legs_planned(self, links, partner, t):
        """This frame's knees: each at its planned turn, then whatever still touches cleared, a little."""
        D = self.dancers
        i = self._frame_i.get(int(round(t * self.fps)))
        for nm, d in D.items():
            d.knee_begin({s: float(self._knee_plan[(nm, s)][i]) if i is not None and (nm, s) in self._knee_plan
                          else 0.0 for s in ("Left", "Right")})
        self._clear_all_legs(links, partner, own=False)
        for d in D.values():
            d.knee_end(None if i is None else math.radians(KNEE_RESID))

    def _clear_all_legs(self, links, partner, own=True):
        """Each couple's legs off each other and each dancer's off their own; a dancer without a partner just their own.
        (`own` False: the frame's own clearing after the plan; a dancer's own legs are planned, or they flicker.)"""
        D, done, seen = self.dancers, set(), set()
        for L in links:
            k_ = (L.lead, L.follow)
            if partner.get(L.lead) == L.follow and k_ not in done:
                done.add(k_)
                seen.update(k_)
                self._legs_clear(D[L.lead], D[L.follow], own)
        for nm, d in D.items():
            if own and nm not in seen:
                self._legs_clear(d, None)

    @staticmethod
    def _own_near(d):
        """Where a dancer's own legs are nearer than their skin allows (round 14): (need m, point on the left leg, point
        on the right), by the joint lines, the thighs' lower two thirds only (they meet at the top whatever the legs do)."""
        B, out = d.body, []
        P_ = {s: (np.array(B.head(f"{s}UpLeg")), np.array(B.head(f"{s}Leg")), np.array(B.head(f"{s}Foot"))) for s in ("Left", "Right")}
        low = {s: P_[s][0] + (P_[s][1] - P_[s][0]) / 3.0 for s in P_}
        # (less in the whip's closed turn, where the knees are to stay over the feet and the steps have made the room)
        k_ = 1.0 - OWN_POSE_WHIP_CUT * d.whip_w(getattr(d, "_t_low", -1.0))
        for a0, a1, b0, b1, room in ((low["Left"], P_["Left"][1], low["Right"], P_["Right"][1], OWN_POSE_THIGH_M),
                                     (P_["Left"][1], P_["Left"][2], P_["Right"][1], P_["Right"][2], OWN_POSE_SHIN_M),
                                     (P_["Left"][1], P_["Left"][2], low["Right"], P_["Right"][1], OWN_POSE_CROSS_M),
                                     (low["Left"], P_["Left"][1], P_["Right"][1], P_["Right"][2], OWN_POSE_CROSS_M)):
            dd, qa, qb = DB.seg_closest(a0, a1, b0, b1)
            if room * k_ - dd > 0:
                out.append((room * k_ - dd, Vector(qa), Vector(qb)))
        return out

    def _legs_clear(self, a, b, own_=True):
        """A partner's legs don't pass through each other's (round 10): where a thigh or shin of one comes within
        LEG_CLEAR_M of one of the other's (capsules, dance_body's radii), both knees turn about their hip-to-ankle
        lines away from the other leg, by as much as they are in, the feet staying put. Run until clear or eight
        times (round 11: four left thighs 7 cm into each other in the triple). Shins near the ankles, and the feet,
        can't be cleared this way: the steps must keep them apart."""
        segs = (("Thigh", "UpLeg", "Leg", 0.07), ("Shin", "Leg", "Foot", 0.05))
        for k_ in range(8):
            worst = []
            # (and each one's own two legs, after the partner's: round 14. `b` None: a dancer without a partner)
            own = [(nd_, d_, qa_, qb_) for d_ in (a, b) if d_ is not None and own_ for nd_, qa_, qb_ in self._own_near(d_)]
            for sa in (("Left", "Right") if b is not None else ()):
                for sb in ("Left", "Right"):
                    for na, a0, a1, ra in segs:
                        for nb, b0, b1, rb in segs:
                            pa0, pa1 = a.body.head(f"{sa}{a0}"), a.body.head(f"{sa}{a1}")
                            pb0, pb1 = b.body.head(f"{sb}{b0}"), b.body.head(f"{sb}{b1}")
                            dd, qa, qb = DB.seg_closest(np.array(pa0), np.array(pa1), np.array(pb0), np.array(pb1))
                            need = ra + rb + LEG_CLEAR_M - dd
                            if need > 0:
                                worst.append((need, sa, sb, Vector(qa), Vector(qb)))
            if not worst and not own:
                return
            moved = set()
            for need, sa, sb, qa, qb in sorted(worst, key=lambda x: -x[0]):
                g = min(1.0, need / 0.05) * 0.8
                if (qa - qb).length < 1e-3:
                    # (crossing: apart across the floor, from one pelvis to the other)
                    pa_, pb_ = a.body.head("Hips"), b.body.head("Hips")
                    qa, qb = Vector((pa_.x, pa_.y, 0.0)), Vector((pb_.x, pb_.y, 0.0))
                if (a.name, sa) not in moved:
                    a.knee_turn(sa, qa - qb, g, need)
                    moved.add((a.name, sa))
                if (b.name, sb) not in moved:
                    b.knee_turn(sb, qb - qa, g, need)
                    moved.add((b.name, sb))
            for need, d_, ql_, qr_ in sorted(own, key=lambda x: -x[0]):
                g = min(1.0, need / 0.05) * 0.6
                if (ql_ - qr_).length < 1e-3:
                    ql_, qr_ = d_.state["l"] * 0.01, -d_.state["l"] * 0.01
                for s_, away_ in (("Left", ql_ - qr_), ("Right", qr_ - ql_)):
                    if (d_.name, s_) not in moved:
                        d_.knee_turn(s_, away_, g, need)
                        moved.add((d_.name, s_))

    def _fa_smooth(self, L, ld, fd, parts, kl, P0, y0, n0, po0, w, t, ratios):
        """His forearm off her back in the hold as one smooth push (round 20's hitch at 3, decisions 31): the elbow's pole
        moved out from her body (and a little up) by the least amount that takes the forearm out of her, found by bisection,
        then low-passed in time (FA_SMOOTH_TAU_S) and weighted by the hold. The per-frame passes it replaces pushed up to 0.4 m
        a pass, a different number of passes from frame to frame, and the pole, his elbow and his wrist stepped 5 to 8 cm.
        Returns the pole used."""
        ta_, tb_ = np.array(fd.body.head("Hips")), np.array(fd.body.head("Neck"))

        BHf_ = (GRIP.get("cup") or {}).get("back_hand") if GRIP is not None else None

        def depth():
            sph = [x for x in DB.arm_spheres(ld.body, "Right") if x[2] == "forearm"]
            if BHf_:
                # (round 41d: his palm flat on her back, the wrist's end of the forearm lies against it; the forearm's near half)
                sph = sph[:4]
            hits = DB.sphere_hits(sph, parts, fd.body)
            d_ = max([v[0] for v in hits.values()] or [-1.0]) + FA_SMOOTH_MARGIN_M - (BHf_["fore_allow_m"] if BHf_ else 0.0)
            if FA_CAP_ALLOW_M is not None and not BHf_:
                # (and his forearm and upper arm out of her torso's capsule by as much as round 19 allowed, the audit's own
                # measure: the mesh lets the forearm lie closer to her spine at the edge of her back; round 21)
                for a_, b_, r_, al_ in (("RightForeArm", "RightHand", 0.035, FA_CAP_ALLOW_M[0]),
                                        ("RightArm", "RightForeArm", DB.UPPER_ARM_R, FA_CAP_ALLOW_M[1])):
                    dd_ = DB.seg_closest(np.array(ld.body.head(a_)), np.array(ld.body.head(b_)), ta_, tb_)[0]
                    d_ = max(d_, r_ + 0.12 - dd_ - al_)
            return d_
        el_, a0_, a1_ = ld.body.head("RightForeArm"), fd.body.head("Hips"), fd.body.head("Neck")
        ax_ = a1_ - a0_
        q_ = a0_ + ax_ * max(0.0, min(1.0, (el_ - a0_).dot(ax_) / max(ax_.length_squared, 1e-9)))
        out_ = Vector((el_.x - q_.x, el_.y - q_.y, 0.0))
        out_ = out_.normalized() if out_.length > 1e-4 else -ld.state["l"]
        dir_ = (out_ + Z * FA_PASSES[2]).normalized()
        prev_ = self._fa_push.get(kl)
        s_prev = prev_[1] if prev_ is not None and 0.0 < t - prev_[0] <= 0.05 else 0.0
        s_need = 0.0
        if depth() > 0.0:
            lo_, hi_ = 0.0, FA_SMOOTH_MAX_M
            for _ in range(FA_SMOOTH_ITERS):
                mid_ = 0.5 * (lo_ + hi_)
                ld.state["avoid_pt"] = None
                ld.arm("Right", P0, y0, n0, po0 + dir_ * (mid_ * w), t)
                if depth() > 0.0:
                    lo_ = mid_
                else:
                    hi_ = mid_
            s_need = hi_
        # (from nothing as the push first comes on too: taken all at once, his elbow stepped 8.5 cm as the hold formed)
        k_ = 1.0 - math.exp(-(1.0 / self.fps) / FA_SMOOTH_TAU_S)
        s_ = s_prev + (s_need - s_prev) * k_
        self._fa_push[kl] = (t, s_)
        po_ = po0 + dir_ * (s_ * w)
        ld.state["avoid_pt"] = None
        ratios[kl] = (ld.arm("Right", P0, y0, n0, po_, t), ratios[kl][1])
        return po_

    def _under_w(self, L, t, CT):
        """(hand, elbow, landing) weights of her left arm onto his in the under-arm hold, by beats about the closed link's own keys (round
        41h): CT elbow/hand [from, to] about the beat it is all taken, elbow_off/hand_off [from, to] about the beat it lets go."""
        tab = self.__dict__.setdefault("_under_iv", {})
        iv = tab.get(id(L))
        if iv is None:
            k_ = sorted(((float(a), float(np.atleast_1d(v)[0])) for a, v in L.w.k), key=lambda x: x[0])
            iv = []
            for i in range(len(k_) - 1):
                if k_[i][1] <= 0.001 and k_[i + 1][1] >= 0.999:
                    off_ = next((j for j in range(i + 1, len(k_) - 1) if k_[j][1] >= 0.999 and k_[j + 1][1] <= 0.5), None)
                    bon_ = self.grid.beat_at(k_[i + 1][0])
                    # (where his arm comes in sooner than in a whip, hers comes up sooner: CT shift, by lead, follow, beat)
                    bon_ += sum(x_[3] for x_ in CT.get("shift") or () if x_[0] == L.lead and x_[1] == L.follow and abs(bon_ - x_[2]) < 4.0)
                    iv.append((bon_, self.grid.beat_at(k_[off_][0]) if off_ is not None else 1e9))
            tab[id(L)] = iv
        b = self.grid.beat_at(t)
        S_ = lambda x, r_: DS.smoother((x - r_[0]) / (r_[1] - r_[0]))
        wh = we = wl = 0.0
        for on_, of_ in iv:
            if on_ - 4.0 < b < of_ + 4.0:
                wl = max(wl, S_(b - on_, CT["land"]) * (1.0 - S_(b - of_, CT["land_off"])))
                wh = max(wh, S_(b - on_, CT["hand"]) * (1.0 - S_(b - of_, CT["hand_off"])))
                we = max(we, S_(b - on_, CT["elbow"]) * (1.0 - S_(b - of_, CT["elbow_off"])))
        return wh, we, wl

    def _hold_rest(self, L, w, wf, t, arm_in, ratios, BH):
        """The whip's closed hold, his right arm under her left (round 41e): his arm is where the targets put it (no pushes);
        her left hand rests on the outer top of his upper arm, over it, coming down on it from above as the hold forms and
        lifting off it as it lets go, low-passed in his upper arm's frame."""
        ld, fd = self.dancers[L.lead], self.dancers[L.follow]
        UN = BH["under"]
        kf = (L.follow, "Left")
        if kf not in arm_in:
            return
        a0, e1 = ld.body.head("RightArm"), ld.body.head("RightForeArm")
        ua = e1 - a0
        if ua.length < 1e-4:
            return
        un = ua.normalized()
        CT = UN.get("counts")
        we = None
        if CT:
            wf, we, wl = self._under_w(L, t, CT)
            if max(wf, we) <= 0.0:
                return
        elif UN.get("lead_s") is not None:
            # (her arm lifts before his hand goes in, and over longer than his hand comes: its own weight, earlier and wider)
            wf = DS.smoother(min(1.0, self._pose_w(L.w, t + UN["lead_s"], half=UN["half_s"] + UN.get("half_s_tall", 0.0) * max(
                0.0, ld.dims["arm"] / 0.571 - 1.0) / 0.1) / UN["full"]))
        o_, l_, f_ = _chest_frame(fd)
        up = Z * 1.0 + l_ * UN.get("outer", 0.35)
        nr = (up - un * up.dot(un)).normalized()
        if UN.get("az_deg") is not None:
            # (her palm round his arm from its top toward its outer back, the side away from her)
            e0_ = (Z - un * un.z).normalized()
            e1_ = un.cross(e0_)
            if e1_.dot(l_ + f_) < 0:
                e1_ = -e1_
            az_ = math.radians(UN["az_deg"] if UN.get("az_from") is None else UN["az_from"] + (UN["az_deg"] - UN["az_from"]) * (wl if CT else wf))
            nr = (e0_ * math.cos(az_) + e1_ * math.sin(az_)).normalized()
        P0, y0, n0, po0 = arm_in[kf]
        q = a0 + ua * (UN["on_arm"] + UN.get("on_arm_arm", 0.0) * max(0.0, ld.dims["arm"] / 0.571 - 1.0))
        rise_ = Z if UN.get("az_deg") is not None else nr       # (come down on it from above, not out of its back)
        Pq = q + nr * (DB.UPPER_ARM_R + DB.SLEEVE_M + UN.get("rest_m", 0.003)) + rise_ * (UN["rise"] * (1.0 - (wl if CT else wf)))
        E2 = _under_place(fd, "her_elbow", UN, fd.dims["arm"], ld.dims["arm"])
        if CT:
            # (no further from her shoulder than a bent arm reaches: while he is still off, her hand waits for his arm, not out to it)
            Sh_ = fd.body.head("LeftArm")
            vq_ = Pq - Sh_
            if vq_.length > 1e-4:
                Pq = Sh_ + vq_ * (DB_clamp(vq_.length, 0.0, CT["reach"] * fd.dims["arm"]) / vq_.length)
        P1 = P0.lerp(Pq, wf)
        n1 = n0.lerp(-nr, wf).normalized()
        y_ = Pq - E2
        y_ = y_ - nr * y_.dot(nr)
        y1 = y0.lerp(y_.normalized() if y_.length > 1e-6 else y0, wf)
        y1 = y1 - n1 * y1.dot(n1)
        y1 = y1.normalized() if y1.length > 1e-6 else y0
        Ma_ = ld.body.M("RightArm")
        Mi_ = Ma_.inverted()
        hp_ = self._hold_prev.get(kf)
        ql_ = Mi_ @ P1
        if hp_ is not None and 0.0 < t - hp_[0] <= 0.05:
            ql_ = hp_[1].lerp(ql_, 1.0 - math.exp(-(t - hp_[0]) / UN.get("tau", HAND_TAU_S)))
        self._hold_prev[kf] = (t, ql_.copy())
        # (in his arm's frame while it rests on it, in her own hand's place as it lets go)
        P1 = (Ma_ @ ql_).lerp(P1, 1.0 - (DS.smoother((wf - CT["frame"][0]) / (CT["frame"][1] - CT["frame"][0])) if CT else min(1.0, wf / 0.3)))
        self._hold_pq[kf] = (t, (q + nr * (DB.UPPER_ARM_R + DB.SLEEVE_M + 0.002)).copy())
        if UN.get("straight"):
            # (while her arm is near straight out to his, its elbow's place lower by up to straight [from, to, m] by the share of her
            # arm it is at: out to the side there, her upper arm was turned in past its limit; round 41g)
            sh9_ = (P1 - fd.body.head("LeftArm")).length / fd.dims["arm"]
            dr9_ = self._ease_scalar((L.follow, "straight"), t, UN["straight"][2] * DS.smoother((sh9_ - UN["straight"][0]) / (UN["straight"][1] - UN["straight"][0])), 0.1)
            E2 = E2 - Z * dr9_
        po1 = po0.lerp(E2, wf if we is None else we)
        arm_in[kf] = (P1, y1, n1, po1)
        fd.state["avoid_pt"] = None
        if we is not None:
            # (the planned swivel of the pass's own arm let go of by the elbow's weight)
            fd.state["pole_own_Left"], fd.state["pole_own_w_Left"] = t, we
        elif wf > 0.01:
            fd.state["pole_own_Left"], fd.state["pole_own_w_Left"] = t, 1.0
        ratios[kf] = (fd.arm("Left", P1, y1, n1, po1, t), ratios[kf][1])
        if UN.get("gap_m") and CT and wf > 0.0:
            # (her arm over his by gap_m between the bones: as below, the raise eased in by the hand's weight and from frame to frame)
            E9_ = E2.copy()
            for _ in range(5):
                g9_ = min(DB.seg_closest(np.array(fd.body.head(f"Left{a}")), np.array(fd.body.head(f"Left{b}")), np.array(ld.body.head(f"Right{c}")),
                                         np.array(ld.body.head(f"Right{e}")))[0]
                          for a, b in (("Arm", "ForeArm"), ("ForeArm", "Hand")) for c, e in (("Arm", "ForeArm"), ("ForeArm", "Hand")))
                if g9_ >= UN["gap_m"] or E9_.z - E2.z > UN.get("gap_up_m", 0.10):
                    break
                E9_.z += ((UN["gap_m"] - g9_) * 1.4 + 0.002) * UN.get("gap_rise", 1.0)
                E9_ = E9_ + l_ * ((UN["gap_m"] - g9_) * UN.get("gap_out", 0.0))
                fd.state["avoid_pt"] = None
                fd.arm("Left", P1, y1, n1, po0.lerp(E9_, we), t)
            ks_ = DS.smoother((wf - 0.3) / 0.5)
            dz9_ = self._ease_scalar((L.follow, "gapz"), t, (E9_.z - E2.z) * ks_, CT.get("gap_tau", 0.06))
            do9_ = self._ease_scalar((L.follow, "gapo"), t, (E9_ - E2).dot(l_) * ks_, CT.get("gap_tau", 0.06))
            fd.state["avoid_pt"] = None
            ratios[kf] = (fd.arm("Left", P1, y1, n1, po0.lerp(E2 + Z * dz9_ + l_ * do9_, we), t), ratios[kf][1])
        elif UN.get("gap_m") and not CT and wf > 0.3:
            # (her arm over his by gap_m between the bones: her elbow's place raised until it is; round 41f)
            E9_ = E2.copy()
            for _ in range(5):
                g9_ = min(DB.seg_closest(np.array(fd.body.head(f"Left{a}")), np.array(fd.body.head(f"Left{b}")), np.array(ld.body.head(f"Right{c}")),
                                         np.array(ld.body.head(f"Right{e}")))[0]
                          for a, b in (("Arm", "ForeArm"), ("ForeArm", "Hand")) for c, e in (("Arm", "ForeArm"), ("ForeArm", "Hand")))
                if g9_ >= UN["gap_m"] or E9_.z - E2.z > UN.get("gap_up_m", 0.10):
                    break
                E9_.z += ((UN["gap_m"] - g9_) * 1.4 + 0.002) * UN.get("gap_rise", 1.0)
                E9_ = E9_ + l_ * ((UN["gap_m"] - g9_) * UN.get("gap_out", 0.0))
                fd.state["avoid_pt"] = None
                ratios[kf] = (fd.arm("Left", P1, y1, n1, po0.lerp(E9_, wf), t), ratios[kf][1])
    def _closed_touch(self, L, w, wf, t, arm_in, ratios):
        """The whip's closed hold resting on her, not in, after the arms are solved: his right forearm off her side,
        his elbow out from her body by as much as it is in, weighted by the hold so it eases in and out (round 9:
        his forearm ran along her left side a median 3 cm in; turned away from her middle instead, the elbow went up
        into her head). Then her left palm onto his upper arm's surface."""
        ld, fd = self.dancers[L.lead], self.dancers[L.follow]
        kl, kf = (L.lead, "Right"), (L.follow, "Left")
        if kl in arm_in:
            P0, y0, n0, po0 = arm_in[kl]
            parts = self._parts_cache.get(L.follow)
            if parts is None:
                parts = self._parts_cache[L.follow] = DB.body_parts(fd.coll, fd.body)
            # his palm and fingers on her back's surface, at most CLOSED_PALM_DEEP in, taken out along its normal;
            # the push carries from frame to frame and rises by at most CLOSED_PALM_RISE, so it doesn't jump (round
            # 12: as the hold formed, the heel of his hand went 3 to 4 cm into her)
            pp_ = self._palm_push.get(kl)
            wp0_ = self._w_prev.get(kl) if hasattr(self, "_w_prev") else None
            keep_ = CLOSED_PALM_KEEP
            if CLOSED_PALM_KEEP_FORM is not None and self.grid.beat_at(t) >= WRIST_HOLD_BLEND_FROM and wp0_ is not None and \
                    0.0 < t - wp0_[0] <= 0.05 and w > wp0_[1] + 1e-4:
                keep_ = CLOSED_PALM_KEEP_FORM       # (the hold forming: round 28)
            BHk_ = (GRIP.get("cup") or {}).get("back_hand") if GRIP is not None else None
            if BHk_ and not (wp0_ is not None and 0.0 < t - wp0_[0] <= 0.05 and w > wp0_[1] + 1e-4):
                keep_ = BHk_["keep"]        # (round 41d: the push off her back eases out sooner, so the palm comes to rest)
            off_ = pp_[1] * keep_ if pp_ is not None and 0.0 < t - pp_[0] <= 0.05 else Vector()
            if off_.length > 1e-4:
                ld.state["avoid_pt"] = None
                ratios[kl] = (ld.arm("Right", P0 + off_, y0, n0, po0, t), ratios[kl][1])
            added_ = 0.0
            rise_, deep_ = CLOSED_PALM_RISE, CLOSED_PALM_DEEP
            wp_ = self._w_prev.get(kl) if hasattr(self, "_w_prev") else None
            if not hasattr(self, "_w_prev"):
                self._w_prev = {}
            forming_ = self.grid.beat_at(t) >= WRIST_HOLD_BLEND_FROM and wp_ is not None and 0.0 < t - wp_[0] <= 0.05 and \
                w > wp_[1] + 1e-4
            if CLOSED_PALM_RISE_FORM is not None and forming_:
                rise_ = CLOSED_PALM_RISE_FORM       # (the hold forming: round 27)
            rise_pen_ = rise_
            BHd_ = (GRIP.get("cup") or {}).get("back_hand") if GRIP is not None else None
            if BHd_:
                deep_ = BHd_["deep_m"]
            if CLOSED_PALM_DEEP_FORM is not None and forming_:
                deep_ = CLOSED_PALM_DEEP_FORM if not BHd_ else BHd_["deep_form_m"]      # (round 28)
                if CLOSED_PALM_RISE_PEN is not None:
                    rise_pen_ = max(rise_, CLOSED_PALM_RISE_PEN)
            self._w_prev[kl] = (t, w)
            for k_ in range(3):
                sph = [x for x in DB.arm_spheres(ld.body, "Right") if x[2] in ("palm", "finger")]
                hits = DB.sphere_hits(sph, parts, fd.body)
                need = max([v[0] for v in hits.values()] or [-1.0])
                if need <= deep_ or added_ >= (rise_pen_ if need > 0.0 else rise_):
                    break
                srf = self._surface(L.follow, P0 + off_, ("Hips", "Spine", "Spine1", "Spine2"))
                if srf is None:
                    break
                st_ = min(need - deep_ + 0.002, (rise_pen_ if need > 0.0 else rise_) - added_)
                off_ = off_ + srf[1] * st_
                added_ += st_
                ld.state["avoid_pt"] = None
                ratios[kl] = (ld.arm("Right", P0 + off_, y0, n0, po0, t), ratios[kl][1])
            self._palm_push[kl] = (t, off_.copy())
            P0 = P0 + off_
            po_in_ = po0.copy()
            if FA_SMOOTH_TAU_S > 0:
                po0 = self._fa_smooth(L, ld, fd, parts, kl, P0, y0, n0, po0, w, t, ratios)
                if CLOSED_PALM_AFTER_FA:
                    # (his fingers checked again once the forearm is out: the elbow's push turns the hand, and as she
                    # turned out of the hold, 5.3 to 5.5, his fingers went 1.5 to 2.2 cm into her back; round 21)
                    P1_ = P0
                    for k_ in range(3):
                        sph = [x for x in DB.arm_spheres(ld.body, "Right") if x[2] in ("palm", "finger")]
                        hits = DB.sphere_hits(sph, parts, fd.body)
                        need = max([v[0] for v in hits.values()] or [-1.0])
                        if need <= deep_ or added_ >= (rise_pen_ if need > 0.0 else rise_):
                            break
                        srf = self._surface(L.follow, P1_, ("Hips", "Spine", "Spine1", "Spine2"))
                        if srf is None:
                            break
                        st_ = min(need - deep_ + 0.002, (rise_pen_ if need > 0.0 else rise_) - added_)
                        off_ = off_ + srf[1] * st_
                        P1_ = P1_ + srf[1] * st_
                        added_ += st_
                        ld.state["avoid_pt"] = None
                        ratios[kl] = (ld.arm("Right", P1_, y0, n0, po0, t), ratios[kl][1])
                    self._palm_push[kl] = (t, off_.copy())
                    P0 = P1_
            for k_ in range(0 if FA_SMOOTH_TAU_S > 0 else FA_PASSES[0]):
                sph = [x for x in DB.arm_spheres(ld.body, "Right") if x[2] == "forearm"]
                hits = DB.sphere_hits(sph, parts, fd.body)
                need = max([v[0] for v in hits.values()] or [-1.0]) + 0.003
                if need <= 0:
                    break
                # (out from her body: across the floor from her spine to his elbow; round 10, the offset hold puts
                # his elbow at her left side, where "out to his right" ran along her back)
                el_, a0_, a1_ = ld.body.head("RightForeArm"), fd.body.head("Hips"), fd.body.head("Neck")
                ax_ = a1_ - a0_
                q_ = a0_ + ax_ * max(0.0, min(1.0, (el_ - a0_).dot(ax_) / max(ax_.length_squared, 1e-9)))
                out_ = Vector((el_.x - q_.x, el_.y - q_.y, 0.0))
                out_ = out_.normalized() if out_.length > 1e-4 else -ld.state["l"]
                po0 = po0 + (out_ + Z * FA_PASSES[2]).normalized() * (FA_PASSES[1] * min(1.0, need / 0.03) * w)
                ld.state["avoid_pt"] = None
                ratios[kl] = (ld.arm("Right", P0, y0, n0, po0, t), ratios[kl][1])
            if FA_POLE_DEG_STEP > 0:
                # (the elbow's pole, as a direction from his shoulder, turns by at most FA_POLE_DEG_STEP degrees a frame: the
                # passes push it out by up to 0.4 m each, a different number of them from frame to frame as her side meets
                # his forearm, and the pole swung round, his elbow and wrist with it, 5 to 8 cm in a frame at 3; round 20)
                sh_ = ld.body.head("RightArm")
                dn_ = po0 - sh_
                fa_ = self._fa_push.get(kl)
                if dn_.length > 1e-6:
                    dn_ = dn_.normalized()
                    if fa_ is not None and 0.0 < t - fa_[0] <= 0.05:
                        ang_ = math.degrees(fa_[1].angle(dn_)) if fa_[1].length > 1e-6 else 0.0
                        if ang_ > FA_POLE_DEG_STEP:
                            dn_ = fa_[1].slerp(dn_, FA_POLE_DEG_STEP / ang_).normalized()
                            po0 = sh_ + dn_ * (po0 - sh_).length
                            ld.state["avoid_pt"] = None
                            ratios[kl] = (ld.arm("Right", P0, y0, n0, po0, t), ratios[kl][1])
                    self._fa_push[kl] = (t, dn_.copy())
            if FA_POLE_STEP_M > 0:
                # (the elbow's push carried from frame to frame, changing by at most FA_POLE_STEP_M a frame: pushed from
                # scratch each frame, it stepped as her side came onto his forearm at 3, with the hold taken later, and his
                # wrist jumped 5 to 8 cm; round 20)
                fa_ = self._fa_push.get(kl)
                prev_ = fa_[1] if fa_ is not None and 0.0 < t - fa_[0] <= 0.05 else None
                want_ = po0 - po_in_
                if prev_ is not None:
                    d_ = want_ - prev_
                    if d_.length > FA_POLE_STEP_M:
                        want_ = prev_ + d_ * (FA_POLE_STEP_M / d_.length)
                    if (want_ - (po0 - po_in_)).length > 1e-4:
                        po0 = po_in_ + want_
                        ld.state["avoid_pt"] = None
                        ratios[kl] = (ld.arm("Right", P0, y0, n0, po0, t), ratios[kl][1])
                self._fa_push[kl] = (t, want_.copy())
            arm_in[kl] = (P0, y0, n0, po0)
        a0, e1 = ld.body.head("RightArm"), ld.body.head("RightForeArm")
        ua = e1 - a0
        if kf in arm_in and ua.length > 1e-4:
            # her left palm on his upper arm's surface, half way down it on the side toward her (round 9: with his
            # hand on her back's surface instead of in it, his arm came away from where her hand was planned, and it
            # hung 5 cm off it; nearer his shoulder, her fingertips reached her own cheek)
            P0, y0, n0, po0 = arm_in[kf]
            un = ua.normalized()
            q = a0 + ua * CLOSED_HAND_ON_ARM
            to = fd.body.head("LeftArm") - q
            to = to - un * to.dot(un)
            if to.length < 1e-6:
                return
            tw = to.normalized()
            Pq = q + tw * (DB.UPPER_ARM_R + DB.SLEEVE_M + 0.002)
            self._hold_pq[kf] = (t, Pq.copy())
            # (lifting off his arm toward her as she lets go, not through it: round 12, 2 cm in on 5.5)
            P1 = P0.lerp(Pq + tw * (0.03 * (1.0 - wf)), wf)
            n1 = n0.lerp(-tw, wf).normalized()
            y1 = y0 - n1 * y0.dot(n1)
            y1 = y1.normalized() if y1.length > 1e-6 else y0
            # (through the hands' low-pass: it follows his arm, which the touch-up above moves; unfiltered, her hand
            # jumped 3 to 5 cm)
            # (filtered in his upper arm's frame, so it rides his arm and only its own motion on the arm is smoothed: in the
            # world, it lagged his arm coming toward her, went into it, and was pushed out in steps of 2 to 4 cm; round 17)
            Ma_ = ld.body.M("RightArm")
            Mi_ = Ma_.inverted()
            hp_ = self._hold_prev.get(kf)
            ql_ = Mi_ @ P1
            if hp_ is not None and 0.0 < t - hp_[0] <= 0.05:
                ql_ = hp_[1].lerp(ql_, 1.0 - math.exp(-(t - hp_[0]) / HAND_TAU_S))
            self._hold_prev[kf] = (t, ql_.copy())
            P1 = Ma_ @ ql_
            BHv_ = (GRIP.get("cup") or {}).get("back_hand") if GRIP is not None else None
            if BHv_ and BHv_.get("her_hand_vmax"):
                # (round 41d: her hand rides his arm as it comes round her, no faster than this: it stepped 7 cm in a frame)
                lp_ = self.__dict__.setdefault("_hold_lastP", {}).get(kf)
                if lp_ is not None and 0.0 < t - lp_[0] <= 0.05:
                    # (low-passed, so it takes its speed up and lets it go: a speed cap left a corner, its own one-frame step)
                    Plp_ = lp_[1].lerp(P1, 1.0 - math.exp(-(t - lp_[0]) / BHv_["her_hand_tau"]))
                    # (its lag given up as her hand leaves his arm, by the hold's weight: let go at once it stepped 5 cm)
                    P1 = P1 + (Plp_ - P1) * wf
                self._hold_lastP[kf] = (t, P1.copy())
            arm_in[kf] = (P1, y1, n1, po0)
            y0, n0 = y1, n1
            fd.state["avoid_pt"] = None
            ratios[kf] = (fd.arm("Left", P1, y0, n0, po0, t), ratios[kf][1])
            # her upper arm kept off his as her hand comes onto it, a small push on her elbow carried from frame to frame
            # and rising slowly (round 13: on 2.8 to 2.95 the two upper arms' lines came within 2 mm. Her arm is folded
            # there, so a larger or planned push swung her elbow 7 to 13 cm in a frame)
            if fd.swv_mode is None:
                pp_ = self._ua_push.get(kf)
                off_ = pp_[1] * CLOSED_PALM_KEEP if pp_ is not None and 0.0 < t - pp_[0] <= 0.05 else Vector()
                if off_.length > 1e-4:
                    ratios[kf] = (fd.arm("Left", P1, y0, n0, po0 + off_, t), ratios[kf][1])
                added_ = 0.0
                for _ in range(4):
                    sa_, ea_ = fd.body.head("LeftArm"), fd.body.head("LeftForeArm")
                    dd_, qa_, qb_ = DB.seg_closest(np.array(sa_), np.array(ea_), np.array(ld.body.head("RightArm")),
                                                   np.array(ld.body.head("RightForeArm")))
                    need_ = CLOSED_UA_MIN_M - dd_
                    if CLOSED_UA_FA_MIN_M > 0 and CLOSED_UA_FA_TAU_S <= 0:
                        # (and off his right forearm under it: on the mesh his forearm went a median 2.4 cm into her
                        # upper arm by her armpit; round 22)
                        df_, qa2_, qb2_ = DB.seg_closest(np.array(sa_), np.array(ea_), np.array(ld.body.head("RightForeArm")),
                                                         np.array(ld.body.head("RightHand")))
                        if CLOSED_UA_FA_MIN_M - df_ > need_:
                            need_, qa_, qb_ = CLOSED_UA_FA_MIN_M - df_, qa2_, qb2_
                    if need_ <= 0.0 or added_ >= CLOSED_UA_RISE_M:
                        break
                    away_ = Vector(qa_) - Vector(qb_)
                    away_ = away_.normalized() if away_.length > 1e-4 else -ld.state["l"]
                    st_ = min(need_ * 6.0 + 0.01, CLOSED_UA_RISE_M - added_)
                    off_ = off_ + away_ * st_
                    added_ += st_
                    ratios[kf] = (fd.arm("Left", P1, y0, n0, po0 + off_, t), ratios[kf][1])
                # (not at the price of her hand in her own face: her arm is folded close to it here)
                for _ in range(3):
                    if off_.length < 1e-4 or fd.own_head_pen("Left") <= 0.0:
                        break
                    off_ = off_ * 0.5
                    ratios[kf] = (fd.arm("Left", P1, y0, n0, po0 + off_, t), ratios[kf][1])
                v_ua_ = self._ua_fa_smooth(kf, fd, ld, P1, y0, n0, po0 + off_, t, ratios) if CLOSED_UA_FA_TAU_S > 0 else Vector()
                self._ua_push[kf] = (t, off_.copy())
                self._ua_fa[kf] = (t, v_ua_.copy(), self._ua_fa_ang.get(kf, (0, 0, 0.0))[2])
            # her palm resting on his upper arm, not in it, as the arms stand after all of the above (what the hold's
            # audit measures), and as she lets go: round 16, 2 cm in at 5.5 of rotation 1's whip, her hand easing back
            # to her own path through his arm
            # (the push carried from frame to frame, easing out, and rising by at most HOLD_HAND_RISE_M a frame: put on
            # and taken off in one frame, the wrist stepped 6 cm)
            off2_ = (self._ua_push.get(kf, (0, Vector()))[1] + self._ua_fa.get(kf, (0, Vector()))[1]) if fd.swv_mode is None \
                else Vector()
            ho_ = self._hand_out.get(kf)
            add_ = ho_[1] * HOLD_HAND_KEEP if ho_ is not None and 0.0 < t - ho_[0] <= 0.05 else Vector()
            if add_.length > 1e-4:
                P1 = P1 + add_
                fd.state["avoid_pt"] = None
                ratios[kf] = (fd.arm("Left", P1, y0, n0, po0 + off2_, t), ratios[kf][1])
            rise_ = 0.0
            for _ in range(3):
                if wf <= 0.0 or rise_ >= HOLD_HAND_RISE_M:
                    break
                pp_ = fd.body.palm_point("Left")
                dd_, qa_, qb_ = DB.seg_closest(np.array(pp_), np.array(pp_), np.array(ld.body.head("RightArm")),
                                               np.array(ld.body.head("RightForeArm")))
                ex_ = DB.UPPER_ARM_R + DB.SLEEVE_M - dd_ - HOLD_HAND_DEEP_M
                if ex_ <= 0.0:
                    break
                nn_ = Vector(qa_) - Vector(qb_)
                nn_ = nn_.normalized() if nn_.length > 1e-6 else tw
                st_ = min(ex_ + 0.002, HOLD_HAND_RISE_M - rise_)
                add_ = add_ + nn_ * st_
                rise_ += st_
                P1 = P1 + nn_ * st_
                fd.state["avoid_pt"] = None
                ratios[kf] = (fd.arm("Left", P1, y0, n0, po0 + off2_, t), ratios[kf][1])
            self._hand_out[kf] = (t, add_.copy())
            pv = self._pt_prev.get(kf)
            if pv is not None:
                self._pt_prev[kf] = (pv[0], P1.copy())

    def _ua_fa_smooth(self, kf, fd, ld, P1, y0, n0, pole0, t, ratios):
        """Her left upper arm eased off his right forearm in the closed hold (round 23, question 80: on the mesh his forearm was a
        median 2.4 cm into her upper arm by her armpit): her elbow turned round her shoulder-to-wrist line by the least angle,
        either way, that keeps her upper arm's line CLOSED_UA_FA_MIN_M off his forearm's, then that angle low-passed in time
        (CLOSED_UA_FA_TAU_S), as his forearm's own push off her back is (`_fa_smooth`). Pushed a frame at a time her elbow
        stepped over 6 cm in 12 frames (round 22); its pole pushed as a vector, her folded arm's elbow flipped 40 cm (round 23).
        Returns the pole offset used (from pole0)."""
        hb = ld.body
        B = fd.body

        def gap():
            return DB.seg_closest(np.array(B.head("LeftArm")), np.array(B.head("LeftForeArm")),
                                  np.array(hb.head("RightForeArm")), np.array(hb.head("RightHand")))[0]
        S_, W_, E_ = B.head("LeftArm"), B.head("LeftHand"), B.head("LeftForeArm")
        ax_ = W_ - S_
        if ax_.length < 1e-4:
            return Vector()
        u_ = ax_.normalized()
        r0_ = (E_ - S_) - u_ * (E_ - S_).dot(u_)
        if r0_.length < 1e-4:
            return Vector()
        r0_.normalize()
        mid_ = S_ + u_ * (0.5 * ax_.length)

        def pole_at(a_):
            return mid_ + (Quaternion(u_, math.radians(a_)) @ r0_) * 0.4

        def offset(a_):
            return pole_at(a_) - pole0 if abs(a_) > 1e-6 else Vector()
        a_need = 0.0
        if CLOSED_UA_FA_MIN_M - gap() > 0.0:
            best_ = None
            for sg_ in (1.0, -1.0):
                for a_ in range(5, int(CLOSED_UA_FA_MAX_DEG) + 1, 5):
                    fd.state["avoid_pt"] = None
                    fd.arm("Left", P1, y0, n0, pole_at(sg_ * a_), t)
                    if gap() >= CLOSED_UA_FA_MIN_M:
                        if best_ is None or a_ < abs(best_):
                            best_ = sg_ * a_
                        break
            a_need = best_ if best_ is not None else 0.0
        prev_ = self._ua_fa.get(kf)
        ap_ = prev_[2] if prev_ is not None and 0.0 < t - prev_[0] <= 0.05 else 0.0
        k_ = 1.0 - math.exp(-(1.0 / self.fps) / CLOSED_UA_FA_TAU_S)
        a_ = ap_ + (a_need - ap_) * k_
        fd.state["avoid_pt"] = None
        v_ = offset(a_) if abs(a_) > 0.05 else Vector()
        ratios[kf] = (fd.arm("Left", P1, y0, n0, pole0 + v_, t), ratios[kf][1])
        self._ua_fa_ang[kf] = (t, v_.copy(), a_)
        return v_

    def _ease_scalar(self, key, t, v, tau):
        """A number low-passed from frame to frame (round 41g)."""
        st = self.__dict__.setdefault("_scal", {})
        pv = st.get(key)
        if pv is not None and 0.0 < t - pv[0] <= 0.05:
            v = pv[1] + (v - pv[1]) * (1.0 - math.exp(-(t - pv[0]) / tau))
        st[key] = (t, v)
        return v

    def _steady(self, key, t, d, c, tau=None):
        """A correction onto a dancer's surface, low-passed in the frame of her chest (SURFACE_TAU_S, or tau), so it rides
        her as she turns and the nearest point stepping between the mesh's faces doesn't reach his hand."""
        R = d.body.M(DB.bn("Spine2")).to_3x3().normalized()
        q = R.inverted() @ c
        pv = self._srf_c.get(key)
        if pv is not None and 0.0 < t - pv[0] <= 0.05:
            q = pv[1].lerp(q, 1.0 - math.exp(-(t - pv[0]) / (SURFACE_TAU_S if tau is None else tau)))
        self._srf_c[key] = (t, q.copy())
        return R @ q

    @staticmethod
    def _round_her(P0, P1, a, fd, left=None):
        """(left = (state, key, t), round 41d: always round her left side, the way his hand comes to her back: near 180 degrees apart the nearer
        way round changed sides between two frames and his hand jumped 12 cm) The point a (0..1) of the way from P0 to P1 going round the dancer fd's torso axis (angle and distance about
        it, and height, blended), not straight through her."""
        a0, a1 = fd.body.head("Hips"), fd.body.head("Neck")
        ax = a1 - a0

        def foot(X):
            u_ = max(0.0, min(1.0, (X - a0).dot(ax) / max(ax.length_squared, 1e-9)))
            q_ = a0 + ax * u_
            return q_, Vector((X.x - q_.x, X.y - q_.y, 0.0))
        q0, d0 = foot(P0)
        q1, d1 = foot(P1)
        if d0.length < 0.03 or d1.length < 0.03:
            return P0.lerp(P1, a)
        ang = math.atan2(d0.x * d1.y - d0.y * d1.x, d0.dot(d1))
        if left is not None:
            # (always round her left, and kept on the turn it was on from frame to frame)
            if left[0].get(left[1]) is not None and 0.0 < left[2] - left[0][left[1]][0] <= 0.05:
                ang += 2.0 * math.pi * round((left[0][left[1]][1] - ang) / (2.0 * math.pi))
            elif ang < -0.6:
                ang += 2.0 * math.pi
            left[0][left[1]] = (left[2], ang)
        ca, sa = math.cos(ang * a), math.sin(ang * a)
        dn = d0.normalized()
        dr = Vector((ca * dn.x - sa * dn.y, sa * dn.x + ca * dn.y, 0.0)) * (d0.length + (d1.length - d0.length) * a)
        qq = q0.lerp(q1, a)
        return Vector((qq.x + dr.x, qq.y + dr.y, P0.z + (P1.z - P0.z) * a))

    def _surface(self, name, P, bones):
        """The nearest point of the dancer's body surface (the meshes at rest riding their bones) to P among the given
        parts, and its outward normal: (point, normal), or None."""
        parts = self._parts_cache.get(name)
        if parts is None:
            d = self.dancers[name]
            parts = self._parts_cache[name] = DB.body_parts(d.coll, d.body)
        body = self.dancers[name].body
        best = None
        for pt in parts:
            if pt.name not in bones:
                continue
            M = body.M(pt.bone)
            q_ = M.inverted() @ P
            loc, nrm, _, dd = pt.bvh.find_nearest(q_, 0.6)
            if loc is None:
                continue
            # the normal outward from her spine (some faces' normals point in), and the point outside if it is in
            ax0, ax1 = Vector((0.0, 0.0, 0.0)), Vector((0.0, body.len[DB.bn(pt.bone)], 0.0))
            u_ = max(0.0, min(1.0, (loc - ax0).dot(ax1 - ax0) / max((ax1 - ax0).length_squared, 1e-9)))
            if (loc - ax0.lerp(ax1, u_)).dot(nrm) < 0:
                nrm = -nrm
            if best is None or dd < best[2]:
                best = (M @ loc, (M.to_3x3() @ nrm).normalized(), dd)
        return None if best is None else (best[0], best[1])

    def _mesh_surface(self, fd, t, P, r, k=8, fit="lsq"):
        """Her clothes as they are in this frame's pose (round 41e): the point of them nearest P and the normal of the plane
        through the points nearest a ring of k points r round it, away from her spine; None where there are none."""
        trees = self._mesh_trees(fd, t)
        if not trees:
            return None

        def near(q):
            best = None
            for bv, mw, mi in trees:
                r_ = bv.find_nearest(q, 0.30)
                if r_ is None or r_[0] is None:
                    continue
                d_ = (r_[0] - q).length
                if best is None or d_ < best[0]:
                    best = (d_, r_[0], r_[1].normalized())
            return best
        if fit == "ray":
            # (round 41f: the back's height field behind her, by rays straight ahead in her chest's frame, at the hand's place and round
            # it: the nearest point went to her side's and the plane with it, 40 degrees in a frame, from 11 cm out)
            o9_, l9_, f9_ = _chest_frame(fd)
            x0_, z0_ = (P - o9_).dot(l9_), P.z
            ed_ = (((GRIP or {}).get("cup") or {}).get("back_hand") or {}).get("edge_m")
            if ed_ and getattr(self, "_edge_on", True):
                # (no further out than her own back is wide there, edge_m in from where it ends: past it the plane is drawn out
                # behind her, and the palm stood 4 cm off a slim figure; round 41g)
                def on_(x_):
                    for dz_ in (-0.5, 0.0, 0.5):
                        q_ = Vector((o9_.x, o9_.y, 0.0)) + l9_ * x_ - f9_ * 0.6 + Vector((0.0, 0.0, z0_ + dz_ * r))
                        if not any(bv.ray_cast(q_, f9_, 0.6 + 0.02)[0] is not None for bv, mw, mi in trees):
                            return False
                    return True
                for _ in range(12):
                    if on_(x0_ + ed_):
                        break
                    x0_ -= 0.005
            A_, B_ = [], []
            for dx_ in (-1.0, -0.5, 0.0, 0.5, 1.0):
                for dz_ in (-1.0, -0.5, 0.0, 0.5, 1.0):
                    q_ = Vector((o9_.x, o9_.y, 0.0)) + l9_ * (x0_ + dx_ * r) - f9_ * 0.6 + Vector((0.0, 0.0, z0_ + dz_ * r))
                    best = None
                    for bv, mw, mi in trees:
                        h_ = bv.ray_cast(q_, f9_, 0.9)
                        if h_[0] is not None and (best is None or h_[3] < best):
                            best = h_[3]
                    if best is not None:
                        A_.append((1.0, dx_ * r, dz_ * r))
                        B_.append(best - 0.6)
            if len(A_) < 8:
                return None
            A_, B_ = np.array(A_), np.array(B_)
            for _ in range(2):
                cf_ = np.linalg.lstsq(A_, B_, rcond=None)[0]
                res_ = np.abs(A_ @ cf_ - B_)
                keep_ = res_ <= max(0.012, np.percentile(res_, 85))
                A_, B_ = A_[keep_], B_[keep_]
            a_, b_, c_ = [float(v) for v in cf_]
            tx_ = l9_ + f9_ * b_
            tz_ = Vector((0.0, 0.0, 1.0)) + f9_ * c_
            n_ = tx_.cross(tz_).normalized()
            if n_.dot(f9_) > 0:
                n_ = -n_
            return (Vector((o9_.x, o9_.y, 0.0)) + l9_ * x0_ + f9_ * a_ + Vector((0.0, 0.0, z0_)), n_)
        n0 = near(P)
        if n0 is None:
            return None
        c0, nm = n0[1], n0[2]
        ax_ = fd.body.head("Spine1")
        out_ = Vector((c0.x - ax_.x, c0.y - ax_.y, 0.0))
        if nm.dot(out_) < 0:
            nm = -nm
        t1 = nm.cross(Vector((0.0, 0.0, 1.0)))
        if t1.length < 1e-4:
            return (c0, nm)
        t1.normalize()
        t2 = nm.cross(t1)
        if fit == "ring":
            pts = []
            for i in range(k):
                a_ = 2.0 * math.pi * i / k
                q_ = near(c0 + (t1 * math.cos(a_) + t2 * math.sin(a_)) * r)
                if q_ is None:
                    return (c0, nm)
                pts.append(q_[1])
            n_ = Vector((0.0, 0.0, 0.0))
            for i in range(k):
                n_ = n_ + (pts[i] - c0).cross(pts[(i + 1) % k] - c0)
            if n_.length < 1e-9:
                return (c0, nm)
            n_ = n_.normalized()
            if n_.dot(nm) < 0:
                n_ = -n_
            # (the hand's middle on the ring's level, not in a fold's bottom or on its crest)
            m_ = sum(((q - c0).dot(n_) for q in pts), 0.0) / len(pts)
            return (c0 + n_ * m_ * 0.5, n_)
        # (the plane by least squares through the points nearest two rings and the middle, those off it by more than 2 cm left out)
        pts = [np.array(c0)]
        for rr_, kk_ in ((r * 0.5, 6), (r, 10)):
            for i in range(kk_):
                a_ = 2.0 * math.pi * (i + 0.5) / kk_
                q_ = near(c0 + (t1 * math.cos(a_) + t2 * math.sin(a_)) * rr_)
                if q_ is not None:
                    pts.append(np.array(q_[1]))
        X_ = np.array(pts)
        for _ in range(2):
            m_ = X_.mean(0)
            vt_ = np.linalg.svd(X_ - m_)[2]
            n_ = vt_[2]
            res_ = np.abs((X_ - m_) @ n_)
            X_ = X_[res_ <= max(0.02, np.percentile(res_, 80))]
        n_ = Vector(tuple(n_))
        if n_.dot(nm) < 0:
            n_ = -n_
        m_ = Vector(tuple(m_))
        # (the palm's place on that plane, under where it was asked)
        c1 = P + n_ * ((m_ - P).dot(n_))
        return (c1, n_)

    def _outline(self, fd, t, z, dirn):
        """Her torso's outline (round 41f): how far from her spine's axis her clothes are at height z along dirn (m), or None."""
        trees = self._mesh_trees(fd, t)
        if not trees:
            return None
        a0, a1 = fd.body.head("Hips"), fd.body.head("Neck")
        u_ = max(0.0, min(1.0, (z - a0.z) / max(a1.z - a0.z, 1e-6)))
        q_ = a0 + (a1 - a0) * u_
        o_ = Vector((q_.x, q_.y, z)) + dirn * 0.7
        best = None
        for bv, mw, mi in trees:
            h_ = bv.ray_cast(o_, -dirn, 0.7)
            if h_[0] is not None and (best is None or h_[3] < best):
                best = h_[3]
        return None if best is None else 0.7 - best

    def _mesh_trees(self, fd, t):
        """Her torso's clothes as they are in this frame's pose, as trees in the world (round 41e/f; one a frame a dancer)."""
        key_ = (fd.name, round(t * self.fps))
        c_ = self.__dict__.setdefault("_mesh_c", {})
        if c_.get("key") != key_:
            from mathutils.bvhtree import BVHTree
            rig = fd.rig
            for b, m in fd.body.basis.items():
                pb = rig.pose.bones.get(b)
                if pb is None or ("Finger" in b):
                    continue
                if not any(x in b for x in ("Hips", "Spine", "Neck", "Head", "Shoulder", "Arm", "Leg")):
                    continue
                pb.rotation_mode = "QUATERNION"
                pb.rotation_quaternion = m.to_quaternion()
                if b.endswith("Hips"):
                    pb.location = m.translation
            bpy.context.view_layer.update()
            dg = bpy.context.evaluated_depsgraph_get()
            tr_ = []
            for o in fd.coll.objects:
                if o.type != "MESH" or o.hide_render or "hair" in o.name.lower() or \
                        any(m_ is not None and ".body" in m_.name for m_ in o.data.materials) or \
                        any(q_ in o.name.lower() for q_ in ("shoe", "boot", "eye", "brow", "lash")):
                    continue
                # (her torso's cloth only: a sleeve's was nearest where her arm hung by her side; round 41f)
                po_ = self.__dict__.setdefault("_cloth_polys", {}).get(o.name)
                if po_ is None:
                    gi_ = {g.index: g.name[len(DB.P):] for g in o.vertex_groups if g.name.startswith(DB.P)}
                    dom_ = []
                    for v in o.data.vertices:
                        gg_ = [g for g in v.groups if g.group in gi_]
                        dom_.append(gi_[max(gg_, key=lambda g: g.weight).group] if gg_ else "")
                    ok_ = [x in ("Hips", "Spine", "Spine1", "Spine2") for x in dom_]
                    po_ = [tuple(p.vertices) for p in o.data.polygons if all(ok_[i] for i in p.vertices)]
                    self._cloth_polys[o.name] = po_
                if not po_:
                    continue
                e_ = o.evaluated_get(dg)
                me_ = e_.to_mesh()
                if len(me_.vertices) != len(o.data.vertices):
                    e_.to_mesh_clear()
                    continue
                co_ = np.empty(len(me_.vertices) * 3)
                me_.vertices.foreach_get("co", co_)
                M_ = np.array(o.matrix_world)
                co_ = co_.reshape(-1, 3) @ M_[:3, :3].T + M_[:3, 3]
                e_.to_mesh_clear()
                tr_.append((BVHTree.FromPolygons(co_.tolist(), po_), Matrix.Identity(4), Matrix.Identity(4)))
            c_["key"], c_["trees"] = key_, tr_
        return c_["trees"]

    def _surface_fit(self, name, srf, bones, r, k=8):
        """The surface's normal over a hand's width round a surface point (point, normal) (round 41e): the plane through the points
        of the surface nearest a ring of k points r away, so the palm lies flat on the cloth's shape, not on one face of it."""
        c0, n0 = srf
        t1 = n0.cross(Vector((0.0, 0.0, 1.0)))
        if t1.length < 1e-4:
            return n0
        t1.normalize()
        t2 = n0.cross(t1)
        pts = []
        for i in range(k):
            a_ = 2.0 * math.pi * i / k
            q_ = self._surface(name, c0 + (t1 * math.cos(a_) + t2 * math.sin(a_)) * r, bones)
            if q_ is None:
                return n0
            pts.append(q_[0])
        c_ = c0.copy()
        n_ = Vector((0.0, 0.0, 0.0))
        for i in range(k):
            n_ = n_ + (pts[i] - c_).cross(pts[(i + 1) % k] - c_)
        if n_.length < 1e-9:
            return n0
        n_ = n_.normalized()
        return n_ if n_.dot(n0) > 0 else -n_

    def _partner_of(self, name, t):
        """The dance partner at t (hands joined or not) and how much (as _dancing_with), or (None, 0)."""
        best = (None, 0.0)
        for nm, tr in self.plan.tracks.items():
            if tr.role != "follow":
                continue
            for p_ in getattr(tr, "partners", []):
                if (nm == name or p_[2] == name) and p_[0] - 0.4 <= t < p_[1] + 0.4:
                    w_ = DS.smoother((t - p_[0] + 0.4) / 0.8) * DS.smoother((p_[1] + 0.4 - t) / 0.8)
                    if w_ > best[1]:
                        best = (p_[2] if nm == name else nm, w_)
        return best

    @staticmethod
    def _turn_dir(a, b, w, via):
        """The direction w of the way from a to b, turning at an even rate (through `via` when they are nearly
        opposite)."""
        a = a.normalized() if a.length > 1e-9 else via.normalized()
        b = b.normalized() if b.length > 1e-9 else a
        dot = max(-1.0, min(1.0, a.dot(b)))
        if dot > 0.9995:
            return a.lerp(b, w).normalized()
        ang = math.acos(dot)
        if dot < -0.95:
            v = via - a * via.dot(a)
            if v.length < 1e-6:
                v = a.orthogonal()
            v.normalize()
            return (a * math.cos(ang * w) + v * math.sin(ang * w)).normalized()
        sa = math.sin(ang)
        return (a * (math.sin((1 - w) * ang) / sa) + b * (math.sin(w * ang) / sa)).normalized()

    @staticmethod
    def _pose_w(curve, t, half=0.45, n=9):
        """A link weight for posing: the plan's weight averaged over t +- half (s), so a hand reaches before it takes
        and lets go unhurried (the physics keeps the plan's weight; human interventions 12)."""
        return float(np.mean(curve.sample(np.linspace(t - half, t + half, n))[:, 0]))

    @staticmethod
    def _raised_reach(C, Sl, Rl, Sf, Rf, k):
        """The point nearest C (moving it across the floor, not down) within both shoulders' reach (k x arm length) at
        C's height, kept softly 2 cm under the highest height the two arms meet at (found by bisection, so it changes
        smoothly from frame to frame): the nearest point of the two reach discs' intersection there (exact: C itself,
        its projection onto one disc, or a corner where the two circles cross); None when the two arms can't meet at
        any height (the caller takes the reaches a little long near the full stretch, so that is rare). Returns
        (point, margin): how far the two reaches overlap at best (m)."""
        d = math.hypot(Sf.x - Sl.x, Sf.y - Sl.y)

        def radii(z):
            rl, rf = (k * Rl) ** 2 - (z - Sl.z) ** 2, (k * Rf) ** 2 - (z - Sf.z) ** 2
            return (math.sqrt(rl) if rl > 0 else -1.0), (math.sqrt(rf) if rf > 0 else -1.0)

        def meets(z):
            rl, rf = radii(z)
            return rl > 0 and rf > 0 and d <= rl + rf - 1e-4
        # the highest height the two arms meet at (bisection from near the shoulders, where the discs are widest
        # together, up to the higher arm's top)
        zlo = min(Sl.z, Sf.z) - 0.1
        ztop = max(Sl.z + k * Rl, Sf.z + k * Rf)
        if not meets(zlo):
            zs = [zlo + (ztop - zlo) * i / 40 for i in range(41)]
            ok = [zz for zz in zs if meets(zz)]
            if not ok:
                return None
            zlo = max(ok)
        lo, hi = zlo, ztop
        for _ in range(30):
            mid = 0.5 * (lo + hi)
            if meets(mid):
                lo = mid
            else:
                hi = mid
        # C's height, but softly kept 2 cm under that highest height: near the top the two discs' overlap is a sliver
        # whose place across the floor swings with each centimetre of height (the tuck's raised hand moved 9 cm
        # sideways in two frames there, round 6)
        cap, sk = lo - 0.02, 0.015
        x_ = (cap - C.z) / sk
        z = cap - sk * ((x_ + math.log1p(math.exp(-x_))) if x_ > 0 else math.log1p(math.exp(x_)))
        z = min(z, lo)
        rl, rf = radii(z)
        dx, dy = Sf.x - Sl.x, Sf.y - Sl.y

        def inside(x, y):
            return math.hypot(x - Sl.x, y - Sl.y) <= rl + 1e-6 and math.hypot(x - Sf.x, y - Sf.y) <= rf + 1e-6
        # how far within reach of each other the two arms are at best (near the shoulders' height): continuous as
        # the partners come and go, unlike the overlap at the height found
        zb = (Sl.z * Rf + Sf.z * Rl) / (Rl + Rf)
        rlb, rfb = radii(zb)
        margin = rlb + rfb - d
        if inside(C.x, C.y):
            return Vector((C.x, C.y, z)), margin
        cands = []
        for (sx, sy, rr) in ((Sl.x, Sl.y, rl), (Sf.x, Sf.y, rf)):
            ex, ey = C.x - sx, C.y - sy
            en = math.hypot(ex, ey)
            if en > 1e-9:
                px, py = sx + ex * rr / en, sy + ey * rr / en
                if inside(px, py):
                    cands.append((px, py))
        if d > 1e-9 and d >= abs(rl - rf):
            a_ = (rl * rl - rf * rf + d * d) / (2 * d)
            hh = math.sqrt(max(rl * rl - a_ * a_, 0.0))
            mx, my = Sl.x + a_ * dx / d, Sl.y + a_ * dy / d
            cands += [(mx - hh * dy / d, my + hh * dx / d), (mx + hh * dy / d, my - hh * dx / d)]
        elif d < abs(rl - rf):
            sx, sy, rr = (Sl.x, Sl.y, rl) if rl < rf else (Sf.x, Sf.y, rf)
            ex, ey = C.x - sx, C.y - sy
            en = max(math.hypot(ex, ey), 1e-9)
            cands.append((sx + ex * rr / en, sy + ey * rr / en))
        if not cands:
            return None
        x, y = min(cands, key=lambda q: math.hypot(q[0] - C.x, q[1] - C.y))
        return Vector((x, y, z)), margin

    # the whole span ---------------------------------------------------------
    def _raise_kind(self, L, t):
        """What a joined hand's raise at t is for (round 39; decisions 118): "uap" (the underarm pass: its arch carried over
        her), "tuck" (the tuck turn: raised all the way, no arch), or "other" (a hand raised part way, the free spin's);
        None where the hand isn't raised. From the link's own raise and arch over each raise."""
        tab = self.__dict__.setdefault("_rkind", {})
        iv = tab.get(id(L))
        if iv is None:
            t0_, t1_ = (self._all_frames[0] - 180) / self.fps, (self._all_frames[-1] + 180) / self.fps
            ts_ = np.arange(t0_, t1_, 1.0 / 60.0)
            rr_ = np.array([float(L.r(x)[0]) for x in ts_])
            ar_ = np.array([float(L.ar(x)[0]) for x in ts_])
            iv, i = [], 0
            while i < len(ts_):
                if rr_[i] > 1e-3:
                    j = i
                    while j + 1 < len(ts_) and rr_[j + 1] > 1e-3:
                        j += 1
                    iv.append((ts_[i] - 0.02, ts_[j] + 0.02, "uap" if ar_[i:j + 1].max() > 0.5 else ("tuck" if rr_[i:j + 1].max() > 0.9 or self._fs else "other")))
                    i = j + 1
                else:
                    i += 1
            tab[id(L)] = iv
        for a_, b_, k_ in iv:
            if a_ <= t <= b_:
                return k_
        return None

    def solve(self, checks=True, contacts=True, log_every=60):
        t_start = time.time()
        D = self.dancers
        R = self.report
        R.update(frames=len(self.frames), people=len(D), skate=[], land=[], palms={}, stretch={}, wrist={},
                 contact={}, capsule={}, clearance=[])
        prev = {}
        parts = {}
        if contacts:
            for name, d in D.items():
                parts[name] = DB.body_parts(d.coll, d.body)
        kp = {name: [] for name in D}
        # (a few frames ahead of the span, so its first frames have something to follow: round 13)
        lead_ = list(range(max(0, self.frames[0] - LEAD_IN_FRAMES), self.frames[0]))
        self._all_frames = lead_ + list(self.frames)
        self._plan_knees()
        self._plan_elbows()
        if GRIP is not None and GRIP.get("lookahead"):
            self._grip_raw, self._grip_plan, self._grip_recording = {}, None, True
            for f in self._all_frames:
                self.solve_frame(f / self.fps)
            self._grip_recording = False
            grip_plan(self)
            if GRIP["lookahead"].get("second_pass"):
                # (and once more on the plan: her fingers' curls as they come out, smoothed over five frames, and what's left
                # of her hand in his chest added to the push off it)
                self._grip_raw2 = {}
                touch_ = bool(GRIP["seat"].get("touch"))
                self._grip_touch = {}
                self._grip_touch_raw = {} if touch_ else None
                for f in self._all_frames:
                    self.solve_frame(f / self.fps)
                grip_plan2(self)
                if touch_:
                    grip_touch(self)
                self._grip_raw2 = None
            if GRIP.get("arms"):
                # (round 41: the arms recorded in the last of these passes, on the hands as they'll be, not in the first: their
                # wrists still moved by the passes after it, and an elbow's planned place left a kink)
                np_ = int(GRIP["lookahead"].get("uap_passes", 1))
                late_ = bool(GRIP["arms"].get("late")) and np_ > 0
                b8_ = self.grid.beat_at(self.frames[0] / self.fps)
                late_ = late_ and not any(x0 <= b8_ < x1 for x0, x1 in GRIP["arms"].get("late_skip_b", []))     # (a span that begins there keeps the first record)
                self._grip_raw3, self._arms_plan, self._grip_raw3u = (None if late_ else {}), None, {}
                self._grip_touch_raw = {} if GRIP["seat"].get("touch") else None
                self._grip_low3 = {} if GRIP["cup"].get("low_contact") else None
                for f in self._all_frames:
                    self.solve_frame(f / self.fps)
                if not late_:
                    arms_plan(self)
                if GRIP["seat"].get("touch"):
                    grip_touch(self)
                if self._grip_low3:
                    for key_, fr_l in self._grip_low3.items():
                        self._grip_plan[key_] = _low_paths(self, fr_l)
                self._grip_low3 = None
                grip_plan3(self, "fine3")
                self._grip_raw3 = self._grip_raw3u = None
                for ip_ in range(np_):
                    self._grip_raw3u = {}
                    if late_ and ip_ == np_ - 1:
                        self._grip_raw3 = {}
                    self._grip_touch_raw = {} if GRIP["seat"].get("touch") else None
                    for f in self._all_frames:
                        self.solve_frame(f / self.fps)
                    grip_plan3(self, "fine4")
                    if GRIP["seat"].get("touch"):
                        grip_touch(self)
                    if late_ and ip_ == np_ - 1:
                        arms_plan(self)
                        self._grip_raw3 = None
                    self._grip_raw3u = None
        self._grip_touch_raw = None
        self._mesh_hold = True      # (round 41e: the hold's palm on her clothes as they are, in this pass only)
        for f in lead_:
            self.solve_frame(f / self.fps)
        landed = {}
        foot_hist = {name: {"Left": [], "Right": []} for name in D}
        for i, f in enumerate(self.frames):
            t = f / self.fps
            conn, ratios, partner = self.solve_frame(t)
            for name, d in D.items():
                d.rec.add()
                dr = d.state.get("hip_drop", 0.0)
                if checks and dr > R.setdefault("hip_drop", {}).get(name, (0.0, 0))[0]:
                    R["hip_drop"][name] = (round(dr, 3), f)
                kp[name].append(np.concatenate(DB.keypoints(d.body, d.dims)))
            if not checks:
                continue
            # feet: planted speed (ankle and ball) and landing frames
            for name, d in D.items():
                for s in ("Left", "Right"):
                    planted, key, _ = d.state["feet"][s]
                    ank = d.body.head(f"{s}Foot")
                    ball = d.body.head(f"{s}ToeBase")
                    if getattr(key, "pivot", False) or getattr(key, "toe", False):
                        # a pivot turns on the ball's contact with the floor, and a toe-off lifts the heel about it (the
                        # toe bone's head sits above it)
                        Rr = d.body.M(f"{s}Foot").to_3x3() @ d.body.rest[DB.bn(f"{s}Foot")].to_3x3().inverted()
                        ball = ball - Rr @ Vector((0.0, 0.0, d.body.rest[DB.bn(f"{s}ToeBase")].translation.z))
                    foot_hist[name][s].append((f, planted, id(key), key, ank.copy(), ball.copy()))
            # hands at the connection
            for L, w in conn:
                if w < 0.999 or L.kind == "closed":
                    continue
                ld, fd = D[L.lead], D[L.follow]
                dist = (ld.body.palm_point(L.lside) - fd.body.palm_point(L.fside)).length
                R["palms"].setdefault(f"{L.lead}:{L.lside}/{L.follow}:{L.fside}", []).append((f, dist))
            for (name, s), (r, w) in ratios.items():
                if w > 0.5 and r > self.cfg["body"]["arm_reach"]:
                    R["stretch"].setdefault(name, []).append((f, s, round(r, 3)))
                fl, dv, rl = D[name].body.wrist_angles(s)
                W = R["wrist"].setdefault(name, [0.0, 0.0, 0.0, 0.0, 0])
                W[0] = max(W[0], fl)
                W[1] = max(W[1], -fl)
                W[2] = max(W[2], dv)
                W[3] = max(W[3], -dv)
                lim = DB.WRIST
                if fl > lim["flex"] + 2 or -fl > lim["ext"] + 2 or dv > lim["rad"] + 2 or -dv > lim["uln"] + 2:
                    W[4] += 1
            # (each dancer's chest axes, for the shoulders' range: the rest shoulder line and hips-to-neck axis carried by
            # the Spine2 bone; round 17)
            for name_, d_ in D.items():
                cl_ = getattr(d_, "_chest_local", None)
                if cl_ is None:
                    rs_ = d_.body.rest
                    hd_ = lambda b_: rs_[DB.bn(b_)].translation
                    rt_ = (hd_("RightArm") - hd_("LeftArm")).normalized()
                    up_ = hd_("Neck") - hd_("Hips")
                    up_ = (up_ - rt_ * up_.dot(rt_)).normalized()
                    R0_ = rs_[DB.bn("Spine2")].to_3x3().normalized().inverted()
                    cl_ = d_._chest_local = [R0_ @ up_, R0_ @ rt_, R0_ @ up_.cross(rt_)]
                R3_ = d_.body.M("Spine2").to_3x3().normalized()
                R.setdefault("chest", {}).setdefault(name_, []).append([tuple(R3_ @ v_) for v_ in cl_])
            # the whip's hold (round 17, human interventions 18): the chests' gap (each chest's surface against the other's,
            # - inside), pelvis to pelvis, and each one's lean back from the other (neck over hips, along the line between)
            for pr_, cw_ in (self._whip_pairs or {}).items():
                if pr_[0] not in D or pr_[1] not in D or self._pose_w(cw_, t, half=0.0, n=1) < 0.5:
                    continue
                ld_, fd_ = D[pr_[0]], D[pr_[1]]
                pa_ = [x for x in self._parts_of(pr_[1]) if x.name in ("Spine1", "Spine2")]
                pb_ = [x for x in self._parts_of(pr_[0]) if x.name in ("Spine1", "Spine2")]
                g_ = min(self._surface_gap(fd_, pa_, ld_, pb_), self._surface_gap(ld_, pb_, fd_, pa_))
                ph_, pl_ = fd_.body.head("Hips"), ld_.body.head("Hips")
                ax_ = Vector((ph_.x - pl_.x, ph_.y - pl_.y, 0.0))
                pp_ = ax_.length
                ax_ = ax_.normalized() if pp_ > 1e-6 else Vector((1.0, 0.0, 0.0))
                vf_, vl_ = fd_.body.head("Neck") - ph_, ld_.body.head("Neck") - pl_
                lf_ = math.degrees(math.atan2(Vector((vf_.x, vf_.y, 0.0)).dot(ax_), vf_.z))
                ll_ = math.degrees(math.atan2(-Vector((vl_.x, vl_.y, 0.0)).dot(ax_), vl_.z))
                R.setdefault("hold", []).append((int(f), pr_[0], pr_[1], round(g_, 4), round(pp_, 3), round(lf_, 1), round(ll_, 1)))
            if contacts:
                self._contacts(f, parts, partner)
                self._own_legs(f)
            if i % log_every == 0:
                print(f"DANCE solve {i + 1}/{len(self.frames)} frame {f} ({time.time() - t_start:.1f} s)", flush=True)
        for name, d in D.items():
            d.rec.write(self.frames)
        self.kp = {name: np.array(v, np.float32) for name, v in kp.items()}
        if checks:
            self._feet_report(foot_hist)
        R["solve_s"] = round(time.time() - t_start, 1)
        return R

    def _contacts(self, f, parts, partner):
        """Hands and forearms against the dancer's own torso, head and thighs and the partner's (meshes riding their
        bones), and every limb capsule against the partner's; between couples the closest torsos."""
        D, R = self.dancers, self.report
        done = set()
        for name, d in D.items():
            pn = partner.get(name)
            for s in ("Left", "Right"):
                sph = DB.arm_spheres(d.body, s)
                hits = DB.sphere_hits(sph, parts[name], d.body)
                for pt, (pen, kind) in hits.items():
                    if pen > 0.02:
                        R.setdefault("contact_list", []).append((round(pen, 3), name, s, kind, f"own {pt}", f))
                    if pt == "Head" and pen > DB.CLIP:
                        R.setdefault("contact_detail", []).append(
                            (f, f"own head ({kind})", round(float(pen), 4), f"{name} {s} {kind}"))
                    if pt == "Head" and pen > R.get("own_head_closest", (-9.0, ""))[0]:
                        R["own_head_closest"] = (round(float(pen), 4), f"{name} {s} {kind} frame {f}")
                    T = R["contact"].setdefault(f"own {pt}", {"n": 0, "clip": 0, "max": 0.0, "at": ""})
                    T["n"] += 1
                    if pen > DB.CLIP:
                        T["clip"] += 1
                    if pen > T["max"]:
                        T["max"], T["at"] = round(pen, 4), f"{name} {s} {kind} frame {f}"
                if pn and (name, s) in self.closed_hands:
                    # the whip's closed position, held on purpose: his right hand on her back, her left on his right
                    # upper arm; how deep in (+) or clear (-) of the surface it rests (round 9)
                    if d.role == "lead":
                        for grp, lab in ((("palm", "finger"), "hand"), (("forearm",), "forearm")):
                            hits = DB.sphere_hits([x for x in sph if x[2] in grp], parts[pn], D[pn].body)
                            if hits:
                                pen, kind = max(hits.values(), key=lambda x: x[0])
                            else:
                                pen, kind = -0.05, "none within 3 cm"
                            R.setdefault("contact_detail", []).append(
                                (f, f"held: his right {lab} on her back", round(float(pen), 4),
                                 f"{name} {kind} -> {pn}"))
                        # (and his right forearm against her left upper arm's mesh, sleeve and all, with where along her
                        # arm the deepest is, 0 at her shoulder to 1 at her elbow: the capsules there read 8 cm, their two
                        # radii, in every round since 19; round 22)
                        ua_ = self._uarm_parts.get(pn)
                        if ua_ is None:
                            ua_ = self._uarm_parts[pn] = DB.body_parts(D[pn].coll, D[pn].body, {"LeftArm": "LeftArm"})
                        fs_ = [x for x in sph if x[2] == "forearm"]
                        best_ = (-0.05, None)
                        for sp_ in fs_:
                            h_ = DB.sphere_hits([sp_], ua_, D[pn].body)
                            if h_:
                                pv_ = max(v_[0] for v_ in h_.values())
                                if pv_ > best_[0]:
                                    best_ = (pv_, sp_[0])
                        where_, third_ = "none within 3 cm", None
                        if best_[1] is not None:
                            a0_, a1_ = D[pn].body.head("LeftArm"), D[pn].body.head("LeftForeArm")
                            ax_ = a1_ - a0_
                            u_ = (Vector(best_[1]) - a0_).dot(ax_) / max(ax_.length_squared, 1e-9)
                            where_ = f"at {u_:.2f} of her upper arm"
                            third_ = "her armpit's third" if u_ < 1 / 3 else ("its middle third" if u_ < 2 / 3 else "her elbow's third")
                        R.setdefault("contact_detail", []).append(
                            (f, "held: his right forearm on her left upper arm", round(float(best_[0]), 4),
                             f"{name} forearm -> {pn} {where_}"))
                        if third_ is not None and best_[0] > 0.0:
                            R.setdefault("contact_detail", []).append(
                                (f, f"held: his right forearm on her left upper arm, {third_}", round(float(best_[0]), 4),
                                 f"{name} forearm -> {pn} {where_}"))
                    else:
                        pb_ = D[pn].body
                        a0_, a1_ = pb_.head("RightArm"), pb_.head("RightForeArm")
                        pp_ = d.body.palm_point(s)
                        dd_ = DB.seg_dist(np.array(pp_), np.array(pp_), np.array(a0_), np.array(a1_))
                        # (and where along his upper arm her palm is, 0 at his shoulder joint to 1 at his elbow, by thirds: the
                        # close-ups showed it by his collar as the hold formed; round 23)
                        ax_ = a1_ - a0_
                        u_ = (pp_ - a0_).dot(ax_) / max(ax_.length_squared, 1e-9)
                        third_ = "his shoulder's third" if u_ < 1 / 3 else ("its middle third" if u_ < 2 / 3 else "his elbow's third")
                        R.setdefault("contact_detail", []).append(
                            (f, "held: her left hand on his upper arm",
                             round(float(DB.UPPER_ARM_R + DB.SLEEVE_M - dd_), 4), f"{name} palm -> {pn} at {u_:.2f} of it"))
                        R.setdefault("contact_detail", []).append(
                            (f, f"held: her left hand on his upper arm, {third_}",
                             round(float(DB.UPPER_ARM_R + DB.SLEEVE_M - dd_), 4), f"{name} palm -> {pn} at {u_:.2f} of it"))
                if pn and (name, s) not in self.closed_hands:
                    hits = DB.sphere_hits(sph, parts[pn], D[pn].body)
                    for pt, (pen, kind) in hits.items():
                        if pen > DB.CLIP:
                            R.setdefault("contact_detail", []).append(
                                (f, f"partner {pt} ({kind})", round(float(pen), 4), f"{name} {s} {kind} -> {pn}"))
                        T = R["contact"].setdefault(f"partner {pt}", {"n": 0, "clip": 0, "max": 0.0, "at": ""})
                        T["n"] += 1
                        if pen > DB.CLIP:
                            T["clip"] += 1
                        if pen > T["max"]:
                            T["max"], T["at"] = round(pen, 4), f"{name} {s} {kind} -> {pn} frame {f}"
            if pn and (pn, name) not in done:
                done.add((name, pn))
                ca = DB.capsules(d.body, d.dims)
                cb = DB.capsules(D[pn].body, D[pn].dims)
                for ka, (a0, a1, ra) in ca.items():
                    for kb, (b0, b1, rb) in cb.items():
                        # the connected forearms meet at the hands by design
                        if "ForeArm" in ka and "ForeArm" in kb:
                            continue
                        dist = DB.seg_dist(np.array(a0), np.array(a1), np.array(b0), np.array(b1))
                        pen = ra + rb - dist
                        key = "/".join(sorted((ka.replace("Left", "").replace("Right", ""),
                                               kb.replace("Left", "").replace("Right", ""))))
                        T = R["capsule"].setdefault(key, {"n": 0, "over": 0, "max": -9.0, "at": ""})
                        T["n"] += 1
                        if pen > 0.01:
                            T["over"] += 1
                            hold_ = " (in the whip's closed hold)" if any(
                                (x, sd) in self.closed_hands for x in (name, pn) for sd in ("Left", "Right")) else ""
                            R.setdefault("contact_detail", []).append(
                                (f, f"capsules {key}{hold_}", round(float(pen), 4), f"{name} {ka} / {pn} {kb}"))
                        if pen > T["max"]:
                            T["max"], T["at"] = round(pen, 4), f"{name} {ka} / {pn} {kb} frame {f}"
        # between couples: torso-to-torso clearance
        names = list(D)
        mind = (9.0, "")
        for i, a in enumerate(names):
            ta = DB.capsules(D[a].body, D[a].dims)["torso"]
            for b in names[i + 1:]:
                if partner.get(a) == b or self._couple(a, b, f / self.fps):
                    continue
                tb = DB.capsules(D[b].body, D[b].dims)["torso"]
                dist = DB.seg_dist(np.array(ta[0]), np.array(ta[1]), np.array(tb[0]), np.array(tb[1])) - 0.24
                if dist < mind[0]:
                    mind = (dist, f"{a}/{b} frame {f}")
        R["clearance"].append(mind)

    def _couple(self, a, b, t):
        """Are a and b partners at time t by the plan's schedule (hands held or not, e.g. in a free spin)?"""
        P = self.plan
        for x, y in ((a, b), (b, a)):
            tr = P.tracks[x]
            if tr.role == "follow":
                for ta, tb, ld in tr.partners:
                    if ta <= t < tb and ld == y:
                        return True
        return False

    def _feet_report(self, hist):
        """Foot speed while planted (ankle and ball, horizontal and vertical, m/s, frame to frame on the same plant;
        on a pivoting step the ball only, since the foot turns on it), and the timing: every step's designed landing
        against its count on the grid (ms, per role), and the solved landing frame against the designed time."""
        R = self.report
        sp = []
        worst = (0.0, "")
        land = []
        for name, H in hist.items():
            for s, rows in H.items():
                for (f0, p0, k0, key0, a0, b0), (f1, p1, k1, key1, a1, b1) in zip(rows, rows[1:]):
                    if p0 and p1 and k0 == k1:
                        vb = math.hypot(b1.x - b0.x, b1.y - b0.y) * self.fps
                        va = math.hypot(a1.x - a0.x, a1.y - a0.y) * self.fps
                        # a pivoting foot, or one lifting its heel to step off (toe-off), stands on the ball
                        on_ball = getattr(key1, "pivot", False) or getattr(key1, "toe", False)
                        v = vb if on_ball else max(va, vb)
                        vz = abs((b1.z if on_ball else a1.z) - (b0.z if on_ball else a0.z)) * self.fps
                        sp.append(max(v, vz))
                        if max(v, vz) > worst[0]:
                            worst = (max(v, vz), f"{name} {s} frame {f1}")
                seen = {}
                for f, planted, kid, key, a, b in rows:
                    if planted and kid not in seen:
                        seen[kid] = (f, key)
                for kid, (f, key) in seen.items():
                    if key.kind in ("start", "hold", "kick") or not (self.t0 + 0.02 < key.t < self.t1 - 0.02):
                        continue
                    land.append((f - key.t * self.fps, name, s, key.label, key.kind, f))
        sp = np.array(sp) if sp else np.zeros(1)
        R["skate"] = {"planted_frame_pairs": int(len(sp)), "median_mm_s": round(float(np.median(sp)) * 1000, 2),
                      "p99_mm_s": round(float(np.percentile(sp, 99)) * 1000, 2),
                      "max_mm_s": round(float(sp.max()) * 1000, 2), "max_at": worst[1]}
        dl = np.array([x[0] for x in land]) if land else np.zeros(1)
        R["land_solved"] = {"steps": len(land), "min_frames": round(float(dl.min()), 3),
                            "max_frames": round(float(dl.max()), 3),
                            "_what": "solved landing frame minus the designed landing time x 30: the frame that first "
                                     "shows the plant (0 to 1 by design)"}
        R["timing"] = self._timing()

    def _timing(self):
        """Designed landing time minus the count's time on the grid (ms), for every step on a whole count in the span
        (taps and kicks left out; the "&"s against config swing reported apart), per role and per dancer."""
        P = self.plan
        rows = []
        for name, d in self.dancers.items():
            tr = d.track
            if tr.role not in ("lead", "follow"):
                continue
            for f in ("L", "R"):
                for k in tr.feet[f]:
                    if k.t_nom is None or k.kind in ("start", "kick", "tap") or not (self.t0 <= k.t < self.t1):
                        continue
                    rows.append({"dancer": name, "label": self.label(name), "role": tr.role, "count": k.label,
                                 "kind": k.kind, "t": round(k.t, 4), "t_count": round(k.t_nom, 4),
                                 "ms": round((k.t - k.t_nom) * 1000, 1), "and": k.label.startswith("&")})
        self.steps_rows = rows
        out = {}
        for role in ("lead", "follow"):
            v = np.array([r["ms"] for r in rows if r["role"] == role and not r["and"]])
            if not len(v):
                continue
            out[role] = {"steps": int(len(v)), "median_ms": round(float(np.median(v)), 1),
                         "iqr_ms": [round(float(x), 1) for x in np.percentile(v, [25, 75])],
                         "p5_p95_ms": [round(float(x), 1) for x in np.percentile(v, [5, 95])],
                         "sd_ms": round(float(v.std()), 1)}
            va = np.array([r["ms"] for r in rows if r["role"] == role and r["and"]])
            if len(va):
                out[role]["and_median_ms_vs_config_swing"] = round(float(np.median(va)), 1)
        per = {}
        for r in rows:
            if not r["and"]:
                per.setdefault(r["dancer"], []).append(r["ms"])
        out["per_dancer_median_ms"] = {f"{k} ({self.label(k)})": round(float(np.median(v)), 1) for k, v in per.items()}
        return out

    def dynamics_report(self):
        """Per dancer in the span: the peak spring force on a follow (m/s², per unit of her mass), the peak CoM
        acceleration (m/s²) and jerk (m/s³), with when and in what; the jerk is the check that nothing snaps (the
        first pass's rails and the second pass's hard-limit spike would both show here)."""
        P = self.plan
        out = {}
        worst = {"force": (0, ""), "acc": (0, ""), "jerk": (0, "")}
        for name in self.dancers:
            dy = P.dyn[name]
            n = len(dy["acc"])
            ts = P.dyn_t0 + P.dyn_dt * np.arange(n)
            m = (ts >= self.t0) & (ts < self.t1)
            if not m.any():
                continue
            row = {}
            for k in ("force", "acc", "jerk"):
                v = dy[k][m]
                i = int(np.argmax(v))
                t = float(ts[m][i])
                tr = P.tracks[name]
                pat = next((f"{DS.NAMES[nm]} beat {b0}" for b0, nm, nn in tr.patterns if P.T(b0) <= t < P.T(b0 + nn)),
                           "between patterns")
                row[k] = [round(float(v[i]), 2), round(float(np.percentile(v, 99)), 2)]
                if v[i] > worst[k][0]:
                    worst[k] = (round(float(v[i]), 2), f"{name} ({self.label(name)}) at {t:.2f} s, {pat}")
            out[f"{name} ({self.label(name)})"] = row
        return {"_what": "per dancer: [peak, p99] of the spring force on her (follows), the CoM acceleration and jerk; "
                         "force and acceleration m/s², jerk m/s³",
                "worst": {k: list(v) for k, v in worst.items()}, "per_dancer": out}

    def connection_report(self):
        """Per pattern danced in the span: the partner distance at its stretch point (count 1: the most in the half
        beat around it) and at its compression point (count 4 in the sugar push family; the pass point in a pass;
        closed position in the whip), against the pairing's rest distance N (m)."""
        P = self.plan
        sim = P.sim
        ts = P.sim_t0 + P.sim_h * np.arange(P.sim_n)
        rows = []
        for c in P.couples:
            for ins in c.instances:
                if not (self.t0 - 0.05 <= ins["t0"] and ins["t1"] <= self.t1 + 2.0):
                    continue
                if ins["follow"] not in self.dancers or ins["lead"] not in self.dancers:
                    continue
                i = P.tracks[ins["follow"]].idx
                m1 = (ts >= ins["t_stretch"] - 0.15) & (ts <= ins["t_stretch"] + 0.35)
                m2 = (ts >= ins["t_comp"] - 0.35) & (ts <= ins["t_comp"] + 0.4)
                d1 = sim["D"][i, m1]
                d2 = sim["D"][i, m2]
                d2 = d2[d2 > 0]
                if not len(d1) or not len(d2):
                    continue
                Nn = float(sim["N"][i, m1].max())
                rows.append({"pattern": ins["name"], "b0": ins["b0"], "follow": ins["follow"], "lead": ins["lead"],
                             "main": ins["follow"] == P.main_follow, "N": round(Nn, 3),
                             "d_stretch": round(float(d1.max()), 3), "stretch": round(float(d1.max()) - Nn, 3),
                             "d_comp": round(float(d2.min()), 3), "compression": round(Nn - float(d2.min()), 3),
                             "stretch_at": ins["stretch"], "comp_at": ins["comp"]})
        out = {"_what": self.connection_report.__doc__.split("\n")[0], "instances": rows, "by_pattern": {}}
        for nm in sorted({r["pattern"] for r in rows}):
            v = [r for r in rows if r["pattern"] == nm]
            st = np.array([r["stretch"] for r in v])
            cp = np.array([r["compression"] for r in v])
            out["by_pattern"][nm] = {"n": len(v), "stretch_median_m": round(float(np.median(st)), 3),
                                     "stretch_range_m": [round(float(st.min()), 3), round(float(st.max()), 3)],
                                     "compression_median_m": round(float(np.median(cp)), 3),
                                     "compression_range_m": [round(float(cp.min()), 3), round(float(cp.max()), 3)],
                                     "main_couple": [(r["b0"], r["stretch"], r["compression"]) for r in v if r["main"]]}
        hard = sim["hard"]
        span = (ts >= self.t0) & (ts < self.t1)
        out["hard_limit_s"] = {"arms_reach": round(float((hard[:, span] == 1).sum()) / DS.SIM_HZ, 2),
                               "bodies": round(float((hard[:, span] == 2).sum()) / DS.SIM_HZ, 2),
                               "_what": "follow-seconds in the span with the arms at full reach or the bodies at their "
                                        "closest (the stiff limits engaged), all couples"}
        return out

    def signals_report(self):
        """The leads' signals against the follows' responses (blender/dance_audit.py), for the patterns that start in
        the span, all couples: per pattern type, each pair's lead time in beats (median, min; every one should be
        above 0, human interventions 10), her turns (peak rate, length in beats) and the share of her turn done when a
        raised hand starts down; the main couple's rows; any pair at or below 0."""
        import dance_audit as AU
        P = self.plan
        rows = AU.audit(P, self.t0, self.t1)
        # (in the whip, her turn's signal is the J's draw, gated by `whip_entry`; the hold's coming is reported, not gated:
        # decisions 31, open question 69)
        ungated = [r for r in rows if r["pattern"] == "WHIP" and r["pair"] == "closed entry → her turn with him"]
        bad = [r for r in rows if r.get("lead_beats") is not None and r["lead_beats"] <= 0 and r not in ungated]
        main = []
        for r in rows:
            if r["follow"] != P.main_follow:
                continue
            v = r.get("lead_beats")
            if v is None:
                v = r.get("share") if r["pair"] == "hand down share" else {"peak_dps": r.get("peak_dps"),
                                                                          "beats": r.get("turn_beats")}
            main.append([r["pattern"], r["b0"], r["pair"], v])
        out = {"per_pattern": AU.summarize(rows), "pairs": len([r for r in rows if r.get("lead_beats") is not None]),
                "at_or_below_0": len(bad), "worst": [[r["pattern"], r["b0"], r["follow"], r["pair"], r["lead_beats"]]
                                                     for r in sorted(bad, key=lambda r: r["lead_beats"])[:6]],
                "main_couple": main,
                "whip_closed_entry_reported": {"n": len(ungated), "at_or_below_0": sum(1 for r in ungated if r["lead_beats"] is not None
                                                                                   and r["lead_beats"] <= 0),
                                               "min": min([r["lead_beats"] for r in ungated if r["lead_beats"] is not None] or [None]),
                                               "_what": "the whip's closed entry -> her turn with him, reported, not gated"},
                "_what": "onsets on the plan (round 3). lead_beats: the follow's response minus the lead's signal "
                         "(beats; > 0: he signals first); hand down share: her turn done when his raised hand starts "
                         "down; turn: her turn's peak rate (deg/s) and length (beats, where her rate passes 45 deg/s)"}
        # round 4: when each cue is big enough to read, on the solved joints (blender/dance_audit.py readable())
        if isinstance(self.kp, dict) and self.kp:
            rr = AU.readable(P, self.kp, self.frames, self.fps, self.t0, self.t1)
            out["readable"] = {
                "per_pattern": AU.summarize_readable(rr),
                "fail": [[r["pattern"], r["b0"], r["follow"], r["item"], r["cue_count"], r["response_count"]]
                         for r in rr if r["ok"] is False][:12],
                "main_couple": [{k: r.get(k) for k in ("pattern", "b0", "item", "kind", "cue_count", "response_count",
                                                        "margin", "ok", "over_her_head", "hand_down_count",
                                                        "hand_down_share", "turn_peak_dps",
                                                        "up_share_on_count_before", "raise_start", "raise_beats",
                                                        "raise_peak_mps",
                                                        "hand_side_max_by_3_m", "his_frame_at_3_deg",
                                                        "her_wind_at_3_deg", "hand_z_minus_her_shoulder_at_3_m")
                                 if r.get(k) is not None} for r in rr if r["follow"] == P.main_follow],
                "_what": "cue_count: the count (1 = the pattern's 1; absolute beats for the rotation) by which the cue "
                         "is big enough to read (dance_audit.READ); response_count: hers; margin in beats. ok: an "
                         "executed response's decisive cue is readable by the count before the response's count; a "
                         "carried one comes first; a cue never readable fails"}
        return out

    def vertical_report(self):
        """Every wrist move of more than dance_audit.VMOVE_M up or down, every dancer in the span: per group its
        duration and peak vertical speed, the moves over dance_audit.VMAX_MPS, and the fastest (human interventions
        12)."""
        import dance_audit as AU
        rows = AU.vertical_moves(self.kp, self.frames, self.fps, self.plan.grid)
        return {"per_group": AU.summarize_vertical(rows), "over": int(sum(r["peak_mps"] > AU.VMAX_MPS for r in rows)),
                "moves": len(rows), "fastest": sorted(rows, key=lambda r: -r["peak_mps"])[:8],
                "_what": f"moves over {AU.VMOVE_M} m: beats = 10-90% time / 0.8; peak m/s on the solved wrists; "
                         f"threshold {AU.VMAX_MPS} m/s"}

    def underarm_report(self):
        """Every underarm pass starting in the span: where her head goes under his raised arm (share along it, count)
        and the clearance, and how far off his line she passes (dance_audit.underarm)."""
        import dance_audit as AU
        rows = AU.underarm(self.plan, self.kp, self.frames, self.fps, self.t0, self.t1)
        return {"passes": rows, "fail": sum(1 for r in rows if not r["ok"]),
                "_what": f"under_ok (round 8, decisions 18): in his body frame when she is level with him along the "
                         f"slot, she is on his right, his left wrist has crossed his midline to his right (y < 0) and "
                         f"is at least {AU.UNDER_WRIST_OVER_M} m over her head top (nose + 12 cm); his turn against "
                         f"her angle round him (degrees from his facing on 1, - to his right) on 2, 3, level and 4. "
                         f"crossing: her head through the vertical plane of his left shoulder and the joined hand, "
                         f"between them, under a raised hand, at least {AU.UNDER_CLEAR_M} m clear (crossing_ok). ok: "
                         f"both"}

    def contact_audit(self):
        """Every kind of contact, per class: the frames, the deepest (m, + in) and where (pattern and count); the
        whip's closed hold also its median and how far clear at most (round 9)."""
        rows = self.report.get("contact_detail", [])
        P = self.plan
        out = {}
        for f, cls, pen, who in rows:
            d = out.setdefault(cls, {"frames": set(), "max_m": -9.0, "at": "", "vals": [], "by": {}})
            d["frames"].add(f)
            d["vals"].append(pen)
            nm_ = who.split()[0]
            d["by"][nm_] = max(d["by"].get(nm_, -9.0), pen)
            if pen > d["max_m"]:
                ctx = ""
                nm = who.split()[0]
                b = P.grid.beat_at(f / self.fps)
                for c in P.couples:
                    for ins in c.instances:
                        if nm in (ins["lead"], ins["follow"]) and ins["b0"] - 0.5 <= b < ins["b0"] + ins["n"] - 0.5:
                            ctx = f"{ins['name']} beat {ins['b0']} count {b - ins['b0'] + 1:.2f}"
                d["max_m"], d["at"] = pen, f"{who} frame {f} ({ctx})"
        res = {}
        for cls, d in sorted(out.items()):
            v = np.array(d["vals"])
            r = {"frames": len(d["frames"]), "max_m": round(float(d["max_m"]), 4), "worst": d["at"]}
            if cls.startswith("held"):
                r.update(median_m=round(float(np.median(v)), 4), min_m=round(float(v.min()), 4),
                         frames_over_1cm=int(np.sum(v > 0.01)), frames_off_3cm=int(np.sum(v <= -0.03)),
                         by_dancer={k_: round(float(v_), 4) for k_, v_ in sorted(d["by"].items())})   # (round 28)
            res[cls] = r
        oc = self.report.get("own_head_closest")
        return {"classes": res,
                "own_head_closest": {"m": oc[0], "at": oc[1]} if oc else {"m": None, "at": "none within 3 cm"},
                "_what": "per class of contact: frames with any, the deepest (m; + into the body), and "
                                         "where; partner = a hand or forearm into the partner's mesh (not held), "
                                         "capsules = limb capsules between partners over 1 cm, own head = a hand or "
                                         "forearm in the dancer's own head mesh; held = the whip's closed hold: + in, "
                                         "- clear of the surface (his palm and fingers, and his forearm, on her back's "
                                         "mesh; her palm's surface on his upper arm capsule, 1.2 cm for the sleeve); "
                                         "own_head_closest = the nearest any hand or forearm came to its own head "
                                         "(m; + in, - clear; none within 3 cm when null)"}

    def closeness_report(self):
        """Every pattern instance starting in the span (closed position included): the partners' least nose-to-nose
        distance, and the least distance from each one's forearms and hands to the other's head (dance_audit.
        closeness; round 6, decisions 16): worst per pattern, and every instance under the rules."""
        import dance_audit as AU
        rows = AU.closeness(self.plan, self.kp, self.frames, self.fps, self.t0, self.t1)
        return {"per_pattern": AU.summarize_closeness(rows), "fail": sum(1 for r in rows if not r["ok"]),
                "under": [r for r in rows if not r["ok"]],
                "her_arm_near_his_head": [r for r in rows if r["her_arm_to_his_head_m"] < AU.HEAD_ARM_MIN_M],
                "his_arm_near_her_head": [r for r in rows if r["his_arm_to_her_head_m"] < AU.HEAD_ARM_MIN_M],
                "_what": f"noses (keypoint 0) at least {AU.NOSE_MIN_M} m apart at all times in every pattern (counts "
                         f"0.5 to n + 0.5); her forearms and hands (elbow-wrist segments and the hand keypoints) at "
                         f"least {AU.HEAD_ARM_MIN_M} m from his head points (nose, eyes, ears) in the underarm pass; "
                         f"his to hers reported"}

    def hand_speed_report(self):
        """Every wrist, every dancer in the span, relative to the pelvis in the chest's frame: deliberate moves (over
        0.25 m, any direction) and their peak speed, and single-frame jumps (dance_audit.hand_speed; round 6)."""
        import dance_audit as AU
        moves, jumps = AU.hand_speed(self.kp, self.frames, self.fps, self.plan.grid, self.plan)
        out = AU.summarize_hand_speed(moves, jumps)
        out["_what"] = (f"peak speed of each move over 0.25 m relative to the pelvis, the slower of the chest's "
                        f"turning frame and the pelvis not turned (so a turn under a held hand, or a spin with the "
                        f"arms held, is the turn's speed, not the hand's); a lead's hand while it holds hers: the "
                        f"faster of the world (what the camera sees) and the pelvis not turned; over: peaks above "
                        f"{AU.HAND_VMAX_MPS} m/s; jumps: frames whose step is more than {AU.JUMP_M} m off the mean of "
                        f"the steps either side")
        return out

    def own_legs_report(self):
        """A dancer's own legs through each other, by the joint lines and the mesh (dance_audit.own_legs; round 14)."""
        import dance_audit as AU
        out = AU.own_legs(self.plan, self.kp, self.frames, self.fps, self.report.get("own_leg_rows", []))
        out["_what"] = (f"line_frames: a dancer's shins, lower thighs, or a shin and the other thigh within "
                        f"{AU.OWN_LINE_NEAR_M} m by the joint lines; feet_line_frames: the heel-to-toe lines within "
                        f"{AU.OWN_FEET_NEAR_M} m; mesh_touch_frames and mesh_through_frames: a vertex of one leg's skin "
                        f"inside the other's by more than {DB_OWN_CLIP_M} m and {AU.OWN_THROUGH_M} m (the body mesh "
                        f"without its helper geometry, each part riding its bone); a thigh's top {OWN_THIGH_SKIP_M} m, "
                        f"where the thighs always meet, is left out; through: every frame through, as [frame, dancer, pattern, "
                        f"count, class, depth m], the deepest class of the frame")
        return out

    def _own_legs(self, f):
        """This frame: each dancer's legs against each other by the mesh, where the joint lines bring them near."""
        import dance_audit as AU
        R = self.report
        for name, d in self.dancers.items():
            B = d.body
            pt = lambda b: np.array(B.head(b))[None]
            L = {s: (pt(f"{s}UpLeg"), pt(f"{s}Leg"), pt(f"{s}Foot")) for s in ("Left", "Right")}
            near = min(float(AU._seg_min(L["Left"][1], L["Left"][2], L["Right"][1], L["Right"][2], 9)[0]),
                       float(AU._seg_min(L["Left"][0], L["Left"][1], L["Right"][0], L["Right"][1], 9)[0]),
                       float(AU._seg_min(L["Left"][1], L["Left"][2], L["Right"][0], L["Right"][1], 9)[0]),
                       float(AU._seg_min(L["Right"][1], L["Right"][2], L["Left"][0], L["Left"][1], 9)[0]))
            if near > OWN_MESH_NEAR_M:
                continue
            parts = self._leg_parts.get(name)
            if parts is None:
                parts = self._leg_parts[name] = {p_.name: p_ for p_ in DB.body_parts(d.coll, B, DB.LEG_PARTS, skin_only=True)}
            for cls, a_, b_ in DB.OWN_LEG_PAIRS:
                if a_ not in parts or b_ not in parts:
                    continue
                skip = OWN_THIGH_SKIP_M if cls == "thigh/thigh" else 0.0
                dp = DB.mesh_into(parts[a_], parts[b_], B, skip_from_head=skip)
                if cls in ("thigh/thigh", "shin/shin"):
                    dq = DB.mesh_into(parts[b_], parts[a_], B, skip_from_head=skip)
                    dp = max([x for x in (dp, dq) if x is not None] or [-1.0])
                    dp = None if dp < 0 else dp
                if dp is not None and dp > DB_OWN_CLIP_M:
                    R.setdefault("own_leg_rows", []).append((f, name, cls, float(dp)))

    def limb_continuity_report(self):
        """Frame jumps on every elbow, wrist, knee and ankle of every dancer (dance_audit.limb_continuity; round 13)."""
        import dance_audit as AU
        out = AU.limb_continuity(self.plan, self.kp, self.frames, self.fps)
        out["_what"] = ("a frame's step in the world more than 3, 6 or 10 cm off the mean of the steps either side, per "
                        "joint class, every dancer; the first and last three frames of the span aren't counted; an "
                        "ankle's are split by whether that foot is in a step (lift to landing, two frames either side) "
                        "or meant to be standing")
        return out

    def _parts_of(self, name):
        parts = self._parts_cache.get(name)
        if parts is None:
            d = self.dancers[name]
            parts = self._parts_cache[name] = DB.body_parts(d.coll, d.body)
        return parts

    @staticmethod
    def _surface_gap(a, parts_a, b, parts_b, every=5, reach=0.5):
        """The nearest a's parts' surface comes to b's (m; - where a vertex is inside b): a's vertices, every few,
        against b's parts' surfaces, each riding its bone."""
        best = reach
        Pb = [(pt, b.body.M(pt.bone).inverted()) for pt in parts_b]
        for pt in parts_a:
            Ma = np.array(a.body.M(pt.bone))
            W = pt.V[::every] @ Ma[:3, :3].T + Ma[:3, 3]
            for qb, Mi in Pb:
                Mi_ = np.array(Mi)
                Q = W @ Mi_[:3, :3].T + Mi_[:3, 3]
                near = np.all((Q > qb.lo - 0.4) & (Q < qb.hi + 0.4), axis=1)
                for q in Q[near]:
                    loc, _, _, d = qb.bvh.find_nearest(Vector(q), reach)
                    if loc is None:
                        continue
                    if d < 0.03 and DB.inside(qb.bvh, Vector(q)):
                        d = -d
                    best = min(best, d)
        return best

    def hold_report(self):
        """The whip's hold from 3 to 5, per whip and overall (round 17): the chests' surface gap (- inside), pelvis to
        pelvis, each one's lean back from the other (degrees, + away)."""
        rows = self.report.get("hold", [])
        if not rows:
            return {}
        P = self.plan
        bt = {f: P.grid.beat_at(f / self.fps) for f, *_ in rows}
        per = {}
        for f, ln, fn, g, pp, lf, ll in rows:
            ins = next((x for c in P.couples for x in c.instances if x["name"] == "WHIP" and x["lead"] == ln and
                        x["follow"] == fn and 3.0 <= bt[f] - x["b0"] + 1 <= 5.0), None)
            if ins is None:
                continue
            per.setdefault(f"{fn}/{ln} beat {ins['b0']}", []).append((g, pp, lf, ll))
        out, allr = {}, []
        for k, v in per.items():
            a = np.array(v)
            allr.append(a)
            out[k] = {"frames": len(a), "chest_gap_median_m": round(float(np.median(a[:, 0])), 3),
                      "chest_gap_min_m": round(float(a[:, 0].min()), 3), "pelvis_median_m": round(float(np.median(a[:, 1])), 3),
                      "lean_her_median": round(float(np.median(a[:, 2])), 1), "lean_her_min": round(float(a[:, 2].min()), 1),
                      "lean_his_median": round(float(np.median(a[:, 3])), 1), "lean_his_min": round(float(a[:, 3].min()), 1)}
        res = {"per_whip": out}
        if allr:
            a = np.concatenate(allr)
            res.update({"chest_gap_median_m": round(float(np.median(a[:, 0])), 3), "chest_gap_min_m": round(float(a[:, 0].min()), 3),
                        "pelvis_median_m": round(float(np.median(a[:, 1])), 3), "lean_her_median": round(float(np.median(a[:, 2])), 1),
                        "lean_her_min": round(float(a[:, 2].min()), 1), "lean_his_median": round(float(np.median(a[:, 3])), 1),
                        "lean_his_min": round(float(a[:, 3].min()), 1)})
        res["_what"] = ("counts 3 to 5 of each whip: the chests' (Spine1 and Spine2 parts) surface gap, each against the "
                        "other's, - inside; pelvis to pelvis across the floor; each one's lean back from the other, neck "
                        "over hips along the line between the pelvises (degrees, + away)")
        return res

    def whip_entry_report(self):
        """The whip's entry as a "J" (dance_audit.whip_entry; round 20, human interventions 19): per whip, his path on 1, when
        his left hand's draw to his left reads, when her path starts to curve into the turn and when his body starts to
        turn."""
        import dance_audit as AU
        rows = AU.whip_entry(self.plan, self.kp, self.frames, self.fps, self.t0, self.t1)
        out = AU.summarize_whip_entry(rows)
        out["per_whip"] = rows
        out["_what"] = (f"counts are the pattern's; CoMs as the plan simulates them (the posed pelvis adds the hips' sway); in "
                        f"the slot frame. his_stem: his CoM across the slot 0.75 to 1.5 (at most, m) and along it at 1.5 (- "
                        f"back); draw_readable: his left wrist {AU.J_DRAW_M} m to his left of where it was at 1.25, against "
                        f"his CoM, across the slot; her_curve: her CoM's heading {AU.J_CURVE_DEG} degrees clockwise of her "
                        f"walk in (its chord 1.4 to 1.9); his_turn: his shoulder or hip line {AU.J_TURN_DEG} degrees "
                        f"clockwise of 1.25; her_stem_deg: her walk in against the slot (+ toward his right); ok: the draw "
                        f"leads her curve by {AU.J_LEAD_BEATS[0]} to {AU.J_LEAD_BEATS[1]} beat (0.05 either way), his turn "
                        f"not ahead of the draw, his stem within {AU.J_STEM_LAT_M} m")
        return out

    def shoulder_rom_report(self):
        """Every dancer's shoulders against the limits, by role, pattern and side (dance_audit.shoulder_rom; round 17)."""
        import dance_audit as AU
        ch = {k: np.array(v, float) for k, v in self.report.get("chest", {}).items()}
        summ, worst = AU.shoulder_rom(self.plan, self.kp, ch, self.frames, self.fps, self.t0, self.t1)
        return {"over": int(sum(v["over"] for v in summ.values())), "per_pattern": summ, "worst": [list(w) for w in worst],
                "scap_twist_over": int(sum(v.get("scap_twist_over", 0) for v in summ.values())),
                "_what_scap": "scap_twist_over (not in over, a diagnostic): arm-frames whose twist measured from the arm "
                              "straight up above 130 of elevation (the scapular plane's neutral, blended from 110) is past "
                              "the rotation limits; per pattern scap_twist_over, scap_er_max, scap_ir_max",
                "_what": "per arm-frame against the chest (the rig's Spine2): elev from hanging, behind the coronal plane, "
                         "humeral twist (+ external; from hanging, in the arm's own plane; elbow bent over 30, elevation at most 140); over = behind past "
                         "55/40/25 (elevation under 45 / to 150 / over), external rotation past 100 or internal past "
                         "90; worst rows: (over the limit, dancer, side, frame, pattern, b0, count, elev, behind, "
                         "twist, elbow flex, why)"}

    def pelvis_drop_report(self):
        """Per pattern, follows and leads apart: how far the pelvis drops below standing within the pattern
        (dance_audit.pelvis_drop; round 7)."""
        import dance_audit as AU
        rows = AU.pelvis_drop(self.plan, self.kp, self.frames, self.fps, self.t0, self.t1)
        return {"per_pattern": AU.summarize_pelvis_drop(rows),
                "_what": "metres below standing (the pelvis's 90th percentile height over the span), the deepest "
                         "within counts 1 to n of each pattern instance; median and max per pattern and role"}

    def yaw_report(self):
        """Per dancer in the span: the peak yaw rate (deg/s) and yaw acceleration (deg/s²) of the planned facing and
        of the solved body, the shoulder line and the hip line from the keypoints (30 fps, lightly smoothed), with
        when; and the worst follow and lead."""
        import dance_audit as AU
        P = self.plan
        plan = AU.yaw_peaks(P, list(self.dancers), self.t0, self.t1)
        fr = np.array(self.frames, float) / self.fps
        out = {}
        ker = np.exp(-0.5 * (np.arange(-3, 4) / 1.0) ** 2)
        ker /= ker.sum()
        for name, k in self.kp.items():
            if name not in self.dancers:
                continue
            row = {"plan": [plan[name]["peak_dps"], plan[name]["peak_dps2"]]}
            for lab, (a, b) in (("shoulders", (2, 5)), ("hips", (8, 11))):
                v = k[:, b, :2] - k[:, a, :2]
                y = np.degrees(np.unwrap(np.arctan2(v[:, 1], v[:, 0])))
                y = np.convolve(np.pad(y, 3, mode="edge"), ker, "valid")
                r = np.gradient(y, 1.0 / self.fps)
                acc = np.gradient(r, 1.0 / self.fps)
                i, j = int(np.argmax(np.abs(r))), int(np.argmax(np.abs(acc)))
                row[lab] = [round(float(abs(r[i])), 1), round(float(abs(acc[j])), 0), round(float(fr[i]), 2)]
            out[f"{name} ({self.label(name)})"] = row
        worst = {}
        for role in ("follow", "lead"):
            rr = [(v["shoulders"][0], k_) for k_, v in out.items() if k_.startswith(role)]
            if rr:
                worst[role] = max(rr)
        return {"per_dancer": out, "worst_shoulders_dps": worst,
                "_what": "plan: [peak deg/s, peak deg/s²] of the planned facing; shoulders, hips: [peak deg/s, "
                         "peak deg/s², at s] of the solved body's lines (keypoints, 30 fps, smoothed over ~2 frames)"}

    def summary(self):
        R = self.report
        out = {"frames": R["frames"], "people": R["people"], "solve_s": R.get("solve_s")}
        if R.get("skate"):
            out["feet_planted_speed"] = R["skate"]
            out["timing"] = R["timing"]
            out["landing_frames"] = R["land_solved"]
        out["connection"] = self.connection_report()
        out["dynamics"] = self.dynamics_report()
        out["signals"] = self.signals_report()
        if isinstance(self.kp, dict) and self.kp:
            out["yaw"] = self.yaw_report()
            out["vertical"] = self.vertical_report()
            out["underarm"] = self.underarm_report()
            out["closeness"] = self.closeness_report()
            out["hand_speed"] = self.hand_speed_report()
            out["limb_continuity"] = self.limb_continuity_report()
            out["own_legs"] = self.own_legs_report()
            out["pelvis_drop"] = self.pelvis_drop_report()
            if R.get("chest"):
                out["shoulder_rom"] = self.shoulder_rom_report()
            if R.get("hold"):
                out["whip_hold"] = self.hold_report()
            out["whip_entry"] = self.whip_entry_report()
        out["arms"] = {f"fig {p}": v for p, v in sorted(self.arms.items())}
        pal = {}
        allp = []
        for k, rows in R.get("palms", {}).items():
            d = np.array([x[1] for x in rows])
            allp.append(d)
            pal[k] = {"frames": len(d), "median_mm": round(float(np.median(d)) * 1000, 1),
                      "max_mm": round(float(d.max()) * 1000, 1)}
        if allp:
            a = np.concatenate(allp)
            out["palms_connected"] = {"hand_frames": int(len(a)), "median_mm": round(float(np.median(a)) * 1000, 1),
                                      "p95_mm": round(float(np.percentile(a, 95)) * 1000, 1),
                                      "max_mm": round(float(a.max()) * 1000, 1),
                                      "design_mm": round(2 * self.cfg["body"]["palm_offset"] * 1000, 1),
                                      "per_link": pal}
        out["arms_past_reach"] = {k: len(v) for k, v in R.get("stretch", {}).items()}
        hd = R.get("hip_drop", {})
        if hd:
            w = max(hd.items(), key=lambda kv: kv[1][0])
            out["hips_drop_for_reach_max_m"] = [w[1][0], f"{w[0]} frame {w[1][1]}"]
            out["hips_drop_for_reach_by_person_m"] = {k: v[0] for k, v in hd.items()}
        if R.get("grip_raised_frames"):
            out["grip_raised_frames"] = R["grip_raised_frames"]
        if R.get("grip_tuck_frames"):
            # (round 39: the tucks' raised hands, palm to palm: fingers into fingers, a finger into the other palm, the palms'
            # facing (1 = square on) and how far apart, her hand's move off his)
            fset_ = set(self.frames)
            out["grip_tuck"] = {}
            for k, fr in sorted(R["grip_tuck_frames"].items()):
                v = [x for f_, x in fr.items() if f_ in fset_]
                if v:
                    out["grip_tuck"][k] = {"frames": len(v), "through_frames": sum(1 for x in v if x["pen"] > 0.004),
                                           "through_m_max": round(max(x["pen"] for x in v), 4),
                                           "palm_through_frames": sum(1 for x in v if x["palm_pen"] > 0.004),
                                           "palm_through_m_max": round(max(x["palm_pen"] for x in v), 4),
                                           "facing_median": round(float(np.median([x["facing"] for x in v])), 2),
                                           "palms_m_median": round(float(np.median([x["palms"] for x in v])), 4),
                                           "moved_m_max": round(max(x["moved"] for x in v), 4),
                                           "worst_pairs": _top_pairs([x["worst"] for x in v if x["pen"] > 0.004])}
        if R.get("grip_frames"):
            # (round 36: the grip at each joined hand, over its frames at full weight in the span: her fingertips' distance
            # to his middle and ring fingers (m; contact within checks.contact_m), fingers into fingers (m, two radii less
            # the segments' distance; through over 4 mm), his thumb tip over her hand, his hand's move for the grip (m))
            C_ = GRIP["checks"]
            g_ = {}
            fset = set(self.frames)
            for k, fr in sorted(R["grip_frames"].items()):
                v = [x for f_, x in fr.items() if f_ in fset]
                if not v:
                    continue
                pens = [x["pen"] for x in v]
                g_[k] = {"frames": len(v), "tips_m_max": round(max(x["tips"] for x in v), 4),
                         "tips_off_frames": sum(1 for x in v if x["tips"] > C_["contact_m"]),
                         "through_frames": sum(1 for p_ in pens if p_ > 0.004), "through_m_max": round(max(pens), 4),
                         "thumb_over_frames": sum(1 for x in v if x["thumb_over"]),
                         "moved_m_max": round(max(x["moved"] for x in v), 4),
                         "worst_pairs": _top_pairs([x["worst"] for x in v if x["pen"] > 0.004 and not x.get("raised")]),
                         "worst_pairs_raised": _top_pairs([x["worst"] for x in v if x["pen"] > 0.004 and x.get("raised")]),
                         "raised_frames": sum(1 for x in v if x.get("raised")),
                         "through_raised_frames": sum(1 for x in v if x.get("raised") and x["pen"] > 0.004),
                         "tips_off_raised_frames": sum(1 for x in v if x.get("raised") and x["tips"] > C_["contact_m"])}
                # (round 41: the runs of frames fully held and not raised, for the reviews that read the joints)
                fl_ = sorted(f_ for f_, x in fr.items() if f_ in fset and not x.get("raised"))
                rn_ = []
                for f_ in fl_:
                    if rn_ and f_ == rn_[-1][1] + 1:
                        rn_[-1][1] = f_
                    else:
                        rn_.append([f_, f_])
                g_[k]["held_runs"] = rn_
            out["grip"] = g_
        out["wrists"] = {k: {"flex": round(v[0], 1), "ext": round(v[1], 1), "rad": round(v[2], 1),
                             "uln": round(v[3], 1), "over": v[4]} for k, v in R.get("wrist", {}).items()}
        out["contacts"] = R.get("contact", {})
        out["contact_audit"] = self.contact_audit()
        out["capsules"] = {k: v for k, v in sorted(R.get("capsule", {}).items(), key=lambda kv: -kv[1]["max"])}
        if R.get("clearance"):
            m = min(R["clearance"], key=lambda x: x[0])
            out["between_couples_min_torso_gap_m"] = [round(m[0], 3), m[1]]
        return out

    # tracks for cameras -------------------------------------------------------
    def main_track(self):
        """Per frame: the Follow's pelvis, her partner's (or her own when alone) and their midpoint."""
        P = self.plan
        F = P.main_follow
        out = []
        for f in self.frames:
            t = f / self.fps
            fp = P.tracks[F].pelvis(t)
            pn = P.partner_at(F, t)
            pp = P.tracks[pn].pelvis(t) if pn else fp
            out.append((f, float(fp[0]), float(fp[1]), float(pp[0]), float(pp[1])))
        return out


# ---------------------------------------------------------------- API

def _cand_replay(fl, span, checks):
    """stage 6 step 15 (decisions 230): the class's solve replayed from CAND_REPLAY/<bar0>_<bar1>/rec15.pkl (span15.py: the same code, config
    and span, solved once): each dancer's keyed bones (Rec's quaternions and the hips' location, per frame) written as the solve writes them,
    the bones not keyed set as the solve left them, the keypoints restored; then the rig as built checked against the solve's own at three
    frames (every bone's armature-space matrix), printed and kept in fl.report["replay"]. No replay file, or one that does not fit, stops."""
    import pickle
    if checks:
        raise RuntimeError("CAND_REPLAY with checks: the checks need the solve")
    pth = os.path.join(os.environ["CAND_REPLAY"], f"{span[0]}_{span[1]}", "rec15.pkl")
    if not os.path.exists(pth):
        raise RuntimeError(f"CAND_REPLAY: no replay for span {span}: {pth}")
    Z = pickle.load(open(pth, "rb"))
    if [int(x) for x in Z["frames"]] != [int(x) for x in fl.frames]:
        raise RuntimeError(f"CAND_REPLAY: frames differ: {Z['frames'][0]}-{Z['frames'][-1]} against {fl.frames[0]}-{fl.frames[-1]}")
    if sorted(Z["dancers"]) != sorted(fl.dancers):
        raise RuntimeError(f"CAND_REPLAY: dancers differ: {sorted(Z['dancers'])} against {sorted(fl.dancers)}")
    for name, d in fl.dancers.items():
        e = Z["dancers"][name]
        if list(e["bones"]) != list(d.rec.bones) or list(e["loc"]) != list(d.rec.loc):
            raise RuntimeError(f"CAND_REPLAY: {name}'s keyed bones differ")
        if e["person"] != d.track.person:
            raise RuntimeError(f"CAND_REPLAY: {name} is fig {d.track.person} here, {e['person']} in the replay")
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
    for name, d in fl.dancers.items():
        mw = Z["dancers"][name].get("mw")
        if mw is not None:
            worst = max(worst, max(abs(d.rig.matrix_world[r][c] - mw[r][c]) for r in range(4) for c in range(4)))
    for f, per in Z.get("check", {}).items():
        sc.frame_set(int(f))
        for name, bm in per.items():
            rig = fl.dancers[name].rig
            for b, m in bm.items():
                M = rig.pose.bones[b].matrix
                worst = max(worst, max(abs(M[r][c] - m[r][c]) for r in range(4) for c in range(4)))
    sc.frame_set(f_was)
    fl.report["replay"] = {"file": pth, "check_frames": sorted(int(f) for f in Z.get("check", {})), "check_max_abs": round(worst, 7),
                           "made": Z.get("made"), "grip": Z.get("grip"), "code": Z.get("code")}
    print(f"CAND_REPLAY {span} from {pth}: {len(fl.frames)} frames, {len(fl.dancers)} dancers; rig against the solve's at "
          f"{fl.report['replay']['check_frames']}: max {worst:.7f}", flush=True)
    if worst > 1e-4:
        raise RuntimeError(f"CAND_REPLAY: the rig as built is {worst} off the solve's")


def add_dancers(span=(19, 24), lanes=None, into_current=True, checks=True, contacts=True):
    """Add the animated dancers for span (bar_a, bar_b) to the open scene (config/world.json's frame) without
    resetting it, or to a new empty scene when into_current is False. See the module docstring."""
    if not into_current:
        bpy.ops.wm.read_factory_settings(use_empty=True)
    cfg = cfg_load()
    sc = bpy.context.scene
    if sc.render.fps != 30:
        print(f"DANCE warning: scene fps {sc.render.fps}; the dancers are keyed on song frames at 30 fps")
    fl = Floor(cfg, span, lanes)
    if os.environ.get("CAND_REPLAY"):
        # (stage 6 step 15, the candidate render (decisions 230): the span's solve made once in scratch (span15.py) and replayed here)
        _cand_replay(fl, span, checks)
    else:
        fl.solve(checks=checks, contacts=contacts)
    sc.frame_start = min(sc.frame_start, fl.frames[0]) if into_current and sc.frame_end > 1 else fl.frames[0]
    sc.frame_end = max(sc.frame_end, fl.frames[-1]) if into_current and sc.frame_end > 1 else fl.frames[-1]
    people = {name: {"collection": d.coll.name, "rig": d.rig.name, "role": d.role, "person": d.track.person,
                     "label": fl.label(name)} for name, d in fl.dancers.items()}
    return {"collection": fl.coll.name, "frames": (fl.frames[0], fl.frames[-1]), "fps": fl.fps,
            "span_s": (fl.t0, fl.t1), "people": people, "main_follow": fl.plan.main_follow,
            "main_track": fl.main_track(), "checks": fl.summary() if checks else None,
            "plan_log": fl.plan.log, "keypoints": fl.kp, "floor": fl}


# ---------------------------------------------------------------- CLI: stage, cameras, renders

def stage(world):
    """A plain floor at z = 0 (the dance floor's size), the lane marks along X, the instructor's spot, soft light."""
    sc = bpy.context.scene
    col = bpy.data.collections.new("stage")
    sc.collection.children.link(col)

    def mat(name, rgb, emit=0.0, rough=0.8):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*rgb, 1)
        b.inputs["Roughness"].default_value = rough
        if emit:
            b.inputs["Emission Color"].default_value = (*rgb, 1)
            b.inputs["Emission Strength"].default_value = emit
        return m

    def box(name, c, s, m):
        me = bpy.data.meshes.new(name)
        x, y, z = (v / 2 for v in s)
        V = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
        Fc = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        me.from_pydata(V, [], Fc)
        me.materials.append(m)
        o = bpy.data.objects.new(name, me)
        o.location = c
        col.objects.link(o)
        return o

    H = world["hall"]
    df = H["dance_floor"]
    box("floor", ((df["x"][0] + df["x"][1]) / 2, (df["y"][0] + df["y"][1]) / 2, -0.01),
        (df["x"][1] - df["x"][0] + 6, df["y"][1] - df["y"][0] + 6, 0.02), mat("floor", (0.30, 0.22, 0.15), rough=0.6))
    CL = world["class_line"]
    hl = CL["slot_half_length"]
    lm = mat("lane", (0.9, 0.85, 0.6), emit=0.3)
    for y in CL["lane_y"]:
        box(f"lane_{y:+.1f}", (0, y, 0.001), (2 * hl, 0.03, 0.002), lm)
        for x in (-hl, hl):
            box(f"lane_end_{y:+.1f}_{x:+.1f}", (x, y, 0.001), (0.03, 0.3, 0.002), lm)
    I = CL["instructor"]
    box("instructor_spot", (I["x"], I["y"], 0.001), (0.5, 0.5, 0.002), mat("spot", (0.6, 0.2, 0.2), emit=0.2))
    w = sc.world or bpy.data.worlds.new("world")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.05, 0.05, 0.06, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3.0
    sun.data.angle = math.radians(20)
    sun.rotation_euler = (math.radians(35), math.radians(10), math.radians(-30))
    col.objects.link(sun)
    fill = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "SUN"))
    fill.data.energy = 1.0
    fill.data.use_shadow = False
    fill.rotation_euler = (math.radians(-60), 0, math.radians(150))
    col.objects.link(fill)
    return col


def write_connection(fl, path):
    """The main couple's connection over the whole plan (120 Hz): partner distance, rest distance N, the spring
    force along the line to her lead (+ pulls her in), connected weight, partner name, the beat grid and the
    patterns, for the review plot (blender/dance_post.py conn)."""
    P = fl.plan
    sim = P.sim
    F = P.tracks[P.main_follow]
    i = F.idx
    step = max(1, DS.SIM_HZ // 120)
    sl = slice(0, P.sim_n, step)
    ts = P.sim_t0 + P.sim_h * np.arange(P.sim_n)[sl]
    j = sim["partner"][i, sl]
    X = sim["X"][i, sl]
    L = sim["X"][np.where(j >= 0, j, i), np.arange(P.sim_n)[sl]]
    dv = L - X
    dn = np.linalg.norm(dv, axis=1)
    ehat = dv / np.maximum(dn, 1e-6)[:, None]
    fr = np.sum(sim["F"][i, sl] * ehat, 1)
    plan_d = np.linalg.norm(sim["P"][i, sl] - sim["P"][np.where(j >= 0, j, i), np.arange(P.sim_n)[sl]], axis=1)
    names = [fl.label(sim["names"][k]) if k >= 0 else "" for k in j]
    pats = [(b0, nm, n) for b0, nm, n in F.patterns]
    np.savez_compressed(path, t=ts, d=sim["D"][i, sl], N=sim["N"][i, sl], force=fr, wc=sim["wc"][i, sl],
                        plan_d=plan_d, partner=np.array(names), beats=P.grid.t, count8=P.grid.count8,
                        bar=P.grid.bar, bib=P.grid.bib, pat_b0=np.array([p[0] for p in pats]),
                        pat_name=np.array([p[1] for p in pats]), pat_n=np.array([p[2] for p in pats]),
                        follow=fl.label(P.main_follow))


def look_rot(loc, target):
    return (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def smooth_track(vals, fps, sec):
    """Centred moving average over sec seconds (edges held)."""
    v = np.array(vals, float)
    k = max(1, int(round(sec * fps)))
    if k < 2:
        return v
    pad = np.concatenate([np.repeat(v[:1], k, 0), v, np.repeat(v[-1:], k, 0)])
    ker = np.ones(2 * k + 1) / (2 * k + 1)
    if v.ndim == 1:
        return np.convolve(pad, ker, "valid")
    return np.stack([np.convolve(pad[:, j], ker, "valid") for j in range(v.shape[1])], 1)


def make_camera(name, lens):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start, cd.clip_end = 0.05, 200
    o = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(o)
    return o


def cameras(fl, cfg, world):
    """side (tracking), overhead (tracking), line and wide (fixed). Returns {name: (object, hidden people)}."""
    C = cfg["cameras"]
    tr = fl.main_track()
    fr = [x[0] for x in tr]
    cx = smooth_track([(x[1] + x[3]) / 2 for x in tr], fl.fps, C["side"]["track_smooth_s"])
    cy = smooth_track([(x[2] + x[4]) / 2 for x in tr], fl.fps, C["side"]["track_smooth_s"])
    lanes = world["class_line"]["lane_y"]
    # the Follow's lane at the span's end; a rotation span frames her start and end lanes
    y_end = min(lanes, key=lambda y: abs(y - tr[-1][2]))
    y_start = min(lanes, key=lambda y: abs(y - tr[0][2]))
    y_main = min(y_end, y_start)
    S = C["side"]
    cam_y = y_main - S["dist"]
    side = make_camera("cam_side", S["lens"])
    aim_y = (y_end + y_start) / 2 if y_end != y_start else y_main
    mats = {k: [] for k in ("side", "overhead", "line", "wide")}
    for f, x in zip(fr, cx):
        side.location = (x, cam_y, S["z"])
        side.rotation_euler = look_rot(side.location, (x, aim_y, S["aim_z"]))
        side.keyframe_insert("location", frame=f)
        side.keyframe_insert("rotation_euler", frame=f)
        mats["side"].append(Matrix.LocRotScale(Vector(side.location), side.rotation_euler, None))
    hidden = []
    if S["clear_foreground"]:
        # anyone who comes between the camera and the main lane, near the camera's line of sight (but the main couple
        # itself: her walk off the floor in verse 2 passes on the camera's side of her lane; round 25)
        P_ = fl.plan
        mains_ = {P_.main_follow} | {nm for nm, tr_ in P_.tracks.items() if tr_.role == "lead" and any(
            P_.partner_at(P_.main_follow, f_ / fl.fps) == nm for f_ in fr[::15])}
        for name, d in fl.dancers.items():
            if name in mains_:
                continue
            for i in range(0, len(fr), 5):
                p = d.track.pelvis(fr[i] / fl.fps)
                if cam_y - 0.5 < p[1] < y_main - 0.9 and abs(p[0] - cx[i]) < 2.5:
                    hidden.append(name)
                    break
    O = C["overhead"]
    ov = make_camera("cam_overhead", O["lens"])
    oy = smooth_track([(x[2] + x[4]) / 2 for x in tr], fl.fps, 2.0)
    for f, x, y in zip(fr, cx, oy):
        ov.location = (x, y, O["z"])
        ov.rotation_euler = (0, 0, 0)
        ov.keyframe_insert("location", frame=f)
        ov.keyframe_insert("rotation_euler", frame=f)
        mats["overhead"].append(Matrix.LocRotScale(Vector(ov.location), ov.rotation_euler, None))
    Lc = C["line"]
    line = make_camera("cam_line", Lc["lens"])
    I = world["class_line"]["instructor"]
    line.location = (0.0, (lanes[0] + I["y"]) / 2, Lc["z"])
    line.rotation_euler = (0, 0, math.radians(90))
    W = C["wide"]
    wide = make_camera("cam_wide", W["lens"])
    wide.location = W["loc"]
    wide.rotation_euler = look_rot(W["loc"], W["aim"])
    for k, o in (("line", line), ("wide", wide)):
        mats[k] = [Matrix.LocRotScale(Vector(o.location), o.rotation_euler, None)] * len(fr)
    return {"side": (side, hidden, mats["side"]), "overhead": (ov, [], mats["overhead"]),
            "line": (line, [], mats["line"]), "wide": (wide, [], mats["wide"])}


def render_settings(size, samples):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.resolution_percentage = 100
    sc.render.fps = 30
    if os.environ.get("DANCE_ENGINE", "eevee") == "workbench":
        # (a review look when another job holds the GPU's memory: solid shading in the materials' colours, a fraction of
        # Eevee's memory and time; round 25. Not for the depth guide)
        sc.render.engine = "BLENDER_WORKBENCH"
        sh = sc.display.shading
        sh.light, sh.color_type, sh.show_shadows, sh.show_cavity = "STUDIO", "TEXTURE", True, False
        sc.display.render_aa = "8"
        sc.view_settings.view_transform = "Standard"
        sc.render.image_settings.file_format = "PNG"
        sc.render.film_transparent = False
        return
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = samples
    sc.eevee.use_shadows = True
    sc.eevee.use_raytracing = False
    sc.view_settings.view_transform = "AgX"
    sc.render.image_settings.file_format = "PNG"
    sc.render.film_transparent = False


def set_hidden(fl, names):
    for name, d in fl.dancers.items():
        hide = name in names
        for o in d.coll.objects:
            o.hide_render = hide if o.type == "MESH" else o.hide_render
        d.coll.hide_render = hide


def render_cam(fl, cam, hidden, out, frames=None):
    sc = bpy.context.scene
    sc.camera = cam
    set_hidden(fl, hidden)
    out.mkdir(parents=True, exist_ok=True)
    fr = frames or fl.frames
    t0 = time.time()
    if frames is None:
        sc.frame_start, sc.frame_end = fr[0], fr[-1]
        sc.render.filepath = str(out) + "/"
        bpy.ops.render.render(animation=True)
    else:
        for f in fr:
            sc.frame_set(f)
            sc.render.filepath = str(out / f"{f:04d}.png")
            bpy.ops.render.render(write_still=True)
    set_hidden(fl, [])
    return time.time() - t0


RENDER_THREADS = 2   # threads per render process: 17 processes on Blender's default all-core threads ran the load past 100
                     # on 24 cores (round 17)


def render_parallel(fl, cams, prev_cams, depth, cfg, out, jobs):
    """The previews and the depth guide rendered by `jobs` separate Blender processes (blender/dance_render.py), each a
    contiguous share of the span's frames and every camera, from the posed scene saved once. Rendering was most of a
    span's time, one frame after another on one core while the GPU waited (human interventions 18); the frames are the
    same as `render_cam`'s. The stills stay in this process."""
    import subprocess
    t0 = time.time()
    R = cfg["render"]
    blend = out / "_render.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend), copy=True, compress=False, relative_remap=False)
    colls = {n: d.coll.name for n, d in fl.dancers.items()}
    tasks = []
    for k in prev_cams:
        cam, hid, _ = cams[k]
        tasks.append(dict(kind="preview", cam=cam.name, out=str(out / "preview" / k), size=R["preview_size"],
                          samples=R["preview_samples"], hidden=[colls[h] for h in hid]))
    if depth:
        cam, hid, _ = cams["side"]
        tasks.append(dict(kind="depth", cam=cam.name, out=str(out / "guides" / "depth"), size=R["guide_size"],
                          samples=4, hidden=[colls[h] for h in hid]))
    fr = list(fl.frames)
    n = max(1, min(jobs, len(fr)))
    procs = []
    for i in range(n):
        jf = out / f"_render_{i}.json"
        jf.write_text(json.dumps(dict(cfg=cfg, colls=list(colls.values()), tasks=tasks,
                                      frames=fr[i * len(fr) // n:(i + 1) * len(fr) // n])))
        log = open(out / f"_render_{i}.log", "w")
        procs.append((subprocess.Popen([bpy.app.binary_path, "-b", "--factory-startup", "-t", str(RENDER_THREADS), str(blend), "--python",
                                        str(HERE / "dance_render.py"), "--", str(jf)],
                                       stdout=log, stderr=subprocess.STDOUT), log, jf))
    bad = []
    for i, (p, log, jf) in enumerate(procs):
        if p.wait() != 0:
            bad.append(i)
        log.close()
    if bad:
        raise RuntimeError(f"render_parallel: jobs {bad} failed; see {out}/_render_<i>.log")
    for i, (p, log, jf) in enumerate(procs):
        jf.unlink()
        (out / f"_render_{i}.log").unlink()
    blend.unlink()
    dt = time.time() - t0
    print(f"DANCE render_parallel: {len(fr)} frames x {len(tasks)} renders in {n} processes, {dt:.1f} s", flush=True)
    return {"render_parallel_s": round(dt, 1), "render_jobs": n}


def depth_setup(cfg):
    """Mist pass: near bright, far dark (1 - mist^0.6), as ../ever-present/blender/depth_guide.py draws it."""
    sc = bpy.context.scene
    R = cfg["render"]
    vl = sc.view_layers[0]
    vl.use_pass_mist = True
    ms = sc.world.mist_settings
    ms.start, ms.depth, ms.falloff = R["depth_near"], R["depth_far"] - R["depth_near"], "LINEAR"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0
    tree = bpy.data.node_groups.new("depth", "CompositorNodeTree")
    sc.compositing_node_group = tree
    rl = tree.nodes.new("CompositorNodeRLayers")
    pw = tree.nodes.new("ShaderNodeMath")
    pw.operation, pw.inputs[1].default_value = "POWER", 0.6
    inv = tree.nodes.new("ShaderNodeMath")
    inv.operation, inv.inputs[0].default_value = "SUBTRACT", 1.0
    out = tree.nodes.new("NodeGroupOutput")
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    tree.links.new(rl.outputs["Mist"], pw.inputs[0])
    tree.links.new(pw.outputs[0], inv.inputs[1])
    tree.links.new(inv.outputs[0], out.inputs[0])
    sc.render.image_settings.color_mode = "BW"
    sc.eevee.taa_render_samples = 4


def depth_clear():
    sc = bpy.context.scene
    sc.compositing_node_group = None
    sc.view_layers[0].use_pass_mist = False
    sc.view_settings.view_transform = "AgX"
    sc.render.image_settings.color_mode = "RGB"


def camera_rows(cam, mats, frames, size):
    """Per frame: the camera's world matrix and lens/sensor, for projecting the joints (blender/dance_post.py)."""
    return {"matrix_world": np.array([np.array(m, np.float64) for m in mats]), "lens": cam.data.lens,
            "sensor_width": cam.data.sensor_width, "size": np.array(size), "frames": np.array(frames)}


def project(M, lens, sw, size, p):
    """A world point to pixels through a camera with world matrix M (sensor fit: width)."""
    q = M.inverted() @ Vector(p)
    if q.z > -1e-6:
        return (None, None)
    f = lens / sw * size[0]
    return (round(size[0] / 2 + f * q.x / -q.z, 1), round(size[1] / 2 - f * q.y / -q.z, 1))


def labels(fl, cams, cfg, out):
    """Per frame: bar.beat, the dancers' count, the main couple's pattern and count, and where the main couple's
    centre falls in each camera's preview frame (for the contact sheet's crops)."""
    g = fl.grid
    P = fl.plan
    F = P.main_follow
    pats = sorted(P.tracks[F].patterns)
    sz = cfg["render"]["preview_size"]
    rows = []
    for i, f in enumerate(fl.frames):
        t = f / fl.fps
        tb = g.beat_at(t + 0.5 / fl.fps)          # a frame shows a count if the count falls within it
        bi = int(math.floor(tb))
        frac = tb - bi
        lab = "walking" if P.partner_at(F, t) is None else ""
        for b0, name, nn in pats:
            if b0 <= bi < b0 + nn:
                c = bi - b0 + 1
                amp = "&" if (c in (3, 5, 7) and frac >= cfg["swing"]) else ""
                lab = f"{fl.label(F)} + {fl.label(P.partner_at(F, t) or F)}: {DS.NAMES[name]} {c}{amp}"
        if not lab or lab == "walking":
            pn = P.partner_at(F, t)
            lab = f"{fl.label(F)}: " + ("rotation walk" if pn is None else f"with {fl.label(pn)}, waiting")
        row = {"frame": f, "bar": int(g.bar[bi]) if bi < len(g.bar) else None,
               "beat": int(g.bib[bi]) if bi < len(g.bib) else None,
               "count8": int(g.count8[bi]) if bi < len(g.count8) else None, "main": lab}
        fp = P.tracks[F].pelvis(t)
        pn = P.partner_at(F, t)
        pp = P.tracks[pn].pelvis(t) if pn else fp
        c3 = Vector(((fp[0] + pp[0]) / 2, (fp[1] + pp[1]) / 2, 1.0))
        for k in ("side", "overhead"):
            cam = cams[k][0]
            row["px_" + k] = project(cams[k][2][i], cam.data.lens, cam.data.sensor_width, sz, c3)
        rows.append(row)
    (out / "labels.json").write_text(json.dumps({"frames": fl.frames, "rows": rows}))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--span", default="chorus1")
    ap.add_argument("--what", default="solve,preview,guides,stills")
    ap.add_argument("--cams", default=None, help="preview cameras (default: per span)")
    ap.add_argument("--lanes", default=None)
    ap.add_argument("--out", default="renders/m3/dance")
    ap.add_argument("--no-contacts", action="store_true")
    ap.add_argument("--stills", default=None, help="frames for stills (comma list); default: the contact sheet's")
    ap.add_argument("--render-jobs", type=int, default=int(os.environ.get("DANCE_RENDER_JOBS", "1")),
                    help="render the previews and the depth guide in this many Blender processes (render_parallel)")
    a = ap.parse_args(argv)
    cfg = cfg_load()
    world = DS.load_json("config/world.json")
    span = cfg["spans"].get(a.span) or a.span.split(":")
    what = set(a.what.split(","))
    out = ROOT / a.out / a.span
    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = 30
    stage(world)
    lanes = None if a.lanes is None else [int(x) for x in a.lanes.split(",")]
    T = {}
    t0 = time.time()
    info = add_dancers(span=tuple(span), lanes=lanes, into_current=True, checks=True, contacts=not a.no_contacts)
    T["solve_s"] = round(time.time() - t0, 1)
    fl = info["floor"]
    summ = info["checks"]
    (out / "checks.json").write_text(json.dumps(summ, indent=1, default=str))
    plan_txt = list(fl.plan.log)
    for c in fl.plan.couples:
        plan_txt.append(f"lane {c.lane}: " + "; ".join(f"from beat {b}: {' '.join(s)}" for b, s in c.seq))
    for name, d in fl.dancers.items():
        for tt, e in d.track.events:
            if fl.t0 - 1 <= tt <= fl.t1:
                plan_txt.append(f"{tt:7.2f} s  {name} ({fl.label(name)}): {e}")
    (out / "plan.txt").write_text("\n".join(plan_txt) + "\n")
    print("DANCE checks", json.dumps({k: v for k, v in summ.items() if k not in ("contacts", "capsules", "wrists")},
                                     default=str)[:3000], flush=True)
    (out / "steps.json").write_text(json.dumps({"_what": "every step on a count in the span: designed landing t, the "
                                                         "count's time on the grid, the difference (ms)",
                                                 "rows": getattr(fl, "steps_rows", [])}))
    write_connection(fl, out / "connection.npz")
    cams = cameras(fl, cfg, world)
    np.savez_compressed(out / "joints.npz", frames=np.array(fl.frames),
                        names=np.array(list(fl.kp)), **{f"kp_{k}": v for k, v in fl.kp.items()},
                        labels=np.array([fl.label(n) for n in fl.kp]))
    (out / "cameras_hidden.json").write_text(json.dumps({k: v[1] for k, v in cams.items()}))
    T["labels_s"] = round(time.time() - t0 - T["solve_s"], 1)
    labels(fl, cams, cfg, out)
    for k, (cam, hid, mats) in cams.items():
        R = cfg["render"]
        np.savez(out / f"camera_{k}_guide.npz", **camera_rows(cam, mats, fl.frames, R["guide_size"]))
        np.savez(out / f"camera_{k}_preview.npz", **camera_rows(cam, mats, fl.frames, R["preview_size"]))
    if a.span.startswith("rotation"):
        prev_cams = ["side", "line"]
    elif a.span.startswith("chorus"):
        prev_cams = ["side", "overhead", "line", "wide"]
    else:
        prev_cams = ["side", "overhead"]
    if a.cams:
        prev_cams = a.cams.split(",")
    R = cfg["render"]
    par = a.render_jobs > 1 and ("preview" in what or "guides" in what)
    if par:
        T.update(render_parallel(fl, cams, prev_cams if "preview" in what else [], "guides" in what, cfg, out,
                                 a.render_jobs))
    if "preview" in what and not par:
        render_settings(R["preview_size"], R["preview_samples"])
        for k in prev_cams:
            cam, hid, _ = cams[k]
            dt = render_cam(fl, cam, hid, out / "preview" / k)
            T[f"preview_{k}_s"] = round(dt, 1)
            print(f"DANCE preview {k}: {len(fl.frames)} frames in {dt:.1f} s", flush=True)
    if "stills" in what and a.stills:
        render_settings(R["preview_size"], 16)
        fr = [int(x) for x in a.stills.split(",")]
        for k in ("side", "overhead"):
            cam, hid, _ = cams[k]
            dt = render_cam(fl, cam, hid, out / "stills" / k, frames=fr)
            T[f"stills_{k}_s"] = round(dt, 1)
    if "guides" in what and not par:
        render_settings(R["guide_size"], 4)
        depth_setup(cfg)
        cam, hid, _ = cams["side"]
        dt = render_cam(fl, cam, hid, out / "guides" / "depth")
        T["depth_s"] = round(dt, 1)
        depth_clear()
        print(f"DANCE depth: {len(fl.frames)} frames in {dt:.1f} s", flush=True)
    T["total_s"] = round(time.time() - t0, 1)
    (out / "timings.json").write_text(json.dumps(T, indent=1))
    print("DANCE done", json.dumps(T), flush=True)


if __name__ == "__main__":
    main()
