"""His hand joints' least clearance outside the box's side faces (within the faces' rectangle), per finger group."""
import json, sys, numpy as np
d = json.load(open(sys.argv[1] + "/box.json")); Z = np.load(sys.argv[1] + "/verse3/joints.npz")
K = Z["kp_lead0"].astype(float); fr = list(np.asarray(Z["frames"], int)); S = d["size_m"]
grp = {"palm": [0], "thumb": [1, 2, 3, 4], "fingertips": [8, 12, 16, 20], "finger joints": [5, 6, 7, 9, 10, 11, 13, 14, 15, 17, 18, 19]}
res = {g: 9.0 for g in grp}
for r in d["frames"]:
    if r is None or r.get("beat", 0) < 205.2: continue
    i = fr.index(r["frame"])
    C = np.array(r["centre"]); yw = np.radians(r["yaw_deg"])
    fx = np.array([np.cos(yw), np.sin(yw), 0.0]); lx = np.array([-np.sin(yw), np.cos(yw), 0.0]); zx = np.array([0, 0, 1.0])
    for h0 in (24, 45):
        for g, js in grp.items():
            for j in js:
                q = K[i, h0 + j] - C
                if abs(q @ fx) < S["d"] / 2 and abs(q @ zx) < S["h"] / 2:
                    res[g] = min(res[g], abs(q @ lx) - S["w"] / 2)
print(sys.argv[1].split("/")[-1], {g: round(float(v), 4) for g, v in res.items()})
