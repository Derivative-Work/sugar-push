"""Round 8 (decisions 165): an M down_chain's slide-under in three stages after its pre-slide keys (m6/chains_fixed), as round 7's
m7/stage3.py, with round 8's rules:
  A  her palm rises to the angled M's turn, held up RISE cm (toward his thumb's side) and OUT cm off his palm, swung out AOUT cm on the way
     (sin), her finger pads polished onto his middle and ring; his index as at the last pre-slide key;
  B  his index alone goes to the angled M's angles (DUCK degrees more knuckle flexion half way); B's keys are left out when his index moves
     less than 1 degree in it (they would not move: recorded as B_keys_move false);
  C  her palm settles onto the angled M.
Defaults: rise 2.0, out 0, duck 0, aout 3.0 (round 7's v3 of lead2/follow3 main). No grid: a variant is run per call (rise= out= duck= aout=).
Then fixes, two rounds: a key that breaks an absolute rule or is past 2 mm where that is not allowed is polished again (her hand held);
a half way pose (the midpoint of its two keys, as the rig interpolates) that does gets a polished key of its own.
Rules, every key and half way: never sandwiched, never over (index on her back 0.2 cm2 or less), way out 5 mm (sandwich.py); nothing past
2 mm but her palm against his index in A or B, at most 3 poses in a row; touch: the ends 1 cm2, a transition pose joined when its skins touch
(gap 0), parted for at most 3 poses in a row with the gap under 5 mm.
  .venv/bin/python scratch/m3_dance/grip2/m8/stage8.py <M chain name> [out folder in m8: chains] [rise= out= duck= aout= arise=] [nofix]"""
import sys, time, os, shutil; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "m4")); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "m3"))
import json
_a0 = list(sys.argv); M8 = Path(__file__).resolve().parent; G = M8.parent; ROOT = G.parents[2]; NAME = sys.argv[1]; OUTN = sys.argv[2] if len(sys.argv) > 2 and "=" not in sys.argv[2] and sys.argv[2] != "nofix" else "chains"
opt = lambda n, d: next((float(a.split("=")[1]) for a in _a0 if a.startswith(n + "=")), d)
RISE, OO, DUCK, AOUT, ARISE = opt("rise", 2.0), opt("out", 0.0), opt("duck", 0.0), opt("aout", 3.0), opt("arise", 0.0)
C6 = json.loads((G / "m6/chains_fixed" / f"{NAME}.json").read_text()); A0 = json.loads((ROOT / C6["from"]).read_text()); E0 = json.loads((ROOT / C6["to"]).read_text()); J3 = A0["job"]
_jobs = G / "m3/jobs.json"; _J = json.loads(_jobs.read_text())
src = next(i for i, j in enumerate(_J) if j["pairing"] == J3["pairing"] and j["pair"] == J3["pair"] and j["hold"] == J3["hold"] and j["tension"] in ("compress", "stretch"))
sys.argv = [sys.argv[0], str(_jobs), str(src)]
from batch import *
from angle import mesh_mem, check_mem
from pose import sdist, vnorm
import fixup; fixup.check = check_mem
from fixup import fix
from scipy.spatial.transform import Rotation as Rn
OUT8 = M8 / OUTN; assert OUT8.resolve().parent == M8.resolve(), OUT8; OUT8.mkdir(exist_ok=True); t0 = time.time()          # (the output folder checked: inside m8)
H = build(dict(J3, tension="compress")); iF, iL = np.arange(len(H.F.ti)), np.arange(len(H.L.ti)); herPart, hisPart = H.F.sp, H.L.sp
hisTriPart = np.array([x[len(H.L.side):] for x in H.L.part[H.L.T[:, 0]]]); herTriPart = np.array([x[len(H.F.side):] for x in H.F.part[H.F.T[:, 0]]])
pre = [k for k in C6["keys"] if " + " not in k["at"]]; qS = load(A0["pose"]); qE = load(E0["pose"]); q9 = load(pre[-1]["pose"])
FF = ("FIndex", "FMiddle", "FRing", "FPinky")
def fast(q):
    with torch.no_grad():
        VL, VF, ML, MF = H.hands(q); dF, jF = sdist(H.F, VF, iF, H.L, VL); dL, jL = sdist(H.L, VL, iL, H.F, VF)
    dF, dL = dF.numpy(), dL.numpy(); okF = (herPart == "Hand") & np.char.startswith(hisTriPart[jF].astype(str), "HandIndex"); okL = np.char.startswith(hisPart.astype(str), "HandIndex") & (herTriPart[jL] == "Hand")
    pal = max(float(-dF[okF].min()) if okF.any() else 0.0, float(-dL[okL].min()) if okL.any() else 0.0) * 1000; oth = max(float(-dF[~okF].min()), float(-dL[~okL].min())) * 1000
    return max(pal, 0.0), max(oth, 0.0)
sy = 1.0 if float(qE["k"][1]) > 0 else -1.0; IDX_A = q9["LIndex"]
def hover(Hh, Oo):
    q = dict(qE); q["k"] = qE["k"] + T_([0.0, Oo * sy, Hh]); q["LIndex"] = IDX_A
    for n in ("LMiddle", "LRing", "LPinky", "LThumb"): q[n] = q9[n]
    for f in FF: q[f] = q9[f]
    return q
def idx_path(u, D):
    a, b = IDX_A, qE["LIndex"]; base = a + (b - a) * u; return base + T_([D * float(np.sin(np.pi * u)), 0.0, 0.0, 0.0])
ex = extras(H, "M2", {"Middle": 0.012, "Ring": 0.012, "Index": 0.014}); com = {"lim": dict(LIMS, **LIMS2), "ramp": False, "neigh": NEI, "neigh_w": 6.0, "casc": 0.015, "neigh_skip": SKIP, "bar": BAR}
def fingers_to_touch(q):
    """her fingers (and his middle, ring and little finger) polished to touch, her hand, his index and thumb held"""
    pri = {n: 0.2 for n in q if torch.is_tensor(q[n])}; pri.update(k=40.0, rot=20.0, LIndex=40.0, LThumb=40.0)
    q = optimise(H, q, {"pairs": pairs("M2", (1.2, 0.6, 0.2, 1.2, 0.6)), "sigma": (4.0, 1.0), "pull": 0.04, "prior": pri, "extra": ex, "press_mm": 1.0, "deep_mm": 1.35, "pen_w": 8.0, "joints": True, **com}, iters=50, lr=0.01, verbose=False)
    return fix(H, q)[0]
def polish(q0, deep=1.2):          # (m6/chain_fix6.py's: the skins pressed apart, her hand nearly held)
    pri = {n: 1.0 for n in q0 if torch.is_tensor(q0[n])}; pri.update(k=40.0, rot=20.0)
    q = optimise(H, q0, {"pairs": [([""], 0.0, [""], 1.0)], "sigma": (2.0, 1.0), "pull": 0.0, "prior": pri, "extra": ex, "press_mm": 1.0, "deep_mm": deep, "pen_w": 16.0, "joints": True, **com}, iters=50, lr=0.006, verbose=False)
    return fix(H, q)[0]
blend = lambda a, b, u: {n: (v + (b[n] - v) * u) if torch.is_tensor(v) else v for n, v in a.items()}
HALF = {}
def mid(a, b):          # (half way poses kept per pair of keys, so each is measured once)
    k_ = (id(a), id(b))
    if k_ not in HALF: HALF[k_] = (blend(a, b, 0.5), a, b)
    return HALF[k_][0]
NA, NB, NC = 4, 6, 4
qA_end = fingers_to_touch(hover(RISE, OO))
def blendA(u):
    q = blend(q9, qA_end, u); b = float(np.sin(np.pi * u)); q["k"] = q["k"] + T_([0.0, AOUT * sy * b, ARISE * b]); return q
seqA = [fingers_to_touch(blendA(i / NA)) if i < NA else qA_end for i in range(1, NA + 1)]
bmove = float(np.abs((qE["LIndex"] - IDX_A).numpy()).max()) + DUCK; BMOVES = bmove >= 1.0
seqB = []
if BMOVES:
    for i in range(1, NB + 1): q = dict(qA_end); q["LIndex"] = idx_path(i / NB, DUCK); seqB.append(q)
qB_end = seqB[-1] if seqB else qA_end
seqC = [fingers_to_touch(blend(qB_end, qE, i / NC)) for i in range(1, NC)] + [qE]
print("B", NAME, "index moves", round(bmove, 2), "deg", "B keys kept" if BMOVES else "B keys left out", round(time.time() - t0), "s", flush=True)
seq = [["start", "pre", qS]] + [[k["at"], "pre", load(k["pose"])] for k in pre] + [[f"A {i}/{NA}", "A", q] for i, q in enumerate(seqA, 1)] + [[f"B {i}/{NB}", "B", q] for i, q in enumerate(seqB, 1)] + [[f"C {i}/{NC}", "C", q] for i, q in enumerate(seqC, 1)]
seq[-1][0] = "end"
# measuring, cached per pose
CACHE = {}
def meas(q, stage):
    key = id(q)
    if key in CACHE: return CACHE[key][0]
    z = mesh_mem(H, q, TILT); m = CM.measure(z, H.L.side, H.F.side, None, False); sc = m["sandwich"]; d = max(m["hers"]["deepest_mm"], m["his"]["deepest_mm"]); pal, oth = fast(q)
    r = {"stage": stage, "touching_cm2": m["hers"]["area_1mm_cm2"], "gap_mm": round(max(m["hers"]["nearest_mm"], 0.0), 2), "deepest_mm": d,
         "deepest_at": m["hers"]["deepest_at"] if m["hers"]["deepest_mm"] >= m["his"]["deepest_mm"] else m["his"]["deepest_at"], "sandwiches": sc["sandwiches"][:2], "index_on_her_back_cm2": sc["his_index_on_her_back_cm2"],
         "way_out_mm": sc["mouth_minus_her_finger_mm"], "palm_on_index_overlap_mm": round(pal, 2), "other_overlap_mm": round(oth, 2), "absolute_ok": bool(sc["ok"])}
    if d > 2.0:
        with torch.no_grad():
            VL, VF, ML, MF = H.hands(dict(q, tilt=0)); dF, jF = sdist(H.F, VF, iF, H.L, VL)
        dF = dF.numpy(); m_ = dF < -0.002
        if m_.any():
            Hinv = np.linalg.inv(ML[H.L.side + "Hand"].numpy()); P = geo.at(VF.numpy(), H.F.T, H.F.ti, H.F.bc.numpy())[m_]
            r["overlap"] = {"centre_in_his_hand_bone_cm": np.round(100 * (Hinv @ np.r_[P.mean(0), 1.0])[:3], 2).tolist(), "her_parts": sorted(set(herPart[m_].tolist())), "his_parts": sorted(set(hisTriPart[jF[m_]].tolist()))}
    CACHE[key] = (r, z, q); return r
def bad(r, stage):
    return (not r["absolute_ok"]) or (r["deepest_mm"] > 2.0 and not (stage in ("A", "B") and r["other_overlap_mm"] <= 2.0))
def worse(r): return (not r["absolute_ok"], len(r["sandwiches"]), r["index_on_her_back_cm2"] > 0.2, max(r["deepest_mm"] - 2.0, 0.0))
polisher = lambda st: polish if st == "pre" else fingers_to_touch if st in ("A", "C") else (lambda q: fix(H, q)[0])
added, polished = [], []
FIX = "nofix" not in _a0
for rnd in range(2 if FIX else 0):
    changed = False
    for i in range(1, len(seq) - 1):          # (keys)
        lab, st, q = seq[i]; r = meas(q, st)
        if bad(r, st):
            qn = polisher(st)(q); rn = meas(qn, st)
            if worse(rn) < worse(r): seq[i] = [lab, st, qn]; polished.append(f"round {rnd + 1}: key {lab} polished again ({r['deepest_mm']:.2f} -> {rn['deepest_mm']:.2f} mm, absolute {r['absolute_ok']} -> {rn['absolute_ok']})"); changed = True
    new = [seq[0]]
    for i in range(len(seq) - 1):          # (half way poses)
        a, b = seq[i], seq[i + 1]; st = b[1]; qh = mid(a[2], b[2]); r = meas(qh, st)
        if bad(r, st):
            qn = polisher(st)(qh); rn = meas(qn, st)
            if worse(rn) < worse(r): new.append([f"between {a[0]} and {b[0]}", st, qn]); added.append(f"round {rnd + 1}: key between {a[0]} and {b[0]} (was {'; '.join(r['sandwiches'][:1]) or ('over' if r['index_on_her_back_cm2'] > 0.2 else '')} {r['deepest_mm']:.2f} mm)"); changed = True
        new.append(b)
    seq = new; print("R", NAME, rnd + 1, len(added), "added", len(polished), "polished", round(time.time() - t0), "s", flush=True)
    if not changed: break
# the final sequence measured (cached poses reused) and saved
for f in OUT8.glob(f"{NAME}__*.npz"):
    A_ = ROOT / "archive/m3_grip2_round8/superseded" / OUTN; A_.mkdir(parents=True, exist_ok=True); shutil.move(str(f), str(A_ / f.name))
quat = lambda R_: [round(float(v), 5) for v in np.roll(Rn.from_matrix(R_).as_quat(), 1)]
def entry(q):
    _, _, ML, MF = H.hands(dict(q, tilt=0)); Rel = np.linalg.inv(ML[H.L.side + "Hand"].numpy()) @ MF[H.F.side + "Hand"].numpy(); joints = {}
    for kk, P in (("L", H.L), ("F", H.F)):
        for b, R_ in finger_basis(P, {f: q[kk + f].numpy() for f in FING}, False).items(): joints[("his:" if kk == "L" else "hers:") + b] = {"quat_wxyz": quat(R_)}
    return {"her_hand_in_his_hand_bone": np.round(Rel, 5).tolist(), "joints": joints, "pose": rel(q)}
def save(q, st, fn):
    r = dict(meas(q, st)); np.savez(str(OUT8 / fn), **CACHE[id(q)][1]); r["npz"] = fn; return r
order, keys, betw = [], [], []
for i, (lab, st, q) in enumerate(seq):
    r = save(q, st, f"{NAME}__k{i:02d}.npz"); r["kind"] = "key"; order.append(("key", lab, r))
    if 0 < i < len(seq) - 1: keys.append(dict(at=lab, **entry(q), **r))
    if i < len(seq) - 1:
        qh = mid(q, seq[i + 1][2]); rb = save(qh, seq[i + 1][1], f"{NAME}__h{i + 1:02d}.npz"); rb["kind"] = "half"; order.append(("half", f"{lab} and {seq[i + 1][0]}", rb)); betw.append(dict(between=f"{lab} and {seq[i + 1][0]}", **rb))
# the rules along the sequence
runP = runO = 0
for k, lab, r in order:
    endpose = k == "key" and lab in ("start", "end")
    allowed_ov = r["stage"] in ("A", "B") and r["deepest_mm"] > 2.0 and r["other_overlap_mm"] <= 2.0
    runO = runO + 1 if allowed_ov else 0
    depth_ok = r["deepest_mm"] <= 2.0 or (allowed_ov and runO <= 3)
    parted = r["gap_mm"] > 0.0; runP = runP + 1 if parted else 0
    touch_ok = (r["touching_cm2"] >= 1.0) if endpose else ((not parted) or (runP <= 3 and r["gap_mm"] < 5.0))
    r.update(depth_ok=bool(depth_ok), touch_ok=bool(touch_ok), palm_overlap_run=runO, ok8=bool(r["absolute_ok"] and depth_ok and touch_ok))
    r["why"] = ", ".join(w for w, c in (("sandwiched: " + "; ".join(r["sandwiches"][:1]), bool(r["sandwiches"])), (f"index on her back {r['index_on_her_back_cm2']} cm2", r["index_on_her_back_cm2"] > 0.2), (f"way out {r['way_out_mm']} mm", r["way_out_mm"] < 5.0),
                                         (f"{r['deepest_mm']:.2f} mm ({'/'.join(r['deepest_at'] or [])}){' palm on index, run ' + str(runO) if allowed_ov else ''}", not depth_ok), (f"touch {r['touching_cm2']} cm2, gap {r['gap_mm']} mm", not touch_ok)) if c)
byn = {r["npz"]: r for k, lab, r in order}
for x in keys + betw: x.update({kk: byn[x["npz"]][kk] for kk in ("depth_ok", "touch_ok", "palm_overlap_run", "ok8", "why")})
out = {"name": NAME, "from": C6["from"], "to": C6["to"], "pairing": C6["pairing"], "pair": C6["pair"], "round8": {"rise_cm": RISE, "out_cm": OO, "duck_deg": DUCK, "aout_cm": AOUT, "arise_cm": ARISE, "stages": {"A": NA, "B": len(seqB), "C": NC}},
       "B_index_moves_deg": round(bmove, 2), "B_keys_move": BMOVES, "keys_added_round8": added, "keys_polished_round8": polished, "keys": keys, "between": betw, "ends": {"start": order[0][2], "end": order[-1][2]}, "order": [[k, lab, r["npz"]] for k, lab, r in order]}
fails = [(k, lab, r["stage"], r["why"]) for k, lab, r in order if not r["ok8"]]; out["failing8"] = fails; out["ok8"] = not fails
out["totals8"] = {"poses": len(order), "absolute_failures": sum(1 for k, lab, r in order if not r["absolute_ok"]), "palm_overlap_poses": sum(1 for k, lab, r in order if r["palm_overlap_run"] > 0),
                  "palm_overlap_longest_run": max([r["palm_overlap_run"] for k, lab, r in order] + [0]), "palm_overlap_deepest_mm": max([r["deepest_mm"] for k, lab, r in order if r["palm_overlap_run"] > 0] + [0.0]),
                  "other_depth_over_2mm": sum(1 for k, lab, r in order if r["deepest_mm"] > 2.0 and r["palm_overlap_run"] == 0), "touching": sum(1 for k, lab, r in order if r["gap_mm"] == 0.0),
                  "parted": sum(1 for k, lab, r in order if r["gap_mm"] > 0.0), "parted_max_gap_mm": max([r["gap_mm"] for k, lab, r in order] + [0.0]), "failing": len(fails)}
out["seconds8"] = round(time.time() - t0)
(OUT8 / f"{NAME}.json").write_text(json.dumps(out, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
print("T", NAME, "ok8" if out["ok8"] else "FAIL", out["totals8"], "failing", fails[:8], "added", len(added), "polished", len(polished), out["seconds8"], "s", flush=True)
