## M5 skin, lead4's follow-up (S2.2)

Decisions 74. Built by a subagent for the lead agent's review. On the existing S2.2 build (`renders/m5/skin/shots/S2.2/`;
no new Blender build). Script `scripts/m5/skin_screen.py` (new); config `config/m5_skin.json` `screen`; seeds
`m5_skin_screen` [86–93 the keys, 94 the takes]. Prompts and seeds verbatim in `log/prompts/m5_skin.md`, under
"Lead4's follow-up".

**Plainly:**
- **Neither a seed screen nor darker hair holds S2.2's lead4 by itself.** Across 20 seed runs and 40 keys, FLUX draws
  her as a man at 30 keys, one of them a white man. Her skin mostly holds; her sex doesn't. Twice lane 4 ends as a man
  leading a woman with her grey hair moved onto follow4, as the lead agent found on seed 84.
- **Darkening her hair in the source frames changes almost nothing FLUX draws.** At denoise 0.6 the keys come out
  within 1–3 grey levels of the unchanged arm on the same seed (on one of four, seed 87, a white man in her place
  became a Black man, still a man); the prompt's words and the seed decide. Darker hair in the prompt
  too (hairw) gives her a black bob where she is held, but holds her no more often.
- **Where she is held depends on the seed and the key:** seed 93 holds her at the first key in both arms, seed 92 at the
  last. Only one seed holds her at both keys (hairw 88), and its keys break the Follow's hold.
- **A pair of screened keys from two seeds holds her through a take:** seed 93's first key and seed 92's last.
  - desc2 93→92 **passes every check by eye**: lead4 a Black woman leading follow4 throughout, lead5 and follow4
    dark-skinned, the main couple's hold right (the hand check agrees), the skin check's flags her silver bob and lit
    faces. It is encoded.
  - hairw 93→92 holds lane 4 too, but two light-skinned dancers' places hold darker-skinned people, so I don't pass it.
- **The descriptions leak.** Two dancers in green shirts swap features. lead4's grey or black bob lands on the main Lead
  (twice), and the Lead, white in Blender, is redrawn as a Black man on 4 runs. lead5's place is drawn white at the first
  key on 7 of 20 runs. So screening every key for every described dancer, the main couple included, is what holds a
  shot, not the description alone.
- **S6.3's desc2 takes don't hold lane 4 either:** on 85 a young Black man leads a grey-haired woman at the end, the
  same swap; on 83 lead4 reads as an older man early on. Her skin holds in both.

### S6.3's desc2 takes, by eye (task 4)

Sheets: `review/m5_skin2_s63_lead4_s83.jpg`, `_s85.jpg` (every 8th frame, Blender | take, her Blender place boxed);
`review/m5_skin2_s63_lead4_crops.jpg` (her at full size, where the take put her).

- **Seed 85: lane 4's couple is lost at the end, as in S2.2's seed 84.** From about 1496, a young Black man in a green
  shirt stands where lead4 dances, and the woman he leads wears follow4's mauve top with lead4's grey hair. A man leads
  a woman where Blender has a woman leading a woman. Before that (1436–1472) lead4 is seen from behind in a green
  striped shirt with short white hair, her sex not readable.
- **Seed 83: lead4 reads as a man early on.** At 1436–1466 she is an older Black person with a short white afro and a
  green striped shirt (lead5's shirt), smiling, who reads more as a man than a woman by eye. At 1496 a grey-haired woman
  in green is in her place.
- So **desc2 doesn't hold lane 4's roles in S6.3 either**, on either pair. Her skin holds: she is Black throughout.

### The key screen (tasks 1–2)

- **The keys:** desc2's first (521) and last (625) keys, exactly as `skin_b.py` makes them (the Follow's two
  references, M4's keyframe prompt with every class dancer in view described, denoise 0.6), on seeds 86–93.
- **The hair arm:** the same, from source frames where lead4's hair is darkened in 2D (`review/m5_skin2_hair.jpg`).
  - Her hair: her whole-person ID region, less her skin with its holes filled (eyes, brows, lips), within 1.9 head
    radii of her head and above her chin, less the green shirt.
  - Its linear light scaled so its 90th percentile sits at L* 6, about lead5's black hair with its sheen: −1.78 stops at
    521 (L* p50/p90/p99 5.6/16.9/27.1 → 1.6/6.0/12.6), −1.52 at 625. Feathered 2 px; nothing else in the frame changes.
- **A third arm, hairw, added after the hair arm's first seed** (a deviation, logged):
  - The hair arm's seed-86 keys came out within 1–3 grey levels of 255 of desc2's (her hair averages 74 in both).
    The darkened source changes almost nothing FLUX draws at denoise 0.6; the prompt's "short dark grey hair" and the
    seed decide. (Of its four seeds, only 87's first key differs visibly: a young Black man where desc2 drew a white
    man.)
  - desc2's own rule is to describe what Blender shows. After a cast hair pass, her description would say black hair.
    So hairw is the hair arm's source with lead4 described with "short black hair in a bob" (`config/m5_skin.json`
    `screen.hairw_lead4`).
  - To fit the time box, the hair arm ran on 86–89 only. desc2 and hairw ran on all eight seeds; hairw's 90–93 were
    made after the first takes, to look for a pair that holds lead4 and the main couple's hold together.
- **Judged at the key:** the check v2 on each key against its Blender frame (`renders/m5/skin/screen/measure.json`),
  and by eye at full size: lead4's skin, sex and hair; follow4 and lead5; lane 4 still a woman leading a woman.

Sheets: `review/m5_skin2_keys_desc2.jpg`, `_hair.jpg`, `_hairw.jpg` (per seed, both keys beside Blender's frames,
the check's numbers at the key and the eye's verdict, which is also in `config/m5_skin.json` `screen.eye`).

**By eye, per key** (W = lead4 a Black woman, as cast; M = drawn as a man; Wh = drawn white):

| arm, seed | first key (521): lead4 | last key (625): lead4 | the others |
|---|---|---|---|
| desc2 86 | older Black person, grey hair, sex unclear | M (young); her grey hair on follow4 | lead5's place a white woman (first) |
| desc2 87 | **Wh + M** (grey beard) | M | the main Lead drawn as a Black man |
| desc2 88 | M (older, grey hair) | **W**, grey hair, leading | lead5's place a white man (first) |
| desc2 89 | M (older, white hair) | M; her grey hair on follow4 | |
| desc2 90 | M (young) | M | her grey bob on the main Lead, drawn as a white woman |
| desc2 91 | M (young) | M | lead5's place a white woman; the Lead redrawn |
| desc2 92 | M (young) | **W**, grey hair, leading | lead5 drawn as a woman with grey hair |
| desc2 93 | **W**, grey bob, leading | M (older) | none |
| hair 86 | as desc2 86 | as desc2 86 | as desc2 86 |
| hair 87 | M (young, short dark hair; desc2 drew a white man) | M | the Lead a Black man |
| hair 88 | as desc2 88 | **W** (as desc2 88) | as desc2 88 |
| hair 89 | as desc2 89 | as desc2 89 | |
| hairw 86 | M (young, short black hair) | M | lead5's place a white woman |
| hairw 87 | M | M | the Lead a Black man |
| **hairw 88** | **W, black bob, green striped shirt** | **W, black bob, leading** | lead5 and follow4 dark-skinned |
| hairw 89 | M | M | |
| hairw 90 | M (young) | M | her black bob on the main Lead |
| hairw 91 | M (young) | M | lead5's place a white woman; the Lead redrawn as a Black man |
| hairw 92 | M (young) | **W, black bob, leading follow4** | |
| hairw 93 | **W, black bob, leading** | M | |

- **lead4 is held at both keys on 1 seed run of 20:** hairw 88. Held at one key: desc2 88, 92 (last) and 93 (first);
  hairw 92 (last) and 93 (first); hair 88 (last, desc2's picture).
- **She is drawn as a man at 30 of the 40 keys,** one of them a white man (desc2 87). Her skin otherwise holds. Seed 93
  holds her at the first key in both desc2 and hairw, and seed 92 at the last: what holds her follows the seed more than
  the arm.
- **Lane 4 ends as a man leading a woman, with her grey hair moved to follow4,** on desc2 and hair 86 and 89: the
  same swap the lead agent found on seed 84.
- **follow4 is a Black woman at every key.** lead5 is held at most keys, but his place is drawn as a white person at the
  first key on 7 of the 20 seed runs (desc2 86, 88, 91; hair 86, 88, as desc2's; hairw 86, 91), and as a woman on 6.
- **The descriptions leak into the main couple:** the Lead (white in Blender) is redrawn on desc2 87, 90, 91, hair 87
  and hairw 87, 90, 91: as a Black man four times, as a white woman with lead4's grey bob once (desc2 90), and with
  her black bob once (hairw 90).
- **The check at the key** (`renders/m5/skin/screen/measure.json`):
  - It catches the whitening: lead5's place drawn white reads +2.9 to +3.9 stops (L* 8 → 41–58), and desc2 87's white
    man in lead4's place +2.62 with the order inverted.
  - It can't see a change of sex. Her grey or white hair still lands in her face region: desc2 93's held lead4 reads
    +2.51 for her grey bob.
- **The Follow's hold at the key** (judged after the takes showed it matters; `review/m5_skin2_keys_hold.jpg`): both
  arms forward to the joined hands, as Blender, on every seed but 88. Seed 88's keys bend her near arm with the hand at
  her shoulder (first) and put her far hand across her chest (last), in all three arms.

### The takes (task 3; seed 94, the 2015 setting, as M4's S2.2)

First the best key pair of each arm (`config/m5_skin.json` `screen.takes`): **hairw 88** (lead4 held at both keys),
**desc2 93** (her first key held, nobody drawn white) and **hair 88** (her last key held; desc2 88's picture). After
hairw 88's keys were found to break the Follow's hold, I added **a mixed pair in desc2 and in hairw: seed 93's first
key with seed 92's last.** Both hold lead4 and the hold at their key. Sheets `review/m5_skin2_take_<arm>_k<seeds>.jpg`;
frames of the mixed takes beside Blender `review/m5_skin2_take_frames_<arm>_k93-92.jpg`.

| take | the check (dark-skinned) | hand check | by eye |
|---|---|---|---|
| hairw k88 | lead5 lighter (+1.40 stops; lit, a dark-skinned man by eye) | **her hands 51%: runs 521–525, 613–625** | lead4 a Black woman with a black bob through the take; follow4 and lead5 dark-skinned. **The Follow's hold bent and crossed at the start and end, from the keys: real. Fails.** |
| desc2 k93 | lead4 lighter, drawn light; lead5 lighter (lit) | agrees | lead4 a woman seen from behind (521–553), then **an older Black man from 593**: lane 4 ends a man leading. Fails. |
| hair k88 | lead5 lighter, drawn light (white at the start) | her hands 63%: 521–526, 612–625 (real) | lead4 a man, then a woman; the Follow's hold broken. Fails. |
| hairw k93→92 | lead4 darker (her black bob over her face in profile; her face dark brown where seen) | agrees | lead4 a Black woman with a black bob leading follow4 through the take; lead5 and follow4 hold; the main couple the same people throughout. **But the instructor's place (577–585) and lead6's (593–609), light-skinned in Blender, hold darker-skinned people.** I can't tell from crops whether the take moved them or recast them. Not passed (decisions 50). |
| **desc2 k93→92** | lead4 lighter, drawn light (her silver bob over the face region while she is seen from behind); lead5 lighter (follow4 crossing him, and lit); lead3, the main Lead, lighter (lit) | **agrees** | **lead4 a Black woman with a silver bob, leading follow4 through the take** (together at 585 and 601); lead5 and follow4 hold; the main couple the same people throughout. **Passes by eye**, its flags hair and light. |

- **One take passes:** desc2 k93→92, encoded as `renders/m5/skin/shots/S2.2/b_screen_desc2_k93-92_s94_30fps.mp4` (the
  shot's draft audio) and `_half_speed.mp4`.
  - Her bob is silver, not Blender's dark grey, and she is seen from behind until 593: that is hair, not skin.
  - It rests on keys from two seeds. In this take nobody visibly morphs between them, but other shots may not be so
    lucky (open question 2).
- In hairw k88, desc2 k93 and hair k88, a light-skinned face is also flagged darker (the main Lead or lead6). Covered
  or moved; not looked at closely.

### Commands

```
.venv/bin/python -I scripts/m5/skin_screen.py hair                      # the darkened source frames, review/m5_skin2_hair.jpg
.venv/bin/python -I scripts/m5/skin_screen.py s63                       # S6.3's desc2 takes, by eye
bash scripts/m4/comfy_up.sh m5skin2
.venv/bin/python -I scripts/m5/skin_screen.py keys --arm desc2          # seeds 86-93, run alongside:
.venv/bin/python -I scripts/m5/skin_screen.py keys --arm hair           # stopped after seed 89
.venv/bin/python -I scripts/m5/skin_screen.py keys --arm hairw --seeds 86,87,88,89 ; ... --seeds 90,91,92,93
.venv/bin/python -I scripts/m5/skin_screen.py measure ; .venv/bin/python -I scripts/m5/skin_screen.py sheet
.venv/bin/python -I scripts/m5/skin_screen.py take --arm hairw --seed 88   # and desc2 93, hair 88
.venv/bin/python -I scripts/m5/skin_screen.py take --arm hairw --seed 93 --seed2 92   # and desc2
bash scripts/m4/comfy_down.sh
.venv/bin/python -I scripts/m5/skin_screen.py check --arm <arm> --seed <s> [--seed2 <s2>]
.venv/bin/python -I scripts/m5/skin_b.py encode --shots S2.2 --take renders/m5/skin/shots/S2.2/b_screen_desc2_k93-92_s94.mp4
bash scripts/manifest.sh
```

### The machine

- **Before:** GPU idle (291 MiB), 31 GB available, 114 GB free. Round 25's solves ran on the CPU; no other project, no
  music-deslop run.
- **Round 25's renders came first:** whenever a Blender process was on the GPU, my queue freed ComfyUI's models and
  waited between jobs (`skin_screen.gpu_guard`). It paused 11 times. Blender shows on the GPU only while it renders,
  not while it solves. A render that started in the middle of one of my jobs (about a minute, ComfyUI at about 30 GB)
  shared the card until that job ended; the guard never tripped, and the lowest available RAM was 25.3 GB.
- **ComfyUI** (`comfy_up.sh m5skin2`): up 23:39:55–00:45:54, **66 min** of the 1.5-hour box: 40 keys and 5 takes. To
  keep both arms on the same seeds at any cutoff, two or three clients ran at once and ComfyUI alternated their jobs.
  The hair client was stopped between jobs, after seed 89 (no seed-90 job was sent). Stopped: 34 GB available, GPU
  291 MiB.
- **No Blender build:** the existing S2.2 build only.

### For `ai_changes`

- **FLUX.2 [dev], desc2's keys of S2.2 on 8 more seeds (86–93):** drew lead4 (a Black woman with a grey bob, leading a
  woman) as a man at 12 of 16 keys, one of them a white man (87). On 2 seeds lane 4 became a man leading a woman, with lead4's
  grey hair put on follow4. lead5's place was drawn as a white person at 3 first keys. The main couple's Lead (white) was
  drawn as a Black man (87, 91) and as a white woman with lead4's grey bob (90). follow4 held at every key.
- **The same with lead4's hair darkened in the source frames (hair, 86–89):** the keys within 1–3 grey levels of desc2's
  on the same seed, except seed 87's first key, where a young Black man replaced desc2's white man.
- **With her hair darkened and described as black (hairw, 86–93):** she was held at both keys on seed 88 (a Black woman
  with a black bob), whose keys also bent and crossed the Follow's arms in the hold. She was held at one key on 92 and
  93, and drawn as a man at the rest. Her black bob was put on the main Lead (90); the Lead was drawn as a Black man (87,
  91).
- **LTX-2.3 from a mixed key pair (seed 93's first key, seed 92's last):** held lead4 as a woman leading follow4 through
  the take in both desc2 and hairw, the main couple unchanged; in hairw, two light-skinned dancers' places held
  darker-skinned people.
- **S6.3's desc2 takes (83, 85), looked at again:** lead4 drawn as an older man early on (83), and lane 4 a man leading a
  grey-haired woman at the end (85).

### Open questions

1. **Take the screened mixed pair as route (b)'s way to hold a shot's dancers?** That means screening each key on its
   own, for every described dancer and the main couple's hold, and pairing the best first key with the best last. It
   costs about 8 seeds × 2 keys a shot (10–20 GPU minutes), plus the eye on every key. It held S2.2 here; it is one take.
2. **Mixed pairs carry a risk:** the two keys' people differ, so LTX can morph anyone the keys draw differently. In
   desc2 93→92 no one visibly does. Should each mixed take get a morph check (Blender's correspondence, as the crowd
   research's identity measure), or the eye only?
3. **hairw 93→92's two darker-skinned people at light-skinned dancers' places** (the instructor, lead6): are they the
   take moving people, or a recast? A darkening is a skin change under decisions 50. Look at it in motion, or let it
   go with the hairw arm?
4. **The cast's hair pass** (decisions 70, question 11): darker hair in the render alone doesn't change what FLUX draws.
   With the description changed too (hairw), she is held no more often. Drop the hair pass for lead4? Or make it for
   the look (a black bob reads younger than Blender's grey, and her description would then say so)?
5. **The descriptions leak onto the main couple and the neighbours.** Shorter descriptions, or only the dancers nearest
   the camera described, might bind better. Test that, or accept the screen as the guard?
6. **Decisions 74's fallback, the cameras' rule** (a key mustn't see a dark-skinned dancer only from behind): S2.2's
   first key sees lead4 in profile from behind, and both keys that hold her are where her face shows (93 first, 92
   last). Apply it at M5's cameras anyway, as a second guard?
7. **S6.3's lead4** isn't held by desc2 on either seed pair (task 4). Screen S6.3's keys too, before the cameras?
