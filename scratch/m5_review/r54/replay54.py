"""replay54.py: the look's scene with a candidate's recorded dance instead of the installed one: --replay <dir of <bars>/rec15.pkl> [--crowdposes <dir>]. Exec'd by look51.py and export55.py before m5_animatic is
imported; nothing installed changes. The rig is checked against the candidate's own joints."""
import sys, json, hashlib, pathlib, os
def _opt54(k):
    if k not in sys.argv: return None
    i = sys.argv.index(k); v = sys.argv[i + 1]; del sys.argv[i:i + 2]; return v
_RP, _CP, _EF, _CS = _opt54("--replay"), _opt54("--crowdposes"), _opt54("--endfloors"), _opt54("--camshift"); _R54 = pathlib.Path("/home/antiai-aiclub/Projects/sugar-push")
if _RP:
    _rd = _R54 / _RP; _cfg = json.loads((_R54 / "config/m5_animatic.json").read_text()); _sh = lambda p: hashlib.sha256(p.read_bytes()).hexdigest(); _ws = {}
    for _w in _cfg["class_replay"]["windows"]:
        _b = _cfg["spans"][_w]["class"]; _d = _rd / f"{_b[0]}_{_b[1]}"; _ws[_w] = {n: _sh(_d / n) for n in ("rec15.pkl", "joints.npz")}
    (_rd / "REPLAY.json").write_text(json.dumps({"windows": _ws}, indent=1)); _rt = pathlib.Path.read_text
    def _read54(s, *a, **k):
        t = _rt(s, *a, **k)
        if s.name == "m5_animatic.json" and s.parent.name == "config":
            d = json.loads(t)
            d["class_replay"]["replay_dir"] = _RP
            for k, v in (d["end_replay"]["floors"].items() if _EF else ()):
                v["rec"], v["joints"] = f"{_EF}/{k}/rec15.pkl", f"{_EF}/{k}/joints_rec.npz"; v["sha256"], v["joints_sha256"] = _sh(_R54 / v["rec"]), _sh(_R54 / v["joints"])
            t = json.dumps(d)
        return t
    pathlib.Path.read_text = _read54; print("REPLAY54", _RP, "crowd", _CP, flush=True)
def after54(M):
    """after m5_animatic is in"""
    import numpy as np
    if _RP:
        for w in _cfg["class_replay"]["windows"]:
            b = _cfg["spans"][w]["class"]; z = np.load(_R54 / _RP / f"{b[0]}_{b[1]}" / "joints.npz", allow_pickle=True); M._RVJ[w] = {"frames": [int(x) for x in z["frames"]], **{k: z[k] for k in z.files if k.startswith("kp_")}}
    if _CS:                                                                       # --camshift <json>: {shot: {song frame: [dx, dy, dz]}}: the camera goes along with the couple it is on
        S_ = json.loads((_R54 / _CS).read_text()); tm = M.time_map
        def time_map(sid, C, *a, **k):
            rows, cam, fr = tm(sid, C, *a, **k); q = S_.get(sid)
            if sid in S_.get("_lens", {}): print("CAMSHIFT lens", sid, cam["lens"], "x", S_["_lens"][sid], flush=True); cam["lens"] *= S_["_lens"][sid]
            if not q: return rows, cam, fr
            o = []
            for w in rows:
                m = np.array([list(x) for x in w[2]], float); m[:3, 3] += q.get(str(w[0]), [0, 0, 0]); o.append((w[0], w[1], m, *w[3:]))
            print("CAMSHIFT", sid, "at most cm", round(100 * max(np.linalg.norm(v) for v in q.values()), 1), flush=True); return o, cam, fr
        M.time_map = time_map
    if _CP:
        o = _R54 / "scratch/m5_candidate/anim_B"; o.mkdir(exist_ok=True); (o / "logs/pids").mkdir(parents=True, exist_ok=True)
        for x in M.OUT.iterdir():
            if x.name not in ("poses", "logs") and not (o / x.name).is_symlink(): (o / x.name).symlink_to(x)
        if (o / "poses").is_symlink(): (o / "poses").unlink()
        (o / "poses").symlink_to(_R54 / _CP); M.OUT = o
