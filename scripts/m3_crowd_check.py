#!/usr/bin/env python
"""Round 29: bodies through bodies across couples, the solved crowd against itself and against the class (decisions 85).

Every frame of every span, each dancer as capsules on the solved keypoints (head, torso, upper arms, forearms, hands, thighs,
shins, feet), every pair of dancers from different couples whose pelvises are within 1.5 m: the clearance between their
capsules (m; - is into each other). Reports the pairs that touch or pass through (clearance under 0), the near misses (5 to
20 cm, wanted), and the closest per pair.
    .venv/bin/python scripts/m3_crowd_check.py [crowd_root] [class_root] [out.json] [span,span,...]
Round 30: on the clone floor's spans (clones, freeze) the class's lanes are couples like any other (a clones.json beside the
class's joints names who dances with whom), so the class is checked against itself too ("class-class"), the instructor alone.
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "blender"))
import dance_steps as DS  # noqa: E402

CROWD = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "renders/m5/crowd_solved"
CLASS = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "renders/m3/dance_round28"
OUT = Path(sys.argv[3]) if len(sys.argv) > 3 else CROWD / "clearance.json"
SPANS = sys.argv[4].split(",") if len(sys.argv) > 4 else \
    ["verse1", "rotation1", "chorus1", "chorus1_tail", "verse2", "rotation2", "chorus2", "verse3"]
HEAD = [0, 14, 15, 16, 17]
# (a, b, radius): segments between keypoints; "h" the head's centre; "mh" the hips' middle; "rh"/"lh" the hand's middle
SEG = [("h", "h", 0.10), (1, "mh", 0.13), (2, 3, 0.045), (3, 4, 0.035), (5, 6, 0.045), (6, 7, 0.035), (4, "rh", 0.04),
       (7, "lh", 0.04), (8, 9, 0.07), (9, 10, 0.05), (11, 12, 0.07), (12, 13, 0.05), (23, 21, 0.035), (20, 18, 0.035)]
G = DS.Grid(swing=DS.default_cfg()["swing"])


def points(k):
    """k: (n, 66, 3) -> segment ends A, B (n, S, 3) and radii (S,)."""
    ext = {"h": k[:, HEAD].mean(1), "mh": (k[:, 8] + k[:, 11]) / 2, "rh": k[:, 45:66].mean(1), "lh": k[:, 24:45].mean(1)}
    get = lambda x: ext[x] if isinstance(x, str) else k[:, x]
    A = np.stack([get(a) for a, b, r in SEG], 1)
    B = np.stack([get(b) for a, b, r in SEG], 1)
    return A, B, np.array([r for a, b, r in SEG])


def segdist(p1, q1, p2, q2):
    """Closest distances between segments p1-q1 and p2-q2 (broadcast over leading axes)."""
    d1, d2, r = q1 - p1, q2 - p2, p1 - p2
    a = (d1 * d1).sum(-1); e = (d2 * d2).sum(-1); f = (d2 * r).sum(-1)
    c = (d1 * r).sum(-1); b = (d1 * d2).sum(-1)
    den = a * e - b * b
    s = np.where(den > 1e-12, np.clip((b * f - c * e) / np.maximum(den, 1e-12), 0, 1), 0.0)
    t = np.where(e > 1e-12, (b * s + f) / np.maximum(e, 1e-12), 0.0)
    s = np.where(t < 0, np.where(a > 1e-12, np.clip(-c / np.maximum(a, 1e-12), 0, 1), 0.0), s)
    s = np.where(t > 1, np.where(a > 1e-12, np.clip((b - c) / np.maximum(a, 1e-12), 0, 1), 0.0), s)
    t = np.clip(t, 0, 1)
    c1 = p1 + d1 * s[..., None]
    c2 = p2 + d2 * t[..., None]
    return np.linalg.norm(c1 - c2, axis=-1)


def main():
    people = json.loads((CROWD / "people.json").read_text())
    pairs = {}
    near_frames = 0
    seg_names = [f"{a}-{b}" for a, b, r in SEG]
    tot_frames = 0
    for sp in SPANS:
        Jc = np.load(CLASS / sp / "joints.npz")
        fr = np.asarray(Jc["frames"], int)
        kp, couple = {}, {}
        lane_of = {}
        cj = CLASS / sp / "clones.json"
        if cj.exists():
            M = json.loads(cj.read_text())
            for t in M["report"]["placed"]:
                if t["class"]:
                    lane_of[t["lead"]] = lane_of[t["follow"]] = t["slot"]
            lane_of[M["follow"]] = lane_of["lead1"] = "lane1"
            lane_of["instructor"] = "instructor"
        for n in Jc["names"]:
            n = str(n)
            kp[n] = Jc[f"kp_{n}"].astype(np.float64)
            # (the class against itself is the class's own checks', but on the clone floor, where its lanes are couples)
            couple[n] = f"class:{lane_of[n]}" if n in lane_of else "class"
        p = CROWD / sp / "joints.npz"
        if p.exists():
            Z = np.load(p)
            if not np.array_equal(np.asarray(Z["frames"], int), fr):
                raise SystemExit(f"{sp}: the crowd's frames differ from the class's")
            for n in Z["names"]:
                n = str(n)
                kp[n] = Z[f"kp_{n}"].astype(np.float64)
                couple[n] = people[n]["slot"]
        names = list(kp)
        AB = {n: points(kp[n]) for n in names}
        pel = np.stack([(kp[n][:, 8] + kp[n][:, 11])[:, :2] / 2 for n in names], 1)      # (F, D, 2)
        tot_frames += len(fr)
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                a, b = names[i], names[j]
                if couple[a] == couple[b]:
                    continue
                dd = np.linalg.norm(pel[:, i] - pel[:, j], axis=1)
                m = np.nonzero(np.isfinite(dd) & (dd < 1.5))[0]
                if not len(m):
                    continue
                Aa, Ba, ra = AB[a]
                Ab, Bb, rb = AB[b]
                D = segdist(Aa[m][:, :, None], Ba[m][:, :, None], Ab[m][:, None, :], Bb[m][:, None, :])
                cl = D - ra[None, :, None] - rb[None, None, :]
                mn = cl.reshape(len(m), -1).min(1)
                k = int(np.argmin(mn))
                arg = int(np.argmin(cl[k]))
                si, sj = divmod(arg, len(SEG))
                key = f"{a}|{b}"
                kind_ = "class-class" if couple[a].startswith("class") and couple[b].startswith("class") else \
                    "crowd-class" if couple[a].startswith("class") or couple[b].startswith("class") else "crowd-crowd"
                rec = pairs.setdefault(key, {"a": a, "b": b, "class": kind_, "min_m": 9.0, "at": None, "frames_under_0": 0,
                                             "frames_near_5_20": 0, "deepest_parts": None})
                rec["frames_under_0"] += int((mn < 0).sum())
                rec["frames_near_5_20"] += int(((mn >= 0.05) & (mn <= 0.20)).sum())
                if mn[k] < rec["min_m"]:
                    f_ = int(fr[m[k]])
                    rec.update(min_m=round(float(mn[k]), 4), at=f"{sp} frame {f_} beat {G.beat_at(f_ / 30.0):.2f}",
                               deepest_parts=f"{seg_names[si]} / {seg_names[sj]}")
        print(f"{sp}: {len(names)} dancers, {len(fr)} frames", flush=True)
    rows = sorted(pairs.values(), key=lambda r: r["min_m"])
    out = {"_what": __doc__.split("\n\n")[0], "frames": tot_frames,
           "pairs_checked": len(rows),
           "through": [r for r in rows if r["min_m"] < 0],
           "under_0_by_class": {c: sum(1 for r in rows if r["min_m"] < 0 and r["class"] == c)
                                for c in ("crowd-crowd", "crowd-class", "class-class")},
           "pair_frames_under_0": sum(r["frames_under_0"] for r in rows),
           "near_misses_5_20cm_pairs": sum(1 for r in rows if 0.05 <= r["min_m"] <= 0.20),
           "closest": rows[:25]}
    OUT.write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k not in ("closest", "through")}, indent=1))
    for r in rows[:15]:
        print(r)


if __name__ == "__main__":
    main()
