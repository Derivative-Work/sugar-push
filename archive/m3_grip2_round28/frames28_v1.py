"""Round 28 checkpoint (c): at which frames is the prescribed end hold reachable at all? For every 4th frame of the tuck (2.75-7.15),
the end hold as end28.py reads it (his hand prescribed against the line between their chests at that frame, her hand turned th about his
proximal phalanges' palmar normal, palmar on his), his wrist on a 2 cm lattice in his reach, both elbows round their circles, his arm under
arm28.his_static and hers under shoulder27 S1-S4 (K1-K4 not applied: a static read). th = 180, 135 and 90. Six workers.
  .venv/bin/python scratch/m3_dance/grip2/m28/frames28.py [out=frames28.json]"""
import os; os.environ.setdefault("OMP_NUM_THREADS", "1")
import sys, json, time
from pathlib import Path
from multiprocessing import Pool
import numpy as np
M28 = Path(__file__).resolve().parent; sys.path.insert(0, str(M28))
opt = lambda k, d: next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith(k + "=")), d)
OUT = M28 / opt("out", "frames28.json"); assert OUT.parent == M28
FRS = list(range(1232, 1321, 4)); THS = (180, 135, 90); G = {}


def _init():
    import body28 as B, hold28 as H, arm28 as A, end28 as E8
    C = B.Couple(); KL, KF = H.Kit(C.L, "Left"), H.Kit(C.F, "Right"); R180, W180, p, q = E8.hand_end_rel(KL, KF); pn = KL.palmar_point(H.SPEC["his_cup"], k=1)[1]
    G.update(B=B, H=H, A=A, E8=E8, C=C, KL=KL, KF=KF, rel={th: (H.rot(pn, th - 180) @ R180, p + H.rot(pn, th - 180) @ (W180 - p)) for th in THS})


def job(fr):
    import phase28 as P8
    C, KL, KF, E8, H = G["C"], G["KL"], G["KF"], G["E8"], G["H"]; st = E8.setup(C, fr); f, nn = E8.his_target(st["L"]); Rh = KL.Rw(f, nn); out = {"frame": fr, "count": (fr - 1177) / 20,
          "shoulders_m": float(np.linalg.norm(st["Sl"] - st["Sf"])), "chests_m": float(np.linalg.norm((st["th"]["O"] - st["tf"]["O"])[:2]))}
    for th in THS:
        Rr, Wr = G["rel"][th]; r = P8.scan_wrist(C, KL, KF, fr, Rh, Rr, Wr)
        out[str(th)] = {k: (v if not isinstance(v, np.ndarray) else v.tolist()) for k, v in r.items() if k not in ("Wboth",)}
    return out


def main():
    t0 = time.time()
    with Pool(int(opt("workers", "6")), initializer=_init) as P: R = list(P.imap(job, FRS))
    for r in R: print(r["frame"], r["count"], "shoulders %.2f" % r["shoulders_m"], {th: (r[str(th)].get("his_ok"), r[str(th)].get("both"), r[str(th)].get("her_best_margin"), r[str(th)].get("her_binding_at_best")) for th in THS}, flush=True)
    OUT.write_text(json.dumps({"frames": R, "seconds": time.time() - t0}, indent=1, default=float)); print("wrote", OUT, round(time.time() - t0), "s")


if __name__ == "__main__":
    main()
