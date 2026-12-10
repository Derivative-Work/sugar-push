"""Round 27: which of swivelfix20's hand-only (ok11) failures sit at a cut wrist. For every failing key, half and sample of a measure
folder (m20/swivel_*/<chain>.json and its saved meshes), the hand meshes' skin points deeper than 3 mm inside the other hand (contact.py's
rule: the winding number with the cut wrist capped, the distance to the skin with the cut ring's triangles left out), and how far each
lies from the other hand's cut ring. A failure is "at a cut wrist" when every point deeper than 3 mm lies within 2.5 cm of the other
hand's cut ring (the capped ring reads as deep as it is wide: stage 3s, production log 171-172); else "not at a cut". Sandwiches and the
other absolute failures are listed as they are.
  .venv/bin/python scratch/m3_dance/grip2/m23/cut27.py <m20/swivel_x/<chain>.json> [out=<m23/cut27_x.json>]"""
import os as _os; _os.environ.setdefault("OMP_NUM_THREADS", "2")
import sys, json
from pathlib import Path
import numpy as np
M23 = Path(__file__).resolve().parent; ROOT = M23.parents[3]; sys.path.insert(0, str(ROOT / "scripts/m5"))
import handgeo as geo
RING = 0.025


def deep_points(V, T, Vo, To):
    ti, bc, ar = geo.sample(V, T, 0.0015); bd = geo.boundary(T, len(V)); keep = ~bd[T[ti]].any(1); Q = geo.at(V, T, ti[keep], bc[keep])
    d, _, _ = geo.signed(Q, Vo, To); m = d < -0.003; bdo = geo.boundary(To, len(Vo)); ring = Vo[bdo]
    if not m.any(): return 0.0, None, 0
    dr = np.min(np.linalg.norm(Q[m][:, None] - ring[None], axis=2), axis=1); return float(-d.min() * 1000), float(dr.max() * 100), int(m.sum())


if __name__ == "__main__":
    CP = Path(sys.argv[1]).resolve(); M = json.loads(CP.read_text()); D = CP.parent; out = []
    opt = lambda k, d=None: next((x.split("=", 1)[1] for x in sys.argv[2:] if x.startswith(k + "=")), d)
    items = [("key", k) for k in M["keys"]] + [("sample", s_) for s_ in M.get("samples", []) if not s_.get("same_as_key")]
    for kind, r in items:
        if r.get("ok11", True): continue
        z = np.load(D / r["npz"]); A, B, TA, TB = z["A"].astype(float), z["B"].astype(float), geo.tri(z["AF"]), geo.tri(z["BF"])
        dh, rh, nh = deep_points(B, TB, A, TA); dl, rl, nl = deep_points(A, TA, B, TB)
        at_cut = (dh <= 3.0 or (rh is not None and rh <= 100 * RING)) and (dl <= 3.0 or (rl is not None and rl <= 100 * RING)) and max(dh, dl) > 3.0
        rec = {"kind": kind, "turn_deg": r.get("turn_deg"), "count": round(2.75 + float(r.get("turn_deg", 0)) / 100.0, 3), "frame": r.get("frame"), "deepest_mm": r.get("deepest_mm"), "deepest_at": r.get("deepest_at"),
               "absolute_ok": r.get("absolute_ok"), "sandwiches": r.get("sandwiches"), "hers_in_his": {"deepest_mm": round(dh, 2), "points_past_3mm": nh, "farthest_from_his_cut_ring_cm": None if rh is None else round(rh, 1)},
               "his_in_hers": {"deepest_mm": round(dl, 2), "points_past_3mm": nl, "farthest_from_her_cut_ring_cm": None if rl is None else round(rl, 1)},
               "depth_at_a_cut_wrist": bool(at_cut) if max(dh, dl) > 3.0 else None}
        out.append(rec); print(kind, rec["count"], r.get("deepest_mm"), r.get("deepest_at"), "cut" if at_cut else ("-" if max(dh, dl) <= 3.0 else "NOT AT A CUT"), rh, rl, (r.get("sandwiches") or [])[:1], flush=True)
    o = M23 / (opt("out") or f"cut27_{CP.parent.name}.json"); assert o.parent == M23
    o.write_text(json.dumps({"measure": str(CP.relative_to(ROOT)), "rule": __doc__.split("  .venv")[0].strip(), "failures": out}, indent=0)); print(o, len(out), "failures;", sum(1 for x in out if x["depth_at_a_cut_wrist"]), "at a cut wrist;", sum(1 for x in out if x["depth_at_a_cut_wrist"] is False), "not")
