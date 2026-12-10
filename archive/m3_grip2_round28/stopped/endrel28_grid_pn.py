"""Round 28: her hand in his cup at its other end (the pivot's end, th = 180 in hold28's reading), seated once in his hand frame, the finger
specs chosen so the seat passes the human's rules on the hand skins: touching, at most 3 mm deep, never sandwiched (scripts/m5/sandwich.py),
his index never over the back of her hand. Tried: his curl (his_cup, his_cup_loose) x her hook (her_hook, her_hook_light) x her point q on
her distal or middle phalanges' palmar skin (k = 3, 2), each seated by place28.grid3_seat (lifted 0-3 cm off his skin, slid +-2 cm along his fingers and +-1.5 cm across) from end28's nominal (q on his proximal phalanges'
palmar skin p, her palm's normal against p's, her fingers the way his point); read by scripts/m5/contact.py's measure in his hand frame.
  .venv/bin/python scratch/m3_dance/grip2/m28/endrel28.py [out=endrel28.json]"""
import os; os.environ.setdefault("OMP_NUM_THREADS", "2")
import sys, json, time
from pathlib import Path
import numpy as np
M28 = Path(__file__).resolve().parent; sys.path.insert(0, str(M28))
import body28 as B, hold28 as H, place28 as PL, phase28 as P8
sys.path.insert(0, str(B.ROOT / "scripts/m5"))
import contact as CT, handgeo as geo
opt = lambda k, d: next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith(k + "=")), d)
OUT = M28 / opt("out", "endrel28.json"); assert OUT.parent == M28; TH = float(opt("th", "180"))


def read(KL, KF, sl, sf, R, W):
    Vl, kl, _ = KL.local(H.SPEC[sl]); Vf, kf, _ = KF.local(H.SPEC[sf]); Vf = Vf @ R.T + W; kf = kf @ R.T + W
    r = CT.measure({"A": Vl, "B": Vf, "AF": KL.T, "BF": KF.T, "kL": geo.kp66(kl, "Left"), "kF": geo.kp66(kf, "Right")}, "Left", "Right", None, False)
    return {"nearest_mm": r["hers"]["nearest_mm"], "deepest_mm": max(r["hers"]["deepest_mm"], r["his"]["deepest_mm"]), "area_1mm_cm2": r["hers"]["area_1mm_cm2"], "never_sandwiched": r["sandwich"]["pass"]["never sandwiched"],
            "sandwiches": r["sandwich"]["sandwiches"], "index_never_over": r["sandwich"]["pass"]["index never over"], "index_on_back_cm2": r["sandwich"]["his_index_on_her_back_cm2"], "by_part_cm2": r["hers"]["by_part_cm2"]}


def main():
    t0 = time.time(); C = B.Couple(); KL, KF = H.Kit(C.L, "Left"), H.Kit(C.F, "Right"); rows = []
    OK = lambda r: r["nearest_mm"] <= 1.0 and r["deepest_mm"] <= 3.0 and r["never_sandwiched"] and r["index_never_over"]
    for sl in ("his_cup_loose", "his_cup"):
        for sf in ("her_hook_light", "her_hook"):
            for kq in (3, 2):
                R, W0, p, q, pn = P8.nominal(KL, KF, sl, sf, TH, kq=kq, kp=1); P = PL.Pair(KL, KF, H.SPEC[sl], H.SPEC[sf]); P.sf_idx = P.sf_idx[::2]; P.sl = P.sl[::2]
                f_ = KL.A[:, 0]; x_ = np.cross(pn, f_)
                W, info, r = PL.grid3_seat(P, R, W0, (pn, f_, x_), ((0.0, 0.03), (-0.02, 0.02), (-0.015, 0.015)), (0.003, 0.005, 0.005), lambda R_, W_: read(KL, KF, sl, sf, R_, W_), OK)
                ok = OK(r)
                rows.append({"spec_l": sl, "spec_f": sf, "kq": kq, "ok": ok, "seat": info, "read": r, "R_rel": R.tolist(), "W_rel": W.tolist(), "p": p.tolist(), "q": q.tolist(), "pn": pn.tolist()})
                print(sl, sf, kq, ok, {k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items() if k != "by_part_cm2"}, round(time.time() - t0), flush=True)
    good = [r for r in rows if r["ok"]]; best = max(good, key=lambda r: r["read"]["area_1mm_cm2"]) if good else min(rows, key=lambda r: (not r["read"]["never_sandwiched"]) * 10 + r["read"]["deepest_mm"])
    OUT.write_text(json.dumps({"th": TH, "chosen": best, "rows": rows, "seconds": time.time() - t0}, indent=1, default=float)); print("chosen", best["spec_l"], best["spec_f"], best["kq"], best["ok"], "wrote", OUT)


if __name__ == "__main__":
    main()
