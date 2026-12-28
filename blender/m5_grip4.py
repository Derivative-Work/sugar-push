"""NOT USED ANY MORE (human interventions 135, decisions 253: no thumbs, the hands push into each other): scripts/m5/pushgrip.py takes its place.
M5: the hands close on 4 (human interventions 130, 131, 134): in every sugar push (SP, XSP and SPH of config/m5_sequence.json, not the tuck turn, whose compression is palm to palm) both joined pairs of hands close on each
other at the compression, on count 4, and are open at every other time. Written into the scene's own finger keys, so it holds for the shutter, exports and every renderer; wrists, arms and everything else stay as solved.
The closed pose is found once per couple, at the first 4 in the frames asked for: each finger bends about its own hinge until its skin meets the other's hand, then the thumbs come over and are laid on the skin.
In an open scene that has the class's rigs: import m5_grip4; m5_grip4.stretch(first song frame, last, "<out.json>"). Seed: config/seeds.json "m5_grip4"."""
import json
import math
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
SEED = json.loads((ROOT / "config/seeds.json").read_text())["m5_grip4"]
N4 = ("Index", "Middle", "Ring", "Pinky"); MX = "mixamorig:"


class Hand:
    """one hand of one dancer: its skin, which finger each point belongs to, its joints' hinges"""
    def __init__(s, rig, body, side):
        s.rig, s.body, s.side = rig, body, side; vg = {g.index: g.name.replace(MX, "") for g in body.vertex_groups if g.name.startswith(MX)}; n = len(body.data.vertices); s.own = np.full(n, "", object); s.wt = np.zeros(n)
        for v in body.data.vertices:
            b = max(((g.weight, vg[g.group]) for g in v.groups if g.group in vg), default=(0, "")); s.own[v.index] = b[1]; s.wt[v.index] = b[0]
        s.idx = {f: np.flatnonzero([o.startswith(side + "Hand" + f) for o in s.own]) for f in N4 + ("Thumb",)}; s.palm = np.flatnonzero(s.own == side + "Hand"); s.all = np.concatenate([s.palm] + list(s.idx.values())); s.base = {}
        for f in N4 + ("Thumb",):
            for k in (1, 2, 3): b = rig.pose.bones[f"{MX}{side}Hand{f}{k}"]; s.base[f, k] = b.matrix_basis.to_quaternion()
        P = [p.vertices for p in body.data.polygons]; m = np.zeros(n, bool); m[s.all] = True; s.faces = [tuple(p) for p in P if all(m[i] for i in p)]
        s.add = {(f, k): Quaternion() for f in N4 + ("Thumb",) for k in (1, 2, 3)}

    def apply(s, w=1.0):
        for (f, k), q in s.add.items(): b = s.rig.pose.bones[f"{MX}{s.side}Hand{f}{k}"]; b.rotation_mode = "QUATERNION"; b.rotation_quaternion = s.base[f, k] @ Quaternion().slerp(q, w)

    def skin(s):
        bpy.context.view_layer.update(); e = s.body.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); m = np.array(e.matrix_world); e.to_mesh_clear(); return v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]

    def tree(s, V): return BVHTree.FromPolygons(V.tolist(), s.faces)

    def hinge(s, f, k):
        """the joint's own bending axis, in its local frame: across the finger, from the way the finger already curls"""
        b = [s.rig.pose.bones[f"{MX}{s.side}Hand{f}{i}"] for i in (1, 2, 3)]; p = [np.array(b[0].head), np.array(b[1].head), np.array(b[2].head), np.array(b[2].tail)]; ax = np.cross(p[1] - p[0], p[3] - p[1]); ax /= np.linalg.norm(ax) + 1e-12
        return Vector((b[k - 1].matrix.to_3x3().inverted() @ Vector(ax)).normalized())


def gap(P, T, reach=.05):
    """signed distance of points to a skin: + outside"""
    o = np.full(len(P), reach)
    for i, p in enumerate(P):
        r = T.find_nearest(Vector(p), reach)
        if r[0] is not None: d = np.array(p) - np.array(r[0]); o[i] = r[3] if d @ np.array(r[1]) > 0 else -r[3]
    return o


def close(A, B, order, deg, press=-.0012, step=3.0, log=print):
    """A's fingers, one after another, bend round B's hand until their skin presses it by press metres"""
    for f in order:
        T = B.tree(B.skin()); hx = {k: A.hinge(f, k) for k in (1, 2, 3)}; best = None; t = 0.0
        share = {1: .55, 2: .85, 3: .60}
        while t <= deg:
            for k in (1, 2, 3): A.add[f, k] = Quaternion(hx[k], math.radians(t * share[k]))
            A.apply(); V = A.skin(); g = gap(V[A.idx[f]], T).min()
            if g < press and t > 0: break
            best = (t, g); t += step
        t = best[0] if t <= deg else min(best[0], 14.0)                            # a finger that meets nothing only follows the others a little
        for k in (1, 2, 3): A.add[f, k] = Quaternion(hx[k], math.radians(t * share[k]))
        A.apply(); log("GRIP", A.rig.name[6:13], A.side, f, "bends", round(t), "deg, gap mm", round(best[1] * 1000, 1), flush=True)


def thumb(A, B, log=print, lim=(60, 60, 30, 45, 12, 40, 8)):
    """A's thumb comes over B's hand: how far its open pose is given up (0 to 1) and the turns of its three joints that lay the pad on B's skin (0 to 2 mm in), nothing of it further in, not through A's own fingers"""
    T = B.tree(B.skin()); rng = np.random.default_rng(SEED); idx = A.idx["Thumb"]; tip = np.flatnonzero(A.own == A.side + "HandThumb3"); VB = B.skin(); mid = VB[np.concatenate([B.idx["Index"], B.idx["Middle"]])].mean(0); own = [f for f in A.faces if not any(A.own[i].startswith(A.side + "HandThumb") for i in f)]
    L = np.radians(lim)
    def cost(x):
        for k in (1, 2, 3):
            back = Quaternion().slerp(A.base["Thumb", k].inverted(), float(x[0]))
            A.add["Thumb", k] = back @ Matrix.Rotation(x[k * 2 - 1], 4, "X").to_quaternion() @ Matrix.Rotation(x[k * 2], 4, "Z").to_quaternion()
        A.apply(); V = A.skin(); g = gap(V[idx], T); s = gap(V[tip], BVHTree.FromPolygons(V.tolist(), own), .02); t = np.sort(gap(V[tip], T))[:12].mean()
        return 4000 * max(0, -.0025 - g.min()) + 900 * abs(t + .0004) + 2500 * max(0, -.001 - s.min()) + 40 * max(0, np.linalg.norm(V[tip].mean(0) - mid) - .03) + .8 * float((x[1:] ** 2).sum()) + .3 * x[0], t, g.min(), s.min()
    lo, hi = np.concatenate([[0], -L[1:]]), np.concatenate([[1], L[1:]]); x = np.zeros(7); c = cost(x)
    for it in range(260):
        y = lo + (hi - lo) * rng.random(7); d = cost(y)
        if d[0] < c[0]: x, c = y, d
    for it in range(500):
        y = np.clip(x + rng.normal(0, 1, 7) * (hi - lo) * .16 * (1 - it / 540), lo, hi); d = cost(y)
        if d[0] < c[0]: x, c = y, d
    if abs(c[1]) > .004 and lim[2] < 45: log("GRIP", A.rig.name[6:13], A.side, "thumb short by", round(c[1] * 1000, 1), "mm: a wider reach", flush=True); return thumb(A, B, log, (60, 70, 48, 55, 16, 50, 10))
    cost(x); log("GRIP", A.rig.name[6:13], A.side, "Thumb cost", round(c[0], 2), "pad mm", round(c[1] * 1000, 1), "deepest", round(c[2] * 1000, 1), "own", round(c[3] * 1000, 1), "gives up", round(x[0], 2), "turn deg", np.degrees(x[1:]).round(0).tolist(), flush=True)


EASE = (-.85, -.22, .22, .85)                                                      # counts from 4: starts closing, closed, still closed, open again


def weight(c):
    a, b, d, e = EASE; s = lambda u: u * u * u * (u * (6 * u - 15) + 10); return 0.0 if c <= a or c >= e else s((c - a) / (b - a)) if c < b else 1.0 if c <= d else s((e - c) / (e - d))


def pushes(f0, f1, fps=30):
    """[(lead, follow, frame of 4, frames a count)] of the class, from the plan of the song"""
    d = json.load(open(ROOT / "config/m5_sequence.json")); o = []
    def add(lead, who, items):
        for i in items:
            if i["kind"] != "pattern" or i["name"] not in ("SP", "XSP", "SPH"): continue
            beat = (i["t1"] - i["t0"]) / (i["b1"] - i["b0"]); t4 = (i["t0"] + next(x for x, c in d["vocabulary"][i["name"]]["count_beats"] if c == "4") * beat) * fps
            if f0 - 15 < t4 < f1 + 15: o.append((lead(i["b0"]), who(i["b0"]), t4, beat * fps, i["name"], i["b0"]))
    pick = lambda L, k: lambda b: [x[k] for x in L if x["b0"] <= b][-1]
    for n, v in d["lanes"].items(): add(lambda b, v=v: v["lead"]["dancer"], pick(v["follows"], "follow"), v["items"])
    return o, d


def fcs(act): return act.fcurves if hasattr(act, "fcurves") else [f for l in act.layers for s in l.strips for cb in s.channelbags for f in cb.fcurves]


def body(rig): return max((o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render and any(m.type == "ARMATURE" and m.object is rig for m in o.modifiers)), key=lambda o: len(o.data.vertices))


def bake(rig, adds, hits):
    """the added turns written into the rig's own keys around each 4: hits [(frame of 4, frames a count)]"""
    F = {}; n = 0
    for f in fcs(rig.animation_data.action):
        if "rotation_quaternion" in f.data_path and "Hand" in f.data_path: F.setdefault(f.data_path.split('"')[1], {})[f.array_index] = f
    for bone, q in adds.items():
        C = F.get("mixamorig:" + bone); q = Quaternion(q)
        if not C or abs(q.angle) < 1e-4: continue
        T = sorted({k.co.x for k in C[0].keyframe_points}); V = {}
        for t4, spb in hits:
            for t in np.arange(math.floor(t4 + EASE[0] * spb), math.ceil(t4 + EASE[3] * spb) + 1): 
                w = weight((t - t4) / spb)
                if w > 0: b = Quaternion([C[i].evaluate(t) for i in range(4)]).normalized(); V[float(t)] = b @ Quaternion().slerp(q, w)
        for t, v in V.items():
            for i in range(4): C[i].keyframe_points.insert(t, v[i], options={"NEEDED"} if False else set())
            n += 1
        for i in range(4): C[i].update()
    return n


def apply(couples, frames, save=None, main=None):
    """couples: {(lead rig, follow rig): [(frame of 4, frames a count)]}; the pose for each found at its first 4"""
    sc = bpy.context.scene; keep = sc.frame_current_final; out = {}
    for (L, F), hits in couples.items():
        LB, FB = body(L), body(F); st = [(m, m.show_viewport) for b in (LB, FB) for m in b.modifiers if m.type == "MASK"]; t4 = hits[0][0]; sc.frame_set(int(t4), subframe=t4 - int(t4))
        for m, _ in st: m.show_viewport = False
        A = {r.name: r.animation_data.action for r in (L, F)}; B = {r.name: {b.name: b.matrix_basis.copy() for b in r.pose.bones} for r in (L, F)}
        for r in (L, F):
            r.animation_data.action = None
            for b in r.pose.bones: b.matrix_basis = B[r.name][b.name]
        pose = {L.name: {}, F.name: {}}
        for sl, sf in (("Left", "Right"), ("Right", "Left")):
            H, G = Hand(L, LB, sl), Hand(F, FB, sf); h = lambda r, s: np.array(r.matrix_world @ r.pose.bones[f"mixamorig:{s}HandMiddle1"].head); d = np.linalg.norm(h(L, sl) - h(F, sf))
            if d > .125: print("GRIP4", L.name, sl, "not joined", round(100 * d, 1), "cm", flush=True); continue
            close(H, G, ("Middle", "Ring", "Pinky", "Index"), 60); close(G, H, ("Index", "Middle", "Ring", "Pinky"), 40); thumb(H, G); thumb(G, H)
            for X, r in ((H, L), (G, F)): pose[r.name].update({f"{X.side}Hand{f}{k}": list(q) for (f, k), q in X.add.items()})
        for r in (L, F): r.animation_data.action = A[r.name]
        for m, s in st: m.show_viewport = s
        n = [bake(r, pose[r.name], hits) for r in (L, F)]; out[f"{L.name}|{F.name}"] = {"hits": [[round(a, 2), round(b, 3)] for a, b in hits], "pose": pose}; print("GRIP4", L.name, F.name, "4 at", [round(a) for a, _ in hits], "keys", n, flush=True)
    sc.frame_set(int(keep), subframe=keep - int(keep))
    if save: json.dump(out, open(save, "w"))
    return out


def stretch(f0, f1, save=None):
    """every couple of the floor that dances a sugar push between two song frames, in the open scene"""
    rigs = {}
    for o in bpy.data.objects:
        if o.type == "ARMATURE" and o.name.startswith("dance_") and not o.hide_render and o.animation_data and o.animation_data.action: rigs[o.name.split("_")[1]] = o
    C = {}
    for l, w, t4, spb, kind, b0 in pushes(f0, f1)[0]:
        if l in rigs and w in rigs: C.setdefault((rigs[l], rigs[w]), []).append((t4, spb))
        else: print("GRIP4 not in this scene:", l, w, kind, b0, flush=True)
    print("GRIP4 rigs", sorted(rigs), "all", len([o for o in bpy.data.objects if o.type == "ARMATURE" and not o.hide_render]), sorted({o.name[:26] for o in bpy.data.objects if o.type == "ARMATURE" and not o.name.startswith("dance_")})[:40], flush=True)
    print("GRIP4", len(C), "couples", sum(map(len, C.values())), "pushes", flush=True); apply(C, None, save); ON = {f for h in C.values() for t, s in h for f in range(math.floor(t + EASE[0] * s) - 1, math.ceil(t + EASE[3] * s) + 2) if f0 <= f <= f1}; print("GRIP4 frames changed", len(ON), "of", f1 - f0 + 1, flush=True); return ON
