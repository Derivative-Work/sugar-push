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
FR, ST = [], []          # (per frame: list of states (seat, elbow world cm, elbow in his hand, out, ok))
for r in ROWS:
    f = r["frame"]; c = PTH[f] if PTH is not None else None; R_, t_, T = jf.world(f); S_w = R_ @ np.asarray(r["her_shoulder_in_his_hand"], float) + t_; rt = T[:, 2]; sts = []
    for k in SEATS:
        if c is not None and (du(ps(k), ps(c)) > CPSI + 1e-6 or np.linalg.norm(pcm(k) - pcm(c)) > CPALM + 1e-6): continue
        if c is None and abs(psu(k) - ref(r["count"])) > CPSI + 1e-6: continue          # (no centre path: the corridor about psiref)
        M = np.asarray(SEATS[k]["her_hand_in_his_hand_bone"], float); Wr = R_ @ M[:3, 3] + t_; u = (Wr - S_w) / np.linalg.norm(Wr - S_w)
        for cd in RH.candidates(np.asarray(r["her_shoulder_in_his_hand"], float), float(r["upper_arm_m"]), float(r["forearm_m"]), M, W, RELA, NLA, TLA, step=5.0):
            E = R_ @ np.asarray(cd[1], float) + t_; d = (E - S_w) - u * ((E - S_w) @ u); o = float(d @ rt) * 100.0
            ok = cd[5] <= 0.0 and not jf.read(r, cd[1], M)["injury"]; sts.append((k, E * 100.0, np.asarray(cd[1], float), o, ok))
    nfree = sum(1 for s in sts if s[4]); KEEP = int(opt("keepbad", 150))          # (all free states, and the keepbad most-out of the others, so a frame with none free still has a way through)
    sts = [s for s in sts if s[4]] + sorted([s for s in sts if not s[4]], key=lambda s: -s[3])[:KEEP]
    FR.append(f); ST.append(sts); print(f, r["count"], len(sts), "states kept,", nfree, "free", flush=True)
WREF = float(opt("wref", 0.0)); MONO = opt("mono"); WRATE, RSOFT = float(opt("wrate", 0.0)), float(opt("rsoft", 7.5))
def node(sts, c=None): return np.array([(0.0 if s[4] else 1e4) + WOUT * max(0.0, OT - s[3]) + (WREF * (psu(s[0]) - ref(c)) ** 2 if (REF is not None and c is not None) else 0.0) for s in sts])
CNT0 = {r["frame"]: r["count"] for r in ROWS}; cost = node(ST[0], CNT0[FR[0]])
if opt("start"): cost = cost + np.array([0.0 if s[0] == opt("start") else 1e9 for s in ST[0]])
back = []
for i in range(1, len(FR)):
    A, B = ST[i - 1], ST[i]; EA = np.array([s[1] for s in A], np.float32); EB = np.array([s[1] for s in B], np.float32)
    de = np.sqrt(np.maximum((EA ** 2).sum(1)[:, None] + (EB ** 2).sum(1)[None, :] - 2.0 * EA @ EB.T, 0.0))          # (|a-b| by the Gram matrix: fast)
    PA = np.array([psu(s[0]) for s in A]); PB = np.array([psu(s[0]) for s in B]); sdp = PB[None, :] - PA[:, None]; dp = np.abs(sdp)
    if WRAP is None: dp = np.minimum(dp, 360.0 - dp)
    CA = np.array([pcm(s[0]) for s in A], np.float32); CB = np.array([pcm(s[0]) for s in B], np.float32); dc = np.sqrt(np.maximum((CA ** 2).sum(1)[:, None] + (CB ** 2).sum(1)[None, :] - 2.0 * CA @ CB.T, 0.0))
    tot = cost[:, None] + 0.05 * de ** 2 + 1e3 * np.maximum(de - ESTEP, 0.0) ** 2 + 0.05 * dp ** 2 + 2.0 * dc ** 2 + 1e9 * ((dp > RATE + 1e-6) | (dc > PALM + 1e-6))
    if MONO == "ccw": tot = tot + 1e5 * (sdp > 1e-6)          # (round 25, mono=ccw: her hand's angle never goes back clockwise)
    if WRATE: tot = tot + WRATE * np.maximum(dp - RSOFT, 0.0) ** 2          # (wrate, rsoft: steps over rsoft degrees cost wrate per square degree: the turn spread out)
    j = np.argmin(tot, axis=0); cost = tot[j, np.arange(len(B))] + node(B, CNT0[FR[i]]); back.append(j)
if opt("end"): cost = cost + np.array([0.0 if s_[0] == opt("end") else 1e9 for s_ in ST[-1]])          # (round 24, end=<seat>: the last frame at this seat (the rise ends on D's -45))
path = [int(np.argmin(cost))]
for i in range(len(FR) - 1, 0, -1): path.append(int(back[i - 1][path[-1]]))
path = path[::-1]; CNT = {r["frame"]: r["count"] for r in ROWS}
rows = [{"frame": f, "count": CNT[f], "seat": ST[i][path[i]][0], "psi": psu(ST[i][path[i]][0]), "elbow_in_his_hand": np.round(ST[i][path[i]][2], 5).tolist(), "elbow_world_cm": np.round(ST[i][path[i]][1], 2).tolist(), "out_cm": round(ST[i][path[i]][3], 2), "free": bool(ST[i][path[i]][4])} for i, f in enumerate(FR)]
steps = [float(np.linalg.norm(np.array(rows[i]["elbow_world_cm"]) - np.array(rows[i - 1]["elbow_world_cm"]))) for i in range(1, len(rows))]
O = {"rows_file": QN, "beat": BEAT, "opts": _a[3:], "path": rows, "frames_not_free": [x["frame"] for x in rows if not x["free"]], "elbow_step_max_cm": round(max(steps), 2) if steps else None, "out_mean": round(float(np.mean([x["out_cm"] for x in rows])), 2)}
OUT.write_text(json.dumps(O)); print(json.dumps({k: O[k] for k in ("frames_not_free", "elbow_step_max_cm", "out_mean")}))
