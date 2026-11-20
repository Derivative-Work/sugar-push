"""M3 dance rig, part 1: the choreography on the beat grid (pure Python and numpy: no bpy, so it runs and is tested
outside Blender too). blender/dance_body.py poses the library rigs from what this produces; blender/dance.py is the
API and the CLI.

What it makes: for every dancer, foot events (each step lands on a beat or a swung "&"), pelvis, heading, lean and
look keys, and for every couple the hand connections (weight 0..1 per hand pair, a raise for the underarm turn).
Everything is in config/world.json's frame: floor z = 0, slots along X centred on x = 0 at each lane's y.
Times are song times from timing/timing_map.json (smoothed beats; the tempo drifts from about 92 to 89 bpm, so
counts are always looked up on the beat times, never on a fixed frame step). Count 1 is the chorus's "One"
(bar 19.1, 47.88 s); "&" sits at config swing (fraction of the beat, about two thirds).

The couple frame: origin O at the lead's home, u along the slot from the lead toward the follow (+X or -X), v = z x u
(the lead's left as he faces her). Pattern tables give each step's body-centre position (a along u, b along v), its
facing relative to u (degrees, counter-clockwise from above), the foot and the count; the foot lands at the centre
plus or minus half a stance width across the facing.

Patterns (6 counts, West Coast Swing as taught; follow starts on her right foot, lead on his left):
- SP  sugar push: follow walks 1, 2 toward him, taps on 3 (compression, "sugar"), steps back on 4 ("push"),
      anchors 5&6 at her end; lead rocks back on 1, replaces on 2, taps on 3 (receives), steps on 4 (sends),
      anchors 5&6. Two hands.
- LSP left side pass: she walks past his left side to the other end, both turning half a turn counter-clockwise;
      he steps out of the slot to his right on 2 and back in on 4. One hand (his left, her right).
- UAP underarm (right side) pass: she passes his right side turning clockwise under his raised left hand; he steps
      out to his left on 2-3 and back in on 4.
The verse fills the time before each "Rotate!" with a starter (in-place weight changes) and whole patterns ending in
the anchor on the beat before the call's beat (the release beat: the last beat at or before the call); from the
release beat every follow lets go, walks one lane toward -Y on the beat (six steps) and joins the next lead; the
follow at the -Y end walks round the +X end of the slots to the +Y end. Couples start
again on their own beat (the main couple at config "main_restart_beat", the others offset), so the floor is not in
unison. Randomness: config/seeds.json main 41 through named streams (rng() below, the same formula as
blender/ep/gb.py's rng: gb.py itself reads config/look.json, which this project doesn't have).
"""
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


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
        # outside the tracked bars: extrapolate from bar 19.1
        ref = int(np.nonzero((self.bar == 19) & (self.bib == 1))[0][0])
        return ref + (bar - 19) * 4 + (beat - 1)

    def beat_at(self, t):
        """Fractional beat index at song time t."""
        i = int(np.searchsorted(self.t, t)) - 1
        i = max(0, min(i, len(self.t) - 2))
        return i + (t - self.t[i]) / (self.t[i + 1] - self.t[i])

    def beat_dur(self, b):
        return self.time(b + 1) - self.time(b)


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


def left_of(yaw):
    r = math.radians(yaw)
    return np.array([-math.sin(r), math.cos(r)])


def smooth(s):
    s = min(max(s, 0.0), 1.0)
    return s * s * (3 - 2 * s)


def smoother(s):
    s = min(max(s, 0.0), 1.0)
    return s * s * s * (s * (6 * s - 15) + 10)


class Curve:
    """Piecewise cubic Hermite through (t, value) keys (values: floats or arrays), tangents from the neighbours
    (Catmull-Rom on uneven times), flat at the ends; held outside."""

    def __init__(self, keys=None):
        self.k = []
        for t, v in keys or []:
            self.add(t, v)
        self._ready = False

    def add(self, t, v):
        self.k.append((float(t), np.array(v, float)))
        self._ready = False

    def _prep(self):
        self.k.sort(key=lambda kv: kv[0])
        # merge keys closer than 1 ms (the later wins)
        out = []
        for t, v in self.k:
            if out and t - out[-1][0] < 1e-3:
                out[-1] = (t, v)
            else:
                out.append((t, v))
        self.k = out
        self.T = np.array([t for t, _ in out])
        n = len(out)
        self.M = []
        for i in range(n):
            if 0 < i < n - 1:
                m = (out[i + 1][1] - out[i - 1][1]) / (out[i + 1][0] - out[i - 1][0])
                # keep monotone between flat neighbours (no overshoot when a value holds)
                d0 = out[i][1] - out[i - 1][1]
                d1 = out[i + 1][1] - out[i][1]
                m = np.where(d0 * d1 <= 0, 0.0, m)
            else:
                m = np.zeros_like(out[i][1])
            self.M.append(m)
        self._ready = True

    def __call__(self, t):
        if not self._ready:
            self._prep()
        k = self.k
        if not k:
            raise ValueError("empty curve")
        if t <= k[0][0]:
            return k[0][1].copy()
        if t >= k[-1][0]:
            return k[-1][1].copy()
        i = int(np.searchsorted(self.T, t)) - 1
        t0, p0 = k[i]
        t1, p1 = k[i + 1]
        h = t1 - t0
        s = (t - t0) / h
        h00, h10, h01, h11 = 2 * s ** 3 - 3 * s ** 2 + 1, s ** 3 - 2 * s ** 2 + s, -2 * s ** 3 + 3 * s ** 2, s ** 3 - s ** 2
        return h00 * p0 + h10 * h * self.M[i] + h01 * p1 + h11 * h * self.M[i + 1]


# ---------------------------------------------------------------- tracks

LAND_EARLY = 0.5 / 30      # a foot lands half a frame before its count, so the frame nearest the count shows it


class FootKey:
    __slots__ = ("t", "pos", "yaw", "pitch", "kind", "label", "lift", "t_off")

    def __init__(self, t, pos, yaw, pitch=0.0, kind="step", label="", lift=None):
        self.t, self.pos, self.yaw, self.pitch = float(t), np.array(pos, float), float(yaw), float(pitch)
        self.kind, self.label, self.lift = kind, label, lift
        self.t_off = None


class Track:
    """One dancer's plan."""

    def __init__(self, name, role, person, style):
        self.name, self.role, self.person, self.style = name, role, person, style
        self.feet = {"L": [], "R": []}
        self.extra_pelvis = []        # (t, offset xy, weight) explicit pelvis keys (taps, compression)
        self.yaw = Curve()
        self.lean = Curve([(-1e9, [0.0])])
        self.dips = []                # times of weight steps (a small knee dip after each)
        self.look = []                # (t, kind, data): 'partner' name | 'point' xy | 'dir' yaw
        self.arm_style = []           # (t, side, style) free-arm style changes
        self.raise_r = Curve([(-1e9, [0.0])])   # the instructor's raised right hand (0..1)
        self.weight_foot = None
        self.events = []              # (t, label) for logging
        self.patterns = []            # (start beat, pattern) for labels

    # feet ----------------------------------------------------------------
    def last(self, foot):
        return self.feet[foot][-1] if self.feet[foot] else None

    def foot_pos(self, foot):
        k = self.last(foot)
        return k.pos.copy()

    def step(self, foot, t, pos, yaw, kind="step", label="", pitch=None, lift=None):
        if pitch is None:
            pitch = 14.0 if kind == "tap" else 0.0
        fk = FootKey(t, pos, yaw, pitch, kind, label, lift)
        self.feet[foot].append(fk)
        if kind in ("step", "mark"):
            self.weight_foot = foot
            self.dips.append(t)
        return fk

    def set_yaw(self, t, yaw):
        # unwrap against the previous key
        if self.yaw.k:
            prev = sorted(self.yaw.k, key=lambda kv: kv[0])[-1][1][0]
            while yaw - prev > 180:
                yaw -= 360
            while yaw - prev < -180:
                yaw += 360
        self.yaw.add(t, [yaw])
        return yaw

    def cur_yaw(self):
        return float(sorted(self.yaw.k, key=lambda kv: kv[0])[-1][1][0])

    # build the per-time functions ---------------------------------------
    def finish(self, grid):
        """Lift-off times and the pelvis curve, once every step is in."""
        allk = sorted([(k.t, f, k) for f in ("L", "R") for k in self.feet[f]], key=lambda x: x[0])
        for f in ("L", "R"):
            ks = self.feet[f]
            for i, k in enumerate(ks):
                if i == 0:
                    k.t_off = k.t
                    continue
                prev = ks[i - 1].t
                other = [t for t, ff, kk in allk if ff != f and kk.kind in ("step", "mark") and t < k.t - 1e-6]
                base = max([prev] + [t for t in other if t > prev - 1e-6])
                gap = k.t - base
                k.t_off = base + min(0.22 * gap, 0.12)
                if k.kind == "hold":
                    k.t_off = k.t
        # pelvis: over the weight foot soon after each weight step, between the feet at the change
        P = Curve()
        wk = [(t, f, k) for t, f, k in allk if k.kind in ("step", "mark", "start")]
        for i, (t, f, k) in enumerate(wk):
            o = "R" if f == "L" else "L"
            op = self.foot_at(o, t + 1e-4)[0]
            sp = k.pos
            nxt = wk[i + 1][0] if i + 1 < len(wk) else t + 0.6
            share = self.style.get("weight_share", 0.78)
            if k.kind == "start":
                share = 0.5
            tk = t + min(0.3 * (nxt - t), 0.25)
            P.add(tk, share * sp + (1 - share) * op)
        for t, off, w in self.extra_pelvis:
            sup = self.weight_foot_at(t)
            o = "R" if sup == "L" else "L"
            sp = self.foot_at(sup, t)[0]
            op = self.foot_at(o, t)[0]
            P.add(t, w * sp + (1 - w) * op + np.asarray(off))
        self.pelvis = P
        self.dips = sorted(self.dips)

    def weight_foot_at(self, t):
        best, bt = "L", -1e18
        for f in ("L", "R"):
            for k in self.feet[f]:
                if k.kind in ("step", "mark", "start") and bt < k.t <= t:
                    best, bt = f, k.t
        return best

    def foot_at(self, foot, t):
        """(floor reference point xy, yaw, pitch, lift height, planted, key) of one foot at time t."""
        ks = self.feet[foot]
        i = 0
        while i + 1 < len(ks) and ks[i + 1].t - LAND_EARLY <= t:
            i += 1
        k = ks[i]
        if i + 1 >= len(ks) or t < ks[i + 1].t_off or ks[i + 1].kind == "hold":
            return k.pos.copy(), k.yaw, k.pitch, 0.0, True, k
        n = ks[i + 1]
        t_land = n.t - LAND_EARLY
        if t >= t_land:
            return n.pos.copy(), n.yaw, n.pitch, 0.0, True, n
        s = (t - n.t_off) / max(t_land - n.t_off, 1e-6)
        ss = smooth(s)
        d = np.linalg.norm(n.pos - k.pos)
        lift = n.lift if n.lift is not None else min(0.065, max(0.018, 0.2 * d + 0.012))
        if n.kind == "tap":
            lift = min(lift, 0.035)
        pos = k.pos + (n.pos - k.pos) * ss
        dy = n.yaw - k.yaw
        while dy > 180:
            dy -= 360
        while dy < -180:
            dy += 360
        yaw = k.yaw + dy * ss
        pitch = k.pitch + (n.pitch - k.pitch) * ss + 10.0 * math.sin(math.pi * s) * (1 if d > 0.12 else 0.4)
        h = lift * math.sin(math.pi * s) ** 0.9
        return pos, yaw, pitch, h, False, n

    def dip_at(self, t, amp, tau):
        """Knee dip after each weight step: a bump peaking about tau after the landing."""
        z = 0.0
        i = int(np.searchsorted(self.dips, t - 4 * tau))
        for td in self.dips[max(0, i - 1):i + 6]:
            x = (t - td) / tau
            if -0.5 < x < 3.0:
                z += amp * max(0.0, x + 0.5) * math.exp(-(x + 0.5)) / 0.37 * 0.37
        return min(z, amp * 1.4)


# ---------------------------------------------------------------- pattern tables
# (count, foot, a, b, facing rel deg, kind). a, b in the couple frame of the pattern's start; the lead's home a = 0,
# the follow's anchor a = A, her compression centre a = C. For the passes "F" stands for her final anchor centre,
# 0.15 - A (the lead's home moves 0.15 along u and the frame turns round). Counts: "1".."6", "&5" = the & after 5,
# "&3" = the & after 3.

def sp_lead(A, C):
    return [("1", "L", -0.16, 0, 0, "step"), ("2", "R", 0.0, 0, 0, "step"), ("3", "L", 0.07, 0, 0, "tap"),
            ("4", "L", 0.03, 0, 0, "step"), ("5", "R", -0.07, 0, 0, "step"), ("&5", "L", -0.01, 0, 0, "step"),
            ("6", "R", -0.03, 0, 0, "step")]


def sp_follow(A, C):
    return [("1", "R", (A + C) / 2 + 0.02, 0, 180, "step"), ("2", "L", C, 0, 180, "step"),
            ("3", "R", C - 0.08, 0, 180, "tap"), ("4", "R", C + 0.55 * (A - C), 0, 180, "step"),
            ("5", "L", A + 0.05, 0, 180, "step"), ("&5", "R", A - 0.03, 0, 180, "step"), ("6", "L", A, 0, 180, "step")]


PASS_SHIFT = 0.15


def lsp_lead(A, C):
    s = PASS_SHIFT
    return [("1", "L", -0.16, 0.0, 0, "step"), ("2", "R", -0.04, -0.42, 30, "step"),
            ("3", "L", 0.05, -0.41, 90, "step"), ("&3", "R", 0.10, -0.24, 135, "step"),
            ("4", "L", 0.12, -0.06, 180, "step"),
            ("5", "R", s + 0.06, 0, 180, "step"), ("&5", "L", s + 0.0, 0, 180, "step"), ("6", "R", s + 0.02, 0, 180, "step")]


def lsp_follow(A, C):
    F = PASS_SHIFT - A
    return [("1", "R", A - 0.22, 0.04, 180, "step"), ("2", "L", A - 0.44, 0.13, 180, "step"),
            ("3", "R", -0.03, 0.22, 235, "step"), ("&3", "L", -0.26, 0.15, 300, "step"),
            ("4", "R", F + 0.20, 0.04, 360, "step"),
            ("5", "L", F - 0.05, 0, 360, "step"), ("&5", "R", F + 0.03, 0, 360, "step"), ("6", "L", F, 0, 360, "step")]


def uap_lead(A, C):
    s = PASS_SHIFT
    return [("1", "L", -0.16, 0.0, 0, "step"), ("2", "R", 0.0, 0.24, -35, "step"),
            ("3", "L", 0.05, 0.43, -85, "step"), ("&3", "R", 0.10, 0.28, -135, "step"),
            ("4", "L", 0.12, 0.06, -180, "step"),
            ("5", "R", s + 0.06, 0, -180, "step"), ("&5", "L", s + 0.0, 0, -180, "step"), ("6", "R", s + 0.02, 0, -180, "step")]


def uap_follow(A, C):
    F = PASS_SHIFT - A
    return [("1", "R", A - 0.22, -0.03, 180, "step"), ("2", "L", A - 0.44, -0.10, 180, "step"),
            ("3", "R", -0.03, -0.19, 120, "step"), ("&3", "L", -0.26, -0.13, 60, "step"),
            ("4", "R", F + 0.20, -0.03, 0, "step"),
            ("5", "L", F - 0.05, 0, 0, "step"), ("&5", "R", F + 0.03, 0, 0, "step"), ("6", "L", F, 0, 0, "step")]


PATTERNS = {"SP": (sp_lead, sp_follow, False), "LSP": (lsp_lead, lsp_follow, True), "UAP": (uap_lead, uap_follow, True)}
NAMES = {"SP": "sugar push", "LSP": "left side pass", "UAP": "underarm pass"}

# lean back (+, degrees) per count: the stretch at the anchor, the follow into the compression
LEAN = {"lead": {"1": 2.5, "2": 0.5, "3": 1.0, "&3": 0.5, "4": 0.0, "5": 2.5, "&5": 3.0, "6": 3.0},
        "follow": {"1": 0.0, "2": -1.0, "3": -2.5, "&3": -1.0, "4": 1.5, "5": 3.0, "&5": 3.5, "6": 4.0}}


def count_beat(b0, label, swing):
    """Beat index (float) of a pattern count: "1".."6" at b0 .. b0+5, "&n" at the swung & after count n."""
    if label.startswith("&"):
        return b0 + int(label[1:]) - 1 + swing
    return b0 + int(label) - 1


# ---------------------------------------------------------------- the planner

class Link:
    """A hand pair between a lead and a follow: lead side ("Left"/"Right") to follow side; weight keys 0..1; raise
    keys (the underarm turn: 1 = over her head)."""

    def __init__(self, lead, lside, follow, fside):
        self.lead, self.lside, self.follow, self.fside = lead, lside, follow, fside
        self.w = Curve([(-1e9, [0.0])])
        self.r = Curve([(-1e9, [0.0])])
        self.on = []                  # (t0, t1) fully connected spans, for the checks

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
        self.A, self.C, self.h = distances(dims[lead.person], dims[follow.person], cfg)
        self.links = {}

    @property
    def v(self):
        return np.array([-self.u[1], self.u[0]])

    def world(self, a, b):
        return self.O + a * self.u + b * self.v


def distances(dl, df, cfg):
    """Anchor (A) and compression (C) distances between the pelvises and the connection height h for one pairing,
    from the two rigs' sizes: at the anchor both arms reach about `anchor_ext` of their length at height h with
    the lean back; at the compression the hands are close in."""
    g = cfg["geometry"]
    h = 0.5 * (dl["hips_z"] + df["hips_z"]) + g["conn_above_hips"]
    e = g["anchor_ext"]
    r = 0.0
    for d, lean in ((dl, LEAN["lead"]["6"]), (df, LEAN["follow"]["6"])):
        dz = d["shoulder_z"] - g["knee_drop"] - h
        reach = math.sqrt(max((e * d["arm"]) ** 2 - dz ** 2, 0.01))
        back = (d["shoulder_z"] - d["hips_z"]) * math.sin(math.radians(lean))
        r += reach - back
    A = r
    C = min(max(g["comp_frac"] * A, g["comp_min"]), g["comp_max"])
    return A, C, h


DEFAULT_DIMS = {"hips_z": 1.0, "shoulder_z": 1.42, "arm": 0.56, "height": 1.75}


class Plan:
    """The whole floor from the dancers' first count to end_beat."""

    def __init__(self, cfg, grid=None, world=None, dims=None, end_beat=None):
        self.cfg = cfg
        self.grid = grid or Grid(swing=cfg["swing"])
        self.world = world or load_json("config/world.json")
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
        sw = cfg["swing"]
        self.sw = sw
        styles = rng("m3_dance_style")
        for i, p in enumerate(cast["leads_by_lane"]):
            self.tracks[f"lead{i}"] = Track(f"lead{i}", "lead", p, self._style(styles, "lead"))
        for i, p in enumerate(cast["follows_by_lane"]):
            self.tracks[f"follow{i}"] = Track(f"follow{i}", "follow", p, self._style(styles, "follow"))
        self.tracks["instructor"] = Track("instructor", "instructor", cast["instructor"], self._style(styles, "lead"))
        self.main_follow = f"follow{cfg['main_lane_start']}"
        self.start_b = g.index(cfg["dance_start_bar"], 1)
        self.end_b = end_beat if end_beat is not None else g.index(31, 1)
        self.rotations = self._rotation_beats()
        self._build()

    def _style(self, r, role):
        u = [float(x) for x in r.random(8)]
        return {"step_scale": 0.92 + 0.16 * u[0], "lean_scale": 0.8 + 0.4 * u[1], "dip": 0.010 + 0.010 * u[2],
                "free_arm": u[3], "head_tilt": (u[4] - 0.5) * 6.0, "turnout": 5.0 + 6.0 * u[5],
                "weight_share": 0.74 + 0.08 * u[6], "stance": 0.07 + 0.015 * u[7]}

    def _rotation_beats(self):
        """Release beats: the last beat at or before each instructor "Rotate" call (from the dancers' start)."""
        out = []
        for ev in self.grid.events["rotate"]:
            b = int(math.floor(self.grid.beat_at(ev["start"]) + 1e-6))
            if self.start_b < b:
                out.append((b, ev["start"]))
        return out

    # helpers ---------------------------------------------------------------
    def T(self, b):
        return self.grid.time(b)

    def place(self, tr, couple, foot, label, b0, a, b, rel, kind, couple_frame=None):
        """A step of a pattern: body centre (a, b) in the couple frame, facing rel degrees from u."""
        cf = couple_frame or (couple.O, couple.u)
        O, u = cf
        v = np.array([-u[1], u[0]])
        yaw = yaw_of(u) + rel
        centre = O + a * u + b * v
        w = tr.style["stance"] * (0.75 if label in ("5", "&5", "6") else 1.0)
        side = 1.0 if foot == "L" else -1.0
        pos = centre + side * w * left_of(yaw)
        fyaw = yaw + side * tr.style["turnout"]
        t = self.T(count_beat(b0, label, self.sw))
        return tr.step(foot, t, pos, fyaw, kind=kind, label=label)

    def mark_time(self, tr, b_from, b_to, end_foot, yaw=None, label="mark"):
        """In-place weight changes on each beat in [b_from, b_to], the last one onto end_foot (a held first beat
        fixes the parity)."""
        beats = list(range(b_from, b_to + 1))
        if not beats:
            return
        n = len(beats)
        # the foot of the last beat must be end_foot; alternate backwards
        feet = [end_foot if (n - 1 - i) % 2 == 0 else ("R" if end_foot == "L" else "L") for i in range(n)]
        if feet[0] == tr.weight_foot:
            beats, feet = beats[1:], feet[1:]
        for bb, f in zip(beats, feet):
            p = tr.foot_pos(f)
            y = tr.last(f).yaw if yaw is None else yaw + (tr.style["turnout"] if f == "L" else -tr.style["turnout"])
            tr.step(f, self.T(bb), p, y, kind="mark", label=label, lift=0.022)

    def start_pose(self, tr, centre, yaw, weight, t):
        w = tr.style["stance"]
        for f, side in (("L", 1.0), ("R", -1.0)):
            pos = np.asarray(centre) + side * w * left_of(yaw)
            tr.step(f, t, pos, yaw + side * tr.style["turnout"], kind="start", label="start")
        tr.weight_foot = weight
        tr.set_yaw(t, yaw)

    # the build --------------------------------------------------------------
    def _build(self):
        cfg, g = self.cfg, self.grid
        n = len(self.lanes)
        t0 = self.T(self.start_b) - 2.0
        main0 = cfg["main_lane_start"]
        # couples at the start: lead i with follow i, follows at the +X end
        cps = []
        for i, y in enumerate(self.lanes):
            lead, fol = self.tracks[f"lead{i}"], self.tracks[f"follow{i}"]
            c = Couple(i, y, lead, fol, (1.0, 0.0), (cfg["geometry"]["lead_home_x"], y), self.dims, cfg)
            self.start_pose(lead, c.world(0, 0), yaw_of(c.u), "R", t0)
            self.start_pose(fol, c.world(c.A, 0), yaw_of(c.u) + 180, "L", t0)
            self._links(c, t0, two=True)
            cps.append(c)
        self.couples = cps
        # instructor
        ins = self.tracks["instructor"]
        I = self.world["class_line"]["instructor"]
        self.start_pose(ins, (I["x"], I["y"]), -90.0, "L", t0)
        # segments between rotations: each planned to the next call in the song (so a couple's sequence doesn't
        # depend on the span asked for), built only up to build_end
        build_end = self.end_b + 8
        song_end = len(g.t) - 1
        rots = list(self.rotations)
        starts = {i: self.start_b for i in range(n)}
        for k in range(len(rots) + 1):
            rb = rots[k][0] if k < len(rots) else None
            seg_end = (rb - 1) if rb is not None else song_end
            for c in cps:
                self._dance_segment(c, starts[c.lane], seg_end, k, rb is not None, build_end)
            if rb is None or rb > build_end:
                break
            starts = self._rotate(rb, k, rots[k][1])
        self._instructor(ins, t0)
        for tr in self.tracks.values():
            tr.finish(g)

    def _links(self, c, t, two=True):
        L = Link(c.lead.name, "Left", c.follow.name, "Right")
        R = Link(c.lead.name, "Right", c.follow.name, "Left")
        L.ramp(t - 1e-3, t, 0.0, 1.0)
        if two:
            R.ramp(t - 1e-3, t, 0.0, 1.0)
        c.links = {"LR": L, "RL": R}
        self.links += [L, R]

    def sequence(self, c, k, n_patterns, ends_in_rotation):
        """The pattern list for couple c in segment k: the main couple's from config, the others drawn from their
        own stream (resampled until the follow ends at the end she started from when a rotation follows)."""
        cfg = self.cfg
        main = c.follow.name == self.main_follow
        key = f"main_seg{k}"
        if main and key in cfg["sequence"]:
            seq = list(cfg["sequence"][key])
            while len(seq) < n_patterns:
                seq += cfg["sequence"]["main_fill"]
            return seq[:n_patterns]
        r = rng(f"m3_dance_class_lane{c.lane}_seg{k}")
        P = cfg["sequence"]["class_patterns"]
        names, w = list(P), np.array(list(P.values()), float)
        w /= w.sum()
        for _ in range(200):
            seq = [names[int(r.choice(len(names), p=w))] for _ in range(max(n_patterns, 1))][:n_patterns]
            if not ends_in_rotation or sum(PATTERNS[s][2] for s in seq) % 2 == 0:
                return seq
        return ["SP"] * n_patterns

    def _dance_segment(self, c, b_start, b_end, k, ends_in_rotation, build_end):
        """Fill beats [b_start, b_end] for couple c: patterns of 6 counts; spare beats as in-place weight changes:
        before the first pattern in the first segment (the starter), after the last one otherwise. Patterns that
        would start after build_end are planned (c.seq) but not built."""
        nb = b_end - b_start + 1
        if nb <= 0:
            return
        npat = nb // 6
        spare = nb - 6 * npat
        seq = self.sequence(c, k, npat, ends_in_rotation)
        c.seq = getattr(c, "seq", []) + [(b_start, seq)]
        b = b_start
        if k == 0 and spare:
            self.mark_time(c.lead, b, b + spare - 1, "R", yaw=yaw_of(c.u), label="starter")
            self.mark_time(c.follow, b, b + spare - 1, "L", yaw=yaw_of(c.u) + 180, label="starter")
            b += spare
            spare = 0
        if k > 0 and seq:
            # after a rotation: take her hand(s) over the beat before the first count (one hand for a pass)
            ts0, ts1 = self.T(b - 1.6), self.T(b - 0.6)
            c.links["LR"].ramp(ts0, ts1, 0.0, 1.0)
            if not PATTERNS[seq[0]][2]:
                c.links["RL"].ramp(ts0, ts1, 0.0, 1.0)
        for name in seq:
            if b > build_end:
                return
            self._pattern(c, name, b)
            b += 6
        if spare and b <= build_end:
            self.mark_time(c.lead, b, b + spare - 1, "R", yaw=yaw_of(c.u), label="wait")
            self.mark_time(c.follow, b, b + spare - 1, "L", yaw=yaw_of(c.u) + 180, label="wait")

    def _pattern(self, c, name, b0):
        fl, ff, is_pass = PATTERNS[name]
        A, C = c.A, c.C
        sw = self.sw
        O, u = c.O.copy(), c.u.copy()
        for tr, table, role in ((c.lead, fl(A, C), "lead"), (c.follow, ff(A, C), "follow")):
            sc = tr.style["step_scale"] if role == "follow" else 1.0
            for lab, foot, a, b, rel, kind in table:
                if role == "follow" and name == "SP":
                    a = A + (a - A) * sc          # her walk in scales about her anchor
                self.place(tr, c, foot, lab, b0, a, b, rel, kind, (O, u))
                tb = self.T(count_beat(b0, lab, sw))
                ls = tr.style["lean_scale"]
                tr.lean.add(tb + 0.08, [LEAN[role][lab] * ls])
                yaw = tr.set_yaw(tb + 0.05, yaw_of(u) + rel)
                if kind == "tap" and role == "follow":
                    # compression: the pelvis eases forward over her standing foot
                    fwd = 0.035 * (-u)
                    tr.extra_pelvis.append((tb + 0.05, fwd, 1.0))
                if kind == "tap" and role == "lead":
                    tr.extra_pelvis.append((tb + 0.05, -0.02 * u, 1.0))
            tr.patterns.append((b0, name))
            tr.events.append((self.T(b0), f"{NAMES[name]} (beat {b0}, bar {self.grid.bar[b0] if b0 < len(self.grid.bar) else '?'})"))
            tr.look.append((self.T(b0 - 1), "partner", c.follow.name if role == "lead" else c.lead.name))
        # hands
        L, R = c.links["LR"], c.links["RL"]
        t1 = self.T(b0)
        if is_pass:
            if float(R.w(t1 - 0.06)[0]) > 1e-3:
                R.ramp(t1 - 0.05, self.T(b0 + 0.45), float(R.w(t1 - 0.06)[0]), 0.0)
            if name == "UAP":
                L.r.add(self.T(b0 + 1), [0.0])
                L.r.add(self.T(b0 + 1.6), [0.75])
                L.r.add(self.T(b0 + 2), [1.0])
                L.r.add(self.T(b0 + 2 + sw), [1.0])
                L.r.add(self.T(b0 + 3), [0.35])
                L.r.add(self.T(b0 + 3.6), [0.0])
            c.u = -u
            c.O = O + PASS_SHIFT * u
        else:
            prev = float(R.w(t1 - 0.3)[0])
            if prev < 0.99:
                R.ramp(self.T(b0 - 1.4), self.T(b0 - 0.55), prev, 1.0)
            else:
                R.w.add(t1, [1.0])

    def _rotate(self, rb, k, call_t):
        """Every follow lets go on the release beat rb and walks one lane toward -Y on the beat from rb (six steps
        of about 0.4 m: four of 0.6 m put the shorter follows into a lunge), joining the next lead; the -Y end follow walks round the +X end of the slots to the +Y end. Returns each lane's
        start beat for the next segment."""
        cfg, g = self.cfg, self.grid
        n = len(self.lanes)
        cps = self.couples
        G = cfg["geometry"]
        t_rel = self.T(rb)
        self.log.append(f"rotation {k + 1}: call {call_t:.2f} s, release beat {rb} ({t_rel:.2f} s, bar "
                        f"{g.bar[rb]}.{g.bib[rb]})")
        old = [(c.follow, c.lead) for c in cps]
        for c in cps:
            for L in c.links.values():
                # let go over the half beat before the release beat, before anyone turns away
                L.ramp(self.T(rb - 0.55), self.T(rb + 0.05), float(L.w(self.T(rb - 0.56))[0]), 0.0)
                L.r.add(self.T(rb - 0.55), [0.0])
        new_follow = {}
        starts = {}
        arrive = {}
        for i, c in enumerate(cps):
            fol = c.follow
            j = (i - 1) % n if cfg["rotate_direction"] < 0 else (i + 1) % n
            new_follow[j] = fol
        restart_main = cfg["main_restart_beat"]
        offs = cfg["sequence"]["class_start_offsets"]
        ro = rng(f"m3_dance_restart_{k}")
        off_draw = [int(ro.choice(offs)) for _ in range(n)]
        for j, c in enumerate(cps):
            fol = new_follow[j]
            lead = c.lead
            A, C, h = distances(self.dims[lead.person], self.dims[fol.person], cfg)
            target = c.world(A, 0)              # her anchor centre in the new lane
            fyaw = yaw_of(c.u) + 180
            start = 0.5 * (fol.foot_pos("L") + fol.foot_pos("R"))
            wrap = abs(self.lanes[j] - (start[1])) > 3.0
            if not wrap:
                path = [start, target]
            else:
                xo = G["walk_round_x"] * np.sign(c.u[0] if c.u[0] != 0 else 1.0)
                path = [start, np.array([xo, start[1] + 0.6 * np.sign(target[1] - start[1])]),
                        np.array([xo, target[1] - 0.6 * np.sign(target[1] - start[1])]), target]
            b_arr = self._walk(fol, path, rb, fyaw, wrap)
            arrive[j] = b_arr
            fol.look.append((self.T(rb), "dir", None))
            fol.look.append((self.T(b_arr - 1.5), "partner", lead.name))
            # restart: the beat after a settle beat; the main couple on its configured beat
            main = fol.name == self.main_follow
            s = max(b_arr + 1, (restart_main if (main or not wrap) else 0))
            if not main and not wrap:
                s = max(b_arr + 1, restart_main + off_draw[j])
            if wrap:
                s = b_arr + 2                     # a settle beat after the long walk
            starts[j] = s
            # the follow settles: weight changes until the beat before the start, ending on her left
            self.mark_time(fol, b_arr + 1, s - 1, "L", yaw=fyaw, label="settle")
            # the lead marks time from the release until the start, ending on his right
            self.mark_time(lead, rb, s - 1, "R", yaw=yaw_of(c.u), label="wait")
            lead.look.append((self.T(rb + 0.5), "partner", fol.name))
            c.follow = fol
            c.A, c.C, c.h = A, C, h
            # new hand links (connected by _dance_segment before the first pattern)
            Lk = Link(lead.name, "Left", fol.name, "Right")
            Rk = Link(lead.name, "Right", fol.name, "Left")
            c.links = {"LR": Lk, "RL": Rk}
            self.links += [Lk, Rk]
            self.log.append(f"  lane {j} (y {self.lanes[j]:+.1f}): {fol.name} (fig {fol.person}) joins {lead.name} "
                            f"(fig {lead.person}); {'walks round, ' if wrap else ''}arrives beat {b_arr}, "
                            f"dances from beat {s} (bar {g.bar[s] if s < len(g.bar) else '?'}."
                            f"{g.bib[s] if s < len(g.bib) else '?'}); A {A:.2f} m, C {C:.2f} m, h {h:.2f} m")
        return starts

    def _walk(self, tr, path, b1, end_yaw, wrap):
        """Walk a polyline on the beat from beat b1 (first step: the free foot), finishing with the feet together
        at the end point facing end_yaw. Returns the beat of the last step."""
        G = self.cfg["geometry"]
        path = [np.asarray(p, float) for p in path]
        seg = [np.linalg.norm(path[i + 1] - path[i]) for i in range(len(path) - 1)]
        total = sum(seg)
        stride = G["walk_round_stride"] if wrap else G["rotate_stride"]
        nsteps = max(2, int(math.ceil(total / stride + 1.2)))
        if nsteps % 2:
            nsteps += 1                     # start on the free foot, end on the standing one (her pattern's parity)

        def at(s):
            d = s * total
            for i, L in enumerate(seg):
                if d <= L or i == len(seg) - 1:
                    return path[i] + (path[i + 1] - path[i]) * (d / max(L, 1e-9)), unit(path[i + 1] - path[i])
                d -= L
        foot = "R" if tr.weight_foot == "L" else "L"
        # cruise at an even stride; the first and last two steps shorter (ease in and out)
        w = np.ones(nsteps)
        if nsteps >= 4:
            w[[0, -1]], w[[1, -2]] = 0.55, 0.85
        prof = np.concatenate([[0.0], np.cumsum(w)])
        prof /= prof[-1]
        b = b1
        for i in range(1, nsteps + 1):
            s = prof[i]
            c, d = at(s)
            yaw = yaw_of(d)
            if i == 1:
                # the first step turns only halfway: the hands are let go before the body turns away
                cur = tr.cur_yaw()
                yaw = cur + 0.5 * ((yaw - cur + 180) % 360 - 180)
            if i == nsteps:
                yaw = end_yaw
            elif i == nsteps - 1:
                yaw = yaw_of(d) + 0.5 * ((end_yaw - yaw_of(d) + 180) % 360 - 180)
            side = 1.0 if foot == "L" else -1.0
            w = tr.style["stance"] * (0.7 if i < nsteps else 1.0)
            pos = c + side * w * left_of(yaw)
            tr.step(foot, self.T(b), pos, yaw + side * tr.style["turnout"] * (0.5 if i < nsteps else 1.0),
                    kind="step", label="walk")
            tr.set_yaw(self.T(b) + 0.05, yaw)
            tr.lean.add(self.T(b), [-1.5])
            foot = "R" if foot == "L" else "L"
            b += 1
        tr.events.append((self.T(b1), f"rotation walk {total:.2f} m in {nsteps} steps"))
        return b - 1

    def _instructor(self, ins, t0):
        """At the head of the line, facing -Y: weight changes on every other beat; the right hand goes up (bent
        elbow) for each "Rotate" call."""
        g = self.grid
        b = self.start_b
        f = "R"
        while b <= self.end_b + 8:
            p = ins.foot_pos(f)
            ins.step(f, self.T(b), p, ins.last(f).yaw, kind="mark", label="sway", lift=0.0)
            f = "R" if f == "L" else "L"
            b += 2
        for rb, call_t in self.rotations:
            ins.raise_r.add(call_t - 0.9, [0.0])
            ins.raise_r.add(call_t - 0.2, [1.0])
            ins.raise_r.add(call_t + 1.3, [1.0])
            ins.raise_r.add(call_t + 2.1, [0.0])
        ins.look.append((t0, "point", (0.0, 0.0)))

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


def default_cfg():
    return load_json("config/dance.json")


if __name__ == "__main__":
    import sys
    cfg = default_cfg()
    P = Plan(cfg)
    print("\n".join(P.log))
    for c in P.couples:
        print(c.lane, [(b, s) for b, s in c.seq])
    tr = P.tracks[P.main_follow]
    for f in ("L", "R"):
        print(f, [(round(k.t, 2), k.label, k.kind) for k in tr.feet[f] if 47 < k.t < 52])
