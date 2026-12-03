"""Round 7: a pivot chain's last misses (m7/pivot7.py's output): a key short of touch inside a too-long run is nudged toward his palm
(0.1 mm steps, the quick depth kept under 1.9 mm) for touch; a half way pose past 2 mm gets a key of its own half way, seated (most touch,
nothing past 1.7 mm by the quick measure); the changed keys' half ways measured again; the touch rule and ok_r7 recomputed. Writes
<folder>_fixed beside the chain (all its current npz copied, the new ones added).
  .venv/bin/python scratch/m3_dance/grip2/m7/pivot_fix7.py <pivot json>"""
import sys, time, shutil; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "m4")); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "m3"))
import json, os
CP = Path(sys.argv[1]).resolve(); X = json.loads(CP.read_text()); M7 = Path(__file__).resolve().parent; ROOT = M7.parents[3]
P0 = json.loads((ROOT / X["from"]).read_text()); PT = json.loads((ROOT / X["to"]).read_text()); J3 = P0["job"]; _jobs = M7.parent / "m3/jobs.json"; _J = json.loads(_jobs.read_text())
src = next(i for i, j in enumerate(_J) if j["pairing"] == J3["pairing"] and j["pair"] == J3["pair"] and j["hold"] == "I" and j["tension"] == "stretch")
sys.argv = [sys.argv[0], str(_jobs), str(src)]
from batch import *
from angle import mesh_mem
from pose import sdist
OUT = CP.parent.parent / (CP.parent.name + "_fixed"); assert OUT.parent == M7; OUT.mkdir(exist_ok=True); t0 = time.time()
H = build(dict(_J[src])); sy = -1.0 if H.L.side == "Left" else 1.0; axis = np.array([0.0, sy, 0.0]); iF, iL = np.arange(len(H.F.ti)), np.arange(len(H.L.ti))
def fast(q):
    with torch.no_grad():
        VL, VF, ML, MF = H.hands(q); dF, _ = sdist(H.F, VF, iF, H.L, VL); dL, _ = sdist(H.L, VL, iL, H.F, VF)
    dF, dL = dF.numpy(), dL.numpy(); return max(float(-dF.min()), float(-dL.min()), 0.0) * 1000, float(H.F.ar[np.abs(dF) <= 0.001].sum() * 1e4)
def full(q, keep):
    z = mesh_mem(H, q, TILT); np.savez(keep, **z); m = CM.measure(z, H.L.side, H.F.side, None, False); sc = m["sandwich"]; d = max(m["hers"]["deepest_mm"], m["his"]["deepest_mm"])
    return {"npz": os.path.basename(keep), "touching_cm2": m["hers"]["area_1mm_cm2"], "gap_mm": round(max(m["hers"]["nearest_mm"], 0.0), 2), "deepest_mm": d, "deepest_at": m["hers"]["deepest_at"] if m["hers"]["deepest_mm"] >= m["his"]["deepest_mm"] else m["his"]["deepest_at"],
            "sandwiches": sc["sandwiches"][:2], "index_on_her_back_cm2": sc["his_index_on_her_back_cm2"], "his_thumb_to_her_mm": m["his_thumb_to_her_skin_mm"], "ok_never": bool(sc["pass"]["never sandwiched"] and sc["pass"]["index never over"])}
def seat(q, lim=1.7):
    best = None
    for nu in np.arange(-3.0, 3.01, 0.25):
        qq = dict(q); qq["k"] = q["k"] + T_(axis * nu / 10.0); d, t = fast(qq); sc = (d > lim, -min(t, 2.0) if d <= lim else d)
        if best is None or sc < best[0]: best = (sc, qq)
    return best[1]
for f in CP.parent.glob(f"{CP.stem}__*.npz"): shutil.copy(f, OUT / f.name)
rec = {x["npz"]: x for x in X["keys"] + X["between"]}; q0, qT = load(P0["pose"]), load(PT["pose"])
seq = [("key", "0/24", q0, None)]
for k, lab, npz in X["order"][1:]:
    if k == "key": r = rec.get(npz); seq.append(("key", lab, load(r["pose"]) if r else qT, r))
# 1. keys short of touch: nudged toward his palm
changed = []
for i, (k, lab, q, r) in enumerate(seq):
    if r and r["touching_cm2"] < 1.0 and r["gap_mm"] == 0.0:
        for nu in np.arange(-0.1, -1.01, -0.1):
            qq = dict(q); qq["k"] = q["k"] + T_(axis * nu / 10.0); d, t = fast(qq)
            if d > 1.9: break
            if t >= 1.05: seq[i] = (k, lab, qq, None); changed.append(f"key {lab} nudged {nu:.1f} mm"); break
# 2. the sequence again, a seated key added at any half way past 2 mm
order, keys, betw = [], [], []; quat_entry = None
def emit_key(i, lab, q, r_old):
    r = r_old if r_old is not None else full(q, str(OUT / f"{CP.stem}__k{lab.replace('/', '_')}_f.npz"))
    order.append(("key", lab, r)); keys.append(dict(r, at=lab, pose=rel(q))) if 0 < i < len(seq) - 1 or "+" in lab else None
    return r
for i in range(len(seq)):
    k, lab, q, r_old = seq[i]; emit_key(i, lab, q, r_old if r_old is None or seq[i][3] is r_old else None)
    if i == len(seq) - 1: break
    qn = seq[i + 1][2]; mid = {n: (v + (qn[n] - v) * 0.5) if torch.is_tensor(v) else v for n, v in q.items()}
    rh = full(mid, str(OUT / f"{CP.stem}__h{i + 1:02d}_f.npz"))
    if rh["deepest_mm"] > 2.0:
        qa = seat(mid); ra = full(qa, str(OUT / f"{CP.stem}__a{i + 1:02d}_f.npz"))
        for qq, lbl in ((({n: (v + (qa[n] - v) * 0.5) if torch.is_tensor(v) else v for n, v in q.items()}), f"{lab} and the added key"), (None, None)):
            pass
        r1 = full({n: (v + (qa[n] - v) * 0.5) if torch.is_tensor(v) else v for n, v in q.items()}, str(OUT / f"{CP.stem}__a{i + 1:02d}h1_f.npz")); r2 = full({n: (v + (qn[n] - v) * 0.5) if torch.is_tensor(v) else v for n, v in qa.items()}, str(OUT / f"{CP.stem}__a{i + 1:02d}h2_f.npz"))
        order += [("half", f"{lab} and the added key", r1), ("key", f"between {lab} and {seq[i + 1][1]}", ra), ("half", f"the added key and {seq[i + 1][1]}", r2)]
        betw += [dict(between=f"{lab} and the added key", **r1), dict(between=f"the added key and {seq[i + 1][1]}", **r2)]; keys.append(dict(at=f"between {lab} and {seq[i + 1][1]}", pose=rel(qa), **ra)); changed.append(f"key added between {lab} and {seq[i + 1][1]}")
    else: order.append(("half", f"{lab} and {seq[i + 1][1]}", rh)); betw.append(dict(between=f"{lab} and {seq[i + 1][1]}", **rh))
run = 0
for k, lab, r in order:
    low = r["touching_cm2"] < 1.0; run = run + 1 if low else 0; r["touch_ok_r7"] = (not low) or (run <= 3 and r["gap_mm"] < 5.0); r["ok_r7"] = bool(r["ok_never"] and r["deepest_mm"] <= 2.0 and r["touch_ok_r7"])
byn = {r["npz"]: r for k, lab, r in order}
for x in keys + betw: x.update({kk: byn[x["npz"]][kk] for kk in ("touch_ok_r7", "ok_r7")})
Y = dict(X, keys=keys, between=betw, order=[[k, lab, r["npz"]] for k, lab, r in order], round7_fixes=changed); Y["ok_r7"] = all(r["ok_r7"] for k, lab, r in order); Y["failing_r7"] = [(k, lab, r["deepest_mm"], r["touching_cm2"]) for k, lab, r in order if not r["ok_r7"]]
(OUT / CP.name).write_text(json.dumps(Y, default=lambda o: o.item() if hasattr(o, "item") else str(o))); print("T", CP.stem, "ok_r7" if Y["ok_r7"] else "FAIL", changed, Y["failing_r7"], round(time.time() - t0), "s", flush=True)
