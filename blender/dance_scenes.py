"""The third dancer and the door scene (round 32, decisions 90; config/scenes_rig.json).

- The third dancer on the floor (S5.1, rig_new rank 6): a shadow track at the Follow's right shoulder, about 0.35 m behind
  and 0.25 m out, facing as she faces, stepping on her steps, from her own solved track in the class's plan (beats 120-135,
  planned from 118 off screen). A lone track on the rig's machinery (dance_steps.Plan: his places keyed, his steps on hers,
  the tracker, the footwork; dance.Floor: the posing).
- The door scene's blocking (S5.2-S5.7 and S1.3's coat; rank 2's fallback): her walk and stance on the scene's own clock at
  the entrance (config/world.json hall.entrance, on the perimeter), the third dancer at her shoulder and at her right ear in
  S5.6; her hands on the props' marks (the hook, the handle, the phone) through dance.HAND_TARGETS, the props themselves the
  animatic's (door.json: each prop's place, each marked moment, which hand, where).

    floor stranger (Blender): blender -b --factory-startup --python blender/dance_scenes.py -- stranger <out>
    door scene (Blender):     blender -b --factory-startup --python blender/dance_scenes.py -- door <out>
    S1.3 (Blender):           blender -b --factory-startup --python blender/dance_scenes.py -- s13 <out>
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

SC = json.loads(Path(os.environ.get("SCENES_RIG", str(ROOT / "config" / "scenes_rig.json"))).read_text())
SEEDS = json.loads((ROOT / "config" / "seeds.json").read_text())


def scene_rng(name):
    """The rig's rng(name) for the scenes: config/seeds.json "m5_scenes_rig"."""
    return np.random.default_rng([SEEDS["m5_scenes_rig"], sum(ord(c) * (i + 1) for i, c in enumerate(name))])


def class_style(cfg, plan, name):
    """A class dancer's own style (the class's draws, stream m3_dance_style2 from the main seed, in the class's order)."""
    r = np.random.default_rng([SEEDS["main"], sum(ord(c) * (i + 1) for i, c in enumerate("m3_dance_style2"))])
    cast, main_lane = cfg["cast"], cfg["main_lane_start"]
    st = {}
    for i in range(len(cast["leads_by_lane"])):
        lv = cfg["levels"]["lead1"] if i == main_lane else cfg["levels"]["lead2"] if i == main_lane - 1 else None
        st[f"lead{i}"] = plan._style(r, "lead", lv)
    for i in range(len(cast["follows_by_lane"])):
        lv = cfg["levels"]["follow"] if i == main_lane else None
        st[f"follow{i}"] = plan._style(r, "follow", lv)
    return st[name]


def unit(v):
    v = np.asarray(v, float)
    n = float(np.linalg.norm(v))
    return v / n if n > 1e-9 else v


def yaw_of(v):
    return math.degrees(math.atan2(v[1], v[0]))


# ---------------------------------------------------------------- the plan

class ScenePlan(DS.Plan):
    """dance_steps.Plan of lone dancers, each keyed and stepped by the scene's build (no couples, no rotations, no drift)."""

    def __init__(self, cfg, dims, tracks, start_b, end_b, build, tag, grid=None):
        self.cfg = cfg
        self.grid = grid or DS.Grid(swing=cfg["swing"])
        self.world = DS.load_json("config/world.json")
        self.verbose = False
        self.tracks, self.links, self.couples, self.log = {}, [], [], []
        self.sw = cfg["swing"]
        self.phys = cfg["physics"]
        self.dims = {p: dims.get(p, DS.DEFAULT_DIMS) for _n, _r, p in tracks}
        for name, role, person in tracks:
            st = class_style(cfg, self, name) if name.startswith("follow") or name.startswith("lead") else \
                self._style(scene_rng(f"m5_scene_style_{name}"), "lead", 0.85)
            if name == "stranger":
                st["free_arm"] = SC["stranger"]["free_arm"]
            DS.rng = scene_rng
            tr = DS.Track(name, role, person, dict(st))
            tr.jit = scene_rng(f"m5_scene_jitter_{name}")
            tr.orn = scene_rng(f"m5_scene_orn_{name}")
            self.tracks[name] = tr
        DS.rng = scene_rng
        self.main_follow = "follow3"
        self.lanes = [0.0]
        self.start_b, self.end_b, self.build_end = start_b, end_b, end_b
        self.rotations = []
        self.drift = {}
        self.tag = tag
        self.t0 = self.T(start_b) - 2.5
        build(self)
        self._simulate()
        self._derive()
        self._late_lifts()

    def _late_lifts(self):
        """A foot standing between steps stays down until lift_beats before its next step lands (the rig lifts it just
        after the other foot's last weight step: standing four beats at the rack, her free foot drifted through the air
        for the whole of them, and his with it)."""
        lb = SC.get("lift_beats", 0.75)
        for tr in self.tracks.values():
            for F in "LR":
                for k in tr.feet[F][1:]:
                    if k.kind == "start" or getattr(k, "t_off", None) is None:
                        continue
                    lim = self.T(self.grid.beat_at(k.t) - lb)
                    if k.t_off < lim:
                        k.t_off = lim

    def drift_at(self, lane, t):
        return [0.0, 0.0, 0.0]

    def world_pt(self, lane, t, p):
        return np.asarray(p, float)

    def _feet_cache_path(self):
        h = hashlib.sha256()
        h.update(Path(DS.__file__).read_bytes())
        import inspect
        h.update(inspect.getsource(ScenePlan).encode())
        h.update(json.dumps({"sc": SC, "seed": SEEDS["m5_scenes_rig"], "main": SEEDS["main"]}, sort_keys=True).encode())
        for nm, tr in sorted(self.tracks.items()):
            h.update(nm.encode())
            h.update(np.array([[t, *np.asarray(v, float)] for t, v in tr.ck], float).round(6).tobytes())
            h.update(json.dumps([[round(ev.t_plan, 6), ev.foot, ev.kind] for ev in tr.steps]).encode())
        h.update((ROOT / "timing/timing_map.json").read_bytes())
        sizes = {str(p): {k: float(v) for k, v in d.items() if isinstance(v, (int, float))} for p, d in self.dims.items()}
        h.update(json.dumps([self.cfg, self.world, sizes, self.end_b, np.__version__], sort_keys=True).encode())
        return ROOT / "cache" / "dance_plan" / f"scene_{self.tag}_{h.hexdigest()[:20]}.pkl"


def shadow_keys(P, tr, her_pos, her_yaw, her_steps, b0, b1, offset_at, stay_from=None, yaw_smooth_s=None, own_steps=()):
    """The third dancer's keys and steps from hers: at each 0.1 s his place her pelvis plus the offset (behind, out to her
    right) in her low-passed facing, a little ahead of hers (lead_s); his steps on her weight steps (the same foot, the same
    moment); from stay_from on he stays where he is."""
    S = SC["stranger"]
    ts = np.arange(P.T(b0), P.T(b1), 1.0 / 30.0)
    yaw = np.unwrap(np.radians([her_yaw(t) for t in ts]))
    sig = (yaw_smooth_s or S["yaw_smooth_s"]) * 30.0
    k = np.exp(-0.5 * (np.arange(-int(3 * sig), int(3 * sig) + 1) / sig) ** 2)
    k /= k.sum()
    yaw = np.convolve(np.pad(yaw, len(k) // 2, mode="edge"), k, mode="valid")
    pts = []
    stay = None
    for i, t in enumerate(ts):
        b = P.grid.beat_at(t)
        back, side = offset_at(b)
        f = np.array([math.cos(yaw[i]), math.sin(yaw[i])])
        l = np.array([-f[1], f[0]])
        p = np.asarray(her_pos(t), float)[:2] - f * back - l * side
        if stay_from is not None and b >= stay_from:
            if stay is None:
                stay = (p, math.degrees(yaw[i]))
            p, yd = stay
        else:
            yd = math.degrees(yaw[i])
        pts.append((t, p, yd))
    t_first, p_first, y_first = pts[0]
    tr.key(P.t0, p_first, y_first)
    tr.step(DS.StepEv(P.t0, P.t0, "L", "start", "start"))
    tr.step(DS.StepEv(P.t0, P.t0, "R", "start", "start"))
    tr.start_xy = np.array(p_first)
    for t, p, yd in pts[::3]:
        tr.key(max(P.t0 + 0.01, t - S["lead_s"]), p, yd)
    last_foot = None
    for t, F in her_steps:
        if t <= P.T(b0) + 0.2 or t >= P.T(b1):
            continue
        if stay_from is not None and P.grid.beat_at(t) > stay_from + 0.3:
            continue
        own_ = any(abs(t - P.T(b_)) < 1e-6 for b_ in own_steps)
        if S.get("mirror_feet") and not own_:
            F = "R" if F == "L" else "L"
        if F == last_foot:
            continue
        tr.step(DS.StepEv(t + S.get("step_lag_s", -S["lead_s"]), t, F, "step", "shadow", False, "shadow", b0))
        last_foot = F
    tr.look.append((P.t0, "dir", None))


# ---------------------------------------------------------------- the door scene's blocking

def door_marks():
    D = SC["door_scene"]
    return {k: np.array(v, float) for k, v in D["stand"].items()}


def face_yaw(kind, at):
    D = SC["door_scene"]
    if kind == "rack":
        return yaw_of(unit(np.array(D["rack"]["xy"]) - at))
    if kind == "door":
        return yaw_of(unit(np.array(D["door"]["xy"]) - at))
    if kind == "floor":
        return 90.0
    raise ValueError(kind)


def build_her_door(P, scene):
    """Her keys and steps on the door scene's clock: standing at her marks, walking between them (dance_steps'
    _walk_steps: on the beat, the last step's feet together at the mark), alone (self-propelled)."""
    D = SC["door_scene"]
    M = door_marks()
    tr = P.tracks["follow3"]
    if scene == "door":
        start, walks = "enter", D["walks"]
        y0 = yaw_of(unit(M["rack"] - M["enter"]))
    else:
        S13 = D["s13"]
        start = S13["stand"]
        tb = S13["turn"]
        walks = [{"from": start, "to": "_turn", "b": tb["b"], "n": tb["n"], "face": "floor"}]
        M["_turn"] = np.array(tb["to"], float)
        y0 = face_yaw("rack", M[start])
    cur, cy = M[start], y0
    tr.key(P.t0, cur, cy)
    tr.step(DS.StepEv(P.t0, P.t0, "L", "start", "start"))
    tr.step(DS.StepEv(P.t0, P.t0, "R", "start", "start"))
    tr.start_xy = cur.copy()
    tr.cur_yaw = cy
    tr.weight_foot = "R"
    tr.walks.append((P.t0 - 1.0, P.T(P.end_b + 2)))
    b = int(math.floor(P.start_b))
    for w in walks:
        for bb in range(b, w["b"]):
            tr.key(P.T(bb) + DS.KAPPA, cur, cy)
        to = M[w["to"]]
        ey = face_yaw(w["face"], to)
        free = "R" if tr.weight_foot == "L" else "L"
        bl = P._walk_steps(tr, [cur, to], w["b"], w["n"], ey, free)
        # (and the trailing foot closed to the other on the next beat: from a short walk her feet stayed a stride apart,
        # the back one toward the third dancer at her shoulder)
        cf = "R" if tr.weight_foot == "L" else "L"
        tr.step(DS.StepEv(P.T(bl + 1) + tr.style["offset"], P.T(bl + 1), cf, "mark", "close", False, "close", w["b"]))
        tr.key(P.T(bl + 1) + DS.KAPPA, to, ey)
        cur, cy = to, ey
        b = bl + 2
    for bb in range(b, int(math.ceil(P.end_b)) + 2):
        tr.key(P.T(bb) + DS.KAPPA, cur, cy)
    # where she looks: points, each change eased over look_ease beats through points between (a look switches in a frame,
    # and her head turned at 7 m/s)
    ck_ = sorted(tr.ck, key=lambda kv: kv[0])
    cT_ = np.array([kv[0] for kv in ck_]); cX_ = np.array([kv[1] for kv in ck_])
    yk_ = sorted(tr.yk, key=lambda kv: kv[0])
    yT_ = np.array([kv[0] for kv in yk_]); yY_ = np.array([kv[1] for kv in yk_])

    def point_of(what, t):
        if what == "rack":
            return np.array(D["rack"]["xy"], float)
        if what == "door":
            return np.array(D["door"]["xy"], float)
        if what == "floor":
            return np.array([5.0, -8.0])
        p_ = np.array([np.interp(t, cT_, cX_[:, 0]), np.interp(t, cT_, cX_[:, 1])])
        y_ = math.radians(float(np.interp(t, yT_, yY_)))
        return p_ + 3.0 * np.array([math.cos(y_), math.sin(y_)])
    looks = D["looks"] if scene == "door" else D["s13"]["looks"]
    prev = None
    ahead_ = False
    for b_, what in looks:
        if what == "ahead":
            # (her own facing, as the rig's "dir": a point would pass behind her as she turns, and her head flipped)
            tr.look.append((P.T(b_), "dir", None))
            prev = None
            ahead_ = True
            continue
        if ahead_:
            prev = point_of("ahead", P.T(b_))
            ahead_ = False
        tgt = point_of(what, P.T(b_ + D["look_ease"]))
        if prev is None:
            tr.look.append((P.t0 if not tr.look else P.T(b_), "point", tuple(tgt)))
        else:
            for j in range(1, 9):
                u = DS.smooth(j / 8.0)
                tr.look.append((P.T(b_ + D["look_ease"] * j / 8.0), "point", tuple(prev + (tgt - prev) * u)))
        prev = tgt


def build_door(P):
    """The door scene: her blocking, then the third dancer's shadow of her planned track (at her shoulder; for S5.6 closer,
    at her ear; staying at the door from 140)."""
    build_her_door(P, "door")
    her = P.tracks["follow3"]
    ck = sorted(her.ck, key=lambda kv: kv[0])
    cT = np.array([kv[0] for kv in ck])
    cX = np.array([kv[1] for kv in ck])
    yk = sorted(her.yk, key=lambda kv: kv[0])
    yT = np.array([kv[0] for kv in yk])
    yY = np.array([kv[1] for kv in yk])
    her_pos = lambda t: np.array([np.interp(t, cT, cX[:, 0]), np.interp(t, cT, cX[:, 1])])
    her_yaw = lambda t: float(np.interp(t, yT, yY))
    steps = sorted((ev.t_plan, ev.foot) for ev in her.steps if ev.kind not in ("start", "tap", "kick"))
    S = SC["stranger"]
    E = S["door"]

    def off(b):
        u = DS.smooth(min(max((b - E["ear_in"][0]) / (E["ear_in"][1] - E["ear_in"][0]), 0.0), 1.0))
        v = DS.smooth(min(max((b - E["away_b"][0]) / (E["away_b"][1] - E["away_b"][0]), 0.0), 1.0))
        back = S["back_m"] + (E["ear_back_m"] - S["back_m"]) * u
        side = S["side_m"] + (E["ear_side_m"] - S["side_m"]) * u
        # (round 33: a little wider while she takes her two steps sideways to the door, so his shin keeps clear of hers)
        wb = E.get("wide_b")
        if wb:
            k = DS.smooth(min(max((b - wb[0]) / (wb[1] - wb[0]), 0.0), 1.0)) * \
                (1.0 - DS.smooth(min(max((b - wb[2]) / (wb[3] - wb[2]), 0.0), 1.0)))
            back += E.get("wide_back_m", 0.0) * k
            side += E.get("wide_side_m", 0.0) * k
        return back + (E["away_back_m"] - back) * v, side + (E["away_side_m"] - side) * v
    # (his own two steps back as he eases away, in among hers)
    own = list(E["ear_steps"]) + list(E["away_steps"])
    for grp in (E["ear_steps"], E["away_steps"]):
        steps = [st_ for st_ in steps if not (P.T(grp[0] - 0.4) < st_[0] < P.T(grp[-1] + 0.4))]
        steps += [(P.T(b_), "L" if j % 2 else "R") for j, b_ in enumerate(grp)]
    steps.sort()
    shadow_keys(P, P.tracks["stranger"], her_pos, her_yaw, steps, P.start_b, P.end_b, off, stay_from=E["stay_from_b"],
                yaw_smooth_s=E["yaw_smooth_s"], own_steps=own)


def _walk_free(P, tr, path, t0, cadence_hz, stride_max, end_yaw, free):
    """A walk off the beat (round 37: people leaving, not dancing): steps at cadence_hz from t0 along the polyline, no
    longer than stride_max, the feet closed at its end facing end_yaw. Returns the time of the closing step."""
    path = [np.asarray(p_, float) for p_ in path]
    seg = [float(np.linalg.norm(path[i + 1] - path[i])) for i in range(len(path) - 1)]
    total = sum(seg)
    n = max(2, int(math.ceil(total / stride_max)))

    def at(u_):
        d_ = u_ * total
        for i, L_ in enumerate(seg):
            if d_ <= L_ or i == len(seg) - 1:
                return path[i] + (path[i + 1] - path[i]) * (d_ / max(L_, 1e-9)), unit(path[i + 1] - path[i])
            d_ -= L_
    w_ = np.ones(n)
    w_[[0, -1]], w_[[1, -2]] = 0.55, 0.85
    prof = np.concatenate([[0.0], np.cumsum(w_)])
    prof /= prof[-1]
    foot = free
    tp = t0
    for i in range(1, n + 1):
        c_, d_ = at(prof[i])
        _c2, d2 = at(min(1.0, prof[i] + 0.35 / max(total, 1e-6)))
        yaw = yaw_of(unit(d_ + d2))
        if i == 1:
            tw_ = ((yaw - tr.cur_yaw + 180.0) % 360.0) - 180.0
            yaw = tr.cur_yaw + 0.6 * tw_
        if i == n:
            yaw = end_yaw
        tp = t0 + (i - 1) / cadence_hz
        tb = P.grid.beat_at(tp)
        tr.step(DS.StepEv(tp, tp, foot, "walk", "walk", False, "walk", int(tb)))
        tr.key(tp + DS.KAPPA + 0.05, c_, yaw)
        tr.cur_yaw = yaw
        foot = "R" if foot == "L" else "L"
    tc = tp + 1.0 / cadence_hz
    tr.step(DS.StepEv(tc, tc, foot, "mark", "close", False, "close", int(P.grid.beat_at(tc))))
    tr.key(tc + DS.KAPPA, path[-1], end_yaw)
    tr.weight_foot = "R" if foot == "L" else "L"
    return tc


def build_leavers(P):
    """Round 37 (decisions 106 C31, 111 (a)): a dark-skinned crowd couple leaving the floor at 124 (E04b, config/
    scenes_rig.json leavers): from where the crowd's solve leaves them, they walk off the floor behind her, wait by the
    rack while she is at the door, and go out through the door after she turns back. Side by side, no hands (no grip)."""
    Lv = SC["leavers"]
    for nm, who in (("leaverL", "lead"), ("leaverF", "follow")):
        tr = P.tracks[nm]
        X = Lv[who]
        cur = np.array(X["start"], float)
        cy = float(X["start_yaw"])
        tr.key(P.t0, cur, cy)
        tr.step(DS.StepEv(P.t0, P.t0, "L", "start", "start"))
        tr.step(DS.StepEv(P.t0, P.t0, "R", "start", "start"))
        tr.start_xy = cur.copy()
        tr.cur_yaw = cy
        tr.weight_foot = "R"
        tr.walks.append((P.t0 - 1.0, P.T(P.end_b + 2)))
        t1 = _walk_free(P, tr, [cur] + [np.array(q, float) for q in X["to_mark"]], P.T(Lv["walk_b"]), Lv["cadence_hz"],
                        Lv["stride_m"], float(X["mark_yaw"]), "L" if who == "lead" else "R")
        mk = np.array(X["to_mark"][-1], float)
        tb = P.T(Lv["exit_b"])
        tt = t1 + 0.4
        # (the hold's last key at least 0.3 s before the walk out: one just before it jerked his pelvis to 2 m/s on the
        # first step; round 38)
        while tt < tb + X.get("exit_delay_s", 0.0) - 0.3:
            tr.key(tt, mk, float(X["mark_yaw"]))
            tt += 0.4
        t2 = _walk_free(P, tr, [mk] + [np.array(q, float) for q in X["exit"]], tb + X.get("exit_delay_s", 0.0),
                        Lv.get("exit_cadence_hz", Lv["cadence_hz"]), Lv.get("exit_stride_m", Lv["stride_m"]), float(X["exit_yaw"]),
                        X.get("exit_free") or (tr.weight_foot == "L" and "R" or "L"))
        ex = np.array(X["exit"][-1], float)
        tt = t2 + 0.4
        while tt < P.T(P.end_b + 2):
            tr.key(tt, ex, float(X["exit_yaw"]))
            tt += 0.4
        tr.look.append((P.t0, "dir", None))
    if "rackside" in P.tracks:
        build_rackside(P)


def build_rackside(P):
    """Round 38 (decisions 113, question 155): a dark-skinned dancer from the perimeter's pool already off the floor by the
    rack before 124, standing at their mark between the rack and the door (config/scenes_rig.json rackside) getting into a
    coat in S5.2's frame, then out through the door before she turns to it."""
    R_ = SC["rackside"]
    tr = P.tracks["rackside"]
    at = np.array(R_["at"], float)
    yw = float(R_["yaw"])
    tr.key(P.t0, at, yw)
    tr.step(DS.StepEv(P.t0, P.t0, "L", "start", "start"))
    tr.step(DS.StepEv(P.t0, P.t0, "R", "start", "start"))
    tr.start_xy = at.copy()
    tr.cur_yaw = yw
    tr.weight_foot = "R"
    tr.walks.append((P.t0 - 1.0, P.T(P.end_b + 2)))
    tx = P.T(R_["exit_b"]) if R_.get("exit") else P.T(P.end_b + 2)
    tt = P.t0 + 0.4
    while tt < tx - 0.3:
        tr.key(tt, at, yw)
        tt += 0.4
    if R_.get("exit"):
        # (and out through the door before she turns to it: round 38)
        t2 = _walk_free(P, tr, [at] + [np.array(q_, float) for q_ in R_["exit"]], tx, R_["cadence_hz"], R_["stride_m"],
                        float(R_["exit_yaw"]), R_.get("exit_free", "R"))
        ex = np.array(R_["exit"][-1], float)
        tt = t2 + 0.4
        while tt < P.T(P.end_b + 2):
            tr.key(tt, ex, float(R_["exit_yaw"]))
            tt += 0.4
    tr.look.append((P.t0, "dir", None))


def leavers_tracks():
    """The leaving couple's tracks, and the dancer by the rack's when configured (round 38)."""
    Lv = SC["leavers"]
    tr_ = [("leaverL", "lead", Lv["lead"]["solve_fig"]), ("leaverF", "follow", Lv["follow"]["solve_fig"])]
    if SC.get("rackside"):
        tr_.append(("rackside", SC["rackside"]["role"], SC["rackside"]["fig"]))
    return tr_


def solve_leavers(out):
    """The leaving couple on the door scene's clock (round 37)."""
    import bpy
    import dance as DA
    cfg = DA.cfg_load()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = 30
    t0 = time.time()
    Lv = SC["leavers"]
    DA.HAND_TARGETS = make_mime_targets(chain=DA.box_targets if DA.BOX else None)
    SF = _scene_floor_class()
    b0, b1 = Lv["b"]
    tracks = leavers_tracks()
    fl = SF(cfg, b0, b1, tracks, b0 - 1, b1 + 1, build_leavers, "scene_leavers")
    for d in fl.dancers.values():
        d.scene = "leavers"
    fl.solve(checks=True, contacts=True)
    _save(fl, out, "leavers", {"solve_wall_s": round(time.time() - t0, 1)})
    if "rackside" in fl.kp:
        # (round 38: the dancer by the rack in a file of their own, beside the couple's)
        od = Path(out)
        np.savez_compressed(od / "rackside.npz", frames=np.array(fl.frames), names=np.array(["rackside"]),
                            kp_rackside=fl.kp["rackside"])
    print(f"SCENES leavers: {len(fl.frames)} frames, {time.time() - t0:.0f} s", flush=True)
    return fl


def build_s13(P):
    build_her_door(P, "s13")


# ---------------------------------------------------------------- the hands on the props

def _target(name, d, side, t):
    """(P, y, n, pole) of a hand on a prop's mark: the hook, the coat held, the door's handle, the phone."""
    from mathutils import Vector
    D = SC["door_scene"]
    st = d.state
    yaw = math.radians(st["yaw"])
    f = Vector((math.cos(yaw), math.sin(yaw), 0.0))
    l = Vector((-f.y, f.x, 0.0))
    Z = Vector((0.0, 0.0, 1.0))
    sg = 1.0 if side == "Left" else -1.0
    pel = st["pel"]
    S = d.body.head(f"{side}Arm")
    if name == "hook":
        H = Vector((D["rack"]["xy"][0], D["rack"]["xy"][1], D["rack"]["hook_z"]))
        u = Vector((H.x - pel.x, H.y - pel.y, 0.0)).normalized()
        return H - u * 0.035, (Z * 0.8 + u * 0.45).normalized(), u, S + l * sg * 0.25 - Z * 0.18 - f * 0.05
    if name == "coat":
        P = S + f * 0.27 - Z * 0.10 - l * sg * 0.02
        return P, Z.copy(), (-f).normalized(), S + l * sg * 0.18 - Z * 0.35
    if name == "handle":
        H = Vector(D["door"]["handle"])
        u = Vector((H.x - pel.x, H.y - pel.y, 0.0)).normalized()
        # (the elbow down and in, under the arm: out to her right side it met the third dancer at her right shoulder)
        return H + Z * 0.03, u, -Z, S + l * sg * 0.04 - Z * 0.40 + f * 0.10
    if name == "phone":
        P = pel + f * 0.27 + l * sg * 0.07 + Z * 0.10
        return P, (f * 0.9 + l * sg * 0.15).normalized(), Z.copy(), S + l * sg * 0.18 - Z * 0.40 - f * 0.05
    raise ValueError(name)


def _mime_target(name, d, side, t):
    """(P, y, n, pole) of a hand in the coat mime (round 38, decisions 113): reaching to the rack's hook, a coat held up by
    its collar in front of the other shoulder or held out at the side (offer), the arm down and back into a sleeve, both
    hands at the coat's front."""
    from mathutils import Vector
    D = SC["door_scene"]
    st = d.state
    yaw = math.radians(st["yaw"])
    f = Vector((math.cos(yaw), math.sin(yaw), 0.0))
    l = Vector((-f.y, f.x, 0.0))
    Z = Vector((0.0, 0.0, 1.0))
    sg = 1.0 if side == "Left" else -1.0
    S = d.body.head(f"{side}Arm")
    if name == "rack":
        H = Vector((D["rack"]["xy"][0], D["rack"]["xy"][1], D["rack"]["hook_z"] - 0.12))
        u = H - S
        reach = min(u.length - 0.20, 0.56)
        u = u.normalized()
        return S + u * reach, (u * 0.6 + Z * 0.4).normalized(), u, S + l * sg * 0.25 - Z * 0.25 - f * 0.05
    if name == "coat":
        return (S + f * 0.25 - Z * 0.10 - l * sg * 0.22, Z.copy(), (-f).normalized(),
                S + l * sg * 0.15 - Z * 0.35 + f * 0.05)
    if name == "sleeve":
        return (S - Z * 0.50 - f * 0.15 + l * sg * 0.06, (-Z * 0.85 - f * 0.35).normalized(), (-l * sg).normalized(),
                S - f * 0.25 + l * sg * 0.15 - Z * 0.30)
    if name == "offer":
        # (the coat held out at his side by its collar, for her arm into its sleeve)
        return (S + f * 0.28 - Z * 0.10 + l * sg * 0.15, Z.copy(), (-l * sg).normalized(),
                S + l * sg * 0.25 - Z * 0.35)
    if name == "button":
        return (S + f * 0.22 - Z * 0.28 - l * sg * 0.10, (-l * sg * 0.7 + Z * 0.3).normalized(), (-f).normalized(),
                S + l * sg * 0.15 - Z * 0.40)
    raise ValueError(name)


def _keyed_target(keys, b, d, side, t, tf):
    """A hand from key to key ([beat, target name or free], eased), as make_targets does for her."""
    for hk in keys:
        if hk["hand"] != side:
            continue
        ks = hk["keys"]
        if b < ks[0][0] or b >= ks[-1][0]:
            continue
        i = max(j for j in range(len(ks)) if ks[j][0] <= b)
        (b0, A), (b1, B) = ks[i], ks[i + 1]
        u = DS.smooth(min(max((b - b0) / max(b1 - b0, 1e-6), 0.0), 1.0))
        if A == "free" and B == "free":
            return None
        if A == "free":
            P, y, n, pole = tf(B, d, side, t)
            return u, P, y, n, pole
        if B == "free":
            P, y, n, pole = tf(A, d, side, t)
            return 1.0 - u, P, y, n, pole
        PA, yA, nA, oA = tf(A, d, side, t)
        PB, yB, nB, oB = tf(B, d, side, t)
        return 1.0, PA.lerp(PB, u), yA.lerp(yB, u).normalized(), nA.lerp(nB, u).normalized(), oA.lerp(oB, u)
    return None


def make_mime_targets(chain=None):
    """dance.HAND_TARGETS for the leaving couple's and the dancer by the rack's coat mime (round 38); anyone else to chain."""
    Lv = SC["leavers"]
    M = {"leaverL": Lv["lead"].get("hands", []), "leaverF": Lv["follow"].get("hands", [])}
    if SC.get("rackside"):
        M["rackside"] = SC["rackside"].get("hands", [])

    def fn(d, side, t):
        if d.name in M:
            return _keyed_target(M[d.name], d.plan.grid.beat_at(t), d, side, t, _mime_target)
        return chain(d, side, t) if chain else None
    return fn


def hand_keys(scene):
    D = SC["door_scene"]
    return D["hands"] if scene == "door" else D["s13"]["hands"]


def make_targets(scene, chain=None):
    """dance.HAND_TARGETS for the scene: the Follow's hands from key to key (free: the rig's own free hand, weighted out),
    smoothly; anything else to chain (the box's)."""
    keys = hand_keys(scene)

    def fn(d, side, t):
        if d.name == "follow3":
            b = d.plan.grid.beat_at(t)
            for hk in keys:
                if hk["hand"] != side:
                    continue
                ks = hk["keys"]
                if b < ks[0][0] or b >= ks[-1][0]:
                    continue
                i = max(j for j in range(len(ks)) if ks[j][0] <= b)
                (b0, A), (b1, B) = ks[i], ks[i + 1]
                u = DS.smooth(min(max((b - b0) / max(b1 - b0, 1e-6), 0.0), 1.0))
                if A == "free" and B == "free":
                    return None
                if A == "free":
                    P, y, n, pole = _target(B, d, side, t)
                    return u, P, y, n, pole
                if B == "free":
                    P, y, n, pole = _target(A, d, side, t)
                    return 1.0 - u, P, y, n, pole
                PA, yA, nA, oA = _target(A, d, side, t)
                PB, yB, nB, oB = _target(B, d, side, t)
                return 1.0, PA.lerp(PB, u), yA.lerp(yB, u).normalized(), nA.lerp(nB, u).normalized(), oA.lerp(oB, u)
            return None
        return chain(d, side, t) if chain else None
    return fn


# ---------------------------------------------------------------- the floors (Blender)

def _scene_floor_class():
    import bpy
    from mathutils import Quaternion, Vector
    import dance as DA
    import dance_body as DB
    smooth01 = DA.smooth01

    class SceneFloor(DA.Floor):
        """dance.Floor for a ScenePlan: one local copy of each lone dancer's figure, over beats b0-b1."""

        def __init__(self, cfg, b0, b1, tracks, start_b, end_b, build, tag, parent=None):
            self.cfg = cfg
            self.grid = DS.Grid(swing=cfg["swing"])
            g = self.grid
            self.b0, self.b1 = b0, b1
            self.t0, self.t1 = g.time(b0), g.time(b1)
            self.fps = g.fps
            self.frames = list(range(int(round(self.t0 * self.fps)), int(round(self.t1 * self.fps))))
            people = sorted({p for _n, _r, p in tracks})
            self.lib = DB.link_people(people)
            self.parent = parent or bpy.context.scene.collection
            self.coll = bpy.data.collections.new(f"scene_{tag}")
            self.parent.children.link(self.coll)
            dims, self.arms = {}, {}
            for p in people:
                c, rig = DB.local_copy(self.lib[p], f"scene_probe{p:02d}", self.coll)
                DB.scale_arms(rig, DB.Body(rig), cfg["body"]["arm_proportions"])
                dims[p] = DB.measure(c, rig, DB.Body(rig))
                for o in list(c.objects):
                    bpy.data.objects.remove(o)
                bpy.data.collections.remove(c)
            pcfg = DS.default_cfg()
            self.plan = ScenePlan(pcfg, dims, tracks, start_b, end_b, build, tag, grid=self.grid)
            self.dancers = {}
            for name, tr in self.plan.tracks.items():
                c, rig = DB.local_copy(self.lib[tr.person], f"scene_{name}", self.coll)
                DB.scale_arms(rig, DB.Body(rig), cfg["body"]["arm_proportions"])
                c["dance_role"], c["dance_name"], c["dance_label"] = tr.role, name, name
                rig.name = f"scene_{name}_rig"
                cls_ = StrangerDancer if name == "stranger" else DA.Dancer
                self.dancers[name] = cls_(name, tr, c, rig, cfg, dims[tr.person])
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
            her = self.dancers.get("follow3")
            st = self.dancers.get("stranger")
            if st is not None:
                st._t, st._partner, st._grid = t, her, self.grid
            return super().solve_frame(t, checks)

    class StrangerDancer(DA.Dancer):
        """The third dancer: in the door scene's S5.6 his upper body leans so his head is beside hers, his face to her right
        ear (round 31's reel to her ear, config scenes_rig stranger.ear), before his arms are solved; otherwise the rig's."""

        def ear_w(self):
            E = SC["stranger"]["door"]
            P = getattr(self, "_partner", None)
            t = getattr(self, "_t", None)
            if P is None or t is None or getattr(self, "scene", "door") != "door":
                return 0.0
            b = self._grid.beat_at(t)
            a0, a1 = E["ear_in"]
            z0, z1 = E["ear_out"]
            if b <= a0 or b >= z1:
                return 0.0
            if b < a1:
                return smooth01((b - a0) / (a1 - a0))
            if b <= z0:
                return 1.0
            return 1.0 - smooth01((b - z0) / (z1 - z0))

        def look(self, target, tilt=0.0):
            w = self.ear_w()
            if w <= 0:
                return super().look(target, tilt)
            E = SC["stranger"]["ear"]
            B = self.body
            P = self._partner
            ear = P.body.M("Head") @ Vector(P.dims["face"]["REar"])
            fP, lP = P.state["f"], P.state["l"]
            al = math.radians(E["alpha_deg"])
            u = (-lP * math.cos(al) + fP * math.sin(al))
            u = Vector((u.x, u.y, 0.0)).normalized()
            want = ear + u * (E["d_ear"] + E["nose_ahead"]) - Vector((0, 0, E["nose_up"]))

            def head_rot():
                return (B.M("Head").to_3x3() @ B.rest[DB.bn("Head")].to_3x3().inverted()).to_quaternion()
            q0 = head_rot()
            for _ in range(3):
                D_ = want - B.head("Head")
                if D_.length > E["max_lean_m"]:
                    D_ = D_ * (E["max_lean_m"] / D_.length)
                D_ = D_ * w
                if D_.length < 1e-4:
                    break
                for bname, share in E["chain"]:
                    pv = B.head(bname)
                    r = B.head("Head") - pv
                    if r.length < 1e-6:
                        continue
                    B.turn(bname, r.rotation_difference(r + D_ * share))
                B.turn(E.get("upright_bone", "Neck"), q0 @ head_rot().inverted())
            return super().look(Vector(target).lerp(ear, w), tilt)

    return SceneFloor


# ---------------------------------------------------------------- the solves

def class_her_track():
    """The Follow's track as the class's plan has it (its cached footwork; the class's dims)."""
    sizes = json.loads((ROOT / "cache/dance_plan/sizes.json").read_text())
    dims = {int(p): d for p, d in sizes["dims"].items()}
    cfg = DS.default_cfg()
    # (the class's own streams: a crowd or scene plan built before in this process leaves dance_steps.rng swapped)
    DS.rng = lambda name: np.random.default_rng([SEEDS["main"], sum(ord(c) * (i + 1) for i, c in enumerate(name))])
    P = DS.Plan(cfg, DS.Grid(swing=cfg["swing"]), dims=dims, end_beat=sizes["end_beat"])
    return P, P.tracks["follow3"]


def _save(fl, out, name, extra=None):
    od = Path(out)
    od.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(od / f"{name}.npz", frames=np.array(fl.frames), names=np.array(list(fl.kp)),
                        **{f"kp_{k}": v for k, v in fl.kp.items()})
    summ = fl.summary()
    if extra:
        summ.update(extra)
    (od / f"{name}_checks.json").write_text(json.dumps(summ, indent=1, default=str))


def solve_stranger(out):
    """The third dancer on the floor's clock: his shadow of the Follow's solved track in the class's plan."""
    import bpy
    import dance as DA
    cfg = DA.cfg_load()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = 30
    t0 = time.time()
    CP, her = class_her_track()
    t_cls = time.time() - t0
    S = SC["stranger"]
    steps = sorted((k.t, F) for F in "LR" for k in her.feet[F] if k.kind not in ("tap", "kick", "start"))
    pb0, pb1 = S["floor"]["plan_b"]

    def build(P):
        fl_ = S["floor"]["side_flip_b"]

        def off(b):
            u = DS.smooth(min(max((b - fl_[0]) / (fl_[1] - fl_[0]), 0.0), 1.0))
            # (and further back while he changes sides, out of her turn's way)
            return S["back_m"], S["side_m"] * (1.0 - 2.0 * u)
        shadow_keys(P, P.tracks["stranger"], lambda t: her.pelvis(t), lambda t: float(her.yaw(t)[0]), steps, pb0, pb1, off)
        # (a standing follow far off the floor, never shown: the rig's simulation wants one follow at least)
        g_ = P.tracks["ghost"]
        g_.key(P.t0, (0.0, 100.0), 90.0)
        g_.key(P.T(pb1 + 2), (0.0, 100.0), 90.0)
        g_.step(DS.StepEv(P.t0, P.t0, "L", "start", "start"))
        g_.step(DS.StepEv(P.t0, P.t0, "R", "start", "start"))
        g_.walks.append((P.t0 - 1.0, P.T(pb1 + 3)))
    SF = _scene_floor_class()
    ob0, ob1 = S["floor"]["out_b"]
    fl = SF(cfg, ob0, ob1, [("stranger", "lead", S["fig"]), ("ghost", "follow", 17)], pb0, pb1, build, "stranger_floor")
    fl.solve(checks=True, contacts=False)
    _save(fl, out, "stranger_floor", {"solve_wall_s": round(time.time() - t0, 1), "class_plan_s": round(t_cls, 1)})
    print(f"SCENES stranger floor: {len(fl.frames)} frames, {time.time() - t0:.0f} s", flush=True)


def solve_door(out, scene="door"):
    """The door scene (or S1.3) on its own clock: her blocking and hands, the third dancer (the door scene only)."""
    import bpy
    import dance as DA
    cfg = DA.cfg_load()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = 30
    t0 = time.time()
    DA.HAND_TARGETS = make_targets(scene, chain=DA.box_targets if DA.BOX else None)
    SF = _scene_floor_class()
    if scene == "door":
        b0, b1, pb0, pb1 = 124, 143, 123, 144
        tracks = [("follow3", "follow", 17), ("stranger", "lead", SC["stranger"]["fig"])]
        build = build_door
    else:
        S13 = SC["door_scene"]["s13"]
        b0, b1 = S13["b"]
        pb0, pb1 = S13["plan_b"]
        tracks = [("follow3", "follow", 17)]
        build = build_s13
    fl = SF(cfg, b0, b1, tracks, pb0, pb1, build, f"scene_{scene}")
    for d in fl.dancers.values():
        d.scene = scene
    fl.solve(checks=True, contacts=True)
    _save(fl, out, scene, {"solve_wall_s": round(time.time() - t0, 1)})
    print(f"SCENES {scene}: {len(fl.frames)} frames, {time.time() - t0:.0f} s", flush=True)
    return fl


# ---------------------------------------------------------------- review renders (Blender)

def _cam_from_plan(DA, shot, name="cam_plan"):
    """The camera plan's camera for a shot (renders/m5/cameras/<shot>/camera.npz): keyed per rig frame."""
    import bpy
    from mathutils import Matrix
    Z = np.load(ROOT / "renders/m5/cameras" / shot / "camera.npz")
    cam = DA.make_camera(name, float(Z["lens"]))
    for f, M in zip(Z["rig_frames"], Z["matrix_world"]):
        cam.matrix_world = Matrix([list(r) for r in M])
        cam.keyframe_insert("location", frame=int(f))
        cam.keyframe_insert("rotation_euler", frame=int(f))
    return cam


def _cam_at(DA, name, loc, aim, lens):
    cam = DA.make_camera(name, lens)
    cam.location = loc
    cam.rotation_euler = DA.look_rot(loc, aim)
    return cam


def _flat(name, rgb, alpha=1.0):
    import bpy
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*rgb, 1)
    bs.inputs["Roughness"].default_value = 0.7
    if alpha < 1.0:
        bs.inputs["Alpha"].default_value = alpha
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            m.blend_method = "BLEND"
    return m


def _paint(objs, mat):
    for o in objs:
        if o.type == "MESH":
            for sl in o.material_slots:
                sl.link = "OBJECT"
                sl.material = mat


def _box(name, size, loc, mat, rot_z=0.0):
    import bpy
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    o.rotation_euler = (0.0, 0.0, rot_z)
    o.data.materials.append(mat)
    return o


def _props_door(DA):
    """Stand-ins for the props (review only; the animatic's are its own): the perimeter's step, the -Y wall with the door,
    the coat rack and its hook, the handle, the doorman as a grey post."""
    D = SC["door_scene"]
    z = 0.18
    wall = _flat("wall", (0.55, 0.5, 0.45))
    _box("perimeter", (20.0, 4.0, z), (0.0, -14.0, z / 2), _flat("carpet", (0.32, 0.18, 0.16)))
    _box("wall_-Y", (20.0, 0.2, 4.0), (0.0, -16.1, 2.0), wall)
    dx = D["door"]["xy"][0]
    _box("door", (1.0, 0.06, 2.1), (dx, -15.98, z + 1.05), _flat("door", (0.25, 0.18, 0.12)))
    h = D["door"]["handle"]
    _box("handle", (0.14, 0.03, 0.03), (h[0], h[1] + 0.02, h[2]), _flat("brass", (0.8, 0.65, 0.3)))
    r = D["rack"]
    _box("rack_post", (0.05, 0.05, r["hook_z"] - z + 0.1), (r["xy"][0], r["xy"][1], z + (r["hook_z"] - z + 0.1) / 2), _flat("rack", (0.15, 0.12, 0.1)))
    _box("hook", (0.12, 0.08, 0.02), (r["xy"][0], r["xy"][1] + 0.04, r["hook_z"]), _flat("rack", (0.15, 0.12, 0.1)))
    _box("doorman", (0.4, 0.3, 1.8), (D["doorman"]["xy"][0], D["doorman"]["xy"][1], z + 0.9), _flat("grey", (0.4, 0.4, 0.42)))


def render_review(name, kind, b0, b1, cams, out_root):
    """Round 32's review renders (Blender): kind prelude (the class and the crowd from their first counts, S1.2's camera),
    s51 (S5.1: the class, the crowd and the third dancer, half see-through, S5.1's camera), door / s13 (the door scene on its
    own clock with stand-in props, from the camera plan's stand-in angles), box (S7.3: Partner 4 with a box stand-in placed
    from box.json, S7.3's camera and a side view of the step)."""
    import bpy
    import dance as DA
    import dance_crowd as DC
    cfg = DA.cfg_load()
    world = DS.load_json("config/world.json")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = 30
    DA.stage(world)
    t0 = time.time()
    grey = _flat("crowd_grey", (0.42, 0.42, 0.45))
    frames = list(range(int(round(DS.Grid(swing=cfg["swing"]).time(b0) * 30)), int(round(DS.Grid(swing=cfg["swing"]).time(b1) * 30))))
    camobjs = {}
    if kind in ("prelude", "s51"):
        if kind == "prelude":
            info = DA.add_dancers(span=("1.1", "5.1"), into_current=True, checks=False, contacts=False)
            spans = [("3.1", "6.1")]
        else:
            info = DA.add_dancers(span=(DC.beat_bar(int(b0) - 1), DC.beat_bar(int(math.ceil(b1)) + 1)), into_current=True,
                                  checks=False, contacts=False)
            spans = [(DC.beat_bar(120), DC.beat_bar(int(math.ceil(b1)) + 1))]
        for gi in range(len(DC.groups())):
            for sp in spans:
                cf = DC.CrowdFloor(cfg, sp, gi)
                cf.solve(checks=False, contacts=False)
                for nm, d in cf.dancers.items():
                    _paint(d.coll.objects, grey)
                    lb = DC.leave_beat(cf.plan.couples[[c.spec["id"] for c in cf.plan.couples].index(nm.split("_", 1)[1])].spec)
                    f_ = int(round(cf.grid.time(lb) * 30))
                    for o in d.coll.objects:
                        for v, fr_ in ((False, f_ - 1), (True, f_)):
                            o.hide_render = v
                            o.keyframe_insert("hide_render", frame=fr_)
        if kind == "s51":
            S = SC["stranger"]
            SF = _scene_floor_class()
            CP, her = class_her_track()
            steps = sorted((k.t, F) for F in "LR" for k in her.feet[F] if k.kind not in ("tap", "kick", "start"))
            pb0, pb1 = S["floor"]["plan_b"]

            def build(P):
                fl_ = S["floor"]["side_flip_b"]

                def off(b):
                    u = DS.smooth(min(max((b - fl_[0]) / (fl_[1] - fl_[0]), 0.0), 1.0))
                    return S["back_m"], S["side_m"] * (1.0 - 2.0 * u)
                shadow_keys(P, P.tracks["stranger"], lambda t: her.pelvis(t), lambda t: float(her.yaw(t)[0]), steps, pb0, pb1, off)
                g_ = P.tracks["ghost"]
                g_.key(P.t0, (0.0, 100.0), 90.0)
                g_.key(P.T(pb1 + 2), (0.0, 100.0), 90.0)
                g_.step(DS.StepEv(P.t0, P.t0, "L", "start", "start"))
                g_.step(DS.StepEv(P.t0, P.t0, "R", "start", "start"))
                g_.walks.append((P.t0 - 1.0, P.T(pb1 + 3)))
            sfl = SF(cfg, b0, b1, [("stranger", "lead", S["fig"]), ("ghost", "follow", 17)], pb0, pb1, build, "stranger_floor")
            sfl.solve(checks=False, contacts=False)
            _paint(sfl.dancers["stranger"].coll.objects, _flat("stranger", (0.75, 0.82, 0.95), alpha=0.5))
            for o in sfl.dancers["ghost"].coll.objects:
                o.hide_render = True
        shot = "S1.2" if kind == "prelude" else "S5.1"
        if "plan" in cams:
            camobjs["plan"] = _cam_from_plan(DA, shot)
        if "top" in cams:
            cam = DA.make_camera("cam_top", 50.0)
            cam.data.type = "ORTHO"
            cam.data.ortho_scale = 28.0
            cam.location = (0.0, 0.0, 30.0)
            cam.rotation_euler = (0.0, 0.0, math.radians(90))
            camobjs["top"] = cam
        if "near" in cams:
            camobjs["near"] = _cam_at(DA, "cam_near", (2.6, -4.6, 1.7), (0.8, -2.4, 1.2), 35.0)
    elif kind in ("door", "s13"):
        DA.HAND_TARGETS = make_targets(kind, chain=DA.box_targets if DA.BOX else None)
        SF = _scene_floor_class()
        if kind == "door":
            tracks = [("follow3", "follow", 17), ("stranger", "lead", SC["stranger"]["fig"])]
            fl = SF(cfg, b0, b1, tracks, 123, 144, build_door, "scene_door")
        else:
            S13 = SC["door_scene"]["s13"]
            fl = SF(cfg, b0, b1, [("follow3", "follow", 17)], S13["plan_b"][0], S13["plan_b"][1], build_s13, "scene_s13")
        for d in fl.dancers.values():
            d.scene = kind
        fl.solve(checks=False, contacts=False)
        if "stranger" in fl.dancers:
            _paint(fl.dancers["stranger"].coll.objects, _flat("stranger", (0.75, 0.82, 0.95), alpha=0.5))
        if kind == "door" and os.environ.get("LEAVERS") and "leavers" in SC:
            # (round 37: the leaving couple on the same clock)
            Lv_ = SC["leavers"]
            DA.HAND_TARGETS = make_mime_targets(chain=DA.HAND_TARGETS)
            lfl = SF(cfg, max(b0, Lv_["b"][0]), min(b1, Lv_["b"][1]), leavers_tracks(),
                     Lv_["b"][0] - 1, Lv_["b"][1] + 1, build_leavers, "scene_leavers")
            for d in lfl.dancers.values():
                d.scene = "leavers"
            lfl.solve(checks=False, contacts=False)
        for sh_ in ("S5.2", "S5.6", "S5.7"):
            if f"plan{sh_}" in cams:
                camobjs[f"plan{sh_}"] = _cam_from_plan(DA, sh_, name=f"cam_plan_{sh_}")
        _props_door(DA)
        V = {"door_sign": ((4.0, -11.2, 1.75), (6.0, -15.6, 1.6), 30.0), "rack": ((3.3, -13.2, 1.6), (4.9, -15.5, 1.55), 35.0),
             "handle": ((4.3, -13.7, 1.5), (5.8, -15.5, 1.25), 50.0), "ear": ((3.7, -13.9, 1.6), (5.8, -15.4, 1.6), 60.0),
             "back": ((4.2, -10.2, 1.6), (5.6, -14.6, 1.2), 35.0), "wide": ((2.8, -11.4, 2.4), (5.6, -15.3, 1.0), 26.0),
             "side": ((6.95, -14.05, 1.75), (5.55, -15.35, 1.35), 28.0), "rackside": ((5.9, -15.75, 1.65), (4.7, -15.0, 1.45), 26.0)}
        for k in cams:
            if k.startswith("plan"):
                continue
            loc, aim, lens = V[k]
            camobjs[k] = _cam_at(DA, f"cam_{k}", loc, aim, lens)
    elif kind == "box":
        info = DA.add_dancers(span=(DC.beat_bar(int(b0) - 1), DC.beat_bar(int(math.ceil(b1)) + 1)), into_current=True,
                              checks=False, contacts=False)
        B = DA.BOX
        rec = json.loads((ROOT / "renders/m3/dance/verse3/box.json").read_text())
        S_ = B["size_m"]
        bx = _box("box", (S_["d"], S_["w"], S_["h"]), (0.0, 0.0, -5.0), _flat("cardboard", (0.6, 0.45, 0.28)))
        for r in rec["frames"]:
            bx.location = r["centre"]
            bx.rotation_euler = (0.0, 0.0, math.radians(r["yaw_deg"]))
            bx.keyframe_insert("location", frame=r["frame"])
            bx.keyframe_insert("rotation_euler", frame=r["frame"])
        T_ = rec["table"]
        fy = math.radians(T_["facing_deg"])
        ce = np.array(T_["near_edge_centre"]) + np.array([math.cos(fy), math.sin(fy)]) * T_["depth_m"] / 2
        _box("table", (T_["depth_m"], T_["width_m"], 0.04), (float(ce[0]), float(ce[1]), T_["top_z"] - 0.02), _flat("wood", (0.35, 0.22, 0.12)), rot_z=fy)
        _box("perimeter", (20.0, 4.0, 0.18), (0.0, -14.0, 0.09), _flat("carpet", (0.32, 0.18, 0.16)))
        if "plan" in cams:
            camobjs["plan"] = _cam_from_plan(DA, "S7.3")
        if "step" in cams:
            camobjs["step"] = _cam_at(DA, "cam_step", (6.4, -11.2, 0.9), (3.3, -12.2, 0.55), 30.0)
        if "lift" in cams:
            camobjs["lift"] = _cam_at(DA, "cam_lift", (2.4, -9.2, 1.4), (0.5, -10.9, 0.95), 35.0)
    elif kind in ("whisper", "whisper_nolean", "whisper_r33"):
        # round 33's review of a whisper: the class as the rig solves it (whisper_nolean: without the lean), two close
        # cameras on the couple's heads from her side and from his (keyed per frame from the solve without the lean,
        # low-passed, so both versions are seen from the same place)
        W_ = json.loads((ROOT / "config/whispers_rig.json").read_text())["whispers"]
        E = next(e for e in W_ if e["id"] == os.environ["WHISPER_ID"])
        if kind == "whisper_nolean":
            DA.WHISPERS = []
        if kind == "whisper_r33":
            # (round 33's lean: his joined hand not turned)
            DA.WHISPER_CFG["lean"]["turn_hand_deg"] = 0.0
        info = DA.add_dancers(span=(DC.beat_bar(int(b0) - 1), DC.beat_bar(int(math.ceil(b1)) + 1)), into_current=True,
                              checks=False, contacts=False)
        Z = np.load(ROOT / os.environ["WHISPER_CAM_JOINTS"])
        zf = np.asarray(Z["frames"], int)
        L_, F_ = Z[f"kp_{E['lead']}"].astype(float), Z[f"kp_{E['follow']}"].astype(float)
        hl, hf = L_[:, [0, 14, 15, 16, 17]].mean(1), F_[:, [0, 14, 15, 16, 17]].mean(1)
        k_ = np.ones(15) / 15.0
        sm = lambda x: np.stack([np.convolve(np.pad(x[:, j], 7, mode="edge"), k_, mode="valid") for j in range(3)], 1)
        hl, hf = sm(hl), sm(hf)
        if "hand" in cams:
            # (round 34: close on his joined hand, his left in her right, from outside the couple on the hands' side)
            Pm = sm((L_[:, 24] + L_[:, 33]) / 2.0)
            cam = DA.make_camera("cam_hand", 50.0)
            for f in frames:
                i = int(np.clip(np.searchsorted(zf, f), 0, len(zf) - 1))
                u = hf[i] - hl[i]
                u[2] = 0.0
                u /= max(np.linalg.norm(u), 1e-6)
                side_ = np.array([-u[1], u[0], 0.0])
                # (on the joined hands' side of the line between them, so neither body is in the way)
                M_ = (hl[i] + hf[i]) / 2.0
                if (Pm[i] - M_) @ side_ < 0.0:
                    side_ = -side_
                loc = Pm[i] + side_ * 0.75 + np.array([0.0, 0.0, 0.15])
                cam.location = tuple(loc)
                cam.rotation_euler = DA.look_rot(tuple(loc), tuple(Pm[i]))
                cam.keyframe_insert("location", frame=f)
                cam.keyframe_insert("rotation_euler", frame=f)
            camobjs["hand"] = cam
        if "farA" in cams or "farB" in cams:
            # (round 35, decisions 105's "never a kiss": from 6 m at eye height, still, square to the line between their heads
            # at the words' middle, from either side of it (farA, farB))
            bw = 0.5 * (E["words"][0] + E["words"][1])
            gw = DS.Grid(swing=cfg["swing"])
            iw = int(np.clip(np.searchsorted(zf, int(round(gw.time(bw) * 30))), 0, len(zf) - 1))
            Mw = (hl[iw] + hf[iw]) / 2.0
            uw = hf[iw] - hl[iw]
            uw[2] = 0.0
            uw /= max(np.linalg.norm(uw), 1e-6)
            pw = np.array([-uw[1], uw[0], 0.0])
            for nm_, sgn in (("farA", 1.0), ("farB", -1.0)):
                if nm_ in cams:
                    loc = Mw + pw * 6.0 * sgn
                    loc[2] = 1.6
                    camobjs[nm_] = _cam_at(DA, f"cam_{nm_}", tuple(loc), tuple(Mw - np.array([0.0, 0.0, 0.35])), 50.0)
        for nm_, sgn in (("her", 1.0), ("his", -1.0)):
            if nm_ not in cams:
                continue
            cam = DA.make_camera(f"cam_{nm_}", 45.0)
            for f in frames:
                i = int(np.clip(np.searchsorted(zf, f), 0, len(zf) - 1))
                M = (hl[i] + hf[i]) / 2.0
                u = (hf[i] - hl[i]) * sgn
                u[2] = 0.0
                u /= max(np.linalg.norm(u), 1e-6)
                c_, s_ = math.cos(math.radians(55)), math.sin(math.radians(55))
                d = np.array([u[0] * c_ - u[1] * s_, u[0] * s_ + u[1] * c_, 0.0])
                loc = M + d * 1.7 + np.array([0.0, 0.0, 0.12])
                cam.location = tuple(loc)
                cam.rotation_euler = DA.look_rot(tuple(loc), tuple(M - np.array([0, 0, 0.08])))
                cam.keyframe_insert("location", frame=f)
                cam.keyframe_insert("rotation_euler", frame=f)
            camobjs[nm_] = cam
    elif kind == "handsclose":
        # round 37's closes on a joined hand (HC_PAIR "lead2:Left/follow3:Right"; the camera keyed from HC_JOINTS, a solve's
        # joints): hA / hB from either side of the line between the partners, 0.55 m from the joined hands, a little above
        # (round 40: HC_PRE and HC_POST beats solved round it: a pass's hands are planned over the whole pass)
        info = DA.add_dancers(span=(DC.beat_bar(int(b0) - int(os.environ.get("HC_PRE", "1"))),
                                    DC.beat_bar(int(math.ceil(b1)) + int(os.environ.get("HC_POST", "1")))), into_current=True,
                              checks=False, contacts=False)
        pr_ = os.environ["HC_PAIR"]
        (ln_, ls_), (fn_, fs_) = [x.split(":") for x in pr_.split("/")]
        Z = np.load(ROOT / os.environ["HC_JOINTS"])
        zf = np.asarray(Z["frames"], int)
        pm_ = lambda K, s_: (K[:, 24] + K[:, 33]) / 2 if s_ == "Left" else (K[:, 45] + K[:, 54]) / 2
        Lk, Fk = Z[f"kp_{ln_}"].astype(float), Z[f"kp_{fn_}"].astype(float)
        Hm_ = (pm_(Lk, ls_) + pm_(Fk, fs_)) / 2.0
        ax_ = (Fk[:, 8] + Fk[:, 11]) / 2 - (Lk[:, 8] + Lk[:, 11]) / 2
        k_ = np.ones(11) / 11.0
        sm = lambda x: np.stack([np.convolve(np.pad(x[:, j], 5, mode="edge"), k_, mode="valid") for j in range(3)], 1)
        Hm_, ax_ = sm(Hm_), sm(ax_)
        # (round 38: hO from the open side of the line between them, the side whose sight line to the hands stays clearest of both
        # torsos; hU above and a little to that side)
        def _sd(p0, p1, q0, q1):
            d1, d2, r_ = p1 - p0, q1 - q0, p0 - q0
            a_, e_, f_ = d1 @ d1, d2 @ d2, d2 @ r_
            c_ = d1 @ r_
            b_ = d1 @ d2
            den = a_ * e_ - b_ * b_
            s_ = np.clip((b_ * f_ - c_ * e_) / den, 0, 1) if den > 1e-9 else 0.0
            t_ = np.clip((b_ * s_ + f_) / max(e_, 1e-9), 0, 1)
            s_ = np.clip((b_ * t_ - c_) / max(a_, 1e-9), 0, 1)
            return float(np.linalg.norm(p0 + d1 * s_ - q0 - d2 * t_))

        def _clear(sgn, upz, dist):
            cl = 9.0
            for f in frames[:: max(1, len(frames) // 6)]:
                i = int(np.clip(np.searchsorted(zf, f), 0, len(zf) - 1))
                u = ax_[i].copy(); u[2] = 0.0
                u /= max(np.linalg.norm(u), 1e-6)
                pp_ = np.array([-u[1], u[0], 0.0]) * sgn
                loc = Hm_[i] + pp_ * dist + np.array([0.0, 0.0, upz])
                for K_ in (Lk, Fk):
                    h_ = (K_[i, 8] + K_[i, 11]) / 2
                    n_ = K_[i, 1]
                    cl = min(cl, _sd(loc, Hm_[i] + (loc - Hm_[i]) * 0.35, h_, n_) - 0.19)
            return cl
        sg_ = 1.0 if _clear(1.0, 0.12, 0.6) >= _clear(-1.0, 0.12, 0.6) else -1.0
        for nm_, sgn in (("hA", 1.0), ("hB", -1.0), ("hO", sg_), ("hU", sg_)):
            if nm_ not in cams:
                continue
            cam = DA.make_camera(f"cam_{nm_}", float(os.environ.get("HC_LENS", "50")))
            for f in frames:
                i = int(np.clip(np.searchsorted(zf, f), 0, len(zf) - 1))
                u = ax_[i].copy(); u[2] = 0.0
                u /= max(np.linalg.norm(u), 1e-6)
                pp_ = np.array([-u[1], u[0], 0.0]) * sgn
                ds_ = float(os.environ.get("HC_DIST", "0.55"))
                up_ = {"hU": 0.50, "hO": 0.12}.get(nm_, 0.18)
                if nm_ == "hU":
                    loc = Hm_[i] + pp_ * 0.22 + np.array([0.0, 0.0, up_])
                else:
                    loc = Hm_[i] + pp_ * ds_ + np.array([0.0, 0.0, up_])
                cam.location = tuple(loc)
                cam.rotation_euler = DA.look_rot(tuple(loc), tuple(Hm_[i]))
                cam.keyframe_insert("location", frame=f)
                cam.keyframe_insert("rotation_euler", frame=f)
            camobjs[nm_] = cam
    elif kind == "armstrip":
        # round 38: an arm through consecutive frames (HC_POINT "lead1:Left" a dancer and arm; HC_JOINTS a solve's joints, the
        # camera follows the arm's elbow from its own body's front and a little up)
        # (round 40: HC_PRE and HC_POST beats solved round it: a pass's hands are planned over the whole pass)
        info = DA.add_dancers(span=(DC.beat_bar(int(b0) - int(os.environ.get("HC_PRE", "1"))),
                                    DC.beat_bar(int(math.ceil(b1)) + int(os.environ.get("HC_POST", "1")))), into_current=True,
                              checks=False, contacts=False)
        who_, sd_ = os.environ["HC_POINT"].split(":")
        Z = np.load(ROOT / os.environ["HC_JOINTS"])
        zf = np.asarray(Z["frames"], int)
        K_ = Z[f"kp_{who_}"].astype(float)
        ej_, sh_j = (6, 5) if sd_ == "Left" else (3, 2)
        k_ = np.ones(9) / 9.0
        smm = lambda x: np.stack([np.convolve(np.pad(x[:, j], 4, mode="edge"), k_, mode="valid") for j in range(3)], 1)
        P_ = smm(K_[:, ej_])
        f_ = smm((K_[:, 2] + K_[:, 5]) / 2 - (K_[:, 8] + K_[:, 11]) / 2 * 0.0)
        hipm = smm((K_[:, 8] + K_[:, 11]) / 2)
        lat_ = smm(K_[:, 2] - K_[:, 5])   # his right shoulder to left: across; front = up x across
        cam = DA.make_camera("cam_arm", float(os.environ.get("HC_LENS", "40")))
        for f in frames:
            i = int(np.clip(np.searchsorted(zf, f), 0, len(zf) - 1))
            u = lat_[i].copy(); u[2] = 0.0
            u /= max(np.linalg.norm(u), 1e-6)
            fr_v = np.array([u[1], -u[0], 0.0])
            side = (1.0 if sd_ == "Left" else -1.0)
            loc = P_[i] + fr_v * float(os.environ.get("HC_DIST", "1.2")) + u * side * -0.25 + np.array([0.0, 0.0, 0.25])
            cam.location = tuple(loc)
            cam.rotation_euler = DA.look_rot(tuple(loc), tuple(P_[i]))
            cam.keyframe_insert("location", frame=f)
            cam.keyframe_insert("rotation_euler", frame=f)
        camobjs["arm"] = cam
    elif kind == "shotcam":
        # round 41: the class through a planned shot's own camera (SC_SHOT; HC_PRE and HC_POST beats solved round the window)
        info = DA.add_dancers(span=(DC.beat_bar(int(b0) - int(os.environ.get("HC_PRE", "1"))),
                                    DC.beat_bar(int(math.ceil(b1)) + int(os.environ.get("HC_POST", "1")))), into_current=True,
                              checks=False, contacts=False)
        cam = _cam_from_plan(DA, os.environ["SC_SHOT"], "cam_shot")
        Zc_ = np.load(ROOT / "renders/m5/cameras" / os.environ["SC_SHOT"] / "camera.npz")
        cam.data.sensor_width = float(Zc_["sensor_width"])
        sc.render.resolution_x, sc.render.resolution_y = int(Zc_["size"][0]), int(Zc_["size"][1])
        camobjs["shot"] = cam
    elif kind == "boxhands":
        # round 33: the box carry, close on his hands (the camera follows the box from his right and a little ahead)
        info = DA.add_dancers(span=(DC.beat_bar(int(b0) - 1), DC.beat_bar(int(math.ceil(b1)) + 1)), into_current=True,
                              checks=False, contacts=False)
        B = DA.BOX
        rec = json.loads((ROOT / "renders/m3/dance/verse3/box.json").read_text())
        S_ = B["size_m"]
        bx = _box("box", (S_["d"], S_["w"], S_["h"]), (0.0, 0.0, -5.0), _flat("cardboard", (0.6, 0.45, 0.28)))
        cam = DA.make_camera("cam_hands", 40.0)
        rows = [r for r in rec["frames"] if r is not None]
        cy = np.array([r["centre"] for r in rows]); yy = np.array([r["yaw_deg"] for r in rows])
        for j, r in enumerate(rows):
            bx.location = r["centre"]
            bx.rotation_euler = (0.0, 0.0, math.radians(r["yaw_deg"]))
            bx.keyframe_insert("location", frame=r["frame"])
            bx.keyframe_insert("rotation_euler", frame=r["frame"])
            a0, a1 = max(0, j - 10), min(len(rows), j + 11)
            C = cy[a0:a1].mean(0)
            yw = math.radians(float(np.median(yy[a0:a1])))
            f_ = np.array([math.cos(yw), math.sin(yw), 0.0]); l_ = np.array([-math.sin(yw), math.cos(yw), 0.0])
            side = 1.0 if os.environ.get("BOX_CAM_SIDE", "right") == "right" else -1.0
            loc = C + f_ * 0.55 - l_ * side * 0.75 + np.array([0.0, 0.0, 0.25])
            cam.location = tuple(loc)
            cam.rotation_euler = DA.look_rot(tuple(loc), tuple(C))
            cam.keyframe_insert("location", frame=r["frame"])
            cam.keyframe_insert("rotation_euler", frame=r["frame"])
        T_ = rec["table"]
        fy = math.radians(T_["facing_deg"])
        ce = np.array(T_["near_edge_centre"]) + np.array([math.cos(fy), math.sin(fy)]) * T_["depth_m"] / 2
        _box("table", (T_["depth_m"], T_["width_m"], 0.04), (float(ce[0]), float(ce[1]), T_["top_z"] - 0.02), _flat("wood", (0.35, 0.22, 0.12)), rot_z=fy)
        _box("perimeter", (20.0, 4.0, 0.18), (0.0, -14.0, 0.09), _flat("carpet", (0.32, 0.18, 0.16)))
        camobjs["hands"] = cam
    print(f"SCENES render {name}: scene in {time.time() - t0:.0f} s", flush=True)
    R = cfg["render"]
    DA.render_settings(tuple(R["preview_size"]), R["preview_samples"])
    for k, cam in camobjs.items():
        sc.camera = cam
        od = Path(out_root) / name / k
        od.mkdir(parents=True, exist_ok=True)
        for f in frames:
            sc.frame_set(f)
            sc.render.filepath = str(od / f"{f:04d}.png")
            bpy.ops.render.render(write_still=True)
    (Path(out_root) / name / "frames.json").write_text(json.dumps({"frames": frames, "b": [b0, b1], "cams": list(camobjs)}))
    print(f"SCENES render {name}: done in {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    os.chdir(ROOT)
    cmd = argv[0]
    out = argv[1] if len(argv) > 1 else str(ROOT / "renders/m3/scenes_solve")
    if cmd == "stranger":
        solve_stranger(out)
    elif cmd == "door":
        solve_door(out, "door")
    elif cmd == "s13":
        solve_door(out, "s13")
    elif cmd == "leavers":
        solve_leavers(out)
    elif cmd == "render":
        render_review(argv[1], argv[2], float(argv[3]), float(argv[4]), argv[5].split(","), argv[6])
