"""The hold as one relative pose: his left hand at the origin (fingers along +x, thumb up, palm to -y tipped up by `tilt` degrees), her right
hand over it (fingers along -x, palm down), both hands' joint angles. Optimised on the skin meshes: contact wanted, no more than a soft
press, human joints, nobody grabs."""
import json, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import numpy as np
import torch
from hm import Person, fk, skin, axes, FING, F4, D
import geo
torch.set_num_threads(4)
LIM = {"flex1": (-15, 70), "flex2": (-8, 96), "flex3": (-5, 62), "spread": (-16, 12)}


def rotvec(w):
    th = torch.sqrt((w * w).sum() + 1e-18); k = w / th; K = torch.zeros(3, 3, dtype=D)
    K = torch.stack([torch.stack([torch.zeros((), dtype=D), -k[2], k[1]]), torch.stack([k[2], torch.zeros((), dtype=D), -k[0]]), torch.stack([-k[1], k[0], torch.zeros((), dtype=D)])])
    return torch.eye(3, dtype=D) + torch.sin(th) * K + (1 - torch.cos(th)) * (K @ K)


class Hold:
    def __init__(self, span="chorus1"):
        self.L, self.F = Person("lead2", "Left", span), Person("follow3", "Right", span)
        self.reg()

    def frame(self, P, y, n):
        """world rotation of the hand bone for palm axes y (along the hand), n (out of the palm)"""
        yl, nl, tl = axes(P); y = np.asarray(y, float); n = np.asarray(n, float); n = n - y * n.dot(y); n /= np.linalg.norm(n)
        t = np.cross(n, y) if P.side == "Left" else np.cross(y, n)      # (n = y x t on the left, t x y on the right)
        return np.stack([y, n, t], 1) @ np.stack([yl, nl, tl], 1).T

    def base(self, tilt, pitch=0.0):
        th, ph = np.radians(tilt), np.radians(pitch)
        RL = self.frame(self.L, [1, 0, 0], [0, -np.cos(th), np.sin(th)])
        RF = self.frame(self.F, [-np.cos(ph), 0, np.sin(ph)], [-np.sin(ph), 0, -np.cos(ph)])
        return RL, RF

    def reg(self):
        """sample points on each hand, with part and side (volar, dorsal, lateral) from the rest pose"""
        for P, st in ((self.L, 0.0032), (self.F, 0.0032)):
            V = P.V[P.vidx]; ti, bc, ar = geo.sample(V, P.T, st)
            part = P.part[P.T[ti[:, None] if False else ti][np.arange(len(ti)), bc.argmax(1)]]
            N = np.cross(V[P.T[:, 1]] - V[P.T[:, 0]], V[P.T[:, 2]] - V[P.T[:, 0]]); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); N = N[ti]
            yl, nl, tl = axes(P); R = P.rest[P.bi[f"{P.side}Hand"]][:3, :3]; n_palm = R @ nl
            vol = np.zeros(len(ti))
            for b in np.unique(part):
                Rb = P.rest[P.bi[b]][:3, :3]; m = part == b
                if "Thumb" in b or b == f"{P.side}Hand": vol[m] = N[m] @ n_palm
                else:
                    s = -1.0 if P.side == "Left" else 1.0       # flexing about s*Z moves +Y toward s*(Z x Y) = -s*X: the volar side
                    vol[m] = N[m] @ (Rb[:, 0] * -s)
            Q0 = geo.at(V, P.T, ti, bc); jm = np.zeros(len(ti), bool)          # (the backs of the middle and end joints: hard, no press there)
            for f in F4:
                for k in (2, 3):
                    Rb = P.rest[P.bi[f"{P.side}Hand{f}{k}"]]; loc = (Q0 - Rb[:3, 3]) @ (Rb[:3, :3] / np.linalg.norm(Rb[:3, :3], axis=0)); jm |= (np.abs(loc[:, 1]) < 0.006) & (np.linalg.norm(loc, axis=1) < 0.015) & (vol < 0.15) & np.isin(part, [f"{P.side}Hand{f}{k-1}", f"{P.side}Hand{f}{k}"])
            P.jm = jm
            P.ti, P.bc, P.ar = ti, torch.tensor(bc, dtype=D), ar; P.sp, P.vol = np.array([x[len(P.side):] for x in part]), vol
            P.bdv = np.zeros(len(V), bool); P.bdv[P.bd] = True
        # the points that can meet (no wrist, no thumb)

    def hands(self, p):
        """p: dict of torch tensors -> (VL, VF, ML, MF)"""
        RL, RF = self.base(p["tilt"], p["pitch"])
        HL = torch.eye(4, dtype=D); HL[:3, :3] = torch.tensor(RL, dtype=D)
        Rw = rotvec(p["rot"] * (np.pi / 180)) @ torch.tensor(RF, dtype=D)
        # her knuckle (the middle finger's first joint) at p["k"] (cm)
        off = torch.tensor(self.F.off[self.F.side + "HandMiddle1"][:3, 3], dtype=D)
        t = p["k"] * 0.01 - Rw @ off
        HF = torch.cat([torch.cat([Rw, t[:, None]], 1), torch.tensor([[0, 0, 0, 1.0]], dtype=D)], 0)
        ML, MF = fk(self.L, HL, {f: p["L" + f] for f in FING}), fk(self.F, HF, {f: p["F" + f] for f in FING})
        return skin(self.L, ML), skin(self.F, MF), ML, MF


class HoldM(Hold):
    """the other pair (his right, her left): the same parameters in the mirrored frame (y turned round), on their own meshes"""
    def __init__(self, span="chorus1"):
        self.L, self.F = Person("lead2", "Right", span), Person("follow3", "Left", span); self.reg()

    def base(self, tilt, pitch=0.0):
        th, ph = np.radians(tilt), np.radians(pitch)
        return self.frame(self.L, [1, 0, 0], [0, np.cos(th), np.sin(th)]), self.frame(self.F, [-np.cos(ph), 0, np.sin(ph)], [-np.sin(ph), 0, -np.cos(ph)])


def mirrored(q):
    """Hold's parameters as HoldM takes them"""
    r = {k: (v.clone() if torch.is_tensor(v) else v) for k, v in q.items()}
    r["k"] = q["k"] * torch.tensor([1.0, -1.0, 1.0], dtype=D); r["rot"] = q["rot"] * torch.tensor([-1.0, 1.0, -1.0], dtype=D)
    for n in ("LThumb", "FThumb"): r[n] = q[n] * torch.tensor([1.0, -1.0, -1.0, 1.0, 1.0], dtype=D)
    return r


def vnorm(V, T):
    e1, e2 = V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]; n = np.cross(e1, e2); N = np.zeros_like(V)
    for i in range(3): np.add.at(N, T[:, i], n)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)


def sdist(Pq, Vq, idx, Pm, Vm, Tm=None):
    """signed distances (differentiable) of Pq's sample points idx to Pm's skin"""
    ti = Pq.ti[idx]; bc = Pq.bc[idx]; Q = (Vq[torch.tensor(Pq.T[ti])] * bc[..., None]).sum(1)
    Tm = Pm.T if Tm is None else Tm
    vm = Vm.detach().numpy(); d, j, b = geo.nearest(Q.detach().numpy(), vm, Tm, True, Pm.bdv)
    Nv = vnorm(vm, Pm.T)
    C = (Vm[torch.tensor(Tm[j])] * torch.tensor(b, dtype=D)[..., None]).sum(1)
    nn = (Nv[Tm[j]] * b[..., None]).sum(1)
    q = Q.detach().numpy(); c = C.detach().numpy(); sg = np.where(((q - c) * nn).sum(1) >= 0, 1.0, -1.0)
    sg[(sg < 0) & (d > 0.02)] = 1.0
    if Tm is not Pm.T: sg[(sg < 0) & (d > 0.006)] = 1.0
    u = (q - c) / np.maximum(d, 1e-9)[:, None]
    # at d ~ 0 the direction is the surface's normal
    u = np.where(d[:, None] > 1e-5, u * sg[:, None], nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9))
    return ((Q - C) * torch.tensor(u, dtype=D)).sum(1), j


def seg_pairs(P, M):
    """capsule clearance inside one hand: different fingers' phalanges; (penetration sum)"""
    import itertools
    segs = {}
    for f in FING:
        for k in (1, 2, 3):
            b = f"{P.side}Hand{f}{k}"; h = M[b][:3, 3]
            L = float(np.linalg.norm(P.off[f"{P.side}Hand{f}{k+1}"][:3, 3])) if k < 3 else P.tl[f]
            segs[(f, k)] = (h, h + M[b][:3, 1] / torch.linalg.norm(M[b][:3, 1]) * L)
    out = torch.zeros((), dtype=D); u = torch.linspace(0, 1, 6, dtype=D)
    for a, b in itertools.combinations(segs, 2):
        if a[0] == b[0]: continue
        pa, pb = segs[a], segs[b]
        A = pa[0][None] + u[:, None] * (pa[1] - pa[0])[None]; B = pb[0][None] + u[:, None] * (pb[1] - pb[0])[None]
        d = torch.sqrt(((A[:, None] - B[None]) ** 2).sum(-1) + 1e-12).min()
        out = out + torch.relu(P.cap[(a, b)] - d) ** 2
    return out


def prep_caps(H):
    import itertools
    for P in (H.L, H.F):
        Z = np.load(Path(HERE.parents[2]) / "renders/m3/dance/chorus1/joints.npz") if False else None
        P.tl = {f: float(np.linalg.norm(P.off[f"{P.side}Hand{f}3"][:3, 3])) * (0.95 if f != "Thumb" else 0.8) for f in FING}
        ang = {f: torch.tensor([8.0, 10.0, 6.0, 0.0] if f != "Thumb" else [20.0, 0, 0, 5.0, 5.0], dtype=D) for f in FING}
        M = fk(P, torch.eye(4, dtype=D), ang); segs = {}
        for f in FING:
            for k in (1, 2, 3):
                b = f"{P.side}Hand{f}{k}"; h = M[b][:3, 3]; L = float(np.linalg.norm(P.off[f"{P.side}Hand{f}{k+1}"][:3, 3])) if k < 3 else P.tl[f]
                segs[(f, k)] = (h, h + M[b][:3, 1] / torch.linalg.norm(M[b][:3, 1]) * L)
        u = torch.linspace(0, 1, 6, dtype=D); P.cap = {}
        want = 0.0155 if P.who == "lead2" else 0.0135
        for a, b in itertools.combinations(segs, 2):
            if a[0] == b[0]: continue
            pa, pb = segs[a], segs[b]; A = pa[0][None] + u[:, None] * (pa[1] - pa[0])[None]; B = pb[0][None] + u[:, None] * (pb[1] - pb[0])[None]
            d = float(torch.sqrt(((A[:, None] - B[None]) ** 2).sum(-1)).min()); P.cap[(a, b)] = min(want, 0.97 * d)


def T_(x): return torch.tensor(x, dtype=D)


def fresh(tilt, pitch, k, rot, L, F):
    p = {"tilt": tilt, "pitch": pitch, "k": T_([float(x) for x in k]), "rot": T_([float(x) for x in rot])}
    for f in FING:
        p["L" + f] = T_([float(x) for x in L[f]]); p["F" + f] = T_([float(x) for x in F[f]])
    return p


def rel(p):
    return {k: (v.detach().numpy().round(4).tolist() if torch.is_tensor(v) else v) for k, v in p.items()}


def load(js): return {k: (T_(v) if isinstance(v, list) else v) for k, v in js.items()}


def optimise(H, p0, spec, iters=250, lr=0.06, verbose=True, seed=0):
    """spec: {"pairs": [(her part prefixes, vol min, his part prefixes, weight)], "prior_w", "free": names free to move, "press_mm", "sigma": (from, to), ...}"""
    prep_caps(H); L, F = H.L, H.F
    free = spec.get("free") or ["k", "rot"] + [s + f for s in "LF" for f in FING]
    scale = {"k": 1.0, "rot": 10.0}
    X = {n: (p0[n].clone() / scale.get(n, 10.0)).requires_grad_(True) for n in free}
    P0 = {n: p0[n].clone() for n in free}
    opt = torch.optim.Adam(list(X.values()), lr=lr, betas=(0.85, 0.95))
    # sample points
    idF = np.flatnonzero(~np.char.startswith(F.sp, "HandThumb") | True); idL = np.flatnonzero(~np.char.startswith(L.sp, "HandThumb") | True)
    hist = []
    press = spec.get("press_mm", 1.2) / 1000; dthr = spec.get("deep_mm", 1.7) / 1000
    parts_of = lambda P, pref: np.any([np.char.startswith(P.sp, "Hand" + x) for x in pref], axis=0)
    prs = []
    for hp, vmin, lp, w in spec["pairs"]:
        mF = parts_of(F, hp) & (F.vol >= vmin); tn = np.array([x[len(L.side + "Hand"):] for x in L.part[L.T[:, 0]]])
        sub = np.any([np.char.startswith(tn.astype(str), x) for x in lp], axis=0) if lp != [""] else None
        prs.append((np.flatnonzero(mF), None if sub is None else L.T[sub], w))
    jL = L.sp                                # (part of a nearest triangle on his hand, by its first vertex)
    best = (1e18, None)
    for it in range(iters):
        u = it / max(1, iters - 1); sig = spec["sigma"][0] * (spec["sigma"][1] / spec["sigma"][0]) ** u / 1000
        p = dict(p0); p.update({n: X[n] * scale.get(n, 10.0) for n in free})
        VL, VF, ML, MF = H.hands(p)
        dF, jF = sdist(F, VF, idF, L, VL); dL, jLn = sdist(L, VL, idL, F, VF)
        aF, aL = T_(F.ar[idF] * 1e4), T_(L.ar[idL] * 1e4)        # cm2
        pF, pL = (press, press) if not spec.get("joints") else (T_(np.where(F.jm[idF], 0.0001, press)), T_(np.where(L.jm[idL], 0.0001, press)))
        tF, tL = (dthr, dthr) if not spec.get("joints") else (T_(np.where(F.jm[idF], 0.0003, dthr)), T_(np.where(L.jm[idL], 0.0003, dthr)))
        hub = lambda x: torch.where(x < 2.0, x ** 2, 4.0 * x - 4.0)            # (mm)
        pen = (aF * hub(1000 * torch.relu(-dF - pF))).sum() + (aL * hub(1000 * torch.relu(-dL - pL))).sum()
        deep = (aF * hub(1000 * torch.relu(-dF - tF))).sum() + (aL * hub(1000 * torch.relu(-dL - tL))).sum()
        rew = torch.zeros((), dtype=D)
        for ix, sub, w in prs:
            d_ = dF[torch.tensor(ix)] if sub is None else sdist(F, VF, ix, L, VL, sub)[0]
            a_ = aF[torch.tensor(ix)]; g = torch.exp(-(torch.relu(d_ - 0.0003) / sig) ** 2)
            rew = rew + w * (a_ * g).sum()
            if spec.get("pull", 0.0): rew = rew - w * spec["pull"] * (a_ * torch.clamp(d_, 0, 0.03) * 100).sum()
        # posture
        pr = torch.zeros((), dtype=D)
        for s, Pn in (("L", L), ("F", F)):
            for f in F4:
                a = p[s + f]
                for i, nme in enumerate(("flex1", "flex2", "flex3", "spread")):
                    lo, hi = LIM[nme]
                    if (s + f) in spec.get("lim", {}): lo, hi = spec["lim"][s + f][i]
                    pr = pr + 0.08 * (torch.relu(lo - a[i]) ** 2 + torch.relu(a[i] - hi) ** 2)
                pr = pr + spec.get("casc", 0.004) * (torch.relu(torch.abs(a[2] - 0.6 * a[1]) - 8.0)) ** 2 + 0.01 * a[3] ** 2
            for f, g in (("Index", "Middle"), ("Middle", "Ring"), ("Ring", "Pinky")):      # neighbours move together
                dlim = spec.get("neigh", {}).get(s, 12.0); nw = spec.get("neigh_w", 1.0); dl = [dlim, 1.5 * dlim, 1.2 * dlim]
                if s == "L" and (f, g) == ("Middle", "Ring"): dl = [6.0, 8.0, 8.0]          # (his bar: the two curled alike)
                pr = pr + 0.01 * nw * sum(c_ * torch.relu(torch.abs(p[s + f][i] - p[s + g][i]) - dl[i]) ** 2 for i, c_ in enumerate((1.0, 0.7, 0.5)))
        for n in free:
            pr = pr + spec.get("prior", {}).get(n, 0.0005) * ((p[n] - P0[n]) ** 2).sum()
        self_ = (seg_pairs(L, ML) + seg_pairs(F, MF)) * 1e6
        extra = spec["extra"](H, p, VL, VF, ML, MF) if spec.get("extra") else torch.zeros((), dtype=D)
        pw = spec.get('pen_w', 4.0) * min(1.0, 0.04 * 25.0 ** (u / 0.5)) if spec.get('ramp', True) else spec.get('pen_w', 4.0)
        loss = pw * pen + 5.0 * pw * deep + 0.4 * self_ + pr + extra - 2.0 * rew
        opt.zero_grad(); loss.backward()
        torch.nn.utils.clip_grad_norm_(list(X.values()), 60.0); opt.step()
        with torch.no_grad():
            c1 = float((aF * (dF < 0.001)).sum()); c1L = float((aL * (dL < 0.001)).sum()); mn = 1000 * min(float(dF.min()), float(dL.min()))
        if verbose and (it % 25 == 0 or it == iters - 1):
            print(f"{it:4d} loss {loss.item():8.2f} rew {rew.item():6.2f} pen {pen.item():7.3f} deep {deep.item():7.2f} pr {pr.item():6.2f} self {self_.item():6.2f} ex {extra.item():6.2f} | within 1 mm: hers {c1:5.2f} his {c1L:5.2f} cm2, deepest {mn:5.2f} mm", flush=True)
    return {k: (v.detach() if torch.is_tensor(v) else v) for k, v in p.items()}
