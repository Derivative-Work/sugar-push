"""Hand-mesh geometry for scripts/m5/contact.py and sandwich.py (from scratch/m3_dance/grip2/geo.py, the hold's stills, production log 132):
point-to-triangle distances (brute force, culled), winding numbers, dense sampling, the cut wrist capped; and the skinned hands of a solved
span from a bake (scripts/m5/skin_bake.py): every class dancer's hand at every baked time, with the 66-joint hand keypoints. Numba; metres."""
import math
import numpy as np
import numba as nb
nb.set_num_threads(4)


@nb.njit(fastmath=True, cache=True)
def _cp(p, a, b, c, out):
    """closest point's barycentrics on abc (Ericson)"""
    abx, aby, abz = b[0]-a[0], b[1]-a[1], b[2]-a[2]; acx, acy, acz = c[0]-a[0], c[1]-a[1], c[2]-a[2]
    apx, apy, apz = p[0]-a[0], p[1]-a[1], p[2]-a[2]
    d1 = abx*apx+aby*apy+abz*apz; d2 = acx*apx+acy*apy+acz*apz
    if d1 <= 0 and d2 <= 0: out[0], out[1], out[2] = 1., 0., 0.; return
    bpx, bpy, bpz = p[0]-b[0], p[1]-b[1], p[2]-b[2]
    d3 = abx*bpx+aby*bpy+abz*bpz; d4 = acx*bpx+acy*bpy+acz*bpz
    if d3 >= 0 and d4 <= d3: out[0], out[1], out[2] = 0., 1., 0.; return
    vc = d1*d4-d3*d2
    if vc <= 0 and d1 >= 0 and d3 <= 0:
        v = d1/(d1-d3) if d1 != d3 else 0.; out[0], out[1], out[2] = 1-v, v, 0.; return
    cpx, cpy, cpz = p[0]-c[0], p[1]-c[1], p[2]-c[2]
    d5 = abx*cpx+aby*cpy+abz*cpz; d6 = acx*cpx+acy*cpy+acz*cpz
    if d6 >= 0 and d5 <= d6: out[0], out[1], out[2] = 0., 0., 1.; return
    vb = d5*d2-d1*d6
    if vb <= 0 and d2 >= 0 and d6 <= 0:
        w = d2/(d2-d6) if d2 != d6 else 0.; out[0], out[1], out[2] = 1-w, 0., w; return
    va = d3*d6-d5*d4
    if va <= 0 and (d4-d3) >= 0 and (d5-d6) >= 0:
        den = (d4-d3)+(d5-d6); w = (d4-d3)/den if den != 0 else 0.; out[0], out[1], out[2] = 0., 1-w, w; return
    den = va+vb+vc
    if den == 0: out[0], out[1], out[2] = 1., 0., 0.; return
    v = vb/den; w = vc/den; out[0], out[1], out[2] = 1-v-w, v, w


@nb.njit(parallel=True, fastmath=True, cache=True)
def nearest(Q, V, T, skip_bd, bd):
    """for each q: (distance, triangle, barycentrics). skip_bd: triangles with a vertex in bd (bool per vertex) are left out"""
    n, m = len(Q), len(T)
    C = np.empty((m, 3)); R = np.empty(m)
    for j in range(m):
        for k in range(3): C[j, k] = (V[T[j, 0], k]+V[T[j, 1], k]+V[T[j, 2], k])/3
        r = 0.
        for i in range(3):
            s = 0.
            for k in range(3): s += (V[T[j, i], k]-C[j, k])**2
            r = max(r, s)
        R[j] = math.sqrt(r)
    D_ = np.empty(n); J = np.empty(n, np.int64); Bc = np.empty((n, 3))
    for i in nb.prange(n):
        q = Q[i]; best = 1e9; bj = -1; out = np.empty(3); b0 = 0.; b1 = 0.; b2 = 0.
        for j in range(m):
            if skip_bd and (bd[T[j, 0]] or bd[T[j, 1]] or bd[T[j, 2]]): continue
            dx, dy, dz = q[0]-C[j, 0], q[1]-C[j, 1], q[2]-C[j, 2]
            lb = best+R[j]
            if dx*dx+dy*dy+dz*dz > lb*lb: continue
            _cp(q, V[T[j, 0]], V[T[j, 1]], V[T[j, 2]], out)
            s = 0.
            for k in range(3):
                x = out[0]*V[T[j, 0], k]+out[1]*V[T[j, 1], k]+out[2]*V[T[j, 2], k]-q[k]; s += x*x
            s = math.sqrt(s)
            if s < best: best = s; bj = j; b0, b1, b2 = out[0], out[1], out[2]
        D_[i] = best; J[i] = bj; Bc[i, 0], Bc[i, 1], Bc[i, 2] = b0, b1, b2
    return D_, J, Bc


@nb.njit(parallel=True, fastmath=True, cache=True)
def winding(Q, V, T):
    n, m = len(Q), len(T); W = np.empty(n)
    for i in nb.prange(n):
        q = Q[i]; s = 0.
        for j in range(m):
            ax, ay, az = V[T[j, 0], 0]-q[0], V[T[j, 0], 1]-q[1], V[T[j, 0], 2]-q[2]
            bx, by, bz = V[T[j, 1], 0]-q[0], V[T[j, 1], 1]-q[1], V[T[j, 1], 2]-q[2]
            cx, cy, cz = V[T[j, 2], 0]-q[0], V[T[j, 2], 1]-q[1], V[T[j, 2], 2]-q[2]
            la, lb, lc = math.sqrt(ax*ax+ay*ay+az*az), math.sqrt(bx*bx+by*by+bz*bz), math.sqrt(cx*cx+cy*cy+cz*cz)
            det = ax*(by*cz-bz*cy)+ay*(bz*cx-bx*cz)+az*(bx*cy-by*cx)
            den = la*lb*lc+(ax*bx+ay*by+az*bz)*lc+(bx*cx+by*cy+bz*cz)*la+(cx*ax+cy*ay+cz*az)*lb
            s += math.atan2(det, den)
        W[i] = s/(2*math.pi)
    return W


def tri(F):
    F = np.asarray(F)
    if F.shape[1] == 3: return F.astype(np.int64)
    a, b = F[:, [0, 1, 2]], F[:, [0, 2, 3]]
    T = np.concatenate([a, b]); return T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])].astype(np.int64)


def boundary(T, n):
    e = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), axis=1); u, c = np.unique(e, axis=0, return_counts=True)
    bd = np.zeros(n, bool); bd[u[c == 1].ravel()] = True; return bd


def close_holes(V, T):
    """the cut wrist capped (a fan on each boundary loop's middle): only for the inside test"""
    e = {}
    for t in T:
        for i in range(3):
            a, b = int(t[i]), int(t[(i+1) % 3]); e[(a, b)] = e.get((a, b), 0)+1
    nx = {b: a for (a, b) in e if (b, a) not in e}         # (each open edge walked backwards: the cap's winding)
    V, T, seen = list(V), list(map(list, T)), set()
    for s in list(nx):
        if s in seen: continue
        loop, x = [], s
        while x not in seen and x in nx: seen.add(x); loop.append(x); x = nx[x]
        if len(loop) < 3: continue
        c = len(V); V.append(np.mean([V[i] for i in loop], axis=0))
        for i in range(len(loop)): T.append([loop[i], loop[(i+1) % len(loop)], c])
    return np.array(V), np.array(T, np.int64)


def cap_loops(T):
    """the cut edges' loops (each walked so a fan on it closes the surface): for capping a mesh many times"""
    e = {}
    for t in T:
        for i in range(3):
            a, b = int(t[i]), int(t[(i+1) % 3]); e[(a, b)] = e.get((a, b), 0)+1
    nx = {b: a for (a, b) in e if (b, a) not in e}; seen, loops = set(), []
    for s in list(nx):
        if s in seen: continue
        loop, x = [], s
        while x not in seen and x in nx: seen.add(x); loop.append(x); x = nx[x]
        if len(loop) >= 3: loops.append(np.array(loop))
    return loops


def capped(V, T, loops):
    """close_holes with the loops found once (cap_loops)"""
    Vs, Ts, n = [V], [T], len(V)
    for k, l in enumerate(loops):
        Vs.append(V[l].mean(0)[None]); c = n + k; Ts.append(np.c_[l, np.roll(l, -1), np.full(len(l), c)])
    return np.concatenate(Vs), np.concatenate(Ts).astype(np.int64)


def sample(V, T, step):
    """points on every triangle at about `step` apart: (triangle, barycentrics, area carried)"""
    e = np.max([np.linalg.norm(V[T[:, i]]-V[T[:, (i+1) % 3]], axis=1) for i in range(3)], axis=0); n = np.maximum(1, np.ceil(e/step).astype(int))
    A = 0.5*np.linalg.norm(np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]), axis=1); TI, BC, AR = [], [], []
    for k in np.unique(n):
        b = []
        for i in range(k):
            for j in range(k-i):
                b.append(((i+1/3)/k, (j+1/3)/k))
                if j < k-i-1: b.append(((i+2/3)/k, (j+2/3)/k))
        b = np.array(b); b = np.c_[b, 1-b.sum(1)]; ti = np.flatnonzero(n == k)
        TI.append(np.repeat(ti, len(b))); BC.append(np.tile(b, (len(ti), 1))); AR.append(np.repeat(A[ti]/len(b), len(b)))
    return np.concatenate(TI), np.concatenate(BC), np.concatenate(AR)


def at(V, T, ti, bc): return (V[T[ti]]*bc[..., None]).sum(1)


def signed(Q, V, T, cap=None, skip_bd=True, far=0.03):
    """signed distance of points Q to mesh (V,T): negative inside (the winding number, the wrist capped), and the nearest triangle and bary"""
    bd = boundary(T, len(V)); d, j, b = nearest(Q, V, T, skip_bd, bd); near = d < far
    Vc, Tc = close_holes(V, T) if cap is None else cap
    ins = np.zeros(len(Q), bool)
    if near.any(): ins[near] = winding(Q[near], Vc, Tc) > 0.5
    return np.where(ins, -d, d), j, b


# ---------------------------------------------------------------- a bake's hands (scripts/m5/skin_bake.py's bake/<name>/)
FING = ("Thumb", "Index", "Middle", "Ring", "Pinky")


class BakeHand:
    """one dancer's hand (side) in a bake: the skin as rendered (hand-dominant vertices of the body mesh, the masked ones out), and its keypoints"""
    def __init__(self, bake, who, side):
        import json
        from pathlib import Path
        d = np.load(Path(bake) / f"mesh_{who}.npz"); meta = json.loads((Path(bake) / "meta.json").read_text()); nb = meta["mesh"][who][0][2]
        self.bones = [b.split(":")[-1] for b in d["bones"]]; bi = {b: i for i, b in enumerate(self.bones)}; self.bi = bi; self.side = side
        V, I, X = d["V"][:nb].astype(float), d["I"][:nb].astype(int), d["X"][:nb].astype(float); X = X / np.maximum(X.sum(1, keepdims=True), 1e-12)
        T = d["T"][d["K"] == 0]; T = T[(T < nb).all(1)]
        dom = np.array([self.bones[I[v][X[v].argmax()]] if X[v].max() > 0 else "" for v in range(nb)]); hb = {f"{side}Hand"} | {f"{side}Hand{f}{k}" for f in FING for k in (1, 2, 3)}
        hand = np.array([s_ in hb for s_ in dom]); Th = T[hand[T].all(1)]; idx = np.unique(Th); rm = -np.ones(nb, int); rm[idx] = np.arange(len(idx))
        self.T = rm[Th].astype(np.int64); self.V4 = np.c_[V[idx], np.ones(len(idx))]; self.I, self.X = I[idx], X[idx]; self.rest = d["rest"].astype(float)
        self.kb = [f"{side}Hand"] + [f"{side}Hand{f}{k}" for f in FING for k in (1, 2, 3)]
        P = np.load(Path(bake) / "poses.npz"); self.times = P["times"]; self.K = P[f"K_{who}"]

    def at(self, i):
        """(vertices, 21 hand keypoints) at the bake's i-th time"""
        K = self.K[i].astype(float); A = (np.where((self.I >= 0)[..., None, None], K[np.maximum(self.I, 0)], 0) * self.X[..., None, None]).sum(1)
        V = np.einsum("nij,nj->ni", A, self.V4)[:, :3]
        M = {b: K[self.bi[b]] @ self.rest[self.bi[b]] for b in self.kb}; k = [M[f"{self.side}Hand"][:3, 3]]
        for f in FING:
            h = [M[f"{self.side}Hand{f}{j}"][:3, 3] for j in (1, 2, 3)]; d3 = h[2] - h[1]; k += h + [h[2] + M[f"{self.side}Hand{f}3"][:3, 1] / np.linalg.norm(M[f"{self.side}Hand{f}3"][:3, 1]) * 0.85 * np.linalg.norm(d3)]
        return V, np.array(k)


def kp66(k21, side):
    k = np.full((66, 3), np.nan); k[(24 if side == "Left" else 45):][:21] = k21; return k


def joined(bake, every=1, near=0.004):
    """[(time index, time, lead, lead side, follow, follow side, his verts, his kp66, her verts, her kp66)] where a lead's hand and a follow's are within
    `near` of each other, skin to skin"""
    import json
    from pathlib import Path
    meta = json.loads((Path(bake) / "meta.json").read_text()); who = list(meta["mesh"])
    leads = [w for w in who if w.split(".")[-1].startswith("lead") or "clone_lead" in w]; fols = [w for w in who if w.split(".")[-1].startswith("follow") or "clone_follow" in w]
    H = {(w, s): BakeHand(bake, w, s) for w in leads + fols for s in ("Left", "Right")}; times = next(iter(H.values())).times
    for i in range(0, len(times), every):
        cur = {k: v.at(i) for k, v in H.items()}
        for l in leads:
            for f in fols:
                for ls in ("Left", "Right"):
                    for fs in ("Left", "Right"):
                        (VA, kA), (VB, kB) = cur[(l, ls)], cur[(f, fs)]
                        if np.linalg.norm(VA.mean(0) - VB.mean(0)) > 0.2: continue
                        d, _, _ = nearest(VB, VA, H[(l, ls)].T, False, np.zeros(len(VA), bool))
                        if d.min() <= near: yield i, float(times[i]), l, ls, f, fs, VA, H[(l, ls)].T, kp66(kA, ls), VB, H[(f, fs)].T, kp66(kB, fs)
