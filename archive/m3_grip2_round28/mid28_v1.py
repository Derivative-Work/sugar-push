"""Round 28 checkpoint: the fingers-to-fingers phase at about the pivot's middle (human interventions 77, decisions 205). Her fingers flat
on his (hold28 SPEC his_flat / her_flat), her hand turned th = +-90 degrees about the normal of his index and middle fingers' proximal
phalanges (the pivot p, their palmar skin), her own proximal phalanges' palmar skin q on p. His hand halfway (slerp) from the cup at 2.75
(start28) to the prescribed end (end28.his_target at this frame). His wrist on a 2 cm lattice in reach, both elbows round their circles
(phase28.scan_wrist), the best seated (place28.grid_seat).
  .venv/bin/python scratch/m3_dance/grip2/m28/mid28.py [frame=1276] [out=mid28_1276.json]"""
import os; os.environ.setdefault("OMP_NUM_THREADS", "2")
import sys, json, time
from pathlib import Path
import numpy as np
M28 = Path(__file__).resolve().parent; sys.path.insert(0, str(M28))
import body28 as B, hold28 as H, arm28 as A, place28 as PL, phase28 as P8, end28 as E8
from scipy.spatial.transform import Rotation as Rr, Slerp
opt = lambda k, d: next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith(k + "=")), d)
FR = int(opt("frame", "1276")); OUT = M28 / opt("out", f"mid28_{FR}.json"); assert OUT.parent == M28; FRAC = float(opt("frac", "0.5"))


def main():
    t0 = time.time(); C = B.Couple(); KL, KF = H.Kit(C.L, "Left"), H.Kit(C.F, "Right"); s = json.loads((M28 / "start28_1232.json").read_text()); st = E8.setup(C, FR)
    f, nn = E8.his_target(st["L"]); Re = KL.Rw(f, nn); Rs = np.array(s["Rh"]); Rm = Slerp([0, 1], Rr.from_matrix([Rs, Re]))([FRAC]).as_matrix()[0]
    out = {"frame": FR, "frac": FRAC, "Rh": Rm.tolist(), "turn_total_deg": float(np.degrees(Rr.from_matrix(Re @ Rs.T).magnitude())), "th": {}}
    for th in (90, -90):
        R_rel, W_rel, p, q, pn = P8.nominal(KL, KF, "his_flat", "her_flat", th, kq=1, kp=1)
        r = P8.scan_wrist(C, KL, KF, FR, Rm, R_rel, W_rel); rr = {k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in r.items() if k != "Wboth"}
        out["th"][str(th)] = rr; print(th, {k: rr.get(k) for k in ("his_ok", "both", "feasible", "his_margin", "her_margin", "his_binding", "her_binding", "her_best_margin", "her_binding_at_best")}, flush=True)
    best = max(out["th"], key=lambda k: (out["th"][k].get("feasible", False), min(out["th"][k].get("his_margin", -1e9), out["th"][k].get("her_margin", -1e9))))
    th = int(best); R_rel, W_rel, p, q, pn = P8.nominal(KL, KF, "his_flat", "her_flat", th, kq=1, kp=1); P = PL.Pair(KL, KF, H.SPEC["his_flat"], H.SPEC["her_flat"])
    R2, W2, info = P.seat(R_rel, W_rel, p=p, q=q, iters=300)          # (Nelder-Mead: a turn about q and a move, q kept on p)
    out.update(chosen=th, R_rel=R2.tolist(), W_rel=W2.tolist(), p=p.tolist(), q=q.tolist(), pn=pn.tolist(), seat=info); out["seconds"] = time.time() - t0
    OUT.write_text(json.dumps(out, indent=1, default=float)); print("chosen", th, info, "wrote", OUT)


if __name__ == "__main__":
    main()
