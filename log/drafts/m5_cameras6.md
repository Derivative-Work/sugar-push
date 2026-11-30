# M5 stage 2, sixth pass: the cameras on rig rounds 35-37 (draft for the logs)

Agent draft, 2026-11-29, after decisions 105-113, for the lead to fold into the production log, AI changes and
decisions. Nothing is committed; no generation; no other agent's files touched.

## Inputs

- **The committed rig at 0c75ead:**
  - round 35's solve D (final and final_freeze re-solved, the whip at 348);
  - round 37's leaving couple E04b (`renders/m3/dance/door/leavers.npz`), on the door scene's clock over its own
    frames, carried into the door shots;
  - the grip switched off (round 37).
- **Every other span is unchanged** since pass 5. The hashes are in `config/m5_cameras.json` inputs.
- **The animatic's slice 4 (decisions 114)** added S11.6 on the coat (A30) and S11.3 and S11.6a opening on their own
  slot (A33).
- **The grip in rounds 38-39** moves arms and hands by up to about 10 cm, not bodies. So the cameras stand, and crew
  space and the hand check are re-run on these joints (below).

## C32 and C38: S4.7, his eyes out of frame through the words, the camcorder's red light in frame

**Three searches for S4.7** (`--whisper`, his mouth at her ear in frame, her face reading, no kiss reading at any
sampled words frame, crew space and rule 2 hard):

| Search | Cameras | Pass hard | Kept, re-measured at every words frame |
| --- | --- | --- | --- |
| the camcorder required (in a 40° cone), eyes free | 3,240 | 202 | all 30 kept read as a kiss in 17 of 39 frames and show his eyes in 39 (the kiss test wasn't hard in this run, so 202 is before it) |
| no camcorder, his eyes out (C32) | 2,144 | 16 | 0 kiss-free; the best: 1 kiss frame of 39, his eyes out in 36, words 38% |
| no camcorder, eyes free | 1,640 | 66 | 28 of the 30 kept are kiss-free; **taken** |

## S11.8 on round 35's whip at 348 (decisions 105, 109 Q148)

**The tests in every words frame:**
- his mouth within one of her head radii of her ear in frame;
- his mouth nearer her ear than her mouth in frame, and at least 0.9 of her head radius from her mouth;
- no back-to-lens with their heads overlapping.

A kiss reading in any frame of the words fails the camera (hard). The rig keeps the noses at least 27 cm apart.

| Shot | Words | Pass hard | Best camera | Words share | Kiss frames (words) | His eyes seen (words) | Her face | Crossings | Crew |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S4.7b | [109.9, 112.1] | 13 of 1632 (required motif missed: 0) | 215.9 mm at [8.27, -5.61, 2.6], crop [110.0, 0.0, 0.0] | 0.1 | 0 of 42 | 41 of 42 | 0.3 | 0 | 2.09 |
| S6.9 | [196.99, 199.0] | 343 of 1612 (required motif missed: 0) | 110.4 mm at [4.166, -7.159, 2.6], crop [110.0, 0.0, 0.0] | 0.59 | 0 of 41 | 40 of 41 | 0.66 | 0 | 4.02 |
| S7.2 | [204.3, 206.2] | 417 of 1620 (required motif missed: 0) | 110.3 mm at [4.301, -6.353, 2.6], crop [110.0, 0.0, 0.0] | 0.58 | 0 of 38 | 38 of 38 | 0.86 | 0 | 3.97 |
| S11.8 | [349.98, 351.9] | 45 of 1612 (required motif missed: 0) | 263.1 mm at [8.523, -11.972, 2.6], crop [110.0, 0.0, 0.0] | 0.54 | 0 of 39 | 38 of 39 | 0.53 | 7 | 3.59 |
| S4.7 | [100.97, 102.9] | 66 of 1640 (required motif missed: 0) | 110.4 mm at [3.713, -5.111, 2.6], crop [110.0, 0.0, 0.0] | 0.44 | 0 of 39 | 39 of 39 | 0.67 | 0 | 2.39 |

On the plan's camera, every frame:

"Every test" also wants his eyes out of frame, which is asked of S4.7 only (C32).

| Shot | Camera | Words frames | Every test | Mouth at ear, her face, no kiss | Mouth at ear | Face reads | His eyes in frame | Kiss reading |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S4.7 | whisper search | 39 | 0 | 17 | 27 | 29 | 39 | 0 |
| S4.7b | whisper search | 42 | (not asked) | 4 | 10 | 4 | 42 | 0 |
| S6.9 | whisper search | 40 | (not asked) | 24 | 35 | 27 | 40 | 0 |
| S7.2 | whisper search | 38 | (not asked) | 22 | 22 | 37 | 38 | 0 |
| S11.8 | whisper search | 39 | (not asked) | 22 | 37 | 24 | 39 | 0 |

| Shot | Cam | 1 Follow | 2 Dark in view | 3 Behind at keys | 4 Q19 (<40 px at 1280) | 5 Crew | 6 Cut | 7 Needs | Landmarks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S4.7 | close 110mm static | FAIL face 55% | ok 100% [3 crowd] | FAIL follow_W06b@last (161 deg, 54 px) | no class; crowd 0 of 3 under 40 | ok 2.4 m (lead_E05a) | off @101.0 (WHIP 99: beat 2.00 in) | ear FAIL; partner ok | camcorder out |
| S11.8 | close 263mm static | FAIL face 58% | exempt | ok | no class | ok 3.6 m (clone_follow_E01b) | off @349.0 (WHIP 348: beat 1.00 in) | ear FAIL | — |

## C34, C36, A23

| Shot | Cam | 1 Follow | 2 Dark in view | 3 Behind at keys | 4 Q19 (<40 px at 1280) | 5 Crew | 6 Cut | 7 Needs | Landmarks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S8.2 | wide 24mm static | ok figure 100% | exempt | ok | no class (camera-real) | ok 4.9 m (clone_follow_W00a) | anchor @228.0 | note eye | clock in, slot_line in |
| S8.3a | medium 35mm static (repair: raised2.25) | n/a | exempt | ok | no class | ok 2.4 m (clone_follow_E04b) | off @238.0 (SP 235: beat 3.00 in) | note eye | — |
| S11.4 | wide 24mm track | ok inview 100% | exempt | ok | no class | ok 7.0 m (lead1) | one @324.0 (SP 324: its 1) | push ok | slot_line in |
| S5.3 | insert 46mm static | ok part 100% | exempt | ok | no class | ok 2.4 m (stranger) | one @127.0 (walk_off 127: its 1) | note eye | coat_rack in, coat in |
| S5.4 | insert 50mm static | ok part 100% | exempt | ok | no class | ok 2.8 m (stranger) | off @129.0 (walk_off 127: beat 2.00 in) | note eye | coat_rack in, coat in |
| S5.5 | insert 75mm static | ok part 100% | exempt | ok | no class | ok 3.5 m (follow3) | off @131.0 (walk_off 127: beat 4.00 in) | note eye | door in |
| S11.3 | medium 43mm track (repair: az-10) | ok figure 100% | exempt | ok | no class | ok 2.0 m (clone_lead_W06a) | anchor @320.0 | cards ok; montage eye; anchor FAIL | — |
| S11.6 | insert 45mm static | n/a | exempt | ok | no class | ok 4.2 m (clone_lead_E01b) | off @332.0 (SP 330: beat 2.00 in) | note eye | coat_rack in, coat in |
| S11.6a | medium 41mm track (repair: clear_crowd) | ok figure 100% | exempt | ok | no class | ok 2.1 m (clone_lead_W08a) | one @336.0 (SP 336: its 1) | montage eye | — |

- **S8.2:** landmarks {"clock": "in", "slot_line": "in"} at 24.1 mm: the slot line and
  the clock both, so S8.3a keeps its own picture.
- **S11.4:** the Follow in view 100%, keys ['head/above/15px', 'head/above/15px'].
- **A23** (the third dancer, or anyone, between the lens and her hands, the coat or the handle; frames blocked of
  those sampled):
  - S5.3: {"hands_R": {"blocked": 0, "own_body": 6, "out": 0, "n": 21, "by": []}, "hands_L": {"blocked": 0, "own_body": 0, "out": 0, "n": 21, "by": []}, "coat": {"blocked": 0, "own_body": 0, "out": 0, "n": 21, "by": []}}
  - S5.4: {"hands_R": {"blocked": 0, "own_body": 8, "out": 0, "n": 21, "by": []}, "hands_L": {"blocked": 0, "own_body": 0, "out": 0, "n": 21, "by": []}, "coat": {"blocked": 0, "own_body": 0, "out": 0, "n": 21, "by": []}}
  - S5.5: {"hands_R": {"blocked": 0, "own_body": 12, "out": 0, "n": 41, "by": []}, "hands_L": {"blocked": 0, "own_body": 0, "out": 0, "n": 41, "by": []}, "handle": {"blocked": 0, "own_body": 0, "out": 0, "n": 41, "by": []}}
- **S11.6** (A30): 45.0 mm at [4.45, -13.75, 1.55], landmarks {"coat_rack": "in", "coat": "in"}, crew 4.21 m.
- **S11.3, S11.6a** (A33): az-10 and clear_crowd; first frames open on their own slot.

## The hand check: joined hands at 12 px and over (decisions 110 A27, the grip's re-render list)

A couple's hands count as joined where a lead's and his follow's wrists are within 25 cm (a joined hold's wrists sit 11-16 cm apart). Size is the hand's 18 cm in
pixels at 1280x704. 66 computed shots show a joined hand at 12 px or more. The class's couples are
named; clone couples are counted.

| Shot | Largest (px) | Couples at 12 px+ | The class's |
| --- | --- | --- | --- |
| S6.4 | 286.8 | 2 | lead0+follow2, lead1+follow3 |
| S5.8a | 285.1 | 3 | lead0+follow1, lead1+follow2, lead2+follow3 |
| S4.2 | 282.4 | 8 | lead2+follow3, lead3+follow4, lead4+follow5, lead5+follow6, lead_C3+follow_C3, lead_E13a+follow_E13a, lead_W12a+follow_W12a, lead_W13a+follow_W13a |
| S9.8 | 280.4 | 4 | lead0+follow2, lead1+follow3 |
| S12.2a | 241.4 | 4 | lead0+follow2, lead1+follow3 |
| S3.2 | 198.1 | 15 | lead2+follow3, lead3+follow4, lead4+follow5, lead5+follow6, lead_C3+follow_C3, lead_E07a+follow_E07a, lead_E08a+follow_E08a, lead_E09a+follow_E09a, lead_E10a+fo |
| S2.5 | 183.4 | 9 | lead3+follow3, lead4+follow4, lead5+follow5, lead6+follow6, lead_C3+follow_C3, lead_W10a+follow_W10a, lead_W11a+follow_W11a, lead_W12a+follow_W12a, lead_W13a+fo |
| S6.2 | 173.7 | 5 | lead1+follow3, lead2+follow4, lead3+follow5, lead4+follow6, lead5+follow0 |
| S4.7b | 157.5 | 5 | lead2+follow3, lead_W05a+follow_W05a, lead_W06a+follow_W06a, lead_W06b+follow_W06b, lead_W07b+follow_W07b |
| S7.2 | 154.1 | 1 | lead1+follow3 |
| S11.8 | 151.9 | 5 | lead1+follow3 |
| S4.7 | 151.7 | 3 | lead2+follow3, lead_W06a+follow_W06a, lead_W07a+follow_W07a |
| S6.9 | 148.2 | 2 | lead1+follow3, lead_W05a+follow_W05a |
| S2.3 | 131.8 | 19 | lead3+follow3, lead4+follow4, lead_W05b+follow_W05b, lead_W06a+follow_W06a, lead_W06b+follow_W06b, lead_W07a+follow_W07a, lead_W07b+follow_W07b, lead_W08a+follo |
| S3.2a | 130.0 | 21 | lead0+follow1, lead1+follow2, lead2+follow3, lead3+follow4, lead4+follow5, lead5+follow6, lead_C0+follow_C0, lead_C3+follow_C3, lead_E09a+follow_E09a, lead_E10a |
| S2.1 | 122.6 | 18 | lead3+follow3, lead4+follow4, lead5+follow5, lead6+follow6, lead_C3+follow_C3, lead_E10a+follow_E10a, lead_E11a+follow_E11a, lead_E12a+follow_E12a, lead_E13a+fo |
| S6.8a | 121.6 | 2 | lead0+follow2, lead1+follow3 |
| S6.3 | 115.8 | 6 | lead1+follow3, lead2+follow4, lead3+follow5, lead4+follow6, lead5+follow0, lead_E07a+follow_E07a |
| S8.3 | 115.2 | 8 | lead0+follow2, lead1+follow3 |
| S5.8 | 114.5 | 5 | lead2+follow3, lead3+follow4, lead4+follow5, lead5+follow6, lead_E07a+follow_E07a |
| S5.1 | 111.8 | 10 | lead0+follow1, lead1+follow2, lead2+follow3, lead_C0+follow_C0, lead_C1+follow_C1, lead_E01a+follow_E01a, lead_E01b+follow_E01b, lead_E02a+follow_E02a, lead_E03 |
| S6.8 | 111.7 | 8 | lead1+follow3, lead2+follow4, lead3+follow5, lead4+follow6, lead5+follow0, lead6+follow1, lead_W06a+follow_W06a, lead_W09a+follow_W09a |
| S4.6 | 108.8 | 12 | lead2+follow3, lead_W00a+follow_W00a, lead_W00b+follow_W00b, lead_W01a+follow_W01a, lead_W01b+follow_W01b, lead_W02a+follow_W02a, lead_W02b+follow_W02b, lead_W0 |
| S12.1 | 107.6 | 8 | lead0+follow2, lead1+follow3 |
| S2.7 | 105.1 | 17 | lead3+follow3, lead4+follow4, lead5+follow5, lead6+follow6, lead_C3+follow_C3, lead_E09a+follow_E09a, lead_E10a+follow_E10a, lead_E11a+follow_E11a, lead_E11b+fo |
| S2.8 | 95.9 | 17 | lead3+follow3, lead4+follow4, lead5+follow5, lead6+follow6, lead_C3+follow_C3, lead_E07a+follow_E07a, lead_E08a+follow_E08a, lead_E09a+follow_E09a, lead_E09b+fo |
| S9.9 | 95.8 | 3 | — |
| S2.2 | 90.5 | 23 | lead3+follow3, lead4+follow4, lead5+follow5, lead6+follow6, lead_C3+follow_C3, lead_E08a+follow_E08a, lead_E09a+follow_E09a, lead_E10a+follow_E10a, lead_E11a+fo |
| S9.7 | 80.8 | 16 | lead2+follow4, lead3+follow5 |
| S3.2b | 80.5 | 28 | lead0+follow1, lead1+follow2, lead2+follow3, lead3+follow4, lead4+follow5, lead_E01a+follow_E01a, lead_E01b+follow_E01b, lead_E02a+follow_E02a, lead_E02b+follow |
| S6.2a | 79.9 | 6 | lead0+follow2, lead1+follow3, lead2+follow4, lead3+follow5, lead4+follow6, lead5+follow0 |
| S12.3 | 76.3 | 8 | lead1+follow3 |
| S4.5 | 71.7 | 12 | lead0+follow1, lead1+follow2, lead2+follow3, lead_C0+follow_C0, lead_C1+follow_C1, lead_E01a+follow_E01a, lead_E01b+follow_E01b, lead_E02a+follow_E02a, lead_E02 |
| S7.3 | 69.0 | 1 | lead1+follow3 |
| S8.4 | 65.3 | 12 | lead0+follow2, lead1+follow3 |
| S7.5 | 60.4 | 1 | lead1+follow3 |
| S11.2 | 59.0 | 12 | lead5+follow0, lead6+follow1 |
| S12.2 | 57.7 | 11 | lead0+follow2, lead1+follow3 |
| S9.5 | 57.1 | 24 | lead1+follow3, lead2+follow4, lead3+follow5, lead4+follow6 |
| S11.3 | 56.2 | 14 | lead4+follow6, lead5+follow0, lead6+follow1 |
| S11.1 | 53.8 | 24 | lead2+follow4, lead3+follow5 |
| S11.6a | 53.6 | 18 | lead3+follow5, lead4+follow6 |
| S8.1 | 47.5 | 15 | lead0+follow2, lead1+follow3 |
| S9.2 | 45.6 | 24 | lead3+follow5, lead4+follow6, lead5+follow0, lead6+follow1 |
| S4.3 | 45.2 | 5 | lead_C0+follow_C0, lead_C1+follow_C1, lead_W00a+follow_W00a, lead_W00b+follow_W00b, lead_W01a+follow_W01a |
| S4.6a | 45.2 | 21 | lead1+follow2, lead2+follow3, lead3+follow4, lead4+follow5, lead_E03a+follow_E03a, lead_E03b+follow_E03b, lead_E04a+follow_E04a, lead_E04b+follow_E04b, lead_E05 |
| S4.1 | 43.7 | 19 | lead0+follow1, lead1+follow2, lead2+follow3, lead_C0+follow_C0, lead_C1+follow_C1, lead_E01a+follow_E01a, lead_E01b+follow_E01b, lead_E02a+follow_E02a, lead_E03 |
| S1.4 | 43.6 | 28 | lead3+follow3, lead4+follow4, lead5+follow5, lead6+follow6, lead_E04b+follow_E04b, lead_E05b+follow_E05b, lead_E06a+follow_E06a, lead_E06b+follow_E06b, lead_E07 |
| S6.5 | 38.3 | 2 | lead4+follow6, lead5+follow0 |
| S3.1 | 37.9 | 21 | lead_E07a+follow_E07a, lead_E07b+follow_E07b, lead_E08a+follow_E08a, lead_E08b+follow_E08b, lead_E09a+follow_E09a, lead_E09b+follow_E09b, lead_E10a+follow_E10a, |
| S11.7a | 30.3 | 26 | lead1+follow3, lead2+follow4, lead3+follow5, lead4+follow6, lead5+follow0, lead6+follow1 |
| S4.7a | 30.1 | 26 | lead1+follow2, lead2+follow3, lead3+follow4, lead4+follow5, lead5+follow6, lead6+follow0, lead_E04a+follow_E04a, lead_E04b+follow_E04b, lead_E05a+follow_E05a, l |
| S7.1 | 28.4 | 3 | lead1+follow3, lead2+follow4, lead3+follow5 |
| S6.2b | 27.3 | 8 | lead1+follow3, lead2+follow4, lead3+follow5, lead4+follow6, lead_E07a+follow_E07a, lead_W05a+follow_W05a, lead_W06a+follow_W06a, lead_W09a+follow_W09a |
| S6.7 | 26.3 | 7 | lead3+follow5, lead4+follow6, lead5+follow0, lead6+follow1, lead_E07a+follow_E07a, lead_W06a+follow_W06a, lead_W09a+follow_W09a |
| S6.1 | 24.0 | 7 | lead1+follow3, lead2+follow4, lead4+follow6, lead_E07a+follow_E07a, lead_W05a+follow_W05a, lead_W06a+follow_W06a, lead_W09a+follow_W09a |
| S8.2 | 22.0 | 16 | lead0+follow2, lead1+follow3, lead2+follow4 |
| S4.4 | 21.9 | 16 | lead1+follow2, lead2+follow3, lead3+follow4, lead_E04a+follow_E04a, lead_E05a+follow_E05a, lead_E05b+follow_E05b, lead_E06a+follow_E06a, lead_E06b+follow_E06b,  |
| S2.4 | 21.8 | 15 | lead2+follow2, lead3+follow3, lead4+follow4, lead_E05a+follow_E05a, lead_E05b+follow_E05b, lead_E06a+follow_E06a, lead_E06b+follow_E06b, lead_E07a+follow_E07a,  |
| S11.7 | 20.7 | 15 | lead1+follow3, lead2+follow4, lead3+follow5 |
| S11.4 | 20.3 | 18 | lead0+follow2, lead1+follow3, lead2+follow4 |
| S1.2 | 20.2 | 15 | lead1+follow1, lead2+follow2, lead3+follow3, lead_E04a+follow_E04a, lead_E05a+follow_E05a, lead_E06a+follow_E06a, lead_E07a+follow_E07a, lead_W03b+follow_W03b,  |
| S4.7c | 19.1 | 13 | lead3+follow4, lead4+follow5, lead_E07a+follow_E07a, lead_E08a+follow_E08a, lead_E08b+follow_E08b, lead_E09a+follow_E09a, lead_E09b+follow_E09b, lead_E10b+follo |
| S5.7 | 16.4 | 3 | lead0+follow1, lead1+follow2, lead3+follow4 |
| S1.1 | 16.2 | 9 | lead0+follow0, lead_C0+follow_C0, lead_C1+follow_C1, lead_E01a+follow_E01a, lead_E01b+follow_E01b, lead_E02a+follow_E02a, lead_E02b+follow_E02b, lead_W01a+follo |
| S6.6 | 15.3 | 6 | lead1+follow3, lead2+follow4, lead3+follow5, lead_E07a+follow_E07a, lead_W05a+follow_W05a, lead_W06a+follow_W06a |

## Summary

{"computed": 78, "paper": 12, "1_follow": {"pass": 52, "fail": 16, "n/a": 10}, "2_dark": {"pass": 46, "fail": 2, "exempt": 30}, "3_behind": {"pass": 52, "fail": 26, "small_only": 11, "overheads_above": 3}, "5_crew": {"pass": 78, "fail": 0}, "6_cut": {"anchor": 16, "rotation": 3, "one": 24, "off": 35}, "7_needs": {"ok": 45, "fail": 8, "by_eye": 51}, "landmarks": {"pass": 73, "fail": 5}, "required": {"pass": 8, "fail": []}, "hard_fail": ["S5.2", "S5.6"], "unrepaired": ["S5.2", "S5.6"]}

- **Hard fails:** S5.2, S5.6.
- **Repairs:**

| Shot | Missed | Repair |
| --- | --- | --- |
| S1.3 | 5_crew | raised2.25 |
| S2.1 | 5_crew | clear_crowd |
| S2.2 | 5_crew, required | toward_camcorder_0.35_az-10_lens0.8 |
| S2.3 | 2_dark | search_without_toward |
| S2.5 | 5_crew | back1.5+clear_crowd |
| S3.2 | 5_crew | otherside_az+10 |
| S3.2a | 5_crew | back0.1 |
| S3.2b | 5_crew | raised0.75_back0.1 |
| S4.1 | 5_crew | otherside_az-10 |
| S4.3 | 5_crew | otherside |
| S4.6 | 5_crew | az+20 |
| S4.7c | 5_crew | raised3 |
| S5.2 | 2_dark | none of 29 |
| S5.6 | 2_dark | none of 5 |
| S5.8 | 2_dark, 5_crew | az+20 |
| S6.2a | 5_crew | back0.1 |
| S7.6 | 2_dark | search_wider_raised |
| S8.3 | 5_crew | otherside_az-10 |
| S8.3a | 5_crew | raised2.25 |
| S8.4 | 5_crew | otherside_az-10 |
| S9.8 | 5_crew | otherside |
| S11.1 | 5_crew | clear_crowd |
| S11.2 | 5_crew | clear_crowd |
| S11.3 | 5_crew | az-10 |
| S11.6a | 5_crew | clear_crowd |
| S12.1 | 5_crew | otherside_az-10 |
| S12.2 | 5_crew | otherside_az-10 |
| S12.2a | 5_crew | az+10 |

- **Question 19:** 27 route (b) shots with a flagged dancer, 196
  dancer-shots (class 73, crowd 123).
- **Banned figures:** 0 shots.

## What met and what didn't

- **C32 (S4.7, his eyes out of frame): not met.** 16 of 2,144 cameras pass the hard rules with it, and none is kiss-free
  at every words frame. The best reads as a kiss in 1 of 39 frames, with his eyes out of frame in 36.
- **C38 (S4.7's camcorder in frame): not met.** It was asked as required. I dropped the requirement for the camera taken,
  so the checks' "required: 8 pass" does not count it. With it required, all 30 cameras kept (of 202 that passed before
  the kiss test) read as a kiss in 17 of 39 words frames and show his eyes in all 39. The other 172 weren't re-measured.
- **S4.7 as taken:** 110 mm at (3.71, -5.11, 2.6), crew 2.39 m with eight crowd dancers cleared (C18), no kiss reading
  in any of 39 words frames. His eyes are in frame in all 39, so it passes every test in 0 frames, and his mouth is at
  her ear with her face reading in 17.
  - I chose kiss-free over C32 because decisions 105 says never a kiss. That is the lead's to confirm (C39).
  - This is the third set of S4.7 searches. I relaxed the eyes test after the first two failed.
- **The kiss test is hard for every whisper** (decisions 105), re-measured at every words frame. The searches sample
  every second frame, so a kiss frame could slip between: it did in S4.7's C32 camera.
- **Pass 5's whisper cameras read as a kiss** in 13 of 39 words frames (S4.7), 14 of 42 (S4.7b), 6 of 41 (S6.9) and 17 of
  38 (S7.2), by this test. The animatic's camera snapshot is pass 5 (ff643d1), so its renders carry them.
- **S11.8 on round 35's whip:** 263 mm at (8.52, -11.97, 2.6). No kiss reading in 39 words frames; his mouth at her ear
  with her face in 22 (56%). A clone head is in front of hers in 7 sampled frames. The Follow's face check fails (58%).
- **S6.9 and S7.2** keep 24 of 40 and 22 of 38 words frames. **S4.7b drops to 4 of 42:** 9 of the 13 cameras refined are
  kiss-free and the best shows the whisper in 10% of the words.
- **C34: met.** S8.2 at 24 mm (28 in pass 5) holds lane 1's slot line and the clock, so S8.3a keeps its own picture.
- **C36: met.** S11.4 has the Follow in view at both keys and in every sampled frame.
- **A23: met, after two errors of mine.** My first version passed S5.5 only because the repair removed the third dancer and
  the leaving couple from the shot, and S5.3 and S5.4 because her own body covered her hand (her right hand in 16 of 21
  frames in S5.3, her left in 19 of 21 in S5.4). My second put S5.3 and S5.4 in the +X corner, where the stills showed the
  rack's other coats and the podium in front of her hand: props are not in the raster.
  - With him drawn, the cameras from before this pass's repairs had him in front of her right hand, the coat or the handle
    in 5 to 19 of the frames sampled (S5.3: hand 5 of 11, coat 8 of 11; S5.4: 6 and 7 of 11; S5.5: 19, 10 (left hand) and
    16 of 21).
  - The script now never clears or hides a scene's own people from a `clear_of` shot, needs each target in frame in at
    least 80% of frames, and counts her own body separately.
  - **S5.3 and S5.4** are raised, from the hall side of the rack, where the coat faces (2.3 and 2.8 m up), off the
    podium's sightline. **S5.5** is in the door's +X corner. All are 2 m or more from the doorman's mark.
  - Nobody but her covers a target point (her hands, the coat's, the handle's) in any of the three. Her own body covers her
    right hand in 6 of 21 frames (S5.3), 8 of 21 (S5.4) and 12 of 41 (S5.5).
  - **By eye, from one still each:** S5.4 and S5.5 read (S5.5 has the podium in its lower right corner). **S5.3 doesn't
    fully:** her hand on the hook is clear, but the third dancer overlaps her side and most of the coat is behind her. The
    test is of points, so a camera that shows more of the coat may need another search (C46).
  - Props aren't in the raster, so no check sees the rack's other coats, the podium or the doorman.
- **S11.6 (A30): computed.** 45 mm on the coat where A20 moved it. Its `coat_rack` landmark was still at the rack's old
  place in the script, 0.43 m off; S1.3's and S5.x's landmark checks now use the right one.
- **S11.3, S11.6a (A33):** each opens on its own slot. I read "their start shifts one frame" as the slot starting at the
  shot's first frame; the shot's frames don't move, so S11.2 and S11.3 leave no gap.
- **S12.1 and S12.2a also changed** (no task of this pass asks for them): `final`, `final_freeze` and their crowds have new
  hashes since pass 5 (rig round 35), and S12.1's first passing repair is now on the other side of the slot, where its old
  one had the crowd cleared. I didn't look further.
- **S5.2 and S5.6:** hard rule 2 fails (0% and 80%), to be re-checked after round 38 as asked.

## The doorman (found in this pass)

He is a staged person at (7.45, -14.55) and is not in the joints, so the crew-space check doesn't count him and the raster
doesn't show him as an occluder. Pass 5's S5.6 and S5.7 cameras are 1.2 and 1.3 m from his mark, under the 2 m rule
(S5.5's in this pass is 2.2 m). I left S5.6 and S5.7 alone: S5.6 waits for round 38, and S5.7 wasn't asked for.

## Proposals

1. Take pass 6's cameras, with C39 decided first for S4.7.
2. C38: a one-beat insert of the camcorder after S4.7, or its red light in S4.7a's wide (which doesn't hold it today).
3. Add the doorman's mark to the crew check, and move S5.6 and S5.7 2 m off him when round 38 lands.

## Open questions

- **C39.** S4.7: kiss-free with his eyes in frame (taken), or his eyes out of frame with one frame that reads as a kiss in
  the projected test? And is C38 to be met by an edit insert?
- **C40.** S4.7 shows the whisper in 17 of 39 words frames. Enough for the animatic, or should the rig's lean change as
  S11.8's did?
- **C41.** S4.7b shows it in 4 of 42 (pass 5's 14 of 42 kiss frames). Hold the kiss rule (taken), or a new lean there too?
- **C42.** S11.8: a clone head is in front of hers in 7 sampled words frames. Accept it (the clone floor), or clear a clone
  couple?
- **C43.** S8.2 at 24 mm: is the wider view fine for the balcony wide? It is camera-real.
- **C44.** The animatic re-renders S4.7, S4.7b, S6.9, S7.2, S11.8, S8.2, S11.4, S5.3-S5.5, S11.3, S11.6, S11.6a and
  S12.1, S12.2a. Did it want pass 5's S12.1 and S12.2a kept?
- **C45.** S5.6 and S5.7 against the doorman's mark (above): does the 2 m rule cover the staged people?
- **C46.** S5.3: is her hand at the hook enough, or should the coat itself be in view past the third dancer?


## The full checks table (sixth pass)

| Shot | Cam | 1 Follow | 2 Dark in view | 3 Behind at keys | 4 Q19 (<40 px at 1280) | 5 Crew | 6 Cut | 7 Needs | Landmarks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S1.1 | wide 24mm static | n/a | ok 100% [follow0, follow4, lead1] | ok; small (<20 px): 15 | **follow4 5/8**; **lead1 8/11**; **follow0 9/14**; crowd 29 of 29 under 40 (camera-real) | ok 9.6 m (follow_E01b) | off @-0.36 (before the dance) | note eye | door in |
| S1.2 | wide 28mm static | ok figure 100% | ok 100% [follow1, follow2, follow4, lead1, lead4, lead5] | ok; small (<20 px): 7 | **lead5 7/11**; **follow4 8/12**; **lead4 8/12**; **follow2 12/18**; **lead1 15/22**; **follow1 15/22**; crowd 42 of 42 under 40 (camera-real) | ok 5.0 m (follow_W00a) | one @8.0 (the phrase's 1) | note eye | clock in |
| S1.3 | medium 30mm static (repair: raised2.25) | ok figure 100% | exempt | ok | no class | ok 2.2 m (lead_E01a) | off @12.0 (before 0: beat 12.00 in) | note eye | coat_rack in, coat in |
| S1.4 | medium 32mm static | FAIL figure 0% | ok 100% [follow2, follow4, lead1, lead4, lead5 + 4 crowd] | FAIL lead_E11b@first (113 deg, 21 px); lead_E11b@last (112 deg, 21 px); small (<20 px): 14 | **lead1 7/11**; **follow2 8/12**; **lead4 10/15**; **follow4 10/15**; **lead5 11/17**; crowd 33 of 33 under 40 (camera-real) | ok 4.5 m (follow_E13b) | one @16.0 (starter 16: its 1) | note eye | camcorder in |
| S2.1 | medium 42mm track (repair: clear_crowd) | ok figure 100% | ok 100% [follow4, lead4, lead5 + 3 crowd] hid follow2 | FAIL lead_W09a@first (117 deg, 27 px); small (<20 px): 2 | **lead5 27/40**; **lead4 40/59**; follow4 40/61; crowd 11 of 11 under 40 | ok 2.1 m (lead_E04a) | one @20.0 (UAP 20: its 1) | partner ok; note eye | — |
| S2.2 | medium 31mm track (repair: toward_camcorder_0.35_az-10_lens0.8) | ok face 90% | ok 100% [follow4 + 2 crowd] hid follow2 | FAIL follow_E08a@first (110 deg, 30 px); follow4@last (167 deg, 32 px); follow_E08a@last (112 deg, 29 px); small (<20 px): 5 | **follow4 30/46**; crowd 15 of 15 under 40 | ok 2.1 m (follow_E05a) | one @26.0 (SP 26: its 1) | push ok; note eye | camcorder in |
| S2.3 | close 50mm follow_face (repair: search_without_toward) | ok face 100% | ok 100% [follow4 + 9 crowd] hid follow2 | FAIL follow4@first (140 deg, 54 px); follow_W09b@first (132 deg, 27 px); follow_W11a@first (115 deg, 22 px); lead_W10a@first (113 deg, 27 px); follow_W05b@last (146 deg, 29 px) | follow4 54/81; crowd 12 of 12 under 40 | ok 2.1 m (lead_E05a) | anchor @31.0 | note eye | — |
| S2.4 | wide 24mm static | ok figure 100% | ok 100% [follow2, follow4, lead4] | ok; small (<20 px): 7; above: 8 dancers | **follow2 15/23**; **follow4 15/23**; **lead4 16/23**; crowd 13 of 13 under 40 (camera-real) | ok 7.2 m (lead3) | off @35.0 (XLSP 32: beat 3.00 in) | travel ok | — |
| S2.5 | close 128mm static (repair: back1.5+clear_crowd) | FAIL figure 76% | ok 100% [follow4, lead4, lead5 + 3 crowd] hid follow1,lead1 | FAIL lead5@first (148 deg, 65 px); lead_W10a@first (111 deg, 55 px); lead_W10a@last (112 deg, 55 px) | lead5 64/96; lead4 86/128; follow4 88/132; crowd 1 of 3 under 40 | ok 2.1 m (lead2) | anchor @39.0 | ear FAIL | dj_booth in, dj_monitor in |
| S2.6 | insert 45mm static | n/a | exempt | ok | no class | ok 2.2 m (follow_E05b) | off @44.0 (WHIP 40: beat 4.00 in) | note eye | hall_window out, apartment_window in |
| S2.7 | medium 40mm track | ok figure 100% | ok 100% [follow4, lead5 + 4 crowd] hid follow2 | FAIL follow_E10b@first (113 deg, 21 px); follow_E08a@last (113 deg, 36 px) | **lead5 26/39**; **follow4 38/57**; crowd 13 of 13 under 40 | ok 2.1 m (follow_W05a) | anchor @47.0 | turn ok | — |
| S2.8 | medium 37mm track | ok face 87% | ok 100% [follow4, lead4, lead5 + 3 crowd] hid follow2 | FAIL follow_E08a@first (115 deg, 32 px); small (<20 px): 3 | **lead5 25/38**; **follow4 36/54**; **lead4 37/56**; crowd 9 of 10 under 40 | ok 2.0 m (follow_W05a) | off @51.0 (TUCK 48: beat 3.00 in) | anchor ok | — |
| S3.1 | wide 28mm pan | ok inview 100% | ok 100% [follow0, follow1, follow2, follow4, lead1, lead4, lead5 + 1 crowd] | ok; small (<20 px): 16 | **follow0 6/9**; **follow1 6/9**; **lead1 6/10**; **follow2 6/10**; **follow4 8/13**; **lead4 10/14**; **follow5 10/15**; **lead5 12/18**; crowd 56 of 56 under 40 (camera-real) | ok 4.0 m (follow_C3) | rotation @54.0 | rotation ok | instructor in |
| S3.2 | insert 67mm track (repair: otherside_az+10) | ok part 100% | ok 100% [follow4, lead4 + 3 crowd] hid follow2,lead1 | ok | follow5 42/63; lead4 44/66; follow4 62/93; crowd 5 of 5 under 40 | ok 2.1 m (lead_E04a) | rotation @58.25 | partner ok; hands_taken ok | — |
| S3.2a | medium 94mm pan (repair: back0.1) | n/a | ok 100% [follow1, follow4, lead1, lead4, lead5 + 5 crowd] | FAIL follow4@first (159 deg, 32 px); lead5@last (123 deg, 24 px); follow_W11b@last (111 deg, 20 px) | **lead5 24/36**; **lead4 28/42**; **follow4 32/49**; lead1 52/77; follow1 73/109; crowd 6 of 9 under 40 | ok 2.8 m (follow_C1) | anchor @65.0 | note eye | — |
| S3.2b | wide 31mm static (repair: raised0.75_back0.1) | ok part 100% | ok 100% [follow0, follow1, follow2, follow4, lead1, lead4, lead5 + 7 crowd] | FAIL follow1@first (112 deg, 22 px); follow_E01a@first (131 deg, 46 px); lead_E04b@first (174 deg, 21 px); follow_E01a@last (130 deg, 48 px); small (<20 px): 25 | **lead5 8/12**; **follow5 9/14**; **lead4 9/14**; **follow4 11/17**; **follow0 12/17**; **follow2 16/24**; **lead1 17/25**; **follow1 22/34**; crowd 42 of 45 under 40 (camera-real) | ok 2.2 m (follow_E01b) | off @69.0 (LSP 66: beat 3.00 in) | note eye | — |
| S4.1 | wide 32mm track (repair: otherside_az-10) | ok figure 100% | ok 100% [follow1, follow2, lead1 + 4 crowd] hid follow4,lead4 | FAIL follow_W05a@first (118 deg, 30 px); follow_W05a@last (122 deg, 30 px); small (<20 px): 2 | **follow1 16/23**; **lead1 20/30**; **follow2 21/31**; crowd 20 of 20 under 40 (camera-real) | ok 2.1 m (lead_W08a) | one @72.0 (SP 72: its 1) | cards ok; push ok | — |
| S4.2 | insert 99mm track | ok part 100% | ok 100% [follow4, lead4, lead5 + 1 crowd] hid follow2,lead1 | ok | lead4 61/91; follow5 64/96; follow4 96/145; crowd 1 of 1 under 40 | ok 2.1 m (lead_E04a) | anchor @76.0 | cards ok; hands_joined ok | — |
| S4.3 | insert 58mm track (repair: otherside) | ok part 100% | ok 100% [follow1, follow2, lead1 + 2 crowd] hid follow4 | FAIL lead_C0@last (144 deg, 32 px) | **follow1 37/56**; follow2 55/83; lead1 60/90; crowd 3 of 4 under 40 | ok 2.0 m (follow5) | one @80.0 (the phrase's 1) | cards ok; anchor ok | — |
| S4.4 | wide 24mm static | ok figure 100% | ok 100% [follow2, follow4, lead1] | ok; small (<20 px): 6; above: 10 dancers | **follow4 15/23**; **follow2 15/23**; **lead1 16/24**; crowd 14 of 14 under 40 (camera-real) | ok 7.0 m (lead2) | one @84.0 (TUCK 84: its 1) | note eye | — |
| S4.5 | medium 40mm static | ok figure 100% | ok 100% [follow1, follow2, lead1 + 2 crowd] | FAIL follow1@first (111 deg, 25 px); lead1@first (124 deg, 32 px); lead_E03a@first (125 deg, 23 px); lead1@last (122 deg, 32 px); lead_E03a@last (122 deg, 23 px); lead_E04a@last (133 deg, 28 px); small (<20 px): 2 | **follow1 25/38**; **follow2 28/42**; **lead1 32/48**; crowd 9 of 10 under 40 | ok 2.0 m (follow_W06b) | anchor @88.0 | note eye | door in, exit_sign in |
| S4.6 | medium 51mm track (repair: az+20) | ok face 100% | ok 100% [lead1 + 7 crowd] hid follow4 | FAIL follow_W03b@first (132 deg, 25 px); follow_W05a@first (157 deg, 50 px); lead_W04a@first (125 deg, 38 px); follow_W02b@last (122 deg, 23 px); follow_W05a@last (154 deg, 54 px); lead_W04a@last (123 deg, 39 px); small (<20 px): 2 | lead1 47/71; crowd 9 of 11 under 40 | ok 2.3 m (follow_E08a) | off @92.0 (SP 90: beat 2.00 in) | push ok | — |
| S4.6a | wide 40mm pan | ok figure 100% | ok 100% [follow2, follow4, lead1, lead4 + 3 crowd] | FAIL lead1@first (168 deg, 22 px); follow_W04a@first (125 deg, 31 px); lead_W05a@first (143 deg, 27 px); lead1@last (169 deg, 22 px); follow_W04a@last (126 deg, 30 px); lead_W05a@last (144 deg, 27 px); small (<20 px): 15 | **lead4 16/24**; **follow5 17/25**; **follow4 19/29**; **follow2 20/31**; **lead1 22/33**; crowd 18 of 18 under 40 (camera-real) | ok 4.4 m (lead_W03b) | anchor @96.0 | travel ok | — |
| S4.7 | close 110mm static | FAIL face 55% | ok 100% [3 crowd] | FAIL follow_W06b@last (161 deg, 54 px) | no class; crowd 0 of 3 under 40 | ok 2.4 m (lead_E05a) | off @101.0 (WHIP 99: beat 2.00 in) | ear FAIL; partner ok | camcorder out |
| S4.7a | wide 26mm static | FAIL figure 95% | ok 100% [follow0, follow2, follow4, lead1, lead4, lead5 + 1 crowd] | FAIL lead_W05a@first (149 deg, 22 px); lead_W05a@last (149 deg, 22 px); small (<20 px): 29 | **follow0 11/17**; **lead5 11/17**; **lead4 12/19**; **follow5 13/20**; **follow4 14/21**; **follow2 15/22**; **lead1 17/25**; crowd 31 of 31 under 40 (camera-real) | ok 4.7 m (lead_W05b) | one @104.0 (the phrase's 1) | class_push ok | camcorder out |
| S4.7b | close 216mm static | FAIL face 67% | ok 100% [3 crowd] | FAIL follow_W05a@first (155 deg, 90 px); follow_W06b@first (168 deg, 70 px); follow_W05a@last (155 deg, 90 px); follow_W06b@last (167 deg, 70 px) | no class; crowd 0 of 3 under 40 | ok 2.1 m (follow_E03b) | off @110.0 (WHIP 107: beat 3.00 in) | ear FAIL | — |
| S4.7c | wide 24mm static (repair: raised3) | FAIL figure 0% | ok 100% [follow0, follow4, lead4, lead5] | ok; small (<20 px): 18 | **follow0 7/11**; **lead5 9/13**; **follow5 10/15**; **lead4 10/16**; **follow4 12/19**; crowd 35 of 35 under 40 (camera-real) | ok 2.7 m (lead_E02a) | off @116.0 (LSP 115: beat 1.00 in) | note eye | string_lights in |
| S5.1 | medium 62mm static | ok face 100% | ok 100% [follow2 + 4 crowd] hid follow4,lead4 | FAIL follow2@last (138 deg, 49 px) | follow2 47/70; crowd 4 of 6 under 40 | ok 2.3 m (lead_W07a) | anchor @120.0 | note eye; partner ok | — |
| S5.2 | medium 35mm pan | ok figure 100% | FAIL 0% [] | ok | no class | ok 3.7 m (stranger) | off @124.0 (SP 121: beat 3.00 in) | note eye | door_sign in, door in |
| S5.3 | insert 46mm static | ok part 100% | exempt | ok | no class | ok 2.4 m (stranger) | one @127.0 (walk_off 127: its 1) | note eye | coat_rack in, coat in |
| S5.4 | insert 50mm static | ok part 100% | exempt | ok | no class | ok 2.8 m (stranger) | off @129.0 (walk_off 127: beat 2.00 in) | note eye | coat_rack in, coat in |
| S5.5 | insert 75mm static | ok part 100% | exempt | ok | no class | ok 3.5 m (follow3) | off @131.0 (walk_off 127: beat 4.00 in) | note eye | door in |
| S5.6 | close 60mm static | ok face 100% | FAIL 80% [1 crowd] | ok | no class; crowd 0 of 1 under 40 | ok 2.5 m (follow3) | off @135.0 (walk_off 127: beat 8.00 in) | note eye | dj_booth out, door in |
| S5.7 | medium 28mm pan | ok figure 100% | ok 100% [follow0, follow1, follow2, follow4, lead1, lead4, lead5 + 1 crowd] | ok; small (<20 px): 6 | **follow0 6/9**; **lead5 6/10**; **lead4 7/11**; **follow4 7/11**; **follow5 7/11**; **lead1 10/14**; **follow2 10/15**; **follow1 10/16**; crowd 3 of 3 under 40 | ok 2.3 m (follow3) | off @140.0 (walk_off 127: beat 13.00 in) | note eye | — |
| S5.8 | medium 46mm track (repair: az+20) | ok figure 100% | ok 100% [follow4, lead4 + 1 crowd] hid follow2,lead1 | ok | **follow5 29/44**; **lead4 31/46**; follow4 45/67; crowd 1 of 1 under 40 | ok 2.2 m (lead0) | one @143.0 (settle 143: its 1) | hands_taken ok; partner ok | — |
| S5.8a | insert 99mm track | ok part 100% | ok 100% [follow1, follow2, lead1] hid follow4 | ok | follow1 62/93; follow2 94/140; lead1 94/141 | ok 2.2 m (follow5) | off @146.0 (SP 144: beat 2.00 in) | push ok; hands_joined ok | — |
| S6.1 | wide 28mm pan | FAIL figure 79% | ok 100% [follow0, follow1, follow2, follow4, lead1, lead4, lead5] | ok; small (<20 px): 3 | **follow0 7/10**; **follow6 8/12**; **lead5 8/12**; **lead4 9/14**; **follow4 11/16**; **follow1 14/21**; **follow2 17/25**; **lead1 18/26**; crowd 5 of 5 under 40 | ok 5.1 m (lead0) | rotation @150.0 | rotation ok | instructor in |
| S6.2 | insert 64mm track | ok part 100% | ok 100% [follow0, follow4, lead1, lead4, lead5] hid follow2 | ok | **lead5 25/37**; **follow0 25/37**; **lead4 31/46**; follow4 61/91; lead1 120/180 | ok 2.1 m (follow3) | off @157.0 (TUCK 156: beat 1.00 in) | hands_joined ok; partner ok | — |
| S6.2a | medium 94mm pan (repair: back0.1) | n/a | ok 100% [follow1, follow2, follow4, lead1, lead4, lead5] | FAIL follow4@last (156 deg, 29 px) | **follow2 22/33**; **lead1 24/37**; **follow4 29/43**; **follow1 29/44**; lead4 42/63; lead5 55/83 | ok 3.0 m (instructor) | anchor @161.0 | note eye | — |
| S6.2b | wide 28mm static | FAIL figure 98% | ok 100% [follow1, follow4, lead1, lead4, lead5] | ok; small (<20 px): 9 | **lead5 8/12**; **follow1 9/13**; **follow6 10/14**; **lead4 10/14**; **follow4 14/21**; **lead1 19/28**; crowd 4 of 4 under 40 | ok 5.5 m (follow2) | off @164.0 (LSP 162: beat 2.00 in) | note eye | — |
| S6.3 | medium 46mm track | ok figure 100% | ok 100% [follow1, follow4, lead1, lead4 + 1 crowd] hid follow2 | FAIL follow1@first (151 deg, 20 px); follow_E07a@last (125 deg, 24 px); small (<20 px): 1 | **follow1 17/26**; **lead4 24/36**; follow4 49/74; lead1 72/107; crowd 1 of 1 under 40 | ok 2.3 m (follow3) | one @168.0 (SPH 168: its 1) | cards ok; push ok | — |
| S6.4 | insert 99mm track | ok part 100% | ok 100% [follow2, lead1] hid follow4 | ok | follow2 97/146; lead1 188/283 | ok 2.2 m (lead3) | off @172.0 (SPH 168: beat 4.00 in) | cards ok; hands_joined ok | — |
| S6.5 | insert 58mm track | ok part 100% | ok 100% [follow0, follow1, follow4, lead1, lead4, lead5 + 1 crowd] hid follow2 | FAIL follow_E07a@last (136 deg, 32 px) | **follow1 19/28**; **lead5 23/34**; **follow6 28/42**; **lead4 28/43**; follow4 58/87; lead1 114/171; crowd 1 of 1 under 40 | ok 2.2 m (follow3) | anchor @176.0 | cards ok; anchor ok | — |
| S6.6 | wide 18mm static | ok figure 100% | ok 100% [follow4, lead1] | ok; above: 4 dancers | **follow4 11/16**; **lead1 11/17**; crowd 3 of 3 under 40 | ok 7.6 m (lead2) | off @180.0 (XSP 179: beat 1.00 in) | note eye | — |
| S6.7 | wide 28mm static | n/a | ok 100% [follow0, follow1, follow2, follow4, lead1, lead4, lead5] | ok; small (<20 px): 2 | **follow2 6/9**; **lead1 7/10**; **follow4 8/12**; **lead4 11/17**; **follow6 11/17**; **follow0 14/21**; **lead5 14/21**; **follow1 19/28**; crowd 5 of 5 under 40 | ok 4.7 m (instructor) | one @184.0 (the phrase's 1) | note eye | door in, exit_sign in, clock in |
| S6.8 | medium 40mm track | ok face 100% | ok 100% [follow0, follow4, lead1, lead4] hid follow2 | ok | **follow0 16/23**; **lead4 20/30**; follow4 40/61; lead1 76/114; crowd 2 of 2 under 40 | ok 2.3 m (lead1) | off @188.0 (XSP 187: beat 1.00 in) | push ok | — |
| S6.8a | medium 66mm track | ok face 100% | ok 100% [follow2, lead1] hid follow4 | FAIL follow2@first (172 deg, 51 px) | follow2 47/70; lead1 75/113 | ok 2.4 m (follow_E07a) | one @192.0 (the phrase's 1) | push ok | — |
| S6.9 | close 110mm static | FAIL face 76% | ok 100% [lead1 + 2 crowd] | FAIL lead1@first (155 deg, 110 px); follow_W05a@first (148 deg, 57 px); follow_W05a@last (139 deg, 58 px) | lead1 107/161; crowd 0 of 2 under 40 | ok 4.0 m (lead0) | off @197.0 (WHIP 195: beat 2.00 in) | ear FAIL; partner ok | backroom_door out, tapes out |
| S6.9a | insert 45mm static | n/a | exempt | ok | no class | ok 8.2 m (instructor) | off @199.0 (WHIP 195: beat 4.00 in) | note eye | backroom_door in, tapes in |
| S7.1 | wide 22mm static | ok figure 100% | ok 100% [follow0, follow1, follow2, follow4, lead1, lead4] | ok; small (<20 px): 1 | **follow1 6/9**; **follow0 7/10**; **lead4 8/12**; **follow6 8/12**; **follow4 13/20**; **lead1 19/28**; **follow2 33/49** | ok 3.5 m (follow2) | one @200.0 (the phrase's 1) | partner ok; note eye | banner in |
| S7.2 | close 110mm static | FAIL face 71% | ok 100% [lead1] | FAIL lead1@first (126 deg, 113 px) | lead1 111/167 | ok 4.0 m (follow3) | off @204.0 (WHIP 203: beat 1.00 in) | ear ok | — |
| S7.3 | medium 32mm pan | n/a | ok 100% [follow2, lead1] | FAIL follow2@first (175 deg, 32 px); lead1@first (149 deg, 46 px); follow2@last (161 deg, 32 px) | **follow2 32/48**; lead1 44/65 | ok 2.1 m (follow4) | off @207.0 (WHIP 203: beat 4.00 in) | note eye | box in |
| S7.4 | insert 32mm static | n/a | exempt | ok | no class | ok 4.8 m (follow4) | one @211.0 (SP 211: its 1) | note eye | hall_window in, apartment_window in, hall_window_frame in |
| S7.5 | medium 50mm pan | ok figure 100% | ok 100% [lead1] | ok | **lead1 39/58** | ok 4.8 m (follow3) | anchor @215.0 | push ok | chair_w1|chair_e1 in |
| S7.6 | close 200mm follow_face (repair: search_wider_raised) | ok face 100% | ok 100% [follow2] | FAIL follow2@first (127 deg, 127 px) | follow2 127/191 | ok 2.2 m (follow4) | off @220.0 (SP 217: beat 3.00 in) | note eye | — |
| S8.1 | wide 17mm static | ok figure 100% | exempt | ok | no class | ok 2.9 m (clone_follow_E01a) | one @223.0 (SP 223: its 1) | clones eye; unison eye | — |
| S8.2 | wide 24mm static | ok figure 100% | exempt | ok | no class (camera-real) | ok 4.9 m (clone_follow_W00a) | anchor @228.0 | note eye | clock in, slot_line in |
| S8.3 | medium 42mm track (repair: otherside_az-10) | ok figure 100% | exempt | ok | no class | ok 2.1 m (clone_lead_W06a) | anchor @234.0 | clones eye; note eye | — |
| S8.3a | medium 35mm static (repair: raised2.25) | n/a | exempt | ok | no class | ok 2.4 m (clone_follow_E04b) | off @238.0 (SP 235: beat 3.00 in) | note eye | — |
| S8.4 | medium 23mm track (repair: otherside_az-10) | ok figure 100% | exempt | ok | no class | ok 2.1 m (clone_follow_W05a) | off @242.0 (TUCK 241: beat 1.00 in) | turn ok | — |
| S9.2 | medium 32mm static | FAIL figure 0% | exempt | ok | no class | ok 4.5 m (clone_follow_E13b) | off @252.0 (XSP 248: beat 4.00 in) | push FAIL | camcorder in |
| S9.5 | wide 26mm static | FAIL figure 0% | exempt | ok | no class | ok 2.2 m (clone_lead_W03b) | one @264.0 (SP 264: its 1) | freeze_start eye | — |
| S9.7 | wide 40mm static | FAIL figure 0% | exempt | ok | no class | ok 2.3 m (clone_lead_W03b) | off @270.0 (freeze 266.5: beat 3.50 in) | frozen eye; hands_joined FAIL | — |
| S9.8 | insert 96mm static (repair: otherside) | ok part 100% | exempt | ok | no class | ok 2.3 m (follow3) | off @276.0 (freeze 266.5: beat 9.50 in) | frozen eye | — |
| S9.9 | close 85mm static | ok face 100% | exempt | ok | no class | ok 2.2 m (lead1) | one @279.78 (the phrase's 1) | frozen eye; note eye | — |
| S11.1 | medium 43mm track (repair: clear_crowd) | ok figure 100% | exempt | ok | no class | ok 2.1 m (clone_lead_W08a) | one @312.0 (SPH 312: its 1) | cards ok; montage eye | — |
| S11.2 | medium 42mm track (repair: clear_crowd) | ok figure 100% | exempt | ok | lead5 68/102 | ok 2.1 m (clone_lead_W09a) | off @316.0 (SPH 312: beat 4.00 in) | cards ok; montage eye | — |
| S11.3 | medium 43mm track (repair: az-10) | ok figure 100% | exempt | ok | no class | ok 2.0 m (clone_lead_W06a) | anchor @320.0 | cards ok; montage eye; anchor FAIL | — |
| S11.4 | wide 24mm track | ok inview 100% | exempt | ok | no class | ok 7.0 m (lead1) | one @324.0 (SP 324: its 1) | push ok | slot_line in |
| S11.6 | insert 45mm static | n/a | exempt | ok | no class | ok 4.2 m (clone_lead_E01b) | off @332.0 (SP 330: beat 2.00 in) | note eye | coat_rack in, coat in |
| S11.6a | medium 41mm track (repair: clear_crowd) | ok figure 100% | exempt | ok | no class | ok 2.1 m (clone_lead_W08a) | one @336.0 (SP 336: its 1) | montage eye | — |
| S11.7 | wide 28mm static | ok figure 100% | exempt | ok | no class (camera-real) | ok 4.9 m (clone_follow_W00a) | off @339.0 (SP 336: beat 3.00 in) | unison eye | clock in |
| S11.7a | wide 26mm static | FAIL figure 29% | exempt | ok | no class | ok 4.5 m (clone_lead_W05b) | one @344.0 (the phrase's 1) | unison eye; clones eye | — |
| S11.8 | close 263mm static | FAIL face 58% | exempt | ok | no class | ok 3.6 m (clone_follow_E01b) | off @349.0 (WHIP 348: beat 1.00 in) | ear FAIL | — |
| S12.1 | medium 39mm track (repair: otherside_az-10) | FAIL face 68% | exempt | ok | no class | ok 2.0 m (follow5) | one @352.0 (the phrase's 1) | note eye | — |
| S12.2 | medium 24mm static (repair: otherside_az-10) | ok figure 100% | exempt | ok | no class | ok 2.1 m (lead3) | anchor @356.0 | anchor ok | — |
| S12.2a | insert 97mm static (repair: az+10) | ok part 100% | exempt | ok | no class | ok 2.2 m (lead3) | anchor @361.0 | hands_joined ok | — |
| S12.3 | medium 45mm static | ok figure 100% | exempt | ok | no class | ok 2.0 m (clone_lead_W04b) | one @365.0 (freeze 365: its 1) | frozen eye; note eye | hall_window in, apartment_window in |


## The machine

- **Machine:** no Eevee render during my last stills; the rig's round 38 solves ran on the CPU. Up to 7 Python workers and one workbench Blender (-t 4). Disk: 134G free (87%); RAM 31 GB available.
- **Manifest:** my first run overlapped another agent's and left a short file; rerun alone afterwards.
- **Not refreshed:** the config's `_pass` and `_pass3` strings (`pass` says 6).
