"""Round 2 of the hold (human interventions 54, decisions 152), from the human's words and photos: his hand sideways (palm 15 degrees up), his
thumb straight up and clear of her by 1 cm or more, his fingers mostly flat.
  M: her fingers on his middle finger (and ring as they fall), his index out beside her pinky, not under her hand.
  I: her fingers on his index (round 1's A), his thumb up and his fingers flatter.
Each: a middle pose, then stretch (her hand 5 mm out along his hand's line) and compression (9 mm in, her fingers deeper), then the other pair's
mirror image polished on its own skin, then the backs of the joints kept clear.
  .venv/bin/python scratch/m3_dance/grip2/m2/mcands.py <M|I> [mirror]  -> m2/pose/<name>.json, .png, .npz, _measure.json"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from stages import *
import contact
torch.set_num_threads(2); geo.nb.set_num_threads(3)
OUT = HERE / "m2" / "pose"; OUT.mkdir(parents=True, exist_ok=True)
TILT = 15.0
THUMB = [40.0, -30.0, -40.0, 10.0, 0.0]      # (straight up in the world at 15 degrees of palm, a little forward: m2/thumb_up.py 15)
HERTH = [25.0, 0, 0, 10, 10]
LIMS2 = {"LIndex": [(-15, 40), (-8, 60), (-5, 50), (-10, 16)], "LRing": [(-15, 60), (-8, 80), (-5, 60), (-10, 14)], "LPinky": [(-15, 60), (-8, 80), (-5, 60), (-10, 18)], "LMiddle": [(-15, 60), (-8, 80), (-5, 60), (-10, 12)]}
NEI = {"F": 9.0, "L": 14.0}
SKIP = (("L", "Index", "Middle"),)
SW = 0.3 if "sw3" in sys.argv else 0.05
PADS = (["Middle2", "Middle3", "Ring2", "Ring3"], 0.0); SIDE = (["Index2", "Index3"], 0.0); PK = (["Pinky2", "Pinky3"], 0.0); PROX = (["Index1", "Middle1", "Ring1", "Pinky1"], 0.1); ANY = ([""], 0.0)


def pairs(which, w):
    on = ["Middle", "Ring"] if which == "M" else ["Middle", "Ring"]
    return [PADS + (on, w[0]), SIDE + (on, w[1]), PK + ((["Middle", "Ring"] if which == "M" else ["Index", "Middle"]), w[2]), PROX + ((["Middle"] if which == "M" else ["Index", "Middle"]), w[3]), ANY + ([""], w[4])]


def sub(P, names):
    tn = np.array([x[len(P.side + "Hand"):] for x in P.part[P.T[:, 0]]]); return P.T[np.any([np.char.startswith(tn.astype(str), n) for n in names], axis=0)]


def pts(P, M, f):
    """points along a finger's three bones and to its tip"""
    o = []
    for k in (1, 2, 3):
        b = f"{P.side}Hand{f}{k}"; h = M[b][:3, 3]; e = (M[f"{P.side}Hand{f}{k + 1}"][:3, 3] if k < 3 else h + M[b][:3, 1] / torch.linalg.norm(M[b][:3, 1]) * P.tl[f])
        o.append(h[None] + torch.linspace(0, 1, 5, dtype=D)[:, None] * (e - h)[None])
    return torch.cat(o)


def sandwich(H, ML, MF):
    """no finger held between two neighbouring fingers of the other from opposite sides within 21 mm axis to axis (contact.py's test, smooth)"""
    e = torch.zeros((), dtype=D)
    for A_, MA, B_, MB in ((H.F, MF, H.L, ML), (H.L, ML, H.F, MF)):
        for f in F4:
            P_ = pts(A_, MA, f)
            for f1, f2 in (("Index", "Middle"), ("Middle", "Ring"), ("Ring", "Pinky")):
                q1, q2 = pts(B_, MB, f1), pts(B_, MB, f2); d1 = torch.cdist(P_, q1); d2 = torch.cdist(P_, q2)
                i1 = d1.min(1); i2 = d2.min(1); m = torch.maximum(i1.values, i2.values)
                u = q1[i1.indices] - P_; v = q2[i2.indices] - P_; c = (u * v).sum(1) / (torch.linalg.norm(u, dim=1) * torch.linalg.norm(v, dim=1) + 1e-9)
                e = e + ((torch.relu(0.022 - m) * 1000) ** 2 * torch.relu(-c - 0.5)).sum()
    return e


def extras(H, which, low):
    """the tips low in the cup; his thumb 11 mm or more from her skin; in M, nothing of her hand but her pinky's side on his index"""
    tl = tips_low(low); Fi = np.arange(len(H.F.ti)); thT = sub(H.L, ["Thumb"]); ixT = sub(H.L, ["Index"]); pkT = sub(H.L, ["Pinky"]); notpk = np.flatnonzero(~np.char.startswith(H.F.sp.astype(str), "HandPinky") & ~np.char.startswith(H.F.sp.astype(str), "HandThumb"))
    def ex(H, p, VL, VF, ML, MF):
        e = tl(H, p, VL, VF, ML, MF)
        d, _ = sdist(H.F, VF, Fi, H.L, VL, thT); e = e + 2.0 * (torch.relu(0.0115 - d) * 1000).pow(2).sum() * 0.01
        e = e + SW * sandwich(H, ML, MF)
        if which == "M":
            d2, _ = sdist(H.F, VF, notpk, H.L, VL, ixT); e = e + 1.0 * (torch.relu(0.0025 - d2) * 1000).pow(2).sum() * 0.01
            if "PINKY_CLEAR" in globals(): d3, _ = sdist(H.F, VF, Fi, H.L, VL, pkT); e = e + 1.0 * (torch.relu(0.0065 - d3) * 1000).pow(2).sum() * 0.01      # (round 2: her fingertips not down between his ring and pinky: 6.5 mm off his pinky)
        return e
    return ex


def seed(which):
    if which == "M":          # (A lowered one finger: I's middle pose moved down by his index-to-middle spacing, his index raised out of the way; m2/seed_low.py)
        return load(json.loads((HERE / "m2/seed_M_low.json").read_text()))
    q = load(json.loads((HERE / "pose" / "A_mid.json").read_text())); q["LThumb"] = T_(THUMB); q["FThumb"] = T_(HERTH)
    for f, s in (("Index", 0.55), ("Middle", 0.75), ("Ring", 0.75), ("Pinky", 0.6)):            # (his fingers flatter: a part of A's curl)
        a = q["L" + f].clone(); a[:3] = a[:3] * s; q["L" + f] = a
    q["k"] = q["k"] + T_([0.2, 0.0, 0.3]); return q


def report(H, q, n, tilt):
    (OUT / f"{n}.json").write_text(json.dumps(rel(q))); show(H, q, str(OUT / f"{n}.png"), tilt=tilt); mesh(H, q, OUT / f"{n}.npz", tilt)
    with np.load(OUT / f"{n}.npz") as z_: z = {k: z_[k] for k in z_.files}
    m = contact.measure(z, H.L.side, H.F.side, do_slip=False); (OUT / f"{n}_measure.json").write_text(json.dumps(m, indent=1))
    hp = {f: round(sum(v for p, v in m["his"]["by_part_cm2"].items() if p.startswith(f)), 1) for f in ("Index", "Middle", "Ring", "Pinky", "Palm", "Thumb")}
    print("M", n, "hers", m["hers"]["area_1mm_cm2"], m["hers"]["deepest_mm"], "his", m["his"]["area_1mm_cm2"], m["his"]["deepest_mm"], "on his", hp, "her fingers", m["her_finger_area_cm2"], "pads inner", m["pads_on_inner_mid_ring_cm2"], "tips below", m["tip_below_index_top_cm"], "thumbs", m["his_thumb_to_her_skin_mm"], m["her_thumb_to_his_skin_mm"], "mouth", m["mouth_minus_finger_mm"], "knuckles", m["hers"]["knuckle_backs_depth_mm"], m["his"]["knuckle_backs_depth_mm"], "through", m["fingers_through"], "FAILS", [k for k, v in m["pass"].items() if not v], flush=True)


def run(which):
    H = Hold(); com = {"lim": dict(LIMS, **LIMS2), "ramp": False, "neigh": NEI, "neigh_w": 6.0, "casc": 0.015, "neigh_skip": SKIP if which == "M" else ()}
    low = {"Middle": 0.004, "Ring": 0.004, "Index": 0.008} if which == "I" else {"Middle": 0.006, "Ring": 0.004, "Index": 0.008}
    ex = extras(H, which, low); p = seed(which)
    pri = {"LThumb": 2.0, "FThumb": 0.05, "LIndex": 0.03, "LMiddle": 0.02, "LRing": 0.02, "LPinky": 0.03, "rot": 0.004, "k": 0.2}
    if which == "M": pri.update(LIndex=0.15, LMiddle=0.15, LRing=0.15, LPinky=0.1)          # (his hand's shape held: her hand finds its place on it)
    w = (2.0, 1.0, 0.6, 0.6, 0.35) if which == "M" else (1.5, 0.8, 0.5, 0.8, 0.4)
    if "compressonly" in sys.argv:
        q = load(json.loads((OUT / f"{which}_mid.json").read_text()))
    elif which == "M":
        pm = dict(pri, LIndex=0.3, LMiddle=0.3, LRing=0.3, LPinky=0.2, rot=0.01, k=1.0); cm = dict(com, ramp=True)
        q = optimise(H, p, {"pairs": pairs("M", w), "sigma": (4, 1.2), "pull": 0.05, "prior": pm, "extra": ex, "press_mm": 1.0, "pen_w": 4.0, **cm}, iters=220, lr=0.015, verbose="-v" in sys.argv)
        q = polish(H, q, pairs("M", w), ex, pm, com, 80, False)
    else:
        q = staged(H, p, pairs(which, w), ex, iters=(50, 150, 120, 70), prior=pri, neigh=NEI, lim=LIMS2, verbose="-v" in sys.argv)
    if "compressonly" not in sys.argv: report(H, q, f"{which}_mid", TILT)
    if "midonly" in sys.argv: return
    for ten, dx, ww, fl in (("stretch", 0.5, (2.2, 1.2, 0.6, 0.4, 0.25), 0.0), ("compress", -0.9, (1.2, 0.6, 0.6, 1.2, 0.6), 8.0)):
        if "compressonly" in sys.argv and ten == "stretch": continue
        r = dict(q); r["k"] = q["k"] + T_([dx, 0, -0.1 if dx < 0 else 0.0])
        for f in F4: a = r["F" + f].clone(); a[1] = a[1] + fl; r["F" + f] = a          # (compression: her fingers deeper in his hand)
        exw = ex
        if ten == "compress":          # (round 2: in compression her wrist comes in with her hand, 1.2 cm nearer his than in the middle pose)
            wx0 = float(H.hands(q)[3][H.F.side + "Hand"][0, 3]) - 0.012
            exw = lambda H_, p_, VL_, VF_, ML_, MF_, wx0=wx0: ex(H_, p_, VL_, VF_, ML_, MF_) + 0.25 * (torch.relu(MF_[H_.F.side + "Hand"][0, 3] - wx0) * 1000) ** 2
        pr2 = {"k": 30.0, "rot": 0.02, "LThumb": 2.0, "FThumb": 0.2, "LIndex": 0.03, "LMiddle": 0.008, "LRing": 0.008, "LPinky": 0.05}
        if which == "M": pr2.update(LIndex=0.1, LMiddle=0.06, LRing=0.06, LPinky=0.08)
        r = optimise(H, r, {"pairs": pairs(which, ww), "sigma": (2.5, 1.0), "pull": 0.05, "prior": pr2, "extra": exw, "press_mm": 1.0, **com}, iters=130, lr=0.02, verbose=False)
        r = polish(H, r, pairs(which, ww), exw, pr2, com, 90, False)
        r = optimise(H, r, {"pairs": pairs(which, ww), "sigma": (1.0, 0.9), "pull": 0.0, "prior": dict(pr2, k=6.0), "extra": exw, "press_mm": 0.9, "deep_mm": 1.35, "pen_w": 8.0, "joints": True, **com}, iters=110, lr=0.01, verbose=False)
        report(H, r, f"{which}_{ten}", TILT)


def mirror(which):
    H = HoldM(); com = {"lim": dict(LIMS, **LIMS2), "ramp": False, "neigh": NEI, "neigh_w": 6.0, "casc": 0.015, "neigh_skip": SKIP if which == "M" else ()}
    low = {"Middle": 0.004, "Ring": 0.004, "Index": 0.008} if which == "I" else {"Middle": 0.006, "Ring": 0.004, "Index": 0.008}; ex = extras(H, which, low)
    for ten in ("stretch", "compress"):
        if "compressonly" in sys.argv and ten == "stretch": continue
        q = mirrored(load(json.loads((OUT / f"{which}_{ten}.json").read_text()))); exm = ex
        if ten == "compress":
            wx0 = float(H.hands(q)[3][H.F.side + "Hand"][0, 3]) + 0.0005
            exm = lambda H_, p_, VL_, VF_, ML_, MF_, wx0=wx0: ex(H_, p_, VL_, VF_, ML_, MF_) + 0.25 * (torch.relu(MF_[H_.F.side + "Hand"][0, 3] - wx0) * 1000) ** 2
        ww = {"stretch": (2.2, 1.2, 0.6, 0.4, 0.25), "compress": (1.2, 0.6, 0.6, 1.2, 0.6)}[ten]
        pri = {"k": 1.0, "rot": 0.03, "LThumb": 2.0, "FThumb": 0.5, "LIndex": 0.02, "LMiddle": 0.01, "LRing": 0.01, "LPinky": 0.05}
        q = optimise(H, q, {"pairs": pairs(which, ww), "sigma": (2.5, 1.0), "pull": 0.04, "prior": pri, "extra": exm, "press_mm": 1.0, **com}, iters=130, lr=0.015, verbose=False)
        q = polish(H, q, pairs(which, ww), exm, pri, com, 90, False)
        q = optimise(H, q, {"pairs": pairs(which, ww), "sigma": (1.0, 0.9), "pull": 0.0, "prior": dict(pri, k=6.0), "extra": exm, "press_mm": 0.9, "deep_mm": 1.35, "pen_w": 8.0, "joints": True, **com}, iters=110, lr=0.01, verbose=False)
        report(H, q, f"{which}_{ten}_m", TILT)


if "pinkyclear" in sys.argv: PINKY_CLEAR = True
if __name__ == "__main__": (mirror if "mirror" in sys.argv else run)(sys.argv[1])
