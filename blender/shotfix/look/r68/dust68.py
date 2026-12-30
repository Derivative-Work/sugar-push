"""dust68.py: S11.6's still once more with the dust ("her coat thick with dust"): FLUX.2 [dev] edits the VACE still (reference picture; "ref": from noise, "in": from the still itself at 0.88), two seeds each. Prompt in log/prompts/m5_dust68.md"""
import sys
from pathlib import Path
ROOT = Path("/home/antiai-aiclub/Projects/sugar-push"); sys.path.insert(0, str(ROOT / "scripts/m5"))
import mergetest as MT  # noqa: E402
LK = MT.LK; IN = ROOT / "renders/m5/look/out/S11.6t_sf_s140/6674.png"; GEN = ROOT / "assets/gen/m5/dust68"; LK.OUT = ROOT / "renders/m5/look68/dust"; LK.PROMPT_LOG = ROOT / "log/prompts/m5_dust68.md"
PROMPT = ("Edit image 1. Keep the framing, the camera, the dark evening light, the door with its brass handle and framed notice, the wall, the sage-green double-breasted wool coat with its collar, buttons and shape, the white envelope in its pocket and the black coat behind it exactly as they are. "
          "Only this changes: nobody has touched these coats for ten years, and they are buried in dust. A thick, soft, uneven layer of pale grey household dust, like felt or grey lint, lies on the top of the collar and the lapels, on both shoulders, along the upper side of the sleeves, on the pocket flap, on every button and along every seam; it has slid into small grey drifts and clumps, "
          "with bare streaks of sage-green wool showing between them; lower down the cloth hangs dull and grey with a dusty bloom. Dust-heavy grey cobwebs sag from the collar to the wall and from the envelope to the coat. The black coat's shoulder is just as grey with dust. An unretouched photograph, 50 mm lens, fast film, natural detail, no text added, nobody there.")
def main():
    GEN.mkdir(parents=True, exist_ok=True); LK.OUT.mkdir(parents=True, exist_ok=True)
    if not LK.PROMPT_LOG.exists(): LK.PROMPT_LOG.write_text("# M5, S11.6's dust: prompts and seeds\n\nVerbatim, in the order queued (scratch/m5_review/r68/dust68.py; the graph is scripts/m4_look.py's flux_graph).\n")
    r = LK.up(IN, "m5dust_6674.png", False)
    for arm, dn in (("ref", None), ("in", .88)):
        for seed in (138, 139): LK.take("m5dust", LK.flux_graph(PROMPT, seed, 1280, 720, refs=[r], init=r if dn else None, denoise=dn or 1., prefix=f"m5/dust_{arm}"), GEN / f"6674_{arm}_s{seed}.png", {"seed": seed, "prompt": PROMPT, "shot": "S11.6", "frame": 6674, "arm": arm, "denoise": dn, "refs": [str(IN.relative_to(ROOT))]}, False)
main()
