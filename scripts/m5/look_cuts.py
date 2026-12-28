"""M5: the photoreal look, cut by cut (human interventions 138: version D). Writes config/m5_look.json (look3.py's and look5.py's settings, used with M5_LOOK=config/m5_look.json) from the descriptions here: who the main couple
are is said once, so that they are the same two people in every cut; each cut adds what happens in it and who dances behind. Also, from the installed dance and cameras, where the hands and heads are in every frame of a cut
(renders/m5/look/pts/<cut>.json): the hands are let in later than the rest when a still is made, and the heads are what the movement check follows.
  .venv/bin/python scripts/m5/look_cuts.py"""
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
T = json.loads((ROOT / "config/m5_looktest3.json").read_text())
CAM = json.loads((ROOT / "config/m5_cameras.json").read_text())["shots"]
AN = json.loads((ROOT / "config/m5_animatic.json").read_text())
OUT = "renders/m5/look"

DIM = ("The hall is dim, as it is while people dance at night: the only light is the bulbs of the arch, the strings of small bulbs and a few wall lamps, deep amber. It falls off quickly; the edges of the room and the shadowed "
       "sides of people sink into brown darkness, faces are half lit, a soft sheen lies on the floor under the lamps. Shot on fast film at the lamps' own light, nothing added.")
FLOOR = "The floor is an old maple dance floor of narrow boards laid tight against each other, honey-brown, dulled and finely scratched by years of dancing."
LEAD3 = ("a slim white man of about thirty with light skin, an ordinary, kind face and short dark curly hair, in a black suit of dull, matte wool, its jacket and trousers of the same black cloth, a white shirt and a dark "
         "striped tie")
WHITE = "The same white woman with fair skin from first to last. "
CLOTH = (WHITE + "Their clothes are ordinary worn cloth that creases at the elbows and waist and shifts as they move; her very long dark-brown hair falls loose down her back to her waist, single strands lifting.")
OPEN = "his hands sideways with both thumbs straight up and clear of hers, her fingers hooked lightly over his, nobody gripping"
CROWD = "other couples dance the same dance, ordinary men and women of many ages in everyday clothes, each with their own skin tone from first to last"
GREEN = "a Black woman of about fifty-five with dark brown skin and short dark hair in a dark green shirt, dancing with a Black woman with dark brown skin and tied-back hair in a mauve top and plain mauve trousers"
STRIPE = "a man in a black-and-white striped shirt and khaki trousers seen from behind"
ARCH = "a bulb-lit arch round a stage with a blank cream screen"
NEG = T["shots"]["PUSH6"]["negative_add"] + ", jewellery, beard, stubble, glasses, bare back, bare chest, topless, skin-coloured top, satin jacket, leather jacket, shiny jacket, teal jacket, helmet hair, smooth seamless clothing, photographer, camera"

# stills: which frames; windows: the first frames of the 17 the image model makes at once; fix: outlines (1280 x 720) taken from our own render in a still; seeds: {frame: seed} where another than the usual was better
CUTS = {
    "S2.1": {"calm": [{"frames": [463, 469], "box": [1090, 380, 1270, 560], "over": 3}], "stills": [401, 465, 513], "windows": [401, 457, 505], "fix": {"513": [[[848, 385], [856, 355], [875, 340], [900, 342], [905, 352], [915, 362], [932, 372], [928, 392], [922, 408], [905, 418], [880, 422], [862, 412], [852, 400]]]}, "prompt": f"A steady mid-shot from the waist up, the camera tracking slowly sideways, of a West Coast Swing couple in {{look}}. {DIM} On the left at first "
             f"{LEAD3}; on the right {{follow}}, facing him. {CLOTH} He holds out his hand and she lays hers in it; he raises it and she walks past him and turns once under his raised arm, her hair swinging, and faces him again from "
             f"the left side; then they hold hands at waist height, {OPEN}. Behind them {CROWD}: {GREEN}; on the left a man in a grey jacket; on the right a man in a pale blue shirt with a woman in a pale green top. Behind the "
             f"dancers {ARCH}, dark red walls, strings of warm bulbs."},
    "S2.2": {"stills": [521, 585], "windows": [521, 577], "prompt": f"A steady mid-shot, the camera tracking slowly sideways, of a West Coast Swing couple in {{look}}. {DIM} {FLOOR} On the left {{follow}}, facing right. Facing "
             f"her {LEAD3}. {CLOTH} Their hands are joined at waist height, {OPEN}; he steps back and she comes in toward him, their palms press together for a moment and she is sent back. Behind them {CROWD}: {GREEN}; at the far left "
             f"a man in a grey shirt and long khaki trousers; on the right {STRIPE}, a Black man with dark brown skin in a plum shirt, a woman with a straight black chin-length bob in a yellow striped shirt and blue jeans. {ARCH[:1].upper() + ARCH[1:]}."},
    "S2.3": {"stills": [620, 692], "windows": [620, 684], "prompt": f"A close shot from the waist up, the camera turning slowly with her, of a woman dancing West Coast Swing in {{look}}. {DIM} In the middle {{follow}}, seen from her "
             f"front left, her face turned to the right; an ordinary, lived-in face, content, a small smile to herself. {CLOTH} Her hand rests in the hand of her partner at the right edge, {LEAD3}, his arm in the black sleeve reaching in, "
             f"{OPEN}; then he comes into view on the right as she passes in front of him. Behind them {CROWD}: a woman of about forty with short dark hair in a charcoal shirt with thin stripes with a man in a dark olive-green shirt, a "
             f"grey-haired woman in a mauve striped blouse, a man in a dark jacket, people sitting at a table by the wall. Above them a gilded plaster balcony with round bulbs, dark red drapes on the wall, wall lamps, strings of warm bulbs."},
    "S2.5": {"stills": [780, 829, 877], "windows": [780, 821, 868], "prompt": f"A close shot, long lens, very shallow focus, of a West Coast Swing couple in {{look}}. {DIM} On the left, in profile, {LEAD3}; {{follow}} comes in close to him, "
             f"her face beside his, her hand laid on his shoulder, and he murmurs something in her ear; they turn slowly together, his profile in front of her. Real faces, half lit from the side: pores, fine lines, soft shadows under "
             f"the cheekbones, eyes wet and alive. {CLOTH} Far out of focus behind them {CROWD}: a Black woman with short dark hair in a dark green shirt and others in mauve and brown; a bright line of bulbs and a blank cream screen, "
             f"both blurred."},
    "S2.7": {"seeds": {"939": 138, "1011": 138}, "stills": [939, 1011], "windows": [939, 1003], "prompt": f"A steady mid-shot, the camera tracking slowly sideways, of a West Coast Swing couple in {{look}}. {DIM} {FLOOR} On the left {LEAD3}, facing right; on the right "
             f"{{follow}}, facing him. {CLOTH} He holds one of her hands, thumbs clear, palm to palm; he lifts it high and she turns once under his raised arm, her free hand open at her waist. Behind them {CROWD}: {GREEN}; on the right a "
             f"Black man with dark brown skin in a plum shirt and khaki trousers, a woman in a yellow-green striped shirt and jeans. Behind the dancers a dark stage with a blank cream screen between two lines of bulbs, a dark red wall "
             f"with a wall lamp."},
    "S2.8": {"seeds": {"1019": 138, "1075": 138}, "stills": [1019, 1075], "windows": [1019, 1061], "prompt": f"A steady mid-shot, the camera tracking slowly sideways, of a West Coast Swing couple in {{look}}. {DIM} {FLOOR} On the left {LEAD3}, facing right; on the "
             f"right {{follow}}, who comes out of a turn under his raised arm and faces him. {CLOTH} Both are laughing, easy with each other. Then their hands come down and part, open. Behind them {CROWD}: {GREEN}; on the right {STRIPE} "
             f"with a Black woman with long dark hair in a beige top and blue jeans; a Black man with dark brown skin in a plum shirt. Behind the dancers a dark stage with a blank cream screen, a line of bulbs, a dark red wall with wall lamps."},
    "S2.4": {"stills": [700], "windows": [700], "scene": "scratch/m5_review/r56/look56_over.json", "prompt": f"A still shot from high above, straight down on the dance floor of {{look}}. {DIM} {FLOOR} Couples dance West Coast Swing, each couple along its own "
             f"straight line, seen from above: the tops of their heads, shoulders, arms, joined hands and shoes, their long soft shadows on the boards. In the middle {{follow}} with {LEAD3}. Around them ordinary men and women of many "
             f"ages in everyday clothes, each with their own skin tone and their own hair from first to last, many of them Black with dark brown skin: green, mauve, striped, black, white and pale yellow shirts, jeans, khaki and dark "
             f"trousers."},
    "S1.4": {"wear": "none", "stills": [322], "windows": [322], "fix": {"322": [[[556, 432], [566, 428], [576, 408], [590, 395], [600, 398], [611, 418], [628, 424], [631, 446], [628, 522], [556, 522]]]}, "prompt": f"A still wide shot at eye level from the corner of {{look}}, the dance floor full of couples dancing West Coast Swing. {DIM} In front, on "
             f"a worn dark red carpet, an old camcorder on a tripod with a small red light. To its left, at a round table with a red cloth, a man in a dark cardigan and a grown woman in a striped blouse and skirt, seen from behind, "
             f"sitting; a tall Black man of about sixty with short grey hair in a dark striped shirt and green trousers stands and watches. On the floor a Black man in a plum shirt and khaki trousers dances with a Black woman in a "
             f"striped shirt and dark trousers; to the right a woman with very long straight black hair in a pale yellow long-sleeved top and grey trousers dances with a Black man in a green striped shirt, jeans and white trainers; at the "
             f"right edge a woman with a long dark braid in a dark striped blouse, a black skirt and ankle boots. Behind them the whole floor is full of couples, ordinary men and women of many ages, each with their own skin tone. A gilded "
             f"plaster balcony with round bulbs runs round the hall, dark red drapes, wall lamps, strings of small bulbs.", "negative": ", child, children, small person"},
}


def dance():
    rd = ROOT / AN["class_replay"]["replay_dir"]
    return [np.load(rd / "_".join(AN["spans"][w]["class"]) / "joints.npz", allow_pickle=True) for w in AN["class_replay"]["windows"]]


def points(s, Z):
    z = np.load(ROOT / CAM[s]["path"], allow_pickle=True)
    s_, sw = float(z["lens"]), float(z["sensor_width"])
    H, E, main = {}, {}, CAM[s]["main_couple"]

    def pj(M, P):
        q = np.linalg.inv(M) @ np.append(P, 1.0)
        k = s_ / (sw / 2)
        return (q[0] / -q[2] * k + 1) * 640, (1 - q[1] / -q[2] * k * 16 / 9) * 360, -q[2]
    for f, t, M in zip(z["frames"], z["rig_frames"], np.asarray(z["matrix_world"], float)):
        w = next((w for w in Z if w["frames"][0] <= round(float(t)) <= w["frames"][-1]), None)
        if w is None:
            continue
        i = int(np.where(w["frames"] == round(float(t)))[0][0])
        H[int(f)] = []
        for n in main:
            k = np.asarray(w["kp_" + n][i], float)
            for o in (24, 45):
                c = k[o:o + 21].mean(0)
                x, y, d = pj(M, c)
                if d > .1:
                    H[int(f)].append([round(x, 1), round(y, 1), round(abs(pj(M, c + [0, 0, .11])[1] - y), 1)])
            x, y, _ = pj(M, k[0])
            x1, y1, _ = pj(M, k[1])
            E.setdefault(n, {})[int(f)] = [round(v, 1) for v in (x1, y1, x, 2 * y - (y1 + y) / 2)]
    return {"hands": H, "heads": E}


if __name__ == "__main__":
    Z = dance()
    (ROOT / OUT / "pts").mkdir(parents=True, exist_ok=True)
    shots = {}
    for s, c in CUTS.items():
        p = points(s, Z)
        a, b = CAM[s]["ltx_window"]
        for f in range(a, b + 1):                                              # (the spare frames after the cut)
            for q in (p["hands"], *p["heads"].values()):
                if f not in q:
                    q[f] = q[max(k for k in q if k < f)]
        (ROOT / OUT / f"pts/{s}.json").write_text(json.dumps(p))
        shots[s] = {"frames": [a, b], "cut": CAM[s]["frames"], "year": "2015", "held_people": CAM[s]["main_couple"], "keep_objects": [], "prompt": c["prompt"], "frames_from": f"{OUT}/layout/{s}", "windows": c["windows"],
                    "stills": ["first", *map(str, c["stills"][1:])], "hold_points": f"{OUT}/pts/{s}.json", "negative_add": NEG + c.get("negative", ""), **{k: c[k] for k in ("wear", "fix", "seeds", "mood", "scene", "calm") if k in c}}
    C = {"_doc": "The photoreal look of the video (human interventions 138, decisions 257). Written by scripts/m5/look_cuts.py: change it there. Used by look3.py and look5.py with M5_LOOK=config/m5_look.json.",
         "out": OUT, "gen": "assets/gen/m5/look", "prompts": "log/prompts/m5_look.md",
         "arms": {"st": T["arms"]["vg90s7"], "d": {"model": "l2r", "layout": "gray", "stills": ["first"], "look": "{s}_set", "layout_from": f"{OUT}/dark"}},
         **{k: T[k] for k in ("vace", "wan", "ltx", "photo", "negative", "looks", "people")}, "shots": shots}
    (ROOT / "config/m5_look.json").write_text(json.dumps(C, indent=1, ensure_ascii=False) + "\n")
    print("LOOK_CUTS", {s: v["frames"] for s, v in shots.items()})
