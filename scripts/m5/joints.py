"""Joint viability per frame for a dancer's arm, from keypoints (decisions 198, human interventions 69): the shoulder, the elbow, the forearm
and the wrist, each read against two tiers:
  natural: about 80% of normal active range, what a dancer does under a partner's light load; excess is REPORTED, not failed;
  injury:  past normal active range, or a loaded combination that injures; any such frame FAILS.

Keypoints (66 x 3, the project's layout, scripts/m5/handgeo.py kp66): body 0 nose, 1 neck, 2/3/4 right shoulder/elbow/wrist, 5/6/7 left
shoulder/elbow/wrist, 8/11 right/left hip, ...; left hand 24-44, right hand 45-65 (OpenPose hand order: 0 wrist, 5 index MCP, 9 middle MCP,
17 little MCP). What the reader needs per frame: both shoulders, the neck, both hips (the chest frame), and for the arm its shoulder,
elbow, wrist and the hand's index, middle and little knuckles. Any source that gives those points works: the rig's joints.npz (rx/<window>),
its reach rows put into the world, an arm model's rows, a bake's keypoints. (The contact measure's npz hold hands only, no shoulder: they
can be read only together with the rows that place the arm.)

Angles (degrees):
  chest (thorax) frame, after ISB (Wu et al. 2005, J Biomech 38:981-992): Y up (the neck minus the hips' middle), Z to the right (right
    shoulder minus left, made perpendicular to Y), X forward (Y x Z).
  shoulder, thoraco-humeral, ISB Y-X'-Y'' (the humerus against the chest frame): plane of elevation (0 = out to the side, 90 = forward,
    past 90 = across the body, below 0 = behind), elevation (0 = arm down, 180 = straight up), axial rotation (+ internal, - external;
    0 = the forearm pointing forward with the arm at the side and the elbow bent). The humerus frame: Y from the elbow to the shoulder; Z
    normal to the plane of the humerus and the forearm, pointing out (laterally); X = Y x Z. Below 10 degrees of elevation the plane of
    elevation is undefined (gimbal): it is reported as 0 and the axial rotation as the whole turn about the humerus. Near straight up
    the same gimbal: only the plane minus the axial rotation means anything, and an arm passing over the top swings the plane and the
    ISB axial rotation by up to 180 between two frames with nothing turning. There the rotation is read against the arm raised FORWARD
    (the flexion path, the clinical reference for 180 of flexion): axial + 90 - plane. That also gets Codman's paradox right: an arm
    taken up sideways in neutral rotation reads 90 internal at the top (full abduction needs about 90 of external rotation; the
    greater tuberosity impinges without it), and one taken up sideways with 90 of external rotation reads neutral at the top, as the
    same arm raised forward does. The two readings are eased from 135 (ISB) to 165 (flexion path) of elevation ('overhead_weight');
    'shoulder_axial_isb' keeps the plain ISB value.
    Where the elbow is straighter than STRAIGHT (20) degrees the forearm no longer defines the humerus's rotation. There, the humerus
    and the forearm's rotation are read from the hand: the forearm's rotation is carried from the nearest frame (in a sequence) where
    the elbow is bent more than 20 degrees, or taken as neutral when there is none, and the elbow's flexion direction is the one the hand's
    knuckle line gives at that rotation. Such frames are marked 'straight' and their axial rotation and pronation are 'carried'.
  elbow: flexion 0 (straight) to 150; negative = hyperextension (bent backwards, against the flexion direction the hand gives).
  forearm: pronation (+) / supination (-) from neutral (thumb up with the elbow bent: the hand's knuckle line, index to little, lies in the
    elbow's plane, pointing away from the upper arm), read as the knuckle line's turn about the forearm.
  wrist: flexion (+ toward the palm) / extension (-), radial (+ toward the thumb) / ulnar (-) deviation: the hand's axis (wrist to middle
    knuckle) against the forearm, in the palm's and the knuckle line's directions.

LIMITS (normal active range, degrees; natural = about 80% of it), with sources:
  shoulder elevation in the planes from out to the side to forward: 180 (flexion and abduction 180; AAOS, Greene & Heckman 1994, The
    Clinical Measurement of Joint Motion; AMA Guides 5th ed.). natural 145.
  shoulder across the body: the humerus at most 45 past the body's mid-plane toward the other side (horizontal adduction about 130 from
    abduction, i.e. 40 past straight ahead at 90 of elevation; adduction in front of the body about 50; Clarkson, Musculoskeletal
    Assessment, 2000; AAOS). natural 36. Read from the humerus's direction, so it holds at any elevation, including overhead.
  shoulder behind the body: the humerus at most 60 behind the frontal plane with the arm low (extension 60; AAOS), 45 at 90 of elevation
    (horizontal abduction about 45; Clarkson), 30 overhead (150 and above). natural 80%.
  (the plane of elevation itself is reported, not checked: it is undefined near the side and near straight up)
  shoulder axial rotation, depending on elevation (AAOS: internal 70 and external 90 measured at 90 abduction; at the side internal
    rotation is limited by the trunk (about 80-90 with the hand behind the back) and external about 60-70; Clarkson, Norkin & White,
    Measurement of Joint Motion, 2016):
      internal: 90 at elevation 0, falling linearly to 70 at 90 and above; natural 80%.
      external: 65 at elevation 0, rising linearly to 90 at 90 and above; natural 80%.
  elbow flexion: 150 (AAOS 150; AMA 140); natural 120. Hyperextension: she up to 5, he 0 (AAOS 0; up to 5-10 is common, more in women;
    decisions 198); natural: no hyperextension at all.
  forearm pronation 80, supination 80 (AAOS 80/80); natural 64 each.
  wrist: natural = the palms' limits (flexion 40, extension 65, radial 20, ulnar 25; the project's comfort limits); injury past AAOS normal
    (flexion 80, extension 70, radial 20, ulnar 30).
LOADED COMBINATIONS that injure (decisions 198; the shoulder's impingement and instability positions, e.g. Neer 1972, Hawkins & Kennedy 1980
  for impingement in high elevation with internal rotation; the apprehension position of anterior instability, abduction with external
  rotation and horizontal abduction, Rowe & Zarins 1981):
  - high elevation with full internal rotation: elevation over 120 with internal rotation over 50;
  - full external rotation with the arm out and back: external rotation over 75 with elevation 60-120 and the humerus over 10 behind the
    frontal plane;
  - the arm forced behind the back while raised: the humerus over 25 behind the frontal plane with elevation over 60 and internal
    rotation over 40.

  .venv/bin/python scripts/m5/joints.py test                      (the validation poses)
  .venv/bin/python scripts/m5/joints.py npz <joints.npz> <kp key, e.g. kp_follow3> <Right|Left> [frames=a-b] [who=her|him]
In code: read_kp(kp66_sequence, side, who) -> per-frame dicts; arm_frame(...) for one frame of points; tiers(m, who)."""
import sys, json, math
import numpy as np

STRAIGHT = 20.0; OVERHEAD = (135.0, 165.0)
def _n(v): v = np.asarray(v, float); n = np.linalg.norm(v); return v / n if n > 1e-9 else v * 0.0
def _rot(a, deg):
    a = _n(a); t = math.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K
def _sang(u, v, ax):          # (signed angle from u to v about ax, both projected perpendicular to ax)
    ax = _n(ax); u = _n(u - ax * (u @ ax)); v = _n(v - ax * (v @ ax)); return math.degrees(math.atan2(float(np.cross(u, v) @ ax), float(u @ v)))
def thorax(rsh, lsh, neck, rhip, lhip):
    """the chest frame (columns X forward, Y up, Z right) and its origin, from both shoulders, the neck and both hips"""
    y = _n(np.asarray(neck, float) - (np.asarray(rhip, float) + np.asarray(lhip, float)) / 2.0); z = np.asarray(rsh, float) - np.asarray(lsh, float); z = _n(z - y * (z @ y)); x = np.cross(y, z)
    return np.stack([x, y, z], 1), (np.asarray(rsh, float) + np.asarray(lsh, float)) / 2.0
def arm_frame(side, T, sh, el, wr, idx, mid, lit, carry_pron=None):
    """one frame's angles. T: the chest frame (3x3, columns X fwd, Y up, Z right); points in the world. carry_pron: the forearm's rotation to
    assume where the elbow is straight (None = neutral). The left arm is read mirrored (its Z negated in the chest frame), so its angles
    mean the same as the right's."""
    m = np.diag([1.0, 1.0, -1.0 if side == "Left" else 1.0]); L = lambda p: m @ (T.T @ np.asarray(p, float))
    S, E, Wr, I, Mi, Li = (L(p) for p in (sh, el, wr, idx, mid, lit))
    u = S - E; f = _n(Wr - E); Yh = _n(u); k = _n(Li - I); h = _n(Mi - Wr)
    bend = math.degrees(math.acos(max(-1.0, min(1.0, float(_n(u) @ f)))))          # (180 = straight)
    flex = 180.0 - bend; straight = flex < STRAIGHT
    b_act = _n(u - f * (u @ f))          # (the inside of the bend, perpendicular to the forearm)
    if not straight:
        n0 = -b_act; pron = -_sang(n0, k, f); hyper = 0.0; d_flex = b_act; carried = False
    else:
        pron = 0.0 if carry_pron is None else float(carry_pron); d_flex = _n(-(_rot(f, pron) @ k))          # (the flexion direction the hand gives at that rotation)
        d_flex = _n(d_flex - f * (d_flex @ f)); carried = True
        if flex > 1.0 and float(b_act @ d_flex) < 0.0: hyper = flex; flex = -flex
        else: hyper = 0.0
    fv = f if not straight else _n(-Yh * math.cos(math.radians(30)) + _n(d_flex - Yh * (d_flex @ Yh)) * math.sin(math.radians(30)))
    Zh = _n(np.cross(fv, Yh)); Xh = np.cross(Yh, Zh); R = np.stack([Xh, Yh, Zh], 1)          # (in chest coordinates)
    elev = math.degrees(math.acos(max(-1.0, min(1.0, float(R[1, 1])))))
    if elev < 10.0: plane = 0.0; axial = math.degrees(math.atan2(float(R[0, 2]), float(R[0, 0])))          # (gimbal: the whole turn about Y)
    else:
        sb = -math.sin(math.radians(elev)); plane = math.degrees(math.atan2(R[0, 1] / sb, R[2, 1] / sb)); axial = math.degrees(math.atan2(R[1, 0] / sb, -R[1, 2] / sb))
    axial_isb = axial; w_oh = _lerp(0.0, 1.0, (elev - OVERHEAD[0]) / (OVERHEAD[1] - OVERHEAD[0]))
    if w_oh > 0.0:          # (high up: the rotation read against the arm raised forward (the flexion path), eased in from OVERHEAD[0] to [1], where the plane stops meaning anything)
        axial = axial_isb + w_oh * ((((axial_isb + 90.0 - plane) + 180.0) % 360.0 - 180.0) - axial_isb)
    pn = _n(np.cross(h, k))          # (the palm's direction, toward the palm, for the right hand (the left is mirrored))
    wflex = math.degrees(math.atan2(-float(f @ pn), float(f @ h))); wdev = math.degrees(math.atan2(float(f @ k), float(f @ h)))
    return {"shoulder_elevation": round(elev, 1), "shoulder_plane": round(plane, 1), "shoulder_axial": round(axial, 1), "elbow_flexion": round(flex, 1), "elbow_hyperextension": round(hyper, 1),
            "pronation": round(pron, 1), "wrist_flexion": round(wflex, 1), "wrist_deviation": round(wdev, 1), "straight": bool(straight), "carried": bool(carried),
            "shoulder_axial_isb": round(axial_isb, 1), "overhead_weight": round(w_oh, 2)}
LIM = {"behind0": 60.0, "behind90": 45.0, "behind150": 30.0, "across": 45.0, "elev_max": 180.0, "ir0": 90.0, "ir90": 70.0, "er0": 65.0, "er90": 90.0, "flex_max": 150.0,
       "hyper": {"her": 5.0, "him": 0.0}, "pron": 80.0, "sup": 80.0, "wrist_injury": {"flex": 80.0, "ext": 70.0, "rad": 20.0, "uln": 30.0}, "wrist_natural": {"flex": 40.0, "ext": 65.0, "rad": 20.0, "uln": 25.0}}
NAT = 0.8
def _lerp(a, b, t): t = min(max(t, 0.0), 1.0); return a + (b - a) * t
def limits_at(m, who="her"):
    e = m["shoulder_elevation"]
    ir = _lerp(LIM["ir0"], LIM["ir90"], e / 90.0); er = _lerp(LIM["er0"], LIM["er90"], e / 90.0)
    behind = _lerp(LIM["behind0"], LIM["behind90"], e / 90.0) if e <= 90 else _lerp(LIM["behind90"], LIM["behind150"], (e - 90.0) / 60.0)
    return {"elevation": LIM["elev_max"], "behind": behind, "across": LIM["across"], "internal": ir, "external": er, "flexion": LIM["flex_max"], "hyper": LIM["hyper"][who], "pron": LIM["pron"], "sup": LIM["sup"]}
def tiers(m, who="her"):
    """{'injury': [reasons], 'natural': {measure: excess degrees}} for one frame's angles"""
    lim = limits_at(m, who); e, p, a = m["shoulder_elevation"], m["shoulder_plane"], m["shoulder_axial"]; inj, nat = [], {}
    def chk(name, val, mx, nat_mx=None):
        if val > mx: inj.append(f"{name} {val:.0f} past {mx:.0f}")
        nm = mx * NAT if nat_mx is None else nat_mx
        if val > nm: nat[name] = round(val - nm, 1)
    chk("elevation", e, LIM["elev_max"])
    se, ce = math.sin(math.radians(e)), math.cos(math.radians(e)); dx, dz = se * math.sin(math.radians(p)), se * math.cos(math.radians(p))          # (the humerus's direction: forward and outward components)
    behind = math.degrees(math.asin(max(0.0, min(1.0, -dx)))); across = math.degrees(math.asin(max(0.0, min(1.0, -dz))))
    chk("arm behind the body", behind, lim["behind"]); chk("arm across the body", across, lim["across"])
    chk("internal rotation", max(a, 0.0), lim["internal"]); chk("external rotation", max(-a, 0.0), lim["external"])
    chk("elbow flexion", max(m["elbow_flexion"], 0.0), lim["flexion"])
    hy = m["elbow_hyperextension"]
    if hy > lim["hyper"]: inj.append(f"elbow hyperextension {hy:.0f} past {lim['hyper']:.0f}")
    if hy > 0: nat["elbow hyperextension"] = round(hy, 1)
    chk("pronation", max(m["pronation"], 0.0), lim["pron"]); chk("supination", max(-m["pronation"], 0.0), lim["sup"])
    wf, wd = m["wrist_flexion"], m["wrist_deviation"]; WI, WN = LIM["wrist_injury"], LIM["wrist_natural"]
    for nm_, v_, i_, n_ in (("wrist flexion", max(wf, 0), WI["flex"], WN["flex"]), ("wrist extension", max(-wf, 0), WI["ext"], WN["ext"]), ("radial deviation", max(wd, 0), WI["rad"], WN["rad"]), ("ulnar deviation", max(-wd, 0), WI["uln"], WN["uln"])):
        if v_ > i_: inj.append(f"{nm_} {v_:.0f} past {i_:.0f}")
        if v_ > n_: nat[nm_] = round(v_ - n_, 1)
    if e > 120 and a > 50: inj.append(f"high elevation {e:.0f} with internal rotation {a:.0f}")
    if -a > 75 and 60 <= e <= 120 and behind > 10: inj.append(f"external rotation {-a:.0f} with the arm out ({e:.0f}) and back ({behind:.0f} behind)")
    if behind > 25 and e > 60 and a > 40: inj.append(f"arm behind ({behind:.0f}) raised ({e:.0f}) with internal rotation {a:.0f}")
    return {"injury": inj, "natural": nat}
BODY = {"neck": 1, "Right": (2, 3, 4), "Left": (5, 6, 7), "rhip": 8, "lhip": 11}
def hand_pts(kp, side):
    b = 45 if side == "Right" else 24; return kp[b + 5], kp[b + 9], kp[b + 17]
def read_kp(seq, side, who="her"):
    """per-frame readings for a sequence of kp66 arrays (frames in order): the forearm's rotation carried over straight-elbow frames"""
    out = []; last = None
    def one(kp, cp):
        kp = np.asarray(kp, float); T, _ = thorax(kp[2], kp[5], kp[1], kp[8], kp[11]); s, e, w = (kp[i] for i in BODY[side]); I, M, Li = hand_pts(kp, side)
        return arm_frame(side, T, s, e, w, I, M, Li, carry_pron=cp)
    for kp in seq:
        m = one(kp, last); out.append(m)
        if not m["straight"]: last = m["pronation"]
    nxt = None          # (straight frames before the first bent one: carried back from the next bent frame)
    for i in range(len(out) - 1, -1, -1):
        if out[i]["straight"] and nxt is not None and all(o["straight"] for o in out[:i + 1]): out[i] = one(seq[i], nxt)
        if not out[i]["straight"]: nxt = out[i]["pronation"]
    for m in out: m.update(tiers(m, who))
    return out
def unwrap(out):
    """kept for reading a sequence's continuity; NOT applied in read_kp (angles stay in -180..180: a forearm turned 183 reads -177, past
    either limit all the same, and unwrapping through the shoulder's gimbal near straight up or down piles up turns that aren't there)"""
    for k_ in ("pronation",):
        prev = None
        for m in out:
            v = m[k_]
            if prev is not None:
                while v - prev > 180.0: v -= 360.0
                while v - prev < -180.0: v += 360.0
            m[k_] = round(v, 1); prev = v
    return out
# ---------------------------------------------------------------- validation poses
def _pose(sh_side="Right", elev=0.0, plane=0.0, axial=0.0, flex=90.0, pron=0.0, hyper=False):
    """a synthetic skeleton (x right, y forward, z up): the arm placed by the ISB angles (plane, elevation, axial), the elbow flexed (or
    hyperextended), the forearm turned by pron, the hand straight on it. Returns a kp66 array."""
    kp = np.full((66, 3), np.nan); kp[1] = [0, 0, 1.45]; kp[2] = [0.18, 0, 1.40]; kp[5] = [-0.18, 0, 1.40]; kp[8] = [0.1, 0, 0.95]; kp[11] = [-0.1, 0, 0.95]
    T = np.stack([[0, 1, 0], [0, 0, 1], [1, 0, 0]], 1).astype(float)          # (chest X fwd = world y, Y up = world z, Z right = world x)
    def Ry(t): t = math.radians(t); return np.array([[math.cos(t), 0, math.sin(t)], [0, 1, 0], [-math.sin(t), 0, math.cos(t)]])
    def Rx(t): t = math.radians(t); return np.array([[1, 0, 0], [0, math.cos(t), -math.sin(t)], [0, math.sin(t), math.cos(t)]])
    Rh = Ry(plane) @ Rx(-elev) @ Ry(axial)          # (the humerus frame in chest coordinates, ISB Y-X-Y, elevation negative)
    Yh, Zh, Xh = Rh[:, 1], Rh[:, 2], Rh[:, 0]
    sh = np.array([0.18, 0, 1.40]); E_c = -Yh * 0.30          # (the elbow below the shoulder along -Y_h, chest coords)
    fl = -flex if hyper else flex; fdir_c = -Yh * math.cos(math.radians(fl)) + Xh * math.sin(math.radians(fl))          # (flexion toward X_h, the humerus's front)
    W_c = E_c + fdir_c * 0.25
    n0 = -_n(Yh * math.sin(math.radians(fl)) + Xh * math.cos(math.radians(fl)))          # (neutral knuckle line, anatomical: away from the inside of a forward bend, continuous through straight and into hyperextension)
    k_c = _rot(fdir_c, -pron) @ n0; h_c = fdir_c
    to_w = lambda v: T @ v
    S_w = sh; E_w = sh + to_w(E_c); W_w = sh + to_w(W_c); I_w = W_w + to_w(h_c) * 0.08 - to_w(k_c) * 0.02; L_w = W_w + to_w(h_c) * 0.08 + to_w(k_c) * 0.02; M_w = W_w + to_w(h_c) * 0.085
    kp[2], kp[3], kp[4] = S_w, E_w, W_w; kp[45], kp[45 + 5], kp[45 + 9], kp[45 + 17] = W_w, I_w, M_w, L_w; return kp
def _test():
    cases = [("arm at the side, elbow bent 90 forward, neutral", dict(elev=0, plane=0, axial=0, flex=90)),
             ("T-pose (out to the side 90), elbow straight, palm down", dict(elev=90, plane=0, axial=0, flex=0)),
             ("forward 90, elbow straight, palms facing", dict(elev=90, plane=90, axial=0, flex=0)),
             ("overhead (forward 175), straight", dict(elev=175, plane=90, axial=0, flex=0)),
             ("hand behind the back: arm back 40, internal rotation 75, elbow 100", dict(elev=40, plane=-90, axial=75, flex=100)),
             ("elbow 90 at the side, pronated 80", dict(elev=0, plane=0, axial=0, flex=90, pron=80)),
             ("elbow 90 at the side, supinated 80", dict(elev=0, plane=0, axial=0, flex=90, pron=-80)),
             ("elbow 90 at the side, pronated 95 (injury)", dict(elev=0, plane=0, axial=0, flex=90, pron=95)),
             ("out to the side 90, external rotation 90 (the elbow up, hand up)", dict(elev=90, plane=0, axial=-90, flex=90)),
             ("out 90 and back 30 with external rotation 85 (apprehension: injury)", dict(elev=90, plane=-30, axial=-85, flex=90)),
             ("overhead 150 with internal rotation 60 (impingement: injury)", dict(elev=150, plane=90, axial=60, flex=90)),
             ("elbow hyperextended 10 (injury for her)", dict(elev=30, plane=90, axial=0, flex=10, hyper=True)),
             ("forward 90, elbow bent 30, neutral", dict(elev=90, plane=90, axial=0, flex=30))]
    ok = True
    for lab, c in cases:
        kpR = _pose(**c); kp = kpR
        for side_ in ("Right", "Left"):
            if side_ == "Left":          # (the same pose mirrored to the left arm: x negated, left and right swapped)
                kp = np.full((66, 3), np.nan); mir = lambda v: np.asarray(v) * np.array([-1.0, 1.0, 1.0])
                for a_, b_ in ((1, 1), (2, 5), (3, 6), (4, 7), (5, 2), (8, 11), (11, 8)): kp[b_] = mir(kpR[a_])
                for j_ in range(21): kp[24 + j_] = mir(kpR[45 + j_])
            m = read_kp([kp], side_)[0]
            exp = {"elev": c["elev"], "plane": c["plane"] if c["elev"] >= 10 else 0.0, "flex": (-c["flex"] if c.get("hyper") else c["flex"]), "pron": c.get("pron", 0.0), "axial": c["axial"]}
            got = {"elev": m["shoulder_elevation"], "plane": m["shoulder_plane"], "flex": m["elbow_flexion"], "pron": m["pronation"], "axial": m["shoulder_axial"]}
            bad = [k for k in exp if abs(((got[k] - exp[k]) + 180) % 360 - 180) > 2.0]
            ok &= not bad; print(f"{'ok ' if not bad else 'BAD'} {side_[0]} {lab}: read elev {got['elev']} plane {got['plane']} axial {got['axial']} elbow {got['flex']} pron {got['pron']} | injury {m['injury']} | natural {m['natural']}" + (f" | expected {exp}" if bad else ""))
    # overhead (Codman): raised forward in neutral, sideways with 90 external rotation (both neutral at the top), sideways in neutral (impinges)
    for lab, c, ax_exp, inj_exp in (("raised forward to 175, neutral", dict(elev=175, plane=90, axial=0), 0.0, False),
                                    ("raised sideways to 175 with external rotation 90", dict(elev=175, plane=0, axial=-90), 0.0, False),
                                    ("raised sideways to 175 in neutral rotation (impinges: injury)", dict(elev=175, plane=0, axial=0), 90.0, True),
                                    ("over the top: up 170, plane 140 (forward-across), ISB axial 50", dict(elev=170, plane=140, axial=50), 0.0, False)):
        m = read_kp([_pose(flex=90, **c)], "Right")[0]; bad = abs(m["shoulder_axial"] - ax_exp) > 2.0 or bool(m["injury"]) != inj_exp; ok &= not bad
        print(f"{'ok ' if not bad else 'BAD'} R {lab}: read elev {m['shoulder_elevation']} plane {m['shoulder_plane']} axial {m['shoulder_axial']} (ISB {m['shoulder_axial_isb']}, weight {m['overhead_weight']}) | injury {m['injury']}")
    return ok
if __name__ == "__main__":
    if sys.argv[1] == "test": print("ALL OK" if _test() else "SOME BAD"); sys.exit(0)
    if sys.argv[1] == "npz":
        Z = np.load(sys.argv[2]); key, side = sys.argv[3], sys.argv[4]; who = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("who=")), "her"); fr = [int(x) for x in Z["frames"]]
        rg = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("frames=")), None); sel = [i for i, f in enumerate(fr) if rg is None or int(rg.split("-")[0]) <= f <= int(rg.split("-")[1])]
        out = read_kp([Z[key][i] for i in sel], side, who)
        for i, m in zip(sel, out): print(fr[i], json.dumps(m))
