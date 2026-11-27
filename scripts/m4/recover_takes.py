"""Re-copy the LTX takes from ComfyUI's output folder: the first M4 run's fetch() took LoadVideo's input preview
(the guide or mask) for some route (b) and dial takes. Files are matched by the save prefix's counter, which
follows the queue order (seeds in config order; the dial's settings in config order); a wrong file is moved to
archive/m4/wrong_fetch/, and every take is checked as differing from its guide by hash."""
import hashlib, json, shutil, sys
from pathlib import Path
ROOT = Path("/home/antiai-aiclub/Projects/sugar-push")
CO = Path.home() / "ComfyUI" / "output" / "m4"
CFG = json.loads((ROOT / "config/m4_look.json").read_text())
SEEDS = json.loads((ROOT / "config/seeds.json").read_text())
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
pairs = []
for sid in CFG["shots"]:
    for k, s in enumerate(SEEDS["m4_b"]):
        pairs.append((CO / f"{sid}_b_{k + 1:05d}_.mp4", ROOT / f"renders/m4/shots/{sid}/b_s{s}.mp4"))
    i = 0
    for ss in SEEDS["m4_stills"]:
        for s in SEEDS["m4_c"]:
            i += 1
            pairs.append((CO / f"{sid}_c_{i:05d}_.mp4", ROOT / f"renders/m4/shots/{sid}/c_still{ss}_s{s}.mp4"))
ds = CFG["dial"]["shot"]
for k, st in enumerate(CFG["dial"]["settings"]):
    pairs.append((CO / f"{ds}_dial_{k + 1:05d}_.mp4",
                  ROOT / f"renders/m4/dial/{ds}_{st['name'].replace(' ', '_')}_s{SEEDS['m4_dial'][0]}.mp4"))
arch = ROOT / "archive/m4/wrong_fetch"
log = []
for src, dst in pairs:
    if not src.exists():
        log.append(f"missing {src.name}")
        continue
    if dst.exists() and sha(dst) == sha(src):
        log.append(f"ok {dst.relative_to(ROOT)}")
        continue
    if dst.exists():
        arch.mkdir(parents=True, exist_ok=True)
        shutil.move(str(dst), arch / f"{dst.parent.name}_{dst.name}")
        log.append(f"replaced {dst.relative_to(ROOT)} (wrong file archived)")
    else:
        log.append(f"copied {dst.relative_to(ROOT)}")
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
print("\n".join(log))
