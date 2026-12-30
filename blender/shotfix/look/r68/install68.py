"""install68.py: the final chorus's finished pieces to where look_edit.py takes them (hard links; what is there goes to old/): partners as variants, S11.3a's four hands on their beats, the one-frame holds at the changes"""
import os, shutil, sys, time
from pathlib import Path
R = Path("/home/antiai-aiclub/Projects/sugar-push"); O = R / "renders/m5/look"; F = O / "final"
J = [("S11.1k0", "S11.1/variant_k0", 6270, 6310, 0), ("S11.1k6", "S11.1/variant_k6", 6311, 6350, 0), ("S11.2k5", "S11.2/variant_k5", 6351, 6391, 0), ("S11.2k4", "S11.2/variant_k4", 6392, 6430, 0), ("S11.3ke", "S11.3/variant_k4", 6431, 6431, 0), ("S11.3ke", "S11.3/variant_k3", 6432, 6471, 0),
     ("S11.3ak0", "S11.3a", 6283, 6292, 189), ("S11.3ak5", "S11.3a", 6363, 6372, 119), ("S11.3ak4", "S11.3a", 6403, 6412, 89), ("S11.3ak6", "S11.3a", 6328, 6337, 174), ("S11.6ak2", "S11.6a", 6754, 6754, 0), ("S11.6ak2", "S11.6a/variant_k2", 6755, 6794, 0), ("S11.6ak6", "S11.6a/variant_k6", 6795, 6814, 0)]
old = O / f"old/S11_install_{int(time.time())}"
for d in {j[1].split("/")[0] for j in J}:
    if (F / d).exists(): old.mkdir(parents=True, exist_ok=True); shutil.move(str(F / d), str(old / d))
for s, d, a, b, k in J:
    if len(sys.argv) > 1 and s in sys.argv[1:]: continue
    (F / d).mkdir(parents=True, exist_ok=True)
    for f in range(a, b + 1): os.link(F / s / f"{f:04d}.png", F / d / f"{f + k:04d}.png")
    print("INSTALL", s, "->", d, a + k, b + k)
