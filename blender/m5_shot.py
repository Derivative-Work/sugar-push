"""M5: one shot of the animatic as installed (decisions 255): blender/m5_animatic.py with what the shot needs besides, from config/m5_shotfix.json, chosen by the shot's name: the class's waiting pose at the start (S1.1 to
S1.3), her place and hand at the coat stand (S1.3, S5.2 to S5.7), the fine joined hands (S9.8, S11.1 to S11.3, the ending), S11.6's view, and the ending in the lyrics' order (S12.2a, S12.3). Every other shot goes through
unchanged. Use this one, not m5_animatic.py, to render a shot. It takes m5_animatic.py's options, and:
  --plain          no fine hands (Partner 5 has the merged skin in any case: S11.1's variant 6, the ending's figure 32)
  --face <figure>  the ending: lane 1's lead dressed as that figure (which one for which frames: the config's note)
  --push           S12.3 from 7418: the close-up's own hands
  --hd             1280 x 720 (the ending is rendered so)
blender -b --factory-startup -t 6 --python-exit-code 1 --python blender/m5_shot.py -- --what shot --shot S2.2 --out <dir>"""
import copy
import json
import math
import sys
from pathlib import Path

import bpy

R = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R / "blender/shotfix"), str(R / "blender")]
FX = json.loads((R / "config/m5_shotfix.json").read_text())


def flag(k, value=False):
    if k not in sys.argv:
        return None
    i = sys.argv.index(k)
    v = sys.argv[i + 1] if value else True
    del sys.argv[i:i + 1 + value]
    return v


PLAIN, FACE, PUSH, HD = flag("--plain"), flag("--face", True), flag("--push"), flag("--hd")
sid = sys.argv[sys.argv.index("--shot") + 1] if "--shot" in sys.argv else None
var = sys.argv[sys.argv.index("--variant") + 1] if "--variant" in sys.argv else None
END = sid in ("S12.2a", "S12.3")
H = (FX["hands_push"] if PUSH else FX["hands_ending"]) if END else {k: v for k, v in FX["hands"].items() if k == sid}
if PLAIN or (sid, var) == ("S11.1", "6") or (END and FACE == "32"):
    H = {}
if H:
    import hands44
    sys.modules["m5_skin18"] = hands44
import m5_animatic as M  # noqa: E402

for s_, c_ in H.items():
    b_ = M.AN["end_skin"]["shots"].get(s_, {})
    M.AN["end_skin"]["shots"][s_] = {**{k: b_[k] for k in ("pairs", "pairs_by_variant", "floor", "light18", "sliver18", "eevee") if k in b_}, **c_}
if HD:
    M.AN["size"] = [1280, 720]
print("M5SHOT", sid, "hands", list(H), "hold", FX["hold"].get(sid), "coat", sid == "S1.3" or sid in FX["coat"]["_door"], "ending", END, flush=True)


def curves(act):
    if hasattr(act, "layers") and len(act.layers):
        for la in act.layers:
            for st in la.strips:
                for cb in getattr(st, "channelbags", []):
                    yield from cb.fcurves
    elif hasattr(act, "fcurves"):
        yield from act.fcurves


def class_hold(fl, H):
    """every class rig keeps its pose of frame H from there on"""
    n = k = 0
    for d in fl.dancers.values():
        objs = [d.rig] + list(d.coll.all_objects); acts = set()
        for o in objs:
            for ad in (o.animation_data, getattr(getattr(o.data, "shape_keys", None), "animation_data", None) if o.data else None):
                if ad and ad.action: acts.add(ad.action)
        for a in acts:
            for fc in curves(a):
                v = fc.evaluate(H); hit = False
                for kp in fc.keyframe_points:
                    if kp.co.x > H: kp.co.y = v; kp.handle_left.y = v; kp.handle_right.y = v; hit = True
                if hit: fc.update(); k += 1
        n += 1
    print("M5SHOT class_hold", H, n, "dancers", k, "curves", flush=True)


if END:
    E, SH = FX["ending"], M.AN["end_skin"]["shots"]
    c_ = E[sid]
    M.CAMS["shots"][sid]["path"] = c_["path"]
    M.AN["end_look"][sid] = {**c_["end_look"], "camera_sha256": c_["sha256"]}
    if "light18" not in SH[sid]:
        SH[sid]["light18"] = copy.deepcopy(SH["S12.3"]["light18"])
    SH[sid]["light18"]["energy"] = c_["light18_energy"]
    if FACE:
        FIG = int(FACE)
        w_ = float(E["face_light"][FACE])
        SH[sid]["light18"]["energy"] = w_ if sid == "S12.2a" else [[E["_cut"] - 1, w_], [E["_cut"], 0.0]]
        import m4_stage as STG_
        sc0 = STG_.stage_cast

        def stage_cast(fl, cast, hidden=()):
            c = copy.deepcopy(cast)
            if "lead1" in c["dancers"]:
                c["dancers"]["lead1"]["donor"] = FIG
                c.setdefault("rules", {})["keep_outfit"] = False
            return sc0(fl, c, hidden)
        STG_.stage_cast = stage_cast
        if H:                                                               # (his skin's tone in the joined hands, as in S11.1 to S11.3 for the same people)
            SH[sid].setdefault("who", {})["lead1"] = {50: {"tint": [1.15, 1.06, .93], "palm_lift": 1.35}, 32: {"tint": [1, 1, 1], "palm_lift": 1.0, "set": {"rough": .7, "spec": .5, "sss": 0.0, "fill": 0.0, "taper_mm": 0.0,
                                                      "mottle": 0.0, "crease_dark": .2}}}.get(FIG, {"tint": [1.12, 1.05, 1.0], "palm_lift": 1.05})
    if H:                                                                   # (the shutter follows the slowing: a tenth of the motion, a tenth of the blur)
        _fr, _sh = hands44.frame, M.AN["look"]["shutter"]

        def _frame(f, t):
            bpy.context.scene.render.motion_blur_shutter = max(.01, _sh * (E["_floor"] + (1 - E["_floor"]) * math.exp(-(f - E["_f0"]) / E["_tau"])))
            return _fr(f, t)
        hands44.frame = _frame
if sid in FX["camera"]:
    M.CAMS["shots"][sid].update(status="paper", stand_in_camera=FX["camera"][sid])
if sid in FX["hold"]:
    t0 = M.thumb_tuck

    def tuck(dancers, *a, **kw):
        r = t0(dancers, *a, **kw)
        if a and a[0] == "class":
            class_hold(type("F", (), {"dancers": dancers}), FX["hold"][sid])
        return r
    M.thumb_tuck = tuck
if sid == "S1.3" or sid in FX["coat"]["_door"]:
    import s13fix
    import dance_scenes as DSC
    kind = "s13" if sid == "S1.3" else "door"
    V_ = FX["coat"]["S1.3" if sid == "S1.3" else "door"]
    s13fix.apply(DSC, V_, kind)
    dp0 = M.door_props

    def door_props(BR_, fs, sub="door"):
        coat = BR_.OBJ["coat"]
        base = coat.location.copy()
        out = dp0(BR_, fs, sub)
        coat.animation_data_clear()
        coat.location = base
        s13fix.fingers(sys.modules["dance_body"], fs.dancers["follow3"], fs, V_, kind, DSC, M.FPS)
        palms = [list(s13fix.palm(fs, f)) for f in fs.frames]
        out["coatfix"] = str((s13fix.coat_keys if sub == "door_s13" else s13fix.coat_keys_door)(coat, palms, fs.frames[0], DSC, M.FPS))
        return out
    M.door_props = door_props
if sid in FX.get("frame_shift", {}):                                        # the frame moved up, the camera as it is (human interventions 148)
    class _Px:
        def __init__(s, o, **k):
            s.__dict__.update(_o=o, **k)

        def __getattr__(s, n):
            return getattr(s._o, n)

    def _render(**k):
        bpy.context.scene.camera.data.shift_y = FX["frame_shift"][sid]
        return bpy.ops.render.render(**k)
    M.bpy = _Px(bpy, ops=_Px(bpy.ops, render=_Px(bpy.ops.render, render=_render)))
M.main()
