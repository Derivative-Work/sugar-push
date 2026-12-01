"""The rings' shapes (config/m5_rings.json), in numpy only: used by blender/m5_animatic.py to make the meshes and by scripts/m5/rings_test.py to
measure them on the baked people. One finger's skin at rest is cut across its proximal phalanx; the band's inside follows those cuts, so it
fits that person's own finger, and the outside is a smooth ring. A ring moves with the skin it sits on (the skin's own weights round the
band, one set for the whole ring, so it stays a rigid piece of metal). Units: metres, the armature's rest space."""
import numpy as np

MM = 0.001


def loops(V, TT, p0, n):
    """the closed curves where the plane (p0, n) cuts the triangles: [points in order]"""
    d = (V - p0) @ n
    P, adj = {}, {}
    for t in TT:
        a = []
        for i, j in ((0, 1), (1, 2), (2, 0)):
            x, y = d[t[i]], d[t[j]]
            if (x < 0) != (y < 0):
                u = x / (x - y)
                e = (min(t[i], t[j]), max(t[i], t[j]))
                P[e] = V[t[i]] * (1 - u) + V[t[j]] * u
                a.append(e)
        if len(a) == 2:
            adj.setdefault(a[0], []).append(a[1])
            adj.setdefault(a[1], []).append(a[0])
    seen, out = set(), []
    for s in adj:
        if s in seen:
            continue
        c, cur = [s], s
        seen.add(s)
        while True:
            nx = [q for q in adj[cur] if q not in seen]
            if not nx:
                break
            cur = nx[0]
            seen.add(cur)
            c.append(cur)
        out.append(np.array([P[e] for e in c]))
    return out


def frame(rest, bi, side, finger):
    """the finger's axis, its length, its back's direction (dorsal) and its side's, at rest"""
    b = f"{side}Hand{finger}1"
    h, nx = rest[bi[b]][:3, 3], rest[bi[f"{side}Hand{finger}2"]][:3, 3]
    ax = nx - h
    L = float(np.linalg.norm(ax))
    ax = ax / L
    y = rest[bi[f"{side}Hand"]][:3, 1]
    t = rest[bi[f"{side}HandIndex1"]][:3, 3] - rest[bi[f"{side}HandPinky1"]][:3, 3]
    y = y / np.linalg.norm(y)
    t = t - y * (t @ y)
    t = t / np.linalg.norm(t)
    n = np.cross(y, t) if side == "Left" else np.cross(t, y)          # (out of the palm: dance_body.hand_axes)
    dorsal = -n
    dorsal = dorsal - ax * (dorsal @ ax)
    dorsal = dorsal / np.linalg.norm(dorsal)
    return h, ax, L, dorsal, np.cross(ax, dorsal)


def contour(V, TT, p0, ax, e1, e2, n_ang):
    """the finger's outline in the plane through p0, as radius over n_ang angles from the outline's middle; None if it isn't a free finger there"""
    best = None
    for q in loops(V, TT, p0, ax):
        if len(q) < 8:
            continue
        m = np.array([q[:, None][i] for i in range(len(q))]).reshape(-1, 3).mean(0)
        r = np.linalg.norm(q - m, axis=1)
        if np.linalg.norm(m - p0) < 0.013 and r.max() < 0.016 and (best is None or np.linalg.norm(m - p0) < best[0]):
            best = (np.linalg.norm(m - p0), q, m)
    if best is None:
        return None
    q, m = best[1], best[2]
    a = np.arctan2((q - m) @ e2, (q - m) @ e1)
    r = np.linalg.norm(q - m, axis=1)
    o = np.argsort(a)
    a, r = a[o], r[o]
    th = np.linspace(-np.pi, np.pi, n_ang, endpoint=False)
    return np.interp(th, np.r_[a[-1] - 2 * np.pi, a, a[0] + 2 * np.pi], np.r_[r[-1], r, r[0]]), m


def smooth(r, keep):
    F = np.fft.rfft(r)
    F[keep + 1:] = 0
    return np.fft.irfft(F, len(r))


def build(P, side, finger, spec):
    """P: V (n,3), T, K (0: skin), I, X, bones (no prefix), rest, as scripts/m5/skin_through.py's Person. Returns {"V", "F" (quads/tris),
    "w": {bone: weight}, "facts": {...}} in rest space, or None if the finger isn't free there."""
    bi = {b: i for i, b in enumerate(P["bones"])}
    h, ax, L, dorsal, e2 = frame(P["rest"], bi, side, finger)
    skin = P["T"][P["K"] == 0]
    c = P["V"][skin].mean(1)
    TT = skin[(np.linalg.norm(c - (h + ax * L * spec["at"]), axis=1) < 0.05)]
    n_ang = 48
    s0 = spec["at"] * L
    half = spec["band_mm"] * MM / 2
    offs = np.linspace(-half, half, 5)
    rows = []
    for o in offs:
        ct = contour(P["V"], TT, h + ax * (s0 + o), ax, dorsal, e2, n_ang)
        if ct is None:
            return None
        rows.append(ct)
    th = np.linspace(-np.pi, np.pi, n_ang, endpoint=False)
    mids = [m for _, m in rows]
    ax0 = ax
    VV, FF = [], []
    cl, tk = spec["clear_mm"] * MM, spec["thick_mm"] * MM
    inner, outer = [], []
    ref = smooth(np.mean([r for r, _ in rows], 0), 3)
    for (r, m), o in zip(rows, offs):
        ri = r + cl
        round_ = 1.0 - 0.35 * (abs(o) / half) ** 3                           # (the edges rounded off)
        ro = np.maximum(ref + cl + tk * round_, ri + 0.35 * tk * round_)
        inner.append(np.stack([m + dorsal * (np.cos(t) * x) + e2 * (np.sin(t) * x) for t, x in zip(th, ri)]))
        outer.append(np.stack([m + dorsal * (np.cos(t) * x) + e2 * (np.sin(t) * x) for t, x in zip(th, ro)]))
    rings = inner + outer[::-1]
    for q in rings:
        VV.append(q)
    nR = len(rings)
    for k in range(nR):
        k2 = (k + 1) % nR
        for j in range(n_ang):
            j2 = (j + 1) % n_ang
            FF.append((k * n_ang + j, k * n_ang + j2, k2 * n_ang + j2, k2 * n_ang + j))
    n_inner = 5 * n_ang
    base = nR * n_ang
    facts = {"r_mm": round(float(np.mean([r.mean() for r, _ in rows]) * 1000), 2), "L_mm": round(L * 1000, 1)}
    if spec.get("face_mm"):
        # the flat oval, its underside on the skin of the finger's back, its top plain
        a_, b_ = spec["face_mm"][0] * MM / 2, spec["face_mm"][1] * MM / 2          # (along the finger, across it)
        m0 = mids[2]
        r0 = float(np.interp(0.0, th, rows[2][0]))
        top = m0 + dorsal * (r0 + cl + spec["face_up_mm"] * MM)
        seg = 28
        ph = np.linspace(0, 2 * np.pi, seg, endpoint=False)
        pt = [top + ax0 * (a_ * np.cos(t)) + e2 * (b_ * np.sin(t)) for t in ph]
        pu = [top - dorsal * (0.55 * MM) + ax0 * (a_ * 1.06 * np.cos(t)) + e2 * (b_ * 1.06 * np.sin(t)) for t in ph]     # (its edge, rounded out a little)

        def on_skin(q):
            """straight down onto the finger from above, at the same place: the skin's height there"""
            best = None
            a3, b3, c3 = P["V"][TT[:, 0]], P["V"][TT[:, 1]], P["V"][TT[:, 2]]
            d = -dorsal
            e1_, e2_ = b3 - a3, c3 - a3
            hh = np.cross(d, e2_)
            det = (e1_ * hh).sum(1)
            ok = np.abs(det) > 1e-14
            g = np.where(ok, 1 / np.where(ok, det, 1), 0)
            s = q - a3
            u = g * (s * hh).sum(1)
            qv = np.cross(s, e1_)
            w = g * (qv @ d)
            tt = g * (e2_ * qv).sum(1)
            m = ok & (u >= -1e-6) & (w >= -1e-6) & (u + w <= 1 + 1e-6) & (tt > -0.004)
            return float(tt[m].min()) if m.any() else None
        low = []
        for q in pu:
            t = on_skin(q)
            low.append(q - dorsal * ((t if t is not None else 1.5 * MM) - cl))
        V2 = np.array(pt + pu + low + [top, np.mean(low, 0)])
        VV.append(V2)
        o0 = base
        for j in range(seg):
            j2 = (j + 1) % seg
            FF += [(o0 + j, o0 + j2, o0 + seg + j2, o0 + seg + j), (o0 + seg + j, o0 + seg + j2, o0 + 2 * seg + j2, o0 + 2 * seg + j), (o0 + 3 * seg, o0 + j2, o0 + j)]
        facts["face_top_mm"] = round((r0 + cl + spec["face_up_mm"] * MM) * 1000, 2)
        facts["face_px_mm"] = spec["face_mm"]
    V_ = np.concatenate(VV)
    # weights: each vertex of the band moves with the skin point straight under it (so it neither sinks nor lifts as the finger bends), the
    # face as one piece with the skin under its middle. W is (n vertices, bones)
    tri = P["V"][TT]
    tc = tri.mean(1)
    nb = len(P["bones"])

    def skin_w(v):
        w = np.zeros(nb)
        for j in range(P["I"].shape[1]):
            if P["I"][v, j] >= 0:
                w[P["I"][v, j]] += P["X"][v, j]
        return w / max(w.sum(), 1e-9)

    def at(q):
        """the weights of the skin's nearest point to q: barycentric over its nearest triangle, of this finger only"""
        near = np.argsort(((tc - q) ** 2).sum(1))[:14]
        best = None
        for j in near:
            A_, B_, C_ = tri[j]
            ab, ac, ap = B_ - A_, C_ - A_, q - A_
            d1, d2, d00, d01, d11 = ab @ ap, ac @ ap, ab @ ab, ab @ ac, ac @ ac
            den = max(d00 * d11 - d01 * d01, 1e-20)
            v, w = np.clip((d11 * d1 - d01 * d2) / den, 0, 1), np.clip((d00 * d2 - d01 * d1) / den, 0, 1)
            s = max(v + w, 1.0)
            v, w = v / s, w / s
            cl_ = A_ + ab * v + ac * w
            dd = np.linalg.norm(q - cl_)
            if best is None or dd < best[0]:
                best = (dd, j, v, w)
        _, j, v, w = best
        return (1 - v - w) * skin_w(TT[j][0]) + v * skin_w(TT[j][1]) + w * skin_w(TT[j][2])
    Wm = np.zeros((len(V_), nb))
    inner_w = np.array([at(q) for q in V_[:n_inner]])
    Wm[:n_inner] = inner_w
    for k in range(5):
        Wm[n_inner + k * n_ang: n_inner + (k + 1) * n_ang] = inner_w[(4 - k) * n_ang: (5 - k) * n_ang]          # (the outside takes the inside's, vertex for vertex)
    if spec.get("face_mm"):
        # (the face is one flat piece: the mean of the band's weights on the finger's back within its width)
        ang = th
        hit = [k * n_ang + j for k in range(5) for j in range(n_ang) if abs(ang[j]) < 0.35]
        Wm[base:] = inner_w[hit].mean(0)
    facts["main_weight"] = [round(float(Wm[:n_inner].max(1).mean()), 3), P["bones"][int(np.argmax(Wm[:n_inner].sum(0)))]]
    return {"V": V_, "F": FF, "W": Wm, "n_inner": n_inner, "n_ang": n_ang, "facts": facts, "axis": ax, "dorsal": dorsal, "mid": np.mean(mids, 0), "half": half, "TT": TT}


def fan(F):
    """triangles"""
    out = []
    for f in F:
        for k in range(1, len(f) - 1):
            out.append((f[0], f[k], f[k + 1]))
    return np.array(out, int)
