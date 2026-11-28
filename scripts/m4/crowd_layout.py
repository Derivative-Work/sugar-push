"""M4 packed floor, part A (decisions 43; human interventions 25-26): the social couples' layout around the class line,
their motion, casting and checks. Numpy only: runs in the repo's .venv and inside Blender (blender/m4_crowd.py reads
its output).

- Slots (config/m4_look.json crowd): side columns either side of the class line, lanes crowd.side.step apart, each
  lane a slot at both x (inner and outer: slot ends nearly touching; decisions 45), centres jittered, and lanes at
  both ends of the hall's centre column, the instructor's patch kept clear. Each slot a few degrees off parallel, some
  turned round 180 degrees (ROTATED, never mirrored: a mirror would swap the hands). No body within camera_clear_m of
  a floor camera (slot_mid, the M4 shot cameras) or within crowd.clear_cams of those cameras (a crew's space). A share
  of slots seeks a near miss with a neighbour (crowd.near_miss).
- Motion: a class couple's own solved motion (renders/m3/dance_round23/<span>/joints.npz; not the main couple),
  moved rigidly into the slot and shifted by whole beats on the music's own grid (timing/timing_map.json), inside the
  span where that couple dances (no rotation in it). Neighbours never share a source couple and phase.
- Roles (human interventions 27, decisions 44): cast by person, not by sex. On the 2015 floor a few couples aren't a
  man leading a woman (config roles.views: women leading men where wide_entrance and mezzanine_down see them, women
  leading women, men leading men); on the 2025 floor a woman leads a man among the few. A patterned couple only on
  source rigs its people fit at a plausible height (feasible(): a woman leads on any lead rig but fig 20's).
- Casting: other library people (figs 0-47, the cast, the hall's scale people and the staged clone donors left out),
  by sex per role, each at most roles.max_uses[sex] times, repeats apart on the floor and in every repeat camera
  (cast(), then swaps); the dressing (lbs or retarget) and each retargeted person's scale to a plausible height near
  the rig's (fit(), target_height(); decisions 45). Clothes are re-tinted by outfit in blender/m4_crowd.py.
- Density (the coordinator's measure: m² per couple, nearest couple centre to centre) and, for part B, window_check():
  every pair across couples over 120 frames as the copies move.
- Checks at the frame: no body through another across couples (torso, head and limb capsules, clearance >= 2 cm;
  the closest approaches listed), and each slot that collides is re-drawn (offset, angle, turn) or dropped.
- Occlusion: per M4 shot camera, the share of the main couple's silhouette the class and crowd hide (nearer people
  only), over the shot's window, with the crowd's motion mapped onto that window by whole beats.
Writes renders/m4/crowd/layout.json.
Part B (decisions 46): --take lays out the S1.2 take's floor over the clip's frames (layout_take, main_take)
-> renders/m4/crowd/take/layout.json.
Usage: .venv/bin/python -I scripts/m4/crowd_layout.py [--report] [--take]
"""
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
CFG = json.loads((ROOT / "config" / "m4_look.json").read_text())
CR = CFG["crowd"]
SEED = json.loads((ROOT / "config" / "seeds.json").read_text())["m4_crowd"][0]
WORLD = json.loads((ROOT / "config" / "world.json").read_text())
DANCE = json.loads((ROOT / "config" / "dance.json").read_text())
BALL = json.loads((ROOT / "config" / "ballroom.json").read_text())
BEATS = np.array(json.loads((ROOT / "timing" / "timing_map.json").read_text())["beats"]["beats"])
OUT = ROOT / "renders" / "m4" / "crowd"
FPS = CFG["fps"]

# capsules on blender/dance_body.py's keypoints (COCO-18): (a, b, radius m); a == b is a sphere (the head)
CAPS = [((1, "hip"), 0.14), ((0, 0), 0.11), ((2, 3), 0.05), ((3, 4), 0.04), ((5, 6), 0.05), ((6, 7), 0.04),
        ((8, 9), 0.07), ((9, 10), 0.05), ((11, 12), 0.07), ((12, 13), 0.05)]


def rng(name):
    return np.random.default_rng(int(hashlib.sha256(f"{SEED}:{name}".encode()).hexdigest()[:8], 16))


def load_span(span):
    J = np.load(ROOT / CFG["dance_source"] / span / "joints.npz")
    names = [str(n) for n in J["names"]]
    frames = [int(f) for f in J["frames"]]
    return {n: J[f"kp_{n}"] for n in names}, frames


def shift_frame(f, k):
    """Frame f moved by k whole beats on the music's grid (the beat interval varies with the take's tempo)."""
    t = f / FPS
    i = int(np.searchsorted(BEATS, t) - 1)
    i = max(0, min(len(BEATS) - 1 - max(k, 0), i))
    j = max(0, min(len(BEATS) - 1, i + k))
    return int(round((t + BEATS[j] - BEATS[i]) * FPS))


def rot(theta):
    c, s = math.cos(theta), math.sin(theta)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def place(kp, src_lane_y, slot):
    """Source joints (n x 3, world) moved rigidly from the source lane's slot (x 0, y src_lane_y) into the slot."""
    R = rot(math.radians(slot["theta_deg"] + (180.0 if slot["turned"] else 0.0)))
    p = kp - np.array([0.0, src_lane_y, 0.0])
    return p @ R.T + np.array([slot["cx"], slot["cy"], 0.0])


def capsules(kp):
    """A dancer's capsules: list of (a, b, r) in world coordinates."""
    hip = (kp[8] + kp[11]) / 2
    out = []
    for (i, j), r in CAPS:
        a = kp[i]
        b = hip if j == "hip" else kp[j]
        out.append((a, b, r))
    return out


def seg_dist(p1, q1, p2, q2):
    """Closest distance between segments p1q1 and p2q2."""
    d1, d2, r = q1 - p1, q2 - p2, p1 - p2
    a, e, f = d1 @ d1, d2 @ d2, d2 @ r
    if a < 1e-9 and e < 1e-9:
        return float(np.linalg.norm(r))
    if a < 1e-9:
        s, t = 0.0, np.clip(f / e, 0, 1)
    else:
        c = d1 @ r
        if e < 1e-9:
            t, s = 0.0, np.clip(-c / a, 0, 1)
        else:
            b = d1 @ d2
            den = a * e - b * b
            s = np.clip((b * f - c * e) / den, 0, 1) if den > 1e-12 else 0.0
            t = (b * s + f) / e
            if t < 0:
                t, s = 0.0, np.clip(-c / a, 0, 1)
            elif t > 1:
                t, s = 1.0, np.clip((b - c) / a, 0, 1)
    return float(np.linalg.norm((p1 + d1 * s) - (p2 + d2 * t)))


def clearance(kpa, kpb):
    """The smallest capsule-to-capsule clearance between two dancers (m), quick reject by distance."""
    if np.linalg.norm((kpa[1] - kpb[1])[:2]) > 2.6:
        return 9.0
    best = 9.0
    for a1, b1, r1 in capsules(kpa):
        for a2, b2, r2 in capsules(kpb):
            best = min(best, seg_dist(a1, b1, a2, b2) - r1 - r2)
    return best


def class_couples(frame, kp, frames):
    """The class's couples at a frame: (lead, follow) by nearest partner (dance.json lanes), plus the instructor."""
    i = frames.index(frame)
    leads = [n for n in kp if n.startswith("lead")]
    fols = [n for n in kp if n.startswith("follow")]
    pairs = []
    for ld in leads:
        p = kp[ld][i][1]
        fo = min(fols, key=lambda f_: np.linalg.norm(kp[f_][i][1][:2] - p[:2]))
        pairs.append((ld, fo))
    return pairs


def slots():
    """The candidate slots: (id, cx, cy, kind). Side lanes crowd.side.step apart, each with a slot at every x in
    crowd.side.x (inner "a", outer "b": slot ends nearly touching), then the ends of the centre column."""
    S = CR["side"]
    out = []
    for side in (-1, 1):
        for i in range(S["lanes"]):
            y = round(S["y0"] + S["step"] * i, 3)
            for j, x in enumerate(S["x"]):
                out.append((f"{'W' if side < 0 else 'E'}{i:02d}{'ab'[j]}", x * side, y, "side"))
    for i, y in enumerate(CR["end_lanes_y"]):
        out.append((f"C{i}", CR["end_x"], y, "end"))
    return out


def floor_cameras():
    """Floor-level camera positions to keep a crew's space round: the ballroom's slot_mid and the M4 shot cameras
    (every frame of their windows)."""
    cams = {"slot_mid": [np.array(BALL["cameras"]["slot_mid"]["loc"])]}
    for sid in CFG["shots"]:
        p = ROOT / CFG["out"] / "shots" / sid / "camera.npz"
        if p.exists():
            cams[sid] = list(np.load(p)["matrix_world"][:, :3, 3])
    return cams


def layout(report=print, patterns=None, only=None, tag="2015"):
    """The social couples in their slots. patterns: {slot id: "WM"...}: those slots draw only source couples whose rigs
    the pattern's people fit at a plausible height (feasible()); only: the slots to fill (a thinner floor's few)."""
    patterns = patterns or {}
    F = CR["frame"]
    kp, frames = load_span(CR["span"])
    lane_y = WORLD["class_line"]["lane_y"]
    src = CR["source_couples"]
    src_lane = {tuple(c): lane for c, lane in zip([tuple(x) for x in src], CR["source_lanes"])}
    lo = {n: v for n, v in CR.get("source_min_frame", {}).items()}
    fi = frames.index(F)
    # the class at F (the main couple included; the instructor on his own)
    others = {}
    for ld, fo in class_couples(F, kp, frames):
        others[f"class_{ld}"] = [kp[ld][fi], kp[fo][fi]]
    others["instructor"] = [kp["instructor"][fi]]
    placed = []
    log = []
    cams = floor_cameras()
    crew = np.array([np.asarray(p)[:2] for ps in cams.values() for p in ps] +
                    [BALL["cameras"][c_]["loc"][:2] for c_ in CR["clear_cams"]])
    crew_r = np.array([CR["camera_clear_m"]] * (len(crew) - len(CR["clear_cams"])) + list(CR["clear_cams"].values()))
    NM = CR["near_miss"]
    for sid_, cx0, cy0, kind in slots():
        if only is not None and sid_ not in only:
            continue
        r = rng(f"layout:{tag}:{sid_}")
        jx, jy = CR["pos_jitter_m"]
        cx = cx0 + float(r.uniform(-jx, jx))
        cy = cy0 + float(r.uniform(-jy, jy))
        seek = bool(r.random() < NM["share"])          # this slot looks for a near miss with a neighbour

        def trial(slot, c, f2):
            """The couple's bodies in the slot, and their clearance to everyone placed, or None where the slot's
            rules fail (the floor's edge, a crew's space, the instructor's patch, a body through another)."""
            ly = lane_y[src_lane[tuple(c)]]
            pair = [place(kp[n][frames.index(f2)], ly, slot) for n in c]
            xy = np.concatenate([p[:, :2] for p in pair])
            df = WORLD["hall"]["dance_floor"]
            if xy[:, 0].min() < df["x"][0] + 0.15 or xy[:, 0].max() > df["x"][1] - 0.15 or \
               xy[:, 1].min() < df["y"][0] + 0.15 or xy[:, 1].max() > df["y"][1] - 0.15:
                return None
            # a crew's space: nobody within camera_clear_m of where a floor camera stands (slot_mid, and the M4 shot
            # cameras over their windows), nor within crowd.clear_cams' radius of those cameras
            if (np.linalg.norm(xy[:, None] - crew[None], axis=-1) < crew_r[None]).any():
                return None
            ins = np.array([WORLD["class_line"]["instructor"]["x"], WORLD["class_line"]["instructor"]["y"]])
            if np.linalg.norm(xy - ins, axis=1).min() < CR["instructor_clear_m"]:
                return None
            cl = min([clearance(a, b) for o in list(others.values()) for a in o for b in pair] + [9.0])
            if cl < CR["min_clear_m"]:
                return None
            return pair, cl, ly

        first = None
        for attempt in range(CR["tries"]):
            ok_src = [c_ for c_ in src if sid_ not in patterns or feasible(patterns[sid_], c_)]
            c = list(ok_src[int(r.integers(len(ok_src)))])
            k = int(r.integers(CR["offset_beats"][0], CR["offset_beats"][1] + 1))
            f2 = shift_frame(F, k)
            if f2 < max(frames[0] + 2, lo.get(c[0], 0), lo.get(c[1], 0)) or f2 > frames[-1] - 2:
                continue
            ang = float(r.uniform(*CR["jitter_deg"])) * (1 if r.random() < 0.5 else -1)
            turned = bool(r.random() < CR["turned_share"])
            slot = {"id": sid_, "cx": cx, "cy": cy, "theta_deg": ang, "turned": turned, "kind": kind}
            # neighbours: a different source couple or phase
            near = [p for p in placed if math.hypot(p["cx"] - cx, p["cy"] - cy) < 3.2]
            if any(p["src"] == c and (p["k"] - k) % 6 == 0 for p in near):
                continue
            t_ = trial(slot, c, f2)
            if t_ is None:
                continue
            pair, cl, ly = t_
            slot.update({"src": c, "src_lane_y": ly, "k": k, "src_frame": f2, "clear_m": round(cl, 3),
                         "seek_near_miss": seek})
            if not seek:
                first = (slot, pair)
                break
            # a near miss sought: every draw is tried, the one nearest the range's middle kept
            miss = abs(cl - sum(NM["range"]) / 2)
            if first is None or miss < first[2]:
                first = (slot, pair, miss)
        if first is not None and seek:
            slot, pair, _ = first
            first = (slot, pair)
            if not NM["range"][0] <= slot["clear_m"] <= NM["range"][1]:
                # then slid along its own axis toward a neighbour, a few cm at a time
                th = math.radians(slot["theta_deg"])
                hit = None
                for d in np.arange(NM["step_m"], NM["slide_m"] + 1e-6, NM["step_m"]):
                    for sg in (1, -1):
                        sl2 = dict(slot, cx=cx + sg * d * math.cos(th), cy=cy + sg * d * math.sin(th))
                        t2 = trial(sl2, slot["src"], slot["src_frame"])
                        if t2 is not None and NM["range"][0] <= t2[1] <= NM["range"][1]:
                            hit = (dict(sl2, clear_m=round(t2[1], 3), slid_m=round(float(sg * d), 2)), t2[0])
                            break
                    if hit:
                        break
                if hit:
                    first = hit
        if first is None:
            log.append(f"slot {sid_} dropped: no draw cleared the floor's edge, a crew's space, the instructor's patch "
                       f"or the others in {CR['tries']} tries")
            continue
        slot, pair = first
        placed.append(slot)
        others[sid_] = pair
    report(f"layout {tag}: {len(placed)} social couples placed, {len(log)} slots dropped")
    for l_ in log:
        report("  " + l_)
    return placed, others, kp, frames


SIZE_KEYS = ["height", "LeftUpLeg", "LeftLeg", "LeftArm", "LeftForeArm", "Spine", "Spine1", "Spine2", "Neck",
             "shoulders", "hips"]


def sizes():
    p = OUT / "figure_sizes.json"
    if not p.exists():
        raise SystemExit("renders/m4/crowd/figure_sizes.json missing: blender -b --factory-startup --python "
                         "scripts/m4/figure_sizes.py")
    return {int(k): v for k, v in json.loads(p.read_text()).items()}


def src_fig(name):
    """The library figure a class dancer is (config/dance.json cast: lead<i> is leads_by_lane[i], follow<j> is
    follows_by_lane[j])."""
    C = DANCE["cast"]
    i = int(name[-1])
    return C["leads_by_lane"][i] if name.startswith("lead") else C["follows_by_lane"][i]


def sex(fig):
    return "F" if fig % 2 == 1 else "M"


def target_height(fig, rig_fig, S):
    """The height a crowd person is scaled to (decisions 45): the rig's, kept inside a plausible adult range for the
    person's sex (crowd.heights)."""
    lo, hi = CR["heights"][sex(fig)]
    return min(max(S[rig_fig]["height"], lo), hi)


def feasible(pattern, couple, S=None):
    """Whether a role pattern's people fit a source couple's rigs at a plausible height (each within
    roles.height_tol of the rig's): a woman can't lead on a 1.89 m lead rig."""
    S = S or sizes()
    for want, name in zip(pattern, couple):
        rf = src_fig(name)
        lo, hi = CR["heights"]["F" if want == "W" else "M"]
        t = min(max(S[rf]["height"], lo), hi)
        if abs(t / S[rf]["height"] - 1) > CR["roles"]["height_tol"]:
            return False
    return True


def fit(fig, rig_fig, S):
    """How a person sits on a class dancer's rig: the bone-length ratios (person / rig) over SIZE_KEYS, the worst
    deviation, the dressing and the scale. "lbs" (blender/m4_stage.py's transfer onto the copied rig, the person at
    the rig's proportions) when the skeletons are the same template (the library's men's and women's rigs differ:
    men's Spine2 0.20-0.25 m, women's 0.13-0.18 m; the neck and the thigh-to-shin split differ too) and no bone is
    more than roles.lbs_tol off; else "retarget" (the person's own skeleton, scaled uniformly by `scale` to
    target_height(), posed from the copied rig: blender/m4_crowd.py)."""
    a, b = S[fig], S[rig_fig]
    ratios = {k: round(a[k] / b[k], 3) for k in SIZE_KEYS}
    dev = max(abs(v - 1) for v in ratios.values())
    method = "lbs" if sex(fig) == sex(rig_fig) and dev <= CR["roles"]["lbs_tol"] else "retarget"
    t = target_height(fig, rig_fig, S)
    scale = 1.0 if method == "lbs" else t / a["height"]
    shown = b["height"] if method == "lbs" else t
    # the casting's preference: a fit for the transfer first, then the least scaling
    cost = dev if method == "lbs" else 0.05 + abs(scale - 1)
    return {"ratios": ratios, "dev": round(dev, 3), "worst": max(ratios, key=lambda k: abs(ratios[k] - 1)),
            "height": ratios["height"], "method": method, "scale": round(scale, 4), "height_m": round(shown, 3),
            "height_vs_rig": round(shown / b["height"], 3), "cost": round(cost, 3)}


def pool_figs():
    C = DANCE["cast"]
    used = set(C["leads_by_lane"]) | set(C["follows_by_lane"]) | {C["instructor"]}
    scale = {p["who"] for p in BALL["people"]["list"]}
    skip = used | scale | set(CR["cast_exclude"])
    return [p for p in range(48) if p not in skip]


def cam_matrix(C):
    """A ballroom camera preset's 4x4 (config/ballroom.json: loc with target, or rot_deg)."""
    if "target" in C:
        return look_at(C["loc"], C["target"])
    M = np.eye(4)
    a, b, c = (math.radians(v) for v in C.get("rot_deg", [0, 0, 0]))
    Rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    M[:3, :3] = Rz @ Ry @ Rx
    M[:3, 3] = C["loc"]
    return M


def screen_xy(pts, cams=None):
    """{camera: (n x 2 pixel positions, n in-frame flags)} for world points through the ballroom cameras (the stills'
    size)."""
    sys.path.insert(0, str(ROOT / "scripts"))
    import m4_camera as MC
    W, H = CR["size"]
    out = {}
    for cname in cams or CR["repeat_cams"]:
        C = BALL["cameras"][cname]
        px, z = MC.project(np.asarray(pts, float), cam_matrix(C), C["lens"], (W, H))
        inside = (z > 0.2) & (px[:, 0] >= 0) & (px[:, 0] < W) & (px[:, 1] >= 0) & (px[:, 1] < H)
        # a repeat counts only where both copies are big enough to tell apart (a 1.7 m figure repeat_min_px tall)
        tall = C["lens"] / 36.0 * W * 1.7 / np.maximum(z, 0.2)
        inside &= tall >= CR["repeat_min_px"]
        if cname in CR.get("crew_cams", []):
            inside &= np.linalg.norm(np.asarray(pts)[:, :2] - np.array(C["loc"][:2]), axis=1) >= CR["camera_clear_m"]
        out[cname] = (px, inside)
    return out


def cast(placed, patterns, report=print, tag="2015"):
    """Library people for the crowd's leads and follows by each couple's role pattern ("MW" a man leading a woman, "WM"
    a woman leading a man, "WW", "MM"; decisions 44): each fig at most roles.max_uses[sex] times, the least used
    first, then the closest fit (fit()). Repeats kept apart on the floor (repeat_apart_m) and in every camera in
    crowd.repeat_cams (screen_apart: the two copies' chests at least that share of the frame's width apart where
    both are in it); where nobody fits, the spacing steps down through crowd.repeat_tiers (the tier used is kept)."""
    S = sizes()
    R = CR["roles"]
    W = CR["size"][0]
    pool = pool_figs()
    uses = {p: [] for p in pool}
    r = rng(f"cast:{tag}")
    scr = screen_xy([(s["cx"], s["cy"], 1.3) for s in placed])
    where = {s["id"]: i for i, s in enumerate(placed)}

    def apart(p, i, world_m, screen_share):
        for j in uses[p]:
            a, b = placed[i], placed[j]
            if math.hypot(a["cx"] - b["cx"], a["cy"] - b["cy"]) < world_m:
                return False
            for cname, (px, inside) in scr.items():
                if inside[i] and inside[j] and np.linalg.norm(px[i] - px[j]) < screen_share * W:
                    return False
        return True

    order = sorted(range(len(placed)), key=lambda i: (patterns.get(placed[i]["id"], "MW") == "MW", r.random()))
    tiers_used = {}
    for i in order:
        s = placed[i]
        pat = patterns.get(s["id"], "MW")
        s["pattern"] = pat
        for role, want in zip(("lead", "follow"), pat):
            rig_fig = src_fig(s["src"][0 if role == "lead" else 1])
            base = [p for p in pool if sex(p) == ("F" if want == "W" else "M") and len(uses[p]) < R["max_uses"][sex(p)]
                    and (role == "lead" or p != s.get("lead_fig"))]
            cands, tier = [], None
            for t_, (wm, ss) in enumerate(CR["repeat_tiers"]):
                cands = [p for p in base if apart(p, i, wm, ss)]
                if cands:
                    tier = t_
                    break
            if not cands:
                raise SystemExit(f"casting {tag}: no {want} for {s['id']} {role} (pool spent)")
            fig = min(cands, key=lambda p: (len(uses[p]), fit(p, rig_fig, S)["cost"]))
            f_ = fit(fig, rig_fig, S)
            s[f"{role}_fig"] = int(fig)
            s[f"{role}_rig_fig"] = int(rig_fig)
            s[f"{role}_fit"] = f_
            s[f"{role}_method"] = f_["method"]
            s[f"{role}_scale"] = f_["scale"]
            s[f"{role}_repeat_tier"] = tier
            tiers_used[tier] = tiers_used.get(tier, 0) + 1
            uses[fig].append(i)
    # then swaps between dancers of the same sex (the counts unchanged) while they space the repeats out further:
    # floor gaps under repeat_tiers[0][0] m and screen gaps under repeat_tiers[0][1] of the width cost, so does scaling
    wm0, ss0 = CR["repeat_tiers"][0]
    slots_ = [(i, role) for i in range(len(placed)) for role in ("lead", "follow")]
    fig_of = {(i, role): placed[i][f"{role}_fig"] for i, role in slots_}
    rigf = {(i, role): src_fig(placed[i]["src"][0 if role == "lead" else 1]) for i, role in slots_}

    def pen(a, b):
        A, B = placed[a[0]], placed[b[0]]
        v = max(0.0, wm0 - math.hypot(A["cx"] - B["cx"], A["cy"] - B["cy"])) / wm0
        for cname, (px, inside) in scr.items():
            if inside[a[0]] and inside[b[0]]:
                v += max(0.0, ss0 * W - float(np.linalg.norm(px[a[0]] - px[b[0]]))) / (ss0 * W)
        return v

    def cost_of(d, fig):
        c = sum(pen(d, e) for e in slots_ if e != d and fig_of[e] == fig)
        if fig_of[(d[0], "follow" if d[1] == "lead" else "lead")] == fig:
            c += 100.0
        return c + 0.5 * abs(fit(fig, rigf[d], S)["scale"] - 1)

    for it in range(CR["cast_swaps"]):
        a, b = slots_[int(r.integers(len(slots_)))], slots_[int(r.integers(len(slots_)))]
        fa, fb = fig_of[a], fig_of[b]
        if a[0] == b[0] or fa == fb or sex(fa) != sex(fb):
            continue
        before = cost_of(a, fa) + cost_of(b, fb)
        fig_of[a], fig_of[b] = fb, fa
        after = cost_of(a, fb) + cost_of(b, fa)
        if after >= before - 1e-9:
            fig_of[a], fig_of[b] = fa, fb
    uses = {p: [] for p in pool}
    for (i, role), fig in fig_of.items():
        s = placed[i]
        f_ = fit(fig, rigf[(i, role)], S)
        s[f"{role}_fig"] = int(fig)
        s[f"{role}_fit"] = f_
        s[f"{role}_method"] = f_["method"]
        s[f"{role}_scale"] = f_["scale"]
        s.pop(f"{role}_repeat_tier", None)
        uses[fig].append(i)
    n_by = {}
    for p, v in uses.items():
        if v:
            n_by.setdefault(len(v), []).append(p)
    # the nearest repeats, on the floor and per camera
    near_w, near_s = 99.0, {c: 9999.0 for c in scr}
    for p, v in uses.items():
        for a_ in range(len(v)):
            for b_ in range(a_ + 1, len(v)):
                A, B = placed[v[a_]], placed[v[b_]]
                near_w = min(near_w, math.hypot(A["cx"] - B["cx"], A["cy"] - B["cy"]))
                for cname, (px, inside) in scr.items():
                    if inside[v[a_]] and inside[v[b_]]:
                        near_s[cname] = min(near_s[cname], float(np.linalg.norm(px[v[a_]] - px[v[b_]])))
    report(f"casting {tag}: {len(pool)} library people in the pool; figs by uses {dict(sorted(n_by.items()))}; "
           f"patterns {dict(sorted(((k, list(patterns.values()).count(k)) for k in set(patterns.values()))))}; "
           f"dressing {sum(s[r_ + '_method'] == 'lbs' for s in placed for r_ in ('lead', 'follow'))} lbs, "
           f"{sum(s[r_ + '_method'] == 'retarget' for s in placed for r_ in ('lead', 'follow'))} retarget; "
           f"greedy spacing tiers {dict(sorted(tiers_used.items()))}, then {CR['cast_swaps']} swap tries; nearest repeat {near_w:.1f} m on the floor, "
           + ", ".join(f"{c} {v:.0f} px" for c, v in near_s.items()))
    close = {"floor_under_m": sum(1 for p, v in uses.items() for a_ in range(len(v)) for b_ in range(a_ + 1, len(v))
                                  if math.hypot(placed[v[a_]]["cx"] - placed[v[b_]]["cx"],
                                                placed[v[a_]]["cy"] - placed[v[b_]]["cy"]) < wm0)}
    for cname, (px, inside) in scr.items():
        close[cname] = sum(1 for p, v in uses.items() for a_ in range(len(v)) for b_ in range(a_ + 1, len(v))
                           if inside[v[a_]] and inside[v[b_]] and np.linalg.norm(px[v[a_]] - px[v[b_]]) < ss0 * W)
    report(f"  repeats closer than {wm0} m on the floor or {ss0:.0%} of the width in a camera (pairs): {close}")
    return pool, uses, {"close_pairs": close, "nearest_repeat_m": round(near_w, 2), "nearest_repeat_px": {c: round(v) for c, v in near_s.items()},
                        "tiers": tiers_used, "uses": {str(p): len(v) for p, v in uses.items()}}


def look_at(loc, target):
    """A camera's 4x4 world matrix (Blender: -Z toward the target, +Y up) from config/ballroom.json's loc/target."""
    loc, target = np.asarray(loc, float), np.asarray(target, float)
    f = target - loc
    f /= np.linalg.norm(f)
    x = np.cross(f, [0, 0, 1.0])
    x /= np.linalg.norm(x)
    y = np.cross(x, f)
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, -f, loc
    return M


def visibility(placed, others, cams, report=print, ids=None):
    """Per couple and ballroom camera (config roles.front.cams; the stills' 1280 x 704): the share of the couple's
    silhouette inside the frame and not hidden by anyone nearer (class, instructor, other crowd couples)."""
    sys.path.insert(0, str(ROOT / "scripts"))
    import m4_camera as MC
    W, H = CR["size"]
    LIMBS = [(1, 2), (1, 5), (2, 3), (3, 4), (5, 6), (6, 7), (1, 8), (8, 9), (9, 10), (1, 11), (11, 12), (12, 13), (0, 1)]
    out = {}
    for cname in cams:
        C = BALL["cameras"][cname]
        M = look_at(C["loc"], C["target"])
        lens = C["lens"]
        proj = {}
        for key, pts in others.items():
            proj[key] = [MC.project(p[:18], M, lens, (W, H)) for p in pts]
        for s in placed:
            if ids is not None and s["id"] not in ids:
                continue
            # a half-size canvas with a margin all round, to tell the part outside the frame
            ox, oy = W // 4, H // 4
            big = np.zeros((H // 2 + 2 * oy, W // 2 + 2 * ox), np.uint8)
            zs = []
            for px, z in proj[s["id"]]:
                zs.append(float(np.median(z[:14])))
                draw(big, 2 * px + 4 * np.array([ox, oy]), z, lens, 2 * W, LIMBS)
            tot = big.sum()
            sil = big[oy:oy + H // 2, ox:ox + W // 2]
            inside = sil.sum() / max(1, tot)
            occ = np.zeros_like(sil)
            for key, lst in proj.items():
                if key == s["id"]:
                    continue
                for px, z in lst:
                    if (z[:14] <= 0.1).any() or np.median(z[:14]) >= min(zs) - 0.2:
                        continue
                    draw(occ, 2 * px, z, lens, 2 * W, LIMBS)
            seen = float((sil & (1 - occ)).sum()) / max(1, tot)
            out.setdefault(s["id"], {})[cname] = {"in_frame": round(float(inside), 2), "seen": round(seen, 2),
                                                  "depth_m": round(min(zs), 1)}
    return out


def hidden_for(cam_pos, people, clear):
    """The dancers within `clear` m of a camera (2D on the floor): left out of it."""
    out = []
    for name, pts in people.items():
        for i, p in enumerate(pts):
            if np.linalg.norm(p[:, :2] - np.asarray(cam_pos)[:2], axis=1).min() < clear:
                out.append(f"{name}:{i}")
    return out


def check(others, report=print, n=8):
    """Every pair of dancers in different couples: the closest approaches (clearance in m)."""
    keys = list(others)
    res = []
    for a in range(len(keys)):
        for b in range(a + 1, len(keys)):
            for i, pa in enumerate(others[keys[a]]):
                for j, pb in enumerate(others[keys[b]]):
                    c = clearance(pa, pb)
                    if c < 0.5:
                        res.append((round(c, 3), f"{keys[a]}:{i}", f"{keys[b]}:{j}"))
    res.sort()
    bad = [x for x in res if x[0] < CR["min_clear_m"]]
    report(f"check at frame {CR['frame']}: {len(bad)} pairs under {CR['min_clear_m'] * 100:.0f} cm; closest: {res[:n]}")
    return res, bad


def occlusion(placed, report=print):
    """Per M4 shot camera: the share of the main couple's silhouette hidden by anyone nearer the camera (class and
    crowd; the shot's own hidden dancers and anyone within a crew's space left out), mean and worst over the window."""
    sys.path.insert(0, str(ROOT / "scripts"))
    import cv2
    import m4_camera as MC
    out = {}
    LIMBS = [(1, 2), (1, 5), (2, 3), (3, 4), (5, 6), (6, 7), (1, 8), (8, 9), (9, 10), (1, 11), (11, 12), (12, 13), (0, 1)]
    for sid in CFG["shots"]:
        sh = MC.shot_camera(sid)
        W, H = sh["size"]
        lens = sh["C"]["lens"]
        kp_s, frames_s = load_span(CR["span"])
        a0 = sh["frames"][0]
        # the crowd on this window: its frame-1716 offsets carried onto the window by whole beats
        dk = int(round((CR["frame"] - a0) / 20.0))
        cover, worst = [], 0.0
        for k_, f in enumerate(sh["frames"]):
            M = sh["mats"][k_]
            cam = M[:3, 3]
            people = []
            for n in sh["names"]:
                if n in sh["hidden"] or n in (sh["fol"], sh["lead"]):
                    continue
                people.append(sh["kp"][n][k_])
            for s in placed:
                f2 = shift_frame(f, s["k"] + dk)
                if not frames_s[0] <= f2 <= frames_s[-1]:
                    continue
                for nm in s["src"]:
                    p = place(kp_s[nm][frames_s.index(f2)], s["src_lane_y"], s)
                    if np.linalg.norm(p[:, :2] - cam[:2], axis=1).min() < CR["camera_clear_m"]:
                        continue
                    people.append(p)
            sil = np.zeros((H // 4, W // 4), np.uint8)
            zc = []
            for n in (sh["fol"], sh["lead"]):
                px, z = MC.project(sh["kp"][n][k_][:18], M, lens, (W, H))
                zc.append(np.median(z[:14]))
                draw(sil, px, z, lens, W, LIMBS)
            occ = np.zeros_like(sil)
            for p in people:
                px, z = MC.project(p[:18], M, lens, (W, H))
                if (z[:14] <= 0.1).any() or np.median(z[:14]) >= min(zc) - 0.3:
                    continue
                draw(occ, px, z, lens, W, LIMBS)
            v = float((sil & occ).sum()) / max(1, sil.sum())
            cover.append(v)
            worst = max(worst, v)
        out[sid] = {"mean": round(float(np.mean(cover)), 3), "worst": round(worst, 3),
                    "frames_over_10pct": int(np.sum(np.array(cover) > 0.10)), "frames": len(cover)}
        report(f"occlusion {sid}: the main couple hidden {out[sid]['mean']:.0%} on average, worst {worst:.0%}, "
               f"{out[sid]['frames_over_10pct']}/{len(cover)} frames over 10%")
    return out


def draw(img, px, z, lens, W, limbs):
    import cv2
    f = lens / 36.0 * W
    th = max(1, int(round(f * 0.13 / max(0.5, float(np.median(z[:14]))) / 4)))
    for a, b in limbs:
        if z[a] > 0.1 and z[b] > 0.1:
            cv2.line(img, tuple((px[a] / 4).astype(int)), tuple((px[b] / 4).astype(int)), 1, th)
    torso = np.array([px[2], px[5], px[11], px[8]]) / 4
    if (z[[2, 5, 8, 11]] > 0.1).all():
        cv2.fillConvexPoly(img, torso.astype(np.int32), 1)


def choose_wm(placed, others, report=print):
    """The women leading men (decisions 44-45: at least two seen in S1.2's wide): the nearest couples wide_entrance
    sees nearly whole, more than 4 m apart, and one more that both roles.front cameras see; chosen on a first layout,
    then laid out again on source rigs a woman can lead on."""
    R = CR["roles"]
    want = R["views"]["2015"].get("WM", 0)
    cams = R["front"]["cams"]
    vis = visibility(placed, others, cams)
    pat = {}
    far = lambda s: all(math.hypot(s["cx"] - p["cx"], s["cy"] - p["cy"]) > 4.0 for p in placed if p["id"] in pat)
    wide = sorted([s for s in placed if vis[s["id"]][cams[0]]["seen"] >= R["front"]["seen"]],
                  key=lambda s: vis[s["id"]][cams[0]]["depth_m"])
    both = sorted([s for s in placed if min(vis[s["id"]][c]["seen"] for c in cams) >= 0.5],
                  key=lambda s: -min(vis[s["id"]][c]["seen"] for c in cams))
    for lst, n in ((wide, min(2, want)), (both, want)):
        for s in lst:
            if len(pat) >= n:
                break
            if s["id"] not in pat and far(s):
                pat[s["id"]] = "WM"
    return pat


def choose_roles(placed, others, pat, report=print):
    """The rest of the 2015 floor's role patterns (config roles.views["2015"]): the women leading women and the men
    leading men spread over the floor, each on a slot whose source rigs its people fit (feasible()), more than 4 m
    from the other patterned couples."""
    want = CR["roles"]["views"]["2015"]
    pat = dict(pat)
    far = lambda s: all(math.hypot(s["cx"] - p["cx"], s["cy"] - p["cy"]) > 4.0 for p in placed if p["id"] in pat)
    r = rng("roles:2015")
    for kind in ("WW", "MM"):
        for _ in range(want.get(kind, 0)):
            cands = [s for s in placed if s["id"] not in pat and feasible(kind, s["src"]) and far(s)]
            cands = cands or [s for s in placed if s["id"] not in pat and feasible(kind, s["src"])]
            pick = cands[int(r.integers(len(cands)))]
            pat[pick["id"]] = kind
    report("roles 2015: " + ", ".join(f"{k} {v}" for k, v in sorted(pat.items())))
    return pat


def build_view(tag, report):
    """One floor's layout, roles and casting: "2015" every slot; "2025" the few in config views["2025"].keep."""
    R = CR["roles"]
    if tag == "2015":
        placed0, others0, kp, frames = layout(lambda *_: None, tag=tag)
        wm = choose_wm(placed0, others0, report)
        placed, others, kp, frames = layout(report, patterns=wm, tag=tag)
        lost = [k for k in wm if k not in {s["id"] for s in placed}]
        if lost:
            raise SystemExit(f"layout 2015: the slots {lost} didn't clear with a source a woman can lead on")
        pat = choose_roles(placed, others, wm, report)
    else:
        V = CR["views"][tag]
        pat = dict(R["views"][tag])
        placed, others, kp, frames = layout(report, patterns=pat, only=set(V["keep"]), tag=tag)
    pool, uses, rep_ = cast(placed, pat, report, tag)
    vis = visibility(placed, others, R["front"]["cams"], ids=[k for k, v in pat.items() if v != "MW"])
    for k, v in sorted(pat.items(), key=lambda kv: (kv[1], kv[0])):
        report(f"  {tag} {k} {v}: seen " + ", ".join(f"{c} {vis[k][c]['seen']:.0%} (in frame {vis[k][c]['in_frame']:.0%}, "
                                                    f"{vis[k][c]['depth_m']} m)" for c in R["front"]["cams"]))
    return placed, others, pat, vis, rep_


def density(placed):
    """The coordinator's measure (decisions 45): the floor's area per couple, and each couple's nearest neighbour,
    centre to centre (the slots' centres; the class at x 0 on its lanes)."""
    df = WORLD["hall"]["dance_floor"]
    area = (df["x"][1] - df["x"][0]) * (df["y"][1] - df["y"][0])
    c = np.array([(0.0, y) for y in WORLD["class_line"]["lane_y"]] + [(s["cx"], s["cy"]) for s in placed])
    d = np.linalg.norm(c[:, None] - c[None], axis=-1)
    np.fill_diagonal(d, 99)
    nn = d.min(1)
    return {"couples": len(c), "m2_per_couple": round(area / len(c), 2), "nearest_median_m": round(float(np.median(nn)), 2),
            "nearest_min_m": round(float(nn.min()), 2), "nearest_max_m": round(float(nn.max()), 2)}


def seg_dist_v(p1, q1, p2, q2):
    """seg_dist over broadcast arrays (..., 3)."""
    d1, d2, r = q1 - p1, q2 - p2, p1 - p2
    a, e = (d1 * d1).sum(-1), (d2 * d2).sum(-1)
    b, c, f = (d1 * d2).sum(-1), (d1 * r).sum(-1), (d2 * r).sum(-1)
    a_, e_ = np.maximum(a, 1e-12), np.maximum(e, 1e-12)
    den = a * e - b * b
    s = np.where(den > 1e-12, np.clip((b * f - c * e) / np.maximum(den, 1e-12), 0, 1), 0.0)
    t = (b * s + f) / e_
    s = np.where(t < 0, np.clip(-c / a_, 0, 1), np.where(t > 1, np.clip((b - c) / a_, 0, 1), s))
    t = np.clip(t, 0, 1)
    pa, pe = a < 1e-9, e < 1e-9
    s = np.where(pa, 0.0, np.where(pe, np.clip(-c / a_, 0, 1), s))
    t = np.where(pe, 0.0, np.where(pa, np.clip(f / e_, 0, 1), t))
    return np.linalg.norm((p1 + d1 * s[..., None]) - (p2 + d2 * t[..., None]), axis=-1)


def caps_v(P):
    """Capsules for a dancer's points over frames (T x n x 3): (T x 10 x 3) ends a, b and the radii."""
    hip = (P[:, 8] + P[:, 11]) / 2
    A, B, rad = [], [], []
    for (i, j), r_ in CAPS:
        A.append(P[:, i])
        B.append(hip if j == "hip" else P[:, j])
        rad.append(r_)
    return np.stack(A, 1), np.stack(B, 1), np.array(rad)


def window_check(placed, half=60, report=print, fr=None):
    """For part B: the crowd as it moves (each couple at its own whole-beat offset) over the frames frame - half to
    frame + half - 1, every pair of dancers in different couples: the closest approach and the frames under
    min_clear_m (from the layout's joints, the class as solved)."""
    F = CR["frame"]
    kp, frames = load_span(CR["span"])
    const = fr is not None                      # the take: each couple's lag a constant number of frames
    fr = fr or [f for f in range(F - half, F + half) if frames[0] <= f <= frames[-1]]
    lane_y = WORLD["class_line"]["lane_y"]
    P = {}
    for ld, fo in class_couples(F, kp, frames):
        for n in (ld, fo):
            P[(f"class_{ld}", n)] = np.stack([kp[n][frames.index(f)] for f in fr])
    P[("instructor", "instructor")] = np.stack([kp["instructor"][frames.index(f)] for f in fr])
    for s in placed:
        for n in s["src"]:
            rows = []
            for f in fr:
                f2 = f + s["d_frames"] if const else min(max(shift_frame(f, s["k"]), frames[0]), frames[-1])
                rows.append(place(kp[n][frames.index(f2)], s["src_lane_y"], s))
            P[(s["id"], n)] = np.stack(rows)
    keys = list(P)
    caps = {k: caps_v(P[k]) for k in keys}
    res = []
    for a in range(len(keys)):
        for b in range(a + 1, len(keys)):
            if keys[a][0] == keys[b][0]:
                continue
            if np.linalg.norm(P[keys[a]][:, 1, :2] - P[keys[b]][:, 1, :2], axis=1).min() > 2.6:
                continue
            A0, A1, ra = caps[keys[a]]
            B0, B1, rb = caps[keys[b]]
            d = seg_dist_v(A0[:, :, None], A1[:, :, None], B0[:, None], B1[:, None]) - ra[None, :, None] - rb[None, None, :]
            m = d.reshape(len(fr), -1).min(1)
            res.append((float(m.min()), int(fr[int(m.argmin())]), int((m < CR["min_clear_m"]).sum()), keys[a], keys[b]))
    res.sort()
    bad = [x for x in res if x[0] < CR["min_clear_m"]]
    couples_bad = sorted({x[3][0] for x in bad} | {x[4][0] for x in bad})
    report(f"window {fr[0]}-{fr[-1]} ({len(fr)} frames): {len(bad)} pairs of dancers under {CR['min_clear_m'] * 100:.0f} cm "
           f"at some frame ({len(couples_bad)} couples involved), {sum(x[2] for x in bad)} pair-frames; closest "
           + str([(round(x[0], 3), x[1], x[3][0], x[4][0]) for x in res[:5]]))
    return {"frames": [fr[0], fr[-1]], "pairs_under": len(bad), "couples_involved": couples_bad,
            "pair_frames_under": int(sum(x[2] for x in bad)),
            "closest": [(round(x[0], 3), x[1], x[3][0], x[3][1], x[4][0], x[4][1]) for x in res[:20]]}


# ---------------------------------------------------------------- part B: the S1.2 take (decisions 46)

def take_window():
    """The take's frames: the clip's song frames (crowd.take.clip_beat: S1.2's first beat) and the chorus 1 frames
    that play on them, crowd.take.beats_into_span whole beats later (the window starts on a beat in both), run on at
    the span's own rate for crowd.take.n frames (the two grids drift by under 2 frames over the clip)."""
    T = CR["take"]
    b0, K, n = T["clip_beat"], T["beats_into_span"], T["n"]
    c0 = int(round(BEATS[b0 + K] * FPS))
    s0 = int(round(BEATS[b0] * FPS))
    drift = ((BEATS[b0 + K + 6] - BEATS[b0 + K]) - (BEATS[b0 + 6] - BEATS[b0])) * FPS
    return {"chorus": list(range(c0, c0 + n)), "clip": list(range(s0, s0 + n)), "c0": c0, "s0": s0, "K": K,
            "drift_frames_6_beats": round(float(drift), 2)}


def offset_frames(k, c0):
    """A crowd couple's lag behind the class: k whole beats at the window's start, held as a constant number of frames
    over the clip (so its motion is the source's, frame for frame)."""
    return shift_frame(c0, k) - c0


def motion(kp, frames, name, fr, d, ly, slot):
    idx = [frames.index(f + d) for f in fr]
    P = kp[name][idx]
    return np.stack([place(P[i], ly, slot) for i in range(len(idx))])


def win_clear(pair, others, boxes):
    """The smallest clearance between the couple's two dancers (T x n x 3 each) and everyone in others (key -> list of
    T x n x 3) over every frame; boxes: each other dancer's xy box over the window (a quick reject 1.2 m out)."""
    best = 9.0
    caps_a = [caps_v(P) for P in pair]
    for P, (A0, A1, ra) in zip(pair, caps_a):
        lo_, hi_ = P[:, :14, :2].reshape(-1, 2).min(0) - 1.2, P[:, :14, :2].reshape(-1, 2).max(0) + 1.2
        for key, lst in others.items():
            for j, Q in enumerate(lst):
                bl, bh = boxes[key][j]
                if (bh < lo_).any() or (bl > hi_).any():
                    continue
                B0, B1, rb = caps_v(Q)
                d = seg_dist_v(A0[:, :, None], A1[:, :, None], B0[:, None], B1[:, None]) - ra[None, :, None] - rb[None, None, :]
                best = min(best, float(d.min()))
    return best


def main_occluder(cam):
    """The take's main couple (crowd.take.couple) as seen from the take's camera on every 4th frame: silhouettes
    (quarter size) and depths, to test how much of them a crowd couple would hide."""
    T = CR["take"]
    C = BALL["cameras"][T["camera"]]
    M = cam_matrix(C)
    W, H = CR["size"]
    LIMBS = [(1, 2), (1, 5), (2, 3), (3, 4), (5, 6), (6, 7), (1, 8), (8, 9), (9, 10), (1, 11), (11, 12), (12, 13), (0, 1)]
    return M, C["lens"], LIMBS


def calm_holds(pair, NR):
    """True when the couple's joined hands (hand centres within 12 cm: the mean of each hand's 21 points) stay below
    both dancers' shoulders and slower than NR["fast_mps"] on every frame (no turn, no fast hold)."""
    A, B_ = pair
    hands = lambda P: (P[:, 24:45].mean(1), P[:, 45:66].mean(1))
    la, ra = hands(A)
    lb, rb = hands(B_)
    sh = np.minimum((A[:, 2, 2] + A[:, 5, 2]) / 2, (B_[:, 2, 2] + B_[:, 5, 2]) / 2)
    for x, y in ((la, lb), (la, rb), (ra, lb), (ra, rb)):
        j = np.linalg.norm(x - y, axis=1) < 0.12
        m = (x + y) / 2
        v = np.r_[0.0, np.linalg.norm(np.diff(m, axis=0), axis=1) * FPS]
        if (j & (m[:, 2] > sh)).any() or (j & (v > NR["fast_mps"])).any():
            return False
    return True


def layout_take(report=print, patterns=None):
    """The S1.2 take's floor (decisions 46): the A2 slots and rules with every draw scored over the clip's frames: on
    the floor, out of the take camera's clear space (crowd.clear_cams; the other shots' crew spaces don't apply), off
    the instructor's patch, and clear of everyone at every frame (the class as solved, the couples placed). Near-miss
    seekers keep the draw whose closest approach over the clip is nearest the range's middle. Where nothing clears in
    crowd.tries draws, the best draw slides along its own axis until it clears, else the slot is dropped. No couple
    may hide more than take.occlusion_max of the main couple's silhouette at any 4th frame (its own share)."""
    sys.path.insert(0, str(ROOT / "scripts"))
    import m4_camera as MC
    patterns = patterns or {}
    T = CR["take"]
    tw = take_window()
    fr = tw["chorus"]
    c0 = tw["c0"]
    kp, frames = load_span(CR["span"])
    lane_y = WORLD["class_line"]["lane_y"]
    src = CR["source_couples"]
    src_lane = {tuple(c): lane for c, lane in zip([tuple(x) for x in src], CR["source_lanes"])}
    lo = dict(CR.get("source_min_frame", {}))
    ii = [frames.index(f) for f in fr]
    others = {}
    for ld, fo in class_couples(CR["frame"], kp, frames):
        others[f"class_{ld}"] = [kp[ld][ii], kp[fo][ii]]
    others["instructor"] = [kp["instructor"][ii]]
    boxes = {k: [(Q[:, :14, :2].reshape(-1, 2).min(0), Q[:, :14, :2].reshape(-1, 2).max(0)) for Q in v]
             for k, v in others.items()}
    crew = np.array([BALL["cameras"][c_]["loc"][:2] for c_ in CR["clear_cams"]])
    crew_r = np.array(list(CR["clear_cams"].values()))
    ins = np.array([WORLD["class_line"]["instructor"]["x"], WORLD["class_line"]["instructor"]["y"]])
    df = WORLD["hall"]["dance_floor"]
    NM = CR["near_miss"]
    # the main couple from the take camera, every 4th frame
    M, lens, LIMBS = main_occluder(T["camera"])
    W, H = CR["size"]
    sub = list(range(0, len(fr), 4))
    main_sil, main_z = [], []
    for i in sub:
        sil = np.zeros((H // 4, W // 4), np.uint8)
        zs = []
        for n_ in T["couple"]:
            px, z = MC.project(kp[n_][ii[i]][:18], M, lens, (W, H))
            zs.append(float(np.median(z[:14])))
            draw(sil, px, z, lens, W, LIMBS)
        main_sil.append(sil)
        main_z.append(min(zs))

    def hides(pair):
        worst = 0.0
        for q, i in enumerate(sub):
            occ = np.zeros_like(main_sil[q])
            for P in pair:
                px, z = MC.project(P[i][:18], M, lens, (W, H))
                if (z[:14] <= 0.1).any() or np.median(z[:14]) >= main_z[q] - 0.3:
                    continue
                draw(occ, px, z, lens, W, LIMBS)
            if occ.any():
                worst = max(worst, float((main_sil[q] & occ).sum()) / max(1, main_sil[q].sum()))
        return worst

    placed, log = [], []

    def trial(slot, c, d):
        ly = lane_y[src_lane[tuple(c)]]
        pair = [motion(kp, frames, n_, fr, d, ly, slot) for n_ in c]
        xy = np.concatenate([P[:, :14, :2].reshape(-1, 2) for P in pair])
        if xy[:, 0].min() < df["x"][0] + 0.15 or xy[:, 0].max() > df["x"][1] - 0.15 or \
           xy[:, 1].min() < df["y"][0] + 0.15 or xy[:, 1].max() > df["y"][1] - 0.15:
            return None
        if (np.linalg.norm(xy[:, None] - crew[None], axis=-1) < crew_r[None]).any():
            return None
        if np.linalg.norm(xy - ins, axis=1).min() < CR["instructor_clear_m"]:
            return None
        # the near third (decisions 49, option c): a couple within near.m of the camera may not raise a joined hand
        # above the shoulders (a turn) or move one faster than near.fast_mps, at any frame
        NR = T.get("near")
        if NR:
            pel = np.concatenate([(P[:, 8, :2] + P[:, 11, :2]) / 2 for P in pair])
            if np.linalg.norm(pel - cam_xy, axis=1).min() < NR["m"] and not calm_holds(pair, NR):
                return None
        cl = win_clear(pair, others, boxes)
        return pair, cl, ly

    cam_xy = np.array(BALL["cameras"][T["camera"]]["loc"][:2])
    for sid_, cx0, cy0, kind in slots():
        r = rng(f"take:{sid_}")
        jx, jy = CR["pos_jitter_m"]
        cx = cx0 + float(r.uniform(-jx, jx))
        cy = cy0 + float(r.uniform(-jy, jy))
        seek = bool(r.random() < NM["share"])
        best, best_any = None, None
        for attempt in range(CR["tries"]):
            ok_src = [c_ for c_ in src if sid_ not in patterns or feasible(patterns[sid_], c_)]
            c = list(ok_src[int(r.integers(len(ok_src)))])
            k = int(r.integers(CR["offset_beats"][0], CR["offset_beats"][1] + 1))
            d = offset_frames(k, c0)
            if fr[0] + d < max(frames[0] + 2, lo.get(c[0], 0), lo.get(c[1], 0)) or fr[-1] + d > frames[-1] - 2:
                continue
            ang = float(r.uniform(*CR["jitter_deg"])) * (1 if r.random() < 0.5 else -1)
            turned = bool(r.random() < CR["turned_share"])
            slot = {"id": sid_, "cx": cx, "cy": cy, "theta_deg": ang, "turned": turned, "kind": kind}
            near = [p for p in placed if math.hypot(p["cx"] - cx, p["cy"] - cy) < 3.2]
            if any(p["src"] == c and (p["k"] - k) % 6 == 0 for p in near):
                continue
            t_ = trial(slot, c, d)
            if t_ is None:
                continue
            pair, cl, ly = t_
            slot.update({"src": c, "src_lane_y": ly, "k": k, "d_frames": d, "src_frame": CR["frame"] + d,
                         "clear_m": round(cl, 3), "seek_near_miss": seek})
            if best_any is None or cl > best_any[2]:
                best_any = (slot, pair, cl)
            if cl < CR["min_clear_m"]:
                continue
            occ = hides(pair)
            if occ > T["occlusion_max"]:
                continue
            slot["hides_main"] = round(occ, 3)
            if not seek:
                best = (slot, pair, 0.0)
                break
            miss = abs(cl - sum(NM["range"]) / 2)
            if best is None or miss < best[2]:
                best = (slot, pair, miss)
        if best is None and best_any is not None:
            # nothing cleared: the best draw slides along its own axis, a few cm at a time
            slot0 = best_any[0]
            th = math.radians(slot0["theta_deg"])
            for dd in np.arange(NM["step_m"], T["slide_m"] + 1e-6, NM["step_m"]):
                hit = None
                for sg in (1, -1):
                    sl2 = dict(slot0, cx=cx + sg * dd * math.cos(th), cy=cy + sg * dd * math.sin(th))
                    t2 = trial(sl2, slot0["src"], slot0["d_frames"])
                    if t2 is not None and t2[1] >= CR["min_clear_m"]:
                        occ = hides(t2[0])
                        if occ <= T["occlusion_max"]:
                            hit = (dict(sl2, clear_m=round(t2[1], 3), slid_m=round(float(sg * dd), 2),
                                        hides_main=round(occ, 3)), t2[0], 0.0)
                            break
                if hit:
                    best = hit
                    break
        if best is None:
            log.append(f"slot {sid_} dropped: no draw or slide cleared every frame of the clip")
            continue
        slot, pair, _ = best
        placed.append(slot)
        others[sid_] = pair
        boxes[sid_] = [(P[:, :14, :2].reshape(-1, 2).min(0), P[:, :14, :2].reshape(-1, 2).max(0)) for P in pair]
    report(f"layout take: {len(placed)} social couples placed, {len(log)} slots dropped; "
           f"{sum(1 for s in placed if s.get('slid_m'))} slid")
    for l_ in log:
        report("  " + l_)
    return placed, others, kp, frames, tw


def main_take():
    """The S1.2 take's layout, roles and casting (decisions 46) -> renders/m4/crowd/take/layout.json."""
    out = OUT / CR["take"].get("dir", "take")
    out.mkdir(parents=True, exist_ok=True)
    lines = []
    rep = lambda s: (print(s), lines.append(s))
    R = CR["roles"]
    cams = R["front"]["cams"]
    tw = take_window()
    mid = CR["take"]["n"] // 2
    placed0, others0, kp, frames, tw = layout_take(lambda *_: None)
    om = {k: [P[mid] for P in v] for k, v in others0.items()}
    for s in placed0:
        s["_cx"], s["_cy"] = s["cx"], s["cy"]
    wm = choose_wm(placed0, om, rep)
    placed, others, kp, frames, tw = layout_take(rep, patterns=wm)
    lost = [k for k in wm if k not in {s["id"] for s in placed}]
    if lost:
        raise SystemExit(f"layout take: the slots {lost} didn't clear with a source a woman can lead on")
    om = {k: [P[mid] for P in v] for k, v in others.items()}
    pat = choose_roles(placed, om, wm, rep)
    pool, uses, rep_ = cast(placed, pat, rep, "take")
    vis = {}
    for i, tag_ in ((0, "first"), (mid, "middle"), (CR["take"]["n"] - 1, "last")):
        o_ = {k: [P[i] for P in v] for k, v in others.items()}
        vis[tag_] = visibility(placed, o_, cams, ids=[k for k, v in pat.items() if v != "MW"])
    for k, v in sorted(pat.items(), key=lambda kv: (kv[1], kv[0])):
        rep(f"  take {k} {v}: seen in {cams[0]} " + ", ".join(f"{t} {vis[t][k][cams[0]]['seen']:.0%}" for t in vis) +
            f" ({vis['middle'][k][cams[0]]['depth_m']} m)")
    den = density(placed)
    rep(f"density take: {den}")
    win = window_check(placed, report=rep, fr=tw["chorus"])
    counts = {"class": 7, "side_W": sum(s["id"].startswith("W") for s in placed),
              "side_E": sum(s["id"].startswith("E") for s in placed), "ends": sum(s["id"].startswith("C") for s in placed)}
    counts["total"] = sum(counts.values())
    (out / "layout.json").write_text(json.dumps({
        "window": tw, "couples": placed, "views": {"2015": {"couples": placed, "patterns": pat, "visibility": vis,
                                                            "repeats": rep_, "density": den}},
        "counts": counts, "window_check": win, "log": lines}, indent=1,
        default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)))
    print("->", (out / "layout.json").relative_to(ROOT))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    lines = []
    rep = lambda s: (print(s), lines.append(s))
    views = {}
    for tag in ("2015", "2025"):
        placed, others, pat, vis, rep_ = build_view(tag, rep)
        res, bad = check(others, rep)
        views[tag] = {"couples": placed, "patterns": pat, "visibility": vis, "closest": res[:20], "under_min": bad,
                      "repeats": rep_, "density": density(placed)}
        rep(f"density {tag}: {views[tag]['density']}")
        if tag == "2015":
            placed15, others15 = placed, others
    cams = floor_cameras()
    hid = {c: sorted(set(sum((hidden_for(p, {k: v for k, v in others15.items()}, CR["camera_clear_m"]) for p in ps[:: max(1, len(ps) // 10)]), [])))
           for c, ps in cams.items()}
    for c, h in hid.items():
        rep(f"crew's space round {c}: {len(h)} dancers left out of it at frame {CR['frame']}: {h[:10]}")
    occ = occlusion(placed15, rep) if "--occlusion" in sys.argv or "--report" in sys.argv else {}
    win = window_check(placed15, report=rep) if "--window" in sys.argv or "--report" in sys.argv else {}
    counts = {"class": 7, "side_W": sum(s["id"].startswith("W") for s in placed15),
              "side_E": sum(s["id"].startswith("E") for s in placed15), "ends": sum(s["id"].startswith("C") for s in placed15)}
    counts["total"] = sum(counts.values())
    rep(f"couples 2015: {counts}")
    (OUT / "layout.json").write_text(json.dumps({"frame": CR["frame"], "span": CR["span"], "couples": placed15,
                                                 "views": views, "counts": counts, "closest": views["2015"]["closest"],
                                                 "under_min": views["2015"]["under_min"], "camera_hidden": hid,
                                                 "occlusion": occ, "window": win, "log": lines}, indent=1,
                                                default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)))
    print("->", (OUT / "layout.json").relative_to(ROOT))


if __name__ == "__main__":
    main_take() if "--take" in sys.argv else main()
