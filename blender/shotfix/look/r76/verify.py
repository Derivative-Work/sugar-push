"""verify.py: the draft release's files against renders/release/: names, sizes and GitHub's own SHA-256 of each"""
import json, os, subprocess
A = json.loads(subprocess.run(["gh", "api", "repos/Derivative-Work/sugar-push/releases/505315506/assets?per_page=100"], capture_output=True, text=True, check=True).stdout)
D = "renders/release/"; S = dict(reversed(l.split()) for l in open(D + "SHA256SUMS")); have = {a["name"]: a for a in A}; bad = 0
for f in sorted(os.listdir(D)):
    a = have.get(f); h = S.get(f) or subprocess.run(["sha256sum", D + f], capture_output=True, text=True).stdout.split()[0]
    ok = a and a["state"] == "uploaded" and a["size"] == os.path.getsize(D + f) and a.get("digest") == "sha256:" + h; bad += not ok; print("ok  " if ok else "BAD ", f, a and a["size"], a and str(a.get("digest"))[:20])
print(len(have), "files up,", bad, "missing or wrong")
