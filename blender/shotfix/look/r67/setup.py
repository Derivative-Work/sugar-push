"""setup.py: S10.6's hand as a cut of the look (its guide from hand.py, laid on the bridge's plain wall colour), with a config of its own: scratch/m5_review/r67/look67.json"""
import json, sys
from pathlib import Path
import cv2, numpy as np
R = Path("/home/antiai-aiclub/Projects/sugar-push"); C = json.loads((R / "config/m5_look.json").read_text()); s = "S10.6b"; a, b = 6209, 6269
o = R / f"renders/m5/look/render/{s}/codex/{s}"; W = np.array([34, 25, 29], np.float32)                                # theme.ts bridgeWall #1d1922
if not o.exists():
    o.mkdir(parents=True)
    for f in range(a, b + 1):
        q = cv2.imread(str(R / f"renders/m5/look67/hand_bare/rgba/{f - a:04d}.png"), -1).astype(np.float32); k = q[..., 3:] / 255
        cv2.imwrite(str(o / f"{f}.png"), np.clip(q[..., :3] * k + W * (1 - k) + .5, 0, 255).astype(np.uint8))
hand = ("a plain dark black wool suit sleeve with a narrow white shirt cuff, and his bare right hand: ordinary skin with fine lines, knuckles, veins, and short plain nails, no ring")
S = {"frames": [a, a + 64], "cut": [a, b], "end": b, "year": "2026", "held_people": [], "keep_objects": [], "frames_from": f"renders/m5/look/layout/{s}", "windows": [a, a + 16, a + 44], "stills": ["first", str(a + 16), str(a + 44)], "hold_points": f"renders/m5/look/pts/{s}.json",
     "installed_from": str(o.relative_to(R)), "arms": {str(a): "sf", str(a + 16): "sf", str(a + 44): "sf"},
     "prompt": f"A close, locked-off shot against a plain, empty, dark plum-grey backdrop, evenly dark, nothing else in the picture. A white man's right arm reaches in from the left edge at waist height: {hand}. The hand comes in thumb up, slows, and turns palm up, open, held out as an invitation to dance; the fingers once draw in a little, calling, and open again. Warm amber lamp light from above on the skin and the cloth, a thin cold rim from behind. Unhurried, sure of himself. No face, no second person.",
     "negative_add": ", second hand, two hands, extra fingers, fused fingers, claws, long nails, nail polish, wound, cut, scar, blood, bruise, ring, jewellery, bracelet, watch, bright background, room, furniture, floor, face, handshake, fist, tattoo, glove, dirt"}
(R / f"renders/m5/look/pts/{s}.json").write_text(json.dumps({"hands": {f: [] for f in range(a, a + 65)}, "heads": {}}))
C["arms"]["s3"] = {**C["arms"]["sf"], "strength": .32, "sigma": .97}
C["shots"] = {s: S}; (R / "scratch/m5_review/r67/look67.json").write_text(json.dumps(C, indent=1, ensure_ascii=False) + "\n"); print("SETUP", s, S["frames"])
