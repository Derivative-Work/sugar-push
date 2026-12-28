"""M5: every lead steps straight back on 1, and only aside on 2 (human interventions 135: "Leads should always step back on 1 to create the pull the follow feels ... If the move requires them to step aside to make
room for the follow, that happens on 2"). An edit on the recorded dance (rec15.pkl, what the shots replay), not a new solve, so every hold in it stays as it is:
  - his body goes back by BACK metres over the & before 1 and 1, on a real step of his left foot, and comes forward again where the pattern takes him forward; hers is drawn along LAG of a beat later, so the
    distance between them first opens a little (the pull) and is then the recorded one again;
  - in the passes and the whip his way out of the slot (the recorded one) starts with his right foot on 2, not on 1;
  - feet stay where they land: each planted foot is moved by one amount for as long as it stands, and in between with its swing; the legs are bent again from the hips (the knee on its own side), the hips lowered
    where a leg wouldn't reach;
  - joined hands stay as recorded to each other, the arms bent again from the shoulders; free hands go with their own body.
  backstep.py <in: dir of <bars>/rec15.pkl> <out dir> [--windows 5.1_14.3,...] [--back 0.19]
  backstep.py renders/m5/animatic/poses <out dir> --crowd <class replay dir>              the crowd's couples, by their own plans
  backstep.py <class replay dir> <out dir> --floors                                       the clone floors and the last section
No random numbers."""
import argparse, copy, json, math, os, pickle, sys, time
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d, maximum_filter1d, minimum_filter1d
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(Path(__file__).resolve().parent))
import fkposes as FK  # noqa: E402  (forward kinematics of the recorded poses)
P = FK.P; HO = {"Left": 24, "Right": 45}; FPS = 30.0
# how much of BACK the couple is back at each count, on top of the recorded dance (count: share)
SHAPE = {
    "SP":   {.38: 0, 1.0: .62, 1.35: 1.0, 2.2: 1.0, 3.4: .78, 4.0: .55, 4.8: .2, 5.7: 0},
    "XSP":  {.38: 0, 1.0: .62, 1.35: 1.0, 2.2: 1.0, 3.6: .78, 5.0: .35, 6.6: 0},
    "SPH":  {.38: 0, 1.0: .62, 1.35: 1.0, 2.5: 1.0, 5.0: .75, 6.3: .6, 7.6: .2, 9.0: 0},
    "TUCK": {.38: 0, 1.0: .62, 1.35: 1.0, 2.2: 1.0, 3.4: .78, 4.4: .35, 5.6: 0},
    "SPIN": {.38: 0, 1.0: .62, 1.35: 1.0, 2.2: 1.0, 3.5: .75, 4.8: .3, 6.4: 0},
    "LSP":  {.38: 0, 1.0: .62, 1.35: 1.0, 1.7: .93, 2.1: .7, 2.5: .35, 3.0: .08, 3.5: 0},
    "XLSP": {.38: 0, 1.0: .62, 1.35: 1.0, 2.0: .95, 2.5: .58, 3.0: .2, 3.8: 0},
    "UAP":  {.38: 0, 1.0: .55, 1.35: .88, 1.7: .82, 2.1: .62, 2.5: .3, 3.0: .06, 3.4: 0},
    "SPF":  {.38: 0, 1.0: .62, 1.35: 1.0, 1.8: .75, 2.2: .35, 2.6: .12, 3.1: 0},      # the sugar push the song freezes in (count 3.5): everything back in its recorded place by then
    "WHIP": {.38: 0, 1.0: .52, 1.35: .75, 1.7: .62, 2.1: .33, 2.5: .1, 2.8: 0},
}
ASIDE = {"LSP": 2.6, "XLSP": 2.8, "UAP": 2.6}      # his way aside: as recorded again from this count
LAG = .08                                                       # her body after his (counts), gone by 2.2
LEG = .9915                                                     # a leg no straighter than this share of its length
ELBOW = 154.0                                                   # nor an elbow than this, unless the recorded one is
FOOT = {"Left": (13, 18, 19, 20), "Right": (10, 21, 22, 23)}     # keypoints: ankle, big toe, small toe, heel


def ss(x): x = np.clip(x, 0, 1); return x * x * x * (x * (6 * x - 15) + 10)


def minrot(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); v = np.cross(a, b); s = np.linalg.norm(v)
    return np.eye(3) if s < 1e-12 else FK.rot(v, math.degrees(math.atan2(s, float(a @ b))))


def limb(M, chain, root, target):
    """two bones from `root` to `target` (4x4 of the end bone), the middle joint on the side it is recorded on; chain (upper, lower, end), what hangs on the end goes with it. Returns the new matrices and how far short (m)"""
    U, L, E = (P + c for c in chain); s0, e0, w0 = M[U][:3, 3], M[L][:3, 3], M[E][:3, 3]; a, b = np.linalg.norm(e0 - s0), np.linalg.norm(w0 - e0); w = target[:3, 3].copy(); d = np.linalg.norm(w - root); short = 0.0
    top = (a + b) * .99985
    if d > top: short = d - top; w = root + (w - root) * top / d; d = top
    u = (w - root) / d; c = (a * a - b * b + d * d) / (2 * d); r = math.sqrt(max(a * a - c * c, 0.0)); u0 = (w0 - s0) / np.linalg.norm(w0 - s0); k = minrot(u0, u) @ ((e0 - s0) - u0 * ((e0 - s0) @ u0)); k -= u * (k @ u); k = k / (np.linalg.norm(k) + 1e-12); e = root + u * c + k * r
    Ra = minrot(e0 - s0, e - root); Rf = minrot(Ra @ (w0 - e0), w - e); O = {}
    m = M[U].copy(); m[:3, :3] = Ra @ m[:3, :3]; m[:3, 3] = root; O[U] = m; m = M[L].copy(); m[:3, :3] = Rf @ Ra @ m[:3, :3]; m[:3, 3] = e; O[L] = m
    T = target.copy(); T[:3, 3] = w; D = T @ np.linalg.inv(M[E]); return O, D, short


def ankle(g, t):
    """where the ankle goes when the foot tips by t degrees: + the heel up about the ball, - the toes up about the heel"""
    _, _, an, ba, ax, heel, _, _ = g; c = ba if t > 0 else heel; return c + FK.rot(ax, abs(t) if t > 0 else -abs(t)) @ (an - c)


def hang(M, side): return [b for b in M if b.startswith(P + side + "Hand")]


class Song:
    """the windows' recordings end to end, as one (a step may cross from one into the next)"""
    def __init__(s, srcs, dump):
        s.parts = sorted((p if hasattr(p, "fk") else FK.Span(str(p), str(dump)) for p in srcs), key=lambda S: S.frames[0]); s.F = np.concatenate([S.frames for S in s.parts]); assert (np.diff(s.F) == 1).all(), "the windows don't follow each other"
        s.n = len(s.F); s.at = [(S, i) for S in s.parts for i in range(len(S.frames))]; s.kp = {n: np.concatenate([np.asarray(S.Z["kp"][n], float) for S in s.parts]) for n in s.parts[0].Z["kp"]}
        s.move = {n: np.zeros((s.n, 3)) for n in s.kp}; s.foot = {(n, d): np.zeros((s.n, 3)) for n in s.kp for d in FOOT}; s.used = {n: np.zeros(s.n, bool) for n in s.kp}; s.log = []

    def fk(s, n, i): S, j = s.at[i]; return S.fk(n, j)

    def hips(s, n): return (s.kp[n][:, 8] + s.kp[n][:, 11]) / 2


def feet(p, q):
    """how far apart two feet are on the floor (heel to ball each)"""
    t = np.linspace(0, 1, 9)[:, None]; a = p[0][:2] + (p[1] - p[0])[:2] * t; b = q[0][:2] + (q[1] - q[0])[:2] * t; return float(np.linalg.norm(a[:, None] - b[None], axis=-1).min())


def stands(kp, side):
    """[(first, last)] frames a foot stands: the ball of it down and still (turning on it counts as standing)"""
    ball = (kp[:, FOOT[side][1]] + kp[:, FOOT[side][2]])[:, :2] / 2; v = np.r_[0, np.linalg.norm(np.diff(ball, axis=0), axis=1)]; still = (v < .010) & (kp[:, FOOT[side][1]:FOOT[side][2] + 1, 2].min(1) < .026); o = []; i = 0
    while i < len(still):
        if still[i]:
            j = i
            while j + 1 < len(still) and still[j + 1]: j += 1
            if j - i >= 3: o.append((i, j))
            i = j + 1
        else: i += 1
    m = []
    for a, b in o:
        if m and a - m[-1][1] <= 3 and np.linalg.norm(ball[a] - ball[m[-1][1]]) < .02: m[-1] = (m[-1][0], b)
        else: m.append((a, b))
    return m


def class_patterns(Q):
    """[(pattern, beat, lead, follow, frame of 1, frames a count)] of the class, from the plan of the song"""
    return [(it["name"], it["b0"], v["lead"]["dancer"], [x["follow"] for x in v["follows"] if x["b0"] <= it["b0"]][-1], it["t0"] * FPS, (it["t1"] - it["t0"]) / (it["b1"] - it["b0"]) * FPS) for v in Q["lanes"].values() for it in v["items"] if it["kind"] == "pattern"]


def crowd_patterns(Q, plans):
    """the same of the crowd's couples, from their plans (plan_g<g>.txt: "W05a: from beat 11: SP SP ...; from beat 121: ...")"""
    B = sorted({(i["b0"], i["t0"]) for v in Q["lanes"].values() for i in v["items"]}); T = lambda b: float(np.interp(b, [x[0] for x in B], [x[1] for x in B])); o = {}
    for p in plans:
        for row in Path(p).read_text().splitlines():
            if ": from beat " not in row: continue
            who, rest = row.split(": ", 1)
            for run_ in rest.split("; "):
                h, *q = run_.replace("from beat ", "").split(":"); b = int(h)
                for name in (q[0].split() if q else []):
                    n = Q["vocabulary"][name]["beats"]; o[who, b] = (name, b, "lead_" + who, "follow_" + who, T(b) * FPS, (T(b + n) - T(b)) / n * FPS); b += n
    return list(o.values())


def plan(W, pats, back):
    """every pattern danced here: his and her shift, and where each foot goes"""
    todo = []
    for name, b0, L, F, t1, bt in pats:
        if name not in SHAPE: continue
        c = 1 + (W.F - t1) / bt; end = max(SHAPE[name])
        if not (L in W.kp and F in W.kp and c[0] < end and c[-1] > .38): continue
        i = int(np.clip(np.searchsorted(c, .45), 0, W.n - 1))
        if np.linalg.norm((W.hips(L)[i] - W.hips(F)[i])[:2]) > 1.7: print("BACKSTEP not together:", name, b0, L, F, flush=True); continue      # (one of them has left already)
        todo.append((name, b0, L, F, c, end))
    for name, b0, L, F, c, end in todo:
        i0 = int(np.clip(np.searchsorted(c, .3), 0, W.n - 1)); hl, hf = W.hips(L), W.hips(F); u = (hf[i0] - hl[i0]) * [1, 1, 0]; u /= np.linalg.norm(u); left = np.array([-u[1], u[0], 0.0])
        leg = np.linalg.norm(W.kp[L][:, 8] - W.kp[L][:, 10], axis=1).max() / .826; B = back * leg; K = SHAPE[name]; g = PchipInterpolator(list(K), list(K.values())); f = lambda x: np.where((x > .38) & (x < end), g(np.clip(x, .38, end)), 0.0)
        smooth = lambda x: gaussian_filter1d(x, .09 * 20, mode="nearest"); lag = LAG * (1 - ss((c - 1.4) / .8)); hisB, herB = smooth(f(c)) * B, smooth(f(c - lag)) * B; on = (c > .2) & (c < end + .3); side = np.zeros(W.n)
        if name in ASIDE:
            s_ = gaussian_filter1d((hl - hl[i0]) @ left, 4, mode="nearest"); ce = ASIDE[name]; w = np.where(c < .4, c, np.where(c < ce, PchipInterpolator([.4, 1.35, 2.0, ce], [.4, .82, 1.78, ce])(np.clip(c, .4, ce)), c)); side = np.where(on, np.interp(w, c, s_) - s_, 0.0) * ss((c - .3) / .5)
        W.move[L] += np.outer(-hisB, u) + np.outer(side, left); W.move[F] += np.outer(-herB, u); W.used[L] |= on; W.used[F] |= on
        for n, body in ((L, hisB), (F, herB)):
            ST = {}
            for sd in FOOT:
                val = []
                for a, b in stands(W.kp[n], sd):
                    ca, cb = c[a], c[b]
                    if cb < .45 or ca > end or (ca < .55 and cb < 1.6) or (name == "SPF" and cb > 3.2): val.append([a, b, np.zeros(3)]); continue       # not in this pattern, or the foot he or she stands on before the step
                    at = np.interp(np.clip(ca + (.42 if ca < 1.6 else .35), .4, end), c, body); v = -at * u
                    if n == L:
                        v = v + np.interp(min(ca + .45, c[-1]), c, side) * left
                        if sd == "Left" and .6 < ca < 1.5: v = -(at + .03 * leg) * u; ank = W.kp[n][:, FOOT[sd][0]]; j = int(np.clip(np.searchsorted(c, .3), 0, W.n - 1)); v = v - .85 * float((ank[a] - ank[j]) @ left) * left * (name in ASIDE)       # straight back on 1
                    val.append([a, b, v])
                ST[sd] = val
            seg = lambda k, sd, i: (k[i, FOOT[sd][3]], (k[i, FOOT[sd][1]] + k[i, FOOT[sd][2]]) / 2)
            for x, sd in sorted(((x, sd) for sd in ST for x in ST[sd] if x[0] > 0 and .55 < c[x[0]] < end + .8), key=lambda t: t[0][0]):      # a foot that would land on or beside the other closer than recorded: more of the other's shift
                so = "Left" if sd == "Right" else "Right"; o = next((y for y in ST[so] if y[0] < x[0] <= y[1] + 5), None)
                if o is None: continue
                i = x[0]; p, q = seg(W.kp[n], sd, i), seg(W.kp[n], so, min(i, o[1])); far = feet(p, q); v0 = x[2]
                for w in np.arange(1, -.01, -.1):                       # (from the recorded place beside the other foot outwards, so it never changes sides)
                    v = v0 * (1 - w) + o[2] * w
                    if feet([y + v for y in p], [y + o[2] for y in q]) < min(far, .12) - .004: break
                    x[2] = v
            if n == F:                                                          # nor closer to his feet than recorded
                for sd in ST:
                    for x in ST[sd]:
                        if not .55 < c[x[0]] < end + .8: continue
                        for so in ST:
                            for o in HIS[so]:
                                i = max(x[0], o[0]); p, q = seg(W.kp[F], sd, i), seg(W.kp[L], so, i)
                                if i > min(x[1], o[1]) or feet(p, q) > .3: continue
                                lim = min(feet(p, q), .12) - .004; v0 = x[2]
                                for w in np.arange(1, -.01, -.1):
                                    v = v0 * (1 - w) + o[2] * w
                                    if feet([y + v for y in p], [y + o[2] for y in q]) < lim: break
                                    x[2] = v
            HIS = ST
            for sd in FOOT:
                path = np.zeros((W.n, 3)); last = np.zeros(3); le = None; z = W.kp[n][:, FOOT[sd][1]:FOOT[sd][2] + 1, 2].min(1)
                for a, b, v in ST[sd]:
                    if le is not None and a - le < 8 and np.linalg.norm(v - last) < .05: v = last             # (a foot that hardly leaves the floor keeps its place till its next real step)
                    if le is not None and a > le:
                        up = le + np.flatnonzero(z[le:a + 1] > .028); p, q = (up[0] - 1, up[-1] + 1) if len(up) >= 5 else (le, a); x = np.clip((np.arange(le, a + 1) - p) / (q - p), 0, 1); path[le:a + 1] = last + np.outer(ss(x), v - last); path[le:a + 1, 2] += .08 * np.linalg.norm(v - last) * np.sin(math.pi * x) ** 2
                    path[a:b + 1] = v; last, le = v, b
                if le is not None and le < W.n - 1: path[le:] = last * (1 - ss(np.arange(W.n - le) / 10.0))[:, None]
                W.foot[n, sd] += path
        W.log.append(dict(name=name, b0=b0, lead=L, follow=F, frames=[int(W.F[on][0]), int(W.F[on][-1])], back_cm=round(100 * B, 1)))
    return {(L, F) for _, _, L, F, _, _ in todo}


def gaps(W, a, sa, b, sb): return np.linalg.norm(W.kp[a][:, HO[sa]:HO[sa] + 21][:, [0, 5, 9, 13, 8, 12, 16]][:, :, None] - W.kp[b][:, HO[sb]:HO[sb] + 21][:, [0, 5, 9, 13, 8, 12, 16]][:, None], axis=-1).min((1, 2))


class Crowd(FK.Span):
    """one couple of the crowd in one window (renders/m5/animatic/poses/<window>_g<g>), on the class's skeleton of the same figure"""
    def __init__(s, npz, meta, names, sk):
        s.frames = [int(f) for f in npz["frames"]]; s.fi = {f: i for i, f in enumerate(s.frames)}; s.sk, D, kp = {}, {}, {}
        for n in names:
            m = meta["dancers"][n]; K = copy.copy(sk[m["person"]]); K.scale = dict(m["arm_scale"]); s.sk[n] = K; kp[n] = np.array(npz["kp_" + n], float); D[n] = dict(person=m["person"], bones=m["keyed"], loc=m["loc"], q=np.array(npz["q_" + n], float), l=np.array(npz["l_" + n], float), static={b: [None, x] for b, x in zip(m["static"], npz["s_" + n])}, mw=m["matrix_world"])
        s.Z = {"frames": s.frames, "dancers": D, "kp": kp}


class Floor(FK.Span):
    """a floor of the song's last part (config/m5_animatic.json end_replay): the main couple and the pair every clone copies"""
    def __init__(s, rec, sk):
        s.Z = pickle.load(open(rec, "rb")); s.frames = [int(f) for f in s.Z["frames"]]; s.fi = {f: i for i, f in enumerate(s.frames)}; s.sk = {}; f0 = sorted(s.Z["check"])[0]
        for n, e in s.Z["dancers"].items():
            K = copy.copy(sk[e["person"]]); K.scale = {P + a + b: float(np.linalg.norm(np.array(s.Z["check"][f0][n][P + a + b])[:3, 1])) for a in HO for b in ("Arm", "ForeArm")}; s.sk[n] = K


def floor_patterns(Q, S, freeze=5346):
    """the patterns of the last part for the couples of a floor: everybody dances the main couple's (one sequence for all)"""
    main = [p for p in class_patterns(Q) if p[2] == "lead1" and p[4] > 4400]; L = [n for n in S.Z["kp"] if "lead" in n]; F = [n for n in S.Z["kp"] if "follow" in n]; hip = lambda n: np.asarray(S.Z["kp"][n], float)[:, [8, 11]].mean(1)[:, :2]
    pair = {l: min(F, key=lambda f: float(np.median(np.linalg.norm(hip(l) - hip(f), axis=1)))) for l in L}; assert len(set(pair.values())) == len(L), pair; o = []
    for name, b0, _, _, t1, bt in main:
        for l, f in pair.items(): o.append(("SPF" if name == "SP" and t1 < freeze < t1 + 3 * bt else name, b0, l, f, t1, bt))
    return o


def run(srcs, dst, pats, back, dump, save=True):
    W = Song(srcs, dump); pairs = plan(W, pats, back); t0 = time.time(); rep = dict(patterns=W.log, short_mm={}, drop_cm={}); drop = {}
    names = [n for n in W.kp if W.used[n].any()]; FKM = {n: {} for n in names}; idx = {n: np.flatnonzero(maximum_filter1d((np.abs(W.move[n]).max(1) + np.abs(W.foot[n, "Left"]).max(1) + np.abs(W.foot[n, "Right"]).max(1) > 1e-6).astype(int), 3)) for n in names}
    for n in names:
        for i in idx[n]: FKM[n][i] = W.fk(n, i)
    # a foot in the air goes round the standing one
    for n in names:
        fl = {}
        for sd in FOOT:
            st = np.zeros(W.n, bool)
            for a, b in stands(W.kp[n], sd): st[a:b + 1] = True
            fl[sd] = gaussian_filter1d(minimum_filter1d((~st).astype(float), 5), 1.2) * ~st
        for _ in range(14):
            most = 0.0
            for sd, so in (("Left", "Right"), ("Right", "Left")):
                push = np.zeros((W.n, 3)); t = np.linspace(0, 1, 9)[:, None]
                for i in idx[n]:
                    if fl[sd][i] < .02: continue
                    k = W.kp[n][i]; e = [(k[FOOT[x][3]], (k[FOOT[x][1]] + k[FOOT[x][2]]) / 2) for x in (sd, so)]; p, q = (a + (b - a) * t for a, b in e); far = np.linalg.norm((p[:, None] - q[None])[..., :2], axis=-1).min(); p = p + W.foot[n, sd][i]; q = q + W.foot[n, so][i]; D = np.linalg.norm((p[:, None] - q[None])[..., :2], axis=-1); lim = min(far, .11)
                    if D.min() < lim - .003:
                        x, y = np.unravel_index(D.argmin(), D.shape); v = (p[x] - q[y]) * [1, 1, 0]; rec = (e[0][0] + e[0][1] - e[1][0] - e[1][1]) / 2 * [1, 1, 0]; v = v / (np.linalg.norm(v) + 1e-9) + .5 * rec / (np.linalg.norm(rec) + 1e-9); push[i] = v / (np.linalg.norm(v) + 1e-9) * (lim - D.min()); most = max(most, lim - D.min())
                W.foot[n, sd] += gaussian_filter1d(push, 2.0, axis=0) * 1.3 * fl[sd][:, None]
            if most < .004: break
    # a leg that wouldn't reach: the heel comes up (a foot behind) or the toes (one in front), then the hips go down; a foot in the air comes along instead
    pitch = {}
    for n in names:
        need = np.zeros(W.n)
        for sd in FOOT:
            th = np.zeros(W.n); st = np.zeros(W.n, bool)
            for a, b in stands(W.kp[n], sd): st[a:b + 1] = True
            g = {}
            for i in idx[n]:
                M = FKM[n][i]; hp, kn, an, ba = (M[P + sd + b][:3, 3] for b in ("UpLeg", "Leg", "Foot", "ToeBase")); top = max((np.linalg.norm(kn - hp) + np.linalg.norm(an - kn)) * LEG, np.linalg.norm(an - hp)); fw = (ba - an) * [1, 1, 0]; fw /= np.linalg.norm(fw); ax = np.cross([0, 0, 1.0], fw); h = hp + W.move[n][i]; heel = an - .05 * fw; heel[2] = 0; f = W.foot[n, sd][i]
                g[i] = (top, h, an, ba, ax, heel, f, 1 if (h - an - f) @ fw > 0 else -1)
                if np.linalg.norm(h - an - f) > top:
                    for t in np.arange(1, 36 if g[i][7] > 0 else 17, 1.0):
                        th[i] = t * g[i][7]
                        if np.linalg.norm(h - f - ankle(g[i], th[i])) <= top: break
            pos, neg = (gaussian_filter1d(maximum_filter1d(np.maximum(x, 0), 7), 2.0) for x in (th, -th)); th = np.where(pos > neg, pos, -neg); pitch[n, sd] = th
            pull = np.zeros((W.n, 3))
            for i in idx[n]:
                top, h, *_, f, _ = g[i]; q = ankle(g[i], th[i]) + f; hor = np.linalg.norm((h - q)[:2]); dz = h[2] - q[2]
                if hor * hor + dz * dz <= top * top: continue
                if not st[i]: r = math.sqrt(max(top * top - dz * dz, 0)); pull[i, :2] = (h - q)[:2] * (1 - r / hor)
            pull = gaussian_filter1d(pull, 1.5, axis=0) * 1.2 * (gaussian_filter1d(minimum_filter1d((~st).astype(float), 7), 1.5) * ~st)[:, None]; W.foot[n, sd] += pull
            for i in idx[n]:
                top, h, *_, f, _ = g[i]; q = ankle(g[i], th[i]) + f + pull[i]; hor = np.linalg.norm((h - q)[:2]); dz = h[2] - q[2]
                if hor * hor + dz * dz > top * top: need[i] = max(need[i], dz - math.sqrt(max(top * top - hor * hor, 0)))
        d = np.minimum(need, .045); d = gaussian_filter1d(maximum_filter1d(d, 13), 2.5); drop[n] = d; rep["drop_cm"][n] = round(100 * float(d.max()), 1); W.move[n][:, 2] -= d
    # joined hands: one shift for both; free ones with their own body
    hand = {(n, sd): W.move[n].copy() for n in names for sd in HO}; share = {}
    for L, F in pairs:
        for sl in HO:
            for sf in HO:
                gp = gaps(W, L, sl, F, sf); w = gaussian_filter1d(1 - ss((gp - .045) / .06), 3.0)
                if w.max() < .05: continue
                near = w > share.get((L, sl), np.zeros(W.n)); both = .5 * (W.move[L] + W.move[F]); both[:, 2] = 0
                share[L, sl] = np.maximum(share.get((L, sl), 0), w)
                for n, sd in ((L, sl), (F, sf)): hand[n, sd] = np.where(near[:, None], W.move[n] * (1 - w[:, None]) + both * w[:, None], hand[n, sd])
        # an arm that wouldn't reach: the pair of hands goes toward its shoulder, half the lack at a time
        for _ in range(12):
            worst = 0.0
            for (n, m) in ((L, F), (F, L)):
                for sd in HO:
                    lack = np.zeros((W.n, 3))
                    for i in idx[n]:
                        M = FKM[n][i]; sh, el, wr = (M[P + sd + b][:3, 3] for b in ("Arm", "ForeArm", "Hand")); a, b = np.linalg.norm(el - sh), np.linalg.norm(wr - el); have = np.linalg.norm(wr - sh); top = max(have + .002, math.sqrt(a * a + b * b - 2 * a * b * math.cos(math.radians(ELBOW)))); v = sh + W.move[n][i] - wr - hand[n, sd][i]; d = np.linalg.norm(v)
                        if d > top: lack[i] = v / d * (d - top)
                    q = np.linalg.norm(lack, axis=1).max(); worst = max(worst, q)
                    if q > 5e-4:
                        lk = gaussian_filter1d(lack, 1.5, axis=0) * 1.1; hand[n, sd] += lk
                        for so in HO:
                            w = 1 - ss((gaps(W, n, sd, m, so) - .045) / .06); hand[m, so] += lk * w[:, None]
            if worst < 1e-3: break
        rep["short_mm"][f"{L}|{F}"] = round(1000 * worst, 1)
    # the pose
    for n in names:
        for i in idx[n]:
            S, i_ = W.at[i]; Z = S.Z; e = Z["dancers"][n]; B = {b: k for k, b in enumerate(e["bones"])}; R0 = S.sk[n].rest[S.sk[n].i[P + "Hips"]][:3, :3]; M = dict(FKM[n][i]); mv = W.move[n][i]; k = W.kp[n][i].copy(); N = {b: m.copy() for b, m in M.items()}
            for m in N.values(): m[:3, 3] += mv
            e["l"][i_, e["loc"].index(P + "Hips")] = np.asarray(e["l"][i_, e["loc"].index(P + "Hips")], float) + R0.T @ mv
            k[:24] += mv
            for sd in FOOT:
                T = M[P + sd + "Foot"].copy(); an, ba = T[:3, 3].copy(), M[P + sd + "ToeBase"][:3, 3]; t = pitch[n, sd][i]
                if abs(t) > .05:
                    fw = (ba - an) * [1, 1, 0]; fw /= np.linalg.norm(fw); ax = np.cross([0, 0, 1.0], fw); heel = an - .05 * fw; heel[2] = 0; c = ba if t > 0 else heel; R = FK.rot(ax, t); T[:3, :3] = R @ T[:3, :3]; T[:3, 3] = c + R @ (an - c)
                T[:3, 3] += W.foot[n, sd][i]; O, D, sh = limb(M, (sd + "UpLeg", sd + "Leg", sd + "Foot"), M[P + sd + "UpLeg"][:3, 3] + mv, T); N.update(O)
                for b in M:
                    if b.startswith(P + sd + "Foot"): N[b] = D @ M[b]
                    if b.startswith(P + sd + "Toe"):
                        N[b] = D @ M[b]
                        if t > .05: N[b] = N[b].copy(); N[b][:3, :3] = M[b][:3, :3]
                k[{"Left": 12, "Right": 9}[sd]] = N[P + sd + "Leg"][:3, 3]
                for j in FOOT[sd]:
                    X = D if t <= .05 or j not in FOOT[sd][1:3] else N[P + sd + "ToeBase"] @ np.linalg.inv(M[P + sd + "ToeBase"]); k[j] = (X @ np.r_[W.kp[n][i, j], 1])[:3]
                rep["leg_short_mm"] = max(rep.get("leg_short_mm", 0), round(1000 * sh, 1))
            for sd in HO:
                T = M[P + sd + "Hand"].copy(); T[:3, 3] += hand[n, sd][i]; O, D, sh = limb(M, (sd + "Arm", sd + "ForeArm", sd + "Hand"), M[P + sd + "Arm"][:3, 3] + mv, T); N.update(O)
                for b in hang(M, sd): N[b] = D @ M[b]
            for b in [P + sd + x for sd in HO for x in ("UpLeg", "Leg", "Foot", "ToeBase", "Arm", "ForeArm", "Hand")]:
                if b in B: e["q"][i_, B[b]] = S.local_q(n, N, b)[0]
            Z["kp"][n][i_] = S.arm_hand_kp(n, S.fk(n, i_), k)
        for S in W.parts:
            q = S.Z["dancers"][n]["q"]
            for j in range(q.shape[1]):
                for i in range(1, len(q)):
                    if q[i - 1, j] @ q[i, j] < 0: q[i, j] = -q[i, j]
    if not save: return W, rep
    for S, src in zip(W.parts, sorted(srcs, key=lambda p: pickle.load(open(p, "rb"))["frames"][0])):
        Z = S.Z; assert Z["frames"][0] == pickle.load(open(src, "rb"))["frames"][0]; o = dst / Path(src).parent.name
        for f_, per in Z["check"].items():
            for n in per: M = S.fk(n, S.fi[int(f_)]); per[n] = {b: [list(map(float, r)) for r in M[b]] for b in per[n]}
        Z["made"] = time.strftime("%Y-%m-%d %H:%M:%S"); Z["backstep"] = dict(back=back, lag=LAG, source=str(src)); os.makedirs(o); pickle.dump(Z, open(o / "rec15.pkl", "wb"))
        J = dict(np.load(Path(src).parent / "joints.npz", allow_pickle=True)); J.update({"kp_" + n: np.asarray(v, np.float32) for n, v in Z["kp"].items()}); np.savez_compressed(o / "joints.npz", **J)
    json.dump(rep, open(dst / "backstep.json", "w"), indent=1); print("BACKSTEP", len(W.log), "patterns, legs short", rep.get("leg_short_mm"), "mm, arms", max(rep["short_mm"].values(), default=0), "mm, hips lowered at most", max(rep["drop_cm"].values(), default=0), "cm,", round(time.time() - t0), "s", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("dst"); ap.add_argument("--windows"); ap.add_argument("--floors", action="store_true", help="the floors of the song's last part (end_replay); the source: a class replay to take the figures' skeletons from"); ap.add_argument("--crowd", help="the source holds the crowd's poses (<window>_g<g>.npz); this: a class replay to take the figures' skeletons from"); ap.add_argument("--back", type=float, default=.19); ap.add_argument("--dump", default=str(ROOT / "renders/m3/dance/skeletons_r42.npz")); a = ap.parse_args(); Q = json.load(open(ROOT / "config/m5_sequence.json"))
    W_ = a.windows.split(",") if a.windows else sorted(os.listdir(a.src)); 
    if a.floors:
        A = json.loads((ROOT / "config/m5_animatic.json").read_text())["end_replay"]["floors"]; C = FK.Span(str(next(Path(a.src).glob("*/rec15.pkl"))), a.dump); SK = {e["person"]: C.sk[n] for n, e in C.Z["dancers"].items()}
        for k, v in A.items():
            S = Floor(ROOT / v["rec"], SK); off = max(float(np.abs(S.arm_hand_kp(n, S.fk(n, 40), np.asarray(S.Z["kp"][n][40], float)) - np.asarray(S.Z["kp"][n][40], float)).max()) for n in S.Z["kp"]); pats = floor_patterns(Q, S); W, rep = run([S], None, pats, a.back, None, save=False); o = Path(a.dst) / k; os.makedirs(o)
            for f_, per in S.Z["check"].items():
                for n in per: M = S.fk(n, S.fi[int(f_)]); per[n] = {b: [list(map(float, r)) for r in M[b]] for b in per[n]}
            S.Z["backstep"] = dict(back=a.back, lag=LAG, source=v["rec"], patterns=W.log); pickle.dump(S.Z, open(o / "rec15.pkl", "wb")); np.savez_compressed(o / "joints_rec.npz", frames=np.array(S.frames), **{"kp_" + n: np.asarray(x, np.float32) for n, x in S.Z["kp"].items()}); json.dump(rep, open(o / "backstep.json", "w"), indent=1)
            print("BACKSTEP floor", k, sorted({(p[2], p[3]) for p in pats}), "skeletons off", round(1000 * off, 3), "mm, legs short", rep.get("leg_short_mm"), "mm, hips lowered", max(rep["drop_cm"].values()), "cm", flush=True)
        sys.exit()
    if not a.crowd: run([Path(a.src) / w / "rec15.pkl" for w in W_ if (Path(a.src) / w / "rec15.pkl").exists()], Path(a.dst), class_patterns(Q), a.back, a.dump); sys.exit()
    C = FK.Span(str(next(Path(a.crowd).glob("*/rec15.pkl"))), a.dump); SK = {e["person"]: C.sk[n] for n, e in C.Z["dancers"].items()}; pats = crowd_patterns(Q, (ROOT / "renders/m5/crowd_solved/groups").glob("*/plan_g*.txt")); src, dst = Path(a.src), Path(a.dst); dst.mkdir(parents=True); T0 = time.time(); worst = [0, 0, 0]; off = 0; N = 0
    G = {}
    for j in sorted(src.glob("*_g*.json")): G.setdefault(j.stem.rsplit("_g", 1)[1], []).append((json.loads(j.read_text()), dict(np.load(j.with_suffix(".npz"))), j.stem))
    for g, wins in sorted(G.items()):
        wins.sort(key=lambda w: w[1]["frames"][0])
        for who in sorted({n[5:] for m, _, _ in wins for n in m["dancers"] if n.startswith("lead_")}):
            names = ["lead_" + who, "follow_" + who]; chain = []
            for m, z, stem in wins + [(None, None, None)]:
                ok = m is not None and all(n in m["dancers"] and "kp_" + n in z for n in names)
                if chain and (not ok or z["frames"][0] != chain[-1][1]["frames"][-1] + 1):
                    P_ = [Crowd(z_, m_, names, SK) for m_, z_, _ in chain]
                    for S in P_:
                        for n in names: off = max(off, float(np.abs(S.arm_hand_kp(n, S.fk(n, 7), S.Z["kp"][n][7]) - S.Z["kp"][n][7]).max()))
                    W, rep = run(P_, None, [p for p in pats if p[2] == names[0]], a.back, None, save=False); N += len(W.log); worst = [max(worst[0], rep.get("leg_short_mm", 0)), max([worst[1], *rep["short_mm"].values()]), max([worst[2], *rep["drop_cm"].values()])]
                    for S, (m_, z_, _) in zip(P_, chain):
                        for n in names: e = S.Z["dancers"][n]; z_["q_" + n], z_["l_" + n], z_["kp_" + n] = (np.asarray(x, np.float32) for x in (e["q"], e["l"], S.Z["kp"][n]))
                    chain = []
                if ok: chain.append((m, z, stem))
        for m, z, stem in wins: m["backstep"] = dict(back=a.back, lag=LAG, source=str(src / stem)); np.savez_compressed(dst / f"{stem}.npz", **z); (dst / f"{stem}.json").write_text(json.dumps(m))
    print(f"BACKSTEP crowd: {N} patterns, skeletons off the recording at most {1000 * off:.3f} mm, legs short {worst[0]} mm, arms {worst[1]} mm, hips lowered at most {worst[2]} cm, {time.time() - T0:.0f} s", flush=True)
