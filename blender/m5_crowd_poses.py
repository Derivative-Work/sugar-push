"""M5 crowd recast (decisions 86, proposal 175): the solved crowd's poses over a beat window, for the dressing.

The rig's crowd solve (blender/dance_crowd.py, round 29) writes only keypoints (renders/m5/crowd_solved/<span>/joints.npz);
the bone rotations live in the solve itself. This runs the rig's own solve for one crowd group over a window, exactly as
dance_crowd.solve does (CrowdFloor from the group's cached footwork plan, contacts on), read-only on every rig file, and
saves each dancer's pose: the keyed bones' quaternions and the hips' location per frame (dance_body.Rec, what the solve
keys), every other bone's static basis (the finger curls), the arm scales (dance_body.scale_arms) and the 66 keypoints per
frame, so the dressing can re-pose the solve figure's rig without solving again. Where the window overlaps a span the rig
exported, the keypoints are compared with renders/m5/crowd_solved/<span>/joints.npz.

Usage (repo root): blender -b --factory-startup -t 3 --python blender/m5_crowd_poses.py -- <b0> <b1> <groups,...> [tag]
Writes renders/m5/crowd_cast/poses/<tag>_g<g>.npz and <tag>_g<g>.json.
"""
import json
import sys
import time
from pathlib import Path

import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import dance as DA  # noqa: E402
import dance_body as DB  # noqa: E402
import dance_crowd as DC  # noqa: E402

OUT = ROOT / "renders" / "m5" / "crowd_cast" / "poses"


def run(b0, b1, g, tag):
    DC.crowd_posing(DA)
    cfg = DA.cfg_load()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = 30
    t0 = time.time()
    span = (DC.beat_bar(b0), DC.beat_bar(b1))
    fl = DC.CrowdFloor(cfg, span, g)
    fl.solve(checks=False, contacts=True)
    t1 = time.time()
    frames = np.array(fl.frames, int)
    arrays, meta = {"frames": frames}, {"span": list(span), "beats": [b0, b1], "group": g, "frames": [int(frames[0]), int(frames[-1])],
                                       "dancers": {}, "solve_s": round(t1 - t0, 1)}
    for name, d in fl.dancers.items():
        rec, rig = d.rec, d.rig
        keyed = list(rec.bones)
        Q = np.array([rec.q[b] for b in keyed], np.float32).transpose(1, 0, 2)          # F x nb x 4
        L = np.array([rec.l[b] for b in rec.loc], np.float32).transpose(1, 0, 2)        # F x nl x 3
        static = [pb.name for pb in rig.pose.bones if pb.name not in keyed]
        S = np.array([np.array(rig.pose.bones[b].matrix_basis) for b in static], np.float32)
        K = np.asarray(fl.kp[name], np.float32) if hasattr(fl, "kp") and name in getattr(fl, "kp", {}) else None
        arrays[f"q_{name}"] = Q
        arrays[f"l_{name}"] = L
        arrays[f"s_{name}"] = S
        if K is not None:
            arrays[f"kp_{name}"] = K
        meta["dancers"][name] = {"person": int(d.track.person) if hasattr(d, "track") else None, "keyed": keyed, "loc": list(rec.loc),
                                 "static": static, "arm_scale": json.loads(rig.get("dance_bone_scale", "{}")),
                                 "matrix_world": [list(r) for r in rig.matrix_world]}
    # the rig's own export, where the window overlaps it: the same solve should give the same points
    cmp = {}
    for sp in DC.SPANS:
        p = ROOT / "renders" / "m5" / "crowd_solved" / sp / "joints.npz"
        if not p.exists():
            continue
        Z = np.load(p)
        fr = np.asarray(Z["frames"], int)
        both = np.intersect1d(fr, frames)
        if not len(both):
            continue
        ia = np.searchsorted(frames, both)
        ib = np.searchsorted(fr, both)
        worst = 0.0
        n = 0
        for name in fl.dancers:
            k = f"kp_{name}"
            if k not in Z.files or f"kp_{name}" not in arrays:
                continue
            a = arrays[k][ia]
            b = Z[k][ib]
            ok = np.isfinite(b).all(axis=(1, 2))
            if ok.any():
                worst = max(worst, float(np.abs(a[ok] - b[ok]).max()))
                n += 1
        cmp[sp] = {"frames": [int(both[0]), int(both[-1])], "dancers": n, "max_abs_m": round(worst, 6)}
    meta["vs_rig_export"] = cmp
    OUT.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT / f"{tag}_g{g}.npz", **arrays)
    (OUT / f"{tag}_g{g}.json").write_text(json.dumps(meta, indent=1))
    print(f"M5POSES g{g} {span}: {len(fl.dancers)} dancers, {len(frames)} frames, solve {t1 - t0:.0f} s; vs export {cmp}",
          flush=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    b0, b1 = int(argv[0]), int(argv[1])
    tag = argv[3] if len(argv) > 3 else f"b{b0}_{b1}"
    for g in [int(x) for x in argv[2].split(",")]:
        run(b0, b1, g, tag)


if __name__ == "__main__":
    main()
