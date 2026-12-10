"""Round 27, phase C, stage 1: is there, at each frame, any pose of her hand touching his and any elbow on her circle that the shoulder
model (m23/shoulder27.py: joints.py with a 1-degree margin, the reach cone, her elbow beside her head) allows, on QH8a6 at 60 with his
hand as played (turned about his forearm by turn=)? Optimistic: her hand touches his at one point pair (one of her contact points on one
of his skin points, her surface's normal against his, spun about it every spin= degrees and tilted 0 or tilt= degrees four ways), with
no check that the rest of her hand stays out of his (stage 2 seats the survivors). Pose set in his hand bone's frame, from the hand kit
(m23/hk27.py): his skin points (no thumb) voxelled at vox= cm, her palm and finger pads (shapes=).
Writes m23/feas27_<tag>.npz (the pose set; per frame the free states: pose, elbow angle, margin, comfort, elbow right) and .json (per
frame the counts with each layer of the model: in reach, joints.py + margin, + the reach cone, + the elbow rules).
  .venv/bin/python scratch/m3_dance/grip2/m23/feas27.py tag=<tag> [f0=1232] [f1=1320] [every=1] [turn=0] [vox=1.5] [spin=20] [tilt=30]
      [shapes=C,H] [estep=15] [keep=400] [part=i/n]"""
import os as _os; _os.environ.setdefault("OMP_NUM_THREADS", "2")
import sys, json, math, time
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Rn
M23 = Path(__file__).resolve().parent; M20 = M23.parent / "m20"; ROOT = M23.parents[3]
for p_ in (str(M20), str(M23), str(ROOT / "scripts/m5")): sys.path.insert(0, p_)
import joints as J, gridsum20 as GS, shoulder27 as SH, hk27
from jointfree23 import JF
_a = list(sys.argv); opt = lambda k, d=None: next((x.split("=", 1)[1] for x in _a if x.startswith(k + "=")), d)
TAG = opt("tag"); assert TAG; PART = opt("part"); sfx = "" if not PART else "_p" + PART.replace("/", "of")
OUTZ = M23 / f"feas27_{TAG}{sfx}.npz"; OUTJ = M23 / f"feas27_{TAG}{sfx}.json"; assert OUTZ.parent == M23 == OUTJ.parent
F0, F1, EVERY = int(opt("f0", 1232)), int(opt("f1", 1320)), int(opt("every", 1)); TURN = float(opt("turn", 0)); VOX = float(opt("vox", 1.5)) / 100; SPIN = float(opt("spin", 20)); TILT = float(opt("tilt", 30))
SHAPES = opt("shapes", "C,H").split(","); ESTEP = float(opt("estep", 15)); KEEP = int(opt("keep", 400))
K = hk27.load()
def voxel(P, v):
    key = np.floor(P / v).astype(int); _, idx = np.unique(key, axis=0, return_index=True); return np.sort(idx)
# his contact points: his skin, no thumb, not the wrist's end of his palm
hm = (~np.char.startswith(K["his_part"], "HandThumb")) & ~((K["his_part"] == "Hand") & (K["his_p"][:, 1] < 0.03)); hi = np.flatnonzero(hm); hi = hi[voxel(K["his_p"][hi], VOX)]
HP, HN = K["his_p"][hi], K["his_n"][hi]
# her contact points per shape: the palm's middle (volar) and the pads of her index, middle and ring fingers' middle and end bones
POSES = []          # (shape, her point id, his point id, R (3x3), t)
for s in SHAPES:
    P, N, part, vol = K[f"her_{s}_p"], K[f"her_{s}_n"], K["her_part"], K["her_vol"]; cand = []
    m = (part == "Hand") & (vol > 0.6) & (P[:, 1] > 0.03) & (P[:, 1] < 0.08)
    for sel in (m, *[(part == f"Hand{f}{j}") & (vol > 0.6) for f in ("Index", "Middle", "Ring") for j in (2, 3)]):
        ii = np.flatnonzero(sel)
        if len(ii): c = P[ii].mean(0); j = ii[np.argmin(np.linalg.norm(P[ii] - c, axis=1))]; cand.append(j)
    for j in cand:
        ph, nh = P[j], N[j]
        for k_, (pl, nl) in enumerate(zip(HP, HN)):
            R0 = Rn.align_vectors([-nl], [nh])[0].as_matrix()          # (her normal onto minus his)
            e1 = np.cross(nl, [1.0, 0, 0]); e1 = e1 / np.linalg.norm(e1) if np.linalg.norm(e1) > 0.1 else np.cross(nl, [0, 1.0, 0]) / np.linalg.norm(np.cross(nl, [0, 1.0, 0])); e2 = np.cross(nl, e1)
            tilts = [np.eye(3)] + ([Rn.from_rotvec(ax * math.radians(TILT)).as_matrix() for ax in (e1, -e1, e2, -e2)] if TILT > 0 else [])
            for psi in np.arange(0, 360, SPIN):
                Rs = Rn.from_rotvec(nl * math.radians(psi)).as_matrix() @ R0
                for Rt in tilts:
                    R = Rt @ Rs; t = pl - R @ ph; POSES.append((s, j, int(hi[k_]), R, t))
NP = len(POSES); PR = np.stack([p[3] for p in POSES]); PT = np.stack([p[4] for p in POSES]); print(len(HP), "his points,", NP, "poses", flush=True)
Q = GS.qrows("QH8a6")["lead2/follow3 at 60"]; ROWS = {r["frame"]: r for r in Q["rows"]}; jf = JF("QH8a6")
Zc = np.load(ROOT / "scratch/m3_dance/r42/rx/QH8a6r/joints.npz"); FC = [int(x) for x in Zc["frames"]]; KF, KL = np.asarray(Zc["kp_follow3"], float), np.asarray(Zc["kp_lead2"], float)
kn = jf.kn["60"] if jf._setup("60") is None else None
frames = [f for f in range(F0, F1 + 1, EVERY) if f in ROWS]
if PART: i_, n_ = (int(x) for x in PART.split("/")); frames = frames[i_::n_]
res = {"opts": _a[1:], "his_points": len(HP), "poses": NP, "frames": {}}; keepz = {}
EL = np.radians(np.arange(0, 360, ESTEP))
for f in frames:
    t0 = time.time(); r = ROWS[f]; R_, t_, T = jf.world(f); kh = KL[FC.index(f)]
    if TURN:
        ax = J._n(kh[7] - kh[6]); Ra = J._rot(ax, TURN); R_, t_ = Ra @ R_, Ra @ t_ + (kh[7] - Ra @ kh[7])
    k = KF[FC.index(f)]; _, O = J.thorax(k[2], k[5], k[1], k[8], k[11]); head = (k[16] + k[17]) / 2; hw = np.linalg.norm(k[16] - k[17]) / 2
    S = R_ @ np.asarray(r["her_shoulder_in_his_hand"], float) + t_; a_, b_ = float(r["upper_arm_m"]), float(r["forearm_m"])
    W = PT @ R_.T + t_; Rw = R_[None] @ PR; Ik, Mk, Lk = (np.einsum("nij,j->ni", Rw, kn[j]) + W for j in (1, 2, 3))
    d = W - S; L = np.linalg.norm(d, axis=1); reach = (L < a_ + b_ - 1e-4) & (L > abs(a_ - b_) + 1e-4); ix = np.flatnonzero(reach)
    cnt = {"in_reach": int(reach.sum()), "joints": 0, "joints_cone": 0, "all": 0}; best = []
    for c0 in range(0, len(ix), 4000):
        jj = ix[c0:c0 + 4000]; u = d[jj] / L[jj, None]; x = (a_ * a_ - b_ * b_ + L[jj] ** 2) / (2 * L[jj]); rho = np.sqrt(np.maximum(a_ * a_ - x * x, 0))
        v1 = np.cross(u, [0.0, 0.0, 1.0]); v1 /= np.maximum(np.linalg.norm(v1, axis=1, keepdims=True), 1e-9); v2 = np.cross(u, v1)
        C = S + u * x[:, None]; E = C[:, None, :] + rho[:, None, None] * (np.cos(EL)[None, :, None] * v1[:, None, :] + np.sin(EL)[None, :, None] * v2[:, None, :])
        n_ = len(jj) * len(EL); rep = lambda A: np.repeat(A, len(EL), axis=0)
        Ef = E.reshape(-1, 3); a = SH.arm_angles(T, np.broadcast_to(S, (n_, 3)), Ef, rep(W[jj]), rep(Ik[jj]), rep(Mk[jj]), rep(Lk[jj]))
        mg = SH.margins(a); m_j = mg[:, :-1].min(1); m_c = mg.min(1); g = SH.elbow_geom(T, O, head, Ef, rep(W[jj]), np.broadcast_to(S, (n_, 3))); gok = SH.geom_ok(g, hw)
        ok_j = m_j >= SH.MARGIN; ok_c = m_c >= SH.MARGIN; ok = ok_c & gok
        cnt["joints"] += int(ok_j.reshape(len(jj), -1).any(1).sum()); cnt["joints_cone"] += int(ok_c.reshape(len(jj), -1).any(1).sum()); cnt["all"] += int(ok.reshape(len(jj), -1).any(1).sum())
        if ok.any():
            cf = SH.comfort(a, mg, g); w_ = np.flatnonzero(ok)
            best += [(float(cf[i]), int(jj[i // len(EL)]), float(np.degrees(EL[i % len(EL)])), float(m_c[i]), float(g["right"][i]), float(g["up"][i]), float(g["fwd"][i])) for i in w_]
    best.sort(); keep = best[:KEEP]
    if len(best) > KEEP:
        rng = np.random.default_rng(f); extra = [best[i] for i in rng.choice(np.arange(KEEP, len(best)), min(KEEP, len(best) - KEEP), replace=False)]; keep += extra
    keepz[str(f)] = np.array(keep, float) if keep else np.zeros((0, 7))
    res["frames"][str(f)] = {"count": round((f - 1177) / 20, 2), **cnt, "free_states": len(best), "best": (None if not best else {"comfort": round(best[0][0], 2), "pose": best[0][1], "shape": POSES[best[0][1]][0],
                             "her_pt": int(POSES[best[0][1]][1]), "his_part": str(K["his_part"][POSES[best[0][1]][2]]), "elbow_deg": best[0][2], "margin": round(best[0][3], 2), "elbow_right_cm": round(100 * best[0][4], 1)}),
                             "max_right_cm": None if not best else round(100 * max(b[4] for b in best), 1), "seconds": round(time.time() - t0, 1)}
    print(f, res["frames"][str(f)]["count"], cnt, "free states", len(best), "best", res["frames"][str(f)]["best"], round(time.time() - t0, 1), "s", flush=True)
np.savez_compressed(OUTZ, pose_R=PR, pose_t=PT, pose_shape=np.array([p[0] for p in POSES]), pose_her=np.array([p[1] for p in POSES]), pose_his=np.array([p[2] for p in POSES]), **{f"f{k}": v for k, v in keepz.items()})
OUTJ.write_text(json.dumps(res)); print(OUTZ, OUTJ)
