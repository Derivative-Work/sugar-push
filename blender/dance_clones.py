"""The clone floor (round 30, decisions 86; config/clone_rig.json): beats 223-288.

From S8.1 (223) the floor is full again, 64 couples (the class's seven lanes and part A2's 57 social slots), every dancer but
the Follow a clone on two builds, one per role (M4's donors: lead fig 36 at 1.82 m, follow fig 25 at 1.68 m; decisions 38, 45,
46, 68), every couple in unison with the main couple (offsets 0) through the plan's items: SP 223, SP 229, SP 235, TUCK 241,
the hold at 247, XSP 248, XSP 256, SP 264; from 266.5 the floor frozen in SP 264's tap, held to 288 (rig_new rank 12).

How: one ClonePlan (a dance_steps.Plan, the class's machinery: patterns, simulation, footwork, posing) holds the main couple
(the Follow, her own body, with a lead clone) and one clone couple (a lead clone and a follow clone), both dancing lane 1's
items from the plan with the same styles (the class's own draws: lead1's for every lead, the Follow's for every follow) and
the same random streams (config/seeds.json "m5_clone_rig", one stream name per role), and the instructor (in the lead build).
The clone couple is solved once, off the floor, and placed on every other slot by a rigid move (rotated about z, never
mirrored), so every clone is in step with every other to the frame; the main couple is solved with them. The freeze: SP 264
planned whole, every step after its tap on 3 dropped and the plan's places held from 266.5; from 266.5's first frame every
joint is that frame's.

    solve (Blender):   blender -b --factory-startup --python blender/dance_clones.py -- solve [out]
    place (any numpy): python blender/dance_clones.py place <solve_dir>     (the class's and the crowd's spans, people.json)
    render (Blender):  blender -b --factory-startup --python blender/dance_clones.py -- render <clip> <b0> <b1> <cams> <out>
"""
import hashlib
import json
import math
import os
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import dance_steps as DS  # noqa: E402

# (the section's config: round 30's clone floor by default; CLONE_RIG=config/clone_rig_D.json for solve D, round 31; and
# CLONE_VARIANT=<lane> for D's montage variant D_k)
CL_PATH = os.environ.get("CLONE_RIG", "config/clone_rig.json")
CL = json.loads((ROOT / CL_PATH).read_text())
VARIANT = os.environ.get("CLONE_VARIANT")
SEEDS = json.loads((ROOT / "config" / "seeds.json").read_text())
_CLASS_SEED = SEEDS["main"]


def class_rng(name):
    """dance_steps.rng: the main seed (the class's own streams)."""
    return np.random.default_rng([_CLASS_SEED, sum(ord(c) * (i + 1) for i, c in enumerate(name))])


def clone_rng(name):
    """The rig's rng(name) for the clone floor: config/seeds.json "m5_clone_rig", and every couple's lane index dropped from
    the stream's name, so every couple draws the same numbers (the clones in step)."""
    import re
    nm = re.sub(r"lane\d+", "lane", name)
    return np.random.default_rng([SEEDS["m5_clone_rig"], sum(ord(c) * (i + 1) for i, c in enumerate(nm))])


def span_list():
    """[(name, [b0, b1]), ...]: the section's spans in order, the moving one first, the frozen one last."""
    return list(CL["spans"].items())


def T_of(b):
    g = DS.Grid(swing=DS.default_cfg()["swing"])
    return g.time(b)


def frame_of(b):
    """The class's frame for a beat (a Floor's frames: round(T(b) * 30))."""
    return int(round(T_of(b) * 30))


def plan_items():
    """Lane items_lane's items from config/m5_sequence.json, from the first after the starter up to the freeze."""
    P = json.loads((ROOT / "config" / "m5_sequence.json").read_text())
    items = sorted(P["lanes"][CL["items_lane"]]["items"], key=lambda it: it["b0"])
    b_first = CL["start_beat"] + CL["starter"]
    out = []
    for it in items:
        if it["b0"] < b_first:
            continue
        if it["kind"] == "freeze" or it["b0"] >= CL["freeze"]["b"]:
            break
        out.append(it)
    if not out or out[0]["b0"] != b_first:
        raise RuntimeError(f"the plan's lane {CL['items_lane']} has no item at {b_first}")
    return out


def couple_specs(dims, cfg):
    """The solved couples: the main couple at its lane (her lead a lead clone, or the body follow.lead_fig), the clone couple
    off the floor at source_y; for a montage variant (CLONE_VARIANT k: the plan's montage.variants) the Follow with lane k's
    lead in his own body at lane k, and lane 1's lead (follow.lead_fig) with lane k's follow, a follow clone, at lane 1."""
    B = CL["builds"]
    F = CL["follow"]
    W = DS.load_json("config/world.json")
    lx = cfg["geometry"]["lead_home_x"]
    y1 = W["class_line"]["lane_y"][F["lane"]]
    lead_fig = F.get("lead_fig", B["lead"]["solve_fig"])
    if VARIANT is not None:
        k = int(VARIANT)
        seq = json.loads((ROOT / "config" / "m5_sequence.json").read_text())
        body = next(s_["body"] for s_ in seq["montage"]["slots"] if s_["lane"] == k)
        fk = [x["follow"] for x in seq["lanes"][str(k)]["follows"] if x["b0"] <= CL["start_beat"]][-1]
        return [
            {"id": "main", "lead": f"lead{k}", "follow": F["name"], "lead_person": body["body_fig"],
             "follow_person": F["fig"], "O": [lx, W["class_line"]["lane_y"][k]], "u": [-1.0, 0.0]},
            {"id": "lane1", "lead": F["lead_name"], "follow": fk, "lead_person": lead_fig,
             "follow_person": B["follow"]["solve_fig"], "O": [lx, y1], "u": [-1.0, 0.0]},
        ]
    return [
        {"id": "main", "lead": F["lead_name"], "follow": F["name"], "lead_person": lead_fig,
         "follow_person": F["fig"], "O": [lx, y1], "u": [-1.0, 0.0]},
        {"id": "clone", "lead": "clone_lead", "follow": "clone_follow", "lead_person": B["lead"]["solve_fig"],
         "follow_person": B["follow"]["solve_fig"], "O": [lx, CL["source_y"]], "u": [1.0, 0.0]},
    ]


# ---------------------------------------------------------------- the plan

class ClonePlan(DS.Plan):
    """dance_steps.Plan for the clone floor: the main couple and one clone couple, both on lane 1's items, no drift, no
    rotations; the instructor at her spot."""

    def __init__(self, cfg, dims, grid=None, verbose=False):
        self.cfg = cfg
        self.grid = grid or DS.Grid(swing=cfg["swing"])
        self.world = DS.load_json("config/world.json")
        self.verbose = verbose
        self.tracks, self.links, self.couples, self.log = {}, [], [], []
        self.sw = cfg["swing"]
        self.phys = cfg["physics"]
        self.specs = couple_specs(dims, cfg)
        people = {s["lead_person"] for s in self.specs} | {s["follow_person"] for s in self.specs}
        self.dims = {p: dims.get(p, DS.DEFAULT_DIMS) for p in people}
        # the class's own styles (stream m3_dance_style2 from the main seed, drawn in the class's order)
        cast, main_lane = cfg["cast"], cfg["main_lane_start"]
        r = class_rng("m3_dance_style2")
        st = {}
        for i in range(len(cast["leads_by_lane"])):
            lv = cfg["levels"]["lead1"] if i == main_lane else cfg["levels"]["lead2"] if i == main_lane - 1 else None
            st[f"lead{i}"] = self._style(r, "lead", lv)
        for i in range(len(cast["follows_by_lane"])):
            lv = cfg["levels"]["follow"] if i == main_lane else None
            st[f"follow{i}"] = self._style(r, "follow", lv)
        st["instructor"] = self._style(r, "lead", 0.9)
        DS.rng = clone_rng
        F = CL["follow"]
        for s in self.specs:
            for role in ("lead", "follow"):
                nm = s[role]
                style = dict(st[F["lead_name"]] if role == "lead" else st[F["name"]])
                tr = DS.Track(nm, role, s[f"{role}_person"], style)
                tr.jit = clone_rng(f"m5_clone_jitter_{role}")
                tr.orn = clone_rng(f"m5_clone_orn_{role}")
                self.tracks[nm] = tr
        ins = DS.Track("instructor", "instructor", CL["builds"]["lead"]["solve_fig"], dict(st["instructor"]))
        ins.jit = clone_rng("m5_clone_jitter_instructor")
        ins.orn = clone_rng("m5_clone_orn_instructor")
        self.tracks["instructor"] = ins
        self.dims[ins.person] = dims.get(ins.person, DS.DEFAULT_DIMS)
        self.ear = CL.get("ear")
        self.main_follow = F["name"]
        self.lanes = [s["O"][1] for s in self.specs]
        self.start_b = CL["start_beat"]
        self.end_b = int(math.ceil(CL["freeze"]["to"])) + 2
        self.build_end = self.end_b
        self.rotations = []
        self.drift = {i: [] for i in range(len(self.specs))}
        self._build()
        self._freeze()
        self._simulate()
        self._derive()

    def drift_at(self, lane, t):
        return [0.0, 0.0, 0.0]

    def world_pt(self, lane, t, p):
        return np.asarray(p, float)

    def _feet_cache_path(self):
        h = hashlib.sha256()
        h.update(Path(DS.__file__).read_bytes())
        import inspect
        h.update(inspect.getsource(ClonePlan).encode())
        # (round 35: the whisper's lean, the half step and the ear are applied after the solve's frames, not in the plan, so
        # they are left out of the plan's key: a change to them no longer rebuilds the whip's footwork, 15 minutes)
        cl_ = {k: v for k, v in CL.items() if not k.lstrip("_").startswith(("whisper", "half_step", "ear"))}
        h.update(json.dumps({"main": _CLASS_SEED, "clone": SEEDS["m5_clone_rig"], "cl": cl_, "specs": self.specs,
                             "items": plan_items()}, sort_keys=True).encode())
        h.update((ROOT / "timing/timing_map.json").read_bytes())
        sizes = {str(p): {k: float(v) for k, v in d.items() if isinstance(v, (int, float))} for p, d in self.dims.items()}
        h.update(json.dumps([self.cfg, self.world, sizes, self.end_b, np.__version__], sort_keys=True).encode())
        return ROOT / "cache" / "dance_plan" / f"clones_{h.hexdigest()[:20]}.pkl"

    def _build(self):
        cfg = self.cfg
        self.t0 = self.T(self.start_b) - 2.5
        cps = []
        for i, s in enumerate(self.specs):
            lead, fol = self.tracks[s["lead"]], self.tracks[s["follow"]]
            c = DS.Couple(i, s["O"][1], lead, fol, np.array(s["u"], float), np.array(s["O"], float), self.dims, cfg)
            c.var = DS.rng(f"m3_dance_var_lane{i}")
            G = cfg["geometry"]
            c.S = G["pass_shift"][0] + (G["pass_shift"][1] - G["pass_shift"][0]) * float(c.var.random())
            c.spec = s
            c.k_seg = 0
            self._start_pose(c, self.t0)
            self._links(c, self.t0, two=False)
            cps.append(c)
        self.couples = cps
        items = plan_items()
        for c in cps:
            self._clone_items(c, items)
        ins = self.tracks["instructor"]
        I = self.world["class_line"]["instructor"]
        ins.key(self.t0, (I["x"], I["y"]), -90.0)
        ins.step(DS.StepEv(self.t0, self.t0, "L", "start", "start"))
        ins.step(DS.StepEv(self.t0, self.t0, "R", "start", "start"))
        ins.start_xy = np.array([I["x"], I["y"]])
        self._instructor(ins)

    def _clone_items(self, c, items):
        """The starter's weight changes from start_beat, then lane 1's items (patterns and holds) to the freeze; SP 264 (cut by
        the freeze in the plan) planned whole, cut in _freeze."""
        b0 = self.start_b
        first = items[0]
        c.next_pattern = first["name"] if first["kind"] == "pattern" else "SP"
        self._marks(c, b0, b0 + CL["starter"] - 1, "starter")
        names = []
        for i_, it in enumerate(items):
            nx = items[i_ + 1] if i_ + 1 < len(items) else None
            pv = items[i_ - 1] if i_ > 0 else None
            c.next_name = (nx.get("name") if nx["kind"] == "pattern" else nx["kind"]) if nx else None
            c.prev_name = (pv.get("name") if pv["kind"] == "pattern" else pv["kind"]) if pv else None
            if it["kind"] == "pattern":
                self._pattern(c, it["name"], it["b0"])
                names.append(it["name"])
            elif it["kind"] in ("hold", "wait"):
                c.next_pattern = nx["name"] if nx and nx["kind"] == "pattern" else "SP"
                self._marks(c, it["b0"], it["b0"] + int(it["len"]) - 1, it["kind"])
                names.append(it["kind"])
            else:
                raise RuntimeError(f"clone floor: the plan's {it['kind']} at {it['b0']} is not in the rig")
        c.seq.append((items[0]["b0"], names))
        c.events = [(self.T(items[0]["b0"]), f"clone floor {c.spec['id']}: {' '.join(names)}")]

    def _freeze(self):
        """No step after SP 264's tap (beat tap_beat) for anyone; every plan curve held from hold_from_b on (the places, the
        facing, the hands' connection, his frame), so the compression stops in the tap; the follows braked. Each lead's tap
        on 3 becomes a flat step (lead_tap_flat): his weight on both feet in the freeze (and his hips between them: _sway)."""
        F_ = CL["freeze"]
        tz = self.T(F_.get("hold_from_b", F_["b"]))
        t_tap = self.T(F_.get("steps_until_b", F_.get("tap_beat")))
        t_end = self.T(self.build_end + 2)
        for tr in self.tracks.values():
            n0 = len(tr.steps)
            tr.steps = [ev for ev in tr.steps if (ev.t_nom if ev.t_nom is not None else ev.t_plan) <= t_tap + 1e-6]
            if tr.role == "lead" and F_.get("lead_tap_flat"):
                for ev in tr.steps:
                    if ev.kind == "tap" and ev.t_nom is not None and abs(ev.t_nom - t_tap) < 1e-3:
                        ev.kind = "step"
            if tr.ck:
                cz = DS.Curve(tr.ck)
                pz = np.asarray(cz(tz), float)
                tr.ck = [(t, v) for t, v in tr.ck if t < tz - 1e-3] + [(tz, pz), (t_end, pz)]
            if tr.yk:
                tr.yk = sorted(tr.yk, key=lambda k: k[0])
                ts = np.array([k[0] for k in tr.yk])
                ys = np.array([k[1] for k in tr.yk])
                yz = float(np.interp(tz, ts, ys))
                cz_ = [k for k in tr.yk if k[0] <= tz]
                conn_ = cz_[-1][2] if cz_ else False
                tr.yk = [k for k in tr.yk if k[0] < tz - 1e-3] + [(tz, yz, conn_), (t_end, yz, conn_)]
            for cv in (tr.raise_r, tr.frame, tr.duck):
                vz = np.asarray(cv(tz), float)
                cv.k = [kv for kv in cv.k if kv[0] < tz - 1e-3]
                cv._ready = False
                cv.add(tz, vz)
                cv.add(t_end, vz)
            if tr.role == "follow":
                mu = self.phys["brake_mu"]
                tr.brake.k = [kv for kv in tr.brake.k if kv[0] < tz - 1e-3]
                tr.brake._ready = False
                tr.brake.add(tz, [mu])
                tr.brake.add(t_end, [mu])
            tr.events.append((tz, f"freeze from beat {CL['freeze']['b']}: {n0 - len(tr.steps)} later steps dropped"))
        for c in self.couples:
            for L in c.links.values():
                for cv in (L.w, L.r, L.tk, L.ar):
                    vz = np.asarray(cv(tz), float)
                    cv.k = [kv for kv in cv.k if kv[0] < tz - 1e-3]
                    cv._ready = False
                    cv.add(tz, vz)
                    cv.add(t_end, vz)


    def _sway(self, tr):
        """The rig's sway; then, for the leads and the instructor, from a quarter beat after the tap (when his tapped foot,
        flat, has landed) the weight on both feet: the weight curve eased to 0.5 and the hips put over the point between
        the feet (the full offset, not the hip action's share) over hips_both_s seconds."""
        DS.Plan._sway(self, tr)
        F_ = CL["freeze"]
        if tr.role not in ("lead", "instructor") or not F_.get("hips_both_s"):
            return
        tb = self.T(F_.get("steps_until_b", F_.get("tap_beat")) + 0.25)
        S, W = tr.sway, tr.weight
        ts = S.t0 + S.dt * np.arange(len(S.v))
        bl = np.clip((ts - tb) / F_["hips_both_s"], 0.0, 1.0)
        bl = bl * bl * (3 - 2 * bl)
        v = S.v.copy()
        w = np.asarray(W.v, float).copy()
        for j in np.nonzero(bl > 0)[0]:
            t = ts[j]
            X = tr.X(t)
            pL = tr.foot_at("L", t)[0]
            pR = tr.foot_at("R", t)[0]
            l = DS.left_of(float(tr.yaw(t)[0]))
            off = float(np.dot(0.5 * (pL + pR) - X, l))
            v[j] = (1 - bl[j]) * v[j] + bl[j] * off * l
            w[j] = (1 - bl[j]) * w[j] + bl[j] * 0.5
        tr.sway = DS.Samples(S.t0, S.dt, v)
        tr.weight = DS.Samples(W.t0, W.dt, w)


# ---------------------------------------------------------------- the solve (Blender)

def _clone_floor_class():
    import bpy
    from mathutils import Quaternion, Vector
    import dance as DA
    import dance_body as DB
    smooth01 = DA.smooth01

    class CloneFloor(DA.Floor):
        """dance.Floor for the clone floor: the ClonePlan, one local copy of the solve figure per dancer, over beats b0-b1."""

        def __init__(self, cfg, b0, b1, parent=None):
            self.cfg = cfg
            self.grid = DS.Grid(swing=cfg["swing"])
            g = self.grid
            self.b0, self.b1 = b0, b1
            self.t0, self.t1 = g.time(b0), g.time(b1)
            self.fps = g.fps
            self.frames = list(range(int(round(self.t0 * self.fps)), int(round(self.t1 * self.fps))))
            B = CL["builds"]
            sp_ = couple_specs(None, DS.default_cfg())
            people = sorted({s_["lead_person"] for s_ in sp_} | {s_["follow_person"] for s_ in sp_} | {B["lead"]["solve_fig"]})
            self.lib = DB.link_people(people)
            self.parent = parent or bpy.context.scene.collection
            self.coll = bpy.data.collections.new("clone_floor")
            self.parent.children.link(self.coll)
            dims, self.arms = {}, {}
            for p in people:
                c, rig = DB.local_copy(self.lib[p], f"clone_probe{p:02d}", self.coll)
                DB.scale_arms(rig, DB.Body(rig), cfg["body"]["arm_proportions"])
                dims[p] = DB.measure(c, rig, DB.Body(rig))
                for o in list(c.objects):
                    bpy.data.objects.remove(o)
                bpy.data.collections.remove(c)
            pcfg = DS.default_cfg()
            self.plan = ClonePlan(pcfg, dims, grid=self.grid)
            self.dancers = {}
            for name, tr in self.plan.tracks.items():
                c, rig = DB.local_copy(self.lib[tr.person], f"clone_{name}", self.coll)
                DB.scale_arms(rig, DB.Body(rig), cfg["body"]["arm_proportions"])
                c["dance_role"], c["dance_name"], c["dance_label"] = tr.role, name, name
                rig.name = f"clone_{name}_rig"
                self.dancers[name] = (EarDancer if CL.get("ear") else DA.Dancer)(name, tr, c, rig, cfg, dims[tr.person])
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

        def solve_frame(self, t, checks=True):
            # (each dancer knows the time and its partner, for the reel to her ear: EarDancer)
            if CL.get("ear"):
                for s_ in self.plan.specs:
                    ld_, fd_ = self.dancers.get(s_["lead"]), self.dancers.get(s_["follow"])
                    for d_, p_ in ((ld_, fd_), (fd_, ld_)):
                        if d_ is not None:
                            d_._t, d_._partner, d_._grid = t, p_, self.grid
            return super().solve_frame(t, checks)

    class EarDancer(DA.Dancer):
        """The reel to her ear (SPH 348, S11.8; round 31): in its window (config ear) the lead's upper body leans so his head
        comes beside hers, his face to her right ear, before the arms are solved (the hands keep their places); she looks
        ahead past his left shoulder, her right ear to him. Out of the window, the rig's own look."""

        def ear_w(self):
            E = CL["ear"]
            t = getattr(self, "_t", None)
            if t is None:
                return 0.0
            b = self._grid.beat_at(t)
            a0, a1 = E["in"]
            z0, z1 = E["out"]
            if b <= a0 or b >= z1:
                return 0.0
            if b < a1:
                return smooth01((b - a0) / (a1 - a0))
            if b <= z0:
                return 1.0
            return 1.0 - smooth01((b - z0) / (z1 - z0))

        def her_ear(self):
            """Her right ear (world): her head's REar point (dance_body.measure's face points) as her head stands now."""
            P = self._partner
            return P.body.M("Head") @ Vector(P.dims["face"]["REar"])

        def look(self, target, tilt=0.0):
            w = self.ear_w() if getattr(self, "_partner", None) is not None else 0.0
            if w <= 0:
                return super().look(target, tilt)
            E = CL["ear"]
            B = self.body
            if self.role == "follow":
                # she looks ahead, a little to her left past his shoulder: her right ear to him
                eye = B.mid("Head")
                f, l = self.state["f"], self.state["l"]
                be = math.radians(E["her_look_deg"])
                aw = (f * math.cos(be) + l * math.sin(be)).normalized() * 3.0
                return super().look(Vector(target).lerp(eye + aw, w), tilt)
            if self.role != "lead":
                return super().look(target, tilt)
            ear = self.her_ear()
            P = self._partner
            fP, lP = P.state["f"], P.state["l"]
            al = math.radians(E["alpha_deg"])
            # (beside her head, out from her right ear and a little ahead of it: alpha from her right toward her front)
            u = (-lP * math.cos(al) + fP * math.sin(al))
            u = Vector((u.x, u.y, 0.0)).normalized()
            # where his head's joint goes: beside her ear, his face toward it (the nose about d_ear from the ear)
            want = ear + u * (E["d_ear"] + E["nose_ahead"]) - Vector((0, 0, E["nose_up"]))
            if self._grid.beat_at(self._t) > E["out"][0]:
                # (on the way back he straightens out along the same line, away from her ear, not back across her face:
                # straight back, his nose passed 18 cm from hers; round 31)
                want = want + u * (1.0 - w) * E.get("out_away_m", 0.3)
            # (the spine's bones bend him toward it, each the least rotation taking its share of the way; then the neck turns
            # back so his head keeps the way it faced, upright, before the look turns his face to her ear: bent alone, his
            # face went down to the floor and flipped from frame to frame, round 31)
            def head_rot():
                return (B.M("Head").to_3x3() @ B.rest[DB.bn("Head")].to_3x3().inverted()).to_quaternion()
            q0 = head_rot()
            for _ in range(3):
                Hj = B.head("Head")
                D = want - Hj
                if D.length > E["max_lean_m"]:
                    D = D * (E["max_lean_m"] / D.length)
                D = D * w
                if D.length < 1e-4:
                    break
                for bname, share in E["chain"]:
                    pv = B.head(bname)
                    r = B.head("Head") - pv
                    if r.length < 1e-6:
                        continue
                    q = r.rotation_difference(r + D * share)
                    B.turn(bname, q)
                # his head turned back (about its own joint, or the neck when the neck isn't in the chain): his head as it
                # faced before the lean
                qn = q0 @ head_rot().inverted()
                B.turn(E.get("upright_bone", "Neck"), qn)
            # his face toward her ear (the rig's own look, its limits), lerped in with the window
            if os.environ.get("EAR_DEBUG"):
                Rh = B.M("Head").to_3x3() @ B.rest[DB.bn("Head")].to_3x3().inverted()
                fw = Rh @ Vector((0, -1, 0))
                tg_ = Vector(target).lerp(ear, w)
                d_ = tg_ - B.head("Head")
                yw = math.degrees(math.atan2(fw.x * d_.y - fw.y * d_.x, fw.x * d_.x + fw.y * d_.y))
                print(f"EARDBG {self.name} b={self._grid.beat_at(self._t):.3f} w={w:.2f} want-H={(want - B.head('Head')).length:.3f} "
                      f"fwd=({fw.x:.2f},{fw.y:.2f},{fw.z:.2f}) yaw_needed={yw:.1f} chest_f=({self.state['f'].x:.2f},{self.state['f'].y:.2f})",
                      flush=True)
            return super().look(Vector(target).lerp(ear, w), tilt)

    return CloneFloor


def CloneFloor(cfg, b0, b1, parent=None):
    return _clone_floor_class()(cfg, b0, b1, parent)


def set_whispers(DA):
    """The section's whisper (config whisper: round 33's lead-only lean) as dance.WHISPERS entries, one per leaning couple;
    and its half step (config half_step, round 34) as dance.HALF_STEPS entries, one per stepping lead."""
    H_ = CL.get("half_step")
    if H_:
        DA.HALF_STEPS = [dict({k: v for k, v in H_.items() if k != "pairs"}, lead=l_, follow=f_) for l_, f_ in H_["pairs"]]
    W_ = CL.get("whisper")
    if not W_:
        return
    DA.WHISPERS = [dict({k: v for k, v in W_.items() if k not in ("pairs", "lean")}, lead=l_, follow=f_, **W_.get("lean", {}))
                   for l_, f_ in W_["pairs"]]


def solve(out_dir):
    """The clone floor's solve over 223 to just past the freeze's first frame (one frame more), with the checks."""
    import bpy
    import dance as DA
    set_whispers(DA)
    cfg = DA.cfg_load()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = 30
    t_start = time.time()
    b0 = span_list()[0][1][0]
    b1 = CL["freeze"]["b"] + 0.25 if VARIANT is None else CL["montage"]["b"][1] + 0.25
    fl = CloneFloor(cfg, b0, b1)
    t_plan = time.time() - t_start
    fl.solve(checks=True, contacts=True)
    od = Path(out_dir)
    od.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(od / "joints_solved.npz", frames=np.array(fl.frames), names=np.array(list(fl.kp)),
                        **{f"kp_{k}": v for k, v in fl.kp.items()})
    summ = fl.summary()
    summ["solve_wall_s"] = round(time.time() - t_start, 1)
    summ["plan_wall_s"] = round(t_plan, 1)
    try:
        import resource
        summ["max_rss_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)
    except Exception:
        pass
    (od / "checks_solved.json").write_text(json.dumps(summ, indent=1, default=str))
    txt = list(fl.plan.log)
    for c in fl.plan.couples:
        txt.append(f"{c.spec['id']}: " + "; ".join(f"from beat {b}: {' '.join(s)}" for b, s in c.seq))
    geo = {c.spec["id"]: {k: round(float(v), 4) for k, v in c.geo.items()} for c in fl.plan.couples}
    txt.append("geometry: " + json.dumps(geo))
    (od / "plan.txt").write_text("\n".join(txt) + "\n")
    (od / "geometry.json").write_text(json.dumps({"geo": geo, "specs": fl.plan.specs}, indent=1))
    # the feet's planned keys round the freeze (for the balance check)
    feet = {}
    for nm, tr in fl.plan.tracks.items():
        feet[nm] = {F: [{"t": round(float(k.t), 4), "b": round(float(fl.grid.beat_at(k.t)), 3), "kind": k.kind,
                         "label": k.label, "pos": [round(float(x), 4) for x in np.asarray(k.pos)[:2]]}
                        for k in tr.feet[F] if fl.grid.beat_at(k.t) > CL["freeze"]["b"] - 4] for F in "LR"}
    (od / "feet_freeze.json").write_text(json.dumps(feet, indent=1))
    print(f"CLONES solved: {len(fl.dancers)} dancers, {len(fl.frames)} frames, plan {t_plan:.0f} s, all "
          f"{time.time() - t_start:.0f} s", flush=True)
    return fl


# ---------------------------------------------------------------- placing the clones (numpy)

def _rot(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])


def _pelvis(k):
    return (k[..., 8, :] + k[..., 11, :]) / 2


def targets(geo):
    """Every slot the clone couple is placed on: (lead name, follow name, rotation angle, the source point, the target
    point), the source point mapped onto the target. The class's lanes (but the main couple's): the lane's follow at 223 on
    her round-28 place, facing as she did (her side of her lead); part A2's slots: the slot's centre on the clone couple's
    centre (its lead's home and her anchor), the slot's angle, turned or not."""
    cfg = DS.default_cfg()
    seq = json.loads((ROOT / "config" / "m5_sequence.json").read_text())
    z = np.load(ROOT / "renders/m3/dance_round28/verse3/joints.npz")
    F = CL["follow"]
    A = geo["clone"]["A"]
    src_O = np.array([cfg["geometry"]["lead_home_x"], CL["source_y"], 0.0])
    out = []
    b = span_list()[0][1][0]
    # (a later section places the class's lanes as round 30 did: its clone follow's first frame as the source point)
    src_cls = None
    if CL.get("placement", {}).get("solve_dir"):
        Zp = np.load(ROOT / CL["placement"]["solve_dir"] / "joints_solved.npz")
        k0 = Zp["kp_clone_follow"][0]
        src_cls = [float((k0[8, 0] + k0[11, 0]) / 2), float((k0[8, 1] + k0[11, 1]) / 2), 0.0]
    for k, ln in seq["lanes"].items():
        if int(k) == F["lane"]:
            continue
        lead = ln["lead"]["dancer"]
        fol = [x["follow"] for x in ln["follows"] if x["b0"] <= b][-1]
        pf = _pelvis(z[f"kp_{fol}"][-1])
        pl = _pelvis(z[f"kp_{lead}"][-1])
        side = -1.0 if pf[0] < (pl[0] if abs(pl[1] - pf[1]) < 1.0 else cfg["geometry"]["lead_home_x"]) else 1.0
        ang = 0.0 if side > 0 else math.pi
        out.append({"lead": lead, "follow": fol, "slot": f"lane{k}", "class": True, "angle": ang,
                    "src": "follow_at_223", "dst": [float(pf[0]), float(pf[1]), 0.0], "turned": side < 0})
        if src_cls is not None:
            out[-1]["src_point"] = src_cls
    L = json.loads((ROOT / "renders/m4/crowd/take_f/layout.json").read_text())
    for s in L["couples"]:
        th = math.radians(s["theta_deg"]) + (math.pi if s["turned"] else 0.0)
        nd = CL.get("nudge", {}).get(s["id"], [0.0, 0.0])
        out.append({"lead": f"clone_lead_{s['id']}", "follow": f"clone_follow_{s['id']}", "slot": s["id"], "class": False,
                    "angle": th, "src": "centre", "dst": [float(s["cx"]) + nd[0], float(s["cy"]) + nd[1], 0.0],
                    "turned": bool(s["turned"]),
                    "src_point": (src_O + np.array([A / 2.0, 0.0, 0.0])).tolist()})
    return out


def place(solve_dir, class_root=None, crowd_root=None):
    """The camera plan's joints from the solve: the class's spans (renders/m3/dance/clones, freeze: the class's names, lane 1
    the main couple moved so the Follow is where round 28 left her at 223, every other lane a clone couple) and the crowd's
    (renders/m5/crowd_solved/clones, freeze: clone_lead_<slot>, clone_follow_<slot>), people.json's clone entries; the
    freeze span every frame the freeze's first. Written atomically (temporary file, then renamed)."""
    import dance_crowd as DC
    sd = Path(solve_dir)
    Z = np.load(sd / "joints_solved.npz")
    geo = json.loads((sd / "geometry.json").read_text())["geo"]
    fr = np.asarray(Z["frames"], int)
    kp = {str(n): Z[f"kp_{n}"].astype(np.float32) for n in Z["names"]}
    (sp_move, (c0, c1)), (sp_hold, _bz) = span_list()
    f0, fz, f2 = frame_of(c0), frame_of(CL["freeze"]["b"]), frame_of(CL["freeze"]["to"])
    if fr[0] != f0 or fr[-1] < fz:
        raise SystemExit(f"the solve's frames {fr[0]}-{fr[-1]} don't cover {f0}-{fz}")
    i_z = int(np.where(fr == fz)[0][0])
    F = CL["follow"]
    # the main couple moved (in xy) so the Follow's pelvis at 223 is round 28's at the last frame before it
    z28 = np.load(ROOT / "renders/m3/dance_round28/verse3/joints.npz")
    p28 = _pelvis(z28[f"kp_{F['name']}"][-1])
    p0 = _pelvis(kp[F["name"]][0])
    d_main = np.array([p28[0] - p0[0], p28[1] - p0[1], 0.0], np.float32)
    cls = {F["name"]: kp[F["name"]] + d_main, F["lead_name"]: kp[F["lead_name"]] + d_main, "instructor": kp["instructor"]}
    crowd = {}
    placed = []
    src_l, src_f = kp["clone_lead"], kp["clone_follow"]
    pf0 = _pelvis(src_f[0])
    for t in targets(geo):
        R = _rot(t["angle"]).astype(np.float32)
        sp = np.array(t.get("src_point", [pf0[0], pf0[1], 0.0]), np.float32)
        dst = np.array(t["dst"], np.float32)
        lt = (src_l - sp) @ R.T + dst
        ft = (src_f - sp) @ R.T + dst
        if t["class"]:
            cls[t["lead"]], cls[t["follow"]] = lt, ft
        else:
            crowd[t["lead"]], crowd[t["follow"]] = lt, ft
        placed.append({k: t[k] for k in ("lead", "follow", "slot", "class", "turned")} | {"angle_deg": round(math.degrees(t["angle"]) % 360, 2)})
    report = {"main_moved_m": [round(float(x), 4) for x in d_main[:2]], "follow_at_223_round28": [round(float(x), 4) for x in p28],
              "frames": {sp_move: [f0, fz - 1], sp_hold: [fz, f2 - 1]}, "placed": placed, "config": CL_PATH}

    def spans(arrs):
        a = {n: v[: i_z] for n, v in arrs.items()}
        held = {n: np.repeat(v[i_z: i_z + 1], f2 - fz, axis=0) for n, v in arrs.items()}
        return a, held
    ca, ch = spans(cls)
    ra, rh = spans(crowd)
    fr_c = np.arange(f0, fz)
    fr_z = np.arange(fz, f2)
    class_root = Path(class_root or ROOT / "renders/m3/dance")
    crowd_root = Path(crowd_root or ROOT / "renders/m5/crowd_solved")
    for root, (A_, H_) in ((class_root, (ca, ch)), (crowd_root, (ra, rh))):
        for sp_, fr_, arr in ((sp_move, fr_c, A_), (sp_hold, fr_z, H_)):
            od = root / sp_
            od.mkdir(parents=True, exist_ok=True)
            names = sorted(arr)
            DC.save_npz_atomic(od / "joints.npz", frames=fr_, names=np.array(names),
                               **{f"kp_{n}": arr[n] for n in names})
    # people.json: the clone entries (the class's names keep their cast entries in the camera plan; their bodies from 223
    # are listed in renders/m3/dance/clones/clones.json)
    skins = json.loads((ROOT / "config/m5_figure_skins.json").read_text())["figures"]
    B = CL["builds"]
    pj = crowd_root / "people.json"
    people = json.loads(pj.read_text()) if pj.exists() else {}
    for t in placed:
        if t["class"]:
            continue
        for role in ("lead", "follow"):
            b_ = B[role]
            tex = skins.get(str(b_["donor"]), {}).get("skin_tex", "")
            other = "follow" if role == "lead" else "lead"
            people[t[role]] = {
                "role": role, "skin": skins.get(str(b_["donor"]), {}).get("skin", "light"), "woman": "female" in tex,
                "age": tex.split("_")[0] if tex else None, "partner": t[other], "slot": t["slot"], "fig": b_["donor"],
                "solve_fig": b_["solve_fig"], "height_m": b_["height_m"], "build": role, "clone": True, "crowd": True,
                "turned": t["turned"], "start_beat": CL.get("clones_from", c0), "leave_beat": CL["freeze"]["to"]}
    DC.write_text_atomic(pj, json.dumps(people, indent=1))
    cl_meta = {"_what": f"Who wears which body from {c0} ({CL_PATH}). The class's names keep their cast entries; every one "
                        f"but the Follow is a clone (her lead: {F.get('lead_fig', 'the lead clone')} as solved).",
               "clones": {n: ("lead" if (n.startswith("lead") or n == "instructor") else "follow")
                          for n in cls if n != F["name"] and not (F.get("lead_fig") and n == F["lead_name"])},
               "own_bodies": {F["name"]: F["fig"]} | ({F["lead_name"]: F["lead_fig"]} if F.get("lead_fig") else {}),
               "builds": B, "follow": F["name"], "report": report}
    for sp_ in (sp_move, sp_hold):
        DC.write_text_atomic(class_root / sp_ / "clones.json", json.dumps(cl_meta, indent=1))
    DC.write_text_atomic(sd / "place.json", json.dumps(report, indent=1))
    return report


def place_variants(class_root=None):
    """D's montage variants (D_k) for the camera plan and the edit: renders/m3/dance/montage_k<k>/joints.npz on D's frames
    304-340, the class's names (lane k: lane k's lead in his own body and the Follow; lane 1: lane 1's lead and lane k's
    follow; every other lane and the instructor as D has them; the crowd's clones as D: renders/m5/crowd_solved/final), and
    montage.json: the variants, the plan's cuts (montage.slots) and how far her body jumps at each cut. Each variant's
    lane-k couple is moved (in the slot's plane) by the one offset that brings her closest to D's Follow at its cuts, in her
    lane's own frame; its lane-1 couple by D's main couple's move. Atomic."""
    import dance_crowd as DC
    class_root = Path(class_root or ROOT / "renders/m3/dance")
    seq = json.loads((ROOT / "config/m5_sequence.json").read_text())
    W = DS.load_json("config/world.json")
    LY = W["class_line"]["lane_y"]
    F = CL["follow"]
    m0, m1 = CL["montage"]["b"]
    f0, f1 = frame_of(m0), frame_of(m1)
    ZD = np.load(class_root / "final" / "joints.npz")
    frD = np.asarray(ZD["frames"], int)
    iD = slice(int(np.where(frD == f0)[0][0]), int(np.where(frD == f1 - 1)[0][0]) + 1)
    D = {str(n): ZD[f"kp_{n}"][iD].astype(np.float32) for n in ZD["names"]}
    pl = json.loads((ROOT / CL["solve_dir"] / "place.json").read_text())
    d_main = np.array([pl["main_moved_m"][0], pl["main_moved_m"][1], 0.0], np.float32)
    slots = seq["montage"]["slots"]
    lane_of = {"D": F["lane"]}
    V = {"D": D}
    info = {}
    for k in CL["montage"]["variants"]:
        sd = ROOT / f"{CL['solve_dir']}_k{k}"
        Z = np.load(sd / "joints_solved.npz")
        fr = np.asarray(Z["frames"], int)
        i_ = slice(int(np.where(fr == f0)[0][0]), int(np.where(fr == f1 - 1)[0][0]) + 1)
        kp = {str(n): Z[f"kp_{n}"][i_].astype(np.float32) for n in Z["names"]}
        G_ = json.loads((sd / "geometry.json").read_text())
        main = G_["specs"][0]
        lane1 = G_["specs"][1]
        # her offset: in her lane's frame, the mean over this variant's cut frames of D's Follow less hers
        cuts_k = sorted({b_ for s_ in slots if s_["lane"] == k for b_ in (s_["b0"], s_["b1"])})
        idx = [frame_of(b_) - f0 for b_ in cuts_k if f0 <= frame_of(b_) < f1]
        pD = _pelvis(D[F["name"]][idx]) - np.array([0.0, LY[F["lane"]], 0.0], np.float32)
        pV = _pelvis(kp[F["name"]][idx]) - np.array([0.0, LY[k], 0.0], np.float32)
        off = (pD - pV).mean(0)
        off[2] = 0.0
        out = dict(D)
        for n in (main["lead"], main["follow"]):
            out[n] = kp[n] + off
        for n in (lane1["lead"], lane1["follow"]):
            out[n] = kp[n] + d_main
        V[f"k{k}"] = out
        lane_of[f"k{k}"] = k
        od = class_root / f"montage_k{k}"
        od.mkdir(parents=True, exist_ok=True)
        names = sorted(out)
        DC.save_npz_atomic(od / "joints.npz", frames=np.arange(f0, f1), names=np.array(names),
                           **{f"kp_{n}": out[n] for n in names})
        info[f"k{k}"] = {"path": str((od / "joints.npz").relative_to(ROOT)), "lane": k, "lead": main["lead"],
                         "lead_body_fig": main["lead_person"], "her_lane": k, "lane1_lead": lane1["lead"],
                         "lane1_follow": lane1["follow"], "lane1_follow_build": "follow",
                         "her_offset_m": [round(float(x), 4) for x in off[:2]],
                         "geometry": G_["geo"]}
    # the plan's cuts: D's picture, then each slot's variant, back to D between slots
    seqc = []
    prev = "D"
    for s_ in sorted(slots, key=lambda x: x["b0"]):
        if seqc and seqc[-1]["b_end"] < s_["b0"] and prev != "D":
            seqc.append({"b": seqc[-1]["b_end"], "from": prev, "to": "D"})
            prev = "D"
        seqc.append({"b": s_["b0"], "b_end": s_["b1"], "from": prev, "to": f"k{s_['lane']}", "lead": s_["lead"]})
        prev = f"k{s_['lane']}"
    seqc.append({"b": seqc[-1]["b_end"], "from": prev, "to": "D"})
    for c in seqc:
        i = frame_of(c["b"]) - f0
        a_, b_ = V[c["from"]][F["name"]][i], V[c["to"]][F["name"]][i]
        a_ = a_ - np.array([0.0, LY[lane_of[c["from"]]], 0.0], np.float32)
        b_ = b_ - np.array([0.0, LY[lane_of[c["to"]]], 0.0], np.float32)
        j = np.linalg.norm(a_ - b_, axis=1)
        c["her_jump_m"] = {"pelvis": round(float(np.linalg.norm(_pelvis(a_) - _pelvis(b_))), 4),
                           "body_largest": round(float(j[:24].max()), 4), "body_median": round(float(np.median(j[:24])), 4),
                           "hands_largest": round(float(j[24:].max()), 4), "head": round(float(j[0]), 4)}
    meta = {"_what": "Round 31: D's montage variants (config/m5_sequence.json montage; CLONE_RIG=config/clone_rig_D.json "
                     "CLONE_VARIANT=k). Each file is the class on D's frames 304-340 with the Follow in lane k (lane k's lead "
                     "in his own body) and lane k's follow in lane 1; the crowd's clones are D's (renders/m5/crowd_solved/"
                     "final). The edit cuts D's picture to the variant at each slot's first beat and back (cuts). Her jumps "
                     "at the cuts are measured in her lane's own frame (her lane's y taken off).",
            "frames": [f0, f1 - 1], "beats": [m0, m1], "D": "renders/m3/dance/final/joints.npz",
            "crowd": "renders/m5/crowd_solved/final/joints.npz", "variants": info, "cuts": seqc}
    DC.write_text_atomic(class_root / "montage.json", json.dumps(meta, indent=1))
    return meta


def bridge(class_root=None, crowd_root=None, prev="freeze"):
    """The bridge (CL bridge: 288-304, no floor in frame): the camera plan's frames run on without a gap, so the class and
    the crowd carry the last frozen frame of the span before (round 30's freeze) to the frame before 304. Atomic."""
    import dance_crowd as DC
    b0, b1 = CL["bridge"]
    fr = np.arange(frame_of(b0), frame_of(b1))
    out = {}
    for root in (Path(class_root or ROOT / "renders/m3/dance"), Path(crowd_root or ROOT / "renders/m5/crowd_solved")):
        Z = np.load(root / prev / "joints.npz")
        if int(Z["frames"][-1]) + 1 != int(fr[0]):
            raise SystemExit(f"{root / prev}: ends at {Z['frames'][-1]}, the bridge starts at {fr[0]}")
        names = [str(n) for n in Z["names"]]
        od = root / "bridge"
        od.mkdir(parents=True, exist_ok=True)
        DC.save_npz_atomic(od / "joints.npz", frames=fr, names=np.array(names),
                           **{f"kp_{n}": np.repeat(Z[f"kp_{n}"][-1:], len(fr), axis=0) for n in names})
        out[str(root)] = {"frames": [int(fr[0]), int(fr[-1])], "dancers": len(names), "held_from": int(Z["frames"][-1])}
    return out


# ---------------------------------------------------------------- review renders (Blender)

def render(name, b0, b1, cams, out_root, size=None):
    """A review render of the clone floor (Blender): before 223 the class as the pipeline solves it (round 28's dance), from
    223 the clone floor's solve, the clone couple instanced on every other slot (collection instances, the placing's moves),
    the main couple moved as placed; from the freeze's first frame that frame held. The Follow in her own look, the two
    builds in two flat tones (config clone_tones). Cameras: wide (config cameras.wide), top (the whole floor from above),
    east (a low view along the east columns, where turned slots stand next to unturned ones), topeast (that corner from
    above)."""
    import bpy
    from mathutils import Matrix
    import dance as DA
    import dance_crowd as DC
    cfg = DA.cfg_load()
    world = DS.load_json("config/world.json")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = 30
    DA.stage(world)
    t0 = time.time()
    s0 = span_list()[0][1][0]
    f223, fz = frame_of(s0), frame_of(CL["freeze"]["b"])

    def keyhide(objs, f_show, f_hide):
        for o in objs:
            for v, fr_ in ((True, f_show - 1), (False, f_show)) if f_show is not None else ():
                o.hide_render = v
                o.keyframe_insert("hide_render", frame=fr_)
            if f_hide is not None:
                for v, fr_ in ((False, f_hide - 1), (True, f_hide)):
                    o.hide_render = v
                    o.keyframe_insert("hide_render", frame=fr_)
    frames = list(range(frame_of(b0), frame_of(b1)))
    if b0 < s0:
        info = DA.add_dancers(span=(DC.beat_bar(b0), DC.beat_bar(s0)), into_current=True,
                              checks=False, contacts=False)
        keyhide([o for d in info["floor"].dancers.values() for o in d.coll.objects], None, f223)
    fl = CloneFloor(cfg, max(b0, s0), min(b1, CL["freeze"]["b"] + 0.25))
    fl.solve(checks=False, contacts=False)
    SD_ = ROOT / CL.get("solve_dir", "renders/m3/clones_solve")
    pl = json.loads((SD_ / "place.json").read_text())
    geo = json.loads((SD_ / "geometry.json").read_text())["geo"]
    tones = {}
    for role, rgb in CL["clone_tones"].items():
        m = bpy.data.materials.new(f"clone_{role}")
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Base Color"].default_value = (*rgb, 1)
        bs.inputs["Roughness"].default_value = 0.7
        tones[role] = m
    F = CL["follow"]
    shown = []
    for nm, d in fl.dancers.items():
        role = "follow" if d.track.role == "follow" else "lead"
        for o in d.coll.objects:
            if o.type == "MESH" and nm != F["name"]:
                for sl in o.material_slots:
                    sl.link = "OBJECT"
                    sl.material = tones[role]
        if nm in (F["name"], F["lead_name"]):
            d.rig.location = (pl["main_moved_m"][0], pl["main_moved_m"][1], 0.0)
        if nm not in ("clone_lead", "clone_follow"):
            shown += list(d.coll.objects)
    # the clone couple as a collection instanced on every slot
    src = bpy.data.collections.new("clone_couple_src")
    for nm in ("clone_lead", "clone_follow"):
        c_ = fl.dancers[nm].coll
        for par in list(c_.users_collection if hasattr(c_, "users_collection") else []):
            pass
        fl.coll.children.unlink(c_)
        src.children.link(c_)
    sp_default = None
    for t in targets(geo):
        ang = t["angle"]
        R = Matrix.Rotation(ang, 4, "Z")
        if t.get("src_point") is not None:
            sp = np.array(t["src_point"])
        else:
            if sp_default is None:
                Z = np.load(SD_ / "joints_solved.npz")
                k = Z["kp_clone_follow"][0]
                sp_default = np.array([(k[8, 0] + k[11, 0]) / 2, (k[8, 1] + k[11, 1]) / 2, 0.0])
            sp = sp_default
        dst = np.array(t["dst"])
        c_, s_ = math.cos(ang), math.sin(ang)
        tr_ = dst - np.array([c_ * sp[0] - s_ * sp[1], s_ * sp[0] + c_ * sp[1], 0.0])
        e = bpy.data.objects.new(f"inst_{t['slot']}", None)
        e.instance_type = "COLLECTION"
        e.instance_collection = src
        e.matrix_world = Matrix.Translation(tuple(tr_)) @ R
        sc.collection.objects.link(e)
        shown.append(e)
    if frames[0] < f223:
        keyhide(shown, f223, None)
    print(f"CLONES render scene {name}: {len(targets(geo))} slots instanced, {time.time() - t0:.0f} s", flush=True)
    C_ = cfg["cameras"]
    out = {}
    if "wide" in cams:
        W = C_["wide"]
        cam = DA.make_camera("cam_wide", W["lens"])
        cam.location = W["loc"]
        cam.rotation_euler = DA.look_rot(W["loc"], W["aim"])
        out["wide"] = cam
    if "top" in cams:
        cam = DA.make_camera("cam_top", 50.0)
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = 28.0
        cam.location = (0.0, 0.0, 30.0)
        cam.rotation_euler = (0.0, 0.0, math.radians(90))
        out["top"] = cam
    if "east" in cams:
        cam = DA.make_camera("cam_east", 24.0)
        cam.location = (9.6, 3.0, 2.3)
        cam.rotation_euler = DA.look_rot(cam.location, (3.6, 10.2, 0.9))
        out["east"] = cam
    if "topeast" in cams:
        cam = DA.make_camera("cam_topeast", 50.0)
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = 10.0
        cam.location = (4.4, 8.6, 30.0)
        cam.rotation_euler = (0.0, 0.0, math.radians(90))
        out["topeast"] = cam
    Rr = cfg["render"]
    DA.render_settings(tuple(size or Rr["preview_size"]), Rr["preview_samples"])
    for k, cam in out.items():
        sc.camera = cam
        od = Path(out_root) / name / k
        od.mkdir(parents=True, exist_ok=True)
        t1 = time.time()
        last = None
        for f in frames:
            fe = min(f, fz)
            if fe == last and f > fz:
                import shutil
                shutil.copyfile(od / f"{f - 1:04d}.png", od / f"{f:04d}.png")
                continue
            sc.frame_set(fe)
            sc.render.filepath = str(od / f"{f:04d}.png")
            bpy.ops.render.render(write_still=True)
            last = fe
        print(f"CLONES render {name} {k}: {len(frames)} frames in {time.time() - t1:.0f} s", flush=True)
    (Path(out_root) / name / "frames.json").write_text(json.dumps({"frames": frames, "b": [b0, b1], "cams": list(out),
                                                                   "freeze_frame": fz}))


def render_D(name, b0, b1, cams, out_root, variant=None, pre=1.0, size=None):
    """Round 31's review renders of solve D (Blender; CLONE_RIG=config/clone_rig_D.json): D's floor solved over the window
    (from pre beats before it, rendering only the window), the clone couple instanced on every slot, the main couple moved as
    placed, the freeze's first frame held. With variant k (a montage variant D_k): D's main couple hidden and lane k's
    instance left out, and the variant's two couples solved beside it (the Follow with lane k's lead in his own body, moved
    by montage.json's offset; lane 1's lead with lane k's follow, moved as D's main couple). The Follow and the two named
    leads (lane 1's, lane k's) in their own figures' looks, the clones in the builds' two tones. Cameras: wide, top, her (a
    medium from the -Y side of her lane, her lane's y), earA / earB (close on the heads at 352, from the -Y and +Y sides
    of lane 1)."""
    global VARIANT
    import bpy
    from mathutils import Matrix
    import dance as DA
    set_whispers(DA)
    cfg = DA.cfg_load()
    world = DS.load_json("config/world.json")
    LY = world["class_line"]["lane_y"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = 30
    DA.stage(world)
    t0 = time.time()
    fz = frame_of(CL["freeze"]["b"])
    frames = list(range(frame_of(b0), frame_of(b1)))
    SD_ = ROOT / CL["solve_dir"]
    pl = json.loads((SD_ / "place.json").read_text())
    geo = json.loads((SD_ / "geometry.json").read_text())["geo"]
    F = CL["follow"]
    VARIANT = None
    fl = CloneFloor(cfg, max(b0 - pre, span_list()[0][1][0]), min(b1, CL["freeze"]["b"] + 0.25))
    fl.solve(checks=False, contacts=False)
    tones = {}
    for role, rgb in CL["clone_tones"].items():
        m = bpy.data.materials.new(f"clone_{role}")
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Base Color"].default_value = (*rgb, 1)
        bs.inputs["Roughness"].default_value = 0.7
        tones[role] = m
    own = {F["name"], F["lead_name"]}

    def dress(fl_, own_):
        for nm, d in fl_.dancers.items():
            role = "follow" if d.track.role == "follow" else "lead"
            if nm in own_:
                continue
            for o in d.coll.objects:
                if o.type == "MESH":
                    for sl in o.material_slots:
                        sl.link = "OBJECT"
                        sl.material = tones[role]
    dress(fl, own)
    for nm in (F["name"], F["lead_name"]):
        fl.dancers[nm].rig.location = (pl["main_moved_m"][0], pl["main_moved_m"][1], 0.0)
    her_lane = F["lane"]
    skip = set()
    vf = None
    if variant is not None:
        M = json.loads((ROOT / "renders/m3/dance/montage.json").read_text())
        info = M["variants"][f"k{variant}"]
        for nm in (F["name"], F["lead_name"]):
            for o in fl.dancers[nm].coll.objects:
                o.hide_render = True
        skip.add(f"lane{variant}")
        VARIANT = str(variant)
        vf = CloneFloor(cfg, max(b0 - pre, span_list()[0][1][0]), min(b1, CL["montage"]["b"][1]))
        VARIANT = None
        vf.solve(checks=False, contacts=False)
        dress(vf, {F["name"], F["lead_name"], info["lead"]})
        off = info["her_offset_m"]
        for nm in (info["lead"], F["name"]):
            vf.dancers[nm].rig.location = (off[0], off[1], 0.0)
        for nm in (info["lane1_lead"], info["lane1_follow"]):
            vf.dancers[nm].rig.location = (pl["main_moved_m"][0], pl["main_moved_m"][1], 0.0)
        her_lane = variant
    if os.environ.get("D_SOLO"):
        # (round 35's test views: the main couple alone, everyone else hidden, so a far camera sees their silhouette)
        for nm, d in fl.dancers.items():
            if nm not in own:
                for o in d.coll.objects:
                    o.hide_render = True
        skip |= {t["slot"] for t in targets(geo)}
    src = bpy.data.collections.new("clone_couple_src")
    for nm in ("clone_lead", "clone_follow"):
        c_ = fl.dancers[nm].coll
        fl.coll.children.unlink(c_)
        src.children.link(c_)
    Zs = np.load(SD_ / "joints_solved.npz")
    Zp = np.load(ROOT / CL["placement"]["solve_dir"] / "joints_solved.npz")
    for t in targets(geo):
        if t["slot"] in skip:
            continue
        ang = t["angle"]
        sp = np.array(t["src_point"])
        dst = np.array(t["dst"])
        c_, s_ = math.cos(ang), math.sin(ang)
        tr_ = dst - np.array([c_ * sp[0] - s_ * sp[1], s_ * sp[0] + c_ * sp[1], 0.0])
        e = bpy.data.objects.new(f"inst_{t['slot']}", None)
        e.instance_type = "COLLECTION"
        e.instance_collection = src
        e.matrix_world = Matrix.Translation(tuple(tr_)) @ Matrix.Rotation(ang, 4, "Z")
        sc.collection.objects.link(e)
    print(f"CLONES render scene {name}: variant {variant}, {time.time() - t0:.0f} s", flush=True)
    out = {}
    C_ = cfg["cameras"]
    if "wide" in cams:
        W = C_["wide"]
        cam = DA.make_camera("cam_wide", W["lens"])
        cam.location = W["loc"]
        cam.rotation_euler = DA.look_rot(W["loc"], W["aim"])
        out["wide"] = cam
    if "top" in cams:
        cam = DA.make_camera("cam_top", 50.0)
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = 28.0
        cam.location = (0.0, 0.0, 30.0)
        cam.rotation_euler = (0.0, 0.0, math.radians(90))
        out["top"] = cam
    if "her" in cams:
        cam = DA.make_camera("cam_her", 28.0)
        y = LY[her_lane]
        cam.location = (-0.35, y - 2.3, 3.3)
        cam.rotation_euler = DA.look_rot(cam.location, (-0.35, y, 0.9))
        out["her"] = cam
    if "earA" in cams or "earB" in cams:
        Zf = np.load(ROOT / "renders/m3/dance/final/joints.npz")
        i_ = int(np.where(Zf["frames"] == frame_of(352.0))[0][0])
        hd = np.concatenate([Zf[f"kp_{F['name']}"][i_, [0, 14, 15, 16, 17]], Zf[f"kp_{F['lead_name']}"][i_, [0, 14, 15, 16, 17]]]).mean(0)
        for nm_, sg in (("earA", -1.0), ("earB", 1.0)):
            if nm_ in cams:
                cam = DA.make_camera(f"cam_{nm_}", 45.0)
                cam.location = (float(hd[0]), float(hd[1]) + sg * 1.7, float(hd[2]) + 0.05)
                cam.rotation_euler = DA.look_rot(cam.location, (float(hd[0]), float(hd[1]), float(hd[2]) - 0.12))
                out[nm_] = cam
    if any(c_ in cams for c_ in ("wA", "wB", "farA", "farB", "farC", "farD")):
        # round 35's views of the whisper in the whip at 348 (the main couple's heads, from D_CAM_JOINTS: the solve's joints
        # or the placed span's): wA / wB close, from her side and from his, 55 degrees off the line between their heads,
        # following them (the line smoothed over half a second); farA-D from 6 m at eye height, still, on the class line's
        # -Y, +Y, -X and +X sides of where their heads are at the words' middle (351)
        Zc = np.load(ROOT / os.environ.get("D_CAM_JOINTS", "renders/m3/dance/final/joints.npz"))
        zf = np.asarray(Zc["frames"], int)
        # (a solve's joints are where the solve has the main couple; the render moves them as the placing does)
        mv_ = np.zeros(3)
        if "joints_solved" in os.environ.get("D_CAM_JOINTS", ""):
            mv_ = np.array([pl["main_moved_m"][0], pl["main_moved_m"][1], 0.0])
        HL = Zc[f"kp_{F['lead_name']}"][:, [0, 14, 15, 16, 17]].mean(1).astype(float) + mv_
        HF = Zc[f"kp_{F['name']}"][:, [0, 14, 15, 16, 17]].mean(1).astype(float) + mv_
        k_ = np.ones(15) / 15.0
        sm = lambda x: np.stack([np.convolve(np.pad(x[:, j], 7, mode="edge"), k_, mode="valid") for j in range(3)], 1)
        HLs, HFs = sm(HL), sm(HF)
        for nm_, sgn in (("wA", 1.0), ("wB", -1.0)):
            if nm_ not in cams:
                continue
            cam = DA.make_camera(f"cam_{nm_}", 45.0)
            for f in frames:
                i = int(np.clip(np.searchsorted(zf, min(f, fz)), 0, len(zf) - 1))
                M = (HLs[i] + HFs[i]) / 2.0
                u = (HFs[i] - HLs[i]) * sgn
                u[2] = 0.0
                u /= max(np.linalg.norm(u), 1e-6)
                c_, s_ = math.cos(math.radians(55)), math.sin(math.radians(55))
                d = np.array([u[0] * c_ - u[1] * s_, u[0] * s_ + u[1] * c_, 0.0])
                loc = M + d * 1.7 + np.array([0.0, 0.0, 0.12])
                cam.location = tuple(loc)
                cam.rotation_euler = DA.look_rot(tuple(loc), tuple(M - np.array([0.0, 0.0, 0.08])))
                cam.keyframe_insert("location", frame=f)
                cam.keyframe_insert("rotation_euler", frame=f)
            out[nm_] = cam
        i51 = int(np.argmin(np.abs(zf - frame_of(351.0))))
        M51 = (HL[i51] + HF[i51]) / 2.0
        for nm_, dv in (("farA", (0.0, -1.0)), ("farB", (0.0, 1.0)), ("farC", (-1.0, 0.0)), ("farD", (1.0, 0.0))):
            if nm_ in cams:
                cam = DA.make_camera(f"cam_{nm_}", 50.0)
                cam.location = (float(M51[0]) + 6.0 * dv[0], float(M51[1]) + 6.0 * dv[1], 1.6)
                cam.rotation_euler = DA.look_rot(cam.location, (float(M51[0]), float(M51[1]), float(M51[2]) - 0.35))
                out[nm_] = cam
    Rr = cfg["render"]
    DA.render_settings(tuple(size or Rr["preview_size"]), Rr["preview_samples"])
    for k, cam in out.items():
        sc.camera = cam
        od = Path(out_root) / name / k
        od.mkdir(parents=True, exist_ok=True)
        t1 = time.time()
        last = None
        for f in frames:
            fe = min(f, fz)
            if fe == last and f > fz:
                import shutil
                shutil.copyfile(od / f"{f - 1:04d}.png", od / f"{f:04d}.png")
                continue
            sc.frame_set(fe)
            sc.render.filepath = str(od / f"{f:04d}.png")
            bpy.ops.render.render(write_still=True)
            last = fe
        print(f"CLONES render {name} {k}: {len(frames)} frames in {time.time() - t1:.0f} s", flush=True)
    (Path(out_root) / name / "frames.json").write_text(json.dumps({"frames": frames, "b": [b0, b1], "cams": list(out),
                                                                   "freeze_frame": fz, "variant": variant}))


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    cmd = argv[0] if argv else "items"
    os.chdir(ROOT)
    if cmd == "items":
        for it in plan_items():
            print(it["kind"], it.get("name"), it["b0"], it["len"])
    elif cmd == "solve":
        solve(argv[1] if len(argv) > 1 else str(ROOT / "renders/m5/clones_solve"))
    elif cmd == "variants":
        m_ = place_variants()
        print(json.dumps({"variants": {k: v["her_offset_m"] for k, v in m_["variants"].items()}, "cuts": m_["cuts"]}, indent=1))
    elif cmd == "bridge":
        print(json.dumps(bridge(), indent=1))
    elif cmd == "renderD":
        render_D(argv[1], float(argv[2]), float(argv[3]), argv[4].split(","), argv[5],
                 variant=(int(argv[6]) if len(argv) > 6 and argv[6] != "-" else None))
    elif cmd == "render":
        render(argv[1], float(argv[2]), float(argv[3]), argv[4].split(","), argv[5])
    elif cmd == "place":
        print(json.dumps(place(argv[1], *(argv[2:4])), indent=1)[:3000])
