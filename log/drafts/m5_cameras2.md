# M5 stage 2, second pass: the cameras on the solved crowd (draft for the logs)

Agent draft, 2026-11-29, for the lead to fold into the production log, AI changes and decisions (after decisions 84
and 86). Nothing is committed. No ComfyUI, no generation, no GPU work but the workbench stills.

## What I ran, on what

- **The class:** rig round 28 (`renders/m3/dance/<span>/joints.npz`). Against pass 1 (round 27), verse1 to rotation2
  are bit-identical. chorus2 and verse3 changed (round 28's fixes).
- **Round 30's clones and freeze** (the lead's note): `clones` (4467-5345, beats 223-266.5) and `freeze` (5346-5781,
  to 288) are in the span list, for the class and the crowd (114 `clone_*` dancers).
  - So S8.1-S9.9's floor shots are computed: S8.1, S8.2, S8.3, S8.3a, S8.4, S9.2, S9.5, S9.7, S9.8 and S9.9. S9.1,
    S9.3, S9.4 and S9.6 have no floor in frame and stay on paper.
  - Every clone is exempt from rules 2 and 3 and from Question 19 (decisions 69, 84): the crowd's clone builds, and
    every class dancer but the Follow from 223. Rule 2 reads "exempt: the clones" in those shots.
- **The crowd:** round 29's solve, as round 30 left it (`renders/m5/crowd_solved/<span>/joints.npz` and
  `people.json`).
  - 114 social dancers on 16-200: 58 now leave at 120 for S5.1's 35 couples. Plus round 30's 114 clones on 223-288.
  - people.json changed three times while I worked: 10:18:38, 10:30:00 and 10:37:19.
  - The final run (run 5) loaded the 10:37:19 file at its start, every worker included: 228 entries, sha256
    54a55fc105a30c45. It hadn't changed when the run ended.
  - Runs 1-4 are superseded. The 16-223 joints themselves haven't changed since 10:18.
  - There is no social crowd from 200 to 223 (the class alone, decisions 86). A dancer who has left is absent (NaN),
    not drawn.
- **Pass 1 is kept** in `renders/m5/cameras/_pass1/` (each shot's framing, hidden list, camera and still, plus the
  pass-1 config). `changes_vs_pass1.json` compares against it.

**What changed in `scripts/m5/camera_plan.py`** (my file; the rig's, the crowd's and the plan's files untouched):
- **The crowd:** its people come in through the existing loader.
  - A dancer is present only where their joints are finite.
  - The occlusion raster culls anyone behind the lens or outside the frame.
  - Partners are cached per rotation.
- **Rule 2 counts a crowd adult** (people.json age young, middle-aged or old, all adults) in view at 20 px or more,
  as decisions 84 asks. Class dancers count as before.
- **Hard constraints, repaired:** rule 2, the 2 m crew space and the required motifs. Where the planned camera misses
  one, the script tries candidates in order of change and keeps the first that meets all three and still serves the
  picture: the Follow's check kept, the subject's size within 25% (not for wides), no landmark lost.
  - **orbit:** steered toward the motif; az ±10/±20; the other side; raised to 2.4 or 2.9 m; keep the couple and step
    back (two lanes over, the near couple kept); the slot's end, either side.
  - **facing:** the search widened, then raised, then without its `toward`.
  - **line:** back ×1.1-1.5; turned ±8/15°.
  - **fixed:** back 10% or 20%, lens scaled (C5); yaw ±6/12°.
  - **Last, and every clearance reported:** the same cameras with the crowd couples inside the crew's 2 m cleared for
    the shot. That is the crowd layout's own crew rule (decisions 43; `scripts/m4/crowd_layout.py` kept everyone out of
    a camera's crew circle), applied to the solved crowd. Class dancers are cleared only by the lane lock, as in pass 1.
  - The repaired spec is in config (`repair`, and `camera` for the spec as run). Re-running reproduces it.
- **Required motifs** (decisions 84 C8):
  - S2.2's camcorder in frame throughout;
  - S6.9's tapes, seen only through the back-room door's opening (a sightline test on the +X wall);
  - S7.4's hall-window frame (its two sides at 1.5 and 2.7 m, and its sill, all in frame) with the apartment through it.
- **C5:** fixed cameras step back 10% (lens scaled). The facing search tries ×1.1 and keeps a 2.15 m margin for the
  check's denser frames.
- **C12:** S3.1/S3.2's cut moves to beat 58.25 (`EDIT_CUTS`, written to config `edit_cuts`); `shot_cues.json` is
  untouched. S3.1 is now beats [54.0, 58.25], and S3.2 [58.25, 65.0], 38.766-43.241 s.
- **C13:** S2.5 is a static camera on the line from the DJ booth through their heads (kind `line`).
- **Also new:**
  - the crowd's occlusion of the class (each class dancer's view drawn with and without the crowd, at the keys and the
    middle);
  - the crowd dancers a medium or close sees at 40 px or more;
  - Question 19 counted on route (b) shots only (the 2015 packed wides, S8.2 and every clone exempt);
  - the stills draw the crowd as slate mannequins.
- **Sheets:** `review/m5_cameras2.jpg` (56 stills with each shot's flags, R: marking a repair) and
  `review/m5_cameras2_q19.jpg` (route (b) shots with a flagged dancer, each ringed with their radius at the key).

## S8-S9 on the clones (new in this pass)

| Shot | Cam | 1 Follow | 2 Dark in view | 3 Behind at keys | 4 Q19 (<40 px at 1280) | 5 Crew | 6 Cut | 7 Needs | Landmarks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S8.1 | wide 17mm static | ok figure 100% | exempt | ok | no class | ok 2.9 m (clone_follow_E01a) | one @223.0 (SP 223: its 1) | clones eye; unison eye | — |
| S8.2 | wide 28mm static | ok figure 100% | exempt | ok | no class (camera-real) | ok 4.9 m (clone_follow_W00a) | anchor @228.0 | note eye | clock in |
| S8.3 | medium 42mm track (repair: otherside_az-10) | ok figure 100% | exempt | ok | no class | ok 2.1 m (clone_lead_W06a) | anchor @234.0 | clones eye; note eye | — |
| S8.3a | medium 35mm static (repair: clear_crowd) | n/a | exempt | ok | no class | ok 2.0 m (clone_lead_E03b) | off @238.0 (SP 235: beat 3.00 in) | note eye | — |
| S8.4 | medium 23mm track (repair: otherside_az-10) | ok figure 100% | exempt | ok | no class | ok 2.1 m (clone_follow_W05a) | off @242.0 (TUCK 241: beat 1.00 in) | turn ok | — |
| S9.2 | medium 32mm static | FAIL figure 0% | exempt | ok | no class | ok 4.5 m (clone_follow_E13b) | off @252.0 (XSP 248: beat 4.00 in) | push FAIL | camcorder in |
| S9.5 | wide 26mm static | FAIL figure 0% | exempt | ok | no class | ok 2.2 m (clone_lead_W03b) | one @264.0 (SP 264: its 1) | freeze_start eye | — |
| S9.7 | wide 40mm static | FAIL figure 0% | exempt | ok | no class | ok 2.3 m (clone_lead_W03b) | off @270.0 (freeze 266.5: beat 3.50 in) | frozen eye; hands_joined FAIL | — |
| S9.8 | insert 96mm static (repair: otherside) | ok part 100% | exempt | ok | no class | ok 2.3 m (follow3) | off @276.0 (freeze 266.5: beat 9.50 in) | frozen eye | — |
| S9.9 | close 85mm static | ok face 100% | exempt | ok | no class | ok 2.2 m (lead1) | one @279.78 (the phrase's 1) | frozen eye; note eye | — |

- **Repairs:** S8.3 and S8.4 crossed to the slot's other side, turned 10°. S9.8 crossed to the other side. S8.3a
  clears crowd clones from its crew space. All ten hold 2 m.
- **The Follow reads in S8.1-S8.4 and S9.8-S9.9.** In S9.2, S9.5 and S9.7 the clone floor covers her (0% of frames
  with her figure 60% clear) from the camcorder corner and the low silhouette views.
  - S9.2's "the floor keeps dancing" push and S9.7's "hands joined" fail for the same reason: the main couple is
    behind clones.
  - The clones are the shot's subject there, not her. But S9.7 shows the frozen joined hands, and the main couple's
    are the ones the rig guarantees.
- **The cuts:** S8.3a, S8.4, S9.2, S9.7 and S9.8 land off an anchor or rotation (the lyric cues).

## Commands

```
.venv/bin/python -I scripts/m5/camera_plan.py --check --stills --sheet --procs 4          # runs 1-4: 46 shots
.venv/bin/python -I scripts/m5/camera_plan.py --check --stills --sheet --procs 4 \
    --still-shots S8.1,S8.2,S8.3,S8.3a,S8.4,S9.2,S9.5,S9.7,S9.8,S9.9                      # run 5 (final): 56 shots, 548 s
  # each run: the shots, then the repairs, then the workbench stills (run 4 drew 46, run 5 the ten S8-S9 shots)
  # inside: blender -b --factory-startup -t 4 --python blender/m5_camera_stills.py -- --job renders/m5/cameras/stills_job.json
bash scripts/manifest.sh
```

## The hard constraints: what met and what didn't

Over the 56 computed shots:
- **Rule 2** (a dark-skinned dancer in view): 45 pass, 11 exempt (S7.4, and the 10 clone shots),
  0 fail. Pass 1 had 8 fails, all closes; the crowd's dark-skinned adults now
  stand behind them, and S5.8 and S7.6 were repaired.
- **Crew space (2 m):** 54 pass, 2 fail:
  S4.7 1.60 m (follow_E03a), S4.7b 1.34 m (lead_E07a).
- **Required motifs:** S2.2's camcorder is in, and S7.4's window frame and the apartment are in. S6.9's tapes are not
  (see below).

23 shots missed a hard constraint on their planned camera; 20 are repaired:

| Shot | Missed | Repair | Crew now | Crowd cleared | Lens |
| --- | --- | --- | --- | --- | --- |
| S2.1 | 5_crew | clear_crowd | 2.14 m | 2 | 42 mm |
| S2.2 | 5_crew, required | toward_camcorder_0.35_az-10_lens0.8 | 2.08 m | 0 | 31 mm |
| S2.3 | 5_crew | search_without_toward | 2.09 m | 0 | 50 mm |
| S2.5 | 5_crew | back1.5+clear_crowd | 2.11 m | 6 | 128 mm |
| S3.2 | 5_crew | otherside_az+10 | 2.10 m | 0 | 67 mm |
| S3.2a | 5_crew | back0.1 | 2.83 m | 0 | 94 mm |
| S3.2b | 5_crew | back0.1 | 2.16 m | 0 | 31 mm |
| S4.1 | 5_crew | otherside_az-10 | 2.09 m | 0 | 32 mm |
| S4.2 | 5_crew | slot_end- | 2.07 m | 0 | 229 mm |
| S4.3 | 5_crew | otherside | 2.05 m | 0 | 58 mm |
| S4.6 | 5_crew | az+20 | 2.31 m | 0 | 51 mm |
| S4.7 | 5_crew | none of 7 | 1.60 m (best tried: search_wider_raised+clear_crowd 2.08 m) | 42 | 135 mm |
| S4.7b | 5_crew | none of 7 | 1.34 m (best tried: search_without_toward+clear_crowd 2.13 m) | 34 | 135 mm |
| S4.7c | 5_crew | clear_crowd | 2.09 m | 8 | 24 mm |
| S5.8 | 2_dark, 5_crew | az+20 | 2.20 m | 0 | 46 mm |
| S6.2a | 5_crew | back0.1 | 3.01 m | 0 | 94 mm |
| S6.9 | required | none of 5 | 2.03 m (best tried: search_wider_raised+clear_crowd 2.65 m) | 2 | 169 mm |
| S7.2 | 5_crew | search_wider | 2.11 m | 0 | 131 mm |
| S7.6 | 2_dark | search_wider_raised | 2.14 m | 0 | 110 mm |
| S8.3 | 5_crew | otherside_az-10 | 2.09 m | 0 | 42 mm |
| S8.3a | 5_crew | clear_crowd | 2.04 m | 8 | 35 mm |
| S8.4 | 5_crew | otherside_az-10 | 2.06 m | 0 | 23 mm |
| S9.8 | 5_crew | otherside | 2.27 m | 0 | 96 mm |

- **Most misses are the 2015 packed floor.** The crowd's east and west columns (x 2.0-3.6, both sides) dance in slot
  rows at y about -2.5, -0.8, 0.9 and 2.6, nearly on the class's lane lines. A camera in the cleared lane meets a crowd
  dancer at 1.3-1.9 m when they come to their slot's inner end.
- **The repairs that change the picture most:**
  - S2.2 is 20% wider (31 mm against 41.5 mm), turned 10°, and the aim drawn 35% toward the camcorder.
  - S2.5 stands 1.5 times further back on its DJ line (127 mm) and clears 6 crowd dancers.
  - S4.2 is now from the slot's end on 229 mm.
  - S4.7c clears 8 crowd dancers.
- **Unrepaired:**
  - **S4.7 and S4.7b, 2015's whisper closes (135 mm), where the two hard constraints conflict.** The close follows
    her round through the whip's turn. On chorus 1's packed floor, its circle passes within 2 m of the crowd's slot
    ends.
    - The planned cameras stand at 1.60 m (S4.7) and 1.34 m (S4.7b).
    - The only cameras that reach 2 m clear 28-42 crowd dancers (S4.7) or 34 (S4.7b). With them gone, a dark-skinned
      dancer is in view in only 50-69% of S4.7's frames and 87% of S4.7b's; rule 2 needs 90% and both keys.
    - The class-only searches reach 1.65 m and 1.59 m.
    No camera that serves a lips-at-her-ear close meets both. Details in `renders/m5/cameras/repairs.json`.
  - **S6.9 (the tapes): impossible, not unrepaired.**
    - Of the floor positions x -7..7, y -12..13 (0.25 m grid, outside the couple's crew circle), only 216 see the
      tapes through the door's opening.
    - Every one is at least 18.8 m from the couple in lane 1, with the door at least 72° away from the couple's
      direction. No lens holds both.
    - From where S6.9's close stands, the sightline to the tapes meets the +X wall at y 10.4-11.5, 2.5-3.5 m short of
      the door (y 13.95-14.85).

## The checks (computed shots, second pass)

How to read it:
- **Column 2:** class names, plus the number of crowd dark-skinned adults at 20 px or more at the keys.
- **Column 4:** class dancers by name; crowd dancers as a count under 40 px. "(camera-real)" marks the exempt 2015
  wides.
- **Cam:** marks a repair.
- The rest as in pass 1.

Summary: {"computed": 56, "paper": 33, "1_follow": {"pass": 37, "fail": 12, "n/a": 7}, "2_dark": {"pass": 45, "fail": 0, "exempt": 11}, "3_behind": {"pass": 30, "fail": 26, "small_only": 11, "overheads_above": 3}, "5_crew": {"pass": 54, "fail": 2}, "6_cut": {"anchor": 13, "rotation": 3, "one": 17, "off": 23}, "7_needs": {"ok": 40, "fail": 5, "by_eye": 31}, "landmarks": {"pass": 55, "fail": 1}, "required": {"pass": 2, "fail": ["S6.9"]}, "hard_fail": ["S4.7", "S4.7b", "S6.9"], "unrepaired": ["S4.7", "S4.7b", "S6.9"]}

| Shot | Cam | 1 Follow | 2 Dark in view | 3 Behind at keys | 4 Q19 (<40 px at 1280) | 5 Crew | 6 Cut | 7 Needs | Landmarks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S1.1 | wide 24mm static | n/a | ok 100% [follow0, lead1] | ok; small (<20 px): 16 | **lead1 8/11**; **follow0 9/14**; crowd 29 of 29 under 40 (camera-real) | ok 9.6 m (lead_E01b) | off @-0.36 (before the dance) | note eye | door in |
| S1.2 | wide 28mm static | ok figure 100% | ok 100% [follow1, follow2, follow4, lead1, lead4, lead5] | ok; small (<20 px): 6 | **lead5 7/11**; **lead4 8/12**; **follow4 8/12**; **follow2 12/18**; **lead1 15/22**; **follow1 15/22**; crowd 42 of 42 under 40 (camera-real) | ok 5.0 m (follow_W00a) | one @8.0 (the phrase's 1) | note eye | clock in |
| S1.4 | medium 32mm static | FAIL figure 0% | ok 100% [follow2, follow4, lead1, lead4, lead5 + 5 crowd] | FAIL follow_E13a@first (139 deg, 24 px); lead_E11b@first (113 deg, 21 px); follow_E13a@last (144 deg, 23 px); lead_E11b@last (112 deg, 21 px); small (<20 px): 15 | **lead1 7/11**; **follow2 8/12**; **lead4 10/15**; **follow4 10/15**; **lead5 11/17**; crowd 40 of 40 under 40 (camera-real) | ok 4.5 m (follow_E13b) | one @16.0 (starter 16: its 1) | note eye | camcorder in |
| S2.1 | medium 42mm track (repair: clear_crowd) | ok figure 100% | ok 100% [follow4, lead4, lead5 + 7 crowd] hid follow2 | FAIL follow_E09a@first (112 deg, 31 px); lead_W09a@first (117 deg, 27 px); follow_E10a@last (167 deg, 24 px) | **lead5 27/40**; **lead4 40/59**; follow4 40/61; crowd 14 of 14 under 40 | ok 2.1 m (lead_E04a) | one @20.0 (UAP 20: its 1) | partner ok; note eye | — |
| S2.2 | medium 31mm track (repair: toward_camcorder_0.35_az-10_lens0.8) | ok face 90% | ok 100% [follow4 + 3 crowd] hid follow2 | FAIL follow_E08a@first (110 deg, 30 px); follow_E09a@first (116 deg, 22 px); lead_E07a@first (125 deg, 46 px); follow4@last (167 deg, 32 px); follow_E08a@last (112 deg, 29 px); follow_E09a@last (115 deg, 22 px); small (<20 px): 7 | **follow4 30/46**; crowd 17 of 18 under 40 | ok 2.1 m (follow_E05a) | one @26.0 (SP 26: its 1) | push ok; note eye | camcorder in |
| S2.3 | close 50mm follow_face (repair: search_without_toward) | ok face 100% | ok 100% [follow4 + 10 crowd] hid follow2 | FAIL follow4@first (140 deg, 54 px); lead_W07a@first (140 deg, 51 px); lead_W10a@first (113 deg, 27 px); lead_W06a@last (157 deg, 44 px) | follow4 54/81; crowd 9 of 12 under 40 | ok 2.1 m (lead_E05a) | anchor @31.0 | note eye | — |
| S2.4 | wide 24mm static | ok figure 100% | ok 100% [follow2, follow4, lead4] | ok; small (<20 px): 6; above: 11 dancers | **follow2 15/23**; **follow4 15/23**; **lead4 16/23**; crowd 14 of 14 under 40 (camera-real) | ok 7.2 m (lead3) | off @35.0 (XLSP 32: beat 3.00 in) | travel ok | — |
| S2.5 | close 128mm static (repair: back1.5+clear_crowd) | FAIL figure 76% | ok 100% [follow4, lead4, lead5 + 1 crowd] hid follow1,lead1 | FAIL lead5@first (148 deg, 65 px); lead_W10a@first (111 deg, 55 px); lead_W10a@last (112 deg, 55 px) | lead5 64/96; lead4 86/128; follow4 88/132; crowd 0 of 1 under 40 | ok 2.1 m (lead2) | anchor @39.0 | ear FAIL | dj_booth in, dj_monitor in |
| S2.7 | medium 40mm track | ok figure 100% | ok 100% [follow4, lead5 + 3 crowd] hid follow2 | FAIL follow_E09a@first (116 deg, 28 px); follow_E08a@last (113 deg, 36 px); follow_E09a@last (114 deg, 28 px); small (<20 px): 1 | **lead5 26/39**; **follow4 38/57**; crowd 13 of 13 under 40 | ok 2.1 m (follow_W05a) | anchor @47.0 | turn ok | — |
| S2.8 | medium 37mm track | ok face 87% | ok 100% [follow4, lead4, lead5 + 2 crowd] hid follow2 | FAIL follow_E08a@first (115 deg, 32 px); lead_E07a@first (130 deg, 47 px); follow_E09a@last (114 deg, 24 px); lead_E07a@last (127 deg, 47 px) | **lead5 25/38**; **follow4 36/54**; **lead4 37/56**; crowd 7 of 8 under 40 | ok 2.0 m (follow_W05a) | off @51.0 (TUCK 48: beat 3.00 in) | anchor ok | — |
| S3.1 | wide 28mm pan | FAIL figure 35% | ok 100% [follow0, follow1, follow2, follow4, lead1, lead4, lead5 + 2 crowd] | ok; small (<20 px): 13 | **follow0 6/9**; **follow1 6/9**; **lead1 6/10**; **follow2 6/10**; **follow4 8/13**; **lead4 10/14**; **follow5 10/15**; **lead5 12/18**; crowd 57 of 57 under 40 (camera-real) | ok 4.0 m (follow_C3) | rotation @54.0 | rotation ok | instructor in |
| S3.2 | insert 67mm track (repair: otherside_az+10) | ok part 100% | ok 100% [follow4, lead4 + 4 crowd] hid follow2,lead1 | FAIL follow_E09a@last (110 deg, 34 px) | follow5 42/63; lead4 44/66; follow4 62/93; crowd 7 of 7 under 40 | ok 2.1 m (lead_E04a) | rotation @58.25 | partner ok; hands_taken ok | — |
| S3.2a | medium 94mm pan (repair: back0.1) | n/a | ok 100% [follow1, follow4, lead1, lead4, lead5 + 8 crowd] | FAIL follow4@first (159 deg, 32 px); lead_W07a@first (115 deg, 30 px); lead5@last (123 deg, 24 px); lead_W07a@last (120 deg, 30 px) | **lead5 24/36**; **lead4 28/42**; **follow4 32/49**; lead1 52/77; follow1 73/109; crowd 7 of 10 under 40 | ok 2.8 m (follow_C1) | anchor @65.0 | note eye | — |
| S3.2b | wide 31mm static (repair: back0.1) | FAIL figure 0% | ok 100% [follow2, lead1, lead5 + 8 crowd] | ok; small (<20 px): 7 | **lead5 8/12**; **follow5 9/14**; **follow2 16/24**; **lead1 17/25**; crowd 16 of 18 under 40 (camera-real) | ok 2.2 m (follow_E01b) | off @69.0 (LSP 66: beat 3.00 in) | note eye | — |
| S4.1 | wide 32mm track (repair: otherside_az-10) | ok figure 100% | ok 100% [follow1, follow2, lead1 + 4 crowd] hid follow4,lead4 | FAIL follow_W05a@first (118 deg, 30 px); follow_W05a@last (122 deg, 30 px); small (<20 px): 2 | **follow1 16/23**; **lead1 20/30**; **follow2 21/31**; crowd 21 of 21 under 40 (camera-real) | ok 2.1 m (lead_W08a) | one @72.0 (SP 72: its 1) | cards ok; push ok | — |
| S4.2 | insert 229mm pan (repair: slot_end-) | ok part 100% | ok 100% [1 crowd] | FAIL follow_W05a@first (164 deg, 133 px); follow_W05a@last (161 deg, 124 px) | no class; crowd 0 of 1 under 40 | ok 2.1 m (follow_E03b) | anchor @76.0 | cards ok; hands_joined ok | — |
| S4.3 | insert 58mm track (repair: otherside) | ok part 100% | ok 100% [follow1, follow2, lead1 + 4 crowd] hid follow4 | FAIL lead_C0@last (144 deg, 32 px) | **follow1 37/56**; follow2 55/83; lead1 60/90; crowd 3 of 4 under 40 | ok 2.0 m (follow5) | one @80.0 (the phrase's 1) | cards ok; anchor ok | — |
| S4.4 | wide 24mm static | ok figure 100% | ok 100% [follow2, follow4, lead1] | ok; small (<20 px): 6; above: 13 dancers | **follow4 15/23**; **follow2 15/23**; **lead1 16/24**; crowd 16 of 16 under 40 (camera-real) | ok 7.0 m (lead2) | one @84.0 (TUCK 84: its 1) | note eye | — |
| S4.5 | medium 40mm static | ok figure 100% | ok 100% [follow1, follow2, lead1 + 3 crowd] | FAIL lead1@first (124 deg, 32 px); follow1@first (111 deg, 25 px); lead_E03a@first (125 deg, 23 px); lead1@last (122 deg, 32 px); lead_E03a@last (122 deg, 23 px); lead_E04a@last (133 deg, 28 px); small (<20 px): 3 | **follow1 25/38**; **follow2 28/42**; **lead1 32/48**; crowd 10 of 11 under 40 | ok 2.0 m (follow_W06b) | anchor @88.0 | note eye | door in, exit_sign in |
| S4.6 | medium 51mm track (repair: az+20) | ok face 100% | ok 100% [lead1 + 7 crowd] hid follow4 | FAIL follow_W01a@first (122 deg, 24 px); follow_W05a@first (157 deg, 50 px); lead_W02a@first (125 deg, 27 px); lead_W04a@first (125 deg, 38 px); follow_W01a@last (122 deg, 23 px); follow_W02b@last (122 deg, 23 px); follow_W05a@last (154 deg, 54 px); lead_W02a@last (120 deg, 28 px); lead_W04a@last (123 deg, 39 px); small (<20 px): 1 | lead1 47/71; crowd 9 of 11 under 40 | ok 2.3 m (follow_E08a) | off @92.0 (SP 90: beat 2.00 in) | push ok | — |
| S4.6a | wide 40mm pan | ok figure 100% | ok 100% [follow2, follow4, lead1, lead4 + 5 crowd] | FAIL lead1@first (168 deg, 22 px); follow_W04a@first (125 deg, 31 px); lead_W05a@first (143 deg, 27 px); lead1@last (169 deg, 22 px); follow_W04a@last (126 deg, 30 px); lead_W05a@last (144 deg, 27 px); small (<20 px): 23 | **lead4 16/24**; **follow5 17/25**; **follow4 19/29**; **follow2 20/31**; **lead1 22/33**; crowd 22 of 22 under 40 (camera-real) | ok 4.4 m (lead_W03b) | anchor @96.0 | travel ok | — |
| S4.7 | close 135mm follow_face | ok face 100% | ok 100% [4 crowd] hid follow2,lead1 | FAIL follow_E04b@last (153 deg, 78 px); lead_E03b@last (143 deg, 71 px) | no class; crowd 0 of 4 under 40 | FAIL 1.6 m (follow_E03a) | off @101.0 (WHIP 99: beat 2.00 in) | ear ok; partner ok | camcorder part |
| S4.7a | wide 26mm static | FAIL figure 95% | ok 100% [follow0, follow2, follow4, lead1, lead4, lead5 + 2 crowd] | FAIL lead_W05a@first (149 deg, 22 px); lead_W05a@last (149 deg, 22 px); small (<20 px): 35 | **lead5 11/17**; **follow0 11/17**; **lead4 12/19**; **follow5 13/20**; **follow4 14/21**; **follow2 15/22**; **lead1 17/25**; crowd 33 of 33 under 40 (camera-real) | ok 4.7 m (lead_W05b) | one @104.0 (the phrase's 1) | class_push ok | — |
| S4.7b | close 135mm follow_face | FAIL face 77% | ok 95% [lead4 + 4 crowd] hid follow2,follow4,lead1 | FAIL lead_E03b@first (136 deg, 75 px) | follow5 83/125; lead4 84/126; crowd 0 of 4 under 40 | FAIL 1.3 m (lead_E07a) | off @110.0 (WHIP 107: beat 3.00 in) | ear FAIL | — |
| S4.7c | wide 24mm static (repair: clear_crowd) | FAIL figure 78% | ok 100% [follow0, follow2, follow4, lead1, lead4, lead5 + 2 crowd] | FAIL follow2@first (131 deg, 33 px); follow2@last (134 deg, 31 px); small (<20 px): 6 | **follow0 7/11**; **lead5 9/13**; **follow5 10/16**; **lead4 11/16**; **follow4 13/19**; **lead1 29/43**; **follow2 31/47**; crowd 23 of 23 under 40 (camera-real) | ok 2.1 m (lead_E03b) | off @116.0 (LSP 115: beat 1.00 in) | note eye | string_lights in |
| S5.1 | medium 75mm static | ok face 100% | ok 100% [follow2, lead1 + 5 crowd] hid lead4 | ok | lead1 47/71; follow2 50/74; crowd 3 of 5 under 40 | ok 2.2 m (lead_E07a) | anchor @120.0 | note eye; partner ok | — |
| S5.8 | medium 46mm track (repair: az+20) | ok figure 100% | ok 97% [follow4, lead4 + 1 crowd] hid follow2,lead1 | FAIL lead_E07a@first (134 deg, 29 px); lead_E07a@last (133 deg, 28 px) | **follow5 29/44**; **lead4 31/46**; follow4 45/67; crowd 1 of 1 under 40 | ok 2.2 m (lead0) | one @143.0 (settle 143: its 1) | hands_taken ok; partner ok | — |
| S5.8a | insert 99mm track | ok part 100% | ok 100% [follow1, follow2, lead1] hid follow4 | ok | follow1 62/93; follow2 94/140; lead1 94/141 | ok 2.2 m (follow5) | off @146.0 (SP 144: beat 2.00 in) | push ok; hands_joined ok | — |
| S6.1 | wide 28mm pan | FAIL figure 79% | ok 100% [follow0, follow1, follow2, follow4, lead1, lead4, lead5] | ok; small (<20 px): 5 | **follow0 7/10**; **follow6 8/12**; **lead5 8/12**; **lead4 9/14**; **follow4 11/16**; **follow1 14/21**; **follow2 17/25**; **lead1 18/26**; crowd 6 of 6 under 40 | ok 5.1 m (lead0) | rotation @150.0 | rotation ok | instructor in |
| S6.2 | insert 64mm track | ok part 100% | ok 100% [follow0, follow4, lead1, lead4, lead5] hid follow2 | ok | **lead5 25/37**; **follow0 25/37**; **lead4 31/46**; follow4 61/91; lead1 120/180 | ok 2.1 m (follow3) | off @157.0 (TUCK 156: beat 1.00 in) | hands_joined ok; partner ok | — |
| S6.2a | medium 94mm pan (repair: back0.1) | n/a | ok 100% [follow1, follow2, follow4, lead1, lead4, lead5] | FAIL follow4@last (156 deg, 29 px) | **follow2 22/33**; **lead1 24/37**; **follow4 29/43**; **follow1 29/44**; lead4 42/63; lead5 55/83 | ok 3.0 m (instructor) | anchor @161.0 | note eye | — |
| S6.2b | wide 28mm static | FAIL figure 98% | ok 100% [follow1, follow4, lead1, lead4, lead5] | ok; small (<20 px): 11 | **lead5 8/12**; **follow1 9/13**; **follow6 10/14**; **lead4 10/14**; **follow4 14/21**; **lead1 19/28**; crowd 5 of 5 under 40 | ok 5.5 m (follow2) | off @164.0 (LSP 162: beat 2.00 in) | note eye | — |
| S6.3 | medium 46mm track | ok figure 100% | ok 100% [follow1, follow4, lead1, lead4] hid follow2 | FAIL follow1@first (151 deg, 20 px); small (<20 px): 1 | **follow1 17/26**; **lead4 24/36**; follow4 49/74; lead1 72/107 | ok 2.3 m (follow3) | one @168.0 (SPH 168: its 1) | cards ok; push ok | — |
| S6.4 | insert 99mm track | ok part 100% | ok 100% [follow2, lead1] hid follow4 | ok | follow2 97/146; lead1 188/283 | ok 2.2 m (lead3) | off @172.0 (SPH 168: beat 4.00 in) | cards ok; hands_joined ok | — |
| S6.5 | insert 58mm track | ok part 100% | ok 100% [follow0, follow1, follow4, lead1, lead4, lead5] hid follow2 | ok | **follow1 19/28**; **lead5 23/34**; **follow6 28/42**; **lead4 28/43**; follow4 58/87; lead1 114/171 | ok 2.2 m (follow3) | anchor @176.0 | cards ok; anchor ok | — |
| S6.6 | wide 18mm static | ok figure 100% | ok 100% [follow4, lead1] | ok; small (<20 px): 1; above: 4 dancers | **follow4 11/16**; **lead1 11/17**; crowd 4 of 4 under 40 | ok 7.6 m (lead2) | off @180.0 (XSP 179: beat 1.00 in) | note eye | — |
| S6.7 | wide 28mm static | n/a | ok 100% [follow0, follow1, follow2, follow4, lead1, lead4, lead5] | ok; small (<20 px): 2 | **follow2 6/9**; **lead1 7/10**; **follow4 8/12**; **lead4 11/17**; **follow6 11/17**; **follow0 14/21**; **lead5 14/21**; **follow1 19/28**; crowd 6 of 6 under 40 | ok 4.7 m (instructor) | one @184.0 (the phrase's 1) | note eye | door in, exit_sign in, clock in |
| S6.8 | medium 40mm track | ok face 100% | ok 100% [follow0, follow4, lead1, lead4 + 1 crowd] hid follow2 | ok | **follow0 16/23**; **lead4 20/30**; follow4 40/61; lead1 76/114; crowd 3 of 3 under 40 | ok 2.3 m (lead1) | off @188.0 (XSP 187: beat 1.00 in) | push ok | — |
| S6.8a | medium 66mm track | ok face 100% | ok 100% [follow2, lead1] hid follow4 | FAIL follow2@first (172 deg, 51 px) | follow2 47/70; lead1 72/108 | ok 2.4 m (follow_E07a) | one @192.0 (the phrase's 1) | push ok | — |
| S6.9 | close 169mm follow_face | ok face 100% | ok 100% [lead1] hid follow2 | FAIL lead1@first (121 deg, 209 px) | lead1 209/314 | ok 2.0 m (lead2) | off @197.0 (WHIP 195: beat 2.00 in) | ear FAIL; partner ok | backroom_door out, tapes out |
| S7.1 | wide 22mm static | ok figure 100% | ok 100% [follow0, follow1, follow2, follow4, lead1, lead4] | ok; small (<20 px): 1 | **follow1 6/9**; **follow0 7/10**; **lead4 8/12**; **follow6 8/12**; **follow4 13/20**; **lead1 19/28**; **follow2 33/49** | ok 3.5 m (follow2) | one @200.0 (the phrase's 1) | partner ok; note eye | banner in |
| S7.2 | close 131mm follow_face (repair: search_wider) | ok face 100% | ok 100% [follow0, lead1, lead4] hid follow4 | FAIL lead1@first (115 deg, 114 px) | follow0 41/62; lead4 49/74; lead1 114/171 | ok 2.1 m (lead4) | off @204.0 (WHIP 203: beat 1.00 in) | ear ok | corner_table part |
| S7.3 | medium 32mm pan | n/a | ok 100% [follow2, lead1] | FAIL lead1@first (125 deg, 49 px); follow2@first (175 deg, 32 px); follow2@last (163 deg, 32 px) | **follow2 32/48**; lead1 44/65 | ok 2.1 m (follow4) | off @207.0 (WHIP 203: beat 4.00 in) | note eye | — |
| S7.4 | insert 32mm static | n/a | exempt | ok | no class | ok 4.8 m (follow4) | one @211.0 (SP 211: its 1) | note eye | hall_window in, apartment_window in, hall_window_frame in |
| S7.5 | medium 50mm pan | ok figure 100% | ok 100% [lead1] | ok | **lead1 39/58** | ok 4.8 m (follow3) | anchor @215.0 | push ok | chair_w1|chair_e1 in |
| S7.6 | close 110mm follow_face (repair: search_wider_raised) | ok face 100% | ok 100% [follow2] hid follow4 | ok | follow2 100/150 | ok 2.1 m (clone_follow_W05a) | off @220.0 (SP 217: beat 3.00 in) | note eye | — |
| S8.1 | wide 17mm static | ok figure 100% | exempt | ok | no class | ok 2.9 m (clone_follow_E01a) | one @223.0 (SP 223: its 1) | clones eye; unison eye | — |
| S8.2 | wide 28mm static | ok figure 100% | exempt | ok | no class (camera-real) | ok 4.9 m (clone_follow_W00a) | anchor @228.0 | note eye | clock in |
| S8.3 | medium 42mm track (repair: otherside_az-10) | ok figure 100% | exempt | ok | no class | ok 2.1 m (clone_lead_W06a) | anchor @234.0 | clones eye; note eye | — |
| S8.3a | medium 35mm static (repair: clear_crowd) | n/a | exempt | ok | no class | ok 2.0 m (clone_lead_E03b) | off @238.0 (SP 235: beat 3.00 in) | note eye | — |
| S8.4 | medium 23mm track (repair: otherside_az-10) | ok figure 100% | exempt | ok | no class | ok 2.1 m (clone_follow_W05a) | off @242.0 (TUCK 241: beat 1.00 in) | turn ok | — |
| S9.2 | medium 32mm static | FAIL figure 0% | exempt | ok | no class | ok 4.5 m (clone_follow_E13b) | off @252.0 (XSP 248: beat 4.00 in) | push FAIL | camcorder in |
| S9.5 | wide 26mm static | FAIL figure 0% | exempt | ok | no class | ok 2.2 m (clone_lead_W03b) | one @264.0 (SP 264: its 1) | freeze_start eye | — |
| S9.7 | wide 40mm static | FAIL figure 0% | exempt | ok | no class | ok 2.3 m (clone_lead_W03b) | off @270.0 (freeze 266.5: beat 3.50 in) | frozen eye; hands_joined FAIL | — |
| S9.8 | insert 96mm static (repair: otherside) | ok part 100% | exempt | ok | no class | ok 2.3 m (follow3) | off @276.0 (freeze 266.5: beat 9.50 in) | frozen eye | — |
| S9.9 | close 85mm static | ok face 100% | exempt | ok | no class | ok 2.2 m (lead1) | one @279.78 (the phrase's 1) | frozen eye; note eye | — |


Against pass 1 (computed shots):
- **The Follow:** 37 pass, 12 fail (pass 1: 7):
  S1.4 figure 0%, S2.5 figure 76%, S3.1 figure 35%, S3.2b figure 0%, S4.7a figure 95%, S4.7b face 77%, S4.7c figure 78%, S6.1 figure 79%, S6.2b figure 98%, S9.2 figure 0%, S9.5 figure 0%, S9.7 figure 0%.
  - S1.4 and S3.2b fall to 0%: the 2015 crowd now stands between the lens and her in those wides.
- **Rule 3 (seen from behind at a key):** 26 fail, against 14.
  - Most new fails are crowd dancers 20 px or bigger facing away in the background.
  - The class-only fails: {"S2.2": ["follow4@last (167 deg, 32 px)"], "S2.3": ["follow4@first (140 deg, 54 px)"], "S2.5": ["lead5@first (148 deg, 65 px)"], "S3.2a": ["follow4@first (159 deg, 32 px)", "lead5@last (123 deg, 24 px)"], "S4.5": ["lead1@first (124 deg, 32 px)", "follow1@first (111 deg, 25 px)", "lead1@last (122 deg, 32 px)"], "S4.6a": ["lead1@first (168 deg, 22 px)", "lead1@last (169 deg, 22 px)"], "S4.7c": ["follow2@first (131 deg, 33 px)", "follow2@last (134 deg, 31 px)"], "S6.2a": ["follow4@last (156 deg, 29 px)"], "S6.3": ["follow1@first (151 deg, 20 px)"], "S6.8a": ["follow2@first (172 deg, 51 px)"], "S6.9": ["lead1@first (121 deg, 209 px)"], "S7.2": ["lead1@first (115 deg, 114 px)"], "S7.3": ["lead1@first (125 deg, 49 px)", "follow2@first (175 deg, 32 px)", "follow2@last (163 deg, 32 px)"]}.
  - Decisions 84 says rule 3 applies to background dancers; with the crowd, that is most mediums. The crowd's facing is
    the solve's.
- **Cuts:** {"anchor": 13, "rotation": 3, "one": 17, "off": 23}. S3.2's cut now lands in rotation 1's walk (58.25).
- **Needs:** 40 met, 31 by eye, 5 not met:
  S2.5 ear (her face in view 61%, his eyes in frame 100%), S4.7b ear (her face in view 80%, his eyes in frame 38%), S6.9 ear (her face in view 100%, his eyes in frame 100%), S9.2 push (the couple in view 0%), S9.7 hands_joined (both pairs of hands in frame 0%, a hand of each 0%).
  - S2.5's need ("Lead 1 murmurs in her ear") asks for her face, which the static DJ-line camera loses to the whip.
    C13 accepts that.
  - S4.7b and S6.9's "his face out of frame" fail on his eyes.
  - S3.2's "Lead 2 takes her hand" is met with the cut at 58.25 and a 67 mm insert.
- **Landmarks:** 55 pass. Only S6.9 fails (the back-room door and the tapes).

## What the crowd changed

How to read it:
- **Crowd in view:** head or body at the keys or the middle.
- **Hidden (rule):** crowd dancers M4's foreground rule clears.
- **Cleared (crew):** crowd dancers cleared from the crew's 2 m.
- **Class covered:** a class dancer whose view drops when the crowd is drawn (with the key).
- **Class lost / gained:** against pass 1's keys and middle (round 27's class, no crowd, pass 1's camera).
- **Moved:** the camera's first position against pass 1's.

Covered and lost are different measures. Covered compares the same pass-2 camera with and without the crowd; lost
compares pass 1's keys with pass 2's, so a repaired camera can lose a dancer the crowd doesn't cover.

| Shot | Crowd in view | Hidden (rule) | Cleared (crew) | Class covered by the crowd | Class lost | Class gained | Moved |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S1.1 | 43 (26 dark) | 0 | 0 | lead2@first head->out; lead4@first head->out; lead5@first head->out; lead6@first head->out; follow1@first head->part; follow2@first head->part; follow3@first head->out; follow4@first head->out; follow5@first head->out; instructor@first head->out; lead2@mid head->out; lead4@mid head->out; lead5@mid head->out; lead6@mid head->out; follow1@mid head->part; follow2@mid head->part; follow3@mid head->out; follow4@mid head->out; follow5@mid head->out; instructor@mid head->out; lead2@last head->out; lead4@last head->out; lead5@last head->out; lead6@last head->out; follow1@last head->part; follow2@last head->part; follow3@last head->out; follow4@last head->out; follow5@last head->out; instructor@last head->out | follow1, follow2, follow3, follow4, follow5, instructor, lead2, lead4, lead5, lead6 | — | 0.00 m |
| S1.2 | 74 (38 dark) | 0 | 0 | — | — | — | 0.00 m |
| S1.4 | 69 (39 dark) | 0 | 0 | lead0@first part->out; lead2@first head->out; lead5@first head->out; follow0@first head->out; follow1@first head->out; follow2@first head->out; follow3@first head->out; follow4@first head->part; follow5@first head->part; follow6@first head->part; lead0@mid head->out; lead3@mid head->part; lead6@mid head->body; follow0@mid head->out; follow1@mid head->out; follow2@mid head->part; follow3@mid head->out; follow5@mid head->part; follow6@mid head->part; lead0@last part->out; lead3@last head->part; lead6@last head->part; follow0@last head->out; follow1@last head->part; follow5@last head->out; follow6@last head->part | follow0, follow1, follow5, follow6, lead0 | — | 0.00 m |
| S2.1 | 21 (14 dark) | 2 | 2 | — | — | — | 0.00 m (clear_crowd) |
| S2.2 | 29 (18 dark) | 0 | 0 | — | instructor, lead5, lead6 | follow6 | 0.48 m (toward_camcorder_0.35_az-10_lens0.8) |
| S2.3 | 26 (13 dark) | 5 | 0 | — | lead4 | — | 1.06 m (search_without_toward) |
| S2.4 | 28 (13 dark) | 0 | 0 | — | — | — | 0.00 m |
| S2.5 | 4 (1 dark) | 6 | 6 | — | follow0, lead0 | follow5, lead4, lead5 | 0.98 m (back1.5+clear_crowd) |
| S2.7 | 22 (11 dark) | 0 | 0 | — | — | — | 0.00 m |
| S2.8 | 19 (8 dark) | 0 | 0 | — | — | — | 0.00 m |
| S3.1 | 98 (52 dark) | 0 | 0 | follow0@mid head->out | — | — | 0.00 m |
| S3.2 | 11 (7 dark) | 0 | 0 | — | follow1, follow2, lead1 | follow4, follow5, follow6, lead3, lead4 | 4.65 m (otherside_az+10) |
| S3.2a | 15 (11 dark) | 0 | 0 | lead0@first head->body; lead0@mid head->part; follow2@last part->out | — | lead5 | 1.20 m (back0.1) |
| S3.2b | 30 (17 dark) | 0 | 0 | lead0@first head->part; lead3@first head->out; lead4@first head->out; lead5@first head->out; lead6@first part->out; follow0@first head->out; follow1@first body->part; follow2@first head->out; follow4@first head->out; follow6@first head->out; instructor@first head->out; lead0@mid head->part; lead1@mid head->part; lead2@mid head->part; lead3@mid head->part; lead4@mid head->out; lead5@mid part->out; lead6@mid head->out; follow0@mid head->out; follow3@mid head->out; follow4@mid head->out; follow5@mid head->out; follow6@mid head->out; instructor@mid head->out; lead0@last head->part; lead1@last head->out; lead2@last head->part; lead3@last body->part; lead4@last head->out; lead6@last head->out; follow0@last head->part; follow3@last head->part; follow4@last head->out; follow5@last part->out; follow6@last part->out; instructor@last head->out | follow0, follow3, follow4, follow6, instructor, lead0, lead3, lead4, lead6 | — | 1.20 m (back0.1) |
| S4.1 | 32 (17 dark) | 1 | 0 | — | follow0, follow4, follow5, follow6, instructor, lead3, lead4 | follow1, follow2, lead0, lead1 | 9.64 m (otherside_az-10) |
| S4.2 | 2 (1 dark) | 5 | 0 | — | follow4, follow5, follow6, lead3, lead4 | — | 5.90 m (slot_end-) |
| S4.3 | 10 (6 dark) | 0 | 0 | — | follow4, follow5, follow6, lead3 | follow1, follow2, lead1 | 4.80 m (otherside) |
| S4.4 | 27 (14 dark) | 0 | 0 | — | — | — | 0.00 m |
| S4.5 | 18 (11 dark) | 6 | 0 | — | — | — | 1.08 m |
| S4.6 | 18 (9 dark) | 4 | 0 | — | follow2, lead0 | — | 1.20 m (az+20) |
| S4.6a | 33 (19 dark) | 0 | 0 | — | — | — | 0.00 m |
| S4.7 | 15 (8 dark) | 13 | 0 | — | lead3 | — | 0.47 m |
| S4.7a | 56 (29 dark) | 0 | 0 | — | — | — | 0.00 m |
| S4.7b | 14 (8 dark) | 8 | 0 | — | — | — | 0.00 m |
| S4.7c | 45 (24 dark) | 8 | 8 | lead3@first head->part; lead3@mid head->out; lead6@mid head->out; follow5@mid body->out; instructor@mid head->out; follow5@last head->out; follow6@last head->out; instructor@last head->out | — | — | 0.00 m (clear_crowd) |
| S5.1 | 9 (6 dark) | 0 | 0 | — | — | lead0, lead1 | 2.50 m |
| S5.8 | 2 (1 dark) | 0 | 0 | — | — | lead4 | 0.95 m (az+20) |
| S5.8a | 0 (0 dark) | 0 | 0 | — | — | — | 0.00 m |
| S6.1 | 8 (6 dark) | 0 | 0 | — | — | — | 0.00 m |
| S6.2 | 0 (0 dark) | 0 | 0 | — | — | lead6 | 0.00 m |
| S6.2a | 0 (0 dark) | 0 | 0 | — | — | follow1 | 1.20 m (back0.1) |
| S6.2b | 7 (5 dark) | 0 | 0 | lead6@mid head->out; lead6@last head->part; instructor@last head->out | — | — | 0.00 m |
| S6.3 | 1 (0 dark) | 0 | 0 | — | — | — | 0.00 m |
| S6.4 | 0 (0 dark) | 0 | 0 | — | — | — | 0.00 m |
| S6.5 | 1 (0 dark) | 0 | 0 | — | — | — | 0.00 m |
| S6.6 | 6 (4 dark) | 0 | 0 | — | — | — | 0.00 m |
| S6.7 | 8 (6 dark) | 0 | 0 | — | — | — | 0.00 m |
| S6.8 | 4 (3 dark) | 0 | 0 | — | — | — | 0.00 m |
| S6.8a | 0 (0 dark) | 0 | 0 | — | — | — | 0.52 m |
| S6.9 | 1 (1 dark) | 0 | 0 | — | — | follow5, lead2 | 2.17 m |
| S7.1 | 0 (0 dark) | 0 | 0 | — | — | — | 0.00 m |
| S7.2 | 0 (0 dark) | 0 | 0 | — | follow6, lead0, lead3, lead5 | lead4 | 2.31 m (search_wider) |
| S7.3 | 0 (0 dark) | 0 | 0 | — | — | — | 0.00 m |
| S7.4 | 0 (0 dark) | 0 | 0 | — | — | — | 3.31 m |
| S7.5 | 0 (0 dark) | 0 | 0 | — | — | — | 0.00 m |
| S7.6 | 6 (0 dark) | 0 | 0 | — | — | — | 1.21 m (search_wider_raised) |
| S8.1 | 91 (0 dark) | 0 | 0 | follow2@first head->part | — | follow0, follow2, follow3, follow4, follow5, follow6, instructor, lead0, lead1, lead2, lead3, lead4, lead5, lead6 |  |
| S8.2 | 75 (0 dark) | 0 | 0 | — | — | follow0, follow1, follow3, follow4, follow5, follow6, instructor, lead1, lead2, lead3, lead4, lead5, lead6 |  |
| S8.3 | 10 (0 dark) | 1 | 0 | — | — | follow2, follow3, lead0, lead1 |  (otherside_az-10) |
| S8.3a | 9 (0 dark) | 8 | 8 | — | — | lead1, lead2 |  (clear_crowd) |
| S8.4 | 19 (0 dark) | 0 | 0 | — | — | follow2, follow3, lead0, lead1 |  (otherside_az-10) |
| S9.2 | 60 (0 dark) | 0 | 0 | lead1@first head->out; lead3@first head->out; lead6@first head->part; follow1@first head->out; follow2@first head->out; follow3@first head->out; follow4@first head->out; lead0@mid head->out; lead1@mid head->out; lead3@mid head->part; follow0@mid head->part; follow2@mid part->out; follow3@mid head->out; follow4@mid head->out; follow6@mid head->out; lead0@last head->out; lead1@last head->out; lead3@last head->part; lead6@last head->out; follow0@last head->out; follow1@last head->part; follow2@last part->out; follow3@last head->out; follow4@last head->out; follow5@last head->part; follow6@last head->out | — | follow0, follow1, follow5, follow6, lead0, lead2, lead4, lead5, lead6 |  |
| S9.5 | 29 (0 dark) | 4 | 0 | follow3@first head->part; follow6@first head->part; follow3@mid head->part; lead4@last head->part; follow3@last head->part | — | follow4, follow5, follow6, lead1, lead2, lead3, lead4, lead5 |  |
| S9.7 | 15 (0 dark) | 4 | 0 | lead4@first head->part; lead4@mid head->part; lead4@last head->part | — | follow4, follow5, lead2, lead3 |  |
| S9.8 | 2 (0 dark) | 0 | 0 | — | — | follow2, follow3, lead0, lead1 |  (otherside) |
| S9.9 | 6 (0 dark) | 0 | 0 | — | — | follow2, follow3 |  |

- The crowd is in view (head or body, at a key or the middle) in 46 of the 56 computed
  shots: S1.1, S1.2, S1.4, S2.1, S2.2, S2.3, S2.4, S2.5, S2.7, S2.8, S3.1, S3.2, S3.2a, S3.2b, S4.1, S4.2, S4.3, S4.4, S4.5, S4.6, S4.6a, S4.7, S4.7a, S4.7b, S4.7c, S5.1, S5.8, S6.1, S6.2b, S6.3, S6.5, S6.6, S6.7, S6.8, S6.9, S7.6, S8.1, S8.2, S8.3, S8.3a, S8.4, S9.2, S9.5, S9.7, S9.8, S9.9.
  - From 150 the crowd is 4 couples (people.json leave 200), and from 200 to 223 there is none.
  - From 223 the floor is the 57 social slots' clones and the class's, all clones but the Follow.
- It covers a class dancer at a key or the middle 142 times, in
  11 shots: S1.1, S1.4, S3.1, S3.2a, S3.2b, S4.7c, S6.2b, S8.1, S9.2, S9.5, S9.7.

## Question 19, recounted

- **Route (b) shots only:** the packed wides are exempt as camera-real (the 2015 wides, decisions 84 C2; S8.2,
  decisions 68). The clones are exempt too (decisions 69, 84):
  S1.1, S1.2, S1.4, S2.4, S3.1, S3.2b, S4.1, S4.4, S4.6a, S4.7a, S4.7c, S8.2.
- **24 route (b) shots** have a dark-skinned or mixed-role dancer, class or crowd, under 40 px at a
  key (pass 1, class only: 22).
  - 189 dancer-shots: 65 class, 124 crowd.
  - Across 58 dancers.
  - Of them, 5 are wides: S6.1, S6.2b, S6.6, S6.7, S7.1.
- **Against pass 1** (its 22 route (b) shots by the same exemption):
  - newly flagged: S3.2, S4.3, S5.1;
  - no longer flagged: S7.2.
  The flagged crowd dancers in route (b) shots are 8-38 px at the keys: the 2015 crowd at the floor's edges behind the class's mediums.

| Shot | Class under 40 px at a key | Crowd under 40 px at a key |
| --- | --- | --- |
| S2.1 | lead5 27, lead4 40 | 14: lead_C3 13, lead_E13a 15, follow_W12b 16, lead_W12b 16, lead_W12a 16, lead_W11b 18 … |
| S2.2 | follow4 30 | 17: lead_C3 10, lead_E13a 11, lead_W13b 11, lead_W12b 12, lead_E12b 12, lead_W12a 12 … |
| S2.3 | — | 9: lead_W12b 18, lead_W12a 20, lead_W11a 22, follow_W10a 25, lead_W09b 25, lead_W05b 26 … |
| S2.7 | lead5 26, follow4 38 | 13: lead_C3 13, lead_E13b 13, lead_E13a 14, lead_E12b 15, lead_W12a 16, follow_E11b 18 … |
| S2.8 | lead5 25, follow4 36, lead4 37 | 7: lead_E13b 12, lead_E12b 13, lead_E11b 15, lead_E11a 16, lead_E10a 20, follow_E09a 24 … |
| S3.2 | — | 7: lead_E13b 19, lead_E13a 19, follow_E11a 24, lead_E11a 24, follow_E10a 28, lead_E10a 28 … |
| S3.2a | lead5 24, lead4 28, follow4 32 | 7: lead_C3 17, lead_W12a 19, lead_W10a 22, follow_E10a 23, lead_W09a 24, lead_W07a 30 … |
| S4.3 | follow1 37 | 3: follow_W00b 23, lead_C1 26, lead_C0 32 |
| S4.5 | follow1 25, follow2 28, lead1 32 | 10: lead_E01a 17, follow_E03b 18, lead_E02a 18, lead_E03b 19, follow_E02a 19, lead_C0 20 … |
| S4.6 | — | 9: follow_W00b 18, lead_W00a 20, lead_W02b 22, follow_W01a 23, follow_W02b 23, lead_W03b 24 … |
| S5.1 | — | 3: lead_E01a 30, lead_C0 32, follow_E02a 34 |
| S5.8 | follow5 29, lead4 31 | 1: lead_E07a 28 |
| S6.1 | follow0 7, follow6 8, lead5 8, lead4 9, follow4 11, follow1 14, follow2 17, lead1 18 | 6: lead_W09a 9, follow_W09a 9, lead_E07a 9, lead_W06a 13, follow_W05a 16, lead_W05a 17 |
| S6.2 | lead5 25, follow0 25, lead4 31 | 0:  |
| S6.2a | follow2 22, lead1 24, follow4 29, follow1 29 | 0:  |
| S6.2b | lead5 8, follow1 9, follow6 10, lead4 10, follow4 14, lead1 19 | 5: follow_W09a 9, lead_E07a 10, lead_W06a 14, follow_W05a 17, lead_W05a 18 |
| S6.3 | follow1 17, lead4 24 | 0:  |
| S6.5 | follow1 19, lead5 23, follow6 28, lead4 28 | 0:  |
| S6.6 | follow4 11, lead1 11 | 4: follow_W05a 11, lead_E07a 11, lead_W05a 11, lead_W06a 11 |
| S6.7 | follow2 6, lead1 7, follow4 8, lead4 11, follow6 11, follow0 14, lead5 14, follow1 19 | 6: follow_W05a 8, lead_W05a 8, lead_W06a 9, lead_E07a 10, lead_W09a 13, follow_W09a 13 |
| S6.8 | follow0 16, lead4 20 | 3: lead_W09a 15, follow_W09a 15, lead_W06a 24 |
| S7.1 | follow1 6, follow0 7, lead4 8, follow6 8, follow4 13, lead1 19, follow2 33 | 0:  |
| S7.3 | follow2 32 | 0:  |
| S7.5 | lead1 39 | 0:  |

## Crowd dancers a medium or close sees (40 px or more): for the crowd's polishing (decisions 86 question 118)

101 crowd dancers, across 18 shots. The frames are song frames where the
dancer is in view (head or body) at 40 px or more, sampled every 2nd frame; px is the largest head radius at 1280x704.
Also in `renders/m5/cameras/crowd_seen.json`.

| Shot | Dancer | Skin | Frames | Max px |
| --- | --- | --- | --- | --- |
| S2.2 | lead_E07a | dark | 521-601 | 47 |
| S2.3 | lead_W06a | dark | 662-698 | 64 |
| S2.3 | lead_W07a | dark | 620-698 | 52 |
| S2.3 | follow_W07a | dark | 620-672 | 44 |
| S2.3 | lead_W08a | light | 672-674 | 40 |
| S2.5 | lead_W10a | dark | 780-878 | 55 |
| S2.5 | follow_W11a | light | 822-878 | 48 |
| S2.5 | lead_W11a | dark | 858-858 | 46 |
| S2.5 | lead_W12a | dark | 800-856 | 42 |
| S2.5 | follow_W12a | light | 816-850 | 41 |
| S2.8 | lead_E07a | dark | 1019-1077 | 48 |
| S2.8 | follow_E07a | light | 1053-1077 | 45 |
| S3.2 | lead_E06a | light | 1279-1295 | 73 |
| S3.2 | lead_E07a | dark | 1229-1289 | 53 |
| S3.2 | follow_E07a | light | 1243-1265 | 50 |
| S3.2 | follow_E08a | light | 1165-1289 | 42 |
| S3.2 | lead_E08a | dark | 1283-1295 | 40 |
| S3.2a | lead_C0 | dark | 1297-1375 | 99 |
| S3.2a | follow_E02a | dark | 1311-1329 | 85 |
| S3.2a | lead_E03a | dark | 1297-1375 | 62 |
| S3.2a | lead_E04a | dark | 1359-1375 | 51 |
| S4.2 | follow_W05a | dark | 1516-1594 | 133 |
| S4.2 | follow_W06a | light | 1516-1550 | 113 |
| S4.3 | lead_W04a | dark | 1596-1652 | 59 |
| S4.3 | follow_W03a | light | 1596-1606 | 42 |
| S4.5 | lead_W04a | dark | 1756-1834 | 45 |
| S4.6 | follow_W05a | dark | 1836-1914 | 54 |
| S4.6 | lead_W05a | dark | 1902-1914 | 45 |
| S4.7 | lead_E07a | dark | 2044-2052 | 96 |
| S4.7 | lead_W07a | dark | 2030-2032 | 91 |
| S4.7 | follow_E07a | light | 2048-2054 | 87 |
| S4.7 | follow_W05b | light | 2016-2022 | 84 |
| S4.7 | lead_E05b | dark | 2060-2070 | 84 |
| S4.7 | follow_W07a | dark | 2028-2028 | 82 |
| S4.7 | follow_W04b | light | 2016-2018 | 81 |
| S4.7 | follow_E04b | dark | 2068-2074 | 81 |
| S4.7 | lead_E06b | dark | 2056-2064 | 79 |
| S4.7 | follow_W06b | dark | 2022-2026 | 75 |
| S4.7 | lead_W08a | light | 2032-2032 | 75 |
| S4.7 | follow_E05b | light | 2064-2064 | 75 |
| S4.7 | lead_W05b | dark | 2016-2020 | 74 |
| S4.7 | lead_E03b | dark | 2074-2074 | 74 |
| S4.7 | follow_W08a | light | 2032-2034 | 72 |
| S4.7 | follow_E08a | light | 2050-2050 | 72 |
| S4.7 | lead_W04b | light | 2018-2018 | 71 |
| S4.7 | follow_W07b | light | 2026-2026 | 71 |
| S4.7 | lead_E08a | dark | 2046-2052 | 71 |
| S4.7 | lead_W06b | dark | 2022-2026 | 70 |
| S4.7 | follow_E07b | light | 2052-2056 | 70 |
| S4.7 | follow_E06b | light | 2058-2064 | 70 |
| S4.7 | lead_E04b | dark | 2068-2072 | 70 |
| S4.7 | lead_E07b | dark | 2054-2060 | 65 |
| S4.7 | lead_W07b | light | 2026-2028 | 64 |
| S4.7 | lead_W09a | dark | 2032-2032 | 64 |
| S4.7 | follow_E09a | dark | 2042-2048 | 63 |
| S4.7 | follow_E08b | light | 2050-2056 | 63 |
| S4.7 | lead_E09a | light | 2044-2046 | 61 |
| S4.7 | lead_E08b | dark | 2052-2054 | 58 |
| S4.7 | lead_W08b | light | 2028-2030 | 57 |
| S4.7 | lead_W10a | dark | 2034-2036 | 55 |
| S4.7 | lead_E09b | dark | 2048-2048 | 55 |
| S4.7 | follow_W09b | light | 2032-2032 | 54 |
| S4.7 | lead_E10a | dark | 2040-2046 | 54 |
| S4.7 | follow_E10a | dark | 2042-2046 | 54 |
| S4.7 | lead_W09b | dark | 2030-2032 | 53 |
| S4.7 | follow_E09b | light | 2048-2050 | 53 |
| S4.7 | follow_E10b | light | 2046-2046 | 49 |
| S4.7 | lead_W10b | light | 2030-2030 | 48 |
| S4.7 | follow_W11a | light | 2034-2034 | 48 |
| S4.7 | follow_E11a | light | 2040-2045 | 48 |
| S4.7 | lead_E10b | light | 2048-2048 | 48 |
| S4.7 | lead_E11a | dark | 2042-2046 | 47 |
| S4.7 | lead_W11a | dark | 2034-2036 | 46 |
| S4.7 | follow_W11b | light | 2034-2034 | 44 |
| S4.7 | follow_E11b | dark | 2050-2050 | 44 |
| S4.7 | lead_W11b | dark | 2034-2034 | 43 |
| S4.7 | lead_W12a | dark | 2034-2038 | 43 |
| S4.7 | lead_E11b | dark | 2045-2050 | 43 |
| S4.7 | lead_E12a | light | 2042-2046 | 41 |
| S4.7b | follow_W05a | dark | 2241-2245 | 124 |
| S4.7b | lead_W05a | dark | 2241-2245 | 113 |
| S4.7b | follow_W04a | light | 2239-2239 | 110 |
| S4.7b | follow_W06a | light | 2245-2253 | 107 |
| S4.7b | lead_E03a | dark | 2207-2211 | 96 |
| S4.7b | follow_W03a | light | 2233-2235 | 95 |
| S4.7b | lead_W07a | dark | 2251-2261 | 95 |
| S4.7b | follow_E03a | light | 2201-2207 | 89 |
| S4.7b | follow_W07a | dark | 2249-2257 | 88 |
| S4.7b | follow_W05b | light | 2243-2243 | 87 |
| S4.7b | lead_W03a | light | 2235-2237 | 86 |
| S4.7b | follow_W04b | light | 2239-2241 | 85 |
| S4.7b | lead_W08a | light | 2255-2315 | 79 |
| S4.7b | lead_W02a | dark | 2229-2231 | 78 |
| S4.7b | lead_E03b | dark | 2197-2201 | 76 |
| S4.7b | follow_E02a | dark | 2203-2213 | 76 |
| S4.7b | follow_W06b | dark | 2243-2247 | 76 |
| S4.7b | follow_W08a | light | 2253-2263 | 76 |
| S4.7b | lead_W04b | light | 2239-2239 | 73 |
| S4.7b | lead_E02a | dark | 2207-2209 | 72 |
| S4.7b | lead_C0 | dark | 2213-2221 | 72 |
| S4.7b | follow_W02a | light | 2227-2233 | 72 |
| S4.7b | follow_E03b | dark | 2197-2197 | 71 |
| S4.7b | follow_C0 | light | 2223-2223 | 70 |
| S4.7b | lead_W06b | dark | 2243-2245 | 70 |
| S4.7b | follow_W01a | dark | 2227-2229 | 66 |
| S4.7b | lead_W07b | light | 2245-2249 | 66 |
| S4.7b | follow_E02b | light | 2203-2205 | 65 |
| S4.7b | lead_E01a | dark | 2207-2215 | 65 |
| S4.7b | follow_W02b | dark | 2235-2235 | 65 |
| S4.7b | lead_W09a | dark | 2257-2315 | 65 |
| S4.7b | follow_E01a | light | 2205-2215 | 64 |
| S4.7b | lead_W03b | dark | 2237-2237 | 64 |
| S4.7b | follow_W08b | light | 2249-2253 | 64 |
| S4.7b | lead_W02b | light | 2237-2237 | 63 |
| S4.7b | follow_W09a | dark | 2257-2263 | 63 |
| S4.7b | lead_E02b | dark | 2199-2203 | 62 |
| S4.7b | lead_W08b | light | 2247-2253 | 61 |
| S4.7b | follow_C1 | light | 2221-2221 | 60 |
| S4.7b | lead_C1 | dark | 2223-2223 | 59 |
| S4.7b | lead_E01b | dark | 2207-2209 | 57 |
| S4.7b | lead_W10a | dark | 2259-2307 | 57 |
| S4.7b | follow_W09b | light | 2255-2255 | 56 |
| S4.7b | follow_E01b | light | 2207-2207 | 54 |
| S4.7b | lead_W00a | dark | 2229-2229 | 54 |
| S4.7b | lead_W01b | dark | 2235-2235 | 54 |
| S4.7b | lead_W09b | dark | 2255-2255 | 54 |
| S4.7b | follow_W00b | dark | 2231-2231 | 51 |
| S4.7b | follow_W10b | light | 2255-2257 | 50 |
| S4.7b | follow_W11a | light | 2265-2315 | 50 |
| S4.7b | lead_W10b | light | 2255-2257 | 49 |
| S4.7b | follow_W11b | light | 2253-2259 | 44 |
| S4.7b | lead_W12a | dark | 2259-2315 | 44 |
| S4.7b | lead_W11b | dark | 2255-2256 | 43 |
| S4.7b | lead_W12b | dark | 2259-2263 | 41 |
| S5.1 | lead_E04a | dark | 2397-2397 | 52 |
| S5.1 | lead_E03a | dark | 2397-2477 | 42 |
| S5.1 | follow_E03a | light | 2399-2477 | 42 |
| S6.9 | follow_W05a | dark | 3961-3961 | 102 |
| S6.9 | follow_W06a | light | 3965-3971 | 94 |
| S6.9 | lead_W05a | dark | 3959-3959 | 92 |
| S6.9 | lead_W06a | dark | 3963-3969 | 86 |
| S6.9 | follow_E07a | light | 3985-3987 | 81 |
| S6.9 | lead_E07a | dark | 3987-3989 | 76 |
| S6.9 | follow_W09a | dark | 3971-3973 | 60 |
| S6.9 | lead_W09a | dark | 3971-3971 | 58 |
| S8.3 | clone_lead_E03a | light | 4699-4767 | 46 |
| S8.3 | clone_follow_E03a | light | 4759-4767 | 44 |
| S8.4 | clone_lead_W04a | light | 4850-4970 | 43 |
| S9.8 | clone_follow_C0 | light | 5538-5614 | 70 |
| S9.8 | clone_follow_C1 | light | 5538-5614 | 55 |
| S9.9 | clone_lead_W02a | light | 5615-5781 | 69 |
| S9.9 | clone_follow_W02a | light | 5615-5781 | 66 |
| S9.9 | clone_follow_W01a | light | 5615-5781 | 51 |
| S9.9 | clone_lead_W01a | light | 5615-5781 | 50 |
| S9.9 | clone_lead_C1 | light | 5615-5781 | 49 |
| S9.9 | clone_follow_W00a | light | 5615-5781 | 42 |

## The machine

- **Before:** GPU 0%, 291 MiB; RAM 38 GB, 2 used, 35 available; disk 84 GB free (92%).
  - Running beside me: the rig agent's round 30 on the CPU (crowd spans, then `dance_clones.py` solving), and the crowd
    recast agent's three Blender builds (`m5_crowd_people.py`, `-t 2` each). No Eevee render.
- **After:** GPU 0 %, 291 MiB; RAM 3 GB used, 35 GB available; disk 83 GB free (92%); renders/m5/cameras 37 MB.
- **What I ran:** 4 Python workers for the computes and repairs, about 5 minutes a run, 3 runs. One workbench Blender
  (`-t 4`), after checking the GPU had no Eevee job.
- **`renders/m5/cameras/` is 30 MB** with `_pass1`.

## Proposals for the next decisions entry

1. **Take the second pass** as the animatic's cameras: 20 repaired and listed above, with the 3
   left as below.
2. **Clear the crowd from the crew's 2 m** (the layout's crew rule, applied to the solve) as the last repair, reported
   per shot. It's used in S2.1 (2 dancers), S2.5 (6 dancers), S4.7c (8 dancers), S8.3a (8 dancers). It doesn't fix S4.7 or S4.7b.
   - Better at the crowd's next round: move the 2015 slot rows off the class's lane lines (y ±2.5 and ±0.8 against
     the lanes at 0 and ±2.4), or keep crew circles round this pass's camera positions (config `camera_first` and
     `camera_last`).
3. **S4.7 and S4.7b (2015's whisper closes):** take the planned cameras (1.60 and 1.34 m) as a stated exception to
   the 2 m? Clearing 28-42 crowd dancers for the crew costs rule 2. Or clear the class's nearest couple too (the lane lock's rule, one couple more), or
   shoot the whisper from the slot's end.
4. **S6.9:** the tapes through the door can't share a frame with the whisper in lane 1. The options:
   - a one-beat insert after S6.9's cut (a lettered ID, S6.9a), from the camcorder's corner (the ballroom's
     prop_tapes);
   - the motif moved to a shot that stands near the +X/+Y corner (S9.2, the camcorder still recording);
   - the back-room door ajar (lit, the tapes not readable) in S6.9's background, which no camera in lane 1 holds
     either.
   Recommended: the insert.
5. **Question 19 to the human with the crowd counted:** 24 route (b) shots. The recommendation (a)
   stands: the crowd's small dark-skinned dancers in 2015 mediums are as many as the class's.

## Open questions

- **C16.** S4.7 and S4.7b, where crew space and rule 2 conflict:
  - an exception to the 2 m (1.60 and 1.34 m);
  - a static close instead of the round (its face turning, as C13 took for S2.5);
  - the crowd's slot ends moved back from lane 2 in chorus 1?
- **C17.** S6.9's tapes: the one-beat insert S6.9a from the camcorder corner, the motif moved to S9.2, or dropped from
  S6.9?
- **C18.** The crowd cleared from the crew's 2 m (S2.1, S2.5, S4.7c, S8.3a): accept it for the animatic? Or move those slots
  at the crowd's recast, which keeps role, sex and size but could also keep crew circles?
- **C19.** Rule 3 with the crowd: 26 shots now fail rule 3 at a key, against 14 in pass 1. Each has a dark-skinned or
  mixed-role dancer of 20 px or more seen only from behind, most of them crowd dancers; the class-only fails are listed
  under the checks. Decisions 84 applies rule 3 to background dancers. Is that meant for the crowd too?
  Holding it would mean turning the crowd's couples at the keys, or many more camera moves.
- **C20.** S4.2's repair stands at the slot's end on 229 mm. Its still is mostly his back, with the connection barely
  showing past his hip. Take it, or keep the
  profile insert with lane 1's couple cleared, crew space allowing?
- **C21.** S1.4 and S3.2b: the 2015 crowd now covers the Follow (0% readable). Both are camera-real wides. Accept,
  raise the camera, or clear a crowd couple from the sightline?
- **C23.** S9.2, S9.5 and S9.7: the clone floor covers the Follow and the main couple. Raise these cameras, clear
  the clones in her sightline (as the crew rule clears them), or accept that the clones are the picture there? S9.7's
  "hands joined" could be any clone couple's.
- **C24.** S8.3a's mezzanine watchers aren't in the rig (not_rig). The camera looks across the floor up at the -X rail,
  and the watchers wait on the crowd's next round.
- **C22.** S2.2's repair is 20% wider (31 mm) so the camcorder sits in the background. Does that serve the look test's
  mid-shot, or should the camcorder be held in the take's edit instead?
