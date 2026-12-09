"""Round 23: her hand's seat AND her elbow chosen together, frame by frame, so that the elbow is free of injury (scripts/m5/joints.py) and
inside the palms' limits at every frame AND can travel continuously (seatpath23 alone only asks that some free elbow exist each frame:
consecutive frames' free elbows can lie 30 cm apart, inside then outside). States: the resting seats within a corridor about a seat path
(psi within cpsi degrees, palm's middle within cpalm cm of the path's seat at that frame) x her elbow on its circle (reach17 candidates
every 5 degrees). A state whose elbow injures or is past the palms costs 1e4; the elbow out to her right is paid wout per cm short of
outtarget; her hand's seat moves as seatpath23 (at most rate degrees and palm cm a frame); the elbow's world step costs 0.05 per square cm
and 1e3 per square cm over estep. Writes m23/seatelbow23_<rows>_<beat><tag>.json (per frame: seat, elbow in his hand's frame and the
world, out, free), and a path json for palm20 holdpath.
  .venv/bin/python scratch/m3_dance/grip2/m23/seatelbow23.py <rows> <beat> path=<seatpath or handpath json> [c0=] [c1=] [start=<seat>] [cpsi=22.5] [cpalm=3] [estep=6] [tag=]"""
import os as _os; _os.environ.setdefault("OMP_NUM_THREADS", "2")
import sys, json, re
from pathlib import Path
import numpy as np
M23 = Path(__file__).resolve().parent; M20 = M23.parent / "m20"; ROOT = M23.parents[3]; sys.path.insert(0, str(M20)); sys.path.insert(0, str(M23))
_a = list(sys.argv); QN, BEAT = _a[1], _a[2]; opt = lambda k, d=None: next((x.split("=", 1)[1] for x in _a if x.startswith(k + "=")), d)
import wrist17 as W, reach17 as RH, gridsum20 as GS
from jointfree23 import JF
OUT = M23 / f"seatelbow23_{QN}_{BEAT}{opt('tag', '')}.json"; assert OUT.parent == M23
SEATS = json.loads((M23 / "seats23.json").read_text()); ps = lambda k: (SEATS[k]["psi"] - 360.0 if SEATS[k]["psi"] > 180 else SEATS[k]["psi"]); pcm = lambda k: np.asarray(SEATS[k]["palm_middle_in_his_hand_m"], float) * 100.0
PTH = {x["frame"]: x["seat"] for x in json.loads((ROOT / opt("path")).read_text())["path"]} if opt("path") else None
WRAP = float(opt("wrap")) if opt("wrap") else None          # (round 25, wrap=deg: psi unwrapped below wrap (a seat at +150 is -210), for a one-way counterclockwise path)
def psu(k): p_ = float(SEATS[k]["psi"]); p_ = p_ - 360.0 if p_ > 180 else p_; return (p_ - 360.0 if p_ > WRAP else p_) if WRAP is not None else p_
REF = sorted((float(x.split(":")[0]), float(x.split(":")[1])) for x in opt("psiref").split(",")) if opt("psiref") else None          # (psiref=count:psi,..: a reference for her hand's angle, piecewise linear by count (unwrapped))
def ref(c): return float(np.interp(c, [x[0] for x in REF], [x[1] for x in REF]))
SEATS_ = json.loads((M23 / "seats23.json").read_text())
if opt("seats"): SEATS = json.loads((ROOT / opt("seats")).read_text())
RELA, NLA, TLA = W.rest_axes("lead2__follow3"); jf = JF(QN); Q = GS.qrows(QN)[f"lead2/follow3 at {BEAT}"]
c0 = float(opt("c0", min(r["count"] for r in Q["rows"] if PTH is None or r["frame"] in PTH))); c1 = float(opt("c1", max(r["count"] for r in Q["rows"] if PTH is None or r["frame"] in PTH)))
ROWS = [r for r in Q["rows"] if c0 - 1e-6 <= r["count"] <= c1 + 1e-6 and (PTH is None or r["frame"] in PTH) and jf.has(r["frame"])]
CPSI, CPALM, ESTEP, WOUT, OT, RATE, PALM = float(opt("cpsi", 22.5)), float(opt("cpalm", 3)), float(opt("estep", 6)), float(opt("wout", 2)), float(opt("outtarget", 8)), float(opt("rate", 20)), float(opt("palm", 3))
def du(a, b): d = abs(a - b) % 360.0; return min(d, 360.0 - d)
SWWIN = tuple(float(x) for x in opt("swwin").split(":")) if opt("swwin") else None; SWOV = float(opt("swov", 0.3)); TB0 = float(opt("tb0", 0.0)); CPHI = float(opt("cphi", 60.0))
CPW = tuple(float(x) for x in opt("cpsiwin").split(":")) if opt("cpsiwin") else None
RGEO = "rategeo" in _a          # (round 26, rategeo: her hand's turn between frames as the angle between the two orientations (any family), not the difference of psi)
def _rot_of(k): return np.asarray(SEATS[k]["her_hand_in_his_hand_bone"], float)[:3, :3]
FR, ST = [], []          # (per frame: list of states (seat, elbow world cm, elbow in his (turned) hand, out, ok, his turn))
TURNS = [float(x) for x in opt("histurns", "0").split(",")]; TURNS2 = [float(x) for x in opt("histurns2", "0").split(",")]; TW0, TW1 = (float(x) for x in opt("turnwin", "99:99").split(":")); TSTEP = float(opt("turnstep", 15.0))          # (round 25, histurns=deg,..: his hand may also turn about his forearm (through his wrist) by these, within turnwin=c0:c1 counts; his arm joint-checked with his elbow free to re-place)
import joints as JJ
_Zh = np.load(ROOT / f"scratch/m3_dance/r42/rx/{Q['window'].split('/')[-1]}/joints.npz"); _FH = [int(x) for x in _Zh["frames"]]
def his_ok(k_, Th_, hk_):
    S0, E0, W0 = k_[5], k_[6], k_[7]; a_ = np.linalg.norm(E0 - S0); b_ = np.linalg.norm(W0 - E0); dd = W0 - S0; L_ = np.linalg.norm(dd); uu = dd / L_
    x_ = (a_ * a_ - b_ * b_ + L_ * L_) / (2 * L_); rr = np.sqrt(max(a_ * a_ - x_ * x_, 0.0)); v1 = np.cross(uu, [0.0, 0.0, 1.0]); v1 = v1 / np.linalg.norm(v1); v2 = np.cross(uu, v1)
    for ang in range(0, 360, 10):
        E2 = S0 + uu * x_ + rr * (np.cos(np.radians(ang)) * v1 + np.sin(np.radians(ang)) * v2)
        if not JJ.tiers(JJ.arm_frame("Left", Th_, S0, E2, W0, hk_[0], hk_[1], hk_[2]), "him")["injury"]: return True
    return False
import pickle          # (round 26, save=/load=<name>: the enumerated states pickled in m23/cache/, so a re-run with other costs skips the enumeration)
_LD = (M23 / "cache" / opt("load")) if opt("load") else None
if _LD is not None: FR, ST = pickle.loads(_LD.read_bytes()); ROWS = [r for r in ROWS if r["frame"] in FR]; print("loaded", _LD.name, len(FR), "frames", flush=True)
for r in (ROWS if _LD is None else []):
    f = r["frame"]; c = PTH[f] if PTH is not None else None; R0_, t0_, T = jf.world(f); S_w = R0_ @ np.asarray(r["her_shoulder_in_his_hand"], float) + t0_; rt = T[:, 2]; sts = []
    kh = np.asarray(_Zh["kp_lead2"][_FH.index(f)], float); wh = kh[7]; axh = (kh[7] - kh[6]) / np.linalg.norm(kh[7] - kh[6]); Thh, _ = JJ.thorax(kh[2], kh[5], kh[1], kh[8], kh[11])
    pnh = np.cross(kh[29] - kh[24], kh[41] - kh[24]); pnh = pnh / np.linalg.norm(pnh); pcmh = 0.5 * (kh[24] + kh[33])
    inw = TW0 - 1e-6 <= r["count"] <= TW1 + 1e-6
    for th, th2 in ([(a_, b_) for a_ in TURNS for b_ in TURNS2] if inw else [(0.0, 0.0)]):
        Ra = JJ._rot(axh, th); pa = Ra @ (pcmh - wh) + wh; Rb = JJ._rot(Ra @ pnh, th2); Rr = Rb @ Ra; cR = Rb @ (wh - Ra @ wh - pa) + pa          # (his hand about his forearm through his wrist, then in his palm's plane about its middle)
        R_, t_ = Rr @ R0_, Rr @ t0_ + cR; S_h = R_.T @ (S_w - t_)
        hok = True if (th == 0.0 and th2 == 0.0) else his_ok(kh, Thh, [Rr @ kh[24 + j] + cR for j in (5, 9, 17)])
        th = (th, th2)
        for k in SEATS:
            if c is not None and (du(ps(k), ps(c)) > CPSI + 1e-6 or np.linalg.norm(pcm(k) - pcm(c)) > CPALM + 1e-6): continue
            if SWWIN is not None:          # (round 26: the swivel family (keys "SW|..") inside swwin, about her body's turn (swivel_phi ~ turn_body_deg - tb0, within cphi); the palm family outside it, about psiref)
                cc_ = r["count"]; isw = k.startswith("SW|")
                if isw:
                    if not (SWWIN[0] - SWOV - 1e-6 <= cc_ <= SWWIN[1] + SWOV + 1e-6): continue
                    d_ = abs(((SEATS[k]["swivel_phi"] - (float(r.get("turn_body_deg") or 0.0) - TB0)) + 180.0) % 360.0 - 180.0)
                    if d_ > CPHI + 1e-6: continue
                else:
                    if SWWIN[0] + SWOV + 1e-6 < cc_ < SWWIN[1] - SWOV - 1e-6: continue
                    if REF is not None and abs(psu(k) - ref(cc_)) > (CPW[2] if (CPW is not None and CPW[0] - 1e-6 <= cc_ <= CPW[1] + 1e-6) else CPSI) + 1e-6: continue          # (cpsiwin=c0:c1:deg: a wider palm corridor over those counts)
            elif c is None and abs(psu(k) - ref(r["count"])) > CPSI + 1e-6: continue          # (no centre path: the corridor about psiref)
            M = np.asarray(SEATS[k]["her_hand_in_his_hand_bone"], float); Wr = R_ @ M[:3, 3] + t_; u = (Wr - S_w) / np.linalg.norm(Wr - S_w)
            I_, Mi_, L_ = (R_ @ (M[:3, :3] @ jf.kn[BEAT][j] + M[:3, 3]) + t_ for j in (1, 2, 3))
            for cd in RH.candidates(S_h, float(r["upper_arm_m"]), float(r["forearm_m"]), M, W, RELA, NLA, TLA, step=5.0):
                E = R_ @ np.asarray(cd[1], float) + t_; d = (E - S_w) - u * ((E - S_w) @ u); o = float(d @ rt) * 100.0
                ok = hok and cd[5] <= 0.0 and not JJ.tiers(JJ.arm_frame("Right", T, S_w, E, Wr, I_, Mi_, L_), "her")["injury"]; sts.append((k, E * 100.0, np.asarray(cd[1], float), o, ok, th))
    nfree = sum(1 for s in sts if s[4]); KEEP = int(opt("keepbad", 150))          # (all free states, and the keepbad most-out of the others, so a frame with none free still has a way through)
    sts = [s for s in sts if s[4]] + sorted([s for s in sts if not s[4]], key=lambda s: -s[3])[:KEEP]
    FR.append(f); ST.append(sts); print(f, r["count"], len(sts), "states kept,", nfree, "free", flush=True)
if opt("save"): _SV = M23 / "cache" / opt("save"); assert _SV.parent == M23 / "cache"; _SV.parent.mkdir(exist_ok=True); _SV.write_bytes(pickle.dumps((FR, ST)))
CURL = {"F": 1.0, "C": 5.3, "M": 18.0, "K": 31.7}; CSTEP = float(opt("curlstep", 20.0))          # (round 25: her fingers' shape as a state: seat keys "F|..", "M|..", "K|.." (flatter, mid-curled, curled); no prefix = the current 8/5/3; at most curlstep degrees of mean finger curl a frame)
def shp(k): return (k.split("|")[1] if k.startswith("SW|") else k.split("|")[0]) if "|" in k else "C"
HARD = float(opt("hard", 1e9))          # (round 25, hard=: the penalty for breaking the rate, palm, one-way and turn-step limits; finite (e.g. 1e6) so a path that must break one shows where)
WREF = float(opt("wref", 0.0)); MONO = opt("mono"); WRATE, RSOFT = float(opt("wrate", 0.0)), float(opt("rsoft", 7.5))
def node(sts, c=None): return np.array([(0.0 if s[4] else 1e4) + WOUT * max(0.0, OT - s[3]) + 0.01 * (s[5][0] ** 2 + s[5][1] ** 2) + (WREF * (psu(s[0]) - ref(c)) ** 2 if (REF is not None and c is not None and not s[0].startswith("SW|")) else 0.0) for s in sts])
CNT0 = {r["frame"]: r["count"] for r in ROWS}; cost = node(ST[0], CNT0[FR[0]])
if opt("start"): cost = cost + np.array([0.0 if s[0] == opt("start") else 1e9 for s in ST[0]])
back = []; BEAM = int(opt("beam", 400)); KEEPI = []          # (round 26, beam=: after each frame only the beam cheapest states go on (memory: beam x states, not states x states; the round's first runs ran out of memory))
_s0 = np.argsort(cost)[:BEAM]; KEEPI.append(_s0); cost = cost[_s0]
for i in range(1, len(FR)):
    A, B = [ST[i - 1][k_] for k_ in KEEPI[-1]], ST[i]; EA = np.array([s[1] for s in A], np.float32); EB = np.array([s[1] for s in B], np.float32)
    de = np.sqrt(np.maximum((EA ** 2).sum(1)[:, None] + (EB ** 2).sum(1)[None, :] - 2.0 * EA @ EB.T, 0.0))          # (|a-b| by the Gram matrix: fast)
    PA = np.array([psu(s[0]) if not s[0].startswith("SW|") else 0.0 for s in A]); PB = np.array([psu(s[0]) if not s[0].startswith("SW|") else 0.0 for s in B]); sdp = PB[None, :] - PA[:, None]; dp = np.abs(sdp)
    if WRAP is None: dp = np.minimum(dp, 360.0 - dp)
    if RGEO:          # (the geodesic angle between the seats' orientations, by unique seat pairs)
        ua = sorted(set(s_[0] for s_ in A)); ub = sorted(set(s_[0] for s_ in B)); RA = np.stack([_rot_of(k_) for k_ in ua]); RB = np.stack([_rot_of(k_) for k_ in ub])
        tr_ = np.einsum("aij,bij->ab", RA, RB); G_ = np.degrees(np.arccos(np.clip((tr_ - 1.0) / 2.0, -1.0, 1.0)))
        ia = {k_: i_ for i_, k_ in enumerate(ua)}; ib = {k_: i_ for i_, k_ in enumerate(ub)}; dp = G_[np.array([ia[s_[0]] for s_ in A])][:, np.array([ib[s_[0]] for s_ in B])]; sdp = np.zeros_like(dp)
    CA = np.array([pcm(s[0]) for s in A], np.float32); CB = np.array([pcm(s[0]) for s in B], np.float32); dc = np.sqrt(np.maximum((CA ** 2).sum(1)[:, None] + (CB ** 2).sum(1)[None, :] - 2.0 * CA @ CB.T, 0.0))
    tot = cost[:, None] + 0.05 * de ** 2 + 1e3 * np.maximum(de - ESTEP, 0.0) ** 2 + 0.05 * dp ** 2 + 2.0 * dc ** 2 + HARD * ((dp > RATE + 1e-6) | (dc > PALM + 1e-6))
    CA_ = np.array([CURL[shp(s_[0])] for s_ in A]); CB_ = np.array([CURL[shp(s_[0])] for s_ in B]); tot = tot + 0.02 * (CA_[:, None] - CB_[None, :]) ** 2 + HARD * (np.abs(CA_[:, None] - CB_[None, :]) > CSTEP + 1e-6)
    if MONO == "ccw": tot = tot + HARD * (sdp > 1e-6)          # (round 25, mono=ccw: her hand's angle never goes back clockwise)
    TA = np.array([s_[5] for s_ in A]); TBb = np.array([s_[5] for s_ in B]); dth = np.maximum(np.abs(TA[:, None, 0] - TBb[None, :, 0]), np.abs(TA[:, None, 1] - TBb[None, :, 1])); tot = tot + 0.02 * dth ** 2 + HARD * (dth > TSTEP + 1e-6)          # (his turn: at most turnstep a frame)
    if WRATE: tot = tot + WRATE * np.maximum(dp - RSOFT, 0.0) ** 2          # (wrate, rsoft: steps over rsoft degrees cost wrate per square degree: the turn spread out)
    j = np.argmin(tot, axis=0); cB = tot[j, np.arange(len(B))] + node(B, CNT0[FR[i]]); del tot
    if i == len(FR) - 1 and opt("end"): cB = cB + np.array([0.0 if s_[0] == opt("end") else 1e9 for s_ in B])          # (round 24, end=<seat>: the last frame at this seat (the rise ends on D's -45))
    sel = np.argsort(cB)[:BEAM]; KEEPI.append(sel); back.append(j[sel]); cost = cB[sel]
pos = [int(np.argmin(cost))]
for i in range(len(FR) - 1, 0, -1): pos.append(int(back[i - 1][pos[-1]]))
pos = pos[::-1]; path = [int(KEEPI[i][pos[i]]) for i in range(len(FR))]; CNT = {r["frame"]: r["count"] for r in ROWS}
rows = [{"frame": f, "count": CNT[f], "seat": ST[i][path[i]][0], "psi": (psu(ST[i][path[i]][0]) if not ST[i][path[i]][0].startswith("SW|") else None), "swivel_phi": SEATS[ST[i][path[i]][0]].get("swivel_phi"), "his_turn_deg": ST[i][path[i]][5][0], "his_turn_in_plane_deg": ST[i][path[i]][5][1], "elbow_in_his_hand": np.round(ST[i][path[i]][2], 5).tolist(), "elbow_world_cm": np.round(ST[i][path[i]][1], 2).tolist(), "out_cm": round(ST[i][path[i]][3], 2), "free": bool(ST[i][path[i]][4])} for i, f in enumerate(FR)]
for i in range(1, len(rows)):          # (round 25: which limit the step into each frame breaks, if any)
    a_, b_ = ST[i - 1][path[i - 1]], ST[i][path[i]]; br = []
    _ga = float(np.degrees(np.arccos(np.clip((np.trace(_rot_of(a_[0]).T @ _rot_of(b_[0])) - 1.0) / 2.0, -1.0, 1.0)))); rows[i]["hand_turn_deg"] = round(_ga, 1)
    if (_ga if (RGEO or a_[0].startswith("SW|") or b_[0].startswith("SW|")) else abs(psu(b_[0]) - psu(a_[0]))) > RATE + 1e-6: br.append("rate")
    if np.linalg.norm(pcm(b_[0]) - pcm(a_[0])) > PALM + 1e-6: br.append("palm")
    if MONO == "ccw" and not (a_[0].startswith("SW|") or b_[0].startswith("SW|")) and psu(b_[0]) > psu(a_[0]) + 1e-6: br.append("back")
    if max(abs(b_[5][0] - a_[5][0]), abs(b_[5][1] - a_[5][1])) > TSTEP + 1e-6: br.append("turnstep")
    rows[i]["broke"] = br; rows[i]["palm_step_cm"] = round(float(np.linalg.norm(pcm(b_[0]) - pcm(a_[0]))), 2)
steps = [float(np.linalg.norm(np.array(rows[i]["elbow_world_cm"]) - np.array(rows[i - 1]["elbow_world_cm"]))) for i in range(1, len(rows))]
O = {"rows_file": QN, "beat": BEAT, "opts": _a[3:], "path": rows, "frames_not_free": [x["frame"] for x in rows if not x["free"]], "broken_steps": [(x["frame"], x["broke"]) for x in rows if x.get("broke")], "elbow_step_max_cm": round(max(steps), 2) if steps else None, "out_mean": round(float(np.mean([x["out_cm"] for x in rows])), 2)}
OUT.write_text(json.dumps(O)); print(json.dumps({k: O[k] for k in ("frames_not_free", "broken_steps", "elbow_step_max_cm", "out_mean")}))
