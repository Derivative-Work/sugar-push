"""The social crowd danced by the rig's own solve (round 29, decisions 85; config/crowd_rig.json).

Part A2's accepted layout (renders/m4/crowd/take_f/layout.json: 57 social couples, their slots, figures, fits and mixed roles)
gives each couple a slot (centre, angle, turned or not) and the class figures its pairing was built on; here each couple is
planned and solved by dance_steps.Plan's own machinery as a class lane is (its own patterns from class_patterns, phrase-aware,
a drawn level and start offset, the same simulation, footwork and posing), in a plan of its own group (CrowdPlan), with every
random stream drawn from config/seeds.json "m5_crowd_rig" instead of "main" (so nothing of the class's is touched). The class
and the main couple are not re-solved: they are round 28's.

The schedule (config/crowd_rig.json): every couple from a drawn start in the song's first bars; S4.7a's sugar-push run; the
east column's couples on rotation 1's walk round part as she passes; the thinning at 124 (no floor in frame 124-143); the
2025 few to 200, E07a moved out of rotation 2's walk round while no camera sees the floor.

    plan (Blender's Python):   DANCE_PLAN_JOBS=3 "$BLENDER_PY" blender/dance_crowd.py plan <group>
    solve (Blender):           blender -b --factory-startup --python blender/dance_crowd.py -- solve <group> <span> [out]
    specs (any Python):        python blender/dance_crowd.py specs
"""
import hashlib
import json
import math
import os
import re
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import dance_steps as DS  # noqa: E402

CR_ALL = json.loads((ROOT / "config" / "crowd_rig.json").read_text())
# (keys read by merge and render only, kept out of CR and so out of the plans' cache keys: round 30's thinning at 120 changes
# which beats the camera plan sees a couple on the floor, not its dance)
MERGE_ONLY = ("thin_at", "_thin_at")
CR = {k: v for k, v in CR_ALL.items() if k not in MERGE_ONLY}
SEEDS = json.loads((ROOT / "config" / "seeds.json").read_text())
_CROWD_IDS = []      # lane index -> couple id, for the stream names (set per plan)


def crowd_rng(name):
    """The rig's rng(name) for the crowd: config/seeds.json "m5_crowd_rig" in place of "main", and a lane's index in the
    stream's name replaced by its couple's id, so every couple draws from streams of its own whatever its group."""
    nm = re.sub(r"lane(\d+)", lambda m: f"crowd_{_CROWD_IDS[int(m.group(1))]}" if int(m.group(1)) < len(_CROWD_IDS)
                else m.group(0), name)
    seed = SEEDS["m5_crowd_rig"]
    return np.random.default_rng([seed, sum(ord(c) * (i + 1) for i, c in enumerate(nm))])


# ---------------------------------------------------------------- the schedule

def walker_path():
    """Rotation 1's walk round (round 28's solved joints): (beat, y) of the walker's pelvis while she is at the path's x."""
    P = CR["parts"]
    g = DS.Grid(swing=DS.default_cfg()["swing"])
    out = []
    for sp in P["spans"]:
        z = np.load(ROOT / P["round"] / sp / "joints.npz")
        k = z[f"kp_{P['walker']}"]
        pel = (k[:, 8] + k[:, 11]) / 2
        for f, p in zip(z["frames"], pel):
            if p[0] > 2.55:
                out.append((g.beat_at(f / 30.0), float(p[1])))
    return np.array(out)


def specs():
    """Every social couple's plan inputs: slot, solve bodies, roles, start, leave, the S4.7a run, parts and moves."""
    cfg = DS.default_cfg()
    cast = cfg["cast"]
    L = json.loads((ROOT / CR["layout"]).read_text())
    wp = walker_path()
    r = crowd_rng("m5_crowd_schedule")
    out = []
    for s in L["couples"]:
        li, fi = int(s["src"][0][4:]), int(s["src"][1][6:])
        d = {"id": s["id"], "cx": s["cx"], "cy": s["cy"], "theta": s["theta_deg"], "turned": bool(s["turned"]),
             "pattern": s["pattern"], "kind": s["kind"],
             "lead_person": int(cast["leads_by_lane"][li]), "follow_person": int(cast["follows_by_lane"][fi]),
             "lead_fig": s["lead_fig"], "follow_fig": s["follow_fig"], "lead_scale": s["lead_scale"],
             "follow_scale": s["follow_scale"],
             "lead_height_m": s["lead_fit"]["height_m"], "follow_height_m": s["follow_fit"]["height_m"]}
        a, b = CR["start_beats"]
        d["start"] = int(a + math.floor(r.random() * (b - a)))
        d["leave"] = CR["keep_until"] if s["id"] in CR["keep_2025"] else CR["leave_beat"]
        sa, sb = CR["sp_run"]["start"]
        d["sp0"] = int(sa + math.floor(r.random() * (sb - sa)))
        # rotation 1's walk round: the couples whose slot centre is near her path part as she passes
        P = CR["parts"]
        d["parts"] = []
        if P["slot_x"][0] <= s["cx"] <= P["slot_x"][1]:
            near = wp[np.abs(wp[:, 1] - s["cy"]) < P["near_m"]]
            if len(near):
                b0 = int(math.floor(near[:, 0].min())) - P["pad_beats"] - 1
                b1 = max(int(math.ceil(near[:, 0].max())) + P["pad_beats"] + 1, b0 + 5)
                d["parts"].append([b0, b1 - b0 + 1])
        mv = CR["moves"].get(s["id"])
        d["move"] = mv
        d["passes_from"] = CR["passes_from_2025"] if s["id"] in CR["keep_2025"] else 10 ** 6
        out.append(d)
    return out


def leave_beat(s):
    """The beat a couple is off the floor from, as the camera plan and the renders see it: its plan's leave beat, or the
    thinning's earlier cut (CR_ALL thin_at, question 115: 29 couples at 120)."""
    T = CR_ALL.get("thin_at")
    if T and s["id"] in T["ids"]:
        return min(int(T["b"]), s["leave"])
    return s["leave"]


def save_npz_atomic(path, **arrays):
    """np.savez_compressed to a temporary file beside path, then renamed over it (round 30: the camera plan reads these
    files while they are written)."""
    path = Path(path)
    tmp = path.with_name(f".{path.name}.tmp{os.getpid()}")
    with open(tmp, "wb") as fh:
        np.savez_compressed(fh, **arrays)
    os.replace(tmp, path)


def write_text_atomic(path, text):
    path = Path(path)
    tmp = path.with_name(f".{path.name}.tmp{os.getpid()}")
    tmp.write_text(text)
    os.replace(tmp, path)


def groups():
    """The couples in CR["groups"] plans: the 2025 few in a plan of their own (theirs runs to 200), the rest spread evenly
    over the others (theirs stop at 124)."""
    S = specs()
    keep = [s for s in S if s["id"] in CR["keep_2025"]]
    rest = [s for s in S if s["id"] not in CR["keep_2025"]]
    n = CR["groups"] - 1
    G = [keep] + [rest[i::n] for i in range(n)]
    return G


# ---------------------------------------------------------------- the plan

class CrowdPlan(DS.Plan):
    """dance_steps.Plan for a group of crowd couples: each couple's slot its own (centre, angle), no rotations, no
    instructor, no main couple, no whole-song plan; the class's own patterns and machinery otherwise."""

    def __init__(self, cfg, sp, dims, tag, grid=None, verbose=False):
        global _CROWD_IDS
        _CROWD_IDS = [s["id"] for s in sp]
        DS.rng = crowd_rng
        self.cfg = cfg
        self.grid = grid or DS.Grid(swing=cfg["swing"])
        self.world = DS.load_json("config/world.json")
        self.verbose = verbose
        self.specs = sp
        self.tag = tag
        self.tracks, self.links, self.couples, self.log = {}, [], [], []
        self.sw = cfg["swing"]
        self.phys = cfg["physics"]
        self.dims = {}
        for s in sp:
            for role in ("lead", "follow"):
                self.dims[s[f"{role}_person"]] = dims.get(s[f"{role}_person"], DS.DEFAULT_DIMS)
        self.lanes = [s["cy"] for s in sp]
        self.lane_c = [np.array([s["cx"], s["cy"]], float) for s in sp]
        for s in sp:
            for role in ("lead", "follow"):
                nm = f"{role}_{s['id']}"
                tr = DS.Track(nm, role, s[f"{role}_person"], self._style(crowd_rng(f"m5_crowd_style_{nm}"), role))
                tr.jit = crowd_rng(f"m3_dance_jitter_{nm}")
                tr.orn = crowd_rng(f"m3_dance_orn_{nm}")
                self.tracks[nm] = tr
        self.main_follow = "(none)"
        self.start_b = min(s["start"] for s in sp)
        self.end_b = max(int(cfg["horizon_beat"]), max(s["leave"] for s in sp) + 4)
        self.build_end = max(s["leave"] for s in sp) + 4
        self.rotations = []
        self.drift = {i: self._drift(i) for i in range(len(sp))}
        self._build()
        self._simulate()
        self._derive()

    def _move(self, lane, t):
        mv = self.specs[lane].get("move")
        if not mv:
            return np.zeros(2)
        b = self.grid.beat_at(t)
        s = DS.smooth((b - mv["b"][0]) / (mv["b"][1] - mv["b"][0]))
        return np.array(mv["by"], float) * s

    def world_pt(self, lane, t, p):
        """A point of a couple's slot frame (world xy, undrifted) moved by its slot's drift (about its own centre) and
        any move of the slot (config moves)."""
        dx, dy, da = self.drift_at(lane, t)
        m = self._move(lane, t)
        c = self.lane_c[lane] + m
        q = DS.rot2(np.asarray(p, float) + m - c, da) + c
        return q + np.array([dx, dy])

    def _feet_cache_path(self):
        h = hashlib.sha256()
        h.update(Path(DS.__file__).read_bytes())
        import inspect
        h.update(inspect.getsource(CrowdPlan).encode())      # (the plan's own code, not the whole module's)
        h.update(json.dumps({"crowd": SEEDS["m5_crowd_rig"], "specs": self.specs, "cr": CR}, sort_keys=True).encode())
        h.update((ROOT / "timing/timing_map.json").read_bytes())
        sizes = {str(p): {k: float(v) for k, v in d.items() if isinstance(v, (int, float))} for p, d in self.dims.items()}
        h.update(json.dumps([self.cfg, self.world, sizes, self.end_b, np.__version__], sort_keys=True).encode())
        return ROOT / "cache" / "dance_plan" / f"crowd_{self.tag}_{h.hexdigest()[:20]}.pkl"

    def _build(self):
        cfg = self.cfg
        self.t0 = self.T(self.start_b) - 2.5
        cps = []
        for i, s in enumerate(self.specs):
            lead, fol = self.tracks[f"lead_{s['id']}"], self.tracks[f"follow_{s['id']}"]
            th = math.radians(s["theta"])
            u = np.array([math.cos(th), math.sin(th)])
            if s["turned"]:
                u = -u
            c = DS.Couple(i, s["cy"], lead, fol, u, (0.0, 0.0), self.dims, cfg)
            c.O = self.lane_c[i] - u * c.geo["A"] / 2.0
            c.var = DS.rng(f"m3_dance_var_lane{i}")
            G = cfg["geometry"]
            c.S = G["pass_shift"][0] + (G["pass_shift"][1] - G["pass_shift"][0]) * float(c.var.random())
            c.spec = s
            c.k_seg = 0
            self._start_pose(c, self.t0)
            self._links(c, self.t0, two=False)
            cps.append(c)
        self.couples = cps
        for c in cps:
            self._crowd_items(c)

    # the couple's dance ----------------------------------------------------------
    def sequence(self, c, k, b_start, b_end, ends_in_rotation):
        """A class lane's draw (dance_steps.Plan.sequence: phrase-aware, 8-count patterns on the phrase's 1), from the
        couple's own stream; on the packed floor (before the couple's passes_from beat) without the passes, whose follow
        crosses to the lead's far side and needs the slot's whole length (CR no_pass_weights: the passes' share to the sugar
        pushes, the whip's kept at the class's)."""
        r = DS.rng(f"m3_dance_class_lane{c.lane}_seg{k}")
        lv = 0.5 * (c.lead.style["level"] + c.follow.style["level"])
        P = dict(self.cfg["sequence"]["class_patterns"])
        if b_start < c.spec.get("passes_from", 10 ** 6):
            P = dict(CR["no_pass_weights"])
        if lv < 0.7:
            for x in ("XSP", "XLSP", "SPIN"):
                if x in P:
                    P[x] *= 0.3
        names, w = list(P), np.array(list(P.values()), float)
        w /= w.sum()
        for _ in range(400):
            seq, b = [], b_start
            while True:
                pos = self.grid.phrase_pos(b)
                cand = [x for x in names if b + DS.LENGTH[x] - 1 <= b_end]
                if not cand:
                    break
                ww = np.array([w[names.index(x)] * (2.5 if (DS.LENGTH[x] == 8 and pos == 0) else
                                                    0.15 if DS.LENGTH[x] == 8 else 1.0) for x in cand])
                x = cand[int(r.choice(len(cand), p=ww / ww.sum()))]
                seq.append(x)
                b += DS.LENGTH[x]
            spare = b_end - b + 1
            if spare > 3:
                continue
            return seq, spare
        seq = ["SP"] * (max(0, b_end - b_start + 1) // 6)
        return seq, b_end - b_start + 1 - 6 * len(seq)

    def _crowd_items(self, c):
        s = c.spec
        end = s["leave"] - 1
        spec_items = [("part", b0, n) for b0, n in s["parts"]]
        R = CR["sp_run"]
        spec_items.append(("sp", s["sp0"], 6 * R["n"]))
        if s.get("passes_from", 10 ** 6) < end:
            spec_items.append(("split", s["passes_from"], 0))     # (a new draw, with the passes, from there)
        spec_items.sort(key=lambda x: x[1])
        cur, first, retake = s["start"], True, False
        # (before its first count the couple stands in its start pose, connected: the starter's weight changes from start)
        if s["start"] > self.start_b:
            self._marks(c, self.start_b, s["start"] - 1, "wait")
        for kind, b0, n in spec_items:
            if b0 > end:
                break
            self._fill(c, cur, b0 - 1, first, retake)
            first = False
            if kind == "part":
                self._part(c, b0, n)
                retake = True
            elif kind == "split":
                pass
            else:
                nn = min(n, end - b0 + 1)
                for j in range(nn // 6):
                    c.prev_name, c.next_name = "SP", "SP"
                    self._pattern(c, "SP", b0 + 6 * j)
                if nn % 6:
                    self._marks(c, b0 + 6 * (nn // 6), b0 + nn - 1, "wait")
                retake = False
            cur = b0 + n
        self._fill(c, cur, end, first, retake)
        c.events = [(self.T(s["start"]), f"crowd {s['id']}: from beat {s['start']} to {s['leave']}")]

    def _fill(self, c, b0, b1, starter, retake):
        """Beats [b0, b1] danced as a class lane dances a segment: drawn patterns (phrase-aware), spare beats as weight
        changes in place; a starter first in the couple's first segment; the hands taken again after a part."""
        if b1 < b0:
            return
        k = c.k_seg
        c.k_seg += 1
        if starter:
            st = 2 + 2 * int(c.var.random() < 0.5)
            seq, spare = self.sequence(c, k, b0 + st, b1, False)
            spare += st
        else:
            seq, spare = self.sequence(c, k, b0, b1, False)
        b = b0
        if starter and spare:
            c.next_pattern = seq[0] if seq else "SP"
            self._marks(c, b, b + spare - 1, "starter")
            b += spare
            spare = 0
        c.seq.append((b, list(seq)))
        if retake and seq:
            ts0, ts1 = self.T(b - 1.6), self.T(b - 0.6)
            c.links["LR"].ramp(ts0, ts1, 0.0, 1.0)
            if DS.HANDS[seq[0]] == 2:
                c.links["RL"].ramp(ts0, ts1, 0.0, 1.0)
        for i_, nm in enumerate(seq):
            c.next_name = seq[i_ + 1] if i_ + 1 < len(seq) else None
            c.prev_name = seq[i_ - 1] if i_ > 0 else None
            self._pattern(c, nm, b)
            b += DS.LENGTH[nm]
        if spare > 0:
            c.next_pattern = "SP"
            self._marks(c, b, b + spare - 1, "wait")

    def _part(self, c, b0, n):
        """Rotation 1's walker passes between them: the hands open by b0 - 0.4; the lead and the follow each walk two steps
        out along their slot (the gap between them centred on her path, gap_m wider than their anchor each side), mark time
        there watching her go by (her not connected), and walk two steps back to their anchor's places for the next
        pattern, which takes the hands again (round 29)."""
        gap = CR["parts"]["gap_m"]
        lead, fol = c.lead, c.follow
        # (the hands open over the beat and a half before they move, not as they step out: round 29's run 3, opened over the
        # last beat, had his held hand at 1.6 to 1.8 m/s as she left)
        for L in c.links.values():
            L.ramp(self.T(b0 - 1.6), self.T(b0 - 0.9), float(L.w(self.T(b0 - 1.61))[0]), 0.0)
            if any(t_ > self.T(b0 - 1.6) for t_, _v in L.r.k):
                L.r.k = [kv for kv in L.r.k if kv[0] <= self.T(b0 - 0.8)]
                L.r._ready = False
                L.r.add(self.T(b0 - 0.8), [0.0])
        A = c.geo["A"]
        # (the gap centred on her path: the point of their slot's line at the path's x)
        cx, cy = self.lane_c[c.lane]
        xp = CR["parts"]["x_path"]
        P0 = np.array([xp, cy + (xp - cx) * (c.u[1] / c.u[0] if abs(c.u[0]) > 1e-6 else 0.0)])
        b1 = b0 + n - 1
        for tr, end_foot, pt, home, yaw in ((lead, "R", P0 - (A / 2 + gap) * c.u, c.O, DS.yaw_of(c.u)),
                                            (fol, "L", P0 + (A / 2 + gap) * c.u, c.O + A * c.u, DS.yaw_of(c.u) + 180)):
            start = np.array(max(tr.ck, key=lambda kv: kv[0])[1])
            tr.key(self.T(b0 - 0.45), start, None)
            foot = "R" if tr.weight_foot == "L" else "L"
            for j, bb in enumerate((b0, b0 + 1)):
                tp = self.T(bb) + tr.style["offset"] + self._jit(tr)
                tr.step(DS.StepEv(tp, self.T(bb), foot, "walk", "part", False, "part", b0))
                w_ = (j + 1) / 2.0
                tr.key(tp + DS.KAPPA + 0.05, start + (self.world_pt(c.lane, self.T(b0 + 1), pt) - start) * w_, yaw)
                foot = "R" if foot == "L" else "L"
            for bb, f in self._alt(tr, b0 + 2, b1 - 2, end_foot):
                tp = self.T(bb) + tr.style["offset"] + self._jit(tr)
                tr.step(DS.StepEv(tp, self.T(bb), f, "mark", "part", False, "part", b0))
            for bb in range(b0 + 2, b1 - 1):
                t = self.T(bb) + DS.KAPPA
                tr.key(t, self.world_pt(c.lane, t, pt), yaw)
            foot = "R" if tr.weight_foot == "L" else "L"
            out_ = self.world_pt(c.lane, self.T(b1 - 2), pt)
            for j, bb in enumerate((b1 - 1, b1)):
                tp = self.T(bb) + tr.style["offset"] + self._jit(tr)
                tr.step(DS.StepEv(tp, self.T(bb), foot, "walk", "part", False, "part", b0))
                w_ = (j + 1) / 2.0
                tr.key(tp + DS.KAPPA + 0.05, out_ + (self.world_pt(c.lane, self.T(b1), home) - out_) * w_, yaw)
                foot = "R" if foot == "L" else "L"
            tr.walks.append((self.T(b0 - 0.5), self.T(b0 + 1.8)))
            tr.walks.append((self.T(b1 - 1.5), self.T(b1 + 0.8)))
            tr.look.append((self.T(b0), "dir", None))
        fol.partners[-1][1] = self.T(b0 - 0.4)
        fol.partners.append([self.T(b1 - 0.6), 1e9, lead.name])
        self._brake(fol, self.T(b0 + 1.8), self.T(b1 - 1.5))
        lead.look.append((self.T(b1 - 1.0), "partner", fol.name))
        fol.look.append((self.T(b1 - 1.0), "partner", lead.name))
        lead.events.append((self.T(b0), f"parts from {fol.name} as the walk round passes (beats {b0} to {b1})"))
        c.last_A = A


def cache_path(group):
    """The group's footwork cache path, without building the plan (the same inputs build_plan gives it)."""
    cfg = DS.default_cfg()
    cfg["sequence"] = dict(cfg["sequence"], plan=None, plan_from_beat=None)
    sizes = json.loads((ROOT / "cache/dance_plan/sizes.json").read_text())
    dims = {int(p): d for p, d in sizes["dims"].items()}
    sp = groups()[group]
    P = CrowdPlan.__new__(CrowdPlan)
    P.cfg, P.specs, P.tag = cfg, sp, f"g{group}"
    P.world = DS.load_json("config/world.json")
    P.dims = {s[f"{r}_person"]: dims.get(s[f"{r}_person"], DS.DEFAULT_DIMS) for s in sp for r in ("lead", "follow")}
    P.end_b = max(int(cfg["horizon_beat"]), max(s["leave"] for s in sp) + 4)
    return P._feet_cache_path()


def build_plan(group, verbose=True):
    cfg = DS.default_cfg()
    cfg["sequence"] = dict(cfg["sequence"], plan=None, plan_from_beat=None)
    sizes = json.loads((ROOT / "cache/dance_plan/sizes.json").read_text())
    dims = {int(p): d for p, d in sizes["dims"].items()}
    G = groups()
    t0 = time.time()
    P = CrowdPlan(cfg, G[group], dims, tag=f"g{group}")
    if verbose:
        print(f"crowd plan g{group}: {len(G[group])} couples, {time.time() - t0:.1f} s, {P._feet_cache_path().name}, "
              f"{'restored' if any('restored' in l for l in P.log) else 'built'}", flush=True)
    return P


# ---------------------------------------------------------------- the solve (Blender)

CROWD_HOLD_RULES_FROM = None   # beat; None: the class's gates (168)


def crowd_posing(DA):
    """The round 28 hold rules (his palm kept off her back as a whip's hold forms, his wrist's limits eased in: dance.py,
    gated from 168 for the class so its accepted spans stay to the bit) from CROWD_HOLD_RULES_FROM for the crowd's whips.
    Off (None): from 0 they took the crowd's hand jumps 15 -> 11 and his hand in her back 2.8 -> 2.2 cm, but put his upper arm
    into hers in the hold, none -> 74 frames at up to 6.2 cm, and six elbow steps over 6 cm (round 29, run 4)."""
    if CROWD_HOLD_RULES_FROM is not None:
        DA.WRIST_HOLD_BLEND_FROM = CROWD_HOLD_RULES_FROM


def solve(group, span, out_root):
    import bpy  # noqa: F401
    import dance as DA
    import dance_body as DB
    crowd_posing(DA)
    cfg = DA.cfg_load()
    world = DS.load_json("config/world.json")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = 30
    t_start = time.time()
    fl = CrowdFloor(cfg, tuple(cfg["spans"].get(span) or span.split(":")), group)
    fl.solve(checks=True, contacts=True)
    od = Path(out_root) / span
    od.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(od / f"joints_g{group}.npz", frames=np.array(fl.frames), names=np.array(list(fl.kp)),
                        **{f"kp_{k}": v for k, v in fl.kp.items()})
    summ = fl.summary()
    summ["solve_wall_s"] = round(time.time() - t_start, 1)
    try:
        import resource
        summ["max_rss_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)
    except Exception:
        pass
    (od / f"checks_g{group}.json").write_text(json.dumps(summ, indent=1, default=str))
    txt = list(fl.plan.log)
    for c in fl.plan.couples:
        txt.append(f"{c.spec['id']}: " + "; ".join(f"from beat {b}: {' '.join(s)}" for b, s in c.seq))
    (od / f"plan_g{group}.txt").write_text("\n".join(txt) + "\n")
    print(f"CROWD solved g{group} {span}: {len(fl.dancers)} dancers, {len(fl.frames)} frames, "
          f"{time.time() - t_start:.0f} s", flush=True)
    return fl


def _crowd_floor_class():
    import bpy
    import dance as DA
    import dance_body as DB

    class CrowdFloor(DA.Floor):
        """dance.Floor for a crowd group: the group's CrowdPlan, one local copy of the solve figure per dancer."""

        def __init__(self, cfg, span, group, parent=None):
            self.cfg = cfg
            self.grid = DS.Grid(swing=cfg["swing"])
            g = self.grid
            a = DS.parse_barbeat(span[0])
            b = DS.parse_barbeat(span[1], end=True)
            self.b0, self.b1 = g.index(*a), g.index(*b)
            self.t0, self.t1 = g.time(self.b0), g.time(self.b1)
            self.fps = g.fps
            self.frames = list(range(int(round(self.t0 * self.fps)), int(round(self.t1 * self.fps))))
            sp = groups()[group]
            people = sorted({s["lead_person"] for s in sp} | {s["follow_person"] for s in sp})
            self.lib = DB.link_people(people)
            self.parent = parent or bpy.context.scene.collection
            self.coll = bpy.data.collections.new(f"crowd_g{group}")
            self.parent.children.link(self.coll)
            dims, self.arms = {}, {}
            for p in people:
                c, rig = DB.local_copy(self.lib[p], f"crowd_probe{p:02d}", self.coll)
                b0_ = DB.Body(rig)
                DB.scale_arms(rig, b0_, cfg["body"]["arm_proportions"])
                dims[p] = DB.measure(c, rig, DB.Body(rig))
                for o in list(c.objects):
                    bpy.data.objects.remove(o)
                bpy.data.collections.remove(c)
            pcfg = DS.default_cfg()
            pcfg["sequence"] = dict(pcfg["sequence"], plan=None, plan_from_beat=None)
            self.plan = CrowdPlan(pcfg, sp, dims, tag=f"g{group}", grid=self.grid)
            self.dancers = {}
            alive = {s["id"]: s for s in sp}
            for name, tr in self.plan.tracks.items():
                cid = name.split("_", 1)[1]
                if alive[cid]["start"] > self.b1 or alive[cid]["leave"] <= self.b0:
                    continue
                c, rig = DB.local_copy(self.lib[tr.person], f"crowd_{name}", self.coll)
                DB.scale_arms(rig, DB.Body(rig), cfg["body"]["arm_proportions"])
                c["dance_role"], c["dance_name"], c["dance_label"] = tr.role, name, name
                rig.name = f"crowd_{name}_rig"
                self.dancers[name] = DA.Dancer(name, tr, c, rig, cfg, dims[tr.person])
            self.couple_of = {}
            self.report = {"frames": 0}
            self._h = {}
            self.closed_hands = set()
            self._pt_prev, self._parts_cache, self._ua_fa_ang, self._ua_fa, self._uarm_parts = {}, {}, {}, {}, {}
            self._whip_pairs = None
            self._held_prev, self._palm_push, self._srf_c = {}, {}, {}
            self._fa_push = {}
            self._knee_plan, self._frame_i, self._cg_z, self._ua_push = {}, {}, {}, {}
            self._hand_out, self._leg_parts, self._hold_prev, self._tuck_push, self._hold_pq = {}, {}, {}, {}, {}
            for d in self.dancers.values():
                d.plan = self.plan

        def label(self, name):
            return name

    return CrowdFloor


def CrowdFloor(cfg, span, group):
    return _crowd_floor_class()(cfg, span, group)


def beat_bar(b):
    """A beat index as the "bar.beat" a Floor's span takes."""
    b = int(b)
    return f"{b // 4 + 1}.{b % 4 + 1}"


def render(name, b0, b1, cams, out_root, size=None):
    """A review render with the crowd (Blender): the class solved over beats b0-b1 as the pipeline solves it, every crowd
    group on the floor then solved over the same beats, the crowd in one flat grey (their solve figures are class figures,
    so the dressing isn't read as a second Follow), and cams of: wide (config cameras.wide), top (straight down on the
    whole floor), entrance (S1.2's wide_entrance stand-in). Eevee unless DANCE_ENGINE=workbench."""
    import bpy
    from mathutils import Matrix, Vector  # noqa: F401
    import dance as DA
    cfg = DA.cfg_load()
    world = DS.load_json("config/world.json")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = 30
    DA.stage(world)
    span = (beat_bar(b0), beat_bar(b1))
    t0 = time.time()
    info = DA.add_dancers(span=span, into_current=True, checks=False, contacts=False)
    fl = info["floor"]
    crowd_posing(DA)        # (after the class's solve: the class keeps its own gates)
    grey = bpy.data.materials.new("crowd_grey")
    grey.use_nodes = True
    bsdf = grey.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*CR["render"]["crowd_grey"], 1)
    bsdf.inputs["Roughness"].default_value = 0.7
    n_crowd = 0
    for gi, gs in enumerate(groups()):
        if not any(s["start"] <= b1 and s["leave"] > b0 for s in gs):
            continue
        cf = CrowdFloor(cfg, span, gi)
        cf.solve(checks=False, contacts=False)
        for nm, d in cf.dancers.items():
            if leave_beat(cf.plan.couples[[c.spec["id"] for c in cf.plan.couples].index(nm.split("_", 1)[1])].spec) <= b0:
                d.coll.hide_render = True
                continue
            n_crowd += 1
            for o in d.coll.objects:
                if o.type == "MESH":
                    for sl in o.material_slots:
                        sl.link = "OBJECT"
                        sl.material = grey
        # (a couple leaving inside the window: hidden from its leave beat on)
        for c in cf.plan.couples:
            if b0 < leave_beat(c.spec) <= b1:
                f_ = int(round(cf.grid.time(leave_beat(c.spec)) * 30))
                for role in ("lead", "follow"):
                    d = cf.dancers.get(f"{role}_{c.spec['id']}")
                    if d is None:
                        continue
                    for o in d.coll.objects:
                        for v, fr_ in ((False, f_ - 1), (True, f_)):
                            o.hide_render = v
                            o.keyframe_insert("hide_render", frame=fr_)
    print(f"CROWD render scene {name}: class + {n_crowd} crowd dancers solved in {time.time() - t0:.0f} s", flush=True)
    C = cfg["cameras"]
    out = {}
    W = C["wide"]
    if "wide" in cams:
        cam = DA.make_camera("cam_wide", W["lens"])
        cam.location = W["loc"]
        cam.rotation_euler = DA.look_rot(W["loc"], W["aim"])
        out["wide"] = cam
    if "entrance" in cams:
        cam = DA.make_camera("cam_entrance", 20.0)
        cam.location = (4.0, -12.3, 2.25)
        cam.rotation_euler = DA.look_rot(cam.location, (-0.6, 10.0, 1.6))
        out["entrance"] = cam
    if "top" in cams:
        cam = DA.make_camera("cam_top", 50.0)
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = 28.0
        cam.location = (0.0, 0.0, 30.0)
        cam.rotation_euler = (0.0, 0.0, math.radians(90))
        out["top"] = cam
    R = cfg["render"]
    DA.render_settings(tuple(size or R["preview_size"]), R["preview_samples"])
    frames = [f for f in fl.frames]
    for k, cam in out.items():
        sc.camera = cam
        od = Path(out_root) / name / k
        od.mkdir(parents=True, exist_ok=True)
        t1 = time.time()
        for f in frames:
            sc.frame_set(f)
            sc.render.filepath = str(od / f"{f:04d}.png")
            bpy.ops.render.render(write_still=True)
        print(f"CROWD render {name} {k}: {len(frames)} frames in {time.time() - t1:.0f} s", flush=True)
    (Path(out_root) / name / "frames.json").write_text(json.dumps({"frames": frames, "b": [b0, b1], "cams": list(out),
                                                                   "crowd_dancers": n_crowd}))


SPANS = ["verse1", "rotation1", "chorus1", "chorus1_tail", "verse2", "rotation2", "chorus2", "verse3"]


def merge(groups_root, out_root, class_root):
    """The camera plan's crowd (scripts/m5/camera_plan.py CROWD): per span, every crowd dancer's 66 points on the class's
    frames (kp_<name>, NaN while the couple is off the floor: from its leave beat on), and people.json: name -> role, skin,
    woman, partner, slot, fig, crowd. The figure is the crowd figure A2 cast (the dressing); its skin from
    config/m5_figure_skins.json, woman from its skin texture."""
    groups_root, out_root, class_root = Path(groups_root), Path(out_root), Path(class_root)
    skins = json.loads((ROOT / "config/m5_figure_skins.json").read_text())["figures"]
    g = DS.Grid(swing=DS.default_cfg()["swing"])
    S = {s["id"]: s for s in specs()}
    people = {}
    for cid, s in S.items():
        for role in ("lead", "follow"):
            fig = s[f"{role}_fig"]
            tex = skins.get(str(fig), {}).get("skin_tex", "")
            other = "follow" if role == "lead" else "lead"
            people[f"{role}_{cid}"] = {
                "role": role, "skin": skins.get(str(fig), {}).get("skin", "light"), "woman": "female" in tex,
                "age": tex.split("_")[0] if tex else None, "partner": f"{other}_{cid}", "slot": cid, "fig": fig,
                "solve_fig": s[f"{role}_person"], "height_m": s[f"{role}_height_m"], "pattern": s["pattern"],
                "start_beat": s["start"], "leave_beat": leave_beat(s), "crowd": True}
    out_root.mkdir(parents=True, exist_ok=True)
    report = {}
    for sp in SPANS:
        J = np.load(class_root / sp / "joints.npz")
        fr = np.asarray(J["frames"], int)
        bt = np.array([g.beat_at(f / 30.0) for f in fr])
        kp = {}
        for f in sorted((groups_root / sp).glob("joints_g*.npz")):
            Z = np.load(f)
            if not np.array_equal(np.asarray(Z["frames"], int), fr):
                raise SystemExit(f"{f}: frames differ from the class's")
            for n in Z["names"]:
                n = str(n)
                a_ = Z[f"kp_{n}"].astype(np.float32).copy()
                a_[bt >= people[n]["leave_beat"]] = np.nan
                kp[n] = a_
        if not kp:
            continue
        od = out_root / sp
        od.mkdir(parents=True, exist_ok=True)
        save_npz_atomic(od / "joints.npz", frames=fr, names=np.array(sorted(kp)), **{f"kp_{n}": kp[n] for n in sorted(kp)})
        report[sp] = {"frames": [int(fr[0]), int(fr[-1])], "dancers": len(kp),
                      "on_floor_first": int(sum(np.isfinite(v[0, 0, 0]) for v in kp.values())),
                      "on_floor_last": int(sum(np.isfinite(v[-1, 0, 0]) for v in kp.values()))}
    # (people.json after the joints, merged with what is there: round 30's clone entries are written by dance_clones.py)
    pj = out_root / "people.json"
    old = json.loads(pj.read_text()) if pj.exists() else {}
    old.update(people)
    write_text_atomic(pj, json.dumps(old, indent=1))
    write_text_atomic(out_root / "merge.json", json.dumps(report, indent=1))
    return report


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    cmd = argv[0] if argv else "specs"
    os.chdir(ROOT)
    if cmd == "specs":
        G = groups()
        for i, g in enumerate(G):
            print(f"g{i}: {len(g)} couples: " + ", ".join(f"{s['id']}({s['start']}-{s['leave']}, sp {s['sp0']}"
                                                         f"{', part ' + str(s['parts']) if s['parts'] else ''})" for s in g))
    elif cmd == "cachepaths":
        for g_ in range(len(groups())):
            print(g_, cache_path(g_))
    elif cmd == "plan":
        build_plan(int(argv[1]))
    elif cmd == "render":
        render(argv[1], int(argv[2]), int(argv[3]), argv[4].split(","), argv[5])
    elif cmd == "merge":
        print(json.dumps(merge(argv[1], argv[2], argv[3]), indent=1))
    elif cmd == "solve":
        solve(int(argv[1]), argv[2], argv[3] if len(argv) > 3 else str(ROOT / "renders/m5/crowd_solved/groups"))
