"""Round 12 (decisions 175): m11/swivelfix11.py with out= for the folder, wrist17, the turned entry from rig_table11, and turnedfrom= (see its block). Round 11 (decisions 173, job 1): a swivel chain's thumb and fingertip faults fixed, nothing else changed. At each given key (turn angle)
her thumb's pose is changed, one angle at a time (10 to 40 degrees each way) then in pairs (15 and 30), to the smallest change after which
the key and its two half way poses pass the absolute checks (sandwich.py) and are at most 2.8 mm deep by the quick measure; at each given
half way pose a key goes in (the rig-played midpoint, her finger opened where it sandwiches (m3/fixup.py), seated along his palm's normal).
Then the whole chain is measured under decisions 173: every key, every half way pose and every 0.01 of u (u = turn / 420, played as the rig
plays a chain: her Hand bone's 4x4 between the keys round it, the turn slerped, her wrist joint straight); depth at most 3 mm; never
sandwiched, never over, a way out; parted from his palm by at most 8 mm for at most 6 frames at a time (frames by the rig's own turn on
H4I, m10/swivelwrist10.py's mapping); each key and half keeps its reach range (the slants of her forearm at which her wrist is inside the palms
limits).
  .venv/bin/python scratch/m3_dance/grip2/m11/swivelfix11.py <swivel json> <couple> [thumbs=.. halves=a:b,..] [auto] [out folder in m11: swivel]"""
import os as _os; _os.environ.setdefault("OMP_NUM_THREADS", "2"); _os.environ.setdefault("MKL_NUM_THREADS", "2"); import torch as _torch; _torch.set_num_threads(2)          # (decisions 182: two threads a worker)
import sys, time, os, shutil, itertools, math; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "m4")); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "m3")); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "m10"))
import json
_a0 = list(sys.argv); M12 = Path(__file__).resolve().parent; ROOT = M12.parents[3]; CP = Path(_a0[1]).resolve(); COUPLE = _a0[2]
import re
OUTN = next((a.split("=", 1)[1] for a in _a0 if a.startswith("out=")), None)          # (the output folder is named by out= only, never by a positional word)
assert OUTN and re.fullmatch(r"swivel[a-z0-9_]*", OUTN) and OUTN not in ("auto", "wide", "turnedthumb", "nobend", "faskin", "recheck"), f"out= must name a swivel folder in m12, got {OUTN}"
THUMBS = [float(x) for x in next((a.split("=")[1] for a in _a0 if a.startswith("thumbs=")), "").split(",") if x]
AUTO = "auto" in _a0
UPTO = float(next((a.split("=")[1] for a in _a0 if a.startswith("upto=")), 1e9)); FROM_ = float(next((a.split("=")[1] for a in _a0 if a.startswith("fromdeg=")), -1.0))          # (upto=195: auto fixes only the poses up to that turn, the stretch the rig holds the table through (coordinator, 2026-12-04); fromdeg=: only from that turn on)          # (auto: the keys and half way poses to fix taken from the chain's own records: a key or half that breaks an absolute rule or is past 3 mm)
HALVES = [tuple(float(y) for y in x.split(":")) for x in next((a.split("=")[1] for a in _a0 if a.startswith("halves=")), "").split(",") if x]
import wrist17 as W
RELA, NLA, TLA = W.rest_axes(COUPLE)
import batch as B
from batch import *
from angle import mesh_mem, check_mem
from pose import sdist
from scipy.spatial.transform import Rotation as Rn, Slerp
import fixup; fixup.check = check_mem
from fixup import fix
OUTP = M12 / OUTN; assert OUTP.resolve().parent == M12.resolve(), OUTP; OUTP.mkdir(exist_ok=True); t0 = time.time()          # (the output folder checked: inside m12, named by out=)
JJ = json.loads((M12.parent / "m3/jobs.json").read_text()); l, f = COUPLE.split("__")
i_ = next(i for i, j in enumerate(JJ) if j["pairing"] == [l, f] and j["pair"] == "main" and j["hold"] == "I" and j["tension"] == "stretch"); H = build(JJ[i_])
C = json.loads(CP.read_text()); NAME = C["name"]; sy = -1.0 if H.L.side == "Left" else 1.0; axis = np.array([0.0, sy, 0.0]); iF, iL = np.arange(len(H.F.ti)), np.arange(len(H.L.ti))
q0 = load(json.loads((ROOT / C["from"]).read_text())["pose"])
kq = [q0] + [load(k["pose"]) for k in C["keys"]]; th = [0.0] + [k["turn_deg"] for k in C["keys"]]; labels = [f"{t:g} deg" for t in th]
def fast(q):
    with torch.no_grad():
        VL, VF, ML, MF = H.hands(q); dF, _ = sdist(H.F, VF, iF, H.L, VL); dL, _ = sdist(H.L, VL, iL, H.F, VF)
    dF, dL = dF.numpy(), dL.numpy(); return max(float(-dF.min()), float(-dL.min()), 0.0) * 1000, float(H.F.ar[np.abs(dF) <= 0.001].sum() * 1e4), float(max(dF.min(), 0.0)) * 1000
def mats(q):
    with torch.no_grad():
        _, _, ML, MF = H.hands(dict(q, tilt=0))
    return ML, MF
def rel_of(q): ML, MF = mats(q); return np.linalg.inv(ML[H.L.side + "Hand"].numpy()) @ MF[H.F.side + "Hand"].numpy()
def wrist_pt(q): ML, MF = mats(q); return 100.0 * MF[H.F.side + "Hand"][:3, 3].numpy()
def between(a, b, u):
    q = {n: (v + (b[n] - v) * u) if torch.is_tensor(v) else v for n, v in a.items()}; RL, RF = H.base(0.0, float(a["pitch"]))
    Ra, Rb = rel_of(a)[:3, :3], rel_of(b)[:3, :3]; R = Slerp([0, 1], Rn.from_matrix(np.stack([Ra, Rb])))([u]).as_matrix()[0]
    q["rot"] = T_(Rn.from_matrix(RL @ R @ RF.T).as_rotvec() * 180 / np.pi); Pa, Pb = wrist_pt(a), wrist_pt(b); q["k"] = q["k"] + T_(Pa + (Pb - Pa) * u - wrist_pt(q)); return q
HOLD = float(next((a.split("=")[1] for a in _a0 if a.startswith("hold=")), 195.0))          # (decisions 178: the turn to which the table holds and decisions 173 apply in full)
def trio_ok(a, q, b):
    for x in ([q] + ([between(a, q, 0.5)] if a is not None else []) + ([between(q, b, 0.5)] if b is not None else [])):
        d, tc, g = fast(x)
        if d > 2.8 or (g > 8.0 and CUR_T["T"] <= HOLD): return False, d
        if not check_mem(H, x)[0]["ok"]: return False, d
    return True, 0.0
TURNEDFROM = float(next((a.split("=")[1] for a in _a0 if a.startswith("turnedfrom=")), -1))          # (turnedfrom=180: the keys from that turn on are built again from the couple's round 8 turned-round entry (rig_table11 tuck_turned, her thumb as posed there), turned about his palm's normal through the middle of her palm, her fingers bent back in the crossings as the swivel's own, each seated along his palm's normal)
TONEW = float(next((a.split("=")[1] for a in _a0 if a.startswith("to=")), 420.0)); STEPNEW = float(next((a.split("=")[1] for a in _a0 if a.startswith("step=")), 7.5))
def palm_pt(q): ML, MF = mats(q); return 50.0 * (MF[H.F.side + "Hand"][:3, 3].numpy() + MF[H.F.side + "HandMiddle1"][:3, 3].numpy())
def with_turn(q, R):
    P = palm_pt(q); RL, RF = H.base(0.0, float(q["pitch"])); Rw = RL @ R; q = dict(q); q["rot"] = T_(Rn.from_matrix(Rw @ RF.T).as_rotvec() * 180 / np.pi); q["k"] = q["k"] + T_(P - palm_pt(q)); return q
if TURNEDFROM >= 0:
    _R11 = json.loads((M12.parent / "rig_table11.json").read_text()); _tt = _R11["pairs"][l][f]["pairs"]["main"]["tuck_turned"]; qt = load(_tt["pose"])
    _nb = np.asarray(C["swivel"]["axis_in_his_hand_bone"], float); _nb /= np.linalg.norm(_nb); _P = np.asarray(json.loads((ROOT / C["from"]).read_text())["her_hand_in_his_hand_bone"])[:3, :3]
    _Rt = rel_of(qt)[:3, :3]; _qq = Rn.from_matrix(_Rt @ _P.T).as_quat(); T0 = math.degrees(2 * math.atan2(float(np.dot(_qq[:3], _nb)), _qq[3])) % 360.0
    _CR = [tuple(x) for x in C["swivel"].get("crossings_deg", [])]; _BEND = float(C["swivel"].get("bend_deg", 25.0))
    def _wc(t_):
        t_ = t_ % 360.0; w_ = 0.0
        for a_, b_ in _CR:
            if a_ <= t_ <= b_: return 1.0
            dd = min(abs(t_ - a_), abs(t_ - b_)); w_ = max(w_, 1.0 - dd / 15.0 if dd < 15.0 else 0.0)
        return w_
    def _bent(q, w_):
        q = dict(q)
        for nm in ("FIndex", "FMiddle", "FRing", "FPinky"):
            a_ = q[nm].clone(); tg = T_([-_BEND, 0.0, 0.0, float(a_[3])]); q[nm] = a_ + (tg - a_) * w_
        return q
    def _seat(q):
        best_ = None
        for nu in np.arange(-8.0, 8.01, 0.5):
            qq = dict(q); qq["k"] = q["k"] + T_(axis * nu / 10.0); d, tc, g = fast(qq); sc = (d > 1.7, g > 0.05, round(g, 1), abs(nu))
            if best_ is None or sc < best_[0]: best_ = (sc, qq, round(float(nu), 1))
        return best_[1], best_[2]
    keep_ = [i for i, t_ in enumerate(th) if t_ < TURNEDFROM - 1e-6]; kq = [kq[i] for i in keep_]; th = [th[i] for i in keep_]; labels = [labels[i] for i in keep_]; built = []
    BLENDFROM = float(next((a.split("=")[1] for a in _a0 if a.startswith("blendfrom=")), TURNEDFROM))          # (blendfrom=150: the kept keys from that turn on are blended toward the turned-round entry turned to their angle, all of it by TURNEDFROM, each seated)
    for i, t_ in enumerate(th):
        if BLENDFROM <= t_ < TURNEDFROM and TURNEDFROM > BLENDFROM:
            w2 = (t_ - BLENDFROM) / (TURNEDFROM - BLENDFROM); Rb = Rn.from_rotvec(_nb * math.radians(t_ - T0)).as_matrix() @ _Rt; qb = with_turn(qt, Rb)
            qm = {n_: (v_ + (qb[n_] - v_) * w2) if torch.is_tensor(v_) else v_ for n_, v_ in kq[i].items()}; Rm = Slerp([0, 1], Rn.from_matrix(np.stack([rel_of(kq[i])[:3, :3], Rb])))([w2]).as_matrix()[0]
            Pm = palm_pt(kq[i]) + (palm_pt(qb) - palm_pt(kq[i])) * w2; qm = with_turn(qm, Rm); qm["k"] = qm["k"] + T_(Pm - palm_pt(qm)); qm, nu = _seat(qm); kq[i] = qm; built.append((t_, nu, f"blend {w2:.2f}"))
    for T in np.arange(TURNEDFROM, TONEW + 1e-6, STEPNEW):
        R = Rn.from_rotvec(_nb * math.radians(float(T) - T0)).as_matrix() @ _Rt; q = with_turn(qt, R); w_ = 0.0 if "nobend" in _a0 else _wc(float(T))          # (nobend: her fingers as the turned-round entry has them throughout)
        if w_ > 0: q = _bent(q, w_)
        q, nu = _seat(q); kq.append(q); th.append(float(T)); labels.append(f"{float(T):g} deg"); built.append((float(T), nu, round(w_, 2)))
    TURNED_KEYS = [float(T) for T in np.arange(TURNEDFROM, TONEW + 1e-6, STEPNEW)] + [t_ for t_ in th if BLENDFROM <= t_ < TURNEDFROM]
    print("TB", NAME, f"turned-round entry at {T0:.1f} deg of turn; keys from {TURNEDFROM:g} to {TONEW:g} built from it (turn, seat mm, crossing weight): {built}", flush=True)
else:
    TURNED_KEYS = []; T0 = None
# ---- frames by the rig's own turn on each of the couple's tucks (forearm= files; else the mapped tuck, H4I's or a stand-in), as m10/swivelwrist10.py
_RR = next((a.split("=", 1)[1] for a in _a0 if a.startswith("reachrows=")), None)          # (round 17: reachrows=<reach file> tucks=<k1;k2>: frames by the rig's own turn_deg in that file (out/reach_QG0.json), not the old forearm file)
nb = np.asarray(C["swivel"]["axis_in_his_hand_bone"]); P = np.asarray(json.loads((ROOT / C["from"]).read_text())["her_hand_in_his_hand_bone"])[:3, :3]          # (round 21: always, so faskin with reachrows= can read the reach range too)
def _turns(rows_):
    turns = []; prev = None; acc = 0.0
    for r in rows_:
        Rd = np.asarray(r["her_hand_in_his_hand_bone"])[:3, :3] @ P.T; qq = Rn.from_matrix(Rd).as_quat(); a = math.degrees(2 * math.atan2(np.dot(qq[:3], nb), qq[3]))
        if r["count"] < 3.4: turns.append(None); continue
        acc = a if prev is None else acc + ((a - prev + 180.0) % 360.0 - 180.0); prev = a; turns.append(acc)
    base_ = next(t for t in turns if t is not None); sgn = 1 if (max(x for x in turns if x is not None) - base_) >= 0 else -1; return [None if t is None else (t - base_) * sgn for t in turns]
if not _RR: TKEYS = W.ALLT.get(COUPLE) or [W.tuck_of(COUPLE)]; TT = {k: (W.FA[k]["rows"], _turns(W.FA[k]["rows"])) for k in TKEYS}
if _RR:
    _RQ = json.loads((ROOT / _RR).read_text()); TKEYS = next(a.split("=", 1)[1] for a in _a0 if a.startswith("tucks=")).split(";")
    _TK = next((a.split("=", 1)[1] for a in _a0 if a.startswith("turnkey=")), "turn_deg")          # (round 18: turnkey=turn_body_deg: frames by her shoulders' yaw)
    TT = {k: (_RQ[k]["rows"], [r[_TK] if (r.get(_TK) is not None and r.get("handoff_u") is None) else None for r in _RQ[k]["rows"]]) for k in TKEYS}
rows, tt = TT[TKEYS[0]]
def frame_for(T, key=None):
    rows_, tt_ = TT[key or TKEYS[0]]
    for i, t in enumerate(tt_):
        if t is not None and t >= T - 1e-6: return rows_[i]
    return rows_[-1]
def frames_all(T): return [frame_for(T, k) for k in TKEYS]
import faskin17 as FS
FASKIN = "faskin" in _a0          # (faskin: her hand skinned with her forearm's share on her forearm, placed as the forearm file gives it at the frame where the rig's turn reaches the pose's angle, in every check and in the measure)
if FASKIN: FS.install(H, W, RELA, NLA, TLA)
CUR_T = {"T": 0.0}
def at_T(T): CUR_T["T"] = float(T); FS.CUR["row"] = frame_for(T) if FASKIN else None
LIFTFROM = float(next((a.split("=")[1] for a in _a0 if a.startswith("liftfrom=")), -1))          # (liftfrom=195: past that turn the table lets go and the parting is her hand lifting off his palm: each key from there is moved off along his palm's normal by LIFTMAX cm eased in over LRAMP degrees (smoothstep), turning on as the chain turns; nothing seats it)
LIFTMAX = float(next((a.split("=")[1] for a in _a0 if a.startswith("liftmax=")), 3.0)); LRAMP = float(next((a.split("=")[1] for a in _a0 if a.startswith("lramp=")), 45.0)); LNOTES = []
if LIFTFROM >= 0:
    jt = [i for i, t_ in enumerate(th) if t_ > LIFTFROM]
    if jt:
        qa = dict(kq[jt[0]]); gp = []
        for sg in (1.0, -1.0):
            qq = dict(qa); qq["k"] = qa["k"] + T_(axis * sg * 0.5); gp.append((fast(qq)[2], sg))
        LSG = max(gp)[1]
        for i in jt:
            x = min(1.0, (th[i] - LIFTFROM) / LRAMP); e = x * x * (3 - 2 * x); kq[i] = dict(kq[i]); kq[i]["k"] = kq[i]["k"] + T_(axis * LSG * LIFTMAX * e); LNOTES.append((th[i], round(LIFTMAX * e, 2)))
        print("LF", NAME, f"lifted off past {LIFTFROM:g} deg along his palm's normal (sign {LSG:+g}): {LNOTES[:6]} ...", flush=True)
notes = []; SAMPLE_T = []
if LNOTES: notes.append(f"liftfrom {LIFTFROM:g}: the keys past it lifted off his palm along his palm's normal, smoothstep over {LRAMP:g} degrees to {LIFTMAX:g} cm (turn, cm): {LNOTES}")
if AUTO:
    recs = {x["npz"]: x for x in C["keys"] + C["between"] + [v for v in C["ends"].values() if isinstance(v, dict)]}; o_ = C["order"]
    for j_, (k_, lab_, n_) in enumerate(o_):
        if n_ not in recs: continue
        r_ = recs[n_]; bad_ = ((not r_["absolute_ok"]) or r_["deepest_mm"] > 3.0 or r_["gap_mm"] > 8.0) and FROM_ <= float(r_["turn_deg"]) <= UPTO
        if not bad_ or j_ == 0 or j_ == len(o_) - 1: continue
        if k_ == "key": THUMBS.append(float(r_["turn_deg"]))
        else: HALVES.append((float(recs[o_[j_ - 1][2]]["turn_deg"]), float(recs[o_[j_ + 1][2]]["turn_deg"])))
    _runs = [tuple(int(v) for v in f_[1].replace("frames ", "").split("-")) for f_ in C.get("failing11", []) if f_[0] == "parted run"]          # (a parted run longer than 6 frames: a key at each of its apart samples, seated onto his palm)
    if "recheck" in _a0:          # (recheck: the keys and the 0.01 samples to fix are found again now, by the quick measure and sandwich.py at every tuck's frame (faskin), not from the chain's own records)
        THUMBS = []
        for i_, T_k in enumerate(th):
            if i_ == 0 or not (FROM_ <= T_k <= UPTO): continue
            bad_k = False
            for k_ in (TKEYS if FASKIN else [None]):
                FS.CUR["row"] = frame_for(T_k, k_) if FASKIN else None; d, tc, g = fast(kq[i_])
                if d > 2.8 or (g > 8.0 and T_k <= HOLD) or not check_mem(H, kq[i_])[0]["ok"]: bad_k = True; break
            if bad_k: THUMBS.append(T_k)
        HALVES = []; RS_ = []; _rigT = []
        for _fp in (next((a.split("=", 1)[1] for a in _a0 if a.startswith("rigframes=")), "") or "").split(","):          # (with rigframes: the rig's own frames' turn angles are probed too, so a frame that falls between my samples is fixed where it fails)
            if _fp: _rigT += [float(r_["turn_deg"]) / th[-1] for r_ in json.loads((ROOT / _fp).read_text())["rows"] if r_.get("turn_deg") is not None and 0 <= r_["turn_deg"] <= th[-1]]
        for uu in sorted(set([round(float(x) / th[-1], 5) for x in np.arange(0.0, th[-1] + 1e-6, 1.0)])):          # (every 1 degree; the rig's frames are not probed as such (decisions 179))
            T_s = float(uu) * th[-1]
            if not (FROM_ <= T_s <= UPTO) or any(abs(T_s - x) < 1e-6 for x in th): continue
            j_ = max(j for j in range(len(th) - 1) if th[j] <= T_s); qs = between(kq[j_], kq[j_ + 1], (T_s - th[j_]) / (th[j_ + 1] - th[j_]))
            for k_ in (TKEYS if FASKIN else [None]):
                FS.CUR["row"] = frame_for(T_s, k_) if FASKIN else None; d, tc, g = fast(qs)
                if d > 2.8 or (g > 8.0 and T_s <= HOLD) or not check_mem(H, qs)[0]["ok"]: RS_.append(round(T_s, 2)); break
        C["samples"] = []; SAMPLE_T0 = RS_
    else: SAMPLE_T0 = []
    SAMPLE_T = sorted(set(SAMPLE_T0 + [float(x["turn_deg"]) for x in C.get("samples", []) if not x.get("ok11", True) and FROM_ <= float(x["turn_deg"]) <= UPTO] + [float(x["turn_deg"]) for x in C.get("samples", []) if x.get("gap_mm", 0) > 0 and any(a_ <= x["frame"] <= b_ for a_, b_ in _runs) and FROM_ <= float(x["turn_deg"]) <= UPTO]))          # (a round 11 chain's own failing 0.01 samples)
    for T in TURNED_KEYS:          # (keys built here have no records: each checked now (quick measure past 2.8 mm or apart over 8 mm, or sandwich.py))
        i = th.index(T); at_T(T); d, tc, g = fast(kq[i])
        if (d > 2.8 or g > 8.0 or not check_mem(H, kq[i])[0]["ok"]) and FROM_ <= T <= UPTO: THUMBS.append(T)
    if TURNED_KEYS: notes.append(f"turnedfrom: the turned-round entry sits at {T0:.1f} degrees of turn; keys from {TURNEDFROM:g} to {TONEW:g} built from it")
    notes.append(f"auto: thumbs at {THUMBS}, keys at the halves {HALVES}, keys at the failing samples {SAMPLE_T}")
def thumb_cands(wide):
    cands = [[0.0] * 5]
    for ti in range(5):
        for m in ((10.0, 20.0, 30.0, 40.0, 50.0, 60.0) if wide else (10.0, 20.0, 30.0, 40.0)):
            for s_ in (1, -1): dv = [0.0] * 5; dv[ti] = s_ * m; cands.append(dv)
    for (i1, i2) in itertools.combinations(range(5), 2):
        for m1, m2 in itertools.product(((-45.0, -30.0, -15.0, 15.0, 30.0, 45.0) if wide else (-30.0, -15.0, 15.0, 30.0)), repeat=2): dv = [0.0] * 5; dv[i1] = m1; dv[i2] = m2; cands.append(dv)
    return cands
SEATS = (0.0, 0.5, -0.5, 1.0, -1.0, 2.0, -2.0, 3.0, -3.0, 4.0, -4.0)          # (mm along his palm's normal: + toward him)
def fix_key(i, wide):
    """her thumb's pose (one angle, then pairs) and a seat along his palm's normal, the smallest change after which the key and its halves pass"""
    a = kq[i - 1] if i > 0 else None; b = kq[i + 1] if i + 1 < len(kq) else None; base = kq[i]; at_T(th[i])
    for nu in SEATS:          # (seated only, first)
        q = dict(base); q["k"] = base["k"] + T_(axis * nu / 10.0)
        if trio_ok(a, q, b)[0]: return [0.0] * 5, nu, q
    global LAST_DV
    if TURNED is not None:          # (the turned end's own thumb (rig_table10 tuck_turned, round 8), first as it is, then with the turned entry's place, half and whole)
        dvt = (TURNED["FThumb"] - base["FThumb"]).tolist(); dk = TURNED["k"] - base["k"]
        for wk in (0.0, 0.5, 1.0):
            for nu in (0.0, 1.0, -1.0, 2.0, -2.0, 3.0):
                q = dict(base); q["FThumb"] = TURNED["FThumb"].clone(); q["k"] = base["k"] + dk * wk + T_(axis * nu / 10.0)
                if trio_ok(a, q, b)[0]: return [round(x, 1) for x in dvt] + [f"turned thumb, moved {wk:g} of the way to the turned entry's place"], nu, q
    for nu in (0.0, 1.0, -1.0, 2.0, -2.0):
        for dv in ([LAST_DV] if LAST_DV else []) + thumb_cands(wide):          # (the change that cleared the key before is tried first)
            q = dict(base); q["FThumb"] = base["FThumb"] + T_(dv); q["k"] = base["k"] + T_(axis * nu / 10.0)
            if trio_ok(a, q, b)[0]: LAST_DV = list(dv); return dv, nu, q
    return None
LAST_DV = None
TURNED = None
if "turnedthumb" in _a0:          # (turnedthumb: try the couple's tuck_turned thumb (rig_table10) first at every key it fixes)
    _R10 = json.loads((M12.parent / "rig_table11.json").read_text()); _tt = _R10["pairs"][l][f]["pairs"]["main"].get("tuck_turned")
    if _tt: TURNED = load(_tt["pose"])
WIDE = "wide" in _a0
for T in THUMBS:          # (her thumb's pose at a key, and a seat)
    i = th.index(T); r_ = fix_key(i, WIDE)
    if r_: kq[i] = r_[2]; notes.append(f"key {T:g}: her thumb changed {r_[0]} degrees, seated {r_[1]} mm; the key and its halves pass")
    else: notes.append(f"key {T:g}: no thumb change (singles to {60 if WIDE else 40}, pairs to {45 if WIDE else 30} degrees) with a seat to 2 mm clears it")
    print("T1", NAME, notes[-1], round(time.time() - t0), "s", flush=True)
def half_bad(a, b, T=None):
    if T is not None: at_T(T)
    x = between(a, b, 0.5); d, tc, g = fast(x)
    return d > 2.8 or (g > 8.0 and CUR_T["T"] <= HOLD) or not check_mem(H, x)[0]["ok"]
if AUTO:          # (the halves: only those still failing once the keys are fixed)
    HALVES = [(th[i], th[i + 1]) for i in range(len(kq) - 1) if FROM_ <= (th[i] + th[i + 1]) / 2 <= UPTO and half_bad(kq[i], kq[i + 1], (th[i] + th[i + 1]) / 2)]; notes.append(f"auto: halves still failing after the keys: {HALVES}")
for (A_, B_) in HALVES:          # (a key at a half way pose: the played midpoint, her finger opened where it sandwiches, seated along his palm's normal; then her thumb if that is not enough)
    i = th.index(A_); assert th[i + 1] == B_; at_T((A_ + B_) / 2); qh = between(kq[i], kq[i + 1], 0.5); qf = fix(H, qh)[0]; best = None
    for nu in np.arange(-6.0, 6.01, 0.5):
        qq = dict(qf); qq["k"] = qf["k"] + T_(axis * nu / 10.0); ok, d = trio_ok(kq[i], qq, kq[i + 1]); dd, tc, g = fast(qq); sc = (not ok, g > 0.05, g, abs(nu))
        if best is None or sc < best[0]: best = (sc, qq, round(float(nu), 1), ok)
    kq.insert(i + 1, best[1]); th.insert(i + 1, (A_ + B_) / 2); labels.insert(i + 1, f"{(A_ + B_) / 2:g} deg"); msg = f"key added at {(A_ + B_) / 2:g}: her finger opened where it sandwiched, seated {best[2]} mm; key and halves {'pass' if best[3] else 'still FAIL'}"
    if not best[3]:
        r_ = fix_key(i + 1, WIDE)
        if r_: kq[i + 1] = r_[2]; msg += f"; then her thumb changed {r_[0]} degrees, seated {r_[1]} mm more: pass"
        else: msg += "; no thumb change clears it"
    notes.append(msg); print("T2", NAME, notes[-1], round(time.time() - t0), "s", flush=True)
for T in (SAMPLE_T if AUTO else []):          # (a key at a failing 0.01 sample: the played pose there, her finger opened where it sandwiches, seated; then her thumb if that is not enough)
    if any(abs(T - x) < 0.3 for x in th): continue
    i = max(j for j in range(len(th) - 1) if th[j] < T); at_T(T); tt_ = (T - th[i]) / (th[i + 1] - th[i]); qh = between(kq[i], kq[i + 1], tt_); qf = fix(H, qh)[0]; best = None
    for nu in np.arange(-6.0, 6.01, 0.5):
        qq = dict(qf); qq["k"] = qf["k"] + T_(axis * nu / 10.0); ok, d = trio_ok(kq[i], qq, kq[i + 1]); dd, tc, g = fast(qq); sc = (not ok, g > 0.05, g, abs(nu))
        if best is None or sc < best[0]: best = (sc, qq, round(float(nu), 1), ok)
    kq.insert(i + 1, best[1]); th.insert(i + 1, round(T, 2)); labels.insert(i + 1, f"{T:g} deg"); msg = f"key added at the failing sample {T:g}: her finger opened where it sandwiched, seated {best[2]} mm; key and halves {'pass' if best[3] else 'still FAIL'}"
    if not best[3]:
        r_ = fix_key(i + 1, WIDE)
        if r_: kq[i + 1] = r_[2]; msg += f"; then her thumb changed {r_[0]} degrees, seated {r_[1]} mm more: pass"
        else: msg += "; no thumb change clears it"
    notes.append(msg); print("T3", NAME, notes[-1], round(time.time() - t0), "s", flush=True)
def reach_range(Hh):
    RL0, _ = H.base(0.0, float(q0["pitch"])); nbb = nb / np.linalg.norm(nb); e1 = np.cross(nbb, [1.0, 0, 0]); e1 = e1 if np.linalg.norm(e1) > 0.1 else np.cross(nbb, [0, 0, 1.0]); e1 /= np.linalg.norm(e1); e2 = np.cross(nbb, e1); LP = W.limits(1.0); ok = {}
    for sl in range(0, 91, 10):
        good = []
        for az in range(0, 360, 15):
            a = math.cos(math.radians(sl)) * nbb + math.sin(math.radians(sl)) * (math.cos(math.radians(az)) * e1 + math.sin(math.radians(az)) * e2)
            for s_ in (1.0, -1.0):
                y = a * s_; x = np.cross(y, [0, 0, 1.0]) if abs(y[2]) < 0.9 else np.cross(y, [1.0, 0, 0]); x /= np.linalg.norm(x); z = np.cross(x, y)
                fw, dw, ang, _ = W.reading(Hh, np.stack([x, y, z], 1), RELA, NLA, TLA)
                if W.over(fw, dw, LP) <= 0.0: good.append(az if s_ > 0 else az + 360)
        ok[str(sl)] = good
    return ok
def full(q, keep, T):          # (with faskin: measured against every one of the couple's tucks at the frame where that tuck's turn reaches T; the worst kept and reported)
    worst = None
    for k_ in (TKEYS if FASKIN else [None]):
        FS.CUR["row"] = frame_for(T, k_) if FASKIN else None; z_ = mesh_mem(H, q, TILT); m_ = CM.measure(z_, H.L.side, H.F.side, None, False); d_ = max(m_["hers"]["deepest_mm"], m_["his"]["deepest_mm"]); sc_ = (bool(m_["sandwich"]["ok"]), -d_, -max(m_["hers"]["nearest_mm"], 0.0))
        if worst is None or sc_ < worst[0]: worst = (sc_, z_, m_, k_)
    _, z, m, WK = worst; np.savez(keep, **z); sc = m["sandwich"]; d = max(m["hers"]["deepest_mm"], m["his"]["deepest_mm"]); row = frame_for(T, WK) if WK else frame_for(T)
    if "forearm_rot" in row: fw, dw, ang, _ = W.reading(rel_of(q)[:3, :3], row["forearm_rot"], RELA, NLA, TLA); ov = W.over(fw, dw, W.limits(row["table"].get("palms"))); rr = reach_range(rel_of(q)[:3, :3])
    else: fw = dw = ov = float("nan"); rr = {"(read from her shoulder by reachread17)": []}          # (reachrows: the wrist is read from her shoulder by m17/reachread17.py, not here)
    return {"npz": os.path.basename(keep), "worst_tuck": WK, "turn_deg": round(T, 2), "frame": row["frame"], "touching_cm2": m["hers"]["area_1mm_cm2"], "gap_mm": round(max(m["hers"]["nearest_mm"], 0.0), 2), "deepest_mm": d,
            "deepest_at": m["hers"]["deepest_at"] if m["hers"]["deepest_mm"] >= m["his"]["deepest_mm"] else m["his"]["deepest_at"], "sandwiches": sc["sandwiches"][:2], "index_on_her_back_cm2": sc["his_index_on_her_back_cm2"], "way_out_mm": sc["mouth_minus_her_finger_mm"],
            "absolute_ok": bool(sc["ok"]), "wrist_h4i": {"flex_ext_deg": round(fw, 1), "dev_deg": round(dw, 1), "past_limit_deg": round(ov, 1)}, "reach": {"forearm_slants_inside_limits": rr}, "reach_fraction": round(sum(len(v) for v in rr.values()) / (len(rr) * 48), 3)}
quat = lambda R_: [round(float(v), 5) for v in np.roll(Rn.from_matrix(R_).as_quat(), 1)]
def entry(q):
    ML, MF = mats(q); Rel = np.linalg.inv(ML[H.L.side + "Hand"].numpy()) @ MF[H.F.side + "Hand"].numpy(); joints = {}
    for kk, Pp in (("L", H.L), ("F", H.F)):
        for b_, R_ in finger_basis(Pp, {f_: q[kk + f_].numpy() for f_ in FING}, False).items(): joints[("his:" if kk == "L" else "hers:") + b_] = {"quat_wxyz": quat(R_)}
    return {"her_hand_in_his_hand_bone": np.round(Rel, 5).tolist(), "joints": joints, "pose": rel(q)}
if "screen" in _a0:          # (round 15, screen: the quick verdict only, at every key and half against every tuck (the quick measure past SCR mm, apart over 8 mm to 195, or sandwich.py), to pick a smoothing before the full measure; writes <name>.screen.json, nothing else)
    SCR = float(next((a.split("=", 1)[1] for a in _a0 if a.startswith("scr=")), 2.5)); bad_ = []; worst_ = 0.0
    for j in range(len(kq)):
        for (qq, T_s, lab_) in ([(kq[j], th[j], "key")] + ([(between(kq[j], kq[j + 1], 0.5), (th[j] + th[j + 1]) / 2, "half")] if j + 1 < len(kq) else [])):
            for k_ in (TKEYS if FASKIN else [None]):
                FS.CUR["row"] = frame_for(T_s, k_) if FASKIN else None; d, tc, g = fast(qq); worst_ = max(worst_, d) if T_s <= HOLD else worst_
                cm_ = check_mem(H, qq)[0]
                if (d > SCR and T_s <= HOLD) or (g > 8.0 and T_s <= HOLD) or not cm_["ok"]: bad_.append((lab_, round(float(T_s), 1), round(float(d), 2), round(float(g), 1), bool(cm_["ok"]), str(k_))); break
    (OUTP / f"{NAME}.screen.json").write_text(json.dumps({"bad": bad_, "deepest_quick_to_hold_mm": round(worst_, 2), "scr_mm": SCR}))
    print("SCR", NAME, len(bad_), "bad; deepest (quick, to 195)", round(worst_, 2), bad_[:20], round(time.time() - t0), "s", flush=True); sys.exit(0)
PART = next((a.split("=", 1)[1] for a in _a0 if a.startswith("part=")), None); MERGE = int(next((a.split("=", 1)[1] for a in _a0 if a.startswith("mergeparts=")), 0))          # (round 15: part=i/n measures only its share (keys and their halves by key index, samples by degree) and writes <name>.part<i>.json; mergeparts=n reads the n parts and finishes as one run; neither sweeps old npz)
PI_, PN_ = (int(PART.split("/")[0]), int(PART.split("/")[1])) if PART else (0, 1)
for f_ in ([] if (PART or MERGE) else OUTP.glob(f"{NAME}__*.npz")):
    A2 = ROOT / "archive/m3_grip2_round17/superseded" / OUTN; A2.mkdir(parents=True, exist_ok=True); shutil.move(str(f_), str(A2 / f_.name))
order = []; okeys = []; betw = []; N = len(kq) - 1; KEYR = {}
PB_ = [int(x) for x in next((a.split("=", 1)[1] for a in _a0 if a.startswith("pb=")), "").split(",") if x]          # (pb=0,79,158,262,421: the parts' boundaries by key index (= degree for 1-degree chains), for parts of even cost: the touching turn to 195 measures about twice as slowly as the parting)
def _mine(i_, n_all):
    if PB_: return PB_[PI_] <= i_ < (PB_[PI_ + 1] if PI_ + 1 < len(PB_) - 1 else 10 ** 9)
    return (i_ * PN_) // n_all == PI_
for j in (range(N + 1) if not MERGE else []):
    if not _mine(j, N + 1): continue
    r = full(kq[j], str(OUTP / f"{NAME}__k{j:02d}.npz"), th[j]); order.append(("key", labels[j], r))
    if 0 < j: okeys.append(dict(at=labels[j], pos=float(j), u=round(th[j] / th[-1], 5), **entry(kq[j]), **r))
    KEYR[j] = r
    if j < N: rb = full(between(kq[j], kq[j + 1], 0.5), str(OUTP / f"{NAME}__h{j + 1:02d}.npz"), (th[j] + th[j + 1]) / 2); betw.append(dict(between=f"{labels[j]} and {labels[j + 1]}", **rb)); order.append(("half", f"{labels[j]} and {labels[j + 1]}", rb))
samples = []; _DEG = list(np.arange(0.0, th[-1] + 1e-6, 1.0))
for i, T in (enumerate(_DEG) if not MERGE else []):          # (decisions 179: the swivel sampled every 1 degree of turn)
    if not _mine(i, len(_DEG)): continue
    u = float(T) / th[-1]; T = float(T); j = max(0, min(N - 1, int(np.searchsorted(th, T, side="right")) - 1)); t = 0.0 if th[j + 1] == th[j] else min(max((T - th[j]) / (th[j + 1] - th[j]), 0.0), 1.0)
    jk = next((jj for jj in range(N + 1) if abs(th[jj] - T) < 1e-6), None)
    if jk is not None and jk in KEYR: r = {kk: vv for kk, vv in KEYR[jk].items()}; r["same_as_key"] = True          # (a sample that is a key (keys at every degree): the key's own measure, not measured twice)
    else: r = full(between(kq[j], kq[j + 1], t), str(OUTP / f"{NAME}__s{i:03d}.npz"), T)
    r.pop("reach", None); r["u"] = round(float(u), 4); samples.append(r)
if PART:
    (OUTP / f"{NAME}.part{PI_}.json").write_text(json.dumps({"order": order, "okeys": okeys, "betw": betw, "samples": samples}, default=lambda o: o.item() if hasattr(o, "item") else str(o))); print("P", NAME, PART, len(order), len(samples), round(time.time() - t0), "s", flush=True); sys.exit(0)
if MERGE:
    for pi in range(MERGE):
        P_ = json.loads((OUTP / f"{NAME}.part{pi}.json").read_text()); order += [tuple(x) for x in P_["order"]]; okeys += P_["okeys"]; betw += P_["betw"]; samples += P_["samples"]
    samples.sort(key=lambda r_: r_["turn_deg"])
RIGF = next((a.split("=", 1)[1] for a in _a0 if a.startswith("rigframes=")), None)          # (rigframes=<the rig's swivel_frames tables>: a pose at every one of the rig's frames' turn angles too, measured as the samples are; they join the samples' verdict)
RIGROWS = []
if RIGF:
    _tseen = set()
    for _fp in RIGF.split(","):
        for _r in json.loads((ROOT / _fp).read_text())["rows"]:
            T = _r.get("turn_deg")
            if T is None or not (0.0 <= T <= th[-1]) or round(T, 1) in _tseen: continue
            _tseen.add(round(T, 1)); j = max(0, min(N - 1, int(np.searchsorted(th, T, side="right")) - 1)); t = 0.0 if th[j + 1] == th[j] else min(max((T - th[j]) / (th[j + 1] - th[j]), 0.0), 1.0)
            r = full(between(kq[j], kq[j + 1], t), str(OUTP / f"{NAME}__f{len(RIGROWS):03d}.npz"), T); r.pop("reach"); r["u"] = round(T / th[-1], 4); r["rig_frame"] = _r["frame"]; r["rig_table"] = _fp.split("/")[-1]; RIGROWS.append(r)
    print("RF", NAME, len(RIGROWS), "poses at the rig's frames", round(time.time() - t0), "s", flush=True)
samples = sorted(samples + RIGROWS, key=lambda r_: (r_["turn_deg"], r_.get("rig_frame") is not None))
def flags(seq, label_of):
    run_f, last_frame0 = 0, None; out = []
    parted_frames = []
    for x in seq:
        parted = x["gap_mm"] > 0.0
        x["depth_ok"] = x["deepest_mm"] <= 3.0; x["part_ok"] = (not parted) or x["gap_mm"] <= 8.0 or float(x.get("turn_deg", 0.0)) > HOLD          # (decisions 178: to HOLD (195) parted by up to 8 mm (over 6 mm for at most 6 frames: the runs below); past it the hands are parting: no touch, no gap rule)
        x["ok11"] = bool(x["absolute_ok"] and x["depth_ok"] and x["part_ok"])
        x["why"] = ", ".join(w for w, cnd in (("sandwiched: " + "; ".join(x["sandwiches"][:1]), bool(x["sandwiches"])), (f"index on her back {x['index_on_her_back_cm2']} cm2", x["index_on_her_back_cm2"] > 0.2), (f"way out {x['way_out_mm']} mm", x["way_out_mm"] < 5.0), (f"{x['deepest_mm']:.2f} mm", not x["depth_ok"]), (f"parted {x['gap_mm']} mm", not x["part_ok"])) if cnd)
    return seq
seqo = [r for k, lab, r in order]; flags(seqo, None); flags(samples, None)
# parted for at most 6 frames at a time, by the 0.01 samples' frames
runs = []; start = None
for s_ in samples:
    far = s_["gap_mm"] > 6.0 and float(s_["turn_deg"]) <= HOLD          # (decisions 178: standing off up to 6 mm is allowed for as long as it needs; over 6 mm (to 8) for at most 6 frames; only to HOLD)
    if far and start is None: start = s_["frame"]
    if not far and start is not None: runs.append((start, prevf)); start = None
    prevf = s_["frame"]
if start is not None: runs.append((start, prevf))
long_runs = [(a, b) for a, b in runs if b - a + 1 > 6]
_byn = {r["npz"]: r for r in seqo}
for x in okeys + betw: x.update({kk: _byn[x["npz"]][kk] for kk in ("depth_ok", "part_ok", "ok11", "why")})
fails = [(k, lab, r["why"]) for k, lab, r in order if not r["ok11"]] + [("sample", f"u {s_['u']} ({s_['turn_deg']} deg, frame {s_['frame']})", s_["why"]) for s_ in samples if not s_["ok11"]] + [("parted run", f"frames {a}-{b}", f"{b - a + 1} frames apart") for a, b in long_runs]
out = dict({k: v for k, v in C.items() if k not in ("keys", "between", "order", "ends", "ok8", "failing8", "totals8", "samples")}, round13={"hold_deg": HOLD, "skin": "her forearm's share skinned on her forearm as the forearm file places it at the pose's frame" if FASKIN else "rigid: her forearm's share rides her hand bone", "from": str(CP.relative_to(ROOT)), "fixes": notes, "rules": "decisions 173: depth 3 mm; parted from his palm by up to 8 mm for up to 6 frames; never sandwiched, never over, a way out"},
           keys=okeys, between=betw, samples=samples, order=[[k, lab, r["npz"]] for k, lab, r in order], ends={"start": order[0][2], "end": order[-1][2]}, npz_dir=str(OUTP.relative_to(ROOT)), parted_runs_frames=runs, ok11=not fails, failing11=fails,
           totals11={"poses": len(order), "samples": len(samples), "absolute_failures": sum(1 for r in seqo if not r["absolute_ok"]) + sum(1 for s_ in samples if not s_["absolute_ok"]), "depth_over_3mm": sum(1 for r in seqo if r["deepest_mm"] > 3.0) + sum(1 for s_ in samples if s_["deepest_mm"] > 3.0),
                     "deepest_mm": max([r["deepest_mm"] for r in seqo] + [s_["deepest_mm"] for s_ in samples]), "longest_parted_run_frames": max([b - a + 1 for a, b in runs] + [0]), "max_gap_mm": max([r["gap_mm"] for r in seqo] + [s_["gap_mm"] for s_ in samples]), "failing": len(fails), "failing_poses_to_195_deg": sum(1 for k, lab, r in order if not r["ok11"] and r["turn_deg"] <= 195.0), "failing_samples_to_195_deg": sum(1 for s_ in samples if not s_["ok11"] and s_["turn_deg"] <= 195.0)}, seconds=round(time.time() - t0))
(OUTP / f"{NAME}.json").write_text(json.dumps(out, default=lambda o: o.item() if hasattr(o, "item") else str(o))); print("T", NAME, "ok11" if out["ok11"] else "FAIL", out["totals11"], fails[:8], out["seconds"], "s", flush=True)
