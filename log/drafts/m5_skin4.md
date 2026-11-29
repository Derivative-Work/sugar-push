## M5 skin, the screen with true descriptions (S2.2 and S6.3)

Decisions 78. Built by a subagent for the lead agent's review. On the existing S2.2 and S6.3 builds
(`renders/m5/skin/shots/<shot>/`; no Blender build). Script `scripts/m5/skin_screen3.py` (prepared by an earlier
subagent, which was cut off before any key; run here unchanged); config `config/m5_skin.json` `screen3` (`people_shot`,
`criteria`, and now `eye`, `pick`, `take_eye`); seeds `m5_skin_screen3` [103–110 the keys, 111 the takes]. Prompts and
seeds verbatim in `log/prompts/m5_skin.md`, under "The screen with true descriptions".

**Plainly:**
- **With the corrected descriptions, screening still can't hold lane 4 in either shot.** Across both shots, lead4 (a
  Black woman with a grey bob who leads a woman) is held at **1 of 32 keys**: S2.2's first key on seed 106. She is
  drawn as a man at 23 of 32. At four of S2.2's first keys she is a light-skinned woman. At S6.3's last key on 107
  she is a woman but stands opposite a man.
- **No passing pair in either shot.**
  - S2.2: one first key holds every criterion (106). No last key holds lead4: she is a man at 7 of 8, and her sex
    can't be read at the eighth.
  - S6.3: no key holds every criterion, and lead4 is held at none.
- **The best pairs' takes fail by eye, as their keys predicted.** The hand check agrees on both, 100 %.
  - **S2.2, 106→106:** lead4 leads follow4 as cast until about 581. By 585 she is a young Black man, wearing her
    grey hair until about 601, so lane 4 ends as a man leading a woman (decisions 44). lead6's place at the edge is a
    young woman in a white T-shirt and shorts.
  - **S6.3, 110→109:** lead4's place is a Black man from start to end, so lane 4 is a man leading a woman
    throughout. lead5's place is an older woman at the start.
  - The main couples hold in both: the Follow, and S2.2's Lead and S6.3's Lead and his swap.
- **The East Asian correction shows little here.**
  - The instructor is out of view at all four keys. follow6 and lead6 are too small to be described.
  - follow5 is described at S2.2's first key, where she is hidden behind the Lead (131 px of skin), and at S6.3's
    last key.
  - At S6.3's last key she is held at 4 of 8. She is drawn as a Black woman at two keys (104, 106) and as a Black
    man at one (107).
  - At three keys (103, 104, 106) lead4's look (grey hair, a green top) is at her place. lead4's text names follow5
    as her partner.
- **A dancer who is described but hidden seems to move her description onto someone visible.**
  - At S2.2's first key (follow5 described, hidden), 6 of 8 seeds draw a light-skinned older woman with a grey or
    fair bob at lead4's or lead5's place. A seventh (104) puts her at the main Lead's.
  - At the last key (follow5 not described), 1 of 8 does, at lead5's place (110).
  - So the light-skinned lead4 keys likely come from this, not from lead4's own text, which says dark brown skin. It
    is one screen and a hypothesis (question 2).
- **The class descriptions still recast S2.2's main Lead:** he is held at only 6 of 16 keys.
  - He is drawn as lead4 (an older woman with a grey bob) at 3 keys, as a Black woman at 2, as a young person at 2,
    and as a younger, light-brown-skinned man at 3.
  - At 108's last key the Follow herself is replaced.
  - In S6.3, where the class is small at the left, the main couple holds at 30 of 32 judgements.
- **The cost:** 34 GPU minutes for 32 keys and two takes (about 56 s a key, 33–41 s a take), plus the eye on 32 keys
  and two takes.

### S6.3's per-shot roles (`screen3.people_shot`, chosen because v3's text has S2.2's couples)

v3's `people` text describes S2.2's lane 4: lead4 "leads her partner, the dark-skinned woman in the mauve top", and
follow4 is "dancing with the woman in the dark green shirt".
- **S6.3 comes after rotation 1**, when the follows move one lane toward −Y. In S6.3 lead4 leads follow5, and follow4
  dances with lead3 (Partner 1, here in the class).
- **Blender's frames show it** (checked before the keys):
  - at 1436 lead3, in the black suit, turns follow4 under his raised arm;
  - at 1516 lead4's hand is joined with follow5's.
- So S6.3's keys use the per-shot texts below. Every other dancer keeps v3's text.

| dancer | S6.3's text (verbatim) |
|---|---|
| lead4 | a Black woman of about fifty-five with dark brown skin and short dark grey hair in a bob, in a dark green shirt, who leads her partner, the East Asian woman with short hair |
| follow5 | an East Asian woman in her forties with short hair, dancing with the Black woman in the dark green shirt |
| follow4 | a Black woman of about forty with dark brown skin and dark hair in a ponytail, in a mauve top, dancing with the man in the black suit |
| lead3 | a slim man in his fifties with short dark curly hair, in a black suit, a white shirt and a dark tie |

- lead3 is described as he is cast (M4's Lead 1 text), without his partner, who is out of view at the last key.
  follow4's text names him at the first.
- At S6.3's first key lead4's text names follow5, but follow5 is out of view there (under 120 px), so she isn't
  described there.

### The keys

Sheets:
- `review/m5_skin4_keys_S2.2.jpg` and `_S6.3.jpg`: each seed's two keys beside Blender's frames, with the eye per
  criterion and the check at the key.
- `review/m5_skin4_crops_<shot>_<first|last>.jpg`: each criterion's person, Blender (lifted ×3) beside the 8 seeds.

Keys in `assets/gen/m5/skin/screen3/`.

- **desc2's keys exactly as `skin_b.py` makes them:**
  - M4's keyframe prompt at the shot's year, and the Follow's two references;
  - img2img at 0.6 from Blender's final frame;
  - S6.3's last key with the 2025 lead swap;
  - every class dancer in view (bones at least 120 px tall) described by people v3, with S6.3's per-shot texts.
- **First and last keys of both shots on seeds 103–110,** seed by seed, so the two shots were always at equal seeds.
- **The eye:** every key looked at full size, each criterion's person cut around the head and scaled to a 48–56 px
  head radius, Blender lifted ×3 beside it.
  - The criteria are skin, sex and role, with the East Asian dancers East Asian.
  - lead3 in S6.3 is also judged as Partner 1. The Follow is judged against her references.
  - The Lead's age and identity are judged against Blender's. At S6.3's last key the Lead is the swapped man.
  - Each verdict is "ok" or what is wrong (`screen3.eye`). Notes on an "ok" are in `_notes`.
  - A dancer Blender shows but the key doesn't draw is not held. One hidden in both is ok. Where lead4 and lead5
    overlap at S6.3's left edge, the one person drawn there is judged for both.

**How many of the 8 keys hold each criterion** (`renders/m5/skin/screen3/tally.json`):

| shot, key | lead4 | follow4 | lead5 | follow5 | follow0 | lead3 | Follow | Lead | **all** |
|---|---|---|---|---|---|---|---|---|---|
| S2.2 first (521) | 1 | 8 | 3 | 8 (hidden) | – | – | 7 | 4 | **1** (106) |
| S2.2 last (625) | **0** | 6 | 4 | – | – | – | 7 | 2 | **0** |
| S6.3 first (1436) | **0** | 7 | 2 | – | 7 | 1 | 7 | 7 | **0** |
| S6.3 last (1516) | **0** | – | 4 | 4 | 6 | 1 | 8 | 8 | **0** |

**What failed, per seed** (W = lead4 held as cast; M = she is drawn as a man; the other failures after the semicolon):

| seed | S2.2 first | S2.2 last | S6.3 first | S6.3 last |
|---|---|---|---|---|
| 103 | a white woman with a brown-grey bob; lead5 an older Black woman; the Lead younger, light-brown | M (older); her grey hair on follow4; the Lead | M (older); lead5 a grey-haired light-skinned man; lead3 not drawn; the Lead a Black man | M (in lead5's shirt); follow5 lead4's grey bob and green, joined to the man; lead3 drawn darker |
| 104 | M (young); **the Lead drawn as a white woman with a grey bob** | M (young); her grey bob on the Lead | M (young); lead5 an older Black woman; lead3 younger; the Follow in follow4's ponytail; *a slight figure in a pink dress far back reads young, possibly a child* | M; **follow5 drawn as a Black woman**; lead3 not drawn |
| 105 | a light-skinned (East Asian-looking) woman with a grey bob | M (young); lead5 an older Black woman | drawn lighter (a woman with light-brown skin); *follow4 drawn as a girl or very young woman*; lead3 not drawn | a young dark-skinned person with an afro, sex unclear; lead5 the same; follow0's place an older white man; lead3 a young East Asian-looking man |
| 106 | **W, all held** | M (young) only | M (young); lead5 an older light-skinned woman; lead3 younger | **a white man** (lead4 and lead5); **follow5 drawn as a Black woman**; lead3 drawn as a Black man |
| 107 | M (older); lead5 a white woman | M (young); her grey hair on follow4; lead5 an older woman; the Lead a young person who reads as a woman | M; lead5 an older Black woman; lead3 drawn as a Black man | a Black woman with a grey bob, **opposite a man**; **follow5 drawn as a Black man**; lead5 not drawn; lead3 about 20 |
| 108 | M (young, curls); lead5 a light-skinned woman with a grey bob; the Follow younger | M (young); lead5 not drawn; **the Follow replaced, the Lead drawn as lead4** | M (white hair); lead5 a woman with a black bob; lead3 drawn as a Black man | M; lead3 an older East Asian-looking man |
| 109 | a white woman with a grey bob; lead5 not at his place; the Lead a Black woman | sex not readable (an older Black person with white hair); the Lead a Black woman in mauve | M (grey hair); follow0 a light-skinned woman; lead3 not drawn (a person with an afro from behind) | M (grey hair, leading follow5) only |
| 110 | a white woman with a grey bob; lead5 sex not readable; the Lead light-brown, in a short-sleeved top | M; lead5 an older light-skinned woman; the Lead a young Black person | M (bald); lead5 an older Black woman | M at her place (a man in a suit); lead5's place her grey bob from behind; follow0's place lighter; lead3 drawn as a Black man |

- **lead4 across both shots:** held 1 of 32; a man at 23 of 32 (S2.2 10 of 16, S6.3 13 of 16, one of them a white man);
  a light-skinned woman at 5 (S2.2's first keys 103, 105, 109, 110; S6.3's first on 105); sex not readable at 2; a
  woman in the wrong role at 1. Production log 69's desc2 screen had her a man at 30 of 40 S2.2 keys. The corrected
  descriptions haven't changed this.
- **follow4 is held at every key where she is seen,** but twice lead4's grey hair moves onto her (S2.2 last 103, 107),
  and at S6.3's first key on 105 she is drawn as a girl or very young woman.
- **The main couple:**
  - S2.2's Lead is held at 6 of 16 keys. The class's descriptions land on him at 7: lead4's grey bob at 3 (104 both
    keys, 108 last), a Black woman at 2 (109 both), a young person at 2 (107 last, 110 last). At 3 more (103 both,
    110 first) he is a younger, light-brown-skinned man.
  - S2.2's Follow is held at 14 of 16 keys: younger and rounder-faced at 108's first, replaced at 108's last.
  - S6.3's main couple holds at 30 of 32 judgements: the Lead is a Black man at 103's first key, and the Follow has
    follow4's ponytail at 104's first.
- **lead3 (Partner 1) in S6.3 is held at 2 of 16 keys** (110 first, 109 last). He is drawn as a Black man at 4, darker
  (light-brown) at 1, younger or as someone else at 6, and not drawn at 3.
- **Guardrails:** two unused keys show young-reading people.
  - S6.3's first key on 104: a slight figure in a pink dress far back reads as possibly a child.
  - S6.3's first key on 105: follow4 is drawn as a girl or very young woman.
  - Neither key was used. The eye caught both, and no check would.

**The check at the key** (`renders/m5/skin/screen3/measure.json`; the drawn-light bar is 1.75 stops and 14 L*):
- **It catches most of the whitening at lead4's place:** S2.2's first keys 103 (+2.80 stops, L* 10.5→46.8) and 105
  (+3.68, →58.1), and 109 (+2.19). It misses 110 (+1.40, +13.8 L*, just under the bar).
- It also catches lead5's light-skinned woman at 108 (+2.46), and S6.3's white man at 106's last key (+2.27).
- **It flags the one held key:** S2.2's first key on 106, lead4 at +2.00 stops (L* 10.5→30.3). This is her grey bob
  over Blender's face region, where Blender sees her from behind in profile. Her face is dark brown, as follow4's in
  the same key (noted in `eye.S2.2.first_s106._check`), as production log 69 found for seed 93.
- **It can't see a change of sex or role** (23 keys).
- **It doesn't separate a white person drawn as Black from one covered or seen from behind.** lead3 reads 1.7–3.4
  stops darker at 7 of 16 S6.3 keys.
  - By eye, 4 of those are a Black man (107 and 108 first, 106 and 110 last).
  - The other 3 are the Follow's hair over his place, someone seen from behind, or a smaller man further back.
- **follow0 is flagged drawn light at 5 S6.3 keys.** She is far back (21–26 px head radius).
  - By eye she is a young dark-skinned person at 3 of them (104 and 107 first, 104 last).
  - At 105's last an older white man stands at her place.
  - At 110's last the person there, seen from behind, reads lighter. I first passed this one and revised it after
    the check.

### The pairs and the takes (seed 111; S2.2 the 2015 setting, S6.3 the 2025 one)

`screen3.pick`:
- **S2.2: 106's first and 106's last.**
  - First 106 is the only first key that holds every criterion.
  - No last key holds lead4. Last 106 fails only lead4 (a young Black man).
  - Its Lead is the same man as first 106's, so the pair is one seed.
- **S6.3: 110's first and 109's last.** No key of either kind holds lead4.
  - First 110 fails only lead4 (a bald Black man) and lead5 (an older Black woman). It is the one first key that
    holds lead3.
  - Last 109 fails only lead4: an older Black man with grey hair leading follow5.
  - The Lead swap at the last key is by design. lead3, follow0, and the people at lead4's and lead5's places look
    alike across the pair.

Sheets:
- `review/m5_skin4_take_S2.2_k106.jpg` and `review/m5_skin4_take_S6.3_k110-109.jpg`: the skin check's sheet, every
  dark-skinned dancer, Blender | take.
- Takes: `renders/m5/skin/shots/S2.2/b_screen3_k106_s111.mp4` and `renders/m5/skin/shots/S6.3/b_screen3_k110-109_s111.mp4`.
- The eye's verdicts are in `screen3.take_eye`.

| take | skin check | hand check | by eye | verdict |
|---|---|---|---|---|
| **S2.2 106→106** | 7 faces; **lead4** lighter, drawn light (+2.22 stops, L* 10.8→39.1, run 7 of 10: her grey bob over Blender's face region, 521–553); **lead5** lighter, drawn light (+0.68 median, run 6 of 22; +2.46 at 605, where follow5's grey head turns under his arm) | agrees; hands her 100 %, lead 100 %; facing 100 % | **lead4 leads follow4 as cast (a Black woman with a grey bob) to about 581. By 585 she is a young Black man, with her grey hair until about 601, then short black hair: lane 4 ends a man leading a woman.** follow4 holds. lead5 a Black man until about 593; from 605 his place, seen from behind, is an older grey-haired man in a pale checked shirt (skin not readable). follow5 holds (605–625). **lead6's place at the right edge is a young light-skinned woman with short curly hair in a white T-shirt and black shorts, and the instructor's (unnamed there) a young man in white**: adults, not children, but lead6 (an East Asian man in his sixties) is recast, as in production log 69's takes. The Follow and the Lead hold throughout. | **fails** (decisions 44; lead6 recast) |
| **S6.3 110→109** | 5 faces; **lead3** darker (−1.86 stops, L* 39.8→19.4, run 8 of 12, 1472–1500: the take turns his head away where Blender faces the camera, so his dark curly hair fills the face region; his profile is light-skinned); **follow4** drawn light (one sample, 1452, where the Follow's hair covers her) | agrees; hands her 100 %, lead 100 %; facing 100 % | **lead4's place is a bald Black man in the green striped shirt from 1436 to 1516, leading the grey-haired woman at follow5's place: lane 4 is a man leading a woman throughout.** lead5's place is an older Black woman with white hair at 1436–1446, then in shadow at the edge. follow4 (with lead3), lead3 (a white man in his fifties), follow0 and follow5 (a light-skinned older woman with a grey bob; her ethnicity not readable) hold. The Follow holds; the Lead is the grey-suited man to about 1506, then the swapped fair-haired man, as the 2025 setting asks. No cloned faces or fused hands seen. | **fails** (decisions 44; lead5) |

- **Neither take passes.** Both fail on the woman who leads, which their keys already showed.
- **S2.2's take adds a mid-shot change of person:** LTX turns lead4 from the first key's woman into the last key's man
  over about 20 frames.
- Nothing is encoded.

### Commands

```
nvidia-smi ; free -g ; df -h ~
bash scripts/m4/comfy_up.sh m5skin4
.venv/bin/python -I scripts/m5/skin_screen3.py keys                    # 32 keys, seeds 103-110, both shots
.venv/bin/python -I scripts/m5/skin_screen3.py measure
# the eye, into config/m5_skin.json screen3.eye and screen3.pick
.venv/bin/python -I scripts/m5/skin_screen3.py tally
.venv/bin/python -I scripts/m5/skin_screen3.py take --shot S2.2 --first 106 --last 106
.venv/bin/python -I scripts/m5/skin_screen3.py take --shot S6.3 --first 110 --last 109
.venv/bin/python -I scripts/m5/skin_screen3.py crops ; .venv/bin/python -I scripts/m5/skin_screen3.py sheet
bash scripts/m4/comfy_down.sh
.venv/bin/python -I scripts/m5/skin_screen3.py check --shot S2.2 --first 106 --last 106
.venv/bin/python -I scripts/m5/skin_screen3.py check --shot S6.3 --first 110 --last 109
# the eye on the takes, into screen3.take_eye
bash scripts/manifest.sh
```

The eye's zoomed crops and take frame sheets were scratch, made outside the repo and not kept. Every verdict rests on
the keys and takes above, and on the review sheets.

### The machine

- **Before:** GPU idle (291 MiB), 35 GB available, 107 GB free. The rig agent's round 26 was on the CPU
  (`blender/dance_post.py`); no other project and no music-deslop run.
- **Round 26's renders came first.** `skin_screen.gpu_guard` freed ComfyUI's models and waited twice during the keys
  (02:24:19–02:24:49 and 02:25:49–02:26:19), while a Blender render was on the GPU.
- **ComfyUI** (`comfy_up.sh m5skin4`): up 02:18:31–02:52:26, **34 min** of the 1.5-hour box.
  - The keys took 02:18:40–02:49:30, at 55–60 s each.
  - The takes took 41 s (S2.2) and 33 s (S6.3).
  - ComfyUI peaked at about 31 GB of VRAM. The lowest available RAM was 27.5 GB; the guard never tripped.
  - `renders/m4/logs/mem_m5skin4.log` opens with 26 s (02:14:58–02:15:24) from the previous agent's aborted start,
    with no job.
- **Stopped:** 34 GB available, GPU 291 MiB. The checks ran after it, on the CPU (the hand check's estimator is
  onnxruntime on the CPU).
- **No Blender build.** 103 GB free at the end.

### For `ai_changes`

- **FLUX.2 [dev], desc2's keys with the corrected descriptions (people v3; S6.3's partners after rotation 1), S2.2
  and S6.3, seeds 103–110:**
  - It drew lead4 (a Black woman of about 55 with a grey bob, who leads a woman) as a man at 23 of 32 keys, one of
    them a white man (S6.3 last, 106).
  - At S2.2's first key it drew her as a light-skinned woman with a grey or brown-grey bob on 4 seeds (103, 105,
    109, 110). At S6.3's first key on 105 it drew her with light-brown skin.
  - It moved her grey hair onto follow4 (S2.2 last, 103 and 107), onto the main Lead (S2.2, 104 both keys), and
    onto follow5's place (S6.3 last, 103).
  - It drew lead5's place (a Black man in his forties) as a woman at 11 of 32 keys. Four of them were light-skinned
    (S2.2 first 107 and 108, S2.2 last 110, S6.3 first 106), and a fifth light-to-medium (S6.3 first 108). It also drew
    his place as a light-skinned man at 2 keys (S6.3 first 103, last 106).
  - It drew follow5 (an East Asian woman) as a Black woman (S6.3 last, 104 and 106) and as a Black man (107).
  - It drew lead3 (a white man in his fifties, in a black suit) as a Black man at 4 S6.3 keys, light-brown at 1, and
    younger or as someone else at 6.
  - It drew follow0's place (a young Black woman, far back) as an older white man (S6.3 last, 105) and lighter (110).
  - It drew S2.2's main Lead (a white man in his fifties) as an older white woman with a grey bob (104 first), with
    a grey bob (104 last), as a Black woman with a grey bob holding the Follow's hand (108 last), as a Black woman
    (109, both keys), and as a younger light-brown-skinned man (103, 110).
  - It replaced the Follow with a woman with short dark curls (S2.2 last, 108), and gave her follow4's ponytail (S6.3
    first, 104).
  - It drew a slight, young-reading figure in a pink dress far back (S6.3 first, 104), and follow4 as a girl or very
    young woman (S6.3 first, 105). Neither key was used.
- **LTX-2.3, S2.2 from 106's two keys (seed 111):**
  - It turned lead4 from a Black woman with a grey bob into a young Black man between about 581 and 605, leading
    follow4 to the end.
  - It drew lead6's place (an East Asian man in his sixties) as a young light-skinned woman in a white T-shirt and
    shorts, and the instructor's place as a young man in white.
  - From about 605 it drew lead5's place as an older grey-haired man in a pale checked shirt.
- **LTX-2.3, S6.3 from 110's first key and 109's last (seed 111):**
  - It kept the keys' Black man at lead4's place throughout, leading the grey-haired woman at follow5's.
  - It kept an older Black woman at lead5's place at the start.
  - It turned lead3's head away from the camera where Blender faces it (1472–1504).

### Open questions

1. **Screening doesn't hold a woman who leads.** lead4 is held at 1 of 32 keys with the true descriptions, after 10 of
   40 (production log 69) and 3 of 12 (production log 70). Is the screen done as a lever for mixed-role couples, and
   is it decisions 78's levers (a) and (b) next? (a) is the per-person pass from Blender's frame; (b) is Blender's
   class composited back.
2. **A hidden dancer's description moves to a visible place.** At S2.2's first key follow5 is described (her bones
   are 352 px tall) but almost hidden (131 px of skin). A light-skinned grey-bobbed woman appears at lead4's or lead5's
   place on 6 of 8 seeds, against 1 of 8 at the last key, where follow5 isn't described. Should desc name only dancers
   whose face the ID pass sees (say, 40 px of face skin, as the check's bar), not those whose bones are in view?
3. **The partner clause may be the swap's handle.** lead4's text names her partner ("who leads her partner, the
   East Asian woman with short hair"), and at S6.3's last key FLUX put lead4's look at follow5's place on 3 seeds.
   Try lead4 without the partner clause, or the couple described as one ("two women dancing, the older one leading")?
4. **S2.2's main Lead is recast by the class's descriptions at 10 of 16 keys.** The Follow has two references; the
   Lead has none in route (b). Is the Lead's reference (decisions 78, question 5) needed before any class shot, or
   shorter class descriptions (production log 69, question 5)?
5. **The edge of S2.2 again holds young people in white T-shirts** at lead6's and the instructor's places in the
   take. Production log 69's takes did the same. Neither dancer is in view at either key, so LTX invents them. Is
   lead6 judged as a recast (as here and in decisions 77) or, like the instructor at that edge, as unnamed?
6. **Young-reading figures in two unused keys** (S6.3 first, 104 and 105). The prompt says "no children", and the eye
   caught them; no check would. Is the eye enough for this guardrail in production, or does route (b) need an age
   screen on keys and takes?
7. **The check's lead3 "darker" in S6.3's take is hair:** LTX turns his head away where Blender faces the camera. Is a
   class dancer's facing a criterion, or only the main couple's (the hand check's)?
