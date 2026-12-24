"""M3 dance rig, part 1: the choreography and the connection's physics (pure Python and numpy: no bpy, so it runs and
is tested outside Blender too). blender/dance_body.py poses the library rigs from what this produces; blender/dance.py
is the API and the CLI.

Second pass (human interventions 9, decisions 12): the connection drives the dance, after the instructors' physics.
The connection is a damped spring; the lead's frame is steady; the follow is a point mass on a frictionless plane:
she keeps travelling where she was sent until the connection redirects her, and settles only in her anchor.

How a couple is made, in order:
1. Plan. Pattern profiles (below) give each dancer's intended centre of mass (CoM) along and across the slot and
   facing, sampled at quarter beats from smooth curves (she is sent, carries her momentum, and is caught by the
   stretch or the compression), and the steps (foot, count, kind). The plan is timed by the lead: his personal
   offset (a little ahead of the grid) and a jitter per count from his own seeded stream, applied as a smooth warp.
   Her intended path is his plan for her (his timing).
2. Simulate (fixed substep, SIM_HZ) every dancer's CoM in 2D over the whole timeline, once per Plan:
   - leads (and anyone walking alone): a second-order, near critically damped tracker on their own plan, aimed a
     little ahead of it (their look-ahead), so acceleration is smooth and nobody snaps to a stop;
   - the connection: a damped spring pulls her toward the place his frame offers her, i.e. his plan for her
     relative to his plan for himself, carried by his actual body. That place is the spring's rest, and it
     varies by phase (long in the anchor, short in the compression and under a raised hand, close in the whip's
     closed position); the stiffness varies too (closed position stiffer, a free spin none). He corrects through
     his frame by a PI on her error against his plan (not in her anchor) and feels a share of the force himself;
   - the follow, when connected, has only the spring and, in her anchor, her own braking (Coulomb friction with a
     soft knee, coming in over the anchor): no self-propulsion. Released (a free spin), she coasts on what he gave
     her. Walking alone (the rotation), she is self-propelled like a lead;
   - the arms' reach and the bodies' size are hard limits (stiff one-sided springs).
   The stretch and the compression are the partner distance against the pairing's rest distance N (both arms
   relaxed): his rock step on 1 takes her from her anchor to straight arms; her momentum carries her into the
   compression around 4.
3. From the simulated CoM: her lag behind his plan (measured per step, a running median), her step times (the plan
   plus her lag, her personal offset and her own jitter), every foot placed under or around the CoM where the
   weight will be (feet derived from the CoM, not the other way round; travelling steps half a stride ahead),
   facing curves (hers moved by her lag), the lean from the stretch, the hips' sway and twist.

Times are song times from timing/timing_map.json (smoothed beats; the tempo drifts from about 92 to 89 bpm, so
counts are always looked up on the beat times). Count 1 is the chorus's "One" (bar 19.1, 47.88 s); "&" sits at a
swung fraction of the beat (config swing, per dancer around it). The couple frame: origin O at the lead's home, u
along the slot from the lead toward the follow, v = z x u (the lead's left as he faces her); each couple's slot
drifts a few centimetres and degrees over time.

Patterns (follow starts on her right foot, lead on his left; West Coast Swing as danced socially, generic
vocabulary only):
- SP    sugar push (6): she walks in 1, 2, taps 3 ("sugar"), steps back 4 ("push"), anchors 5&6. Two hands.
- LSP   left side pass (6): she passes his left side to the other end turning counter-clockwise. One hand.
- UAP   underarm pass (6): she passes his right side turning clockwise under his raised left hand.
- TUCK  tuck turn ("sugar tuck", 6): a sugar push whose compression on 3 is a tuck; on 4 she turns clockwise under
        his left hand going back to her end.
- WHIP  basic whip (8): entered as a "J" (round 20): he goes straight back on 1 and out of the slot to his left on 2,
        drawing the joined hands to his left, and she walks in straight and curves after the draw to his right side;
        they turn together in closed position on 3&4 (his right hand on her back; offset, right hip to right hip,
        turning round a point between them), she goes back out to the end she came from on 5, 6 and anchors 7&8.
- XSP   extended sugar push (8): a triple in the compression (3&4), walk out 5, 6, anchor 7&8.
- XLSP  extended left side pass (8): the pass on 3&4, two more walking steps (5, 6), a longer anchor (7&8).
- SPIN  sugar push into a free spin (8): compression and wind-up on 3&4; on 4 he sends her and lets go; she spins
        free out to her end and he catches her hand for the anchor 7&8.
Combinations are sequences (a tuck into a side pass, a whip after an underarm pass), chosen phrase-aware: 8-count
patterns start on the music's 8-count phrases.

Randomness: config/seeds.json main 41 through named streams (rng() below, blender/ep/gb.py's formula; gb.py itself
reads config/look.json, which this project doesn't have): m3_dance_style2 (each dancer's style and timing in cast
order), m3_dance_jitter_<dancer> (per-count timing jitter, in time order), m3_dance_slot_lane<i> (slot drift),
m3_dance_var_lane<i> (per-pattern geometry), m3_dance_orn_<dancer> (ornaments), m3_dance_class_lane<i>_seg<k>
(the class's patterns per segment) and m3_dance_restart_<k> (restart offsets after a rotation); from round 25 a follow's
walk and settle in the second rotation on draw from m3_dance_jitter_<follow>_rot<k>, and her walk off the floor from
m3_dance_jitter_<follow>_walkoff_<beat>, so the draws on her own stream after the build (her steps' jitter) stay where
they were when the build ended at beat 128.

The whole-song plan (round 25, decisions 71): from config "sequence.plan_from_beat" (96) every couple's patterns, holds,
waits, the settle and the walk off come from config/m5_sequence.json (`Plan._plan_items`), and the rig's own patterns that
start before it are kept whole; the rotations stay the rig's own, with the main couple's restart beat per rotation.
"""
import hashlib
import json
import math
import os
import pickle
import selectors
import signal
import time
import traceback
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SIM_HZ = 480                 # the physics substep (Hz)
# a foot on the floor for keeping partners' feet apart (round 10): from FOOT_ANK_M behind its reference point (the
# ankle) to FOOT_TOE_M ahead (the toe), its ball FOOT_BALL_M ahead; partners' feet FOOT_GAP_M apart (the checks'
# foot capsules are 4 cm round, so 8 cm, and 3 cm to spare)
FOOT_ANK_M, FOOT_BALL_M, FOOT_TOE_M, FOOT_GAP_M = 0.05, 0.07, 0.15, 0.11
# a step moved at most this far, a swing curved at most this far (round 11: 0.16, the closed turn's triple placed round
# the couple left 129 frames of feet within 8 cm in the plan; with 0.24 and twice the passes, 39)
FOOT_MOVE_MAX, FOOT_BOW_MAX = 0.10, 0.24
FOOT_MOVE_MAX_WALK = 0.04    # a walking step's or an anchor's most (round 12)
FOOT_MOVE_MAX_TRIPLE = 0.05  # a step of the whip's triple, placed between the partner's feet: its most (round 12)
FOOT_MOVE_REPAIR = 0.08      # and on a last pass over what still touches, if the right feet stay between
FOOT_MOVE_REPAIR_WALK = 0.06  # and the steps out of the turn up to 6, in that repair (not the anchor)
FOOT_PASSES = 32
SWAY_VMAX = 0.45            # the hips' sway toward the standing foot: its fastest (m/s; round 15)
PIVOT_AT, PIVOT_W = 0.6, 0.2  # a pivot foot: where on her path while it stands (share of the gap), and its stance share
KAPPA = 0.08                 # a CoM key sits this long after its step (the weight arrives after the foot)
# toe-off (round 7): a standing foot whose next step travels lifts its heel about the ball as the body goes on past it,
# from TOE_FROM to TOE_FULL leg lengths past (along the way to its next step) up to TOE_MAX degrees; the swing starts
# from there. Without it the trailing leg held the hips down: her lunge on 3 in the underarm pass (decisions 17)
TOE_FROM, TOE_FULL, TOE_MAX, TOE_STRIDE = 0.22, 0.55, 55.0, 0.2
TOE_HELP = 0.15              # how much longer (leg lengths) the trailing leg reaches back with its heel lifted
# a lead's hips' sway held back while he steps out of the slot in a side pass, from PASS_LEAD_SWAY_FROM (round 26): over counts
# a to b his sway is scaled by f, so his body reads as leaving the slot before her (Partner 3's at 162: his hips swaying back
# over his standing foot kept his pelvis in the slot until 1.76, the same frame as her own travel across; None: off)
PASS_LEAD_SWAY_FROM, PASS_LEAD_SWAY = 96, (0.75, 2.5, 0.3)
# the extended sugar push's compression: she gives way to his frame coming forward this long after it comes (a fifth of a
# beat), and XSP_GIVE_LAG_LATE (from, lag) for the ones from that beat (round 26: two of the new span's read her going back
# 0.01 and 0.03 beat before his send)
XSP_GIVE_LAG, XSP_GIVE_LAG_LATE = 0.2, None
# and from XSP_OUT_LATE[0] on, she goes back out of the compression XSP_OUT_LATE[1] count later than 4.6 (None: on 4.6). Round
# 26: neither (0.25, 0.3; 0.1, 0.2) moved the sends' reading at all, so both are off
XSP_OUT_LATE = None
# her anchor's &5 after a side or underarm pass lifts as soon as her 5 has landed, in passes from PASS_ANCHOR_LIFT[0] on, for
# the labels in PASS_ANCHOR_LIFT[1] (round 26: her foot from the pass's long step on 4 stood on its toes until 5.2, 40 to 50 cm
# behind her as she travelled into the anchor, and took her hips 7.9 to 9.0 cm down to reach it; None: off)
PASS_ANCHOR_LIFT = (96, ("&5",))
# and from PASS_LIFT_EARLY[0] on, where her 5 lands more than PASS_LIFT_EARLY[1] m from that foot, it lifts PASS_LIFT_EARLY[2] s
# before her 5 lands, for her &5 and for a kick (an ornament) there (round 28: follow0, the shortest follow, in the side pass at
# 217: her foot of 4 kicked after her 5 landed 40 cm from it instead of stepping on &5, and her hips went 7.5 cm down as she
# reached back to it on landing; None: off)
PASS_LIFT_EARLY = (168, 0.36, 0.04)
# his steps of a left side pass moved by label in his own frame as each lands, in passes from PASS_LEAD_STEPS[0] on (round 26:
# his right foot of &3 swings past his left of 3 as he turns, and the class's leads' thighs went through each other at 3.1 to
# 3.4, up to 2.6 cm; None: off)
PASS_LEAD_STEPS = (96, {"&3": (0.0, -0.03)})
# and from PASS_LEAD_STEPS_LATE[0] on, these instead (round 27; None: PASS_LEAD_STEPS's)
PASS_LEAD_STEPS_LATE = (168, {"&3": (0.0, -0.06)})


def load_json(rel):
    return json.loads((ROOT / rel).read_text())


def rng(name):
    """blender/ep/gb.py's rng(name): the main seed plus a fixed offset per stream name."""
    seed = load_json("config/seeds.json")["main"]
    return np.random.default_rng([seed, sum(ord(c) * (i + 1) for i, c in enumerate(name))])


# ---------------------------------------------------------------- the beat grid

class Grid:
    """Beats from timing/timing_map.json. A beat index b (float) maps to song time by linear interpolation between
    the smoothed beats, so b + swing is the swung "&"."""

    def __init__(self, tm=None, swing=0.66):
        tm = tm or load_json("timing/timing_map.json")
        B = tm["beats"]
        self.t = np.array(B["beats"], float)
        self.bar = np.array(B["bar"], int)
        self.bib = np.array(B["beat_in_bar"], int)
        self.count8 = np.array(B["count8"], int)
        self.swing = swing
        self.events = tm["events"]
        self.sections = tm["sections"]
        self.fps = tm.get("fps", 30)
        self.phrase0 = int(np.nonzero(self.count8 == 1)[0][0])

    def time(self, b):
        b = float(b)
        i = int(math.floor(b))
        if i < 0:
            return self.t[0] + b * (self.t[1] - self.t[0])
        if i >= len(self.t) - 1:
            return self.t[-1] + (b - len(self.t) + 1) * (self.t[-1] - self.t[-2])
        return self.t[i] + (b - i) * (self.t[i + 1] - self.t[i])

    def index(self, bar, beat=1):
        """Beat index of bar.beat (bar 19 beat 1 = the chorus's "One")."""
        w = np.nonzero((self.bar == bar) & (self.bib == beat))[0]
        if len(w):
            return int(w[0])
        ref = int(np.nonzero((self.bar == 19) & (self.bib == 1))[0][0])
        return ref + (bar - 19) * 4 + (beat - 1)

    def beat_at(self, t):
        """Fractional beat index at song time t."""
        i = int(np.searchsorted(self.t, t)) - 1
        i = max(0, min(i, len(self.t) - 2))
        return i + (t - self.t[i]) / (self.t[i + 1] - self.t[i])

    def beat_dur(self, b):
        return self.time(b + 1) - self.time(b)

    def phrase_pos(self, b):
        """Position of beat b in its 8-count phrase (0 = the phrase's 1)."""
        return int(b - self.phrase0) % 8


def parse_barbeat(x, end=False):
    """'14.3' or 14.3 -> (14, 3); an integer bar (19, '19') -> (19, 1), or as a span's end the next bar's 1 (bars
    19-24 run to 25.1)."""
    s = str(x)
    if "." in s and not s.endswith(".0"):
        bar, beat = s.split(".")
        return int(bar), int(beat)
    bar = int(float(s))
    return (bar + 1, 1) if end else (bar, 1)


# ---------------------------------------------------------------- small math

def unit(a):
    a = np.asarray(a, float)
    n = np.linalg.norm(a)
    return a / n if n > 1e-12 else a


def rot2(v, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])


def yaw_of(v):
    return math.degrees(math.atan2(v[1], v[0]))


def seg2d(p1, q1, p2, q2):
    """The closest distance between two segments on the floor, and the closest point on each: (d, x, y)."""
    ax, ay, bx, by = float(p1[0]), float(p1[1]), float(q1[0]), float(q1[1])
    cx, cy, dx, dy = float(p2[0]), float(p2[1]), float(q2[0]), float(q2[1])
    ux, uy, vx, vy = bx - ax, by - ay, dx - cx, dy - cy
    wx, wy = ax - cx, ay - cy
    a, b, c, d_, e = ux * ux + uy * uy, ux * vx + uy * vy, vx * vx + vy * vy, ux * wx + uy * wy, vx * wx + vy * wy
    den = a * c - b * b
    s_ = min(max((b * e - c * d_) / den, 0.0), 1.0) if den > 1e-12 else 0.0
    t_ = (b * s_ + e) / c if c > 1e-12 else 0.0
    if t_ < 0.0:
        t_, s_ = 0.0, min(max(-d_ / a, 0.0), 1.0) if a > 1e-12 else 0.0
    elif t_ > 1.0:
        t_, s_ = 1.0, min(max((b - d_) / a, 0.0), 1.0) if a > 1e-12 else 0.0
    x, y = (ax + ux * s_, ay + uy * s_), (cx + vx * t_, cy + vy * t_)
    return math.hypot(x[0] - y[0], x[1] - y[1]), np.array(x), np.array(y)


def seg3d(p1, q1, p2, q2):
    """The distance between two segments in 3D."""
    d1, d2, r = q1 - p1, q2 - p2, p1 - p2
    a, e, f = float(d1 @ d1), float(d2 @ d2), float(d2 @ r)
    c, b = float(d1 @ r), float(d1 @ d2)
    den = a * e - b * b
    s_ = min(1.0, max(0.0, (b * f - c * e) / den)) if den > 1e-9 else 0.0
    t_ = (b * s_ + f) / e if e > 1e-9 else 0.0
    if t_ < 0.0:
        t_, s_ = 0.0, (min(1.0, max(0.0, -c / a)) if a > 1e-9 else 0.0)
    elif t_ > 1.0:
        t_, s_ = 1.0, (min(1.0, max(0.0, (b - c) / a)) if a > 1e-9 else 0.0)
    return float(np.linalg.norm(p1 + d1 * s_ - p2 - d2 * t_))


def dirv(deg):
    """The unit vector at an angle (degrees) in the pattern's (along, across) frame."""
    return np.array([math.cos(math.radians(deg)), math.sin(math.radians(deg))])


def left_of(yaw):
    r = math.radians(yaw)
    return np.array([-math.sin(r), math.cos(r)])


def fwd_of(yaw):
    r = math.radians(yaw)
    return np.array([math.cos(r), math.sin(r)])


def smooth(s):
    s = min(max(s, 0.0), 1.0)
    return s * s * (3 - 2 * s)


def smoother(s):
    s = min(max(s, 0.0), 1.0)
    return s * s * s * (s * (6 * s - 15) + 10)


def wrap180(a):
    return (a + 180.0) % 360.0 - 180.0


def slew_limit(x, step):
    """x (n, d) with each sample's change from the last at most `step` long (a forward pass)."""
    y = np.array(x, float)
    for i in range(1, len(y)):
        d = y[i] - y[i - 1]
        n = float(np.linalg.norm(d))
        if n > step:
            y[i] = y[i - 1] + d * (step / n)
    return y


def gauss_smooth(x, sigma_samples):
    """Gaussian smoothing along axis 0 (edges held)."""
    if sigma_samples < 0.5:
        return x
    r = int(3 * sigma_samples)
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma_samples) ** 2)
    k /= k.sum()
    pad = np.concatenate([np.repeat(x[:1], r, 0), x, np.repeat(x[-1:], r, 0)])
    if x.ndim == 1:
        return np.convolve(pad, k, "valid")
    return np.stack([np.convolve(pad[:, j], k, "valid") for j in range(x.shape[1])], 1)


class Curve:
    """Piecewise cubic Hermite through (t, value) keys (values: floats or arrays), tangents from the neighbours
    (Catmull-Rom on uneven times), flat at the ends and where a value turns back (no overshoot between keys);
    held outside. sample() evaluates many times at once (and the derivative)."""

    def __init__(self, keys=None):
        self.k = []
        for t, v in keys or []:
            self.add(t, v)
        self._ready = False

    def add(self, t, v):
        self.k.append((float(t), np.atleast_1d(np.array(v, float))))
        self._ready = False

    def _prep(self):
        self.k.sort(key=lambda kv: kv[0])
        out = []
        for t, v in self.k:
            if out and t - out[-1][0] < 1e-3:
                out[-1] = (t, v)
            else:
                out.append((t, v))
        self.k = out
        self.T = np.array([t for t, _ in out])
        self.V = np.stack([v for _, v in out]) if out else np.zeros((0, 1))
        n = len(out)
        M = np.zeros_like(self.V)
        for i in range(1, n - 1):
            m = (self.V[i + 1] - self.V[i - 1]) / (self.T[i + 1] - self.T[i - 1])
            d0 = self.V[i] - self.V[i - 1]
            d1 = self.V[i + 1] - self.V[i]
            M[i] = np.where(d0 * d1 <= 0, 0.0, m)
        self.M = M
        self._ready = True

    def __call__(self, t):
        if not self._ready:
            self._prep()
        if not len(self.k):
            raise ValueError("empty curve")
        T = self.T
        if t <= T[0]:
            return self.V[0].copy()
        if t >= T[-1]:
            return self.V[-1].copy()
        i = int(np.searchsorted(T, t)) - 1
        h = T[i + 1] - T[i]
        s = (t - T[i]) / h
        h00, h10, h01, h11 = 2 * s ** 3 - 3 * s ** 2 + 1, s ** 3 - 2 * s ** 2 + s, -2 * s ** 3 + 3 * s ** 2, s ** 3 - s ** 2
        return h00 * self.V[i] + h10 * h * self.M[i] + h01 * self.V[i + 1] + h11 * h * self.M[i + 1]

    def sample(self, ts, deriv=False):
        if not self._ready:
            self._prep()
        ts = np.asarray(ts, float)
        T, V, M = self.T, self.V, self.M
        if len(T) == 1:
            out = np.repeat(V[:1], len(ts), 0)
            return (out, np.zeros_like(out)) if deriv else out
        i = np.clip(np.searchsorted(T, ts) - 1, 0, len(T) - 2)
        h = (T[i + 1] - T[i])[:, None]
        s = np.clip((ts - T[i]) / h[:, 0], 0.0, 1.0)[:, None]
        p0, p1, m0, m1 = V[i], V[i + 1], M[i], M[i + 1]
        out = (2 * s ** 3 - 3 * s ** 2 + 1) * p0 + (s ** 3 - 2 * s ** 2 + s) * h * m0 + \
            (-2 * s ** 3 + 3 * s ** 2) * p1 + (s ** 3 - s ** 2) * h * m1
        if not deriv:
            return out
        d = ((6 * s ** 2 - 6 * s) * p0 + (-6 * s ** 2 + 6 * s) * p1) / h + (3 * s ** 2 - 4 * s + 1) * m0 + \
            (3 * s ** 2 - 2 * s) * m1
        d[(ts <= T[0]) | (ts >= T[-1])] = 0.0
        return out, d


class Samples:
    """A value sampled on a uniform time grid (linear interpolation, held outside)."""

    def __init__(self, t0, dt, vals):
        self.t0, self.dt, self.v = float(t0), float(dt), np.asarray(vals)

    def __call__(self, t):
        x = (t - self.t0) / self.dt
        n = len(self.v)
        if x <= 0:
            return self.v[0].copy() if self.v.ndim > 1 else float(self.v[0])
        if x >= n - 1:
            return self.v[-1].copy() if self.v.ndim > 1 else float(self.v[-1])
        i = int(x)
        f = x - i
        r = self.v[i] * (1 - f) + self.v[i + 1] * f
        return r if self.v.ndim > 1 else float(r)

    def many(self, ts):
        x = np.clip((np.asarray(ts) - self.t0) / self.dt, 0, len(self.v) - 1 - 1e-9)
        i = x.astype(int)
        f = x - i
        if self.v.ndim > 1:
            f = f[:, None]
        return self.v[i] * (1 - f) + self.v[i + 1] * f


# ---------------------------------------------------------------- pattern tables
# Rows: lead/follow CoM keys (label, a, b, facing relative to u in degrees) in the couple frame of the pattern's
# start (the lead's home a = 0; she starts in her anchor at a = A); steps (label, foot, kind). Labels: "1".."8",
# "&n" (the swung & after count n), "n.f" (a fraction of the way to the next count). G: the pairing's geometry for
# this instance: A anchor (her position at the stretch), C compression, S the lead's home shift on a pass, W the
# passing lane's half-width, T travel.

def lab_off(label, sw):
    """Beats from the pattern's count 1 to a label."""
    if label == "end":
        return None
    if label.startswith("&"):
        return int(label[1:]) - 1 + sw
    return float(label) - 1


def rc(s):
    """Raised cosine 0 -> 1 (zero speed at both ends)."""
    s = min(max(s, 0.0), 1.0)
    return 0.5 - 0.5 * math.cos(math.pi * s)


_TRAP = {}


def trap(s, a=0.3, d=0.22):
    """Travel 0 -> 1 with a trapezoid of speed (cosine-smoothed): she is sent (speeds up over the first `a`), carries
    her momentum, and is caught over the last `d` (the stretch or the compression stops her, firmly)."""
    s = min(max(s, 0.0), 1.0)
    key = (a, d)
    if key not in _TRAP:
        u = np.linspace(0, 1, 401)
        v = np.ones_like(u)
        m = u < a
        v[m] = 0.5 - 0.5 * np.cos(math.pi * u[m] / a)
        m = u > 1 - d
        v[m] = 0.5 + 0.5 * np.cos(math.pi * (u[m] - (1 - d)) / d)
        x = np.concatenate([[0.0], np.cumsum(0.5 * (v[1:] + v[:-1]))])
        _TRAP[key] = (u, x / x[-1])
    u, x = _TRAP[key]
    return float(np.interp(s, u, x))


def caught(s):
    return trap(s, 0.32, 0.22)


def ramp(b, b0, b1, x0, x1, f=None):
    f = f or rc
    return x0 + (x1 - x0) * f((b - b0) / (b1 - b0))


def bump(b, b0, b1, amp):
    s = (b - b0) / (b1 - b0)
    return amp * math.sin(math.pi * s) if 0 < s < 1 else 0.0


def ease_keys(a, b, v0, v1, n=8, f=None):
    """Keys (label, value) for an unhurried move from count a to count b: a minimum-jerk profile (no quick start; its
    peak speed 1.875 times the mean), sampled n + 1 times so the curve through them keeps that shape (human
    interventions 12: "all of the vertical hand movements are way too fast"). f: another profile (0..1 -> 0..1)."""
    f = f or smoother
    return [(f"{a + (b - a) * i / n:.4f}", v0 + (v1 - v0) * f(i / n)) for i in range(n + 1)]


def smooth3(s):
    """The cubic ease, s^2 (3 - 2 s): still at both ends, its peak speed 1.5 times the mean (the minimum-jerk's 1.875)."""
    s = min(max(s, 0.0), 1.0)
    return s * s * (3.0 - 2.0 * s)


def keys(fn, b_from, b_to, step=0.25):
    """Dense plan keys from a profile fn(b) -> (a, b_lat, facing) at quarter beats (labels 'n.ff')."""
    out = []
    x = b_from
    while x <= b_to + 1e-6:
        a_, l_, y_ = fn(x)
        out.append((f"{x:.3f}", a_, l_, y_))
        x += step
    return out


def bez(p0, d0, p1, d1, s):
    """A cubic Bezier from p0 heading d0 to p1 heading d1 (handles a third of the chord)."""
    p0, p1, d0, d1 = (np.asarray(v, float) for v in (p0, p1, d0, d1))
    L = np.linalg.norm(p1 - p0) / 3
    c0, c1 = p0 + unit(d0) * L, p1 - unit(d1) * L
    return (1 - s) ** 3 * p0 + 3 * (1 - s) ** 2 * s * c0 + 3 * (1 - s) * s ** 2 * c1 + s ** 3 * p1


ANCHOR6 = [("5", "anchor"), ("&5", "anchor"), ("6", "anchor")]
ANCHOR8 = [("7", "anchor"), ("&7", "anchor"), ("8", "anchor")]


def _steps(first, rows):
    """Alternating feet from `first` for rows of (label, kind)."""
    other = {"L": "R", "R": "L"}
    f = first
    out = []
    for lab, kind in rows:
        out.append((lab, f, kind))
        if kind != "tap":
            f = other[f]
    return out


LEAD_BACK = 0.11      # how far the lead keeps easing back as she walks in (the couple travels the slot)


def _rock(b, rock):
    """His prep for 1: he settles back from the & before 1 (as far as her arms allow: the stretch), so his body leads
    her in before she leaves her anchor (human interventions 10)."""
    return ramp(b, 0.5, 1.3, 0.0, -rock)


def _lead_rock(b, Lf, x_fwd, b_fwd, n_end, rock=0.12, b_hold=3.8):
    """The lead's line along the slot in a sugar-push family pattern: his prep (the rock back from the & before 1, as
    far as her arms allow: the stretch), easing on back while she walks in (LEAD_BACK by b_hold, so she travels
    further) in one motion, forward to x_fwd by b_fwd (he receives and sends), settle back to Lf by the end."""
    if b < b_hold:
        return _rock(b, rock) + ramp(b, 0.9, b_hold, 0.0, -LEAD_BACK, lambda x: trap(x, 0.3, 0.45))
    if b < b_fwd:
        return ramp(b, b_hold, b_fwd, -rock - LEAD_BACK, x_fwd)
    return ramp(b, b_fwd, n_end, x_fwd, Lf)


def pat_SP(G):
    A, C = G["A"], G["C"]
    Lf = -0.01

    Cp = C + _lead_rock(3.75, Lf, 0.03, 4.6, 6.0, G["rock"], b_hold=3.45)      # her place at the compression

    def fol(b):
        if b < 3.75:
            return ramp(b, 1.1, 3.75, A, Cp, caught), 0.0, 180
        return ramp(b, 3.75, 5.75, Cp, Lf + A, caught), 0.0, 180
    return dict(
        n=6, switch=False, hands=2, stretch="1", comp="4", anchor="5",
        lead=keys(lambda b: (_lead_rock(b, Lf, 0.03, 4.6, 6.0, G["rock"], b_hold=3.45), 0.0, 0), 0.75, 6.0),
        follow=keys(fol, 1.0, 6.0),
        lsteps=_steps("L", [("1", "step"), ("2", "step"), ("3", "tap"), ("4", "step")] + ANCHOR6),
        fsteps=_steps("R", [("1", "step"), ("2", "step"), ("3", "tap"), ("4", "step")] + ANCHOR6))


# the held sugar push (round 27, decisions 71 and 79): six counts over ten beats, danced to chorus 2's sung counts. Its own
# counts as labels 1 to 10, beat by beat: 1, 2 the walk in ("One, two"); 3 and 4 the reel ("reel me in": he draws her in over
# two beats from arm's length, the connection's stretch carried, her one short step on 4); 5 the tap, the dancers' 3, in the
# compression ("Sugar"); 6 the compression held; 7 the step back, their 4 ("push"); 8 a beat's travel; 9 & 10 the anchor, their
# 5&6 ("Five and six"). SPH_HOLD (from, to) her compression held still under his steady frame and braked, as the whips'
# closed holds are; SPH_SWAY (from, to, share) both dancers' hips' sway held back through the reel and the hold
SPH_HOLD = (5.0, 7.0)
# a follow's running median of her lag (and its smoothing for her facing) doesn't reach across a gap of LAG_GAP[1] beats or more
# in her connected steps starting from beat LAG_GAP[0] on: a walk round the floor (round 27; None: it reaches across)
LAG_GAP = (96, 20)
SPH_SWAY = (2.5, 7.0, 0.3)
SPH_LEAD_BACK_EXTRA = 0.0     # his ease back over the reel, more than a sugar push's LEAD_BACK (m; round 27, G2: 0.04 and her
#                               travel 4 cm longer)
# her approach's progress (0 -> 1) from her anchor (count 1.1) to the compression (5), as (share of the time, share of the way)
# through a smooth curve: eased in over half a beat, then steady (about 0.22 m a beat) from 1.6 to 4.2, so the foot she stands
# on from 2 to 4 is never far from under her, slowing into his frame by 5. (Round 27, G2: one eased approach took her body 43 cm
# past the foot of 2 before her step of 4 landed, her hips 10.5 cm down)
SPH_REEL_PTS = [(0.0, 0.0), (0.038, 0.002), (0.103, 0.034), (0.167, 0.121), (0.231, 0.215), (0.359, 0.36), (0.487, 0.5),
                (0.615, 0.645), (0.744, 0.79), (0.795, 0.85), (0.897, 0.96), (1.0, 1.0)]
# (round 27, G3: a sugar push's values at its keys to 1.75, so her step of 1 lands as a sugar push's does and the swing into it,
# the last half beat before the held push's 1, is the accepted one's; then steady at about 0.2 m a beat. Taken a sugar push's to
# 2.25, her walk in surged to 0.74 m/s at 2.5 and all but stopped at 3)
SPH_BLEND = (1.25, 2.0)       # her walk in turning from a sugar push's into this one's over these counts
# her trailing foot in the reel (the foot of 2) lifts this soon after her step of 4 lands, toward the tap (s; round 27, G3: at
# the usual 0.12 s after, both feet still down 42 cm apart with her body 35 cm past the trailing one, her hips 6.1 cm down)
SPH_TAP_LIFT_S = 0.03
_SPH_REEL_C = Curve([(a_, [b_]) for a_, b_ in SPH_REEL_PTS])
SPH_REEL_EASE = lambda x: float(_SPH_REEL_C(min(max(x, 0.0), 1.0))[0])
# her tap and his in the held compression land this far forward of the body (m; the other taps 0.11): a touch beside the
# standing foot, not toward the partner's (round 27, G2: his right foot and her left tapping toward each other met, 2.5 cm)
SPH_TAP_FWD = 0.04
# a step after a tap more than TAP_REST_BEATS beats before it (the held sugar push's step back on 4): the tapped foot rests
# where it tapped until a beat before the step, then lifts as a step after a tap does (round 27, G2: lifting just after the
# tap, it hovered up to 10 cm off the floor through the held beat; None: off)
TAP_REST_BEATS = 1.5
# a follow left standing by her lead's exit turns her body after him as he goes, from this beat on: (share of the way to facing
# him, most degrees a beat, how many beats ahead of her his place is taken, from beat), her head the rest (round 28: her head
# alone turned 57-70 degrees on her shoulders for ten beats; None: she faces where he was)
EXIT_WATCH = (0.75, 25.0, 0.5, 168)
# his send on the & before the push: forward this far (m) over 6.0 to 6.7, then settling back to his place; and her way out
# from 6.4 to her anchor, quick to start (she is pushed, her step back on 7) and caught by the stretch
SPH_SEND_M = 0.12
SPH_SEND_T = (1.0, 0.3)       # his send from, to (counts before SPH_HOLD's end)
SPH_OUT_FROM = 0.6            # and her way out from this many counts before it
SPH_OUT_EASE = lambda x: trap(x, 0.15, 0.35)


def pat_SPH(G):
    A, C = G["A"], G["C"]
    Lf = -0.01
    rock = G["rock"]
    h0, h1 = SPH_HOLD

    def lx(b):
        # his line along the slot: the prep (the rock back from the & before 1) and his ease back over the walk in as a sugar
        # push's (so what leads into its 1 is a sugar push's), more over the reel as he draws her in, still through the held
        # compression, forward on the & before the push (he sends her), and settling back to his place by the end
        if b < h0:
            return _rock(b, rock) + ramp(b, 0.9, 3.45, 0.0, -LEAD_BACK, lambda x: trap(x, 0.3, 0.45)) + \
                ramp(b, 3.45, h0, 0.0, -SPH_LEAD_BACK_EXTRA)
        back_ = -rock - LEAD_BACK - SPH_LEAD_BACK_EXTRA
        s0_, s1_ = h1 - SPH_SEND_T[0], h1 - SPH_SEND_T[1]
        if b < s0_:
            return back_
        if b < s1_:
            return ramp(b, s0_, s1_, back_, back_ + SPH_SEND_M)
        return ramp(b, s1_, 10.0, back_ + SPH_SEND_M, Lf)

    Cp = lx(h0) + C               # her place in the compression
    Csp = C + _lead_rock(3.75, Lf, 0.03, 4.6, 6.0, rock, b_hold=3.45)   # (a sugar push's, for her first steps)

    def fol(b):
        if b < h0:
            # one approach from her anchor into the compression over the walk in and the reel (SPH_REEL_EASE): her walk in a
            # sugar push's, turning into this one's over SPH_BLEND, so what leads into its 1 is a sugar push's
            a_sp = ramp(b, 1.1, 3.75, A, Csp, caught)
            w_ = min(max((b - SPH_BLEND[0]) / (SPH_BLEND[1] - SPH_BLEND[0]), 0.0), 1.0)
            w_ = w_ * w_ * (3 - 2 * w_)
            return a_sp + w_ * (ramp(b, 1.1, h0, A, Cp, SPH_REEL_EASE) - a_sp), 0.0, 180
        if b < h1 - SPH_OUT_FROM:
            return Cp, 0.0, 180
        return ramp(b, h1 - SPH_OUT_FROM, 9.75, Cp, Lf + A, SPH_OUT_EASE), 0.0, 180
    rows = [("1", "step"), ("2", "step"), ("4", "step"), ("5", "tap"), ("7", "step"), ("8", "step"),
            ("9", "anchor"), ("&9", "anchor"), ("10", "anchor")]
    return dict(
        n=10, switch=False, hands=2, stretch="1", comp="5", anchor="9", hold=(h0, h1 - SPH_OUT_FROM),
        lead=keys(lambda b: (lx(b), 0.0, 0), 0.75, 10.0),
        follow=keys(fol, 1.0, 10.0),
        lsteps=_steps("L", rows), fsteps=_steps("R", rows))


def pat_XSP(G):
    A, C = G["A"], G["C"]
    Lf = -0.02

    lr = lambda b: _lead_rock(b, Lf, 0.04, 5.0, 8.0, G["rock"], b_hold=3.6)

    out_ = 4.6 + (XSP_OUT_LATE[1] if (XSP_OUT_LATE and G.get("b0", -1) >= XSP_OUT_LATE[0]) else 0.0)

    def fol(b):
        if b < 3.6:
            return ramp(b, 1.1, 3.6, A, C + 0.02 + lr(3.6), caught), 0.0, 180
        if b < out_:
            # held in the compression: she gives way to his frame coming forward a fifth of a beat after it comes
            lag_ = XSP_GIVE_LAG_LATE[1] if (XSP_GIVE_LAG_LATE and G.get("b0", -1) >= XSP_GIVE_LAG_LATE[0]) else XSP_GIVE_LAG
            return C + 0.02 + lr(max(3.6, b - lag_)) - bump(b, 3.6, out_, 0.015), 0.0, 180
        lag_ = XSP_GIVE_LAG_LATE[1] if (XSP_GIVE_LAG_LATE and G.get("b0", -1) >= XSP_GIVE_LAG_LATE[0]) else XSP_GIVE_LAG
        return ramp(b, out_, 7.7, C + 0.02 + lr(out_ - lag_), Lf + A, caught), 0.0, 180
    return dict(
        n=8, switch=False, hands=2, stretch="1", comp="4", anchor="7",
        lead=keys(lambda b: (lr(b), 0.0, 0), 0.75, 8.0),
        follow=keys(fol, 1.0, 8.0),
        lsteps=_steps("L", [("1", "step"), ("2", "step"), ("3", "step"), ("&3", "step"), ("4", "step"),
                            ("5", "step"), ("6", "step")] + ANCHOR8),
        fsteps=_steps("R", [("1", "step"), ("2", "step"), ("3", "step"), ("&3", "step"), ("4", "step"),
                            ("5", "step"), ("6", "step")] + ANCHOR8))


# the tuck turn: her turn from this count, over this many beats, easing in and out over this share of it, so she is
# half round as her right foot lands on 5 and it steps along her way. Round 24 has round 15's timing again (decisions 68,
# human interventions 33: "I prefer late timing over impossible geometry or dangerous movements"): half round at about
# 5.1, all round by 5.8, about 0.4 beat later than on 4, with her legs apart. (Round 14: 3.75, 1.55, 0.15, her 280 round by
# 5 with her way back on her left, and the right foot landed across the left; round 16 to 23: back on 4, 3.7, 1.62, 0.15,
# half round by 4.73, her legs through each other 45 -> 22 frames in the tuck turns)
TUCK_TURN = (3.91, 1.94, 0.25)
# her way back to her anchor in the tuck turn, as knots (count, share of the way), or None for an even way back over 3.7 to
# 5.75, as round 15 has it (round 24). Rounds 16 to 23 held it while she pivoted on 4, ((3.7, 0), (4.3, 0.35), (5.0, 0.45),
# (5.75, 1)), for the turn on 4; before a rotation's release it is always even (sent on after 5, she was still going at 0.9
# m/s as the hands opened, and read as walking off before he let go)
TUCK_TRAVEL = None
# (a couple whose lead is less than TUCK_EQ_DH_M taller than her: less of her way back before she pivots on 4 and while she
# turns, so she is nearer him with her back to him, where his hand can't reach over her head from further; rounds 19 and 20:
# ((3.7, 0), (4.3, 0.12), (5.0, 0.2), (5.75, 1)). Round 24: off. Timed for the turn on 4, it sends 80% of her way back while she
# turns her second half: her legs through each other in follow6's tuck turns, and her raised arm into his head at 5.5)
TUCK_TRAVEL_EQ = None
TUCK_EQ_DH_M = 0.06
# her right foot on 5 as a small step under her as it lands, (forward, left) of her pelvis then, in her frame, or None: it
# lands as TUCK_STEPS places it (round 24, as round 15; rounds 16 to 23: (-0.04, -0.14), for the turn on 4, about 260
# degrees round as it landed)
TUCK_STEP5_UNDER = None
# her steps of the tuck turn that keep the lag she had before it: her anchor's, &5 and 6 (round 24). Without, they take the
# lag the turn reads (she runs behind the plan as she turns) and her facing, keyed to her steps, finished later: her raised
# arm past the shoulder gate in 53 arm-frames of the tuck turns, 21 with these (16 from 5, but her turn 0.15 beat earlier
# than round 15's; 58 from 3). Rounds 16 to 23: 3 to 6, with her way back held while she pivoted on 4; round 15: none
TUCK_LAG_KEPT = ("&5", "6")
# where her steps of the turn land against where the plan puts them, in her own frame as each lands (forward, left; m): 4 a
# little along her way, 5 behind her right hip and &5 wide to her left, so the legs stay apart as she turns on over them. With
# a lead at least TUCK_TALL_DH_M taller her step of 4 goes 10 cm along her way, as round 15 placed it for everyone (round 24:
# at 10 cm with his step in, round 19's, the others' hips dropped 6 to 7.3 cm as it landed at 3.9, the Follow's deepest; at
# 5 cm for everyone, a tall lead's follow2 had her legs through each other at 5.2 of rotation 1's tuck at 66, 2 frames)
TUCK_STEPS = {"4": (-0.06, 0.02), "5": (-0.10, -0.08), "&5": (-0.06, 0.14)}
TUCK_STEPS_TALL = {"4": (-0.10, 0.0)}
# stage 3v of round 42 (human interventions 69 and 70, decisions 198 and 199): the main couple's tuck turn driven by his push. Her
# facing from the turn model of stage 3u (scratch/m3_dance/r42/model3u.py, fitted on QH7yD5's bodies): his step forward through his held
# frame at her hand's lever from her pivot ball gives the torque; with her inertia, the ball's friction, a little drag and the anchor's
# brake she starts with the push, picks up through it, carries and comes to rest by 5.85. Per (follow, b0): counts, her hips' share of
# the turn (her facing), and her shoulders' lead over her hips (degrees along her turn: her chest's frame). Her facing keys take no lag
# (her turn answers his step, not her steps), her travel is held over 4 to 5 (her centre over her left ball, braked) and taken on 5 (a
# step back, not a second pivot), her chest unwinds into the push. TUCK_MODEL_ON: the tucks it plays for.
TUCK_MODEL = {("follow3", 60): {"counts": [3.0, 3.0625, 3.125, 3.1875, 3.25, 3.3125, 3.375, 3.4375, 3.5, 3.5625, 3.625, 3.6875, 3.75, 3.8125, 3.875, 3.9375, 4.0, 4.0625, 4.125, 4.1875, 4.25, 4.3125, 4.375, 4.4375, 4.5, 4.5625, 4.625, 4.6875, 4.75, 4.8125, 4.875, 4.9375, 5.0, 5.0625, 5.125, 5.1875, 5.25, 5.3125, 5.375, 5.4375, 5.5, 5.5625, 5.625, 5.6875, 5.75, 5.8125, 5.875, 5.9375, 6.0, 6.0625, 6.125, 6.1875, 6.25, 6.3125, 6.375, 6.4375, 6.5], "hips_share": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0002, 0.0013, 0.0041, 0.0101, 0.0212, 0.038, 0.0612, 0.0908, 0.1269, 0.1672, 0.2105, 0.2555, 0.301, 0.3458, 0.3894, 0.4316, 0.472, 0.5109, 0.5481, 0.5838, 0.6178, 0.6503, 0.6813, 0.711, 0.7391, 0.7657, 0.7911, 0.8152, 0.8379, 0.8594, 0.8796, 0.8986, 0.9166, 0.9332, 0.9487, 0.9626, 0.9749, 0.9845, 0.9914, 0.9956, 0.9978, 0.9989, 0.9994, 0.9997, 0.9999, 0.9999, 1.0, 1.0, 1.0, 1.0], "lead_deg": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.11, 0.5, 1.37, 2.82, 4.92, 7.53, 10.43, 13.28, 15.72, 17.64, 18.97, 19.72, 19.8, 19.46, 18.92, 18.26, 17.57, 16.86, 16.16, 15.45, 14.76, 14.11, 13.45, 12.81, 12.19, 11.58, 10.99, 10.41, 9.85, 9.3, 8.76, 8.24, 7.73, 7.23, 6.68, 6.01, 5.18, 4.15, 2.92, 1.68, 0.85, 0.44, 0.22, 0.11, 0.05, 0.03, 0.02, 0.01, 0.0, 0.0]},
              ("follow3", 84): {"counts": [3.0, 3.0625, 3.125, 3.1875, 3.25, 3.3125, 3.375, 3.4375, 3.5, 3.5625, 3.625, 3.6875, 3.75, 3.8125, 3.875, 3.9375, 4.0, 4.0625, 4.125, 4.1875, 4.25, 4.3125, 4.375, 4.4375, 4.5, 4.5625, 4.625, 4.6875, 4.75, 4.8125, 4.875, 4.9375, 5.0, 5.0625, 5.125, 5.1875, 5.25, 5.3125, 5.375, 5.4375, 5.5, 5.5625, 5.625, 5.6875, 5.75, 5.8125, 5.875, 5.9375, 6.0, 6.0625, 6.125, 6.1875, 6.25, 6.3125, 6.375, 6.4375, 6.5], "hips_share": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0001, 0.001, 0.0044, 0.0125, 0.0283, 0.0524, 0.0849, 0.1246, 0.1691, 0.2147, 0.2603, 0.3051, 0.3484, 0.3903, 0.4307, 0.4696, 0.5068, 0.5425, 0.5768, 0.6097, 0.641, 0.671, 0.6997, 0.727, 0.753, 0.7777, 0.8013, 0.8237, 0.8448, 0.8648, 0.8837, 0.9016, 0.9184, 0.9341, 0.9488, 0.9622, 0.9738, 0.9834, 0.9907, 0.9952, 0.9975, 0.9987, 0.9994, 0.9997, 0.9998, 0.9999, 1.0, 1.0, 1.0, 1.0], "lead_deg": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.06, 0.47, 1.65, 3.85, 7.04, 10.81, 14.6, 17.72, 19.35, 19.84, 19.73, 19.31, 18.73, 18.08, 17.41, 16.74, 16.07, 15.41, 14.76, 14.14, 13.52, 12.92, 12.34, 11.77, 11.21, 10.68, 10.15, 9.62, 9.12, 8.64, 8.16, 7.69, 7.24, 6.79, 6.31, 5.72, 4.97, 4.08, 3.02, 1.84, 0.96, 0.49, 0.25, 0.12, 0.06, 0.03, 0.01, 0.01, 0.0, 0.0]}}
TUCK_MODEL_ON = {("follow3", 60)}
TUCK_MODEL_HOLD = (4.05, 5.0, 5.5, 0.62)    # her travel: to the pivot place by 4.0, held to 5.0, on to the anchor's end by 5.5; the pivot place's share of the way
TUCK_MODEL_SHIFT = 0.12                     # counts: a key at count b takes the model's value at b + this (her keys sit KAPPA after the count)
TUCK_MODEL_STEPS = {"4": (0.0, 0.0), "5": (0.0, 0.0), "&5": (-0.06, 0.14)}   # (round 3: 4 moved so its ball lands under her held centre, 6.6 cm off in round 2; 5 under where her centre goes, its ball dragged 8-10 mm in rounds 1-2)
TUCK_MODEL_FFRAME = (("1.8", 0.0), ("2.45", 32.0), ("3.4", 32.0), ("3.95", 0.0))   # her chest's wind-up, unwound into his push
TUCK_MODEL_BRAKE = (4.15, 4.95, 10.0)         # counts, and a multiple of brake_mu: her centre braked over her pivot ball (his step in comes within d_min: she is sent back to her pivot place by 4.25)
TUCK_MODEL_LEAD_SCALE = 0.5                 # her shoulders' lead over her hips as her chest's frame, scaled (the chest's other twists add to it)
# the joined hands start down when she is about three-quarters round (decisions 14; from, to; counts): round 15's start with
# the turn at round 15's timing (round 24; rounds 16 to 23: from 4.6, with the turn on 4)
TUCK_DOWN = (5.0, 6.8)
# (round 19: to 6.8, was 6.4: with him stepped in, the hand is higher at 4.6 and came down at 1.26 to 1.43 m/s)
# his step in toward her through her turn, held until she is round (m; in from, in by, out from, out by; counts): so his hand
# can be over her head rather than behind it (round 19, decisions 29: her arm 117 -> 72 arm-frames over by the gate)
TUCK_LEAD_IN = (0.25, 3.7, 4.3, 5.3, 6.5)
# in tuck turns from TUCK_COMP_LATE[0] on, her compression this much further from him (m; round 28: as she turned on 4 with him
# stepping in, every tuck turn of beats 168-222 had their noses 22.9 to 24.9 cm apart, the audit's least 25; None: off)
TUCK_COMP_LATE = (168, 0.03)
# and his step in as she turns (TUCK_LEAD_IN, TUCK_LEAD_IN_TALL) scaled by TUCK_LEAD_IN_LATE[1] and begun TUCK_LEAD_IN_LATE[2]
# counts later from TUCK_LEAD_IN_LATE[0] on (round 28; None: as it is)
TUCK_LEAD_IN_LATE = None
# (for a lead at least TUCK_TALL_DH_M taller than her a shorter step in: his hand reaches over her head from further, and his
# body stepping in under the raised hand took it to 1.34 m/s and the hand coming down to 1.26; round 21, open question 71)
TUCK_LEAD_IN_TALL = (0.12, 3.7, 4.3, 5.3, 6.5)
TUCK_TALL_DH_M = 0.15
# (and before a rotation's release, where the hand comes down sooner, his step in, or None as the others'. Round 24 tried (0.12,
# 3.7, 4.3, 5.0, 6.2): the arms clear but follow0's release read as early, and her arm past the shoulder gate 18 more: off)
TUCK_LEAD_IN_RELEASE = None
# and his steps of the tuck placed by label, (forward, left) of where they land (round 22: his left foot of 4 back 9 cm, as
# her right foot swings into 5 past it: Lead 1's was 5.4 cm from follow1's in verse 1's tuck at 20, 2.75 cm in on the feet)
TUCK_LEAD_STEPS_TALL = {"4": (-0.09, 0.0)}
# (sooner where the next thing needs the hand: the hands open for a rotation a beat before its release, and an underarm
# pass starts its raise on the 0.3 before its 1; cut short there, the hand came down at 1.1 to 1.5 m/s)
# (round 24: with the turn at round 15's timing, from 4.7 and 4.55 as round 15 had them the hand started down with her a
# quarter to half round: her arm went 69 degrees behind her side line at 5.13 in rotation 1's tuck at 60 before an underarm
# pass, the joined hands at 1.37 m/s before rotation 1 and her hand at 1.02. Rounds 16 to 23: 4.45 to 6.2 and 4.5 to 6.3.)
# Before a release the hands let go over 6 to 6.6 and a raised hand is cut to down at 6.7 (Plan._rotate)
TUCK_DOWN_RELEASE = (4.85, 6.5)
# (and before a release its profile: "cubic", the cubic ease, whose peak speed is 1.5 times the mean rather than the
# minimum-jerk's 1.875, for the short time the fixed release leaves; None: the minimum-jerk, as every other hand move)
TUCK_DOWN_RELEASE_EASE = "cubic"
# (for a near-equal couple before a release, or None as the others: his raised arm came down onto hers and hers onto his chest
# as the hand came down from 4.85, round 24)
TUCK_DOWN_RELEASE_EQ = (5.1, 6.85)
TUCK_DOWN_UAP = (4.9, 6.8)
# the hands of a couple whose raised hand is still coming down at the beat before a rotation's release let go this much later
# (beats; the others over 6 to 6.6 of the pattern before, Plan._rotate): a near-equal couple's, with its later hand-down, a
# quarter beat, so the arm comes down later and no faster. (For every such couple, round 24 tried 0.2 with the hand down from
# 5.0: follow0 read as walking off before the hands opened, as when the hand comes down after 6.5: off)
ROT_LETGO_LATE = 0.0
ROT_LETGO_LATE_EQ = 0.25
# an underarm pass after a tuck turn starts its raise later (over 0.8 to 2.6, not 0.3 to 2.1, as long; counts),
# so the tuck turn's hand can come down after she is round (round 24)
UAP_RAISE_AFTER_TUCK = (0.8, 2.6)


def mono_path(b, knots):
    """0..1 along monotone knots [(count, share)], a monotone cubic through them, still at both ends."""
    xs = np.array([k[0] for k in knots], float); ys = np.array([k[1] for k in knots], float)
    if b <= xs[0]:
        return float(ys[0])
    if b >= xs[-1]:
        return float(ys[-1])
    h = np.diff(xs); dl = np.diff(ys) / h
    m = np.zeros(len(xs))
    for i in range(1, len(xs) - 1):
        m[i] = 0.0 if dl[i - 1] * dl[i] <= 0 else 3 * (h[i - 1] + h[i]) / ((2 * h[i] + h[i - 1]) / dl[i - 1] + (h[i] + 2 * h[i - 1]) / dl[i])
    i = int(np.searchsorted(xs, b)) - 1
    t = (b - xs[i]) / h[i]
    h00, h10, h01, h11 = 2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t, -2 * t ** 3 + 3 * t ** 2, t ** 3 - t ** 2
    return float(h00 * ys[i] + h10 * h[i] * m[i] + h01 * ys[i + 1] + h11 * h[i] * m[i + 1])


def pat_TUCK(G):
    """Tuck turn ('sugar tuck'), built from the follow's side (human interventions 10 to 12): what she will do is
    readable before she does it, and the hand is already up on 3. From 1 his left hand draws her right hand across
    toward her left hip and his frame turns counter-clockwise (the tuck, readable by about 2), and from 1 the hand
    starts rising out of it, one continuous scoop, unhurried (a minimum-jerk raise over 1.85 beats): it is up by 3. Her
    hips and, more, her shoulders wind up against the coming turn, answering the tuck, by 2&. She turns on 4, over
    4 & 5; the hand stays up until she is about three-quarters round and comes down slowly into her anchor."""
    A, C = G["A"], G["C"]
    Lf = -0.02
    lr = lambda b: _lead_rock(b, Lf, 0.04, 4.4, 6.0, G["rock"], b_hold=3.4)
    Cp = C + 0.02 + lr(3.7)
    if TUCK_COMP_LATE is not None and G.get("b0", 0) >= TUCK_COMP_LATE[0]:
        Cp += TUCK_COMP_LATE[1]         # (her compression a little further from him: round 28)

    MK_ = (G.get("pair", "/").split("/")[1], int(G.get("b0", -1)))
    TM_ = TUCK_MODEL.get(MK_) if MK_ in TUCK_MODEL_ON else None

    def fol(b):
        lat = -bump(b, 1.6, 5.6, 0.06)
        if TM_ is not None and b >= 3.0:
            # (stage 3v: her facing from the model from 3; her travel as before to 3.7, then held over her pivot and taken on 5)
            h0_, h1_, h2_, sh_ = TUCK_MODEL_HOLD
            P4_ = Cp + sh_ * (Lf + A - Cp)
            if b < 3.7:
                a_ = ramp(b, 1.1, 3.7, A, Cp, caught)
            else:
                a_ = ramp(b, 3.7, h0_, Cp, P4_, caught) if b < h0_ else (P4_ if b < h1_ else ramp(b, h1_, h2_, P4_, Lf + A, caught))
            y_ = 190 - 370 * float(np.interp(b + TUCK_MODEL_SHIFT, TM_["counts"], TM_["hips_share"]))
            return a_, lat, y_
        if b < 3.7:
            a_ = ramp(b, 1.1, 3.7, A, Cp, caught)
        else:
            trv_ = TUCK_TRAVEL_EQ if (TUCK_TRAVEL_EQ is not None and G.get("dh", 1.0) < TUCK_EQ_DH_M) else TUCK_TRAVEL
            a_ = ramp(b, 3.7, 5.75, Cp, Lf + A, caught) if (G.get("to_release") or trv_ is None) else \
                Cp + (Lf + A - Cp) * mono_path(b, trv_)
        # her facing keys sit KAPPA after the count (with her weight) and her lag adds to that: keyed a little early
        if b < TUCK_TURN[0]:
            y_ = ramp(b, 1.9, 2.6, 180, 190)
        else:
            y_ = 190 - 370 * trap((b - TUCK_TURN[0]) / TUCK_TURN[1], TUCK_TURN[2], TUCK_TURN[2])
        return a_, lat, y_

    def lead(b):
        y_ = ramp(b, 1.0, 1.65, 0, 10) if b < 3.0 else ramp(b, 3.0, 4.0, 10, 0)
        m_, b0_, b1_, b2_, b3_ = TUCK_LEAD_IN_RELEASE if (TUCK_LEAD_IN_RELEASE is not None and G.get("to_release")) else \
            TUCK_LEAD_IN_TALL if G.get("dh", 0.0) >= TUCK_TALL_DH_M else TUCK_LEAD_IN
        if TUCK_LEAD_IN_LATE is not None and G.get("b0", 0) >= TUCK_LEAD_IN_LATE[0]:
            m_ *= TUCK_LEAD_IN_LATE[1]      # (round 28)
            b0_, b1_ = b0_ + TUCK_LEAD_IN_LATE[2], b1_ + TUCK_LEAD_IN_LATE[2]
        a_ = lr(b) + m_ * smoother((b - b0_) / (b1_ - b0_)) * (1.0 - smoother((b - b2_) / (b3_ - b2_)))
        return a_, bump(b, 1.0, 4.6, 0.03), y_
    if TM_ is not None:
        # (stage 3v: the turn model's tuck: her facing keys every 1/16 count through the turn, no lag; 5 a step back; her chest's
        # wind-up unwound into the push and her shoulders' lead over her hips as her chest's frame; her centre braked over her pivot)
        fk_ = keys(fol, 1.0, 3.0, step=0.125)[:-1] + keys(fol, 3.0, 6.0, step=0.0625)
        ff_ = [kv for kv in TUCK_MODEL_FFRAME if float(kv[0]) <= 3.4] + [(f"{c_:.4f}".rstrip("0").rstrip("."), round(min(32.0, 32.0 * (1.0 - smoother((c_ - 3.4) / 0.55))) - TUCK_MODEL_LEAD_SCALE * l_, 2)) for c_, l_ in zip(TM_["counts"], TM_["lead_deg"]) if 3.45 <= c_ <= 6.0] + [("6.25", 0.0)]
        return dict(
            n=6, switch=False, hands=2, stretch="1", comp="3", anchor="5",
            lead=keys(lead, 0.75, 6.0), follow=fk_, fol_yaw_conn=False, pivot_brake=TUCK_MODEL_BRAKE, tuck_model=MK_,
            lsteps=_steps("L", [("1", "step"), ("2", "step"), ("3", "tap"), ("4", "step")] + ANCHOR6),
            fsteps=[("1", "R", "step"), ("2", "L", "step"), ("3", "R", "step"), ("4", "L", "pivot"), ("5", "R", "step"),
                    ("&5", "L", "anchor"), ("6", "R", "anchor")],
            release=[("RL", "0.9", "1.7")],
            tuck=ease_keys(0.95, 1.75, 0.0, 1.0, 6) + ease_keys(2.15, 2.95, 1.0, 0.0, 6)[1:],
            raise_=ease_keys(1.1, 2.95, 0.0, 1.0) + ease_keys(TUCK_DOWN[0], TUCK_DOWN[1], 1.0, 0.0)[1:],
            lframe=[("1.0", 0.0), ("1.6", 20.0), ("3.0", 20.0), ("4.0", 0.0)],
            fframe=ff_)
    return dict(
        n=6, switch=False, hands=2, stretch="1", comp="3", anchor="5",
        lead=keys(lead, 0.75, 6.0), follow=keys(fol, 1.0, 6.0, step=0.125),
        lsteps=_steps("L", [("1", "step"), ("2", "step"), ("3", "tap"), ("4", "step")] + ANCHOR6),
        fsteps=[("1", "R", "step"), ("2", "L", "step"), ("3", "R", "step"), ("4", "L", "pivot"), ("5", "R", "pivot"),
                ("&5", "L", "anchor"), ("6", "R", "anchor")],
        release=[("RL", "0.9", "1.7")],
        tuck=ease_keys(0.95, 1.75, 0.0, 1.0, 6) + ease_keys(2.15, 2.95, 1.0, 0.0, 6)[1:],
        raise_=ease_keys(1.1, 2.95, 0.0, 1.0) + ease_keys(TUCK_DOWN[0], TUCK_DOWN[1], 1.0, 0.0)[1:],
        lframe=[("1.0", 0.0), ("1.6", 20.0), ("3.0", 20.0), ("4.0", 0.0)],
        fframe=[("1.8", 0.0), ("2.45", 32.0), ("3.45", 32.0), ("4.05", 0.0)])


def pat_SPIN(G):
    A, C = G["A"], G["C"]
    Lf = -0.04

    Cp = C + 0.06 + _lead_rock(3.6, Lf, 0.06, 4.4, 8.0, G["rock"], b_hold=3.5)

    def fol(b):
        lat = -bump(b, 2.4, 7.0, 0.05)
        if b < 3.6:
            a_ = ramp(b, 1.1, 3.6, A, Cp, caught)
        elif b < 4.0:
            a_ = Cp
        else:
            a_ = ramp(b, 4.0, 7.2, Cp, Lf + A)
        # her wind-up answers his tuck (by 2&); the spin starts on 4, after he sends her
        y_ = ramp(b, 1.9, 2.6, 180, 194) if b < 4.05 else 194 - 374 * trap((b - 4.05) / 2.6, 0.2, 0.25)
        return a_, lat, y_
    return dict(
        n=8, switch=False, hands=2, stretch="1", comp="&3", anchor="7",
        lead=keys(lambda b: (_lead_rock(b, Lf, 0.06, 4.4, 8.0, G["rock"], b_hold=3.3), bump(b, 1.9, 4.5, 0.02),
                             ramp(b, 1.0, 1.65, 0, 10) if b < 3.6 else ramp(b, 3.6, 4.4, 10, 0)), 0.75, 8.0),
        follow=keys(fol, 1.0, 8.0, step=0.125),
        lsteps=_steps("L", [("1", "step"), ("2", "step"), ("3", "step"), ("&3", "step"), ("4", "step"),
                            ("5", "step"), ("6", "step")] + ANCHOR8),
        fsteps=[("1", "R", "step"), ("2", "L", "step"), ("3", "R", "step"), ("&3", "L", "step"), ("4", "R", "pivot"),
                ("5", "L", "pivot"), ("6", "R", "pivot"), ("7", "L", "anchor"), ("&7", "R", "anchor"),
                ("8", "L", "anchor")],
        release=[("RL", "0.9", "1.7"), ("LR", "4.1", "4.6")],
        take=[("LR", "6.3", "7.3")],
        # (round 6: drawn across a tenth of a beat sooner than the tuck turn's, so her wind-up, which it carries,
        # still follows it with the hands' light low-pass)
        tuck=ease_keys(0.85, 1.65, 0.0, 1.0, 6) + ease_keys(2.15, 2.95, 1.0, 0.0, 6)[1:],
        raise_=ease_keys(1.1, 2.95, 0.0, 0.55) + ease_keys(4.2, 5.7, 0.55, 0.0)[1:],
        lframe=[("1.0", 0.0), ("1.6", 20.0), ("3.4", 20.0), ("4.2", 0.0)],
        fframe=[("1.9", 0.0), ("2.55", 32.0), ("3.7", 32.0), ("4.3", 0.0)],
        free=("4.3", "6.75"))


def _pass(G, n, side, lat_f, lat_l, Lf_extra, A_extra, t_end, s_scale=1.0, lead_turn_from=1.6, lead_turn_extra=1.2,
          step_in=0.0, her_ease=(0.25, 0.25), her_turn_lead=0.55, lead_travel_from=1.0, lat_soft=False,
          lead_yaw_keys=None, her_turn=None):
    """A pass (left side pass: side +1, she passes his left; underarm: side -1, his right): she travels from her
    anchor past him to the other end; he rocks back, steps out of the slot the other way and back in, turned round,
    and travels back along the slot with her (S < 0), so she covers 2A - S of the slot. Her speed peaks as she passes
    him."""
    A, S, W = G["A"], G["S"] * s_scale, G["W"]
    Lf = S + Lf_extra
    F = Lf - (A + A_extra)
    turn = 180 * side          # his half turn: counter-clockwise (+) past his left, clockwise (-) under his arm
    hturn = turn if her_turn is None else her_turn     # hers (the same, unless given)
    mid = 1.05 + 0.48 * (t_end - 1.05)

    def fol(b):
        a_ = ramp(b, 1.1, t_end - 0.1, A, F, lambda x: trap(x, *her_ease))
        l_ = side * bump(b, 1.5, mid + 1.9 * (t_end - 1.05) / 4.8, lat_f * W)
        y_ = ramp(b, mid - her_turn_lead, mid + 1.3, 180, 180 + hturn)
        return a_, l_, y_

    def lead(b):
        rk = min(0.11, G["rock"])
        a_ = _rock(b, rk) + ramp(b, lead_travel_from, t_end - 0.4, 0.0, Lf + rk, smoother) + bump(b, 1.3, 3.6, step_in)
        l_ = -side * bump(b, 1.05, mid + 1.7 * (t_end - 1.05) / 4.8, lat_l * W)
        if lat_soft:
            # the same step out of the slot, out the same far at the same count, but starting from rest 0.4 beats
            # sooner (a sine starts at full speed: his hand, still at the stretch, moved 1.4 m/s against his
            # stepping body; round 7)
            pk = 0.5 * (1.05 + mid + 1.7 * (t_end - 1.05) / 4.8)
            s0 = 0.65
            x_ = (b - s0) / (2 * (pk - s0))
            l_ = -side * lat_l * W * (math.sin(math.pi * x_) ** 2 if 0.0 < x_ < 1.0 else 0.0)
        y_ = ramp(b, lead_turn_from, mid + lead_turn_extra, 0, turn)
        if lead_yaw_keys is not None:
            y_ = float(np.interp(b, [k_[0] for k_ in lead_yaw_keys], [k_[1] for k_ in lead_yaw_keys]))
        return a_, l_, y_
    return lead, fol


def pat_LSP(G):
    lead, fol = _pass(G, 6, +1, 0.26, 0.42, 0.05, 0.0, 5.85)
    return dict(
        n=6, switch=True, hands=1, stretch="1", comp="3", anchor="5",
        lead=keys(lead, 0.75, 6.0), follow=keys(fol, 1.0, 6.0),
        lsteps=[("1", "L", "step"), ("2", "R", "step"), ("3", "L", "step"), ("&3", "R", "step"), ("4", "L", "step"),
                ("5", "R", "anchor"), ("&5", "L", "anchor"), ("6", "R", "anchor")],
        fsteps=[("1", "R", "step"), ("2", "L", "step"), ("3", "R", "step"), ("&3", "L", "step"), ("4", "R", "step"),
                ("5", "L", "anchor"), ("&5", "R", "anchor"), ("6", "L", "anchor")])


# his facing in the underarm pass (degrees from facing her, - to his right) by count: it lags her angle round him
UAP_LEAD_YAW = [(1.4, 0.0), (2.4, -8.0), (3.0, -18.0), (3.45, -32.0), (3.9, -80.0), (4.4, -140.0), (4.9, -180.0)]


def pat_UAP(G):
    """Underarm pass, a right side pass with her turn under the joined hands (human interventions 13): he steps to
    his left out of the slot and keeps facing her, so she passes his RIGHT side; his raised left hand is up by 2 and
    carried over her head, the arm crossing his own midline above his head to his right, elbow up; she goes under it
    by his right shoulder and turns to her left (counter-clockwise, her face away from him) under the hands on 3&4;
    he turns to his right after her (his turn lags her angle
    round him until she is past) and completes his half turn on &4 to 5 to face her for the anchor. Rounds 4 to 7
    turned him ahead of her, so she was on his left (a left side pass with the hand raised)."""
    # round 6: he steps toward her into the raise on 2 (after his rock back on 1, which takes her in; so the hand is
    # over her head by 2); round 8: his facing stays toward her (8 degrees on 2.4, 18 on 3, 32 on 3.45 as she comes
    # level at about 90 round him) and then turns on to 180 by 4.9
    lead, fol = _pass(G, 6, -1, 0.0, 0.44, 0.05, 0.0, 5.85, lead_turn_from=1.0, lead_turn_extra=-0.1, step_in=0.22,
                      her_turn_lead=0.35, her_ease=(0.2, 0.2), lead_travel_from=1.8, lat_soft=True,
                      lead_yaw_keys=UAP_LEAD_YAW, her_turn=180.0)
    d = pat_LSP(G)
    d.update(lead=keys(lead, 0.75, 6.0), follow=keys(fol, 1.0, 6.0),
             raise_=ease_keys(0.3, 2.1, 0.0, 1.0) + ease_keys(4.3, 6.1, 1.0, 0.0)[1:],
             arch=ease_keys(0.5, 2.7, 0.0, 1.0, 6) + ease_keys(3.9, 4.8, 1.0, 0.0, 6)[1:],
             duck=ease_keys(2.4, 3.0, 0.0, 0.02, 6) + ease_keys(3.8, 4.5, 0.02, 0.0, 6)[1:])
    return d


def pat_XLSP(G):
    lead, fol = _pass(G, 8, +1, 0.28, 0.45, 0.08, 0.03, 7.8, s_scale=0.5)
    return dict(
        n=8, switch=True, hands=1, stretch="1", comp="3", anchor="7",
        lead=keys(lead, 0.75, 8.0), follow=keys(fol, 1.0, 8.0),
        lsteps=[("1", "L", "step"), ("2", "R", "step"), ("3", "L", "step"), ("&3", "R", "step"), ("4", "L", "step"),
                ("5", "R", "step"), ("6", "L", "step"), ("7", "R", "anchor"), ("&7", "L", "anchor"),
                ("8", "R", "anchor")],
        fsteps=[("1", "R", "step"), ("2", "L", "step"), ("3", "R", "step"), ("&3", "L", "step"), ("4", "R", "step"),
                ("5", "L", "step"), ("6", "R", "step"), ("7", "L", "anchor"), ("&7", "R", "anchor"),
                ("8", "L", "anchor")])


# the whip's closed position (round 10, decisions 20): offset, right hip to right hip, turning round a point between
# them. WHIP_D: pelvis to pelvis; WHIP_RL: his distance from the turn's centre (hers is the rest); WHIP_PSI: each faces
# this far left of the line to the other, so she is at his front-right and he at hers. In rounds 2 to 9 he turned in
# place with her square in front of him walking round him 0.37 m out: the legs passed through each other.
# The feet turn under each body; `Plan._feet_apart` keeps the partners' feet clear. (Each right foot placed 15 cm out to
# its own right, between the other's feet, swept into the partner's feet as the couple turned on a foot planted for up
# to a beat: 633 frames of feet within 8 cm before the feet pass and 99 after, against 563 and 4.)
# (round 17, human interventions 18: "the partners should still be pulling away from each other". At 0.34 the chests touched,
# a median 0.0 cm apart and up to 2.9 cm in; at 0.42, with both leaning back from the other in the closed turn (`dance.py`),
# they are about 11 cm apart. Wider than that, his right arm was at its full reach round her to her shoulder blade)
WHIP_D, WHIP_RL, WHIP_PSI = 0.42, 0.12, 35.0
# her way out of the whip: her path back to her end over this many counts from 5, and her facing turning to him over
# these counts (round 23: she walks the slot's length back, 108 to 118 cm in three steps, the fastest walk in the dance, 0.9
# to 1.0 m/s at 6.2; her strides of 6 and 7 are 40 to 52 cm and the hips drop as each lands, the whip's anchor 5.6 cm at the
# median against about 1 for the other anchors. Over 2.25 counts the anchor went 8.6, over 3.0 3.7 but her legs through 10
# to 11 frames; her facing turned by 6.25 or 6.75, she turned through her own legs)
WHIP_EXIT_LEN = 2.9
WHIP_EXIT_TURN = (5.0, 7.2)
# her way out's first direction turned this share from round him to along the slot (round 23: turning to him while her path
# left round him, she travelled sideways and her right foot of 6 crossed 28 cm to the left of her left; at 0.5 with 2.9
# counts her legs through in the whips 6 -> 1 frames, the anchor's median 5.6 -> 4.4)
WHIP_EXIT_D0_SLOT = 0.5
# per "lead/follow": (WHIP_EXIT_LEN, WHIP_EXIT_D0_SLOT) for that couple's whips (round 23: chorus 1's whip at 85, Lead 6
# with follow0, their only one, over 3.0 counts: her stride into 7 there landed later and her anchor dipped 3.7 -> 5.3 cm
# with 2.9, -> 3.5 with 3.0, and her legs through there 1 -> 0 frames; 3.0 for every whip put her legs through in others)
WHIP_EXIT_PAIR = {"lead6/follow0": (3.0, 0.5)}
WHIP_EXIT_SHORT_M = 0.0       # and her anchor this much short of the end she came from (m)
WHIP_EXIT_SHAPE = (0.6, 0.0)   # her progress along it: shares eased in and out, and eased out only (the rest even)
WHIP_EXIT_BACK, WHIP_EXIT_FALL = 5.5, 0.6   # (from this count, over this many, back on her line)
WHIP_STANCE_ROOM_M = 0.30     # his feet apart on 3 to 5: the relaxing doesn't widen them past this
WHIP_OFF_END, WHIP_EXIT_WIDE_M = 5.0, 0.04   # the way out on 5: the offset in their facings held to this count; her path
# this much further out from him at its widest, around 5.5, and back on her line by the anchor (round 14)
WHIP_TURN_FRONT = 1.55        # the turn's speed on 3 against its mean (it eases to 2 - this by 5): 62% of it by 4
# the closed turn's triple, 3&4 (round 11), by role and count: where the foot lands in the dancer's own frame at the
# middle of its stand (forward, left; m). Each right foot between the partner's feet (19 cm to its own right), each
# left foot under its hip. (The steps of 2 and 5 too put her feet half a metre ahead of where she landed them, walking
# in and out, and her hips 1.5 cm lower.)
# the triple's placements tried per whip (round 12: one placement for all left three whips at about 30%): his right
# foot and her right foot this far to their own right, her left foot this far to her left, at this share of the stand.
# Short steps near the centre: she trails the turn, so she is about 13 cm to his right, and 11 to 17 cm out puts each
# right foot on the middle of the other's stance (19 cm put hers outside his left foot, and stood him wide)
WHIP_CANDS = [(h_, r_, l_, f_) for h_ in (0.09, 0.11, 0.13) for r_ in (0.11, 0.13, 0.15, 0.17)
              for l_ in (0.09, 0.13) for f_ in (0.4, 0.6)]
WHIP_TOUCH = 2.0
WHIP_REACH, WHIP_REACH_DROP_M = 1.5, 0.015   # a frame his hips must drop over this for a standing foot's reach counts
WHIP_RELAX_STEPS, WHIP_RELAX_MOVE_M, WHIP_RELAX_BETWEEN = (0.04, 0.03, 0.02, 0.02), 0.09, 4.0   # the closed turn's steps
OWN_SHIN_M, OWN_CROSS_M, OWN_THIGH_M, OWN_FOOT_M = 0.115, 0.115, 0.165, 0.09   # a dancer's own legs: the room they need
# (round 15: at 10, 10.5 and 15.5 cm her legs still went through each other in the whip's turn, 50 -> 42 frames)
OWN_MOVE_M, OWN_STEPS, OWN_ROUNDS = 0.08, (0.04, 0.02), 1
# (round 26: another round of the pass for the steps of OWN_LATE_PATTERNS landing from OWN_LATE_FROM on, the accepted span's
# untouched: in the tuck turn at 156 her step of 4 came to land 34 cm off her hips, 7.1 cm down for it (5.8 accepted), 5.7
# after. Over every pattern it also took two extended side passes' legs 3 -> 4 frames, and not the leads' side passes)
OWN_LATE_FROM, OWN_LATE_ROUNDS, OWN_LATE_PATTERNS = 97, 1, ("TUCK",)
# and more rounds of it from OWN_LATE2[0] on: (from beat, rounds, patterns) (round 28, off: for the tuck turn straight after a tuck
# turn at 177, her shins through each other at 5.0, 4.8 cm, two more rounds from 168 made it 5.0; None: none)
OWN_LATE2 = None
# her steps from this count of a whip on (her pivot of 5 and her way out) go through the pass for her own legs too, where her
# legs come within this of each other (shins, a shin and the other thigh, or the thighs), moved at most this far (m; round 18:
# the pass left the whip's steps alone, and the closed turn's search, which scores her own legs only to 5.2, left her right
# foot of 6 crossed in front of her left at chorus 1's 88, the shins 4.9 cm through each other for 13 frames as the left
# went round it)
WHIP_OUT_OWN_FROM, WHIP_OUT_OWN_NEAR_M, WHIP_OUT_OWN_MOVE_M = 5.0, 0.06, 0.12
# and his steps of the J's hook, landing from and to these counts (round 20: stepping out of the slot to his left on 2, his
# right shin went up to 5.2 cm through his left at 1.6 to 2.45, in every whip, 45 to 61 frames; with these in the pass, 20):
# () leaves them to the whip's search
WHIP_IN_OWN = (1.9, 3.1)
WHIP_RELIFT = 1                # a long whip step's lift timed again after every pass has placed it (`_whip_lifts`; round 20)
TURN_CARRY_EASE_TUCK = 0.5
TURN_CARRY_FROM, TURN_CARRY_SPAN, TURN_CARRY_W, TURN_CARRY_EASE = 60.0, 60.0, 0.10, 0.35   # a swing while the body turns (deg, m)
OWN_FEET_GAP_M, OWN_FEET_MOVE_M, OWN_FEET_PASSES = 0.095, 0.06, 5   # feet beside each other: centre lines this far apart
WHIP_STUCK_LEGS_M = 0.02      # legs still this far into each other after the steps are relaxed: see `_whip_feet`
WHIP_RELAX_OWN = 0.3
WHIP_HOLD_6 = 5.45           # his step of 6 leaves the floor at this count, once her right leg has gone by him (round 14)
WHIP_WIDE_LEGS_M = 0.08       # legs still this far in after the retries: round 12's steps tried, and its knees may turn wider
FEET_ANCHOR_SEP_M, FEET_ANCHOR_GAP_M = 0.08, 0.075   # two anchor steps passing each other: moved apart up to this each, to this gap
FEET_FINAL_M = 0.088          # partners' feet (centre lines on the floor) kept this far apart by the last pass
WHIP_DEP_BEATS = 16            # whips sharing a dancer this near run in order, in the parallel search
WHIP_RETRY = 19                # placements tried, next best first, for a whip whose legs stay in each other after the relaxing
WHIP_RELAX_LEG_ROOM_M = 0.025  # how clear of each other the plan's legs are kept (the posed ones sit a little differently)
STEP_SWING_FACTOR = 1.7       # a swing's peak speed against its mean
STEP_LONG_M, STEP_SWING_MIN_S, STEP_SWING_PEAK = 0.30, 0.20, 4.4   # a step this long takes at least this long in the air,
# and no foot swing peaks over this (m/s)
WHIP_REACH_MOVE_M = 0.09     # the most such a foot is brought in toward him
WHIP_LEG_REACH, WHIP_HIP_JOINT_M = 0.985, 0.084  # (config's leg_reach; his hip joint under `hips_z`)
WHIP_CANDS_KEPT, WHIP_BETWEEN = 20, 0.65     # how many go on to the feet pass; the share of 3 to 5 each foot is to be between
# her right foot on the left of her left as she comes into the turn, 2.9 to 3.4 (round 16: in all 11 whips, up to 22 cm): a cost
# in the relaxing for each frame of it (per cm, its weight against legs into each other at 100 a metre), with room to spare,
# and her steps of 2 and 3 allowed further (and longer tries) for it
WHIP_CROSS_W, WHIP_CROSS_ROOM_M, WHIP_CROSS_MOVE_M = 1.0, 0.04, 0.15
WHIP_RELAX_STEPS_CROSS = (0.06, 0.04, 0.03, 0.02, 0.02)
# and her walk-in step of 2 tried this much further on and to her left (in her frame as it lands; m), kept where her right foot
# then stays on her right of her left and nothing between them is worse
WHIP_ENTRY_TRIES = ((0.0, 0.16), (0.05, 0.10), (0.0, 0.20), (0.03, 0.14), (0.08, 0.14), (0.0, 0.10), (0.05, 0.05), (0.0, 0.26),
                    (0.04, 0.24), (0.08, 0.20))   # (round 20: and three further to her left, for the J's walk in)
# (and no deeper hips for it. Round 16 compared the deepest the plan's reach took her hips over the turn, before and after; that
# was her trailing right foot at 2.25, which her toe-off reaches anyway, so the moved step's own reach as it landed, 30 to 45
# cm from her hip, never showed, and her pelvis dipped up to 8.7 cm at 2 in 10 whips of 11. Round 17: her hips go toward the
# moved step from 1.5 until she is over it by 2.5, at most WHIP_ENTRY_SHIFT_M, and the step's own reach as it lands, with
# them there, may take her hips no more than WHIP_ENTRY_LAND_M further down than before; his reach over the turn no more
# than WHIP_ENTRY_DROP_M)
WHIP_ENTRY_LAND_M, WHIP_ENTRY_SHIFT_M, WHIP_ENTRY_SHIFT_FROM, WHIP_ENTRY_SHIFT_UNTIL = 0.005, 0.20, 1.5, 2.5
WHIP_ENTRY_DROP_M = 0.01
WHIP_STEPS = {("lead", "3"): (0.0, 0.08), ("lead", "&3"): (0.0, -0.13), ("lead", "4"): (0.0, 0.08),
              ("follow", "3"): (0.0, -0.19), ("follow", "&3"): (0.0, 0.09), ("follow", "4"): (0.0, -0.19)}


# the whip's entry as a "J", led through the connection (round 20, human interventions 19: "straight back on 1, indicate a
# turn on 2 by pulling the connection to the left while exiting the slot"). Rounds 10 to 19 had him step forward into her
# path on 2 and turn to his right from 2.0, and her swerve to his right from 1.5: she was shown where to go. Now:
# - his path goes straight back on 1 (the J's stem, to WHIP_J_STEM) and then curves out of the slot to his left on 2 (its
#   hook), to WHIP_L3_A along and WHIP_L3_L across the slot by 3, so her straight path in comes to his right side;
# - on 2 his left hand draws the joined hands to his left (WHIP_J_DRAW in `dance.py`, posing only), and his body turns after it;
# - her walk in is a straight line from her anchor and then a circular arc turning to her right into the closed turn, from
#   WHIP_J_HOOK (the draw's pull, through her arm); she is at WHIP_TH0 round him on 3 (round 19: -85, a little in front of
#   his shoulder line; now beside it, so her path into the turn already curves her way);
# - the closed turn's centre moves back toward the slot over 3 to 5 (WHIP_M_DRIFT), so she goes back out from about where
#   she did before.
WHIP_TH0 = -100.0               # the line from him to her on 3, degrees in the slot frame (- to his right)
WHIP_TH1 = -258.0               # and on 5 (to his left, the far side of him)
WHIP_L3_A = 0.22                # where he is on 3: along the slot (m; round 19: 0.185, forward into her path)
WHIP_L3_L = 0.38                # and across it, to his left (round 19: 0.08)
WHIP_M_DRIFT_L = -0.29          # the turn's centre moves this far across the slot over 3 to 5 (eased): her way out as round 19's
WHIP_J_STEM = 1.3               # his path straight back until this count, then out of the slot
WHIP_J_BACK_M = 0.10            # his step back on 1, at least this far (m; 0: as far as her arms allow, 2 to 5 cm; round 21)
# her steps in a couple's whip moved by label, (forward, left) in her frame as each lands, by "lead/follow" or "lead/follow@beat"
# for one of their whips (round 22: on her way out her right foot of 6 crossed over to the left of her left as she turned, and
# her legs went through each other at 5.8 to 6.4; 5 cm to her right, verse 1's whip at 26 went 11 -> 0 frames. At 8 cm her
# hips dropped 11 to 12 cm on the anchor, at 7.2; at 5, 7.5 to 10.9, round 21's 5.7 to 9.0)
# (round 23: off; her way out along the slot sooner clears her legs at 26, 32 and 72. Round 24: lead1's two whips right after a
# tuck turn, verse 1's at 32 with follow1 and chorus 1's at 72 with follow2, her walk-in step of 2 further to her left, as
# _whip_entry tries it: her right foot of 3 had landed on the left of her left, 2 and 4 frames, since the tuck's later timing)
WHIP_FOL_FEET_PAIR = {"lead1/follow1@32": {"2": (0.0, 0.06)}, "lead1/follow2@72": {"2": (0.0, 0.08)},
                      "lead5/follow0@159": {"2": (0.0, -0.05)}}
# a whip that follows a tuck turn, for every couple (round 25, decisions 73's question 87): her anchor of the tuck turn keeps
# the lag she had before it (TUCK_LAG_KEPT), so she walks into the whip that much later against his draw and her right foot
# of 3, landing as she still travels to her left, lands left of her left (chorus 1's at 72: 2 frames). Her walk-in step of 2
# further to her left (in her frame as it lands) and her body's turn into the hold later by WHIP_AFTER_TUCK_TURN counts, for
# whips from WHIP_AFTER_TUCK_FROM on (None: none; the accepted span's two keep their per-couple pieces above)
WHIP_AFTER_TUCK_FROM = 96
# a whip straight after a whip (round 26): out of the first whip's anchor she has further to come in, and her walk-in step of 2
# was 69 cm from her step of 1 (the other whips 55 to 65), her hips 3.5 cm down at 2 to reach it (the accepted whips' most:
# 2.4); her step of 2 shorter, in her own frame as it lands, for whips from WHIP_AFTER_WHIP_FROM (None: none)
WHIP_AFTER_WHIP_FROM = 96
WHIP_AFTER_WHIP_FOL_FEET = {"2": (-0.05, 0.0)}
# and where her lead is at least TUCK_TALL_DH_M taller (round 27: Partner 3, 25 cm taller, his whip at 203 straight after his
# whip at 195): her step of 2 also to her left, as after a tuck turn, her right foot of 3 having landed 15 cm to the left of her
# left, 7 frames; 7 cm to her left: 4 frames, 8 cm, and her legs through 1; 11 cm: none (None: as the others)
WHIP_AFTER_WHIP_TALL_FEET = {"2": (-0.05, 0.11)}
WHIP_AFTER_TUCK_TALL = True    # (only where her lead is at least TUCK_TALL_DH_M taller, as TUCK_STEPS_TALL: trial T5c)
WHIP_AFTER_TUCK_FOL_FEET = {"2": (0.0, 0.07)}
WHIP_AFTER_TUCK_TURN = 0.0
WHIP_J_BACK_PAIR = {}           # a couple's own, by "lead/follow" (round 22)
WHIP_J_BACK_IN = (0.6, 1.3)     # and from, to (counts)
# his steps of the J by count label: (forward, left) of his centre of mass as each lands (m). Round 21: his left foot of 1
# back and to his left, so his right of 2 steps out of the slot in front of it, not behind (round 20: his shins through
# each other at 1.95 to 2.3 in three whips); his right of 2 placed too (K2), her knees bowed round her own legs at 3.2
WHIP_J_LEAD_FEET = {"1": (-0.10, 0.06)}
# a couple's own places over those, by "lead/follow" (None: as the pattern places it). Round 22: Lead 1 with follow2 (22 cm
# shorter, chorus 1's whip at 72), his right foot of 2 placed forward of his left (it had landed beside and behind it, his legs
# through each other for 8 frames and his pelvis 5.5 cm down at 2); Lead 4's left foot of 1 as the pattern places it with
# follow5 (her knee bowed and her feet crossed into the hold at 79) and with follow4 (his pelvis at 2 at 26)
WHIP_J_LEAD_FEET_PAIR = {"lead1/follow2@72": {"2": (0.07, 0.03)}, "lead4/follow5": {"1": None}, "lead4/follow4": {"1": None}}
# (round 25: Lead 1 with follow2's piece by "@72", their whip in chorus 1: the couple dance another whip at 142, in verse 2's
# class, where the piece made for 72 crossed her feet into the hold)
# a swing in the whip curved round the dancer's own standing foot (1) or leg (2) (`Plan._whip_own_bows`; 0: off; round 21, tried
# and left off: her knees bowed less, but the curves changed which placements the whip's search kept, and her legs went through
# each other more)
WHIP_OWN_BOWS = 0
WHIP_OWN_BOWS_LAST = 0          # 1: those curves chosen once, after the whip's search, not with every candidate in it
WHIP_OWN_BOWS_FROM = 2.0          # (the swings landing from this count; round 22: counts, as TO is)
WHIP_OWN_BOWS_PART_M = 1.0        # a curve may bring the swing this near the partner's feet (m; 1.0: no nearer than before)
WHIP_OWN_BOWS_TO, WHIP_OWN_BOWS_ANCHOR = 6.0, 0   # (to this count; 1: the anchor's swing too: her left foot swings into 7
# past her right of 6 and her legs go through each other at 5.9 to 6.3 in verse 1's whip at 26)
WHIP_J_HOOK = 1.75              # her walk in straight until this count, then turning into the hold
WHIP_J_FOL_TURN = 2.3           # and her body turning into it from this count, after the draw reads and the hold is taken
WHIP_J_FACE_STEM = 0.0          # the share of her straight walk's angle to the slot her body turns to face along it (1: her
# feet crossed into the hold in 9 whips of 11)
WHIP_J_FOL_TURN_END = 3.3       # her body all the way into the hold's facing by this count (on 3, her feet crossed into the hold
# in 8 to 10 whips of 11: with her right foot of 3 landing and her left of 2 still down she faced 55 degrees round from where
# she was going)
WHIP_CLOSED_IN = (2.15, 2.75)   # the closed hold taken from, all by (counts; rounds 10 to 19: 2.0, 2.6. Taken by 2.6 with her
# body still turning into it to 3.3, her held right arm went 47 to 56 degrees behind her side line at 3.13 to 3.3 and his hand
# jumped as it came onto her back)
WHIP_J_LEAD_HERMITE = 0         # 1: his facing eases from still on 2 to the turn's own rate on 3 (0: eased to a stop on 3)
WHIP_J_FOL_HERMITE = 1          # her facing eases from still to the turn's own rate as she joins it (0: eased to a stop on
# the hold's facing and on again with the turn, a stall at 3)


def _j_walk(p0, p1, d1, s_hook):
    """Her walk in as a "J" (round 20): a straight line from p0, then a circular arc turning clockwise into p1 heading d1,
    the arc starting where she is s_hook of the way along. The line's direction is what makes the two meet: scanned from
    along the slot toward his right side. Returns (points, cumulative lengths), finely sampled."""
    p0, p1, d1 = (np.asarray(v, float) for v in (p0, p1, d1))
    d1 = unit(d1)
    dp = p1 - p0
    best = None
    for psi in np.arange(-10.0, 40.0, 0.05):
        ds = np.array([-math.cos(math.radians(psi)), -math.sin(math.radians(psi))])
        phi = math.atan2(ds[0] * d1[1] - ds[1] * d1[0], float(ds @ d1))      # signed, - clockwise
        if phi > -1e-3:
            continue
        e = unit(ds + d1)
        den = ds[0] * e[1] - ds[1] * e[0]
        if abs(den) < 1e-9:
            continue
        S = (dp[0] * e[1] - dp[1] * e[0]) / den
        c = (ds[0] * dp[1] - ds[1] * dp[0]) / den
        if S < 0 or c <= 0:
            continue
        arc = c * abs(phi) / (2.0 * math.sin(abs(phi) / 2.0))
        err = abs(arc / (S + arc) - (1.0 - s_hook))
        if best is None or err < best[0]:
            best = (err, ds, phi, S, arc)
    if best is None:
        # (no line and right-turning arc meet: a smooth curve instead, as rounds 10 to 19 had it)
        pts = np.array([bez(p0, (-1, 0), p1, d1, x) for x in np.linspace(0.0, 1.0, 121)])
        return pts, np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    _, ds, phi, S, arc = best
    ph = p0 + S * ds
    n = 120
    pts = [p0, ph]
    h0 = math.atan2(ds[1], ds[0])
    q = ph.copy()
    for i in range(n):
        h_ = h0 + phi * (i + 0.5) / n
        q = q + (2.0 * arc / n * math.sin(abs(phi) / (2 * n)) / max(abs(phi) / n, 1e-12)) * np.array([math.cos(h_), math.sin(h_)])
        pts.append(q.copy())
    pts = np.array(pts)
    cum = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    return pts, cum


def pat_WHIP(G):
    A = G["A"]
    Lf = -0.05
    th0, th1 = WHIP_TH0, WHIP_TH1                  # the line from him to her on 3 (to his right) and on 5 (to his left)
    L3 = np.array([WHIP_L3_A, WHIP_L3_L])          # where he is on 3: out of the slot to his left (the J)
    M0 = L3 + WHIP_RL * dirv(th0)                  # the turn's centre on 3, between them
    dM = np.array([0.0, WHIP_M_DRIFT_L])
    RF = WHIP_D - WHIP_RL

    def Mc(b):
        return M0 + dM * rc((b - 3.0) / 2.0)

    def lp(th, b):
        return Mc(b) - WHIP_RL * dirv(th)

    def fp(th, b):
        return Mc(b) + RF * dirv(th)

    def cw(th):             # the way round when turning clockwise (decreasing angle), at the far end of the line
        return np.array([math.sin(math.radians(th)), -math.cos(math.radians(th))])

    def off(b):             # the offset in their facings, held through the closed turn
        return WHIP_PSI * rc((b - 2.2) / 0.8) * (1.0 - rc((b - WHIP_OFF_END) / 0.9))

    def th_at(b):
        # most of the turn on the triple, 3&4, less while the step of 4 stands to 5 (round 11: a foot planted
        # between the partner's for a beat while the couple turned 86 degrees went out from between them)
        x = (b - 3.0) / 2.0
        return th0 + (th1 - th0) * (WHIP_TURN_FRONT * x - (WHIP_TURN_FRONT - 1.0) * x * x)

    sprog = lambda b: trap(min(max((b - 1.0) / 2.0, 0.0), 1.0), 0.2, 0.02)   # released from her anchor, walking in
    walk, wcum = _j_walk((A, 0.0), fp(th0, 3.0), cw(th0), sprog(WHIP_J_HOOK))
    ystem = math.degrees(math.atan2(walk[1, 1] - walk[0, 1], walk[1, 0] - walk[0, 0])) % 360.0   # her straight walk's heading

    def fol(b):
        a_, l_, y_ = _fol(b)
        return a_, l_, y_ + off(b)

    # (her turn into the hold, later after a tuck turn: WHIP_AFTER_TUCK_TURN, round 25)
    _FT = WHIP_J_FOL_TURN + G.get("fol_turn_late", 0.0)
    _FTE = WHIP_J_FOL_TURN_END + G.get("fol_turn_late", 0.0)

    def _fol_turn_in(b):
        # her facing (before the hold's offset): along her straight walk in, then turning into the hold's from
        # _FT, all the way by _FTE (on 3 or a little after, joining the turn's own facing)
        y0_ = 180.0 + (ystem - 180.0) * WHIP_J_FACE_STEM * rc((b - 1.0) / 0.7)
        if WHIP_J_FOL_HERMITE:
            # (from still to the turn's own rate as she joins it, with no stall between: round 20)
            h_ = _FTE - _FT
            s_ = min(max((b - _FT) / h_, 0.0), 1.0)
            x_ = (_FTE - 3.0) / 2.0
            p1_ = th_at(_FTE) + 180
            m1_ = (th1 - th0) * (WHIP_TURN_FRONT - 2.0 * (WHIP_TURN_FRONT - 1.0) * x_) / 2.0 * h_
            return (2 * s_ ** 3 - 3 * s_ ** 2 + 1) * y0_ + (-2 * s_ ** 3 + 3 * s_ ** 2) * p1_ + (s_ ** 3 - s_ ** 2) * m1_
        tgt_ = th0 + 180 if b < 3.0 else th_at(b) + 180
        return y0_ + (tgt_ - y0_) * rc((b - _FT) / (_FTE - _FT))

    def _fol(b):
        if b < 3.0:
            d_ = sprog(b) * wcum[-1]
            p = np.array([np.interp(d_, wcum, walk[:, 0]), np.interp(d_, wcum, walk[:, 1])])
            # (she faces along her straight walk in, and her turn into the hold follows the draw, from _FT)
            y_ = _fol_turn_in(b)
        elif b < 5.0:
            th = th_at(b)
            p = fp(th, b)
            y_ = th + 180 if b >= _FTE else _fol_turn_in(b)
        else:
            len_, d0s_ = WHIP_EXIT_PAIR.get(G.get("pair"), (WHIP_EXIT_LEN, WHIP_EXIT_D0_SLOT))
            s = (b - 5.0) / len_
            s_ = min(max(s, 0.0), 1.0)
            s = (1.0 - WHIP_EXIT_SHAPE[0] - WHIP_EXIT_SHAPE[1]) * min(s, 1) + WHIP_EXIT_SHAPE[0] * rc(s) + \
                WHIP_EXIT_SHAPE[1] * (1.0 - (1.0 - s_) ** 2)
            d0_ = cw(th1) * (1.0 - d0s_) + np.array([1.0, 0.0]) * d0s_
            p = bez(fp(th1, 5.0), d0_ / max(float(np.linalg.norm(d0_)), 1e-6), (Lf + A - WHIP_EXIT_SHORT_M, 0.0), (1, 0),
                    min(max(s, 0), 1))
            p = p + dirv(th1) * (WHIP_EXIT_WIDE_M * rc((b - 5.0) / 0.5) * (1.0 - rc((b - WHIP_EXIT_BACK) / WHIP_EXIT_FALL)))
            y_ = ramp(b, WHIP_EXIT_TURN[0], WHIP_EXIT_TURN[1], th1 + 180, -180)
        return float(p[0]), float(p[1]), y_

    def lead(b):
        a_, l_, y_ = _lead(b)
        return a_, l_, y_ + off(b)

    def _lead(b):
        rk = min(0.11, G["rock"])
        back_ = WHIP_J_BACK_PAIR.get(G.get("pair"), WHIP_J_BACK_M)
        if back_ > 0:
            rk = max(rk, back_)
        if b < WHIP_J_STEM:
            # the J's stem: straight back on 1, as far as her arms allow (the stretch); with WHIP_J_BACK_M, a step back
            # that reads, as she starts in
            if back_ > 0:
                return ramp(b, WHIP_J_BACK_IN[0], WHIP_J_BACK_IN[1], 0.0, -rk), 0.0, 0
            return ramp(b, 0.5, 1.2, 0.0, -rk), 0.0, 0
        if b < 3.0:
            # the hook: out of the slot to his left on 2, arriving at the turn's own speed and heading (he goes round
            # the centre too); his turn to his right after the draw, from 2.0
            s = trap((b - WHIP_J_STEM) / (3.0 - WHIP_J_STEM), 0.35, 0.02)
            p = bez((-rk, 0.0), (0.25, 1.0), L3, -cw(th0), s)
            if WHIP_J_LEAD_HERMITE:
                # (from still to the turn's own rate on 3, with no stall there: his hand on her back, whose turn into the hold
                # is smooth, jumped 5 cm in a frame on 3; round 20)
                s_ = min(max(b - 2.0, 0.0), 1.0)
                m1_ = (th1 - th0) * WHIP_TURN_FRONT / 2.0
                return float(p[0]), float(p[1]), (-2 * s_ ** 3 + 3 * s_ ** 2) * th0 + (s_ ** 3 - s_ ** 2) * m1_
            return float(p[0]), float(p[1]), ramp(b, 2.0, 3.0, 0, th0)
        if b < 5.0:
            th = th_at(b)
            p = lp(th, b)
            return float(p[0]), float(p[1]), th
        # back to his place in the slot by the anchor, facing down it again
        s = trap((b - 5.0) / 2.5, 0.02, 0.45)
        p = bez(lp(th1, 5.0), -cw(th1), (Lf, 0.0), (-1, 0), s)
        return float(p[0]), float(p[1]), ramp(b, 5.0, 7.3, th1, -360)
    return dict(
        n=8, switch=False, hands=1, stretch="1", comp="&3", anchor="7",
        lead=keys(lead, 0.75, 8.0, step=0.125), follow=keys(fol, 1.0, 8.0, step=0.125),
        lsteps=[("1", "L", "step"), ("2", "R", "pivot"), ("3", "L", "pivot"), ("&3", "R", "pivot"),
                ("4", "L", "pivot"), ("5", "R", "pivot"), ("6", "L", "step"), ("7", "R", "anchor"),
                ("&7", "L", "anchor"), ("8", "R", "anchor")],
        fsteps=[("1", "R", "step"), ("2", "L", "step"), ("3", "R", "pivot"), ("&3", "L", "pivot"),
                ("4", "R", "pivot"), ("5", "L", "pivot"), ("6", "R", "step"), ("7", "L", "anchor"),
                ("&7", "R", "anchor"), ("8", "L", "anchor")],
        release=[("RL", "0.9", "1.2")],      # his right hand free early, so it can open toward her
        closed=[(f"{WHIP_CLOSED_IN[0]:.2f}", 0.0), (f"{WHIP_CLOSED_IN[1]:.2f}", 1.0), ("5.0", 1.0), ("6.4", 0.0)],   # (round 10: let go over 5 to 6.4, not 6)
        open_=ease_keys(0.3, 1.55, 0.0, 1.0, 6) + ease_keys(3.0, 3.8, 1.0, 0.0, 6)[1:])


PATTERNS = {"SP": pat_SP, "LSP": pat_LSP, "UAP": pat_UAP, "TUCK": pat_TUCK, "WHIP": pat_WHIP, "XSP": pat_XSP,
            "XLSP": pat_XLSP, "SPIN": pat_SPIN, "SPH": pat_SPH}
NAMES = {"SP": "sugar push", "LSP": "left side pass", "UAP": "underarm pass", "TUCK": "tuck turn", "WHIP": "whip",
         "XSP": "extended sugar push", "XLSP": "extended side pass", "SPIN": "free spin", "SPH": "held sugar push"}
LENGTH = {"SP": 6, "LSP": 6, "UAP": 6, "TUCK": 6, "WHIP": 8, "XSP": 8, "XLSP": 8, "SPIN": 8, "SPH": 10}
SWITCH = {"SP": False, "LSP": True, "UAP": True, "TUCK": False, "WHIP": False, "XSP": False, "XLSP": True,
          "SPIN": False, "SPH": False}
HANDS = {"SP": 2, "LSP": 1, "UAP": 1, "TUCK": 2, "WHIP": 1, "XSP": 2, "XLSP": 1, "SPIN": 2, "SPH": 2}


# ---------------------------------------------------------------- tracks

class FootKey:
    __slots__ = ("t", "pos", "yaw", "pitch", "kind", "label", "lift", "t_off", "pivot", "yaw_rel", "t_nom",
                 "role", "plan_t", "fast", "toe", "bow", "t_off0", "carry", "toe_along", "in_whip", "carry_ease")

    def __init__(self, t, pos, yaw, pitch=0.0, kind="step", label="", lift=None):
        self.t, self.pos, self.yaw, self.pitch = float(t), np.array(pos, float), float(yaw), float(pitch)
        self.kind, self.label, self.lift = kind, label, lift
        self.t_off = None
        self.t_off0 = None      # its lift-off before a long step's is brought forward
        self.in_whip = False    # lands in a whip, from just before its 1 to its anchor (round 15)
        self.toe_along = False  # its heel comes up only as far as the foot points the way the body is going (round 14)
        self.carry_ease = TURN_CARRY_EASE   # the share of the swing over which it takes up and lets go of that
        self.carry = 0.0        # how much the swing into it rides round with a turning body, on its own side (round 14)
        self.pivot = False
        self.yaw_rel = 0.0
        self.t_nom = None
        self.plan_t = None
        self.fast = False
        self.toe = False        # lifts its heel to step off (toe-off) as the body goes on past it
        self.bow = 0.0          # the swing into it curves this far to the left of its line (m, at the middle)


def fk_state(k):
    """A foot key's whole state (the slots that are set), for the whip search's processes and the plan cache."""
    st = {}
    for a in FootKey.__slots__:
        if hasattr(k, a):
            v = getattr(k, a)
            st[a] = v.copy() if isinstance(v, np.ndarray) else v
    return st


def fk_same(a, b):
    return a.keys() == b.keys() and all(np.array_equal(a[n], b[n]) if isinstance(a[n], np.ndarray) else a[n] == b[n]
                                        for n in a)


def fk_restore(k, st):
    for a in FootKey.__slots__:
        if a in st:
            v = st[a]
            setattr(k, a, v.copy() if isinstance(v, np.ndarray) else v)
        elif hasattr(k, a):
            delattr(k, a)


class StepEv:
    """A planned step: the foot, kind and label, its time on the plan (the lead's timing; for a connected follow,
    before her lag), the grid's nominal time, and whether the connection times it."""
    __slots__ = ("t_plan", "t_nom", "foot", "kind", "label", "conn", "pattern", "b0", "t", "extra", "anchor_n")

    def __init__(self, t_plan, t_nom, foot, kind, label, conn=False, pattern="", b0=0):
        self.t_plan, self.t_nom, self.foot, self.kind, self.label = t_plan, t_nom, foot, kind, label
        self.conn, self.pattern, self.b0 = conn, pattern, b0
        self.t = t_plan
        self.extra = {}
        self.anchor_n = 0


class Track:
    """One dancer: the plan (CoM keys, facing keys, steps), then the simulated CoM and everything derived from it."""

    def __init__(self, name, role, person, style):
        self.name, self.role, self.person, self.style = name, role, person, style
        self.ck = []                  # (t, xy) intended CoM keys
        self.yk = []                  # (t, yaw, conn) intended facing keys (plan time)
        self.steps = []               # StepEv
        self.feet = {"L": [], "R": []}
        self.dips = []
        self.look = []                # (t, kind, data): 'partner' name | 'point' xy | 'dir' None
        self.arm_style = []           # (t, side, style, amount) free-arm styling keys
        self.raise_r = Curve([(-1e9, [0.0])])
        # the chest turned against the hips (degrees, + counter-clockwise): his frame in a tuck, her wind-up's upper
        # body (human interventions 11: a tuck she can see and feel)
        self.frame = Curve([(-1e9, [0.0])])
        # her knees softening (m, the pelvis lower) as she goes under his arm in the underarm pass
        self.duck = Curve([(-1e9, [0.0])])
        self.events = []
        self.patterns = []            # (start beat, pattern, length)
        self.partners = []            # (t0, t1, partner name): connected spans (follows)
        self.walks = []               # (t0, t1): self-propelled spans for a follow (the rotation walk)
        self.free = []                # (t0, t1): released, coasting (a free spin)
        self.brake = Curve([(-1e9, [0.0])])
        self.weight_foot = None
        self.last_pos = {}            # the foot's last planned (approximate) floor point, for planning
        self.cur_yaw = 0.0

    # planning helpers -----------------------------------------------------
    def key(self, t, xy, yaw, conn=False):
        self.ck.append((float(t), np.array(xy, float)))
        if yaw is not None:
            # unwrap against the previous facing key
            if self.yk:
                prev = self.yk[-1][1]
                while yaw - prev > 180:
                    yaw -= 360
                while yaw - prev < -180:
                    yaw += 360
            self.yk.append((float(t), float(yaw), conn))
            self.cur_yaw = yaw

    def yaw_key_raw(self, t, yaw, conn=False):
        """A facing key kept as given (turns of more than half a turn between keys)."""
        self.yk.append((float(t), float(yaw), conn))
        self.cur_yaw = yaw

    def step(self, ev):
        self.steps.append(ev)
        if ev.kind in ("step", "anchor", "pivot", "mark", "walk", "start", "coaster", "ball"):
            self.weight_foot = ev.foot

    # derived queries --------------------------------------------------------
    def pelvis(self, t):
        """The pelvis point (x, y): the simulated CoM plus the hips' sway toward the standing foot."""
        x = self.com(t)
        if not hasattr(self, "sway"):
            return x
        return x + self.sway(t)

    def com(self, t):
        return self.X(t)

    def foot_seg(self, foot, t):
        """The foot on the floor at t, ankle to toe (two xy points), turning about the ball while it pivots as
        `Dancer.lower` poses it."""
        ref, yaw, pitch, lift, planted, key = self.foot_at(foot, t)
        ref = np.asarray(ref, float)
        if planted and getattr(key, "pivot", False):
            y0 = float(self.yaw(key.t)[0]) + key.yaw_rel
            ball = ref + FOOT_BALL_M * fwd_of(y0)
            ref = ball - FOOT_BALL_M * fwd_of(yaw)
        f = fwd_of(yaw)
        return ref - FOOT_ANK_M * f, ref + FOOT_TOE_M * f

    def foot_at(self, foot, t):
        """(floor reference point xy, yaw, pitch, lift height, planted, key) of one foot at time t."""
        ks = self.feet[foot]
        T = self._ft[foot]
        i = int(np.searchsorted(T, t, side="right")) - 1
        i = max(0, min(i, len(ks) - 1))
        k = ks[i]
        n = ks[i + 1] if i + 1 < len(ks) else None
        if n is None or t < n.t_off:
            if k.kind == "kick":
                return k.pos.copy(), k.yaw, -10.0, k.lift, False, k
            yaw = k.yaw
            if k.pivot:
                yaw = float(self.yaw(t)[0]) + k.yaw_rel
            pitch = k.pitch
            if n is not None and getattr(k, "toe", False):
                pitch = max(pitch, self.toe_pitch(k, n, t))
            return k.pos.copy(), yaw, pitch, 0.0, True, k
        s = (t - n.t_off) / max(n.t - n.t_off, 1e-6)
        ss = smooth(s)
        d = np.linalg.norm(n.pos - k.pos)
        lift = n.lift if (n.lift is not None and n.kind != "kick") else min(0.06, max(0.016, 0.18 * d + 0.012))
        if n.kind == "tap":
            lift = min(lift, 0.03)
        h0 = k.lift if k.kind == "kick" else 0.0
        h1 = n.lift if n.kind == "kick" else 0.0
        p0 = k.pos
        if k.pivot and k.kind != "kick" and not getattr(k, "in_whip", False):
            # (a pivot foot leaves from where its turn about the ball has taken it, not from where it landed: turned half
            # round on 4 of the tuck turn, its ankle jumped 14 cm in a frame as it lifted on 5; round 15. Not yet in the
            # whip: there each right foot stands between the partner's, leaving from where it had turned it met them in
            # the swing, and the footwork search parted the feet instead, the right feet between 82/78% -> 72/60%)
            yk_ = float(self.yaw(k.t)[0]) + k.yaw_rel
            yl_ = float(self.yaw(n.t_off)[0]) + k.yaw_rel
            p0 = k.pos + FOOT_BALL_M * (fwd_of(yk_) - fwd_of(yl_))
            d = np.linalg.norm(n.pos - p0)
        pos = p0 + (n.pos - p0) * ss
        if n.bow and d > 1e-6:
            # round the partner's foot (round 10)
            dv_ = (n.pos - p0) / d
            pos = pos + np.array([-dv_[1], dv_[0]]) * (n.bow * math.sin(math.pi * s))
        y0 = k.yaw if not k.pivot else float(self.yaw(n.t_off)[0]) + k.yaw_rel
        y1 = n.yaw if not n.pivot else float(self.yaw(n.t)[0]) + n.yaw_rel
        dy = wrap180(y1 - y0)
        yaw = y0 + dy * ss
        if n.carry > 0.0:
            # in a turn the free foot goes round with the body, under its own hip, and comes away to land (round 14: drawn
            # straight across while the body turned over the standing foot, the free leg went through the other)
            w_ = n.carry * smoother(min(s, 1.0 - s) / n.carry_ease)
            yb_ = float(self.yaw(t)[0])
            pos = pos + (self.X(t) + left_of(yb_) * (TURN_CARRY_W if foot == "L" else -TURN_CARRY_W) - pos) * w_
            yaw = yaw + wrap180(yb_ - yaw) * w_
        p0 = k.pitch if k.kind != "kick" else -10.0
        if getattr(k, "toe", False):
            p0 = max(p0, self.toe_pitch(k, n, n.t_off))
        p1 = n.pitch if n.kind != "kick" else -10.0
        pitch = p0 + (p1 - p0) * ss + 10.0 * math.sin(math.pi * s) * (1 if d > 0.12 else 0.4)
        h = h0 * (1 - ss) + h1 * ss + lift * math.sin(math.pi * s) ** 0.9
        return pos, yaw, pitch, h, False, n

    def toe_pitch(self, k, n, t):
        """The standing foot k's heel lift (degrees, about the ball) at t: by how far the body (the CoM) has gone on
        past it toward the foot's next place n, in leg lengths (TOE_FROM to TOE_FULL, minimum jerk, up to TOE_MAX)."""
        dv = n.pos - k.pos
        dn = float(np.linalg.norm(dv))
        if dn < 1e-6:
            return 0.0
        past = float((self.X(t) - k.pos) @ (dv / dn)) / max(getattr(self, "leg", 0.85), 0.3)
        v_ = TOE_MAX * smoother((past - TOE_FROM) / (TOE_FULL - TOE_FROM))
        if getattr(k, "toe_along", False):
            # (backing away from a foot that points the other way, the heel doesn't come up: it would roll the ankle further
            # from her and take her hips down; her step of 6 in the whip, round 14)
            v_ *= smoother(float(fwd_of(float(k.yaw)) @ (dv / dn)) / 0.5)
        return v_

    def dip_at(self, t, amp, tau):
        """Knee dip after each weight step: a bump peaking about tau after the landing."""
        z = 0.0
        i = int(np.searchsorted(self.dips, t - 4 * tau))
        for td in self.dips[max(0, i - 1):i + 6]:
            x = (t - td) / tau
            if -0.5 < x < 3.0:
                z += amp * max(0.0, x + 0.5) * math.exp(-(x + 0.5))
        return min(z, amp * 1.4)


class Link:
    """A hand pair between a lead and a follow: lead side ("Left"/"Right") to follow side; weight keys 0..1; raise
    keys (the underarm turn: 1 = over her head). kind "hand", or "closed" (his right hand on her back, her left hand
    on his right shoulder: the whip's closed position)."""

    def __init__(self, lead, lside, follow, fside, kind="hand"):
        self.lead, self.lside, self.follow, self.fside, self.kind = lead, lside, follow, fside, kind
        self.w = Curve([(-1e9, [0.0])])
        self.r = Curve([(-1e9, [0.0])])
        # the tuck: his left hand draws her right hand across toward her left hip (0..1); for a closed link, r is
        # his right arm opening toward her before the closed position (she sees where she is going)
        self.tk = Curve([(-1e9, [0.0])])
        # the underarm pass's arch: his raised left arm carries the joined hands over her head to beyond her path,
        # the elbow up, so she passes under it (0..1)
        self.ar = Curve([(-1e9, [0.0])])
        self.on = []

    def ramp(self, t0, t1, w0, w1):
        self.w.add(t0, [w0])
        self.w.add(t1, [w1])


class Couple:
    def __init__(self, lane, y, lead, follow, u, O, dims, cfg):
        self.lane, self.y = lane, y
        self.lead, self.follow = lead, follow
        self.u = np.array(u, float)
        self.O = np.array(O, float)
        self.cfg = cfg
        self.geo = distances(dims[lead.person], dims[follow.person], cfg)
        self.links = {}
        self.instances = []
        self.seq = []
        self.t_from = -1e9

    @property
    def v(self):
        return np.array([-self.u[1], self.u[0]])


def distances(dl, df, cfg):
    """A pairing's geometry from the two rigs' sizes (arms corrected to adult proportions, blender/dance_body.py
    scale_arms): the connection height h (her waist and a little above, higher for a taller lead: 0.45 of his extra hip
    height), each arm's plan reach there, plus each shoulder's forward carry in an open frame (shoulder_fwd); the
    neutral distance N (pelvis to pelvis, both arms at neutral_ext of their length, elbows soft: the open position);
    the hard limit Amax (arms at 98%, the shoulders carried shoulder_fwd_stretch forward; in the stretch the counter-lean is in the legs and hips, the chest stays over
    the hips, so the shoulders don't go back); the anchor A (her place in the anchor: N plus the stretch it holds,
    leaving rock_room for his rock step on 1 before the arms are straight) and the compression C (forearms folded,
    the bodies clear)."""
    g = cfg["geometry"]
    h = df["hips_z"] + g["conn_above_hips"] + 0.45 * max(0.0, dl["hips_z"] - df["hips_z"])

    def reach(d, ext):
        dz = d["shoulder_z"] - g["knee_drop"] - h
        return math.sqrt(max((ext * d["arm"]) ** 2 - dz ** 2, 0.01))
    N = reach(dl, g["neutral_ext"]) + reach(df, g["neutral_ext"]) + 2 * g["shoulder_fwd"]
    # at full reach the shoulder blades carry the arms further forward and her chest comes over her hips
    Amax = reach(dl, 0.98) + reach(df, 0.98) + 2 * g["shoulder_fwd_stretch"]
    A = min(N + g["anchor_stretch"], Amax - g["rock_room"])
    C = max(N - g["comp_depth"], g["comp_min"])
    return {"h": h, "N": N, "A": A, "Amax": Amax, "C": C}


DEFAULT_DIMS = {"hips_z": 1.0, "shoulder_z": 1.42, "arm": 0.56, "height": 1.75, "leg": 0.88}


# ---------------------------------------------------------------- the planner

class Plan:
    """The whole floor from before the dancers' first count to the build horizon; simulated once (cached)."""

    def __init__(self, cfg, grid=None, world=None, dims=None, end_beat=None, verbose=False):
        self.cfg = cfg
        self.grid = grid or Grid(swing=cfg["swing"])
        self.world = world or load_json("config/world.json")
        self.verbose = verbose
        cast = cfg["cast"]
        people = set(cast["leads_by_lane"]) | set(cast["follows_by_lane"]) | {cast["instructor"]}
        self.dims = {p: (dims or {}).get(p, DEFAULT_DIMS) for p in people}
        CL = self.world["class_line"]
        self.lanes = CL["lane_y"]
        self.tracks = {}
        self.links = []
        self.couples = []
        self.log = []
        g = self.grid
        self.sw = cfg["swing"]
        self.phys = cfg["physics"]
        styles = rng("m3_dance_style2")
        main_lane = cfg["main_lane_start"]
        for i, p in enumerate(cast["leads_by_lane"]):
            lv = cfg["levels"]["lead1"] if i == main_lane else cfg["levels"]["lead2"] if i == main_lane - 1 else None
            self.tracks[f"lead{i}"] = Track(f"lead{i}", "lead", p, self._style(styles, "lead", lv))
        for i, p in enumerate(cast["follows_by_lane"]):
            lv = cfg["levels"]["follow"] if i == main_lane else None
            self.tracks[f"follow{i}"] = Track(f"follow{i}", "follow", p, self._style(styles, "follow", lv))
        self.tracks["instructor"] = Track("instructor", "instructor", cast["instructor"],
                                          self._style(styles, "lead", 0.9))
        for tr in self.tracks.values():
            tr.jit = rng(f"m3_dance_jitter_{tr.name}")
            tr.orn = rng(f"m3_dance_orn_{tr.name}")
        self.main_follow = f"follow{main_lane}"
        self.start_b = g.index(cfg["dance_start_bar"], 1)
        # (the build horizon: bar 31.1 for rounds 1 to 24; config "horizon_beat" extends it over the song, round 25)
        horizon = int(cfg["horizon_beat"]) if cfg.get("horizon_beat") is not None else g.index(31, 1)
        self.end_b = max(horizon, end_beat if end_beat is not None else horizon)
        self.build_end = self.end_b + 8
        self.rotations = self._rotation_beats()
        self.drift = {i: self._drift(i) for i in range(len(self.lanes))}
        self._build()
        self._simulate()
        self._derive()

    # styles and timing ------------------------------------------------------
    def _style(self, r, role, level=None):
        u = [float(x) for x in r.random(16)]
        lv = level if level is not None else 0.45 + 0.5 * u[0]
        st = {"level": lv, "step_scale": 0.92 + 0.16 * u[1], "lean_scale": 0.8 + 0.4 * u[2],
              "dip": 0.010 + 0.010 * u[3], "free_arm": u[4], "head_tilt": (u[5] - 0.5) * 6.0,
              "turnout": 5.0 + 6.0 * u[6], "stance": 0.07 + 0.015 * u[7],
              "swing": self.sw - 0.03 + 0.06 * u[8],
              "hip": (0.25 + 0.35 * u[9]) if role == "lead" else (0.45 + 0.45 * u[9] * (0.5 + 0.5 * lv)),
              "twist": (2.0 + 3.0 * u[10]) if role == "lead" else (4.0 + 6.0 * u[10] * lv),
              "orn": 0.15 + 0.5 * lv * u[11], "arm_style": int(u[12] * 3), "travel": 0.9 + 0.2 * lv * u[13]}
        T = self.cfg["timing"]
        if role == "lead":
            st["offset"] = -(T["lead_ahead_ms"][0] + (T["lead_ahead_ms"][1] - T["lead_ahead_ms"][0]) * u[14]) / 1000
            st["tau"] = (T["lead_anticipate_ms"][0] + (T["lead_anticipate_ms"][1] - T["lead_anticipate_ms"][0]) * lv) \
                / 1000
        else:
            st["offset"] = (T["follow_extra_ms"][0] + (T["follow_extra_ms"][1] - T["follow_extra_ms"][0]) * u[14]) \
                / 1000
            st["tau"] = 0.03
            st["response"] = (T["follow_response_ms"][1] - (T["follow_response_ms"][1] - T["follow_response_ms"][0]) * lv) \
                / 1000
        st["jitter"] = (T["jitter_ms"][1] - (T["jitter_ms"][1] - T["jitter_ms"][0]) * lv) / 1000
        st["omega"] = 2 * math.pi * (self.phys["track_hz"][0] + (self.phys["track_hz"][1] -
                                                                 self.phys["track_hz"][0]) * u[15])
        return st

    def _jit(self, tr):
        return float(np.clip(tr.jit.normal(0.0, tr.style["jitter"]), -2.5 * tr.style["jitter"],
                             2.5 * tr.style["jitter"]))

    def _drift(self, lane):
        """The slot's slow drift for a lane: offsets along and across the slot (m) and an angle (deg), each a sum of
        three slow sines (periods 7-28 s) with random phases."""
        r = rng(f"m3_dance_slot_lane{lane}")
        D = self.cfg["drift"]
        comps = []
        for amp in (D["along_m"], D["across_m"], D["angle_deg"]):
            per = r.uniform(7.0, 28.0, 3)
            ph = r.uniform(0, 2 * math.pi, 3)
            w = r.uniform(0.5, 1.0, 3)
            w = w / w.sum() * amp
            comps.append((per, ph, w))
        return comps

    def drift_at(self, lane, t):
        out = []
        for per, ph, w in self.drift[lane]:
            out.append(float(np.sum(w * np.sin(2 * math.pi * t / per + ph))))
        return out

    def world_pt(self, lane, t, p):
        """A point of a couple's slot frame (already in world xy, undrifted) moved by the lane's drift at time t."""
        dx, dy, da = self.drift_at(lane, t)
        c = np.array([0.0, self.lanes[lane]])
        q = rot2(np.asarray(p, float) - c, da) + c
        return q + np.array([dx, dy])

    def _rotation_beats(self):
        """Per instructor "Rotate" call (from the dancers' start): the beat the patterns finish by (the last beat at or
        before the call) and the release beat (the same beat, config "rotate_wait_beats" 0; with n > 0 the couples
        mark time in place for n beats while she calls and the hands open after). Releasing after the call would move
        the main couple's restart (and chorus 1's alignment), so it stays a proposal (decisions 15); the instructor's
        raised arm comes earlier instead (_instructor). Returns (end beat, release beat, call s)."""
        out = []
        wait = int(self.cfg.get("rotate_wait_beats", 0))
        for ev in self.grid.events["rotate"]:
            b = int(math.floor(self.grid.beat_at(ev["start"]) + 1e-6))
            if self.start_b < b:
                out.append((b, b + wait, ev["start"]))
        return out

    def T(self, b):
        return self.grid.time(b)

    # the build --------------------------------------------------------------
    def _build(self):
        cfg, g = self.cfg, self.grid
        n = len(self.lanes)
        self.t0 = self.T(self.start_b) - 2.5
        main0 = cfg["main_lane_start"]
        cps = []
        for i, y in enumerate(self.lanes):
            lead, fol = self.tracks[f"lead{i}"], self.tracks[f"follow{i}"]
            c = Couple(i, y, lead, fol, (1.0, 0.0), (cfg["geometry"]["lead_home_x"], y), self.dims, cfg)
            c.var = rng(f"m3_dance_var_lane{i}")
            c.S = cfg["geometry"]["pass_shift"][0] + (cfg["geometry"]["pass_shift"][1] -
                                                      cfg["geometry"]["pass_shift"][0]) * float(c.var.random())
            self._start_pose(c, self.t0)
            self._links(c, self.t0, two=False)
            cps.append(c)
        self.couples = cps
        ins = self.tracks["instructor"]
        I = self.world["class_line"]["instructor"]
        ins.key(self.t0, (I["x"], I["y"]), -90.0)
        ins.step(StepEv(self.t0, self.t0, "L", "start", "start"))
        ins.step(StepEv(self.t0, self.t0, "R", "start", "start"))
        ins.start_xy = np.array([I["x"], I["y"]])
        song_end = len(g.t) - 1
        rots = list(self.rotations)
        starts = {i: self.start_b for i in range(n)}
        for k in range(len(rots) + 1):
            be = rots[k][0] if k < len(rots) else None
            seg_end = (be - 1) if be is not None else song_end
            for c in cps:
                self._dance_segment(c, starts[c.lane], seg_end, k, be is not None)
            if be is None or be > self.build_end:
                break
            rb = rots[k][1]
            if rb > be:
                # the call: every couple marks time in place, connected, until the hands open
                for c in cps:
                    self._marks(c, be, rb - 1, "call")
            starts = self._rotate(rb, k, rots[k][2])
        self._instructor(ins)

    def _start_pose(self, c, t):
        lead, fol = c.lead, c.follow
        A = c.geo["A"]
        for tr, a, yaw in ((lead, 0.0, yaw_of(c.u)), (fol, A, yaw_of(c.u) + 180)):
            xy = self.world_pt(c.lane, t, c.O + a * c.u)
            tr.key(t, xy, yaw)
            for f in ("L", "R"):
                tr.step(StepEv(t, t, f, "start", "start"))
            tr.weight_foot = "R" if tr is lead else "L"
            tr.start_xy = xy

    def _links(self, c, t, two=True):
        L = Link(c.lead.name, "Left", c.follow.name, "Right")
        R = Link(c.lead.name, "Right", c.follow.name, "Left")
        Cl = Link(c.lead.name, "Right", c.follow.name, "Left", kind="closed")
        L.ramp(t - 1e-3, t, 0.0, 1.0)
        if two:
            R.ramp(t - 1e-3, t, 0.0, 1.0)
        c.links = {"LR": L, "RL": R, "CL": Cl}
        self.links += [L, R, Cl]
        c.follow.partners.append([t, 1e9, c.lead.name])
        c.t_from = t

    # sequences ----------------------------------------------------------------
    def sequence(self, c, k, b_start, b_end, ends_in_rotation):
        """Patterns for couple c in segment k from beat b_start, filling up to b_end: the main couple's from config,
        the others drawn from their own stream, phrase-aware (8-count patterns on the phrase's 1), with an even
        number of passes before a rotation (every follow back at the +X end). Returns (patterns, spare beats)."""
        cfg = self.cfg
        nb = b_end - b_start + 1
        main = c.follow.name == self.main_follow
        key = f"main_seg{k}"
        if main and key in cfg["sequence"]:
            seq = list(cfg["sequence"][key])
            fill = cfg["sequence"]["main_fill"]
            tot = sum(LENGTH[s] for s in seq)
            i = 0
            while tot + LENGTH[fill[i % len(fill)]] <= nb:
                seq.append(fill[i % len(fill)])
                tot += LENGTH[fill[i % len(fill)]]
                i += 1
            while seq and tot > nb:
                tot -= LENGTH[seq.pop()]
            return seq, nb - tot
        r = rng(f"m3_dance_class_lane{c.lane}_seg{k}")
        lv = 0.5 * (c.lead.style["level"] + c.follow.style["level"])
        P = dict(cfg["sequence"]["class_patterns"])
        if lv < 0.7:
            for x in ("XSP", "XLSP", "SPIN"):
                P[x] *= 0.3
        names, w = list(P), np.array(list(P.values()), float)
        w /= w.sum()
        for _ in range(400):
            seq, b = [], b_start
            while True:
                pos = self.grid.phrase_pos(b)
                cand = [s for s in names if b + LENGTH[s] - 1 <= b_end]
                if not cand:
                    break
                ww = np.array([w[names.index(s)] * (2.5 if (LENGTH[s] == 8 and pos == 0) else
                                                      0.15 if LENGTH[s] == 8 else 1.0) for s in cand])
                s = cand[int(r.choice(len(cand), p=ww / ww.sum()))]
                seq.append(s)
                b += LENGTH[s]
            spare = b_end - b + 1
            if spare > 3:
                continue
            if not ends_in_rotation or sum(SWITCH[s] for s in seq) % 2 == 0:
                return seq, spare
        seq = ["SP"] * (nb // 6)
        return seq, nb - 6 * len(seq)

    def _plan_cfg(self):
        """The whole-song plan the rig reads from `sequence.plan_from_beat` (config/m5_sequence.json, decisions 71; round 25),
        or None (rounds 1 to 24: the rig's own draws over the whole build)."""
        sq = self.cfg["sequence"]
        if not sq.get("plan") or sq.get("plan_from_beat") is None:
            return None
        if not hasattr(self, "_plan_json"):
            self._plan_json = load_json(sq["plan"])
        return self._plan_json

    def _plan_items(self, c, b_from, b_end):
        """The plan's items for couple c's lane from beat b_from up to b_end (inclusive), as (kind, name, b0, n): patterns
        (a stand-in from `sequence.plan_standins` for one the rig doesn't have yet, padded with weight changes to the
        item's length), holds, waits and settles (weight changes in place), her walk off the floor and back; the
        rotations are the rig's own (`_rotate`), so a rotation item ends the list. The first item must start on b_from."""
        P = self._plan_cfg()
        sq = self.cfg["sequence"]
        std = sq.get("plan_standins", {})
        items = sorted(P["lanes"][str(c.lane)]["items"], key=lambda it: it["b0"])
        out = []
        for it in items:
            if it["b0"] < b_from or it["b0"] > b_end:
                continue
            if it["b0"] > self.build_end:
                break          # (past the build horizon: not built)
            kind = it["kind"]
            if kind == "rotate":
                break
            if kind == "pattern":
                nm = it["name"]
                if nm not in LENGTH:
                    if nm not in std:
                        raise RuntimeError(f"lane {c.lane}: the plan's {nm} at {it['b0']} is not in the rig yet")
                    sn = std[nm]
                    out.append(("pattern", sn, it["b0"], LENGTH[sn], nm))
                    if it["len"] > LENGTH[sn]:
                        out.append(("wait", None, it["b0"] + LENGTH[sn], it["len"] - LENGTH[sn], f"{nm} stand-in"))
                    continue
                if LENGTH[nm] != it["len"]:
                    raise RuntimeError(f"lane {c.lane}: the plan's {nm} at {it['b0']} is {it['len']} beats")
                out.append(("pattern", nm, it["b0"], it["len"], None))
            elif kind in ("hold", "wait", "settle", "walk_off", "exit"):
                out.append((kind, None, it["b0"], it["len"], None))
            else:
                raise RuntimeError(f"lane {c.lane}: the plan's {kind} at {it['b0']} is not in the rig yet")
        if out and out[0][2] != b_from:
            raise RuntimeError(f"lane {c.lane}: the plan joins at beat {out[0][2]}, the rig at {b_from}")
        for a_, b_ in zip(out, out[1:]):
            if a_[2] + a_[3] != b_[2]:
                raise RuntimeError(f"lane {c.lane}: the plan's items at {a_[2]} and {b_[2]} don't tile")
        return out

    def _dance_segment(self, c, b_start, b_end, k, ends_in_rotation):
        """Fill beats [b_start, b_end] for couple c: a starter (in-place weight changes, the second hand taken) in the
        first segment, then the patterns; spare beats as in-place weight changes. Patterns past the build horizon are
        planned (c.seq) but not built. From `sequence.plan_from_beat` on, the patterns and the other items come from the
        whole-song plan (`_plan_items`): the rig's own patterns that start before it are kept whole, and the plan joins
        where the last of them ends (round 25)."""
        nb = b_end - b_start + 1
        if nb <= 0:
            return
        main = c.follow.name == self.main_follow
        if k == 0:
            st = self.cfg["sequence"]["starter"] if main else 2 + 2 * int(c.var.random() < 0.5)
            seq, spare = self.sequence(c, k, b_start + st, b_end, ends_in_rotation)
            spare += st
        else:
            seq, spare = self.sequence(c, k, b_start, b_end, ends_in_rotation)
        b = b_start
        if k == 0 and spare:
            st = spare
            c.next_pattern = seq[0] if seq else "SP"
            self._marks(c, b, b + st - 1, "starter")
            b += st
            spare = 0
        # (the items: the rig's own patterns, or before the plan's beat its own and then the plan's)
        items = [("pattern", nm, None, LENGTH[nm], None) for nm in seq]
        pf = self.cfg["sequence"].get("plan_from_beat") if self._plan_cfg() is not None else None
        if pf is not None and b + sum(LENGTH[x] for x in seq) >= pf:
            kept, bb = [], b
            for it in items:
                if bb >= pf:
                    break
                kept.append(it)
                bb += it[3]
            # (past the build horizon nothing is built, so the plan isn't read there)
            items = kept + (self._plan_items(c, bb, b_end) if bb <= self.build_end else [])
            spare = 0
            seq = [it[1] for it in items if it[0] == "pattern"]
        c.seq.append((b_start, [it[1] if it[0] == "pattern" else it[0] for it in items]))
        if k > 0 and items and items[0][0] == "pattern":
            ts0, ts1 = self.T(b - 1.6), self.T(b - 0.6)
            c.links["LR"].ramp(ts0, ts1, 0.0, 1.0)
            if HANDS[items[0][1]] == 2:
                c.links["RL"].ramp(ts0, ts1, 0.0, 1.0)
        for i_, it in enumerate(items):
            if b > self.build_end:
                return
            kind, name, _b0, n_, _note = it
            nx = items[i_ + 1] if i_ + 1 < len(items) else None
            pv = items[i_ - 1] if i_ > 0 else None
            c.next_name = (nx[1] if nx[0] == "pattern" else nx[0]) if nx else None
            c.prev_name = (pv[1] if pv[0] == "pattern" else pv[0]) if pv else None
            if getattr(c, "exited", False):
                # (after the lead's exit his follow stands alone at her end and he stays where he went: the plan's later
                # items for the lane are a new track's, from a cut; round 27)
                self._stand_alone(c, b, b + n_ - 1)
            elif kind == "pattern":
                self._pattern(c, name, b)
            elif kind == "exit":
                self._exit(c, b, n_)
            elif kind == "walk_off":
                self._walk_off(c, b, n_)
            elif kind == "settle":
                self._settle_back(c, b, n_, nx)
            else:
                c.next_pattern = nx[1] if nx and nx[0] == "pattern" else "SP"
                self._marks(c, b, b + n_ - 1, kind)
            b += n_
        if spare and b <= self.build_end:
            self._marks(c, b, b + spare - 1, "wait")

    def _walk_off(self, c, b0, n):
        """She walks off the floor and back (the plan's walk_off, verse 2, round 25): the hands open by b0 - 0.4 (from the
        end of her anchor, as at a rotation's release: human interventions 10), she walks out along the config's
        `walk_off.out` from the end of her slot she anchored at and back along `walk_off.back` to her anchor, half the beats
        each way, on the beat, alone (self-propelled), turning round at the far end toward her free foot's side; her first
        step turns toward her free foot, half turned (decisions 26). He marks time in place, watching her. The plan's
        settle that follows retakes the hands (`_settle_back`)."""
        W = self.cfg["walk_off"]
        lead, fol = c.lead, c.follow
        for L in c.links.values():
            L.ramp(self.T(b0 - 1.0), self.T(b0 - 0.4), float(L.w(self.T(b0 - 1.01))[0]), 0.0)
            if any(t_ > self.T(b0 - 1.0) for t_, _v in L.r.k):
                L.r.k = [kv for kv in L.r.k if kv[0] <= self.T(b0 - 0.3)]
                L.r._ready = False
                L.r.add(self.T(b0 - 0.3), [0.0])
        start = np.array(max(fol.ck, key=lambda kv: kv[0])[1])
        fol.key(self.T(b0 - 0.45), start, None)
        sgn = float(np.sign(c.u[0])) if c.u[0] != 0 else 1.0      # the slot's end she is at (+X or -X)
        home = self.world_pt(c.lane, self.T(b0 + n - 1), c.O + c.geo["A"] * c.u)
        n_out = n // 2
        out_ = [start] + [np.array([sgn * x, y]) for x, y in W["out"]]
        back_ = [out_[-1]] + [np.array([sgn * x, y]) for x, y in W["back"]] + [home]
        # out, feet together at the far end turned a quarter toward the side she turns round to (her free foot's then),
        # and back, the first step half turned on (decisions 26)
        free_ = "R" if fol.weight_foot == "L" else "L"
        free_back = free_ if n_out % 2 == 0 else ("R" if free_ == "L" else "L")
        d_out = yaw_of(unit(out_[-1] - out_[-2]))
        turn_ = -90.0 if free_back == "R" else 90.0
        b_mid = self._walk_steps(fol, out_, b0, n_out, d_out + turn_, free_)
        b_end = self._walk_steps(fol, back_, b_mid + 1, n - n_out, yaw_of(c.u) + 180, free_back)
        fol.walks.append((self.T(b0 - 0.5), self.T(b_end + 0.8)))
        fol.look.append((self.T(b0), "dir", None))
        fol.look.append((self.T(b_end - 1.5), "partner", lead.name))
        fol.events.append((self.T(b0), f"walks off the floor and back (beat {b0} to {b_end})"))
        for bb, f in self._alt(lead, b0, b0 + n - 1, "R"):
            tp = self.T(bb) + lead.style["offset"] + self._jit(lead)
            lead.step(StepEv(tp, self.T(bb), f, "mark", "wait", False, "wait", b0))
        for bb in range(b0, b0 + n):
            t = self.T(bb) + KAPPA
            lead.key(t, self.world_pt(c.lane, t, c.O), yaw_of(c.u))
        lead.look.append((self.T(b0 - 0.5), "partner", fol.name))
        lead.events.append((self.T(b0), f"marks time, watching {fol.name} walk off and back"))
        self._brake(fol, self.T(b0 + n - 0.5), self.T(b0 + n + 1.3))
        c.last_A = c.geo["A"]

    def _exit(self, c, b0, n):
        """The lead leaves the class (the plan's exit, Partner 4 in S7.3; round 27): the hands open by b0 - 0.4, as at a
        rotation's release; he walks to the table at the floor's edge (`exit.table`, x from his home, y in the world) in
        `exit.steps[0]` steps, stands there `exit.steps[1]` beats (the box lifted: a prop and a pose for the cameras' stage,
        not the rig), and walks on toward the door (`exit.out`) in `exit.steps[2]`, where he stands to the end of the item.
        His follow stands alone at her end, watching him go (`_stand_alone`)."""
        E = self.cfg["exit"]
        lead, fol = c.lead, c.follow
        for L in c.links.values():
            L.ramp(self.T(b0 - 1.0), self.T(b0 - 0.4), float(L.w(self.T(b0 - 1.01))[0]), 0.0)
            if any(t_ > self.T(b0 - 1.0) for t_, _v in L.r.k):
                L.r.k = [kv for kv in L.r.k if kv[0] <= self.T(b0 - 0.3)]
                L.r._ready = False
                L.r.add(self.T(b0 - 0.3), [0.0])
        home = np.array(self.world_pt(c.lane, self.T(b0), c.O))
        # (his weight starts toward his first step as the hands open, not after: from a later start the sim's first step
        # took 1.6 m/s)
        lead.key(self.T(b0 - 0.7), home, None)
        n1, nh, n2 = E["steps"]
        table = np.array([home[0] + E["table"][0], E["table"][1]])
        door = np.array(E["out"], float)
        free_ = "R" if lead.weight_foot == "L" else "L"
        yaw_t = yaw_of(unit(table - home))
        b1 = self._walk_steps(lead, [home, table], b0, n1, yaw_t, free_)
        for bb, f in self._alt(lead, b1 + 1, b1 + nh, "R" if lead.weight_foot == "L" else "L"):
            lead.step(StepEv(self.T(bb) + lead.style["offset"], self.T(bb), f, "mark", "wait", False, "wait", b0))
        for bb in range(b1 + 1, b1 + nh + 1):
            lead.key(self.T(bb) + KAPPA, table, yaw_t)
        free2_ = "R" if lead.weight_foot == "L" else "L"
        if E.get("out_via") is not None:
            # (round 32: on to the door by way of out_via, so his last steps cross the floor's edge square to it and step up
            # onto the perimeter, the edge between two steps; the walk as long as round 27's)
            via_ = np.array(E["out_via"], float)
            b2 = self._walk_steps(lead, [table, via_, door], b1 + nh + 1, n2, yaw_of(unit(door - via_)), free2_)
            c.exit_at = (door, yaw_of(unit(door - via_)))
        else:
            b2 = self._walk_steps(lead, [table, door], b1 + nh + 1, n2, yaw_of(unit(door - table)), free2_)
            c.exit_at = (door, yaw_of(unit(door - table)))
        lead.look.append((self.T(b0 - 0.5), "dir", None))
        lead.events.append((self.T(b0), f"leaves the class: to the table by {b1}, on toward the door {b1 + nh + 1} to {b2}"))
        c.exited = True
        c.follow.partners[-1][1] = self.T(b0 + 0.05)
        self._stand_alone(c, b0, b0 + n - 1, lead_from=b2 + 1)

    def _stand_alone(self, c, b0, b1, lead_from=None):
        """A follow standing alone at her end, weight changes every other beat, watching her lead (round 27); her lead, gone
        (`_exit`), standing where he went from `lead_from`. From EXIT_WATCH's beat on she turns her body after him as he goes,
        a share of the way to facing him, unhurried, with a weight change on each beat she turns (round 28)."""
        fol, lead = c.follow, c.lead
        f0_ = yaw_of(c.u) + 180
        th_ = {bb: 0.0 for bb in range(b0, b1 + 1)}
        if EXIT_WATCH is not None and b0 >= EXIT_WATCH[3] and lead.ck:
            share_, rate_, lag_, _from = EXIT_WATCH
            ck_ = sorted(lead.ck, key=lambda kv: kv[0])
            kt_ = np.array([kv[0] for kv in ck_]); kx_ = np.array([kv[1] for kv in ck_])
            prev_ = getattr(c, "watch_th", 0.0)      # (carried on from the item before)
            for bb in range(b0, b1 + 1):
                t_ = self.T(bb + lag_)
                him_ = np.array([np.interp(t_, kt_, kx_[:, 0]), np.interp(t_, kt_, kx_[:, 1])])
                her_ = np.asarray(self.world_pt(c.lane, self.T(bb), c.O + c.geo["A"] * c.u), float)
                want_ = share_ * wrap180(yaw_of(unit(him_ - her_)) - f0_) if np.linalg.norm(him_ - her_) > 0.3 else prev_
                prev_ = prev_ + float(np.clip(want_ - prev_, -rate_, rate_))
                th_[bb] = prev_
            c.watch_th = prev_
        f_ = "R" if fol.weight_foot == "L" else "L"
        last_ = None
        for bb in range(b0, b1 + 1):
            turning_ = abs(th_[bb] - th_.get(bb - 1, th_[bb])) > 3.0 or abs(th_.get(bb + 1, th_[bb]) - th_[bb]) > 3.0
            if last_ is None or bb - last_ >= 2 or turning_:
                fol.step(StepEv(self.T(bb) + fol.style["offset"], self.T(bb), f_, "mark", "settle", False, "settle", b0))
                f_ = "R" if f_ == "L" else "L"
                last_ = bb
        for bb in range(b0, b1 + 1):
            t = self.T(bb) + KAPPA
            fol.key(t, self.world_pt(c.lane, t, c.O + c.geo["A"] * c.u), f0_ + th_[bb])
        self._brake(fol, self.T(b0 - 0.2), self.T(b1 + 1.25))
        fol.look.append((self.T(b0), "partner", lead.name))
        lf_ = b0 if lead_from is None else lead_from
        if getattr(c, "exit_at", None) is not None and lf_ <= b1:
            p_, y_ = c.exit_at
            for bb in range(lf_, b1 + 1):
                lead.key(self.T(bb) + KAPPA, p_, y_)

    def _settle_back(self, c, b0, n, nx):
        """She settles back in her anchor after the walk off and the hands are retaken over b0 - 0.6 to b0 + 0.4 (both for a
        two-hand pattern next), with weight changes in place (round 25)."""
        two = bool(nx and nx[0] == "pattern" and HANDS[nx[1]] == 2)
        c.links["LR"].ramp(self.T(b0 - 0.6), self.T(b0 + 0.4), 0.0, 1.0)
        if two:
            c.links["RL"].ramp(self.T(b0 - 0.6), self.T(b0 + 0.4), 0.0, 1.0)
        c.next_pattern = nx[1] if nx and nx[0] == "pattern" else "SP"
        self._marks(c, b0, b0 + n - 1, "settle")

    def _walk_steps(self, tr, path, b1, nsteps, end_yaw, free_foot):
        """Walk a polyline in exactly nsteps steps on the beat from beat b1 (the first with the free foot), finishing with
        the feet together at the end point facing end_yaw; each step faces along the path where it lands, the first
        half turned toward the free foot's side (decisions 26). Her own timing, her own jitter stream for it (so the
        draws after the build don't move: see `_rotate`). Returns the beat of the last step."""
        path = [np.asarray(p, float) for p in path]
        seg = [np.linalg.norm(path[i + 1] - path[i]) for i in range(len(path) - 1)]
        total = sum(seg)

        def at(s_):
            d = s_ * total
            for i, L in enumerate(seg):
                if d <= L or i == len(seg) - 1:
                    return path[i] + (path[i + 1] - path[i]) * (d / max(L, 1e-9)), unit(path[i + 1] - path[i])
                d -= L
        jit_main_, tr.jit = tr.jit, rng(f"m3_dance_jitter_{tr.name}_walkoff_{b1}")
        w = np.ones(nsteps)
        w[[0, -1]], w[[1, -2]] = 0.55, 0.85
        prof = np.concatenate([[0.0], np.cumsum(w)])
        prof /= prof[-1]
        foot = free_foot
        b = b1
        for i in range(1, nsteps + 1):
            c_, d = at(prof[i])
            # (facing along the path a little ahead of the step, so a turn in the path is shared by the steps into it)
            _c2, d2 = at(min(1.0, prof[i] + 0.35 / max(total, 1e-6)))
            yaw = yaw_of(unit(d + d2))
            if i == 1:
                cur = tr.cur_yaw
                tw_ = wrap180(yaw - cur)
                if abs(tw_) > 150.0:
                    # (a turn about: toward the free foot's side, her right foot free turning clockwise)
                    tw_ = -abs(tw_) if foot == "R" else abs(tw_)
                outside_ = (tw_ < -45.0 and foot == "L") or (tw_ > 45.0 and foot == "R")
                yaw = cur + (1.0 if outside_ else 0.5) * tw_
            if i == nsteps:
                yaw = end_yaw
            elif i == nsteps - 1:
                yaw = yaw_of(d) + 0.5 * wrap180(end_yaw - yaw_of(d))
            tp = self.T(b) + tr.style["offset"] + self._jit(tr)
            tr.step(StepEv(tp, self.T(b), foot, "walk", "walk", False, "walk", b1))
            tr.key(tp + KAPPA + 0.05, c_, yaw)
            foot = "R" if foot == "L" else "L"
            b += 1
        tr.jit = jit_main_
        tr.events.append((self.T(b1), f"walk {total:.2f} m in {nsteps} steps"))
        return b - 1

    def _marks(self, c, b0, b1, label):
        """Both partners change weight in place on each beat of [b0, b1] (the lead ending on his right, the follow on
        her left), connected; the follow braked in her anchor stance; the second hand taken over the last beat when a
        two-hand pattern follows."""
        for tr, end_foot, role in ((c.lead, "R", "lead"), (c.follow, "L", "follow")):
            beats = list(range(b0, b1 + 1))
            nn = len(beats)
            feet = [end_foot if (nn - 1 - i) % 2 == 0 else ("R" if end_foot == "L" else "L") for i in range(nn)]
            if feet and feet[0] == tr.weight_foot:
                beats, feet = beats[1:], feet[1:]
            off = tr.style["offset"] if role == "lead" else c.lead.style["offset"]
            for bb, f in zip(beats, feet):
                tp = self.T(bb) + off + self._jit(c.lead)
                tr.step(StepEv(tp, self.T(bb), f, "mark", label, conn=(role == "follow"), pattern=label, b0=b0))
        # hold the plan in place (the lead's home, her anchor), drifting with the slot, up to the last held beat
        # (the next pattern's own keys take over from its count 1)
        for bb in range(b0, b1 + 1):
            t = self.T(bb) + KAPPA
            c.lead.key(t, self.world_pt(c.lane, t, c.O), yaw_of(c.u))
            c.follow.key(t, self.world_pt(c.lane, t, c.O + c.geo["A"] * c.u), yaw_of(c.u) + 180, conn=True)
        self._brake(c.follow, self.T(b0 - 0.2), self.T(b1 + 1.25))
        c.last_A = c.geo["A"]
        if label == "starter" and HANDS.get(getattr(c, "next_pattern", "SP"), 2) == 2:
            # the second hand: offered and taken over the beat before a two-hand first pattern
            c.links["RL"].ramp(self.T(b1 - 0.7), self.T(b1 + 0.3), 0.0, 1.0)

    def _brake(self, tr, t_on, t_off, full=None):
        mu = self.phys["brake_mu"]
        tr.brake.add(t_on - 0.12, [0.0])
        if full is not None and full > t_on + 0.15:
            tr.brake.add(t_on + 0.10, [0.3 * mu])
            tr.brake.add(full, [mu])
        else:
            tr.brake.add(t_on + 0.10, [mu])
        tr.brake.add(t_off - 0.12, [mu])
        tr.brake.add(t_off + 0.08, [0.0])

    def _geometry(self, c, name):
        g = dict(c.geo)
        lv = 0.5 * (c.lead.style["level"] + c.follow.style["level"])
        r = c.var
        G = self.cfg["geometry"]
        g["A"] = c.geo["A"] * (1.0 + G["anchor_var"] * float(r.normal())) + G["anchor_extra"] * lv
        g["A"] = min(g["A"], c.geo["Amax"] - G["rock_room"] + 0.02)
        g["C"] = c.geo["C"] * (1.0 + 0.04 * float(r.normal()))
        g["S"] = c.S * (1.0 + 0.15 * float(r.normal()))
        g["W"] = (G["pass_width"][0] + (G["pass_width"][1] - G["pass_width"][0]) * float(r.random())) * \
            (0.85 + 0.15 * lv)
        g["along"] = 0.03 * float(r.normal())
        # his rock step on 1 takes her from where she anchored to straight arms (the stretch), no further
        last = getattr(c, "last_A", c.geo["A"])
        g["rock"] = float(np.clip(c.geo["Amax"] - 0.015 - max(last, g["A"]), 0.03, 0.13))
        # (his height over hers: the tuck turn's way back for near-equal heights, TUCK_TRAVEL_EQ)
        g["dh"] = float(self.dims[c.lead.person]["height"] - self.dims[c.follow.person]["height"])
        g["pair"] = f"{c.lead.name}/{c.follow.name}"
        return g

    def _pattern(self, c, name, b0):
        G = self._geometry(c, name)
        G["b0"] = b0             # (for the rules gated by beat: round 26)
        if name == "WHIP" and getattr(c, "prev_name", None) == "TUCK" and WHIP_AFTER_TUCK_FROM is not None and \
                b0 >= WHIP_AFTER_TUCK_FROM:
            # (a whip that follows a tuck turn: her turn into the hold later, WHIP_AFTER_TUCK_TURN; round 25)
            G["fol_turn_late"] = WHIP_AFTER_TUCK_TURN
            c.follow.events.append((self.T(b0), f"whip after a tuck turn (beat {b0})"))
            self.__dict__.setdefault("whips_after_tuck", []).append((c.lead.name, c.follow.name, b0))
        if name == "TUCK":
            # (before a rotation's release her way back is evened out over the turn: TUCK_TRAVEL)
            G["to_release"] = any(rb_ == b0 + LENGTH[name] for _be, rb_, _c in self.rotations)
        spec = PATTERNS[name](G)
        n = spec["n"]
        if name == "TUCK":
            # (the hand down sooner before a rotation's release or an underarm pass: TUCK_DOWN_*)
            dn_ = TUCK_DOWN_RELEASE if any(rb_ == b0 + n for _be, rb_, _c in self.rotations) else \
                TUCK_DOWN_UAP if getattr(c, "next_name", None) == "UAP" else None
            if dn_ is TUCK_DOWN_RELEASE and TUCK_DOWN_RELEASE_EQ is not None and G.get("dh", 1.0) < TUCK_EQ_DH_M:
                dn_ = TUCK_DOWN_RELEASE_EQ     # (a near-equal couple's: round 24)
            if dn_ is not None:
                up_ = [kv for kv in spec["raise_"] if float(kv[0]) <= 2.95 + 1e-6]
                cub_ = (dn_ is TUCK_DOWN_RELEASE or dn_ is TUCK_DOWN_RELEASE_EQ) and TUCK_DOWN_RELEASE_EASE == "cubic"
                spec["raise_"] = up_ + ease_keys(dn_[0], dn_[1], 1.0, 0.0, f=smooth3 if cub_ else None)[1:]
        if name == "UAP" and UAP_RAISE_AFTER_TUCK is not None and getattr(c, "prev_name", None) == "TUCK":
            # (after a tuck turn its raise starts later, so the tuck's hand comes down once she is round: round 24)
            dn_ = [kv for kv in spec["raise_"] if float(kv[0]) > 2.1 + 1e-6]
            spec["raise_"] = ease_keys(UAP_RAISE_AFTER_TUCK[0], UAP_RAISE_AFTER_TUCK[1], 0.0, 1.0) + dn_
        lead, fol = c.lead, c.follow
        O, u = c.O.copy() + G["along"] * c.u, c.u.copy()
        v = np.array([-u[1], u[0]])
        swl, swf = lead.style["swing"], fol.style["swing"]
        # the lead's timing: his offset, and a jitter per count (one draw each, his stream) applied as a smooth warp
        # of the pattern's time, shared by his keys and his plan for her
        labels = sorted({r[0] for r in spec["lead"] + spec["follow"] + spec["lsteps"] + spec["fsteps"]},
                        key=lambda s_: lab_off(s_, swl))
        jc = np.array([self._jit(lead) for _ in range(n + 1)])

        def warp(off):
            return float(np.interp(off, np.arange(n + 1), jc))
        tl = {}
        for lab in labels:
            off = lab_off(lab, swl)
            tl[lab] = self.T(b0 + off) + lead.style["offset"] + warp(off)

        def W(t, a, b):
            return self.world_pt(c.lane, t, O + a * u + b * v)
        travel = lead.style["travel"]
        for lab, a, b, rel in spec["lead"]:
            t = tl[lab] + KAPPA
            lead.key(t, W(t, a * travel, b), yaw_of(u) + rel)
        for lab, a, b, rel in spec["follow"]:
            t = tl[lab] + KAPPA
            fol.key(t, W(t, a, b), yaw_of(u) + rel, conn=spec.get("fol_yaw_conn", True))
        if spec.get("pivot_brake"):
            # (stage 3v: her centre braked over her pivot ball through the turn, released for her step back on 5)
            pb0_, pb1_ = spec["pivot_brake"][:2]; mu_ = self.phys["brake_mu"] * (spec["pivot_brake"][2] if len(spec["pivot_brake"]) > 2 else 1.0)
            tp0_ = self.T(b0 + pb0_ - 1) + lead.style["offset"]; tp1_ = self.T(b0 + pb1_ - 1) + lead.style["offset"]
            fol.brake.add(tp0_ - 0.12, [0.0]); fol.brake.add(tp0_ + 0.08, [mu_]); fol.brake.add(tp1_ - 0.15, [mu_]); fol.brake.add(tp1_ - 0.05, [0.0])
        na = 0
        for lab, foot, kind in spec["lsteps"]:
            ev = StepEv(tl[lab], self.T(b0 + lab_off(lab, swl if "&" in lab else 0)), foot, kind, lab, False, name, b0)
            if kind == "anchor":
                ev.anchor_n, na = na, na + 1
            lead.step(ev)
        na = 0
        for lab, foot, kind in spec["fsteps"]:
            # her own swing for the "&"; the lead's offset and jitter for the plan (her lag is added later)
            base = self.T(b0 + lab_off(lab, swf)) + (tl[lab] - self.T(b0 + lab_off(lab, swl)))
            ev = StepEv(base, self.T(b0 + lab_off(lab, swf if "&" in lab else 0)), foot, kind, lab, True, name, b0)
            if kind == "anchor":
                ev.anchor_n, na = na, na + 1
            fol.step(ev)
        self._ornament(c, name, b0, spec, tl)
        for tr, role in ((lead, "lead"), (fol, "follow")):
            tr.patterns.append((b0, name, n))
            tr.events.append((self.T(b0), f"{NAMES[name]} (beat {b0}, bar "
                                          f"{self.grid.bar[b0] if b0 < len(self.grid.bar) else '?'})"))
            tr.look.append((self.T(b0 - 1), "partner", fol.name if role == "lead" else lead.name))
        # hands
        L, R, Cl = c.links["LR"], c.links["RL"], c.links["CL"]
        t1 = self.T(b0)
        if spec["hands"] == 1:
            if float(R.w(t1 - 0.06)[0]) > 1e-3:
                R.ramp(t1 - 0.05, self.T(b0 + 0.45), float(R.w(t1 - 0.06)[0]), 0.0)
        else:
            prev = float(R.w(t1 - 0.3)[0])
            if prev < 0.99:
                R.ramp(self.T(b0 - 1.4), self.T(b0 - 0.55), prev, 1.0)
            else:
                R.w.add(t1, [1.0])
        for lk, a, b in spec.get("release", []):
            K = c.links[lk]
            ta, tb = self.T(b0 + lab_off(a, swl)) + lead.style["offset"], self.T(b0 + lab_off(b, swl)) + \
                lead.style["offset"]
            K.ramp(ta, tb, float(K.w(ta - 0.01)[0]), 0.0)
        for lk, a, b in spec.get("take", []):
            K = c.links[lk]
            ta, tb = self.T(b0 + lab_off(a, swl)) + lead.style["offset"], self.T(b0 + lab_off(b, swl)) + \
                lead.style["offset"]
            K.ramp(ta, tb, 0.0, 1.0)
        rk_ = [(self.T(b0 + lab_off(lab, swl)) + lead.style["offset"], r) for lab, r in spec.get("raise_", [])]
        if rk_ and L.r.k:
            # (a pattern's raise takes over from the last one's where its own keys begin: the tuck's hand comes down to
            # 6.55, and an underarm pass after it starts its raise on the 0.3 before its 1; round 15)
            L.r.k = [kv for kv in L.r.k if kv[0] < min(t_ for t_, _r in rk_) - 1e-6]
            L.r._ready = False
        for t_, r in rk_:
            L.r.add(t_, [r])
        for lab, k_ in spec.get("tuck", []):
            L.tk.add(self.T(b0 + lab_off(lab, swl)) + lead.style["offset"], [k_])
        for lab, k_ in spec.get("arch", []):
            L.ar.add(self.T(b0 + lab_off(lab, swl)) + lead.style["offset"], [k_])
        for lab, r in spec.get("open_", []):
            Cl.r.add(self.T(b0 + lab_off(lab, swl)) + lead.style["offset"], [r])
        # chests: his on his timing, hers answering it after her response delay
        def tlab(lab):
            off = lab_off(lab, swl)
            return self.T(b0 + off) + lead.style["offset"] + warp(off)
        for lab, d_ in spec.get("lframe", []):
            lead.frame.add(tlab(lab) + KAPPA, [d_])
        for lab, d_ in spec.get("fframe", []):
            fol.frame.add(tlab(lab) + KAPPA + fol.style.get("response", 0.0), [d_])
        for lab, d_ in spec.get("duck", []):
            fol.duck.add(tlab(lab) + KAPPA, [d_])
        for lab, w in spec.get("closed", []):
            Cl.w.add(self.T(b0 + lab_off(lab, swl)) + lead.style["offset"], [w])
        if "free" in spec:
            fa, fb = spec["free"]
            fol.free.append((self.T(b0 + lab_off(fa, swl)) + lead.style["offset"],
                             self.T(b0 + lab_off(fb, swl)) + lead.style["offset"]))
        # her anchor: her braking comes in over the anchor (from its first count, full by its last) and holds until a
        # quarter beat after the next 1
        an = int(spec["anchor"])
        self._brake(fol, self.T(b0 + an - 1) + lead.style["offset"], self.T(b0 + n + 0.3),
                    full=self.T(b0 + n - 1 + 0.1) + lead.style["offset"])
        if "hold" in spec:
            # (the held sugar push's compression held still: braked as in her anchor, his correction off; round 27)
            h0_, h1_ = spec["hold"]
            self._brake(fol, self.T(b0 + h0_ - 1) + lead.style["offset"], self.T(b0 + h1_ - 1) + lead.style["offset"])
        c.instances.append({"name": name, "b0": b0, "n": n, "stretch": spec["stretch"], "comp": spec["comp"],
                            "t_stretch": tl[spec["stretch"]], "t_comp": self.T(b0 + lab_off(spec["comp"], swl)),
                            "lead": lead.name, "follow": fol.name, "N": c.geo["N"], "A": G["A"], "u": tuple(u),
                            "t0": self.T(b0), "t1": self.T(b0 + n)})
        c.last_A = G["A"] + (0.03 if name == "XLSP" else 0.0)
        if spec["switch"]:
            c.u = -u
            c.O = c.O + G["S"] * (0.5 if name == "XLSP" else 1.0) * u

    # ornaments ---------------------------------------------------------------
    def _ornament(self, c, name, b0, spec, tl):
        """Sparse, seeded styling: syncopated anchors (a coaster, a kick-ball-change), the follow's free-arm sweeps,
        the lead's free hand. Rates rise with the dancer's level; the Follow (the main couple) is the most polished."""
        lead, fol = c.lead, c.follow
        n = spec["n"]
        a0, a1, a2 = str(n - 1), "&" + str(n - 1), str(n)
        for tr in (fol, lead):
            r = tr.orn
            u = float(r.random())
            rate = tr.style["orn"] * (0.6 if tr.role == "lead" else 1.0)
            evs = [e for e in tr.steps[-12:] if e.b0 == b0 and e.label in (a0, a1, a2)]
            if len(evs) == 3 and u < rate * 0.55:
                kind = "coaster" if (tr.role == "lead" or float(r.random()) < 0.5) else "kbc"
                if kind == "kbc" and name in ("TUCK", "SPIN"):
                    # (the anchor's first step is the turn's last: kicked, the free foot went out while she was still
                    # turning on the other, and her legs crossed; round 15)
                    kind = "coaster"
                for e in evs:
                    e.extra["synco"] = kind
                if kind == "kbc":
                    # step, kick-ball-change: the free foot kicks between the anchor's first step and its "&"
                    e0 = evs[0]
                    kick = StepEv(0.5 * (evs[0].t_plan + evs[1].t_plan), None, evs[1].foot, "kick", "kick",
                                  evs[0].conn, name, b0)
                    kick.extra["synco"] = "kbc"
                    tr.steps.insert(tr.steps.index(evs[1]), kick)
                tr.events.append((self.T(b0 + n - 2), f"syncopated anchor: {kind}"))
        # free-arm styling (the follow): in one-hand patterns, a sweep of the free arm through the pass or turn
        hands = spec["hands"]
        if fol.role == "follow":
            lv = fol.style["level"]
            u = float(fol.orn.random())
            if (hands == 1 or name in ("TUCK", "SPIN")) and u < 0.35 + 0.6 * lv:
                amt = 0.5 + 0.5 * lv * float(fol.orn.random())
                ta = self.T(b0 + 1.6) + lead.style["offset"]
                tb = self.T(b0 + n - 1.2) + lead.style["offset"]
                fol.arm_style.append((ta, tb, "sweep", amt))
            elif u > 0.85:
                ta = self.T(b0 + n - 2) + lead.style["offset"]
                fol.arm_style.append((ta, ta + 1.4, "hip", 0.8))
        if lead.role == "lead" and hands == 1:
            u = float(lead.orn.random())
            if u < 0.25 + 0.4 * lead.style["level"]:
                ta = self.T(b0 + 0.6)
                lead.arm_style.append((ta, self.T(b0 + n - 0.4), "waist", 1.0))

    # the rotation -------------------------------------------------------------
    def _rotate(self, rb, k, call_t):
        """Every lead lets go from the end of her anchor (the beat before the release beat rb) to just after its &,
        so the hand has opened before she walks off (human interventions 10), and she walks one lane toward -Y on the
        beat (six steps), joining the next lead; the -Y end follow walks round the +X end of the slots to the +Y end.
        Walking alone, she is self-propelled. Returns each lane's start beat for the next segment."""
        cfg, g = self.cfg, self.grid
        n = len(self.lanes)
        cps = self.couples
        G = cfg["geometry"]
        t_rel = self.T(rb)
        self.log.append(f"rotation {k + 1}: call {call_t:.2f} s, release beat {rb} ({t_rel:.2f} s, bar "
                        f"{g.bar[rb]}.{g.bib[rb]})")
        for c in cps:
            eq_ = float(self.dims[c.lead.person]["height"] - self.dims[c.follow.person]["height"]) < TUCK_EQ_DH_M
            for L in c.links.values():
                # (a raised hand still coming down at the beat before the release lets go ROT_LETGO_LATE later, a near-equal
                # couple's ROT_LETGO_LATE_EQ: round 24)
                up_ = any(t_ > self.T(rb - 1.0) and v_[0] > 0.02 for t_, v_ in L.r.k)
                lt_ = (ROT_LETGO_LATE_EQ if eq_ else ROT_LETGO_LATE) if up_ else 0.0
                L.ramp(self.T(rb - 1.0 + lt_), self.T(rb - 0.4 + lt_), float(L.w(self.T(rb - 1.01 + lt_))[0]), 0.0)
                t_r, t_z = self.T(rb - 1.0 + lt_), self.T(rb - 0.3 + lt_)
                if any(t_ > t_r for t_, _v in L.r.k):
                    # (a raised hand still coming down as the hands open finishes coming down, by the time they have let
                    # go: cut at the release, the tuck turn's hand before rotation 1 fell at 1.4 m/s; round 15)
                    L.r.k = [kv for kv in L.r.k if kv[0] <= t_z]
                    L.r._ready = False
                    L.r.add(t_z, [0.0])
                else:
                    L.r.add(t_r, [0.0])
            c.follow.partners[-1][1] = self.T(rb + 0.05)
        new_follow = {}
        for i, c in enumerate(cps):
            j = (i - 1) % n if cfg["rotate_direction"] < 0 else (i + 1) % n
            new_follow[j] = c.follow
        # (the main couple's restart beat per rotation: a list by rotation, or one beat for the first; round 25)
        rm_ = cfg["main_restart_beat"]
        restart_main = int(rm_[k]) if isinstance(rm_, (list, tuple)) else int(rm_)
        offs = cfg["sequence"]["class_start_offsets"]
        ro = rng(f"m3_dance_restart_{k}")
        off_draw = [int(ro.choice(offs)) for _ in range(n)]
        self.restart_draws = getattr(self, "restart_draws", {})
        self.restart_draws[k] = {"main": restart_main, "offsets": off_draw}
        starts = {}
        for j, c in enumerate(cps):
            fol = new_follow[j]
            lead = c.lead
            # (from the second rotation on, her walk's and settle's jitter come from a stream of their own: on her own
            # stream they moved every later draw on it, and her steps' jitter is drawn from it after the build, from her
            # first step on; extending the horizon over rotation 2 moved every follow's steps from 10.8 s; round 25)
            jit_own_ = k >= 1
            if jit_own_:
                jit_main_, fol.jit = fol.jit, rng(f"m3_dance_jitter_{fol.name}_rot{k + 1}")
            geo = distances(self.dims[lead.person], self.dims[fol.person], cfg)
            tgt_t = self.T(rb + 6)
            target = self.world_pt(j, tgt_t, c.O + geo["A"] * c.u)
            fyaw = yaw_of(c.u) + 180
            start = np.array(max(fol.ck, key=lambda kv: kv[0])[1])
            # she stays in her anchor's place while his hand opens, and leaves on the & before the walk's first step
            fol.key(self.T(rb - 0.45), start, None)
            wrap = abs(self.lanes[j] - start[1]) > 3.0
            if not wrap:
                path = [start, target]
            else:
                xo = G["walk_round_x"] * np.sign(c.u[0] if c.u[0] != 0 else 1.0)
                path = [start, np.array([xo, start[1] + 0.6 * np.sign(target[1] - start[1])]),
                        np.array([xo, target[1] - 0.6 * np.sign(target[1] - start[1])]), target]
            b_arr = self._walk(fol, path, rb, fyaw, wrap)
            fol.walks.append((self.T(rb - 0.5), self.T(b_arr + 0.8)))
            fol.look.append((self.T(rb), "dir", None))
            fol.look.append((self.T(b_arr - 1.5), "partner", lead.name))
            main = fol.name == self.main_follow
            s = max(b_arr + 1, restart_main if main else restart_main + off_draw[j])
            if wrap:
                s = b_arr + 2
            starts[j] = s
            # the follow settles in her anchor and changes weight until the beat before the start
            self._settle(fol, lead, c, j, b_arr + 1, s - 1, geo)
            if jit_own_:
                fol.jit = jit_main_
            # the lead marks time from the release until the start, ending on his right
            for bb, f in self._alt(lead, rb, s - 1, "R"):
                tp = self.T(bb) + lead.style["offset"] + self._jit(lead)
                lead.step(StepEv(tp, self.T(bb), f, "mark", "wait", False, "wait", rb))
            for bb in range(rb, s):
                t = self.T(bb) + KAPPA
                lead.key(t, self.world_pt(j, t, c.O), yaw_of(c.u))
            lead.look.append((self.T(rb + 0.5), "partner", fol.name))
            c.follow = fol
            c.geo = geo
            c.last_A = geo["A"]
            Lk = Link(lead.name, "Left", fol.name, "Right")
            Rk = Link(lead.name, "Right", fol.name, "Left")
            Ck = Link(lead.name, "Right", fol.name, "Left", kind="closed")
            c.links = {"LR": Lk, "RL": Rk, "CL": Ck}
            self.links += [Lk, Rk, Ck]
            fol.partners.append([self.T(s - 1.7), 1e9, lead.name])
            c.t_from = self.T(s - 1.7)
            self.log.append(f"  lane {j} (y {self.lanes[j]:+.1f}): {fol.name} (fig {fol.person}) joins {lead.name} "
                            f"(fig {lead.person}); {'walks round, ' if wrap else ''}arrives beat {b_arr}, "
                            f"dances from beat {s} (bar {g.bar[s] if s < len(g.bar) else '?'}."
                            f"{g.bib[s] if s < len(g.bib) else '?'}); N {geo['N']:.2f} m, A {geo['A']:.2f} m, "
                            f"C {geo['C']:.2f} m, h {geo['h']:.2f} m")
        return starts

    def _alt(self, tr, b_from, b_to, end_foot):
        beats = list(range(b_from, b_to + 1))
        nn = len(beats)
        feet = [end_foot if (nn - 1 - i) % 2 == 0 else ("R" if end_foot == "L" else "L") for i in range(nn)]
        if feet and feet[0] == tr.weight_foot:
            beats, feet = beats[1:], feet[1:]
        return list(zip(beats, feet))

    def _settle(self, fol, lead, c, lane, b0, b1, geo):
        for bb, f in self._alt(fol, b0, b1, "L"):
            tp = self.T(bb) + fol.style["offset"] + self._jit(fol)
            fol.step(StepEv(tp, self.T(bb), f, "mark", "settle", False, "settle", b0))
        for bb in range(b0, b1 + 1):
            t = self.T(bb) + KAPPA
            fol.key(t, self.world_pt(lane, t, c.O + geo["A"] * c.u), yaw_of(c.u) + 180)
        self._brake(fol, self.T(b0 - 0.5), self.T(b1 + 1.3))

    def _walk(self, tr, path, b1, end_yaw, wrap):
        """Walk a polyline on the beat from beat b1 (first step: the free foot), finishing with the feet together at
        the end point facing end_yaw. Her own timing (alone, no connection). Returns the beat of the last step."""
        G = self.cfg["geometry"]
        path = [np.asarray(p, float) for p in path]
        seg = [np.linalg.norm(path[i + 1] - path[i]) for i in range(len(path) - 1)]
        total = sum(seg)
        stride = G["walk_round_stride"] if wrap else G["rotate_stride"]
        nsteps = max(2, int(math.ceil(total / stride + 1.2)))
        if nsteps % 2:
            nsteps += 1

        def at(s):
            d = s * total
            for i, L in enumerate(seg):
                if d <= L or i == len(seg) - 1:
                    return path[i] + (path[i + 1] - path[i]) * (d / max(L, 1e-9)), unit(path[i + 1] - path[i])
                d -= L
        foot = "R" if tr.weight_foot == "L" else "L"
        w = np.ones(nsteps)
        if nsteps >= 4:
            w[[0, -1]], w[[1, -2]] = 0.55, 0.85
        prof = np.concatenate([[0.0], np.cumsum(w)])
        prof /= prof[-1]
        b = b1
        for i in range(1, nsteps + 1):
            c, d = at(prof[i])
            yaw = yaw_of(d)
            if i == 1:
                cur = tr.cur_yaw
                # (turning toward the free foot's side, she steps out half turned; away from it, the free foot would cross
                # in front of the standing one, so she turns all the way over the standing foot first; round 15)
                tw_ = wrap180(yaw - cur)
                outside_ = (tw_ < -45.0 and foot == "L") or (tw_ > 45.0 and foot == "R")
                yaw = cur + (1.0 if outside_ else 0.5) * tw_
            if i == nsteps:
                yaw = end_yaw
            elif i == nsteps - 1:
                yaw = yaw_of(d) + 0.5 * wrap180(end_yaw - yaw_of(d))
            tp = self.T(b) + tr.style["offset"] + self._jit(tr)
            tr.step(StepEv(tp, self.T(b), foot, "walk", "walk", False, "walk", b1))
            tr.key(tp + KAPPA + 0.05, c, yaw)
            foot = "R" if foot == "L" else "L"
            b += 1
        tr.events.append((self.T(b1), f"rotation walk {total:.2f} m in {nsteps} steps"))
        return b - 1

    def _instructor(self, ins):
        """At the head of the line, facing -Y: weight changes on every other beat; the right hand goes up (bent
        elbow) for each "Rotate" call."""
        b = self.start_b
        f = "R"
        while b <= self.build_end:
            ins.step(StepEv(self.T(b), self.T(b), f, "mark", "sway", False, "sway", b))
            f = "R" if f == "L" else "L"
            b += 2
        ins.key(self.T(self.build_end + 2), ins.start_xy, -90.0)
        for _be, rb, call_t in self.rotations:
            # her arm goes up well before the word (the call itself is fixed in the audio, after the hands have
            # opened), so the class can see the rotation coming a count before it walks (human interventions 11)
            bu = min(self.grid.beat_at(call_t - 1.3), rb - 1.75)
            for x, v in ease_keys(bu - 2.2, bu, 0.0, 1.0):
                ins.raise_r.add(self.T(float(x)), [v])
            bd = self.grid.beat_at(call_t + 1.3)
            for x, v in ease_keys(bd, bd + 2.2, 1.0, 0.0)[1:]:
                ins.raise_r.add(self.T(float(x)), [v])
        ins.look.append((self.t0, "point", (0.0, 0.0)))

    # the physics ---------------------------------------------------------------
    def _simulate(self):
        """Every dancer's CoM in 2D at SIM_HZ over the whole timeline (see the module docstring)."""
        import time as _time
        t_start = _time.time()
        Ph = self.phys
        names = list(self.tracks)
        idx = {nm: i for i, nm in enumerate(names)}
        n = len(names)
        h = 1.0 / SIM_HZ
        t0 = self.t0 - 0.5
        t1 = self.T(self.build_end + 1) + 1.0
        ts = np.arange(t0, t1, h)
        S = len(ts)
        self.sim_t0, self.sim_h, self.sim_n = t0, h, S
        P = np.zeros((n, S, 2))
        Pd = np.zeros((n, S, 2))
        for i, nm in enumerate(names):
            P[i], Pd[i] = Curve(self.tracks[nm].ck).sample(ts, deriv=True)
        # per follow: partner, connection weights, spring parameters, brake, frame offsets
        partner = np.full((n, S), -1, int)
        wc = np.zeros((n, S))
        closed = np.zeros((n, S))
        raise_ = np.zeros((n, S))
        arch_ = np.zeros((n, S))
        sp = np.ones((n, S))
        mu = np.zeros((n, S))
        free = np.zeros((n, S))
        N = np.zeros((n, S))
        Amax = np.full((n, S), 9.0)
        for i, nm in enumerate(names):
            tr = self.tracks[nm]
            if tr.role != "follow":
                continue
            mu[i] = tr.brake.sample(ts)[:, 0]
            for ta, tb, ld in tr.partners:
                m = (ts >= ta) & (ts < tb)
                partner[i, m] = idx[ld]
                geo = distances(self.dims[self.tracks[ld].person], self.dims[tr.person], self.cfg)
                N[i, m] = geo["N"]
                Amax[i, m] = geo["Amax"]
            for L in self.links:
                if L.follow != nm:
                    continue
                w = L.w.sample(ts)[:, 0]
                m = partner[i] == idx[L.lead]
                w = np.where(m, w, 0.0)
                if L.kind == "closed":
                    closed[i] = np.maximum(closed[i], w)
                else:
                    wc[i] = np.maximum(wc[i], w)
                    if L.lside == "Left":
                        raise_[i] = np.maximum(raise_[i], np.where(m, L.r.sample(ts)[:, 0], 0.0))
                        if hasattr(L, "ar"):
                            arch_[i] = np.maximum(arch_[i], np.where(m, np.clip(L.ar.sample(ts)[:, 0], 0, 1), 0.0))
            wc[i] = np.maximum(wc[i], closed[i])
            for ta, tb in tr.free:
                m = (ts >= ta) & (ts < tb)
                free[i, m] = 1.0
                mu[i, m] = np.maximum(mu[i, m], Ph["spin_mu"])
            free[i] = np.clip(gauss_smooth(free[i], 0.08 * SIM_HZ), 0.0, 1.0)     # released and caught smoothly
            # self-propelled only when not held (walking alone, waiting); released in a free spin she coasts
            sp[i] = (1.0 - wc[i]) * (1.0 - free[i])
        fol_idx = np.array([i for i, nm in enumerate(names) if self.tracks[nm].role == "follow"])
        # the spring, per follow: stiffness by phase (open, closed position, under a raised hand; none when
        # released), and its rest: the place his frame offers her, i.e. his plan for her relative to his plan for
        # himself, carried by his actual body (which runs a little ahead of his plan)
        Kb = Ph["K"] * (1 - closed) + Ph["K_closed"] * closed
        Kb = Kb * (1 - 0.25 * raise_) * (1 - free)
        Cb = 2.0 * Ph["zeta"] * np.sqrt(np.maximum(Kb, 1e-9))
        dmin = Ph["d_min"] * (1 - closed) + Ph["d_min_closed"] * closed
        # (it used to shrink a third under a raised hand, which let the tuck's compression and the underarm pass bring
        # the partners' faces within a few centimetres; round 6, decisions 16); in the underarm pass's arch she passes
        # his side, not his front (he has turned his left side to her path), so the bodies may pass nearer there
        dmin = dmin * (1 - Ph["d_min_arch_cut"] * arch_)
        tau = np.array([self.tracks[nm].style["tau"] for nm in names])
        sh = np.round(tau * SIM_HZ).astype(int)

        def ahead(arr, k):
            return np.concatenate([arr[k:], np.repeat(arr[-1:], k, 0)]) if k > 0 else arr
        Rel = np.zeros((n, S, 2))
        Reld = np.zeros((n, S, 2))
        aim = np.zeros((n, S, 2))
        aim[:, :, 0] = 1.0
        for i in fol_idx:
            ld = partner[i]
            ok = ld >= 0
            if not ok.any():
                continue
            ldc = np.where(ok, ld, 0)
            rel = P[i] - P[ldc, np.arange(S)]
            reld = Pd[i] - Pd[ldc, np.arange(S)]
            # she answers what the connection tells her a moment later (her response delay; his body, which carries
            # it, runs a little ahead of his plan)
            kk = np.round((Ph["offer_ahead_s"] - self.tracks[names[i]].style["response"]) * SIM_HZ).astype(int)
            idxa = np.clip(np.arange(S) + kk, 0, S - 1)
            Rel[i] = np.where(ok[:, None], rel[idxa], 0.0)
            Reld[i] = np.where(ok[:, None], reld[idxa], 0.0)
            a_hat = rel / np.maximum(np.linalg.norm(rel, axis=1, keepdims=True), 1e-6)
            aim[i] = np.where(ok[:, None], a_hat, aim[i])
        # leads (and anyone walking alone): a tracker on their own plan, aimed tau ahead
        Pa = np.empty_like(P)
        Pad = np.empty_like(P)
        for i in range(n):
            src = gauss_smooth(P[i], Ph["lead_smooth_s"] * SIM_HZ)
            srcd = np.gradient(src, h, axis=0)
            Pa[i], Pad[i] = ahead(src, sh[i]), ahead(srcd, sh[i])
        om = np.array([self.tracks[nm].style["omega"] for nm in names])
        om2 = (om ** 2)[:, None]
        zw = (2 * Ph["track_zeta"] * om)[:, None]
        Kp, Ki = Ph["pid"]
        beta = Ph["reaction"]
        X = P[:, 0].copy()
        V = np.zeros((n, 2))
        I = np.zeros((n, 2))
        Xs = np.empty((n, S, 2), np.float32)
        Vs = np.empty((n, S, 2), np.float32)
        Fs = np.zeros((n, S, 2), np.float32)
        Ds = np.zeros((n, S), np.float32)
        Hs = np.zeros((n, S), np.int8)
        isf = np.zeros(n, bool)
        isf[fol_idx] = True
        ar = np.arange(n)
        # her response delay applies to his own moves too: what his frame offers her follows his body, less what he
        # set out to do in the last moment (his tracker's target over her response delay; the arm takes up the
        # difference), so his body visibly moves first (human interventions 10). Open loop, so the coupling between
        # the two bodies stays as stable as before.
        kd = np.array([int(round(self.tracks[nm].style.get("response", 0.0) * SIM_HZ)) if self.tracks[nm].role ==
                       "follow" else 0 for nm in names])
        PaD = np.zeros((n, S, 2))
        PadD = np.zeros((n, S, 2))
        for i in fol_idx:
            if kd[i] <= 0:
                continue
            ld = partner[i]
            ldc = np.where(ld >= 0, ld, 0)
            j = np.maximum(np.arange(S) - kd[i], 0)
            PaD[i] = (Pa[ldc, np.arange(S)] - Pa[ldc, j]) * (ld >= 0)[:, None]
            PadD[i] = (Pad[ldc, np.arange(S)] - Pad[ldc, j]) * (ld >= 0)[:, None]
        bv = Ph["brake_v"]
        bvisc = Ph["brake_visc"]
        kh = Ph["hard_k"]
        ch = Ph["hard_c"]
        sw_ = Ph["limit_soft_m"]
        leak = 1.0 - h / Ph["pid_leak_s"]
        mu_ref = max(Ph["brake_mu"], 1e-6)
        E = np.zeros((n, 2))
        catch_decay = math.exp(-h / Ph["catch_s"])
        for s in range(S):
            p = partner[:, s]
            conn = isf & (p >= 0)
            pc = np.where(p >= 0, p, ar)
            w = wc[:, s] * conn
            # leads and walkers: the tracker
            a = (om2 * (Pa[:, s] - X) + zw * (Pad[:, s] - V)) * sp[:, s][:, None]
            # the follow's error against his plan for her; he corrects through his frame (PI), but not in her
            # anchor, where her braking holds the stretch
            e = P[:, s] - X
            wpid = (w * (1.0 - np.clip(mu[:, s] / mu_ref, 0, 1)))[:, None]
            I = I * leak + h * e * wpid
            Q = X[pc] - PaD[:, s] + Rel[:, s] + Kp * e * wpid + Ki * I
            # a hand retaken (after a free spin, a rotation) catches her where she is: the offset between her and
            # what the frame offers fades over catch_s instead of snapping
            weff = w * Kb[:, s] / max(Ph["K"], 1e-6)
            E = np.where((weff < 0.05)[:, None], X - Q, E * catch_decay)
            Q = Q + E
            Qd = V[pc] - PadD[:, s] + Reld[:, s]
            Fsp = (Kb[:, s][:, None] * (Q - X) + Cb[:, s][:, None] * (Qd - V)) * w[:, None]
            # hard limits: the arms' reach, the bodies
            dv = X - X[pc]
            d = np.linalg.norm(dv, axis=1)
            dh = dv / np.maximum(d, 1e-6)[:, None]
            rv = np.sum((V - V[pc]) * dh, 1)
            # soft limits: a softplus ramp (C-infinity, no step in force) that takes over within a few cm of the limit
            xo = (d - Amax[:, s]) / sw_
            xu = (dmin[:, s] - d) / sw_
            over = sw_ * np.logaddexp(0.0, xo) * w
            under = sw_ * np.logaddexp(0.0, xu) * conn
            go = 0.5 * (1 + np.tanh(xo)) * w
            gu = 0.5 * (1 + np.tanh(xu)) * conn
            Fh = (-(kh * over + ch * rv * go) + (kh * under - ch * rv * gu))[:, None] * dh
            # her braking (Coulomb with a soft knee, a little viscous drag) in the anchor and in a free spin
            spd = np.linalg.norm(V, axis=1)
            Fb = -(mu[:, s] * np.tanh(spd / bv) / np.maximum(spd, 1e-6) + bvisc * (mu[:, s] > 0))[:, None] * V
            af = (Fsp + Fh + Fb) * (isf & (sp[:, s] < 1))[:, None] * (1 - sp[:, s])[:, None]
            a = a + af
            # the reaction on the lead (his frame gives a little)
            if conn.any():
                np.add.at(a, pc[conn], -(beta * Fsp[conn] + 0.5 * Fh[conn]))
            V = V + h * a
            X = X + h * V
            Xs[:, s] = X
            Vs[:, s] = V
            Fs[:, s] = Fsp + Fh
            Ds[:, s] = np.where(conn, d, 0.0)
            Hs[:, s] = ((xo > 0) & (w > 0.3)) * 1 + ((xu > 0) & conn) * 2
        Ptgt = Pa
        # dynamics per dancer (120 Hz, a 25 ms smoothing so the integrator's grain doesn't count): CoM acceleration
        # and jerk, and the spring's force on each follow
        st = max(1, SIM_HZ // 120)
        dt = h * st
        Xd = Xs[:, ::st].astype(np.float64)
        dyn = {}
        for i, nm in enumerate(names):
            x = gauss_smooth(Xd[i], 0.025 / dt)
            acc = np.gradient(np.gradient(x, dt, axis=0), dt, axis=0)
            acc = gauss_smooth(acc, 0.025 / dt)
            jerk = np.gradient(acc, dt, axis=0)
            dyn[nm] = {"acc": np.linalg.norm(acc, axis=1).astype(np.float32),
                       "jerk": np.linalg.norm(jerk, axis=1).astype(np.float32),
                       "force": np.linalg.norm(Fs[i, ::st], axis=1).astype(np.float32)}
        self.dyn = dyn
        self.dyn_t0, self.dyn_dt = t0, dt
        self.sim = {"names": names, "X": Xs, "V": Vs, "F": Fs, "D": Ds, "N": N.astype(np.float32), "hard": Hs,
                    "wc": wc.astype(np.float32), "aim": aim.astype(np.float32), "partner": partner,
                    "P": P.astype(np.float32), "Ptgt": Ptgt.astype(np.float32), "mu": mu.astype(np.float32),
                    "closed": closed.astype(np.float32), "raise": raise_.astype(np.float32)}
        for i, nm in enumerate(names):
            tr = self.tracks[nm]
            tr.X = Samples(t0, h, Xs[i].astype(np.float64))
            tr.Vs = Samples(t0, h, Vs[i].astype(np.float64))
            tr.F = Samples(t0, h, Fs[i].astype(np.float64))
            tr.Pplan = Samples(t0, h, P[i])
            tr.idx = i
        self.sim_s = _time.time() - t_start
        if self.verbose:
            print(f"sim: {n} dancers, {S} substeps at {SIM_HZ} Hz, {self.sim_s:.1f} s")

    # derived: timing, feet, facing, lean, sway ----------------------------------
    def _lag(self, tr, t):
        """How far her CoM runs behind his plan for her around time t (s): the shift that best lines up her
        simulated path with the plan over a beat around t, weighted by the plan's speed."""
        W = 0.6
        tt = np.linspace(t - W, t + W, 36)
        X = tr.X.many(tt)
        lags = np.arange(-0.06, 0.32, 0.01)
        best, be = None, 1e18
        sp_ = np.linalg.norm(tr.Pplan.many(tt + 0.01) - tr.Pplan.many(tt - 0.01), axis=1) / 0.02
        if sp_.max() < 0.06:
            return None
        for lg in lags:
            P = tr.Pplan.many(tt - lg)
            vv = np.linalg.norm(tr.Pplan.many(tt - lg + 0.01) - tr.Pplan.many(tt - lg - 0.01), axis=1) / 0.02
            err = np.sum(np.sum((X - P) ** 2, 1) * (vv + 0.05))
            if err < be:
                be, best = err, lg
        return float(best)

    def _derive(self):
        ws = self.cfg["timing"]
        self._whip_keys, self._whip_triple, self._body_memo = set(), set(), {}
        self.whip_wide = []
        for nm, tr in self.tracks.items():
            # facing (plan time; a follow's connected keys move by her lag)
            self._yaw_and_steps(tr)
        for nm, tr in self.tracks.items():
            self._lean(tr)
        for nm, tr in self.tracks.items():
            self._feet(tr)
            self._sway(tr)
        for fo in self.tracks.values():
            if fo.role == "follow":
                for b0, name, _n in fo.patterns:
                    if name == "WHIP":
                        for k in fo.feet["R"]:
                            if k.label == "6" and self.T(b0 + 4.6) < k.t < self.T(b0 + 5.4):
                                k.toe_along = True
                        # (the closed turn's steps go flat: a heel coming up as the foot lifts threw that ankle and knee
                        # 10 cm forward, into the partner's leg, for a frame or two on 3a to 4; round 14)
                        ld_ = next((self.tracks[nm] for ta, tb, nm in fo.partners if ta <= self.T(b0 + 2) < tb), None)
                        for tr_ in (fo, ld_):
                            if tr_ is not None:
                                for F_ in ("L", "R"):
                                    for k in tr_.feet[F_]:
                                        if self.T(b0 + 1.6) <= k.t <= self.T(b0 + 4.1):
                                            k.toe = False
        self._settle_feet()
        for (nm_, F_, t_), p_ in getattr(self, "_tuck_pin", {}).items():
            # (stage 3v round 5: the push model's pivot ball back under her held centre after the feet passes)
            for k in self.tracks[nm_].feet[F_]:
                if abs(k.t - t_) < 1e-3:
                    q_ = np.array(k.pos, float); q_[:2] = p_; k.pos = q_

    def _feet_cache_path(self):
        """Where this plan's settled footwork is kept: by everything it depends on (this file, the config, the seed it
        reads, the timing, the bodies' sizes, the horizon, numpy). Only the seed entry the plan reads (rng(): "main")
        is in the key, not the whole of config/seeds.json, so seed names added for other steps (M4 on) don't force a
        rebuild (M4, from the lead's review of its phase 1)."""
        h = hashlib.sha256()
        h.update(Path(__file__).read_bytes())
        h.update(json.dumps({"main": load_json("config/seeds.json")["main"]}).encode())
        h.update((ROOT / "timing/timing_map.json").read_bytes())
        sizes = {str(p): {k: float(v) for k, v in d.items() if isinstance(v, (int, float))} for p, d in self.dims.items()}
        h.update(json.dumps([self.cfg, self.world, sizes, self.end_b, np.__version__], sort_keys=True).encode())
        return ROOT / "cache" / "dance_plan" / f"{h.hexdigest()[:24]}.pkl"

    def _settle_feet(self):
        """The whips' steps, the feet apart, the dancer's own legs and the last feet pass: the slow part of the plan (about
        30 min on one core), and the same for every span, so it is computed once (`scripts/m3_dance_plan.py`, the whips in
        parallel) and restored from cache/dance_plan/. With no cached result it runs here. DANCE_PLAN_CACHE=0 skips it."""
        use = os.environ.get("DANCE_PLAN_CACHE", "1") != "0"
        path = self._feet_cache_path() if use else None
        if use and path.exists():
            saved = pickle.loads(path.read_bytes())
            for (nm, F), rows in saved["keys"].items():
                ks = self.tracks[nm].feet[F]
                if len(ks) != len(rows):
                    raise RuntimeError(f"cached plan does not fit {nm} {F}: {len(rows)} keys, {len(ks)} here")
                for k, st in zip(ks, rows):
                    fk_restore(k, st)
            self._whip_keys = {id(self.tracks[nm].feet[F][i]) for nm, F, i in saved["settled"]}
            self.whip_wide = saved["whip_wide"]
            for nm, lst in saved.get("sway_delta", {}).items():
                tr_ = self.tracks[nm]
                tr_.sway.v = tr_.sway.v.copy()
                for di_, dv_ in lst:
                    tr_.sway.v[np.asarray(di_, int)] += np.asarray(dv_, float)
            self._body_memo = {}
            self.log.append(f"footwork restored from {path.name}")
            return
        tick = [("start", time.time())]
        for name_, step_ in (("whips", self._whip_feet), ("feet apart", self._feet_apart), ("own legs", self._own_legs),
                             ("last feet pass", self._feet_final), ("whip lifts", self._whip_lifts)):
            step_()
            tick.append((name_, time.time()))
        print("[plan] " + ", ".join(f"{tick[i][0]} {tick[i][1] - tick[i - 1][1]:.0f} s" for i in range(1, len(tick))), flush=True)
        if use:
            where = {id(k): (nm, F, i) for nm, tr in self.tracks.items() for F in "LR" for i, k in enumerate(tr.feet[F])}
            saved = {"keys": {(nm, F): [fk_state(k) for k in tr.feet[F]] for nm, tr in self.tracks.items() for F in "LR"},
                     "settled": [where[i] for i in self._whip_keys if i in where], "whip_wide": self.whip_wide,
                     "sway_delta": {nm: [(np.asarray(a).tolist(), np.asarray(b).tolist()) for a, b in lst]
                                    for nm, lst in getattr(self, "_sway_delta", {}).items()}}
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(f".{os.getpid()}.tmp")
            tmp.write_bytes(pickle.dumps(saved, protocol=4))
            os.replace(tmp, path)

    def _whip_lifts(self):
        """A long step in a whip lifts early enough again once every pass has placed it (round 20: the J's turn centre moving
        over 3 to 5 took her right foot of 4 0.43 to 0.49 m from her right of 3, swung in 0.12 to 0.14 s, at 5.1 to 5.4 m/s
        by the review's measure): as `_feet` times it, at STEP_SWING_PEAK, but not before the other foot has landed."""
        if not WHIP_RELIFT:
            return
        for tr in self.tracks.values():
            if tr.role not in ("lead", "follow"):
                continue
            for F in ("L", "R"):
                ks = tr.feet[F]
                other = tr.feet["R" if F == "L" else "L"]
                for i_ in range(1, len(ks)):
                    k, prev = ks[i_], ks[i_ - 1]
                    if not getattr(k, "in_whip", False) or k.t_off is None or k.kind in ("tap", "kick", "start"):
                        continue
                    p0_ = tr.foot_at(F, k.t_off + 1e-4)[0]
                    d_ = float(np.linalg.norm(k.pos - p0_))
                    if d_ < STEP_LONG_M:
                        continue
                    want_ = k.t - max(STEP_SWING_MIN_S, STEP_SWING_FACTOR * d_ / STEP_SWING_PEAK)
                    if want_ >= k.t_off:
                        continue
                    down_ = max([o.t for o in other if o.t < k.t] or [prev.t])
                    k.t_off = min(k.t_off, max(want_, prev.t + 0.01, down_))

    def _feet_final(self):
        """The last few frames of partners' feet too near, after every other pass has moved its steps (round 14): the swing
        curved round the other foot, where over the whole swing that brings no feet or legs nearer. (The steps themselves
        stay: moved here, a stand far from the contact went into the partner's thigh by 11 cm.)"""
        for fo in self.tracks.values():
            if fo.role != "follow":
                continue
            for ta, tb, nm in fo.partners:
                ld = self.tracks.get(nm)
                if ld is None:
                    continue
                pairs = {}
                ks_ = [k.t for tr_ in (fo, ld) for F_ in "LR" for k in tr_.feet[F_]]
                for t in np.arange(max(ta, min(ks_)), min(tb, max(ks_)), 1.0 / 30.0):
                    if float(np.linalg.norm(self._body_at(fo, t)[0] - self._body_at(ld, t)[0])) > 0.9:
                        continue
                    for a in "LR":
                        sa = ld.foot_seg(a, t)
                        for b in "LR":
                            d_, x_, y_ = seg2d(*sa, *fo.foot_seg(b, t))
                            if d_ < FEET_FINAL_M:
                                ka, kb = ld.foot_at(a, t)[5], fo.foot_at(b, t)[5]
                                r_ = pairs.setdefault((id(ka), id(kb)), [ka, kb, a, b, t, t, x_ - y_, d_])
                                r_[4], r_[5] = min(r_[4], t), max(r_[5], t)
                                if d_ < r_[7]:
                                    r_[6], r_[7] = x_ - y_, d_
                for ka, kb, a, b, t0, t1, _v, _d in pairs.values():
                    sw_a, sw_b = ka.t_off is not None and ka.t_off < ka.t, kb.t_off is not None and kb.t_off < kb.t
                    if not (sw_a or sw_b):
                        continue
                    ts = np.arange(t0 - 0.07, t1 + 0.07, 1.0 / 60.0)
                    # (over the whole of each swing: a curve moves the foot all the way along it)
                    tg_ = np.arange(min([k_.t_off for k_, s_ in ((ka, sw_a), (kb, sw_b)) if s_]),
                                    max([k_.t for k_, s_ in ((ka, sw_a), (kb, sw_b)) if s_]) + 1e-6, 1.0 / 30.0)
                    gap = lambda: min(seg2d(*ld.foot_seg(a, q_), *fo.foot_seg(b, q_))[0] for q_ in ts)
                    all_ = lambda: min(seg2d(*ld.foot_seg(x_, q_), *fo.foot_seg(y_, q_))[0] for q_ in tg_ for x_ in "LR" for y_ in "LR")
                    legs_ = lambda: max(self._legs_into(fo, ld, q_) for q_ in tg_)
                    own_ = lambda: sum(self._own_short(self._own_gaps(tr_, q_)) for tr_ in (fo, ld) for q_ in tg_)
                    b0_ = (all_(), legs_(), own_())
                    best = (gap(), ka.bow, kb.bow)
                    for ba in ([ka.bow + j_ * 0.03 for j_ in range(-3, 4)] if sw_a else [ka.bow]):
                        for bb in ([kb.bow + j_ * 0.03 for j_ in range(-3, 4)] if sw_b else [kb.bow]):
                            ka.bow, kb.bow = float(np.clip(ba, -FOOT_BOW_MAX, FOOT_BOW_MAX)), float(np.clip(bb, -FOOT_BOW_MAX, FOOT_BOW_MAX))
                            g_ = gap()
                            if g_ > best[0] + 0.001 and all_() >= min(b0_[0], FEET_FINAL_M) and \
                                    legs_() <= max(b0_[1], -0.004) + 0.001 and own_() <= b0_[2] + 0.002:
                                best = (g_, ka.bow, kb.bow)
                    ka.bow, kb.bow = best[1], best[2]
                    if ka.kind == "anchor" and kb.kind == "anchor" and gap() < FEET_FINAL_M:
                        # (two anchor steps swung in at once still passing each other: the two landings moved apart along the
                        # line between the feet where they pass, a centimetre at a time up to FEET_ANCHOR_SEP_M each, if
                        # nothing else comes nearer; round 19, decisions 29: chorus 1's whip at 72, his right foot and her
                        # left into the anchor on 7, 2.5 cm in)
                        pa0, pb0 = ka.pos.copy(), kb.pos.copy()
                        u_ = np.asarray(ld.foot_seg(a, t0)[0] - fo.foot_seg(b, t0)[0], float)
                        u_ = u_ / max(float(np.linalg.norm(u_)), 1e-6)
                        for m_ in np.arange(0.01, FEET_ANCHOR_SEP_M + 1e-6, 0.01):
                            ka.pos, kb.pos = pa0 + u_ * m_, pb0 - u_ * m_
                            if gap() >= FEET_ANCHOR_GAP_M and all_() >= min(b0_[0], FEET_ANCHOR_GAP_M) and \
                                    legs_() <= max(b0_[1], -0.004) + 0.001 and own_() <= b0_[2] + 0.002:
                                break
                        else:
                            ka.pos, kb.pos = pa0, pb0

    def _own_gaps(self, tr, t, fixed=None, F_moving=None):
        """How far a dancer's own legs are from each other at t (m): shins, a shin and the other thigh's lower two
        thirds, the two thighs' lower two thirds, and the feet on the floor. `fixed`: {t: the leg and foot that isn't
        being moved}, so a search over one foot's step doesn't recompute the other."""
        if fixed is not None and t in fixed:
            o_ = fixed[t]
        else:
            G = "L" if F_moving == "R" else "R"
            o_ = (self._leg_line(tr, G, t), tr.foot_seg(G, t))
            if fixed is not None:
                fixed[t] = o_
        F = F_moving if F_moving is not None else "L"
        h1, k1, a1 = self._leg_line(tr, F, t)
        (h2, k2, a2), s2 = o_
        u1, u2 = h1 + (k1 - h1) / 3.0, h2 + (k2 - h2) / 3.0
        return seg3d(k1, a1, k2, a2), min(seg3d(k1, a1, u2, k2), seg3d(k2, a2, u1, k1)), seg3d(u1, k1, u2, k2), \
            seg2d(*tr.foot_seg(F, t), *s2)[0]

    @staticmethod
    def _own_short(g):
        """How much of the room a dancer's legs need is missing (m, weighted; 0 when clear)."""
        return max(0.0, OWN_SHIN_M - g[0]) + max(0.0, OWN_CROSS_M - g[1]) + 0.7 * max(0.0, OWN_THIGH_M - g[2]) + \
            2.0 * max(0.0, OWN_FOOT_M - g[3])

    def _own_legs(self):
        """No leg through the dancer's own other leg (round 14). Every earlier check compared partners; here, each step
        that stands or swings while the two legs are too near moves a few centimetres and curves its swing round the
        standing leg, by what that costs over the frames it stands and swings: the legs' room, the reach (a step may
        not take the hips lower), a partner's legs and feet, and in the whip the right feet between."""
        spans = [(fo, self.tracks[nm], ta, tb) for fo in self.tracks.values() if fo.role == "follow"
                 for ta, tb, nm in fo.partners]
        whips = []
        for fo in self.tracks.values():
            if fo.role != "follow":
                continue
            for b0, name, _n in fo.patterns:
                if name == "WHIP":
                    ld = next((self.tracks[nm] for ta, tb, nm in fo.partners if ta <= self.T(b0 + 2) < tb), None)
                    if ld is not None:
                        whips.append((fo, ld, self.T(b0 + 2), self.T(b0 + 4)))
        for tr in self.tracks.values():
            self._own_feet(tr, spans)
        for _ in range(OWN_ROUNDS):
            for tr in self.tracks.values():
                self._own_relax(tr, spans, whips)
        if OWN_LATE_FROM is not None:
            for _ in range(OWN_LATE_ROUNDS):
                for tr in self.tracks.values():
                    self._own_relax(tr, spans, whips, t_from=self.T(OWN_LATE_FROM), patterns=OWN_LATE_PATTERNS)
        if OWN_LATE2 is not None and self.end_b >= OWN_LATE2[0]:
            for _ in range(OWN_LATE2[1]):
                for tr in self.tracks.values():
                    self._own_relax(tr, spans, whips, t_from=self.T(OWN_LATE2[0]), patterns=OWN_LATE2[2])

    def _own_feet(self, tr, spans):
        """Feet that close stop beside each other, and a swing goes round the standing foot: each step, over its swing in
        and its stand, against the dancer's other foot, on the floor (round 14: a turning step lands almost on the
        dancer's centre line, so the next step had no room to pass it). The swing's curve first; what is still
        too near moves the step away, at most OWN_FEET_MOVE_M."""
        pos0 = {id(k): k.pos.copy() for F in ("L", "R") for k in tr.feet[F]}
        def partner_at(t):
            for fo, ld, ta, tb in spans:
                if (tr is fo or tr is ld) and ta <= t < tb:
                    return ld if tr is fo else fo
            return None
        def pf(o_, t):
            return min(seg2d(*tr.foot_seg(a_, t), *o_.foot_seg(b_, t))[0] for a_ in "LR" for b_ in "LR")
        base = {}
        def allowed(k, q, ts_):
            # (a step moved so the dancer's feet are apart may not ask more of the leg's reach, or come onto the partner's)
            p_ = k.pos.copy()
            for t in ts_:
                key_ = (id(k), round(float(t), 4))
                if key_ not in base:
                    o_ = partner_at(t)
                    base[key_] = (self._lead_reach_drop(tr, t), o_, None if o_ is None else pf(o_, t))
            k.pos = q
            ok = True
            for t in ts_:
                dr_, o_, f0_ = base[(id(k), round(float(t), 4))]
                if self._lead_reach_drop(tr, t) > dr_ + 0.004 or (o_ is not None and pf(o_, t) < min(f0_, 0.085)):
                    ok = False
                    break
            k.pos = p_
            return ok
        for _ in range(OWN_FEET_PASSES):
            moved = 0
            for F, G in (("L", "R"), ("R", "L")):
                ks = tr.feet[F]
                for i, k in enumerate(ks):
                    if i == 0 or k.kind in ("tap", "kick", "start", "anchor") or id(k) in self._whip_keys:
                        continue
                    nx = ks[i + 1] if i + 1 < len(ks) else None
                    t1 = nx.t_off if nx is not None and nx.t_off is not None else k.t + 0.4
                    t0 = k.t_off if k.t_off is not None and k.t_off < k.t else k.t
                    if t0 < k.t - 1e-3:
                        o_ = partner_at(k.t)
                        pf0_ = None if o_ is None else min(pf(o_, q_) for q_ in np.linspace(t0, k.t, 7))
                        def clear(bw):
                            k.bow = bw
                            v_ = min(seg2d(*tr.foot_seg(F, q_), *tr.foot_seg(G, q_))[0]
                                     for q_ in np.linspace(t0, k.t, 7)) - 0.05 * abs(bw)
                            if o_ is not None and min(pf(o_, q_) for q_ in np.linspace(t0, k.t, 7)) < min(pf0_, 0.085):
                                v_ -= 1.0    # (not round the dancer's own foot and onto the partner's)
                            return v_
                        bw0 = k.bow
                        if clear(bw0) < OWN_FEET_GAP_M - 0.05 * abs(bw0):
                            k.bow = max((j_ * 0.04 for j_ in range(-6, 7)), key=lambda b_: (min(clear(b_), OWN_FEET_GAP_M), -abs(b_)))
                            moved += k.bow != bw0
                        else:
                            k.bow = bw0
                    worst = None
                    for q_ in np.linspace(k.t, max(t1, k.t + 1e-3), 6):
                        a0, a1 = tr.foot_seg(F, q_)
                        d_, x_, y_ = seg2d(a0, a1, *tr.foot_seg(G, q_))
                        if d_ < OWN_FEET_GAP_M and (worst is None or d_ < worst[0]):
                            v_ = x_ - y_
                            if float(np.linalg.norm(v_)) < 1e-4:
                                v_ = left_of(float(tr.yaw(q_)[0])) * (1.0 if F == "L" else -1.0)
                            worst = (d_, v_ / max(float(np.linalg.norm(v_)), 1e-9))
                    if worst is None:
                        continue
                    np_ = k.pos + worst[1] * ((OWN_FEET_GAP_M - worst[0]) * 0.6 + 0.002)
                    dv_ = np_ - pos0[id(k)]
                    if float(np.linalg.norm(dv_)) > OWN_FEET_MOVE_M:
                        np_ = pos0[id(k)] + dv_ * (OWN_FEET_MOVE_M / float(np.linalg.norm(dv_)))
                    if float(np.linalg.norm(np_ - k.pos)) > 1e-4 and allowed(k, np_, np.linspace(k.t, max(t1, k.t + 1e-3), 5)):
                        k.pos = np_
                        moved += 1
            if not moved:
                break

    def _own_relax(self, tr, spans, whips, t_from=None, patterns=None):
        kk = [k for F in ("L", "R") for k in tr.feet[F]]
        grid = np.arange(min(k.t for k in kk), max(k.t for k in kk), 1.0 / 30.0)
        if t_from is not None:
            # (a later round, for the steps landing from t_from on only: the frames from a beat before, so a step's swing
            # in counts; round 26)
            grid = grid[grid >= t_from - 0.8]
        gaps = [self._own_gaps(tr, t) for t in grid]
        # (only where the limbs themselves are too near: the feet have had their own pass)
        short = np.array([g[0] < OWN_SHIN_M - 0.012 or g[1] < OWN_CROSS_M - 0.012 or g[2] < OWN_THIGH_M - 0.02 for g in gaps])
        if not short.any():
            return
        keys = {}
        for i_s, t in zip(np.nonzero(short)[0], grid[short]):
            for F in ("L", "R"):
                k = tr.foot_at(F, t)[5]
                # (a whip's way-out step only where the legs are really near: moved for the usual room, her anchors went
                # 2.4 cm deeper and rotation 1's 1.7)
                if id(k) in self._whip_keys and min(gaps[i_s][0], gaps[i_s][1], gaps[i_s][2]) >= WHIP_OUT_OWN_NEAR_M:
                    continue
                # (the whip's steps have had this in their own search, with the partner's feet and the right feet between)
                if t_from is not None and k.t < t_from:
                    continue
                if patterns is not None and not any(n_ in patterns and self.T(b_) <= k.t < self.T(b_ + l_)
                                                    for b_, n_, l_ in tr.patterns):
                    continue
                if k.kind not in ("tap", "kick", "start") and (id(k) not in self._whip_keys or self._whip_way_out(tr, k)):
                    keys[id(k)] = (F, k)
        if not keys:
            return
        def couple(t):
            for fo, ld, ta, tb in spans:
                if (tr is fo or tr is ld) and ta <= t < tb:
                    if float(np.linalg.norm(self._body_at(fo, t)[0] - self._body_at(ld, t)[0])) < 0.6:
                        return fo, ld
            return None
        def pfeet(c_, t):
            return min(seg2d(*c_[1].foot_seg(a, t), *c_[0].foot_seg(b, t))[0] for a in "LR" for b in "LR")
        # (as the steps stand before this pass: taken as it went, what one step had already spent didn't count against the next)
        base = {}
        for i_ in range(len(grid)):
            t_, c__ = grid[i_], couple(grid[i_])
            base[i_] = (self._lead_reach_drop(tr, t_), None if c__ is None else self._legs_into(c__[0], c__[1], t_),
                        None if c__ is None else pfeet(c__, t_), c__)
        def at_base(i):
            return base[i]
        def between(t):
            for fo, ld, a_, b_ in whips:
                if (tr is fo or tr is ld) and a_ <= t <= b_:
                    ph, lh = self._body_at(ld, t)
                    hr, hl = float((ld.foot_seg("R", t)[0] - ph) @ lh), float((ld.foot_seg("L", t)[0] - ph) @ lh)
                    sr, sl = float((fo.foot_seg("R", t)[0] - ph) @ lh), float((fo.foot_seg("L", t)[0] - ph) @ lh)
                    return 0.004 * (not (min(sr, sl) < hr < max(sr, sl))) + 0.004 * (not (min(hr, hl) < sr < max(hr, hl)))
            return 0.0
        for F, k in sorted(keys.values(), key=lambda x: x[1].t):
            ks = tr.feet[F]
            ix = next(j for j, q in enumerate(ks) if q is k)
            nx = ks[ix + 1] if ix + 1 < len(ks) else None
            t0 = k.t_off if k.t_off is not None and k.t_off < k.t else k.t
            t1 = nx.t if nx is not None else k.t + 0.4
            idx = np.nonzero((grid >= t0) & (grid <= t1))[0]
            if not len(idx):
                continue
            # (every frame of the two swings, every third while it stands)
            off_ = nx.t_off if nx is not None and nx.t_off is not None else 9e9
            idx = idx[((grid[idx] <= k.t) | (grid[idx] >= off_) | (np.arange(len(idx)) % 3 == 0)) & (short[idx] | (np.arange(len(idx)) % 2 == 0))]
            fixed, p00 = {}, k.pos.copy()
            def cost(i):
                t = grid[i]
                dr0, in0, pf0, c_ = at_base(i)
                v = self._own_short(self._own_gaps(tr, t, fixed, F)) + between(t)
                if self._lead_reach_drop(tr, t) > dr0 + 0.003:
                    v += 10.0
                if c_ is not None:
                    # (never at the partner's expense)
                    if self._legs_into(c_[0], c_[1], t) > max(in0, -0.015) + 0.002:
                        v += 10.0
                    if pfeet(c_, t) < min(pf0, 0.085) - 0.002:
                        v += 10.0
                return v
            total = lambda: sum(cost(i) for i in idx) + 2e-4 * (100.0 * float(np.linalg.norm(k.pos - p00))) ** 2
            for st in OWN_STEPS:
                p0, best, bp = k.pos.copy(), total(), k.pos.copy()
                for a_ in range(8):
                    q_ = p0 + st * np.array([math.cos(a_ * math.pi / 4.0), math.sin(a_ * math.pi / 4.0)])
                    if float(np.linalg.norm(q_ - p00)) > (WHIP_OUT_OWN_MOVE_M if id(k) in self._whip_keys else OWN_MOVE_M):
                        continue
                    k.pos = q_
                    c_ = total()
                    if c_ < best - 1e-5:
                        best, bp = c_, q_.copy()
                k.pos = bp
                if ix > 0 and k.t_off is not None and k.t_off < k.t:
                    bb = k.bow
                    for bw in [j_ * 0.08 for j_ in range(-3, 4)]:
                        k.bow = bw
                        c_ = total()
                        if c_ < best - 1e-5:
                            best, bb = c_, bw
                    k.bow = bb

    def _whip_way_out(self, tr, k):
        """Her step from WHIP_OUT_OWN_FROM of a whip to the end of its footwork (her pivot of 5 and her way out), and his
        steps of the J's hook, landing from WHIP_IN_OWN[0] to WHIP_IN_OWN[1]: the pass for a dancer's own legs may still
        move them."""
        if tr.role == "lead":
            if not WHIP_IN_OWN:
                return False
            for fo in self.tracks.values():
                if fo.role != "follow":
                    continue
                for b0, name, _n in fo.patterns:
                    if name == "WHIP" and self.T(b0 + WHIP_IN_OWN[0] - 1.0) <= k.t <= self.T(b0 + WHIP_IN_OWN[1] - 1.0) and \
                            any(nm == tr.name and ta <= self.T(b0 + 1) < tb for ta, tb, nm in fo.partners):
                        return True
            return False
        if tr.role != "follow":
            return False
        for b0, name, _n in tr.patterns:
            if name == "WHIP" and self.T(b0 + WHIP_OUT_OWN_FROM - 1.0) <= k.t <= self.T(b0 + 7.0):
                return True
        return False

    def _whip_feet(self):
        """The whip's closed turn stepped round the couple (round 11, decisions 22): each step from his 2 and her 2
        to 5 lands where its foot belongs in the dancer's own frame at the middle of the time it stands (the couple
        turning under it), WHIP_STEPS: right hip to right hip, his right foot between hers and hers between his, as
        the whip is danced; `_feet_apart` then keeps them from touching."""
        self._whip_keys, self._whip_triple, self._body_memo = set(), set(), {}
        self.whip_wide = []
        self._sway_delta = {}
        tasks = []
        for fo in self.tracks.values():
            if fo.role != "follow":
                continue
            for b0, name, n in fo.patterns:
                if name != "WHIP":
                    continue
                ld = next((self.tracks[nm] for ta, tb, nm in fo.partners if ta <= self.T(b0 + 2) < tb), None)
                if ld is not None:
                    tasks.append((fo, ld, b0))
        jobs = int(os.environ.get("DANCE_PLAN_JOBS", "1"))
        if jobs > 1 and len(tasks) > 1:
            self._whip_parallel(tasks, jobs)
        else:
            for fo, ld, b0 in tasks:
                self._whip_one(fo, ld, b0)

    def _whip_parallel(self, tasks, jobs):
        """The whips at once, each in a forked process that sends back the foot keys it changed. A whip waits for any
        earlier whip that shares a dancer within WHIP_DEP_BEATS (one's last step is where the other's first swing starts),
        so the result is the one the whips give in turn."""
        who = lambda t_: {t_[0].name, t_[1].name}
        deps = {j: {i for i in range(j) if who(tasks[i]) & who(tasks[j]) and abs(tasks[i][2] - tasks[j][2]) < WHIP_DEP_BEATS}
                for j in range(len(tasks))}
        done, running, wide, sel = set(), {}, {}, selectors.DefaultSelector()
        todo = list(range(len(tasks)))
        while len(done) < len(tasks):
            for j in list(todo):
                if len(running) >= jobs:
                    break
                if not deps[j] <= done:
                    continue
                todo.remove(j)
                r, w = os.pipe()
                pid = os.fork()
                if pid == 0:
                    code = 1
                    try:
                        os.close(r)
                        sel.close()
                        fo, ld, b0 = tasks[j]
                        names = (fo.name, ld.name)
                        before = {(nm, F, i): fk_state(k) for nm in names for F in "LR"
                                  for i, k in enumerate(self.tracks[nm].feet[F])}
                        settled0, wide0 = set(self._whip_keys), len(self.whip_wide)
                        sw_before = fo.sway.v.copy()
                        self._whip_one(fo, ld, b0)
                        dsw_ = np.nonzero(np.any(fo.sway.v != sw_before, axis=1))[0]
                        dsw = (fo.name, dsw_, fo.sway.v[dsw_] - sw_before[dsw_])
                        changed, added = {}, []
                        for nm in names:
                            for F in "LR":
                                for i, k in enumerate(self.tracks[nm].feet[F]):
                                    st = fk_state(k)
                                    if not fk_same(st, before[(nm, F, i)]):
                                        changed[(nm, F, i)] = st
                                    if id(k) in self._whip_keys and id(k) not in settled0:
                                        added.append((nm, F, i))
                        with os.fdopen(w, "wb") as fh:
                            pickle.dump((changed, added, self.whip_wide[wide0:], dsw), fh, protocol=4)
                        code = 0
                    except BaseException:
                        traceback.print_exc()
                    finally:
                        os._exit(code)
                os.close(w)
                running[r] = (pid, j, bytearray())
                sel.register(r, selectors.EVENT_READ)
            for ev, _ in sel.select():
                r = ev.fd
                pid, j, buf = running[r]
                chunk = os.read(r, 1 << 20)
                if chunk:
                    buf.extend(chunk)
                    continue
                sel.unregister(r)
                os.close(r)
                del running[r]
                _, status = os.waitpid(pid, 0)
                if status != 0:
                    for p_, _j, _b in running.values():      # (none left running behind a failed search)
                        os.kill(p_, signal.SIGTERM)
                        os.waitpid(p_, 0)
                    raise RuntimeError(f"whip search failed: {tasks[j][0].name} beat {tasks[j][2]} (status {status})")
                changed, added, wide[j], dsw = pickle.loads(bytes(buf))
                for (nm, F, i), st in changed.items():
                    fk_restore(self.tracks[nm].feet[F][i], st)
                if len(dsw[1]):
                    tr_ = self.tracks[dsw[0]]
                    tr_.sway.v = tr_.sway.v.copy()
                    tr_.sway.v[dsw[1]] += dsw[2]
                    self._sway_delta.setdefault(dsw[0], []).append((dsw[1], dsw[2]))
                    self._body_memo = {}
                for nm, F, i in added:
                    self._whip_keys.add(id(self.tracks[nm].feet[F][i]))
                done.add(j)
        sel.close()
        self.whip_wide = [w_ for j in range(len(tasks)) for w_ in wide[j]]

    def _whip_one(self, fo, ld, b0):
        """One whip's closed turn: see `_whip_feet`."""
        t_lo, t_hi = self.T(b0 + 0.6), self.T(b0 + 4.4)
        win = (self.T(b0 + 0.6), self.T(b0 + 7.0))
        keys = [k for tr in (fo, ld) for F in ("L", "R") for k in tr.feet[F] if win[0] <= k.t <= win[1]]
        # (his left foot stands until her right leg has passed it: lifted on 5 with hers, the two knees came forward
        # into each other in the air on 5 to 5.75, in every whip. Round 14)
        for k in ld.feet["L"]:
            if k.label == "6" and self.T(b0 + 4.6) < k.t < self.T(b0 + 5.4) and k.t_off is not None:
                k.t_off = max(k.t_off, min(self.T(b0 + WHIP_HOLD_6 - 1.0), k.t - STEP_SWING_MIN_S))
        saved = [(k, k.pos.copy(), k.bow) for k in keys]
        # every placement scored as it stands, the best few then kept apart by the feet pass and scored again
        def key_of(sc_, ci_):
            # each right foot between for at least WHIP_BETWEEN of 3 to 5, and the fewest frames of feet
            # within 8 cm; a frame of feet touching counts as much as WHIP_TOUCH percent short
            return (WHIP_TOUCH * sc_[0] + WHIP_REACH * sc_[3] +
                    100.0 * max(0.0, WHIP_BETWEEN - min(sc_[1], sc_[2])),
                    -min(sc_[1], sc_[2]), ci_)
        order_ = []
        def search():
            ranked = []
            for ci, cand in enumerate(WHIP_CANDS):
                for k, p_, bw_ in saved:
                    k.pos, k.bow = p_.copy(), bw_
                self._place_whip(fo, ld, t_lo, t_hi, cand)
                ranked.append((key_of(self._whip_score(fo, ld, b0, step=2), ci), ci))
            best = None
            order_[:] = [ci for _, ci in sorted(ranked)[:WHIP_CANDS_KEPT]]
            for ci in order_:
                for k, p_, bw_ in saved:
                    k.pos, k.bow = p_.copy(), bw_
                self._place_whip(fo, ld, t_lo, t_hi, WHIP_CANDS[ci])
                self._feet_apart(only=(fo, ld), window=win, passes=12)
                key_ = key_of(self._whip_score(fo, ld, b0), ci)
                if best is None or key_ < best[0]:
                    best = (key_, [(k, k.pos.copy(), k.bow) for k in keys])
            for k, p_, bw_ in best[1]:
                k.pos, k.bow = p_, bw_
            # the best one given the feet pass's full length, kept if that leaves it better
            self._feet_apart(only=(fo, ld), window=win)
            if key_of(self._whip_score(fo, ld, b0), best[0][2]) > best[0]:
                for k, p_, bw_ in best[1]:
                    k.pos, k.bow = p_, bw_
            # what still touches, moved a little further, if that leaves the right feet between
            for _ in range(3):
                sc0 = self._whip_score(fo, ld, b0)
                if sc0[0] == 0:
                    break
                kept = [(k, k.pos.copy(), k.bow) for k in keys]
                self._feet_apart(only=(fo, ld), window=win, passes=8, triple_cap=FOOT_MOVE_REPAIR,
                                 walk_cap=FOOT_MOVE_REPAIR_WALK, walk_until=self.T(b0 + 5.2))
                sc1 = self._whip_score(fo, ld, b0)
                if sc1[0] >= sc0[0] or min(sc1[1], sc1[2]) < min(sc0[1], sc0[2]) - 0.06:
                    for k, p_, bw_ in kept:
                        k.pos, k.bow = p_, bw_
                    break
            return best[0][2]
        def legs_in():
            return max(self._legs_into(fo, ld, t) for t in np.arange(self.T(b0 + 1.0), self.T(b0 + 5.0), 1.0 / 30.0))
        chosen = search()
        self._whip_reach(fo, ld, b0)
        self._whip_relax(fo, ld, b0)
        self._whip_bows(fo, ld, b0)
        # (a whip whose legs stay in each other: the next best placements through the same passes, before giving
        # up on the steps; the relaxing is local, and one start in a few ends in a corner. Round 14)
        if legs_in() > WHIP_STUCK_LEGS_M:
            # (by how much and for how many frames: one frame at 4 cm is better than twelve at 3.6)
            def legs_area():
                sc_ = self._whip_score(fo, ld, b0)
                return sum(max(0.0, self._legs_into(fo, ld, t) + 0.004)
                           for t in np.arange(self.T(b0 + 1.0), self.T(b0 + 5.0), 1.0 / 30.0)) + \
                    0.5 * max(0.0, WHIP_BETWEEN - min(sc_[1], sc_[2]))
            kept_ = (legs_area(), [(k, k.pos.copy(), k.bow) for k in keys])
            for ci in [c_ for c_ in order_ if c_ != chosen][:WHIP_RETRY]:
                for k, p_, bw_ in saved:
                    k.pos, k.bow = p_.copy(), bw_
                self._place_whip(fo, ld, t_lo, t_hi, WHIP_CANDS[ci])
                self._feet_apart(only=(fo, ld), window=win, passes=12)
                self._whip_reach(fo, ld, b0)
                self._whip_relax(fo, ld, b0)
                self._whip_bows(fo, ld, b0)
                v_ = legs_area()
                if v_ < kept_[0]:
                    kept_ = (v_, [(k, k.pos.copy(), k.bow) for k in keys])
                sc_ = self._whip_score(fo, ld, b0)
                if legs_in() <= 0.0 and min(sc_[1], sc_[2]) >= WHIP_BETWEEN - 0.05:
                    kept_ = (v_, [(k, k.pos.copy(), k.bow) for k in keys])
                    break
            for k, p_, bw_ in kept_[1]:
                k.pos, k.bow = p_.copy(), bw_
        # (still in: as round 12 stepped it, if that is any better, and its knees may turn past the usual limit)
        # (one whip, chorus 1 at beat 72, where his left leg and her right cross on the way out, has no footwork
        # within reach that clears them without the feet touching or a hip dropping: it is searched again as
        # round 12 stepped it, with its swings timed as they were, and its knees alone may turn past the usual
        # limit; round 13)
        if legs_in() > WHIP_WIDE_LEGS_M:
            v0_ = legs_in()
            kept2 = [(k, k.pos.copy(), k.bow, k.t_off) for k in keys]
            for k, p_, bw_ in saved:
                k.pos, k.bow = p_.copy(), bw_
                if k.t_off0 is not None:
                    k.t_off = k.t_off0
            search()
            self._whip_reach(fo, ld, b0)
            self._whip_bows(fo, ld, b0)
            if legs_in() >= v0_:
                for k, p_, bw_, to_ in kept2:
                    k.pos, k.bow, k.t_off = p_, bw_, to_
            self.whip_wide.append((fo.name, ld.name, self.T(b0 + 0.8), self.T(b0 + 5.4)))
        if WHIP_OWN_BOWS and WHIP_OWN_BOWS_LAST:
            # (once, after the search: inside it, every candidate's curves changed which placement won; round 21)
            self._whip_own_bows(fo, ld, b0)
        self._whip_entry(fo, ld, b0, keys)
        for k in keys:
            self._whip_keys.add(id(k))    # settled: the general feet pass leaves them as they are

    def _whip_crossed(self, fo, b0):
        """Frames from 2.9 to 3.4 with her right foot on the left of her left in her own frame, and by how much in all (m)."""
        n_, s_ = 0, 0.0
        for t in np.arange(self.T(b0 + 1.9), self.T(b0 + 2.4), 1.0 / 30.0):
            pf_, lf_ = self._body_at(fo, t)
            x_ = float((fo.foot_seg("R", t)[0] - pf_) @ lf_) - float((fo.foot_seg("L", t)[0] - pf_) @ lf_)
            n_ += x_ > 0.0
            s_ += max(0.0, x_)
        return n_, s_

    def _whip_entry(self, fo, ld, b0, keys):
        """Her walk-in step of 2 tried further forward and to her left (WHIP_ENTRY_TRIES, in her frame as it lands) with the
        turn's steps relaxed again, kept where her right foot then stays on her right of her left from 2.9 to 3.4 more than
        before and nothing between them is worse (round 16: her left foot of 2 ends behind her as she turns into the hold
        over it, and her right foot of 3, landing as she travels to her left, landed to its left; 11 whips of 11)."""
        k2 = next((k for k in fo.feet["L"] if k.label == "2" and self.T(b0 + 0.6) <= k.t <= self.T(b0 + 1.6)), None)
        if k2 is None:
            return
        tl = np.arange(self.T(b0 + 1.0), self.T(b0 + 5.0), 1.0 / 30.0)
        def state():
            # (and how far either one's reach takes the hips down over the turn)
            return (self._whip_crossed(fo, b0), max(self._legs_into(fo, ld, t) for t in tl), self._whip_score(fo, ld, b0),
                    max(self._lead_reach_drop(fo, t) for t in tl), max(self._lead_reach_drop(ld, t) for t in tl))
        land = lambda: max(self._foot_drop(fo, "L", k2, t) for t in np.arange(k2.t - 0.2, k2.t + 0.35, 1.0 / 60.0))
        land0 = land()
        drop_ok = lambda st, base: st[4] <= base[4] + WHIP_ENTRY_DROP_M and land() <= max(land0, -0.01) + WHIP_ENTRY_LAND_M
        base = state()
        if base[0][0] == 0:
            return
        y2 = float(fo.yaw(k2.t)[0])
        best = (base, [(k, k.pos.copy(), k.bow) for k in keys], np.zeros(2))
        p2 = k2.pos.copy()
        sw0 = fo.sway.v.copy()
        tg_ = fo.sway.t0 + fo.sway.dt * np.arange(len(sw0))
        t_d = max(self.T(b0 + WHIP_ENTRY_SHIFT_UNTIL - 1), k2.t + 0.25)
        ta_ = self.T(b0 + WHIP_ENTRY_SHIFT_FROM - 1)
        g_ = np.clip((tg_ - ta_) / max(k2.t - 0.02 - ta_, 0.05), 0.0, 1.0)
        h_ = np.clip((t_d - tg_) / (t_d - k2.t - 0.10), 0.0, 1.0)
        gw_ = np.minimum(g_ * g_ * (3 - 2 * g_), h_ * h_ * (3 - 2 * h_))
        def shift(mv):
            # (her hips toward the moved step as it lands and until she is over it: the sway, `_sway`, is set before
            # the whips' search, so a step moved here took her hips down to reach it instead; round 17)
            m_ = np.asarray(mv, float)
            n_ = float(np.linalg.norm(m_))
            if n_ > WHIP_ENTRY_SHIFT_M:
                m_ = m_ * (WHIP_ENTRY_SHIFT_M / n_)
            fo.sway.v = sw0 + gw_[:, None] * m_[None, :]
            self._body_memo = {}
        for f_, l_ in WHIP_ENTRY_TRIES:
            for k, p_, bw_ in best[1]:
                k.pos, k.bow = p_.copy(), bw_
            mv_ = f_ * fwd_of(y2) + l_ * left_of(y2)
            k2.pos = p2 + mv_
            shift(mv_)
            self._whip_relax(fo, ld, b0)
            self._whip_bows(fo, ld, b0)
            st = state()
            ok = ((st[0][0], st[0][1]) < (best[0][0][0], best[0][0][1] - 1e-4) and st[1] <= max(base[1], -0.004) + 0.002 and
                  min(st[2][1], st[2][2]) >= min(base[2][1], base[2][2]) - 0.05 and st[2][0] <= base[2][0] and
                  st[2][3] <= base[2][3] + 1 and drop_ok(st, base))
            if ok:
                best = (st, [(k, k.pos.copy(), k.bow) for k in keys], mv_)
        for k, p_, bw_ in best[1]:
            k.pos, k.bow = p_.copy(), bw_
        shift(best[2])
        di_ = np.nonzero(np.any(fo.sway.v != sw0, axis=1))[0]
        if len(di_):
            self.__dict__.setdefault("_sway_delta", {}).setdefault(fo.name, []).append((di_, fo.sway.v[di_] - sw0[di_]))


    def _body_at(self, tr, t):
        """(pelvis xy, its left) at t, kept: neither depends on where the whip's steps go, and the search asks often."""
        key = (id(tr), round(float(t), 5))
        v = self._body_memo.get(key)
        if v is None:
            yh = float(tr.yaw(t)[0]) + (float(tr.twist(t)) if hasattr(tr, "twist") else 0.0)
            v = self._body_memo[key] = (np.asarray(tr.pelvis(t))[:2], left_of(yh))
        return v

    def _leg_line(self, tr, F, t):
        """The leg as the pose would have it with its knee over its own foot: (hip, knee, ankle), 3D."""
        d_ = self.dims[tr.person]
        pe, le = self._body_at(tr, t)
        h = np.r_[pe + (0.09 if F == "L" else -0.09) * le, d_["hips_z"] - WHIP_HIP_JOINT_M]
        a0, a1 = tr.foot_seg(F, t)
        f = (a1 - a0) / max(float(np.linalg.norm(a1 - a0)), 1e-6)
        # (the ankle as `Dancer.foot_pose` puts it: a foot in the air is pitched about its ball, which carries the ankle
        # forward and up. Round 14: taken flat on the floor, a swinging leg sat up to 14 cm from where it is posed, and
        # the search thought his left leg clear of her right on 5 to 6 while it went 14 cm into it)
        fa_ = tr.foot_at(F, t)
        pc_ = math.radians(max(float(fa_[2]), 0.0))
        r_ = FOOT_ANK_M + FOOT_BALL_M
        a = np.r_[a0 + f * (r_ - r_ * math.cos(pc_) + 0.08 * math.sin(pc_)), r_ * math.sin(pc_) + 0.08 * math.cos(pc_) + fa_[3]]
        L = d_["leg"] * 0.5
        v = a - h
        n = float(np.linalg.norm(v))
        if n >= 2.0 * L * 0.999:
            a = h + v / n * (2.0 * L * 0.999)
            v = a - h
            n = float(np.linalg.norm(v))
        u = v / n
        pole = np.r_[f * 0.6 + le * (0.06 if F == "L" else -0.06), 0.0]
        pole = pole - u * float(pole @ u)
        pole = pole / max(float(np.linalg.norm(pole)), 1e-6)
        return h, h + v * 0.5 + pole * math.sqrt(max(L * L - n * n * 0.25, 0.0)), a

    def _legs_into(self, fo, ld, t):
        """How far a couple's thighs and shins would be into each other with each knee over its own foot (m)."""
        worst = -9.0
        his = [self._leg_line(ld, F, t) for F in ("L", "R")]
        hers = [self._leg_line(fo, F, t) for F in ("L", "R")]
        for h1, k1, a1 in his:
            for p_, q_, r_ in ((h1, k1, 0.07), (k1, a1, 0.05)):
                for h2, k2, a2 in hers:
                    for u_, v_, w_ in ((h2, k2, 0.07), (k2, a2, 0.05)):
                        worst = max(worst, r_ + w_ - seg3d(p_, q_, u_, v_))
        return worst

    def _whip_relax(self, fo, ld, b0):
        """The steps of the closed turn moved a few centimetres so the legs clear each other with the knees over their
        feet (round 13: left to the knees, the clearing bowed them up to 23 cm to the side of the way the feet point).
        Each step in turn, a few tries round where it is: what it costs, over the frames it stands and swings, in legs
        into each other, feet touching, his hips pulled down and the right feet not between."""
        t_lo, t_hi = self.T(b0 + 1.0), self.T(b0 + 5.2)
        t3, t5 = self.T(b0 + 2.0), self.T(b0 + 4.0)
        tx0, tx1 = self.T(b0 + 1.85), self.T(b0 + 2.45)
        # (every frame where two swings cross on 3a to 4 and as she leaves on 5 to 5a; every other frame elsewhere)
        grid = np.arange(self.T(b0 + 1.0), self.T(b0 + 6.6), 1.0 / 30.0)
        keep_ = np.zeros(len(grid), bool)
        keep_[::2] = True
        keep_ |= ((grid >= self.T(b0 + 2.6)) & (grid <= self.T(b0 + 3.1))) | \
            ((grid >= self.T(b0 + 4.0)) & (grid <= self.T(b0 + 4.8))) | ((grid >= tx0) & (grid <= tx1))
        grid = grid[keep_]
        # (how far each one's reach takes the hips down as the steps stand: moved, a step may not ask for more. Round 13:
        # her walk out of the turn, moved, took her down to 12 cm at the anchor)
        drop0 = {id(tr): [self._lead_reach_drop(tr, t) for t in grid] for tr in (fo, ld)}
        def at(i):
            t = grid[i]
            li_ = self._legs_into(fo, ld, t)
            c_ = 100.0 * max(0.0, li_ + WHIP_RELAX_LEG_ROOM_M) + (40.0 if li_ > 0.0 else 0.0)
            # (and each one's own two legs clear of each other: round 14)
            c_ += WHIP_RELAX_OWN * 100.0 * (self._own_short(self._own_gaps(fo, t)) + self._own_short(self._own_gaps(ld, t)))
            segs = {(tr.role, F): tr.foot_seg(F, t) for tr in (fo, ld) for F in ("L", "R")}
            pd_ = min(seg2d(*segs[("lead", a)], *segs[("follow", b)])[0] for a in "LR" for b in "LR")
            c_ += 200.0 * max(0.0, 0.09 - pd_) + (40.0 if pd_ < 0.08 else 0.0)
            c_ += 100.0 * max(0.0, self._lead_reach_drop(ld, t) - max(WHIP_REACH_DROP_M, drop0[id(ld)][i]))
            over_ = self._lead_reach_drop(fo, t) - drop0[id(fo)][i] - 0.003
            c_ += 1000.0 if over_ > 0.0 else 0.0
            if t3 <= t <= t5:
                ph, lh = self._body_at(ld, t)
                hr, hl = float((segs[("lead", "R")][0] - ph) @ lh), float((segs[("lead", "L")][0] - ph) @ lh)
                sr, sl = float((segs[("follow", "R")][0] - ph) @ lh), float((segs[("follow", "L")][0] - ph) @ lh)
                c_ += WHIP_RELAX_BETWEEN * (not (min(sr, sl) < hr < max(sr, sl)))
                c_ += WHIP_RELAX_BETWEEN * (not (min(hr, hl) < sr < max(hr, hl)))
                # (his stance no wider for it: round 14)
                c_ += 100.0 * max(0.0, float(np.linalg.norm(segs[("lead", "L")][0] - segs[("lead", "R")][0])) - WHIP_STANCE_ROOM_M)
            if tx0 <= t <= tx1:
                # (her right foot on her right of her left, in her own frame, as she comes into the turn: round 16)
                pf_, lf_ = self._body_at(fo, t)
                c_ += WHIP_CROSS_W * 100.0 * max(0.0, float((segs[("follow", "R")][0] - pf_) @ lf_) -
                                                 float((segs[("follow", "L")][0] - pf_) @ lf_) + WHIP_CROSS_ROOM_M)
            return c_
        keys = []
        for tr in (fo, ld):
            for F in ("L", "R"):
                ks = tr.feet[F]
                for i, k in enumerate(ks):
                    if t_lo <= k.t <= t_hi and k.kind not in ("tap", "kick", "start", "anchor"):
                        nx = ks[i + 1] if i + 1 < len(ks) else None
                        keys.append((k.t, k, nx))
        keys.sort(key=lambda x: x[0])
        start = {id(k): k.pos.copy() for _, k, _ in keys}
        for step in WHIP_RELAX_STEPS_CROSS:
            for _, k, nx in keys:
                if step > 0.045 and not (k.role == "follow" and k.label in ("2", "3")):
                    continue    # (the longer tries for her steps of 2 and 3 only: his stance stays as it was; round 16)
                t0 = k.t_off if k.t_off is not None and k.t_off < k.t else k.t
                t1 = nx.t if nx is not None else k.t + 0.5
                ts = np.nonzero((grid >= t0) & (grid <= t1))[0]
                total = lambda: sum(at(i_) for i_ in ts) + 0.02 * (100.0 * float(np.linalg.norm(k.pos - start[id(k)]))) ** 2
                p0, best = k.pos.copy(), total()
                bp = p0
                for a_ in range(8):
                    q_ = p0 + step * np.array([math.cos(a_ * math.pi / 4.0), math.sin(a_ * math.pi / 4.0)])
                    if float(np.linalg.norm(q_ - start[id(k)])) > (WHIP_CROSS_MOVE_M if (k.role == "follow" and k.label in ("2", "3")) else WHIP_RELAX_MOVE_M):
                        continue
                    k.pos = q_
                    c_ = total()
                    if c_ < best - 1e-3:
                        best, bp = c_, q_
                k.pos = bp.copy()
                # and the swing into it, curved to go round the partner's leg
                if k.t_off is not None and k.t_off < k.t:
                    b0_ = bb = k.bow
                    for db in (-0.12, -0.08, -0.04, 0.04, 0.08, 0.12):
                        k.bow = float(np.clip(b0_ + db, -FOOT_BOW_MAX, FOOT_BOW_MAX))
                        c_ = total()
                        if c_ < best - 1e-3:
                            best, bb = c_, k.bow
                    k.bow = bb

    def _whip_reach(self, fo, ld, b0):
        """A foot he stands on that his leg can't reach without taking his hips down comes in toward him, 3 cm at a
        time and at most WHIP_REACH_MOVE_M, while no more of their feet touch and the right feet stay between (round
        12: his left foot on 4, left behind as he turned, took his hips down 2 cm and let them up 3 cm in a frame)."""
        ts, start = np.arange(self.T(b0 + 1.0), self.T(b0 + 5.0), 1.0 / 30.0), {}
        for _ in range(8):
            dr = [self._lead_reach_drop(ld, t) for t in ts]
            i = int(np.argmax(dr))
            if dr[i] <= WHIP_REACH_DROP_M:
                return
            t = ts[i]
            yh = float(ld.yaw(t)[0]) + (float(ld.twist(t)) if hasattr(ld, "twist") else 0.0)
            pe, le = np.asarray(ld.pelvis(t))[:2], left_of(yh)
            cand = [(float(np.linalg.norm(pe + sg * le - ld.foot_seg(F, t)[0])), F, pe + sg * le)
                    for F, sg in (("L", 0.09), ("R", -0.09)) if ld.foot_at(F, t)[4]]
            if not cand:
                return
            _, F, hip = max(cand, key=lambda c_: c_[0])
            k = ld.foot_at(F, t)[5]
            p0 = k.pos.copy()
            start.setdefault(id(k), p0.copy())
            v = hip - ld.foot_seg(F, t)[0]
            v = v / max(np.linalg.norm(v), 1e-6)
            np_ = p0 + v * 0.03
            dv_ = np_ - start[id(k)]
            if np.linalg.norm(dv_) > WHIP_REACH_MOVE_M:
                return
            sc0 = self._whip_score(fo, ld, b0)
            k.pos = np_
            sc1 = self._whip_score(fo, ld, b0)
            if sc1[0] > sc0[0] or min(sc1[1], sc1[2]) < min(sc0[1], sc0[2]) - 0.05:
                k.pos = p0
                return

    def _whip_bows(self, fo, ld, b0):
        """Where his foot and hers swing at the same time and pass within 8 cm, the two swings' curves chosen together
        (round 12: on 4 his left foot steps into the place her right is leaving, and with each curve chosen alone,
        the other held still, they met in the air for a frame). The steps stay where they are."""
        lo, hi = self.T(b0 + 1.0), self.T(b0 + 5.0)
        def swings(tr):
            return [k for F in ("L", "R") for i, k in enumerate(tr.feet[F])
                    if i > 0 and k.t_off is not None and k.t_off < k.t and lo <= k.t <= hi
                    and k.kind not in ("tap", "kick", "start")]
        def clearest(ta, tb):
            m_ = 9.0
            for t in np.arange(ta, tb + 1e-6, 1.0 / 60.0):
                for a in ("L", "R"):
                    sa = ld.foot_seg(a, t)
                    for b in ("L", "R"):
                        m_ = min(m_, seg2d(*sa, *fo.foot_seg(b, t))[0])
            return m_
        grid = [i_ * 0.06 for i_ in range(-4, 5)]
        for ka in swings(ld):
            for kb in swings(fo):
                ta, tb = max(ka.t_off, kb.t_off), min(ka.t, kb.t)
                if tb <= ta or clearest(ta, tb) >= 0.08:
                    continue
                t0_, t1_ = min(ka.t_off, kb.t_off), max(ka.t, kb.t)
                best = (min(clearest(t0_, t1_), FOOT_GAP_M) - 0.02 * (abs(ka.bow) + abs(kb.bow)), ka.bow, kb.bow)
                for ba in grid:
                    for bb in grid:
                        ka.bow, kb.bow = ba, bb
                        sc_ = min(clearest(t0_, t1_), FOOT_GAP_M) - 0.02 * (abs(ba) + abs(bb))
                        if sc_ > best[0] + 1e-4:
                            best = (sc_, ba, bb)
                ka.bow, kb.bow = best[1], best[2]
                if clearest(t0_, t1_) >= 0.085:
                    continue
                # (still touching: the two steps a little apart too, at most 4.5 cm each, the least that clears them)
                pa_, pb_ = ka.pos.copy(), kb.pos.copy()
                v_ = pa_ - pb_
                v_ = v_ / max(np.linalg.norm(v_), 1e-6)
                kept = (clearest(t0_, t1_), pa_, pb_, ka.bow, kb.bow)
                for de in (0.015, 0.03, 0.045):
                    ka.pos, kb.pos = pa_ + v_ * de, pb_ - v_ * de
                    for ba in grid:
                        for bb in grid:
                            ka.bow, kb.bow = ba, bb
                            c_ = clearest(t0_, t1_)
                            if c_ > kept[0] + 0.004:
                                kept = (c_, ka.pos.copy(), kb.pos.copy(), ba, bb)
                    if kept[0] >= 0.085:
                        break
                ka.pos, kb.pos, ka.bow, kb.bow = kept[1], kept[2], kept[3], kept[4]
        if WHIP_OWN_BOWS and not WHIP_OWN_BOWS_LAST:
            self._whip_own_bows(fo, ld, b0)

    def _whip_own_bows(self, fo, ld, b0):
        """A swing in the whip round the dancer's own standing foot, as `_own_feet` curves it outside the whips (which it
        leaves alone once they are settled): where a swing from 1 to 5 passes within OWN_FEET_GAP_M of the other foot, the
        curve that clears it best without coming nearer the partner's feet (round 21: with his J steps crossing in front,
        `_whip_bows` took the curve off her left foot's swing into &3, 0.24 -> 0, and her knee bowed 10 to 15 cm out
        round her own leg at 3.15 to 3.45 in 9 of 11 whips). The steps stay where they are."""
        lo, hi = self.T(b0 + WHIP_OWN_BOWS_FROM - 1.0), self.T(b0 + WHIP_OWN_BOWS_TO - 1.0)
        skip_ = ("tap", "kick", "start") if WHIP_OWN_BOWS_ANCHOR else ("tap", "kick", "start", "anchor")
        for tr, o_ in ((fo, ld), (ld, fo)):
            for F, G in (("L", "R"), ("R", "L")):
                for i, k in enumerate(tr.feet[F]):
                    if i == 0 or k.t_off is None or not (k.t_off < k.t) or not (lo <= k.t <= hi) \
                            or k.kind in skip_:
                        continue
                    qs = np.linspace(k.t_off, k.t, 9)
                    def own(bw):
                        k.bow = bw
                        return min(seg2d(*tr.foot_seg(F, q_), *tr.foot_seg(G, q_))[0] for q_ in qs)
                    def part(bw):
                        k.bow = bw
                        return min(seg2d(*tr.foot_seg(F, q_), *o_.foot_seg(b_, q_))[0] for q_ in qs for b_ in "LR")
                    def legs(bw):
                        # (the plan's own measure of the legs' room, `_own_gaps`, summed over the swing: the feet alone
                        # passed 9.5 cm apart with the shins still through each other at 2.7 and 3.2; round 21)
                        k.bow = bw
                        return sum(self._own_short(self._own_gaps(tr, q_, F_moving=F)) for q_ in qs)
                    bw0 = k.bow
                    if WHIP_OWN_BOWS == 2:
                        if legs(bw0) <= 0.0:
                            k.bow = bw0
                            continue
                    elif own(bw0) >= OWN_FEET_GAP_M:
                        k.bow = bw0
                        continue
                    pf0 = part(bw0)
                    def score(bw):
                        v_ = (-legs(bw) - 0.01 * abs(bw)) if WHIP_OWN_BOWS == 2 else min(own(bw), OWN_FEET_GAP_M) - 0.05 * abs(bw)
                        if part(bw) < min(pf0, FOOT_GAP_M, WHIP_OWN_BOWS_PART_M) - 1e-4:
                            v_ -= 1.0
                        return v_
                    best = max((j_ * 0.04 for j_ in range(-6, 7)), key=lambda b_: (score(b_), -abs(b_ - bw0)))
                    k.bow = best if score(best) > score(bw0) + 1e-4 else bw0

    def _place_whip(self, fo, ld, t_lo, t_hi, cand):
        """Each step of the whip's triple where its foot belongs in the dancer's own frame at a share of its stand.
        cand: his right foot's and her right foot's distance to their own right, her left foot's to her left, and
        the share of the stand (WHIP_CANDS)."""
        his_r, her_r, her_l, frac = cand
        for tr in (fo, ld):
            for F in ("L", "R"):
                ks = tr.feet[F]
                for i, k in enumerate(ks):
                    off = WHIP_STEPS.get((tr.role, k.label))
                    if not (t_lo <= k.t <= t_hi) or off is None or k.kind in ("tap", "kick", "start"):
                        continue
                    if F == "R":
                        off = (0.0, -(his_r if tr.role == "lead" else her_r))
                    elif tr.role == "follow":
                        off = (0.0, her_l)
                    nx = ks[i + 1] if i + 1 < len(ks) else None
                    t1 = nx.t_off if nx is not None and nx.t_off is not None else k.t + 0.4
                    tm = k.t + frac * (max(t1, k.t) - k.t)
                    yaw = float(tr.yaw(tm)[0])
                    k.pos = tr.X(tm) + off[0] * fwd_of(yaw) + off[1] * left_of(yaw)
                    self._whip_triple.add(id(k))

    def _whip_score(self, fo, ld, b0, step=1):
        """A whip's planned feet, every frame (30 fps): frames from 2 to 6 with any of their feet within 8 cm or their
        legs (straight, hip to ankle) through each other at the same height, and the
        share of 3 to 5 that his right ankle is between hers and hers between his, across the floor in the frame of
        his hips (as `t_whip10b` measures the solved joints)."""
        n_close, bh, bs, nb, n_reach = 0, 0, 0, 0, 0
        for t in np.arange(self.T(b0 + 1.0), self.T(b0 + 5.0), step / 30.0):
            segs = {(tr.role, F): tr.foot_seg(F, t) for tr in (fo, ld) for F in ("L", "R")}
            n_reach += self._lead_reach_drop(ld, t) > WHIP_REACH_DROP_M
            touch = min(seg2d(*segs[("lead", a)], *segs[("follow", b)])[0] for a in "LR" for b in "LR") < 0.08
            if not touch:
                # the legs as straight lines from hip to ankle, at the same heights: through each other?
                hips = {}
                for tr in (fo, ld):
                    yh_ = float(tr.yaw(t)[0]) + (float(tr.twist(t)) if hasattr(tr, "twist") else 0.0)
                    pe_, le_ = np.asarray(tr.pelvis(t))[:2], left_of(yh_)
                    hips[(tr.role, "L")], hips[(tr.role, "R")] = pe_ + 0.09 * le_, pe_ - 0.09 * le_
                for a in "LR":
                    for b in "LR":
                        ha, hb, aa, ab = hips[("lead", a)], hips[("follow", b)], segs[("lead", a)][0], segs[("follow", b)][0]
                        for u_, lim_ in ((0.25, 0.10), (0.5, 0.10), (0.75, 0.085)):
                            if np.linalg.norm((ha + (aa - ha) * u_) - (hb + (ab - hb) * u_)) < lim_:
                                touch = True
            if touch:
                n_close += 1
            if t >= self.T(b0 + 2.0):
                yh = float(ld.yaw(t)[0]) + (float(ld.twist(t)) if hasattr(ld, "twist") else 0.0)
                lh, ph = left_of(yh), np.asarray(ld.pelvis(t))[:2]
                hr, hl = float((segs[("lead", "R")][0] - ph) @ lh), float((segs[("lead", "L")][0] - ph) @ lh)
                sr, sl = float((segs[("follow", "R")][0] - ph) @ lh), float((segs[("follow", "L")][0] - ph) @ lh)
                bh += min(sr, sl) < hr < max(sr, sl)
                bs += min(hr, hl) < sr < max(hr, hl)
                nb += 1
        return n_close, bh / max(nb, 1), bs / max(nb, 1), n_reach

    def _foot_drop(self, tr, F, k, t):
        """How far one foot's key k would take the hips down at t for the leg to reach it (m; below 0, the room left), as
        `_lead_reach_drop` has it for a standing foot, and as the foot comes to land."""
        d_ = self.dims[tr.person]
        kL, hz = WHIP_LEG_REACH * d_["leg"], d_["hips_z"] - WHIP_HIP_JOINT_M
        sg = 0.09 if F == "L" else -0.09
        tb = max(float(t), float(k.t))
        pe, le = self._body_at(tr, tb)
        dxy = float(np.linalg.norm(pe + sg * le - tr.foot_seg(F, tb)[0]))
        dr = hz - 0.08 - math.sqrt(max(kL * kL - dxy * dxy, 0.0))
        return dr * (smoother((t - k.t + 0.20) / 0.20) if t < k.t else 1.0)

    def _lead_reach_drop(self, ld, t):
        """How far a foot he is standing on would take his hips down at t, for his leg to reach it (m), as
        `Dancer.lower` does (round 12: his left foot on 4, left 27 cm off him until it lifted on 5, took his hips down
        2 cm and let them up 3 cm in a frame)."""
        d_ = self.dims[ld.person]
        kL, hz = WHIP_LEG_REACH * d_["leg"], d_["hips_z"] - WHIP_HIP_JOINT_M
        pe, le = self._body_at(ld, t)
        drop = 0.0
        for F, sg in (("L", 0.09), ("R", -0.09)):
            fa_ = ld.foot_at(F, t)
            if fa_[4]:
                # (the ankle: the back of the foot's line, within a centimetre of where the pose puts it)
                dxy = float(np.linalg.norm(pe + sg * le - ld.foot_seg(F, t)[0]))
                drop = max(drop, hz - 0.08 - math.sqrt(max(kL * kL - dxy * dxy, 0.0)))
            elif fa_[5].kind != "kick" and fa_[5].t - 0.20 < t < fa_[5].t:
                # (coming to land, the hips already take the height that foot will need there, as `Dancer.lower` does)
                pq_, lq_ = self._body_at(ld, fa_[5].t)
                dxy = float(np.linalg.norm(pq_ + sg * lq_ - ld.foot_seg(F, fa_[5].t)[0]))
                drop = max(drop, (hz - 0.08 - math.sqrt(max(kL * kL - dxy * dxy, 0.0))) * smoother((t - fa_[5].t + 0.20) / 0.20))
        return drop

    def _feet_apart(self, only=None, window=None, passes=None, triple_cap=None, walk_cap=None, walk_until=None):
        """Partners' feet keep clear of each other (round 10: in the whip's offset closed position each right foot
        steps between the other's feet while the couple turns, and a foot planted for a beat swept into the
        partner's as they went round). Each foot is a segment on the floor from the ankle to the toe, turning about
        the ball while it pivots (`Track.foot_seg`, as the pose does). For every step of either partner while they
        are near each other, over its swing in and its whole stand, the nearest of the other's feet (planted or
        swinging): the swing curves to whichever side keeps it clearest, and if the feet still come within
        FOOT_GAP_M the step moves across the floor away from it by most of what is missing (at most FOOT_MOVE_MAX
        from where it was planned). Repeated
        until clear, at most FOOT_PASSES passes."""
        seg2 = seg2d
        pairs = []
        for tr in self.tracks.values():
            if tr.role == "follow":
                for ta, tb, nm in tr.partners:
                    if only is None or (tr is only[0] and self.tracks[nm] is only[1]):
                        pairs.append((tr, self.tracks[nm], ta if window is None else max(ta, window[0]),
                                      tb if window is None else min(tb, window[1])))
        pos0 = {id(k): k.pos.copy() for tr in self.tracks.values() for F in ("L", "R") for k in tr.feet[F]}
        for _ in range(FOOT_PASSES if passes is None else passes):
            moved = 0
            for fo, ld, ta, tb in pairs:
                for me, other in ((fo, ld), (ld, fo)):
                    for F in ("L", "R"):
                        ks = me.feet[F]
                        for i, k in enumerate(ks):
                            if k.kind in ("tap", "kick", "start") or not (ta <= k.t < tb):
                                continue
                            if only is None and id(k) in self._whip_keys:
                                continue
                            nx = ks[i + 1] if i + 1 < len(ks) else None
                            t1 = nx.t_off if nx is not None and nx.t_off is not None else k.t + 0.5
                            t0 = k.t_off if k.t_off is not None and k.t_off < k.t else k.t
                            if t0 < k.t - 1e-3 and i > 0:
                                # the swing into it goes round the partner's feet: the bow (curving it to one
                                # side) that keeps it furthest from them, small bows preferred
                                def clear(bw):
                                    k.bow = bw
                                    m_ = 9.0
                                    for tq in np.linspace(t0, k.t, 8):
                                        if np.linalg.norm(me.X(tq) - other.X(tq)) > 0.8:
                                            continue
                                        a0, a1 = me.foot_seg(F, tq)
                                        for G in ("L", "R"):
                                            m_ = min(m_, seg2(a0, a1, *other.foot_seg(G, tq))[0])
                                    return min(m_, FOOT_GAP_M) - 0.05 * abs(bw)
                                bw0 = k.bow
                                if clear(bw0) < FOOT_GAP_M - 0.05 * abs(bw0) - 1e-6:
                                    k.bow = max((float(np.clip(bw0 + db, -FOOT_BOW_MAX, FOOT_BOW_MAX))
                                                 for db in (0.0, -0.04, 0.04, -0.08, 0.08, -0.12, 0.12, -0.16, 0.16)),
                                                key=lambda bw: (clear(bw), -abs(bw)))
                                    moved += 1
                                else:
                                    k.bow = bw0
                            worst = None
                            # (from the swing into it: two feet swinging at once crossed, round 10)
                            for tq in np.linspace(t0, max(t1, k.t + 1e-3), 10):
                                if np.linalg.norm(me.X(tq) - other.X(tq)) > 0.8:
                                    continue
                                a0, a1 = me.foot_seg(F, tq)
                                for G in ("L", "R"):
                                    b0_, b1_ = other.foot_seg(G, tq)
                                    d_, x, y = seg2(a0, a1, b0_, b1_)
                                    if d_ < FOOT_GAP_M and (worst is None or d_ < worst[0]):
                                        v = x - y
                                        if np.linalg.norm(v) < 1e-4:
                                            v = me.X(tq) - other.X(tq)
                                        worst = (d_, v / max(np.linalg.norm(v), 1e-9))
                            if worst is None:
                                continue
                            np_ = k.pos + worst[1] * ((FOOT_GAP_M - worst[0]) * 0.7 + 0.002)
                            dv_ = np_ - pos0[id(k)]
                            # (no further than this from where it was planned: moved 20 cm and more, the legs' reach
                            # took her hips down 14 cm; a walking step or an anchor less, round 12: her walk out of
                            # the whip moved 10 cm and her anchor went 2 cm deeper)
                            mx_ = FOOT_MOVE_MAX if k.kind == "pivot" else FOOT_MOVE_MAX_WALK
                            if walk_cap is not None and k.kind != "pivot" and k.t < walk_until:
                                mx_ = walk_cap    # (the whip's repair: the step out of the turn, not the anchor)
                            if id(k) in self._whip_triple:
                                # (the triple's steps were placed to stand between the partner's: moved further, the
                                # right feet came out from between them again, round 12)
                                mx_ = FOOT_MOVE_MAX_TRIPLE if triple_cap is None else triple_cap
                            if np.linalg.norm(dv_) > mx_:
                                np_ = pos0[id(k)] + dv_ * (mx_ / np.linalg.norm(dv_))
                            if np.linalg.norm(np_ - k.pos) > 1e-4:
                                k.pos = np_
                                moved += 1
            if not moved:
                break

    def _yaw_and_steps(self, tr):
        """Step times: the plan's for leads and anyone walking alone; for a connected follow, the plan plus her
        measured lag (a running median over her steps), her personal offset and her own jitter. Facing keys move
        with them."""
        if tr.role == "follow":
            conn = [ev for ev in tr.steps if ev.conn and ev.kind != "start"]
            # (in a tuck turn from 3 she keeps the lag she had before it: her way back held while she pivots read as her
            # running further behind, and her steps came 0.1 beat late, round 16)
            raw = [None if (ev.pattern == "TUCK" and ev.label in TUCK_LAG_KEPT) else self._lag(tr, ev.t_plan) for ev in conn]
            last = 0.05
            for i, lg in enumerate(raw):
                if lg is None:
                    raw[i] = last
                last = raw[i]
            raw = np.clip(np.array(raw, float), -0.02, 0.14)
            # (round 27: her running median doesn't reach across a gap of LAG_GAP[1] beats or more in her connected steps that
            # starts from beat LAG_GAP[0] on, a walk round the floor: built on, rotation 2's walk round had her steps after it
            # move her lag before it)
            seg_ = np.zeros(len(conn), int)
            if LAG_GAP is not None:
                for i_ in range(1, len(conn)):
                    gb_ = self.grid.beat_at(conn[i_].t_plan) - self.grid.beat_at(conn[i_ - 1].t_plan)
                    seg_[i_] = seg_[i_ - 1] + int(gb_ >= LAG_GAP[1] and self.grid.beat_at(conn[i_ - 1].t_plan) >= LAG_GAP[0])
            sm = np.array([np.median(raw[max(0, i - 3):i + 4][seg_[max(0, i - 3):i + 4] == seg_[i]]) for i in range(len(raw))]) \
                if len(raw) else raw
            for ev, lg in zip(conn, sm):
                ev.extra["lag"] = float(lg)
            for ev in tr.steps:
                if ev.conn and ev.kind != "start":
                    ev.t = ev.t_plan + ev.extra["lag"] + tr.style["offset"] + self._jit(tr)
                else:
                    ev.t = ev.t_plan
            # keep the order (a later step never lands before an earlier one)
            last = -1e9
            for ev in tr.steps:
                if ev.kind == "kick":
                    continue
                if ev.t < last + 0.09 and ev.kind != "start":
                    ev.t = last + 0.09
                last = ev.t
            for ev in tr.steps:
                if ev.kind == "kick":
                    i = tr.steps.index(ev)
                    ev.t = 0.5 * (tr.steps[i - 1].t + tr.steps[i + 1].t)
            # her facing moves by her smoothed lag and offset, not by the per-step jitter: a warp that changes from one
            # step to the next squeezes a turn's keys together (it raised round 2's planned turn rates by up to about
            # 10%; human interventions 10)
            lk = sorted([(ev.t_plan, ev.extra["lag"] + tr.style["offset"]) for ev in tr.steps
                         if ev.conn and ev.kind != "start"])
            lk_t = np.array([x[0] for x in lk]) if lk else np.zeros(1)
            lk_v = np.array([x[1] for x in lk]) if lk else np.zeros(1)
            if len(lk_v) > 2:
                # (smoothed within each stretch between LAG_GAP's gaps, as her running median is: round 27)
                cut_ = [0]
                if LAG_GAP is not None:
                    for i_ in range(1, len(lk_t)):
                        b0_, b1_ = self.grid.beat_at(lk_t[i_ - 1]), self.grid.beat_at(lk_t[i_])
                        if b1_ - b0_ >= LAG_GAP[1] and b0_ >= LAG_GAP[0]:
                            cut_.append(i_)
                cut_.append(len(lk_v))
                lk_v = np.concatenate([np.convolve(np.pad(lk_v[a_:b_], 2, mode="edge"), np.ones(5) / 5, "valid")
                                       if b_ - a_ > 2 else lk_v[a_:b_] for a_, b_ in zip(cut_, cut_[1:])])
            keys = []
            for t, yaw, conn in tr.yk:
                dt = float(np.interp(t, lk_t, lk_v)) if conn else 0.0
                keys.append((t + dt, [yaw]))
            tr.lag_keys = (lk_t, lk_v)
        else:
            for ev in tr.steps:
                ev.t = ev.t_plan
            keys = [(t, [yaw]) for t, yaw, conn in tr.yk]
        tr.yaw = Curve(keys)

    def _lean(self, tr):
        """Lean back (+, degrees) from the connection: counter-leaning in the stretch, into the compression; a
        little forward when walking alone. Sampled at 60 Hz."""
        dt = 1.0 / 60
        t0 = self.sim_t0
        n = int((self.sim_n * self.sim_h) / dt)
        ts = t0 + dt * np.arange(n)
        sim = self.sim
        i = tr.idx
        L = np.zeros(n)
        G = self.cfg["geometry"]
        if tr.role in ("lead", "follow"):
            fi = i if tr.role == "follow" else None
            stretch = np.zeros(n)
            wcon = np.zeros(n)
            si = np.clip(((ts - t0) / self.sim_h).astype(int), 0, self.sim_n - 1)
            if tr.role == "follow":
                d = sim["D"][i, si]
                Nn = sim["N"][i, si]
                w = sim["wc"][i, si]
                stretch = np.where(w > 0, d - Nn, 0.0)
                wcon = w
            else:
                # a lead: the stretch of whoever he holds
                for j, nm in enumerate(sim["names"]):
                    if self.tracks[nm].role != "follow":
                        continue
                    m = sim["partner"][j, si] == i
                    if not m.any():
                        continue
                    d = sim["D"][j, si]
                    Nn = sim["N"][j, si]
                    w = sim["wc"][j, si]
                    stretch = np.where(m & (w > 0), d - Nn, stretch)
                    wcon = np.where(m, w, wcon)
            s = np.clip(stretch / 0.12, -1.2, 1.15)
            ls = tr.style["lean_scale"]
            if tr.role == "follow":
                L = (1.5 + np.where(s > 0, s * (G["lean_stretch_follow"] - 1.5), s * 2.0)) * ls * wcon
            else:
                L = (1.0 + np.where(s > 0, s * (G["lean_stretch_lead"] - 1.0), s * 1.5)) * ls * wcon
            # walking alone: a little forward
            if tr.walks:
                for ta, tb in tr.walks:
                    m = (ts > ta) & (ts < tb)
                    L[m] = np.minimum(L[m], -1.5)
            L = gauss_smooth(L, 0.07 * 60)
        tr.lean_s = Samples(t0, dt, L)
        tr.lean = lambda t, _s=tr.lean_s: np.array([_s(t)])
        tr.stretch_s = Samples(t0, dt, gauss_smooth(np.clip(stretch if tr.role in ("lead", "follow") else
                                                            np.zeros(n), -0.4, 0.4), 3))

    def _fol_lead_dh(self, tr, t):
        """How much taller her lead at t is than she is (m; 0 if none)."""
        ld_ = next((nm for ta, tb, nm in tr.partners if ta <= t + 0.5 < tb), None)
        return float(self.dims[self.tracks[ld_].person]["height"] - self.dims[tr.person]["height"]) if ld_ else 0.0

    def _prev_pattern(self, tr, b0):
        """The pattern a dancer danced into the one starting on beat b0 (ending on it), or None."""
        return next((nm for b_, nm, n_ in tr.patterns if b_ + n_ == b0), None)

    def _fol_feet_pair(self, tr, t, b0=None):
        """Her steps in a whip moved by label for the couple she dances it with at t (`WHIP_FOL_FEET_PAIR`, "lead/follow", or
        "lead/follow@beat" for one of their whips)."""
        ld = next((nm for ta, tb, nm in tr.partners if ta <= t + 0.5 < tb), None)
        return WHIP_FOL_FEET_PAIR.get(f"{ld}/{tr.name}@{b0}", WHIP_FOL_FEET_PAIR.get(f"{ld}/{tr.name}", {}))

    def _follow_dh(self, tr, t):
        """How much taller the lead a follow dances with at t is than she is (m; 0 if none; round 27)."""
        ld = next((nm for ta, tb, nm in tr.partners if ta <= t + 0.5 < tb), None)
        return 0.0 if ld is None else float(self.dims[self.tracks[ld].person]["height"] - self.dims[tr.person]["height"])

    def _partner_dh(self, tr, t):
        """How much taller the lead is than the follow he dances with at t (m; 0 if none)."""
        fo = next((f_ for f_ in self.tracks.values() if f_.role == "follow" and
                   any(nm == tr.name and ta <= t + 0.5 < tb for ta, tb, nm in f_.partners)), None)
        return 0.0 if fo is None else float(self.dims[tr.person]["height"] - self.dims[fo.person]["height"])

    def _j_lead_feet(self, tr, t, b0=None):
        """His steps of the J placed by label (`WHIP_J_LEAD_FEET`), with a couple's own places over them
        (`WHIP_J_LEAD_FEET_PAIR`, by "lead/follow" as they dance the whip at t, or "lead/follow@beat" for one of their
        whips: round 25)."""
        if not WHIP_J_LEAD_FEET_PAIR:
            return WHIP_J_LEAD_FEET
        fo = next((f_.name for f_ in self.tracks.values() if f_.role == "follow" and
                   any(nm == tr.name and ta <= t + 0.5 < tb for ta, tb, nm in f_.partners)), None)
        jf_ = {**WHIP_J_LEAD_FEET, **WHIP_J_LEAD_FEET_PAIR.get(f"{tr.name}/{fo}@{b0}",
                                                              WHIP_J_LEAD_FEET_PAIR.get(f"{tr.name}/{fo}", {}))}
        return {k_: v_ for k_, v_ in jf_.items() if v_ is not None}     # (None: that step as the pattern places it)

    def _feet(self, tr):
        """Each step lands at its time, under or around the CoM where the weight will be, within leg reach; feet stay
        planted between steps; taps and kicks touch or swing without weight; a turning step pivots on the ball."""
        st = tr.style
        dims = self.dims[tr.person]
        evs = sorted([e for e in tr.steps], key=lambda e: e.t)
        wsteps = [e for e in evs if e.kind not in ("tap", "kick")]
        feet = {"L": [], "R": []}
        lastpos = {}
        for k, ev in enumerate(evs):
            if ev.kind == "start":
                t = ev.t
                X = tr.X(t)
                yaw = float(tr.yaw(t)[0])
                side = 1.0 if ev.foot == "L" else -1.0
                pos = X + side * st["stance"] * left_of(yaw)
                fk = FootKey(t, pos, yaw + side * st["turnout"], kind="start", label="start")
                feet[ev.foot].append(fk)
                lastpos[ev.foot] = pos
                continue
            nxt = next((e for e in wsteps if e.t > ev.t + 1e-4), None)
            gap = (nxt.t - ev.t) if nxt is not None else 0.5
            spd = float(np.linalg.norm(tr.Vs(ev.t + 0.1)))
            fast = ev.kind == "walk" or (ev.kind == "step" and spd > 0.3)
            if fast:
                # travelling: the foot lands under where the body will be between 0.4 and 0.5 of the way to the next
                # step, whichever keeps the longer of its two reaches the shortest: forward to it as it lands, and
                # back to it as the next step lands (less the toe-off's help, TOE_HELP leg lengths). Round 6 had 0.4
                # always: on the long steps to 3 and 5 the body was 0.5 to 0.6 m past the foot by the next step, and
                # the trailing leg held the hips down (her lunge in the underarm pass); 0.5 always reached too far
                # forward where she sped up after landing (the whip's walk-in, the extended pass's 5)
                X0_ = tr.X(ev.t)
                X1_ = tr.X(ev.t + gap + 0.1)        # the foot leaves the floor a little after the next step lands
                best_ = None
                for j_ in range(21):
                    tc_ = ev.t + (0.4 + 0.01 * j_) * min(gap, 1.0)
                    Xc_ = tr.X(tc_)
                    cost_ = max(float(np.linalg.norm(Xc_ - X0_)),
                                float(np.linalg.norm(X1_ - Xc_)) - TOE_HELP * dims["leg"])
                    if best_ is None or cost_ < best_[0] - 1e-9:
                        best_ = (cost_, tc_)
                ts_ = best_[1]
            elif ev.kind == "pivot":
                # a turning step lands under the middle of her path while it stands (she travels as she turns; with
                # the tuck turn spread over 4 & 5 the pivot foot on 4 was left 0.5 m behind her hip by 5, human
                # interventions 10)
                ts_ = ev.t + PIVOT_AT * min(gap, 0.8)
                # (round 9: and, like a travelling step, no further on than keeps its reach forward as it lands no
                # longer than its reach back as it leaves: in the whip's turn in closed position the foot on 4 landed
                # 0.41 m ahead of her hip, and the legs' reach dropped her hips 7 cm in a frame)
                X0_ = tr.X(ev.t)
                X1_ = tr.X(ev.t + gap + 0.1)
                best_ = None
                for j_ in range(13):
                    tc_ = ev.t + (0.30 + 0.025 * j_) * min(gap, 0.8)
                    Xc_ = tr.X(tc_)
                    cost_ = max(float(np.linalg.norm(Xc_ - X0_)),
                                float(np.linalg.norm(X1_ - Xc_)) - TOE_HELP * dims["leg"])
                    if best_ is None or cost_ < best_[0] - 1e-9:
                        best_ = (cost_, tc_)
                ts_ = min(ts_, best_[1])
            else:
                al = 0.42 if ev.kind in ("step", "pivot") else 0.25
                ts_ = ev.t + al * min(gap, 0.55)
            X = tr.X(ts_)
            yaw = float(tr.yaw(ts_)[0])
            f, l = fwd_of(yaw), left_of(yaw)
            side = 1.0 if ev.foot == "L" else -1.0
            w = st["stance"]
            kind = ev.kind
            synco = ev.extra.get("synco")
            lift = None
            pitch = 0.0
            off = np.zeros(2)
            if kind == "tap":
                X = tr.X(ev.t)
                off = (SPH_TAP_FWD if ev.pattern == "SPH" else 0.11) * f + side * 0.9 * w * l
                pitch = 14.0
            elif kind == "kick":
                X = tr.X(ev.t)
                off = 0.24 * f + side * 0.5 * w * l
                lift = 0.13
            elif kind == "anchor":
                j = ev.anchor_n
                if synco == "coaster":
                    off = [-0.10 * f + side * 0.7 * w * l, -0.03 * f + side * 0.45 * w * l,
                           0.05 * f + side * 0.7 * w * l][j]
                else:
                    off = [-0.05, -0.015, -0.02][j] * f + side * 0.65 * w * l
                    if synco == "kbc" and j == 1:
                        off = -0.01 * f + side * 0.4 * w * l
                        pitch = 18.0
            elif kind == "pivot":
                off = side * PIVOT_W * w * l
            elif kind == "mark":
                prev = lastpos.get(ev.foot)
                cand = X + side * w * l
                if prev is not None and np.linalg.norm(prev - cand) < 0.07:
                    off = prev - X
                else:
                    off = side * w * l
                lift = 0.018
            else:
                off = side * w * l
            # the counter-lean: in a stretch the feet sit a little ahead of the hips (toward the partner)
            lean = float(tr.lean_s(ts_))
            if lean > 0 and tr.role in ("lead", "follow") and kind not in ("kick",):
                pdir = self._partner_dir(tr, ts_, f)
                off = off + pdir * dims["hips_z"] * math.sin(math.radians(0.85 * lean)) * 0.9
            pos = X + off
            if ev.pattern == "TUCK" and tr.role == "follow" and ev.label == "5" and TUCK_STEP5_UNDER is not None:
                # (a small step under her as it lands, not along her way: she turns on over it, round 16)
                yl_ = float(tr.yaw(ev.t)[0])
                pos = np.asarray(tr.pelvis(ev.t) if hasattr(tr, "sway") else tr.X(ev.t))[:2] + TUCK_STEP5_UNDER[0] * fwd_of(yl_) + \
                    TUCK_STEP5_UNDER[1] * left_of(yl_)
            elif ev.pattern == "WHIP" and tr.role == "lead" and ev.label in self._j_lead_feet(tr, ev.t, ev.b0):
                # (his steps of the J, placed in his own frame against his centre of mass as each lands: his left foot back
                # on 1, a step that reads, and his right foot of 2 forward of it, so his legs don't pass through each other
                # as he leaves the slot; round 21. Per couple where their sizes need another place: round 22)
                jf_ = self._j_lead_feet(tr, ev.t, ev.b0)
                yl_ = float(tr.yaw(ev.t)[0])
                pos = np.asarray(tr.X(ev.t))[:2] + jf_[ev.label][0] * fwd_of(yl_) + jf_[ev.label][1] * left_of(yl_)
            elif ev.pattern == "WHIP" and tr.role == "follow" and WHIP_AFTER_TUCK_FROM is not None and \
                    ev.b0 >= WHIP_AFTER_TUCK_FROM and ev.label in WHIP_AFTER_TUCK_FOL_FEET and \
                    not self._fol_feet_pair(tr, ev.t, ev.b0) and self._prev_pattern(tr, ev.b0) == "TUCK" and \
                    (not WHIP_AFTER_TUCK_TALL or self._fol_lead_dh(tr, ev.t) >= TUCK_TALL_DH_M):
                # (a whip that follows her tuck turn, for every couple: her walk-in step of 2 further to her left; round 25)
                yl_ = float(tr.yaw(ev.t)[0])
                ff_ = WHIP_AFTER_TUCK_FOL_FEET[ev.label]
                pos = pos + ff_[0] * fwd_of(yl_) + ff_[1] * left_of(yl_)
            elif ev.pattern == "WHIP" and tr.role == "follow" and WHIP_AFTER_WHIP_FROM is not None and \
                    ev.b0 >= WHIP_AFTER_WHIP_FROM and ev.label in WHIP_AFTER_WHIP_FOL_FEET and \
                    not self._fol_feet_pair(tr, ev.t, ev.b0) and self._prev_pattern(tr, ev.b0) == "WHIP":
                # (a whip straight after a whip: her walk-in step of 2 shorter; round 26)
                yl_ = float(tr.yaw(ev.t)[0])
                ff_ = WHIP_AFTER_WHIP_FOL_FEET[ev.label]
                if WHIP_AFTER_WHIP_TALL_FEET is not None and ev.label in WHIP_AFTER_WHIP_TALL_FEET and \
                        self._follow_dh(tr, ev.t) >= TUCK_TALL_DH_M:
                    ff_ = WHIP_AFTER_WHIP_TALL_FEET[ev.label]      # (a tall lead's: round 27)
                pos = pos + ff_[0] * fwd_of(yl_) + ff_[1] * left_of(yl_)
            elif ev.pattern == "WHIP" and tr.role == "follow" and WHIP_FOL_FEET_PAIR and \
                    ev.label in self._fol_feet_pair(tr, ev.t, ev.b0):
                # (a couple's own place for one of her steps in the whip, against where the pattern puts it, in her frame as
                # it lands; round 22)
                ff_ = self._fol_feet_pair(tr, ev.t, ev.b0)
                yl_ = float(tr.yaw(ev.t)[0])
                pos = pos + ff_[ev.label][0] * fwd_of(yl_) + ff_[ev.label][1] * left_of(yl_)
            elif ev.pattern == "LSP" and tr.role == "lead" and PASS_LEAD_STEPS is not None and \
                    ev.b0 >= PASS_LEAD_STEPS[0] and ev.label in PASS_LEAD_STEPS[1]:
                # (his step of &3 in a side pass a little to his right: PASS_LEAD_STEPS; round 26)
                yl_ = float(tr.yaw(ev.t)[0])
                pl_ = PASS_LEAD_STEPS[1]
                if PASS_LEAD_STEPS_LATE is not None and ev.b0 >= PASS_LEAD_STEPS_LATE[0]:
                    pl_ = PASS_LEAD_STEPS_LATE[1]      # (round 27)
                pos = pos + pl_[ev.label][0] * fwd_of(yl_) + pl_[ev.label][1] * left_of(yl_)
            elif ev.pattern == "TUCK" and tr.role == "lead" and ev.label in TUCK_LEAD_STEPS_TALL and \
                    self._partner_dh(tr, ev.t) >= TUCK_TALL_DH_M:
                # (a tall lead's shorter step in: his left foot of 4 a little back, clear of her right foot's swing into
                # 5; round 21's step put it 5.4 cm from it in verse 1's tuck at 20; round 22)
                yl_ = float(tr.yaw(ev.t)[0])
                pos = pos + TUCK_LEAD_STEPS_TALL[ev.label][0] * fwd_of(yl_) + TUCK_LEAD_STEPS_TALL[ev.label][1] * left_of(yl_)
            elif ev.pattern == "TUCK" and tr.role == "follow" and (tr.name, int(round(ev.b0))) in TUCK_MODEL_ON and ev.label in TUCK_MODEL_STEPS:
                # (stage 3v: the model's tuck: her left ball of 4 under her centre (round 4: the pivot turns about the ball, FOOT_BALL_M ahead of the
                # foot's reference point, and without the stance's sideways share: the ball, not the reference, under her centre), her step of 5
                # under where her centre goes)
                yl_ = float(tr.yaw(ev.t)[0])
                if kind == "pivot":
                    pos = np.asarray(X)[:2] - FOOT_BALL_M * fwd_of(yl_ + side * st["turnout"])
                pos = pos + TUCK_MODEL_STEPS[ev.label][0] * fwd_of(yl_) + TUCK_MODEL_STEPS[ev.label][1] * left_of(yl_)
                if kind == "pivot":
                    # (round 5: kept here through the feet passes, which moved it 5.4 cm (keeping her free foot apart from it))
                    self.__dict__.setdefault("_tuck_pin", {})[(tr.name, ev.foot, round(float(ev.t), 4))] = np.array(pos[:2], float)
            elif ev.pattern == "TUCK" and tr.role == "follow" and ev.label in TUCK_STEPS:
                yl_ = float(tr.yaw(ev.t)[0])
                ld_ = next((nm for ta, tb, nm in tr.partners if ta <= ev.t + 0.5 < tb), None)
                dh_ = float(self.dims[self.tracks[ld_].person]["height"] - self.dims[tr.person]["height"]) if ld_ else 0.0
                ts_ = TUCK_STEPS_TALL if (ev.label in TUCK_STEPS_TALL and dh_ >= TUCK_TALL_DH_M) else TUCK_STEPS
                pos = pos + ts_[ev.label][0] * fwd_of(yl_) + ts_[ev.label][1] * left_of(yl_)
            fy = yaw + side * st["turnout"] * (0.5 if kind == "walk" else 1.0)
            fk = FootKey(ev.t, pos, fy, pitch=pitch, kind=kind, label=ev.label, lift=lift)
            fk.t_nom = ev.t_nom
            fk.fast = fast if ev.kind not in ("start",) else False
            fk.role = tr.role
            fk.plan_t = ev.t_plan
            if kind == "pivot":
                fk.pivot = True
                fk.yaw_rel = side * st["turnout"]
            feet[ev.foot].append(fk)
            lastpos[ev.foot] = pos
        # any foot whose body turns a lot while it stands pivots
        for f, ks in feet.items():
            for i, k in enumerate(ks):
                t_end = ks[i + 1].t if i + 1 < len(ks) else k.t + 0.5
                if k.kind in ("step", "anchor", "walk") and abs(float(tr.yaw(t_end)[0]) - float(tr.yaw(k.t)[0])) > 50:
                    k.pivot = True
                    k.yaw_rel = k.yaw - float(tr.yaw(k.t)[0])
        # toe-off: a standing foot whose next step travels (TOE_STRIDE m or more) lifts its heel as the body goes on
        for f, ks in feet.items():
            for i, k in enumerate(ks[:-1]):
                n = ks[i + 1]
                if k.kind not in ("tap", "kick") and n.kind not in ("tap", "kick") and \
                        float(np.linalg.norm(n.pos - k.pos)) >= TOE_STRIDE:
                    k.toe = True
        tr.leg = dims["leg"]
        tr.feet = feet
        tr._ft = {f: np.array([k.t for k in ks]) for f, ks in feet.items()}
        # lift-off times: after the other foot's last weight step before this one
        allk = sorted([(k.t, f, k) for f in ("L", "R") for k in feet[f]], key=lambda x: x[0])
        for f in ("L", "R"):
            ks = feet[f]
            for i, k in enumerate(ks):
                if i == 0:
                    k.t_off = k.t
                    continue
                prev = ks[i - 1]
                if prev.kind == "kick":
                    k.t_off = prev.t
                    continue
                other = [t for t, ff, kk in allk if ff != f and kk.kind not in ("tap", "kick") and t < k.t - 1e-6]
                base = max([prev.t] + [t for t in other if t > prev.t - 1e-6])
                gap = k.t - base
                k.t_off = base + min(0.22 * gap, 0.12)
                if TAP_REST_BEATS is not None and prev.kind == "tap" and \
                        self.grid.beat_at(k.t) - self.grid.beat_at(prev.t) > TAP_REST_BEATS:
                    # (a held tap: the foot rests until a beat before its step; round 27)
                    b_rest_ = self.T(self.grid.beat_at(k.t) - 1.0)
                    k.t_off = max(k.t_off, b_rest_ + min(0.22 * (k.t - b_rest_), 0.12))
                if SPH_TAP_LIFT_S is not None and k.kind == "tap" and \
                        any(n_ == "SPH" and self.T(b_ + 3.5) <= k.t <= self.T(b_ + 5.0) for b_, n_, _l in tr.patterns):
                    k.t_off = min(k.t_off, base + SPH_TAP_LIFT_S)     # (the held push's tap: round 27)
                if k.kind == "walk" or getattr(k, "fast", False):
                    k.t_off = base + min(0.08 * gap, 0.04)
                if k.kind == "kick":
                    k.t_off = base + min(0.15 * gap, 0.06)
                    if PASS_LIFT_EARLY is not None and tr.role == "follow" and \
                            any(n_ in ("LSP", "UAP") and b_ >= PASS_LIFT_EARLY[0] and self.T(b_ + 3.5) <= k.t <= self.T(b_ + 6.0)
                                for b_, n_, _l in tr.patterns):
                        # (her kick after a pass's 5 lifts a little before her 5 lands, where the 5 lands far from that foot:
                        # PASS_LIFT_EARLY; round 28)
                        k5_ = next((kk for t_, ff, kk in allk if ff != f and abs(t_ - base) < 1e-6), None)
                        if k5_ is not None and float(np.linalg.norm(k5_.pos - prev.pos)) > PASS_LIFT_EARLY[1]:
                            k.t_off = min(k.t_off, base - PASS_LIFT_EARLY[2])
                # a long step isn't squeezed into a few frames when the other foot lands late (round 13: 54 cm in 3.6
                # frames on a whip's 4, peaking at 6.7 m/s): it lifts as the other foot comes down
                # (a swing during a turn lifts as the other foot takes the weight: left planted, the body turned on over it
                # and the legs crossed)
                # (not in the whip's closed turn, where each right foot is placed between the partner's and carried away
                # it runs into them)
                # (her left foot in the turn itself is not one of those: it stands outside his, and goes round with her;
                # round 14. On her way out it is his foot it would run into)
                k.in_whip = any(n_ == "WHIP" and self.T(b_ + 0.6) <= k.t <= self.T(b_ + 7.0) for b_, n_, _l in tr.patterns)
                in_whip_ = any(n_ == "WHIP" and self.T(b_ + 0.6) <= k.t <= self.T(b_ + 7.0) and
                               not (tr.role == "follow" and f == "L" and k.t <= self.T(b_ + 4.3))
                               for b_, n_, _l in tr.patterns)
                if not in_whip_ and k.kind not in ("tap", "kick") and \
                        abs(float(tr.yaw(k.t)[0]) - float(tr.yaw(k.t_off)[0])) > TURN_CARRY_FROM:
                    k.t_off = min(k.t_off, base + min(0.05 * gap, 0.03))
                    k.carry = smoother((abs(float(tr.yaw(k.t)[0]) - float(tr.yaw(k.t_off)[0])) - TURN_CARRY_FROM) /
                                       TURN_CARRY_SPAN)
                    if any(n_ == "TUCK" and self.T(b_ + 2.5) <= k.t <= self.T(b_ + 6.0) for b_, n_, _l in tr.patterns):
                        # (in the tuck turn her left foot leaves the pivot of 4 a third of a metre behind her: taken up over
                        # the first third of its swing, it flicked in at 5 to 6.5 m/s; round 15)
                        k.carry_ease = TURN_CARRY_EASE_TUCK
                if PASS_ANCHOR_LIFT is not None and tr.role == "follow" and k.label in PASS_ANCHOR_LIFT[1] and \
                        any(n_ in ("LSP", "UAP") and b_ >= PASS_ANCHOR_LIFT[0] and self.T(b_ + 3.5) <= k.t <= self.T(b_ + 6.0)
                            for b_, n_, _l in tr.patterns):
                    # (as soon as her 5 has landed: PASS_ANCHOR_LIFT; round 26)
                    k.t_off = min(k.t_off, base + min(0.05 * gap, 0.03))
                    if PASS_LIFT_EARLY is not None and any(n_ in ("LSP", "UAP") and b_ >= PASS_LIFT_EARLY[0] and
                                                           self.T(b_ + 3.5) <= k.t <= self.T(b_ + 6.0)
                                                           for b_, n_, _l in tr.patterns):
                        # (and a little before it lands where her 5 lands far from it: PASS_LIFT_EARLY; round 28)
                        k5_ = next((kk for t_, ff, kk in allk if ff != f and abs(t_ - base) < 1e-6), None)
                        if k5_ is not None and float(np.linalg.norm(k5_.pos - prev.pos)) > PASS_LIFT_EARLY[1]:
                            k.t_off = min(k.t_off, base - PASS_LIFT_EARLY[2])
                k.t_off0 = k.t_off
                if k.kind not in ("tap", "kick") and float(np.linalg.norm(k.pos - prev.pos)) >= STEP_LONG_M:
                    # (at least long enough for its length at STEP_SWING_PEAK, a smooth step peaking at 1.5 x its mean)
                    d_ = float(np.linalg.norm(k.pos - prev.pos))
                    k.t_off = max(min(k.t_off, k.t - max(STEP_SWING_MIN_S, STEP_SWING_FACTOR * d_ / STEP_SWING_PEAK)), prev.t + 0.01)
        tr.dips = sorted(k.t for f in ("L", "R") for k in feet[f] if k.kind not in ("tap", "kick", "start"))

    def _partner_dir(self, tr, t, f):
        i = tr.idx
        si = int(np.clip((t - self.sim_t0) / self.sim_h, 0, self.sim_n - 1))
        sim = self.sim
        if tr.role == "follow":
            j = sim["partner"][i, si]
        else:
            js = [k for k, nm in enumerate(sim["names"]) if self.tracks[nm].role == "follow" and
                  sim["partner"][k, si] == i]
            j = js[0] if js else -1
        if j is None or j < 0:
            return f
        d = sim["X"][j, si] - sim["X"][i, si]
        nn = float(np.linalg.norm(d))
        return d / nn if nn > 1e-6 else f

    def _sway(self, tr):
        """The hips over the standing foot: a weight curve (0 = right, 1 = left) moving after each weight step, the
        pelvis shifted sideways toward the standing foot by the dancer's hip action; sampled at 60 Hz."""
        keys = []
        for f in ("L", "R"):
            for k in tr.feet[f]:
                if k.kind in ("tap", "kick"):
                    continue
                keys.append((k.t, 1.0 if f == "L" else 0.0, k.kind))
        keys.sort()
        wk = Curve()
        for t, v, kind in keys:
            if kind == "start":
                wk.add(t, [0.5])
            else:
                wk.add(t + 0.02, [1.0 - v])
                wk.add(t + 0.22, [v])
        dt = 1.0 / 60
        t0 = self.sim_t0
        n = int((self.sim_n * self.sim_h) / dt)
        ts = t0 + dt * np.arange(n)
        w = wk.sample(ts)[:, 0] if wk.k else np.full(n, 0.5)
        out = np.zeros((n, 2))
        hip = tr.style["hip"]
        tw = np.zeros(n)
        for j, t in enumerate(ts[::3]):
            jj = j * 3
            X = tr.X(t)
            pL = tr.foot_at("L", t)[0]
            pR = tr.foot_at("R", t)[0]
            yaw = float(tr.yaw(t)[0])
            l = left_of(yaw)
            sup = w[jj] * pL + (1 - w[jj]) * pR
            off = float(np.dot(sup - X, l))
            out[jj:jj + 3] = hip * np.clip(off, -0.12, 0.12) * l
            tw[jj:jj + 3] = (2 * w[jj] - 1)
        # (no faster than SWAY_VMAX: on a pass's long step on 4 the support foot is half a metre along her path, across her
        # facing as she turns, and the hips swung that way at up to 1.8 m/s on top of her travel, so her hips lurched and
        # her raised hand moved 1.8 m/s against them; round 15)
        if tr.role == "follow" and TUCK_MODEL_ON:
            # (stage 3v round 6: no sway through the push model's spin: her pivot ball is under her centre, and the sway toward the foot's
            # reference point (7 cm behind the ball) took her hips 5-6 cm off it)
            for pb0, pname, _pn in tr.patterns:
                if pname == "TUCK" and (tr.name, int(round(pb0))) in TUCK_MODEL_ON:
                    ta_, tb_ = self.T(pb0 + TUCK_MODEL_BRAKE[0] - 1), self.T(pb0 + TUCK_MODEL_BRAKE[1] - 1)
                    r_ = 0.25 * (self.T(pb0 + 1) - self.T(pb0))
                    g_ = np.minimum(np.clip((ts - (ta_ - r_)) / r_, 0, 1), np.clip(((tb_ + r_) - ts) / r_, 0, 1))
                    g_ = g_ * g_ * (3 - 2 * g_)
                    out = out * (1.0 - g_)[:, None]
        if PASS_LEAD_SWAY_FROM is not None and tr.role == "lead":
            # (his sway held back while he steps out of the slot in a side pass: PASS_LEAD_SWAY; round 26)
            a_, b_, f_ = PASS_LEAD_SWAY
            for pb0, pname, _pn in tr.patterns:
                if pname in ("LSP", "XLSP") and pb0 >= PASS_LEAD_SWAY_FROM:
                    ta_, tb_ = self.T(pb0 + a_ - 1), self.T(pb0 + b_ - 1)
                    r_ = 0.25 * (self.T(pb0 + 1) - self.T(pb0))
                    g_ = np.minimum(np.clip((ts - (ta_ - r_)) / r_, 0, 1), np.clip(((tb_ + r_) - ts) / r_, 0, 1))
                    g_ = g_ * g_ * (3 - 2 * g_)
                    out = out * (1.0 - (1.0 - f_) * g_)[:, None]
        if SPH_SWAY is not None:
            # (both dancers' sway held back through the held sugar push's reel and hold: SPH_SWAY; round 27)
            a_, b_, f_ = SPH_SWAY
            for pb0, pname, _pn in tr.patterns:
                if pname == "SPH":
                    ta_, tb_ = self.T(pb0 + a_ - 1), self.T(pb0 + b_ - 1)
                    r_ = 0.25 * (self.T(pb0 + 1) - self.T(pb0))
                    g_ = np.minimum(np.clip((ts - (ta_ - r_)) / r_, 0, 1), np.clip(((tb_ + r_) - ts) / r_, 0, 1))
                    g_ = g_ * g_ * (3 - 2 * g_)
                    out = out * (1.0 - (1.0 - f_) * g_)[:, None]
        out = 0.5 * (slew_limit(out, SWAY_VMAX * dt) + slew_limit(out[::-1], SWAY_VMAX * dt)[::-1])
        out = gauss_smooth(out, 2.0)
        tr.sway = Samples(t0, dt, out)
        tr.twist = Samples(t0, dt, gauss_smooth(tw, 3.0) * tr.style["twist"])
        tr.weight = Samples(t0, dt, w)

    # queries ---------------------------------------------------------------
    def links_at(self, t):
        return [L for L in self.links if L.w(t)[0] > 1e-3]

    def partner_at(self, name, t):
        best = None
        for L in self.links:
            if L.lead == name or L.follow == name:
                w = float(L.w(t)[0])
                if w > 1e-3:
                    best = L.follow if L.lead == name else L.lead
        return best

    def look_at(self, tr, t):
        cur = None
        for tt, kind, data in sorted(tr.look, key=lambda x: x[0]):
            if tt <= t:
                cur = (kind, data)
        return cur

    def arm_style_at(self, tr, t):
        """(style, amount 0..1, ease 0..1) of the free arm's styling at time t: eased in and out over a second each
        (minimum jerk), so the arm is never hurried (human interventions 12)."""
        for ta, tb, style, amt in tr.arm_style:
            if ta - 0.5 <= t <= tb + 0.5:
                e = smoother((t - ta + 0.5) / 1.0) * smoother((tb + 0.5 - t) / 1.0)
                if e > 0:
                    return style, float(amt), float(e)
        return None, 0.0, 0.0

    def stretch_at(self, follow, t):
        """Partner distance minus the pairing's rest distance (m; + stretch, - compression) for a connected follow."""
        tr = self.tracks[follow]
        si = int(np.clip((t - self.sim_t0) / self.sim_h, 0, self.sim_n - 1))
        if self.sim["wc"][tr.idx, si] <= 0:
            return 0.0
        return float(self.sim["D"][tr.idx, si] - self.sim["N"][tr.idx, si])


def default_cfg():
    return load_json("config/dance.json")


if __name__ == "__main__":
    import sys
    cfg = default_cfg()
    P = Plan(cfg, verbose=True)
    print("\n".join(P.log))
    for c in P.couples:
        print(c.lane, [(b, s) for b, s in c.seq])
