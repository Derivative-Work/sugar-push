"""s13fix (HI 112): S1.3 with her place, her hand's way off the hook and her turn changed: apply(DSC, v) on dance_scenes' settings in memory, before the
solve; v: stand [x, y], keys (her right hand's, "off" a point beside the hook), off [dx, dy, dz] from the hook, out (beats: the hand moves by off within them, as it goes down), turn {b, n, to}. coat_keys: the coat in her
hand from her palms as solved (the installed one reads them from door.json, which the old place made)."""
import json
from mathutils import Vector
_T = {}


def apply(DSC, v, scene="s13"):
    if "SC0" not in _T: _T["SC0"] = json.dumps(DSC.SC["door_scene"]); _T["tgt"] = DSC._target
    D = json.loads(_T["SC0"]); DSC.SC["door_scene"].clear(); DSC.SC["door_scene"].update(D); D = DSC.SC["door_scene"]; S = D["s13"]
    if "stand" in v: D["stand"]["rack"] = v["stand"]                     # (only S1.3 is solved here: the door scene's place is its own)
    if scene == "door": S = D                                              # (the door scene, S5.2-S5.7: the same place, hold and way off the hook)
    if "keys" in v: S["hands"][0]["keys"] = v["keys"]
    if v.get("one_right"): S["hands"] = [S["hands"][0]] + [h for h in S["hands"][1:] if h["hand"] != "Right"]
    if "turn" in v and scene == "s13": S["turn"].update(v["turn"])
    t0 = _T["tgt"]; off = Vector(v.get("off", (0, 0, 0)))

    U = Vector((0, -1, 0)); Z_ = Vector((0, 0, 1)); GR = ((Z_ * .9 + U * .3).normalized(), (U * .9 - Z_ * .3).normalized())   # her palm on the collar's front, fingers up over its edge
    hold = Vector(v.get("hold", (0, 0, 0))); ch = v.get("chest", (0.17, 0.02, -0.06))

    def target(name, d, side, t):
        if name == "hook" and "hold" in v:                                # her hand at the coat's collar, in front of the pole: her sleeve stays off the coat
            P, y, n, pole = t0(name, d, side, t); return Vector((D["rack"]["xy"][0], D["rack"]["xy"][1], D["rack"]["hook_z"])) + hold, *GR, pole
        if name == "coat" and "front" in v:                               # the coat held out: far enough that it hangs clear of her
            P, y, n, pole = t0(name, d, side, t); import math
            a = math.radians(d.state["yaw"]); f = Vector((math.cos(a), math.sin(a), 0)); l = Vector((-f.y, f.x, 0)); fr = v["front"]
            S_ = d.body.head(f"{side}Arm"); return S_ + f * fr[0] + l * fr[1] + Vector((0, 0, fr[2])), *GR, pole
        if name == "chest":                                               # drawn back in front of her own shoulder: turns with her
            P, y, n, pole = t0("coat", d, side, t); import math
            a = math.radians(d.state["yaw"]); f = Vector((math.cos(a), math.sin(a), 0)); l = Vector((-f.y, f.x, 0)); sg = 1 if side == "Left" else -1
            S_ = d.body.head(f"{side}Arm"); return S_ + f * ch[0] + l * sg * ch[1] + Vector((0, 0, ch[2])), (f * .85 + Vector((0, 0, .1))).normalized(), -l * sg, S_ + l * sg * .15 - f * .2 - Vector((0, 0, .35))
        if name == "hook" and "out" in v:                                 # her hand comes off the hook toward her and out before it goes down: no stop between
            P, y, n, pole = t0(name, d, side, t); b = d.plan.grid.beat_at(t); h = max(k[0] for k in S["hands"][0]["keys"] if k[1] == "hook")
            return P + off * DSC.DS.smooth(min(max((b - h) / v["out"], 0.0), 1.0)), y, n, pole
        if name == "handle" and "handle" in v:                            # (human interventions 144) her hand over the lever, not in the door: the palm in front of and over it, the fingers going down behind
            P, y, n, pole = t0(name, d, side, t); h = v["handle"]; u = Vector(h["dir"]).normalized(); tl = h.get("tilt", .25)
            b = d.plan.grid.beat_at(t); K_ = [k[0] for k in S["hands"][0]["keys"] if k[1] == "handle"]; sm = lambda x: DSC.DS.smooth(min(max(x, 0.0), 1.0))
            up = max(1 - sm((b - K_[0] + h.get("ease", .5)) / h.get("ease", .5)), sm((b - K_[-1]) / h.get("ease", .5))) if K_ else 0      # (down onto the lever from above, and up off it again: not through it)
            return Vector(h["at"]) + (Z_ * h.get("lift", .06) - u * h.get("back", .02)) * up, (u - Z_ * tl).normalized(), (-Z_ - u * tl).normalized(), pole
        if name != "off": return t0(name, d, side, t)
        P, y, n, pole = t0("hook", d, side, t); return Vector((D["rack"]["xy"][0], D["rack"]["xy"][1], D["rack"]["hook_z"])) + off, y, n, pole
    DSC._target = target


def palm(fs, f):
    """her right palm as the rig's export has it: between the wrist and the middle finger's root (joints 45 and 54)"""
    K = fs.kp["follow3"][f - fs.frames[0]]; return (K[45] + K[54]) / 2


def release(DSC, fps):
    import dance_steps as DS
    ks = DSC.SC["door_scene"]["s13"]["hands"][0]["keys"]; b = max(k[0] for k in ks if k[1] == "hook")
    return int(round(DS.Grid(swing=DS.default_cfg()["swing"]).time(b) * fps))


def fingers(DB, d, fs, v, scene, DSC, fps):
    _fingers(DB, d, fs, v, scene, DSC, fps)
    if "neck" in v: neck(d, fs, v["neck"])
    if scene == "door" and "handle" in v:                                     # and round the lever while she holds it
        _fingers(DB, d, fs, {"curl": v["handle"]["curl"], "curl_thumb": v["handle"].get("curl_thumb", [20, 25])}, scene, DSC, fps, ("handle",))


def neck(d, fs, L):
    """(human interventions 146) her head's way without the solver's jumps (19 degrees in one frame at 2719): over [a, b] the neck and head go from where they are at a to where they are at b in one ease ("ease"),
    or keep their way, evened out over s frames ("smooth")"""
    import bpy, math
    sc = bpy.context.scene; B = [b.name for b in d.rig.pose.bones if b.name.split(":")[-1] in ("Neck", "Head")]; Q = {}
    for f in fs.frames:
        sc.frame_set(f)
        for n in B: Q[f, n] = d.rig.pose.bones[n].matrix_basis.to_quaternion()
    for w in L:
        a, b = w["f"]; old = dict(Q)
        for f in range(a, b + 1):
            for n in B:
                if w["how"] == "ease":
                    u = (f - a) / (b - a); q = old[a, n].slerp(old[b, n], u * u * u * (u * (6 * u - 15) + 10))
                else:
                    s = w["s"]; e = min(1, (f - a) / 6, (b - f) / 6); q0 = old[f, n]; acc = [0.] * 4
                    for g in range(max(f - 3 * s, fs.frames[0]), min(f + 3 * s, fs.frames[-1]) + 1):
                        x = old[g, n]; k = math.exp(-.5 * ((g - f) / s) ** 2) * (1 if x.dot(q0) >= 0 else -1); acc = [i + k * j for i, j in zip(acc, x)]
                    q = q0.slerp(type(q0)(acc).normalized(), e)
                Q[f, n] = q
    for f in fs.frames:
        for n in B:
            pb = d.rig.pose.bones[n]; pb.rotation_mode = "QUATERNION"; pb.rotation_quaternion = Q[f, n]; pb.keyframe_insert("rotation_quaternion", frame=f)


def _fingers(DB, d, fs, v, scene, DSC, fps, on=("hook", "coat")):
    """her right fingers hooked over the collar while the coat is in her hand: flexion added on top of the solved fingers"""
    import bpy, dance_steps as DS
    from mathutils import Matrix
    if "curl" not in v: return
    g = DS.Grid(swing=DS.default_cfg()["swing"]); S = DSC.SC["door_scene"] if scene == "door" else DSC.SC["door_scene"]["s13"]; hb = [k[0] for k in S["hands"][0]["keys"] if k[1] in on]
    a, b = hb[0], hb[-1]; sm = lambda x: DS.smooth(min(max(x, 0.), 1.)); C = v["curl"]; T = v.get("curl_thumb", [20, 25]); sc = bpy.context.scene; J = []
    for f_ in ("Index", "Middle", "Ring", "Pinky"): J += [(f_, k, C[k - 1]) for k in (1, 2, 3)]
    J += [("Thumb", k, T[k - 2]) for k in (2, 3)]; Q = {}
    for f in fs.frames:
        sc.frame_set(f)
        for j in J: Q[f, j[:2]] = d.rig.pose.bones[DB.bn(f"RightHand{j[0]}{j[1]}")].matrix_basis.to_quaternion()
    for f in fs.frames:
        t = f / fps; w = sm((t - g.time(a - .5)) / (g.time(a) - g.time(a - .5))) * (1 - sm((t - g.time(b)) / (g.time(b + .5) - g.time(b))))
        for n, k, deg in J:
            pb = d.rig.pose.bones[DB.bn(f"RightHand{n}{k}")]; pb.rotation_mode = "QUATERNION"
            pb.rotation_quaternion = Q[f, (n, k)] @ DB.flex_matrix("Right", n, w * deg).to_quaternion(); pb.keyframe_insert("rotation_quaternion", frame=f)


def coat_keys_door(coat, palms, f0, DSC, fps):
    """the coat in her hand from the hook's end to its return (door.json's rule), from the palms as solved"""
    import dance_steps as DS
    g = DS.Grid(swing=DS.default_cfg()["swing"]); ks = [k for k in DSC.SC["door_scene"]["hands"][0]["keys"]]; hb = [k[0] for k in ks if k[1] == "hook"]
    a, b = (int(round(g.time(x) * fps)) for x in (hb[1], hb[2])); a0 = Vector(palms[a - f0]); a1 = Vector(palms[b - f0]); base = coat.location.copy()
    for i, p in enumerate(palms):
        f = f0 + i; u = (f - a) / max(b - a, 1); coat.location = base + ((Vector(p) - a0.lerp(a1, min(max(u, 0), 1))) if a <= f < b else Vector()); coat.keyframe_insert("location", frame=f)
    return a, b


def coat_keys(coat, palms, f0, DSC, fps):
    r = release(DSC, fps); a0 = Vector(palms[r - f0]); base = coat.location.copy()
    for i, p in enumerate(palms):
        coat.location = base + ((Vector(p) - a0) if f0 + i < r else Vector()); coat.keyframe_insert("location", frame=f0 + i)
