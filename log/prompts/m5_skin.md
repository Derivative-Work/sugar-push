# M5 skin tone under route (b): prompts and seeds

Verbatim, in the order queued (scripts/m5/skin_b.py through scripts/m4_look.py take()). Models and settings: config/m4_look.json `models`, `frames`, `dial`; the test's own: config/m5_skin.json. Seeds: config/seeds.json m5_skin (82 the keyframes, 83 the LTX takes).

## assets/gen/m5/skin/S2.2_first_base_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T21:58:20
- shot: "S2.2"
- frame: 521
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face"]
- lever: "base"
- key_tag: "base"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S2.2_last_base_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T21:59:21
- shot: "S2.2"
- frame: 625
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0625.png"
- refs: ["follow_ref", "follow_face"]
- lever: "base"
- key_tag: "base"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S6.3_first_base_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:00:13
- shot: "S6.3"
- frame: 1436
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1436.png"
- refs: ["follow_ref", "follow_face"]
- lever: "base"
- key_tag: "base"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S6.3_last_swap_base_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:01:08
- shot: "S6.3"
- frame: 1516
- lead_swap: true
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1516.png"
- refs: ["follow_ref", "follow_face"]
- lever: "base"
- key_tag: "base"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a different man of about the same height and build, in the same dark suit, with a different face and short fair hair. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## renders/m5/skin/shots/S2.2/b_base_s83.mp4

- job: m5skin_take; seed 83; 2026-11-28T22:02:04
- shot: "S2.2"
- frames: 105
- fps: 30
- dial: {"name": "2015", "shots": "S1-S4 (artifacts: none, 'barely any')", "guide_strength": 1.0, "others_weight": 1.0, "first_frame": 1.0, "last_frame": 1.0, "lead_swap": false, "prompt": "Everyone keeps the same face, body and clothes from the first frame to the last."}
- guide: "depth"
- ic_strength: 1.0
- lever: "base"
- keys: ["assets/gen/m5/skin/S2.2_first_base_s82.png", "assets/gen/m5/skin/S2.2_last_base_s82.png"]

```
A West Coast Swing couple dances a smooth sugar push in a faded old ballroom. She walks straight in toward him along one line on the wooden floor, both hands joined, compresses softly into his hands, and he sends her straight back along the same line; she settles into her anchor at the end of the slot, leaning back against the stretch of their joined hands. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. The camera tracks smoothly sideways at chest height in a steady mid-shot. Other couples dance in parallel lines behind them. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. Photographic, natural skin, faces steady and the same from start to end. Everyone keeps the same face, body and clothes from the first frame to the last.
```

## renders/m5/skin/shots/S6.3/b_base_s83.mp4

- job: m5skin_take; seed 83; 2026-11-28T22:02:43
- shot: "S6.3"
- frames: 81
- fps: 30
- dial: {"name": "2025", "shots": "S6 (identity drift on every turn)", "guide_strength": 0.7, "others_weight": 0.45, "first_frame": 0.85, "last_frame": 0.6, "lead_swap": true, "prompt": "As he turns his head, the man's face slowly becomes a different man's face; her face stays exactly the same."}
- guide: "depth"
- ic_strength: 1.0
- lever: "base"
- keys: ["assets/gen/m5/skin/S6.3_first_base_s82.png", "assets/gen/m5/skin/S6.3_last_swap_base_s82.png"]

```
A West Coast Swing couple starts a sugar push in a faded old ballroom, seen over her shoulder. She walks straight in toward him along one line on the wooden floor, both hands joined, and he draws her in, turning his head and shoulders a little as she arrives. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. The camera tracks smoothly at shoulder height in a mid two-shot on his face. Other couples dance in parallel lines behind him. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. Photographic, natural skin. As he turns his head, the man's face slowly becomes a different man's face; her face stays exactly the same.
```

## assets/gen/m5/skin/S2.2_first_desc_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:06:29
- shot: "S2.2"
- frame: 521
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face"]
- lever: "desc"
- key_tag: "desc"
- cast: "config/m5_cast.json"
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a woman of about forty of mixed Black and white heritage, with brown skin and dark hair in a ponytail, in a mauve top; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with short grey hair in a bob and a dark green shirt, leading her partner; on the right, a Black man in his forties with short black hair and a dark green shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a woman of about forty of mixed Black and white heritage, with brown skin and dark hair in a ponytail, in a mauve top; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with short grey hair in a bob and a dark green shirt, leading her partner; on the right, a Black man in his forties with short black hair and a dark green shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S2.2_last_desc_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:07:31
- shot: "S2.2"
- frame: 625
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0625.png"
- refs: ["follow_ref", "follow_face"]
- lever: "desc"
- key_tag: "desc"
- cast: "config/m5_cast.json"
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a woman of about forty of mixed Black and white heritage, with brown skin and dark hair in a ponytail, in a mauve top; on the right, a Black woman of about fifty-five with short grey hair in a bob and a dark green shirt, leading her partner; on the right, a Black man in his forties with short black hair and a dark green shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a woman of about forty of mixed Black and white heritage, with brown skin and dark hair in a ponytail, in a mauve top; on the right, a Black woman of about fifty-five with short grey hair in a bob and a dark green shirt, leading her partner; on the right, a Black man in his forties with short black hair and a dark green shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S6.3_first_desc_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:08:27
- shot: "S6.3"
- frame: 1436
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1436.png"
- refs: ["follow_ref", "follow_face"]
- lever: "desc"
- key_tag: "desc"
- cast: "config/m5_cast.json"
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with short black hair and a dark green shirt; on the left, a Black woman of about fifty-five with short grey hair in a bob and a dark green shirt, leading her partner; in the middle, a woman of about forty of mixed Black and white heritage, with brown skin and dark hair in a ponytail, in a mauve top; in the middle, a young Black woman of about twenty-five with a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with short black hair and a dark green shirt; on the left, a Black woman of about fifty-five with short grey hair in a bob and a dark green shirt, leading her partner; in the middle, a woman of about forty of mixed Black and white heritage, with brown skin and dark hair in a ponytail, in a mauve top; in the middle, a young Black woman of about twenty-five with a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S6.3_last_swap_desc_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:09:22
- shot: "S6.3"
- frame: 1516
- lead_swap: true
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1516.png"
- refs: ["follow_ref", "follow_face"]
- lever: "desc"
- key_tag: "desc"
- cast: "config/m5_cast.json"
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with short black hair and a dark green shirt; on the left, a Black woman of about fifty-five with short grey hair in a bob and a dark green shirt, leading her partner; on the left, a white woman with short light hair; in the middle, a young Black woman of about twenty-five with a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a different man of about the same height and build, in the same dark suit, with a different face and short fair hair. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with short black hair and a dark green shirt; on the left, a Black woman of about fifty-five with short grey hair in a bob and a dark green shirt, leading her partner; on the left, a white woman with short light hair; in the middle, a young Black woman of about twenty-five with a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## renders/m5/skin/shots/S2.2/b_desc_s83.mp4

- job: m5skin_take; seed 83; 2026-11-28T22:10:17
- shot: "S2.2"
- frames: 105
- fps: 30
- dial: {"name": "2015", "shots": "S1-S4 (artifacts: none, 'barely any')", "guide_strength": 1.0, "others_weight": 1.0, "first_frame": 1.0, "last_frame": 1.0, "lead_swap": false, "prompt": "Everyone keeps the same face, body and clothes from the first frame to the last."}
- guide: "depth"
- ic_strength: 1.0
- lever: "desc"
- keys: ["assets/gen/m5/skin/S2.2_first_desc_s82.png", "assets/gen/m5/skin/S2.2_last_desc_s82.png"]

```
A West Coast Swing couple dances a smooth sugar push in a faded old ballroom. She walks straight in toward him along one line on the wooden floor, both hands joined, compresses softly into his hands, and he sends her straight back along the same line; she settles into her anchor at the end of the slot, leaning back against the stretch of their joined hands. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. The camera tracks smoothly sideways at chest height in a steady mid-shot. Other couples dance in parallel lines behind them. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. Photographic, natural skin, faces steady and the same from start to end. Everyone keeps the same face, body and clothes from the first frame to the last.
```

## renders/m5/skin/shots/S6.3/b_desc_s83.mp4

- job: m5skin_take; seed 83; 2026-11-28T22:11:09
- shot: "S6.3"
- frames: 81
- fps: 30
- dial: {"name": "2025", "shots": "S6 (identity drift on every turn)", "guide_strength": 0.7, "others_weight": 0.45, "first_frame": 0.85, "last_frame": 0.6, "lead_swap": true, "prompt": "As he turns his head, the man's face slowly becomes a different man's face; her face stays exactly the same."}
- guide: "depth"
- ic_strength: 1.0
- lever: "desc"
- keys: ["assets/gen/m5/skin/S6.3_first_desc_s82.png", "assets/gen/m5/skin/S6.3_last_swap_desc_s82.png"]

```
A West Coast Swing couple starts a sugar push in a faded old ballroom, seen over her shoulder. She walks straight in toward him along one line on the wooden floor, both hands joined, and he draws her in, turning his head and shoulders a little as she arrives. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. The camera tracks smoothly at shoulder height in a mid two-shot on his face. Other couples dance in parallel lines behind him. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. Photographic, natural skin. As he turns his head, the man's face slowly becomes a different man's face; her face stays exactly the same.
```

## assets/gen/m5/skin/S2.2_first_hold60_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:11:55
- shot: "S2.2"
- frame: 521
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face"]
- lever: "hold60"
- key_tag: "hold60"
- cast: "config/m5_cast.json"
- denoise_map: "renders/m5/skin/shots/S2.2/masks/hold60_0521.png"
- hold: 0.6

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S2.2_last_hold60_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:13:07
- shot: "S2.2"
- frame: 625
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0625.png"
- refs: ["follow_ref", "follow_face"]
- lever: "hold60"
- key_tag: "hold60"
- cast: "config/m5_cast.json"
- denoise_map: "renders/m5/skin/shots/S2.2/masks/hold60_0625.png"
- hold: 0.6

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S6.3_first_hold60_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:14:04
- shot: "S6.3"
- frame: 1436
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1436.png"
- refs: ["follow_ref", "follow_face"]
- lever: "hold60"
- key_tag: "hold60"
- cast: "config/m5_cast.json"
- denoise_map: "renders/m5/skin/shots/S6.3/masks/hold60_1436.png"
- hold: 0.6

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S6.3_last_swap_hold60_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:15:06
- shot: "S6.3"
- frame: 1516
- lead_swap: true
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1516.png"
- refs: ["follow_ref", "follow_face"]
- lever: "hold60"
- key_tag: "hold60"
- cast: "config/m5_cast.json"
- denoise_map: "renders/m5/skin/shots/S6.3/masks/hold60_1516.png"
- hold: 0.6

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a different man of about the same height and build, in the same dark suit, with a different face and short fair hair. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## renders/m5/skin/shots/S2.2/b_hold60_s83.mp4

- job: m5skin_take; seed 83; 2026-11-28T22:16:12
- shot: "S2.2"
- frames: 105
- fps: 30
- dial: {"name": "2015", "shots": "S1-S4 (artifacts: none, 'barely any')", "guide_strength": 1.0, "others_weight": 1.0, "first_frame": 1.0, "last_frame": 1.0, "lead_swap": false, "prompt": "Everyone keeps the same face, body and clothes from the first frame to the last."}
- guide: "depth"
- ic_strength: 1.0
- lever: "hold60"
- keys: ["assets/gen/m5/skin/S2.2_first_hold60_s82.png", "assets/gen/m5/skin/S2.2_last_hold60_s82.png"]

```
A West Coast Swing couple dances a smooth sugar push in a faded old ballroom. She walks straight in toward him along one line on the wooden floor, both hands joined, compresses softly into his hands, and he sends her straight back along the same line; she settles into her anchor at the end of the slot, leaning back against the stretch of their joined hands. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. The camera tracks smoothly sideways at chest height in a steady mid-shot. Other couples dance in parallel lines behind them. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. Photographic, natural skin, faces steady and the same from start to end. Everyone keeps the same face, body and clothes from the first frame to the last.
```

## renders/m5/skin/shots/S6.3/b_hold60_s83.mp4

- job: m5skin_take; seed 83; 2026-11-28T22:17:23
- shot: "S6.3"
- frames: 81
- fps: 30
- dial: {"name": "2025", "shots": "S6 (identity drift on every turn)", "guide_strength": 0.7, "others_weight": 0.45, "first_frame": 0.85, "last_frame": 0.6, "lead_swap": true, "prompt": "As he turns his head, the man's face slowly becomes a different man's face; her face stays exactly the same."}
- guide: "depth"
- ic_strength: 1.0
- lever: "hold60"
- keys: ["assets/gen/m5/skin/S6.3_first_hold60_s82.png", "assets/gen/m5/skin/S6.3_last_swap_hold60_s82.png"]

```
A West Coast Swing couple starts a sugar push in a faded old ballroom, seen over her shoulder. She walks straight in toward him along one line on the wooden floor, both hands joined, and he draws her in, turning his head and shoulders a little as she arrives. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. The camera tracks smoothly at shoulder height in a mid two-shot on his face. Other couples dance in parallel lines behind him. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. Photographic, natural skin. As he turns his head, the man's face slowly becomes a different man's face; her face stays exactly the same.
```

## assets/gen/m5/skin/S2.2_first_hold40_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:18:17
- shot: "S2.2"
- frame: 521
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face"]
- lever: "hold40"
- key_tag: "hold40"
- cast: "config/m5_cast.json"
- denoise_map: "renders/m5/skin/shots/S2.2/masks/hold40_0521.png"
- hold: 0.4

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S2.2_last_hold40_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:19:30
- shot: "S2.2"
- frame: 625
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0625.png"
- refs: ["follow_ref", "follow_face"]
- lever: "hold40"
- key_tag: "hold40"
- cast: "config/m5_cast.json"
- denoise_map: "renders/m5/skin/shots/S2.2/masks/hold40_0625.png"
- hold: 0.4

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S6.3_first_hold40_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:20:28
- shot: "S6.3"
- frame: 1436
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1436.png"
- refs: ["follow_ref", "follow_face"]
- lever: "hold40"
- key_tag: "hold40"
- cast: "config/m5_cast.json"
- denoise_map: "renders/m5/skin/shots/S6.3/masks/hold40_1436.png"
- hold: 0.4

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S6.3_last_swap_hold40_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:21:33
- shot: "S6.3"
- frame: 1516
- lead_swap: true
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1516.png"
- refs: ["follow_ref", "follow_face"]
- lever: "hold40"
- key_tag: "hold40"
- cast: "config/m5_cast.json"
- denoise_map: "renders/m5/skin/shots/S6.3/masks/hold40_1516.png"
- hold: 0.4

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a different man of about the same height and build, in the same dark suit, with a different face and short fair hair. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## renders/m5/skin/shots/S2.2/b_hold40_s83.mp4

- job: m5skin_take; seed 83; 2026-11-28T22:22:44
- shot: "S2.2"
- frames: 105
- fps: 30
- dial: {"name": "2015", "shots": "S1-S4 (artifacts: none, 'barely any')", "guide_strength": 1.0, "others_weight": 1.0, "first_frame": 1.0, "last_frame": 1.0, "lead_swap": false, "prompt": "Everyone keeps the same face, body and clothes from the first frame to the last."}
- guide: "depth"
- ic_strength: 1.0
- lever: "hold40"
- keys: ["assets/gen/m5/skin/S2.2_first_hold40_s82.png", "assets/gen/m5/skin/S2.2_last_hold40_s82.png"]

```
A West Coast Swing couple dances a smooth sugar push in a faded old ballroom. She walks straight in toward him along one line on the wooden floor, both hands joined, compresses softly into his hands, and he sends her straight back along the same line; she settles into her anchor at the end of the slot, leaning back against the stretch of their joined hands. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. The camera tracks smoothly sideways at chest height in a steady mid-shot. Other couples dance in parallel lines behind them. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. Photographic, natural skin, faces steady and the same from start to end. Everyone keeps the same face, body and clothes from the first frame to the last.
```

## renders/m5/skin/shots/S6.3/b_hold40_s83.mp4

- job: m5skin_take; seed 83; 2026-11-28T22:23:57
- shot: "S6.3"
- frames: 81
- fps: 30
- dial: {"name": "2025", "shots": "S6 (identity drift on every turn)", "guide_strength": 0.7, "others_weight": 0.45, "first_frame": 0.85, "last_frame": 0.6, "lead_swap": true, "prompt": "As he turns his head, the man's face slowly becomes a different man's face; her face stays exactly the same."}
- guide: "depth"
- ic_strength: 1.0
- lever: "hold40"
- keys: ["assets/gen/m5/skin/S6.3_first_hold40_s82.png", "assets/gen/m5/skin/S6.3_last_swap_hold40_s82.png"]

```
A West Coast Swing couple starts a sugar push in a faded old ballroom, seen over her shoulder. She walks straight in toward him along one line on the wooden floor, both hands joined, and he draws her in, turning his head and shoulders a little as she arrives. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. The camera tracks smoothly at shoulder height in a mid two-shot on his face. Other couples dance in parallel lines behind him. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. Photographic, natural skin. As he turns his head, the man's face slowly becomes a different man's face; her face stays exactly the same.
```

## assets/gen/m5/skin/S2.2_first_desc+hold40_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:24:36
- shot: "S2.2"
- frame: 521
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face"]
- lever: "desc+hold40"
- key_tag: "desc+hold40"
- cast: "config/m5_cast.json"
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a woman of about forty of mixed Black and white heritage, with brown skin and dark hair in a ponytail, in a mauve top; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with short grey hair in a bob and a dark green shirt, leading her partner; on the right, a Black man in his forties with short black hair and a dark green shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- denoise_map: "renders/m5/skin/shots/S2.2/masks/hold40_0521.png"
- hold: 0.4

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a woman of about forty of mixed Black and white heritage, with brown skin and dark hair in a ponytail, in a mauve top; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with short grey hair in a bob and a dark green shirt, leading her partner; on the right, a Black man in his forties with short black hair and a dark green shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S2.2_last_desc+hold40_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:25:39
- shot: "S2.2"
- frame: 625
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0625.png"
- refs: ["follow_ref", "follow_face"]
- lever: "desc+hold40"
- key_tag: "desc+hold40"
- cast: "config/m5_cast.json"
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a woman of about forty of mixed Black and white heritage, with brown skin and dark hair in a ponytail, in a mauve top; on the right, a Black woman of about fifty-five with short grey hair in a bob and a dark green shirt, leading her partner; on the right, a Black man in his forties with short black hair and a dark green shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- denoise_map: "renders/m5/skin/shots/S2.2/masks/hold40_0625.png"
- hold: 0.4

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a woman of about forty of mixed Black and white heritage, with brown skin and dark hair in a ponytail, in a mauve top; on the right, a Black woman of about fifty-five with short grey hair in a bob and a dark green shirt, leading her partner; on the right, a Black man in his forties with short black hair and a dark green shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S6.3_first_desc+hold40_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:26:36
- shot: "S6.3"
- frame: 1436
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1436.png"
- refs: ["follow_ref", "follow_face"]
- lever: "desc+hold40"
- key_tag: "desc+hold40"
- cast: "config/m5_cast.json"
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with short black hair and a dark green shirt; on the left, a Black woman of about fifty-five with short grey hair in a bob and a dark green shirt, leading her partner; in the middle, a woman of about forty of mixed Black and white heritage, with brown skin and dark hair in a ponytail, in a mauve top; in the middle, a young Black woman of about twenty-five with a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- denoise_map: "renders/m5/skin/shots/S6.3/masks/hold40_1436.png"
- hold: 0.4

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with short black hair and a dark green shirt; on the left, a Black woman of about fifty-five with short grey hair in a bob and a dark green shirt, leading her partner; in the middle, a woman of about forty of mixed Black and white heritage, with brown skin and dark hair in a ponytail, in a mauve top; in the middle, a young Black woman of about twenty-five with a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S6.3_last_swap_desc+hold40_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:27:32
- shot: "S6.3"
- frame: 1516
- lead_swap: true
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1516.png"
- refs: ["follow_ref", "follow_face"]
- lever: "desc+hold40"
- key_tag: "desc+hold40"
- cast: "config/m5_cast.json"
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with short black hair and a dark green shirt; on the left, a Black woman of about fifty-five with short grey hair in a bob and a dark green shirt, leading her partner; on the left, a white woman with short light hair; in the middle, a young Black woman of about twenty-five with a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- denoise_map: "renders/m5/skin/shots/S6.3/masks/hold40_1516.png"
- hold: 0.4

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a different man of about the same height and build, in the same dark suit, with a different face and short fair hair. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with short black hair and a dark green shirt; on the left, a Black woman of about fifty-five with short grey hair in a bob and a dark green shirt, leading her partner; on the left, a white woman with short light hair; in the middle, a young Black woman of about twenty-five with a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## renders/m5/skin/shots/S2.2/b_desc+hold40_s83.mp4

- job: m5skin_take; seed 83; 2026-11-28T22:28:27
- shot: "S2.2"
- frames: 105
- fps: 30
- dial: {"name": "2015", "shots": "S1-S4 (artifacts: none, 'barely any')", "guide_strength": 1.0, "others_weight": 1.0, "first_frame": 1.0, "last_frame": 1.0, "lead_swap": false, "prompt": "Everyone keeps the same face, body and clothes from the first frame to the last."}
- guide: "depth"
- ic_strength: 1.0
- lever: "desc+hold40"
- keys: ["assets/gen/m5/skin/S2.2_first_desc+hold40_s82.png", "assets/gen/m5/skin/S2.2_last_desc+hold40_s82.png"]

```
A West Coast Swing couple dances a smooth sugar push in a faded old ballroom. She walks straight in toward him along one line on the wooden floor, both hands joined, compresses softly into his hands, and he sends her straight back along the same line; she settles into her anchor at the end of the slot, leaning back against the stretch of their joined hands. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. The camera tracks smoothly sideways at chest height in a steady mid-shot. Other couples dance in parallel lines behind them. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. Photographic, natural skin, faces steady and the same from start to end. Everyone keeps the same face, body and clothes from the first frame to the last.
```

## renders/m5/skin/shots/S6.3/b_desc+hold40_s83.mp4

- job: m5skin_take; seed 83; 2026-11-28T22:29:11
- shot: "S6.3"
- frames: 81
- fps: 30
- dial: {"name": "2025", "shots": "S6 (identity drift on every turn)", "guide_strength": 0.7, "others_weight": 0.45, "first_frame": 0.85, "last_frame": 0.6, "lead_swap": true, "prompt": "As he turns his head, the man's face slowly becomes a different man's face; her face stays exactly the same."}
- guide: "depth"
- ic_strength: 1.0
- lever: "desc+hold40"
- keys: ["assets/gen/m5/skin/S6.3_first_desc+hold40_s82.png", "assets/gen/m5/skin/S6.3_last_swap_desc+hold40_s82.png"]

```
A West Coast Swing couple starts a sugar push in a faded old ballroom, seen over her shoulder. She walks straight in toward him along one line on the wooden floor, both hands joined, and he draws her in, turning his head and shoulders a little as she arrives. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. The camera tracks smoothly at shoulder height in a mid two-shot on his face. Other couples dance in parallel lines behind him. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. Photographic, natural skin. As he turns his head, the man's face slowly becomes a different man's face; her face stays exactly the same.
```

## renders/m5/skin/shots/S2.2/b_descv_s83.mp4

- job: m5skin_take; seed 83; 2026-11-28T22:29:42
- shot: "S2.2"
- frames: 105
- fps: 30
- dial: {"name": "2015", "shots": "S1-S4 (artifacts: none, 'barely any')", "guide_strength": 1.0, "others_weight": 1.0, "first_frame": 1.0, "last_frame": 1.0, "lead_swap": false, "prompt": "Everyone keeps the same face, body and clothes from the first frame to the last."}
- guide: "depth"
- ic_strength: 1.0
- lever: "descv"
- keys: ["assets/gen/m5/skin/S2.2_first_desc_s82.png", "assets/gen/m5/skin/S2.2_last_desc_s82.png"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a woman of about forty of mixed Black and white heritage, with brown skin and dark hair in a ponytail, in a mauve top; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with short grey hair in a bob and a dark green shirt, leading her partner; on the right, a Black man in his forties with short black hair and a dark green shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."

```
A West Coast Swing couple dances a smooth sugar push in a faded old ballroom. She walks straight in toward him along one line on the wooden floor, both hands joined, compresses softly into his hands, and he sends her straight back along the same line; she settles into her anchor at the end of the slot, leaning back against the stretch of their joined hands. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. The camera tracks smoothly sideways at chest height in a steady mid-shot. Other couples dance in parallel lines behind them. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. Photographic, natural skin, faces steady and the same from start to end. Everyone keeps the same face, body and clothes from the first frame to the last. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a woman of about forty of mixed Black and white heritage, with brown skin and dark hair in a ponytail, in a mauve top; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with short grey hair in a bob and a dark green shirt, leading her partner; on the right, a Black man in his forties with short black hair and a dark green shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened.
```

## renders/m5/skin/shots/S6.3/b_descv_s83.mp4

- job: m5skin_take; seed 83; 2026-11-28T22:30:18
- shot: "S6.3"
- frames: 81
- fps: 30
- dial: {"name": "2025", "shots": "S6 (identity drift on every turn)", "guide_strength": 0.7, "others_weight": 0.45, "first_frame": 0.85, "last_frame": 0.6, "lead_swap": true, "prompt": "As he turns his head, the man's face slowly becomes a different man's face; her face stays exactly the same."}
- guide: "depth"
- ic_strength: 1.0
- lever: "descv"
- keys: ["assets/gen/m5/skin/S6.3_first_desc_s82.png", "assets/gen/m5/skin/S6.3_last_swap_desc_s82.png"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with short black hair and a dark green shirt; on the left, a Black woman of about fifty-five with short grey hair in a bob and a dark green shirt, leading her partner; in the middle, a woman of about forty of mixed Black and white heritage, with brown skin and dark hair in a ponytail, in a mauve top; in the middle, a young Black woman of about twenty-five with a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."

```
A West Coast Swing couple starts a sugar push in a faded old ballroom, seen over her shoulder. She walks straight in toward him along one line on the wooden floor, both hands joined, and he draws her in, turning his head and shoulders a little as she arrives. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. The camera tracks smoothly at shoulder height in a mid two-shot on his face. Other couples dance in parallel lines behind him. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. Photographic, natural skin. As he turns his head, the man's face slowly becomes a different man's face; her face stays exactly the same. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with short black hair and a dark green shirt; on the left, a Black woman of about fifty-five with short grey hair in a bob and a dark green shirt, leading her partner; in the middle, a woman of about forty of mixed Black and white heritage, with brown skin and dark hair in a ponytail, in a mauve top; in the middle, a young Black woman of about twenty-five with a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened.
```

## assets/gen/m5/skin/S2.2_first_ref_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:30:47
- shot: "S2.2"
- frame: 521
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face", "ref_sheet"]
- lever: "ref"
- key_tag: "ref"
- cast: "config/m5_cast.json"
- ref_sheet: "renders/m5/skin/shots/S2.2/masks/refsheet_0521.png"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds. Image 3 shows the dark-skinned dancers of the class as they look in this frame: each keeps exactly that skin tone.
```

## assets/gen/m5/skin/S2.2_last_ref_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:32:06
- shot: "S2.2"
- frame: 625
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0625.png"
- refs: ["follow_ref", "follow_face", "ref_sheet"]
- lever: "ref"
- key_tag: "ref"
- cast: "config/m5_cast.json"
- ref_sheet: "renders/m5/skin/shots/S2.2/masks/refsheet_0625.png"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds. Image 3 shows the dark-skinned dancers of the class as they look in this frame: each keeps exactly that skin tone.
```

## assets/gen/m5/skin/S6.3_first_ref_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:33:20
- shot: "S6.3"
- frame: 1436
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1436.png"
- refs: ["follow_ref", "follow_face", "ref_sheet"]
- lever: "ref"
- key_tag: "ref"
- cast: "config/m5_cast.json"
- ref_sheet: "renders/m5/skin/shots/S6.3/masks/refsheet_1436.png"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds. Image 3 shows the dark-skinned dancers of the class as they look in this frame: each keeps exactly that skin tone.
```

## assets/gen/m5/skin/S6.3_last_swap_ref_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:34:38
- shot: "S6.3"
- frame: 1516
- lead_swap: true
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1516.png"
- refs: ["follow_ref", "follow_face", "ref_sheet"]
- lever: "ref"
- key_tag: "ref"
- cast: "config/m5_cast.json"
- ref_sheet: "renders/m5/skin/shots/S6.3/masks/refsheet_1516.png"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a different man of about the same height and build, in the same dark suit, with a different face and short fair hair. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds. Image 3 shows the dark-skinned dancers of the class as they look in this frame: each keeps exactly that skin tone.
```

## renders/m5/skin/shots/S2.2/b_ref_s83.mp4

- job: m5skin_take; seed 83; 2026-11-28T22:35:54
- shot: "S2.2"
- frames: 105
- fps: 30
- dial: {"name": "2015", "shots": "S1-S4 (artifacts: none, 'barely any')", "guide_strength": 1.0, "others_weight": 1.0, "first_frame": 1.0, "last_frame": 1.0, "lead_swap": false, "prompt": "Everyone keeps the same face, body and clothes from the first frame to the last."}
- guide: "depth"
- ic_strength: 1.0
- lever: "ref"
- keys: ["assets/gen/m5/skin/S2.2_first_ref_s82.png", "assets/gen/m5/skin/S2.2_last_ref_s82.png"]

```
A West Coast Swing couple dances a smooth sugar push in a faded old ballroom. She walks straight in toward him along one line on the wooden floor, both hands joined, compresses softly into his hands, and he sends her straight back along the same line; she settles into her anchor at the end of the slot, leaning back against the stretch of their joined hands. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. The camera tracks smoothly sideways at chest height in a steady mid-shot. Other couples dance in parallel lines behind them. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. Photographic, natural skin, faces steady and the same from start to end. Everyone keeps the same face, body and clothes from the first frame to the last.
```

## renders/m5/skin/shots/S6.3/b_ref_s83.mp4

- job: m5skin_take; seed 83; 2026-11-28T22:36:49
- shot: "S6.3"
- frames: 81
- fps: 30
- dial: {"name": "2025", "shots": "S6 (identity drift on every turn)", "guide_strength": 0.7, "others_weight": 0.45, "first_frame": 0.85, "last_frame": 0.6, "lead_swap": true, "prompt": "As he turns his head, the man's face slowly becomes a different man's face; her face stays exactly the same."}
- guide: "depth"
- ic_strength: 1.0
- lever: "ref"
- keys: ["assets/gen/m5/skin/S6.3_first_ref_s82.png", "assets/gen/m5/skin/S6.3_last_swap_ref_s82.png"]

```
A West Coast Swing couple starts a sugar push in a faded old ballroom, seen over her shoulder. She walks straight in toward him along one line on the wooden floor, both hands joined, and he draws her in, turning his head and shoulders a little as she arrives. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. The camera tracks smoothly at shoulder height in a mid two-shot on his face. Other couples dance in parallel lines behind him. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. Photographic, natural skin. As he turns his head, the man's face slowly becomes a different man's face; her face stays exactly the same.
```

## assets/gen/m5/skin/S2.2_first_desc+ref_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:37:24
- shot: "S2.2"
- frame: 521
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face", "ref_sheet"]
- lever: "desc+ref"
- key_tag: "desc+ref"
- cast: "config/m5_cast.json"
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a woman of about forty of mixed Black and white heritage, with brown skin and dark hair in a ponytail, in a mauve top; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with short grey hair in a bob and a dark green shirt, leading her partner; on the right, a Black man in his forties with short black hair and a dark green shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- ref_sheet: "renders/m5/skin/shots/S2.2/masks/refsheet_0521.png"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a woman of about forty of mixed Black and white heritage, with brown skin and dark hair in a ponytail, in a mauve top; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with short grey hair in a bob and a dark green shirt, leading her partner; on the right, a Black man in his forties with short black hair and a dark green shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds. Image 3 shows the dark-skinned dancers of the class as they look in this frame: each keeps exactly that skin tone.
```

## assets/gen/m5/skin/S2.2_last_desc+ref_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:38:51
- shot: "S2.2"
- frame: 625
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0625.png"
- refs: ["follow_ref", "follow_face", "ref_sheet"]
- lever: "desc+ref"
- key_tag: "desc+ref"
- cast: "config/m5_cast.json"
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a woman of about forty of mixed Black and white heritage, with brown skin and dark hair in a ponytail, in a mauve top; on the right, a Black woman of about fifty-five with short grey hair in a bob and a dark green shirt, leading her partner; on the right, a Black man in his forties with short black hair and a dark green shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- ref_sheet: "renders/m5/skin/shots/S2.2/masks/refsheet_0625.png"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a woman of about forty of mixed Black and white heritage, with brown skin and dark hair in a ponytail, in a mauve top; on the right, a Black woman of about fifty-five with short grey hair in a bob and a dark green shirt, leading her partner; on the right, a Black man in his forties with short black hair and a dark green shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds. Image 3 shows the dark-skinned dancers of the class as they look in this frame: each keeps exactly that skin tone.
```

## assets/gen/m5/skin/S6.3_first_desc+ref_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:40:06
- shot: "S6.3"
- frame: 1436
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1436.png"
- refs: ["follow_ref", "follow_face", "ref_sheet"]
- lever: "desc+ref"
- key_tag: "desc+ref"
- cast: "config/m5_cast.json"
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with short black hair and a dark green shirt; on the left, a Black woman of about fifty-five with short grey hair in a bob and a dark green shirt, leading her partner; in the middle, a woman of about forty of mixed Black and white heritage, with brown skin and dark hair in a ponytail, in a mauve top; in the middle, a young Black woman of about twenty-five with a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- ref_sheet: "renders/m5/skin/shots/S6.3/masks/refsheet_1436.png"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with short black hair and a dark green shirt; on the left, a Black woman of about fifty-five with short grey hair in a bob and a dark green shirt, leading her partner; in the middle, a woman of about forty of mixed Black and white heritage, with brown skin and dark hair in a ponytail, in a mauve top; in the middle, a young Black woman of about twenty-five with a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds. Image 3 shows the dark-skinned dancers of the class as they look in this frame: each keeps exactly that skin tone.
```

## assets/gen/m5/skin/S2.2_first_desc2_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:40:37
- shot: "S2.2"
- frame: 521
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face"]
- lever: "desc2"
- key_tag: "desc2"
- cast: "config/m5_cast.json"
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S6.3_last_swap_desc+ref_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:41:20
- shot: "S6.3"
- frame: 1516
- lead_swap: true
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1516.png"
- refs: ["follow_ref", "follow_face", "ref_sheet"]
- lever: "desc+ref"
- key_tag: "desc+ref"
- cast: "config/m5_cast.json"
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with short black hair and a dark green shirt; on the left, a Black woman of about fifty-five with short grey hair in a bob and a dark green shirt, leading her partner; on the left, a white woman with short light hair; in the middle, a young Black woman of about twenty-five with a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- ref_sheet: "renders/m5/skin/shots/S6.3/masks/refsheet_1516.png"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a different man of about the same height and build, in the same dark suit, with a different face and short fair hair. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with short black hair and a dark green shirt; on the left, a Black woman of about fifty-five with short grey hair in a bob and a dark green shirt, leading her partner; on the left, a white woman with short light hair; in the middle, a young Black woman of about twenty-five with a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds. Image 3 shows the dark-skinned dancers of the class as they look in this frame: each keeps exactly that skin tone.
```

## renders/m5/skin/shots/S2.2/b_desc+ref_s83.mp4

- job: m5skin_take; seed 83; 2026-11-28T22:43:34
- shot: "S2.2"
- frames: 105
- fps: 30
- dial: {"name": "2015", "shots": "S1-S4 (artifacts: none, 'barely any')", "guide_strength": 1.0, "others_weight": 1.0, "first_frame": 1.0, "last_frame": 1.0, "lead_swap": false, "prompt": "Everyone keeps the same face, body and clothes from the first frame to the last."}
- guide: "depth"
- ic_strength: 1.0
- lever: "desc+ref"
- keys: ["assets/gen/m5/skin/S2.2_first_desc+ref_s82.png", "assets/gen/m5/skin/S2.2_last_desc+ref_s82.png"]

```
A West Coast Swing couple dances a smooth sugar push in a faded old ballroom. She walks straight in toward him along one line on the wooden floor, both hands joined, compresses softly into his hands, and he sends her straight back along the same line; she settles into her anchor at the end of the slot, leaning back against the stretch of their joined hands. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. The camera tracks smoothly sideways at chest height in a steady mid-shot. Other couples dance in parallel lines behind them. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. Photographic, natural skin, faces steady and the same from start to end. Everyone keeps the same face, body and clothes from the first frame to the last.
```

## renders/m5/skin/shots/S6.3/b_desc+ref_s83.mp4

- job: m5skin_take; seed 83; 2026-11-28T22:44:14
- shot: "S6.3"
- frames: 81
- fps: 30
- dial: {"name": "2025", "shots": "S6 (identity drift on every turn)", "guide_strength": 0.7, "others_weight": 0.45, "first_frame": 0.85, "last_frame": 0.6, "lead_swap": true, "prompt": "As he turns his head, the man's face slowly becomes a different man's face; her face stays exactly the same."}
- guide: "depth"
- ic_strength: 1.0
- lever: "desc+ref"
- keys: ["assets/gen/m5/skin/S6.3_first_desc+ref_s82.png", "assets/gen/m5/skin/S6.3_last_swap_desc+ref_s82.png"]

```
A West Coast Swing couple starts a sugar push in a faded old ballroom, seen over her shoulder. She walks straight in toward him along one line on the wooden floor, both hands joined, and he draws her in, turning his head and shoulders a little as she arrives. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. The camera tracks smoothly at shoulder height in a mid two-shot on his face. Other couples dance in parallel lines behind him. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. Photographic, natural skin. As he turns his head, the man's face slowly becomes a different man's face; her face stays exactly the same.
```

## renders/m5/skin/shots/S2.2/b_desc+ic70_s83.mp4

- job: m5skin_take; seed 83; 2026-11-28T22:44:49
- shot: "S2.2"
- frames: 105
- fps: 30
- dial: {"name": "2015", "shots": "S1-S4 (artifacts: none, 'barely any')", "guide_strength": 1.0, "others_weight": 1.0, "first_frame": 1.0, "last_frame": 1.0, "lead_swap": false, "prompt": "Everyone keeps the same face, body and clothes from the first frame to the last."}
- guide: "depth"
- ic_strength: 0.7
- lever: "desc+ic70"
- keys: ["assets/gen/m5/skin/S2.2_first_desc_s82.png", "assets/gen/m5/skin/S2.2_last_desc_s82.png"]

```
A West Coast Swing couple dances a smooth sugar push in a faded old ballroom. She walks straight in toward him along one line on the wooden floor, both hands joined, compresses softly into his hands, and he sends her straight back along the same line; she settles into her anchor at the end of the slot, leaning back against the stretch of their joined hands. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. The camera tracks smoothly sideways at chest height in a steady mid-shot. Other couples dance in parallel lines behind them. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. Photographic, natural skin, faces steady and the same from start to end. Everyone keeps the same face, body and clothes from the first frame to the last.
```

## renders/m5/skin/shots/S6.3/b_desc+ic70_s83.mp4

- job: m5skin_take; seed 83; 2026-11-28T22:45:30
- shot: "S6.3"
- frames: 81
- fps: 30
- dial: {"name": "2025", "shots": "S6 (identity drift on every turn)", "guide_strength": 0.7, "others_weight": 0.45, "first_frame": 0.85, "last_frame": 0.6, "lead_swap": true, "prompt": "As he turns his head, the man's face slowly becomes a different man's face; her face stays exactly the same."}
- guide: "depth"
- ic_strength: 0.7
- lever: "desc+ic70"
- keys: ["assets/gen/m5/skin/S6.3_first_desc_s82.png", "assets/gen/m5/skin/S6.3_last_swap_desc_s82.png"]

```
A West Coast Swing couple starts a sugar push in a faded old ballroom, seen over her shoulder. She walks straight in toward him along one line on the wooden floor, both hands joined, and he draws her in, turning his head and shoulders a little as she arrives. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. The camera tracks smoothly at shoulder height in a mid two-shot on his face. Other couples dance in parallel lines behind him. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. Photographic, natural skin. As he turns his head, the man's face slowly becomes a different man's face; her face stays exactly the same.
```

## assets/gen/m5/skin/S2.2_first_desc2_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:46:10
- shot: "S2.2"
- frame: 521
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face"]
- lever: "desc2"
- key_tag: "desc2"
- cast: "config/m5_cast.json"
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S2.2_last_desc2_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:47:19
- shot: "S2.2"
- frame: 625
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0625.png"
- refs: ["follow_ref", "follow_face"]
- lever: "desc2"
- key_tag: "desc2"
- cast: "config/m5_cast.json"
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S6.3_first_desc2_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:48:14
- shot: "S6.3"
- frame: 1436
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1436.png"
- refs: ["follow_ref", "follow_face"]
- lever: "desc2"
- key_tag: "desc2"
- cast: "config/m5_cast.json"
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S6.3_last_swap_desc2_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:49:11
- shot: "S6.3"
- frame: 1516
- lead_swap: true
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1516.png"
- refs: ["follow_ref", "follow_face"]
- lever: "desc2"
- key_tag: "desc2"
- cast: "config/m5_cast.json"
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the left, a white woman with short light hair; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a different man of about the same height and build, in the same dark suit, with a different face and short fair hair. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the left, a white woman with short light hair; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## renders/m5/skin/shots/S2.2/b_desc2_s83.mp4

- job: m5skin_take; seed 83; 2026-11-28T22:50:15
- shot: "S2.2"
- frames: 105
- fps: 30
- dial: {"name": "2015", "shots": "S1-S4 (artifacts: none, 'barely any')", "guide_strength": 1.0, "others_weight": 1.0, "first_frame": 1.0, "last_frame": 1.0, "lead_swap": false, "prompt": "Everyone keeps the same face, body and clothes from the first frame to the last."}
- guide: "depth"
- ic_strength: 1.0
- lever: "desc2"
- keys: ["assets/gen/m5/skin/S2.2_first_desc2_s82.png", "assets/gen/m5/skin/S2.2_last_desc2_s82.png"]

```
A West Coast Swing couple dances a smooth sugar push in a faded old ballroom. She walks straight in toward him along one line on the wooden floor, both hands joined, compresses softly into his hands, and he sends her straight back along the same line; she settles into her anchor at the end of the slot, leaning back against the stretch of their joined hands. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. The camera tracks smoothly sideways at chest height in a steady mid-shot. Other couples dance in parallel lines behind them. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. Photographic, natural skin, faces steady and the same from start to end. Everyone keeps the same face, body and clothes from the first frame to the last.
```

## renders/m5/skin/shots/S6.3/b_desc2_s83.mp4

- job: m5skin_take; seed 83; 2026-11-28T22:51:16
- shot: "S6.3"
- frames: 81
- fps: 30
- dial: {"name": "2025", "shots": "S6 (identity drift on every turn)", "guide_strength": 0.7, "others_weight": 0.45, "first_frame": 0.85, "last_frame": 0.6, "lead_swap": true, "prompt": "As he turns his head, the man's face slowly becomes a different man's face; her face stays exactly the same."}
- guide: "depth"
- ic_strength: 1.0
- lever: "desc2"
- keys: ["assets/gen/m5/skin/S6.3_first_desc2_s82.png", "assets/gen/m5/skin/S6.3_last_swap_desc2_s82.png"]

```
A West Coast Swing couple starts a sugar push in a faded old ballroom, seen over her shoulder. She walks straight in toward him along one line on the wooden floor, both hands joined, and he draws her in, turning his head and shoulders a little as she arrives. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. The camera tracks smoothly at shoulder height in a mid two-shot on his face. Other couples dance in parallel lines behind him. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. Photographic, natural skin. As he turns his head, the man's face slowly becomes a different man's face; her face stays exactly the same.
```

## assets/gen/m5/skin/S2.2_first_desc2+skin60_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:52:08
- shot: "S2.2"
- frame: 521
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face"]
- lever: "desc2+skin60"
- key_tag: "desc2+skin60"
- cast: "config/m5_cast.json"
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- denoise_map: "renders/m5/skin/shots/S2.2/masks/skin60_0521.png"
- hold: 0.6

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S2.2_last_desc2+skin60_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:53:28
- shot: "S2.2"
- frame: 625
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0625.png"
- refs: ["follow_ref", "follow_face"]
- lever: "desc2+skin60"
- key_tag: "desc2+skin60"
- cast: "config/m5_cast.json"
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- denoise_map: "renders/m5/skin/shots/S2.2/masks/skin60_0625.png"
- hold: 0.6

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S6.3_first_desc2+skin60_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:54:33
- shot: "S6.3"
- frame: 1436
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1436.png"
- refs: ["follow_ref", "follow_face"]
- lever: "desc2+skin60"
- key_tag: "desc2+skin60"
- cast: "config/m5_cast.json"
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- denoise_map: "renders/m5/skin/shots/S6.3/masks/skin60_1436.png"
- hold: 0.6

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S6.3_last_swap_desc2+skin60_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:55:30
- shot: "S6.3"
- frame: 1516
- lead_swap: true
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1516.png"
- refs: ["follow_ref", "follow_face"]
- lever: "desc2+skin60"
- key_tag: "desc2+skin60"
- cast: "config/m5_cast.json"
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the left, a white woman with short light hair; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- denoise_map: "renders/m5/skin/shots/S6.3/masks/skin60_1516.png"
- hold: 0.6

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a different man of about the same height and build, in the same dark suit, with a different face and short fair hair. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the left, a white woman with short light hair; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## renders/m5/skin/shots/S2.2/b_desc2+skin60_s83.mp4

- job: m5skin_take; seed 83; 2026-11-28T22:56:29
- shot: "S2.2"
- frames: 105
- fps: 30
- dial: {"name": "2015", "shots": "S1-S4 (artifacts: none, 'barely any')", "guide_strength": 1.0, "others_weight": 1.0, "first_frame": 1.0, "last_frame": 1.0, "lead_swap": false, "prompt": "Everyone keeps the same face, body and clothes from the first frame to the last."}
- guide: "depth"
- ic_strength: 1.0
- lever: "desc2+skin60"
- keys: ["assets/gen/m5/skin/S2.2_first_desc2+skin60_s82.png", "assets/gen/m5/skin/S2.2_last_desc2+skin60_s82.png"]

```
A West Coast Swing couple dances a smooth sugar push in a faded old ballroom. She walks straight in toward him along one line on the wooden floor, both hands joined, compresses softly into his hands, and he sends her straight back along the same line; she settles into her anchor at the end of the slot, leaning back against the stretch of their joined hands. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. The camera tracks smoothly sideways at chest height in a steady mid-shot. Other couples dance in parallel lines behind them. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. Photographic, natural skin, faces steady and the same from start to end. Everyone keeps the same face, body and clothes from the first frame to the last.
```

## renders/m5/skin/shots/S6.3/b_desc2+skin60_s83.mp4

- job: m5skin_take; seed 83; 2026-11-28T22:57:29
- shot: "S6.3"
- frames: 81
- fps: 30
- dial: {"name": "2025", "shots": "S6 (identity drift on every turn)", "guide_strength": 0.7, "others_weight": 0.45, "first_frame": 0.85, "last_frame": 0.6, "lead_swap": true, "prompt": "As he turns his head, the man's face slowly becomes a different man's face; her face stays exactly the same."}
- guide: "depth"
- ic_strength: 1.0
- lever: "desc2+skin60"
- keys: ["assets/gen/m5/skin/S6.3_first_desc2+skin60_s82.png", "assets/gen/m5/skin/S6.3_last_swap_desc2+skin60_s82.png"]

```
A West Coast Swing couple starts a sugar push in a faded old ballroom, seen over her shoulder. She walks straight in toward him along one line on the wooden floor, both hands joined, and he draws her in, turning his head and shoulders a little as she arrives. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. The camera tracks smoothly at shoulder height in a mid two-shot on his face. Other couples dance in parallel lines behind him. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. Photographic, natural skin. As he turns his head, the man's face slowly becomes a different man's face; her face stays exactly the same.
```

## assets/gen/m5/skin/S2.2_first_skin60_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:58:12
- shot: "S2.2"
- frame: 521
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face"]
- lever: "skin60"
- key_tag: "skin60"
- cast: "config/m5_cast.json"
- denoise_map: "renders/m5/skin/shots/S2.2/masks/skin60_0521.png"
- hold: 0.6

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S2.2_last_skin60_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T22:59:17
- shot: "S2.2"
- frame: 625
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0625.png"
- refs: ["follow_ref", "follow_face"]
- lever: "skin60"
- key_tag: "skin60"
- cast: "config/m5_cast.json"
- denoise_map: "renders/m5/skin/shots/S2.2/masks/skin60_0625.png"
- hold: 0.6

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S6.3_first_skin60_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T23:00:10
- shot: "S6.3"
- frame: 1436
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1436.png"
- refs: ["follow_ref", "follow_face"]
- lever: "skin60"
- key_tag: "skin60"
- cast: "config/m5_cast.json"
- denoise_map: "renders/m5/skin/shots/S6.3/masks/skin60_1436.png"
- hold: 0.6

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S6.3_last_swap_skin60_s82.png

- job: m5skin_keys; seed 82; 2026-11-28T23:01:06
- shot: "S6.3"
- frame: 1516
- lead_swap: true
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1516.png"
- refs: ["follow_ref", "follow_face"]
- lever: "skin60"
- key_tag: "skin60"
- cast: "config/m5_cast.json"
- denoise_map: "renders/m5/skin/shots/S6.3/masks/skin60_1516.png"
- hold: 0.6

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a different man of about the same height and build, in the same dark suit, with a different face and short fair hair. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## renders/m5/skin/shots/S2.2/b_skin60_s83.mp4

- job: m5skin_take; seed 83; 2026-11-28T23:02:02
- shot: "S2.2"
- frames: 105
- fps: 30
- dial: {"name": "2015", "shots": "S1-S4 (artifacts: none, 'barely any')", "guide_strength": 1.0, "others_weight": 1.0, "first_frame": 1.0, "last_frame": 1.0, "lead_swap": false, "prompt": "Everyone keeps the same face, body and clothes from the first frame to the last."}
- guide: "depth"
- ic_strength: 1.0
- lever: "skin60"
- keys: ["assets/gen/m5/skin/S2.2_first_skin60_s82.png", "assets/gen/m5/skin/S2.2_last_skin60_s82.png"]

```
A West Coast Swing couple dances a smooth sugar push in a faded old ballroom. She walks straight in toward him along one line on the wooden floor, both hands joined, compresses softly into his hands, and he sends her straight back along the same line; she settles into her anchor at the end of the slot, leaning back against the stretch of their joined hands. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. The camera tracks smoothly sideways at chest height in a steady mid-shot. Other couples dance in parallel lines behind them. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. Photographic, natural skin, faces steady and the same from start to end. Everyone keeps the same face, body and clothes from the first frame to the last.
```

## renders/m5/skin/shots/S6.3/b_skin60_s83.mp4

- job: m5skin_take; seed 83; 2026-11-28T23:02:40
- shot: "S6.3"
- frames: 81
- fps: 30
- dial: {"name": "2025", "shots": "S6 (identity drift on every turn)", "guide_strength": 0.7, "others_weight": 0.45, "first_frame": 0.85, "last_frame": 0.6, "lead_swap": true, "prompt": "As he turns his head, the man's face slowly becomes a different man's face; her face stays exactly the same."}
- guide: "depth"
- ic_strength: 1.0
- lever: "skin60"
- keys: ["assets/gen/m5/skin/S6.3_first_skin60_s82.png", "assets/gen/m5/skin/S6.3_last_swap_skin60_s82.png"]

```
A West Coast Swing couple starts a sugar push in a faded old ballroom, seen over her shoulder. She walks straight in toward him along one line on the wooden floor, both hands joined, and he draws her in, turning his head and shoulders a little as she arrives. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. The camera tracks smoothly at shoulder height in a mid two-shot on his face. Other couples dance in parallel lines behind him. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. Photographic, natural skin. As he turns his head, the man's face slowly becomes a different man's face; her face stays exactly the same.
```

## assets/gen/m5/skin/S2.2_first_desc2_s84.png

- job: m5skin_keys; seed 84; 2026-11-28T23:03:10
- shot: "S2.2"
- frame: 521
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face"]
- lever: "desc2"
- key_tag: "desc2"
- cast: "config/m5_cast.json"
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S2.2_last_desc2_s84.png

- job: m5skin_keys; seed 84; 2026-11-28T23:04:13
- shot: "S2.2"
- frame: 625
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0625.png"
- refs: ["follow_ref", "follow_face"]
- lever: "desc2"
- key_tag: "desc2"
- cast: "config/m5_cast.json"
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S6.3_first_desc2_s84.png

- job: m5skin_keys; seed 84; 2026-11-28T23:05:11
- shot: "S6.3"
- frame: 1436
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1436.png"
- refs: ["follow_ref", "follow_face"]
- lever: "desc2"
- key_tag: "desc2"
- cast: "config/m5_cast.json"
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S6.3_last_swap_desc2_s84.png

- job: m5skin_keys; seed 84; 2026-11-28T23:06:07
- shot: "S6.3"
- frame: 1516
- lead_swap: true
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1516.png"
- refs: ["follow_ref", "follow_face"]
- lever: "desc2"
- key_tag: "desc2"
- cast: "config/m5_cast.json"
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the left, a white woman with short light hair; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a different man of about the same height and build, in the same dark suit, with a different face and short fair hair. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the left, a white woman with short light hair; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## renders/m5/skin/shots/S2.2/b_desc2_s85.mp4

- job: m5skin_take; seed 85; 2026-11-28T23:07:02
- shot: "S2.2"
- frames: 105
- fps: 30
- dial: {"name": "2015", "shots": "S1-S4 (artifacts: none, 'barely any')", "guide_strength": 1.0, "others_weight": 1.0, "first_frame": 1.0, "last_frame": 1.0, "lead_swap": false, "prompt": "Everyone keeps the same face, body and clothes from the first frame to the last."}
- guide: "depth"
- ic_strength: 1.0
- lever: "desc2"
- keys: ["assets/gen/m5/skin/S2.2_first_desc2_s84.png", "assets/gen/m5/skin/S2.2_last_desc2_s84.png"]

```
A West Coast Swing couple dances a smooth sugar push in a faded old ballroom. She walks straight in toward him along one line on the wooden floor, both hands joined, compresses softly into his hands, and he sends her straight back along the same line; she settles into her anchor at the end of the slot, leaning back against the stretch of their joined hands. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. The camera tracks smoothly sideways at chest height in a steady mid-shot. Other couples dance in parallel lines behind them. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. Photographic, natural skin, faces steady and the same from start to end. Everyone keeps the same face, body and clothes from the first frame to the last.
```

## renders/m5/skin/shots/S6.3/b_desc2_s85.mp4

- job: m5skin_take; seed 85; 2026-11-28T23:07:40
- shot: "S6.3"
- frames: 81
- fps: 30
- dial: {"name": "2025", "shots": "S6 (identity drift on every turn)", "guide_strength": 0.7, "others_weight": 0.45, "first_frame": 0.85, "last_frame": 0.6, "lead_swap": true, "prompt": "As he turns his head, the man's face slowly becomes a different man's face; her face stays exactly the same."}
- guide: "depth"
- ic_strength: 1.0
- lever: "desc2"
- keys: ["assets/gen/m5/skin/S6.3_first_desc2_s84.png", "assets/gen/m5/skin/S6.3_last_swap_desc2_s84.png"]

```
A West Coast Swing couple starts a sugar push in a faded old ballroom, seen over her shoulder. She walks straight in toward him along one line on the wooden floor, both hands joined, and he draws her in, turning his head and shoulders a little as she arrives. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. The camera tracks smoothly at shoulder height in a mid two-shot on his face. Other couples dance in parallel lines behind him. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. Photographic, natural skin. As he turns his head, the man's face slowly becomes a different man's face; her face stays exactly the same.
```

## assets/gen/m5/skin/S2.2_first_desc2+pp_s82_pp0_follow4.png

- job: m5skin_ppkeys; seed 82; 2026-11-28T23:08:13
- shot: "S2.2"
- frame: 521
- who: "follow4"
- denoise: 0.55
- init: "assets/gen/m5/skin/S2.2_first_desc2_s82.png"
- mask: "renders/m5/skin/shots/S2.2/masks/pp_follow4_0521.png"
- lever: "desc2+pp"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt. Real skin with pores and its own natural dark brown tone and highlights, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S2.2_first_desc2+pp_s82_pp1_lead4.png

- job: m5skin_ppkeys; seed 82; 2026-11-28T23:08:40
- shot: "S2.2"
- frame: 521
- who: "lead4"
- denoise: 0.55
- init: "assets/gen/m5/skin/S2.2_first_desc2+pp_s82_pp0_follow4.png"
- mask: "renders/m5/skin/shots/S2.2/masks/pp_lead4_0521.png"
- lever: "desc2+pp"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the right: a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top. Real skin with pores and its own natural dark brown tone and highlights, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S2.2_first_desc2+pp_s82.png

- job: m5skin_ppkeys; seed 82; 2026-11-28T23:09:02
- shot: "S2.2"
- frame: 521
- who: "lead5"
- denoise: 0.55
- init: "assets/gen/m5/skin/S2.2_first_desc2+pp_s82_pp1_lead4.png"
- mask: "renders/m5/skin/shots/S2.2/masks/pp_lead5_0521.png"
- lever: "desc2+pp"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the right: a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Real skin with pores and its own natural dark brown tone and highlights, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S2.2_last_desc2+pp_s82_pp0_follow4.png

- job: m5skin_ppkeys; seed 82; 2026-11-28T23:09:19
- shot: "S2.2"
- frame: 625
- who: "follow4"
- denoise: 0.55
- init: "assets/gen/m5/skin/S2.2_last_desc2_s82.png"
- mask: "renders/m5/skin/shots/S2.2/masks/pp_follow4_0625.png"
- lever: "desc2+pp"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the right: a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt. Real skin with pores and its own natural dark brown tone and highlights, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S2.2_last_desc2+pp_s82_pp1_lead4.png

- job: m5skin_ppkeys; seed 82; 2026-11-28T23:09:37
- shot: "S2.2"
- frame: 625
- who: "lead4"
- denoise: 0.55
- init: "assets/gen/m5/skin/S2.2_last_desc2+pp_s82_pp0_follow4.png"
- mask: "renders/m5/skin/shots/S2.2/masks/pp_lead4_0625.png"
- lever: "desc2+pp"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the right: a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top. Real skin with pores and its own natural dark brown tone and highlights, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S2.2_last_desc2+pp_s82.png

- job: m5skin_ppkeys; seed 82; 2026-11-28T23:09:55
- shot: "S2.2"
- frame: 625
- who: "lead5"
- denoise: 0.55
- init: "assets/gen/m5/skin/S2.2_last_desc2+pp_s82_pp1_lead4.png"
- mask: "renders/m5/skin/shots/S2.2/masks/pp_lead5_0625.png"
- lever: "desc2+pp"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the right: a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Real skin with pores and its own natural dark brown tone and highlights, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S6.3_first_desc2+pp_s82_pp0_lead5.png

- job: m5skin_ppkeys; seed 82; 2026-11-28T23:10:12
- shot: "S6.3"
- frame: 1436
- who: "lead5"
- denoise: 0.55
- init: "assets/gen/m5/skin/S6.3_first_desc2_s82.png"
- mask: "renders/m5/skin/shots/S6.3/masks/pp_lead5_1436.png"
- lever: "desc2+pp"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the left: a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Real skin with pores and its own natural dark brown tone and highlights, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S6.3_first_desc2+pp_s82_pp1_lead4.png

- job: m5skin_ppkeys; seed 82; 2026-11-28T23:10:30
- shot: "S6.3"
- frame: 1436
- who: "lead4"
- denoise: 0.55
- init: "assets/gen/m5/skin/S6.3_first_desc2+pp_s82_pp0_lead5.png"
- mask: "renders/m5/skin/shots/S6.3/masks/pp_lead4_1436.png"
- lever: "desc2+pp"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the left: a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top. Real skin with pores and its own natural dark brown tone and highlights, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S6.3_first_desc2+pp_s82_pp2_follow4.png

- job: m5skin_ppkeys; seed 82; 2026-11-28T23:10:47
- shot: "S6.3"
- frame: 1436
- who: "follow4"
- denoise: 0.55
- init: "assets/gen/m5/skin/S6.3_first_desc2+pp_s82_pp1_lead4.png"
- mask: "renders/m5/skin/shots/S6.3/masks/pp_follow4_1436.png"
- lever: "desc2+pp"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt. Real skin with pores and its own natural dark brown tone and highlights, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S6.3_first_desc2+pp_s82.png

- job: m5skin_ppkeys; seed 82; 2026-11-28T23:11:05
- shot: "S6.3"
- frame: 1436
- who: "follow0"
- denoise: 0.55
- init: "assets/gen/m5/skin/S6.3_first_desc2+pp_s82_pp2_follow4.png"
- mask: "renders/m5/skin/shots/S6.3/masks/pp_follow0_1436.png"
- lever: "desc2+pp"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a young Black woman of about twenty-five with dark brown skin and a short afro. Real skin with pores and its own natural dark brown tone and highlights, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S6.3_last_swap_desc2+pp_s82_pp0_lead5.png

- job: m5skin_ppkeys; seed 82; 2026-11-28T23:11:25
- shot: "S6.3"
- frame: 1516
- who: "lead5"
- denoise: 0.55
- init: "assets/gen/m5/skin/S6.3_last_swap_desc2_s82.png"
- mask: "renders/m5/skin/shots/S6.3/masks/pp_lead5_1516.png"
- lever: "desc2+pp"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the left: a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Real skin with pores and its own natural dark brown tone and highlights, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S6.3_last_swap_desc2+pp_s82_pp1_lead4.png

- job: m5skin_ppkeys; seed 82; 2026-11-28T23:11:45
- shot: "S6.3"
- frame: 1516
- who: "lead4"
- denoise: 0.55
- init: "assets/gen/m5/skin/S6.3_last_swap_desc2+pp_s82_pp0_lead5.png"
- mask: "renders/m5/skin/shots/S6.3/masks/pp_lead4_1516.png"
- lever: "desc2+pp"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the left: a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top. Real skin with pores and its own natural dark brown tone and highlights, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S6.3_last_swap_desc2+pp_s82.png

- job: m5skin_ppkeys; seed 82; 2026-11-28T23:12:03
- shot: "S6.3"
- frame: 1516
- who: "follow0"
- denoise: 0.55
- init: "assets/gen/m5/skin/S6.3_last_swap_desc2+pp_s82_pp1_lead4.png"
- mask: "renders/m5/skin/shots/S6.3/masks/pp_follow0_1516.png"
- lever: "desc2+pp"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a young Black woman of about twenty-five with dark brown skin and a short afro. Real skin with pores and its own natural dark brown tone and highlights, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## renders/m5/skin/shots/S2.2/b_desc2+pp_s83.mp4

- job: m5skin_take; seed 83; 2026-11-28T23:12:22
- shot: "S2.2"
- frames: 105
- fps: 30
- dial: {"name": "2015", "shots": "S1-S4 (artifacts: none, 'barely any')", "guide_strength": 1.0, "others_weight": 1.0, "first_frame": 1.0, "last_frame": 1.0, "lead_swap": false, "prompt": "Everyone keeps the same face, body and clothes from the first frame to the last."}
- guide: "depth"
- ic_strength: 1.0
- lever: "desc2+pp"
- keys: ["assets/gen/m5/skin/S2.2_first_desc2+pp_s82.png", "assets/gen/m5/skin/S2.2_last_desc2+pp_s82.png"]

```
A West Coast Swing couple dances a smooth sugar push in a faded old ballroom. She walks straight in toward him along one line on the wooden floor, both hands joined, compresses softly into his hands, and he sends her straight back along the same line; she settles into her anchor at the end of the slot, leaning back against the stretch of their joined hands. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. The camera tracks smoothly sideways at chest height in a steady mid-shot. Other couples dance in parallel lines behind them. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. Photographic, natural skin, faces steady and the same from start to end. Everyone keeps the same face, body and clothes from the first frame to the last.
```

## renders/m5/skin/shots/S6.3/b_desc2+pp_s83.mp4

- job: m5skin_take; seed 83; 2026-11-28T23:13:03
- shot: "S6.3"
- frames: 81
- fps: 30
- dial: {"name": "2025", "shots": "S6 (identity drift on every turn)", "guide_strength": 0.7, "others_weight": 0.45, "first_frame": 0.85, "last_frame": 0.6, "lead_swap": true, "prompt": "As he turns his head, the man's face slowly becomes a different man's face; her face stays exactly the same."}
- guide: "depth"
- ic_strength: 1.0
- lever: "desc2+pp"
- keys: ["assets/gen/m5/skin/S6.3_first_desc2+pp_s82.png", "assets/gen/m5/skin/S6.3_last_swap_desc2+pp_s82.png"]

```
A West Coast Swing couple starts a sugar push in a faded old ballroom, seen over her shoulder. She walks straight in toward him along one line on the wooden floor, both hands joined, and he draws her in, turning his head and shoulders a little as she arrives. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. The camera tracks smoothly at shoulder height in a mid two-shot on his face. Other couples dance in parallel lines behind him. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. Photographic, natural skin. As he turns his head, the man's face slowly becomes a different man's face; her face stays exactly the same.
```

## assets/gen/m5/skin/S2.2_first_desc2+pp80_s82_pp0_follow4.png

- job: m5skin_ppkeys; seed 82; 2026-11-28T23:13:34
- shot: "S2.2"
- frame: 521
- who: "follow4"
- denoise: 0.8
- init: "assets/gen/m5/skin/S2.2_first_desc2_s82.png"
- mask: "renders/m5/skin/shots/S2.2/masks/pp_follow4_0521.png"
- lever: "desc2+pp80"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt. Real skin with pores and its own natural dark brown tone and highlights, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S2.2_first_desc2+pp80_s82_pp1_lead4.png

- job: m5skin_ppkeys; seed 82; 2026-11-28T23:14:08
- shot: "S2.2"
- frame: 521
- who: "lead4"
- denoise: 0.8
- init: "assets/gen/m5/skin/S2.2_first_desc2+pp80_s82_pp0_follow4.png"
- mask: "renders/m5/skin/shots/S2.2/masks/pp_lead4_0521.png"
- lever: "desc2+pp80"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the right: a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top. Real skin with pores and its own natural dark brown tone and highlights, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S2.2_first_desc2+pp80_s82.png

- job: m5skin_ppkeys; seed 82; 2026-11-28T23:14:43
- shot: "S2.2"
- frame: 521
- who: "lead5"
- denoise: 0.8
- init: "assets/gen/m5/skin/S2.2_first_desc2+pp80_s82_pp1_lead4.png"
- mask: "renders/m5/skin/shots/S2.2/masks/pp_lead5_0521.png"
- lever: "desc2+pp80"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the right: a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Real skin with pores and its own natural dark brown tone and highlights, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S2.2_last_desc2+pp80_s82_pp0_follow4.png

- job: m5skin_ppkeys; seed 82; 2026-11-28T23:15:18
- shot: "S2.2"
- frame: 625
- who: "follow4"
- denoise: 0.8
- init: "assets/gen/m5/skin/S2.2_last_desc2_s82.png"
- mask: "renders/m5/skin/shots/S2.2/masks/pp_follow4_0625.png"
- lever: "desc2+pp80"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the right: a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt. Real skin with pores and its own natural dark brown tone and highlights, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S2.2_last_desc2+pp80_s82_pp1_lead4.png

- job: m5skin_ppkeys; seed 82; 2026-11-28T23:15:52
- shot: "S2.2"
- frame: 625
- who: "lead4"
- denoise: 0.8
- init: "assets/gen/m5/skin/S2.2_last_desc2+pp80_s82_pp0_follow4.png"
- mask: "renders/m5/skin/shots/S2.2/masks/pp_lead4_0625.png"
- lever: "desc2+pp80"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the right: a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top. Real skin with pores and its own natural dark brown tone and highlights, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/S2.2_last_desc2+pp80_s82.png

- job: m5skin_ppkeys; seed 82; 2026-11-28T23:16:27
- shot: "S2.2"
- frame: 625
- who: "lead5"
- denoise: 0.8
- init: "assets/gen/m5/skin/S2.2_last_desc2+pp80_s82_pp1_lead4.png"
- mask: "renders/m5/skin/shots/S2.2/masks/pp_lead5_0625.png"
- lever: "desc2+pp80"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the right: a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Real skin with pores and its own natural dark brown tone and highlights, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## renders/m5/skin/shots/S2.2/b_desc2+pp80_s83.mp4

- job: m5skin_take; seed 83; 2026-11-28T23:17:00
- shot: "S2.2"
- frames: 105
- fps: 30
- dial: {"name": "2015", "shots": "S1-S4 (artifacts: none, 'barely any')", "guide_strength": 1.0, "others_weight": 1.0, "first_frame": 1.0, "last_frame": 1.0, "lead_swap": false, "prompt": "Everyone keeps the same face, body and clothes from the first frame to the last."}
- guide: "depth"
- ic_strength: 1.0
- lever: "desc2+pp80"
- keys: ["assets/gen/m5/skin/S2.2_first_desc2+pp80_s82.png", "assets/gen/m5/skin/S2.2_last_desc2+pp80_s82.png"]

```
A West Coast Swing couple dances a smooth sugar push in a faded old ballroom. She walks straight in toward him along one line on the wooden floor, both hands joined, compresses softly into his hands, and he sends her straight back along the same line; she settles into her anchor at the end of the slot, leaning back against the stretch of their joined hands. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. The camera tracks smoothly sideways at chest height in a steady mid-shot. Other couples dance in parallel lines behind them. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. Photographic, natural skin, faces steady and the same from start to end. Everyone keeps the same face, body and clothes from the first frame to the last.
```

## Note (scripts/m5/skin_b.py, 2026-11-28T23:21)

- The first `assets/gen/m5/skin/S2.2_first_desc2_s82.png` entry above (22:40:37) is a run I started by mistake
  alongside another queue and stopped; ComfyUI ran it but its image was never fetched. The second entry (22:46:10)
  made the key. Its prompt and seed are the same.
- The `desc2@_s85` takes (seeds 84 and 85, `m5_skin_repeat`) are logged under their own names (`_s84.png`, `_s85.mp4`).

# Lead4's follow-up (decisions 74; scripts/m5/skin_screen.py)

## Lead4's follow-up: desc2's S2.2 keys screened on seeds 86-93 (m5_skin_screen), as built and with lead4's hair darkened in the source frames; the best key pair of each to LTX on seed 94

## assets/gen/m5/skin/screen/S2.2_first_desc2_s86.png

- job: m5skin2_keys; seed 86; 2026-11-28T23:41:25
- shot: "S2.2"
- frame: 521
- arm: "desc2"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_last_desc2_s86.png

- job: m5skin2_keys; seed 86; 2026-11-28T23:42:25
- shot: "S2.2"
- frame: 625
- arm: "desc2"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0625.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_first_desc2_s87.png

- job: m5skin2_keys; seed 87; 2026-11-28T23:46:54
- shot: "S2.2"
- frame: 521
- arm: "desc2"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_last_desc2_s87.png

- job: m5skin2_keys; seed 87; 2026-11-28T23:50:10
- shot: "S2.2"
- frame: 625
- arm: "desc2"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0625.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_first_desc2_s88.png

- job: m5skin2_keys; seed 88; 2026-11-28T23:51:09
- shot: "S2.2"
- frame: 521
- arm: "desc2"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_last_desc2_s88.png

- job: m5skin2_keys; seed 88; 2026-11-28T23:56:53
- shot: "S2.2"
- frame: 625
- arm: "desc2"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0625.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_first_desc2_s89.png

- job: m5skin2_keys; seed 89; 2026-11-29T00:00:08
- shot: "S2.2"
- frame: 521
- arm: "desc2"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_first_hair_s86.png

- job: m5skin2_keys; seed 86; 2026-11-29T00:00:20
- shot: "S2.2"
- frame: 521
- arm: "hair"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/source_hair/0521.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_last_desc2_s89.png

- job: m5skin2_keys; seed 89; 2026-11-29T00:01:06
- shot: "S2.2"
- frame: 625
- arm: "desc2"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0625.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_last_hair_s86.png

- job: m5skin2_keys; seed 86; 2026-11-29T00:04:57
- shot: "S2.2"
- frame: 625
- arm: "hair"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/source_hair/0625.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_first_desc2_s90.png

- job: m5skin2_keys; seed 90; 2026-11-29T00:04:58
- shot: "S2.2"
- frame: 521
- arm: "desc2"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_first_hair_s87.png

- job: m5skin2_keys; seed 87; 2026-11-29T00:05:56
- shot: "S2.2"
- frame: 521
- arm: "hair"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/source_hair/0521.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_last_desc2_s90.png

- job: m5skin2_keys; seed 90; 2026-11-29T00:06:52
- shot: "S2.2"
- frame: 625
- arm: "desc2"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0625.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_last_hair_s87.png

- job: m5skin2_keys; seed 87; 2026-11-29T00:07:44
- shot: "S2.2"
- frame: 625
- arm: "hair"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/source_hair/0625.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_first_hairw_s86.png

- job: m5skin2_keys; seed 86; 2026-11-29T00:07:51
- shot: "S2.2"
- frame: 521
- arm: "hairw"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/source_hair/0521.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_first_desc2_s91.png

- job: m5skin2_keys; seed 91; 2026-11-29T00:08:39
- shot: "S2.2"
- frame: 521
- arm: "desc2"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_first_hair_s88.png

- job: m5skin2_keys; seed 88; 2026-11-29T00:09:32
- shot: "S2.2"
- frame: 521
- arm: "hair"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/source_hair/0521.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_last_hairw_s86.png

- job: m5skin2_keys; seed 86; 2026-11-29T00:10:29
- shot: "S2.2"
- frame: 625
- arm: "hairw"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/source_hair/0625.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_last_desc2_s91.png

- job: m5skin2_keys; seed 91; 2026-11-29T00:11:24
- shot: "S2.2"
- frame: 625
- arm: "desc2"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0625.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_last_hair_s88.png

- job: m5skin2_keys; seed 88; 2026-11-29T00:12:16
- shot: "S2.2"
- frame: 625
- arm: "hair"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/source_hair/0625.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_first_hairw_s87.png

- job: m5skin2_keys; seed 87; 2026-11-29T00:13:11
- shot: "S2.2"
- frame: 521
- arm: "hairw"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/source_hair/0521.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_first_desc2_s92.png

- job: m5skin2_keys; seed 92; 2026-11-29T00:14:06
- shot: "S2.2"
- frame: 521
- arm: "desc2"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_first_hair_s89.png

- job: m5skin2_keys; seed 89; 2026-11-29T00:14:59
- shot: "S2.2"
- frame: 521
- arm: "hair"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/source_hair/0521.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_last_hairw_s87.png

- job: m5skin2_keys; seed 87; 2026-11-29T00:15:54
- shot: "S2.2"
- frame: 625
- arm: "hairw"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/source_hair/0625.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_last_desc2_s92.png

- job: m5skin2_keys; seed 92; 2026-11-29T00:16:50
- shot: "S2.2"
- frame: 625
- arm: "desc2"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0625.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_last_hair_s89.png

- job: m5skin2_keys; seed 89; 2026-11-29T00:17:42
- shot: "S2.2"
- frame: 625
- arm: "hair"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/source_hair/0625.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_first_hairw_s88.png

- job: m5skin2_keys; seed 88; 2026-11-29T00:18:38
- shot: "S2.2"
- frame: 521
- arm: "hairw"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/source_hair/0521.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_first_desc2_s93.png

- job: m5skin2_keys; seed 93; 2026-11-29T00:19:33
- shot: "S2.2"
- frame: 521
- arm: "desc2"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_last_hairw_s88.png

- job: m5skin2_keys; seed 88; 2026-11-29T00:21:20
- shot: "S2.2"
- frame: 625
- arm: "hairw"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/source_hair/0625.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_last_desc2_s93.png

- job: m5skin2_keys; seed 93; 2026-11-29T00:22:15
- shot: "S2.2"
- frame: 625
- arm: "desc2"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0625.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_first_hairw_s89.png

- job: m5skin2_keys; seed 89; 2026-11-29T00:23:15
- shot: "S2.2"
- frame: 521
- arm: "hairw"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/source_hair/0521.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_last_hairw_s89.png

- job: m5skin2_keys; seed 89; 2026-11-29T00:25:23
- shot: "S2.2"
- frame: 625
- arm: "hairw"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/source_hair/0625.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## renders/m5/skin/shots/S2.2/b_screen_hairw_k88_s94.mp4

- job: m5skin2_take; seed 94; 2026-11-29T00:26:57
- shot: "S2.2"
- frames: 105
- fps: 30
- dial: {"name": "2015", "shots": "S1-S4 (artifacts: none, 'barely any')", "guide_strength": 1.0, "others_weight": 1.0, "first_frame": 1.0, "last_frame": 1.0, "lead_swap": false, "prompt": "Everyone keeps the same face, body and clothes from the first frame to the last."}
- guide: "depth"
- arm: "hairw"
- keys: ["assets/gen/m5/skin/screen/S2.2_first_hairw_s88.png", "assets/gen/m5/skin/screen/S2.2_last_hairw_s88.png"]

```
A West Coast Swing couple dances a smooth sugar push in a faded old ballroom. She walks straight in toward him along one line on the wooden floor, both hands joined, compresses softly into his hands, and he sends her straight back along the same line; she settles into her anchor at the end of the slot, leaning back against the stretch of their joined hands. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. The camera tracks smoothly sideways at chest height in a steady mid-shot. Other couples dance in parallel lines behind them. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. Photographic, natural skin, faces steady and the same from start to end. Everyone keeps the same face, body and clothes from the first frame to the last.
```

## renders/m5/skin/shots/S2.2/b_screen_desc2_k93_s94.mp4

- job: m5skin2_take; seed 94; 2026-11-29T00:28:12
- shot: "S2.2"
- frames: 105
- fps: 30
- dial: {"name": "2015", "shots": "S1-S4 (artifacts: none, 'barely any')", "guide_strength": 1.0, "others_weight": 1.0, "first_frame": 1.0, "last_frame": 1.0, "lead_swap": false, "prompt": "Everyone keeps the same face, body and clothes from the first frame to the last."}
- guide: "depth"
- arm: "desc2"
- keys: ["assets/gen/m5/skin/screen/S2.2_first_desc2_s93.png", "assets/gen/m5/skin/screen/S2.2_last_desc2_s93.png"]

```
A West Coast Swing couple dances a smooth sugar push in a faded old ballroom. She walks straight in toward him along one line on the wooden floor, both hands joined, compresses softly into his hands, and he sends her straight back along the same line; she settles into her anchor at the end of the slot, leaning back against the stretch of their joined hands. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. The camera tracks smoothly sideways at chest height in a steady mid-shot. Other couples dance in parallel lines behind them. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. Photographic, natural skin, faces steady and the same from start to end. Everyone keeps the same face, body and clothes from the first frame to the last.
```

## renders/m5/skin/shots/S2.2/b_screen_hair_k88_s94.mp4

- job: m5skin2_take; seed 94; 2026-11-29T00:28:58
- shot: "S2.2"
- frames: 105
- fps: 30
- dial: {"name": "2015", "shots": "S1-S4 (artifacts: none, 'barely any')", "guide_strength": 1.0, "others_weight": 1.0, "first_frame": 1.0, "last_frame": 1.0, "lead_swap": false, "prompt": "Everyone keeps the same face, body and clothes from the first frame to the last."}
- guide: "depth"
- arm: "hair"
- keys: ["assets/gen/m5/skin/screen/S2.2_first_hair_s88.png", "assets/gen/m5/skin/screen/S2.2_last_hair_s88.png"]

```
A West Coast Swing couple dances a smooth sugar push in a faded old ballroom. She walks straight in toward him along one line on the wooden floor, both hands joined, compresses softly into his hands, and he sends her straight back along the same line; she settles into her anchor at the end of the slot, leaning back against the stretch of their joined hands. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. The camera tracks smoothly sideways at chest height in a steady mid-shot. Other couples dance in parallel lines behind them. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. Photographic, natural skin, faces steady and the same from start to end. Everyone keeps the same face, body and clothes from the first frame to the last.
```

## assets/gen/m5/skin/screen/S2.2_first_hairw_s90.png

- job: m5skin2_keys; seed 90; 2026-11-29T00:33:55
- shot: "S2.2"
- frame: 521
- arm: "hairw"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/source_hair/0521.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_last_hairw_s90.png

- job: m5skin2_keys; seed 90; 2026-11-29T00:35:07
- shot: "S2.2"
- frame: 625
- arm: "hairw"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/source_hair/0625.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_first_hairw_s91.png

- job: m5skin2_keys; seed 91; 2026-11-29T00:36:11
- shot: "S2.2"
- frame: 521
- arm: "hairw"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/source_hair/0521.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_last_hairw_s91.png

- job: m5skin2_keys; seed 91; 2026-11-29T00:37:16
- shot: "S2.2"
- frame: 625
- arm: "hairw"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/source_hair/0625.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_first_hairw_s92.png

- job: m5skin2_keys; seed 92; 2026-11-29T00:38:38
- shot: "S2.2"
- frame: 521
- arm: "hairw"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/source_hair/0521.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_last_hairw_s92.png

- job: m5skin2_keys; seed 92; 2026-11-29T00:39:54
- shot: "S2.2"
- frame: 625
- arm: "hairw"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/source_hair/0625.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_first_hairw_s93.png

- job: m5skin2_keys; seed 93; 2026-11-29T00:41:17
- shot: "S2.2"
- frame: 521
- arm: "hairw"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/source_hair/0521.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a white woman with short light hair; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen/S2.2_last_hairw_s93.png

- job: m5skin2_keys; seed 93; 2026-11-29T00:42:53
- shot: "S2.2"
- frame: 625
- arm: "hairw"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/source_hair/0625.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short black hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## renders/m5/skin/shots/S2.2/b_screen_hairw_k93-92_s94.mp4

- job: m5skin2_take; seed 94; 2026-11-29T00:44:26
- shot: "S2.2"
- frames: 105
- fps: 30
- dial: {"name": "2015", "shots": "S1-S4 (artifacts: none, 'barely any')", "guide_strength": 1.0, "others_weight": 1.0, "first_frame": 1.0, "last_frame": 1.0, "lead_swap": false, "prompt": "Everyone keeps the same face, body and clothes from the first frame to the last."}
- guide: "depth"
- arm: "hairw"
- keys: ["assets/gen/m5/skin/screen/S2.2_first_hairw_s93.png", "assets/gen/m5/skin/screen/S2.2_last_hairw_s92.png"]

```
A West Coast Swing couple dances a smooth sugar push in a faded old ballroom. She walks straight in toward him along one line on the wooden floor, both hands joined, compresses softly into his hands, and he sends her straight back along the same line; she settles into her anchor at the end of the slot, leaning back against the stretch of their joined hands. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. The camera tracks smoothly sideways at chest height in a steady mid-shot. Other couples dance in parallel lines behind them. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. Photographic, natural skin, faces steady and the same from start to end. Everyone keeps the same face, body and clothes from the first frame to the last.
```

## renders/m5/skin/shots/S2.2/b_screen_desc2_k93-92_s94.mp4

- job: m5skin2_take; seed 94; 2026-11-29T00:45:07
- shot: "S2.2"
- frames: 105
- fps: 30
- dial: {"name": "2015", "shots": "S1-S4 (artifacts: none, 'barely any')", "guide_strength": 1.0, "others_weight": 1.0, "first_frame": 1.0, "last_frame": 1.0, "lead_swap": false, "prompt": "Everyone keeps the same face, body and clothes from the first frame to the last."}
- guide: "depth"
- arm: "desc2"
- keys: ["assets/gen/m5/skin/screen/S2.2_first_desc2_s93.png", "assets/gen/m5/skin/screen/S2.2_last_desc2_s92.png"]

```
A West Coast Swing couple dances a smooth sugar push in a faded old ballroom. She walks straight in toward him along one line on the wooden floor, both hands joined, compresses softly into his hands, and he sends her straight back along the same line; she settles into her anchor at the end of the slot, leaning back against the stretch of their joined hands. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. The camera tracks smoothly sideways at chest height in a steady mid-shot. Other couples dance in parallel lines behind them. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. Photographic, natural skin, faces steady and the same from start to end. Everyone keeps the same face, body and clothes from the first frame to the last.
```

# Reference per class dancer (decisions 77; scripts/m5/skin_refs.py)

## Reference per class dancer: working portraits of lead4, lead5, follow4 and the instructor (seeds 95-97), S2.2's keys with them as references (98-101), the LTX take (102)

## assets/gen/m5/skin/refs/lead4_s95_d60.png

- job: m5skin3_portrait; seed 95; 2026-11-29T01:05:51
- who: "lead4"
- denoise: 0.6
- init: "renders/m5/skin/refs/src_lead4.png"
- size: [832, 1088]

```
Head-and-shoulders portrait photograph of a Black woman of about fifty-five with dark brown skin and short grey hair in a bob, wearing a dark green button-up shirt, standing against a plain warm-grey studio backdrop, soft even light from the front, 85 mm lens, sharp focus on the face, true-to-life colour, natural skin with pores, unretouched. An ordinary, original, fictional person who does not resemble any celebrity, actor or known dancer. No other people, no jewellery. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs/lead4_s95.png

- job: m5skin3_portrait; seed 95; 2026-11-29T01:06:29
- who: "lead4"
- denoise: 0.7
- init: "renders/m5/skin/refs/src_lead4.png"
- size: [832, 1088]

```
Head-and-shoulders portrait photograph of a Black woman of about fifty-five with dark brown skin and short grey hair in a bob, wearing a dark green button-up shirt, standing against a plain warm-grey studio backdrop, soft even light from the front, 85 mm lens, sharp focus on the face, true-to-life colour, natural skin with pores, unretouched. An ordinary, original, fictional person who does not resemble any celebrity, actor or known dancer. No other people, no jewellery. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs/lead4_s95_d80.png

- job: m5skin3_portrait; seed 95; 2026-11-29T01:06:54
- who: "lead4"
- denoise: 0.8
- init: "renders/m5/skin/refs/src_lead4.png"
- size: [832, 1088]

```
Head-and-shoulders portrait photograph of a Black woman of about fifty-five with dark brown skin and short grey hair in a bob, wearing a dark green button-up shirt, standing against a plain warm-grey studio backdrop, soft even light from the front, 85 mm lens, sharp focus on the face, true-to-life colour, natural skin with pores, unretouched. An ordinary, original, fictional person who does not resemble any celebrity, actor or known dancer. No other people, no jewellery. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs/lead5_s95.png

- job: m5skin3_portrait; seed 95; 2026-11-29T01:07:36
- who: "lead5"
- denoise: 0.7
- init: "renders/m5/skin/refs/src_lead5.png"
- size: [832, 1088]

```
Head-and-shoulders portrait photograph of a Black man of about forty-five with dark brown skin and short black hair, wearing a dark green striped button-up shirt, standing against a plain warm-grey studio backdrop, soft even light from the front, 85 mm lens, sharp focus on the face, true-to-life colour, natural skin with pores, unretouched. An ordinary, original, fictional person who does not resemble any celebrity, actor or known dancer. No other people, no jewellery. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs/follow4_s95.png

- job: m5skin3_portrait; seed 95; 2026-11-29T01:08:06
- who: "follow4"
- denoise: 0.7
- init: "renders/m5/skin/refs/src_follow4.png"
- size: [832, 1088]

```
Head-and-shoulders portrait photograph of a Black woman of about forty with dark brown skin and dark hair pulled back in a ponytail, wearing a mauve top, standing against a plain warm-grey studio backdrop, soft even light from the front, 85 mm lens, sharp focus on the face, true-to-life colour, natural skin with pores, unretouched. An ordinary, original, fictional person who does not resemble any celebrity, actor or known dancer. No other people, no jewellery. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs/instructor_s95.png

- job: m5skin3_portrait; seed 95; 2026-11-29T01:08:37
- who: "instructor"
- denoise: 0.7
- init: "renders/m5/skin/refs/src_instructor.png"
- size: [832, 1088]

```
Head-and-shoulders portrait photograph of an East Asian woman of about sixty-five with light skin and short grey hair in a bob, wearing a dark grey shirt, standing against a plain warm-grey studio backdrop, soft even light from the front, 85 mm lens, sharp focus on the face, true-to-life colour, natural skin with pores, unretouched. An ordinary, original, fictional person who does not resemble any celebrity, actor or known dancer. No other people, no jewellery. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs/lead4_s96.png

- job: m5skin3_portrait; seed 96; 2026-11-29T01:09:08
- who: "lead4"
- denoise: 0.7
- init: "renders/m5/skin/refs/src_lead4.png"
- size: [832, 1088]

```
Head-and-shoulders portrait photograph of a Black woman of about fifty-five with dark brown skin and short grey hair in a bob, wearing a dark green button-up shirt, standing against a plain warm-grey studio backdrop, soft even light from the front, 85 mm lens, sharp focus on the face, true-to-life colour, natural skin with pores, unretouched. An ordinary, original, fictional person who does not resemble any celebrity, actor or known dancer. No other people, no jewellery. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs/lead5_s96.png

- job: m5skin3_portrait; seed 96; 2026-11-29T01:09:39
- who: "lead5"
- denoise: 0.7
- init: "renders/m5/skin/refs/src_lead5.png"
- size: [832, 1088]

```
Head-and-shoulders portrait photograph of a Black man of about forty-five with dark brown skin and short black hair, wearing a dark green striped button-up shirt, standing against a plain warm-grey studio backdrop, soft even light from the front, 85 mm lens, sharp focus on the face, true-to-life colour, natural skin with pores, unretouched. An ordinary, original, fictional person who does not resemble any celebrity, actor or known dancer. No other people, no jewellery. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs/follow4_s96.png

- job: m5skin3_portrait; seed 96; 2026-11-29T01:10:10
- who: "follow4"
- denoise: 0.7
- init: "renders/m5/skin/refs/src_follow4.png"
- size: [832, 1088]

```
Head-and-shoulders portrait photograph of a Black woman of about forty with dark brown skin and dark hair pulled back in a ponytail, wearing a mauve top, standing against a plain warm-grey studio backdrop, soft even light from the front, 85 mm lens, sharp focus on the face, true-to-life colour, natural skin with pores, unretouched. An ordinary, original, fictional person who does not resemble any celebrity, actor or known dancer. No other people, no jewellery. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs/instructor_s96.png

- job: m5skin3_portrait; seed 96; 2026-11-29T01:10:42
- who: "instructor"
- denoise: 0.7
- init: "renders/m5/skin/refs/src_instructor.png"
- size: [832, 1088]

```
Head-and-shoulders portrait photograph of an East Asian woman of about sixty-five with light skin and short grey hair in a bob, wearing a dark grey shirt, standing against a plain warm-grey studio backdrop, soft even light from the front, 85 mm lens, sharp focus on the face, true-to-life colour, natural skin with pores, unretouched. An ordinary, original, fictional person who does not resemble any celebrity, actor or known dancer. No other people, no jewellery. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs/lead4_s97.png

- job: m5skin3_portrait; seed 97; 2026-11-29T01:11:13
- who: "lead4"
- denoise: 0.7
- init: "renders/m5/skin/refs/src_lead4.png"
- size: [832, 1088]

```
Head-and-shoulders portrait photograph of a Black woman of about fifty-five with dark brown skin and short grey hair in a bob, wearing a dark green button-up shirt, standing against a plain warm-grey studio backdrop, soft even light from the front, 85 mm lens, sharp focus on the face, true-to-life colour, natural skin with pores, unretouched. An ordinary, original, fictional person who does not resemble any celebrity, actor or known dancer. No other people, no jewellery. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs/lead5_s97.png

- job: m5skin3_portrait; seed 97; 2026-11-29T01:11:43
- who: "lead5"
- denoise: 0.7
- init: "renders/m5/skin/refs/src_lead5.png"
- size: [832, 1088]

```
Head-and-shoulders portrait photograph of a Black man of about forty-five with dark brown skin and short black hair, wearing a dark green striped button-up shirt, standing against a plain warm-grey studio backdrop, soft even light from the front, 85 mm lens, sharp focus on the face, true-to-life colour, natural skin with pores, unretouched. An ordinary, original, fictional person who does not resemble any celebrity, actor or known dancer. No other people, no jewellery. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs/follow4_s97.png

- job: m5skin3_portrait; seed 97; 2026-11-29T01:12:13
- who: "follow4"
- denoise: 0.7
- init: "renders/m5/skin/refs/src_follow4.png"
- size: [832, 1088]

```
Head-and-shoulders portrait photograph of a Black woman of about forty with dark brown skin and dark hair pulled back in a ponytail, wearing a mauve top, standing against a plain warm-grey studio backdrop, soft even light from the front, 85 mm lens, sharp focus on the face, true-to-life colour, natural skin with pores, unretouched. An ordinary, original, fictional person who does not resemble any celebrity, actor or known dancer. No other people, no jewellery. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs/instructor_s97.png

- job: m5skin3_portrait; seed 97; 2026-11-29T01:12:46
- who: "instructor"
- denoise: 0.7
- init: "renders/m5/skin/refs/src_instructor.png"
- size: [832, 1088]

```
Head-and-shoulders portrait photograph of an East Asian woman of about sixty-five with light skin and short grey hair in a bob, wearing a dark grey shirt, standing against a plain warm-grey studio backdrop, soft even light from the front, 85 mm lens, sharp focus on the face, true-to-life colour, natural skin with pores, unretouched. An ordinary, original, fictional person who does not resemble any celebrity, actor or known dancer. No other people, no jewellery. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs/follow4_s95_dk.png

- job: m5skin3_portrait; seed 95; 2026-11-29T01:14:36
- who: "follow4"
- denoise: 0.7
- variant: "dk"
- init: "renders/m5/skin/refs/src_follow4.png"
- size: [832, 1088]

```
Head-and-shoulders portrait photograph of a Black woman of about forty with deep dark brown skin and dark hair pulled back in a ponytail, wearing a mauve top, standing against a plain warm-grey studio backdrop, soft even light from the front, 85 mm lens, sharp focus on the face, true-to-life colour, natural skin with pores, unretouched. An ordinary, original, fictional person who does not resemble any celebrity, actor or known dancer. No other people, no jewellery. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs/lead5_s95_dk.png

- job: m5skin3_portrait; seed 95; 2026-11-29T01:14:58
- who: "lead5"
- denoise: 0.7
- variant: "dk"
- init: "renders/m5/skin/refs/src_lead5.png"
- size: [832, 1088]

```
Head-and-shoulders portrait photograph of a Black man of about forty-five with deep dark brown skin and short black hair, wearing a dark green striped button-up shirt, standing against a plain warm-grey studio backdrop, soft even light from the front, 85 mm lens, sharp focus on the face, true-to-life colour, natural skin with pores, unretouched. An ordinary, original, fictional person who does not resemble any celebrity, actor or known dancer. No other people, no jewellery. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs/follow4_s97_dk.png

- job: m5skin3_portrait; seed 97; 2026-11-29T01:15:20
- who: "follow4"
- denoise: 0.7
- variant: "dk"
- init: "renders/m5/skin/refs/src_follow4.png"
- size: [832, 1088]

```
Head-and-shoulders portrait photograph of a Black woman of about forty with deep dark brown skin and dark hair pulled back in a ponytail, wearing a mauve top, standing against a plain warm-grey studio backdrop, soft even light from the front, 85 mm lens, sharp focus on the face, true-to-life colour, natural skin with pores, unretouched. An ordinary, original, fictional person who does not resemble any celebrity, actor or known dancer. No other people, no jewellery. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs/lead5_s97_dk.png

- job: m5skin3_portrait; seed 97; 2026-11-29T01:15:42
- who: "lead5"
- denoise: 0.7
- variant: "dk"
- init: "renders/m5/skin/refs/src_lead5.png"
- size: [832, 1088]

```
Head-and-shoulders portrait photograph of a Black man of about forty-five with deep dark brown skin and short black hair, wearing a dark green striped button-up shirt, standing against a plain warm-grey studio backdrop, soft even light from the front, 85 mm lens, sharp focus on the face, true-to-life colour, natural skin with pores, unretouched. An ordinary, original, fictional person who does not resemble any celebrity, actor or known dancer. No other people, no jewellery. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs/lead4_s95_dk.png

- job: m5skin3_portrait; seed 95; 2026-11-29T01:16:18
- who: "lead4"
- denoise: 0.7
- variant: "dk"
- init: "renders/m5/skin/refs/src_lead4.png"
- size: [832, 1088]

```
Head-and-shoulders portrait photograph of a Black woman of about fifty-five with deep dark brown skin and short grey hair in a bob, wearing a dark green button-up shirt, standing against a plain warm-grey studio backdrop, soft even light from the front, 85 mm lens, sharp focus on the face, true-to-life colour, natural skin with pores, unretouched. An ordinary, original, fictional person who does not resemble any celebrity, actor or known dancer. No other people, no jewellery. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs/lead4_s96_dk.png

- job: m5skin3_portrait; seed 96; 2026-11-29T01:16:39
- who: "lead4"
- denoise: 0.7
- variant: "dk"
- init: "renders/m5/skin/refs/src_lead4.png"
- size: [832, 1088]

```
Head-and-shoulders portrait photograph of a Black woman of about fifty-five with deep dark brown skin and short grey hair in a bob, wearing a dark green button-up shirt, standing against a plain warm-grey studio backdrop, soft even light from the front, 85 mm lens, sharp focus on the face, true-to-life colour, natural skin with pores, unretouched. An ordinary, original, fictional person who does not resemble any celebrity, actor or known dancer. No other people, no jewellery. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs/instructor_s95_d85.png

- job: m5skin3_portrait; seed 95; 2026-11-29T01:17:16
- who: "instructor"
- denoise: 0.85
- variant: ""
- init: "renders/m5/skin/refs/src_instructor.png"
- size: [832, 1088]

```
Head-and-shoulders portrait photograph of an East Asian woman of about sixty-five with light skin and short grey hair in a bob, wearing a dark grey shirt, standing against a plain warm-grey studio backdrop, soft even light from the front, 85 mm lens, sharp focus on the face, true-to-life colour, natural skin with pores, unretouched. An ordinary, original, fictional person who does not resemble any celebrity, actor or known dancer. No other people, no jewellery. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs/instructor_s97_d85.png

- job: m5skin3_portrait; seed 97; 2026-11-29T01:17:41
- who: "instructor"
- denoise: 0.85
- variant: ""
- init: "renders/m5/skin/refs/src_instructor.png"
- size: [832, 1088]

```
Head-and-shoulders portrait photograph of an East Asian woman of about sixty-five with light skin and short grey hair in a bob, wearing a dark grey shirt, standing against a plain warm-grey studio backdrop, soft even light from the front, 85 mm lens, sharp focus on the face, true-to-life colour, natural skin with pores, unretouched. An ordinary, original, fictional person who does not resemble any celebrity, actor or known dancer. No other people, no jewellery. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs_keys/S2.2_first_s98.png

- job: m5skin3_keys; seed 98; 2026-11-29T01:18:31
- shot: "S2.2"
- frame: 521
- which: "first"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face", "lead4: lead4_s95_dk.png", "follow4: follow4_s97_dk.png", "lead5: lead5_s95_dk.png"]
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, other dancers of the class, each the same person in every frame: the woman in the dark green shirt, who leads the woman in the mauve top, is the woman in image 3; the woman in the mauve top is the woman in image 4; the man in the green striped shirt is the man in image 5; an East Asian woman in her forties. Each person shown in images 3 and on keeps their own face, skin tone, age, sex and hair. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs_keys/S2.2_mid_s98.png

- job: m5skin3_keys; seed 98; 2026-11-29T01:20:41
- shot: "S2.2"
- frame: 593
- which: "mid"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0593.png"
- refs: ["follow_ref", "follow_face", "lead4: lead4_s95_dk.png", "follow4: follow4_s97_dk.png", "lead5: lead5_s95_dk.png", "instructor: instructor_s95_d85.png"]
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, other dancers of the class, each the same person in every frame: the woman in the dark green shirt, who leads the woman in the mauve top, is the woman in image 3; the woman in the mauve top is the woman in image 4; the man in the green striped shirt is the man in image 5; the older woman with short grey hair at the right edge is the instructor, the woman in image 6; an East Asian woman in her forties; an East Asian man in his sixties with a black afro, in a lilac T-shirt. Each person shown in images 3 and on keeps their own face, skin tone, age, sex and hair. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs_keys/S2.2_last_s98.png

- job: m5skin3_keys; seed 98; 2026-11-29T01:23:23
- shot: "S2.2"
- frame: 625
- which: "last"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0625.png"
- refs: ["follow_ref", "follow_face", "lead4: lead4_s95_dk.png", "follow4: follow4_s97_dk.png", "lead5: lead5_s95_dk.png"]
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, other dancers of the class, each the same person in every frame: the woman in the dark green shirt, who leads the woman in the mauve top, is the woman in image 3; the woman in the mauve top is the woman in image 4; the man in the green striped shirt is the man in image 5. Each person shown in images 3 and on keeps their own face, skin tone, age, sex and hair. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs_keys/S2.2_first_s99.png

- job: m5skin3_keys; seed 99; 2026-11-29T01:25:33
- shot: "S2.2"
- frame: 521
- which: "first"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face", "lead4: lead4_s95_dk.png", "follow4: follow4_s97_dk.png", "lead5: lead5_s95_dk.png"]
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, other dancers of the class, each the same person in every frame: the woman in the dark green shirt, who leads the woman in the mauve top, is the woman in image 3; the woman in the mauve top is the woman in image 4; the man in the green striped shirt is the man in image 5; an East Asian woman in her forties. Each person shown in images 3 and on keeps their own face, skin tone, age, sex and hair. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs_keys/S2.2_mid_s99.png

- job: m5skin3_keys; seed 99; 2026-11-29T01:27:43
- shot: "S2.2"
- frame: 593
- which: "mid"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0593.png"
- refs: ["follow_ref", "follow_face", "lead4: lead4_s95_dk.png", "follow4: follow4_s97_dk.png", "lead5: lead5_s95_dk.png", "instructor: instructor_s95_d85.png"]
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, other dancers of the class, each the same person in every frame: the woman in the dark green shirt, who leads the woman in the mauve top, is the woman in image 3; the woman in the mauve top is the woman in image 4; the man in the green striped shirt is the man in image 5; the older woman with short grey hair at the right edge is the instructor, the woman in image 6; an East Asian woman in her forties; an East Asian man in his sixties with a black afro, in a lilac T-shirt. Each person shown in images 3 and on keeps their own face, skin tone, age, sex and hair. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs_keys/S2.2_last_s99.png

- job: m5skin3_keys; seed 99; 2026-11-29T01:30:29
- shot: "S2.2"
- frame: 625
- which: "last"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0625.png"
- refs: ["follow_ref", "follow_face", "lead4: lead4_s95_dk.png", "follow4: follow4_s97_dk.png", "lead5: lead5_s95_dk.png"]
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, other dancers of the class, each the same person in every frame: the woman in the dark green shirt, who leads the woman in the mauve top, is the woman in image 3; the woman in the mauve top is the woman in image 4; the man in the green striped shirt is the man in image 5. Each person shown in images 3 and on keeps their own face, skin tone, age, sex and hair. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs_keys/S2.2_first_s100.png

- job: m5skin3_keys; seed 100; 2026-11-29T01:32:40
- shot: "S2.2"
- frame: 521
- which: "first"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face", "lead4: lead4_s95_dk.png", "follow4: follow4_s97_dk.png", "lead5: lead5_s95_dk.png"]
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, other dancers of the class, each the same person in every frame: the woman in the dark green shirt, who leads the woman in the mauve top, is the woman in image 3; the woman in the mauve top is the woman in image 4; the man in the green striped shirt is the man in image 5; an East Asian woman in her forties. Each person shown in images 3 and on keeps their own face, skin tone, age, sex and hair. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs_keys/S2.2_mid_s100.png

- job: m5skin3_keys; seed 100; 2026-11-29T01:34:49
- shot: "S2.2"
- frame: 593
- which: "mid"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0593.png"
- refs: ["follow_ref", "follow_face", "lead4: lead4_s95_dk.png", "follow4: follow4_s97_dk.png", "lead5: lead5_s95_dk.png", "instructor: instructor_s95_d85.png"]
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, other dancers of the class, each the same person in every frame: the woman in the dark green shirt, who leads the woman in the mauve top, is the woman in image 3; the woman in the mauve top is the woman in image 4; the man in the green striped shirt is the man in image 5; the older woman with short grey hair at the right edge is the instructor, the woman in image 6; an East Asian woman in her forties; an East Asian man in his sixties with a black afro, in a lilac T-shirt. Each person shown in images 3 and on keeps their own face, skin tone, age, sex and hair. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs_keys/S2.2_last_s100.png

- job: m5skin3_keys; seed 100; 2026-11-29T01:37:33
- shot: "S2.2"
- frame: 625
- which: "last"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0625.png"
- refs: ["follow_ref", "follow_face", "lead4: lead4_s95_dk.png", "follow4: follow4_s97_dk.png", "lead5: lead5_s95_dk.png"]
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, other dancers of the class, each the same person in every frame: the woman in the dark green shirt, who leads the woman in the mauve top, is the woman in image 3; the woman in the mauve top is the woman in image 4; the man in the green striped shirt is the man in image 5. Each person shown in images 3 and on keeps their own face, skin tone, age, sex and hair. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs_keys/S2.2_first_s101.png

- job: m5skin3_keys; seed 101; 2026-11-29T01:39:40
- shot: "S2.2"
- frame: 521
- which: "first"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face", "lead4: lead4_s95_dk.png", "follow4: follow4_s97_dk.png", "lead5: lead5_s95_dk.png"]
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, other dancers of the class, each the same person in every frame: the woman in the dark green shirt, who leads the woman in the mauve top, is the woman in image 3; the woman in the mauve top is the woman in image 4; the man in the green striped shirt is the man in image 5; an East Asian woman in her forties. Each person shown in images 3 and on keeps their own face, skin tone, age, sex and hair. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs_keys/S2.2_mid_s101.png

- job: m5skin3_keys; seed 101; 2026-11-29T01:41:48
- shot: "S2.2"
- frame: 593
- which: "mid"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0593.png"
- refs: ["follow_ref", "follow_face", "lead4: lead4_s95_dk.png", "follow4: follow4_s97_dk.png", "lead5: lead5_s95_dk.png", "instructor: instructor_s95_d85.png"]
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, other dancers of the class, each the same person in every frame: the woman in the dark green shirt, who leads the woman in the mauve top, is the woman in image 3; the woman in the mauve top is the woman in image 4; the man in the green striped shirt is the man in image 5; the older woman with short grey hair at the right edge is the instructor, the woman in image 6; an East Asian woman in her forties; an East Asian man in his sixties with a black afro, in a lilac T-shirt. Each person shown in images 3 and on keeps their own face, skin tone, age, sex and hair. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs_keys/S2.2_last_s101.png

- job: m5skin3_keys; seed 101; 2026-11-29T01:44:30
- shot: "S2.2"
- frame: 625
- which: "last"
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0625.png"
- refs: ["follow_ref", "follow_face", "lead4: lead4_s95_dk.png", "follow4: follow4_s97_dk.png", "lead5: lead5_s95_dk.png"]
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, other dancers of the class, each the same person in every frame: the woman in the dark green shirt, who leads the woman in the mauve top, is the woman in image 3; the woman in the mauve top is the woman in image 4; the man in the green striped shirt is the man in image 5. Each person shown in images 3 and on keeps their own face, skin tone, age, sex and hair. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## renders/m5/skin/shots/S2.2/b_refs_k98-98-101_s102.mp4

- job: m5skin3_take; seed 102; 2026-11-29T01:47:31
- shot: "S2.2"
- frames: 105
- fps: 30
- dial: {"name": "2015", "shots": "S1-S4 (artifacts: none, 'barely any')", "guide_strength": 1.0, "others_weight": 1.0, "first_frame": 1.0, "last_frame": 1.0, "lead_swap": false, "prompt": "Everyone keeps the same face, body and clothes from the first frame to the last."}
- guide: "depth"
- keys: {"first": "assets/gen/m5/skin/refs_keys/S2.2_first_s98.png", "mid": "assets/gen/m5/skin/refs_keys/S2.2_mid_s98.png", "last": "assets/gen/m5/skin/refs_keys/S2.2_last_s101.png"}
- mid_frame: 593
- mid_strength: 0.8

```
A West Coast Swing couple dances a smooth sugar push in a faded old ballroom. She walks straight in toward him along one line on the wooden floor, both hands joined, compresses softly into his hands, and he sends her straight back along the same line; she settles into her anchor at the end of the slot, leaning back against the stretch of their joined hands. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. The camera tracks smoothly sideways at chest height in a steady mid-shot. Other couples dance in parallel lines behind them. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. Photographic, natural skin, faces steady and the same from start to end. Everyone keeps the same face, body and clothes from the first frame to the last.
```

## renders/m5/skin/shots/S2.2/b_refs_k98-0-101_s102.mp4

- job: m5skin3_take; seed 102; 2026-11-29T01:48:20
- shot: "S2.2"
- frames: 105
- fps: 30
- dial: {"name": "2015", "shots": "S1-S4 (artifacts: none, 'barely any')", "guide_strength": 1.0, "others_weight": 1.0, "first_frame": 1.0, "last_frame": 1.0, "lead_swap": false, "prompt": "Everyone keeps the same face, body and clothes from the first frame to the last."}
- guide: "depth"
- keys: {"first": "assets/gen/m5/skin/refs_keys/S2.2_first_s98.png", "last": "assets/gen/m5/skin/refs_keys/S2.2_last_s101.png"}
- mid_frame: 593
- mid_strength: 0.8

```
A West Coast Swing couple dances a smooth sugar push in a faded old ballroom. She walks straight in toward him along one line on the wooden floor, both hands joined, compresses softly into his hands, and he sends her straight back along the same line; she settles into her anchor at the end of the slot, leaning back against the stretch of their joined hands. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. The camera tracks smoothly sideways at chest height in a steady mid-shot. Other couples dance in parallel lines behind them. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. Photographic, natural skin, faces steady and the same from start to end. Everyone keeps the same face, body and clothes from the first frame to the last.
```

## assets/gen/m5/skin/refs_keys/S2.2_last_s98_ppref70_0_lead4.png

- job: m5skin3_ppref; seed 98; 2026-11-29T01:49:02
- shot: "S2.2"
- frame: 625
- who: "lead4"
- denoise: 0.7
- init: "assets/gen/m5/skin/refs_keys/S2.2_last_s98.png"
- mask: "renders/m5/skin/shots/S2.2/masks/pp_lead4_0625.png"
- refs: ["lead4_s95_dk.png"]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the right: a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs_keys/S2.2_last_s98_ppref70_1_follow4.png

- job: m5skin3_ppref; seed 98; 2026-11-29T01:49:53
- shot: "S2.2"
- frame: 625
- who: "follow4"
- denoise: 0.7
- init: "assets/gen/m5/skin/refs_keys/S2.2_last_s98_ppref70_0_lead4.png"
- mask: "renders/m5/skin/shots/S2.2/masks/pp_follow4_0625.png"
- refs: ["follow4_s97_dk.png"]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the right: a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs_keys/S2.2_last_s98_ppref70.png

- job: m5skin3_ppref; seed 98; 2026-11-29T01:50:33
- shot: "S2.2"
- frame: 625
- who: "lead5"
- denoise: 0.7
- init: "assets/gen/m5/skin/refs_keys/S2.2_last_s98_ppref70_1_follow4.png"
- mask: "renders/m5/skin/shots/S2.2/masks/pp_lead5_0625.png"
- refs: ["lead5_s95_dk.png"]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the right: a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs_keys/S2.2_mid_s98_ppref70_0_lead4.png

- job: m5skin3_ppref; seed 98; 2026-11-29T01:54:02
- shot: "S2.2"
- frame: 593
- who: "lead4"
- denoise: 0.7
- init: "assets/gen/m5/skin/refs_keys/S2.2_mid_s98.png"
- mask: "renders/m5/skin/shots/S2.2/masks/pp_lead4_0593.png"
- refs: ["lead4_s95_dk.png"]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the right: a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs_keys/S2.2_mid_s98_ppref70_1_follow4.png

- job: m5skin3_ppref; seed 98; 2026-11-29T01:54:46
- shot: "S2.2"
- frame: 593
- who: "follow4"
- denoise: 0.7
- init: "assets/gen/m5/skin/refs_keys/S2.2_mid_s98_ppref70_0_lead4.png"
- mask: "renders/m5/skin/shots/S2.2/masks/pp_follow4_0593.png"
- refs: ["follow4_s97_dk.png"]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the right: a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs_keys/S2.2_mid_s98_ppref70_2_lead5.png

- job: m5skin3_ppref; seed 98; 2026-11-29T01:59:27
- shot: "S2.2"
- frame: 593
- who: "lead5"
- denoise: 0.7
- init: "assets/gen/m5/skin/refs_keys/S2.2_mid_s98_ppref70_1_follow4.png"
- mask: "renders/m5/skin/shots/S2.2/masks/pp_lead5_0593.png"
- refs: ["lead5_s95_dk.png"]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the right: a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/refs_keys/S2.2_mid_s98_ppref70.png

- job: m5skin3_ppref; seed 98; 2026-11-29T02:02:41
- shot: "S2.2"
- frame: 593
- who: "instructor"
- denoise: 0.7
- init: "assets/gen/m5/skin/refs_keys/S2.2_mid_s98_ppref70_2_lead5.png"
- mask: "renders/m5/skin/shots/S2.2/masks/pp_instructor_0593.png"
- refs: ["instructor_s95_d85.png"]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the right: the instructor, an East Asian woman of about sixty-five with short grey hair in a bob, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

# The screen with true descriptions (decisions 78; scripts/m5/skin_screen3.py)

## The screen with true descriptions: desc2's first and last keys of S2.2 and S6.3 with people v3 (S6.3's partners after rotation 1) on seeds 103-110 (m5_skin_screen3), the Follow's two references only; each shot's best pair to LTX on seed 111

## assets/gen/m5/skin/screen3/S2.2_first_s103.png

- job: m5skin4_keys; seed 103; 2026-11-29T02:18:40
- shot: "S2.2"
- frame: 521
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, an East Asian woman in her forties with short hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, an East Asian woman in her forties with short hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen3/S2.2_last_s103.png

- job: m5skin4_keys; seed 103; 2026-11-29T02:19:39
- shot: "S2.2"
- frame: 625
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0625.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen3/S6.3_first_s103.png

- job: m5skin4_keys; seed 103; 2026-11-29T02:20:34
- shot: "S6.3"
- frame: 1436
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1436.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the man in the black suit; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3 + screen3.people_shot"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the man in the black suit; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen3/S6.3_last_s103.png

- job: m5skin4_keys; seed 103; 2026-11-29T02:21:31
- shot: "S6.3"
- frame: 1516
- lead_swap: true
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1516.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, an East Asian woman in her forties with short hair, dancing with the Black woman in the dark green shirt; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3 + screen3.people_shot"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a different man of about the same height and build, in the same dark suit, with a different face and short fair hair. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, an East Asian woman in her forties with short hair, dancing with the Black woman in the dark green shirt; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen3/S2.2_first_s104.png

- job: m5skin4_keys; seed 104; 2026-11-29T02:22:26
- shot: "S2.2"
- frame: 521
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, an East Asian woman in her forties with short hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, an East Asian woman in her forties with short hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen3/S2.2_last_s104.png

- job: m5skin4_keys; seed 104; 2026-11-29T02:23:23
- shot: "S2.2"
- frame: 625
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0625.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen3/S6.3_first_s104.png

- job: m5skin4_keys; seed 104; 2026-11-29T02:24:49
- shot: "S6.3"
- frame: 1436
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1436.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the man in the black suit; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3 + screen3.people_shot"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the man in the black suit; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen3/S6.3_last_s104.png

- job: m5skin4_keys; seed 104; 2026-11-29T02:26:19
- shot: "S6.3"
- frame: 1516
- lead_swap: true
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1516.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, an East Asian woman in her forties with short hair, dancing with the Black woman in the dark green shirt; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3 + screen3.people_shot"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a different man of about the same height and build, in the same dark suit, with a different face and short fair hair. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, an East Asian woman in her forties with short hair, dancing with the Black woman in the dark green shirt; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen3/S2.2_first_s105.png

- job: m5skin4_keys; seed 105; 2026-11-29T02:27:19
- shot: "S2.2"
- frame: 521
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, an East Asian woman in her forties with short hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, an East Asian woman in her forties with short hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen3/S2.2_last_s105.png

- job: m5skin4_keys; seed 105; 2026-11-29T02:28:14
- shot: "S2.2"
- frame: 625
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0625.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen3/S6.3_first_s105.png

- job: m5skin4_keys; seed 105; 2026-11-29T02:29:10
- shot: "S6.3"
- frame: 1436
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1436.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the man in the black suit; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3 + screen3.people_shot"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the man in the black suit; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen3/S6.3_last_s105.png

- job: m5skin4_keys; seed 105; 2026-11-29T02:30:05
- shot: "S6.3"
- frame: 1516
- lead_swap: true
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1516.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, an East Asian woman in her forties with short hair, dancing with the Black woman in the dark green shirt; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3 + screen3.people_shot"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a different man of about the same height and build, in the same dark suit, with a different face and short fair hair. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, an East Asian woman in her forties with short hair, dancing with the Black woman in the dark green shirt; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen3/S2.2_first_s106.png

- job: m5skin4_keys; seed 106; 2026-11-29T02:31:00
- shot: "S2.2"
- frame: 521
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, an East Asian woman in her forties with short hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, an East Asian woman in her forties with short hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen3/S2.2_last_s106.png

- job: m5skin4_keys; seed 106; 2026-11-29T02:31:55
- shot: "S2.2"
- frame: 625
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0625.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen3/S6.3_first_s106.png

- job: m5skin4_keys; seed 106; 2026-11-29T02:32:50
- shot: "S6.3"
- frame: 1436
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1436.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the man in the black suit; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3 + screen3.people_shot"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the man in the black suit; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen3/S6.3_last_s106.png

- job: m5skin4_keys; seed 106; 2026-11-29T02:33:45
- shot: "S6.3"
- frame: 1516
- lead_swap: true
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1516.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, an East Asian woman in her forties with short hair, dancing with the Black woman in the dark green shirt; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3 + screen3.people_shot"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a different man of about the same height and build, in the same dark suit, with a different face and short fair hair. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, an East Asian woman in her forties with short hair, dancing with the Black woman in the dark green shirt; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen3/S2.2_first_s107.png

- job: m5skin4_keys; seed 107; 2026-11-29T02:34:41
- shot: "S2.2"
- frame: 521
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, an East Asian woman in her forties with short hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, an East Asian woman in her forties with short hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen3/S2.2_last_s107.png

- job: m5skin4_keys; seed 107; 2026-11-29T02:35:36
- shot: "S2.2"
- frame: 625
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0625.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen3/S6.3_first_s107.png

- job: m5skin4_keys; seed 107; 2026-11-29T02:36:31
- shot: "S6.3"
- frame: 1436
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1436.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the man in the black suit; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3 + screen3.people_shot"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the man in the black suit; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen3/S6.3_last_s107.png

- job: m5skin4_keys; seed 107; 2026-11-29T02:37:26
- shot: "S6.3"
- frame: 1516
- lead_swap: true
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1516.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, an East Asian woman in her forties with short hair, dancing with the Black woman in the dark green shirt; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3 + screen3.people_shot"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a different man of about the same height and build, in the same dark suit, with a different face and short fair hair. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, an East Asian woman in her forties with short hair, dancing with the Black woman in the dark green shirt; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen3/S2.2_first_s108.png

- job: m5skin4_keys; seed 108; 2026-11-29T02:38:21
- shot: "S2.2"
- frame: 521
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, an East Asian woman in her forties with short hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, an East Asian woman in her forties with short hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen3/S2.2_last_s108.png

- job: m5skin4_keys; seed 108; 2026-11-29T02:39:16
- shot: "S2.2"
- frame: 625
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0625.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen3/S6.3_first_s108.png

- job: m5skin4_keys; seed 108; 2026-11-29T02:40:12
- shot: "S6.3"
- frame: 1436
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1436.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the man in the black suit; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3 + screen3.people_shot"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the man in the black suit; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen3/S6.3_last_s108.png

- job: m5skin4_keys; seed 108; 2026-11-29T02:41:08
- shot: "S6.3"
- frame: 1516
- lead_swap: true
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1516.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, an East Asian woman in her forties with short hair, dancing with the Black woman in the dark green shirt; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3 + screen3.people_shot"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a different man of about the same height and build, in the same dark suit, with a different face and short fair hair. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, an East Asian woman in her forties with short hair, dancing with the Black woman in the dark green shirt; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen3/S2.2_first_s109.png

- job: m5skin4_keys; seed 109; 2026-11-29T02:42:03
- shot: "S2.2"
- frame: 521
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, an East Asian woman in her forties with short hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, an East Asian woman in her forties with short hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen3/S2.2_last_s109.png

- job: m5skin4_keys; seed 109; 2026-11-29T02:42:59
- shot: "S2.2"
- frame: 625
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0625.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen3/S6.3_first_s109.png

- job: m5skin4_keys; seed 109; 2026-11-29T02:43:54
- shot: "S6.3"
- frame: 1436
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1436.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the man in the black suit; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3 + screen3.people_shot"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the man in the black suit; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen3/S6.3_last_s109.png

- job: m5skin4_keys; seed 109; 2026-11-29T02:44:49
- shot: "S6.3"
- frame: 1516
- lead_swap: true
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1516.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, an East Asian woman in her forties with short hair, dancing with the Black woman in the dark green shirt; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3 + screen3.people_shot"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a different man of about the same height and build, in the same dark suit, with a different face and short fair hair. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, an East Asian woman in her forties with short hair, dancing with the Black woman in the dark green shirt; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen3/S2.2_first_s110.png

- job: m5skin4_keys; seed 110; 2026-11-29T02:45:44
- shot: "S2.2"
- frame: 521
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0521.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, an East Asian woman in her forties with short hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, an East Asian woman in her forties with short hair; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen3/S2.2_last_s110.png

- job: m5skin4_keys; seed 110; 2026-11-29T02:46:39
- shot: "S2.2"
- frame: 625
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S2.2/final/0625.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the right, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the woman in the dark green shirt; on the right, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the dark-skinned woman in the mauve top; on the right, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen3/S6.3_first_s110.png

- job: m5skin4_keys; seed 110; 2026-11-29T02:47:34
- shot: "S6.3"
- frame: 1436
- lead_swap: false
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1436.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the man in the black suit; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3 + screen3.people_shot"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the man in the black suit; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/screen3/S6.3_last_s110.png

- job: m5skin4_keys; seed 110; 2026-11-29T02:48:30
- shot: "S6.3"
- frame: 1516
- lead_swap: true
- denoise: 0.6
- init: "renders/m5/skin/shots/S6.3/final/1516.png"
- refs: ["follow_ref", "follow_face"]
- desc: "Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, an East Asian woman in her forties with short hair, dancing with the Black woman in the dark green shirt; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened."
- people: "v3 + screen3.people_shot"
- cast: "config/m5_cast.json"

```
Photograph of a West Coast Swing class in a real, faded old ballroom, taken on a 50 mm lens: real skin with pores and fine lines, real hair, real fabric with creases, photographic depth of field and light, nothing computer-generated. The dancing woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans is the woman in images 1 and 2: her face, hair and build. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a different man of about the same height and build, in the same dark suit, with a different face and short fair hair. Behind them, the other dancers of the class, each the same person in every frame with their own skin tone: on the left, a Black man in his forties with dark brown skin and short black hair, in a dark green striped shirt; on the left, a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair; on the left, an East Asian woman in her forties with short hair, dancing with the Black woman in the dark green shirt; on the left, a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie; in the middle, a young Black woman of about twenty-five with dark brown skin and a short afro. Dark skin stays dark brown, with its own natural highlights; nobody's skin is lightened or darkened. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## renders/m5/skin/shots/S2.2/b_screen3_k106_s111.mp4

- job: m5skin4_take; seed 111; 2026-11-29T02:51:04
- shot: "S2.2"
- frames: 105
- fps: 30
- dial: {"name": "2015", "shots": "S1-S4 (artifacts: none, 'barely any')", "guide_strength": 1.0, "others_weight": 1.0, "first_frame": 1.0, "last_frame": 1.0, "lead_swap": false, "prompt": "Everyone keeps the same face, body and clothes from the first frame to the last."}
- guide: "depth"
- keys: ["assets/gen/m5/skin/screen3/S2.2_first_s106.png", "assets/gen/m5/skin/screen3/S2.2_last_s106.png"]

```
A West Coast Swing couple dances a smooth sugar push in a faded old ballroom. She walks straight in toward him along one line on the wooden floor, both hands joined, compresses softly into his hands, and he sends her straight back along the same line; she settles into her anchor at the end of the slot, leaning back against the stretch of their joined hands. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. The camera tracks smoothly sideways at chest height in a steady mid-shot. Other couples dance in parallel lines behind them. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. Photographic, natural skin, faces steady and the same from start to end. Everyone keeps the same face, body and clothes from the first frame to the last.
```

## renders/m5/skin/shots/S6.3/b_screen3_k110-109_s111.mp4

- job: m5skin4_take; seed 111; 2026-11-29T02:51:45
- shot: "S6.3"
- frames: 81
- fps: 30
- dial: {"name": "2025", "shots": "S6 (identity drift on every turn)", "guide_strength": 0.7, "others_weight": 0.45, "first_frame": 0.85, "last_frame": 0.6, "lead_swap": true, "prompt": "As he turns his head, the man's face slowly becomes a different man's face; her face stays exactly the same."}
- guide: "depth"
- keys: ["assets/gen/m5/skin/screen3/S6.3_first_s110.png", "assets/gen/m5/skin/screen3/S6.3_last_s109.png"]

```
A West Coast Swing couple starts a sugar push in a faded old ballroom, seen over her shoulder. She walks straight in toward him along one line on the wooden floor, both hands joined, and he draws her in, turning his head and shoulders a little as she arrives. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a man in his forties with short dark hair, in a dark grey suit, a white shirt and a dark patterned tie. The camera tracks smoothly at shoulder height in a mid two-shot on his face. Other couples dance in parallel lines behind him. The same faded ballroom ten years on: more bulbs dead and some replaced with cold white LEDs, dust on the gilt, water stains on the ceiling, a dull scuffed floor, mixed warm and cool light, dimmer. Photographic, natural skin. As he turns his head, the man's face slowly becomes a different man's face; her face stays exactly the same.
```

# Lever (a): the per-person pass (decisions 80; scripts/m5/skin_pp.py)

## Lever (a): lead4 (and the Lead where he is recast) redrawn by a masked FLUX.2 pass on the screen's own keys (config pp5.keys), her portrait the only reference, at denoise 0.85 and 0.75 on seeds 112-113 (m5_skin_pp), each composited back through its feathered mask; each shot's best fixed pair to LTX on seed 114

## assets/gen/m5/skin/pp/raw/S2.2_first_k105_lead4_d85_plain_s112.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:08:37
- shot: "S2.2"
- frame: 521
- who: "lead4"
- variant: "plain"
- denoise: 0.85
- init: "assets/gen/m5/skin/screen3/S2.2_first_s105.png"
- mask: "renders/m5/skin/pp/masks/S2.2_first_k105_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S2.2_first_k105_lead4_d85_plain_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the right: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S2.2_first_k105_lead4_d85_lead_s112.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:09:30
- shot: "S2.2"
- frame: 521
- who: "lead4"
- variant: "lead"
- denoise: 0.85
- init: "assets/gen/m5/skin/screen3/S2.2_first_s105.png"
- mask: "renders/m5/skin/pp/masks/S2.2_first_k105_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S2.2_first_k105_lead4_d85_lead_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the right: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, leading her partner, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S2.2_last_k106_lead4_d85_plain_s112.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:10:17
- shot: "S2.2"
- frame: 625
- who: "lead4"
- variant: "plain"
- denoise: 0.85
- init: "assets/gen/m5/skin/screen3/S2.2_last_s106.png"
- mask: "renders/m5/skin/pp/masks/S2.2_last_k106_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S2.2_last_k106_lead4_d85_plain_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the right: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S2.2_last_k106_lead4_d85_lead_s112.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:11:04
- shot: "S2.2"
- frame: 625
- who: "lead4"
- variant: "lead"
- denoise: 0.85
- init: "assets/gen/m5/skin/screen3/S2.2_last_s106.png"
- mask: "renders/m5/skin/pp/masks/S2.2_last_k106_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S2.2_last_k106_lead4_d85_lead_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the right: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, leading her partner, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S2.2_last_k104_lead4_d85_plain_s112.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:11:52
- shot: "S2.2"
- frame: 625
- who: "lead4"
- variant: "plain"
- denoise: 0.85
- init: "assets/gen/m5/skin/screen3/S2.2_last_s104.png"
- mask: "renders/m5/skin/pp/masks/S2.2_last_k104_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S2.2_last_k104_lead4_d85_plain_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the right: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S2.2_last_k104_lead4_d85_lead_s112.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:12:39
- shot: "S2.2"
- frame: 625
- who: "lead4"
- variant: "lead"
- denoise: 0.85
- init: "assets/gen/m5/skin/screen3/S2.2_last_s104.png"
- mask: "renders/m5/skin/pp/masks/S2.2_last_k104_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S2.2_last_k104_lead4_d85_lead_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the right: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, leading her partner, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S2.2_last_k104_Lead_d85_desc_s112.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:13:27
- shot: "S2.2"
- frame: 625
- who: "Lead"
- variant: "desc"
- denoise: 0.85
- init: "assets/gen/m5/skin/screen3/S2.2_last_s104.png"
- mask: "renders/m5/skin/pp/masks/S2.2_last_k104_Lead.png"
- refs: []
- composite: "assets/gen/m5/skin/pp/S2.2_last_k104_Lead_d85_desc_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the right: a slim white man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S6.3_first_k109_lead4_d85_plain_s112.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:13:54
- shot: "S6.3"
- frame: 1436
- who: "lead4"
- variant: "plain"
- denoise: 0.85
- init: "assets/gen/m5/skin/screen3/S6.3_first_s109.png"
- mask: "renders/m5/skin/pp/masks/S6.3_first_k109_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_first_k109_lead4_d85_plain_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the left: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S6.3_first_k109_lead4_d85_lead_s112.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:14:42
- shot: "S6.3"
- frame: 1436
- who: "lead4"
- variant: "lead"
- denoise: 0.85
- init: "assets/gen/m5/skin/screen3/S6.3_first_s109.png"
- mask: "renders/m5/skin/pp/masks/S6.3_first_k109_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_first_k109_lead4_d85_lead_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the left: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, leading her partner, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S6.3_first_k110_lead4_d85_plain_s112.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:15:30
- shot: "S6.3"
- frame: 1436
- who: "lead4"
- variant: "plain"
- denoise: 0.85
- init: "assets/gen/m5/skin/screen3/S6.3_first_s110.png"
- mask: "renders/m5/skin/pp/masks/S6.3_first_k110_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_first_k110_lead4_d85_plain_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the left: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S6.3_first_k110_lead4_d85_lead_s112.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:16:18
- shot: "S6.3"
- frame: 1436
- who: "lead4"
- variant: "lead"
- denoise: 0.85
- init: "assets/gen/m5/skin/screen3/S6.3_first_s110.png"
- mask: "renders/m5/skin/pp/masks/S6.3_first_k110_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_first_k110_lead4_d85_lead_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the left: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, leading her partner, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S6.3_last_k109_lead4_d85_plain_s112.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:17:05
- shot: "S6.3"
- frame: 1516
- who: "lead4"
- variant: "plain"
- denoise: 0.85
- init: "assets/gen/m5/skin/screen3/S6.3_last_s109.png"
- mask: "renders/m5/skin/pp/masks/S6.3_last_k109_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_last_k109_lead4_d85_plain_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the left: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S6.3_last_k109_lead4_d85_lead_s112.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:17:54
- shot: "S6.3"
- frame: 1516
- who: "lead4"
- variant: "lead"
- denoise: 0.85
- init: "assets/gen/m5/skin/screen3/S6.3_last_s109.png"
- mask: "renders/m5/skin/pp/masks/S6.3_last_k109_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_last_k109_lead4_d85_lead_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the left: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, leading her partner, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S6.3_last_k108_lead4_d85_plain_s112.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:18:42
- shot: "S6.3"
- frame: 1516
- who: "lead4"
- variant: "plain"
- denoise: 0.85
- init: "assets/gen/m5/skin/screen3/S6.3_last_s108.png"
- mask: "renders/m5/skin/pp/masks/S6.3_last_k108_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_last_k108_lead4_d85_plain_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the left: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S6.3_last_k108_lead4_d85_lead_s112.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:19:30
- shot: "S6.3"
- frame: 1516
- who: "lead4"
- variant: "lead"
- denoise: 0.85
- init: "assets/gen/m5/skin/screen3/S6.3_last_s108.png"
- mask: "renders/m5/skin/pp/masks/S6.3_last_k108_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_last_k108_lead4_d85_lead_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the left: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, leading her partner, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S2.2_first_k105_lead4_d75_plain_s112.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:20:18
- shot: "S2.2"
- frame: 521
- who: "lead4"
- variant: "plain"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S2.2_first_s105.png"
- mask: "renders/m5/skin/pp/masks/S2.2_first_k105_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S2.2_first_k105_lead4_d75_plain_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the right: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S2.2_first_k105_lead4_d75_lead_s112.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:21:01
- shot: "S2.2"
- frame: 521
- who: "lead4"
- variant: "lead"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S2.2_first_s105.png"
- mask: "renders/m5/skin/pp/masks/S2.2_first_k105_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S2.2_first_k105_lead4_d75_lead_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the right: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, leading her partner, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S2.2_last_k106_lead4_d75_plain_s112.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:21:48
- shot: "S2.2"
- frame: 625
- who: "lead4"
- variant: "plain"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S2.2_last_s106.png"
- mask: "renders/m5/skin/pp/masks/S2.2_last_k106_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S2.2_last_k106_lead4_d75_plain_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the right: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S2.2_last_k106_lead4_d75_lead_s112.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:22:36
- shot: "S2.2"
- frame: 625
- who: "lead4"
- variant: "lead"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S2.2_last_s106.png"
- mask: "renders/m5/skin/pp/masks/S2.2_last_k106_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S2.2_last_k106_lead4_d75_lead_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the right: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, leading her partner, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S2.2_last_k104_lead4_d75_plain_s112.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:23:24
- shot: "S2.2"
- frame: 625
- who: "lead4"
- variant: "plain"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S2.2_last_s104.png"
- mask: "renders/m5/skin/pp/masks/S2.2_last_k104_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S2.2_last_k104_lead4_d75_plain_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the right: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S2.2_last_k104_lead4_d75_lead_s112.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:24:11
- shot: "S2.2"
- frame: 625
- who: "lead4"
- variant: "lead"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S2.2_last_s104.png"
- mask: "renders/m5/skin/pp/masks/S2.2_last_k104_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S2.2_last_k104_lead4_d75_lead_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the right: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, leading her partner, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S2.2_last_k104_Lead_d75_desc_s112.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:25:08
- shot: "S2.2"
- frame: 625
- who: "Lead"
- variant: "desc"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S2.2_last_s104.png"
- mask: "renders/m5/skin/pp/masks/S2.2_last_k104_Lead.png"
- refs: []
- composite: "assets/gen/m5/skin/pp/S2.2_last_k104_Lead_d75_desc_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the right: a slim white man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S6.3_first_k109_lead4_d75_plain_s112.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:25:46
- shot: "S6.3"
- frame: 1436
- who: "lead4"
- variant: "plain"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S6.3_first_s109.png"
- mask: "renders/m5/skin/pp/masks/S6.3_first_k109_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_first_k109_lead4_d75_plain_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the left: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S6.3_first_k109_lead4_d75_lead_s112.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:26:41
- shot: "S6.3"
- frame: 1436
- who: "lead4"
- variant: "lead"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S6.3_first_s109.png"
- mask: "renders/m5/skin/pp/masks/S6.3_first_k109_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_first_k109_lead4_d75_lead_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the left: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, leading her partner, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S6.3_first_k110_lead4_d75_plain_s112.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:27:28
- shot: "S6.3"
- frame: 1436
- who: "lead4"
- variant: "plain"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S6.3_first_s110.png"
- mask: "renders/m5/skin/pp/masks/S6.3_first_k110_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_first_k110_lead4_d75_plain_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the left: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S6.3_first_k110_lead4_d75_lead_s112.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:28:15
- shot: "S6.3"
- frame: 1436
- who: "lead4"
- variant: "lead"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S6.3_first_s110.png"
- mask: "renders/m5/skin/pp/masks/S6.3_first_k110_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_first_k110_lead4_d75_lead_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the left: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, leading her partner, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S6.3_last_k109_lead4_d75_plain_s112.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:29:02
- shot: "S6.3"
- frame: 1516
- who: "lead4"
- variant: "plain"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S6.3_last_s109.png"
- mask: "renders/m5/skin/pp/masks/S6.3_last_k109_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_last_k109_lead4_d75_plain_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the left: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S6.3_last_k109_lead4_d75_lead_s112.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:29:47
- shot: "S6.3"
- frame: 1516
- who: "lead4"
- variant: "lead"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S6.3_last_s109.png"
- mask: "renders/m5/skin/pp/masks/S6.3_last_k109_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_last_k109_lead4_d75_lead_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the left: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, leading her partner, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S6.3_last_k108_lead4_d75_plain_s112.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:30:31
- shot: "S6.3"
- frame: 1516
- who: "lead4"
- variant: "plain"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S6.3_last_s108.png"
- mask: "renders/m5/skin/pp/masks/S6.3_last_k108_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_last_k108_lead4_d75_plain_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the left: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S6.3_last_k108_lead4_d75_lead_s112.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:31:19
- shot: "S6.3"
- frame: 1516
- who: "lead4"
- variant: "lead"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S6.3_last_s108.png"
- mask: "renders/m5/skin/pp/masks/S6.3_last_k108_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_last_k108_lead4_d75_lead_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, on the left: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, leading her partner, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## The crop arm (a deviation, logged): the same masks, prompts ("in the middle" for where), portrait and denoise, on a crop round her mask upscaled to about 1 MP, scaled back and pasted through the same mask; seed 112, as the full arm's

## assets/gen/m5/skin/pp/raw/S2.2_first_k105_lead4_d85_plain-crop_s112_cropout.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:32:09
- shot: "S2.2"
- frame: 521
- who: "lead4"
- variant: "plain-crop"
- denoise: 0.85
- init: "assets/gen/m5/skin/screen3/S2.2_first_s105.png"
- mask: "renders/m5/skin/pp/masks/S2.2_first_k105_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S2.2_first_k105_lead4_d85_plain-crop_s112.png"
- crop: [687, 0, 1280, 704]
- crop_size: [912, 1088]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S2.2_first_k105_lead4_d85_lead-crop_s112_cropout.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:33:05
- shot: "S2.2"
- frame: 521
- who: "lead4"
- variant: "lead-crop"
- denoise: 0.85
- init: "assets/gen/m5/skin/screen3/S2.2_first_s105.png"
- mask: "renders/m5/skin/pp/masks/S2.2_first_k105_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S2.2_first_k105_lead4_d85_lead-crop_s112.png"
- crop: [687, 0, 1280, 704]
- crop_size: [912, 1088]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, leading her partner, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S2.2_last_k106_lead4_d85_plain-crop_s112_cropout.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:34:02
- shot: "S2.2"
- frame: 625
- who: "lead4"
- variant: "plain-crop"
- denoise: 0.85
- init: "assets/gen/m5/skin/screen3/S2.2_last_s106.png"
- mask: "renders/m5/skin/pp/masks/S2.2_last_k106_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S2.2_last_k106_lead4_d85_plain-crop_s112.png"
- crop: [664, 0, 1280, 704]
- crop_size: [928, 1072]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S2.2_last_k106_lead4_d85_lead-crop_s112_cropout.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:34:59
- shot: "S2.2"
- frame: 625
- who: "lead4"
- variant: "lead-crop"
- denoise: 0.85
- init: "assets/gen/m5/skin/screen3/S2.2_last_s106.png"
- mask: "renders/m5/skin/pp/masks/S2.2_last_k106_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S2.2_last_k106_lead4_d85_lead-crop_s112.png"
- crop: [664, 0, 1280, 704]
- crop_size: [928, 1072]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, leading her partner, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S2.2_last_k104_lead4_d85_plain-crop_s112_cropout.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:35:53
- shot: "S2.2"
- frame: 625
- who: "lead4"
- variant: "plain-crop"
- denoise: 0.85
- init: "assets/gen/m5/skin/screen3/S2.2_last_s104.png"
- mask: "renders/m5/skin/pp/masks/S2.2_last_k104_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S2.2_last_k104_lead4_d85_plain-crop_s112.png"
- crop: [664, 0, 1280, 704]
- crop_size: [928, 1072]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S2.2_last_k104_lead4_d85_lead-crop_s112_cropout.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:36:46
- shot: "S2.2"
- frame: 625
- who: "lead4"
- variant: "lead-crop"
- denoise: 0.85
- init: "assets/gen/m5/skin/screen3/S2.2_last_s104.png"
- mask: "renders/m5/skin/pp/masks/S2.2_last_k104_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S2.2_last_k104_lead4_d85_lead-crop_s112.png"
- crop: [664, 0, 1280, 704]
- crop_size: [928, 1072]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, leading her partner, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S2.2_last_k104_Lead_d85_desc-crop_s112_cropout.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:37:40
- shot: "S2.2"
- frame: 625
- who: "Lead"
- variant: "desc-crop"
- denoise: 0.85
- init: "assets/gen/m5/skin/screen3/S2.2_last_s104.png"
- mask: "renders/m5/skin/pp/masks/S2.2_last_k104_Lead.png"
- refs: []
- composite: "assets/gen/m5/skin/pp/S2.2_last_k104_Lead_d85_desc-crop_s112.png"
- crop: [711, 0, 1107, 325]
- crop_size: [1104, 912]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a slim white man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## renders/m5/skin/shots/S2.2/b_pp_k106-k104_d75_plain_s112d75_desc_s112_s114.mp4

- job: m5skin5_take; seed 114; 2026-11-29T03:37:43
- shot: "S2.2"
- frames: 105
- fps: 30
- dial: {"name": "2015", "shots": "S1-S4 (artifacts: none, 'barely any')", "guide_strength": 1.0, "others_weight": 1.0, "first_frame": 1.0, "last_frame": 1.0, "lead_swap": false, "prompt": "Everyone keeps the same face, body and clothes from the first frame to the last."}
- guide: "depth"
- keys: ["assets/gen/m5/skin/screen3/S2.2_first_s106.png", "assets/gen/m5/skin/pp/fixed/S2.2_last_k104_d75_plain_s112+d75_desc_s112.png"]

```
A West Coast Swing couple dances a smooth sugar push in a faded old ballroom. She walks straight in toward him along one line on the wooden floor, both hands joined, compresses softly into his hands, and he sends her straight back along the same line; she settles into her anchor at the end of the slot, leaning back against the stretch of their joined hands. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. The camera tracks smoothly sideways at chest height in a steady mid-shot. Other couples dance in parallel lines behind them. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. Photographic, natural skin, faces steady and the same from start to end. Everyone keeps the same face, body and clothes from the first frame to the last.
```

## assets/gen/m5/skin/pp/raw/S6.3_first_k109_lead4_d85_plain-crop_s112_cropout.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:38:10
- shot: "S6.3"
- frame: 1436
- who: "lead4"
- variant: "plain-crop"
- denoise: 0.85
- init: "assets/gen/m5/skin/screen3/S6.3_first_s109.png"
- mask: "renders/m5/skin/pp/masks/S6.3_first_k109_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_first_k109_lead4_d85_plain-crop_s112.png"
- crop: [0, 0, 421, 657]
- crop_size: [800, 1248]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S6.3_first_k109_lead4_d85_lead-crop_s112_cropout.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:40:03
- shot: "S6.3"
- frame: 1436
- who: "lead4"
- variant: "lead-crop"
- denoise: 0.85
- init: "assets/gen/m5/skin/screen3/S6.3_first_s109.png"
- mask: "renders/m5/skin/pp/masks/S6.3_first_k109_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_first_k109_lead4_d85_lead-crop_s112.png"
- crop: [0, 0, 421, 657]
- crop_size: [800, 1248]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, leading her partner, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S6.3_first_k110_lead4_d85_plain-crop_s112_cropout.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:40:56
- shot: "S6.3"
- frame: 1436
- who: "lead4"
- variant: "plain-crop"
- denoise: 0.85
- init: "assets/gen/m5/skin/screen3/S6.3_first_s110.png"
- mask: "renders/m5/skin/pp/masks/S6.3_first_k110_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_first_k110_lead4_d85_plain-crop_s112.png"
- crop: [0, 0, 417, 657]
- crop_size: [800, 1248]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S6.3_first_k110_lead4_d85_lead-crop_s112_cropout.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:41:49
- shot: "S6.3"
- frame: 1436
- who: "lead4"
- variant: "lead-crop"
- denoise: 0.85
- init: "assets/gen/m5/skin/screen3/S6.3_first_s110.png"
- mask: "renders/m5/skin/pp/masks/S6.3_first_k110_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_first_k110_lead4_d85_lead-crop_s112.png"
- crop: [0, 0, 417, 657]
- crop_size: [800, 1248]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, leading her partner, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S6.3_last_k109_lead4_d85_plain-crop_s112_cropout.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:42:44
- shot: "S6.3"
- frame: 1516
- who: "lead4"
- variant: "plain-crop"
- denoise: 0.85
- init: "assets/gen/m5/skin/screen3/S6.3_last_s109.png"
- mask: "renders/m5/skin/pp/masks/S6.3_last_k109_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_last_k109_lead4_d85_plain-crop_s112.png"
- crop: [0, 0, 378, 647]
- crop_size: [768, 1312]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S6.3_last_k109_lead4_d85_lead-crop_s112_cropout.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:43:36
- shot: "S6.3"
- frame: 1516
- who: "lead4"
- variant: "lead-crop"
- denoise: 0.85
- init: "assets/gen/m5/skin/screen3/S6.3_last_s109.png"
- mask: "renders/m5/skin/pp/masks/S6.3_last_k109_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_last_k109_lead4_d85_lead-crop_s112.png"
- crop: [0, 0, 378, 647]
- crop_size: [768, 1312]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, leading her partner, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S6.3_last_k108_lead4_d85_plain-crop_s112_cropout.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:44:27
- shot: "S6.3"
- frame: 1516
- who: "lead4"
- variant: "plain-crop"
- denoise: 0.85
- init: "assets/gen/m5/skin/screen3/S6.3_last_s108.png"
- mask: "renders/m5/skin/pp/masks/S6.3_last_k108_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_last_k108_lead4_d85_plain-crop_s112.png"
- crop: [0, 0, 378, 647]
- crop_size: [768, 1312]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S6.3_last_k108_lead4_d85_lead-crop_s112_cropout.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:45:18
- shot: "S6.3"
- frame: 1516
- who: "lead4"
- variant: "lead-crop"
- denoise: 0.85
- init: "assets/gen/m5/skin/screen3/S6.3_last_s108.png"
- mask: "renders/m5/skin/pp/masks/S6.3_last_k108_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_last_k108_lead4_d85_lead-crop_s112.png"
- crop: [0, 0, 378, 647]
- crop_size: [768, 1312]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, leading her partner, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S2.2_first_k105_lead4_d75_plain-crop_s112_cropout.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:46:10
- shot: "S2.2"
- frame: 521
- who: "lead4"
- variant: "plain-crop"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S2.2_first_s105.png"
- mask: "renders/m5/skin/pp/masks/S2.2_first_k105_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S2.2_first_k105_lead4_d75_plain-crop_s112.png"
- crop: [687, 0, 1280, 704]
- crop_size: [912, 1088]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S2.2_first_k105_lead4_d75_lead-crop_s112_cropout.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:46:57
- shot: "S2.2"
- frame: 521
- who: "lead4"
- variant: "lead-crop"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S2.2_first_s105.png"
- mask: "renders/m5/skin/pp/masks/S2.2_first_k105_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S2.2_first_k105_lead4_d75_lead-crop_s112.png"
- crop: [687, 0, 1280, 704]
- crop_size: [912, 1088]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, leading her partner, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S2.2_last_k106_lead4_d75_plain-crop_s112_cropout.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:47:44
- shot: "S2.2"
- frame: 625
- who: "lead4"
- variant: "plain-crop"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S2.2_last_s106.png"
- mask: "renders/m5/skin/pp/masks/S2.2_last_k106_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S2.2_last_k106_lead4_d75_plain-crop_s112.png"
- crop: [664, 0, 1280, 704]
- crop_size: [928, 1072]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S2.2_last_k106_lead4_d75_lead-crop_s112_cropout.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:48:31
- shot: "S2.2"
- frame: 625
- who: "lead4"
- variant: "lead-crop"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S2.2_last_s106.png"
- mask: "renders/m5/skin/pp/masks/S2.2_last_k106_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S2.2_last_k106_lead4_d75_lead-crop_s112.png"
- crop: [664, 0, 1280, 704]
- crop_size: [928, 1072]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, leading her partner, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S2.2_last_k104_lead4_d75_plain-crop_s112_cropout.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:49:18
- shot: "S2.2"
- frame: 625
- who: "lead4"
- variant: "plain-crop"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S2.2_last_s104.png"
- mask: "renders/m5/skin/pp/masks/S2.2_last_k104_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S2.2_last_k104_lead4_d75_plain-crop_s112.png"
- crop: [664, 0, 1280, 704]
- crop_size: [928, 1072]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S2.2_last_k104_lead4_d75_lead-crop_s112_cropout.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:50:05
- shot: "S2.2"
- frame: 625
- who: "lead4"
- variant: "lead-crop"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S2.2_last_s104.png"
- mask: "renders/m5/skin/pp/masks/S2.2_last_k104_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S2.2_last_k104_lead4_d75_lead-crop_s112.png"
- crop: [664, 0, 1280, 704]
- crop_size: [928, 1072]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, leading her partner, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S2.2_last_k104_Lead_d75_desc-crop_s112_cropout.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:50:52
- shot: "S2.2"
- frame: 625
- who: "Lead"
- variant: "desc-crop"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S2.2_last_s104.png"
- mask: "renders/m5/skin/pp/masks/S2.2_last_k104_Lead.png"
- refs: []
- composite: "assets/gen/m5/skin/pp/S2.2_last_k104_Lead_d75_desc-crop_s112.png"
- crop: [711, 0, 1107, 325]
- crop_size: [1104, 912]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a slim white man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S6.3_first_k109_lead4_d75_plain-crop_s112_cropout.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:51:18
- shot: "S6.3"
- frame: 1436
- who: "lead4"
- variant: "plain-crop"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S6.3_first_s109.png"
- mask: "renders/m5/skin/pp/masks/S6.3_first_k109_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_first_k109_lead4_d75_plain-crop_s112.png"
- crop: [0, 0, 421, 657]
- crop_size: [800, 1248]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## renders/m5/skin/shots/S2.2/b_pp_k106-k106_d75_lead-crop_s112_s114.mp4

- job: m5skin5_take; seed 114; 2026-11-29T03:51:45
- shot: "S2.2"
- frames: 105
- fps: 30
- dial: {"name": "2015", "shots": "S1-S4 (artifacts: none, 'barely any')", "guide_strength": 1.0, "others_weight": 1.0, "first_frame": 1.0, "last_frame": 1.0, "lead_swap": false, "prompt": "Everyone keeps the same face, body and clothes from the first frame to the last."}
- guide: "depth"
- keys: ["assets/gen/m5/skin/screen3/S2.2_first_s106.png", "assets/gen/m5/skin/pp/fixed/S2.2_last_k106_d75_lead-crop_s112.png"]

```
A West Coast Swing couple dances a smooth sugar push in a faded old ballroom. She walks straight in toward him along one line on the wooden floor, both hands joined, compresses softly into his hands, and he sends her straight back along the same line; she settles into her anchor at the end of the slot, leaning back against the stretch of their joined hands. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. The camera tracks smoothly sideways at chest height in a steady mid-shot. Other couples dance in parallel lines behind them. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. Photographic, natural skin, faces steady and the same from start to end. Everyone keeps the same face, body and clothes from the first frame to the last.
```

## assets/gen/m5/skin/pp/raw/S6.3_first_k109_lead4_d75_lead-crop_s112_cropout.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:52:05
- shot: "S6.3"
- frame: 1436
- who: "lead4"
- variant: "lead-crop"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S6.3_first_s109.png"
- mask: "renders/m5/skin/pp/masks/S6.3_first_k109_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_first_k109_lead4_d75_lead-crop_s112.png"
- crop: [0, 0, 421, 657]
- crop_size: [800, 1248]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, leading her partner, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S6.3_first_k110_lead4_d75_plain-crop_s112_cropout.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:54:14
- shot: "S6.3"
- frame: 1436
- who: "lead4"
- variant: "plain-crop"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S6.3_first_s110.png"
- mask: "renders/m5/skin/pp/masks/S6.3_first_k110_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_first_k110_lead4_d75_plain-crop_s112.png"
- crop: [0, 0, 417, 657]
- crop_size: [800, 1248]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S6.3_first_k110_lead4_d75_lead-crop_s112_cropout.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:55:02
- shot: "S6.3"
- frame: 1436
- who: "lead4"
- variant: "lead-crop"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S6.3_first_s110.png"
- mask: "renders/m5/skin/pp/masks/S6.3_first_k110_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_first_k110_lead4_d75_lead-crop_s112.png"
- crop: [0, 0, 417, 657]
- crop_size: [800, 1248]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, leading her partner, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S6.3_last_k109_lead4_d75_plain-crop_s112_cropout.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:55:50
- shot: "S6.3"
- frame: 1516
- who: "lead4"
- variant: "plain-crop"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S6.3_last_s109.png"
- mask: "renders/m5/skin/pp/masks/S6.3_last_k109_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_last_k109_lead4_d75_plain-crop_s112.png"
- crop: [0, 0, 378, 647]
- crop_size: [768, 1312]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S6.3_last_k109_lead4_d75_lead-crop_s112_cropout.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:56:36
- shot: "S6.3"
- frame: 1516
- who: "lead4"
- variant: "lead-crop"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S6.3_last_s109.png"
- mask: "renders/m5/skin/pp/masks/S6.3_last_k109_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_last_k109_lead4_d75_lead-crop_s112.png"
- crop: [0, 0, 378, 647]
- crop_size: [768, 1312]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, leading her partner, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S6.3_last_k108_lead4_d75_plain-crop_s112_cropout.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:57:21
- shot: "S6.3"
- frame: 1516
- who: "lead4"
- variant: "plain-crop"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S6.3_last_s108.png"
- mask: "renders/m5/skin/pp/masks/S6.3_last_k108_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_last_k108_lead4_d75_plain-crop_s112.png"
- crop: [0, 0, 378, 647]
- crop_size: [768, 1312]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S6.3_last_k108_lead4_d75_lead-crop_s112_cropout.png

- job: m5skin5_pass; seed 112; 2026-11-29T03:58:06
- shot: "S6.3"
- frame: 1516
- who: "lead4"
- variant: "lead-crop"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S6.3_last_s108.png"
- mask: "renders/m5/skin/pp/masks/S6.3_last_k108_lead4.png"
- refs: ["assets/gen/m5/skin/refs/lead4_s95_dk.png"]
- composite: "assets/gen/m5/skin/pp/S6.3_last_k108_lead4_d75_lead-crop_s112.png"
- crop: [0, 0, 378, 647]
- crop_size: [768, 1312]

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black woman of about fifty-five with deep dark brown skin and a short grey bob, in a dark green button-up shirt and dark trousers, leading her partner, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

# Lever (a)'s pair, take seeds screened (decisions 81, step 4; scripts/m5/skin_pp.py take --seed)

## S2.2's best fixed pair (first k106 as it is, last k106 with lead4's crop pass at 0.75) to LTX on seeds 115 and 116 (m5_skin_takes); lead5's crop pass and seed 117 only if neither holds him

## renders/m5/skin/shots/S2.2/b_pp_k106-k106_d75_lead-crop_s112_s115.mp4

- job: m5skin6_take; seed 115; 2026-11-29T05:19:26
- shot: "S2.2"
- frames: 105
- fps: 30
- dial: {"name": "2015", "shots": "S1-S4 (artifacts: none, 'barely any')", "guide_strength": 1.0, "others_weight": 1.0, "first_frame": 1.0, "last_frame": 1.0, "lead_swap": false, "prompt": "Everyone keeps the same face, body and clothes from the first frame to the last."}
- guide: "depth"
- keys: ["assets/gen/m5/skin/screen3/S2.2_first_s106.png", "assets/gen/m5/skin/pp/fixed/S2.2_last_k106_d75_lead-crop_s112.png"]

```
A West Coast Swing couple dances a smooth sugar push in a faded old ballroom. She walks straight in toward him along one line on the wooden floor, both hands joined, compresses softly into his hands, and he sends her straight back along the same line; she settles into her anchor at the end of the slot, leaning back against the stretch of their joined hands. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. The camera tracks smoothly sideways at chest height in a steady mid-shot. Other couples dance in parallel lines behind them. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. Photographic, natural skin, faces steady and the same from start to end. Everyone keeps the same face, body and clothes from the first frame to the last.
```

## renders/m5/skin/shots/S2.2/b_pp_k106-k106_d75_lead-crop_s112_s116.mp4

- job: m5skin6_take; seed 116; 2026-11-29T05:20:06
- shot: "S2.2"
- frames: 105
- fps: 30
- dial: {"name": "2015", "shots": "S1-S4 (artifacts: none, 'barely any')", "guide_strength": 1.0, "others_weight": 1.0, "first_frame": 1.0, "last_frame": 1.0, "lead_swap": false, "prompt": "Everyone keeps the same face, body and clothes from the first frame to the last."}
- guide: "depth"
- keys: ["assets/gen/m5/skin/screen3/S2.2_first_s106.png", "assets/gen/m5/skin/pp/fixed/S2.2_last_k106_d75_lead-crop_s112.png"]

```
A West Coast Swing couple dances a smooth sugar push in a faded old ballroom. She walks straight in toward him along one line on the wooden floor, both hands joined, compresses softly into his hands, and he sends her straight back along the same line; she settles into her anchor at the end of the slot, leaning back against the stretch of their joined hands. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. The camera tracks smoothly sideways at chest height in a steady mid-shot. Other couples dance in parallel lines behind them. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. Photographic, natural skin, faces steady and the same from start to end. Everyone keeps the same face, body and clothes from the first frame to the last.
```

## assets/gen/m5/skin/pp/raw/S2.2_first_k106_lead5_d75_plain-crop_s112_cropout.png

- job: m5skin6_pass; seed 112; 2026-11-29T05:24:02
- shot: "S2.2"
- frame: 521
- who: "lead5"
- variant: "plain-crop"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S2.2_first_s106.png"
- mask: "renders/m5/skin/pp/masks/S2.2_first_k106_lead5.png"
- refs: ["assets/gen/m5/skin/refs/lead5_s95_dk.png"]
- crop: [872, 0, 1280, 704]
- crop_size: [768, 1312]
- composite: "assets/gen/m5/skin/pp/fixed/S2.2_first_k106+lead5_d75_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black man in his forties with deep dark brown skin and short black hair, in a dark green striped shirt, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S2.2_last_k106_d75_lead-crop_s112_lead5_d75_plain-crop_s112_cropout.png

- job: m5skin6_pass; seed 112; 2026-11-29T05:24:58
- shot: "S2.2"
- frame: 625
- who: "lead5"
- variant: "plain-crop"
- denoise: 0.75
- init: "assets/gen/m5/skin/pp/fixed/S2.2_last_k106_d75_lead-crop_s112.png"
- mask: "renders/m5/skin/pp/masks/S2.2_last_k106_d75_lead-crop_s112_lead5.png"
- refs: ["assets/gen/m5/skin/refs/lead5_s95_dk.png"]
- crop: [896, 0, 1280, 704]
- crop_size: [736, 1360]
- composite: "assets/gen/m5/skin/pp/fixed/S2.2_last_k106_d75_lead-crop_s112+lead5_d75_s112.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black man in his forties with deep dark brown skin and short black hair, in a dark green striped shirt, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S2.2_first_k106_lead5_d75_plain-crop_s113_cropout.png

- job: m5skin6_pass; seed 113; 2026-11-29T05:26:16
- shot: "S2.2"
- frame: 521
- who: "lead5"
- variant: "plain-crop"
- denoise: 0.75
- init: "assets/gen/m5/skin/screen3/S2.2_first_s106.png"
- mask: "renders/m5/skin/pp/masks/S2.2_first_k106_lead5.png"
- refs: ["assets/gen/m5/skin/refs/lead5_s95_dk.png"]
- crop: [872, 0, 1280, 704]
- crop_size: [768, 1312]
- composite: "assets/gen/m5/skin/pp/fixed/S2.2_first_k106+lead5_d75_s113.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black man in his forties with deep dark brown skin and short black hair, in a dark green striped shirt, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## assets/gen/m5/skin/pp/raw/S2.2_last_k106_d75_lead-crop_s112_lead5_d75_plain-crop_s113_cropout.png

- job: m5skin6_pass; seed 113; 2026-11-29T05:27:00
- shot: "S2.2"
- frame: 625
- who: "lead5"
- variant: "plain-crop"
- denoise: 0.75
- init: "assets/gen/m5/skin/pp/fixed/S2.2_last_k106_d75_lead-crop_s112.png"
- mask: "renders/m5/skin/pp/masks/S2.2_last_k106_d75_lead-crop_s112_lead5.png"
- refs: ["assets/gen/m5/skin/refs/lead5_s95_dk.png"]
- crop: [896, 0, 1280, 704]
- crop_size: [736, 1360]
- composite: "assets/gen/m5/skin/pp/fixed/S2.2_last_k106_d75_lead-crop_s112+lead5_d75_s113.png"

```
Photograph of a dancer in a West Coast Swing class in a real, faded old ballroom, in the middle: a Black man in his forties with deep dark brown skin and short black hair, in a dark green striped shirt, the person in image 1: their face, skin tone, age, sex and hair. Real skin with pores, real hair, real fabric, photographic light. No text, no logos, no signs, no brand marks, no children, no blood, no wounds.
```

## renders/m5/skin/shots/S2.2/b_pp_k106lead5_d75_s113-k106_d75_lead-crop_s112lead5_d75_s113_s117.mp4

- job: m5skin6_take; seed 117; 2026-11-29T05:28:01
- shot: "S2.2"
- frames: 105
- fps: 30
- dial: {"name": "2015", "shots": "S1-S4 (artifacts: none, 'barely any')", "guide_strength": 1.0, "others_weight": 1.0, "first_frame": 1.0, "last_frame": 1.0, "lead_swap": false, "prompt": "Everyone keeps the same face, body and clothes from the first frame to the last."}
- guide: "depth"
- keys: ["assets/gen/m5/skin/pp/fixed/S2.2_first_k106+lead5_d75_s113.png", "assets/gen/m5/skin/pp/fixed/S2.2_last_k106_d75_lead-crop_s112+lead5_d75_s113.png"]

```
A West Coast Swing couple dances a smooth sugar push in a faded old ballroom. She walks straight in toward him along one line on the wooden floor, both hands joined, compresses softly into his hands, and he sends her straight back along the same line; she settles into her anchor at the end of the slot, leaning back against the stretch of their joined hands. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. The camera tracks smoothly sideways at chest height in a steady mid-shot. Other couples dance in parallel lines behind them. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. Photographic, natural skin, faces steady and the same from start to end. Everyone keeps the same face, body and clothes from the first frame to the last.
```

## renders/m5/skin/shots/S2.2/b_pp_k106lead5_d75_s113-k106_d75_lead-crop_s112_s115.mp4

- job: m5skin6_take; seed 115; 2026-11-29T05:30:54
- shot: "S2.2"
- frames: 105
- fps: 30
- dial: {"name": "2015", "shots": "S1-S4 (artifacts: none, 'barely any')", "guide_strength": 1.0, "others_weight": 1.0, "first_frame": 1.0, "last_frame": 1.0, "lead_swap": false, "prompt": "Everyone keeps the same face, body and clothes from the first frame to the last."}
- guide: "depth"
- keys: ["assets/gen/m5/skin/pp/fixed/S2.2_first_k106+lead5_d75_s113.png", "assets/gen/m5/skin/pp/fixed/S2.2_last_k106_d75_lead-crop_s112.png"]

```
A West Coast Swing couple dances a smooth sugar push in a faded old ballroom. She walks straight in toward him along one line on the wooden floor, both hands joined, compresses softly into his hands, and he sends her straight back along the same line; she settles into her anchor at the end of the slot, leaning back against the stretch of their joined hands. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. The camera tracks smoothly sideways at chest height in a steady mid-shot. Other couples dance in parallel lines behind them. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. Photographic, natural skin, faces steady and the same from start to end. Everyone keeps the same face, body and clothes from the first frame to the last.
```

## renders/m5/skin/shots/S2.2/b_pp_k106lead5_d75_s113-k106_d75_lead-crop_s112_s116.mp4

- job: m5skin6_take; seed 116; 2026-11-29T05:31:35
- shot: "S2.2"
- frames: 105
- fps: 30
- dial: {"name": "2015", "shots": "S1-S4 (artifacts: none, 'barely any')", "guide_strength": 1.0, "others_weight": 1.0, "first_frame": 1.0, "last_frame": 1.0, "lead_swap": false, "prompt": "Everyone keeps the same face, body and clothes from the first frame to the last."}
- guide: "depth"
- keys: ["assets/gen/m5/skin/pp/fixed/S2.2_first_k106+lead5_d75_s113.png", "assets/gen/m5/skin/pp/fixed/S2.2_last_k106_d75_lead-crop_s112.png"]

```
A West Coast Swing couple dances a smooth sugar push in a faded old ballroom. She walks straight in toward him along one line on the wooden floor, both hands joined, compresses softly into his hands, and he sends her straight back along the same line; she settles into her anchor at the end of the slot, leaning back against the stretch of their joined hands. West Coast Swing in a slot: she walks straight past him and back along one line on the floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line. The woman with long straight dark-brown hair in the navy long-sleeved shirt and blue jeans. Her shoes are plain navy low-top sneakers with a plain white sole: no toe cap, no stripe, no logo. Her partner is a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie. The camera tracks smoothly sideways at chest height in a steady mid-shot. Other couples dance in parallel lines behind them. A faded old ballroom upstairs in a city building at night: a long glossy wooden dance floor, plum walls, a gilded plaster frieze on a wraparound balcony with bulb sconces, tall windows with red drapes, warm tungsten string lights strung across the hall, a few bulbs dark; warm, slightly faded colour. Photographic, natural skin, faces steady and the same from start to end. Everyone keeps the same face, body and clothes from the first frame to the last.
```

## Notes on the entries above (decisions 81, step 4)

- Seeds 115 and 116 held no take on every dancer, so lead5 got the crop arm's pass at both keys. On pass seed 112 it failed at both: the first key drew a man of about 25 in a navy patterned shirt; the last key, where Blender sees him from behind, drew a light-skinned woman. So pass seed 113 (m5_skin_pp[1]) was run.
- The take on 117 used both of seed 113's passes. Its last key reads drawn light at the key (+2.98 stops).
- 115 and 116 were run again on the corrected pair: seed 113's pass at the first key only, the last key as before. Only the first key differs from those seeds' first takes.
