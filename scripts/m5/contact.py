"""The open low hold measured on the skin meshes (decisions 148's pass criteria, 152 to 154; from scratch/m3_dance/grip2/contact.py, production
log 132, 133 and 135). Any npz with A (his hand's vertices), B (hers), AF and BF (faces, quads or triangles), kL and kF (the two dancers' 66 joints:
24..44 left hand, 45..65 right hand), world metres, z up; or a solved span as scripts/m5/skin_bake.py baked it.
  .venv/bin/python scripts/m5/contact.py <mesh.npz ...> [--his Left --hers Right] [--cams cams.json] [--json out.json] [--no-slip]
  .venv/bin/python scripts/m5/contact.py --bake scratch/m5_through/bake/<span> [--every 4] [--json out.json] [--arm-skin]
      every joined lead-follow hand pair (skins within 4 mm) at every `every`-th baked time; no camera, no slip search
      --arm-skin (opt-in, bakes only; stage 3s of round 42): each hand's skin is measured against the other dancer's hand AND forearm skin
      (the vertices whose dominant bone is a hand bone or that side's forearm, cut at the elbow) instead of the hand-only skin cut at the
      wrist. Near his cut wrist the hand-only measure leaves the cut ring's triangles out of the nearest-surface search but counts the capped
      cut as inside, so a point a fraction of a mm under the heel of his palm reads as deep as the ring is wide (9 to 17 mm). The contact
      areas and depths then count his wrist and forearm skin too; everything else (parts, sandwich, fingertips, grabs) is as before.
The see-through gap leaves out the V under his upright thumb (decisions 153): it is measured with his thumb taken out of the picture, and
also reported with it. "no sandwich" is scripts/m5/sandwich.py's (decisions 154), with its index-never-over and way-out tests.
cams.json: {name: {"M": 4x4, "lens": mm, "sw": mm}} for the see-through test (or "cams" inside the npz is not needed).
Contact: her skin within 1 mm of his, inside or out, as area of points sampled every 1.5 mm on every triangle, weighted by area (the
vertices alone are up to 1 cm apart); the same from his side. Inside is the winding number, with the cut wrist capped; the skin next to a
cut edge is left out. Depth is how far a sampled point is inside the other hand."""
import argparse, json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import handgeo as geo
import sandwich as SWC
FING = ("Thumb", "Index", "Middle", "Ring", "Pinky"); F4 = FING[1:]
PASS = {"area_cm2": 8.0, "fingers": 3, "finger_min_cm2": 0.3, "depth_mm": 2.0, "gap_cm": 1.0, "slip_mm": 5.0}


def hand21(k, side): return np.asarray(k, float)[(24 if side == "Left" else 45):][:21]


def segs(h):
    out = {}
    for i, f in enumerate(FING):
        for k in range(3): out[f + str(k + 1)] = (h[1 + 4 * i + k], h[2 + 4 * i + k])
    return out


def seg_d(P, a, b):
    ab = b - a; u = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-12), 0, 1); return np.linalg.norm(P - (a + u[:, None] * ab), axis=1), u


def parts(P, h):
    """each point's part by its nearest bone: Index1 .. Pinky3, Thumb1.., Palm"""
    S = segs(h); names = list(S) + ["Palm"] * 4; Ds = [seg_d(P, *S[n])[0] for n in S]
    for i in (5, 9, 13, 17): Ds.append(seg_d(P, h[0], h[i] + 0.12 * (h[0] - h[i]))[0] - 0.004)
    return np.array(names)[np.argmin(np.array(Ds), axis=0)]


def volar(h, palm_n):
    """each phalanx's palm-side direction, from the finger's own curl (the palm's normal where it's straight)"""
    out = {}
    for i, f in enumerate(FING):
        j = h[1 + 4 * i:5 + 4 * i]
        for k in range(3):
            a, b = j[k], j[k + 1]; d = (b - a) / np.linalg.norm(b - a); v = 0.15 * palm_n * np.linalg.norm(b - a)
            if k > 0: v = v + (j[k - 1] - a)
            if k < 2: v = v + (j[k + 2] - b)
            v = v - d * (v @ d); out[f + str(k + 1)] = v / max(np.linalg.norm(v), 1e-9)
    return out


def palm_axes(h, side):
    y = h[9] - h[0]; y /= np.linalg.norm(y); t = h[5] - h[17]; t = t - y * (t @ y); t /= np.linalg.norm(t)
    return y, (np.cross(y, t) if side == "Left" else np.cross(t, y)), t


def tri_hit(p, q, a, b, c):
    d = q - p; e1, e2 = b - a, c - a; n = np.cross(d, e2); det = e1 @ n
    if abs(det) < 1e-15: return False
    s = p - a; u = (s @ n) / det; m = np.cross(s, e1); v = (d @ m) / det; t = (e2 @ m) / det
    return u >= 0 and v >= 0 and u + v <= 1 and 0 <= t <= 1


import numba as _nb


@_nb.njit(cache=True)
def _ras(P, Z, T, W, H, zb):
    for t in range(len(T)):
        a, b, c = T[t]
        x0, y0, x1, y1, x2, y2 = P[a, 0], P[a, 1], P[b, 0], P[b, 1], P[c, 0], P[c, 1]
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(den) < 1e-12: continue
        for j in range(max(0, int(min(y0, y1, y2))), min(H - 1, int(max(y0, y1, y2)) + 1) + 1):
            for i in range(max(0, int(min(x0, x1, x2))), min(W - 1, int(max(x0, x1, x2)) + 1) + 1):
                u = ((y1 - y2) * (i - x2) + (x2 - x1) * (j - y2)) / den; v = ((y2 - y0) * (i - x2) + (x0 - x2) * (j - y2)) / den; w = 1 - u - v
                if u < 0 or v < 0 or w < 0: continue
                z = u * Z[a] + v * Z[b] + w * Z[c]
                if z < zb[j, i]: zb[j, i] = z


def mask_of(V, T, M, lens, sw, px_m, size, ctr):
    """orthogonal-image raster of a mesh through a pinhole camera, scaled so a pixel is px_m at ctr's depth"""
    R, o = np.asarray(M)[:3, :3], np.asarray(M)[:3, 3]; q = (V - o) @ R; c = (ctr - o) @ R; f = -c[2] / px_m
    P = np.c_[size / 2 + f * (q[:, 0] / -q[:, 2] - c[0] / -c[2]), size / 2 - f * (q[:, 1] / -q[:, 2] - c[1] / -c[2])]
    zb = np.full((size, size), 1e9); _ras(P, -q[:, 2], T.astype(np.int64), size, size, zb); return zb < 1e8


def see_through(A, TA, B, TB, M, lens, sw, px=0.0008, size=420, shut=0.85):
    """the largest background circle between the two hands from this camera: uncovered pixels shut in by the hands in at least `shut` of 40
    directions (within 10 cm), with each hand at least a fifth of what shuts them in (her own thumb's loop isn't between the hands; a corner
    open to the outside, such as over his thumb's tip, isn't a hole). cm, at the hands' depth. holes: the same for closed holes only."""
    from scipy import ndimage as ni
    ctr = (A.mean(0) + B.mean(0)) / 2; a = mask_of(A, TA, M, lens, sw, px, size, ctr); b = mask_of(B, TB, M, lens, sw, px, size, ctr); bg = ~(a | b)
    yy, xx = np.nonzero(bg); n = np.zeros(len(yy)); na = np.zeros(len(yy)); dirs = 40; R = int(0.10 / px)
    for k in range(dirs):
        dx, dy = np.cos(2 * np.pi * k / dirs), np.sin(2 * np.pi * k / dirs); live = np.ones(len(yy), bool)
        for r in range(2, R, 2):
            ix, iy = np.round(xx + dx * r).astype(int), np.round(yy + dy * r).astype(int); ok = live & (ix >= 0) & (ix < size) & (iy >= 0) & (iy < size)
            h = np.zeros(len(yy), bool); h[ok] = ~bg[iy[ok], ix[ok]]
            n += h; na[h] += a[iy[h], ix[h]]; live &= ~h
    enc = np.zeros_like(bg); m = (n >= shut * dirs) & (na >= 0.2 * n) & (n - na >= 0.2 * n); enc[yy[m], xx[m]] = True
    dt = ni.distance_transform_edt(bg); hol = ni.binary_fill_holes(~bg) & bg; lab, k_ = ni.label(hol); hb = 0.0
    for i in range(1, k_ + 1):
        ring = ni.binary_dilation(lab == i, iterations=2) & ~(lab == i); fa = (a & ring).sum() / max(1, ring.sum()); fb = (b & ring).sum() / max(1, ring.sum())
        if fa >= 0.1 and fb >= 0.1: hb = max(hb, float(2 * dt[lab == i].max() * px * 100))
    dt[~enc] = 0
    return {"largest_hole_cm": round(hb, 2), "largest_gap_cm": round(float(2 * dt.max() * px * 100), 2), "gap_area_cm2": round(float(enc.sum() * (px * 100) ** 2), 2)}


def slip(A, TA, B, TB, up, line, free_mm=2.0, step=0.0025):
    """her hand slid out of his, rigid: a search over moves of `step` (up, along the line, across), each move's skin no more than free_mm into his
    (or what it is at the start), to where it is 5 mm clear of him all round. 5 mm wide: each step of the way has a free step on both sides,
    in the direction along the line or across."""
    import heapq
    ti, bc, ar = geo.sample(B, TB, 0.006); Q = geo.at(B, TB, ti, bc); bd = geo.boundary(TB, len(B)); Q = Q[~bd[TB[ti]].any(1)]
    cap = geo.close_holes(A, TA); bdA = geo.boundary(TA, len(A)); up = up / np.linalg.norm(up); line = line - up * (line @ up); line /= np.linalg.norm(line); cross = np.cross(up, line)
    memo = {}

    def ev(n):
        if n not in memo:
            q = Q + step * (n[0] * up + n[1] * line + n[2] * cross); d, _, _ = geo.nearest(q, A, TA, True, bdA); nr = d < 0.02; ins = np.zeros(len(q), bool)
            if nr.any(): ins[nr] = geo.winding(q[nr], *cap) > 0.5
            memo[n] = (float(d[ins].max()) if ins.any() else 0.0, 0.0 if ins.any() else float(d.min()))
        return memo[n]
    tol = max(free_mm / 1000, ev((0, 0, 0))[0] + 1e-4); ok = lambda n: ev(n)[0] <= tol
    wide = lambda n: (ok((n[0], n[1] + 1, n[2])) and ok((n[0], n[1] - 1, n[2]))) or (ok((n[0], n[1], n[2] + 1)) and ok((n[0], n[1], n[2] - 1))) or (ok((n[0], n[1] + 2, n[2])) or ok((n[0], n[1] - 2, n[2])) or ok((n[0], n[1], n[2] + 2)) or ok((n[0], n[1], n[2] - 2)))
    heap, came, done = [(0.0, (0, 0, 0))], {(0, 0, 0): None}, set()
    while heap and len(done) < 1500:
        c, n = heapq.heappop(heap)
        if n in done: continue
        done.add(n)
        if ev(n)[0] == 0.0 and ev(n)[1] >= 0.005:
            path = []
            while n is not None: path.append(n); n = came[n]
            path = path[::-1]
            return {"out": True, "steps": len(path) - 1, "up_cm": round(100 * step * path[-1][0], 2), "along_cm": round(100 * step * path[-1][1], 2), "across_cm": round(100 * step * path[-1][2], 2),
                    "deepest_mm": round(1000 * max(ev(p)[0] for p in path), 2), "wide_steps_pct": round(100 * float(np.mean([wide(p) for p in path])), 1)}
        for d in ((1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (1, 1, 0), (1, -1, 0), (1, 0, 1), (1, 0, -1)):
            m = (n[0] + d[0], n[1] + d[1], n[2] + d[2])
            if m in done or abs(m[1]) > 12 or abs(m[2]) > 12 or m[0] > 40: continue
            if ok(m):
                g = c + np.linalg.norm(d) - 0.5 * (ev(m)[1] - ev(n)[1]) / step
                if m not in came: came[m] = n; heapq.heappush(heap, (g, m))
    return {"out": False, "searched": len(done)}


class ArmSkin:
    """(--arm-skin) one dancer's hand and forearm skin (side) in a bake: the vertices whose dominant bone is a hand bone or the forearm, cut at the elbow"""
    def __init__(self, bake, who, side):
        d = np.load(Path(bake) / f"mesh_{who}.npz"); meta = json.loads((Path(bake) / "meta.json").read_text()); nb = meta["mesh"][who][0][2]
        bones = [b.split(":")[-1] for b in d["bones"]]
        V, I, X = d["V"][:nb].astype(float), d["I"][:nb].astype(int), d["X"][:nb].astype(float); X = X / np.maximum(X.sum(1, keepdims=True), 1e-12)
        T = d["T"][d["K"] == 0]; T = T[(T < nb).all(1)]
        dom = np.array([bones[I[v][X[v].argmax()]] if X[v].max() > 0 else "" for v in range(nb)]); arm = np.array([s_.startswith(f"{side}Hand") or s_ == f"{side}ForeArm" for s_ in dom])
        Ta = T[arm[T].all(1)]; idx = np.unique(Ta); rm = -np.ones(nb, int); rm[idx] = np.arange(len(idx))
        self.T = rm[Ta].astype(np.int64); self.V4 = np.c_[V[idx], np.ones(len(idx))]; self.I, self.X = I[idx], X[idx]; self.K = np.load(Path(bake) / "poses.npz")[f"K_{who}"]

    def at(self, i):
        K = self.K[i].astype(float); A = (np.where((self.I >= 0)[..., None, None], K[np.maximum(self.I, 0)], 0) * self.X[..., None, None]).sum(1)
        return np.einsum("nij,nj->ni", A, self.V4)[:, :3], self.T


def measure(z, his="Left", hers="Right", cams=None, do_slip=True, arm=None):
    A, B, TA, TB = np.asarray(z["A"], float), np.asarray(z["B"], float), geo.tri(z["AF"]), geo.tri(z["BF"]); hl, hf = hand21(z["kL"], his), hand21(z["kF"], hers)
    out = {}; R = {}
    yl, nl, tl = palm_axes(hl, his); yf, nf, tf = palm_axes(hf, hers); vl, vf = volar(hl, nl), volar(hf, nf); SL, SF = segs(hl), segs(hf)
    # ---- the two skins
    for key, (V, T, h, v), (Vo, To, ho) in (("hers", (B, TB, hf, vf), (A, TA, hl)), ("his", (A, TA, hl, vl), (B, TB, hf))):
        if arm is not None: Vo, To = arm["his"] if key == "hers" else arm["hers"]      # (--arm-skin: against the other's hand and forearm skin)
        ti, bc, ar = geo.sample(V, T, 0.0015); bd = geo.boundary(T, len(V)); keep = ~bd[T[ti]].any(1); ti, bc, ar = ti[keep], bc[keep], ar[keep]
        Q = geo.at(V, T, ti, bc); d, j, b = geo.signed(Q, Vo, To); pt = parts(Q, h); C = geo.at(Vo, To, j, b); po = parts(C, ho)
        N = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); N = N[ti]
        R[key] = dict(Q=Q, d=d, ar=ar * 1e4, pt=pt, po=po, C=C, N=N, j=j); m = d <= 0.001
        out[key] = {"area_1mm_cm2": round(float((ar * 1e4)[m].sum()), 2), "area_abs1mm_cm2": round(float((ar * 1e4)[np.abs(d) <= 0.001].sum()), 2), "area_2mm_cm2": round(float((ar * 1e4)[d <= 0.002].sum()), 2),
                    "area_5mm_cm2": round(float((ar * 1e4)[d <= 0.005].sum()), 2), "deepest_mm": round(1000 * float(max(0, -d.min())), 2), "deepest_at": [str(pt[d.argmin()]), str(po[d.argmin()])] if d.min() < 0 else None,
                    "nearest_mm": round(1000 * float(d.min()), 2), "by_part_cm2": {str(p): round(float((ar * 1e4)[m & (pt == p)].sum()), 2) for p in sorted(set(pt[m])) if (ar * 1e4)[m & (pt == p)].sum() >= 0.05}}
    # penetration at the joints: depth within 4 mm (along the bone) of a middle or end joint, on the back (knuckle) side
    r = R["hers"]; jd = 0.0
    for key, h, v in (("hers", hf, vf), ("his", hl, vl)):
        r = R[key]; worst = 0.0
        for i, f in enumerate(F4):
            for k in (2, 3):
                J = h[5 + 4 * i + k - 1]; ax = h[5 + 4 * i + k] - J; ax /= np.linalg.norm(ax); rel = r["Q"] - J
                m = (np.abs(rel @ ax) < 0.004) & (np.linalg.norm(rel, axis=1) < 0.014) & ((rel @ v[f + str(k)]) < -0.002) & (r["d"] < 0)
                if m.any(): worst = max(worst, float(-r["d"][m].min()))
        out[key]["knuckle_backs_depth_mm"] = round(1000 * worst, 2)
    r = R["hers"]; m = r["d"] <= 0.001; a = r["ar"]
    fa = {f: round(float(a[m & np.char.startswith(r["pt"].astype(str), f)].sum()), 2) for f in F4}; out["her_finger_area_cm2"] = fa
    under = m & (np.isin(r["pt"], ["Palm"] + [f + "1" for f in F4])); out["her_underside_area_cm2"] = round(float(a[under].sum()), 2)
    # ---- her middle and ring pads on the inner side of his middle and ring
    rel = r["C"] - np.array([SL[p][0] if p in SL else hl[0] for p in r["po"]]); inner = np.array([(vl[p] if p in vl else nl) for p in r["po"]]); side = (rel * inner).sum(1)
    pads = np.isin(r["pt"], ["Middle2", "Middle3", "Ring2", "Ring3"]); on = np.char.startswith(r["po"].astype(str), "Middle") | np.char.startswith(r["po"].astype(str), "Ring")
    out["pads_on_inner_mid_ring_cm2"] = round(float(a[m & pads & on & (side > 0)].sum()), 2); out["all_fingers_on_mid_ring_cm2"] = round(float(a[m & on].sum()), 2)
    out["pad_to_inner_mid_ring_mm"] = {f: round(1000 * float(r["d"][np.isin(r["pt"], [f + "2", f + "3"]) & on & (side > 0)].min()), 1) if (np.isin(r["pt"], [f + "2", f + "3"]) & on & (side > 0)).any() else None for f in ("Middle", "Ring")}
    # ---- fingertips: below his index finger's top line (world z, above the same place along it) and in the cup
    ix = R["his"]; mi = np.char.startswith(ix["pt"].astype(str), "Index"); top = min(float(np.percentile(ix["Q"][ix["pt"] == f"Index{k}"][:, 2], 98)) for k in (1, 2))      # (the lower of its first two phalanges' tops)
    tips = {f: hf[8 + 4 * i] for i, f in enumerate(F4)}; out["tip_below_index_top_cm"] = {f: round(100 * (top - t[2]), 2) for f, t in tips.items()}
    cup = {}
    for f, t in tips.items():
        dd = {p: seg_d(t[None], *SL[p])[0][0] for p in SL if p[:-1] in ("Middle", "Ring")}; p = min(dd, key=dd.get); cup[f] = bool((t - SL[p][0]) @ vl[p] > 0.0 and (t - hl[0]) @ nl > 0.0 and dd[p] < 0.035)
    out["tip_in_cup"] = cup
    out["knuckles_over_index_top_cm"] = round(100 * (float(np.mean([hf[i][2] for i in (5, 9, 13, 17)])) - top), 2); out["wrist_over_his_cm"] = round(100 * float(hf[0][2] - hl[0][2]), 2)
    out["palm_centres_dz_cm"] = round(100 * float((hf[0] + hf[9])[2] - (hl[0] + hl[9])[2]) / 2, 2); out["palm_centres_cm"] = round(100 * float(np.linalg.norm((hf[0] + hf[9]) / 2 - (hl[0] + hl[9]) / 2)), 2); out["wrists_cm"] = round(100 * float(np.linalg.norm(hf[0] - hl[0])), 2)
    # ---- nobody grabs
    Q, pt = ix["Q"], ix["pt"]; tipm = np.isin(pt, ["Index3", "Middle3", "Ring3"]); pm = np.isin(pt, ["Palm", "Thumb1", "Thumb2", "Thumb3"]); from scipy.spatial import cKDTree
    nrm = ix["N"]; pf = pm & ((nrm @ nl > 0.2) | np.char.startswith(pt.astype(str), "Thumb")); op = cKDTree(Q[pf]).query(Q[tipm])[0]; rr = R["hers"]
    th = [float(2 * np.median(seg_d(rr["Q"][rr["pt"] == f + "2"], *SF[f + "2"])[0])) for f in ("Index", "Middle", "Ring")]
    out["his_tips_to_his_palm_mm"] = round(1000 * float(op.min()), 1); out["her_finger_thick_mm"] = round(1000 * max(th), 1); out["mouth_minus_finger_mm"] = round(1000 * (float(op.min()) - max(th)), 1)
    tq = np.char.startswith(pt.astype(str), "Thumb"); out["his_thumb_to_her_skin_mm"] = round(1000 * float(ix["d"][tq].min()), 1); tq = np.char.startswith(rr["pt"].astype(str), "Thumb"); out["her_thumb_to_his_skin_mm"] = round(1000 * float(rr["d"][tq].min()), 1)
    # ---- fingers through fingers: a bone of one hand crossing the web between two neighbouring fingers of the other
    th_ = []
    for nm, (h, S) in (("hers through his", (hl, SF)), ("his through hers", (hf, SL))):
        for i in (1, 2, 3):
            p, q = h[1 + 4 * i:5 + 4 * i], h[5 + 4 * i:9 + 4 * i]
            for k in range(3):
                for (x, y, z_) in ((p[k], p[k + 1], q[k]), (p[k + 1], q[k + 1], q[k])):
                    for s, (u, v) in S.items():
                        if tri_hit(u, v, x, y, z_): th_.append(f"{nm}: {s} between {FING[i]} and {FING[i + 1]}")
    out["fingers_through"] = sorted(set(th_))
    # (round 2: a finger held between two neighbouring fingers of the other, from opposite sides, within 20 mm axis to axis: interlaced.
    # The web test above also flags her pinky beside his straightened index with her hand on his middle finger, as the hold M is taught)
    sw_ = []
    for nm, (S1, S2) in (("hers between his", (SF, SL)), ("his between hers", (SL, SF))):
        for a, (p0, p1) in S1.items():
            if a.startswith("Thumb"): continue
            P_ = p0[None] + np.linspace(0, 1, 9)[:, None] * (p1 - p0)[None]
            for f1, f2 in (("Index", "Middle"), ("Middle", "Ring"), ("Ring", "Pinky")):
                best = []
                for f in (f1, f2):
                    Q_ = np.concatenate([S2[f + str(k)][0][None] + np.linspace(0, 1, 9)[:, None] * (S2[f + str(k)][1] - S2[f + str(k)][0])[None] for k in (1, 2, 3)])
                    D_ = np.linalg.norm(P_[:, None] - Q_[None], axis=-1); i, j = np.unravel_index(D_.argmin(), D_.shape); best.append((D_[i, j], P_[i], Q_[j]))
                (d1, a1, b1), (d2, a2, b2) = best
                if d1 < 0.02 and d2 < 0.02:
                    u, v = (b1 - a1) / max(d1, 1e-9), (b2 - a2) / max(d2, 1e-9)
                    if u @ v < -0.7: sw_.append(f"{nm}: {a} between {f1} and {f2}")
    out["fingers_sandwiched"] = sorted(set(sw_))
    sc_ = SWC.check(A, TA, B, TB, z["kL"], z["kF"], his, hers); out["sandwich"] = sc_
    if cams:
        pa_ = parts(A, hl); noth = TA[~np.isin(TA, np.flatnonzero(np.char.startswith(pa_.astype(str), "Thumb"))).any(1)]
        out["see_through"] = {n: dict(see_through(A, noth, B, TB, np.array(c["M"]), c["lens"], c["sw"]), with_thumb=see_through(A, TA, B, TB, np.array(c["M"]), c["lens"], c["sw"])) for n, c in cams.items()}
    if do_slip: out["slip"] = slip(A, TA, B, TB, np.array([0, 0, 1.0]), yl)
    p = {"contact hers": out["hers"]["area_1mm_cm2"] >= PASS["area_cm2"], "contact his": out["his"]["area_1mm_cm2"] >= PASS["area_cm2"], "fingers": sum(v >= PASS["finger_min_cm2"] for v in fa.values()) >= PASS["fingers"],
         "underside": out["her_underside_area_cm2"] >= 0.3, "depth": max(out["hers"]["deepest_mm"], out["his"]["deepest_mm"]) <= PASS["depth_mm"], "tips below index": all(v > 0 for v in out["tip_below_index_top_cm"].values()),
         "tips in cup": all(cup[f] for f in ("Middle", "Ring")), "pads inner": out["pads_on_inner_mid_ring_cm2"] >= 0.5, "no grab": out["mouth_minus_finger_mm"] >= PASS["slip_mm"], "no sandwich": sc_["pass"]["never sandwiched"], "index never over": sc_["pass"]["index never over"],
         "thumbs": out["his_thumb_to_her_skin_mm"] >= 10 and out["her_thumb_to_his_skin_mm"] > 1}          # (his thumb 1 cm or more off her: decisions 152)
    if cams: p["see-through"] = all(v["largest_gap_cm"] <= PASS["gap_cm"] for v in out["see_through"].values())
    if do_slip: p["slip"] = bool(out["slip"]["out"])
    out["pass"] = {k: bool(v) for k, v in p.items()}
    if arm is not None: out["depth_against"] = "hand and forearm skin"
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("npz", nargs="*"); ap.add_argument("--bake"); ap.add_argument("--every", type=int, default=4); ap.add_argument("--his", default="Left"); ap.add_argument("--hers", default="Right"); ap.add_argument("--cams"); ap.add_argument("--json"); ap.add_argument("--no-slip", action="store_true"); ap.add_argument("--arm-skin", action="store_true")
    a = ap.parse_args(); cams = json.loads(Path(a.cams).read_text()) if a.cams else None; res = {}
    for f in a.npz:
        with np.load(f) as z_: z = {k: z_[k] for k in z_.files}
        own = None
        if "cam_M" in z: own = {"its camera": {"M": z["cam_M"].tolist(), "lens": float(z["cam_lens"]), "sw": float(z["cam_sw"])}}
        res[f] = measure(z, a.his, a.hers, cams or own, not a.no_slip); print(f, json.dumps(res[f], indent=None), flush=True)
    if a.bake:
        AS = {}
        for i, t, l, ls, fo, fs, VA, TA, kA, VB, TB, kB in geo.joined(a.bake, a.every):
            arm = None
            if a.arm_skin:
                for w_, s_ in ((l, ls), (fo, fs)):
                    if (w_, s_) not in AS: AS[(w_, s_)] = ArmSkin(a.bake, w_, s_)
                arm = {"his": AS[(l, ls)].at(i), "hers": AS[(fo, fs)].at(i)}
            m = measure({"A": VA, "B": VB, "AF": TA, "BF": TB, "kL": kA, "kF": kB}, ls, fs, None, False, arm); k = f"{t:.2f} {l}:{ls}/{fo}:{fs}"; res[k] = m
            print(k, "within 1 mm", m["hers"]["area_1mm_cm2"], "deepest", m["hers"]["deepest_mm"], "FAILS", [x for x, v in m["pass"].items() if not v], flush=True)
    if a.json: Path(a.json).write_text(json.dumps(res, indent=1, default=float))
