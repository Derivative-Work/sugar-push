"""M5: S5.8a's hands (human interventions 142: "blurry rather than photorealistic. Compare it against what you've shown me for the one at the end"): one sharp still of the joined hands by FLUX.2 [dev], as for the ending
(endkey.py), from a render three times as large of one frame; its skin is then carried over the whole shot (handcarry.py).
  .venv/bin/python -I scripts/m5/handkey.py mask | keys [--dry-run] | sheet
Prompts verbatim in log/prompts/m5_handkey.md; stills in assets/gen/m5/handkey/; mask and sheet in renders/m5/look58/key/."""
import os
import sys
from pathlib import Path

os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
import cv2  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/m5"))
import mergetest as MT  # noqa: E402

LK = MT.LK
F, W, H = 2948, 1280, 720
OUT = ROOT / "renders/m5/look58/key"
IN = OUT / f"codex/S5.8a/{F}.png"
GEN = ROOT / "assets/gen/m5/handkey"
LK.OUT = OUT
LK.PROMPT_LOG = ROOT / "log/prompts/m5_handkey.md"
ARMS = {"mid70": 0.7, "mid85": 0.85}
MORE = {"d70": 0.70, "d80": 0.80}                        # second round ("keys2"): the hands as free as the rest, the whole picture at this strength, from the render without its join line ("clean")
PROMPT = ("Photograph in a real, faded old ballroom at night, taken on a 100 mm macro lens, everything on the hands in sharp focus: " + MT.REAL + " A very close shot of a dancing couple's joined hands, nothing else of them but "
          "their sleeves. From the left the hand of the woman in images 1 and 2, a white woman of about forty with light skin, in a navy blue long-sleeved cotton shirt with a buttoned cuff, her hand palm down. From the right the hand of a "
          "white man of about forty-five with light skin, in a dark charcoal wool jacket with a white shirt cuff, his hand held sideways, thumb up. Where they meet the two hands are one: her knuckles and fingers run on into the back of his "
          "hand with no gap, no edge and no line between them, as if they had grown together; one living skin with pores, fine hairs, fine cross-hatched lines, creases over the knuckles, tendons and pale blue veins that cross from her hand "
          "into his, a little redness at the knuckles. Quiet, tender, slightly wrong. Behind them, very soft and out of focus, dark clothes. " + MT.LOOK + " " + MT.CLEAN)


def mask():
    a = cv2.imread(str(OUT / f"rest/S5.8a/{F}.exr"), cv2.IMREAD_UNCHANGED)[:, :, :3]
    m = cv2.morphologyEx((a.min(2) > .2).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    m = cv2.GaussianBlur(cv2.dilate(m * 255, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61))), (0, 0), 12).astype(np.float32) / 255
    for arm, h in ARMS.items():
        cv2.imwrite(str(OUT / f"mask_{arm}.png"), np.repeat(((1 + m * (h - 1)) * 255 + .5).astype(np.uint8)[:, :, None], 3, 2))
    print("MASK share", round(float((m > .5).mean()), 3), flush=True)


def keys(dry):
    GEN.mkdir(parents=True, exist_ok=True)
    if not LK.PROMPT_LOG.exists() and not dry:
        LK.PROMPT_LOG.write_text("# M5 hand key (S5.8a): prompts and seeds\n\nVerbatim, in the order queued (scripts/m5/handkey.py). Models and settings: config/m4_look.json `models`; the graph is scripts/m4_look.py's flux_graph.\n")
    refs = LK.refs_for(dry)
    r0 = LK.up(IN, f"m5hk_{F}.png", dry)
    for arm in ARMS:
        mk = LK.up(OUT / f"mask_{arm}.png", f"m5hk_{arm}.png", dry)
        for seed in MT.SEEDS:
            g = LK.flux_graph(PROMPT, seed, W, H, refs=refs, init=r0, denoise=MT.DENOISE, mask=mk, prefix=f"m5/handkey_{arm}")
            LK.take("m5hk_keys", g, GEN / f"{F}_{arm}_s{seed}.png", {"seed": seed, "prompt": PROMPT, "shot": "S5.8a", "frame": F, "arm": arm, "denoise": MT.DENOISE, "init": str(IN.relative_to(ROOT)), "refs": ["follow_ref_s42", "follow_face_s41"], "hands_h": ARMS[arm]}, dry)


def clean():
    """the render's thin dark line along the join painted out: where the undeformed skin jumps from her hand to his, the noise of the skin's relief breaks; seen in the enlarged picture only"""
    im = cv2.imread(str(IN))[:, :, :3]
    m = np.zeros((H, W), np.uint8)
    cv2.polylines(m, [np.array([[470, 536], [520, 524], [556, 512], [590, 486], [640, 448], [684, 420], [700, 418]], np.int32)], False, 255, 15)
    o = cv2.inpaint(im, m, 9, cv2.INPAINT_TELEA).astype(np.float32)
    k = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 3)[..., None]
    g = im.astype(np.float32) - cv2.GaussianBlur(im.astype(np.float32), (0, 0), 4)
    cv2.imwrite(str(OUT / f"{F}_clean.png"), np.clip(im * (1 - k) + (o + np.roll(g, (70, 40), (0, 1))) * k + .5, 0, 255).astype(np.uint8))


def keys2(dry):
    P = PROMPT.replace("Quiet, tender, slightly wrong.", "The skin is not smooth: it is the lived-in skin of two middle-aged people, every pore and fine crossing line in focus, loose folds over the knuckles, raised veins, freckles, light catching on fine hairs. Quiet, tender, slightly wrong.")
    refs = LK.refs_for(dry)
    r0 = LK.up(OUT / f"{F}_clean.png", f"m5hk_{F}_clean.png", dry)
    for arm, d in MORE.items():
        for seed in MT.SEEDS:
            g = LK.flux_graph(P, seed, W, H, refs=refs, init=r0, denoise=d, prefix=f"m5/handkey_{arm}")
            LK.take("m5hk_keys2", g, GEN / f"{F}_{arm}_s{seed}.png", {"seed": seed, "prompt": P, "shot": "S5.8a", "frame": F, "arm": arm, "denoise": d, "init": str((OUT / f"{F}_clean.png").relative_to(ROOT)), "refs": ["follow_ref_s42", "follow_face_s41"]}, dry)


def keys3(dry):
    """third round: ordinary healthy skin (the second round drew inflamed knuckles and dark veins: nothing of it is used), at strengths between the first two"""
    P = PROMPT.replace("one living skin with pores, fine hairs, fine cross-hatched lines, creases over the knuckles, tendons and pale blue veins that cross from her hand into his, a little redness at the knuckles.",
                       "one ordinary, healthy skin of an even, light tone, with fine pores, fine crossing lines, soft folds at the knuckles and wrist, and faint tendons under it that run from her hand into his. No marks on it.")
    assert P != PROMPT
    refs = LK.refs_for(dry)
    r0 = LK.up(OUT / f"{F}_clean.png", f"m5hk_{F}_clean.png", dry)
    for arm, d in {"e58": 0.58, "e64": 0.64}.items():
        for seed in MT.SEEDS:
            g = LK.flux_graph(P, seed, W, H, refs=refs, init=r0, denoise=d, prefix=f"m5/handkey_{arm}")
            LK.take("m5hk_keys3", g, GEN / f"{F}_{arm}_s{seed}.png", {"seed": seed, "prompt": P, "shot": "S5.8a", "frame": F, "arm": arm, "denoise": d, "init": str((OUT / f"{F}_clean.png").relative_to(ROOT)), "refs": ["follow_ref_s42", "follow_face_s41"]}, dry)


def sheet():
    R = [cv2.imread(str(IN))[:, :, :3]] + [cv2.imread(str(GEN / f"{F}_{a}_s{s}.png")) for a in ARMS for s in MT.SEEDS]
    R = [np.zeros((540, 960, 3), np.uint8) if x is None else cv2.resize(x, (960, 540), interpolation=cv2.INTER_AREA) for x in R] + [np.zeros((540, 960, 3), np.uint8)]
    cv2.imwrite(str(OUT / "sheet.png"), np.vstack([np.hstack(R[i:i + 2]) for i in (0, 2, 4)]))


if __name__ == "__main__":
    {"mask": mask, "keys": lambda: keys("--dry-run" in sys.argv), "sheet": sheet, "clean": clean, "keys2": lambda: keys2("--dry-run" in sys.argv), "keys3": lambda: keys3("--dry-run" in sys.argv)}[sys.argv[1]]()
