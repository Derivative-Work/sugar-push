"""del149.py list|delete : renders/m5/look/old, the replaced tries since 2026-12-29 14:44 (verse 1 and 2 retouches, chorus 2, verse 3) the human allowed to be deleted (human interventions 149); first a list of every file (size, sha256), then the deletion, only if the list is complete and nothing changed since"""
import gzip, hashlib, os, shutil, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path("/home/antiai-aiclub/Projects/sugar-push"); L = R / "log/deleted/2026-12-30_look_replaced_tries.txt.gz"
D = ["renders/m5/look/old"]
for d in D: assert (R / d).is_dir() and not (R / d).is_symlink() and (R / d).resolve() == R / d, d
F = sorted(Path(r) / f for d in D for r, _, fs in os.walk(R / d) for f in fs)
if sys.argv[1] == "list":
    assert not L.exists()
    h = lambda p: (f"link -> {os.readlink(p)}", 0) if p.is_symlink() else (hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_size)
    with ThreadPoolExecutor(16) as ex: H = list(ex.map(h, F))
    with gzip.open(L, "wt") as o:
        o.write("# deleted 2026-12-30, allowed by the human (human interventions 149): the tries of verse 1 and 2 (retouches), chorus 2 and verse 3 that newer ones replaced. sha256, bytes, path.\n")
        for p, (a, n) in zip(F, H): o.write(f"{a}  {n}  {p.relative_to(R)}\n")
    print("LIST", len(F), "files", round(sum(n for _, n in H) / 2**30, 2), "GiB")
else:
    S = {l.rstrip("\n").split("  ", 2)[2] for l in gzip.open(L, "rt") if l[0] != "#"}
    assert S == {str(p.relative_to(R)) for p in F}, "the list and the folders differ"
    for d in D: shutil.rmtree(R / d); print("deleted", d)
