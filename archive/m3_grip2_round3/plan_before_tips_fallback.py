"""A relative hold (pose.py's json) put between lead2 and follow3 at the shots' frames: arms by place.py, every bone's world matrix for
Blender (apply.py), and the hands' meshes for contact.py. The other joined pair (his right, her left), where it is joined, gets the hold's
mirror image (polished on its own meshes: <pose>_m.json, where there is one).
  .venv/bin/python scratch/m3_dance/grip2/plan.py <name> <stretch.json> <compress.json> <tilt> [--only S4.2:1516,...]
-> plans/<name>.json, mesh/<name>_<shot>_<frame>.npz"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import numpy as np
import torch
from hm import Person, axes, joint_axes, fk, skin, FING, F4, D, raxis
from pose import Hold, HoldM, load, mirrored
import place as PL
import arm as ARM
SHOTS = [("S4.2", 1516, "chorus1", "stretch"), ("S4.2", 1548, "chorus1", "compress"), ("S3.2", 1195, "rotation1", "stretch"), ("S3.2", 1207, "rotation1", "stretch")]
CAMS = json.loads((HERE / "cams.json").read_text())
ROOT = HERE.parents[2]
_P = {}


def person(who, side, span):
    k = (who, side, span)
    if k not in _P: _P[k] = Person(who, side, span)
    return _P[k]


def tips(P):
    Z = np.load(ROOT / f"renders/m3/dance/{P.span}/joints.npz"); k = Z[f"kp_{P.who}"][len(Z["frames"]) // 2].astype(float); h = k[(24 if P.side == "Left" else 45):][:21]
    return {f: float(np.linalg.norm(h[4 + 4 * i] - h[3 + 4 * i])) for i, f in enumerate(FING)}


def rel_pose(q, tilt, H):
    """her hand's 4x4 in his hand bone's frame"""
    _, _, ML, MF = H.hands(dict(q, tilt=0)); return np.linalg.inv(ML[H.L.side + "Hand"].numpy()) @ MF[H.F.side + "Hand"].numpy()


def finger_basis(P, ang, mirror):
    """the fingers' local rotations from rest (3x3 per bone), as fk() makes them"""
    if not hasattr(P, "jax"): P.jax, P.jrest = joint_axes(P)
    from hm import rx, ry, rz
    out = {}
    for f in FING:
        a = np.asarray(ang[f], float) * np.pi / 180
        for k in (1, 2, 3):
            b = f"{P.side}Hand{f}{k}"
            if f == "Thumb":
                y, z = a[1], a[2]
                R = (rx(torch.tensor(a[0])) @ ry(torch.tensor(y)) @ rz(torch.tensor(z))) if k == 1 else rx(torch.tensor(-a[k + 1]))
            else:
                ax, sp = P.jax[b]; R = raxis(ax, torch.tensor(a[k - 1]))
                if k == 1: R = raxis(sp, torch.tensor(a[3])) @ R
            out[b] = R.numpy()[:3, :3]
    return out


def kp66(P, M, t):
    k = np.full((66, 3), np.nan); b0 = 24 if P.side == "Left" else 45; k[b0] = M[f"{P.side}Hand"][:3, 3]; tl = tips(P)
    for i, f in enumerate(FING):
        for j in (1, 2, 3): k[b0 + 4 * i + j] = M[f"{P.side}Hand{f}{j}"][:3, 3]
        m = M[f"{P.side}Hand{f}3"]; k[b0 + 4 * i + 4] = m[:3, 3] + ARM.unit(m[:3, 1]) * tl[f]
    return k


def build(P, o, ang, mirror):
    """bones' world matrices of one arm and hand, and the hand's skin"""
    s = P.side; M = {s + "Arm": o["A"], s + "ForeArm": o["F"], s + "Hand": o["H"]}; fb = finger_basis(P, ang, mirror)
    for f in FING:
        par = s + "Hand"
        for k in (1, 2, 3):
            b = f"{s}Hand{f}{k}"; X = np.eye(4); X[:3, :3] = fb[b]; M[b] = M[par] @ P.off[b] @ X; par = b
    K = {b: M[b] @ P.rinv[P.bi[b]] for b in M}; W = P.W.numpy(); V4 = P.V4.numpy(); Ks = np.stack([K[b] for b in P.hb] + [K[s + "ForeArm"]])
    return M, fb, np.einsum("vb,bij,vj->vi", W, Ks, V4)[:, :3]


def main(name, fs, fc, tilt, only=None, save=True):
    HH = {False: Hold(), True: HoldM()}; Q = {"stretch": json.loads(Path(fs).read_text()), "compress": json.loads(Path(fc).read_text())}; QM = {k: (json.loads(Path(f.replace(".json", "_m.json")).read_text()) if Path(f.replace(".json", "_m.json")).exists() else None) for k, f in (("stretch", fs), ("compress", fc))}; out = {"name": name, "tilt": tilt, "pose": Q, "pose_other": QM, "frames": {}}
    (HERE / "plans").mkdir(exist_ok=True); (HERE / "mesh").mkdir(exist_ok=True)
    for sid, fr, span, ten in SHOTS:
        if only and f"{sid}:{fr}" not in only: continue
        t = CAMS[f"{sid} {fr}"]["t"]; row = {"t": t, "tension": ten, "pairs": {}}
        for mirror, (sl, sf) in ((False, ("Left", "Right")), (True, ("Right", "Left"))):
            L, F = person("lead2", sl, span), person("follow3", sf, span); sL, sF = PL.state(L, t), PL.state(F, t)
            apart = float(np.linalg.norm(sL["H"][:3, 3] - sF["H"][:3, 3]))
            if mirror and apart > 0.22: row["other_pair"] = f"not joined ({100 * apart:.1f} cm between the wrists)"; continue
            q = load(Q[ten]) if not mirror else (load(QM[ten]) if QM[ten] else mirrored(load(Q[ten]))); Rel = rel_pose(q, tilt, HH[mirror]); x, c, o = PL.place(sL, sF, Rel, tilt, sides=(sl, sf)); pr = {"cost": c, "x": list(map(float, x)), "persons": {}}
            MM, VV = {}, {}
            for key, P, k in (("lead2", L, "L"), ("follow3", F, "F")):
                ang = {f: q[k + f].numpy() for f in FING}; M, fb, V = build(P, o[k], ang, mirror); MM[k], VV[k] = M, V
                e = o[k]; pr["persons"][key] = {"side": P.side, "world": {b: M[b].tolist() for b in (P.side + "Arm", P.side + "ForeArm", P.side + "Hand")}, "basis": {b: r.tolist() for b, r in fb.items()},
                                                "wrist_flex": round(e["flex"], 1), "wrist_dev": round(e["dev"], 1), "wrist_bend": round(e["bend"], 1), "reach": round(e["ratio"], 3), "elbow_moved_cm": round(100 * float(np.linalg.norm(e["E"] - e["E0"])), 1),
                                                "wrist_moved_cm": [round(100 * float(v), 1) for v in e["H"][:3, 3] - (sL if k == "L" else sF)["H"][:3, 3]], "wrist_missed_mm": round(1000 * e["miss"], 2)}
            pr["wrist_dz_cm"] = round(100 * float(o["F"]["H"][2, 3] - o["L"]["H"][2, 3]), 1); pr["centre"] = ((VV["L"].mean(0) + VV["F"].mean(0)) / 2).tolist()
            row["pairs"]["mirror" if mirror else "main"] = pr
            if save:
                cam = CAMS[f"{sid} {fr}"]; np.savez(HERE / "mesh" / f"{name}_{sid}_{fr}{'_other' if mirror else ''}.npz", A=VV["L"], B=VV["F"], AF=L.T, BF=F.T, kL=kp66(L, MM["L"], t), kF=kp66(F, MM["F"], t), cam_M=np.array(cam["M"]), cam_lens=cam["lens"], cam_sw=cam["sw"])
            print(name, sid, fr, ten, "mirror" if mirror else "main", f"cost {c:.2f}", {k: {a: v[a] for a in ("wrist_flex", "wrist_dev", "wrist_bend", "reach", "elbow_moved_cm", "wrist_moved_cm", "wrist_missed_mm")} for k, v in pr["persons"].items()}, "wrist dz", pr["wrist_dz_cm"], flush=True)
        out["frames"][f"{sid}:{fr}"] = row
    (HERE / "plans" / f"{name}.json").write_text(json.dumps(out)); return out


if __name__ == "__main__":
    av = sys.argv[1:]; only = None
    if "--only" in av: i = av.index("--only"); only = av[i + 1].split(","); del av[i:i + 2]
    main(av[0], av[1], av[2], float(av[3]), only)
