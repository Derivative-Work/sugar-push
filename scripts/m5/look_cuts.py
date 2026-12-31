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


# chorus 2 (2025): the same push with a lead whose face is another man's after every turn: the brief's identity drift. Same shirt, same build, same hands; only the face goes. (human interventions 148)
SHIFT = json.loads((ROOT / "config/m5_shotfix.json").read_text()).get("frame_shift", {})
LOOK25 = ("the same faded old ballroom upstairs in a city building at night, ten years on: a dull, scuffed wooden dance floor, stained plum walls, a tarnished gilded plaster balcony, strings of bulbs, some dead and many replaced with cold white ones, "
          "so that warm and cold light mix")
DIM25 = ("The hall is dim and has aged badly: amber wall lamps, some of them cold white now, some dead. The light falls off quickly; the edges of the room and the shadowed sides of people sink into brown darkness, faces are half lit. Shot on fast film "
         "at the lamps' own light, nothing added.")
FLOOR25 = "The floor is an old maple dance floor of narrow boards laid tight against each other, brown, dull, scratched and scuffed by years of dancing."
BLACK = "a slim, tall Black man with dark brown skin"
FACE = {"A": "bare-headed, his face is that of a man of about thirty, narrow and smooth, with very short black hair",
        "B": "bare-headed, his face is that of a man of about fifty, broad and heavy, with thick brows, deep lines beside the mouth and close-cropped greying hair",
        "C": "bare-headed, his face is that of a man of about forty, long and bony, with high cheekbones, hollow cheeks and a high hairline with very short hair"}
DRIFT = "as he moves his face slowly turns into another man's face, a different nose, brow and mouth, calmly, as if nothing had happened, his clothes and his hands staying the same"
SHIRT = "in a long-sleeved black cotton shirt with thin sea-green vertical stripes, open at the collar, and loose khaki cotton trousers, a plain gold signet ring on his right forefinger"
LEAD1 = f"{BLACK}, {{face}}, {SHIRT}"
FEW = "a few other couples dance the same dance, ordinary men and women of many ages in everyday clothes, each with their own skin tone from first to last, many of them Black with dark brown skin"
NO25 = ", bright room, evenly lit, daylight, studio light, gaps between floorboards, wide planks, smooth seamless clothing, wig, shorts, short hair on the woman in the blue shirt, light skin on the man in the striped shirt"
NOHAT = ", hat, cap, beanie, beret, knitted cap, turban, headscarf, helmet, bright green shirt, yellow stripes"
CUTS.update({
    "S6.1": {"wear": "r2", "stills": [2999, 3080], "windows": [2999, 3080], "prompt": f"A wide shot from a raised place at the end of {{look}}, looking up the hall to a bulb-lit arch round a stage with a blank cream screen, the camera turning slowly to the right. {DIM25} {FLOOR25} "
             f"It is a dance class, only some ten couples left on the large floor, {PEOPLE}: the women leave their partners and walk along the line toward us to the next man. Among them {{follow}}, {HAIR}; men in dark suits; a man in a black shirt with thin green stripes and khaki "
             f"trousers; a man in a pale yellow T-shirt; a woman in a mauve top. On the right a gilded balcony, plum walls, tall windows with dark red drapes, small tables with red chairs along the wall."},
    "S6.2": {"wear": "r2", "stills": [3140, 3162, 3203], "windows": [3140, 3162, 3203], "faces": {"3140": FACE["A"], "3162": FACE["A"], "3203": FACE["B"]}, "face": DRIFT, "prompt": f"A close shot from the waist up, long lens, shallow focus, the camera tracking "
             f"slowly sideways, of a West Coast Swing couple in {{look}}. {DIM25} On the left, in profile, {LEAD1}; on the right {{follow}}, facing him, {HAIR}. {CLOTH} He raises her hand high and she turns once under his arm, her hand turning loosely in his, and comes out facing him "
             f"again. No rings on her hands. Out of focus behind them {FEW}, a stage with a blank cream screen in a bulb-lit arch, some bulbs cold white."},
    "S6.2a": {"wear": "r2", "stills": [3220, 3262], "windows": [3220, 3262], "prompt": f"A mid-shot with a long lens, the camera turning slowly along a line of dancers in {{look}}. {DIM25} {FLOOR25} The men of a dance class stand one behind the other down the hall and the women pass on "
              f"from one to the next: in front, large and out of focus, a Black woman with short dark hair in a plum T-shirt, a Black woman in a pale blue T-shirt; behind them a Black man with short grey hair in a dark green shirt and olive trousers, a man with short dark hair in a dark "
              f"suit; {PEOPLE}. The men's faces are vague and slowly change into other faces while the women pass. At the back a dark plum wall with a brown exit door, a coat stand with a grey-green coat, wall lamps, one of them cold white, people sitting at small tables with red chairs.", "keep_sign": True},
    "S6.2b": {"wear": "r2", "stills": [3280], "windows": [3280], "prompt": f"A still wide shot at eye level into {{look}}. {DIM25} {FLOOR25} Only some ten couples are left on the large empty floor, dancing West Coast Swing, every couple taking hands at the same moment, {PEOPLE}: on the "
              f"right {{follow}}, {HAIR}, with {BLACK} {SHIRT}; on the left a Black person in a pale yellow-green T-shirt and jeans with a Black woman in dark brown; further back men in dark suits, a woman in mauve. At the back a bulb-lit arch round a stage with a blank cream screen, strings of "
              f"bulbs, some dead, some cold white; folding chairs leaning on the left wall, tall windows with dark red drapes on the right."},
    "S6.3": {"wear": "k2", "stills": [3360, 3423], "windows": [3360, 3423], "faces": {"3360": FACE["B"], "3423": FACE["C"]}, "face": DRIFT, "prompt": f"A steady mid-shot, the camera tracking slowly sideways, of a West Coast Swing couple in {{look}}. {DIM25} {FLOOR25} On the left, seen "
             f"from behind at an angle, {{follow}}, {HAIR}; on the right, facing her and us, {LEAD1}. {CLOTH} They hold both hands low between them, {OPEN}; she steps in toward him in small steps, their elbows bend, and their palms push softly against each other. Behind them {FEW}; dark red "
             f"drapes, wall lamps, a column of bulbs, small tables."},
    "S6.4": {"wear": "k2", "lift": 9, "mood": ["--grain", "0.001", "--tint", "420", "--red", "0.85", "--light", "0.6"], "stills": [3440, 3503], "windows": [3440, 3503], "prompt": f"A very close shot of the joined hands of a West Coast Swing couple at waist height in {{look}}, long lens, very shallow focus, no faces in the picture. {DIM25} "
             f"On the left the forearms, waist and hands of a Black man with dark brown skin in a long-sleeved black cotton shirt with thin sea-green stripes and khaki trousers, a plain heavy gold signet ring on the forefinger of his right hand; on the right the forearms and hands of a white "
             f"woman with light skin in a navy long-sleeved cotton shirt with buttoned cuffs and blue jeans, no ring on her hands. His hands are sideways, thumbs straight up and clear; her fingers lie lightly over his; their palms push softly against each other, then she moves away and only "
             f"one hand still holds. Nobody grips. Real skin: pores, fine creases at the knuckles, short plain nails, faint veins. Far out of focus behind them other couples dance.", "negative": ", extra fingers, missing fingers, long nails, nail polish, bruises, red marks, ring on the woman's hand, wristwatch"},
    "S6.5": {"wear": "k2", "stills": [3520, 3584], "windows": [3520, 3584], "prompt": f"A low close shot at floor level of two dancers' feet and lower legs in {{look}}, the camera tracking slowly sideways, no faces in the picture. {DIM25} {FLOOR25} On the left a woman's legs in dark blue "
             f"jeans with flat dark-blue canvas trainers with flat white soles; on the right a man's legs in loose khaki cotton trousers with black leather shoes. They stretch away from each other and settle into the anchor, small quick steps on the spot, weight rolling through the feet. Out of "
             f"focus behind them other dancers' legs and shoes, a column of bulbs, a dark red wall.", "negative": ", heels, high heels, bare feet, patches on trousers, torn trousers, logo on shoes"},
    "S6.6": {"wear": "k2", "negative": ", musical instrument, music stand, trumpet, saxophone, lone dancer", "mood": ["--tint", "420", "--own-lamps"], "stills": [3601], "windows": [3601], "prompt": f"A still shot from high above, straight down on the dance floor of {{look}}. {DIM25} {FLOOR25} Only some ten couples dance West Coast Swing on the large dark floor, seen from "
             f"above: the tops of their heads, shoulders, arms, joined hands and shoes, long soft shadows on the boards; most of them have drifted out of line, at odd angles. Below the middle one couple dances along a thin straight line of pale blue-white light that lies on the boards: a man in a "
             f"black shirt with thin green stripes and khaki trousers and {{follow}}. Around them {PEOPLE}. At the left and right edges a strip of worn purple carpet with small tables and red chairs."},
    "S6.7": {"wear": "none", "keep_sign": True, "negative": ", bare midriff, crop top, strapless top, halter top, sleeveless top, backless top", "stills": [3681], "windows": [3681], "prompt": f"A still wide shot from the stage down the whole length of {{look}}, much of the picture the high coffered plaster ceiling with water stains. {DIM25} {FLOOR25} Strings of bulbs hang across, some dead, "
             f"many cold white; a tarnished gilded balcony runs along the sides. Far away at the end a brown door with a small red exit sign over it, a coat stand with a grey-green coat, a bar with bottles. Low in front a few couples of a dance class, {PEOPLE}; on the right small tables with red "
             f"chairs, a few people sitting alone, plum walls with dark red drapes, wall lamps."},
    "S6.8": {"wear": "k2", "stills": [3762, 3825], "windows": [3762, 3825], "faces": {"3762": FACE["C"], "3825": FACE["A"]}, "face": DRIFT, "prompt": f"A steady mid-shot, the camera tracking slowly sideways, of a West Coast Swing couple in {{look}}. {DIM25} {FLOOR25} On the left, facing us and "
             f"looking up at him, {{follow}}, {HAIR}, her face tired and empty; on the right, in half profile, {LEAD1}. {CLOTH} They hold both hands low between them, {OPEN}; she comes in, their palms push softly, and she goes back. Behind them {FEW}; a stage with a blank cream screen, a column "
             f"of bulbs, a plum wall with a cold white lamp."},
    "S6.8a": {"wear": "k2", "stills": [3842, 3898, 3930], "windows": [3842, 3898, 3922], "faces": {"3842": FACE["A"], "3898": FACE["B"], "3922": FACE["C"]}, "face": DRIFT, "prompt": f"A close shot from the waist up, long lens, shallow focus, the camera tracking slowly, of a West Coast Swing "
              f"couple in {{look}}. {DIM25} On the left, dark against the light, seen from behind at an angle, {LEAD1}; on the right, facing him, {{follow}}, {HAIR}, her face half in shadow. {CLOTH} They hold hands low between them, {OPEN}; she goes back to the end of his arm, then comes in "
              f"close, and he turns with her. Behind them, out of focus, a dark bar with rows of bottles and red stools, a man in a blue jacket standing at it, people sitting at small tables, a cold white wall lamp."},
    "S6.9": {"wear": "k2", "stills": [3939, 3974], "windows": [3939, 3974], "faces": {"3939": FACE["C"], "3974": FACE["B"]}, "face": DRIFT, "prompt": f"A close shot from above, long lens, the camera drifting slowly, of a West Coast Swing couple dancing close in {{look}}. {DIM25} {FLOOR25} {LEAD1}, bends "
             f"his head down to the ear of {{follow}}, {HAIR}; his lips are at her ear as if he whispered to her, one of her hands lies on his shoulder. {CLOTH} Then they turn and come apart. Behind them nothing but the dull boards."},
    "S6.9a": {"source": "installed", "keep_sign": False, "stills": [3953], "windows": [3953], "prompt": f"A still close shot of a dark brown wooden door standing a hand's breadth open in a dark wall of {{look}}. {DIM25} Through the narrow gap, in cold flickering tube light, steel shelves packed with old video "
              f"tapes with small blank paper labels, row above row. A worn brass door knob, scratched paint, dust.", "negative": ", people, face, hand, window, lamp"},
})
CUTS["S6.1a"] = {**CUTS["S3.1a"], "stills": [3104, 3122], "windows": [3104, 3120], "arms": {"3104": "sf", "3122": "sf"}, "prompt": CUTS["S3.1a"]["prompt"].replace(DIM, DIM25).replace("the sleeve of a dark navy wool suit", "the sleeve of a dark charcoal wool suit")
                 .replace("holds out a small folded piece of cream paper", "holds out a thick wad of cream paper, folded many times").replace("man's left hand comes out of a dark charcoal wool sleeve with a white cuff", "man's left hand, a Black man's with dark brown skin, comes out of the "
                 "sleeve of a black cotton shirt with thin sea-green stripes")}
CUTS["S6.2c"] = {"wear": "none", "stills": [3140, 3156], "windows": [3140, 3156], "prompt": f"A very close shot of two hands at waist height in {{look}}, macro lens, seen from slightly above, no faces in the picture. {DIM25} From the left the right hand of a Black man "
                 "with dark brown skin in the cuff of a black cotton shirt with thin sea-green stripes, held out open and sideways, thumb up, a plain heavy gold signet ring on his forefinger. From the right the left hand of a white woman of about forty with light skin in a navy cotton shirt cuff comes "
                 "down and lays her fingers lightly over his. Her fingers are bare; round the base of her ring finger runs a narrow band of paler, smoother skin, slightly pressed in, where a ring was worn for years. Nobody grips. Real skin: pores, fine creases at the knuckles, faint veins, short "
                 "plain nails. Below them, far out of focus, a worn brown wooden dance floor.", "negative": ", ring on the woman's hand, wedding ring, bandage, plaster, tape, tattoo, nail polish, scar, bruises, red marks, extra fingers, fused fingers, building, arches, architecture, embroidery"}
CUTS["S6.7a"] = {"wear": "none", "stills": [3722], "windows": [3722], "prompt": f"A still close shot of a large old round wall clock on a dark plum wall high up in {{look}}, seen slightly from below. {DIM25} A thick black rim, a yellowed cream dial with a few plain Roman numerals and black hands, one o'clock; "
                 "dust on the rim, faint water stains and fine cracks in the dial, scratched glass with a dull reflection of a string of bulbs.", "negative": ", people, window, digital clock, second clock",
                 "patch": [{"at": {"3722": [960, 540], "3761": [960, 540]}, "rx": 395, "ry": 395}]}
for s_ in ("S6.1a", "S6.2c", "S6.7a"):
    CUTS[s_]["installed_from"] = f"renders/m5/look61/plain/{s_}/frames"
for s_ in [s for s in CUTS if s.startswith("S6")]:
    CUTS[s_]["year"] = "2025"
    CUTS[s_]["negative"] = NO25 + (NOHAT if "faces" in CUTS[s_] else "") + CUTS[s_].get("negative", "")
    CUTS[s_].pop("stills_at", None)
# chorus 2 after its stills (human interventions 148): his shirt the same black with sea-green stripes in every still, whoever wears it (the colour from our own render, the cloth from the still); her shirt blue in S6.1
HUE = {
    "S7.5_4346": [[560, 198], [625, 205], [642, 225], [636, 255], [625, 290], [560, 350], [552, 392], [530, 392], [517, 250], [530, 215]],
    "S7.5_4386": [[545, 215], [575, 200], [600, 215], [598, 260], [590, 300], [560, 330], [550, 392], [525, 392], [515, 260], [530, 220]],
    "S6.2c_3140": [[1140, 0], [1279, 0], [1279, 300], [1170, 200]],
    "S6.2c_3156": [[825, 230], [890, 130], [1010, 140], [1279, 225], [1279, 719], [1180, 640], [1000, 460], [825, 385]],
    "S6.1_2999": [[636, 362], [660, 336], [682, 334], [690, 360], [684, 440], [700, 500], [655, 500], [640, 410]],
    "S6.2_3140": [[0, 205], [40, 150], [80, 132], [130, 136], [190, 170], [240, 290], [420, 325], [580, 350], [588, 410], [430, 452], [255, 425], [262, 565], [290, 622], [245, 692], [245, 719], [0, 719]],
    "S6.2_3162": [[20, 200], [80, 170], [90, 140], [130, 130], [190, 145], [258, 200], [420, 170], [512, 10], [560, 0], [568, 40], [440, 255], [298, 310], [304, 580], [316, 625], [270, 692], [270, 719], [0, 719], [0, 400]],
    "S6.2_3203": [[0, 270], [45, 185], [105, 125], [180, 130], [245, 185], [278, 235], [480, 150], [610, 0], [700, 0], [640, 130], [490, 265], [345, 330], [350, 719], [330, 719], [325, 660], [220, 625], [165, 705], [0, 640]],
    "S6.8a_3842": [[70, 310], [110, 280], [180, 285], [245, 380], [270, 470], [262, 560], [345, 650], [322, 708], [240, 690], [240, 719], [35, 719], [50, 520]],
    "S6.8a_3898": [[0, 300], [30, 315], [130, 470], [190, 545], [345, 572], [332, 636], [190, 636], [95, 600], [95, 719], [0, 719]],
    "S6.8a_3930": [[175, 320], [240, 275], [290, 290], [330, 350], [340, 480], [372, 500], [365, 552], [340, 545], [480, 640], [462, 688], [330, 640], [318, 680], [130, 680], [150, 560]],
    "S6.9_3939": [[235, 345], [380, 300], [430, 285], [555, 385], [600, 440], [640, 470], [860, 640], [900, 595], [945, 640], [925, 719], [245, 719], [230, 560], [150, 680], [0, 690], [0, 600], [180, 380]],
    "S6.3_3360": [[785, 235], [850, 205], [915, 180], [975, 225], [990, 265], [975, 320], [975, 545], [785, 545], [780, 460], [690, 495], [672, 445], [570, 440], [600, 410], [700, 370]],
    "S6.3_3423": [[715, 225], [770, 205], [850, 178], [925, 230], [928, 470], [910, 550], [780, 552], [775, 535], [765, 500], [700, 485], [640, 472], [640, 462], [715, 430]],
    "S6.8_3762": [[815, 235], [900, 185], [938, 215], [975, 300], [985, 590], [960, 605], [790, 575], [780, 480], [660, 520], [578, 522], [575, 465], [700, 430]],
    "S6.8_3825": [[690, 230], [750, 190], [815, 220], [850, 290], [868, 580], [675, 588], [672, 565], [625, 570], [622, 512], [665, 500]],
    "S6.9_3974": [[490, 340], [580, 285], [600, 310], [640, 395], [720, 430], [745, 225], [830, 228], [915, 262], [945, 330], [992, 560], [965, 719], [915, 719], [905, 690], [810, 690], [780, 680], [740, 630], [660, 600], [640, 470], [560, 390], [470, 385]],
    "S6.7_3681": [[305, 672], [340, 660], [372, 672], [386, 700], [386, 719], [288, 719], [292, 695]],
}
for k_, v_ in HUE.items():
    s_, f_ = k_.split("_")
    if s_ not in CUTS:                                                                    # (verse 3: below)
        continue
    CUTS[s_].setdefault("fix", {})[f_] = [{"poly": v_, "hue": 1.0}]
for s_ in ("S6.2", "S6.3", "S6.4", "S6.8", "S6.8a", "S6.9"):                                              # (his signet; hers is gone)
    CUTS[s_]["rings"] = f"renders/m5/look61/rings/{s_}"
CUTS["S6.7"]["patch"] = [{"at": {"3681": [1568, 334], "3761": [1568, 334]}, "rx": 42, "ry": 58}]                  # (the clock at one: a generator doesn't tell the time)
CUTS["S6.3"]["seeds"] = {"3360": 138, "3423": 138}                                                      # (a cap instead of hair before)
CUTS["S6.9"]["seeds"] = {"3939": 139, "3974": 139}                                                      # (138 before the guide had his hair as coils)
CUTS["S6.9"]["faces"] = {"3939": FACE["C"].replace("very short hair", "short, tight natural black curls, soft and matt, each small curl to be seen"), "3974": FACE["B"].replace("close-cropped greying hair", "short, tight natural curls just going grey, each small curl to be seen")}      # (seen from above: a smooth head read as a cap)
CUTS["S6.4"]["fix"] = {"3440": [{"poly": [[637, 454], [682, 454], [682, 471], [664, 476], [637, 475]], "shift": [-6, 17]}], "3503": [{"poly": [[629, 440], [679, 438], [679, 455], [660, 460], [629, 459]], "shift": [-6, 17]}]}      # (his little finger's nail, a white bead in the dark)
CUTS["S6.2"]["smooth"] = [{"box": [1640, 0, 1920, 1080], "frames": [3183, 3219]}]
CUTS["S6.4"]["mosh"] = {"hers": "renders/m5/look61/skin/S6.4/hers/S6.4", "his": "renders/m5/look61/skin2/S6.4/his/S6.4", "tool": "pdrop", "args": ["--bands", "17", "--drop", "3452,3453,3454,3455,3456,3460,3461,3462,3463,3464,3467,3468,3469,3470,3471,3475,3476,3477,3478,3479,3482,3483,3484,3485,3489,3490,3491,3492,3493,3497,3498,3499,3500,3501,3505,3506,3507,3508", "--stray", "0.4", "--ec", "favor_inter", "--loose", "--thr", "4", "--clean", "3513"]}      # (as S5.8a, a little more: 38 frames of 80 instead of 26; two ordinary hands under it)
CUTS["S6.6"]["seeds"] = {"3601": 138}
CUTS["S6.6"]["fix"] = {"3601": [{"poly": [[646, 0], [674, 0], [674, 146], [646, 146]], "from": "st_s139"}, {"poly": [[646, 172], [674, 172], [674, 262], [646, 262]], "from": "st_s139"}, [[1200, 545], [1279, 545], [1279, 615], [1200, 615]], [[0, 10], [42, 10], [42, 68], [0, 68]], [[546, 508], [694, 508], [694, 594], [546, 594]]]}      # (a pole over the floor; the couple on the line of light as rendered: her long hair and sleeves)
CUTS["S6.7"]["seeds"] = {"3681": 138}
CUTS["S6.7"]["fix"]["3681"] += [{"poly": [[470, 606], [568, 606], [570, 640], [585, 685], [655, 690], [660, 719], [490, 719], [480, 660]], "from": "st_s139"}, [[260, 533], [290, 533], [292, 606], [258, 606]]]      # (white lines on the floor; the coat on its stand)
CUTS["S6.7"]["piece"] = {"img": "renders/m5/look61/door67/codex/S6.7/3681.png", "zoom": [220, 488, 8], "polys": [[[348, 737], [373, 737], [373, 750], [348, 750]], [[358, 802], [376, 802], [376, 826], [358, 826]], [[393, 786], [432, 786], [432, 866], [393, 866]]], "sign": [348, 737, 373, 750], "deep": 3}      # (EXIT, the notice on the door and Codex's coat)
CUTS["S6.7"]["keep_sign"] = False
CUTS["S6.9a"]["patch"] = [{"at": {"3953": [800, 215], "3972": [800, 215]}, "rx": 34, "ry": 130, "own": 7}, {"at": {"3953": [856, 540], "3972": [856, 540]}, "rx": 29, "ry": 1500, "own": 1}]                 # (the tapes behind the gap as rendered, their labels)
# verse 3 (2026): the brief's table for S7: faces drift in the middle of a phrase; the banner's small print garbles under the crisp word. Her face never changes.
LEFT = "a Black woman of about sixty with very dark brown skin and short black hair, in an open black cotton work jacket over a dark green T-shirt and dark brown trousers"
CURL = lambda f: f.replace("very short black hair", "very short, tight black curls").replace("very short hair", "short, tight natural black curls").replace("close-cropped greying hair", "short, tight natural curls just going grey")
BOXMAN = f"a slim man of middle height, {{face}}, in a dark plum cotton shirt open at the collar with long sleeves, plain black trousers and pale canvas shoes, a plain gold signet ring on his right forefinger"
PALE = {"A": "bare-headed, his face is that of a white man of about thirty-five, narrow, clean-shaven, tired, with short dark hair", "B": "bare-headed, his face is that of a white man of about fifty, broad and heavy, with thick brows, deep lines beside the mouth and short dark hair"}
CUTS.update({
    "S7.1": {"wear": "v3", "stills": [4003, 4067], "windows": [4003, 4067], "prompt": f"A still wide shot at eye level into {{look}}, much of the picture the high coffered plaster ceiling with water stains. {DIM25} {FLOOR25} From a long dark roller under the ceiling a big cream cloth "
             f"banner comes down over the middle of the dance floor and hangs still, its cloth slightly creased, a few lines of small dark printed words on it. Below it {{follow}}, {HAIR}, dances West Coast Swing with {BLACK} {SHIRT}, both hands held low between them; in a line behind them {FEW}. "
             f"On the left, close to us, {LEFT} stands alone and watches. At the back a bulb-lit arch round a stage with a blank cream screen, strings of bulbs, some cold white, gilded balconies on both sides, plum walls, dark red drapes, small tables with red chairs, an old round wall clock."},
    "S7.2": {"wear": "v3", "stills": [4084, 4116, 4132], "windows": [4084, 4116, 4132], "faces": {"4084": CURL(FACE["A"]), "4116": CURL(FACE["B"]), "4132": CURL(FACE["B"]) + ", the tight curls catching the light"}, "face": DRIFT, "prompt": f"A close shot from above, long lens, the camera quite still, of a West Coast Swing couple dancing close in {{look}}. {DIM25} {FLOOR25} "
             f"{LEAD1}, turns her past him, then bends his head down to the ear of {{follow}}, {HAIR}; his lips are at her ear as if he whispered to her, one of her hands lies on his shoulder. {CLOTH} Behind them nothing but the dull boards, clean, swept, empty."  , "negative": ", leaves, twigs, scraps, litter, cobwebs, cracks, splinters, wet floor, paint stains"},
    "S7.2a": {"source": "installed", "stills": [4114], "windows": [4114], "prompt": f"A still shot, completely out of focus, soft round blur over the whole picture, of a man sitting alone at a small round corner table in {{look}}. {DIM25} A small lamp with a cream shade lights the table's old "
              f"cloth; he bends over a small notebook and writes in it with a pencil, his face in shadow, short dark hair, a black jumper, on a red velvet chair; behind him darkness and a dark red drape.", "negative": ", sharp focus, sharp face, text, hat, cap"},
    "S7.3": {"wear": "v3", "stills": [4144, 4186], "windows": [4144, 4186], "faces": {"4144": PALE["A"], "4186": PALE["B"]}, "face": DRIFT, "prompt": f"A still mid-shot at eye level from the edge of the dance floor of {{look}}. {DIM25} {FLOOR25} {BOXMAN}, walks slowly toward us and off the "
             f"floor, carrying a plain closed brown cardboard box in front of him in both hands. Behind him in the middle of the empty floor {LEFT} stands alone, her arms hanging, and looks after him. Further back on the right {{follow}}, {HAIR}, dances West Coast Swing with {BLACK} {SHIRT}, "
             f"both hands held low between them. On the left a plain small table; at the back plum walls with dark red drapes, small tables with red chairs, wall lamps, one of them cold white, a tarnished gilded balcony with strings of bulbs.", "negative": ", printed box, logo on the box, text, tape labels, light skin on the woman in the black jacket, long hair on the woman in the black jacket"},
    "S7.4": {"wear": "none", "stills": [4225], "windows": [4225], "prompt": f"A still shot at night from inside {{look}}, through a tall old window, straight across a narrow city street at the plain brick wall of an old apartment building with stone window sills and one stone ledge. The room on our side is almost black: a "
             "plum wall, a dark red velvet drape hanging in heavy folds on each side of the window, dark painted window bars out of focus close to us, a worn wooden sill. The flat, simple windows opposite are dark glass; only one, right of the middle, is lit, cold deep blue: in it a man sits quite "
             "still at a desk before a bright white screen, a small dark silhouette seen from the side. The low part of our own window pane is fogged by the warm air inside, soft and milky, with a few fine drops; a dull round reflection of a lamp in the glass. Quiet, empty, dim. Shot on fast film at "
             "the light that is there, nothing added.", "negative": ", people close to us, second lit window, daylight"},
    "S7.5": {"wear": "v3", "frames": [4346, 4410], "cut": [4346, 4405], "stills": [4346, 4386], "windows": [4346, 4386], "faces": {"4346": CURL(FACE["B"]), "4386": CURL(FACE["C"])}, "face": DRIFT, "prompt": f"A steady full shot, long lens, the camera turning very slowly, of a West Coast "
             f"Swing couple in {{look}}. {DIM25} {FLOOR25} Nearer to us, seen from behind, {{follow}}, {HAIR}; behind her, facing her and us, {LEAD1}. {CLOTH} They hold both hands low between them, {OPEN}; she steps in toward him in small steps, their palms push softly, and she goes back "
             f"toward us. Behind them a plum wall with tall dark windows between dark red drapes, wall lamps, some cold white, small tables with red chairs; through the window on the far left, across the street, one small window lit cold blue."},
    "S7.5a": {"wear": "none", "stills": [4306], "windows": [4306], "prompt": f"A close shot, macro lens, very shallow focus, of a black mobile phone lying on the seat of an old chair of faded, dusty red velvet at the edge of the dance floor of {{look}}. {DIM25} Its screen glows deep cold blue, a "
              f"blurred white name on it, one small round red button and one small round green button; the blue light falls on the nap of the velvet beside it. Far out of focus behind it the shining dance floor and the legs of a dancing couple; on the right the chair's back, a black steel "
              f"rod and a dark red cushion.", "negative": ", hand, fingers, sharp background, cable, camera lenses, second phone"},
    "S7.6": {"wear": "v3", "stills": [4406, 4440], "windows": [4406, 4440], "prompt": f"A very close shot with a very long lens, shallow focus, the camera following her slowly, of the face of {{follow}}, in profile to the left, {HAIR}, in {{look}}. {DIM25} A cold deep blue light from below, as "
             f"from a screen held low out of the picture, lies on her chin, her throat, the underside of her nose and her collar; the rest of her face is dark. She looks up at somebody, tired, awake, her lips closed. Real skin: pores, fine lines round the eyes. Far out of focus behind her a person in "
             f"a dark jacket, a small table, a tiny bright white light.", "negative": ", smile, blue skin, make-up, earrings, bob haircut, short hair"},
})
for s_ in [s for s in CUTS if s.startswith("S7")]:
    CUTS[s_]["year"] = "2026"
    CUTS[s_]["negative"] = NO25 + (NOHAT if "faces" in CUTS[s_] else "") + CUTS[s_].get("negative", "")
CUTS["S7.3"]["negative"] = CUTS["S7.3"]["negative"].replace(", short hair on the woman in the blue shirt", "")
for s_ in ("S7.1", "S7.2", "S7.3"):                                                        # (139 laid leaves and patches on the floors; the woman left standing is the same in both shots with 138)
    CUTS[s_]["seeds"] = {str(f): 138 for f in CUTS[s_]["stills"]}
for k_ in ("S7.5_4346", "S7.5_4386"):
    CUTS["S7.5"].setdefault("fix", {})[k_[5:]] = [{"poly": HUE[k_], "hue": 1.0}]
CUTS["S7.3"]["fix"] = {"4186": [[[1050, 448], [1128, 448], [1128, 496], [1050, 496]], {"poly": [[1055, 290], [1090, 285], [1120, 300], [1150, 320], [1150, 335], [1110, 345], [1105, 378], [1058, 378]], "hue": 1.0}]}      # (her flat shoes, her shirt)
CUTS["S7.5"]["fix"]["4386"] += [[[411, 3], [499, 5], [484, 110], [476, 185], [416, 185]], [[388, 104], [410, 104], [410, 130], [388, 130]]]      # (pink smears on the drape, a light switch)
CUTS["S7.1"]["fix"] = {"4067": [{"poly": [[462, 494], [500, 488], [522, 500], [560, 520], [562, 538], [520, 545], [516, 580], [462, 580]], "hue": 1.0}]}      # (her shirt)
CUTS["S7.2"]["fix"] = {"4084": [{"poly": [[522, 235], [530, 185], [565, 168], [600, 178], [608, 205], [575, 240]], "hue": 1.0}]}      # (her hair's crown came out grey)
CUTS["S7.6"]["fix"] = {"4406": [[[780, 60], [900, 50], [1000, 100], [1015, 220], [985, 330], [860, 345], [775, 320], [755, 230], [765, 130]]],
                       "4440": [[[375, 100], [420, 60], [500, 60], [560, 110], [590, 200], [585, 290], [540, 330], [420, 345], [345, 310], [340, 200]]]}      # (the blurred man behind her: hollows in the back of his head read as a skull)
CUTS["S7.2"]["punch"] = [{"frames": [4134, 4143], "box": [110, 20, 1600]}]                                       # (after the insert: closer on the whisper, his foreshortened palm out)
CUTS["S7.5a"]["tone"] = [{"box": [1022, 926, 1118, 996], "bgr": [1.1, 1.0, 0.25], "soft": 6}]                    # (the green button came out yellow)
CUTS["S7.4"]["tone"] = [{"box": [1062, 440, 1212, 660], "bgr": [1.5, 0.9, 0.42], "soft": 5}]                      # (the lit window: the blue of her phone)
for s_, k_ in (("S7.2", "rings"), ("S7.3", "rings"), ("S7.5", "rings")):
    CUTS[s_]["rings"] = f"renders/m5/look62/rings/{s_}"
for s_, d_ in (("S7.1", "anim"), ("S7.3", "anim"), ("S7.4", "anim"), ("S7.5a", "plain")):                  # (their cameras moved, or a shot of their own: the light from the plain render made again)
    CUTS[s_]["installed_from"] = f"renders/m5/look62/{d_}/{s_}/frames"
# verse 4, the melt (2026, the peak): the brief's table for S8: cloned couples with one face, merged limbs, a warping floor; the Follow is the only stable figure and the slot line stays crisp
EURO = "with fair, faintly freckled skin, deep-set light blue eyes, a long straight nose"        # (the donors are white, decisions "the donors stay white"; with "black hair" alone the model cast everybody anew)
TWIN = f"a slim white man of Northern European looks, about thirty-five, {EURO}, a narrow, calm, blank face and short wavy dark-brown hair, in a plain black suit jacket of dull wool with lapels, a white shirt and a dark grey tie"
TWINF = f"a white woman of Northern European looks, {EURO}, a narrow, calm, blank face and short wavy dark-brown hair, in a plain dark rust-red cotton T-shirt and dark rust-red trousers"
CLONES = f"All the other couples are copies of one single couple, all in the same step at the same moment: {TWIN}, and {TWINF}; dozens of them, every man the same man, every woman the same woman, like one photograph pasted again and again"
W3 = {"A": f"his face is that of a white man of Northern European looks, about thirty-five, narrow and calm, {EURO} and short wavy dark-brown hair", "B": "his face is that of a white man of Northern European looks, about fifty, broad and heavy, with fair ruddy skin, light grey eyes, thick brows, a big straight nose, deep lines beside the mouth and short wavy dark-brown hair just going grey",
      "C": "his face is that of a white man of Northern European looks, about forty, long and bony, with fair skin, deep-set light eyes, an aquiline nose, hollow cheeks and short wavy dark-brown hair"}
MELT = "as he moves his face melts slowly into another man's face, a different nose, brow and mouth, soft for a moment in between, calmly, as if nothing had happened, his suit and his hands staying the same"
CUTS.update({
    "S8.1": {"wear": "s8", "stills": [4467, 4534], "windows": [4467, 4534], "prompt": f"A still wide shot at eye level from the end of {{look}}, the dance floor packed full of couples dancing West Coast Swing down to the far wall. {DIM25} {FLOOR25} {CLONES}. Among them, further back on the left, small, one single woman who is different: "
             f"{{follow}}, {HAIR}. In front of us large backs and profiles of the same man and the same woman. Over the middle of the floor hangs a big cream cloth banner with one short printed word; behind it a bulb-lit arch round a stage; strings of bulbs, some cold white, gilded balconies on both sides, "
             f"a stained coffered plaster ceiling with fans, plum walls, dark red drapes, tall windows and small tables with red chairs on the right, an old round wall clock on the left."},
    "S8.2": {"wear": "s8", "stills": [4568, 4650], "windows": [4568, 4650], "prompt": f"A still wide shot from the balcony of {{look}}, looking down on the dance floor packed full of couples dancing West Coast Swing in straight rows. {DIM25} {FLOOR25} {CLONES}. Near the front, right of the middle, one single woman who is different: {{follow}}, {HAIR}, with the same "
             f"man in the black suit. In front of them one perfectly straight thin line of pale green light lies on the boards. Strings of bulbs hang across the picture close to us, some cold white; on the left a gilded balcony with an iron rail, the same man in the black suit standing alone on it, an old "
             f"round wall clock above him; at the back a big cream cloth banner with one short printed word before a bulb-lit arch, a chandelier, plum walls; on the left small round tables and red chairs on a dark checked carpet."},
    "S8.3": {"wear": "s8", "stills": [4689, 4716, 4748], "windows": [4689, 4716, 4748], "faces": {"4689": W3["A"], "4716": W3["B"], "4748": W3["C"]}, "face": MELT, "prompt": f"A steady mid-shot from the waist up, long lens, shallow focus, the camera tracking slowly sideways, of a West Coast Swing couple in {{look}}. {DIM25} On the left, in "
             f"profile, a slim man of middle height, bare-headed, {{face}}, in a plain black suit jacket of dull wool with lapels, a white shirt and a dark grey tie, a plain gold signet ring on his right forefinger; on the right {{follow}}, facing him, {HAIR}. {CLOTH} They hold both hands low between them, {OPEN}. Out of focus "
             f"behind them the same man in the same black suit again and again, each with the same woman in a dark rust-red T-shirt with fair skin and short wavy dark-brown hair, all in the same step. At the back a dark plum wall with a wall lamp, a brown exit door with a dead, unlit sign over it, a grey-green coat on a coat stand, red chairs.", "keep_sign": True},
    "S8.3a": {"wear": "none", "stills": [4769], "windows": [4769], "prompt": f"A still shot from below, across {{look}}, up at a gilded plaster balcony with an iron rail. {DIM25} Behind the rail, side by side in one long row, stand fourteen copies of one single man, quite still, every one with bowed head, looking down at the dance floor below: {TWIN}; every one the same "
              f"man with the same face and the same bowed head, their hands on the rail or hanging. Behind them a plum wall with dark arched blind windows and water stains, in the middle an old round wall clock. Strings of bulbs along the rail, many of them cold white, a few amber; under the balcony wall lamps between "
              f"dark red drapes."},
    "S8.4": {"wear": "s8", "stills": [4850, 4911, 4955], "windows": [4850, 4911, 4955], "prompt": f"A steady full shot, the camera tracking slowly sideways, of a West Coast Swing couple in the middle of a packed dance floor in {{look}}. {DIM25} {FLOOR25} In the middle, sharp and clear, the one real person in the picture, {{follow}}, {HAIR}, in flat blue canvas shoes: she "
             f"turns once under the raised arm of her partner and faces him again. {CLOTH} Her partner on the left, seen from the side: {TWIN}. {CLONES}; their faces and their raised arms run softly into one another, a little smeared, a little out of focus. At the back a bar with a lit shelf of plain bottles, plum walls, "
             f"dark red drapes, red chairs, a cold white wall lamp."},
})
for s_ in [s for s in CUTS if s.startswith("S8")]:
    CUTS[s_]["year"] = "2026"
    CUTS[s_]["prompt"] = CUTS[s_]["prompt"].replace("{follow}", "{follow}, " + EURO)
    CUTS[s_]["negative"] = ", cardigan, sweater, knitwear, bright room, evenly lit, daylight, studio light, gaps between floorboards, wide planks, smooth seamless clothing, wig, hat, cap, beanie, beret, helmet, helmet hair, bob haircut, short hair on the woman in the blue shirt, crowd of different people, colourful clothes, shoe logos, bottle labels" + CUTS[s_].get("negative", "")
CUTS["S8.2"]["warp"] = {"floor": [[0, 1080], [0, 830], [560, 590], [900, 470], [1560, 470], [1920, 640], [1920, 1080]], "line": [[1130, 976], [1750, 1040]], "from": 4568, "full": 4660, "px": 22}
CUTS["S8.2"]["fix"] = {"4568": [[[806, 592], [818, 535], [845, 523], [860, 538], [880, 549], [896, 552], [896, 573], [872, 593], [868, 640], [864, 668], [830, 668], [826, 612]]]}      # (her own blue shirt)
CUTS["S8.3"]["fix"] = {"4689": [{"poly": [[424, 118], [458, 118], [458, 170], [430, 170]], "tint": [.55, .75, .95]}], "4716": [{"poly": [[428, 122], [484, 122], [484, 182], [428, 182]], "tint": [.30, .38, .44]}],
                       "4748": [{"poly": [[466, 128], [498, 128], [498, 170], [466, 170]], "tint": [.45, .56, .64]}]}                                                                          # (the exit sign dead here: its red shone through his hair)
CUTS["S8.4"]["fix"] = {"4850": [[[630, 150], [700, 148], [706, 170], [700, 215], [672, 238], [652, 238], [636, 222], [630, 200]]], "4955": [[[588, 150], [650, 148], [672, 165], [672, 215], [650, 235], [622, 240], [604, 236], [588, 215]]],
                       "4911": [[[934, 168], [986, 168], [990, 228], [936, 232]]]}                                                                                                             # (her face from our own render: the one that never changes; and the near copy's)
for s_ in ("S8.1", "S8.2"):
    CUTS[s_]["arms"] = {str(f): "sc" for f in CUTS[s_]["stills"]}
for s_, xy_, rx_, ry_, fr_ in (("S8.1", [290, 293], 46, 46, [4467, 4567]), ("S8.2", [417, 65], 50, 72, [4568, 4688])):                         # (the clock at four, its hands drifting: from our own render, the whole shot)
    CUTS[s_]["patch"] = [{"at": {str(f): xy_ for f in fr_}, "rx": rx_, "ry": ry_}]
CUTS["S8.4"]["patch"] = [{"at": {"4911": [955, 302], "4915": [981, 304], "4918": [940, 298], "4921": [937, 302]}, "rx": 72, "ry": 88, "fade": 2}]                      # (her face as she comes round: the take made a mask of it)
for s_ in ("S8.3", "S8.4"):
    CUTS[s_]["rings"] = f"renders/m5/look63/rings/{s_}"
    CUTS[s_]["rings_gold"] = 1.0
    CUTS[s_]["installed_from"] = f"renders/m5/look63/anim/{s_}/frames"
# S8.3 again, only for his head (the human, 2026-12-30: "let's try a stronger melt there [...] it's probably going to be lost at higher compression levels/smaller screens"): the same guide, other men, told apart by hair and outline and not by features alone; look.py melt lays their heads into the approved take
MEN8 = {"m2": "his face is that of a big, heavy white man of about sixty-five, a broad, round, fleshy face with full cheeks, thick, bushy, curly silver-white hair and a full, thick, bushy silver-white beard and moustache",
        "m3": "his face is that of a lean white man of about fifty, completely bald, a bare, smooth, pale, domed skull with only a shadow of shaved stubble, a long bony face, a big hooked nose and big ears"}
for m_, w_ in MEN8.items():                                                                                                   # (the words alone changed nothing: the generator keeps the guide's hair; so the guide itself has the other head: look51.py --man, heads.py)
    c_ = CUTS["S8.3" + m_] = {k: v for k, v in CUTS["S8.3"].items() if k not in ("rings", "rings_gold", "keep_sign")}
    c_.update({"like": "S8.3", "arms": {str(f): "sf" for f in c_["stills"]}, "installed_from": f"renders/m5/look65/anim/S8.3{m_}", "faces": {str(f): w_ for f in c_["windows"]}, "face": w_ + ", the same man from first to last",
               "prompt": c_["prompt"].replace("a slim man of middle height, bare-headed", "a man of middle height, bare-headed")})
CUTS["S8.3"]["melt"] = {"who": "lead3", "men": ["S8.3m2", "S8.3m3"], "at": [[4693, 4725], [4728, 4760]], "head": [-85, 5, 150], "crown": [1.0, 1.14], "calm": [None, [[4733, -0.58], [4745, -0.60], [4753, -0.655], [4757, -0.69], [4761, -0.75], [4768, -0.82]]], "px": 95, "sag": 0.35, "long": 0.13}      # (head: its middle from the brow, and its half height, in px at 1920)
for s_ in [k for k in SHIFT if k in CUTS and k.startswith("S6")]:                                                              # (the frame moved up so that his face is in it: their light from the plain render made again)
    CUTS[s_]["installed_from"] = f"renders/m5/look61/anim/{s_}/frames"

# the breakdown (2026): the news from outside, then the lights go and the floor stands still, hands joined. S9.1, S9.3, S9.4 and S9.6 are staged by scratch/m5_review/r64/ins64.py (blender/shotfix/look/r64)
for s_, a_, b_ in (("S9.1", 4972, 5052), ("S9.3", 5133, 5213), ("S9.4", 5214, 5294), ("S9.6", 5356, 5415)):
    CAM[s_] = {**CAM[s_], "status": "staged", "frames": [a_, b_], "ltx_window": [a_, a_ + -(-(b_ - a_) // 8) * 8], "main_couple": []}
NIGHT = "Night, dark, shot on fast film at the light that is there, nothing added; black stays black."
CUT_ = ("The power has failed: every lamp and bulb in the hall is dead. The only light is the cold white light of the street lamps outside, falling in through the tall windows along the far wall and lying on the boards; everything else sinks into black. "
        "Shot on fast film, grainy, nothing added.")
STAND = "Everybody has stopped in the middle of a step and stands quite still, joined hands held between them, like a stopped film; they only breathe"
CUTS.update({
    "S9.1": {"wear": "none", "arms": {"4972": "sf", "5036": "sf"}, "stills": [4972, 5036], "windows": [4972, 5036], "prompt": f"A shot from outside, in heavy rain, of one tall old sash window upstairs in a wet dark red brick wall, the camera drifting very slowly closer. {NIGHT} The panes are covered with rain: hundreds of drops that catch the light and crooked running streams that bend and blur what is behind them. Rain falls in fine "
             f"bright streaks through the cold white street light that grazes the wall; the old bricks are uneven, weathered and sooty, shining wet, with crumbling mortar; water drips from the stone sill. Behind the wet glass, in dim amber light, an old ballroom crowded with couples dancing: the same slim man in a plain black suit and the same woman in a dark rust-red T-shirt, both white, with short wavy dark-brown hair, "
             f"again and again, all in the same step; behind them plum walls, a wall lamp, a gilded balcony, strings of small bulbs, a dark red drape at the window's side.", "negative": ", smoke, steam, fire, flames, snow, sign, letters, text, broken glass, daylight, blue hour, clean new bricks"},
    "S9.2": {"wear": "s9", "stills": [5053, 5108], "windows": [5053, 5108], "prompt": f"A still wide shot at eye level from the corner of {{look}}, past an old black video camera with a round lens and a small red recording light, on a tripod close to us, out of focus, filming the dance floor packed with couples dancing West Coast Swing. {DIM25} {FLOOR25} {CLONES}. "
             f"On the left small round tables with dark red cloths and red chairs on a dark checked carpet, an exit door; over the floor the pale back of a big hanging cloth banner, blank; strings of bulbs, many cold white, a gilded balcony all round, an old round wall clock high up on the right, plum walls, dark red drapes.",
             "negative": ", cameraman, photographer, person holding the camera, writing on the banner"},
    "S9.3": {"wear": "none", "stills": [5133], "windows": [5133], "arms": {"5133": "sf"}, "seeds": {"5133": 140}, "prompt": f"A view out of an old tall window upstairs, dark red velvet drapes on both sides, soft and out of focus, a dark wooden frame. {NIGHT} It rains outside; small clear drops of water sit on the outer side of the window pane, and a few thin streams run down it; the room, the frame and the drapes are dry. Outside, below, the dark wet roofs of a small town with a few lit "
             f"windows; beyond them black flat fields; and on the horizon, alone, very wide and low, one huge building without a single window, grey ribbed metal walls washed by a row of cold white floodlights, rows of cooling units on its flat roof, thin vapour over it, small red warning lights. Low heavy cloud, faintly lit from below by "
             f"the building. A real place, plain and still, nobody in the picture.", "negative": ", people, person, sign, logo, letters, text, skyscrapers, city skyline, castle, chimney smoke, fire, moon, stars, neon, snow, snowflakes, confetti, dust, floating specks, white blots"},
    "S9.4": {"wear": "none", "stills": [5214], "windows": [5214], "arms": {"5214": "sf"}, "prompt": f"A still wide shot across a wet ploughed field of one huge, very wide and low building without a single window. {NIGHT} Grey ribbed metal walls washed by a row of cold white floodlights, long rows of big cooling units with fans on its flat roof, "
             f"thin vapour drifting off them, one small red warning light on a mast, a chain-link fence and a wet service road before it that mirrors the floodlights; in front of us dark wet earth in long furrows with cold light in the puddles. Low heavy cloud, faintly lit from below. Fine rain in the light. A real place, plain, "
             f"nobody in the picture.", "negative": ", people, person, cars, trucks, sign, logo, letters, text, windows, houses, trees in front, moon, stars, neon, fire, chimney smoke, snow"},
    "S9.5": {"wear": "s9", "stills": [5295, 5336, 5348], "windows": [5295, 5329, 5343], "faces": {"5295": DIM25 + " All of them dance, in the same step", "5329": DIM25 + " All of them dance, in the same step", "5343": CUT_ + " " + STAND + ": black silhouettes before the pale windows"}, "face": DIM25 + " They dance; then, at the very end, all lamps go out at once, everybody stops in the middle of the step and stands still, black silhouettes before the pale windows",
             "prompt": f"A still shot at chest height across the dance floor of {{look}}, packed with couples doing West Coast Swing. {{face}}. {FLOOR25} {CLONES}. In front of us backs and profiles of the same man and the same woman. On the upper left hangs a big cream cloth banner with one short printed word; along the far wall tall "
             f"windows with dark red drapes and a brick house across the street in cold lamplight, a gilded balcony with bulbs along it, wall lamps, red chairs."},
    "S9.6": {"wear": "none", "arms": {"5356": "sf"}, "stills": [5356], "windows": [5356], "prompt": f"A still mid-shot from the side of an old DJ behind his table on the side of the stage of an old ballroom at night, long lens, shallow focus. The power has failed, the hall is black; the only light is the green glow of the page on his open laptop, falling on his face from below and in front. A very old white "
             f"man, about eighty, thin and stooped, his face covered in deep wrinkles, loose skin at the throat, age spots, a big straight nose, sunken cheeks, big ears and thin white hair combed back over a balding head, in an ordinary worn cotton shirt with thin stripes, creased at the elbow; both hands resting on the table by an old mixing desk. He stands quite still and looks past the laptop, out into the dark hall, "
             f"calm, attentive, unsmiling; he only breathes and blinks once. The laptop at the lower left, half turned to us, its screen a plain pale page with a green bar. Behind him a dark velvet curtain rimmed with green light; on the left, almost black, a pillar and a staircase with a white rail.",
             "negative": ", young man, middle-aged man, dark hair, smooth skin, beard, glasses, headphones, smile, laptop logo, second person, warm light, orange light, hall lights on, blood"},
    "S9.7": {"wear": "s9", "stills": [5416], "windows": [5416], "arms": {"5416": "sc"}, "prompt": f"A still shot at chest height across the dance floor of {{look}}. {CUT_} {STAND}: near us and far off the black silhouettes of couples before the pale windows, thin rims of cold light on their shoulders, hair and joined hands: the same slim white man in a plain black suit and the same "
             f"white woman in a dark rust-red T-shirt, both with short wavy dark-brown hair, again and again. On the upper left the corner of a big hanging cloth banner, dark; along the far wall tall windows with dark red drapes, a brick house across the street behind the wet glass, dead wall lamps, a red chair. The light shines on the worn boards.",
             "negative": ", lamps on, bulbs lit, warm light, moonbeams, fog, walking, dancing, zombies, blood"},
    "S9.8": {"wear": "s9b", "stills": [5538], "windows": [5538], "prompt": f"A very close still shot of the joined hands of a couple at waist height in a dark hall, long lens, very shallow focus, no faces in the picture. The power has failed; one narrow sliver of cold white street light falls on their hands, everything round them is almost black. On the left a man's arm in a plain "
             f"black wool suit sleeve with a white shirt cuff, his bare right hand held sideways, the thumb straight up and clear, a plain gold signet ring on the forefinger; on the right a woman's arm in a dark blue-violet cotton shirt, the cuff buttoned, her hand laid lightly over his fingers. Nobody grips. Ordinary skin with fine lines, veins, "
             f"knuckles and short plain nails, worn cloth. They stand quite still. Behind them, soft and dark, other couples stand still.", "negative": ", extra fingers, fused fingers, claws, long nails, nail polish, wound, cut, scar, blood, bruise, second ring, bracelet, watch, handshake, moving hands"},
    "S9.9": {"wear": "s9b", "frames": [5700, 5788], "cut": [5700, 5781], "stills": [5700], "windows": [5700], "prompt": f"A close still shot in profile, long lens, very shallow focus, of {{follow}}, {HAIR}, standing in a black hall. The power has failed; the only light is the cold bluish-white glow of a phone screen lying somewhere low in front of her, out of the picture: it lights her face from below and "
             f"in front, her throat and the front of her shirt; her hair and everything behind her sink into black. She holds her head up, looks straight ahead past us, calm, tired, her mouth closed; she doesn't move, she only breathes. Ordinary skin with fine lines and pores. Far behind, almost invisible, others stand still.",
             "negative": ", smile, tears, crying, open mouth, phone in the picture, warm light, make-up, earrings, bright background, blood"},
})
for s_ in [s for s in CUTS if s.startswith("S9")]:
    CUTS[s_]["year"] = "2026"
    CUTS[s_]["prompt"] = CUTS[s_]["prompt"].replace("{follow}", "{follow}, " + EURO)
    CUTS[s_]["negative"] = ", daylight, studio light, smooth seamless clothing, cardigan, sweater, hat, cap, helmet hair, crowd of different people, colourful clothes" + CUTS[s_].get("negative", "")
CUTS["S9.5"]["arms"] = {"5348": "sc"}
OV = lambda x, y, u, v: [[round(x + u * __import__("math").cos(i * .3927)), round(y + v * __import__("math").sin(i * .3927))] for i in range(16)]      # (an oval outline: a face)
CUTS["S9.5"]["fix"] = {"5295": [OV(*q) for q in ((78, 352, 14, 18), (222, 370, 13, 16), (175, 382, 12, 14), (287, 373, 11, 13), (319, 375, 9, 11), (343, 350, 20, 28), (478, 365, 14, 18), (430, 372, 11, 14), (523, 377, 8, 11), (537, 383, 11, 14),
                                                 (610, 372, 9, 12), (1182, 343, 22, 30), (1152, 357, 14, 16), (982, 370, 9, 12), (1018, 378, 10, 12))],
                       "5336": [OV(*q) for q in ((73, 353, 14, 20), (339, 350, 17, 24), (287, 374, 9, 12), (982, 374, 9, 12), (1150, 365, 14, 14))]}      # (faces of the small men and women smeared or another man's: from our own render)
LAMP = {"tint": [.12, .10, 1.0]}
CUTS["S9.2"]["fix"] = {"5053": [{"poly": OV(753, 440, 12, 12), **LAMP}],
                       "5108": [[[745, 300], [875, 300], [862, 350], [835, 375], [800, 388], [760, 378], [742, 350]], [[1250, 315], [1280, 315], [1280, 450], [1255, 450], [1248, 380]], [[1106, 312], [1136, 312], [1136, 352], [1106, 352]],
                                *(OV(*q) for q in ((1164, 325, 22, 30), (890, 348, 17, 22), (1034, 339, 13, 17), (1228, 341, 16, 20))),
                                {"poly": [[855, 440], [930, 440], [935, 600], [855, 600]], "hue": 1.0}, {"poly": OV(754, 439, 12, 12), **LAMP}, {"poly": OV(745, 466, 17, 17), "tint": [.45, .38, .42]}]}      # (strangers in the far rows, one man older than before; the camera's recording lamp is red)
CUTS["S9.8"]["mosh"] = {"hers": "renders/m5/look64/skin2/S9.8/hers", "his": "renders/m5/look64/skin2/S9.8/his", "tool": "pdrop_still", "args": ["--bands", "17", "--tugs", "5541:48:0,5546:-36:0,5551:72:0,5557:-48:0,5563:96:0,5570:-60:0,5581:72:0,5586:-48:0,5591:96:0,5597:-72:0,5603:60:0", "--stray", "0.0", "--ec", "favor_inter", "--loose", "--thr", "4", "--open", "--q", "29", "--clean", "5577,5611"]}
CUTS["S9.5"]["still_from"] = {"from": 5346, "still": 5348}
CUTS["S9.8"]["erase"] = {"poly": [[862, 409], [870, 392], [886, 362], [902, 358], [924, 382], [922, 398], [912, 421], [896, 445], [891, 435], [888, 422], [882, 414]], "below": 70, "reach": 14}
CUTS["S9.9"]["erase"] = {"poly": [[-40, 355], [112, 355], [118, 480], [84, 520], [66, 574], [-40, 574]], "below": 40, "reach": 40}      # (a stray blurred light at the edge of the frame, with nothing in the plan of the hall behind it)
CUTS["S9.9"]["black"] = [5615, 5699]      # (the darkness before her phone wakes: the installed frames held that light and nothing else)
CUTS["S9.9"]["wake"] = {"from": 5700, "light": [.10, .34, .66, .88]}
CUTS["S9.8"]["rings"], CUTS["S9.8"]["rings_gold"] = "renders/m5/look64/rings/S9.8", 1.0
for s_ in ("S9.1", "S9.2", "S9.3", "S9.4", "S9.6", "S9.9"):
    CUTS[s_]["installed_from"] = f"renders/m5/look64/{'light' if s_ in ('S9.2', 'S9.4') else 'light2'}/{s_}"
CUTS["S9.6"]["screen"] = {"corners": "scratch/m5_review/r64/corners_S9.6.json", "feed": "renders/m5/look64/page", "gain": .5, "grow": 1.022}
CUTS["S9.1"]["rain"] = {"corners": "scratch/m5_review/r64/pane_S9.1.json", "size": [1.3, 2.6], "drops": 2600, "r_mm": 4.2, "runs": 26, "bend": 20, "light": [-.8, -.6], "glint": .10, "bars": [[1, 0, .055], [1, 1, .035], [1, .5, .03], [0, .455, .018], [0, 1, .02]], "air": 420, "air_k": .05}
CUTS["S9.3"]["rain"] = {"corners": "scratch/m5_review/r64/pane_S9.3.json", "size": [1.3, 2.6], "drops": 1100, "r_mm": 3.4, "runs": 12, "bend": 18, "light": [-.3, .95], "glint": .035, "bars": [[1, 0, .02], [1, 1, .03], [0, 1, .012]]}
CUTS["S9.4"]["pulse"] = {"stem": "audio/stems/3 Bass.aif", "low": .55, "high": 1.55, "over": .06}

# the final chorus (2026): a new partner every two counts, she the only constant. A montage shot is cut in pieces, one for each partner (S11.1k0: scripts/m5/animatic.py montage_jobs); S11.5 and S11.6 are staged by blender/shotfix/look/r68/ins68.py. Guides: r68/q1.sh
for s_, a_, b_ in (("S12.1", 7079, 7159), ("S12.2", 7160, 7260), ("S12.2w", 7261, 7421), ("S12.3h", 7418, 7610), ("S12.3m", 7418, 7610), ("S12.3n", 7418, 7610), ("S11.1k0", 6270, 6310), ("S11.1k6", 6311, 6350), ("S11.2k5", 6351, 6391), ("S11.2k4", 6392, 6430), ("S11.3k3", 6431, 6511), ("S11.3ak5", 6360, 6376), ("S11.3ak0", 6280, 6296), ("S11.3ak4", 6400, 6416), ("S11.3ak6", 6325, 6341), ("S11.4", 6512, 6592), ("S11.5", 6593, 6673), ("S11.6", 6674, 6753), ("S11.6ak2", 6754, 6794), ("S11.6ak6", 6795, 6814), ("S11.7", 6815, 6915), ("S11.7a", 6916, 7017), ("S11.8", 7018, 7078), ("S11.8a", 7048, 7067)):
    CAM[s_] = {**CAM.get(s_, {}), "status": "staged", "frames": [a_, b_], "ltx_window": [a_, a_ + -(-(b_ - a_) // 8) * 8], "main_couple": []}
RING11 = "a plain gold signet ring on his right forefinger"
OPEN4 = "the tall woman's hands sideways with both thumbs straight up and clear, the other woman's fingers hooked lightly over them, nobody gripping"
MONT = lambda who, move, ring=RING11: (f"A steady mid-shot, long lens, the camera tracking slowly sideways, of a West Coast Swing couple in the middle of a packed dance floor in {{look}}. {DIM25} {FLOOR25} On the left, seen from the side and a little from behind, {{follow}}, {HAIR}, facing right. {CLOTH} On the right, facing her, {who}, {ring}. "
                                         f"{move} They hold both hands low between them, {OPEN if ring == RING11 else OPEN4}. {CLONES}; they are out of focus. At the back a stage with a pale blank screen, a line of white bulbs, plum walls, small wall lamps, dark red drapes, tall windows.")
HAIR11 = [[757, 120], [762, 105], [780, 89], [800, 82], [826, 83], [850, 93], [868, 107], [878, 130], [875, 158], [862, 177], [850, 192], [843, 200], [842, 182], [850, 166], [848, 149], [836, 146], [820, 151], [812, 147], [800, 126], [786, 121], [772, 116]]          # (black, not fair)
BROWN = [40, 16, 21]          # (the man in the T-shirt: his hands were brown and his arms and face pale)
K95 = [[[732, 102], [746, 101], [768, 112], [776, 136], [788, 140], [798, 131], [809, 134], [809, 150], [802, 164], [808, 184], [814, 192], [780, 216], [761, 222], [759, 198], [742, 191], [733, 178], [729, 156], [724, 148], [729, 130]],
       [[704, 290], [716, 298], [716, 372], [706, 392], [692, 398], [718, 398], [804, 386], [810, 340], [814, 302], [858, 300], [852, 396], [836, 424], [700, 430], [636, 430], [622, 404], [618, 378], [668, 362], [690, 316]]]
K11 = [[[758, 122], [772, 116], [800, 124], [816, 152], [832, 146], [848, 150], [846, 170], [840, 184], [842, 206], [850, 220], [820, 242], [788, 252], [784, 226], [766, 212], [758, 186]],
       [[712, 330], [740, 358], [740, 372], [716, 398], [692, 420], [720, 424], [796, 414], [818, 400], [830, 338], [856, 328], [880, 330], [874, 370], [860, 428], [846, 448], [780, 458], [640, 456], [620, 440], [618, 420], [632, 408], [600, 424], [576, 424], [564, 392], [556, 364], [566, 364], [604, 398], [664, 392], [690, 350]]]
HELMET = ", bowl cut, smooth cap of hair, hair like a helmet, plastic skin, purple skin, grey skin, mannequin, doll, video game character"          # (the man in the T-shirt: human interventions 155)
P11 = {"k0": "a slim white man of about thirty-five with fair skin, a narrow, clean-shaven face and short straight black hair, in a dark plum cotton shirt open at the collar with long sleeves and worn black jeans with a black belt",
       "k2": LEAD2, "k3": LEAD3,
       "k4": "a tall Black woman of about fifty-five with dark brown skin, a calm lined face and short, coarse, slightly untidy grey hair cut to the jaw, black and silver strands mixed, some of them lifting, a loose side parting, in a worn olive-green cotton shirt with long sleeves, a black belt and dark olive trousers",
       "k5": "a slim Black man of about forty with very dark brown skin, a serious face and short black hair, in a black cotton shirt with thin pale yellow-green vertical stripes and plain plum trousers",
       "k6": "a slim young man of about twenty-five with warm brown skin, pores and a faint sheen of sweat on it, an oval, clean-shaven face and short black hair cut close at the sides, untidy curls on top with single strands standing out against the light, in a plain mauve cotton T-shirt and dark mauve trousers, his forearms bare"}
WH = {"a": "He stands with his back half to us on the right, his head bent down to the side of hers, his lips close at her ear as if he whispered to her; she stands behind him on the left and looks past him, calm, away",
      "b": "he on the left with his back half to us, his head beside hers, she on the right with one hand on his arm, looking away from him to the right, calm and tired",
      "c": "he faces us and bends his head down over her shoulder to her ear, his eyes lowered; she stands close before him with her back to us, her long smooth dark-brown hair falling down her back"}
RINGCUT = lambda arm, hand: (f"A very close shot of the joined hands of a dancing couple at waist height, long lens, very shallow focus, no faces in the picture, in {{look}}. {DIM25} On the left {arm}; {hand} held sideways, palm half up, the thumb straight up and clear; on the right a woman's arm in a dark blue cotton shirt, the cuff buttoned, "
                                    f"her hand with fair skin laid lightly over the fingers. Nobody grips. Ordinary skin with fine lines, veins, knuckles and short plain nails, worn cloth. Their other two hands, held the same way, are out of focus behind. Far behind them, soft, the dark boards and legs of other dancers.")
NORING = ", extra fingers, fused fingers, claws, long nails, nail polish, wound, cut, scar, blood, bruise, ring, jewellery, bracelet, watch, handshake"
CUTS.update({
    "S11.3ak5": {"wear": "f5", "stills": [6360], "windows": [6360], "arms": {"6360": "sf"}, "prompt": RINGCUT("a slim man's body and arm in a black cotton shirt with thin pale yellow-green vertical stripes", "his bare right hand with very dark brown skin"), "negative": NORING},
    "S11.3ak0": {"wear": "f0", "lift": 4., "stills": [6280], "windows": [6280], "arms": {"6280": "sf"}, "prompt": RINGCUT("a man's arm in a dark plum cotton shirt sleeve", "his bare right hand with fair skin"), "negative": NORING},
    "S11.3ak4": {"wear": "f4", "stills": [6400], "windows": [6400], "arms": {"6400": "sf"}, "prompt": RINGCUT("a woman's arm in a worn olive-green cotton shirt sleeve", "her bare, strong right hand with dark brown skin, lined, fifty-five years old"), "negative": NORING},
    "S11.3ak6": {"wear": "f6", "stills": [6325], "windows": [6325], "arms": {"6325": "sf"}, "prompt": RINGCUT("a young man's bare forearm with brown skin and a plain mauve cotton T-shirt", "his bare right hand with brown skin"), "negative": NORING},
    "S11.1k0": {"wear": "f0", "stills": [6270, 6294], "windows": [6270, 6294], "prompt": MONT(P11["k0"], "They dance on the spot, leaning a little away from each other. Behind her, out of focus, a tall Black man in a black shirt with thin sea-green stripes and khaki trousers.")},
    "S11.1k6": {"negative": HELMET, "wear": "f6", "arms": {"6311": "sf"}, "fix": {"6311": [*({"poly": q, "skin": BROWN} for q in K11), {"poly": HAIR11, "tint": [.50, .47, .50]}]}, "stills": [6311], "windows": [6311], "prompt": MONT(P11["k6"], "She comes in towards him.")},
    "S11.2k5": {"wear": "f5", "stills": [6351, 6375], "windows": [6351, 6375], "prompt": MONT(P11["k5"], "They stand close and their palms push softly against each other.")},
    "S11.2k4": {"wear": "f4", "stills": [6392], "windows": [6392], "prompt": MONT(P11["k4"], "Their palms push softly against each other and she moves away.", "a plain gold signet ring on the right forefinger")},
    "S11.3k3": {"wear": "f3", "stills": [6431, 6463, 6495], "windows": [6431, 6463, 6495], "prompt": MONT(P11["k3"], "She settles back at the end of her steps, arms long, leaning a little away from him.")},
    "S11.6ak2": {"wear": "f2", "stills": [6754, 6778], "windows": [6754, 6778], "prompt": MONT(P11["k2"], "They dance on the spot, leaning a little away from each other.")},
    "S11.6ak6": {"negative": HELMET, "wear": "f6b", "arms": {"6795": "sf"}, "fix": {"6795": [{"poly": K95[0], "skin": [44, 15, 18], "all": True}, {"poly": K95[1], "skin": BROWN}]}, "stills": [6795], "windows": [6795], "prompt": MONT(P11["k6"], "She comes in towards him.")},
    "S11.4": {"wear": "fd4", "stills": [6512], "windows": [6512], "arms": {"6512": "sc"}, "mood": ["--tint", "420", "--own-lamps"], "prompt": f"A still shot from high above, straight down on the dance floor of {{look}}. {DIM25} {FLOOR25} Couples dance West Coast Swing in perfectly even rows, seen from above: the tops of their heads, shoulders, arms, joined hands and shoes, long soft shadows on the boards. {CLONES}. "
              f"In the middle one couple dances along a perfectly straight thin line of pale green light that lies on the boards: {{follow}}, {HAIR}, and a man in a black shirt with thin sea-green stripes. A string of bulbs, many cold white, hangs across the picture under us."},
    "S11.5": {"wear": "none", "stills": [6593], "windows": [6593], "arms": {"6593": "sf"}, "seeds": {"6593": 140}, "prompt": f"A view down a long, narrow, empty old corridor at night, the camera walking slowly forward at eye level. {NIGHT} Dark plum painted walls with water stains and scuffs, a dark dado rail and skirting, a stained low plaster ceiling, a worn dark carpet with a faded plum check pattern, threadbare along the middle. Small gilded wall lamps "
              f"with two candle bulbs each, one after another on both walls: some amber, some cold white, some dead. At the far end a closed brown panelled door with a brass kick plate and a small dark notice on it, a small red exit sign glowing above it. Nobody there. A real, ordinary, neglected place.", "negative": ", people, person, figure, hotel numbers, side doors, windows, open door, cable, wire, cord on the floor, wall switch, daylight, clean new paint, blood, horror film"},
    "S11.6": {"wear": "none", "stills": [6674], "windows": [6674], "arms": {"6674": "dust"}, "prompt": f"A close, almost still shot of a long double-breasted overcoat of heavy sage-green wool with dark buttons, its collar fallen open, hanging empty by its loop from a brass hook, forgotten there for ten years and thick with dust, in a corner by the exit of an old ballroom at night. {NIGHT} The dust lies on it "
              f"like dirty grey snow: a thick, matted, furry crust of pale grey house dust and lint covers the top of its collar, its lapels, its shoulders and the tops of its sleeves, clumped along every seam and edge and on the pocket flap, so that the sage-green wool shows only lower down and in the folds. Grey cobwebs with dust in them hang from the collar to the hook and to the wall. The black coat behind it is "
              f"furred with the same grey dust. Dust motes float in the amber lamp light that falls from the upper left. A white envelope sticks out of its pocket, still sealed, its edge yellowed, dust along its top. On the left a brown panelled door with a brass handle and a small dark notice in a wooden frame. A bare plum-brown wall. Nobody there.", "negative": ", person, hands, frost, mould, spider, rat, new coat, clean coat, freshly brushed cloth, beige trench coat, khaki, hangers, open envelope"},
    "S11.7": {"wear": "none", "stills": [6815, 6895], "windows": [6815, 6895], "arms": {"6815": "sc", "6895": "sc"}, "prompt": f"A still wide shot from the balcony of {{look}}, looking down the hall on the dance floor packed full of couples dancing West Coast Swing in straight rows, all in unison. {DIM25} {FLOOR25} {CLONES}. Strings of bulbs hang across the picture close to us, many of them cold white; on the left a gilded balcony with an iron rail, "
              f"the same man in the black suit standing alone on it, an old round wall clock above him; at the back a big cream cloth banner with one short printed word before a bulb-lit arch, a chandelier, plum walls with dark arched windows; on the left small round tables and red chairs on a dark checked carpet."},
    "S11.7a": {"wear": "none", "stills": [6916, 6996], "windows": [6916, 6996], "arms": {"6916": "st", "6996": "st"}, "prompt": f"A still shot from the balcony of {{look}}, over its dark iron rail with one glowing bulb close to us, down on the dance floor full of couples dancing West Coast Swing in straight rows, all in unison. {DIM25} {FLOOR25} {CLONES}. At the top the lower corner of a big cream cloth banner with one short printed word; behind it a purple carpet with "
               f"small tables and red chairs, dark red drapes and tall windows."},
    "S11.8": {"wear": "fd8", "stills": [7018, 7042, 7066], "windows": [7018, 7042, 7062], "faces": {"7018": WH["a"], "7042": WH["b"], "7062": WH["c"]}, "face": WH["a"] + ". Then, still close, he turns her round past him, " + WH["b"] + ". At the end " + WH["c"],
              "prompt": f"A close shot from above, long lens, very shallow focus, of a West Coast Swing couple dancing close in {{look}}. {DIM25} The man is {LEAD1.replace('{face}', CURL(FACE['A']))}; the woman is {{follow}}, {HAIR}. {{face}}. {CLOTH} Behind them nothing but dull worn boards and, far out of focus, the dark trouser legs and shoes of other dancers.", "negative": ", kiss, kissing, embrace from behind, light skin on the man in the striped shirt"},
    "S11.8a": {"wear": "fd8", "stills": [7048, 7056], "windows": [7048, 7056], "arms": {"7048": "sf", "7056": "sf"}, "prompt": f"A very close shot at hip height, long lens, very shallow focus, of a couple dancing close in {{look}}, no faces in the picture. {DIM25} On the left the back and hip of a man in a long-sleeved black cotton shirt with thin sea-green vertical stripes and worn khaki cotton trousers; on the right the hip of a woman in a navy cotton shirt, a black belt and "
               f"blue jeans. Small folded notes of plain white paper, each folded twice and still closed, spill one after another from the back pocket of his trousers and fall down along his leg. Real worn cloth with creases, seams and stitching. Behind them the dull boards of the floor, out of focus.", "negative": ", writing on the paper, letters, banknotes, money, feathers, tissue, cigarette packets, open letters, faces"},
})
for s_ in [s for s in CUTS if s.startswith("S11")]:
    CUTS[s_]["year"] = "2026"
    CUTS[s_]["prompt"] = CUTS[s_]["prompt"].replace("{follow}", "{follow}, " + EURO)
    CUTS[s_]["negative"] = ", cardigan, sweater, knitwear, bright room, evenly lit, daylight, studio light, gaps between floorboards, wide planks, smooth seamless clothing, wig, hat, cap, beanie, beret, helmet, helmet hair, bob haircut on the woman in the blue shirt, short hair on the woman in the blue shirt, crowd of different people, colourful clothes, shoe logos" + CUTS[s_].get("negative", "")
    CUTS[s_]["installed_from"] = f"renders/m5/look68/light/{s_}"
# S11.6's still ("dust"): the VACE still of seed 140 with the dust from a FLUX.2 edit of it (blender/shotfix/look/r68/dust68.py), 72 : 28, softened
CUTS["S11.8"]["fix"] = {"7018": [{"poly": [[950, 590], [1225, 680], [1225, 719], [925, 719], [925, 640]], "shift": [0, -125]}]}          # (a strip of red tape the generator laid on the floor)
CUTS["S11.2k4"]["fix"] = {"6392": [{"poly": [[769, 36], [735, 48], [712, 80], [705, 120], [716, 172], [725, 205], [692, 245], [655, 372], [684, 388], [755, 400], [760, 462], [866, 444], [928, 408], [921, 350], [884, 215], [838, 172], [838, 100], [816, 50]], "from": "sf_s139"}]}          # (she herself from the freer still: real hair and an ordinary shirt)
CUTS["S11.8a"]["fix"] = {"7056": [[[0, 0], [272, 0], [282, 175], [305, 255], [372, 262], [420, 375], [470, 470], [478, 560], [470, 719], [0, 719]]]}          # (the floor from our render: the generator had put carved wood there)
CUTS["S11.2k4"]["negative"] = CUTS["S11.2k4"]["negative"].replace(", wig", "").replace(", bob haircut on the woman in the blue shirt, short hair on the woman in the blue shirt", "")          # (her partner here has a silver bob)
for s_ in ("S11.1k0", "S11.1k6", "S11.2k5", "S11.2k4", "S11.3k3", "S11.6ak2", "S11.6ak6", "S11.8", "S11.3ak5", "S11.3ak0", "S11.3ak4", "S11.3ak6"):
    CUTS[s_]["rings"], CUTS[s_]["rings_gold"] = f"renders/m5/look68/ringset/{s_}", 1.0
CUTS["S11.6"]["boards"] = "scratch/m5_review/r68/boards_S11.6.json"                                                 # (the cover card and the envelope: a generator doesn't spell)
CUTS["S11.7"]["patch"] = [{"at": {"6815": [340, 120], "6915": [340, 120]}, "rx": 54, "ry": 80}]                  # (the clock, its hands running twelve hours in the shot: from our own render)

# the outro (2026): the partner who whispered. Guides: blender/shotfix/look/r69/q1.sh
OUTRO = {"a": "She stands close against him with her back to us, her hair falling down her back, his hand on her back, his face over her shoulder, eyes lowered",
         "b": "He has let her out to arm's length; he stands with his back to us, she faces us beside him and looks up at him, awake, quiet, unsmiling",
         "c": "He stands on the right with his back to us; she stands in front of him on the left, facing us, one hand held low in his, and looks past him, calm and tired"}
CUTS.update({
    "S12.1": {"wear": "fd12a", "stills": [7079, 7103, 7111, 7159], "windows": [7079, 7103, 7111, 7143], "faces": {"7079": OUTRO["a"], "7103": OUTRO["b"], "7111": OUTRO["b"], "7143": OUTRO["c"]}, "face": OUTRO["a"] + ". Slowly he lets her out of the hold and turns with her. " + OUTRO["c"],
              "prompt": f"A slow, almost still mid-shot, long lens, of a West Coast Swing couple in the middle of a packed dance floor in {{look}}. {DIM25} {FLOOR25} The man is {LEAD1.replace('{face}', CURL(FACE['A']))}; the woman is {{follow}}, {HAIR}, in blue jeans. {{face}}. {CLOTH} {CLONES}; they are out of focus. "
              f"Behind them a wall of dark red drapes with small wall lamps, small tables, above it a carved gilded balcony front, strings of bulbs under a dark ceiling, the pale corner of a blank screen at the upper right.", "negative": ", kiss, kissing, light skin on the man in the striped shirt"},
    "S12.2": {"wear": "fd12b", "stills": [7160, 7240], "windows": [7160, 7240], "prompt": f"A still full-length shot at night of a West Coast Swing couple at the end of their steps on a packed dance floor in {{look}}. {DIM25} The couple stand in shadow against the lamps behind them, nearly silhouettes, one patch of white light on the boards at their feet. {FLOOR25} On the left, seen from the side, "
              f"{LEAD1.replace('{face}', CURL(FACE['A']))}, facing right; on the right, seen from the side, {{follow}}, {HAIR}, in blue jeans and flat dark shoes, facing him. She has settled back with her knees soft, leaning away from him, one hand held low in his between them, the other in front of her. {CLOTH} {CLONES}; they are out of focus. "
              f"At the back a long bar with shelves of bottles under small lamps, plum walls, wall lamps, small tables and red chairs.", "negative": ", high heels, light skin on the man in the striped shirt"},
})
for s_ in ("S12.1", "S12.2"):
    CUTS[s_].update(year="2026", prompt=CUTS[s_]["prompt"].replace("{follow}", "{follow}, " + EURO), negative=CUTS["S11.8"]["negative"].replace(", kiss, kissing, embrace from behind, light skin on the man in the striped shirt", "") + CUTS[s_]["negative"], installed_from=f"renders/m5/look69/light/{s_}", rings=f"renders/m5/look69/ringset/{s_}", rings_gold=1.0)

for s_ in ("S12.1", "S12.2"): CUTS[s_]["arms"] = {str(f): "sc" for f in CUTS[s_]["stills"]}                    # (looser, she became another woman and the copies different people)
CUTS["S12.1"]["fix"] = {"7103": [[[612, 432], [625, 402], [650, 400], [680, 394], [680, 450], [652, 460], [622, 460], [612, 448]]], "7111": [[[655, 396], [677, 396], [679, 500], [648, 500], [655, 440]], [[550, 268], [574, 262], [590, 276], [600, 312], [594, 336], [572, 346], [552, 336]]], "7159": [[[524, 296], [540, 282], [560, 284], [571, 300], [571, 326], [560, 347], [544, 351], [530, 340], [524, 318]]]}          # (her own face, and the hands on the turn, from our render: the generator had made one lump of them, and wet red streaks beside his sleeve)
# the ending's wide (S12.2a and S12.3 up to 7417): the lead is another partner on every beat (decisions 248, 249). The guide changes hard on the beat (blender/shotfix/look/r69/wide_asm.py), one still in the middle of every partner's beat
WP = {"7261": LEAD1.replace("{face}", CURL(FACE["A"])), "7283": LEAD3 + ", " + RING11, "7304": LEAD2 + ", " + RING11, "7325": P11["k0"] + ", " + RING11, "7345": P11["k6"] + ", " + RING11,
      "7366": "a slim man of about forty with brown skin, a serious, clean-shaven face and short, thick, dark wavy hair, in a black cotton shirt with thin dark red vertical stripes, open at the collar, with long sleeves, and worn blue jeans, " + RING11,
      "7386": f"{TWIN}, {RING11}", "7405": LEAD1.replace("{face}", CURL(FACE["A"]))}
CUTS["S12.2w"] = {"wear": "none", "year": "2026", "stills": [7261, 7293, 7309, 7333, 7357, 7373, 7389, 7413], "windows": [7261, 7283, 7304, 7325, 7345, 7366, 7386, 7405], "faces": WP, "face": "a man with an ordinary, calm face",
    "prompt": f"A mid-shot at night, the camera drifting very slowly closer, of a West Coast Swing couple on a packed dance floor in {{look}}. {DIM25} In the middle, facing us, {{face}}; his left hand is held out low, palm up, to the woman, his right arm hangs beside him, its fingers loosely curled. At the right edge, close to us and with her back to us, {{follow}}, {HAIR}; her face can't be seen; "
              f"her hand lies in his. {CLOTH} {CLONES}; they are out of focus. {FLOOR25} Behind them plum walls with small wall lamps, dark red drapes and tall old sash windows; outside, across a dark street, a brick house with two lit windows, one of them blue. Above, a carved gilded balcony front and strings of bulbs, some cold white. On the right a brown door with a small red exit sign.",
    "negative": CUTS["S11.8"]["negative"].replace(", kiss, kissing, embrace from behind, light skin on the man in the striped shirt", "") + ", woman's face, dark windows, daylight outside", "installed_from": "renders/m5/look69/light/S12.2w", "arms": {str(f): "sc" for f in (7261, 7293, 7309, 7333, 7357, 7373, 7389, 7413)}}

# the joined hands at the end (S12.3 from 7418): the push-in in the look; the only merge of the film without lost data. 7608-7610 are the last frames backwards
CUTS["S12.3h"] = {"wear": "fd12c", "year": "2026", "stills": [7418, 7594], "windows": [7418, 7594],
    "prompt": f"A very close shot of two joined hands between a dancing couple, long lens, very shallow focus, the camera pushing in very slowly, no faces of the couple in the picture, in {{look}}. {DIM25} The hands stand dark against the dim room behind them, a thin edge of light on them. On the left a man's left arm in a long-sleeved black cotton shirt with thin sea-green vertical stripes, a buttoned cuff; "
              f"his bare hand with brown skin held out sideways, the lined palm towards us, the thumb straight up and clear. On the right a woman's arm in a dark blue cotton shirt, the cuff open round her wrist; her hand with fair skin lies over his fingers. Their fingers have grown together: the skin runs on from his fingers into hers without a line or a seam, brown turning softly into fair, smooth and whole and quiet. "
              f"Real skin: pores, fine lines, creases of the palm, knuckles, veins, short plain nails; real worn cloth with weave, creases, seams and stitching. Far behind them, soft and out of focus, dancers in brown T-shirts, plum walls.",
    "negative": ", extra thumbs, claws, long nails, nail polish, wound, cut, scar, blood, bruise, burn, stitches, seam in the skin, ring on the joined hands, bracelet, watch, handshake, plastic, latex, wax, mannequin, satin, silk, shiny sleeve, bright room, daylight, studio light", "installed_from": "renders/m5/look69/light/S12.3h"}
CUTS["S12.3h"]["fix"] = {"7418": [{"poly": [[512, 270], [560, 205], [585, 142], [622, 145], [622, 220], [660, 250], [690, 222], [745, 225], [830, 232], [828, 300], [765, 295], [755, 345], [730, 400], [680, 402], [512, 385]], "hue": .6}],
                         "7594": [{"poly": [[358, 360], [440, 250], [498, 122], [562, 128], [560, 240], [630, 308], [690, 252], [800, 262], [935, 290], [905, 388], [800, 388], [785, 440], [740, 520], [740, 575], [660, 575], [358, 528]], "hue": .6}, {"poly": [[40, 470], [300, 470], [330, 720], [40, 720]], "hue": .9}]}          # (his skin's brown, and a copy's trousers, in our render's colour; the freer stills (sf) did not agree on the fingers)
CUTS["S12.3n"] = CUTS["S12.3m"] = {**CUTS["S12.3h"]}          # (its guide has the light of the hands filmed before: blender/shotfix/look/r69/handlight.py; under the guide's own even light the palm was flat; decisions 272)

# the prelude (2015): the door, the hall from the balcony, her coat on the stand. Guides: blender/shotfix/look/r70/q1.sh
CUTS["S1.1"] = {"under": {"over": [40, 58], "close": 30}, "wear": "none", "fix": {"104": [[[0, 0], [1280, 0], [1280, 720], [0, 720]]]}, "frames": [104, 168], "cut": [104, 163], "stills": [104, 160], "windows": [104, 152], "prompt": f"A still wide shot at night from a dark, unlit lobby toward an old double-height doorway. All round it is nearly black: plain dark plum "
             f"plaster walls, a heavy dark panelled wooden door with a worn brass lever handle, hinged on the right, that slowly swings open towards us. Through the doorway, small and bright, {{look}}: a worn carpet of dark red and brown diamonds "
             f"just inside, then the old maple dance floor of narrow boards, full of couples dancing West Coast Swing, grown men and women of many ages in everyday clothes, many of them Black with dark brown skin; behind them a stage under an arch "
             f"of round warm bulbs with a blank cream screen, strings of small warm bulbs overhead, a brass chandelier. The only light comes through the door; it falls on the edge of the door and on the carpet and hardly reaches the lobby. "
             f"Shot on fast film at the lamps' own light, nothing added.", "negative": ", lit lobby, bright walls, glossy door, painted white door, person in the doorway, sign, letters"}
PAIR12 = [[903, 466], [940, 466], [948, 484], [970, 494], [990, 490], [1000, 478], [1025, 480], [1029, 540], [1008, 545], [990, 545], [985, 515], [968, 508], [945, 506], [942, 520], [938, 552], [943, 600], [905, 602], [900, 540]]          # (the two of them, small, in their own clothes)
LINE12 = [[[x0, 585 + (x0 - 764) * 21 / 330 - 7], [x1, 585 + (x1 - 764) * 21 / 330 - 7], [x1, 585 + (x1 - 764) * 21 / 330 + 7], [x0, 585 + (x0 - 764) * 21 / 330 + 7]] for x0, x1 in ((752, 938), (968, 1032), (1084, 1106))]          # (the slot's line in its own blue-green: the still had made it white)
FLOOR12 = [[776, 598], [826, 600], [826, 646], [776, 644]]                                      # (a trumpet or a vase that lay on the floor)
CUTS["S1.2"] = {"still_camera": True, "glow": {"line": [[756, 584.5], [1102, 606.5]], "wide": 15, "over": [140, 185], "bgr": [212, 220, 190]}, "wear": "none", "arms": {"164": "sc", "236": "sc"}, "fix": {"164": [PAIR12, FLOOR12], "236": [PAIR12, FLOOR12, *LINE12]}, "stills": [164, 236], "windows": [164, 228], "prompt": f"A still, very wide shot from high up on the balcony, looking down the length of {{look}}. {DIM} {FLOOR} It is full of couples dancing West Coast Swing, each pair face to face along its own straight "
             f"line, joined by one or two hands at waist height: grown men and women of many ages in everyday clothes, each with their own hair, skin tone and clothes from first to last, many of them Black with dark brown skin: black, grey, green, "
             f"mauve, striped, white and pale yellow shirts, jeans, khaki and dark trousers. On the floor between one couple, a man in a black suit and {{follow}}, a thin straight line of pale blue-green light lies on the boards. "
             f"On the left a gilded plaster balcony with round bulbs runs into the distance, a woman leaning on its iron railing; under it people sit at tables with red cloths on a dark red carpet. On the plum wall above it a round white clock with "
             f"black hands at nine o'clock and tall arched windows, dark. At the far end a stage under an arch of round warm bulbs with a blank cream screen, a brass chandelier above. In front of us a string of round warm bulbs hangs across the picture.",
             "negative": ", neon tube, laser beam, fog machine, empty dance floor, crowd facing the stage, concert, audience"}
WHO13 = [[[645, 310], [652, 296], [676, 298], [680, 320], [700, 312], [716, 330], [716, 400], [720, 420], [716, 508], [690, 508], [674, 545], [660, 560], [628, 554], [625, 470], [608, 440], [612, 410], [638, 350]],
         [[647, 330], [652, 296], [676, 298], [690, 310], [712, 314], [721, 340], [720, 410], [712, 428], [700, 464], [688, 480], [684, 545], [672, 560], [628, 554], [625, 470], [606, 440], [612, 408], [636, 350]],
         [[648, 300], [660, 294], [690, 298], [716, 302], [732, 330], [732, 400], [724, 426], [706, 462], [682, 462], [678, 500], [662, 510], [660, 562], [646, 586], [602, 582], [602, 520], [598, 470], [600, 448], [582, 450], [582, 425], [600, 410], [602, 370], [612, 344], [630, 340], [642, 340]]]          # (her and the coats)
ROOM13 = lambda who: [{"poly": [[0, 0], [1280, 0], [1280, 720], [0, 720]], "mix": .72, "but": [who]}, {"poly": [[628, 252], [722, 252], [722, 306], [628, 306]], "mix": 1, "but": [who]}]          # (wall, floor and the stand as in the door scenes: the stills had patches, a hard black and yellow floor and a brass stand)
SHOES13 = [[624, 531], [648, 530], [656, 537], [672, 541], [682, 545], [682, 554], [672, 560], [650, 562], [645, 550], [630, 552], [623, 545]]          # (her dark flats: the stills made them bright blue)
CUTS["S1.3"] = {"still_camera": True, "curve": .85, "wear": "none", "arms": {"243": "sc", "259": "sc", "299": "sc"}, "fix": {"243": [*ROOM13(WHO13[0]), SHOES13], "259": [*ROOM13(WHO13[1]), SHOES13], "299": [*ROOM13(WHO13[2]), [[597, 548], [618, 545], [648, 552], [652, 586], [628, 590], [596, 584]]]}, "stills": [243, 259, 299], "windows": [243, 259, 299], "installed_from": "renders/m5/look70/light/S1.3", "prompt": f"A still wide shot at night from slightly above of the quiet corner by the door in {{look}}. {DIM} Under a "
             f"heavy gilded plaster balcony front with a row of small blocks and worn relief, two brass wall lamps glow on a dark plum wall. By a dark panelled wooden door with a brass lever handle stands an old wooden coat stand with curved brass hooks, "
             f"a dark brown coat and a pale grey one already on it. {{follow}}, {HAIR}, in a dark blue cotton shirt, blue jeans and flat dark blue shoes, stands at it with her back to us and hangs up her coat, a knee-length plain sage-green wool coat, soft and a little faded, with a wide "
             f"collar and two rows of dark buttons, a white envelope sticking out of its pocket, the only green thing in the room; then she lets go of it, turns round and walks slowly away from it toward the dance floor. {WHITE}To the left a dark wooden lectern with a small box on it. A worn carpet of "
             f"dark red and brown diamonds. At the lower right corner, at a round table with a red cloth, a Black man in a striped shirt and two Black men in pale T-shirts sit, their phones shining white.",
             "negative": ", handbag, scarf, coat on the woman, mannequin, second woman, pinstripes, blazer, suit jacket on the coat stand, tag, label, black hair, letters"}


def dance():
    rd = ROOT / AN["class_replay"]["replay_dir"]
    return [np.load(rd / "_".join(AN["spans"][w]["class"]) / "joints.npz", allow_pickle=True) for w in AN["class_replay"]["windows"]]


def points(s, Z):
    if CAM[s]["status"] == "staged":                                                      # (where the hands are, from the staging itself)
        p = json.loads((ROOT / f"renders/m5/look60/pts/{s}.json").read_text())
        return {"hands": {int(f): v for f, v in p["hands"].items()}, "heads": {}}
    if s == "S1.3":                                                                        # (her place at the coat stand was corrected after the recording: read from the scene, blender/shotfix/look/r70/pts70.py)
        p = json.loads((ROOT / "renders/m5/look60/pts/S1.3.json").read_text())
        return {"hands": {int(f): v for f, v in p["hands"].items()}, "heads": {n: {int(f): v for f, v in q.items()} for n, q in p["heads"].items()}}
    if s.startswith(("S8.", "S9.")):                                                       # (the clone floor's own recording)
        Z = [np.load(ROOT / "renders/m3/dance/clones/joints.npz", allow_pickle=True)]                 # (as placed; the record itself lies 31 cm beside)
    if s in ("S5.2", "S5.3", "S5.4", "S5.5", "S5.6", "S5.7"):                              # (the door scene has its own track of her)
        Z = [np.load(ROOT / "renders/m3/dance/door/joints.npz", allow_pickle=True)]
    if s in ("S1.1", "S1.2"):                                                              # (the prelude's own recording)
        Z = [np.load(ROOT / "renders/m3/dance/prelude/joints.npz", allow_pickle=True)]
    z = np.load(ROOT / CAM[s]["path"], allow_pickle=True)
    s_, sw = float(z["lens"]), float(z["sensor_width"])
    mv = json.loads((ROOT / "config/m5_shotfix.json").read_text())["camera"].get(s)          # (a camera moved since the plan)
    Ms = np.asarray(z["matrix_world"], float)
    if mv:
        s_, w_ = float(mv["lens"]), np.array(mv["loc"], float) - np.array(mv["target"], float)
        w_ /= np.linalg.norm(w_); r_ = np.cross([0, 0, 1.0], w_); r_ /= np.linalg.norm(r_)
        Ms = np.repeat(np.vstack([np.column_stack([r_, np.cross(w_, r_), w_, mv["loc"]]), [0, 0, 0, 1.0]])[None], len(Ms), 0)
    up = SHIFT.get(s, 0) * 1280                                                              # (the frame moved up: everything lies lower in it)
    H, E, main = {}, {}, [n for n in CAM[s]["main_couple"] if "kp_" + n in Z[0]]

    def pj(M, P):
        q = np.linalg.inv(M) @ np.append(P, 1.0)
        k = s_ / (sw / 2)
        return (q[0] / -q[2] * k + 1) * 640, (1 - q[1] / -q[2] * k * 16 / 9) * 360 + up, -q[2]
    for f, t, M in zip(z["frames"], z["rig_frames"], Ms):
        if s.startswith("S9."):                                                            # (from the freeze on everybody stands in its first frame)
            t = min(float(t), float(Z[0]["frames"][-1]))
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
        n = c.get("of", c.get("like", s))                                          # ("like": its camera and people, but a guide of its own)
        p = points(n, Z)
        a, b = c.get("frames", CAM[n]["ltx_window"])
        for f in range(a, b + 1):                                              # (the spare frames after the cut)
            for q in (p["hands"], *p["heads"].values()):
                if f not in q:
                    q[f] = q[max(k for k in q if k < f)]
        (ROOT / OUT / f"pts/{s}.json").write_text(json.dumps(p))
        shots[s] = {"frames": [a, b], "cut": c.get("cut", CAM[n]["frames"]), "end": CAM[n]["frames"][1], "year": c.get("year", "2015"), "held_people": CAM[n]["main_couple"], "keep_objects": [], "prompt": c["prompt"], "frames_from": f"{OUT}/layout/{s}", "windows": c["windows"],
                    "stills": ["first", *map(str, c["stills"][1:])], "hold_points": f"{OUT}/pts/{s}.json", "negative_add": NEG + c.get("negative", ""), **({"wear": c["wear"] if c["wear"] == "none" else f"scratch/codex/look55/{c['wear']}/couple_codex.blend"} if "wear" in c else {}), **{k: c[k] for k in ("fix", "seeds", "mood", "scene", "calm", "speck", "patch", "hold", "keep_sign", "glow", "still_camera", "curve", "under", "source", "args", "signs", "over", "of", "version", "arms", "lift", "fuse", "signs_off", "rings", "rings_off", "rings_who", "degreen", "handkey", "installed_from", "mosh", "screen", "face", "faces", "smooth", "piece", "tone", "punch", "warp", "melt", "rings_gold", "pulse", "rain", "wake", "still_from", "erase", "black", "boards") if k in c}}
    C = {"_doc": "The photoreal look of the video (human interventions 138, decisions 257). Written by scripts/m5/look_cuts.py: change it there. Used by look3.py and look5.py with M5_LOOK=config/m5_look.json.",
         "out": OUT, "gen": "assets/gen/m5/look", "prompts": "log/prompts/m5_look.md",
         "arms": {"st": T["arms"]["vg90s7"], "sf": T["arms"]["vg95s5"], "sc": {**T["arms"]["vg90s7"], "sigma": 0.8, "strength": 0.85},                 # (sc: the crowd of copies, nearer to our own render)
                   "d": {"model": "l2r", "layout": "gray", "stills": ["first"], "look": "{s}_set", "layout_from": f"{OUT}/dark"}},
         **{k: T[k] for k in ("vace", "wan", "ltx", "photo", "negative", "people")}, "looks": {**T["looks"], "2019": LOOK19, "2025": LOOK25, "2026": LOOK25}, "shots": shots}
    (ROOT / "config/m5_look.json").write_text(json.dumps(C, indent=1, ensure_ascii=False) + "\n")
    print("LOOK_CUTS", {s: v["frames"] for s, v in shots.items()})
