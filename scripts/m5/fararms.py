"""M5: S4.5a, the sugar push from the side (decisions 283): the couple's far arms in its first counts. In the recording her right hand still comes down there from the raised hand of the move before, and her elbow goes up to
her shoulder's height for a third of a second (1814-1828); his left hand hangs open beside hers. No camera had seen it. In a plain two-hand hold the far arms are the mirror image of the near ones across the slot, so
that is what they become from FULL[0] to FULL[1], eased back into the recording by END: collarbone, arm, hand and fingers; elbows and wrists solved from each dancer's own shoulders. The near arms, bodies and feet stay.
An edited copy of one window for this shot only (look51.py --replay); the installed recording isn't touched.
  .venv/bin/python scripts/m5/fararms.py <out dir>"""
import json, math, os, pickle, sys, time
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(Path(__file__).resolve().parent))
import fkposes as FK  # noqa: E402
from backstep import minrot  # noqa: E402
P = FK.P; SRC = ROOT / "renders/m3/dance/replay_C3"; WIN = "19.1_25.1"; DUMP = str(ROOT / "renders/m3/dance/skeletons_r42.npz")
FULL, END = (1736, 1828), 1842                                             # (from well before the shot, for the cloth and hair that are built over it)
FAR = {"lead2": ("Right", "Left"), "follow3": ("Left", "Right")}               # dancer: (near side, far side)


def ease(x): x = min(max(x, 0.0), 1.0); return x * x * x * (x * (6 * x - 15) + 10)


def slerp(a, b, t):
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); d = float(a @ b)
    if d < 0: b, d = -b, -d
    if d > .9995: q = a + (b - a) * t; return q / np.linalg.norm(q)
    o = math.acos(d); return (math.sin((1 - t) * o) * a + math.sin(t * o) * b) / math.sin(o)


def arm(M, far, root, A, F, H):
    """upper arm and forearm from root to H's place, the elbow on the side it has in the mirrored arm A, F (whose own shoulder may stand a little elsewhere)"""
    a, b = (np.linalg.norm(q) for q in (M[P + far + "ForeArm"][:3, 3] - M[P + far + "Arm"][:3, 3], M[P + far + "Hand"][:3, 3] - M[P + far + "ForeArm"][:3, 3]))
    s0, e0, w0 = A[:3, 3], F[:3, 3], H[:3, 3]; w = w0.copy(); d = np.linalg.norm(w - root); top = (a + b) * .999; short = max(d - top, 0.0)
    if short: w = root + (w - root) * top / d; d = top
    u = (w - root) / d; c = (a * a - b * b + d * d) / (2 * d); r = math.sqrt(max(a * a - c * c, 0)); k = e0 - root; k -= u * (k @ u); e = root + u * c + k / np.linalg.norm(k) * r; O = {}
    m = A.copy(); m[:3, :3] = minrot(e0 - s0, e - root) @ m[:3, :3]; m[:3, 3] = root; O["Arm"] = m; m = F.copy(); m[:3, :3] = minrot(w0 - e0, w - e) @ m[:3, :3]; m[:3, 3] = e; O["ForeArm"] = m
    m = H.copy(); m[:3, 3] = w; O["Hand"] = m; return O, short


def main(out):
    S = FK.Span(str(SRC / WIN / "rec15.pkl"), DUMP); Z = S.Z; J = dict(np.load(SRC / WIN / "joints.npz", allow_pickle=True)); short = 0
    C = {}                                                                    # a near bone's axes turned into the far bone's, mirrored: from the skeleton at rest (the two sides' bones aren't rolled alike)
    for n, (near, far) in FAR.items():
        k = S.sk[n]; r = lambda b: np.asarray(k.rest[k.i[b]], float)[:3, :3]
        for b in k.names:
            if b.startswith(P + near) and P + far + b[len(P + near):] in k.i: C[n, b[len(P + near):]] = r(b).T @ np.diag([-1.0, 1, 1]) @ r(P + far + b[len(P + near):])
    def flip(n, b): m = np.eye(4); m[:3, :3] = C[n, b]; return m
    for f in range(FULL[0], END):
        i = S.fi[f]; w = 1 - ease((f - FULL[1]) / (END - FULL[1])); R = {n: S.fk(n, i) for n in FAR}; c = (R["lead2"][P + "Hips"][:3, 3] + R["follow3"][P + "Hips"][:3, 3]) / 2
        u = (R["follow3"][P + "Hips"][:3, 3] - R["lead2"][P + "Hips"][:3, 3]) * [1, 1, 0]; u /= np.linalg.norm(u); v = np.cross([0, 0, 1.0], u); W = np.eye(4); W[:3, :3] -= 2 * np.outer(v, v); W[:3, 3] = 2 * v * (c @ v)
        for n, (near, far) in FAR.items():
            M = R[n]; e = Z["dancers"][n]; B = {b: j for j, b in enumerate(e["bones"])}; N = dict(M); mir = lambda b: W @ M[P + near + b] @ flip(n, b)
            if P + near + "Shoulder" in B:                                    # the collarbone as on the near side
                T = np.eye(4); c_ = C[n, "Shoulder"]; T[:3, :3] = c_.T @ FK.q2m(np.asarray(e["q"][i, B[P + near + "Shoulder"]], float)) @ c_; X = S.fk(n, i, {P + far + "Shoulder": T}); N[P + far + "Shoulder"] = X[P + far + "Shoulder"]; root = X[P + far + "Arm"][:3, 3]
            else: root = M[P + far + "Arm"][:3, 3]
            O, sh = arm(M, far, root, mir("Arm"), mir("ForeArm"), mir("Hand")); short = max(short, sh)
            for b, m in O.items(): N[P + far + b] = m
            D = O["Hand"] @ np.linalg.inv(mir("Hand")); new = {}
            for b in M:
                if b.startswith(P + near + "Hand") and b != P + near + "Hand": N[P + far + b[len(P + near):]] = D @ mir(b[len(P + near):])
            for b in N:
                if b in B and b.startswith(P + far) and any(x in b for x in ("Shoulder", "Arm", "Hand")): new[b] = S.local_q(n, N, b)[0]
            for b, q in new.items(): e["q"][i, B[b]] = slerp(np.asarray(e["q"][i, B[b]], float), q, w)
            K = S.arm_hand_kp(n, S.fk(n, i), np.asarray(Z["kp"][n][i], float)); Z["kp"][n][i] = K
    for n in FAR:
        q = Z["dancers"][n]["q"]
        for j in range(q.shape[1]):
            for i in range(1, len(q)):
                if q[i - 1, j] @ q[i, j] < 0: q[i, j] = -q[i, j]
        J["kp_" + n] = np.asarray(Z["kp"][n], np.float32)
    for f_, per in Z["check"].items():
        for n in per: M = S.fk(n, S.fi[int(f_)]); per[n] = {b: [list(map(float, r)) for r in M[b]] for b in per[n]}
    Z["made"] = time.strftime("%Y-%m-%d %H:%M:%S"); Z["fararms"] = dict(full=FULL, end=END, source=str(SRC / WIN)); out = Path(out)
    for d in sorted(SRC.iterdir()):
        if d.is_dir() and d.name != WIN: os.makedirs(out / d.name); [os.link(d / x, out / d.name / x) for x in ("rec15.pkl", "joints.npz")]
    os.makedirs(out / WIN); pickle.dump(Z, open(out / WIN / "rec15.pkl", "wb")); np.savez_compressed(out / WIN / "joints.npz", **J); print("FARARMS", out, "arms short at most", round(1000 * short, 1), "mm")


if __name__ == "__main__":
    main(sys.argv[1])
