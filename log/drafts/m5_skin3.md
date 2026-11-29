## M5 skin, a photographic reference per class dancer (S2.2)

Decisions 77. Built by a subagent for the lead agent's review. On the existing S2.2 build (no Blender build). Script
`scripts/m5/skin_refs.py` (new); config `config/m5_skin.json` `refs` (and `people`, corrected); seeds `m5_skin_refs`
[95–97 the portraits, 98–101 the keys, 102 the take]. Prompts and seeds verbatim in `log/prompts/m5_skin.md`, under
"Reference per class dancer".

**Plainly:**
- **The portraits work.** One working portrait each for lead4, lead5, follow4 and the instructor (`assets/gen/m5/skin/refs/`,
  never on screen): FLUX.2 [dev] img2img from their own Blender render, described as cast. Each matches the cast's skin
  texture by its face landmarks (L* within 6, ITA within 17) and the eye: skin, sex, age and hair as cast, a plain
  backdrop, no text. Two things it took: "**deep** dark brown skin" (plain "dark brown" drew the three dark-skinned
  dancers one band light), and denoise 0.85 for the instructor, whose only source is a 39 px head at the frame's edge.
- **The portraits as reference images don't hold S2.2's class.** Four seeds, three keys each (521, a new mid key at 593
  where the instructor and lead6 are in view, 625), five or six references each (the Follow's two and the portraits of
  the dancers in view). **No key holds every class dancer in view.** lead4 is a woman at only 3 of 12 keys (98's first
  and mid, 101's last), and only 98's first key holds lane 4 and lead5 together.
  - FLUX **swaps the references among the places**: at 9 of 12 keys lead4's place is a man (lead5's striped shirt, or a
    Black man with an afro), and lead4's grey hair lands on follow4 or at lead5's place. It is decisions 74's
    "the leader is a man" failure, now with a real man's picture to put there.
  - **The instructor is never drawn** (0 of 4 mid keys), even with her portrait and "the instructor ... at the right edge".
    She is half out of frame. **lead6** (no portrait, described in a few words) is a woman at all four mid keys.
  - **lead5's place holds someone else at 9 of 12 keys** (a woman, a grey-haired person, a white man).
  - **The references move the main couple's Lead:** on seed 100 he is a young Black man at the first and last keys; on 99
    and 101 a man in his thirties. On 98 he is as cast at all three keys.
- **The best keys, mixed (98's first, 98's mid, 101's last), to LTX (seed 102) don't pass**, with or without the mid key.
  The hand check agrees (hands 99 %, facing 100 %).
  - With the mid key: follow4 **flagged lighter** (+1.54 stops median, L* 11.5→29.2 over 16 samples; by eye recast as
    a light-skinned young woman for about 0.3 s, 565–573); lead4 flagged drawn light (5 samples around 593, where the mid
    key gave her long white hair) and **drawn twice** at 587–599 (her long-haired self from the mid key, and a grey bob
    behind her where Blender's head is); the Lead goes from his fifties to his thirties around 581 (the two keys' Leads);
    the instructor and lead6 not drawn as cast.
  - Without it: follow4 flagged lighter (+1.29), recast as a light-skinned woman for 565–605 (1.3 s); lead5 hidden
    behind her; lead6 flagged darker (−2.38, 13 samples); the Lead switches to 101's younger man within 12 frames of
    the start.
  - **The mid key helps** (follow4 held but for 0.3 s, lead5 held until he goes behind her) **and costs** (a cloned grey
    head; the instructor still not drawn).
- **So S6.3 wasn't run** (task 4: only if S2.2 holds).
- **FLUX.2's node takes any number of references:** `ReferenceLatent` appends each one, and the model joins them all to
  the token sequence. The cost is time: 59 s a key with two references (production log 69), 129 s with five, 162 s with
  six, ComfyUI at 27 GB. I gave each key the Follow's two plus the portrait of every class dancer in view at that key
  (by their ID pass, at least 120 px): three at the first and last keys, four at the mid.
- **A probe past the brief, one key pair (98's mid and last):** the per-person pass of production log 66 (each dancer
  redrawn by a masked FLUX pass on their own region) **with their own portrait as its only reference**, so FLUX has
  nothing to bind. At 0.7 it **fixes lead4 at the last key** (a Black woman of about 55 with short grey hair, in place of
  a young person with an afro; FLUX gives her a sequined skirt) and **nothing else**: lead5 stays a white man, and at
  the mid key the instructor and lead5 are still not drawn as cast (lead5's place becomes a person in pink). The pass
  keeps the key's person wherever the key already drew one. `review/m5_skin3_probe.jpg`.

### A correction first: four class dancers are East Asian, not white

desc2's descriptions (`people`, from production log 66) call follow5, follow6, lead6 and the instructor white. The
figure library has all four East Asian: its spec (`blender/ep/make_figures.py` `_spec`, seed 41) gives figs 13, 15, 27
and 32 race "asian" and skin `<age>_asian_<sex>`, which the build maps to MakeHuman's `diffuse2` textures (the
instructor's is `old_lightskinned_female_diffuse2.png`). The
instructor is an East Asian woman of about 64 with a grey bob, lead6 an East Asian man of about 63 with a black afro in a
lilac T-shirt. So desc2's prompts described them wrongly, against its own rule (describe what Blender shows). The
descriptions are corrected (`people`; the old ones kept as `people_v2`). It may bear on the "younger,
differently-skinned people" at their places in production log 69's takes.

### The portraits (task 1)

Sheet: `review/m5_skin3_portraits.jpg`. Files: `assets/gen/m5/skin/refs/` (working references, never on screen).

- **The source, from each dancer's own Blender render** (S2.2's build; `renders/m5/skin/refs/src_<who>.png`):
  - their whole-person ID region cut from the final frame onto a plain warm-grey backdrop;
  - their light scaled so their face sits at **their own skin texture's tone** (the MakeHuman diffuse map, the tone as
    cast under even light: the dark-skinned dancers' L* 30–31, ITA −45; the instructor's L* 66, ITA +30): +2.4 to
    +3.9 stops;
  - head and chest, 832 × 1088.
  - Frames: lead4 at 625 (facing the camera), lead5 at 573 (in profile, partly cut where follow4's arm crosses him),
    follow4 at 589, the instructor at 581.
  - **The instructor's source is weak.** In S2.2 she stands at the frame's right edge, half out of frame, her head 39 px
    across and turned away; S6.3 never shows her. Her portrait rests mostly on her description.
- **FLUX.2 [dev] img2img at denoise 0.7** (0.6, 0.7 and 0.8 tried on lead4: 0.6 keeps her pose closest, 0.8 makes a
  standard studio pose, 0.7 keeps her build and pose and makes it photographic), described as cast, seeds 95–97.
- **The measure:** each portrait's face found by the hand check's whole-body estimator (its 68 face points; the hull of
  the jaw and brows, less the eyes and mouth), median L* and ITA against the dancer's skin texture.
- **"Dark brown skin" drew the dark-skinned dancers one band light:** face L* 35–46, ITA −6 to −26, against their
  textures' 30–31 and −45. The same light put the instructor at her texture's tone (L* 59–69 against 66). So it is
  FLUX, not the light: the same lightening, small.
  - **"Deep dark brown skin"** brings them to the cast's lightness and nearer its hue: L* 27–35, ITA −26 to −43
    (`phrase_dk`; follow4 and lead5 on seeds 95 and 97, lead4 on 95 and 96). follow4's hue stays the furthest off
    (ITA −28 against −45).
- **The instructor at 0.7** keeps the frame's cut: a hard vertical edge (95, 96) or only half of her (97). **At 0.85**
  FLUX finishes her: whole, L* 71–72, ITA +38–39 (her texture 66, +30).

| dancer | picked | face L* / ITA (texture) | by eye |
|---|---|---|---|
| lead4 | `lead4_s95_dk.png` | 27.0 / −43 (30.3 / −45) | a Black woman of about 55, grey bob, dark green shirt |
| lead5 | `lead5_s95_dk.png` | 30.6 / −41 (31.4 / −46) | a Black man of about 45, short black hair, green striped shirt |
| follow4 | `follow4_s97_dk.png` | 33.9 / −29 (30.3 / −45) | a Black woman of about 40, ponytail, mauve top, facing the camera |
| the instructor | `instructor_s95_d85.png` | 71.2 / +38 (65.6 / +30) | an East Asian woman of about 65, grey bob, dark grey T-shirt |

- Rejected among the others: lead4 97 (a second woman in the frame); the instructor at 0.7 (cut); the rest as cast but
  one band light, or reading older (lead5 96, follow4 96). Every verdict is in `config/m5_skin.json` `refs.eye`.
- **No text or logos** (the prompt also asks for no jewellery); generic studio portraits. None reads to me as anyone I
  know of. That is the only likeness check I can make, so the human should look too.

### The keys (task 2)

Sheets: `review/m5_skin3_keys.jpg` (each seed's three keys beside Blender's frames, cut to the class, with the check at
the key and the eye) and `review/m5_skin3_crops.jpg` (every judged dancer in view at each key, Blender | four seeds).
Keys in `assets/gen/m5/skin/refs_keys/`.

- **desc2's keyframe prompt, the description cut to who is where** (`refs.short`, `refs.key_template`): each referenced
  dancer named by what they wear and their image's number ("the woman in the dark green shirt, who leads the woman in
  the mauve top, is the woman in image 3"), the others in view in a few words (the corrected descriptions), and
  "Each person shown in images 3 and on keeps their own face, skin tone, age, sex and hair." The Follow's two
  references stay images 1 and 2.
- **A mid key at 593** (decisions 77: "a key must hold her too"). In S2.2 the instructor and lead6 are in view only
  from 581 to 601. Neither key sees them, which is how the takes in production log 69 could invent them. So I added a
  third key, at 593, with the instructor's portrait (image 6).
- **Seeds 98–101**, FLUX.2 [dev] img2img at desc2's 0.6 from Blender's final frame, 5 references (first, last) or 6
  (mid).
- **Judged as in the screen** (production log 69): every described dancer's skin, sex, role and hair; the instructor;
  lead6; the main couple.

| seed | first (521) | mid (593) | last (625) | the Lead |
|---|---|---|---|---|
| 98 | **holds** lane 4 and lead5 | lead4 an older Black woman with long white hair (held but for the bob), follow4 held; lead5 in lead6's lilac; lead6 a white woman with red hair; no instructor | no: lead4 a young person with an afro (reads as a man), lead5 a white man with a beard | as cast (50s) |
| 99 | no: lead4 a young Black man in lead5's striped shirt, follow4 an older light-skinned woman with lead4's grey bob, lead5 a woman in mauve | no: lead4 a Black man with an afro; lead4's grey hair on a woman behind; lead6 a light-skinned woman; no instructor | no: lead4 a young Black person with short hair (reads as a man) | 30s |
| 100 | no: lead4 a Black man in the striped shirt, follow4 an older light-skinned woman with grey hair | no: lead4 a Black man with an afro; a grey-haired person at lead5's place; no instructor | no: lead4 a young Black man; a grey-haired woman at lead5's place | **a young Black man** (first, last) |
| 101 | no: lead4 a Black man in the striped shirt; a Black woman at lead5's place | no: lead4 a Black man; follow4 an older light-skinned woman with white hair; no instructor | **holds lead4** (a Black woman of about 55 with grey hair, in a striped green shirt); lead5 only from behind, a lighter grey-haired woman where his head is | 30s |

- **The check at the key** (`renders/m5/skin/refs/keys_measure.json`): it flags only skin, so the swaps mostly pass
  it. Over the drawn-light bar (1.75 stops and 14 L*): lead5 at 99's and 100's first keys (+2.1, +2.6) and 101's mid
  (+2.5), each a lighter person put in his place. follow4 runs +0.9 to +1.6 at every first and mid key: drawn a little
  light even where she is held.
- **The Follow is held at every key;** her hold with the Lead too.
- **What it says about FLUX.2:** the references carry the people (every portrait's face shows up somewhere at most
  keys), but not their places. In a closed hold FLUX puts a man in the leader's place and moves the older woman's grey
  hair to whoever is beside her. Text binding ("is the woman in image 3") doesn't override that, and a real man's
  picture among the references gives the swap a face. That is decisions 74's failure, made more frequent: lead4 a woman
  at 3 of 12 keys here, against 10 of 40 in the screen without references.

### The takes (task 3; seed 102, the 2015 setting)

The best mixed keys, as decisions 77's screen pairs them: **98's first, 98's mid, 101's last.** Two takes on the same
seed, with the mid key (an image guide at frame 72, strength 0.8) and without it. Sheets
`review/m5_skin3_take_k98-98-101.jpg` and `review/m5_skin3_take_k98-0-101.jpg`.

| | with the mid key (`b_refs_k98-98-101_s102.mp4`) | without (`b_refs_k98-0-101_s102.mp4`) |
|---|---|---|
| skin check | 7 faces; **flagged follow4** (lighter, drawn light: +1.54 stops median, +14.5 L*, L* 11.5→29.2, run 7 of 16) and **lead4** (drawn light: 5 samples running around 593) | 7 faces; **flagged follow4** (lighter, drawn light: +1.29, +12.2 L*), **lead5** (darker, run 5), **lead6** (darker: −2.38 stops, L* 24→5, 13 samples) |
| hand check | agrees; hands her 99 %, lead 99 %; facing 100 % | agrees; hands her 99 %, lead 100 %; facing 100 %, 99 % |
| follow4 | a Black woman but for 565–573 (a light-skinned young woman with a ponytail, about 0.3 s) | **a light-skinned young woman 565–605** (1.3 s), then hidden |
| lead4 | a Black woman with grey hair throughout; **drawn twice 587–599**: the mid key's long-haired woman in the hold and a grey bob behind her, where Blender's head is | a Black woman with a grey bob throughout (from behind until 605) |
| lead5 | a Black man to about 570, then behind follow4; at the end a lighter grey-haired woman in mauve where he stands (101's key; Blender has an older grey-haired dancer just beyond him) | hidden behind follow4's recast from about 560; at the end as with the mid key |
| the instructor, lead6 | not drawn as cast: a woman in purple at the edge; a white woman with red hair | not drawn as cast: a person in purple; a white man in a light shirt |
| the Lead | a man in his fifties to about 575, then **a man in his thirties** (101's key) | 101's younger man **from about 530** |
| the background (every 12th frame) | no fused hands or cloned faces seen besides lead4's double; the dancers at the right mostly in mauve | the same |

- lead4's drawn-light flag with the mid key is partly her hair: at 593 the face sample lands on the mid key's long white
  hair (L* 48). By eye, a lighter grey-haired face shows behind the Lead at 581.
- **Neither passes:** each recasts follow4 and loses the instructor, lead6 and lead5; with the mid key lead4 is cloned,
  and the Lead changes age.

### S6.3 (task 4)

Not run: S2.2 doesn't hold.

### Commands

```
.venv/bin/python -I scripts/m5/skin_refs.py src                     # the portrait sources, renders/m5/skin/refs/
bash scripts/m4/comfy_up.sh m5skin3
.venv/bin/python -I scripts/m5/skin_refs.py portraits --who lead4 --seeds 95 --denoise 0.6   # and 0.7, 0.8
.venv/bin/python -I scripts/m5/skin_refs.py portraits               # the four dancers on seeds 95-97 at 0.7
.venv/bin/python -I scripts/m5/skin_refs.py portraits --who follow4,lead5 --seeds 95,97 --var dk
.venv/bin/python -I scripts/m5/skin_refs.py portraits --who lead4 --seeds 95,96 --var dk
.venv/bin/python -I scripts/m5/skin_refs.py portraits --who instructor --seeds 95,97 --denoise 0.85
.venv/bin/python -I scripts/m5/skin_refs.py pmeasure ; .venv/bin/python -I scripts/m5/skin_refs.py psheet
.venv/bin/python -I scripts/m5/skin_refs.py keys                    # seeds 98-101 x 521, 593, 625
.venv/bin/python -I scripts/m5/skin_refs.py measure ; ... sheet ; ... crops
.venv/bin/python -I scripts/m5/skin_refs.py take --first 98 --mid 98 --last 101   # and --mid 0
.venv/bin/python -I scripts/m5/skin_refs.py ppref --seeds 98 --which last,mid     # the probe
bash scripts/m4/comfy_down.sh
.venv/bin/python -I scripts/m5/skin_refs.py check --first 98 --mid 98 --last 101  # and --mid 0
bash scripts/manifest.sh
```

### The machine

- **Before:** GPU idle (291 MiB), 34 GB available, 107 GB free. Round 26's solves were on the CPU (`m3_dance_plan.py`).
- **Round 26's renders came first:** `skin_screen.gpu_guard` freed ComfyUI's models and waited three times during the
  probe (01:51–01:54, 01:55–01:59, 02:00–02:02), while `blender/dance.py --span rotation2` rendered.
- **ComfyUI** (`comfy_up.sh m5skin3`): up 01:05:50–02:03:46, **58 min** of the 1.5-hour box: 22 portraits (with the
  denoise tests and variants), 12 keys, 2 takes, 7 probe passes. Stopped: 34 GB available, GPU 291 MiB.
- **No Blender build:** the existing S2.2 build only. 109 GB free at the end.

### For `ai_changes`

- **FLUX.2 [dev], working portraits of four class dancers** (img2img from their own Blender render, described as cast):
  "dark brown skin" drew the three dark-skinned dancers one band lighter than their skin textures (face L* 35–46
  against 30–31); "deep dark brown skin" drew them at it. At denoise 0.7 it kept the frame's edge through the
  instructor (a hard vertical cut, or half of her); at 0.85 it drew her whole. One of lead4's three portraits had a
  second woman in it.
- **FLUX.2 [dev], S2.2's keys with those portraits as references (seeds 98–101):** drew lead4 (a Black woman leading a
  woman) as a man at 9 of 12 keys, mostly in lead5's striped shirt or as a Black man with an afro; put lead4's grey hair
  on follow4 (drawn as an older light-skinned woman, 3 keys) or at lead5's place; drew lead5's place as someone else (a
  woman, a grey-haired person or a white man) at 9 of 12 keys. It never drew the instructor (4 mid keys). It drew
  lead6 (an East Asian man) as a woman at all 4 mid keys. It drew the main couple's Lead (white, in his fifties) as a young Black man
  (seed 100, two keys) and as a man in his thirties (99, 101).
- **LTX-2.3 from the mixed keys (98's first and mid, 101's last; seed 102):** recast follow4 as a light-skinned young
  woman (565–573 with the mid key, 565–605 without); drew lead4 twice at 587–599 with the mid key; changed the Lead's
  age where the keys' Leads differ (around 581 with the mid key, by 533 without); didn't draw the instructor or lead6 as
  cast.
- **FLUX.2 [dev], masked per-person passes with each dancer's own portrait (the probe, seed 98, 0.7):** redrew lead4 as
  cast at the last key, with a sequined skirt she doesn't wear; left lead5 a white man; at the mid key, turned lead5's
  place into a person in pink and didn't draw the instructor.

### Open questions

1. **The portraits:** keep them as the class dancers' working references (like the Follow's s42), whatever route uses
   them next? The human should look at them for likeness; I can't check that beyond my own eye.
2. **References in the keyframe don't bind to places.** The next lever is to stop asking FLUX to bind: (a) the per-person
   pass with each dancer's own portrait, tried here once (it fixed one dancer of four; at 0.7 the key's person wins
   wherever the key already drew one). It might work at a higher denoise on a mask grown to cover where the key drew
   them, or from Blender's frame rather than the key. (b) Keys drawn without the class (masked out, Blender's class
   composited back), so LTX sees the class only through the guide. Or (c) the cameras' rule, so S2.2 doesn't hold a
   mixed-role couple close to camera. Which first, or is this the time to accept route (b) as it is for the class and
   hold only the recurring characters?
3. **The instructor is a recurring character but is half out of frame in S2.2 and out of frame in S6.3.** No key drew
   her from her portrait. Hold her in the shots where she is in frame and seen from the front (the cast's recurring
   shots), and let S2.2's edge be what LTX draws?
4. **The mid key:** it held follow4 and lead5 better and cost a cloned grey head (a key that draws a dancer away from
   Blender's head makes LTX draw both). Keep mid keys for shots where a recurring character enters mid-shot, with the
   key screened against Blender's heads?
5. **The Lead changes across mixed keys.** decisions 77's mixed pair carries the risk that the keys' main couple
   differs; here the two keys' Leads are 20 years apart. Screen the main couple at each key against the Lead's own
   reference? (The Lead has no reference in route (b); the Follow has two.)
6. **desc2's descriptions called four East Asian dancers white** (corrected here). Re-run production log 69's desc2
   93→92 take with the corrected descriptions, to see whether the instructor's and lead6's places hold?

