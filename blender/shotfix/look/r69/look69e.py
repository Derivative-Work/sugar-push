"""look69e.py [--face <figure>] <look51.py's options>: look51.py for the ending's two shots (S12.2a, S12.3): the camera, the end's look and the slowing clock of config/m5_shotfix.json "ending", and, with --face, lane 1's lead dressed as that
partner (as blender/m5_shot.py does; which one for which frames: the config's note). Everything else is look51.py's"""
import copy, json, sys
from pathlib import Path
_P = Path("/home/antiai-aiclub/Projects/sugar-push"); f_ = _P / "scratch/m5_review/r50/look51.py"; _F = None
if "--face" in sys.argv: _i = sys.argv.index("--face"); _F = int(sys.argv[_i + 1]); del sys.argv[_i:_i + 2]
_src = f_.read_text(); assert _src.rstrip().endswith("M.main()")
exec(compile(_src.rstrip()[:-len("M.main()")].replace("Path(__file__)", f"Path({str(f_)!r})"), "look51", "exec"))
_E = json.loads((_P / "config/m5_shotfix.json").read_text())["ending"]; _s = sys.argv[sys.argv.index("--shot") + 1]; _c = _E[_s]
M.CAMS["shots"][_s]["path"] = _c["path"]; M.AN["end_look"][_s] = {**_c["end_look"], "camera_sha256": _c["sha256"]}
if _F is not None:
    import m4_stage as STG_
    _sc0 = STG_.stage_cast
    def stage_cast(fl, cast, hidden=()):
        c = copy.deepcopy(cast)
        if "lead1" in c["dancers"]: c["dancers"]["lead1"]["donor"] = _F; c.setdefault("rules", {})["keep_outfit"] = False
        r = _sc0(fl, c, hidden); print("LOOK69 face", _F, r, flush=True); return r
    STG_.stage_cast = stage_cast
_SH = M.AN["end_skin"]["shots"]
if _s in _SH:                                   # (the joined hands, with --hands and without --noskin: his face's lamp is off in the close-up)
    if "light18" not in _SH[_s]: _SH[_s]["light18"] = copy.deepcopy(_SH["S12.3"]["light18"])
    _SH[_s]["light18"]["energy"] = _c["light18_energy"]; print("LOOK69 skin", _s, {k: v for k, v in _SH[_s].items() if k != "light18"}, flush=True)
print("LOOK69 ending", _s, _c["path"], "face", _F, flush=True)
M.main()
