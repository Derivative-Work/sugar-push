"""M5 end key (human interventions 115 and 118, decisions 248): the still whose skin is carried through the push in on the joined hands: FLUX.2 [dev] at 0.6 from the push's closest
frame (7607, 1280 x 720, decisions 243's hands), the hands and cuffs held near the render as decisions 242 (local denoise 0.65 and 0.8) on scripts/m5/mergetest.py's two seeds.
The hold's mask comes from the render's own object numbers (the joined pair, and the sleeves within 90 px of it), grown 20 px, feathered 10 px.
Usage: .venv/bin/python -I scripts/m5/endkey.py mask | keys [--dry-run] | sheet
Prompts verbatim in log/prompts/m5_endkey.md; stills in assets/gen/m5/endkey/; masks and sheet in renders/m5/endkey/."""
import json
import os
import sys
from pathlib import Path

os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
import cv2  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/m5"))
import mergetest as MT  # noqa: E402

LK = MT.LK
F, W, H = 7607, 1280, 720
SHOT = ROOT / "renders/m5/ending48/parts/push_7578/S12.3"
IN = SHOT / "frames" / f"{F}.png"
GEN, OUT = ROOT / "assets/gen/m5/endkey", ROOT / "renders/m5/endkey"
LK.OUT = OUT
LK.PROMPT_LOG = ROOT / "log/prompts/m5_endkey.md"
ARMS = {"mid65": 0.65, "mid80": 0.8}
PROMPT = ("Photograph in a real, faded old ballroom at night, taken on a 100 mm macro lens, dark: " + MT.REAL + " A very close shot of a dancing "
          "couple's joined hands, nothing else of them but their sleeves. From the left a Black man's arm with dark brown skin, in a black shirt with "
          "thin dark green stripes, his open hand held sideways, thumb up, the palm toward us, palm lines and finger creases. From the right the arm of the "
          "woman in images 1 and 2, a white woman with light skin, in a navy long-sleeved shirt, her hand palm down, her fingers on his. Where they "
          "meet the two hands are one: her fingers run on into his with no gap, no edge and no line between them, as if they had grown together, his "
          "dark brown skin shading smoothly into her light skin. Quiet, tender, slightly wrong. Behind them, very soft and out of focus, women in dark "
          "red tops standing. Every dancer fully clothed. " + MT.LOOK + " " + MT.CLEAN)


def mpath(arm):
    return OUT / f"mask_{arm}.png"


def mask():
    OUT.mkdir(parents=True, exist_ok=True)
    ids = json.loads((SHOT / "rp/ids.json").read_text())
    k = np.round(cv2.imread(str(SHOT / "id" / f"{F}.exr"), cv2.IMREAD_UNCHANGED)[:, :, 0] * 64).astype(int)
    pair = np.isin(k, [v["id"] for n, v in ids.items() if n.startswith("hands43_") and n.count("_") == 2]).astype(np.uint8)
    pair = cv2.morphologyEx(pair, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    sleeve = np.isin(k, [v["id"] for n, v in ids.items() if "suit" in n]) & (cv2.distanceTransform(1 - pair, cv2.DIST_L2, 5) < 90)
    m = cv2.dilate(((pair > 0) | sleeve).astype(np.uint8) * 255, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))
    a = cv2.GaussianBlur(m, (0, 0), 10).astype(np.float32) / 255
    for arm, h in ARMS.items():
        Image.fromarray(((1 + a * (h - 1)) * 255 + 0.5).astype(np.uint8)).convert("RGB").save(mpath(arm))
    print("MASK share", round(float((m > 0).mean()), 3), flush=True)


def keys(dry):
    GEN.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    if not LK.PROMPT_LOG.exists() and not dry:
        LK.PROMPT_LOG.write_text("# M5 end key: prompts and seeds\n\nVerbatim, in the order queued (scripts/m5/endkey.py). Models and settings: "
                                 "config/m4_look.json `models`; the graph is scripts/m4_look.py's flux_graph.\n")
    refs = LK.refs_for(dry)
    r0 = LK.up(IN, f"m5ek_{F}.png", dry)
    for arm in ARMS:
        mk = LK.up(mpath(arm), f"m5ek_{arm}.png", dry)
        for seed in MT.SEEDS:
            g = LK.flux_graph(PROMPT, seed, W, H, refs=refs, init=r0, denoise=MT.DENOISE, mask=mk, prefix=f"m5/endkey_{arm}")
            LK.take("m5ek_keys", g, GEN / f"{F}_{arm}_s{seed}.png", {"seed": seed, "prompt": PROMPT, "shot": "S12.3", "frame": F, "arm": arm,
                    "denoise": MT.DENOISE, "init": str(IN.relative_to(ROOT)), "refs": ["follow_ref_s42", "follow_face_s41"], "hands_h": ARMS[arm]}, dry)


def sheet():
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
    pics = [("render", IN)] + [(f"{a}, seed {s}", GEN / f"{F}_{a}_s{s}.png") for a in ARMS for s in MT.SEEDS]
    im = Image.new("RGB", (960 * 3, 540 * 2))
    for i, (n, p) in enumerate(pics):
        if p.exists():
            c = Image.open(p).convert("RGB").resize((960, 540), Image.LANCZOS).point(lambda v: min(255, int(255 * (v / 255) ** 0.75)))
            ImageDraw.Draw(c).text((8, 6), n, font=font, fill=(255, 255, 0))
            im.paste(c, ((i % 3) * 960, (i // 3) * 540))
    im.save(OUT / "sheet.png")


if __name__ == "__main__":
    {"mask": mask, "keys": lambda: keys("--dry-run" in sys.argv), "sheet": sheet}[sys.argv[1]]()
