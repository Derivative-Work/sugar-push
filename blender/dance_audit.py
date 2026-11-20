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
    comp = {"SP": 3, "TUCK": 3, "SPIN": 3, "XSP": 4}.get(name)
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
        i0 = int(np.searchsorted(ts, P.T(b0 + 1.6)))
        sl = _first(ts, (np.abs(yl - yl[i0]) > 3.0) & (ts > ts[i0]) & (ts < P.T(b0 + 3.8)))
        sf = _first(ts, ((yf - yf[i0]) > 3.0) & (ts > ts[i0]) & (ts < P.T(b0 + 3.9)))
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
        if tw is not None:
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
            t_walk = _onset(ts, sp, 0.3, ta - 0.4, ta + 1.4, 0.15)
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
