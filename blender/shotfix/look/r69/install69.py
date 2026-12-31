"""install69.py: the ending's finished frames under the shots' own names, for look_edit.py: S12.2a (7261-7342) and S12.3 (7343-7417 the wide, 7418-7607 the joined hands)"""
import os
from pathlib import Path
F = Path("/home/antiai-aiclub/Projects/sugar-push/renders/m5/look/final"); n = 0
for s, a, b, d in (("S12.2a", 7261, 7342, "S12.2r"), ("S12.3", 7343, 7417, "S12.2r"), ("S12.3", 7418, 7607, "S12.3n")):
    (F / s).mkdir(exist_ok=True)
    for f in range(a, b + 1):
        assert (F / d / f"{f}.png").exists(), (d, f); p = F / s / f"{f}.png"
        if not p.is_symlink(): os.symlink(f"../{d}/{f}.png", p); n += 1
print("INSTALL", n)
