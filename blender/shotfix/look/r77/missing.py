"""missing.py <round> ... : the files trace.sh saw opened, links resolved, that keep.py (keep.txt) would let go; written to missing_real.txt"""
import os, sys, glob, collections
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.abspath(H + "/../../.."); K = set(open(H + "/keep.txt").read().split("\n")); M = collections.defaultdict(set); n = 0
for r in sys.argv[1:]:
    for o in glob.glob(f"{H}/out/{r}/*.opened"):
        for l in open(o):
            q = os.path.realpath(os.path.join(P, l.strip()))
            if not q.startswith(P + "/"): continue
            p = q[len(P) + 1:]; n += 1
            if p in K or "__pycache__" in p or p.startswith((".git/", "scratch/m5_review/r77/")): continue
            M[p].add(os.path.basename(o)[:-7])
open(H + "/missing_real.txt", "w").write("\n".join(sorted(M)) + "\n"); print(n, "opened,", len(M), "not kept,", round(sum(os.path.getsize(P + "/" + p) for p in M) / 1e6, 1), "MB")
for p in sorted(M): print(f"{os.path.getsize(P + '/' + p) / 1e6:9.2f} MB  {p}   {' '.join(sorted(M[p]))}")
