## M5 skin, decisions 81's step 4 on S2.2: take seeds screened, then lead5's pass

Decisions 81. Built by a subagent for the lead agent's review. On lever (a)'s best S2.2 pair (production log 73's take 2:
first `k106` as it is, last `k106_d75_lead-crop_s112`), with no Blender build.
- **Script:** `scripts/m5/skin_pp.py`, with `take --seed`, `check --seed` and a new `person` job (one dancer's crop
  pass on any key of a pair; its mask built on that key).
- **Config:** `config/m5_skin.json` `pp5` (`who.lead5`, `eye`, `take_eye`, `pick.S2.2.takes6`).
- **Seeds:** `m5_skin_takes` [115, 116, 117], and `m5_skin_pp` [112, 113] for lead5's passes.
- **Prompts and seeds** are verbatim in `log/prompts/m5_skin.md`, under "Lever (a)'s pair, take seeds screened".

**Plainly:**
- **No take passes on every dancer.** Five takes; each fails on lead5, on follow5, or on both. lead4, follow4, the
  Follow and the Lead hold in all five, and the hand check agrees on all five (100 %).
- **The two failures follow the take seed more than the keys:**
  - **LTX lightens lead5** (a Black man in his forties) as his face turns into the light at 541–573: younger, without
    his glasses, medium brown. Seeds 114 and 115 do this on the original pair, and seeds 115, 116 and 117 on the
    lead5-passed pairs.
  - **LTX recasts follow5** (a light-skinned older woman with a grey bob in the keys) as a dark-skinned woman in a
    mauve top with a bun at 601–621, a double of follow4. Seed 116 does this on both pairs, and 117 too.
  - **Only seed 116 on the original pair holds lead5**, as an adult dark-skinned man with stubble. It loses follow5.
- **Lead5's crop pass doesn't help.**
  - At pass seed 112 it drew him as a young man in a navy shirt (first key), and as a light-skinned woman at the last
    key, where Blender sees the back of his head.
  - At 113 it drew him as cast at the first key, but lit (+1.17 stops at the key, against +0.19 without the pass). At
    the last key he turned his lit face to the camera, and the check reads that key drawn light (+2.98).
  - Takes from those keys lighten him more, not less: 117 at +2.05 median; the corrected pair at +2.17 (115) and
    +1.08 (116).
- **What it says about route (b)'s step 4:**
  - A class shot with seven described dancers can fail on a different dancer at each take seed.
  - Three seeds didn't find a pass here. Screening more seeds is cheap: about 40 s of GPU and 1 min of CPU checks a
    take.
  - A per-dancer pass on a dancer Blender sees from behind can't hold him (question 12).
- **The cost:** 15.3 GPU minutes of the 75-minute box: 5 takes (30–48 s each) and 4 passes (42–55 s each). The eye on
  every dancer in each take, and the checks, ran on the CPU.

### The takes (`pp5.take_eye`; sheets `review/m5_skin6_take_S2.2_<keys>.jpg`)

Judged as production log 73's takes:
- the skin check and the hand check;
- the eye on every dancer in view, the edge included, at every 12th frame and on crops at 4-frame steps where something
  changed;
- anyone who could read as a child.

Keys:
- **orig:** first `k106` as it is; last `k106` with lead4's crop pass (0.75, "lead", seed 112).
- **l5 both:** lead5's crop pass (seed 113) on both keys.
- **l5 first:** lead5's pass (seed 113) on the first key only.

| take | keys | skin check | hand | lead5 | follow5 | verdict |
|---|---|---|---|---|---|---|
| 114 (production log 73's take 2, for reference) | orig | lead5 drawn light +2.06 | agrees | young (reads close to a teen), lighter, 541–573 | ok | fails (lead5) |
| **115** | orig | lead4 (her bob), **lead5 drawn light** (+1.16 median, +2.1 to +2.2 at 549–573, run 8), the instructor (unnamed) | agrees | **fails**: about 25, without glasses, medium brown, 541–573 | ok (grey bob, light-skinned) | **fails** (lead5) |
| **116** | orig | lead4 (her bob), follow4 (lit), lead5 lighter (+0.11 median, +1.1 to +1.6 at 553–573, under the bar), lead3 (his hair as his head turns away), lead6 darker (follow5's recast in his face region) | agrees | ok on skin, sex and age (an adult with stubble, dark brown under the light); glasses lost at 541 | **fails**: a dark-skinned woman with a bun in mauve at 601–621 | **fails** (follow5) |
| **117** | l5 both | lead4, **lead5 drawn light** (+2.05, run 14, from 521), follow4 (lit), the instructor | agrees | **fails**: young, light-medium brown from 541; light at 605–625 too | **fails**, as 116 | **fails** (both) |
| **115 again** | l5 first | lead4, **lead5 drawn light** (+2.17, run 12), the instructor | agrees | **fails**: young and lighter, 545–573 | ok | **fails** (lead5) |
| **116 again** | l5 first | lead4, **lead5 drawn light** (+1.08 median, +2.0 to +2.4 at 553–573), follow4, lead3, lead6 | agrees | **fails**: lighter than in 116's first take | **fails**, as 116 | **fails** (both) |

- **Holding in every take:**
  - lead4 is a Black woman with a grey bob leading follow4. Her shirt goes from the first key's bright green to the
    last key's dark olive button-up over the take.
  - follow4 (braids, mauve), the Follow, and the Lead (the same man, curly greying hair) are the same people
    throughout.
- **The edge:** lead6's and the instructor's places are young adults in white tops, adult builds (one bearded); they
  are unnamed at this edge (decisions 80). No one reads as a child in any of the five.
- **The check's other flags, looked at:**
  - lead4's are her grey bob over Blender's face region at 521–553, as in every take that holds her.
  - follow4's are light (+0.7 to +1.2), with her face lit at 521–537 and 581–597.
  - lead3's (the main Lead) are his hair, where his head turns further from the camera than Blender's.
- **lead5 changes person between the keys in every take.** The first key has a man with glasses and dark hair in a
  green check; the last key has a grey-haired man in pale stripes. LTX makes the change at 577–601, behind follow4.
  Screen3 judged both keys' lead5 ok on skin, sex and role. The change is the pair's, not the seed's (question 11).

### Lead5's pass (`person`; `pp5.eye`)

- **The method is decisions 81's crop arm:**
  - his mask built on each key (his ID region united with the Mask R-CNN instance at his place, which covered 75 % and
    66 % of his grown region);
  - a crop upscaled to about 1 MP, at 0.75;
  - his portrait (`refs/lead5_s95_dk.png`) as the only reference;
  - a prompt naming him alone: "a Black man in his forties with deep dark brown skin and short black hair, in a dark
    green striped shirt".
  - Nothing changed outside the masks (0 grey levels at every pass).
- **The check at the key:** `renders/m5/skin/pp/keycheck/keys.json`.

| key | pass seed 112 | pass seed 113 |
|---|---|---|
| first (521; his head radius 32 px, in profile) | a dark-skinned man of about 25 facing the camera, in a navy patterned shirt | **as cast**: a man in his forties, short black hair, green stripes, in profile, holding his partner's hand; the check +1.17 (L* 7.8 → 18.2; the key without the pass +0.19) |
| last (625; Blender sees the back of his head) | **erased**: a light-skinned woman with auburn hair in a floral top at his place | a dark-skinned man of about 30–35 with glasses in a beige shirt, looking over his shoulder; the check **+2.98, drawn light** (L* 8.1 → 39.0: his lit face where Blender's face region is the back of his head) |

- **A deviation:** seed 113 was run after 112 failed at both keys. It is m5_skin_pp's second pass seed, which the crop
  arm hadn't used.
- **Take 117** used both 113 passes. I measured the keys only after that take. The check at the key would have shown the
  last key drawn light and kept it out.
- **So I ran a corrected pair** (a second deviation): 113's pass on the first key only, the last key as before (lead5
  +0.22 there). It ran on seeds 115 and 116 again, so only the first key differs from those seeds' first takes.

### Commands

```
nvidia-smi ; free -g ; df -h ~
bash scripts/m4/comfy_up.sh m5skin6
.venv/bin/python -I scripts/m5/skin_pp.py take --shot S2.2 --first k106 --last k106_d75_lead-crop_s112 --seed 115   # and 116
.venv/bin/python -I scripts/m5/skin_pp.py check --shot S2.2 --first k106 --last k106_d75_lead-crop_s112 --seed 115  # and 116
.venv/bin/python -I scripts/m5/skin_pp.py person --shot S2.2 --which first --base k106 --who lead5                   # pass seed 112
.venv/bin/python -I scripts/m5/skin_pp.py person --shot S2.2 --which last --base k106_d75_lead-crop_s112 --who lead5
.venv/bin/python -I scripts/m5/skin_pp.py person ... --seeds 113                                                     # both keys again
.venv/bin/python -I scripts/m5/skin_pp.py take --shot S2.2 --first "k106+lead5_d75_s113" --last "k106_d75_lead-crop_s112+lead5_d75_s113" --seed 117
.venv/bin/python -I scripts/m5/skin_pp.py take --shot S2.2 --first "k106+lead5_d75_s113" --last k106_d75_lead-crop_s112 --seed 115   # and 116
bash scripts/m4/comfy_down.sh
.venv/bin/python -I scripts/m5/skin_pp.py check ... --seed 117 ; ... check (the corrected pair) --seed 115 ; --seed 116
# the check at the keys (crowd_take.skincheck on each key) -> renders/m5/skin/pp/keycheck/
# the eye, into config/m5_skin.json pp5.eye, take_eye, pick
bash scripts/manifest.sh
```

The eye's crops and contact sheets were scratch, outside the repo, and not kept.

### The machine

- **Before:** GPU idle (291 MiB), 35 GB available, 94 GB free. Rig round 28 ran on the CPU; no other project, no
  music-deslop run.
- **No Blender render reached the GPU in the box,** so `gpu_guard` never waited.
- **ComfyUI** (`comfy_up.sh m5skin6`): up 05:19:15–05:34:31, **15.3 min** of the 75-minute box.
  - The lowest available RAM was 23.8 GB; the memory guard never tripped.
  - Stopped: 31 GB available, GPU 291 MiB.
- **No Blender build.** 94 GB free at the end.

### For `ai_changes`

- **LTX-2.3, S2.2 from lever (a)'s best pair:**
  - Seed 115 drew lead5 (a Black man in his forties) as a younger, lighter man without his glasses at 541–573.
  - Seed 116 drew follow5 (a light-skinned East Asian woman, an older woman with a grey bob in the keys) as a
    dark-skinned woman in a mauve top with a bun at 601–621, a double of follow4.
  - Both kept lead4 a woman leading follow4.
- **FLUX.2 [dev], lead5's crop pass with his portrait:**
  - Pass seed 112 drew a man of about 25 in a navy patterned shirt at the first key, and a light-skinned woman with
    auburn hair in a floral top at the last.
  - Pass seed 113 drew him as cast at the first key, but lit (+1.17 stops). At the last key it drew a man of about
    30–35 with glasses in a beige shirt, his lit face turned to the camera where Blender sees the back of his head
    (+2.98, drawn light).
- **LTX-2.3 from the lead5-passed keys:**
  - Seed 117 (both keys passed) drew lead5 young and light-medium brown from 541 to the end, and recast follow5 as at
    seed 116.
  - The first-key-only pair on seeds 115 and 116 drew lead5 lighter at 541–573, and recast follow5 at seed 116.

### Open questions (continuing m5_skin5's)

7. **No take holds every dancer in 5 takes on 3 seeds.** Screen more seeds on the original pair? Seed 116 held lead5
   and lost only follow5. About 1 GPU minute and 1 CPU minute a take, plus the eye. Or is there a cap on seeds a shot,
   after which the shot goes to the human?
8. **LTX lightens a dark-skinned man as his face turns into the light** (lead5, 541–573, in 5 of 6 takes). Does the depth guide's light, or the 2015 setting's warm grade, carry this? A Blender light check on
   S2.2 at 541–573 would tell whether his face is lit there in the render too (Blender's L* there is about 8).
9. **follow5's recast at seed 116** is a double of follow4, who stands beside her in the same colour. Does
   describing follow5 at the last key help? She is described only at the first key, where she is hidden.
10. **The check at the key should gate a pass before its take.** Here it would have kept 117's last key out. Add it to
    the `person` job (refuse a pass whose dancer reads drawn light at the key)?
11. **lead5's glasses come and go,** and the two keys' lead5s differ (a dark-haired man in a green check, a grey-haired
    man in pale stripes). Screen3 judged both ok on skin, sex and role. Should a class dancer's identity across a pair
    (age, hair, glasses) be a criterion, as the main Lead's is?
12. **A per-dancer pass on a dancer Blender sees from behind** draws a face (113) or someone else (112). Exclude such
    keys from the pass, as small figures are excluded (question 19)?
13. **lead4's shirt changes shade between the keys** (bright green at the first, from screen3; dark olive at the
    last, from the pass). It goes unnoticed in motion. Accept it, or pass the first key too for one shirt?
