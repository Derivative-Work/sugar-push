# M5 stage 2: the camera plan (draft for the logs)

Agent draft, 2026-11-29, for the lead to fold into the production log, AI changes and decisions. Nothing here is
committed; no ComfyUI, no generation. The rig's joints read are round 27's (renders/m3/dance/<span>/joints.npz, beats
16-222; their hashes are in config/m5_cameras.json "inputs").

## What I built, and how

- **`scripts/m5/camera_plan.py`** (new): a camera for each of the plan's 89 shots (S1.1-S12.4 and the lettered
  inserts). It extends `scripts/m4_camera.py`'s method and imports its `look_at`, `project`, `smooth`, `pelvis` and
  hidden rule rather than copying them. Beats come from `blender/dance_steps.py`'s `Grid().beat_at`. The shot table
  is in the script (SPECS for the computed shots, PAPER for the rest). It writes `config/m5_cameras.json`, the same
  way `sequence_plan.py` writes `m5_sequence.json`: edit the script, not the JSON.
  - **Camera kinds:**
    - `orbit`: M4's, on a side of the slot, swung toward the favoured face.
    - `facing`: placed from a dancer's own facing, with a search over angle and distance.
    - `fixed`: a position and target, or a ballroom preset.
    - `overhead`, and `endslot` (now unused).
  - **Moves:** static, pan, track, `follow_face` (a Steadicam round that keeps its angle to her smoothed facing
    through a whip) and drift (seeded; no shot uses it yet).
  - **The tape:** chorus 1's VHS pause and slow play (S4.1-S4.3, decisions 76) map screen frames to rig frames.
  - **Windows:** each shot's frames are padded at the end to 8k+1, as M4 did. The keys are that window's first and
    last frames.
  - **Two rules learned on the first pass, now built in:**
    - **Lane lock:** a camera beside the slot stands on the next lane's line, and that lane's couple is cleared for
      the shot (M4's way). Between lanes, it was 1.6-1.9 m from a dancer. M4's own S2.2 camera stood 1.6 m from
      follow1. The distance is set by the lane spacing, and the lens is scaled to keep the framing.
    - **The facing search** picks the angle and distance nearest the spec that keeps 2 m of crew space, sees her
      face at both keys, holds the `toward` landmark, and has a dark-skinned dancer in view at the keys. It also
      penalises any flagged dancer seen from behind.
  - **Occlusion:** a numpy capsule z-buffer of every person drawn, at 320x176 (1280x704 / 4). The set's walls,
    door and mezzanine are not in it.
  - **Head radius:** the head bone's 13 cm projected, as in the skin check's ID render. 1920x1080 is 1.5 times the
    1280x704 value: the same lens and sensor fit.
- **The crowd:** only the class's 7 couples and the instructor are drawn. Each shot carries the plan's crowd count
  (`couples_plan`). If `renders/m5/crowd_solved/<span>/joints.npz` and `people.json` exist, their people join every
  check, the hidden rule and the stills without a code change. Occlusion by the crowd is a re-run.
- **`blender/m5_camera_stills.py`** (new): one workbench still per computed shot, at 640x352 and its middle frame,
  through the shot's own matrix. The hall is built for the year, with the haze off and the hall's base colours shown.
  - The dancers are mannequins from the joints (capsules, and a head with a nose for its facing). There is no solve
    and nothing from the rig's files, so the stills don't depend on round 28 in progress.
  - Colours: the Follow red; dark-skinned skin brown; the mixed-role couple violet; the instructor teal; S5.1's
    stranger stand-in pale.
  - Hidden dancers are not drawn. Round 27's figures are not used.
- **Outputs:**
  - `renders/m5/cameras/<shot>/`: camera.npz (frames, matrix_world, lens, sensor_width, size, rig_frames), hidden.json,
    framing.json (the keys, every person in view, the checks) and still.png.
  - `renders/m5/cameras/`: checks.md, summary.json, q19.json, q19_variants.json, stills_job.json and
    stills_report.json. 16 MB.
  - `review/m5_cameras.jpg` (46 stills, captioned with the flags) and `review/m5_cameras_q19.jpg` (the 33 flagged
    shots, each flagged dancer ringed with their radius at the key).
- **The split:** 46 shots computed, 2 of them on the start pose held (S1.1, S1.2: the class waits in
  its lanes, the plan's "before"); 43 on paper ("pending rig").
  - **The paper shots:** S1.3, S2.6, the door scene S5.2-S5.7, and everything from S8.1. Each has its intent, a
    stand-in camera (a preset, or a position and target) and stand-in positions. Their landmarks are checked on the
    stand-in camera. The montage closes (S11.1-S11.3, S11.6a) are framed like S6.3, with the lead's head about 84 px
    (an estimate on the stand-in).
  - **S5.1's third dancer** is computed on the rig, with the stranger as a stand-in point: 0.35 m behind her right
    shoulder and 0.25 m out, per the plan's shadow track. It is in frame at all three sampled frames.

## Commands

```
.venv/bin/python -I scripts/m5/camera_plan.py --check --variants --stills --sheet --procs 4   # 77 s in all
  # inside: blender -b --factory-startup -t 4 --python blender/m5_camera_stills.py -- --job renders/m5/cameras/stills_job.json
.venv/bin/python -I scripts/m5/camera_plan.py            # the plan alone, 7 s (the variants read back from q19_variants.json)
bash scripts/manifest.sh
```

## The checks (computed shots)

How to read it:
- **Column 1:** the Follow's mode and the share of frames that meet it.
- **Column 2:** the share of frames with a dark-skinned dancer in view, who is in view at the keys, and the
  dark-skinned dancers hidden by the shot.
- **Column 3:** fails on dancers 20 px or bigger. Smaller ones are counted apart ("small"), and overheads are
  counted as "above".
- **Column 4:** head radius at 1280/1920. Bold is under 40 px at 1280x704.
- **Column 6:** `anchor` (5&6, or a hold), `rotation`, `one` (a pattern's or a phrase's 1, the cut list's "on 1")
  or `off`.

Summary: {"computed": 46, "paper": 43, "1_follow": {"pass": 33, "fail": 7, "n/a": 6}, "2_dark": {"pass": 37, "fail": 8, "exempt": 1}, "3_behind": {"pass": 32, "fail": 14, "small_only": 9, "overheads_above": 3}, "5_crew": {"pass": 39, "fail": 7}, "6_cut": {"anchor": 11, "rotation": 2, "one": 14, "off": 19}, "7_needs": {"ok": 39, "fail": 3, "by_eye": 20}, "landmarks": {"pass": 42, "fail": 4}}

| Shot | Cam | 1 Follow | 2 Dark in view | 3 Behind at keys | 4 Q19 (<40 px at 1280) | 5 Crew | 6 Cut | 7 Needs | Landmarks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S1.1 | wide 24mm static | n/a | ok 100% [follow0, follow1, follow2, follow4, lead1, lead4, lead5] | ok; small (<20 px): 2 | **lead5 5/7**; **lead4 5/8**; **follow4 5/8**; **follow2 6/10**; **lead1 8/11**; **follow1 8/11**; **follow0 9/14** | ok 12.8 m (follow0) | off @-0.36 (before the dance) | note eye | door in |
| S1.2 | wide 28mm static | ok figure 100% | ok 100% [follow1, follow2, follow4, lead1, lead4, lead5] | ok | **lead5 7/11**; **lead4 8/12**; **follow4 8/12**; **follow2 12/18**; **lead1 15/22**; **follow1 15/22** | ok 7.6 m (lead0) | one @8.0 (the phrase's 1) | note eye | clock in |
| S1.4 | medium 32mm static | ok figure 100% | ok 100% [follow0, follow1, follow2, follow4, lead1, lead4, lead5] | ok; small (<20 px): 8 | **follow0 7/10**; **lead1 7/11**; **follow1 7/11**; **follow2 8/12**; **lead4 10/15**; **follow4 10/15**; **lead5 11/17** | ok 10.2 m (instructor) | one @16.0 (starter 16: its 1) | note eye | camcorder in |
| S2.1 | medium 42mm track | ok figure 100% | ok 92% [follow4, lead4, lead5] hid follow2 | ok | **lead5 27/40**; **lead4 40/59**; follow4 40/61 | ok 2.1 m (lead3) | one @20.0 (UAP 20: its 1) | partner ok; note eye | — |
| S2.2 | medium 42mm track | ok face 100% | ok 100% [follow4, lead4, lead5] hid follow2 | FAIL lead5@last (168 deg, 29 px) | **lead5 28/42**; **follow4 38/57**; lead4 41/62 | ok 2.3 m (follow1) | one @26.0 (SP 26: its 1) | push ok; note eye | camcorder out |
| S2.3 | close 40mm follow_face | ok face 100% | FAIL 88% [follow4, lead4] hid follow2 | FAIL follow4@first (127 deg, 44 px) | **lead4 40/60**; follow4 44/66 | FAIL 1.9 m (follow3) | anchor @31.0 | note eye | — |
| S2.4 | wide 24mm static | ok figure 100% | ok 100% [follow2, follow4, lead4] | ok; above: 3 dancers | **follow2 15/23**; **follow4 15/23**; **lead4 16/23** | ok 7.2 m (lead3) | off @35.0 (XLSP 32: beat 3.00 in) | travel ok | — |
| S2.5 | close 128mm follow_face | ok face 100% | FAIL 61% [follow0, follow4] hid follow1,follow2,lead1,lead4,lead5 | ok | follow0 49/74; follow4 85/128 | ok 2.5 m (lead6) | anchor @39.0 | ear ok | dj_booth part, dj_monitor part |
| S2.7 | medium 40mm track | ok figure 100% | ok 98% [follow4, lead5] hid follow2 | ok | **lead5 26/39**; **follow4 38/57** | ok 2.3 m (lead1) | anchor @47.0 | turn ok | — |
| S2.8 | medium 37mm track | ok face 87% | ok 100% [follow4, lead4, lead5] hid follow2 | ok | **lead5 25/38**; **follow4 36/54**; **lead4 37/56** | ok 2.2 m (lead1) | off @51.0 (TUCK 48: beat 3.00 in) | anchor ok | — |
| S3.1 | wide 28mm pan | FAIL figure 20% | ok 100% [follow0, follow1, follow2, follow4, lead1, lead4, lead5] | ok | **follow1 6/9**; **follow0 6/9**; **lead1 6/10**; **follow2 6/10**; **follow4 8/12**; **lead4 10/14**; **follow5 10/15**; **lead5 12/18** | ok 6.3 m (instructor) | rotation @54.0 | rotation ok | instructor in |
| S3.2 | insert 104mm track | ok part 100% | ok 100% [follow1, follow2, lead1] hid follow4 | ok | follow1 66/98; lead1 98/147; follow2 101/152 | FAIL 1.9 m (lead4) | off @61.0 (TUCK 60: beat 1.00 in) | partner ok; hands_taken FAIL | — |
| S3.2a | medium 85mm pan | n/a | ok 100% [follow1, follow2, follow4, lead1, lead4] | FAIL follow4@first (159 deg, 32 px) | **lead4 28/41**; **follow4 32/49**; follow2 54/81; lead1 55/82; follow1 83/124 | ok 4.4 m (follow1) | anchor @65.0 | note eye | — |
| S3.2b | wide 28mm static | FAIL figure 87% | ok 100% [follow0, follow2, follow4, lead1, lead4, lead5] | ok; small (<20 px): 6 | **lead5 8/12**; **follow5 9/14**; **lead4 9/14**; **follow0 10/15**; **follow4 11/16**; **follow2 16/25**; **lead1 18/26** | ok 5.9 m (lead0) | off @69.0 (LSP 66: beat 3.00 in) | note eye | — |
| S4.1 | wide 33mm track | ok figure 100% | ok 100% [follow0, follow4, lead4] hid follow1,follow2,lead1 | ok; small (<20 px): 2 | **follow0 16/23**; **follow5 16/24**; **lead4 16/24**; **follow4 21/32** | ok 4.7 m (lead2) | one @72.0 (SP 72: its 1) | cards ok; push ok | — |
| S4.2 | insert 99mm track | ok part 100% | ok 100% [follow4, lead4, lead5] hid follow2,lead1 | ok | lead4 61/91; follow4 96/145 | ok 2.3 m (lead0) | anchor @76.0 | cards ok; hands_joined ok | — |
| S4.3 | insert 59mm track | ok part 100% | ok 100% [follow4, lead4, lead5] hid follow2,lead1 | FAIL follow5@first (149 deg, 41 px) | follow5 40/61; follow4 56/84 | ok 2.2 m (lead0) | one @80.0 (the phrase's 1) | cards ok; anchor ok | — |
| S4.4 | wide 24mm static | ok figure 100% | ok 100% [follow2, follow4, lead1] | ok; above: 3 dancers | **follow4 15/23**; **follow2 15/23**; **lead1 16/24** | ok 7.0 m (lead2) | one @84.0 (TUCK 84: its 1) | note eye | — |
| S4.5 | medium 50mm static | ok figure 100% | ok 100% [follow1, follow2, lead1] | FAIL lead1@first (120 deg, 34 px); lead1@last (118 deg, 34 px) | **follow1 27/41**; **follow2 31/47**; **lead1 34/51** | ok 2.4 m (follow4) | anchor @88.0 | note eye | door in, exit_sign in |
| S4.6 | medium 41mm track | ok face 100% | ok 100% [follow2, lead1] hid follow4 | ok | **lead1 40/59**; follow2 43/64 | ok 2.3 m (lead4) | off @92.0 (SP 90: beat 2.00 in) | push ok | — |
| S4.6a | wide 40mm pan | ok figure 100% | ok 100% [follow2, follow4, lead1, lead4] | FAIL lead1@first (168 deg, 22 px); lead1@last (169 deg, 22 px); small (<20 px): 4 | **lead4 16/24**; **follow5 17/25**; **follow4 19/29**; **follow2 20/31**; **lead1 22/33** | ok 7.7 m (follow1) | anchor @96.0 | travel ok | — |
| S4.7 | close 135mm follow_face | ok face 100% | FAIL 13% [] hid follow2,lead1 | ok | none in view | FAIL 1.8 m (lead0) | off @101.0 (WHIP 99: beat 2.00 in) | ear ok; partner ok | camcorder out |
| S4.7a | wide 26mm static | FAIL figure 95% | ok 100% [follow0, follow2, follow4, lead1, lead4, lead5] | ok; small (<20 px): 7 | **lead5 11/17**; **follow0 11/17**; **lead4 12/19**; **follow5 13/20**; **follow4 14/21**; **follow2 15/22**; **lead1 17/25** | ok 7.9 m (follow3) | one @104.0 (the phrase's 1) | class_push ok | — |
| S4.7b | close 135mm follow_face | FAIL face 77% | FAIL 44% [lead4] hid follow2,follow4,lead1 | ok | follow5 83/125; lead4 84/126 | FAIL 1.9 m (follow1) | off @110.0 (WHIP 107: beat 3.00 in) | ear FAIL | — |
| S4.7c | wide 24mm static | FAIL figure 78% | ok 100% [follow0, follow2, follow4, lead1, lead4, lead5] | FAIL follow2@first (131 deg, 33 px); follow2@last (134 deg, 31 px) | **follow0 7/11**; **lead5 9/13**; **follow5 10/16**; **lead4 11/16**; **follow4 13/19**; **lead1 29/43**; **follow2 31/47** | ok 3.4 m (lead0) | off @116.0 (LSP 115: beat 1.00 in) | note eye | string_lights in |
| S5.1 | medium 50mm static | ok face 100% | FAIL 80% [] hid follow4 | ok | none in view | ok 2.2 m (follow5) | anchor @120.0 | note eye; partner ok | — |
| S5.8 | medium 40mm track | ok figure 100% | FAIL 90% [follow4] hid follow2,lead1 | ok | **follow5 26/38**; follow4 41/62 | FAIL 1.9 m (lead0) | one @143.0 (settle 143: its 1) | hands_taken ok; partner ok | — |
| S5.8a | insert 99mm track | ok part 100% | ok 100% [follow1, follow2, lead1] hid follow4 | ok | follow1 62/93; follow2 94/140; lead1 94/141 | ok 2.2 m (follow5) | off @146.0 (SP 144: beat 2.00 in) | push ok; hands_joined ok | — |
| S6.1 | wide 28mm pan | FAIL figure 79% | ok 100% [follow0, follow1, follow2, follow4, lead1, lead4, lead5] | ok; small (<20 px): 3 | **follow0 7/10**; **follow6 8/12**; **lead5 8/12**; **lead4 9/14**; **follow4 11/16**; **follow1 14/21**; **follow2 17/25**; **lead1 18/26** | ok 5.1 m (lead0) | rotation @150.0 | rotation ok | instructor in |
| S6.2 | insert 91mm track | ok part 100% | ok 100% [follow0, follow4, lead1, lead4, lead5] hid follow2 | ok | **lead5 35/53**; **follow0 36/53**; lead4 44/66; follow4 87/130; lead1 172/257 | ok 2.1 m (follow3) | off @157.0 (TUCK 156: beat 1.00 in) | hands_joined FAIL; partner ok | — |
| S6.2a | medium 85mm pan | n/a | ok 100% [follow0, follow2, follow4, lead1, lead4, lead5] | FAIL follow0@last (176 deg, 62 px); follow4@last (156 deg, 29 px) | **follow2 21/32**; **lead1 24/36**; **follow4 28/42**; lead4 44/65; lead5 59/89; follow0 62/92 | FAIL 1.9 m (instructor) | anchor @161.0 | note eye | — |
| S6.2b | wide 28mm static | FAIL figure 98% | ok 100% [follow1, follow4, lead1, lead4, lead5] | ok; small (<20 px): 8 | **lead5 8/12**; **follow1 9/13**; **follow6 10/14**; **lead4 10/14**; **follow4 14/21**; **lead1 19/28** | ok 5.5 m (follow2) | off @164.0 (LSP 162: beat 2.00 in) | note eye | — |
| S6.3 | medium 46mm track | ok figure 100% | ok 100% [follow1, follow4, lead1, lead4] hid follow2 | FAIL follow1@first (151 deg, 20 px); small (<20 px): 1 | **follow1 17/26**; **lead4 24/36**; follow4 49/74; lead1 72/107 | ok 2.3 m (follow3) | one @168.0 (SPH 168: its 1) | cards ok; push ok | — |
| S6.4 | insert 99mm track | ok part 100% | ok 100% [follow2, lead1] hid follow4 | ok | follow2 97/146; lead1 188/283 | ok 2.2 m (lead3) | off @172.0 (SPH 168: beat 4.00 in) | cards ok; hands_joined ok | — |
| S6.5 | insert 58mm track | ok part 100% | ok 100% [follow0, follow1, follow4, lead1, lead4, lead5] hid follow2 | ok | **follow1 19/28**; **lead5 23/34**; **follow6 28/42**; **lead4 28/43**; follow4 58/87; lead1 114/171 | ok 2.2 m (follow3) | anchor @176.0 | cards ok; anchor ok | — |
| S6.6 | wide 18mm static | ok figure 100% | ok 100% [follow4, lead1] | ok; above: 2 dancers | **follow4 11/16**; **lead1 11/17** | ok 7.6 m (lead2) | off @180.0 (XSP 179: beat 1.00 in) | note eye | — |
| S6.7 | wide 28mm static | n/a | ok 100% [follow0, follow1, follow2, follow4, lead1, lead4, lead5] | ok; small (<20 px): 1 | **follow2 6/9**; **lead1 7/10**; **follow4 8/12**; **lead4 11/17**; **follow6 11/17**; **follow0 14/21**; **lead5 14/21**; **follow1 19/28** | ok 4.7 m (instructor) | one @184.0 (the phrase's 1) | note eye | door in, exit_sign in, clock in |
| S6.8 | medium 40mm track | ok face 100% | ok 100% [follow0, follow4, lead1, lead4] hid follow2 | ok | **follow0 16/23**; **lead4 20/30**; follow4 40/61; lead1 76/114 | ok 2.3 m (lead1) | off @188.0 (XSP 187: beat 1.00 in) | push ok | — |
| S6.8a | medium 75mm track | ok face 100% | ok 100% [follow2, lead1] hid follow4 | FAIL follow2@first (172 deg, 54 px) | follow2 49/74; lead1 73/109 | ok 3.1 m (lead4) | one @192.0 (the phrase's 1) | push ok | — |
| S6.9 | close 135mm follow_face | ok face 100% | FAIL 84% [lead1] hid follow2 | FAIL lead1@first (152 deg, 223 px) | lead1 223/334 | ok 2.4 m (follow3) | off @197.0 (WHIP 195: beat 2.00 in) | ear ok; partner ok | backroom_door part, tapes out |
| S7.1 | wide 22mm static | ok figure 100% | ok 100% [follow0, follow1, follow2, follow4, lead1, lead4] | ok; small (<20 px): 1 | **follow1 6/9**; **follow0 7/10**; **lead4 8/12**; **follow6 8/12**; **follow4 13/20**; **lead1 19/28**; **follow2 33/49** | ok 3.5 m (follow2) | one @200.0 (the phrase's 1) | partner ok; note eye | banner in |
| S7.2 | close 75mm follow_face | ok face 100% | ok 100% [follow0, lead1, lead5] hid follow2,follow4 | FAIL lead1@first (123 deg, 114 px); lead1@last (116 deg, 110 px) | **follow0 28/41**; **lead5 28/42**; **follow6 35/52**; lead1 110/165 | FAIL 1.8 m (follow5) | off @204.0 (WHIP 203: beat 1.00 in) | ear ok | corner_table part |
| S7.3 | medium 32mm pan | n/a | ok 100% [follow2, lead1] | FAIL lead1@first (125 deg, 49 px); follow2@first (175 deg, 32 px); follow2@last (162 deg, 32 px) | **follow2 32/47**; lead1 44/65 | ok 2.1 m (follow4) | off @207.0 (WHIP 203: beat 4.00 in) | note eye | — |
| S7.4 | insert 85mm static | n/a | exempt | ok | none in view | ok 8.2 m (follow4) | one @211.0 (SP 211: its 1) | note eye | hall_window out, apartment_window in |
| S7.5 | medium 50mm pan | ok figure 100% | ok 100% [lead1] | ok | **lead1 39/58** | ok 4.8 m (follow3) | anchor @215.0 | push ok | chair_w1|chair_e1 in |
| S7.6 | close 150mm follow_face | ok face 100% | FAIL 81% [follow2] hid follow4 | FAIL follow2@first (114 deg, 114 px); follow2@last (119 deg, 116 px) | follow2 114/171 | ok 3.4 m (lead1) | off @220.0 (SP 217: beat 3.00 in) | note eye | — |


What met and what didn't, in numbers (of 46 computed shots):
1. **The Follow:** met in 33, not applicable in 6.
   - Fails in 7.
   - Six are wides where she's partly covered by the dancers in front: S3.1 (20%), and S3.2b, S4.7a, S4.7c,
     S6.1 and S6.2b (78-98%).
   - S4.7b's close holds her face 77% of the shot.
2. **A dark-skinned dancer in view:** met in 37, exempt in 1 (S7.4,
   through the window).
   - Fails in 8, all of them closes or mediums: S2.3, S2.5, S4.7, S4.7b, S5.1, S5.8, S6.9,
     S7.6.
   - In most of them, the lane lock or M4's rule hides the nearest dark-skinned dancer (follow2 most often).
3. **The cameras' rule:** met in 32. Fails in 14 on a dancer 20 px or
   bigger at a key.
   - 9 more pass with only small figures seen from behind.
   - The 3 overheads (S2.4, S4.4, S6.6) see everyone from above.
   - S6.8a ("from behind the lead") keeps Partner 3 at the profile's edge at both keys (98-101 degrees), her face
     three-quarter over his shoulder. Its fail is lane 0's follow2 behind them.
4. **Question 19:** see below.
5. **Crew space:** met in 39. Fails in 7, at 1.79-1.94 m.
   - The facing closes: S2.3, S4.7, S4.7b, S7.2.
   - S3.2 and S5.8, from a dancer of the next lane but one.
   - S6.2a, from the instructor.
   - Hidden dancers are cleared, as M4's takes had them. 26 shots clear at least one dancer, and the cleared dancers
     include a dark-skinned one 38 times.
6. **Cuts:** 11 land on an anchor or hold and 2 on a rotation.
   - 14 land on a 1.
   - 19 land on neither: S1.1 (before the dance), S2.4 @35, S2.8 @51, S3.2 @61, S3.2b @69,
     S4.6 @92, S4.7 @101, S4.7b @110, S4.7c @116, S5.8a @146, S6.2 @157, S6.2b @164, S6.4 @172, S6.6 @180,
     S6.8 @188, S6.9 @197, S7.2 @204, S7.3 @207, S7.6 @220.
   - The beat in the pattern for each is in the table. These are the frozen, lyric-driven cues of
     `config/shot_cues.json`, not the cameras'.
   - Of the paper shots, most cuts from S8 on land on a 1 or off the anchor too (config "cut").
7. **The plan's needs:** 39 met, 20 by eye ("note" needs, with the
   landmarks listed), 3 not met:
   - S3.2 "hands taken": the hands are taken over 58.4-59.4, before the shot, and the tuck's hands leave a 100 mm
     close.
   - S6.2 "hands joined": the same, through the tuck.
   - S4.7b "his face out of frame": his eyes are in frame for 38% of the shot.
- **Landmarks:** met in 42. The fails:
  - S2.2: the camcorder is out of frame (M4's framing kept).
  - S4.7: the camcorder is out once the camera follows her through the whip.
  - S6.9: the back-room door is partly in, the tapes out.
  - S7.4: the hall window's centre is outside the 85 mm frame, though the view is through it.

## Question 19: the count

- **33 of the 46 computed shots** have a dark-skinned dancer, or a dancer of the
  mixed-role couple (lane 4: lead4, a woman leading, and her follow), in view at a key under 40 px head radius at
  1280x704.
  - That's 130 dancer-shots across 9 dancers: lead4 21, follow4 21, lead1 18, lead5 17, follow2 16, follow0 13, follow1 11, follow5 7, follow6 6.
  - 92 of those 130 are under 20 px. Almost all are in the 16 wides and overheads
    (S1.1, S1.2, S1.4, S2.4, S3.1, S3.2b, S4.1, S4.4, S4.6a, S4.7a, S4.7c, S6.1, S6.2b, S6.6, S6.7, S7.1), where every dancer is small and no camera that still serves the picture brings anyone over
    40 px.
- **Option (b) can't cover the wides.** Taking the dark-skinned dancers out of frame there would break decisions 67
  (a dark-skinned dancer in view). So the wides fall to (a), (c) or (d) whatever the human chooses.
- **Variants:** 9 flagged shots have a camera that still serves the picture and takes every flagged
  dancer over 40 px or out of frame, with the Follow, crew space, a dark-skinned dancer in view, the subject's size
  within 25% and the landmarks all kept: S2.1, S2.8, S3.2a, S6.2, S6.3, S6.5, S6.8, S7.3, S7.5.
  - S6.2, S6.3, S6.5 and S6.8 do it by shooting from the other side or turning 20 degrees, which takes the small
    dancers out of frame.
  - S3.2a and S7.3 do it with a tighter lens, S7.5 by standing nearer.
  - S2.1 and S2.8 do it by turning 20 degrees: some flagged dancers go over 40 px and the rest leave the frame.
- **The other 8 flagged mediums and closes** (S2.2, S2.3, S2.7, S4.5, S4.6,
  S5.8, S6.2a, S7.2) have no variant in the set tried: a longer lens from further back, the other side, ±20-30
  degrees, or 1.5x and 2x crops.
  - S2.2's lead5 (28 px) is decisions 83's small figure.
  - S6.3's lead4 is at 24 px on the real chorus 2, against 31 px on M4's stand-in.
- **The paper shots:** from S8.1 everyone but the Follow is a clone from white donors (exempt). S11's montage shows
  lead5 and lead4 at about 84 px on the stand-in (S6.3's framing).
- **Per flagged shot:**

| Shot | Camera | Flagged at a key (px at 1280x704) | A camera that serves the picture and clears them |
| --- | --- | --- | --- |
| S1.1 | wide 24 mm | lead5 5, lead4 5, follow4 5, follow2 6, lead1 8, follow1 8, follow0 9 | none: the picture is a wide |
| S1.2 | wide 28 mm | lead5 7, lead4 8, follow4 8, follow2 12, lead1 15, follow1 15 | none: the picture is a wide |
| S1.4 | medium 32 mm | follow0 7, lead1 7, follow1 7, follow2 8, lead4 10, follow4 10, lead5 11 | none: the picture is a wide |
| S2.1 | medium 42 mm | lead5 27, lead4 40 | az+20 (mixed) |
| S2.2 | medium 42 mm | lead5 28, follow4 38 | none found |
| S2.3 | close 40 mm | lead4 40 | none found |
| S2.4 | wide 24 mm | follow2 15, follow4 15, lead4 16 | none: the picture is a wide |
| S2.7 | medium 40 mm | lead5 26, follow4 38 | none found |
| S2.8 | medium 37 mm | lead5 25, follow4 36, lead4 37 | az+20 (mixed) |
| S3.1 | wide 28 mm | follow1 6, follow0 6, lead1 6, follow2 6, follow4 8, lead4 10, follow5 10, lead5 12 | none: the picture is a wide |
| S3.2a | medium 85 mm | lead4 28, follow4 32 | tight1.5 (over 40 px); tight2 (over 40 px) |
| S3.2b | wide 28 mm | lead5 8, follow5 9, lead4 9, follow0 10, follow4 11, follow2 16, lead1 18 | none: the picture is a wide |
| S4.1 | wide 33 mm | follow0 16, follow5 16, lead4 16, follow4 21 | none: the picture is a wide |
| S4.4 | wide 24 mm | follow4 15, follow2 15, lead1 16 | none: the picture is a wide |
| S4.5 | medium 50 mm | follow1 27, follow2 31, lead1 34 | none found |
| S4.6 | medium 41 mm | lead1 40 | none found |
| S4.6a | wide 40 mm | lead4 16, follow5 17, follow4 19, follow2 20, lead1 22 | none: the picture is a wide |
| S4.7a | wide 26 mm | lead5 11, follow0 11, lead4 12, follow5 13, follow4 14, follow2 15, lead1 17 | none: the picture is a wide |
| S4.7c | wide 24 mm | follow0 7, lead5 9, follow5 10, lead4 11, follow4 13, lead1 29, follow2 31 | none: the picture is a wide |
| S5.8 | medium 40 mm | follow5 26 | none found |
| S6.1 | wide 28 mm | follow0 7, follow6 8, lead5 8, lead4 9, follow4 11, follow1 14, follow2 17, lead1 18 | none: the picture is a wide |
| S6.2 | insert 91 mm | lead5 35, follow0 36 | otherside (out of frame); otherside_long1.5 (out of frame); az-20 (out of frame) |
| S6.2a | medium 85 mm | follow2 21, lead1 24, follow4 28 | none found |
| S6.2b | wide 28 mm | lead5 8, follow1 9, follow6 10, lead4 10, follow4 14, lead1 19 | none: the picture is a wide |
| S6.3 | medium 46 mm | follow1 17, lead4 24 | otherside (out of frame); otherside_long1.5 (out of frame); az+20 (out of frame) |
| S6.5 | insert 58 mm | follow1 19, lead5 23, follow6 28, lead4 28 | otherside (out of frame); otherside_long1.5 (out of frame) |
| S6.6 | wide 18 mm | follow4 11, lead1 11 | none: the picture is a wide |
| S6.7 | wide 28 mm | follow2 6, lead1 7, follow4 8, lead4 11, follow6 11, follow0 14, lead5 14, follow1 19 | none: the picture is a wide |
| S6.8 | medium 40 mm | follow0 16, lead4 20 | az+20 (out of frame) |
| S7.1 | wide 22 mm | follow1 6, follow0 7, lead4 8, follow6 8, follow4 13, lead1 19, follow2 33 | none: the picture is a wide |
| S7.2 | close 75 mm | follow0 28, lead5 28, follow6 35 | none found |
| S7.3 | medium 32 mm | follow2 32 | tight1.5 (over 40 px); tight2 (over 40 px) |
| S7.5 | medium 50 mm | lead1 39 | near_x4.6 (over 40 px) |

## The machine

- **Before:** RTX 5090 0%, 291 MiB; RAM 38 GB, 3 used, 34 available; disk 94 GB free (91% used).
  - The rig agent's round 28 was on the CPU (`m3_dance_plan.py` processes, load about 15). No Eevee render was
    running.
- **After:** GPU 0%, 291 MiB; RAM 3 GB used, 34 available; disk 93 GB free.
- **What I ran:** at most 4 Python workers for seconds at a time, and one Blender process (`-t 4`, workbench, about
  50 s) for the stills, once the GPU and the render queue were checked free.

## Proposals for the next decisions entry

1. **Take `config/m5_cameras.json`** as M5 stage 2's working camera plan for the Blender animatic (stage 3).
   - The paper shots stay on stand-ins until the rig covers them.
   - The plan re-runs unchanged on round 28's joints and on the solved crowd.
2. **The lane lock as the rule for cameras beside the slot:**
   - the camera stands on the next lane's line;
   - that couple is cleared for the shot, M4's way;
   - the lens is scaled to keep the framing.
   It keeps the 2 m crew space in every lane-locked shot. Its cost is the cleared couple: 26 shots clear one, and
   38 of the cleared dancers are dark-skinned, which is behind most of rule 2's fails.
3. **Question 19 goes to the human with the numbers above:** 33 shots, 9 dancers,
   16 of the shots wides.
   - Option (b) can reach at most 9 shots (the variants), and none of the wides.
   - Recommend (a) for the wides and the small mediums, as decisions 81 already recommends, and (b)'s variants where
     they exist, if the human wants the fewest held-close dancers.
4. **Facing closes follow her round** (`follow_face`) where the dance turns the couple. A static close lost her face
   in S2.5, S4.7 and S6.9.
5. **Rule 3's evidence for the human:** 14 shots fail on a flagged dancer 20 px or bigger at a
   key. Most fail on a background dancer facing away in a medium; S7.2 and S6.9 fail on Partner 3 himself in the
   whip's hold.
   - Turning the closes' angle has a cost: it trades rule 3 for rule 2 or crew space.
   - The lead should rule on overheads (C1).

## Open questions

- **C1.** Overheads (S2.4, S4.4, S6.6; S11.4 on paper) see every dancer from above. Does "seen from above" count as
  "seen only from behind" under decisions 77's rule?
- **C2.** Question 19 for the wides: no camera that serves a wide brings a dancer over 40 px. Do the 16 wide-reading shots (the 15 wides and overheads, plus S1.4's floor beyond the
  camcorder) go to option (a) or (d) whatever the human picks, with option (b) only on the shots with variants?
- **C3.** Take the variants for S2.1, S2.8, S3.2a, S6.2, S6.3, S6.5, S6.8, S7.3 and S7.5
  (`renders/m5/cameras/q19_variants.json`; each variant is a spec change in the script)?
  - S6.3's variant moves M4's camera to the other side of the slot.
- **C4.** The cleared couple (26 shots) leaves a gap in the class in mid shots: lane 2 in verse 1, lane 1 in chorus
  1, lane 0 from rotation 2. Accept it for the animatic as M4 did? Or move the class's cameras to raised or slot-end
  positions, which see more dancers from behind?
- **C5.** Seven shots sit 1.79-1.94 m from a dancer. Take them as found, or step back about 10% with the lens scaled?
- **C6.** S4.5: the EXIT sign can't share a frame with her face as she looks at it. Taken: from behind her shoulder,
  the sign deep in frame, her head turning from profile. Or her face, with the sign left to S6.7?
- **C7.** S6.7: the clock and the EXIT sign share a frame only from the stage end, at 28 mm. The sign is about 14 px
  wide at 31 m, so its flicker reads as a small red light. Take that, or put the clock in a shot of its own?
- **C8.** S2.2 keeps M4's framing (moved onto lane 2's line), with the camcorder out of frame. Swing it so the
  camcorder sits in the background? The az+20 variant tried loses the landmark check.
- **C9.** 19 cuts land on no anchor, rotation or 1, at the beats listed. The cues are the lyric-conformed
  `shot_cues.json`. Is "cuts on rotations and anchors" reported only at M5, or a reason to re-time cues in the edit?
- **C10.** The "Sponsored" banner (`ballroom.json` props.banner, y 1.2) hangs over the 2015 main lane. From rotation
  2 the main slot is lane 1 (y -4.8). Move it for 2026? That's a set change, not mine.
- **C11.** S2.6 (her fingertips on the window) and the door-scene inserts have no dancers in frame. Exempt from
  decisions 67, as S7.4 is?
- **C12.** S3.2 "Lead 2 takes her hand": the rig takes the hands over 58.4-59.4, inside S3.1. Re-grip at S3.2's
  start, or show the hold?
- **C13.** S2.5's Steadicam round crosses the floor, and M4's rule clears 7 dancers who come nearer than her at some
  frame. A static camera on the DJ line instead, accepting her face turning away through the whip? Or a per-frame
  hidden rule?
- **C14.** The doorman (S5.2) and the DJ (S2.5, S5.6, S9.6) are uncast. Whether one is dark-skinned is a casting
  choice that touches decisions 67 and 69, and the tropes those decisions warn about.
- **C15.** A seed stream `m5_cameras` in `config/seeds.json` for the drift move. Today it reads main (41), and no
  shot drifts yet.

## Caveats

- **Occlusion covers people only.** In S1.1, dancers behind the still-closed door count as in view; the still shows
  the door at 0.7.
- **Workbench renders S7.4's fogged glass opaque.**
- **"In view" thresholds:**
  - head: the disc at least half clear;
  - body: a quarter of what's in frame clear and 1,500 px;
  - inserts: hands count.
- **The 7 couples are not the crowd.** Every count of dancers in view and every Q19 number is on the class alone.
  The crowd will add dancers and occlusion.
