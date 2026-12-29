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
LEAD2 = ("a white man of about forty-five with light skin, short straight brown hair and an ordinary, slightly tired face with fine lines round the eyes, in a dark charcoal business suit of dull, matte wool: a "
         "tailored jacket with lapels and a vent at the back, and trousers of the same cloth, a white shirt and a dark grey-green striped tie")
HAIR = "her very long dark-brown hair loose down her back to her waist"
PEOPLE = "ordinary men and women of many ages in everyday clothes, each with their own face, hair and skin tone from first to last, many of them Black with dark brown skin"
CLOTH = (WHITE + "Their clothes are ordinary worn cloth that creases at the elbows and waist and shifts as they move; her very long dark-brown hair falls loose down her back to her waist, single strands lifting.")
OPEN = "his hands sideways with both thumbs straight up and clear of hers, her fingers hooked lightly over his, nobody gripping"
CROWD = "other couples dance the same dance, ordinary men and women of many ages in everyday clothes, each with their own skin tone from first to last"
GREEN = "a Black woman of about fifty-five with dark brown skin and short dark hair in a dark green shirt, dancing with a Black woman with dark brown skin and tied-back hair in a mauve top and plain mauve trousers"
STRIPE = "a man in a black-and-white striped shirt and khaki trousers seen from behind"
ARCH = "a bulb-lit arch round a stage with a blank cream screen"
# verse 2 (2019 to 2025): the hall some years on; what an early AI model gets wrong begins here, on purpose and gently (human interventions 124, 137; the brief's table for S5: the stranger half transparent, hands that start to fuse)
DIM19 = ("The hall is dim, as it is while people dance at night, and it has aged: a few wall lamps, most of them amber, a few with new cold white bulbs. The light falls off quickly; the edges of the room and the shadowed sides of "
         "people sink into brown darkness, faces are half lit. Shot on fast film at the lamps' own light, nothing added.")
MAN = ("a slim man with a shaved head and very pale skin, in a plain pale grey cotton shirt and plain pale grey trousers that crease at the elbows and the waist; his face is calm, vague and unfinished, smooth, as if nobody "
       "had got round to the eyes and the mouth")
DOORW = "a Black woman of about forty with dark brown skin and a ponytail, in a cream cotton blouse with thin dark red stripes all over, body and sleeves alike, and blue jeans"
COAT = ("a long old double-breasted overcoat of heavy, faded grey-green wool with dark buttons, its collar fallen open, hanging empty and limp by its loop from a brass hook of a dark wooden coat stand, pale dust on its shoulders, a white envelope sticking out of its pocket; a black coat hangs behind it")
SHE = WHITE + "Her clothes are ordinary worn cotton that creases at the elbows and the waist; her very long dark-brown hair falls loose down her back to her waist, single strands lifting."
LOOK19 = "a faded old ballroom upstairs in a city building at night, a few years on, a worn wooden dance floor, plum walls, a gilded plaster balcony, amber wall lamps and a few new cold white bulbs"
DOORARGS = "--coatfix scratch/m5_review/r57/coat.json:door --coat scratch/codex/look55/coat_v2/coat_door.blend"                       # (Codex's coat: human interventions 142)
PASSES = "scratch/m5_review/r57/look57_stranger.json"
NEG = T["shots"]["PUSH6"]["negative_add"] + ", jewellery, beard, stubble, glasses, bare back, bare chest, topless, skin-coloured top, satin jacket, leather jacket, shiny jacket, teal jacket, helmet hair, smooth seamless clothing, photographer, camera, cardigan, pullover, knitwear, coloured light spots, disco lights, paint stains, dirty jeans"

# stills: which frames; windows: the first frames of the 17 the image model makes at once; fix: outlines (1280 x 720) taken from our own render in a still; seeds: {frame: seed} where another than the usual was better
CUTS = {
    "S2.1": {"calm": [{"frames": [463, 469], "box": [1090, 380, 1270, 560], "over": 3}], "stills": [401, 465, 513], "windows": [401, 457, 505], "fix": {"513": [[[848, 385], [856, 355], [875, 340], [900, 342], [905, 352], [915, 362], [932, 372], [928, 392], [922, 408], [905, 418], [880, 422], [862, 412], [852, 400]]]}, "prompt": f"A steady mid-shot from the waist up, the camera tracking slowly sideways, of a West Coast Swing couple in {{look}}. {DIM} On the left at first "
             f"{LEAD3}; on the right {{follow}}, facing him. {CLOTH} He holds out his hand and she lays hers in it; he raises it and she walks past him and turns once under his raised arm, her hair swinging, and faces him again from "
             f"the left side; then they hold hands at waist height, {OPEN}. Behind them {CROWD}: {GREEN}; on the left a man in a grey jacket; on the right a man in a pale blue shirt with a woman in a pale green top. Behind the "
             f"dancers {ARCH}, dark red walls, strings of warm bulbs."},
    "S2.2": {"patch": [{"at": {"543": [436, 545], "545": [452, 542], "550": [497, 532], "555": [531, 540], "560": [562, 547], "565": [595, 560]}, "rx": 24, "ry": 24, "soft": 1.0, "fade": 2}], "stills": [521, 585], "windows": [521, 577], "prompt": f"A steady mid-shot, the camera tracking slowly sideways, of a West Coast Swing couple in {{look}}. {DIM} {FLOOR} On the left {{follow}}, facing right. Facing "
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
    "S2.7": {"patch": [{"at": {"990": [1125, 668], "994": [1112, 668], "997": [1138, 668], "1000": [1114, 668], "1004": [1090, 664], "1008": [1056, 662]}, "rx": 78, "ry": 34, "soft": 2.5}], "seeds": {"939": 138, "1011": 138}, "stills": [939, 1011], "windows": [939, 1003], "prompt": f"A steady mid-shot, the camera tracking slowly sideways, of a West Coast Swing couple in {{look}}. {DIM} {FLOOR} On the left {LEAD3}, facing right; on the right "
             f"{{follow}}, facing him. {CLOTH} He holds one of her hands, thumbs clear, palm to palm; he lifts it high and she turns once under his raised arm, her free hand open at her waist. Behind them {CROWD}: {GREEN}; on the right a "
             f"Black man with dark brown skin in a plum shirt and khaki trousers, a woman in a yellow-green striped shirt and jeans. Behind the dancers a dark stage with a blank cream screen between two lines of bulbs, a dark red wall "
             f"with a wall lamp."},
    "S2.8": {"patch": [{"at": {"1047": [1080, 238], "1050": [1088, 282], "1053": [1045, 362]}, "rx": 82, "ry": 66, "soft": 1.0, "fade": 1}], "seeds": {"1019": 138, "1075": 138}, "stills": [1019, 1075], "windows": [1019, 1061], "prompt": f"A steady mid-shot, the camera tracking slowly sideways, of a West Coast Swing couple in {{look}}. {DIM} {FLOOR} On the left {LEAD3}, facing right; on the "
             f"right {{follow}}, who comes out of a turn under his raised arm and faces him. {CLOTH} Both are laughing, easy with each other. Then their hands come down and part, open. Behind them {CROWD}: {GREEN}; on the right {STRIPE} "
             f"with a Black woman with long dark hair in a beige top and blue jeans; a Black man with dark brown skin in a plum shirt. Behind the dancers a dark stage with a blank cream screen, a line of bulbs, a dark red wall with wall lamps."},
    "S2.4": {"fix": {"700": [[[560, 300], [590, 286], [640, 288], [655, 315], [642, 345], [628, 354], [636, 374], [652, 384], [656, 400], [622, 417], [585, 420], [558, 402], [554, 370], [548, 338]], {"poly": [[772, 548], [842, 548], [842, 632], [772, 632]], "shift": [-78, 0]}]}, "mood": ["--tint", "420"], "stills": [700], "windows": [700], "prompt": f"A still shot from high above, straight down on the dance floor of {{look}}. {DIM} {FLOOR} Couples dance West Coast Swing, each couple along its own "
             f"straight line, seen from above: the tops of their heads, shoulders, arms, joined hands and shoes, their long soft shadows on the boards. In the middle {{follow}} with {LEAD3}. Around them ordinary men and women of many "
             f"ages in everyday clothes, each with their own skin tone and their own hair from first to last, many of them Black with dark brown skin: green, mauve, striped, black, white and pale yellow shirts, jeans, khaki and dark "
             f"trousers."},
    "S1.4": {"patch": [{"at": {"322": [1513, 71], "400": [1513, 71]}, "rx": 37, "ry": 47}], "wear": "none", "stills": [322], "windows": [322], "fix": {"322": [[[556, 432], [566, 428], [576, 408], [590, 395], [600, 398], [611, 418], [628, 424], [631, 446], [628, 522], [556, 522]]]}, "prompt": f"A still wide shot at eye level from the corner of {{look}}, the dance floor full of couples dancing West Coast Swing. {DIM} In front, on "
             f"a worn dark red carpet, an old camcorder on a tripod with a small red light. To its left, at a round table with a red cloth, a man in a dark cardigan and a grown woman in a striped blouse and skirt, seen from behind, "
             f"sitting; a tall Black man of about sixty with short grey hair in a dark striped shirt and green trousers stands and watches. On the floor a Black man in a plum shirt and khaki trousers dances with a Black woman in a "
             f"striped shirt and dark trousers; to the right a woman with very long straight black hair in a pale yellow long-sleeved top and grey trousers dances with a Black man in a green striped shirt, jeans and white trainers; at the "
             f"right edge a woman with a long dark braid in a dark striped blouse, a black skirt and ankle boots. Behind them the whole floor is full of couples, ordinary men and women of many ages, each with their own skin tone. A gilded "
             f"plaster balcony with round bulbs runs round the hall, dark red drapes, wall lamps, strings of small bulbs.", "negative": ", child, children, small person"},
    "S3.1": {"wear": "r1", "stills": [1078], "windows": [1078], "prompt": f"A wide shot from a low balcony over the whole dance floor of {{look}}, the camera turning slowly to the right. {DIM} {FLOOR} It is a class: some sixty couples, {PEOPLE}, "
             f"stand and walk in lines all over the floor, and the women move on down the line to the next man. In front on the right, seen from behind, the teacher, a woman with a short grey-brown bob in a grey trouser suit, holds one hand "
             f"high with the palm open and lowers it. On the left in front a man in a black shirt with thin stripes holds hands with a Black woman with long dark hair in a grey top. Pools of light on the boards in the middle of the hall. All "
             f"round, a gilded plaster balcony with round bulbs, wall lamps, strings of small bulbs overhead, a bar with bottles far at the back.", "negative": ", child, children"},
    "S3.2": {"wear": "r1", "stills": [1163, 1230, 1290], "windows": [1163, 1222, 1282], "prompt": f"A close shot from the waist up, long lens, shallow focus, the camera tracking slowly sideways, of a West Coast Swing couple in {{look}}. {DIM} On "
             f"the left, in profile, his head cut by the top of the frame at first, {LEAD2}; on the right {{follow}}, facing him, {HAIR}. {CLOTH} She comes to him from the partner before; he takes her hand, raises it high and she turns once under "
             f"his raised arm, her free hand open at her waist, and faces him again; he holds her hand lightly, {OPEN}. Out of focus behind them another man in a dark suit with short dark hair stands and dances, and {CROWD}, among them a Black "
             f"woman with tied-back hair in a mauve top. A bright line of bulbs, a blank cream screen and a dark red wall, all blurred."},
    "S3.2a": {"wear": "r1", "seeds": {"1350": 138}, "stills": [1297, 1350], "windows": [1297, 1342], "prompt": f"A mid-shot with a long lens, the camera turning slowly along a line of dancers in {{look}}. {DIM} {FLOOR} West Coast Swing couples stand one behind the other "
              f"down the hall and the women pass on to the next man: {PEOPLE}. In front, large and out of focus, a woman with long straight dark hair in a dark plum sports top, and a Black woman with dark hair in a braid in a mauve T-shirt; "
              f"behind them a Black man with short grey hair in a green-and-white striped shirt and pale trousers, several men in dark suits, and {{follow}}, {HAIR}; at the right edge a Black man with very short hair in a white T-shirt. "
              f"Behind the dancers a dark stage with a blank cream screen, a line of bulbs, a dark red wall."},
    "S3.2b": {"wear": "r1", "stills": [1377], "windows": [1377], "prompt": f"A still wide shot at eye level into {{look}}, the dance floor full of couples dancing West Coast Swing. {DIM} {PEOPLE[:1].upper() + PEOPLE[1:]}, every couple taking hands at the "
              f"same moment. In front on the left a tall Black man with short black hair in a lilac shirt with a Black woman with a ponytail, seen from behind, in a beige top; a woman in a striped blouse and a black skirt with a man in a brown "
              f"shirt; in the middle, large, a young East Asian man with short black hair in a cream T-shirt and a Black woman with short hair in a dark striped shirt; on the right a man in a pale green tracksuit top with a white stripe. At "
              f"the back {ARCH}, gilded balconies with bulbs on both sides, strings of warm bulbs, dark red drapes.", "negative": ", child, children"},
    "S4.1": {"keep_sign": True, "wear": "c1", "frames": [1436, 1476], "cut": [1436, 1473], "hold": 1473, "stills": [1436], "windows": [1436], "prompt": f"A full-length wide shot, the camera tracking slowly sideways, of a West Coast Swing couple in {{look}}. {DIM} "
             f"{FLOOR} In the middle, against a bright pool of light on the boards, so that both are nearly silhouettes: on the left {LEAD2}, in brown leather shoes; on the right, facing him, {{follow}}, {HAIR}, in flat dark trainers. They hold both "
             f"hands at waist height, {OPEN}; he steps straight back and she comes in toward him. Round them {CROWD}: a man in a green-and-black striped shirt, a tall Black man in a dark brown shirt, a man in a pink long-sleeved sports top, a "
             f"Black man in a pale yellow-green T-shirt and jeans. At the back a dark wall with wall lamps, a small red EXIT sign, shelves of bottles behind a bar, people at tables."},
    "S4.2": {"wear": "c1", "stills": [1516, 1564], "windows": [1516, 1556], "prompt": f"A very close shot of the joined hands of a West Coast Swing couple at waist height in {{look}}, long lens, very shallow focus, no faces in the picture. {DIM} On "
             f"the left the forearms, waist and hands of a white woman with light skin in a navy long-sleeved cotton shirt with buttoned cuffs and blue jeans; on the right the forearms and hands of a white man with light skin in a dark charcoal "
             f"wool jacket with a white shirt cuff. His hands are sideways, thumbs straight up and clear; her fingers lie lightly over his; then their palms and fingers push softly against each other and let go. Nobody grips. Real skin: pores, "
             f"fine creases at the knuckles, short plain nails, faint veins. Far out of focus behind them other couples dance before a cream screen.", "negative": ", extra fingers, missing fingers, long nails, nail polish, rings, bruises, red marks"},
    "S4.3": {"speck": [{"at": {"1625": [285, 425], "1628": [245, 468], "1631": [205, 493], "1634": [205, 512], "1638": [208, 517], "1642": [218, 515], "1645": [248, 515], "1648": [280, 505]}, "r": 46, "over": 14, "most": 2600}], "wear": "c1", "stills": [1596, 1652], "windows": [1596, 1644], "prompt": f"A low close shot at floor level of two dancers' feet and lower legs in {{look}}, the camera tracking slowly sideways, no faces in the picture. {DIM} {FLOOR} On "
             f"the left a man's legs in dark charcoal wool trousers with brown leather lace-up shoes; on the right a woman's legs in dark blue jeans with flat dark-blue canvas trainers with flat soles. He steps back, she steps in, small quick "
             f"steps, weight rolling through the feet. Pools of warm light and long shadows on the worn boards. Out of focus behind them other dancers' legs and shoes, red chairs and people sitting at tables.", "negative": ", heels, high heels, bare feet, patches on trousers, torn trousers"},
    "S4.4": {"mood": ["--tint", "420", "--own-lamps"], "fix": {"1676": [[[540, 322], [726, 322], [726, 402], [540, 402]]]}, "wear": "c1", "stills": [1676], "windows": [1676], "prompt": f"A still shot from high above, straight down on the dance floor of {{look}}. {DIM} {FLOOR} Couples dance West Coast Swing, seen "
             f"from above: the tops of their heads, shoulders, arms, joined hands and shoes, long soft shadows on the boards. In the middle one couple dances along a thin straight line of pale blue-white light that lies on the boards: "
             f"{LEAD2}, and {{follow}}. Around them {PEOPLE}."},
    "S4.5": {"wear": "c1", "seeds": {"1756": 138, "1764": 138, "1812": 138}, "stills": [1756, 1764, 1812], "windows": [1756, 1804], "keep_sign": True, "prompt": f"A still mid-shot at eye level in a corner of {{look}}. {DIM} {FLOOR} In front on the left {LEAD2}, facing us, holds the hand of {{follow}}; she "
             f"turns once under his raised arm, {HAIR}, and then stands with her back to us, looking away from him toward the door. {CLOTH} Behind them {CROWD}: a Black woman in a dark jacket with a tall Black man in a striped cardigan; a man in a "
             f"brown shirt with a Black woman with a long braid in a mauve sports top; at the right edge a man in a pink long-sleeved sports top. At the back a brown door with a small red EXIT sign over it, a pale green coat on a stand, wall "
             f"lamps, people at tables; above, a gilded plaster balcony with round bulbs, strings of small bulbs."},
    "S4.6": {"mood": ["--grain", "0.001"], "wear": "c1", "seeds": {"1836": 138, "1892": 138}, "stills": [1836, 1892], "windows": [1836, 1884], "prompt": f"A steady mid-shot, the camera tracking slowly sideways, of a West Coast Swing couple in {{look}}. {DIM} {FLOOR} In the middle, seen from behind, {LEAD2}; "
             f"facing him, her face toward us over his shoulder, {{follow}}, {HAIR}. {CLOTH} They hold both hands at waist height, {OPEN}; they come together, their palms press for a moment, and she is sent back. Behind them {CROWD}: at the left "
             f"edge a tall Black man in a striped cardigan and brown trousers; a man in a pink sports top, a Black man in a green striped shirt, a man in a mint-green shirt, at the right edge a Black man in a pale yellow-green T-shirt and jeans. "
             f"At the back a bar with shelves of bottles, red chairs, dark red drapes, wall lamps."},
    "S4.6a": {"wear": "none", "stills": [1916], "windows": [1916], "prompt": f"A shot from a balcony down onto the dance floor of {{look}}, the camera turning slowly. {DIM} {FLOOR} Close in front, a string of large glowing round bulbs runs across the "
              f"picture from the lower left to the upper right, with a soft glow round each; below it couples dance West Coast Swing on the old boards, seen from above: {PEOPLE}. Near us a man in a pink long-sleeved sports top dances with a "
              f"Black man in a green striped shirt; a Black person in a pale yellow-green T-shirt and jeans; a man in a dark striped shirt; others in white, green, grey and mauve. Across the lower left corner a dark balcony rail, out of focus.", "negative": ", child, children"},
    "S4.7": {"seeds": {"2016": 138, "2059": 138}, "wear": "c1t", "stills": [2016, 2059], "windows": [2016, 2051], "prompt": f"A still shot from a balcony down onto a few couples on the dance floor of {{look}}, long lens. {DIM} {FLOOR} Low in the middle {LEAD2} holds {{follow}} close, "
             f"{HAIR}; his face is by her ear, he says something to her, and they turn slowly together. {CLOTH} Around them {CROWD}: a Black man with very short hair in a pale yellow-green T-shirt and jeans, seen from behind; a Black woman with a "
             f"ponytail in a mauve top and mauve trousers, held by a partner in a dark suit at the right edge; others seen only from the waist down."},
    "S4.7a": {"wear": "none", "stills": [2076], "windows": [2076], "prompt": f"A still wide shot from a balcony over the whole of {{look}}. {DIM} The dance floor full of couples dancing West Coast Swing, all in the same slow push and pull, seen from "
              f"above and far off: {PEOPLE}, in pink, green, white, black, grey and striped shirts, jeans and dark trousers. Two strings of glowing bulbs hang across the picture with a soft haze round them. At the back on the left {ARCH}; a "
              f"gilded plaster balcony with round bulbs on both sides; pools of light and thin haze over the old boards.", "negative": ", child, children"},
    "S4.7b": {"wear": "c1t", "stills": [2197, 2265], "windows": [2197, 2257], "prompt": f"A still shot from a balcony down onto a few couples on the dance floor of {{look}}, long lens. {DIM} {FLOOR} On the right, low, {LEAD2} holds {{follow}} close, "
              f"{HAIR}; his face is by her ear, he says something to her; they turn, and he is seen from behind while she looks past him. {CLOTH} Around them {CROWD}: on the left a tall Black man with short black hair in a black-and-white striped "
              f"shirt and brown trousers with a Black woman with a braid in a dark jacket; a man in a pink sports top and jeans; a Black man in a pale yellow-green T-shirt and jeans at the right edge; others seen only from the waist down."},
    "S4.7c": {"wear": "none", "stills": [2317], "windows": [2317], "prompt": f"A still wide shot from a balcony into {{look}}. {DIM} Above, a coffered plaster ceiling with old fans and a small chandelier; large glowing bulbs on a string near us, more "
              f"strings behind. At the back {ARCH}; gilded balconies with bulbs on both sides. Low in the picture the dance floor full of couples dancing West Coast Swing, seen from above and far off: {PEOPLE}. Thin haze in the light.", "negative": ", child, children"},
    "S4.7d": {"source": "installed", "stills": [2026], "windows": [2026], "prompt": f"A still close shot of an old camcorder on a tripod in a dark corner of {{look}}, seen from the side, long lens, shallow focus. {DIM} Worn dark grey "
              f"plastic with scratches and dust, a carrying handle, a round lens in a rubber hood catching warm light, a small red light on its side, glowing. Behind it only darkness. No writing on it.", "negative": ", lettering, brand name, people"},
    "S5.1": {"year": "2019", "wear": "v2a", "scene": PASSES, "signs": True, "man": True, "him": {"arms": {"2397": "sf"}}, "lay": {"alpha": 0.55, "gain": 2.6}, "patch": [{"at": {"2399": [1322, 764], "2401": [1300, 762], "2403": [1270, 757], "2406": [1268, 752], "2409": [1276, 747], "2414": [1286, 745]}, "rx": 54, "ry": 46, "soft": 1.2, "fade": 2}], "mood": ["--grain", "0.002"], "stills": [2397, 2461], "windows": [2397, 2461], "prompt": f"A steady mid-shot, the camera tracking slowly sideways, of a West Coast Swing couple in {{look}}. {DIM19} {FLOOR} In the "
             f"middle {{follow}}, in profile, facing right; at the right edge, facing her, {LEAD2}. {SHE} They hold both hands at waist height, {OPEN}; both stand against the light, nearly silhouettes. Behind them {CROWD}: a Black man in a white "
             f"T-shirt and jeans with a white woman with long dark hair in a grey blouse; a Black woman with short dark hair in a dark jacket with a tall Black man in a dark green striped cardigan. At the back a plum-brown wall with wall "
             f"lamps, a brown door, red chairs, a gilded plaster balcony above."},
    "S5.2": {"year": "2019", "patch": [{"at": {"2533": [805, 560], "2535": [799, 560], "2537": [789, 560]}, "rx": 27, "ry": 760, "soft": 2.0}], "wear": "none", "scene": PASSES, "args": DOORARGS, "mood": ["--grain", "0.002"], "signs": True, "man": True, "arms": {"2478": "sf", "2526": "sf"}, "fix": {"2478": [{"poly": [[116, 112], [420, 122], [422, 268], [398, 276], [380, 330], [372, 440], [384, 480], [396, 560], [400, 640], [404, 716], [124, 716]], "from": "st_s139"}, {"poly": [[552, 300], [604, 298], [622, 322], [634, 360], [640, 540], [630, 572], [512, 572], [506, 540], [514, 400], [524, 330]], "from": "st_s139"}, {"poly": [[552, 300], [604, 298], [622, 322], [634, 360], [640, 540], [630, 572], [512, 572], [506, 540], [514, 400], [524, 330]], "hue": 0.85}], "2526": [{"poly": [[446, 424], [468, 404], [476, 352], [500, 338], [532, 346], [556, 410], [558, 505], [548, 592], [462, 592], [474, 500], [466, 472], [446, 462]], "from": "st_s139"}, {"poly": [[640, 317], [690, 317], [704, 345], [692, 400], [690, 562], [610, 562], [612, 400], [622, 350]], "hue": 0.85}]}, "stills": [2478, 2526], "windows": [2478, 2526], "prompt": f"A mid-shot at eye level, the camera turning slowly, of a corner by the exit of {{look}}. {DIM19} "
             f"A dark brown panelled door in a heavy frame with a brass handle and a brass plate at its foot, a small black sign on it. In front of the door stands {DOORW}, arms folded; then she turns and walks out through the door. Next to the "
             f"door {COAT}. {{follow}}, seen from behind, walks up to the coat, {HAIR}. {SHE} The wall is old plaster painted plum, uneven, scuffed, stained and rubbed bare in places, hairline cracks, one brass wall lamp throwing a pool of amber light; a worn checked plum carpet, trodden flat."},
    "S5.3": {"year": "2019", "seeds": {"2538": 138, "2562": 138}, "fix": {"2538": [{"poly": [[290, 368], [400, 352], [470, 390], [530, 590], [522, 640], [482, 690], [300, 690], [250, 590], [262, 470]], "hue": 0.9}], "2562": [{"poly": [[0, 312], [70, 306], [140, 330], [248, 470], [215, 580], [175, 640], [0, 645]], "hue": 0.9}]}, "negative": ", nail polish, long nails, red fingertips, belt buckle, gold ornament, coat hanger, clothes hanger, letterhead, stamps", "wear": "none", "scene": PASSES, "args": DOORARGS, "signs": True, "patch": [{"at": {"2541": [470, 462], "2545": [385, 442], "2548": [304, 446], "2551": [235, 446], "2556": [110, 446]}, "rx": 92, "ry": 98, "soft": 1.5, "fade": 2}], "man": True, "stills": [2538, 2562], "windows": [2538, 2562], "prompt": f"A close shot from slightly above, long lens, of a corner by the exit of {{look}}. {DIM19} In the middle "
             f"{COAT}. To the right of it {{follow}}, in profile, facing left, {HAIR}; she reaches up, takes the coat by its collar and lifts it off the hook, holding it in front of her. {SHE} On the left {DOORW}, seen from behind, walks away "
             f"through the open door. Plum-brown wall, a worn checked plum carpet."},
    "S5.4": {"year": "2019", "seeds": {"2578": 138, "2602": 138}, "negative": ", nail polish, long nails, red fingertips, belt buckle, gold ornament, coat hanger, clothes hanger, letterhead, stamps", "wear": "none", "scene": PASSES, "args": DOORARGS, "signs": True, "man": True, "stills": [2578, 2602], "windows": [2578, 2602], "prompt": f"A close shot, long lens, of a corner by the exit of {{look}}. {DIM19} In the middle, seen from behind, "
             f"{{follow}}, {HAIR}; she lifts {COAT}, and hangs it back on its hook, her hand at its collar; then she steps to the left. {SHE} On the left, through the open door, {DOORW}, seen from behind, walks away down a dim corridor; the "
             f"brown panelled door swings shut. A bare plum-brown wall."},
    "S5.5": {"year": "2019", "fix": {"2618": [{"poly": [[538, 310], [605, 310], [605, 415], [538, 415]], "hue": 0.9}]}, "wear": "none", "scene": PASSES, "args": DOORARGS, "signs": True, "man": True, "him": {"seeds": {"2618": 138, "2658": 138}}, "stills": [2618, 2658], "windows": [2618, 2650], "prompt": f"A close shot, long lens, shallow focus, of a woman at the exit door of {{look}}. {DIM19} {{follow}}, in "
             f"profile, facing left, {HAIR}, lays her right hand from above over the brass lever handle of a dark brown panelled door, her fingers closed loosely round the lever, in front of the door, and stands still; in her left hand, low, she holds a dark phone face down. An ordinary, tired face, eyes lowered. {SHE} Real "
             f"skin on her hands: pores, fine creases at the knuckles, short plain nails. Behind her an old grey-green wool overcoat and a black coat on a coat stand, red chairs, all out of focus; low in front on the right the blurred corner of a "
             f"small table with a dark green box."},
    "S5.6": {"year": "2019", "fix": {"2790": [{"poly": [[190, 590], [256, 590], [256, 692], [190, 692]], "hue": 0.9}], "2796": [{"poly": [[190, 590], [256, 590], [256, 692], [190, 692]], "hue": 0.9}]}, "wear": "none", "scene": PASSES, "args": DOORARGS, "signs": True, "man": True, "seeds": {"2698": 138, "2748": 138, "2790": 138, "2796": 138}, "him": {"stills": [2698, 2790]}, "stills": [2698, 2748, 2790, 2796], "windows": [2698, 2740, 2786], "prompt": f"A close shot, long lens, shallow focus, of a woman at the exit door of {{look}}. {DIM19} On the left "
             f"{{follow}}, in profile, facing left, {HAIR}, parted in the middle and tucked behind her ear, so that her ear, temple and single strands show, her right hand resting on the brass lever handle of the door, fingers closed loosely round it, a dark phone in her other hand; an ordinary, tired face; she listens, then lets go of the handle and turns round toward us. {SHE} Behind her a "
             f"dark wooden coat stand with brass hooks and a black coat. Out of focus behind them a Black man with very short hair in a mint-green T-shirt and khaki trousers and a woman with grey hair in a pink striped blouse walk past; "
             f"people sit at round tables on red chairs, a dark red drape, wall lamps, two of them cold white. Low in front the blurred corner of a small table with a dark green box.", "negative": ", hood, headscarf, veil, nun, shawl, cape, helmet hair"},
    "S5.7": {"year": "2019", "wear": "none", "scene": PASSES, "args": DOORARGS, "patch": [{"at": {"2798": [305, 568], "2815": [205, 590], "2830": [105, 610], "2845": [10, 630], "2858": [-70, 650]}, "rx": 130, "ry": 265, "soft": 1.0}], "signs": True, "man": True, "seeds": {"2798": 138, "2846": 138}, "stills": [2798, 2846], "windows": [2798, 2846], "prompt": f"A wide shot from slightly above, the camera turning slowly to the right, of {{look}}, seen from its exit. {DIM19} On the left "
             f"{{follow}}, {HAIR}, walks away from the door over a worn checked plum carpet toward the dance floor. {SHE} Behind her, by the door, a dark coat stand with a black coat and a long old grey-green wool overcoat, and a Black man with very short hair in a mint-green T-shirt and khaki trousers; people at round tables on red "
             f"chairs; a man in an olive T-shirt and khaki trousers stands at the edge of the floor, seen from behind. {FLOOR} Far off a dozen couples dance West Coast Swing: {PEOPLE}. Dark red drapes, wall lamps, some of them cold white, a "
             f"gilded plaster balcony above. Low in front a small dark table with a dark green box with a cream lid.", "negative": ", child, children, green skirt"},
    "S5.8": {"year": "2019", "wear": "v2b", "seeds": {"2859": 138, "2907": 138}, "stills": [2859, 2907], "windows": [2859, 2907], "prompt": f"A steady mid-shot, the camera tracking slowly sideways, of a West Coast Swing couple in {{look}}. {DIM19} {FLOOR} On the left, seen from behind at an angle, "
             f"{LEAD2}; on the right, facing him, {{follow}}, {HAIR}. {CLOTH} She has come back to him; they reach out and take each other's hands at waist height, {OPEN}, and where their fingers meet the skin runs softly together, whole "
             f"and smooth, with no line between his and hers. Behind them {CROWD}: a man in a dark suit with short dark hair, a woman in a mauve top; a man in a striped shirt with a Black woman with long dark hair in a brown top and jeans. "
             f"At the back tall windows with dark red drapes, wall lamps, one of them cold white, a brown door."},
    "S5.8a": {"year": "2019", "wear": "v2b", "version": "open", "mosh": {"hers": "renders/m5/look57/skin/S5.8a/hers/S5.8a", "his": "renders/m5/look57/skin/S5.8a/his/S5.8a", "tool": "pdrop", "args": ["--bands", "17", "--drop", "2923,2924,2925,2926,2927,2931,2932,2933,2934,2938,2939,2940,2941,2945,2946,2947,2952,2953,2954,2955,2960,2961,2962,2967,2968,2969", "--stray", "0.3", "--ec", "favor_inter", "--loose", "--thr", "4", "--clean", "2975"]}, "handkey": {"key": "renders/m5/look58/key", "still": "assets/gen/m5/handkey/2948_e58_s134.png", "frame": 2948, "rest": "renders/m5/look60/rest_open/all", "gain": 1.15, "broad": 20, "own": True, "skip": [[380, 513], [470, 512], [527, 507], [587, 460], [667, 413], [700, 397]]}, "lift": 9, "mood": ["--grain", "0.001"], "rings": "renders/m5/look58/rings/S5.8a", "arms": {"2919": "sf", "2952": "sf", "2978": "sf"}, "seeds": {"2952": 138}, "stills": [2919, 2952, 2978], "windows": [2919, 2940, 2970], "prompt": f"A very close shot of the joined hands of a West Coast Swing couple at waist height in {{look}}, macro lens, the hands in sharp focus, no faces in the "
              f"picture. {DIM19} On the left the forearms, waist and hands of a white woman with light skin in a navy long-sleeved cotton shirt with buttoned cuffs and blue jeans; on the right the forearms and hands of a white man with light "
              f"skin in a dark charcoal wool jacket with a white shirt cuff, his thumbs up and clear, a plain heavy gold signet ring on the index finger of his right hand. Where her hand lies on his, the two have grown together like the "
              f"trunks of two old trees: her knuckles and fingers run on into the back of his hand under one unbroken living skin, with the same pores, fine creases, tendons and veins crossing from one to the other; whole, healthy, calm "
              f"and strange. Then their hands draw apart. Sharp real skin: pores, fine hairs, creases at the knuckles, short plain nails. Far out of focus behind them other couples dance.", "negative": ", long nails, nail polish, bruises, red marks, raw skin, cuts, seam, stitches, blurry hands, smooth plastic skin, soft focus on the hands"},
    "S2.6": {"source": "installed", "seeds": {"879": 138}, "stills": [879], "windows": [879], "prompt": "A still photograph at night through a tall old window, looking straight across a narrow city street at the plain brick wall of an old "
             "apartment building with stone window sills. Amber light of a street lamp, from below and out of the picture, falls softly on the bricks and fades upward into darkness. Four of the flat, simple windows opposite are dark glass; "
             "three are lit evenly by a warm white lamp behind a plain pale blind that fills the whole window. Our own window pane is fogged by the warm air inside, soft and milky low down, with a few fine drops; a dark painted window bar "
             "stands out of focus close to us; at the right edge hangs a heavy dark red velvet curtain in shadow. Quiet, empty, dim, nobody in the picture. Shot on fast film at the light that is there, nothing added.", "negative": ", people, signs, lettering, street lamps, lanterns, candles, chandelier, ornaments, statues, wallpaper, ivy, pattern, buildings inside the windows"},
}


for s_ in [k for k, c in CUTS.items() if c.pop("man", None)]:                 # the see-through stranger, made as a solid man in his own take and laid over the cut (decisions 260)
    c_ = CUTS[s_]
    c_["over"] = {"cut": s_ + "g", "alpha": .45, **c_.pop("lay", {})}
    q_ = c_["prompt"].replace(DIM19, DIM19 + " Close to the woman in the navy shirt stands " + MAN + ". He moves with her, a step behind her.")
    CUTS[s_ + "g"] = {**{k: c_[k] for k in ("year", "stills", "windows", "negative") if k in c_}, "wear": "none", "of": s_, "version": "solid", "mood": ["--tint", "420"], "prompt": q_, **c_.pop("him", {})}


for s_ in ("S2.1", "S2.2", "S2.3", "S2.5", "S2.7", "S2.8", "S3.2", "S4.1", "S4.2", "S4.5", "S4.6", "S4.7", "S4.7b", "S5.1", "S5.8"):      # (the brief's ring; decisions 261)
    CUTS[s_]["rings"] = f"renders/m5/look58/rings/{s_}"
for s_, b_ in {"S5.2": [0, 0, 1920, 1080], "S5.3": [0, 0, 1920, 1080], "S5.4": [0, 0, 1920, 1080], "S5.5": [0, 0, 1920, 1080], "S5.6": [440, 0, 800, 1080], "S5.7": [0, 380, 330, 1080]}.items():
    CUTS[s_]["degreen"] = b_
CUTS["S4.7"]["rings_who"] = CUTS["S4.7b"]["rings_who"] = ["follow3"]
for s_ in ("S5.5", "S5.6"):                                                   # (her hand on the lever, not in the door: human interventions 144)
    CUTS[s_]["installed_from"] = f"renders/m5/look60/anim/{s_}/frames"
CUTS["S2.7"]["rings_off"] = {"lead3": [[939, 958]]}

# the three small shots of the undercurrents (human interventions 146): staged by scratch/m5_review/r60/ins60.py, laid over a stretch of their shot in the edit (config/m5_cameras.json edit_inserts); the light is their own plain render's
DJP = ("A very close shot past the shoulder of a DJ at a table on the side of the stage of {look}, looking down along the table, long lens, very shallow focus, no face in the picture. {dim} On the right, soft and large, the arm and chest of "
       "an elderly white man in an ordinary worn cotton shirt with thin green and dark stripes, creased at the elbow, a white button placket; his bare right hand, with age spots and fine wrinkles, reaches down to the mixing desk, two fingertips on the "
       "cap of one small fader, which he slides slowly away from himself; nothing else moves. The desk is old and scuffed: black metal with dust in the corners, a row of worn knobs, two turntable platters. Behind it stands a small old square "
       "monitor with a black plastic bezel, its glass glowing with a dim grey-green surveillance picture; behind it a small black gooseneck lamp with a warm bulb, dark red velvet curtains and a gilded pillar.")
for s_, y_, dim_ in (("S2.5a", "2015", DIM), ("S5.6a", "2019", DIM19)):
    a_ = CAM[s_]["frames"][0]
    CUTS[s_] = {"year": y_, "wear": "none", "stills": [a_], "windows": [a_], "prompt": DJP.replace("{dim}", dim_), "negative": ", face, two monitors, text, captions, letters, logo, laptop logo, ring, watch, young hand, woman's hand"}
CUTS["S3.1a"] = {"wear": "none", "arms": {"1127": "sf", "1145": "sf"}, "stills": [1127, 1145], "windows": [1127, 1143], "prompt": f"A very close shot at waist height from right behind a woman in {{look}}, long lens, very shallow focus, no face in the picture. {DIM} In the middle, seen from "
                 "behind, soft, the back of a woman in a dark blue-violet cotton shirt and washed blue jeans, her very long dark-brown hair hanging loose and straight down her back to her waist, single strands apart. Two men stand close on either side of her, only their arms in the picture: "
                 "from the left a man's right hand comes out of the sleeve of a dark navy wool suit with a white shirt cuff, a plain gold signet ring on his forefinger, and holds out a small folded piece of cream paper between two fingers, behind her back, where she can't see it; from the right another "
                 "man's left hand comes out of a dark charcoal wool sleeve with a white cuff, takes the note between thumb and forefinger and draws it away. Ordinary skin with veins, knuckles and fine hairs, worn matte wool; the folded paper is soft and creased, blank.",
                 "negative": ", writing on the paper, letters, banknote, playing card, phone, cigarette, extra fingers, fused fingers, handshake, face, second ring"}
for s_ in ("S2.5a", "S3.1a", "S5.6a"):
    CUTS[s_]["installed_from"] = f"renders/m5/look60/plain/{s_}/frames"

for s_ in ("S2.5a", "S5.6a"):
    CUTS[s_]["screen"] = {"corners": f"scratch/m5_review/r60/corners_dj_{s_}.json", "feed": f"renders/m5/look60/feed/{s_}_v2", "gain": 0.5}


def dance():
    rd = ROOT / AN["class_replay"]["replay_dir"]
    return [np.load(rd / "_".join(AN["spans"][w]["class"]) / "joints.npz", allow_pickle=True) for w in AN["class_replay"]["windows"]]


def points(s, Z):
    if CAM[s]["status"] == "staged":                                                      # (where the hands are, from the staging itself)
        p = json.loads((ROOT / f"renders/m5/look60/pts/{s}.json").read_text())
        return {"hands": {int(f): v for f, v in p["hands"].items()}, "heads": {}}
    if s in ("S5.2", "S5.3", "S5.4", "S5.5", "S5.6", "S5.7"):                              # (the door scene has its own track of her)
        Z = [np.load(ROOT / "renders/m3/dance/door/joints.npz", allow_pickle=True)]
    z = np.load(ROOT / CAM[s]["path"], allow_pickle=True)
    s_, sw = float(z["lens"]), float(z["sensor_width"])
    H, E, main = {}, {}, [n for n in CAM[s]["main_couple"] if "kp_" + n in Z[0]]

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
        n = c.get("of", s)
        p = points(n, Z)
        a, b = c.get("frames", CAM[n]["ltx_window"])
        for f in range(a, b + 1):                                              # (the spare frames after the cut)
            for q in (p["hands"], *p["heads"].values()):
                if f not in q:
                    q[f] = q[max(k for k in q if k < f)]
        (ROOT / OUT / f"pts/{s}.json").write_text(json.dumps(p))
        shots[s] = {"frames": [a, b], "cut": c.get("cut", CAM[n]["frames"]), "end": CAM[n]["frames"][1], "year": c.get("year", "2015"), "held_people": CAM[n]["main_couple"], "keep_objects": [], "prompt": c["prompt"], "frames_from": f"{OUT}/layout/{s}", "windows": c["windows"],
                    "stills": ["first", *map(str, c["stills"][1:])], "hold_points": f"{OUT}/pts/{s}.json", "negative_add": NEG + c.get("negative", ""), **({"wear": c["wear"] if c["wear"] == "none" else f"scratch/codex/look55/{c['wear']}/couple_codex.blend"} if "wear" in c else {}), **{k: c[k] for k in ("fix", "seeds", "mood", "scene", "calm", "speck", "patch", "hold", "keep_sign", "source", "args", "signs", "over", "of", "version", "arms", "lift", "fuse", "signs_off", "rings", "rings_off", "rings_who", "degreen", "handkey", "installed_from", "mosh", "screen") if k in c}}
    C = {"_doc": "The photoreal look of the video (human interventions 138, decisions 257). Written by scripts/m5/look_cuts.py: change it there. Used by look3.py and look5.py with M5_LOOK=config/m5_look.json.",
         "out": OUT, "gen": "assets/gen/m5/look", "prompts": "log/prompts/m5_look.md",
         "arms": {"st": T["arms"]["vg90s7"], "sf": T["arms"]["vg95s5"], "d": {"model": "l2r", "layout": "gray", "stills": ["first"], "look": "{s}_set", "layout_from": f"{OUT}/dark"}},
         **{k: T[k] for k in ("vace", "wan", "ltx", "photo", "negative", "people")}, "looks": {**T["looks"], "2019": LOOK19}, "shots": shots}
    (ROOT / "config/m5_look.json").write_text(json.dumps(C, indent=1, ensure_ascii=False) + "\n")
    print("LOOK_CUTS", {s: v["frames"] for s, v in shots.items()})
