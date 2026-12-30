"""drift_setup.py: S11.3's lead mid-drift (6431 to 6471), made as S8.3's was (decisions 269): the guide stays the suited man's, the later still is another man (drift68.py's collage, redone by VACE as S11.3kc), and the first stage works at 576x320.
Writes a config of its own (look68d.json) and links the two pieces: S11.3kc (the wrong man's still), S11.3kd (the take)"""
import json, os
from pathlib import Path
R = Path("/home/antiai-aiclub/Projects/sugar-push"); O = R / "renders/m5/look"; C = json.loads((R / "config/m5_look.json").read_text()); S = C["shots"]; X = O.relative_to(R); d = C["arms"]["d"]
k3, k0 = S["S11.3k3"], S["S11.1k0"]; cut = lambda p: p[p.index("On the right, facing her, "):p.index(", a plain gold signet ring")]
a, b = cut(k3["prompt"]), cut(k0["prompt"]); assert k3["prompt"].count(a) == 1
S["S11.3kc"] = {**k3, "frames": [6463, 6479], "cut": [6463, 6479], "end": 6479, "windows": [6463], "stills": ["first"], "frames_from": f"{X}/layout/S11.3kc", "prompt": k3["prompt"].replace(a, b)}
S["S11.3kd"] = {**k3, "frames": [6431, 6479], "cut": [6431, 6479], "end": 6479, "windows": [6431, 6463], "stills": ["first", "6463"], "arms": {"6463": "sf"}, "prompt": k3["prompt"].replace(a, "On the right, facing her, a slim white man of about thirty with fair skin and an ordinary, clean-shaven face, dancing")}
S["S11.3ke"] = {**S["S11.3kd"], "rings": "renders/m5/look68/ringset/S11.3ke", "stills": ["first", "6447", "6463"]}          # (with a picture in between: drift_half.py, drift_man.py)
C["arms"].update({"hl": {**d, "half": "lh", "sig2": "0.725, 0.421875, 0.0"}, "lo": {**d, "size": [576, 320]}, "hs": {**d, "half": "lh"}})
(R / "scratch/m5_review/r68/look68d.json").write_text(json.dumps(C, indent=1, ensure_ascii=False) + "\n")
def ln(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not dst.is_symlink(): os.symlink(src, dst)
for f in range(6463, 6480): ln(R / "renders/m5/look68/drift/collage/6463.png", O / f"layout/S11.3kc/{f}.png")
for k in ("light", "dark", "raw"):
    if (O / k / "S11.3k3").exists(): ln("S11.3k3", O / k / "S11.3kd")
for f in range(6431, 6480): ln((R / "renders/m5/look68/drift/collage/6463.png") if f == 6463 else O / f"layout/S11.3k3/{f:04d}.png", O / f"layout/S11.3kd/{f}.png")
ln(O / "out/S11.3k3t_st_s139/6431.png", O / "out/S11.3kdt_st_s139/6431.png"); ln(O / "out/S11.3kct_sf_s139/6463.png", O / "out/S11.3kdt_sf_s139/6463.png")
for k in ("light", "dark", "raw", "layout"):
    if (O / k / "S11.3kd").exists(): ln("S11.3kd", O / k / "S11.3ke")
ln("S11.3kd_set", O / "out/S11.3ke_set")
print("DRIFT setup", a[:120], "->", b[:160])
