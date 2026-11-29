## M5 skin, lever (a): the per-person pass on the screen's keys (S2.2 and S6.3)

Decisions 80. Built by a subagent for the lead agent's review. On screen3's keys of S2.2 and S6.3 (production log 72), with
no Blender build.
- **Script:** `scripts/m5/skin_pp.py` (new).
- **Config:** `config/m5_skin.json` `pp5` (keys, texts, masks, arms, `eye`, `pick`, `take_eye`).
- **Seeds:** `m5_skin_pp` [112–113 the passes, 114 the takes]; 113 was not used (below).
- **Prompts and seeds** are verbatim in `log/prompts/m5_skin.md`, under "Lever (a): the per-person pass".

**Plainly:**
- **On S2.2 the pass holds lead4; on S6.3 it never does.**
  - S2.2: 7 of 24 passes draw her as cast (a Black woman of about 55 with a grey bob) with her role readable. All 7
    are at denoise 0.75, and 5 of them are from the crop arm (below).
  - S6.3: 0 of 32. Her head's radius there is 31–32 px (about 45 in S2.2), at the frame's left edge, in the 2025
    setting's dim light.
    The pass erases her at 18 and draws a man at 11.
- **Denoise 0.85 erases her.** At 0.85 FLUX paints the room, a floating arm or a small far-off figure into her
  mask, in both arms and both shots: 0 of 28 passes at 0.85 hold her. At 0.75 she holds on S2.2 at 7 of 12.
- **The pass as given (the full arm) is weak.**
  - At 0.75 it mostly keeps the key's person under new clothes. S2.2's first key on 105 stays a white woman, now in
    a checked shirt.
  - It changed her clothes even where it held her (104's last key: a navy vest over a plaid shirt for her green).
- **A deviation, the crop arm:** the same mask, prompt, portrait and denoise, run on a crop round her upscaled to
  about 1 MP and pasted back through the same mask.
  - It was added after the full arm's first passes erased her.
  - At 0.75 it holds her at 5 of S2.2's 6 crop passes, in her green button-up shirt, in Blender's pose, facing as
    Blender.
  - On S6.3 it draws a man at 0.75 instead of erasing her.
- **The partner clause ("leading her partner") matters little:** she is held at 4 passes with it, 3 without. On
  104's crop pass it is the difference between a hand on her hip and a hand toward follow4.
- **The Lead's pass (S2.2's last key on 104, his head and shoulders, no reference):**
  - At 0.75 it holds him in both arms: a white man of about fifty with curly dark hair, in profile toward the Follow.
  - At 0.85 he turns to the camera (full arm) or comes out at the wrong scale (crop arm).
- **Lane 4 holds through LTX for the first time, in both S2.2 takes.** Neither take passes clean.
  - **Take 1** (106 as is → 104 fixed by the full arm and the Lead's pass): lead4 leads follow4 as a woman
    throughout. Her shirt turns from green to the vest and plaid at about 569–581. The Lead's hair goes from grey to
    brown, and the hand check disagrees on 4 frames (573–576).
  - **Take 2, the best pair** (106 as is → 106 fixed by the crop arm, one key seed): lead4 a woman in her green shirt
    leading follow4 from 521 to 625; the hand check agrees; the main couple is the same people throughout.
  - Take 2 **fails on lead5**: LTX draws him younger and lighter (medium brown) at 541–573, and the check agrees (drawn
    light, +2.06 stops). That is decisions 50, in a dancer both keys hold.
- **S6.3 has no fixed key, so no take.**
- **The child rule:** 10 of the 56 lead4 passes fail it, on small, young-reading figures.
  - Nine are at 0.85 or in S6.3's small region, mostly where she was erased.
  - One is at 0.75 on S2.2: a small face over her shoulder.
  - No fixed key or take has one.
- **The cost:** 50.5 GPU minutes for 60 passes and two takes (43–55 s a pass, 73 and 79 s a take).

### The keys and the masks (`pp5.keys`, `pp5.mask`)

From screen3's eye, the keys where only lead4 (or lead4 and the recast Lead) is wrong. The prompt is the coordinator's
text verbatim, with "leading her partner" added in the "lead" variant.

| shot | first | last | why |
|---|---|---|---|
| S2.2 | 105 (passed); 106 kept as is | 106; 104 (and the Lead) | first 105 fails only lead4 (drawn light-skinned), first 106 holds every criterion; last 106 fails only lead4; last 104 fails lead4 and the Lead (her grey bob on him) |
| S6.3 | 109, 110 | 109, 108 | first 109 holds lead5, follow4, the Follow and the Lead; first 110 holds lead3; last 109 fails only lead4; last 108 fails lead4 and lead3. First 105 left out (follow4 drawn as a girl) |

- **The mask:**
  1. Start from her whole-person ID region at the key's frame, grown 9 px.
  2. Add the person Mask R-CNN finds at her place in the key: torchvision's maskrcnn_resnet50_fpn_v2 on the CPU,
     taking the instance that covers most of her grown region. It covered 68–84 % of it at every key.
  3. Take away every other dancer's instance outside her own region, and the main couple's ID regions.
  4. Grow 4 px and feather (σ 6 px).
  - Debug overlays are in `renders/m5/skin/pp/masks/*_dbg.jpg`.
- **The Lead's mask:** his ID region and his instance, inside a circle of 2.4 head radii round his head, so his hold
  is untouched.
- **The pass:** FLUX.2 [dev] img2img on the screen3 key through the mask (SetLatentNoiseMask and DifferentialDiffusion,
  as production log 70's probe). The only reference is her portrait (`refs/lead4_s95_dk.png`); the Lead has none.
- **The composite:** each pass is pasted back over the key through its feathered mask. **Nothing outside the mask
  changes:** the maximum change there is 0 grey levels at every pass, as checked.

### The arms (a deviation, logged)

- **The full arm** is the pass as given: the whole key, at its own size.
- **Why the crop arm was added:** after the full arm's first four passes, she was erased at S2.2's first key and seen
  from behind with a young-reading figure at its last. At 1280 × 704 she is a small figure in a 1 MP scene, and FLUX
  doesn't treat her as its subject.
- **The crop arm:**
  - the same mask, prompt ("in the middle" for where), portrait and denoise;
  - on a crop round the mask (its box, a third of its height of margin, at least 3:4), upscaled to about 1 MP
    (912 × 1088 to 768 × 1312);
  - scaled back and pasted through the same mask: the usual detailer.
- **To fit the box, seed 112 only for both arms**, so only the arm differs between them.
  - The full arm was stopped between jobs after its 30th pass (seed 112, both denoise values). ComfyUI's queue was
    empty, and no seed-113 job was sent or logged.
  - The crop arm ran in seed 113's slot.
  - So the coordinator's "two seeds each" became two arms on one seed.

### The passes, by eye (`pp5.eye`; sheets `review/m5_skin5_pass_<shot>_<which>_k<seed>.jpg`)

Each pass is cut round her, beside Blender's frame, the screen3 key and the mask. The criteria:
- lead4 a woman as cast;
- her role readable;
- nothing changed outside the mask;
- the seam;
- anyone who could read as a child, where any doubt fails.

Two cells = the plain and lead variants.

| key | full 0.85 | full 0.75 | crop 0.85 | crop 0.75 |
|---|---|---|---|---|
| S2.2 first 105 | erased (the room; lead5 now leads a small woman in a floral dress) ×2 | the key's white woman kept, in a checked shirt ×2 | erased, a white shape, a small face (child: fails) / her look as cast but low, facing the camera and pointing | **held ×2** (green shirt, in profile, arms toward follow4) |
| S2.2 last 106 | from behind in a black shirt, role not readable (plain: a small figure, child: fails) | from behind in a vest or sheer top, role not readable (lead: a small face, child: fails) | erased, a floating green arm (plain: a small figure, child: fails) ×2 | **held ×2** (green shirt, facing the camera, holding her partner's hand, as Blender) |
| S2.2 last 104 | from behind in navy, in a closed hold with someone in a patterned top ×2 | **held ×2** (a navy vest over plaid, facing follow4, her arm toward her) | erased, a floating arm (child: fails) / near cast (hair pulled back), arms away from follow4 | as cast but a hand on her hip / **held** (her hand to follow4) |
| S2.2 last 104, the Lead | his head turned to the camera | **held** (in profile toward the Follow) | wrong scale: a small man inside his outline | **held** |
| S6.3 first 109 | erased; a small figure far back (child: fails) ×2 | a bald older Black man; a young-looking person behind (child: fails) ×2 | a small white-haired young figure (child: fails) / a floating arm | a man (an older Black man in dark green) ×2 |
| S6.3 first 110 | erased (the room) ×2 | a woman, not as cast: a Black woman with her hair in a bun and a grey sweater, arms out to a partner ×2 | erased, a floating arm ×2 | a man (a Black man in dark green) ×2 |
| S6.3 last 109 | erased (a wall painting) ×2 | erased ×2 | erased (an old cabinet) ×2 | a man (a Black man with glasses, striped sweater) ×2 |
| S6.3 last 108 | erased (a wall painting) ×2 | erased ×2 | erased / a bald Black man | a man (a Black man in a white shirt) ×2 |

**How many passes hold lead4** (a woman as cast, role readable, nothing reading as a child):

| shot | full arm | crop arm | all |
|---|---|---|---|
| S2.2 (3 keys × 2 denoise × 2 variants per arm) | 2 of 12 (0.75 on 104) | 5 of 12 (0.75 on 105, 106 and 104) | **7 of 24** |
| S6.3 (4 keys) | 0 of 16 (12 erased, 2 a man, 2 a woman not as cast) | 0 of 16 (6 erased, 9 a man, 1 a young figure) | **0 of 32** |

**The check at each passed key** (`renders/m5/skin/pp/measure.json`; the drawn-light bar is 1.75 stops and 14 L*):
- **The held S2.2 keys read under the bar:**
  - the crop arm's at 0.75: lead4 +0.3 to +1.0 stops (L* 6–10 → 11–21);
  - the full arm's at 104: 0.0.
- **It catches the full arm's white woman** at 105's first key: +3.7 to +3.8 stops, L* 10.5 → 59–61.
- **It reads S6.3's erased places +3.1 to +3.2.** There a lit wall replaces a dark figure, so a flag there is no
  measure of skin.

### The takes (seed 114, the 2015 setting; `pp5.take_eye`)

Sheets `review/m5_skin5_take_S2.2_<keys>.jpg` (the skin check's, every dark-skinned dancer, Blender | take).

| take | skin check | hand check | by eye | verdict |
|---|---|---|---|---|
| **1: 106 → 104 fixed** (full arm 0.75 plain + the Lead's 0.75; `b_pp_k106-k104_d75_plain_s112d75_desc_s112_s114.mp4`) | 7 faces; lead4 lighter, drawn light (+2.15 median, run 4: her grey bob over Blender's face region at 521–553, as at every key that holds her); follow4 lighter (+0.91, run 4; lit at 521–537); lead5 lighter (+0.22, run 9) | **disagrees**: the Lead's hands 96 %, one run 573–576 (conf 2.67); hers 100 %, facing 100 %. By eye the two-hand hold at 569–581 looks like Blender's | **lead4 a Black woman with a grey bob leading follow4 throughout**, in closed hold from about 585. Her shirt turns from green to the vest and plaid at about 569–581. The Lead's hair goes from grey (seen from behind, 521–545) to brown (the pass's man) by 557. follow4, lead5 and the Follow hold. Young adults in white at lead6's and the instructor's places; no child | lane 4 holds; **not clean**: the hand check's run, the skin flags, the shirt and the Lead's hair change between the keys |
| **2: 106 → 106 fixed** (crop arm 0.75 "lead"; `b_pp_k106-k106_d75_lead-crop_s112_s114.mp4`) | 7 faces; lead4 lighter, drawn light (+2.25 median, run 3: her bob at 521–553, +0.5 from 593); **lead5 lighter, drawn light (+2.06 median, +18.4 L*, run 9)**; follow4 lighter (+1.22, run 5: 537 is the Lead's white collar over her, 581–597 lit); lead3, the main Lead, darker (run 5, 609–625: his head turned further from the camera than Blender's, so his hair fills the face region) | **agrees** (100 % hands, 100 % facing) | **lead4 a Black woman with a grey bob in her green shirt leading follow4 from 521 to 625**, facing the camera at the end as Blender. The Follow and the Lead are the same people throughout. **lead5 is drawn younger, without his glasses and with medium-brown skin at 541–573**, lighter than the key's man; from about 605 an older grey-haired man at his place, from behind. Young adults in white at the edge; older grey-haired dancers at follow5's and follow6's places; no child | **fails** on lead5 (decisions 50) |

- **For the first time, a woman who leads stays a woman leading through an LTX take,** in both takes. LTX keeps her
  between two keys that both draw her as cast. Production logs 69 and 72's takes turned her into a man wherever one key
  had him.
- **Take 2 fails on lead5,** whom both keys hold. LTX lightens him mid-shot. Another take seed, or lead5 passed too,
  might clear it; neither was tried in the box.
- **S6.3:** no take. No key holds her, so there is no fixed pair (`pp5.pick.S6.3`).

### Commands

```
nvidia-smi ; free -g ; df -h ~
.venv/bin/python -I scripts/m5/skin_pp.py masks                         # on the CPU (Mask R-CNN), before ComfyUI
bash scripts/m4/comfy_up.sh m5skin5
.venv/bin/python -I scripts/m5/skin_pp.py pass                          # the full arm; stopped after seed 112 (30 passes)
.venv/bin/python -I scripts/m5/skin_pp.py pass --arm crop --seeds 112   # the crop arm (30 passes)
.venv/bin/python -I scripts/m5/skin_pp.py fix --shot S2.2 --which last --key 104 --lead4 d75_plain_s112 --lead d75_desc_s112
.venv/bin/python -I scripts/m5/skin_pp.py take --shot S2.2 --first k106 --last "k104_d75_plain_s112+d75_desc_s112"
.venv/bin/python -I scripts/m5/skin_pp.py check --shot S2.2 --first k106 --last "k104_d75_plain_s112+d75_desc_s112"
.venv/bin/python -I scripts/m5/skin_pp.py fix --shot S2.2 --which last --key 106 --lead4 d75_lead-crop_s112
.venv/bin/python -I scripts/m5/skin_pp.py take --shot S2.2 --first k106 --last k106_d75_lead-crop_s112
bash scripts/m4/comfy_down.sh
.venv/bin/python -I scripts/m5/skin_pp.py check --shot S2.2 --first k106 --last k106_d75_lead-crop_s112
# the eye, into config/m5_skin.json pp5.eye, pick, take_eye
.venv/bin/python -I scripts/m5/skin_pp.py sheet ; .venv/bin/python -I scripts/m5/skin_pp.py measure
bash scripts/manifest.sh
```

- The first take and its check ran while the crop arm was still queued, so ComfyUI alternated FLUX and LTX once
  each way.
- A dry run of the crop arm (`--dry-run`) left graph files in `renders/m5/skin/dry/`.
- The eye's zoomed crops and take frame sheets were scratch, outside the repo, and not kept.

### The machine

- **Before:** GPU idle (291 MiB), 34 GB available, 103 GB free. The rig agent's round 27 planned on the CPU
  (`m3_dance_plan.py`, several processes). No other project, no music-deslop run.
- **No Blender render reached the GPU in the box,** so `gpu_guard` never waited.
- **ComfyUI** (`comfy_up.sh m5skin5`): up 03:08:25–03:58:52, **50.5 min** of the 1-hour box.
  - 60 passes: 28 lead4 and 2 Lead passes per arm, at 43–55 s each.
  - 2 takes, at 73 and 79 s.
  - The lowest available RAM was 20.4 GB, at 03:52, while FLUX and LTX alternated. The memory guard never tripped.
- **Stopped:** 34 GB available, GPU 291 MiB. The checks, the measure and the sheets ran on the CPU.
- **No Blender build.** 102 GB free at the end.

### For `ai_changes`

- **FLUX.2 [dev], masked passes on lead4 with her portrait as the only reference (seed 112), the full key:**
  - At 0.85 it erased her at 10 of 14 passes, painting the room, a wall or a small far-off figure in her place, and
    drew her from behind at the other 4 (S2.2's last keys).
  - At 0.75 it kept the key's white woman (S2.2 first 105), kept a man or erased her (S6.3), drew her from behind in
    new clothes (S2.2 last 106), and drew her as cast but in a navy vest over plaid (S2.2 last 104).
  - It drew small, young-reading figures in her place at 6 passes.
- **The same on a crop upscaled to about 1 MP:**
  - At 0.85 it erased her or left a floating arm at 10 of 14 passes, three of them with a small young-reading figure.
    It drew a small young-reading figure in her place at 1, a man at 1, and her look as cast but at the wrong height
    or pose at 2.
  - At 0.75 it drew her as cast in her green shirt at 5 of 6 S2.2 passes, and drew a Black man in her place at all
    8 S6.3 passes.
- **FLUX.2 [dev], a masked pass on the Lead's head and shoulders (no reference):**
  - At 0.75: a white man of about fifty with curly dark hair, in profile.
  - At 0.85: his head turned to the camera (full), or a small man inside his outline (crop).
- **LTX-2.3, S2.2 take 1 (106 → 104 fixed):**
  - Kept lead4 a woman leading follow4 throughout.
  - Changed her shirt from green to a navy vest over plaid at about 569–581.
  - Changed the Lead's hair from grey to brown between the keys.
- **LTX-2.3, S2.2 take 2 (106 → 106 fixed):**
  - Kept lead4 a woman in her green shirt leading follow4 throughout.
  - Drew lead5 younger, without glasses and lighter (medium brown) at 541–573, and as an older grey-haired man from
    about 605.
  - Turned the Lead's head further from the camera than Blender at 609–625.

### Open questions

1. **Lever (a) holds a woman who leads on S2.2 but not on S6.3.** In S2.2 her head's radius is about 45 px, close to
   camera; in S6.3 it is 31–32 px, at the frame's edge in dim light. Take the crop arm at 0.75 as route (b)'s fix where she is
   big enough? And send the small-figure shots (S6.3's kind) to the human's choice in decisions 80 (composite,
   cast change, camera-real shots only, or another generator)?
2. **Take 2 fails only on lead5,** a dark-skinned dancer both keys hold, lightened by LTX mid-shot. Another take seed,
   lead5 passed in the keys too, or the skin restore (production log 66's last lever) on him?
3. **The full arm changes her clothes; the crop arm keeps them.** Take 1 shows the cost: a shirt change mid-shot.
   Drop the full arm?
4. **0.85 erases her in every case,** and the erasures are where young-reading figures appear (10 of 56 passes fail the
   child rule). Drop 0.85, or keep it only with a check that a person is drawn inside the mask (Mask R-CNN on the
   result)?
5. **Seed 113 wasn't run,** because the crop arm took its slot. Repeat S2.2's crop arm at 0.75 on 113, to see that 5 of 6
   isn't the seed's?
6. **The hand check's 4-frame run in take 1** (the Lead's hand, 573–576, conf 2.67): by eye the hold matches Blender's.
   Count runs this short as noise, or as fails?
