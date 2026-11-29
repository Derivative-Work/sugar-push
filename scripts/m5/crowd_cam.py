"""M5 photographic crowd, research part 1, thread 3: a tighter one-tile framing of S1.2 (about 50 mm) from the entrance
end, on part F's packed floor (renders/m4/crowd/take_f/joints.npz, the M4 floor; take_f's layout). One tile, so no
seams, and people big enough for FLUX.2 and LTX-2.3 to draw at the take's own 1280 x 704.

A camera passes when, at every 8th frame of S1.2c's window (1696-1816):
- the clock, the arch's crown and the screen are in frame (part F's landmark points);
- the main couple (the Follow and Lead 2) is at least 70% in frame (head to hips or knees; a long lens from eye height
  can't hold the clock and their feet together), at most 60% hidden by nearer dancers and the Follow herself at most
  40% (from the entrance end four or five rows of couples stand between; at 15% nothing passed, and the cameras that
  passed at 45% stood under the mezzanine's frieze), with no near bulb's glow on them;
- no dancer comes within 2 m of the camera (the takes' crew space).
Under the south mezzanine its slab's front edge must stay above the frame. It is scored by how packed it reads (people
with their head in frame and nearer than 20 m), the longer lens, the dark-skinned dancers in view (the crowd's and the
class's in M5's working cast: at most 30% hidden, in frame), the mixed-role couples in view, and the main couple's and
the Follow's occlusion. -> renders/m5/crowd/cam_search.json (top 40).

Usage: .venv/bin/python -I scripts/m5/crowd_cam.py [frame step, default 8] [processes, default 4]
"""
import itertools
import json
import math
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "m4"))
import take_f as T  # noqa: E402

OUT = ROOT / "renders" / "m5" / "crowd"
TF = ROOT / "renders" / "m4" / "crowd" / "take_f"
CAST = json.loads((ROOT / "config" / "m5_cast.json").read_text())
# the dark-skinned dancers: the crowd's (the M4 floor's skin ID render: the library's darkskinned textures) and the
# class's in M5's working cast
_SK = json.loads((ROOT / "renders" / "m4" / "crowd" / "probe_c" / "wide_entrance" / "skin_1x_ids.json").read_text())
DARK = sorted({v["who"] for v in _SK["codes"].values() if "darkskinned" in v.get("desc", {}).get("skin_tex", "")
               and not v["who"].startswith(("room:", "class:"))} |
              {f"class:{n}" for n, v in CAST["dancers"].items() if v.get("skin") == "dark"})
J = dict(np.load(TF / "joints.npz"))       # read whole (a lazy NpzFile shares one handle across the pool)
NAMES = [str(x) for x in J["names"]]
FRAMES = [int(f) for f in J["frames"]]
LAYOUT = json.loads((TF / "layout.json").read_text())
PATS = LAYOUT["views"]["2015"]["patterns"]
MIXED = [c for c, p in PATS.items() if p != "MW"]
B = T.bulbs()
CLOCK, ARCH = (-9.82, 0.0, 7.0), (0.0, 16.0, 7.0)


def aim_for(loc, lens):
    """The azimuth halfway between the clock and the arch's crown, the pitch that puts the clock just under the top
    (90% of the half field above the centre)."""
    az = [math.degrees(math.atan2(p[1] - loc[1], p[0] - loc[0])) for p in (CLOCK, ARCH)]
    a = (az[0] + az[1]) / 2
    vf = math.degrees(math.atan(9.9 / lens))          # half the vertical field (36 x 19.8 mm at 1280 x 704)
    d = math.hypot(CLOCK[0] - loc[0], CLOCK[1] - loc[1])
    el = math.degrees(math.atan2(CLOCK[2] - loc[2], d))
    return a, el - 0.90 * vf, abs(az[0] - az[1])


def evaluate(args):
    x, y, z, lens, daz, dp = args
    loc = [x, y, z]
    a, p, spread = aim_for(loc, lens)
    if spread > 2 * math.degrees(math.atan(18 / lens)) - 4:
        return None
    C = T.cam_from(loc, a + daz, p + dp, lens, 2.0)
    lm = T.landmarks_in(C)
    if not (lm["clock"] and lm["arch_top"] and lm["screen"]):
        return None
    # under the south mezzanine (y -16 to -13) its front, the frieze down to 3.3 m (config/ballroom.json frieze.z),
    # must stay above the frame (the first preview, at 3.2 m and checked against the slab at 3.9 m, lost the top 40% of
    # the frame to it)
    if y < -12.9:
        el = math.degrees(math.atan2(3.3 - z, -13.0 - y))
        if el < C["aim_deg"][1] + math.degrees(math.atan(9.9 / lens)) + 1:
            return None
    targets = {"main": T.MAIN, "her": T.MAIN[:1], **{n: [n] for n in DARK}, **{c: [f"{c}:lead", f"{c}:follow"] for c in MIXED}}
    rows = []
    near_min = 99.0
    for f in range(1696, 1817, STEP):
        k = FRAMES.index(f)
        P = np.array([J[f"kp_{i}"][k][1] for i in range(len(NAMES))])
        near_min = min(near_min, float(np.min(np.hypot(P[:, 0] - x, P[:, 1] - y))))
        if near_min < 2.0:
            return None
        ev = T.frame_eval(C, J, NAMES, FRAMES, f, targets, B)
        m = ev["main"]
        if m is None or m["in_frame"] < 0.7 or m["occ"] > 0.6 or m["glow"] > 0 or ev["her"]["occ"] > 0.4:
            return None
        heads = 0
        for i in range(len(NAMES)):
            px, zz = T.project(C, [J[f"kp_{i}"][k][0]])
            heads += bool(0.5 < zz[0] < 20 and 0 <= px[0, 0] < T.W and 0 <= px[0, 1] < T.H)
        dark = [n for n in DARK if ev.get(n) and ev[n]["in_frame"] >= 0.85 and ev[n]["occ"] <= 0.3]
        mixed = [c for c in MIXED if ev.get(c) and ev[c]["in_frame"] >= 0.85 and ev[c]["occ"] <= 0.3]
        rows.append({"f": f, "main_occ": m["occ"], "her_occ": ev["her"]["occ"], "main_px": m["px"], "main_x": m["x"], "heads": heads,
                     "dark": dark, "mixed": mixed})
    occ = max(r["main_occ"] for r in rows)
    her = max(r["her_occ"] for r in rows)
    heads = float(np.mean([r["heads"] for r in rows]))
    dark_min = min(len(r["dark"]) for r in rows)
    dark_mean = float(np.mean([len(r["dark"]) for r in rows]))
    mixed_mean = float(np.mean([len(r["mixed"]) for r in rows]))
    # packed first, then a dark-skinned dancer in view at every frame, the roles, the couple clear
    score = heads / 40 + 0.1 * min(dark_min, 5) + 0.3 * min(mixed_mean, 2) - occ - 2 * her + (lens - 40) / 10
    return {"score": round(score, 3), "cam": C, "params": dict(x=x, y=y, z=z, lens=lens, daz=daz, dp=dp),
            "main_occ_max": occ, "her_occ_max": her, "main_px": float(np.mean([r["main_px"] for r in rows])),
            "main_x": float(np.mean([r["main_x"] for r in rows])), "heads_mean": round(heads, 1),
            "dark_min": dark_min, "dark_mean": round(dark_mean, 2), "mixed_mean": round(mixed_mean, 2),
            "crew_m": round(near_min, 2), "dark_seen": sorted({n for r in rows for n in r["dark"]}),
            "mixed_seen": sorted({c for r in rows for c in r["mixed"]})}


STEP = int(sys.argv[1]) if len(sys.argv) > 1 else 8

if __name__ == "__main__":
    nproc = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    # the east side of the entrance end: from the west the clock and the arch spread wider than the lens and the
    # couple (mid-floor, x 0) falls off the right edge (a first grid over x -6 to 6 found none)
    grid = list(itertools.product([-2.0, -1.0, 0.0, 1.0, 2.0, 3.0, 4.0, 5.0], [-15.8, -15.2, -14.6, -13.9, -12.9],
                                  [1.7, 2.0, 2.3, 2.6, 3.0, 3.5, 4.0], [40, 42, 45, 48, 50], [-3, -1.5, 0, 1.5, 3],
                                  [-1.0, 0.0]))
    with Pool(nproc) as pool:
        res = [r for r in pool.map(evaluate, grid, chunksize=8) if r]
    res.sort(key=lambda r: -r["score"])
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "cam_search.json").write_text(json.dumps({"grid": len(grid), "passed": len(res), "dark": DARK,
                                                     "mixed": MIXED, "top": res[:40]}, indent=1))
    print(len(grid), "cameras tried,", len(res), "pass")
    for r in res[:12]:
        print(r["score"], r["params"], "occ", r["main_occ_max"], "her", r["her_occ_max"], "px", round(r["main_px"]), "heads", r["heads_mean"],
              "dark", r["dark_min"], r["dark_mean"], "mixed", r["mixed_mean"], "crew", r["crew_m"], r["dark_seen"])
