"""The follow's hand is never sandwiched by the lead's (human interventions 56, decisions 154), measured on the skins.
Wherever her skin is within 3 mm of his, his touching surfaces may not face each other across her: two of his touching points within 4 cm of
each other whose outward normals are more than 120 degrees apart, each facing the other, with her hand between them (a point of the segment
between them inside her skin), is a sandwich. Also: his index on the back of her hand or her fingers (never over), and the mouth of his hand
(his fingertips to his own palm or thumb, less her finger's thickness: at least 5 mm, her way out).
  .venv/bin/python scripts/m5/sandwich.py <mesh.npz ...> [--his Left --hers Right] [--json out.json]
      mesh npz: A (his hand's vertices), B (hers), AF, BF (faces), kL, kF (66 joints; 24..44 left hand, 45..65 right), world metres, z up
  .venv/bin/python scripts/m5/sandwich.py --bake scratch/m5_through/bake/<span> [--every 2] [--json out.json]
      a solved span as scripts/m5/skin_bake.py baked it: every joined lead-follow hand pair (skins within 4 mm) at every `every`-th baked time
Exit status 1 if anything fails. Controls (scratch/m3_dance/grip2/m3/controls/sandwich_controls.json): round 1's two interlaced poses, his
index over her hand and A with his thumb closed on her fingers fail; round 3's M and I (scratch/m3_dance/grip2/m3/pose) pass. Round 1's A and
round 2's M and I fail too, by her fingertip held between two of his fingers in the crevice."""
import argparse, json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import handgeo as geo

TOUCH, SPAN, FACING = 0.003, 0.04, -0.5          # (3 mm; 4 cm; normals more than 120 degrees apart)
FING = ("Thumb", "Index", "Middle", "Ring", "Pinky")


def hand21(k, side): return np.asarray(k, float)[(24 if side == "Left" else 45):][:21]


def parts(P, h):
    S = {}
    for i, f in enumerate(FING):
        for k in range(3): S[f + str(k + 1)] = (h[1 + 4 * i + k], h[2 + 4 * i + k])
    names = list(S) + ["Palm"] * 4; D = []
    for n in S:
        a, b = S[n]; ab = b - a; u = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-12), 0, 1); D.append(np.linalg.norm(P - (a + u[:, None] * ab), axis=1))
    for i in (5, 9, 13, 17):
        a, b = h[0], h[i] + 0.12 * (h[0] - h[i]); ab = b - a; u = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-12), 0, 1); D.append(np.linalg.norm(P - (a + u[:, None] * ab), axis=1) - 0.004)
    return np.array(names)[np.argmin(np.array(D), axis=0)]


def palm_axes(h, side):
    y = h[9] - h[0]; y /= np.linalg.norm(y); t = h[5] - h[17]; t = t - y * (t @ y); t /= np.linalg.norm(t)
    return y, (np.cross(y, t) if side == "Left" else np.cross(t, y)), t


def volar(h, n_palm):
    out = {"Palm": n_palm}
    for i, f in enumerate(FING):
        j = h[1 + 4 * i:5 + 4 * i]
        for k in range(3):
            a, b = j[k], j[k + 1]; d = (b - a) / np.linalg.norm(b - a); v = 0.15 * n_palm * np.linalg.norm(b - a)
            if k > 0: v = v + (j[k - 1] - a)
            if k < 2: v = v + (j[k + 2] - b)
            v = v - d * (v @ d); out[f + str(k + 1)] = v / max(np.linalg.norm(v), 1e-9)
    return out


def outward(V, T, Q, ti):
    """the face normals at the sampled points, turned outward (checked against the mesh's own inside)"""
    N = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); N = N[ti]
    cap = geo.close_holes(V, T); k = np.linspace(0, len(Q) - 1, min(len(Q), 200)).astype(int)
    if (geo.winding(Q[k] + 0.002 * N[k], *cap) > 0.5).mean() > 0.5: N = -N
    return N


def check(A, TA, B, TB, kL, kF, his="Left", hers="Right", step=0.003):
    TA, TB = geo.tri(TA), geo.tri(TB); hl, hf = hand21(kL, his), hand21(kF, hers)
    for nm, V, h, sd in (("his", A, hl, his), ("her", B, hf, hers)):          # (the joints must be the meshed hand's: a wrong --his/--hers side gives nonsense)
        far = float(np.min(np.linalg.norm(np.asarray(V) - h[9], axis=1)))
        if not far <= 0.03: raise ValueError(f"{nm} {sd} hand's joints are {100 * far:.0f} cm (nan: not given) from {nm} mesh: the other side? (--his/--hers)")
    ti, bc, ar = geo.sample(A, TA, step); bd = geo.boundary(TA, len(A)); keep = ~bd[TA[ti]].any(1); ti, bc = ti[keep], bc[keep]
    P = geo.at(A, TA, ti, bc); N = outward(A, TA, P, ti); d, _, _ = geo.nearest(P, B, TB, False, np.zeros(len(B), bool)); m = d <= TOUCH
    out = {"his_touching_points": int(m.sum())}; pa = parts(P, hl)
    capB = geo.close_holes(B, TB); pairs_ = []
    if m.sum() > 1:
        Pm, Nm, pm = P[m], N[m], pa[m]; from scipy.spatial import cKDTree
        tr = cKDTree(Pm); cand = tr.query_pairs(SPAN, output_type="ndarray")
        if len(cand):
            i, j = cand[:, 0], cand[:, 1]; v = Pm[j] - Pm[i]
            ok = ((Nm[i] * Nm[j]).sum(1) < FACING) & ((v * Nm[i]).sum(1) > 0.002) & ((-v * Nm[j]).sum(1) > 0.002); i, j = i[ok], j[ok]
            if len(i):
                S = np.concatenate([Pm[i] + (Pm[j] - Pm[i]) * s for s in (0.3, 0.5, 0.7)]); inside = (geo.winding(S, *capB) > 0.5).reshape(3, -1).any(0)
                hp = parts(np.concatenate([Pm[i] + (Pm[j] - Pm[i]) * 0.5]), hf)
                for a, b, h_, k in zip(i[inside], j[inside], hp[inside], range(inside.sum())):
                    pairs_.append((str(pm[a]), str(pm[b]), str(h_), round(float(np.degrees(np.arccos(np.clip(Nm[a] @ Nm[b], -1, 1)))), 1)))
    out["sandwich_pairs"] = len(pairs_)
    from collections import Counter
    out["sandwiches"] = [f"his {a} and {b} across her {h} ({n} point pairs)" for (a, b, h), n in Counter((min(p[0], p[1]), max(p[0], p[1]), p[2]) for p in pairs_).most_common(6)]
    # never over: his index on the back of her hand or her fingers
    tj, bj, aj = geo.sample(B, TB, 0.0015); bdB = geo.boundary(TB, len(B)); kp_ = ~bdB[TB[tj]].any(1); tj, bj, aj = tj[kp_], bj[kp_], aj[kp_]
    Q = geo.at(B, TB, tj, bj); NQ = outward(B, TB, Q, tj); yf, nf, tf = palm_axes(hf, hers); vf = volar(hf, nf); qp = parts(Q, hf)
    back = np.array([NQ[k] @ vf.get(p, nf) < -0.5 for k, p in enumerate(qp)]) & ~np.char.startswith(qp.astype(str), "Thumb")
    ix = np.char.startswith(pa.astype(str), "Index"); dI, _, _ = geo.nearest(Q, P[ix] if False else A, TA[np.isin(TA, np.flatnonzero(np.char.startswith(parts(A, hl).astype(str), "Index"))).all(1)], False, np.zeros(len(A), bool))
    out["his_index_on_her_back_cm2"] = round(float((aj * 1e4)[back & (dI <= TOUCH)].sum()), 2)
    # her way out: the mouth of his hand
    yl, nl, tl = palm_axes(hl, his); tipm = np.isin(pa, ["Index3", "Middle3", "Ring3"]); NP = N; pm_ = np.isin(pa, ["Palm", "Thumb1", "Thumb2", "Thumb3"]) & ((NP @ nl > 0.2) | np.char.startswith(pa.astype(str), "Thumb"))
    from scipy.spatial import cKDTree
    mouth = float(cKDTree(P[pm_]).query(P[tipm])[0].min()) if pm_.any() and tipm.any() else 1.0
    th = []
    for f in ("Index", "Middle", "Ring"):
        i_ = 1 + 4 * FING.index(f); a, b = hf[i_ + 1], hf[i_ + 2]; sel = qp == f + "2"
        if sel.any(): ab = b - a; u = np.clip(((Q[sel] - a) @ ab) / (ab @ ab), 0, 1); th.append(2 * float(np.median(np.linalg.norm(Q[sel] - (a + u[:, None] * ab), axis=1))))
    out["mouth_minus_her_finger_mm"] = round(1000 * (mouth - max(th or [0.016])), 1)
    out["pass"] = {"never sandwiched": not pairs_, "index never over": out["his_index_on_her_back_cm2"] <= 0.2, "way out": out["mouth_minus_her_finger_mm"] >= 5.0}
    out["ok"] = all(out["pass"].values()); return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("npz", nargs="*"); ap.add_argument("--his", default="Left"); ap.add_argument("--hers", default="Right"); ap.add_argument("--bake"); ap.add_argument("--every", type=int, default=2); ap.add_argument("--json")
    a = ap.parse_args(); res = {}; bad = 0
    for f in a.npz:
        with np.load(f) as z: r = check(z["A"], z["AF"], z["B"], z["BF"], z["kL"], z["kF"], a.his, a.hers)
        res[f] = r; bad += not r["ok"]; print(f, json.dumps(r), flush=True)
    if a.bake:
        for i, t, l, ls, fo, fs, VA, TA, kA, VB, TB, kB in geo.joined(a.bake, a.every):
            r = check(VA, TA, VB, TB, kA, kB, ls, fs); k = f"{t:.2f} {l}:{ls}/{fo}:{fs}"; res[k] = r; bad += not r["ok"]
            if not r["ok"]: print("FAIL", k, json.dumps({x: r[x] for x in ("sandwiches", "his_index_on_her_back_cm2", "mouth_minus_her_finger_mm")}), flush=True)
        print("bake", a.bake, len(res), "joined hand pairs and times,", bad, "failing", flush=True)
    if a.json: Path(a.json).write_text(json.dumps(res, indent=1))
    sys.exit(1 if bad else 0)


if __name__ == "__main__": main()
