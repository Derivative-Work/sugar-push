"""M4 packed floor, part A (decisions 43; human interventions 25-26): the social couples' layout around the class line,
their motion, casting and checks. Numpy only: runs in the repo's .venv and inside Blender (blender/m4_crowd.py reads
its output).

- Slots (config/m4_look.json crowd): side columns either side of the class line, one slot per lane, lanes
  crowd.side.step apart, alternately inner and outer (a brick pattern, slot ends nearly touching across lanes), and
  lanes at both ends of the hall's centre column, the instructor's patch kept clear. Each slot a few degrees off
  parallel, some turned round 180 degrees (ROTATED, never mirrored: a mirror would swap the hands).
- Motion: a class couple's own solved motion (renders/m3/dance_round23/<span>/joints.npz; not the main couple),
  moved rigidly into the slot and shifted by whole beats on the music's own grid (timing/timing_map.json), inside the
  span where that couple dances (no rotation in it). Neighbours never share a source couple and phase.
- Roles (human interventions 27, decisions 44): cast by person, not by sex. On the 2015 floor a few couples aren't a
  man leading a woman (config roles.views: women leading men where wide_entrance and mezzanine_down see them, women
  leading women, men leading men); on the 2025 floor a woman leads a man among the few. Women lead on the class's
  woman lead's own motion (lead4 with follow5, her rig the women's skeleton).
- Casting: other library people (figs 0-47, the cast, the hall's scale people and the staged clone donors left out),
  by sex per role, each at most roles.max_uses[sex] times, repeats at least crowd.repeat_apart_m apart, re-tinted;
  the build fit to the rig and the dressing (lbs or retarget) per dancer (fit()).
- Checks at the frame: no body through another across couples (torso, head and limb capsules, clearance >= 2 cm;
  the closest approaches listed), and each slot that collides is re-drawn (offset, angle, turn) or dropped.
- Cameras: anyone within crowd.camera_clear_m of a floor camera is left out of that camera (a crew's space).
- Occlusion: per M4 shot camera, the share of the main couple's silhouette the class and crowd hide (nearer people
  only), over the shot's window, with the crowd's motion mapped onto that window by whole beats.
Writes renders/m4/crowd/layout.json.
Usage: .venv/bin/python -I scripts/m4/crowd_layout.py [--report]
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
    """The candidate slots: (id, cx, cy, kind)."""
    S = CR["side"]
    out = []
    for side in (-1, 1):
        for i in range(S["lanes"]):
            y = S["y0"] + S["step"] * i
            x = S["x"][(i + (0 if side < 0 else 1)) % 2] * side
            out.append((f"{'W' if side < 0 else 'E'}{i:02d}", x, y, "side"))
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


def layout(report=print, forced=None, only=None, tag="2015"):
    """The social couples in their slots. forced: {slot id: source couple} (the women-led couples dance the class's
    woman lead's own motion, lead4 with follow5: her rig is the women's skeleton); other slots draw from the source
    couples but those reserved (roles.w_lead_source); only: the slots to fill (a thinner floor's few)."""
    forced = forced or {}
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
    wsrc = list(CR["roles"]["w_lead_source"])
    free_src = [c for c in src if list(c) != wsrc]
    placed = []
    log = []
    cams = floor_cameras()
    for sid_, cx, cy, kind in slots():
        if only is not None and sid_ not in only:
            continue
        r = rng(f"layout:{tag}:{sid_}")
        ok = False
        for attempt in range(CR["tries"]):
            c = list(forced[sid_]) if sid_ in forced else list(free_src[int(r.integers(len(free_src)))])
            k = int(r.integers(CR["offset_beats"][0], CR["offset_beats"][1] + 1))
            f2 = shift_frame(F, k)
            if f2 < max(frames[0] + 2, lo.get(c[0], 0), lo.get(c[1], 0)) or f2 > frames[-1] - 2:
                continue
            ang = float(r.uniform(*CR["jitter_deg"])) * (1 if r.random() < 0.5 else -1)
            turned = bool(r.random() < CR["turned_share"])
            slot = {"id": sid_, "cx": cx, "cy": cy, "theta_deg": ang, "turned": turned, "kind": kind}
            ly = lane_y[src_lane[tuple(c)]]
            pair = [place(kp[n][frames.index(f2)], ly, slot) for n in c]
            # on the floor, with the slot's dancers inside it
            xy = np.concatenate([p[:, :2] for p in pair])
            df = WORLD["hall"]["dance_floor"]
            if xy[:, 0].min() < df["x"][0] + 0.15 or xy[:, 0].max() > df["x"][1] - 0.15 or \
               xy[:, 1].min() < df["y"][0] + 0.15 or xy[:, 1].max() > df["y"][1] - 0.15:
                continue
            # the instructor's patch
            ins = np.array([WORLD["class_line"]["instructor"]["x"], WORLD["class_line"]["instructor"]["y"]])
            if np.linalg.norm(xy - ins, axis=1).min() < CR["instructor_clear_m"]:
                continue
            # neighbours: a different source couple or phase
            near = [p for p in placed if math.hypot(p["cx"] - cx, p["cy"] - cy) < 3.2]
            if any(p["src"] == c and (p["k"] - k) % 6 == 0 for p in near):
                continue
            cl = min([clearance(a, b) for o in list(others.values()) for a in o for b in pair] + [9.0])
            if cl < CR["min_clear_m"]:
                continue
            slot.update({"src": c, "src_lane_y": ly, "k": k, "src_frame": f2, "clear_m": round(cl, 3)})
            placed.append(slot)
            others[sid_] = pair
            ok = True
            break
        if not ok:
            log.append(f"slot {sid_} dropped: no draw cleared the floor's edge, the instructor's patch or the others in "
                       f"{CR['tries']} tries")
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


def fit(fig, rig_fig, S):
    """How a person sits on a class dancer's rig: the bone-length ratios (person / rig) over SIZE_KEYS, the worst
    deviation, and the dressing that keeps the person's own build: "lbs" (blender/m4_stage.py's transfer onto the
    copied rig) when the skeletons are the same template (the library's men's and women's rigs differ: men's Spine2
    0.20-0.25 m, women's 0.13-0.18 m; the neck and the thigh-to-shin split differ too) and no bone is more than
    roles.lbs_tol off, else "retarget" (the person's own skeleton posed from the copied rig: blender/m4_crowd.py)."""
    a, b = S[fig], S[rig_fig]
    ratios = {k: round(a[k] / b[k], 3) for k in SIZE_KEYS}
    dev = max(abs(v - 1) for v in ratios.values())
    method = "lbs" if sex(fig) == sex(rig_fig) and dev <= CR["roles"]["lbs_tol"] else "retarget"
    # the casting's preference: a fit for the transfer first, then the closest height (a retargeted dancer keeps their
    # own bones; their height sets how far the copy's pose and hand-holds are stretched)
    cost = dev if method == "lbs" else 0.05 + abs(ratios["height"] - 1)
    return {"ratios": ratios, "dev": round(dev, 3), "worst": max(ratios, key=lambda k: abs(ratios[k] - 1)),
            "height": ratios["height"], "method": method, "cost": round(cost, 3)}


def pool_figs():
    C = DANCE["cast"]
    used = set(C["leads_by_lane"]) | set(C["follows_by_lane"]) | {C["instructor"]}
    scale = {p["who"] for p in BALL["people"]["list"]}
    skip = used | scale | set(CR["cast_exclude"])
    return [p for p in range(48) if p not in skip]


def cast(placed, patterns, report=print, tag="2015"):
    """Library people for the crowd's leads and follows by each couple's role pattern ("MW" a man leading a woman, "WM"
    a woman leading a man, "WW", "MM"): each fig at most roles.max_uses[sex] times, repeats at least
    crowd.repeat_apart_m apart and re-tinted, the least used first, then the closest build to the rig. A dancer in a
    mixed role (a woman leading, a man following) is within roles.height_tol of the rig's height."""
    S = sizes()
    R = CR["roles"]
    pool = pool_figs()
    uses = {p: [] for p in pool}
    r = rng(f"cast:{tag}")
    # the mixed-role couples first (the few people who fit them), then the rest in a shuffled order
    order = sorted(range(len(placed)), key=lambda i: (patterns.get(placed[i]["id"], "MW") == "MW", r.random()))
    for i in order:
        s = placed[i]
        pat = patterns.get(s["id"], "MW")
        s["pattern"] = pat
        for role, want in zip(("lead", "follow"), pat):
            rig_fig = src_fig(s["src"][0 if role == "lead" else 1])
            mixed = (role == "lead") != (want == "M")
            cands = [p for p in pool if sex(p) == ("F" if want == "W" else "M")
                     and len(uses[p]) < R["max_uses"][sex(p)]
                     and all(math.hypot(s["cx"] - x, s["cy"] - y) >= CR["repeat_apart_m"] for x, y in uses[p])
                     and (role == "lead" or p != s.get("lead_fig"))]
            if mixed:
                cands = [p for p in cands if abs(S[p]["height"] / S[rig_fig]["height"] - 1) <= R["height_tol"]] or cands
            if not cands:
                raise SystemExit(f"casting {tag}: no {want} for {s['id']} {role} (pool spent)")
            fig = min(cands, key=lambda p: (len(uses[p]), fit(p, rig_fig, S)["cost"]))
            f_ = fit(fig, rig_fig, S)
            s[f"{role}_fig"] = int(fig)
            s[f"{role}_rig_fig"] = int(rig_fig)
            s[f"{role}_fit"] = f_
            s[f"{role}_method"] = f_["method"]
            s[f"{role}_tint"] = 0.0 if not uses[fig] else float(r.choice([-1, 1]) * r.uniform(0.12, 0.35))
            uses[fig].append((s["cx"], s["cy"]))
    n_by = {}
    for p, v in uses.items():
        if v:
            n_by.setdefault(len(v), []).append(p)
    report(f"casting {tag}: {len(pool)} library people in the pool; figs by uses {dict(sorted(n_by.items()))}; "
           f"patterns {dict(sorted(((k, list(patterns.values()).count(k)) for k in set(patterns.values()))))}; "
           f"dressing {sum(s[r_ + '_method'] == 'lbs' for s in placed for r_ in ('lead', 'follow'))} lbs, "
           f"{sum(s[r_ + '_method'] == 'retarget' for s in placed for r_ in ('lead', 'follow'))} retarget")
    return pool, uses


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


def choose_roles(placed, others, report=print):
    """The 2015 floor's role patterns (config roles.views["2015"]): the women leading men in the front half where both
    roles.front.cams see them best; the women leading women and the men leading men spread over the rest."""
    R = CR["roles"]
    want = R["views"]["2015"]
    vis = visibility(placed, others, R["front"]["cams"])
    cams = R["front"]["cams"]
    front = [s for s in placed if s["cy"] < 0 and s["id"] in vis]
    pat = {}
    # the first in both cameras' frames, unhidden, nearest overall; the next the nearest the wide sees whole (a large
    # figure in S1.2's frame), more than 4 m from the first
    both = [s for s in front if all(vis[s["id"]][c]["seen"] >= R["front"]["seen"] for c in cams)]
    both.sort(key=lambda s: sum(vis[s["id"]][c]["depth_m"] for c in cams))
    wide = [s for s in front if vis[s["id"]][cams[0]]["seen"] >= R["front"]["seen"]]
    wide.sort(key=lambda s: vis[s["id"]][cams[0]]["depth_m"])
    for lst in (both, wide):
        for s in lst:
            if sum(v == "WM" for v in pat.values()) >= want.get("WM", 0):
                break
            if s["id"] not in pat and all(math.hypot(s["cx"] - p["cx"], s["cy"] - p["cy"]) > 4.0
                                          for p in placed if p["id"] in pat):
                pat[s["id"]] = "WM"
                break
    r = rng("roles:2015")
    rest = [s for s in placed if s["id"] not in pat]
    for kind in ("WW", "MM"):
        for _ in range(want.get(kind, 0)):
            far = [s for s in rest if s["id"] not in pat and
                   all(math.hypot(s["cx"] - p["cx"], s["cy"] - p["cy"]) > 4.0 for p in placed if p["id"] in pat)]
            pick = far[int(r.integers(len(far)))] if far else rest[int(r.integers(len(rest)))]
            pat[pick["id"]] = kind
    report("roles 2015: " + ", ".join(f"{k} {v}" for k, v in sorted(pat.items())) + "; the women leading men seen by "
           + ", ".join(f"{k} {vis[k]}" for k, v in pat.items() if v == "WM"))
    return pat


def build_view(tag, report):
    """One floor's layout, roles and casting: "2015" every slot; "2025" the few in config views["2025"].keep."""
    R = CR["roles"]
    wsrc = list(R["w_lead_source"])
    if tag == "2015":
        placed0, others0, kp, frames = layout(lambda *_: None, tag=tag)
        pat = choose_roles(placed0, others0, report)
        forced = {k: wsrc for k, v in pat.items() if v[0] == "W"}
        placed, others, kp, frames = layout(report, forced=forced, tag=tag)
        lost = [k for k in pat if k not in {s["id"] for s in placed}]
        if lost:
            raise SystemExit(f"layout 2015: the role slots {lost} didn't clear with the women's source couple")
    else:
        V = CR["views"][tag]
        pat = dict(R["views"][tag])
        forced = {k: wsrc for k, v in pat.items() if v[0] == "W"}
        placed, others, kp, frames = layout(report, forced=forced, only=set(V["keep"]), tag=tag)
    pool, uses = cast(placed, pat, report, tag)
    vis = visibility(placed, others, R["front"]["cams"], ids=[k for k, v in pat.items() if v != "MW"])
    for k, v in pat.items():
        report(f"  {tag} {k} {v}: seen " + ", ".join(f"{c} {vis[k][c]['seen']:.0%} (in frame {vis[k][c]['in_frame']:.0%}, "
                                                    f"{vis[k][c]['depth_m']} m)" for c in R["front"]["cams"]))
    return placed, others, pat, vis


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    lines = []
    rep = lambda s: (print(s), lines.append(s))
    views = {}
    for tag in ("2015", "2025"):
        placed, others, pat, vis = build_view(tag, rep)
        res, bad = check(others, rep)
        views[tag] = {"couples": placed, "patterns": pat, "visibility": vis, "closest": res[:20], "under_min": bad}
        if tag == "2015":
            placed15, others15 = placed, others
    cams = floor_cameras()
    hid = {c: sorted(set(sum((hidden_for(p, {k: v for k, v in others15.items()}, CR["camera_clear_m"]) for p in ps[:: max(1, len(ps) // 10)]), [])))
           for c, ps in cams.items()}
    for c, h in hid.items():
        rep(f"crew's space round {c}: {len(h)} dancers left out of it at frame {CR['frame']}: {h[:8]}")
    occ = occlusion(placed15, rep) if "--occlusion" in sys.argv or "--report" in sys.argv else {}
    counts = {"class": 7, "side_W": sum(s["id"].startswith("W") for s in placed15),
              "side_E": sum(s["id"].startswith("E") for s in placed15), "ends": sum(s["id"].startswith("C") for s in placed15)}
    counts["total"] = sum(counts.values())
    rep(f"couples 2015: {counts}")
    (OUT / "layout.json").write_text(json.dumps({"frame": CR["frame"], "span": CR["span"], "couples": placed15,
                                                 "views": views, "counts": counts, "closest": views["2015"]["closest"],
                                                 "under_min": views["2015"]["under_min"], "camera_hidden": hid,
                                                 "occlusion": occ, "log": lines}, indent=1,
                                                default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)))
    print("->", (OUT / "layout.json").relative_to(ROOT))


if __name__ == "__main__":
    main()
