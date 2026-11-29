## M5 look test: do the models draw the hand holds? (S4.2, S3.2, S2.2 from the animatic's slice 1)

The human asked for this test: in the Blender animatic the holds are prominent and visibly wrong. It runs route (b) on three
2015 shots, from the animatic's own scenes.
- **Built by:** a subagent, for the lead agent's review.
- **Scripts (all new):**
  - `blender/m5_looktest.py`: the Blender inputs, from the animatic's scene;
  - `scripts/m5/looktest.py`: the keys, takes, checks and decision aids.
- **Config:** `config/m5_looktest.json` (new: prompts, descriptions, holds, `eye`, `pick`, `take_eye`).
- **Seeds:** `m5_looktest_keys` [118–121], `m5_looktest_takes` [122–124], `m5_looktest_passes` [125, 126] (not used).
- **Prompts and seeds** are verbatim in `log/prompts/m5_looktest.md` (new), with notes between jobs.
- **No commit.**
- **No change to `blender/m5_animatic.py`:** the look test imports it and changes its size, frames and output folder in
  memory only. Its builder's uncommitted work is untouched.

**Plainly: the hands, shot by shot.**

| shot | the hold (rig) | Blender | the takes | verdict |
|---|---|---|---|---|
| **S4.2**, close on the connection, 1516–1595 (the tape at 0.5×) | both hands joined throughout, his L in her R and his R in her L | Stiff mannequin hands. Her hand lies flat across the top of his; his fingers show only as tips below; no grip reads. | Real hands in a clasp: five fingers each, nails, knuckles, cuffs and a shirt button; the second pair joined below; steady through the slowed shot; nothing fused or smeared. **But the grip is not the rig's.** In 122 and 123 his hand closes over the back of hers from above (a handshake grip). In 124 the two hands hook into each other. The rig rests her hand on top in his palm, the West Coast Swing connection. A 1–2 frame settle at 1516–1520, where the first key's hands rearrange. | **Better drawn than Blender throughout; the grip differs from the rig's throughout (1520–1595).** |
| **S3.2**, Lead 2 takes her hand, 1163–1296 | no hold to 1180; both hands 1182–1200; his L in her R 1201–1296 (both again at 1266–1267) | His fingers pass through her palm as the hands meet (1187–1199); an open-handed touch at 1203–1217; the raise for her turn smeared (1219–1225); the hands above the frame 1229–1285. | The meeting (1181–1199) is clean: his hand under hers, fingers that don't pass through, a ring on her hand. As he lets go of her left (1199–1203), a tangle of fingers. Then (1203–1217) the same light fingertip touch as Blender's; the raise smeared as in Blender; the clasp at 1289–1296 smeared as in Blender. | **Better at the meeting (1181–1199); the same from 1203 on (a light touch, a smeared raise).** |
| **S2.2**, the mid-shot sugar push, 521–619 | both hands joined throughout | The hands are about 30 px. Both pairs joined, his sleeve a blocky tube. | Both pairs joined throughout, read as clasped hands, his sleeve a cloth cuff; nothing fused or smeared. | **About the same as Blender, a little cleaner.** At this size neither shows a grip. |

- **No take passes every check.** The holds aren't what fails them: in S3.2 and S2.2 the models change other dancers,
  and S4.2's takes pass their checks but don't draw the rig's grip.
  - **S4.2:** all three takes pass the skin check (once its flags are read by eye) and show no child. Each draws the
    grip wrong for the dance.
  - **S3.2:** every take draws follow_E08a, a young Black man who follows, as a light-skinned young man (decisions
    50). Seed 122 also draws follow_C3 lighter; seed 124 draws lead5 as a light-skinned woman.
  - **S2.2:** every take redraws lead4 (a Black woman with a grey bob who leads, seen from behind at 569–581) as a man
    in a dark suit (decisions 44). Every take also draws one small dark-skinned crowd dancer lighter (lead_E11b or
    lead_E13b).
- **What the models changed beyond the hands** (every take):
  - S2.2's Lead 1 is about 35–40 (cast: his fifties), as the keys drew him.
  - S3.2's Lead 2 is about 50 (cast: forties), and lead3 gets younger across the take.
  - In S4.2, where Blender's frame is dark behind his back, the take opens a gap and draws a light-skinned adult
    there.
  - In S2.2, seed 122 has a dancer whose skin-toned top reads bare-chested, and seeds 122 and 124 have a dark object
    on the floor that slides with the camera.
- **No one reads as a child** in any key picked or any take, by eye at 2× on the crowd.
- **The facing and turn directions match the rig** in every take. The hand check's facing runs are the estimator's: it
  finds the same runs on Blender's own frames (S2.2 62 %, S3.2 74 %).
- **The prompts took three versions.** In v1 the class's descriptions took the couple whenever one shared the couple's
  side of the frame. v3 places the couple first and describes only the class's faces the skin render sees and that
  aren't held (decisions 94); S3.2 adds lead3 (v4). That cost about a third of the key time.
- **The cost:** ComfyUI up 64 GPU minutes, about 26 of them waiting for the animatic builder's and the rig agent's
  Blender renders; 28 keys and 11 LTX jobs (2 failed). The three Blender passes ran in parallel, 14:20–14:34.

### What I built

- **`blender/m5_looktest.py`** (new; run as `blender -b --factory-startup -t 6 --python blender/m5_looktest.py -- --shot S`).
  It imports `blender/m5_animatic.py` (the rig pinned as the animatic pins it) and runs the animatic's own `do_shot`.
  - **What it changes, in memory only:**
    - the size 1280×704 (route (b)'s);
    - the frames: the camera plan's `ltx_window` (camera.npz covers it; 8k+1 frames for LTX), so the shot's padding
      frames are rendered too;
    - the output: `renders/m5/looktest/<shot>/`, with the animatic's crowd poses linked read-only;
    - 24 samples;
    - its GPU wait capped at 30 min.
  - **The beauty frames** (`frames/`, `final` →) are the animatic's scene: the class solved and dressed, the dressed
    crowd, the perimeter, the hall, the camera matrix for matrix, chorus 1's tape for S4.2 (0.5× from rig beat 74.0,
    re-indexed as the animatic does).
  - **Then, in the same scene,** at each song frame's own scene time and camera (the tape's fractional rig frames as
    subframes):
    - `guides/depth/` (M4's encoding: `dance.depth_setup`, near 1 m, far 24 m, haze off);
    - `skin/` and `people_ids/` every 4th frame and the window's last. These are `m4_crowd_take`'s ID renders,
      with every dancer coded by name, the crowd's too (the captured solve rigs), and the json carrying each code's
      cast skin, sex, age and role from `m5_cast.json` and `m5_crowd_cast.json`;
    - `timemap.json` (the camera matrix per song frame: the hand check's camera).
  - **Checks, from the animatic's own records** (`<shot>/shot.json`):
    - the class against the accepted joints is 0.0 m in all three shots;
    - the camera against camera.npz is 2e-7 in S2.2 and S3.2;
    - in S4.2, up to 2.9 cm at its first frame: the animatic's re-index onto the new tape (decisions 96), as the
      animatic itself renders it.
- **`scripts/m5/looktest.py`** (new):
  - `prep`: the depth MP4, who is seen at each key, the descriptions, question 19's holds, the rig's joins;
  - `keys`, `measure`, `keysheet`, `take`, `check`;
  - the decision aids `sbs`, `handstrip`, `handsheet`, `reel`;
  - `pass`: decisions 81's crop arm, ready but not needed.
  - The hand check runs on these shots by giving `hand_check.py` the shot's camera (timemap.json) and the M3 joints at
    each frame's scene time. Its outputs go in `renders/m5/looktest/checks/`; `hand_check.py` itself is unchanged.
  - The GPU guard is a copy of `skin_screen.gpu_guard`: importing that would point the prompt log at `m5_skin.md`.
- **The keys:**
  - FLUX.2 [dev] img2img at 0.6 from the Blender frame, the Follow's two references (s42 and its face);
  - question 19's hold: each dark-skinned or mixed-role dancer under 40 px at a key held at 0.4 local denoise, as
    `skin_b.hold_map`. That held 3 (S4.2) to 24 (S2.2) dancers per key.
- **The takes:** LTX-2.3 with the union IC-LoRA on depth, at the 2015 setting (guide 1.0, both keys at 1.0, no mask),
  with each shot's video prompt naming the hold.

### The key screen (`m5_looktest.eye`; sheets `review/m5_looktest_keys_<shot>_<which>_<version>.jpg`)

| shot | version, seeds | what held, what didn't | picked |
|---|---|---|---|
| S4.2 | v1 s118 | her navy sleeve drawn as follow4's mauve top, his arm dark-skinned | |
| | v2 s118, s119 | sleeves held; his hand drawn brown (118); a dark face at the frame's top edge (119 last) | |
| | v3 s118, s119 (s120 first made, not judged) | the couple held, both pairs of hands joined; 118 first draws follow4 as an older man in pink; 119 last draws lead4 as a blur (the check +2.19) | **first v3_s119, last v3_s118** |
| S3.2 | v1 s118 | Lead 2 drawn older, then as a Black man | |
| | v3 s118, s119 | the couple held; lead3 (undescribed) a different man at every key | |
| | v4 s118, s119 (s120 first made, not judged) | lead3 described: 118 a man in a dark suit and tie at both keys (younger at the last); 119 an East Asian man, then a young curly-haired man | **v4_s118 at both** |
| S2.2 | v1 s118 | the Follow replaced by an older Black woman with grey hair (the first description, "on the left") | |
| | v3 s118, s119 | 118 last: the Follow replaced by an older white man with white hair. 119: the Follow held at both keys, the same Lead 1 (about 35–45) | **v3_s119 at both** |

**The check at the keys** (`renders/m5/looktest/keys_measure.json`): every flag on a picked key was read by eye as hair,
lit background or a misplaced face region, except S4.2's last v3_s119 (lead4 drawn as a blur), which wasn't picked.

### The takes (`m5_looktest.take_eye`; side-by-sides in `renders/m5/looktest/`)

Every take was judged the same way:
- the hands frame by frame through every hold (`renders/m5/looktest/eye/`: every 4th frame in S4.2, every 4th or 6th
  in S3.2 and S2.2, Blender lifted ×2 beside the takes);
- full frames every 20–22 frames;
- every flagged dancer cut out;
- the crowd at 2× for anyone who could read as a child.

The control is Blender's own frames through both checks (`blender.mp4`): no skin flags; the hand check as noted.

| take | skin check (flags, read by eye) | hand check | identity, beyond the hands | child | verdict |
|---|---|---|---|---|---|
| **S4.2 s124** (best) | lead_E13a lighter (light-skinned) | hands not judged (no wrists found this close, as on Blender); facing her 100 %, lead 91 % (run 1590–1596, the padding) | the couple, follow4, lead4 (grey bob, green), lead5 held; a young East Asian woman in white behind his arm | none | passes the checks; the grip is a hooked clasp, not the rig's palm-up connection |
| S4.2 s123 (second) | lead_E13a lighter | facing her 94 %, lead 93 % | held; a light-skinned man in grey drawn in the gap behind his back | none | passes the checks; his hand over hers, ruddier than hers |
| S4.2 s122 | lead4 drawn light 1516–1524 (a grey-haired man's face drawn over her region; she is behind him, as cast); follow_E12a drawn light 1540–1544 (2 samples at the edge) | facing her 99 %, lead 91 % | held; a woman in a pink top drawn in the gap behind his back | none | passes as read by eye; his hand over hers |
| **S3.2 s123** (best) | **follow_E08a lighter, drawn light** (a young Black man drawn as a light-skinned young man, 1167–1187, 1263–1291); lead_E09a drawn light (1243–1259); follow_E12a drawn light (1199–1207, small); Lead 2, lead3, follow6 lighter (light-skinned) | hands her 100 %, lead 97 %; facing her 92 %, lead 96 % | the Follow held; Lead 2 about 50; lead3 about 35 to about 25 | none | **fails** (decisions 50, follow_E08a) |
| S3.2 s122 (second) | follow_E08a as 123; **follow_C3 drawn light** (1167–1183); lead_E09a drawn light | hands 100 %, 94 %; facing her 77 % (as on Blender) | as 123 | none | **fails** (follow_E08a, follow_C3) |
| S3.2 s124 | follow_E08a (a light-skinned curly-haired person); **lead5 drawn light** (1271–1283, a light-skinned woman at his place); the Follow "darker" 1179–1219 (her face in her arm's shadow) | hands 100 %, 97 %; facing her 76 % | as 123 | none | **fails** (follow_E08a, lead5) |
| **S2.2 s123** (best) | lead4 drawn light (the Lead's face over her region 545–557; then her place); lead_E13b lighter (a long-haired lighter figure, small); follow_W10a (her own hair) | hands 100 %, 100 %; facing her 59 % (as on Blender) | the Follow held; Lead 1 about 35–40; **lead4 a man in a dark suit from behind at 569–581** | none | **fails** (decisions 44, lead4; lead_E13b) |
| S2.2 s124 (second) | lead4 as 123; lead_E13b lighter, drawn light | hands 100 %, 100 %; facing her 56 % | as 123; a dark object slides on the floor at the right | none | **fails** (lead4, lead_E13b) |
| S2.2 s122 | lead4 as 123; lead_E11b drawn light (605–617, a pale face at the edge) | hands 100 %, 100 %; facing her 65 % | as 123; the dark object on the floor; a dancer in a skin-toned top reads bare-chested (531–611) | none | **fails** (lead4, lead_E11b, the bare-reading dancer) |

**Deliverables:**
- `renders/m5/looktest/<shot>_sbs.mp4` and `_sbs_half.mp4`: Blender (the animatic's scene at 1280×704) | the best
  take | the second take, trimmed to the shot.
- `review/m5_looktest_hands.mp4`: the three half-speed side-by-sides, each led by a card with its verdict, 25.3 s.
- `review/m5_looktest_hands.jpg`: the hands at each hold's key moments, Blender beside the best and second takes.
- The failing takes are in the reel, as asked.

### Commands

```
blender -b --factory-startup -t 6 --python blender/m5_looktest.py -- --shot S4.2 --frames 1550-1553   # test
blender -b --factory-startup -t 6 --python blender/m5_looktest.py -- --shot S2.2   # and S3.2, S4.2 (in parallel)
.venv/bin/python -I scripts/m5/looktest.py prep --shot S4.2 ; ... prep --shot S2.2,S3.2   # (S3.2 again for v4)
bash scripts/m4/comfy_up.sh m5looktest
.venv/bin/python -I scripts/m5/looktest.py keys --shot S4.2,S3.2,S2.2            # v1/v2, stopped between jobs
.venv/bin/python -I scripts/m5/looktest.py keys --shot S4.2,S3.2,S2.2 --seeds 118,119,120   # v3, stopped once picked
.venv/bin/python -I scripts/m5/looktest.py keys --shot S3.2 --seeds 118,119,120  # v4
.venv/bin/python -I scripts/m5/looktest.py measure ; ... keysheet --shot S2.2,S4.2 ; ... keysheet --shot S3.2
.venv/bin/python -I scripts/m5/looktest.py take --shot S4.2 --first v3_s119 --last v3_s118 --seeds 122,123
.venv/bin/python -I scripts/m5/looktest.py take --shot S3.2 --first v4_s118 --last v4_s118 --seeds 122,123
.venv/bin/python -I scripts/m5/looktest.py take --shot S2.2 --first v3_s119 --last v3_s119 --seeds 122,123
bash scripts/m4/comfy_down.sh ; bash scripts/m4/comfy_up.sh m5looktest2
... take (each shot, the same pairs) --seeds 124 ; bash scripts/m4/comfy_down.sh
.venv/bin/python -I scripts/m5/looktest.py check --shot <S> --take <b_*.mp4>     # every take, and blender.mp4
.venv/bin/python -I scripts/m5/looktest.py handstrip --shot <S> --take <a,b> --step 4 --tag <t>
.venv/bin/python -I scripts/m5/looktest.py sbs --shot S4.2 --take b_kv3_s119-v3_s118_s124.mp4,b_kv3_s119-v3_s118_s123.mp4 --labels "..."
   # S3.2: s123, s122; S2.2: s123, s124
.venv/bin/python -I scripts/m5/looktest.py handsheet --moments "S4.2:1516,1532,1556,1576,1595;S3.2:1181,1189,1199,1211,1223,1295;S2.2:521,557,581,601,619" --take "..." --labels "..."
.venv/bin/python -I scripts/m5/looktest.py reel --shot S4.2,S3.2,S2.2 --labels "..."
bash scripts/manifest.sh
```

`blender.mp4` (each shot's Blender frames as the checks' control) was made with ffmpeg from `final/`, crf 12. The eye's
other crops were scratch, outside the repo.

### The machine

- **Before:** GPU idle, 33 GB available, 75 GB free. Round 34's solves (CPU), the animatic builder's renders and the
  rig agent's review renders came and went on the GPU throughout.
- **Blender:**
  - the test: 99 s;
  - the three shots in parallel, 14:20–14:34 (S2.2 874 s, S3.2 811 s, S4.2 435 s wall; about 2.3–3.2 s a beauty
    frame, 1 s a depth frame);
  - S2.2 and S3.2 waited 120 s and 45 s for others' Blender renders, by the animatic's own wait;
  - 22 GB of RAM in use at the peak, 13 GB available.
- **ComfyUI:** 14:35:07–15:29:30 and 15:30:50–15:40:36, **64 minutes**.
  - `gpu_guard` freed the models and waited 12 times for others' Blender renders, about 26 minutes in all.
  - The lowest available RAM was 5.8 GB, at 15:21:57: an LTX take with three animatic and rig processes running. The
    memory guard never tripped.
- **Two takes failed before sampling,** with no output: LTX's VRAM allocation faulted ("Fault failed: 2") with FLUX
  still loaded from the interleaved key screen. From then on every take frees the models first and runs after the
  screens.
- **Disk:** 70 GB free at the end. The look test is 426 MB of renders and 29 MB of keys.
- **No Blender build** beyond the three shots' passes. The animatic's files, the rig's files and
  `config/m5_sequence.json` were not touched.

### For `ai_changes`

- **FLUX.2 [dev], the keys:**
  - v1 drew the class's descriptions onto the couple wherever they shared a side of the frame:
    - S2.2: the Follow as an older Black woman with grey hair;
    - S3.2: Lead 2 as a Black man;
    - S4.2: her navy sleeve as a mauve top, his arm dark-skinned.
  - v2 (S4.2) drew his hand brown at three of four keys.
  - v3 kept the couple, except S2.2's last key on 118 (the Follow as an older white man with white hair).
  - Undescribed, lead3 was a different man at every S3.2 key. Described (v4), he held at 118 but got younger.
  - S2.2's Lead 1 (cast in his fifties) was drawn about 30–45 at every key.
- **LTX-2.3, S4.2:**
  - drew real hands in a clasp throughout, his hand closing over hers from above (122, 123) or hooked into hers (124),
    where the rig rests her hand in his palm;
  - rearranged the first key's hands within 1–2 frames (1516–1520);
  - drew his hand ruddier than hers (122, 123);
  - drew a light-skinned adult in the gap behind his back where Blender's frame is dark (a woman in pink, 122; a man
    in grey, 123).
- **LTX-2.3, S3.2:**
  - drew the meeting of the hands without fingers passing through palms, and a ring on her hand;
  - drew follow_E08a (a young Black man) as a light-skinned young man (all three seeds), follow_C3 lighter (122), and
    lead5 as a light-skinned woman (124);
  - made lead3 younger over the take.
- **LTX-2.3, S2.2:**
  - drew lead4 (a Black woman with a grey bob in green, who leads) as a man in a dark suit at 569–581 (all three
    seeds);
  - drew lead_E11b (122) and lead_E13b (123, 124) lighter;
  - drew a dancer in a skin-toned top that reads bare-chested (122);
  - left a dark object on the floor that slides with the camera (122, 124).

### Open questions

- **L1. The grip.** The takes draw real hands but not the West Coast Swing connection (her fingers in his upturned
  palms). Should S4.2's video prompt and keys say it ("his palms up, her fingers resting in them, not a handshake")?
  Should the rig's grip be checked by eye at every close?
- **L2. Mid-shot entries.** lead4 enters S2.2 between the keys (569–581) and every seed redraws her as a man. Should a
  third key at her entry be added (decisions 78 keeps mid keys for recurring characters), or does question 19's hold
  need to reach into the take?
- **L3. Undescribed background dancers are redrawn lighter** (S3.2's follow_E08a, at 41 px just over the hold's 40,
  and his face not seen at either key). Should the hold reach dancers whose faces the keys don't see, at any size?
- **L4. The description rule.** v3 describes only the faces the skin render sees and that aren't held. S2.2's list
  fell from about 20 to a few, and the couple stopped being taken. Take v3 (and v4's class leads) as route (b)'s key
  prompt, with the couple placed first?
- **L5. The gap behind the Lead in S4.2.** The take narrows his suit and draws a person where Blender's frame is dark.
  That's harmless here, but is it a drift to watch in other closes?
- **L6. The hand check can't see S4.2's hands** (no bodies, no wrists in frame). For inserts, is the eye the check, or
  should a hand-only estimator be added?
- **L7. The bare-reading dancer** (S2.2, seed 122): add "every dancer fully clothed" to route (b)'s guardrail line?
- **L8. The Leads' ages.** Lead 1 drawn about 35–40 and Lead 2 about 50 against the cast's fifties and forties. Does
  decisions 78's question 5 (the Lead's own reference) come before route (b)'s stage?
