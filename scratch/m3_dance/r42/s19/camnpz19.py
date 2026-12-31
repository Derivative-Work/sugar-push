"""camnpz19.py (stage 6 step 19, decisions 241; my own script; NOT RUN YET: for kepler, in Blender, after the coordinator's yes):
the camera files of S9.8 and S12.3 as the fourth candidate rendered them, from step 18's candidate cameras, with the same mathutils
code as s18/m5_animatic_end18c.py's CAM18 (so every matrix is the one the candidate's rows held):
  blender -b --factory-startup --python-exit-code 1 --python scratch/m3_dance/r42/s19/camnpz19.py -- <old camera.npz> <cam18 json> <shot> <out npz>
frames, rig_frames, size and sensor_width are the old file's (so time_map maps the same song frames to the same rig time); matrix_world
per frame from the cam18 json (static loc/target, or path keys linear between keys, as end18c); lens = the cam18 json's lens (end18c's
cam["lens"], what the renderer's projections use); lens_frames (S12.3 only) = round(lens_keys at the frame, 4), end18c's per-frame lens.
Writes with np.savez, as scripts/m5/camera_plan.py writes camera files. Refuses to write over a file."""
import sys, os, json
import numpy as np
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index("--") + 1:]
old, cj, sid, out = a
if os.path.exists(out):
    raise SystemExit(f"{out} exists")
Z = np.load(old)
C = json.load(open(cj))[sid]
def _mat(loc, tgt):
    loc, tgt = Vector(loc), Vector(tgt)
    q = (tgt - loc).to_track_quat("-Z", "Y")
    return np.array(Matrix.Translation(loc) @ q.to_matrix().to_4x4())
def _key18(keys, f):
    if f <= keys[0][0]:
        return float(keys[0][1])
    if f >= keys[-1][0]:
        return float(keys[-1][1])
    for (a_, ma), (b_, mb) in zip(keys, keys[1:]):
        if a_ <= f <= b_:
            u = (f - a_) / max(1, b_ - a_)
            u = u * u * u * (u * (6 * u - 15) + 10)
            return float(ma + (mb - ma) * u)
    return float(keys[-1][1])
fr = [int(x) for x in Z["frames"]]
if "path" in C:
    K_ = C["path"]
    def _at(f):
        if f <= K_[0][0]:
            return _mat(K_[0][1], K_[0][2])
        if f >= K_[-1][0]:
            return _mat(K_[-1][1], K_[-1][2])
        for a_, b_ in zip(K_, K_[1:]):
            if a_[0] <= f <= b_[0]:
                u = (f - a_[0]) / (b_[0] - a_[0])
                return _mat([x + (y - x) * u for x, y in zip(a_[1], b_[1])], [x + (y - x) * u for x, y in zip(a_[2], b_[2])])
    mats = np.array([_at(f) for f in fr], float)
else:
    M = _mat(C["loc"], C["target"])
    mats = np.array([M for f in fr], float)
kw = dict(frames=np.array(fr), matrix_world=mats, lens=float(C["lens"]), sensor_width=float(Z["sensor_width"]),
          size=np.array(Z["size"]), rig_frames=np.array(Z["rig_frames"], float))
if C.get("lens_keys"):
    kw["lens_frames"] = np.array([round(_key18(C["lens_keys"], f), 4) for f in fr], float)
np.savez(out, **kw)
print("CAMNPZ19", sid, out, len(fr), "frames", fr[0], fr[-1], "lens", kw["lens"], "lens_frames" in kw,
      "moved_cm_vs_old", round(float(np.abs(mats[:, :3, 3] - np.asarray(Z["matrix_world"])[:, :3, 3]).max()) * 100, 2), flush=True)
