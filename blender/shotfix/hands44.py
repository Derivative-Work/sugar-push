"""hands44.py (human interventions 113): hands43.py's fine hands for the other shots with joined hands (S12.3, S9.8, S11.1-S11.3). On top of hands43:
pairs per montage variant (pairs_by_variant), a skin tone per dancer (who: {dancer: {tint, palm_lift}}), the surface kept while the pose holds (the freeze,
S9.8), and the installed skin's two lights as they are (m5_skin18: light18, S12.3's face fill; sliver18, S9.8's sliver), eevee settings."""
import bpy, json, math, time, mathutils, numpy as np
import hands43 as H
from hands43 import DEF, hand, pair, solo, holes
G, CFG = H.G, H.CFG
S4 = {}


def setup(g):
    S4.clear(); c = json.loads(json.dumps(g.get("cfg") or {}))
    if c.get("pairs_by_variant"): c["pairs"] = c["pairs_by_variant"].get(str(g.get("variant")), []); c["solo"] = (c.get("solo_by_variant") or {}).get(str(g.get("variant")), [])
    S4["on"] = bool(c.get("pairs") or c.get("solo"))
    if not S4["on"]: print("H44 nothing for", g["sid"], g.get("variant"), flush=True); return
    H.setup(dict(g, cfg=c)); S4["fl"] = g["VFL"] if (c.get("floor") == "variant" and g["VFL"] is not None) else g["fl"]
    for k, v in (CFG.get("eevee") or {}).items(): setattr(bpy.context.scene.eevee, k, v)
    if CFG.get("light18"):
        L = CFG["light18"]; hx = L.get("color", "#ffd6b0"); rgb = [int(hx[i:i + 2], 16) / 255 for i in (1, 3, 5)]; rgb = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in rgb]
        ld = bpy.data.lights.new("light18_hands", "SPOT"); ld.energy = float(L["energy"]) if not isinstance(L["energy"], list) else 0.0; ld.color = rgb
        ld.spot_size = math.radians(float(L.get("spot_deg", 50))); ld.spot_blend = float(L.get("blend", 1.0)); ld.shadow_soft_size = float(L.get("radius_m", .12))
        lo = bpy.data.objects.new("light18_hands", ld); bpy.context.scene.collection.objects.link(lo); S4["light"] = lo
        if L.get("receivers", "bodies") != "all":
            rc = bpy.data.collections.new("light18_receivers"); S4["rc"] = rc; obs = [q[0] for q in H.ST["bodies"].values()]
            if L.get("receivers", "bodies") == "dancers":
                for p in CFG["pairs"]:
                    for n in (p[0], p[2]): obs += [o for o in S4["fl"].dancers[n].coll.all_objects if o.type == "MESH"]
            for o in obs:
                if o.name not in rc.objects: rc.objects.link(o)
            lo.light_linking.receiver_collection = rc
    print("H44 setup", g["sid"], g.get("variant"), CFG["pairs"], CFG.get("solo"), flush=True)


def key(f):
    if not S4.get("on"): return "none"
    L = CFG.get("light18"); return ("hands44", round(G["key18"](L["energy"], f), 4) if L and isinstance(L["energy"], list) else 0)


def _sliver():
    """m5_skin18._sliver18: S9.8's sliver of light placed again, once"""
    Sv = CFG.get("sliver18"); L = bpy.data.objects.get("m5a_sliver")
    if not Sv or L is None or S4.get("sliver"): return
    V = mathutils.Vector; fw = L.matrix_world.to_3x3() @ V((0, 0, -1)); hands = L.location + fw * math.sqrt(1.2 ** 2 + .7 ** 2 + .35 ** 2)
    cp = bpy.context.scene.camera.matrix_world.translation.copy(); d = cp - hands; d.z = 0; d.normalize(); side = V((-d.y, d.x, 0)); dd, up, lat = Sv["from_camera"]
    L.location = hands + d * dd + V((0, 0, up)) + side * lat; L.rotation_euler = (hands - L.location).to_track_quat("-Z", "Y").to_euler()
    L.data.shadow_soft_size = float(Sv.get("radius_m", L.data.shadow_soft_size)); L.data.energy = float(Sv.get("energy", L.data.energy)); S4["sliver"] = 1
    print("H44 sliver", [round(x, 3) for x in L.location], L.data.energy, flush=True)


def _light(f):
    lo = S4.get("light")
    if lo is None: return
    L = CFG["light18"]; fl = S4["fl"]; V = mathutils.Vector; cs = []; camo = G["camo"]
    for i in L.get("focus_pairs", [0]):
        a, sa, b, sb = CFG["pairs"][i]; cs += [fl.dancers[n].rig.matrix_world @ fl.dancers[n].rig.pose.bones[f"mixamorig:{s}HandMiddle1"].head for n, s in ((a, sa), (b, sb))]
    c = sum(cs, V()) / len(cs); cam = camo.matrix_world.translation; up = math.radians(float(L.get("up_deg", 50)))
    if L.get("aim_at") == "head": r = fl.dancers[CFG["pairs"][0][0]].rig; hb = r.pose.bones["mixamorig:Head"]; c = r.matrix_world @ ((hb.head + hb.tail) / 2)
    assert L.get("aim") == "camera_line" and L.get("anchor") != "camera", "hands44: only S12.3's light is ported"
    d0 = (cam - c).normalized(); ax = d0.cross(V((0, 0, 1))); ax = ax.normalized() if ax.length > 1e-6 else V((1, 0, 0)); dl = mathutils.Matrix.Rotation(-up, 3, ax) @ d0
    if dl.z < d0.z: dl = mathutils.Matrix.Rotation(up, 3, ax) @ d0
    pos = c + dl.normalized() * float(L.get("dist_m", .6))
    if L.get("offset_side_m"): pos = pos + camo.matrix_world.to_3x3() @ V((float(L["offset_side_m"]), 0, 0))
    lo.location = pos; lo.rotation_euler = (c - pos).to_track_quat("-Z", "Y").to_euler()
    if isinstance(L["energy"], list): lo.data.energy = G["key18"](L["energy"], f)


def _cfg(a, b=None):
    """the settings with these dancers' own skin tones"""
    C = dict(CFG); W = CFG.get("who") or {}; t, p = dict(CFG["tint"]), dict(CFG["palm_lift"])
    for w, d in (("A", a), ("B", b)):
        if d in W: C.update(W[d].get("set", {})); t[w] = W[d].get("tint", t[w]); p[w] = W[d].get("palm_lift", p[w])
    C["tint"], C["palm_lift"] = t, p; return C


def frame(f, t):
    if not S4.get("on"): return None
    for q, v in (CFG.get("keyed") or {}).items(): CFG[q] = max(float(G["key18"](v, f)), .4)          # settings that change over the shot (S5.8a: how far the skins run together, k_mm)
    t0 = time.time(); _sliver(); names = {n for p in CFG["pairs"] for n in (p[0], p[2])} | {s[0] for s in CFG.get("solo", [])}
    sig = [np.round(np.array([list(S4["fl"].dancers[n].rig.matrix_world @ b.matrix) for b in S4["fl"].dancers[n].rig.pose.bones], float) * 1e6).astype(np.int64).tobytes() for n in sorted(names)]
    if S4.get("sig") == sig: print("H44", f, "surface of", S4["sig_f"], flush=True)
    else:
        reps, hs = [], {}
        def mk(q, C):
            S = hand(q[0], q[1], q[2], bpy.context.evaluated_depsgraph_get(), C); hs.setdefault(q[0].name, []).append(S); return S
        obs = []
        for (A, B, n), P in zip(H.ST["pairs"], CFG["pairs"]): C = _cfg(P[0], P[2]); o, r = pair(mk(A, C), mk(B, C), C, n); reps.append(r); obs.append(o)
        for (A, w, n), P in zip(H.ST["solo"], CFG.get("solo", [])): C = _cfg(P[0], P[0]); o, r = solo(mk(A, C), C, w, n); reps.append(r); obs.append(o)
        for n, L in hs.items(): holes(H.ST["bodies"][n][0], L)
        for o in obs:
            if CFG.get("patch_shadow") is False: o.visible_shadow = False
            if S4.get("rc") is not None and o.name not in S4["rc"].objects: S4["rc"].objects.link(o)
        S4["sig"], S4["sig_f"] = sig, f
        G["log"]["hands43"]["frames"][str(f)] = {"rep": reps, "s": round(time.time() - t0, 1)}
        print("H44", f, round(time.time() - t0, 1), "s", json.dumps([{k: r.get(k) for k in ("verts", "web", "fold", "loops")} for r in reps]), flush=True)
    _light(f); bpy.context.view_layer.update()
    if CFG.get("also"):
        sc = bpy.context.scene; r = sc.render; old = (r.resolution_x, r.resolution_y, r.filepath); r.resolution_x, r.resolution_y = CFG["also"]["size"]
        r.filepath = str(G["sd"] / CFG["also"]["dir"] / f"{f:04d}.png"); bpy.ops.render.render(write_still=True); r.resolution_x, r.resolution_y, r.filepath = old
    return None


def done():
    return None
