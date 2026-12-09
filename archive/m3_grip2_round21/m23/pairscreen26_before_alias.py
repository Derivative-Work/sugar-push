"""Round 26: the contact screen of a seatelbow23 path's transitions. Her hand is played as a count-keyed chain of resting seats, and the
rig slerps her hand bone between consecutive keys, so every change of seat must be clean in between too, not only at the seats.
1. palm20 holdpath builds the path's hand (out=palm_ps26<tag>) with the given seats files;
2. consecutive repeats are dropped, leaving one key per change of seat; the changes not screened before are split over the workers;
3. swivelfix20 screen measures each change at u = 0.2, 0.4, 0.5, 0.6, 0.8 (the quick depth past 2.8 mm, parted over 8 mm, or
   sandwich.py's verdict);
4. the results go into m23/pairscreen26.json ({"good": [[a, b], ..], "bad": [[a, b, why], ..]}), read by seatelbow23 badpairs= (the
   bad list as pairs).
Writes m23/pairscreen26.json, m23/badpairs26.json, m20/palm_ps26<tag>/ and m20/swivel_ps26<tag>p<i>/.
  .venv/bin/python scratch/m3_dance/grip2/m23/pairscreen26.py <seatelbow json> seats=a.json,.. tag=<x> [workers=3] [cend=6.9]
  (any path json of {frame, count, seat} works, e.g. a seat and its neighbours alternating, to screen a neighbourhood at once; repeats
  within a run are screened once)"""
import sys, json, subprocess, os
from pathlib import Path
M23 = Path(__file__).resolve().parent; M20 = M23.parent / "m20"; ROOT = M23.parents[3]
_a = list(sys.argv); SEJ = Path(_a[1]); opt = lambda k, d=None: next((x.split("=", 1)[1] for x in _a if x.startswith(k + "=")), d)
TAG = opt("tag"); NW = int(opt("workers", 3)); CEND = float(opt("cend", 6.9)); PY = str(ROOT / ".venv/bin/python")
DB = M23 / "pairscreen26.json"; BP = M23 / "badpairs26.json"; assert DB.parent == M23 and BP.parent == M23
db = json.loads(DB.read_text()) if DB.exists() else {"good": [], "bad": []}
key = lambda a, b: tuple(sorted((a, b)))
done = {key(a, b) for a, b in db["good"]} | {key(x[0], x[1]) for x in db["bad"]}
P = json.loads(SEJ.read_text())["path"]; HP = M23 / f"pairpath26_{TAG}.json"
HP.write_text(json.dumps({"_doc": f"round 26 pair screen: the hand of {SEJ.name} to count {CEND}", "path": [{"frame": p["frame"], "count": p["count"], "seat": p["seat"]} for p in P if p["count"] <= CEND + 1e-6]}))
env = dict(os.environ, OMP_NUM_THREADS="2", MKL_NUM_THREADS="2"); OUTH = f"palm_ps26{TAG}"
r = subprocess.run([PY, str(M20 / "palm20.py"), "lead2__follow3", "holdpath", f"path={HP.relative_to(ROOT)}", f"c0={P[0]['count']}", f"cend={CEND}", f"seats={opt('seats')}", f"out={OUTH}", "tucks=x"], cwd=ROOT, env=env, capture_output=True, text=True)
print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-500:], flush=True)
C = json.loads((M20 / OUTH / "lead2__follow3__main__holdon.json").read_text()); start = json.loads((ROOT / C["from"]).read_text())
seq = [{"seat": start["note"].split("(")[-1].rstrip(")"), "pose": start["pose"], "her_hand_in_his_hand_bone": start["her_hand_in_his_hand_bone"]}]
for k in C["keys"]:
    if k["seat"] != seq[-1]["seat"]: seq.append({"seat": k["seat"], "pose": k["pose"], "her_hand_in_his_hand_bone": k["her_hand_in_his_hand_bone"]})
pairs = []; _seen = set(done)
for i in range(len(seq) - 1):
    k_ = key(seq[i]["seat"], seq[i + 1]["seat"])
    if k_ not in _seen: _seen.add(k_); pairs.append((i, seq[i]["seat"], seq[i + 1]["seat"]))
print("changes", len(seq) - 1, "to screen", len(pairs), flush=True)
procs = []
for w in range(NW):
    mine = pairs[w::NW]
    if not mine: continue
    D = M20 / f"palm_ps26{TAG}" ; ks = []
    for n_, (i, a, b) in enumerate(mine):          # (each change as its own two keys; the step from one change's b to the next change's a is screened too but not read)
        for s_ in (i, i + 1): ks.append({"at": f"pair {n_} {'a' if s_ == i else 'b'} {seq[s_]['seat']}", "turn_deg": float(20 * n_ + (1 if s_ == i else 11)), "pose": seq[s_]["pose"], "her_hand_in_his_hand_bone": seq[s_]["her_hand_in_his_hand_bone"], "seat": seq[s_]["seat"]})
    sf = D / f"pairs_w{w}__start.json"; sf.write_text(json.dumps({"pose": ks[0]["pose"], "her_hand_in_his_hand_bone": ks[0]["her_hand_in_his_hand_bone"], "note": "pair screen start"}))
    ks[0] = dict(ks[0], turn_deg=0.5)
    ch = dict(C, name=f"pairs_w{w}", **{"from": str(sf.relative_to(ROOT))}, keys=ks, order=[["key", k_["at"], "-"] for k_ in ks], between=[]); cf = D / f"pairs_w{w}.json"; cf.write_text(json.dumps(ch))
    procs.append((w, mine, subprocess.Popen([PY, str(M20 / "swivelfix20.py"), str(cf), "lead2__follow3", "screen", "scr=2.8", "hold=999", "screenu=0.2,0.4,0.5,0.6,0.8", f"reachrows={(M23 / 'reach_QH8a6_hold25.json').relative_to(ROOT)}", "turnkey=holddeg", "tucks=lead2/follow3 at 60", f"out=swivel_ps26{TAG}p{w}"], cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)))
for w, mine, pr in procs:
    out = pr.communicate()[0]; print(out.strip().splitlines()[-1][:300] if out.strip() else "", flush=True)
    sj = json.loads((M20 / f"swivel_ps26{TAG}p{w}" / f"pairs_w{w}.screen.json").read_text()); bad = {}
    for b_ in sj["bad"]:
        T = float(b_[1]); n_ = int(T // 20); fr = T - 20 * n_
        if 1.0 - 1e-6 <= fr <= 11.0 + 1e-6 and n_ < len(mine) and b_[0] != "key": bad.setdefault(n_, []).append(f"{b_[0]} depth {b_[2]} gap {b_[3]} sandwich-ok {b_[4]}")
    for n_, (i, a, b) in enumerate(mine):
        if n_ in bad: db["bad"].append([a, b, "; ".join(bad[n_][:3])])
        else: db["good"].append([a, b])
DB.write_text(json.dumps(db)); BP.write_text(json.dumps([[x[0], x[1]] for x in db["bad"]]))
print("screened", len(pairs), "bad now", len(db["bad"]), "good", len(db["good"]), "| bad this run:", [(x[0], x[1]) for x in db["bad"][-20:]], flush=True)
