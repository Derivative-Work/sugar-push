"""M5 hands test (human interventions 111): the merge test's S12.2a again with the fine hands of decisions 243 as input. scripts/m5/mergetest.py's
own prompt, seeds (config/seeds.json m5_mergetest), masks and graph; only the input picture differs (renders/m5/hands43/in/7300.png).
Arms: plain and held (local denoise 0.5) on both seeds as then, mid65 and mid80 on both (then only on 134).
Usage: .venv/bin/python -I scripts/m5/handstest.py keys [--dry-run] | sheet
Prompts verbatim in log/prompts/m5_handstest.md; stills in assets/gen/m5/handstest/; the sheet in renders/m5/handstest/."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/m5"))
import mergetest as MT  # noqa: E402

LK = MT.LK
S = "S12.2a"
IN = ROOT / "renders/m5/hands43/in/7300.png"
GEN, OUT = ROOT / "assets/gen/m5/handstest", ROOT / "renders/m5/handstest"
LK.OUT = OUT
LK.PROMPT_LOG = ROOT / "log/prompts/m5_handstest.md"
ARMS = {"plain": None, "held": MT.HANDS_H, **MT.ARMS2}


def path(arm, seed):
    return GEN / f"{S}_{arm}_s{seed}.png"


def keys(dry):
    GEN.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    if not LK.PROMPT_LOG.exists() and not dry:
        LK.PROMPT_LOG.write_text("# M5 hands test: prompts and seeds\n\nVerbatim, in the order queued (scripts/m5/handstest.py: scripts/m5/mergetest.py's S12.2a "
                                 "with decisions 243's hands as input). Models and settings: config/m4_look.json `models`; the graph is scripts/m4_look.py's flux_graph.\n")
    refs = LK.refs_for(dry)
    p = MT.SHOTS[S]["prompt"]
    r0 = LK.up(IN, f"m5ht_{S}_7300.png", dry)
    for arm in ("mid65", "mid80", "plain", "held"):
        mk = LK.up(MT.mask_path(S, arm), f"m5ht_{S}_{arm}.png", dry) if arm != "plain" else None
        for seed in MT.SEEDS:
            g = LK.flux_graph(p, seed, MT.W, MT.H, refs=refs, init=r0, denoise=MT.DENOISE, mask=mk, prefix=f"m5/handstest_{S}_{arm}")
            LK.take("m5ht_keys", g, path(arm, seed), {"seed": seed, "prompt": p, "shot": S, "frame": 7300, "arm": arm, "denoise": MT.DENOISE,
                    "init": str(IN.relative_to(ROOT)), "refs": ["follow_ref_s42", "follow_face_s41"], "hands_h": ARMS[arm]}, dry)


def sheet():
    """rows: the picture, the hands (brightened); columns: input then the arms; the earlier test's still above, the new one below"""
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
    x0, y0, x1, y1 = 530, 110, 850, 370
    cw, ch = 480, 390
    for seed in MT.SEEDS:
        cols = [("render", MT.src(S), IN)] + [(a, MT.out_path(S, a, seed), path(a, seed)) for a in ("mid65", "mid80", "held", "plain")]
        im = Image.new("RGB", (cw * len(cols), 2 * ch))
        for i, (n, a, b) in enumerate(cols):
            for j, (t, q) in enumerate((("before", a), ("new hands", b))):
                if not q.exists():
                    continue
                c = Image.open(q).convert("RGB").crop((x0, y0, x1, y1)).resize((cw, ch), Image.LANCZOS)
                c = Image.fromarray((np.clip(np.asarray(c) / 255.0 * 1.8, 0, 1) ** 0.8 * 255).astype(np.uint8))
                ImageDraw.Draw(c).text((8, 6), f"{n}, {t}" + ("" if n == "render" else f", seed {seed}"), font=font, fill=(255, 255, 0))
                im.paste(c, (i * cw, j * ch))
        im.save(OUT / f"{S}_before_after_s{seed}.png")


if __name__ == "__main__":
    {"keys": lambda: keys("--dry-run" in sys.argv), "sheet": sheet}[sys.argv[1]]()
