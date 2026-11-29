"""M3 dance rig: the signal audit (pure Python and numpy; no bpy). For every pattern a couple dances, each pair of a
lead's signal and the follow's response to it, measured on a solved plan (blender/dance_steps.Plan: the plan's
curves and the simulated centres of mass), as the response's time minus the signal's, in beats. A lead's signal
must come first: every lead time above 0 (human interventions 10: "the signals the leads are giving seem late,
causing the follows to appear to have to catch up").

Pairs (where the pattern has them):
- take-in, send: his body moving away from her at the end of her anchor (his prep), and, in the sugar-push family,
  toward her into the compression (he receives and sends), against her CoM starting the same way: each onset is
  where the speed along the line between them first passes a threshold, traced back to where it last sat at a base
  level (his 0.05 from 0.02 m/s; hers 0.25 from 0.12 m/s into the take-in, above the slot's slow drift at the end
  of an anchor, and 0.15 from 0.03 m/s out of the compression);
- tuck -> wind-up (tuck turn, free spin): his frame turning counter-clockwise against her wind-up the same way;
- raise -> turn and hand up -> turn (tuck turn, underarm pass, free spin): his left hand starting up, and fully up,
  against her turn starting; and the share of her turn done when the hand starts down (hand_down_share);
- step-out -> pass (side passes, underarm pass): his stepping out of the slot against her starting across it;
- his turn -> her turn (passes, whip); closed entry -> her turn with him, closed release -> her exit (whip);
- send -> her spin (his left hand lifting to send her against her spin starting), catch -> settle (free spin);
- release -> walk (the rotation): his hand starting to open against her walk starting.
Also, per dancer, the peak yaw rate (deg/s) and yaw acceleration (deg/s²) of the planned facing.
"""
import math

import numpy as np

HZ = 120


def _beats(P, t, b0):
    return P.grid.beat_at(t) - b0 + 1          # count numbers (1 = the pattern's 1)


def _yaw(tr, ts):
    return tr.yaw.sample(ts)[:, 0]


def _rate(y, dt):
    return np.gradient(y, dt)


def _first(ts, mask):
    i = np.nonzero(mask)[0]
    return float(ts[i[0]]) if len(i) else None


def _onset(ts, x, thr, after, before=None, base=None):
    """When the motion that first takes x over thr after `after` (and before `before`) started: back from there to
    where x was last below base (default thr), even if it was already under way at `after` (a motion carried over
    from the previous count started when it started)."""
    m = (x >= thr) & (ts > after)
    if before is not None:
        m &= ts < before
    i = np.nonzero(m)[0]
    if not len(i):
        return None
    j = int(i[0])
    base = thr if base is None else base
    while j > 0 and x[j - 1] >= base:
        j -= 1
    return float(ts[j])


def _link(P, lead, follow, kind="hand", lside="Left", t=None):
    best = None
    for L in P.links:
        if L.lead == lead and L.follow == follow and L.kind == kind and (kind != "hand" or L.lside == lside):
            if t is None or float(L.w(t)[0]) > 1e-3 or best is None:
                best = L
    return best


def _sim(P, name, ts):
    tr = P.tracks[name]
    X = tr.X.many(ts)
    V = tr.Vs.many(ts)
    return X, V


def turn_window(P, fol, b0, n, ts, sign=None, thr=45.0):
    """Her main turn in the pattern: (start, 75%, end, total degrees, peak rate deg/s), the start and end where her
    yaw rate in the turn's direction passes thr (deg/s); only turns starting inside the pattern's counts."""
    y = _yaw(P.tracks[fol], ts)
    r = _rate(y, ts[1] - ts[0])
    inside = (ts >= P.T(b0 + 0.5)) & (ts <= P.T(b0 + n))
    if sign is None:
        yi = y[inside]
        sign = -1.0 if (yi[-1] - yi[0]) < 0 else 1.0
    m = (sign * r > thr) & inside
    if not m.any():
        return None
    # the main turn: the run above the threshold that turns furthest
    runs, cur = [], None
    for i, v in enumerate(m):
        if v and cur is None:
            cur = i
        if not v and cur is not None:
            runs.append((cur, i - 1))
            cur = None
    if cur is not None:
        runs.append((cur, len(m) - 1))
    a, b = max(runs, key=lambda ab: abs(y[ab[1]] - y[ab[0]]))
    total = y[b] - y[a]
    k75 = a + int(np.argmax(sign * (y[a:b + 1] - y[a]) >= 0.75 * abs(total)))
    return {"start": float(ts[a]), "t75": float(ts[k75]), "end": float(ts[b]), "deg": float(abs(total)),
            "peak": float(np.max(sign * r[a:b + 1])), "y": y, "r": r, "a": a, "b": b, "sign": sign}


def audit_instance(P, ins):
    name, b0, n = ins["name"], ins["b0"], ins["n"]
    ld, fol = ins["lead"], ins["follow"]
    t0, t1 = P.T(b0 - 2.0), P.T(b0 + n + 0.3)
    ts = np.arange(t0, t1, 1.0 / HZ)
    rows = []

    def add(pair, t_sig, t_resp, note=""):
        if t_sig is None or t_resp is None:
            return
        rows.append({"pattern": name, "b0": b0, "lead": ld, "follow": fol, "pair": pair,
                     "signal_count": round(_beats(P, t_sig, b0), 2), "response_count": round(_beats(P, t_resp, b0), 2),
                     "lead_beats": round(P.grid.beat_at(t_resp) - P.grid.beat_at(t_sig), 3), "note": note})
    # the frame: he takes her in (his body moving away from her after the anchor) before she starts toward him; in
    # the sugar-push family he sends her (moving toward her) before she turns back out of the compression
    XL, VL = _sim(P, ld, ts)
    XF, VF = _sim(P, fol, ts)
    dt = ts[1] - ts[0]
    i0 = int(np.searchsorted(ts, P.T(b0)))
    u0 = XF[i0] - XL[i0]
    u0 = u0 / max(np.linalg.norm(u0), 1e-6)
    add("take-in", _onset(ts, -(VL @ u0), 0.05, P.T(b0 - 0.6), P.T(b0 + 2.0), 0.02),
        _onset(ts, -(VF @ u0), 0.25, P.T(b0 + 0.3), P.T(b0 + 2.5), 0.12))
    comp = {"SP": 3, "TUCK": 3, "SPIN": 3, "XSP": 4, "SPH": 6}.get(name)     # (the held push's send: on its own 7, round 27)
    if comp is not None:
        add("send", _onset(ts, VL @ u0, 0.05, P.T(b0 + comp - 0.6), P.T(b0 + comp + 1.5), 0.02),
            _onset(ts, VF @ u0, 0.15, P.T(b0 + comp - 0.6), P.T(b0 + comp + 1.5), 0.03))
    # turns
    tw = None
    if name in ("TUCK", "UAP", "SPIN", "WHIP", "LSP", "XLSP"):
        tw = turn_window(P, fol, b0, n, ts)
    if name in ("TUCK", "UAP", "SPIN") and tw is not None:
        L = _link(P, ld, fol, "hand", "Left", P.T(b0 + 2))
        r = L.r.sample(ts)[:, 0] if L is not None else np.zeros(len(ts))
        up = 0.45 if name == "SPIN" else 0.85
        t_raise = _first(ts, (r >= 0.1) & (ts >= P.T(b0 + 0.5)))
        t_up = _first(ts, (r >= up) & (ts >= P.T(b0 + 0.5)))
        add("raise → turn", t_raise, tw["start"])
        add("hand up → turn", t_up, tw["start"])
        if t_up is not None and name != "SPIN":
            iu = int(np.searchsorted(ts, t_up))
            down = np.nonzero(r[iu:] < up)[0]
            if len(down):
                t_down = ts[iu + down[0]]
                y = tw["y"]
                done = tw["sign"] * (np.interp(t_down, ts, y) - y[tw["a"]]) / max(tw["deg"], 1e-6)
                rows.append({"pattern": name, "b0": b0, "lead": ld, "follow": fol, "pair": "hand down share",
                             "signal_count": round(_beats(P, t_down, b0), 2), "response_count": None,
                             "lead_beats": None, "share": round(float(done), 3),
                             "note": "her turn done when it starts down"})
        rows.append({"pattern": name, "b0": b0, "lead": ld, "follow": fol, "pair": "turn",
                     "signal_count": round(_beats(P, tw["start"], b0), 2),
                     "response_count": round(_beats(P, tw["end"], b0), 2), "lead_beats": None,
                     "peak_dps": round(tw["peak"], 1), "deg": round(tw["deg"], 1),
                     "turn_beats": round(P.grid.beat_at(tw["end"]) - P.grid.beat_at(tw["start"]), 3)})
    if name in ("TUCK", "SPIN"):
        yl = _yaw(P.tracks[ld], ts)
        yf = _yaw(P.tracks[fol], ts)
        i0 = int(np.searchsorted(ts, P.T(b0 - 0.25)))         # count 0.75, before his tuck (round 5: from 1)
        sl = _first(ts, (np.abs(yl - yl[i0]) > 3.0) & (ts > ts[i0]) & (ts < P.T(b0 + 2.8)))
        sf = _first(ts, ((yf - yf[i0]) > 3.0) & (ts > ts[i0]) & (ts < P.T(b0 + 2.9)))
        add("tuck → wind-up", sl, sf)
    if name in ("LSP", "UAP", "XLSP"):
        i0 = int(np.searchsorted(ts, P.T(b0)))
        u = XF[i0] - XL[i0]
        u = u / max(np.linalg.norm(u), 1e-6)
        v = np.array([-u[1], u[0]])
        latL = np.abs(VL @ v)
        latF = np.abs(VF @ v)
        sl = _onset(ts, latL, 0.15, P.T(b0 + 0.5), P.T(b0 + 3.0))
        sf = _onset(ts, latF, 0.15, P.T(b0 + 0.5), P.T(b0 + 3.0))
        add("step-out → pass", sl, sf)
        # (not in the underarm pass since round 8: there he turns after her, his turn lagging her angle round him
        # until she is past; the pair encoded the wrong move, him turning ahead of her; human interventions 13)
        if tw is not None and name != "UAP":
            yl = _yaw(P.tracks[ld], ts)
            rl = np.abs(_rate(yl, dt))
            add("his turn → her turn", _first(ts, (rl > 60) & (ts > P.T(b0 + 0.8))), tw["start"])
    if name == "WHIP":
        yl = _yaw(P.tracks[ld], ts)
        rl = np.abs(_rate(yl, dt))
        yf = _yaw(P.tracks[fol], ts)
        rf = np.abs(_rate(yf, dt))
        add("his turn → her turn", _first(ts, (rl > 60) & (ts > P.T(b0 + 0.8))),
            _first(ts, (rf > 60) & (ts > P.T(b0 + 0.8))))
        Cl = _link(P, ld, fol, "closed", t=P.T(b0 + 3))
        if Cl is not None:
            w = Cl.w.sample(ts)[:, 0]
            t_in = _first(ts, (w >= 0.5) & (ts > P.T(b0 + 1)))
            add("closed entry → her turn with him", t_in, tw["start"] if tw else None)
            ip = int(np.argmax(w))
            t_rel = _first(ts, (w < 0.5) & (ts > ts[ip]))
            d = np.linalg.norm(XF - XL, axis=1)
            t_out = _first(ts, (d > 0.65) & (ts > P.T(b0 + 4.2)))
            add("closed release → her exit", t_rel, t_out)
    if name == "SPIN":
        L = _link(P, ld, fol, "hand", "Left", P.T(b0 + 3.5))
        if L is not None:
            w = L.w.sample(ts)[:, 0]
            sp = np.linalg.norm(VF, axis=1)
            add("send → her spin", _first(ts, (L.r.sample(ts)[:, 0] >= 0.1) & (ts > P.T(b0 + 3))),
                tw["start"] if tw else None)
            t_catch = _first(ts, (w >= 0.5) & (ts > P.T(b0 + 5.5)))
            t_settle = _first(ts, (sp < 0.15) & (ts > P.T(b0 + 6.0)))
            add("catch → settle", t_catch, t_settle)
    return rows, tw


def audit(P, t0=None, t1=None, follows=None):
    """Every pattern instance starting in [t0, t1) (all couples, or the follows listed)."""
    rows = []
    for c in P.couples:
        for ins in c.instances:
            if t0 is not None and not (t0 - 0.05 <= ins["t0"] < t1):
                continue
            if follows and ins["follow"] not in follows:
                continue
            rows += audit_instance(P, ins)[0]
    # the rotation: the hands let go before she walks
    for name, tr in P.tracks.items():
        if tr.role != "follow":
            continue
        for ta, tb in tr.walks:
            if t0 is not None and not (t0 <= ta < t1):
                continue
            ts = np.arange(ta - 1.2, ta + 1.5, 1.0 / HZ)
            w = np.zeros(len(ts))
            for L in P.links:
                if L.follow == name:
                    w = np.maximum(w, L.w.sample(ts)[:, 0])
            # the hand starting to open, against her walk starting (her CoM past 0.3 m/s, from where it last was
            # under 0.15: her anchor settling is not her walk)
            t_rel = _first(ts, (w < 0.9) & (ts > ta - 1.0))
            sp = np.linalg.norm(tr.Vs.many(ts), axis=1)
            # (searched from her slowest point about the walk's start: her anchor still settling past 0.3 m/s at 0.4 s
            # before it read as her walk starting 1.42 beats before the hands opened; round 25. Every round 24 reading
            # is the same either way)
            m_ = (ts >= ta - 0.6) & (ts <= ta + 0.4)
            t_walk = _onset(ts, sp, 0.3, float(ts[m_][np.argmin(sp[m_])]), ta + 1.4, 0.15)
            if t_rel is not None and t_walk is not None:
                rows.append({"pattern": "rotation", "b0": None, "lead": None, "follow": name,
                             "pair": "release → walk", "signal_count": None, "response_count": None,
                             "lead_beats": round(P.grid.beat_at(t_walk) - P.grid.beat_at(t_rel), 3), "note": ""})
    return rows


def summarize(rows):
    """{pattern: {pair: {n, median, min}}} for the lead times; turns: peak rate and duration; hand-down shares."""
    out = {}
    for r in rows:
        d = out.setdefault(r["pattern"], {}).setdefault(r["pair"], [])
        if r.get("lead_beats") is not None:
            d.append(r["lead_beats"])
        elif r["pair"] == "hand down share":
            d.append(r["share"])
        elif r["pair"] == "turn":
            d.append((r["peak_dps"], r["turn_beats"], r["deg"]))
    res = {}
    for pat, pairs in out.items():
        res[pat] = {}
        for pair, v in pairs.items():
            if not v:
                continue
            if pair == "turn":
                pk = [x[0] for x in v]
                du = [x[1] for x in v]
                res[pat][pair] = {"n": len(v), "peak_dps_median": round(float(np.median(pk)), 1),
                                  "peak_dps_max": round(float(np.max(pk)), 1),
                                  "turn_beats_median": round(float(np.median(du)), 2)}
            else:
                a = np.array(v, float)
                res[pat][pair] = {"n": len(a), "median": round(float(np.median(a)), 3), "min": round(float(a.min()), 3)}
    return res


def yaw_peaks(P, names, t0, t1):
    """Per dancer: the peak yaw rate (deg/s) and yaw acceleration (deg/s²) of the planned facing (120 Hz)."""
    ts = np.arange(t0, t1, 1.0 / HZ)
    out = {}
    for nm in names:
        y = _yaw(P.tracks[nm], ts)
        r = _rate(y, 1.0 / HZ)
        a = _rate(r, 1.0 / HZ)
        i = int(np.argmax(np.abs(r)))
        j = int(np.argmax(np.abs(a)))
        out[nm] = {"peak_dps": round(float(abs(r[i])), 1), "at_s": round(float(ts[i]), 2),
                   "peak_dps2": round(float(abs(a[j])), 0)}
    return out


# ---------------------------------------------------------------- readable cues, on the solved joints (round 4)
#
# Human interventions 11: "they should be able to tell what they need to do before they do it". A cue counts from when
# it is big enough to read (seen or felt), not from its onset; measured on the solved keypoints (OpenPose order,
# blender/dance_body.py keypoints), for every couple. Magnitudes (READ): the joined hand 15 cm sideways (the tuck); his
# frame (shoulder line) turned 10°; his hand 20 cm above its level at waist height, or at her shoulder height,
# whichever comes first (the raise); his pelvis 10 cm out of the slot; his right hand on her back (within 20 cm of her
# spine, neck to mid-hip), and before that his right arm open toward her (the wrist 32 cm out from his own spine and
# 10 cm above his hips, not holding her hand: a hanging arm is about 20 cm out); the connection's force up 1 m/s²
# (felt); for the rotation, the instructor's "Rotate!" heard (its start plus 0.3 s) or her raised arm at her shoulder
# height, whichever first.
# The pelvis for the slot measures is averaged over half a beat (the hips sway 5 to 10 cm toward the standing foot).
# Her responses: her wind-up 15° on the shoulders against the turn; her turn 15° past her wind-up on the hip line; her
# walk 25 cm from where she stood.
# Rules: when she executes on a cue (a turn, a spin, going under the arm, closed position, walking to the next lead)
# the cue is readable by the count before the response's count; when the connection carries her the cue only has to
# come first (a quarter to half a beat is normal).

READ = {"hand_side": 0.15, "frame_deg": 10.0, "raise_up": 0.20, "slot_out": 0.10, "back": 0.20, "arm_open": 0.32,
        "felt": 0.05,
        "wind_deg": 15.0, "turn_deg": 15.0, "walk": 0.25, "call_heard_s": 0.3}
FELT_MS2 = 1.0
# the count of her response, per pattern (executed on a cue), for the rule "readable by the count before"
NOMINAL = {"TUCK": 4, "SPIN": 4, "UAP": 3, "WHIP": 2}       # the whip: she turns with him from 2&

K_NOSE, K_NECK, K_RSH, K_RWR, K_LSH, K_LWR, K_RHIP, K_LHIP = 0, 1, 2, 4, 5, 7, 8, 11


def _pel(k):
    return (k[:, K_RHIP, :2] + k[:, K_LHIP, :2]) / 2


def _pel_smooth(k, w=11):
    """The pelvis over about half a beat (11 frames at 30 fps), so the hips' sway toward the standing foot (5 to 10
    cm a step) doesn't read as travel out of the slot."""
    p = _pel(k)
    ker = np.ones(w) / w
    return np.stack([np.convolve(np.pad(p[:, j], w // 2, mode="edge"), ker, "valid") for j in range(2)], 1)


def _line_yaw(k, a, b):
    v = k[:, b, :2] - k[:, a, :2]
    return np.degrees(np.unwrap(np.arctan2(v[:, 1], v[:, 0])))


def _seg_dist(p, a, b):
    ab = b - a
    t = np.clip(np.sum((p - a) * ab, 1) / np.maximum(np.sum(ab * ab, 1), 1e-9), 0, 1)
    return np.linalg.norm(p - (a + ab * t[:, None]), axis=1)


def readable(P, kp, frames, fps=30, t0=None, t1=None):
    """Rows: every cue and response of every pattern starting in [t0, t1) whose couple is in kp (name -> frames x 66 x
    3), with the count each becomes readable, the response's count, the margin (beats) and whether the rule holds."""
    tf = np.asarray(frames, float) / fps
    bt = np.array([P.grid.beat_at(x) for x in tf])
    rows = []
    for c in P.couples:
        for ins in c.instances:
            if t0 is not None and not (t0 - 0.05 <= ins["t0"] < t1):
                continue
            ld, fo = ins["lead"], ins["follow"]
            if ld not in kp or fo not in kp:
                continue
            b0, n, name = ins["b0"], ins["n"], ins["name"]
            cnt = bt - b0 + 1
            if cnt[0] > 0.3 or cnt[-1] < min(n, 5.5):
                continue
            # what she feels: the connection's force on her (the simulation), at the frames
            fz = None
            sim = getattr(P, "sim", None)
            if sim is not None and fo in sim["names"]:
                i = sim["names"].index(fo)
                si = np.clip(((tf - P.sim_t0) / P.sim_h).astype(int), 0, P.sim_n - 1)
                fz = sim["F"][i, si].astype(float)
            rows += _readable_instance(name, b0, n, ld, fo, kp[ld], kp[fo], cnt, fz, ins.get("u"), tf)
    rows += _readable_rotation(P, kp, bt, tf, t0, t1)
    return rows


def _readable_instance(name, b0, n, ld, fo, L, F, cnt, fz=None, u_slot=None, tsec=None):
    rows = []
    at = lambda cc: int(np.argmin(np.abs(cnt - cc)))

    def first(mask, lo, hi):
        m = mask & (cnt >= lo) & (cnt <= hi)
        i = np.nonzero(m)[0]
        return float(cnt[i[0]]) if len(i) else None

    def row(item, kind, cue, cue_c, resp, resp_c, nominal=None, extra=None, decisive=True):
        """kind executed: the rule is "readable by the count before her response's count" (for the decisive cue of
        that action; other cues are reported only); carried: the cue comes first. A cue never readable fails."""
        r = {"pattern": name, "b0": b0, "lead": ld, "follow": fo, "item": item, "kind": kind, "cue": cue,
             "cue_count": None if cue_c is None else round(cue_c, 2), "response": resp,
             "response_count": None if resp_c is None else round(resp_c, 2), "nominal": nominal,
             "decisive": decisive, "margin": None, "ok": None}
        if cue_c is not None and resp_c is not None:
            r["margin"] = round(resp_c - cue_c, 2)
        if decisive and resp_c is not None:
            if cue_c is None:
                r["ok"] = False
            elif kind == "executed":
                r["ok"] = bool(cue_c <= nominal - 1 + 0.05)
            else:
                r["ok"] = bool(resp_c > cue_c)
        if extra:
            r.update(extra)
        rows.append(r)
    pL, pF = _pel(L), _pel(F)
    i1 = at(1.0)
    # the slot's direction (from him to her) for this pattern, from the plan; else the line between them on 1
    u = np.array(u_slot, float) if u_slot is not None else pF[i1] - pL[i1]
    u = u / max(np.linalg.norm(u), 1e-6)
    lat = np.array([-u[1], u[0]])
    ysL, ysF, yhF = _line_yaw(L, K_RSH, K_LSH), _line_yaw(F, K_RSH, K_LSH), _line_yaw(F, K_RHIP, K_LHIP)
    # the connection, felt: the pull toward him rising by FELT_MS2 (m/s² per unit of her mass) at the end of her
    # anchor (the take-in), the push away from him rising by as much in the compression (the send), against her body
    # moving 5 cm that way
    i0 = at(0.25)
    sF = (pF - pF[i0]) @ u
    if fz is not None:
        pull = -(fz @ u)
        # (reported, not ruled: at the end of her anchor she is already in the stretch, so what carries her in is the
        # tension she holds and her anchor ending, with his prep adding to it; the onset audit times his prep)
        row("take-in", "carried", "the pull toward him up 1 m/s² (felt)", first(pull - pull[i0] >= FELT_MS2, 0.25,
            2.5), "her body 5 cm toward him", first(-sF >= READ["felt"], 0.25, 2.5), decisive=False)
        comp = {"SP": 3, "TUCK": 3, "SPIN": 3, "XSP": 4, "SPH": 6}.get(name)
        if comp is not None:
            w = (cnt >= comp - 1.2) & (cnt <= comp + 1.2)
            iF = np.nonzero(w)[0][np.argmin(sF[w])]
            row("send", "carried", "the push away from him up to 1 m/s² (felt)", first(-pull >= FELT_MS2, comp - 1.2,
                comp + 2),
                "her body 5 cm back out", first(sF - sF[iF] >= READ["felt"], cnt[iF], comp + 2.5))
    if name in ("TUCK", "SPIN", "UAP", "WHIP"):
        # baselines before his prep: count 1.25 for the passes and the whip, 1.5 for the tuck and the spin's tuck
        lo = 1.25 if name in ("UAP", "WHIP") else 0.75      # round 5: the tuck starts on 1
        ib = at(lo)
        # her turn: the hip line 15° past its wind-up extreme, in the turn's direction
        sgn = np.sign(yhF[at(min(n, 6.0))] - yhF[at(3.5 if name in ("TUCK", "SPIN") else 2.0)]) or -1.0
        wlo, whi = (1.5, 4.6) if name in ("TUCK", "SPIN") else (1.25, 3.6)
        ww = (cnt >= wlo) & (cnt <= whi)
        iext = np.nonzero(ww)[0][np.argmax(-sgn * yhF[ww])]
        turned = sgn * (yhF - yhF[iext])
        t_turn = first(turned >= READ["turn_deg"], cnt[iext], n)
        tot = abs(float(yhF[at(min(n, 6.0))] - yhF[iext]))
        nom = NOMINAL[name]
        frame_c = first(np.abs(ysL - ysL[ib]) >= READ["frame_deg"], lo, nom + 0.5)
        extra = {}
        if name in ("TUCK", "SPIN"):
            hand = (L[:, K_LWR] + F[:, K_RWR]) / 2
            mid = (pL + pF) / 2
            hl = (hand[:, :2] - mid) @ lat
            side_c = first(np.abs(hl - hl[ib]) >= READ["hand_side"], lo, nom)
            wind = -sgn * (ysF - ysF[ib])
            wind_h = -sgn * (yhF - yhF[ib])
            wind_c = first(wind >= READ["wind_deg"], lo, nom + 0.3)
            i3 = at(3.0)
            pre = (cnt >= lo) & (cnt <= 3.0)
            extra = {"hand_side_at_3_m": round(float(abs(hl[i3] - hl[ib])), 3),
                     "hand_side_max_by_3_m": round(float(np.max(np.abs(hl[pre] - hl[ib]))), 3),
                     "his_frame_at_3_deg": round(float(abs(ysL[i3] - ysL[ib])), 1),
                     "her_wind_at_3_deg": [round(float(wind[i3]), 1), round(float(wind_h[i3]), 1)],
                     "hand_z_minus_her_shoulder_at_3_m": round(float(L[i3, K_LWR, 2] -
                                                                     (F[i3, K_RSH, 2] + F[i3, K_LSH, 2]) / 2), 3)}
            row("tuck: the hand drawn across", "executed", "joined hand 15 cm sideways", side_c,
                "her turn", t_turn, nom)
            row("tuck: his frame", "executed", "his shoulders turned 10°", frame_c, "her turn", t_turn, nom,
                decisive=False)
            row("tuck → wind-up", "carried", "joined hand 15 cm sideways", side_c,
                "her shoulders wound 15° against the turn", wind_c)
        else:
            row("his frame", "executed", "his shoulders turned 10°", frame_c, "her turn", t_turn, nom,
                decisive=False)
        if name in ("TUCK", "SPIN", "UAP"):
            lz = L[:, K_LWR, 2]
            shz = (F[:, K_RSH, 2] + F[:, K_LSH, 2]) / 2
            headz = F[:, K_NOSE, 2] + 0.12
            raise_c = first((lz >= lz[ib] + READ["raise_up"]) | (lz >= shz), lo, nom + 0.5)
            over_c = first(lz >= headz, lo, nom + 1.0)
            # the hand starting down: 15 cm under its top after the raise (a dip of up to 10 or 12 cm where her arm
            # can't reach higher as she dips under it in her pivot is not the hand coming down); how much of her turn
            # was done
            hi_i = np.nonzero((cnt >= lo) & (cnt <= n))[0]
            ip = hi_i[np.argmax(lz[hi_i])]
            dn = np.nonzero((lz < lz[ip] - 0.15) & (cnt > cnt[ip]))[0]
            share = None
            if len(dn) and tot > 1:
                share = round(float(np.clip(turned[dn[0]] / tot, -1, 2)), 3)
            # her shoulders' peak turning rate in the turn (deg/s; smoothed over ~2 frames as checks.json yaw)
            ker = np.exp(-0.5 * (np.arange(-3, 4) / 1.0) ** 2)
            ker /= ker.sum()
            dt_ = np.gradient(tsec) if tsec is not None else np.full(len(cnt), 1 / 30.0)
            sr = np.gradient(np.convolve(np.pad(ysF, 3, mode="edge"), ker, "valid")) / dt_
            tw_ = (cnt >= 3.0) & (cnt <= n)
            peak = round(float(np.max(np.abs(sr[tw_]))), 1) if tw_.any() else None
            # the joined hand's share of its raised height on the count before her response (round 5: already up
            # on 3 in the tuck turn), and the raise itself: its start (10%), its duration (10-90% / 0.8) and its peak
            # vertical speed, his left wrist
            jz = (L[:, K_LWR, 2] + F[:, K_RWR, 2]) / 2
            j0 = at(0.5)
            topw = (cnt >= nom - 1.5) & (cnt <= nom)          # its height by the time she responds
            jtop = float(np.max(jz[topw])) if topw.any() else float(jz[j0])
            share_up = (float(jz[at(nom - 1)]) - float(jz[j0])) / max(jtop - float(jz[j0]), 1e-6)
            lz0, lz1 = float(lz[j0]), float(lz[ip])
            r10 = first(lz >= lz0 + 0.1 * (lz1 - lz0), 0.5, cnt[ip])
            r90 = first(lz >= lz0 + 0.9 * (lz1 - lz0), 0.5, cnt[ip])
            vz = np.gradient(np.convolve(np.pad(lz, 3, mode="edge"), ker, "valid")) / dt_
            upw = (cnt >= 0.5) & (cnt <= cnt[ip])
            row("raise", "executed", "his hand 20 cm up or at her shoulder", raise_c, "her turn", t_turn, nom,
                dict(extra, over_her_head=over_c, hand_down_count=None if not len(dn) else round(float(cnt[dn[0]]), 2),
                     hand_down_share=share, turn_deg=round(tot, 1), turn_peak_dps=peak,
                     up_share_on_count_before=round(share_up, 3),
                     raise_start=None if r10 is None else round(r10, 2),
                     raise_beats=None if (r10 is None or r90 is None) else round((r90 - r10) / 0.8, 2),
                     raise_peak_mps=round(float(np.max(vz[upw])), 2) if upw.any() else None))
        if name == "UAP":
            qL = _pel_smooth(L)
            out_c = first(np.abs((qL - qL[at(1.0)]) @ lat) >= READ["slot_out"], 0.5, nom)
            row("his step out of the slot", "executed", "his pelvis 10 cm out of the slot", out_c, "her turn",
                t_turn, nom, decisive=False)
        if name == "WHIP":
            mid_hipF = np.concatenate([pF, ((F[:, K_RHIP, 2] + F[:, K_LHIP, 2]) / 2)[:, None]], 1)
            dback = _seg_dist(L[:, K_RWR], F[:, K_NECK], mid_hipF)
            back_c = first(dback <= READ["back"], 1.0, nom + 1)
            # his right arm opening toward her (seen): the wrist out from his own torso and up off his side
            mid_hipL = np.concatenate([pL, ((L[:, K_RHIP, 2] + L[:, K_LHIP, 2]) / 2)[:, None]], 1)
            dself = _seg_dist(L[:, K_RWR], L[:, K_NECK], mid_hipL)
            free = np.linalg.norm(L[:, K_RWR] - F[:, K_LWR], axis=1) >= 0.15      # not still holding her left hand
            open_c = first((dself >= READ["arm_open"]) & (L[:, K_RWR, 2] >= mid_hipL[:, 2] + 0.10) & free, 0.75,
                           nom + 1)
            row("closed position: his right arm opens", "executed", "his right arm open toward her", open_c,
                "her turn with him", t_turn, nom)
            row("closed position: his right hand", "executed", "his right hand on her back", back_c,
                "her turn with him", t_turn, nom, decisive=False)
    if name in ("LSP", "XLSP", "UAP"):
        qL, qF = _pel_smooth(L), _pel_smooth(F)
        out_c = first(np.abs((qL - qL[at(1.0)]) @ lat) >= READ["slot_out"], 0.5, 3.5)
        her_c = first(np.abs((qF - qF[at(1.0)]) @ lat) >= READ["slot_out"], 0.5, 4.0)
        if name != "UAP":
            row("his step out of the slot", "carried", "his pelvis 10 cm out of the slot", out_c,
                "her 10 cm across the slot", her_c)
    return rows


def _readable_rotation(P, kp, bt, tf, t0, t1):
    """The rotation: the instructor's call (heard, or her raised arm seen) against each follow's walk."""
    import re
    rows = []
    calls = [float(m.group(1)) for l in P.log for m in [re.search(r"rotation \d+: call ([0-9.]+) s", l)] if m]
    ins = kp.get("instructor")
    for call in calls:
        if not (tf[0] - 2.0 < call < tf[-1] - 1.0):
            continue
        cue_t = call + READ["call_heard_s"]
        if ins is not None:
            shz = (ins[:, K_RSH, 2] + ins[:, K_LSH, 2]) / 2
            up = np.nonzero((np.maximum(ins[:, K_RWR, 2], ins[:, K_LWR, 2]) >= shz) & (tf > call - 2.0))[0]
            if len(up):
                cue_t = min(cue_t, float(tf[up[0]]))
        cue_b = P.grid.beat_at(cue_t)
        i0 = int(np.argmin(np.abs(tf - max(call - 1.5, tf[0]))))
        for nm, k in kp.items():
            if not nm.startswith("follow"):
                continue
            p = _pel(k)
            moved = np.linalg.norm(p - p[i0], axis=1)
            j = np.nonzero((moved >= READ["walk"]) & (tf > call - 1.5))[0]
            if not len(j):
                continue
            # where her walk started: back from 25 cm to her last 5 cm
            jj = int(j[0])
            while jj > i0 and moved[jj - 1] >= READ["felt"]:
                jj -= 1
            wb = float(bt[jj])
            nominal = math.ceil(wb + 0.4)
            rows.append({"pattern": "rotation", "b0": None, "lead": None, "follow": nm, "item": "the call → her walk",
                         "kind": "executed", "cue": "the instructor's call (heard) or raised arm",
                         "cue_count": round(cue_b, 2), "response": "her walk starting",
                         "response_count": round(wb, 2), "nominal": nominal, "margin": round(wb - cue_b, 2),
                         "ok": bool(cue_b <= nominal - 1 + 0.05), "decisive": True, "absolute_beats": True})
    return rows


def summarize_readable(rows):
    """{pattern: {item: {n, margin median, min, rule failures, cue count median}}}"""
    out = {}
    for r in rows:
        d = out.setdefault(r["pattern"], {}).setdefault(r["item"], {"m": [], "c": [], "bad": 0, "never": 0, "n": 0,
                                                                   "kind": r["kind"], "decisive": r["decisive"]})
        d["n"] += 1
        if r["margin"] is not None:
            d["m"].append(r["margin"])
        if r["cue_count"] is not None:
            d["c"].append(r["cue_count"])
        else:
            d["never"] += 1
        d["bad"] += 1 if r["ok"] is False else 0
    res = {}
    for p, items in out.items():
        res[p] = {}
        for it, d in items.items():
            e = {"kind": d["kind"], "decisive": d["decisive"], "n": d["n"], "never_readable": d["never"],
                 "fail": d["bad"]}
            if d["m"]:
                e.update(margin_median=round(float(np.median(d["m"])), 2), margin_min=round(float(np.min(d["m"])), 2))
            if d["c"]:
                e.update(cue_count_median=round(float(np.median(d["c"])), 2),
                         cue_count_max=round(float(np.max(d["c"])), 2))
            res[p][it] = e
    return res


# ---------------------------------------------------------------- hands moving up and down (round 5)
#
# Human interventions 12: "all of the vertical hand movements are way too fast". Every wrist movement of more than
# VMOVE_M up or down, every dancer: its duration (the 10 to 90% time / 0.8, in beats) and its peak vertical speed, on
# the solved keypoints (smoothed over about two frames). A move fails over VMAX_MPS; an unhurried arm at this tempo
# (0.66 s a beat) lifting 0.6 m over 1.4 beats peaks at about 1.2 m/s.

VMOVE_M, VMAX_MPS = 0.25, 1.3


def vertical_moves(kp, frames, fps, grid):
    """Rows (dancer, wrist, up/down, start beat, metres, beats, peak m/s) for every wrist move over VMOVE_M."""
    ker = np.exp(-0.5 * (np.arange(-3, 4) / 1.0) ** 2)
    ker /= ker.sum()
    t = np.asarray(frames, float) / fps
    bt = np.array([grid.beat_at(x) for x in t])
    rows = []
    for nm, k in kp.items():
        for wi, wn in ((K_RWR, "R"), (K_LWR, "L")):
            zz = np.convolve(np.pad(k[:, wi, 2], 3, mode="edge"), ker, "valid")
            v = np.gradient(zz, 1.0 / fps)
            mov = np.abs(v) > 0.05
            i = 0
            while i < len(v):
                if not mov[i]:
                    i += 1
                    continue
                j, sg = i, np.sign(v[i])
                while j < len(v) and mov[j] and np.sign(v[j]) == sg:
                    j += 1
                dz = zz[j - 1] - zz[i]
                if abs(dz) > VMOVE_M:
                    seg = zz[i:j]
                    ia = i + int(np.nonzero((seg - (zz[i] + 0.1 * dz)) * sg >= 0)[0][0])
                    ib = i + int(np.nonzero((seg - (zz[i] + 0.9 * dz)) * sg >= 0)[0][0])
                    rows.append({"dancer": nm, "wrist": wn, "dir": "up" if sg > 0 else "down",
                                 "beat": round(float(bt[i]), 2), "m": round(float(abs(dz)), 3),
                                 "beats": round(float(bt[ib] - bt[ia]) / 0.8, 2),
                                 "peak_mps": round(float(np.max(np.abs(v[i:j]))), 2)})
                i = j
    return rows


def summarize_vertical(rows):
    """Per group (leads/follows/instructor, wrist, up/down): n, median metres, median and shortest beats, median and
    highest peak speed, moves over VMAX_MPS."""
    g = {}
    for r in rows:
        who = "instructor" if r["dancer"] == "instructor" else r["dancer"].rstrip("0123456789") + "s"
        g.setdefault(f"{who} {r['wrist']} {r['dir']}", []).append(r)
    out = {}
    for key, rs in sorted(g.items()):
        d = np.array([r["beats"] for r in rs])
        p = np.array([r["peak_mps"] for r in rs])
        m = np.array([r["m"] for r in rs])
        out[key] = {"n": len(rs), "m_median": round(float(np.median(m)), 2),
                    "beats_median": round(float(np.median(d)), 2),
                    "beats_min": round(float(d.min()), 2), "peak_median_mps": round(float(np.median(p)), 2),
                    "peak_max_mps": round(float(p.max()), 2), "over": int((p > VMAX_MPS).sum())}
    return out


# ---------------------------------------------------------------- the underarm pass's arch (round 5)

UNDER_CLEAR_M = 0.08


def underarm(P, kp, frames, fps, t0=None, t1=None):
    """Per underarm pass: does her head go under his raised left arm? Her head (nose + 12 cm) crossing the vertical
    plane through his left shoulder and the joined hand (his left wrist with her right), between the two, while the
    hand is raised (10 cm above her neck): the share along his arm (0 shoulder, 1 hand), the count, and the clearance
    (his arm's height there, along shoulder, elbow and wrist, minus the top of her head). Also how far off his line
    she passes (pelvis to pelvis, sideways, when level). A pass with no crossing, under UNDER_CLEAR_M clear at the
    crossing, or with the arm on her head while she is under it, fails."""
    tf = np.asarray(frames, float) / fps
    bt = np.array([P.grid.beat_at(x) for x in tf])
    out = []
    for c in P.couples:
        for ins in c.instances:
            if ins["name"] != "UAP" or (t0 is not None and not (t0 - 0.05 <= ins["t0"] < t1)):
                continue
            ld, fo = ins["lead"], ins["follow"]
            if ld not in kp or fo not in kp:
                continue
            cnt = bt - ins["b0"] + 1
            if cnt[0] > 0.3 or cnt[-1] < 5.5:
                continue
            L, F = kp[ld], kp[fo]
            u = np.array(ins.get("u") or (1.0, 0.0), float)
            u /= np.linalg.norm(u)
            lat = np.array([-u[1], u[0]])
            rel = _pel(F) - _pel(L)
            w = (cnt > 1.5) & (cnt < 5.0)
            idx = np.nonzero(w)[0]
            k = idx[np.argmin(np.abs((rel @ u)[idx]))]
            row = {"b0": ins["b0"], "lead": ld, "follow": fo, "pass_m": round(float(abs((rel @ lat)[k])), 3),
                   "level_count": round(float(cnt[k]), 2), "crossing": None}
            sh = L[:, K_LSH]
            hand = (L[:, K_LWR] + F[:, K_RWR]) / 2
            head = F[:, K_NOSE].copy()
            head[:, 2] += 0.12
            a = hand[:, :2] - sh[:, :2]
            alen = np.maximum(np.linalg.norm(a, axis=1), 1e-6)
            ua = a / alen[:, None]
            na = np.stack([-ua[:, 1], ua[:, 0]], 1)
            hp = head[:, :2] - sh[:, :2]
            side = np.einsum("ij,ij->i", hp, na)
            s = np.einsum("ij,ij->i", hp, ua) / alen
            raised = hand[:, 2] > F[:, K_NECK, 2] + 0.10
            best = None
            for j in idx[:-1]:
                if raised[j] and np.sign(side[j]) != np.sign(side[j + 1]) and 0.0 <= s[j] <= 1.0:
                    # his arm's height above her head: the arm (shoulder, elbow, wrist) sampled, the point nearest her
                    # head across the floor
                    pts = np.concatenate([np.linspace(L[j, K_LSH], L[j, 6], 12), np.linspace(L[j, 6], L[j, K_LWR], 12)])
                    q = pts[np.argmin(np.linalg.norm(pts[:, :2] - head[j, :2], axis=1))]
                    clr = float(q[2] - head[j, 2])
                    if best is None or clr > best["clearance_m"]:
                        best = {"share": round(float(s[j]), 2), "count": round(float(cnt[j]), 2),
                                "clearance_m": round(clr, 3)}
            row["crossing"] = best
            # and all the while her head is under his arm (within 12 cm of its line across the floor, between his
            # shoulder and the hand, the hand raised): the least clearance, with the arm's own thickness (4 cm)
            under = []
            for j in idx:
                if raised[j] and 0.0 <= s[j] <= 1.0 and abs(side[j]) <= 0.12:
                    pts = np.concatenate([np.linspace(L[j, K_LSH], L[j, 6], 12), np.linspace(L[j, 6], L[j, K_LWR], 12)])
                    q = pts[np.argmin(np.linalg.norm(pts[:, :2] - head[j, :2], axis=1))]
                    under.append((float(q[2] - head[j, 2]) - 0.04, float(cnt[j])))
            if under:
                mn = min(under)
                row["under"] = {"from": round(min(u_[1] for u_ in under), 2),
                                "to": round(max(u_[1] for u_ in under), 2),
                                "least_clearance_m": round(mn[0], 3), "at": round(mn[1], 2)}
            row["crossing_ok"] = bool(best is not None and best["clearance_m"] >= UNDER_CLEAR_M and
                                      (not under or min(under)[0] >= 0.0))
            # the move's defining geometry, in HIS body frame at that moment (round 8; human interventions 13): when
            # she is level with him along the slot (her angle round him, from where he faced on 1, is -90), she is
            # on his RIGHT, his left wrist has crossed his midline to his right, and it is at least 10 cm over her
            # head top. The crossing test above passes a hand carried straight over her head whichever side of him
            # she is on (rounds 4 to 7 passed it with her on his left)
            row.update(_under_frame(L, F, cnt))
            # ruled on the body-frame test alone: the crossing passes a hand carried straight over her head whichever
            # side she is on, and fails one held just on his side of her head as the real move has it (reported)
            row["ok"] = bool(row["under_ok"])
            out.append(row)
    return out


UNDER_WRIST_OVER_M = 0.10


def _under_frame(L, F, cnt):
    sl = L[:, K_LSH, :2] - L[:, K_RSH, :2]
    sl = sl / np.maximum(np.linalg.norm(sl, axis=1), 1e-9)[:, None]
    fwd = np.stack([sl[:, 1], -sl[:, 0]], 1)
    o = (L[:, K_RSH, :2] + L[:, K_LSH, :2]) / 2
    i1 = int(np.argmin(np.abs(cnt - 1)))
    yaw = np.degrees(np.unwrap(np.arctan2(fwd[:, 1], fwd[:, 0])))
    yaw = yaw - yaw[i1]
    rel = F[:, K_NOSE, :2] - _pel(L)
    ang = np.degrees(np.unwrap(np.arctan2(rel[:, 1], rel[:, 0]))) - np.degrees(np.arctan2(fwd[i1, 1], fwd[i1, 0]))
    ang = (ang + 180) % 360 - 180
    w = np.nonzero((cnt >= 2) & (cnt <= 5))[0]
    k = int(w[np.argmin(np.abs(ang[w] + 90))])
    hx = float((F[k, K_NOSE, :2] - o[k]) @ fwd[k])
    hy = float((F[k, K_NOSE, :2] - o[k]) @ sl[k])
    wy = float((L[k, K_LWR, :2] - o[k]) @ sl[k])
    over = float(L[k, K_LWR, 2] - (F[k, K_NOSE, 2] + 0.12))
    at = lambda q: int(np.argmin(np.abs(cnt - q)))
    turns = {lab: [round(float(yaw[i]), 1), round(float(ang[i]), 1)]
             for lab, i in (("2", at(2)), ("3", at(3)), ("level", k), ("4", at(4)))}
    return {"level_at": round(float(cnt[k]), 2), "her_side": "right" if hy < 0 else "left",
            "her_bearing_deg": round(float(np.degrees(np.arctan2(hy, hx))), 1), "her_offset_m": round(abs(hy), 3),
            "his_wrist_y_m": round(wy, 3), "his_wrist_over_her_head_m": round(over, 3),
            "his_turn_vs_her_angle_deg": turns,
            "under_ok": bool(hy < 0 and wy < 0 and over >= UNDER_WRIST_OVER_M)}


# ---------------------------------------------------------------- room between partners, hands relative to the body
# (round 6; decisions 16)
#
# closeness: every pattern instance, every couple: the partners' noses never under NOSE_MIN_M apart (closed position
# included); and her hands and forearms (and his) kept HEAD_ARM_MIN_M from the partner's head (nose, eyes, ears,
# crown), the rule applied in the underarm pass. hand_speed: each wrist relative to its own pelvis, at the slower of
# the chest's turning frame (the shoulder line) and the pelvis not turned, so a turn under a held hand or a spin with
# the arms held is not a hand move: deliberate moves (over 0.25 m) under HAND_VMAX_MPS at their peak, in every
# direction, and no single-frame jump over JUMP_M (one frame's step off the mean of the steps either side, relative to
# the pelvis).

NOSE_MIN_M, HEAD_ARM_MIN_M, HAND_VMAX_MPS, JUMP_M = 0.25, 0.10, 1.3, 0.03
K_HEADPTS = (0, 14, 15, 16, 17)
K_RHAND, K_LHAND = range(45, 66), range(24, 45)


def _seg_pts_dist(P, A, B):
    """Per frame: the least distance from points P (n x k x 3) to the segment A-B (n x 3)."""
    ab = B - A
    den = np.maximum(np.sum(ab * ab, 1), 1e-9)
    out = np.full(len(A), np.inf)
    for j in range(P.shape[1]):
        p = P[:, j]
        s = np.clip(np.sum((p - A) * ab, 1) / den, 0, 1)
        out = np.minimum(out, np.linalg.norm(p - (A + ab * s[:, None]), axis=1))
    return out


def _arm_to_head(arm, head):
    """Least distance per frame from one person's forearms and hands to the other's head points (nose, eyes, ears, and
    the crown: 11 cm over the ears' midpoint, which the face points miss)."""
    crown = (head[:, 16] + head[:, 17]) / 2 + np.array([0.0, 0.0, 0.11])
    hp = np.concatenate([head[:, list(K_HEADPTS)], crown[:, None]], 1)
    d = np.full(len(arm), np.inf)
    for el, wr, hand in ((3, 4, K_RHAND), (6, 7, K_LHAND)):
        for j in range(hp.shape[1]):
            p = hp[:, j:j + 1]
            d = np.minimum(d, _seg_pts_dist(p, arm[:, el], arm[:, wr]))
        hk = arm[:, list(hand)]
        d = np.minimum(d, np.min(np.linalg.norm(hk[:, :, None, :] - hp[:, None, :, :], axis=3), axis=(1, 2)))
    return d


def closeness(P, kp, frames, fps, t0=None, t1=None):
    """Per pattern instance starting in [t0, t1): the partners' least nose-to-nose distance and when; the least
    distance from her forearms and hands to his head and from his to hers."""
    tf = np.asarray(frames, float) / fps
    bt = np.array([P.grid.beat_at(x) for x in tf])
    rows = []
    for c in P.couples:
        for ins in c.instances:
            if t0 is not None and not (t0 - 0.05 <= ins["t0"] < t1):
                continue
            ld, fo = ins["lead"], ins["follow"]
            if ld not in kp or fo not in kp:
                continue
            cnt = bt - ins["b0"] + 1
            m = (cnt >= 0.5) & (cnt <= ins["n"] + 0.5)
            if m.sum() < 5:
                continue
            L, F = kp[ld][m], kp[fo][m]
            dn = np.linalg.norm(L[:, 0] - F[:, 0], axis=1)
            fa = _arm_to_head(F, L)
            la = _arm_to_head(L, F)
            i, j, k = int(np.argmin(dn)), int(np.argmin(fa)), int(np.argmin(la))
            cc = cnt[m]
            rows.append({"pattern": ins["name"], "b0": ins["b0"], "lead": ld, "follow": fo,
                         "nose_min_m": round(float(dn[i]), 3), "nose_at": round(float(cc[i]), 2),
                         "her_arm_to_his_head_m": round(float(fa[j]), 3), "her_arm_at": round(float(cc[j]), 2),
                         "his_arm_to_her_head_m": round(float(la[k]), 3), "his_arm_at": round(float(cc[k]), 2),
                         "ok": bool(dn[i] >= NOSE_MIN_M and (ins["name"] != "UAP" or fa[j] >= HEAD_ARM_MIN_M))})
    return rows


def summarize_closeness(rows):
    out = {}
    for r in rows:
        d = out.setdefault(r["pattern"], {"n": 0, "nose_min_m": 9.0, "at": None, "her_arm_to_his_head_min_m": 9.0,
                                           "his_arm_to_her_head_min_m": 9.0, "fail": 0})
        d["n"] += 1
        if r["nose_min_m"] < d["nose_min_m"]:
            d["nose_min_m"], d["at"] = r["nose_min_m"], f"beat {r['b0']} {r['follow']} count {r['nose_at']}"
        d["her_arm_to_his_head_min_m"] = min(d["her_arm_to_his_head_min_m"], r["her_arm_to_his_head_m"])
        d["his_arm_to_her_head_min_m"] = min(d["his_arm_to_her_head_min_m"], r["his_arm_to_her_head_m"])
        d["fail"] += 0 if r["ok"] else 1
    return out


def _body_frame(k):
    """Pelvis (3D) and the shoulder line's angle per frame (the arms hang from the shoulders, so a turn of the chest
    with the arms held is not a hand move; the hip line sways with every step)."""
    pel = (k[:, K_RHIP] + k[:, K_LHIP]) / 2
    v = k[:, K_LSH, :2] - k[:, K_RSH, :2]
    yaw = np.unwrap(np.arctan2(v[:, 1], v[:, 0]))
    return pel, yaw


def _segments(sp, v, pos, bt, nm, wn, frame, mask=None):
    """Moves: runs of frames moving (over 0.05 m/s) in one direction (v), over 0.25 m (pos), with their peak speed."""
    out = []
    mov = sp > 0.05
    if mask is not None:
        mov &= mask
    i = 0
    while i < len(sp):
        if not mov[i]:
            i += 1
            continue
        j = i
        while j < len(sp) and mov[j] and np.dot(v[j], v[i]) > 0:
            j += 1
        dist = float(np.linalg.norm(pos[j - 1] - pos[i]))
        if dist > 0.25:
            out.append({"dancer": nm, "wrist": wn, "beat": round(float(bt[i]), 2), "m": round(dist, 3),
                        "peak_mps": round(float(np.max(sp[i:j])), 2), "frame": frame})
        i = j
    return out


def _lead_connected(P, nm, side, t):
    """Per time: is this dancer's hand on that side holding a partner's hand (a hand link at over half weight)?"""
    m = np.zeros(len(t), bool)
    if P is None:
        return m
    for L in P.links:
        if L.kind == "hand" and ((L.lead == nm and L.lside == side) or (L.follow == nm and L.fside == side)):
            m |= np.array([float(L.w(x)[0]) for x in t]) > 0.5
    return m


def hand_speed(kp, frames, fps, grid, P=None):
    """Per dancer and wrist, relative to the pelvis in the chest's frame: every move over 0.25 m (in any direction)
    with its peak speed (the slower of that and against the pelvis not turned), and every single-frame jump (a
    frame's step more than JUMP_M off the mean of the steps either side). A lead's hand while it holds hers is taken
    as the camera sees it as well (round 7, decisions 17): the faster of the world and against his pelvis not turned
    (his chest turning under the arch hid the hand sweeping over her head). Hers while it holds his, in the world (round
    14), so a pass's hand is measured from both ends."""
    ker = np.exp(-0.5 * (np.arange(-3, 4) / 1.0) ** 2)
    ker /= ker.sum()
    t = np.asarray(frames, float) / fps
    bt = np.array([grid.beat_at(x) for x in t])
    sm = lambda x: np.stack([np.convolve(np.pad(x[:, j], 3, mode="edge"), ker, "valid") for j in range(3)], 1)
    moves, jumps = [], []
    for nm, k in kp.items():
        pel, yaw = _body_frame(k)
        c, s = np.cos(-yaw), np.sin(-yaw)
        for wi, wn, side in ((K_RWR, "R", "Right"), (K_LWR, "L", "Left")):
            d = k[:, wi] - pel
            rel = np.stack([c * d[:, 0] - s * d[:, 1], s * d[:, 0] + c * d[:, 1], d[:, 2]], 1)
            # a jump: one frame's step off the steps either side of it (a smooth move, even a quick one, has its
            # steps change gradually; relative to the pelvis, not turned with the chest, so a turn's own
            # acceleration doesn't count)
            st = np.diff(d, axis=0)
            dev = np.linalg.norm(st[1:-1] - 0.5 * (st[:-2] + st[2:]), axis=1)
            for i in np.nonzero(dev > JUMP_M)[0]:
                jumps.append({"dancer": nm, "wrist": wn, "beat": round(float(bt[i + 1]), 2),
                              "m": round(float(dev[i]), 3)})
            rs, ds = sm(rel), sm(d)
            v = np.gradient(rs, 1.0 / fps, axis=0)
            vd = np.gradient(ds, 1.0 / fps, axis=0)
            # the speed: the slower of the hand against the turning chest and against the pelvis not turned, so a
            # turn under a held hand (the hand still, the body turning) and a spin with the arms held (the hand
            # turning with the body) are not hand moves: their speed is the turn's, under its own limit
            sp = np.minimum(np.linalg.norm(v, axis=1), np.linalg.norm(vd, axis=1))
            lead_ = nm.startswith("lead")
            conn = _lead_connected(P, nm, side, t) if lead_ or nm.startswith("follow") else np.zeros(len(t), bool)
            moves += _segments(sp, v, rs, bt, nm, wn, "body", ~conn if lead_ else None)
            if conn.any():
                ws = sm(k[:, wi])
                vw = np.gradient(ws, 1.0 / fps, axis=0)
                spw = np.maximum(np.linalg.norm(vw, axis=1), np.linalg.norm(vd, axis=1)) if lead_ else np.linalg.norm(vw, axis=1)
                moves += _segments(spw, vw, ws, bt, nm, wn, "world (holding her hand)" if lead_ else "world (holding his hand)", conn)
    return moves, jumps


def summarize_hand_speed(moves, jumps):
    g = {}
    for r in moves:
        who = "instructor" if r["dancer"] == "instructor" else r["dancer"].rstrip("0123456789") + "s"
        held = " held (world)" if r.get("frame", "body").startswith("world") else ""
        g.setdefault(f"{who} {r['wrist']}{held}", []).append(r["peak_mps"])
    per = {k: {"n": len(v), "peak_median_mps": round(float(np.median(v)), 2), "peak_max_mps": round(float(max(v)), 2),
               "over": int(sum(x > HAND_VMAX_MPS for x in v))} for k, v in sorted(g.items())}
    return {"moves": per, "over": int(sum(r["peak_mps"] > HAND_VMAX_MPS for r in moves)), "jumps": len(jumps),
            "fastest": sorted(moves, key=lambda r: -r["peak_mps"])[:6],
            "biggest_jumps": sorted(jumps, key=lambda r: -r["m"])[:6]}


# ---------------------------------------------------------------- limb continuity (round 13; decisions 23)
# The hand-jump check looked only at wrists, and missed knees flicking up to 77 cm between frames (rounds 10 and 11) and a
# raised elbow crossing her head in one frame (rounds 9 to 12). The same measure, on every limb joint of every dancer:
# a frame's step (world) off the mean of the steps either side. A foot's own steps are fast by design (a triple's swing
# is a few frames), so an ankle's jumps are counted apart: during a step of that foot (lift to landing, two frames
# either side) or while it is meant to stand.

LIMB_JOINTS = (("elbow", (("R", 3), ("L", 6))), ("wrist", (("R", K_RWR), ("L", K_LWR))), ("knee", (("R", 9), ("L", 12))),
               ("ankle", (("R", 10), ("L", 13))))
LIMB_JUMP_M = (0.03, 0.06, 0.10)


def limb_jump(p):
    """Each frame's step off the mean of the steps either side (m), 0 in the first and last three frames."""
    n = len(p)
    if n < 7:
        return np.zeros(n)
    d = np.diff(p, axis=0)
    o = np.r_[0.0, np.linalg.norm(d[1:-1] - (d[:-2] + d[2:]) / 2, axis=1), 0.0, 0.0][:n]
    o[:3] = 0.0
    o[-3:] = 0.0
    return o


def limb_continuity(P, kp, frames, fps):
    """{joint class: counts over 3, 6 and 10 cm, the biggest, the worst few}; "ankle in a step" and "ankle standing"
    apart."""
    fr = np.asarray(frames)
    bt = np.array([P.grid.beat_at(f / fps) for f in fr])
    rows = {}
    for nm, k in kp.items():
        tr = P.tracks.get(nm)
        for joint, ids in LIMB_JOINTS:
            for side, j in ids:
                o = limb_jump(k[:, j])
                cls = np.full(len(o), joint, dtype=object)
                if joint == "ankle":
                    in_step = np.zeros(len(o), bool)
                    if tr is not None:
                        for ky in tr.feet[side]:
                            if ky.t_off is not None and ky.t_off < ky.t:
                                in_step |= (fr >= ky.t_off * fps - 2) & (fr <= ky.t * fps + 2)
                    cls = np.where(in_step, "ankle in a step", "ankle standing")
                for c_ in set(cls.tolist()):
                    m = cls == c_
                    for i in np.nonzero(m & (o > LIMB_JUMP_M[0]))[0]:
                        rows.setdefault(c_, []).append({"dancer": nm, "joint": f"{side} {joint}", "frame": int(fr[i]),
                                                        "beat": round(float(bt[i]), 2), "m": float(o[i])})
    out = {}
    for c_ in ("elbow", "wrist", "knee", "ankle in a step", "ankle standing"):
        v = rows.get(c_, [])
        out[c_] = {"over_3cm": sum(r["m"] > 0.03 for r in v), "over_6cm": sum(r["m"] > 0.06 for r in v),
                   "over_10cm": sum(r["m"] > 0.10 for r in v), "max_m": round(max([r["m"] for r in v] or [0.0]), 3),
                   "worst": [dict(r, m=round(r["m"], 3)) for r in sorted(v, key=lambda r: -r["m"])[:5]]}
    return out


# ---------------------------------------------------------------- a dancer's own legs (round 14; decisions 24)
# Every earlier leg check compared partners. The joint-line estimate: the closest distance between a dancer's two shins
# (knee to ankle), thighs (the lower two thirds, the tops always being close), and a shin and the other thigh. The mesh
# test (`dance_body.mesh_into`, on the frames the lines bring near) is what says a leg is through.

OWN_LINE_NEAR_M, OWN_FEET_NEAR_M, OWN_THROUGH_M = 0.06, 0.07, 0.01


def _seg_min(a, b, c, d, n=25):
    s = np.linspace(0, 1, n)[None, :, None]
    P_ = a[:, None] + (b - a)[:, None] * s
    Q_ = c[:, None] + (d - c)[:, None] * s
    return np.sqrt(((P_[:, :, None] - Q_[:, None, :]) ** 2).sum(-1)).reshape(len(a), -1).min(1)


def own_leg_lines(k):
    """{class: closest distance per frame (m)} for one dancer's keypoints."""
    hR, kR, aR, hL, kL, aL = k[:, 8], k[:, 9], k[:, 10], k[:, 11], k[:, 12], k[:, 13]
    return {"shin/shin": _seg_min(kL, aL, kR, aR),
            "thigh/thigh": _seg_min(hL + (kL - hL) / 3, kL, hR + (kR - hR) / 3, kR),
            "shin/thigh": np.minimum(_seg_min(kL, aL, hR + (kR - hR) / 3, kR), _seg_min(kR, aR, hL + (kL - hL) / 3, kL))}


def own_legs(P, kp, frames, fps, mesh_rows):
    """Per (role, pattern): frames with a dancer's legs nearer than OWN_LINE_NEAR_M by the joint lines, frames with one
    leg's skin inside the other (over 0.5 cm: touching; over OWN_THROUGH_M: through) and how deep per class, the feet's
    heel-to-toe lines nearer than OWN_FEET_NEAR_M, and the worst instances. mesh_rows: (frame, dancer, class, depth m)."""
    fr = np.asarray(frames)
    bt = np.array([P.grid.beat_at(f / fps) for f in fr])
    idx = {int(f): i for i, f in enumerate(fr)}
    def pattern(nm, i):
        tr = P.tracks.get(nm)
        if tr is None:
            return "-", None
        for b0, name, n in reversed(tr.patterns):
            if b0 - 0.5 <= bt[i] < b0 + n - 0.5:
                return name, round(float(bt[i] - b0 + 1), 2)
        return "-", None
    def row(role, pn):
        return out.setdefault(f"{role} {pn}", {"line_frames": 0, "feet_line_frames": 0, "touch": set(), "through": set(),
                                               "mesh_max_m": 0.0, "classes": {}})
    role_of = lambda nm: "follow" if nm.startswith("follow") else "lead" if nm.startswith("lead") else "other"
    out = {}
    totals = {"dancer_frames": 0, "line_frames": 0, "feet_line_frames": 0}
    for nm, k in kp.items():
        L = own_leg_lines(k)
        near = np.minimum.reduce(list(L.values())) < OWN_LINE_NEAR_M
        ft = _seg_min(k[:, 20], (k[:, 18] + k[:, 19]) / 2, k[:, 23], (k[:, 21] + k[:, 22]) / 2) < OWN_FEET_NEAR_M
        totals["dancer_frames"] += len(fr)
        totals["line_frames"] += int(near.sum())
        totals["feet_line_frames"] += int(ft.sum())
        for i in np.nonzero(near)[0]:
            row(role_of(nm), pattern(nm, i)[0])["line_frames"] += 1
        for i in np.nonzero(ft)[0]:
            row(role_of(nm), pattern(nm, i)[0])["feet_line_frames"] += 1
    worst, touch, through = [], set(), set()
    for f, nm, cls, dp in mesh_rows:
        i = idx.get(int(f))
        if i is None:
            continue
        pn, cnt = pattern(nm, i)
        r = row(role_of(nm), pn)
        r["touch"].add((int(f), nm))
        touch.add((int(f), nm))
        if dp > OWN_THROUGH_M:
            r["through"].add((int(f), nm))
            through.add((int(f), nm))
        r["mesh_max_m"] = max(r["mesh_max_m"], dp)
        c_ = r["classes"].setdefault(cls, [0, 0, 0.0])
        c_[0] += 1
        c_[1] += int(dp > OWN_THROUGH_M)
        c_[2] = max(c_[2], dp)
        worst.append({"dancer": nm, "frame": int(f), "pattern": pn, "count": cnt, "class": cls, "m": round(float(dp), 4)})
    totals.update(mesh_touch_frames=len(touch), mesh_through_frames=len(through),
                  mesh_max_m=round(max([w["m"] for w in worst] or [0.0]), 4))
    res = {k_: {"line_frames": v["line_frames"], "feet_line_frames": v["feet_line_frames"], "mesh_touch_frames": len(v["touch"]),
                "mesh_through_frames": len(v["through"]), "mesh_max_m": round(v["mesh_max_m"], 4),
                "classes": {c_: {"touch": x[0], "through": x[1], "max_m": round(x[2], 4)} for c_, x in sorted(v["classes"].items())}}
           for k_, v in sorted(out.items(), key=lambda kv: -len(kv[1]["through"]))}
    # (every frame through, so a review can find each one; round 15)
    rows_ = sorted({(w["frame"], w["dancer"]): w for w in sorted(worst, key=lambda w: w["m"]) if w["m"] > OWN_THROUGH_M}.values(),
                   key=lambda w: (w["dancer"], w["frame"]))
    return {"totals": totals, "per_pattern": res, "worst": sorted(worst, key=lambda w: -w["m"])[:10],
            "through": [[w["frame"], w["dancer"], w["pattern"], w["count"], w["class"], w["m"]] for w in rows_]}


# ---------------------------------------------------------------- the pelvis's drop per pattern (round 7; decisions 17)
# How far each dancer's pelvis drops below standing within a pattern (counts 1 to n): standing is the 90th percentile of
# the pelvis height over the span. Reported per pattern, follows and leads apart (median and max), with the worst
# instance and when. A deep drop reads as a lunge or a crouch; the underarm pass's is to stay at or under the left
# side pass's median (13 cm in round 6), ideally near a sugar push's (7 cm).

def pelvis_drop(P, kp, frames, fps, t0=None, t1=None):
    tf = np.asarray(frames, float) / fps
    bt = np.array([P.grid.beat_at(x) for x in tf])
    ref = {n: float(np.percentile((k[:, K_RHIP, 2] + k[:, K_LHIP, 2]) / 2, 90)) for n, k in kp.items()}
    rows = []
    for c in P.couples:
        for ins in c.instances:
            if t0 is not None and not (t0 - 0.05 <= ins["t0"] < t1):
                continue
            cnt = bt - ins["b0"] + 1
            if cnt[0] > 1.0 or cnt[-1] < ins["n"]:
                continue
            m = (cnt >= 1.0) & (cnt <= ins["n"])
            for role in ("lead", "follow"):
                nm = ins[role]
                if nm not in kp:
                    continue
                pz = (kp[nm][:, K_RHIP, 2] + kp[nm][:, K_LHIP, 2]) / 2
                i = np.nonzero(m)[0][int(np.argmin(pz[m]))]
                rows.append({"pattern": ins["name"], "b0": ins["b0"], "role": role, "dancer": nm,
                             "drop_m": round(ref[nm] - float(pz[i]), 3), "at": round(float(cnt[i]), 2)})
    return rows


def summarize_pelvis_drop(rows):
    out = {}
    for r in rows:
        out.setdefault(r["pattern"], {}).setdefault(r["role"], []).append(r)
    res = {}
    for p, d in out.items():
        res[p] = {}
        for role, rr in d.items():
            v = [r["drop_m"] for r in rr]
            w = max(rr, key=lambda r: r["drop_m"])
            res[p][role] = {"n": len(v), "median_m": round(float(np.median(v)), 3), "max_m": round(float(max(v)), 3),
                            "worst": f"beat {w['b0']} {w['dancer']} count {w['at']}"}
    return res


# the whip's entry as a "J" (round 20, human interventions 19: "it looks like it is being led more by the visual cue than by
# the connection though ... see about using the "J" technique to enter the whip (from the lead's perspective: straight back
# on 1, indicate a turn on 2 by pulling the connection to the left while exiting the slot)"). Per whip, in its slot frame (u
# from him to her, his left +):
#   his stem   his CoM across the slot from 0.75 to 1.5 (straight back: within J_STEM_LAT_M) and along it at 1.5 (back: -)
#   the draw   his left wrist against his CoM, across the slot, from where it was at 1.25: readable at J_DRAW_M to his left
#   her curve  her CoM's heading turned J_CURVE_DEG clockwise (to her right, into the turn) from her walk in (its chord
#              1.4 to 1.9), where she moves over 0.25 m/s
#   his turn   his shoulder or hip line, the earlier, turned J_TURN_DEG clockwise from 1.25 (his body turning)
# Paths are the simulated centres of mass: the posed pelvis adds the hips' sway (5 to 9 cm a step), which reads as a curve or
# a draw. Targets (the coordinator's): the draw leads her curve by J_LEAD_BEATS; his turn not ahead of the draw.
J_DRAW_M, J_CURVE_DEG, J_TURN_DEG, J_STEM_LAT_M, J_LEAD_BEATS = 0.05, 5.0, 5.0, 0.03, (0.1, 0.3)


def whip_entry(P, kp, frames, fps, t0=None, t1=None):
    """Rows per whip starting in [t0, t1) whose couple is in kp: the J's measures above (counts are the pattern's)."""
    tf = np.asarray(frames, float) / fps
    bt = np.array([P.grid.beat_at(x) for x in tf])
    rows = []
    for c in P.couples:
        for ins in c.instances:
            if ins["name"] != "WHIP" or (t0 is not None and not (t0 - 0.05 <= ins["t0"] < t1)):
                continue
            ld, fo, b0 = ins["lead"], ins["follow"], ins["b0"]
            if ld not in kp or fo not in kp:
                continue
            cnt_all = bt - b0 + 1
            m = (cnt_all >= 0.0) & (cnt_all <= 4.0)
            if not m.any() or cnt_all[m][0] > 0.6 or cnt_all[m][-1] < 3.5:
                continue
            cnt, ts = cnt_all[m], tf[m]
            L = kp[ld][m]
            XL, XF, VF = P.tracks[ld].X.many(ts), P.tracks[fo].X.many(ts), P.tracks[fo].Vs.many(ts)
            at = lambda cc: int(np.argmin(np.abs(cnt - cc)))

            def first(mask, lo, hi):
                i = np.nonzero(mask & (cnt >= lo) & (cnt <= hi))[0]
                return round(float(cnt[i[0]]), 2) if len(i) else None
            u = np.array(ins["u"], float)
            u = u / max(np.linalg.norm(u), 1e-9)
            v = np.array([-u[1], u[0]])
            i0, ib = at(0.75), at(1.25)
            O = XL[i0]
            aL, lL = (XL - O) @ u, (XL - O) @ v
            stem = (cnt >= 0.75) & (cnt <= 1.5)
            dr = (L[:, K_LWR, :2] - XL) @ v
            d = dr - dr[ib]
            spd = np.linalg.norm(VF, axis=1)
            ch = XF[at(1.9)] - XF[at(1.4)]
            h0 = math.degrees(math.atan2(ch[1], ch[0]))
            hF = np.degrees(np.arctan2(VF[:, 1], VF[:, 0]))
            turned = np.where(spd > 0.25, -((hF - h0 + 180.0) % 360.0 - 180.0), 0.0)
            tl = None
            for a_, b_ in ((K_RSH, K_LSH), (K_RHIP, K_LHIP)):
                y_ = _line_yaw(L, a_, b_)
                x_ = -(y_ - y_[ib])
                tl = x_ if tl is None else np.maximum(tl, x_)
            r = {"b0": b0, "lead": ld, "follow": fo,
                 "his_stem_lat_max_m": round(float(np.max(np.abs(lL[stem] - lL[i0]))), 3),
                 "his_stem_back_m": round(float(aL[at(1.5)] - aL[i0]), 3),
                 "draw_readable": first(d >= J_DRAW_M, 1.25, 3.0),
                 "draw_max_m": round(float(np.max(d[(cnt >= 1.25) & (cnt <= 3.0)])), 3),
                 "her_curve": first(turned >= J_CURVE_DEG, 1.9, 3.5),
                 "her_stem_deg": round(float((h0 - math.degrees(math.atan2(-u[1], -u[0])) + 180) % 360 - 180), 1),
                 "her_turned_at_3_deg": round(float(turned[at(3.0)]), 1),
                 "his_turn": first(tl >= J_TURN_DEG, 1.25, 3.5),
                 "his_out_at_3_m": round(float(lL[at(3.0)]), 3),
                 "her_across_at_3_m": round(float((XF[at(3.0)] - O) @ v), 3)}
            r["draw_leads_curve"] = None if r["draw_readable"] is None or r["her_curve"] is None else \
                round(r["her_curve"] - r["draw_readable"], 2)
            r["turn_after_draw"] = None if r["draw_readable"] is None or r["his_turn"] is None else \
                round(r["his_turn"] - r["draw_readable"], 2)
            lo_, hi_ = J_LEAD_BEATS
            r["ok"] = bool(r["draw_leads_curve"] is not None and lo_ - 0.05 <= r["draw_leads_curve"] <= hi_ + 0.05 and
                           r["turn_after_draw"] is not None and r["turn_after_draw"] >= 0.0 and
                           r["his_stem_lat_max_m"] <= J_STEM_LAT_M)
            rows.append(r)
    return rows


def summarize_whip_entry(rows):
    if not rows:
        return {}
    med = lambda k: (round(float(np.median([r[k] for r in rows if r[k] is not None])), 3)
                     if any(r[k] is not None for r in rows) else None)
    rng_ = lambda k: ([round(float(min(x)), 3), round(float(max(x)), 3)]
                      if (x := [r[k] for r in rows if r[k] is not None]) else None)
    return {"n": len(rows), "ok": sum(r["ok"] for r in rows),
            "draw_never_readable": sum(r["draw_readable"] is None for r in rows),
            "median": {k: med(k) for k in ("draw_readable", "her_curve", "his_turn", "draw_leads_curve", "turn_after_draw",
                                          "his_stem_lat_max_m", "his_stem_back_m", "draw_max_m", "her_stem_deg",
                                          "his_out_at_3_m")},
            "range": {k: rng_(k) for k in ("draw_leads_curve", "turn_after_draw", "his_stem_lat_max_m")}}


# the shoulders' range (round 17, human interventions 18: "the follow overrotating in a way that would result in a
# dislocated shoulder"). Each upper arm against the chest (the rig's Spine2: its rest shoulder line and hips-to-neck axis
# carried by the bone), from the solved shoulder, elbow and wrist (the bone heads):
#   elev    the upper arm from hanging (0) to straight up (180)
#   behind  its angle behind the chest's coronal plane, past the side line (horizontal abduction or extension)
#   twist   humeral rotation, swing-twist from neutral (hanging, forearm forward; + external), in the arm's own plane of
#           elevation, with the elbow bent over 30 degrees and the arm at most 140 of elevation: the gate (decisions 29).
#           Above 140 only the angle behind counts
#   twist_scap  a diagnostic, not in the gate (round 18): below 110 of elevation as twist; above 130 from the arm straight
#           up, raised there in the scapular plane (30 degrees in front of the side) without turning, which leaves the
#           forearm pointing forward and 60 degrees in toward the head; between, the two blended. Overhead, neutral depends
#           on the path the arm took up (Codman's paradox)
# Limits (the coordinator's, human interventions 18): behind 40 at mid elevation, 55 with the arm low (under 45), 25
# overhead (over 150); external rotation 100, internal 90. For comparison, the AAOS normal ranges are 50 of extension,
# 90 of external and 70 of internal rotation (at 90 of abduction); dancers' ranges run a little wider.
SHOULDER_BEHIND = ((45.0, 55.0), (150.0, 40.0), (181.0, 25.0))     # (elevation up to, limit)
SHOULDER_ER, SHOULDER_IR = 100.0, 90.0
SHOULDER_TWIST_GATE_MAX = 140.0        # the gate's twist only up to this elevation (decisions 29)
SHOULDER_TWIST_UP = (110.0, 130.0)     # the diagnostic's: elevations over which its reference goes from hanging to straight up
SHOULDER_TWIST_PLANE = 30.0            # the plane the arm is taken up in for the neutral overhead, degrees in front of the side


def _rodrigues(a, b):
    v = np.cross(a, b); c = np.sum(a * b, -1); s = np.linalg.norm(v, axis=-1)
    K = np.zeros(v.shape[:-1] + (3, 3))
    K[..., 0, 1], K[..., 0, 2], K[..., 1, 2] = -v[..., 2], v[..., 1], -v[..., 0]
    K[..., 1, 0], K[..., 2, 0], K[..., 2, 1] = v[..., 2], -v[..., 1], v[..., 0]
    f = np.where(s > 1e-6, (1 - c) / np.maximum(s, 1e-9) ** 2, 0.5)
    return np.eye(3) + K + K @ K * f[..., None, None]


def _twist_top():
    """The forearm's neutral direction with the arm straight up (lateral, forward, up), carried up from hanging (forearm
    forward) in the plane SHOULDER_TWIST_PLANE degrees in front of the side, without turning."""
    e, p = np.radians(179.99), np.radians(SHOULDER_TWIST_PLANE)
    d = np.array([np.sin(e) * np.cos(p), np.sin(e) * np.sin(p), -np.cos(e)])
    v = _rodrigues(np.array([[0, 0, -1.0]]), d[None])[0] @ np.array([0, 1.0, 0])
    v[2] = 0.0
    return v / np.linalg.norm(v)


def shoulder_angles(k, chest):
    """Per frame and arm: elev, behind, twist, flex (degrees) from keypoints k (n x 18 x 3) and chest axes (n x 3 x 3:
    up, right, forward)."""
    up, right, fwd = chest[:, 0], chest[:, 1], chest[:, 2]
    nz = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
    out = {}
    for side, (s, e, w, lat) in {"R": (2, 3, 4, right), "L": (5, 6, 7, -right)}.items():
        u = nz(k[:, e] - k[:, s]); f = nz(k[:, w] - k[:, e])
        Lc = np.stack([np.sum(u * lat, -1), np.sum(u * fwd, -1), np.sum(u * up, -1)], -1)
        Fl = np.stack([np.sum(f * lat, -1), np.sum(f * fwd, -1), np.sum(f * up, -1)], -1)
        elev = np.degrees(np.arccos(np.clip(-Lc[:, 2], -1, 1)))
        behind = np.degrees(np.arcsin(np.clip(-Lc[:, 1], -1, 1)))
        flex = 180 - np.degrees(np.arccos(np.clip(np.sum(-u * f, -1), -1, 1)))
        Rm = _rodrigues(np.tile([0, 0, -1.0], (len(Lc), 1)), Lc)
        ref = Rm @ np.array([0, 1.0, 0]); lat_ref = Rm @ np.array([1.0, 0, 0])
        fp = Fl - np.sum(Fl * Lc, -1, keepdims=True) * Lc
        tw_h = np.arctan2(np.sum(fp * lat_ref, -1), np.sum(fp * ref, -1))
        # (from straight up: the neutral there carried up the scapular plane, then the least rotation from straight up
        # to the arm; external still a turn about the arm's own axis, which overhead takes the forearm toward the head)
        Ru = _rodrigues(np.tile([0, 0, 1.0], (len(Lc), 1)), Lc)
        ref_u = Ru @ _TWIST_TOP
        lat_u = np.cross(Lc, ref_u)
        tw_u = np.arctan2(np.sum(fp * lat_u, -1), np.sum(fp * ref_u, -1))
        wu = np.clip((elev - SHOULDER_TWIST_UP[0]) / (SHOULDER_TWIST_UP[1] - SHOULDER_TWIST_UP[0]), 0.0, 1.0)
        twist_scap = np.degrees(np.arctan2((1 - wu) * np.sin(tw_h) + wu * np.sin(tw_u), (1 - wu) * np.cos(tw_h) + wu * np.cos(tw_u)))
        twist_scap[flex < 30] = np.nan
        twist = np.degrees(tw_h)
        twist[(flex < 30) | (elev > SHOULDER_TWIST_GATE_MAX)] = np.nan
        out[side] = dict(elev=elev, behind=behind, twist=twist, flex=flex, twist_scap=twist_scap)
    return out


def shoulder_rom(P, kp, chest, frames, fps, t0=None, t1=None):
    """Every dancer's arms over the span against the limits, by pattern and role: (summary, worst rows)."""
    tf = np.asarray(frames, float) / fps
    bt = np.array([P.grid.beat_at(x) for x in tf])
    lab = {}
    for c in P.couples:
        for ins in c.instances:
            cnt = bt - ins["b0"] + 1
            m = (cnt >= 1.0) & (cnt <= ins["n"])
            for role in ("lead", "follow"):
                nm = ins[role]
                if nm in kp:
                    L_ = lab.setdefault(nm, [("-", 0, 0.0)] * len(tf))
                    for i in np.nonzero(m)[0]:
                        L_[i] = (ins["name"], ins["b0"], round(float(cnt[i]), 2))
    summ, worst = {}, []
    for nm, k in kp.items():
        if nm not in chest or not nm.startswith(("lead", "follow")):
            continue
        role = "lead" if nm.startswith("lead") else "follow"
        A = shoulder_angles(np.asarray(k, float), np.asarray(chest[nm], float))
        L_ = lab.get(nm, [("-", 0, 0.0)] * len(tf))
        for side, a in A.items():
            for i in range(len(tf)):
                e, b, tw = float(a["elev"][i]), float(a["behind"][i]), float(a["twist"][i])
                ts_ = float(a["twist_scap"][i])
                lim = next(l for top, l in SHOULDER_BEHIND if e <= top)
                why = []
                if b > lim:
                    why.append("behind")
                if tw == tw and tw > SHOULDER_ER:
                    why.append("ER")
                if tw == tw and tw < -SHOULDER_IR:
                    why.append("IR")
                pat = L_[i][0]
                S = summ.setdefault(f"{role} {pat} {side}", {"arm_frames": 0, "over": 0, "behind_max": -90.0,
                                                               "behind_over_limit_max": -999.0, "er_max": None, "ir_max": None,
                                                               "worst": "", "scap_twist_over": 0, "scap_er_max": None,
                                                               "scap_ir_max": None})
                S["arm_frames"] += 1
                if ts_ == ts_:
                    # (the diagnostic, not the gate)
                    S["scap_twist_over"] += int(ts_ > SHOULDER_ER or ts_ < -SHOULDER_IR)
                    S["scap_er_max"] = round(max(S["scap_er_max"] if S["scap_er_max"] is not None else -999, ts_), 1)
                    S["scap_ir_max"] = round(max(S["scap_ir_max"] if S["scap_ir_max"] is not None else -999, -ts_), 1)
                S["behind_max"] = max(S["behind_max"], round(b, 1))
                S["behind_over_limit_max"] = max(S["behind_over_limit_max"], round(b - lim, 1))
                if tw == tw:
                    S["er_max"] = round(max(S["er_max"] if S["er_max"] is not None else -999, tw), 1)
                    S["ir_max"] = round(max(S["ir_max"] if S["ir_max"] is not None else -999, -tw), 1)
                if why:
                    S["over"] += 1
                    worst.append((round(b - lim, 1), nm, side, int(frames[i]), pat, L_[i][1], L_[i][2], round(e), round(b),
                                  None if tw != tw else round(tw), round(float(a["flex"][i])), ",".join(why)))
                    if not S["worst"] or b - lim > S.get("_w", -999):
                        S["_w"] = b - lim
                        S["worst"] = f"{nm} {side} frame {int(frames[i])} ({pat} beat {L_[i][1]} count {L_[i][2]}): elev {e:.0f} behind {b:.0f} twist {'-' if tw != tw else round(tw)} ({','.join(why)})"
    for S in summ.values():
        S.pop("_w", None)
    worst.sort(reverse=True)
    return summ, worst[:12]


_TWIST_TOP = _twist_top()
