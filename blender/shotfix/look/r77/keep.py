"""keep.py [--farm <dir>] : what stays on this machine after the release (human interventions 173), as rules; prints the sizes of what stays and goes, writes keep.txt and drop.txt beside this file.
--farm: a tree of hard links to what stays (no space of its own), for keeptest.sh to mount read-only over the project's own path. Deletes nothing."""
import os, sys, stat, subprocess, collections
from pathlib import Path
R = Path(__file__).resolve().parents[3]; H = Path(__file__).resolve().parent; os.chdir(R)
TR = set(subprocess.run(["git", "ls-files", "-z"], capture_output=True, text=True).stdout.split("\0"))
TAB = set((H / "tables.txt").read_text().split())                       # the hands' tables the pinned solver names
PIC = (".png", ".jpg", ".mp4", ".mov", ".wav", ".mkv", ".exr")
EXTRA = [l.split("#")[0].strip() for l in (H / "extra.txt").read_text().splitlines() if l.split("#")[0].strip()]    # paths found missing by the test
WHOLE = ("scratch/codex/look55/out/", "scratch/codex/look55/coat_v2/", "scratch/m5_animatic/", "scratch/m3_dance/r42/s18/", "cache/", "renders/m5/cast/", "renders/m5/crowd_cast/", "renders/m5/cameras/", "renders/thumbnails/")
DATA = ("renders/m3/dance/", "renders/m3/dance_round28/", "renders/m3/clones_solve/", "renders/m3/scenes_solve/", "renders/m5/crowd_solved/", "renders/m5/crowd/", "renders/m4/crowd/", "renders/m5/animatic/poses/", "scratch/m5_candidate/end_C3/", "scratch/m5_candidate/end18/")
GO = (".venv/", "node_modules/", "models/", "archive/", "_kepler/")


def keep(p):
    if p in TR or p in TAB: return "git" if p in TR else "tables"
    if p.startswith(".git/"): return "git"
    for e in EXTRA:
        if p == e or (e.endswith("/") and p.startswith(e)): return "found by the test"
    if "__pycache__/" in p or p.startswith(GO) or "/node_modules/" in p: return None
    if p.startswith("scratch/m3_dance/ref/"): return "private, the human's to decide"
    if p.startswith(WHOLE): return "dance data, models"
    if p.startswith(DATA): return None if p.lower().endswith(PIC) else "dance data, models"
    if p.startswith("scratch/m5_review/r77/"): return None
    if p.startswith("scratch/m5_review/") and p.endswith((".py", ".sh", ".md")): return "review scripts and notes"
    if p.startswith("renders/release/"): return None if p.endswith(".tar") else "film, Shorts"
    if p.startswith("renders/shorts/"): return None if "/work/" in p else "film, Shorts"
    if p.startswith(("renders/", "scratch/")): return None
    return "generated takes" if p.startswith("assets/gen/") else p.split("/")[0] + " (ignored by git)"


K, D, ino, links = [], [], {}, []
for d, ds, fs in os.walk("."):
    for n in list(ds):
        q = os.path.join(d, n)[2:]
        if os.path.islink(q): links.append(q); ds.remove(n)
    if os.path.relpath(d, ".").startswith("scratch/m5_review/r77/farm"): ds[:] = []; continue
    for n in fs:
        p = os.path.join(d, n)[2:]; s = os.lstat(p)
        if stat.S_ISLNK(s.st_mode): links.append(p); continue
        c = keep(p); (K if c else D).append(p); ino.setdefault(s.st_ino, [s.st_blocks * 512, s.st_nlink, 0, set()]); ino[s.st_ino][2] += 1; ino[s.st_ino][3].add(c)
Z = collections.Counter(); free = 0
for b, n, k, c in ino.values():
    c.discard(None) if len(c) > 1 else None
    if c == {None}: free += b if n == k else 0
    else: Z[sorted(c)[0]] += b
for k, v in Z.most_common(): print(f"{v / 1e9:8.2f} GB  {k}")
print(f"STAYS {sum(Z.values()) / 1e9:.1f} GB in {len(K)} files, GOES {free / 1e9:.1f} GB in {len(D)} files")
LK = [q for q in links if keep(q) or keep(q + "/")]
(H / "keep.txt").write_text("\n".join(sorted(K + LK)) + "\n"); (H / "drop.txt").write_text("\n".join(sorted(D + [q for q in links if q not in LK])) + "\n")
if "--farm" in sys.argv:
    F = Path(sys.argv[sys.argv.index("--farm") + 1]); assert not F.exists(), F
    for p in K:
        if p.startswith(".git/"): continue
        t = F / p; t.parent.mkdir(parents=True, exist_ok=True); os.link(p, t)
    for q in LK: t = F / q; t.parent.mkdir(parents=True, exist_ok=True); os.symlink(os.readlink(q), t)
    (F / "renders/keeptest").mkdir(parents=True); print("FARM", F, len(K), "files,", len(LK), "links")
