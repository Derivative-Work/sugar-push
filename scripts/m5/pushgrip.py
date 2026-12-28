"""M5: on 4 of every sugar push the joined hands push into each other (human interventions 130, 131, 134 and 135: "The grip should still never use the thumbs ... The hands should just push into each other so either
partner can exit if it becomes necessary"). An edit on the recorded dance (rec15.pkl), after backstep.py. Replaces blender/m5_grip4.py, which laid the thumbs on.
At the compression her hand and his slide together along the slot until her folded fingers meet his palm and his fingertips hers; the fingers give or close by a few degrees to lie on the skin; the thumbs are never
moved toward the partner and must stay clear of her or him. Then it is tested: her hand lifted out, with the hands as they are, must meet nothing. Closed from EASE[1] to EASE[2] counts around 4, as recorded again
outside EASE[0] and EASE[3]. The arms are bent again from the shoulders (backstep.limb).
  pushgrip.py <in: dir of <bars>/rec15.pkl> <out dir> [--jobs 12] [--only lead3:26]      Seed: config/seeds.json "m5_grip4"."""
import argparse, json, math, os, pickle, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import backstep as BS, joints as JT  # noqa: E402
from backstep import FK, P, ROOT, HO, limb, hang, ss  # noqa: E402
SEED = json.loads((ROOT / "config/seeds.json").read_text())["m5_grip4"]
EASE = (-.85, -.22, .22, .85)                      # counts from 4: starts to press, pressed, still pressed, as recorded again
N4 = ("Index", "Middle", "Ring", "Pinky"); SHARE = (.55, .85, .60)
LO = np.array([.012, -.004, -.012, -10, -10, -10, 0, -3, -6, -6]); HI = np.array([.026, .020, .012, 10, 10, 10, 27, .01, 34, 34])      # hers toward him, in toward his palm, up (m); turned (deg); his fingers, his index, her fingers, her index bent (deg)
W = None


def weight(c):
    a, b, d, e = EASE; return np.where((c <= a) | (c >= e), 0.0, np.where(c < b, ss((c - a) / (b - a)), np.where(c <= d, 1.0, ss((e - c) / (e - d)))))


class Hand:
    """one hand of one dancer: its skin by bone, in the bones' own frames"""
    def __init__(s, S, n, side):
        s.n, s.side, K = n, side, S.sk[n]; s.V, s.of = [], []
        for m, co, bo in K.meshes:
            if not m["skin"]: continue
            for b in [x for x in K.names if x.startswith(P + side + "Hand")]:
                v = co[bo == K.i[b]]
                if len(v): I = np.linalg.inv(K.rest[K.i[b]]); s.V.append((b, v @ I[:3, :3].T + I[:3, 3])); s.of += [b.replace(P + side + "Hand", "") or "Palm"] * len(v)
        s.of = np.array(s.of); s.palm = s.of == "Palm"; s.thumb = np.char.startswith(s.of, "Thumb"); s.fing = ~s.palm & ~s.thumb; s.bones = hang({b: 0 for b in K.names}, side); s.S = S

    def skin(s, M): return np.concatenate([v @ M[b][:3, :3].T + M[b][:3, 3] for b, v in s.V])

    def axis(s, M):
        """for each vertex the bone it hangs on: its two ends"""
        A, B = [], []
        for b, v in s.V: A.append(np.repeat(M[b][None, :3, 3], len(v), 0)); B.append(np.repeat(s.S.tail(s.n, M, b[len(P):])[None], len(v), 0))
        return np.concatenate(A), np.concatenate(B)

    def bend(s, M, f, deg):
        """finger f bent further about its own hinges by deg (shared over its joints), - opened"""
        bs = [P + f"{s.side}Hand{f}{k}" for k in (1, 2, 3)]; p = [M[b][:3, 3] for b in bs] + [s.S.tail(s.n, M, f"{s.side}Hand{f}3")]; ax = np.cross(p[1] - p[0], p[3] - p[1]); ax /= np.linalg.norm(ax) + 1e-12
        for k in range(3):
            R = FK.rot(ax, deg * SHARE[k]); h = M[bs[k]][:3, 3].copy()
            for b in bs[k:]: m = M[b].copy(); m[:3, :3] = R @ m[:3, :3]; m[:3, 3] = h + R @ (m[:3, 3] - h); M[b] = m


def seg(X, A, B): ab = B - A; t = np.clip(((X - A) * ab).sum(1) / np.maximum((ab ** 2).sum(1), 1e-12), 0, 1)[:, None]; return np.linalg.norm(X - (A + ab * t), axis=1)


def into(X, V, A, B, tree):
    """how deep points sit in a skin (m, + inside, - the distance outside)"""
    d, j = tree.query(X); e = seg(V[j], A[j], B[j]) - seg(X, A[j], B[j]); return np.where(d > .02, -d, np.where(e > 0, np.minimum(e, d + .003), -d)), j


def shaped(H, G, MH, MG, x, ax, w=1.0):
    """both hands with the changes x (LO..HI) at weight w: his fingers bent, hers bent, hers turned about her knuckles and moved toward him (all of it on hers; shared out later)"""
    a = {b: MH[b].copy() for b in H.bones}; g = {b: MG[b].copy() for b in G.bones}; x = np.asarray(x) * w
    for f in N4: H.bend(a, f, x[7] if f == "Index" else x[6]); G.bend(g, f, x[9] if f == "Index" else x[8])
    c = MG[P + G.side + "HandMiddle1"][:3, 3]; u, l, z = ax; R = FK.rot(u, x[3]) @ FK.rot(l, x[4]) @ FK.rot(z, x[5]); T = u * x[0] + l * x[1] + z * x[2]
    for b in g: m = g[b]; m[:3, :3] = R @ m[:3, :3]; m[:3, 3] = c + R @ (m[:3, 3] - c) + T
    return a, g, (c, R, T)


def look(H, G, a, g):
    VH, VG = H.skin(a), G.skin(g); AH, BH = H.axis(a); AG, BG = G.axis(g); tH, tG = cKDTree(VH), cKDTree(VG); dG, jG = into(VG, VH, AH, BH, tH); dH, jH = into(VH, VG, AG, BG, tG); return VH, VG, dG, jG, dH, jH


def held(VH, VG, u):
    """what of his thumb and index lies over her hand on her way out (her fingers only hang over his others, and slip off them): the share of that skin above some of hers, for the best of three ways (up, up and back, up and a little back)"""
    o = []
    for d in ([0, 0, 1.0], -.45 * u + [0, 0, 1.0], -u + [0, 0, 1.0]):
        d = np.array(d) / np.linalg.norm(d); e = np.cross(d, [0, 1.0, 0]); e /= np.linalg.norm(e); B = np.stack([e, np.cross(d, e)], 1); T = cKDTree(VG @ B); hg = VG @ d; hh = VH @ d; dd, jj = T.query(VH @ B, k=12, distance_upper_bound=.004); ok = np.isfinite(dd); low = np.where(ok, np.append(hg, 9.)[np.where(ok, jj, len(hg))], 9.).min(1); o.append(float((hh > low + .003).mean()))
    return min(o)


def dP(X, V, m): return cKDTree(V[m]).query(X)[0]


def score(H, G, a, g, x, base, u, hd0=0.0, tc=.009):
    VH, VG, dG, jG, dH, jH = look(H, G, a, g); near = .0022
    her_in_his = (G.fing & (dG > -near) & H.palm[jG]).sum() / max(G.fing.sum(), 1); his_in_her = (H.fing & (dH > -near) & G.palm[jH]).sum() / max(H.fing.sum(), 1); fing = (G.fing & (dG > -near) & H.fing[jG]).sum() / max(G.fing.sum(), 1)
    deep = max(dG.max(), dH.max()); lim = max(.002, min(base, .0035)); over = np.maximum(dG - lim, 0).sum() + np.maximum(dH - lim, 0).sum()
    th = max(dG[G.thumb].max(), dH[H.thumb].max(), dH[~H.thumb].max() if False else -1, (dG[~G.thumb & H.thumb[jG]].max() if (~G.thumb & H.thumb[jG]).any() else -1), (dH[~H.thumb & G.thumb[jH]].max() if (~H.thumb & G.thumb[jH]).any() else -1))      # nearest a thumb comes to the partner (-m)
    far = lambda m, d: max(-float(np.sort(d[m])[-12:].mean()), 0)                                # how far the nearest dozen points still are
    ga = far(G.fing, -dP(VG, VH, H.palm)); gb = far(H.fing, -dP(VH, VG, G.palm)); r = (np.asarray(x) / np.maximum(np.abs(LO), HI)); hd = held(VH[H.thumb | np.char.startswith(H.of, 'Index')], VG, u); cost = 60 * max(hd - hd0 - .01, 0) + 60 * ga + 250 * gb - 2 * min(her_in_his, .05) / .05 - 9 * min(his_in_her, .12) / .12 - 4 * min(fing, .15) / .15  + 2500 * max(deep - lim, 0) + 30 * over + 900 * max(th + tc, 0) + .5 * float((r[1:] ** 2).sum())
    return cost, dict(over_her_hand=round(hd, 3), her_fingers_to_his_palm_mm=round(1000 * ga, 1), his_fingers_to_her_palm_mm=round(1000 * gb, 1), fingers_on_fingers=round(float(fing), 3), her_fingers_on_his_palm=round(float(her_in_his), 3), his_fingers_on_her_palm=round(float(his_in_her), 3), deepest_mm=round(1000 * float(deep), 1), thumb_clear_mm=round(-1000 * float(th), 1))


def strain(H, G, MH, MG, a, g, T, kH, kG):
    """how far either arm goes past its joints' limits (scripts/m5/joints.py) with the hands so, half the way each: (frames past the injury line, degrees past the natural range)"""
    bad, nat = 0, 0.0
    for X, M, h, k, who in ((H, MH, a, kH, "him"), (G, MG, g, kG, "her")):
        t = h[P + X.side + "Hand"].copy(); t[:3, 3] -= .5 * T; O, D, _ = limb(M, (X.side + "Arm", X.side + "ForeArm", X.side + "Hand"), M[P + X.side + "Arm"][:3, 3], t); sh, el, wr = (2, 3, 4) if X.side == "Right" else (5, 6, 7); b = HO[X.side]; q = k.copy()
        q[el] = O[P + X.side + "ForeArm"][:3, 3]; q[wr] = q[b] = t[:3, 3]
        for f, j in (("Index", 5), ("Middle", 9), ("Pinky", 17)): q[b + j] = h[P + X.side + "Hand" + f + "1"][:3, 3] - .5 * T
        r = JT.read_kp([q], X.side, who)[0]; bad += len(r["injury"]); nat += sum(r["natural"].values())
    return bad, nat


def leaves(H, G, a, g, u):
    """can she lift her hand out: moved up to 9 cm along a few ways (up, up and back), the worst it runs into over what it has; the best way's, mm"""
    base = max(look(H, G, a, g)[2].max(), .0015); best = (9e9, None)
    for nm, d in (("up", [0, 0, 1.0]), ("up and back", -u + [0, 0, 1.0]), ("back", -u + [0, 0, .35])):
        d = np.array(d) / np.linalg.norm(d); worst = 0
        for s in np.arange(.006, .091, .006):
            q = {b: m.copy() for b, m in g.items()}
            for m in q.values(): m[:3, 3] += d * s
            L = look(H, G, a, q); worst = max(worst, L[2].max() - base, L[4].max() - base)
        best = min(best, (1000 * worst, nm))
    return round(float(best[0]), 1), best[1]


def axes(u, sl):
    """toward him along the slot; across it, into the palm of that hand of his; up"""
    return u, np.cross([0, 0, 1.0], u) * (-1 if sl == "Left" else 1), np.array([0, 0, 1.0])


def find(job):
    L, F, sl, sf, i, u, seed, t4, bt = job; S, j = W.at[i]; MH, MG = S.fk(L, j), S.fk(F, j); H, G = Hand(S, L, sl), Hand(S, F, sf); u = np.asarray(u); ax = axes(u, sl); rng = np.random.default_rng([SEED, seed])
    kH, kG = np.asarray(S.Z["kp"][L][j], float), np.asarray(S.Z["kp"][F][j], float)
    def f(x):
        a, g, (_, _, T) = shaped(H, G, MH, MG, x, ax); c, m = score(H, G, a, g, x, base, u, hd0, tc); s = strain(H, G, MH, MG, a, g, T, kH, kG); return c + 12 * max(s[0] - s0[0], 0) + .25 * max(s[1] - s0[1], 0), {**m, "past_joint_limits": s[0], "past_natural_deg": round(s[1], 1)}
    s0 = (0, 0.0); base = .0035; hd0 = 0.0; tc = .009; c0, m0 = f(np.zeros(10)); base = m0["deepest_mm"] / 1000; hd0 = m0["over_her_hand"]; s0 = (m0["past_joint_limits"], m0["past_natural_deg"]); tc = min(m0["thumb_clear_mm"] / 1000, .02); c0, m0 = f(np.zeros(10)); best = (9e9, None, None)
    for q in np.linspace(0, HI[6], 9):                                                      # first his fingers giving way inward and her hand after them
        for s in np.linspace(LO[0], HI[0], 6):
            for t in np.linspace(0, HI[1], 6): x = np.zeros(10); x[0] = s; x[1] = t; x[6] = q; c, m = f(x); best = min(best, (c, x, m), key=lambda t: t[0])
    for it in range(200): x = LO + (HI - LO) * rng.random(10); x[1:6] *= .6; x[8:] *= .6; c, m = f(x); best = min(best, (c, x, m), key=lambda t: t[0])
    for it in range(1100): x = np.clip(best[1] + rng.normal(0, 1, 10) * (HI - LO) * .16 * (1 - it / 1160) * (rng.random(10) < .5), LO, HI); c, m = f(x); best = min(best, (c, x, m), key=lambda t: t[0])
    # on every frame of the way in and out: no arm past a limit it wasn't past in the recording, else the whole push a little less
    fr = []
    for q in range(max(0, int(t4 + EASE[0] * bt) - W.F[0]), min(W.n, int(t4 + EASE[3] * bt) + 2 - W.F[0])):
        w = float(weight(np.array((W.F[q] - t4) / bt)))
        if w > 0: S_, j_ = W.at[q]; h, g_ = S_.fk(L, j_), S_.fk(F, j_); kh, kg = np.asarray(S_.Z["kp"][L][j_], float), np.asarray(S_.Z["kp"][F][j_], float); fr.append((w, h, g_, kh, kg, strain(H, G, h, g_, *shaped(H, G, h, g_, np.zeros(10), ax)[:2], np.zeros(3), kh, kg)[0]))
    for scale in (1.0, .85, .7, .55, .4, .25, .1, 0.0):
        if all(strain(H, G, h, g_, *(lambda t: (t[0], t[1], t[2][2]))(shaped(H, G, h, g_, best[1] * scale, ax, w)), kh, kg)[0] <= n0 for w, h, g_, kh, kg, n0 in fr): break
    a, g, (_, _, T) = shaped(H, G, MH, MG, best[1] * scale, ax); best = (0, best[1] * scale, {**score(H, G, a, g, best[1] * scale, base, u, hd0, tc)[1], "past_joint_limits": strain(H, G, MH, MG, a, g, T, kH, kG)[0], "scale": scale})
    a, g, _ = shaped(H, G, MH, MG, best[1], ax); out = leaves(H, G, a, g, u); a0, g0, _ = shaped(H, G, MH, MG, np.zeros(10), ax)
    return dict(x=best[1].tolist(), before=m0, after=best[2], lifts_out_mm=out[0], lifts_out=out[1], lifts_out_before_mm=leaves(H, G, a0, g0, u)[0])


def init(src, sk=None):
    global W; W = BS.Song([BS.Floor(p, sk) for p in src] if sk else src, ROOT / "renders/m3/dance/skeletons_r42.npz")


def class_skeletons(rep):
    C = FK.Span(str(next(Path(rep).glob("*/rec15.pkl"))), str(ROOT / "renders/m3/dance/skeletons_r42.npz")); return {e["person"]: C.sk[n] for n, e in C.Z["dancers"].items()}


def main(src, dst, jobs, only, sk=None):
    global W
    srcs = [Path(src) / "rec15.pkl"] if sk else [Path(src) / w / "rec15.pkl" for w in sorted(os.listdir(src)) if (Path(src) / w / "rec15.pkl").exists()]; init(srcs, sk); Q = json.load(open(ROOT / "config/m5_sequence.json")); J, meta = [], []; t0 = time.time()
    if 1:
        for name, b0, L, F, t1, btf in (BS.floor_patterns(Q, W.parts[0]) if sk else BS.class_patterns(Q)):
            if name not in ("SP", "XSP", "SPH") or (sk and name == "SPH"): continue            # (in the last part the held push's hands merge: human interventions 107, left as they are; SPF is the frozen one)
            it = dict(name=name, b0=b0); bt = btf / 30; t4 = t1 + next(x for x, c in Q["vocabulary"][name]["count_beats"] if c == "4") * btf; i = int(round(t4)) - W.F[0]
            if not 0 <= i < W.n or L not in W.kp or F not in W.kp or (only and f"{L}:{b0}" not in only): continue
            u = (W.kp[L][i, [8, 11]].mean(0) - W.kp[F][i, [8, 11]].mean(0)) * [1, 1, 0]; u /= np.linalg.norm(u)
            for sl, sf in (("Left", "Right"), ("Right", "Left")):
                gp = BS.gaps(W, L, sl, F, sf)[i]
                if gp > .045: print("PUSHGRIP not joined", L, sl, it["name"], it["b0"], round(100 * gp, 1), "cm", flush=True); continue
                J.append((L, F, sl, sf, i, u.tolist(), it["b0"] * 2 + (sl == "Left"), t4, bt * 30)); meta.append(dict(lead=L, follow=F, side=sl, name=it["name"], b0=it["b0"], t4=t4, bt=bt * 30))
    with ProcessPoolExecutor(jobs, initializer=init, initargs=(srcs, sk)) as ex: R = list(ex.map(find, J))
    done = set()
    for (L, F, sl, sf, i4, u, *_), m, r in zip(J, meta, R):
        m.update(r); ax = axes(np.array(u), sl); S0 = W.at[i4][0]; H, G = Hand(S0, L, sl), Hand(S0, F, sf)
        for i in range(max(0, int(m["t4"] + EASE[0] * m["bt"]) - W.F[0]), min(W.n, int(m["t4"] + EASE[3] * m["bt"]) + 2 - W.F[0])):
            w = float(weight(np.array((W.F[i] - m["t4"]) / m["bt"])))
            if w <= 0: continue
            S, j = W.at[i]; MH, MG = S.fk(L, j), S.fk(F, j); a, g, (c, Rm, T) = shaped(H, G, MH, MG, r["x"], ax, w)
            for n, sd, M, h, sh in ((L, sl, MH, a, -.5 * T), (F, sf, MG, g, -.5 * T)):               # half the way each: his hand toward her, hers toward him
                for q in h.values(): q[:3, 3] += sh
                hb = P + sd + "Hand"; O, D, short = limb(M, (sd + "Arm", sd + "ForeArm", sd + "Hand"), M[P + sd + "Arm"][:3, 3], h[hb]); N = dict(M); N.update(O); D2 = D @ M[hb] @ np.linalg.inv(h[hb]); e = S.Z["dancers"][n]
                for b, q in h.items(): N[b] = D2 @ q
                for b in [P + sd + "Arm", P + sd + "ForeArm"] + H.bones * (n == L) + G.bones * (n == F):
                    if b in e["bones"]:
                        k = e["bones"].index(b); q = S.local_q(n, N, b)[0]; e["q"][j, k] = q if q @ e["q"][j, k] >= 0 else -q
                S.Z["kp"][n][j] = S.arm_hand_kp(n, S.fk(n, j), np.asarray(S.Z["kp"][n][j], float)); done.add((n, i))
    for S, s in zip(W.parts, sorted(srcs, key=lambda p: pickle.load(open(p, "rb"))["frames"][0])):
        Z = S.Z; o = Path(dst) if sk else Path(dst) / Path(s).parent.name
        for f_, per in Z["check"].items():
            for n in per: M = S.fk(n, S.fi[int(f_)]); per[n] = {b: [list(map(float, q)) for q in M[b]] for b in per[n]}
        Z["made"] = time.strftime("%Y-%m-%d %H:%M:%S"); Z["pushgrip"] = dict(source=str(s)); os.makedirs(o, exist_ok=bool(sk)); pickle.dump(Z, open(o / "rec15.pkl", "wb")); nm = "joints_rec.npz" if sk else "joints.npz"; D = dict(np.load(Path(s).parent / nm, allow_pickle=True)); D.update({"kp_" + n: np.asarray(v, np.float32) for n, v in Z["kp"].items()}); np.savez_compressed(o / nm, **D)
    json.dump(meta, open(Path(dst) / "pushgrip.json", "w"), indent=1); g = lambda k, d: np.array([m[d][k] for m in meta]); med = lambda x: round(float(np.median(x)), 3)
    print(f"PUSHGRIP {len(meta)} pairs of hands, {len(done)} dancer-frames, {time.time() - t0:.0f} s | on the palms: hers {med(g('her_fingers_on_his_palm', 'before'))} > {med(g('her_fingers_on_his_palm', 'after'))}, his {med(g('his_fingers_on_her_palm', 'before'))} > {med(g('his_fingers_on_her_palm', 'after'))} | deepest mm {g('deepest_mm', 'before').max()} > {g('deepest_mm', 'after').max()} | thumbs clear mm least {g('thumb_clear_mm', 'before').min()} > {g('thumb_clear_mm', 'after').min()} | joints past the limit {g('past_joint_limits', 'before').sum()} > {g('past_joint_limits', 'after').sum()} | eased back {sum(m["after"]["scale"] < 1 for m in meta)} | lifting out meets at most {max(m['lifts_out_mm'] for m in meta)} mm (before {max(m['lifts_out_before_mm'] for m in meta)})", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("dst"); ap.add_argument("--jobs", type=int, default=12); ap.add_argument("--only"); ap.add_argument("--floors", help="the source holds the floors of the last part (<floor>/rec15.pkl); this: a class replay to take the figures' skeletons from"); a = ap.parse_args()
    if a.floors:
        for k in sorted(os.listdir(a.src)): print(k, end=": ", flush=True); main(Path(a.src) / k, Path(a.dst) / k, a.jobs, None, class_skeletons(a.floors))
    else: main(a.src, a.dst, a.jobs, a.only.split(",") if a.only else None)
