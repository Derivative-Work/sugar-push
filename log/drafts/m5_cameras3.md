# M5 stage 2, third pass: the cameras on the recast crowd (draft for the logs)

Agent draft, 2026-11-29, after decisions 88 and 89, for the lead to fold into the production log, AI changes and
decisions. Nothing is committed; no generation.

## What changed, and on what

- **Inputs:** the class and crowd joints as pass 2.
  - The crowd's cast is now read from `config/m5_crowd_cast.json` (decisions 89, P3/K2): figure, skin, age band and
    sex override `people.json`, which stays the rig's solve record. The race is kept as well.
  - The cast file read is sha256 8b6fd184aa9828d5 (11:11:54), the same file since committed as cbd16d2 (decisions
    91). It includes the K1 amendment: figs 74 and 75, young East Asian adults, on follow_E03a, follow_W01a and
    lead_W06b. Their skin is unchanged.
  - people.json is the one the rig agent rewrote at 11:11:02; its 16-288 spans are unchanged. Round 31's new crowd
    spans (bridge, final, final_freeze) are past this pass: S10-S12 stay on paper.
- **52 crowd dancers changed skin** against people.json: 24 to dark, 28 to light.
  Sex is unchanged for every dancer.
- **Figs 8, 23 and 43 are banned** (decisions 89 P4/K4). The checks flag any shot where a banned figure is in view
  (`banned_figs`). None appears in any computed shot. The cast and
  the clone builds use none of them, and the class doesn't.
- **C16, S4.7 and S4.7b:** static closes, no longer following her round. The search runs out to 3 times the distance
  on a lens scaled to match, with the 2 m hard and the crowd counted, nothing cleared.
  - S4.7: 169 mm, camera at [-2.446, -4.91, 1.5], static, repair search_wider. Crew 2.22 m; rule 2
    94%; the Follow 74%
    (face). Needs: ear: her face in view 87%, his eyes in frame 45%; partner: lead2 in view 100%.
  - S4.7b: 169 mm, camera at [-0.212, -5.894, 1.5], static. Crew 2.24 m; rule 2
    100%; the Follow 54%
    (face). Needs: ear: her face in view 61%, his eyes in frame 13%.
- **C20, S4.2:** a profile close on the joined hands from lane 1's line (lane 1's couple cleared by the lane lock),
  with the crowd cleared from the crew's 2 m (C18), and no slot-end candidate.
  - 99 mm, camera at [-0.166, -4.773, 1.1], track; crew 2.07 m; crowd cleared:
    2. Needs: cards: the counts are the edit's (timing, not frame); hands_joined: both pairs of hands in frame 100%, a hand of each 100%.
- **C21, S3.2b:** the Follow's check is made hard at "part" (at least partly in view). The repair tries the camera
  raised by 0.75-3 m, with and without a 10% step back.
  - 31 mm, camera at [5.657, -11.709, 2.02], static, repair raised0.75_back0.1; her share 100%; crew
    2.16 m.
  - S1.4's Follow check stays "none" (its picture is the camcorder).
- **S6.9a (decisions 88):** a one-beat insert cut from S6.9's own span.
  - S6.9 is now beats [197.0, 199.0]: the whisper "Cancel anytime" (196.99-199.0) ends inside it.
  - S6.9a is beats [199.0, 200.0] (132.773-133.445 s, frames
    [3983, 4002]).
  - It's in config `edit_inserts` and `edit_cuts` ("S6.9/S6.9a"); `shot_cues.json` is untouched.
  - The camera is the ballroom's prop_tapes from the camcorder's corner, on 45 mm, the back-room door at 0.45 (ajar)
    in the still. Landmarks: {"backroom_door": "in", "tapes": "in"}. The tapes are required in frame, and
    the sightline crosses the door's opening.
  - It's exempt from rule 2: no dancer is in frame.
  - S6.9 no longer requires the tapes.
- **Commands:**
  ```
  .venv/bin/python -I scripts/m5/camera_plan.py --check --stills --sheet --procs 4
  bash scripts/manifest.sh
  ```
  -> `review/m5_cameras3.jpg` (57 stills, crowd skin from the cast) and `review/m5_cameras3_q19.jpg`.

## The changed shots

| Shot | Cam | 1 Follow | 2 Dark in view | 3 Behind at keys | 4 Q19 (<40 px at 1280) | 5 Crew | 6 Cut | 7 Needs | Landmarks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S3.2b | wide 31mm static (repair: raised0.75_back0.1) | ok part 100% | ok 100% [follow0, follow1, follow2, follow4, lead1, lead4, lead5 + 7 crowd] | FAIL follow1@first (112 deg, 22 px); follow_E01a@first (131 deg, 46 px); lead_E04b@first (174 deg, 21 px); follow_E01a@last (130 deg, 48 px); small (<20 px): 25 | **lead5 8/12**; **follow5 9/14**; **lead4 9/14**; **follow4 11/17**; **follow0 12/17**; **follow2 16/24**; **lead1 17/25**; **follow1 22/34**; crowd 42 of 45 under 40 (camera-real) | ok 2.2 m (follow_E01b) | off @69.0 (LSP 66: beat 3.00 in) | note eye | — |
| S4.2 | insert 99mm track | ok part 100% | ok 100% [follow4, lead4, lead5 + 1 crowd] hid follow2,lead1 | ok | lead4 61/91; follow4 96/145; crowd 1 of 1 under 40 | ok 2.1 m (lead_E04a) | anchor @76.0 | cards ok; hands_joined ok | — |
| S4.7 | close 169mm static (repair: search_wider) | FAIL face 74% | ok 94% [3 crowd] | ok | no class; crowd 0 of 3 under 40 | ok 2.2 m (lead1) | off @101.0 (WHIP 99: beat 2.00 in) | ear FAIL; partner ok | camcorder out |
| S4.7b | close 169mm static | FAIL face 54% | ok 100% [follow0, follow4, lead4 + 2 crowd] hid follow1,follow2,lead1 | ok | follow0 60/89; follow5 94/141; lead4 94/141; follow4 131/196; crowd 0 of 2 under 40 | ok 2.2 m (follow_W03a) | off @110.0 (WHIP 107: beat 3.00 in) | ear FAIL | — |
| S6.9 | close 135mm follow_face | FAIL face 76% | ok 100% [lead1 + 2 crowd] hid follow2 | FAIL lead1@first (158 deg, 245 px); follow_W05a@first (153 deg, 90 px); lead1@last (161 deg, 244 px) | lead1 244/367; crowd 0 of 2 under 40 | ok 2.5 m (lead1) | off @197.0 (WHIP 195: beat 2.00 in) | ear ok; partner ok | backroom_door out, tapes out |
| S6.9a | insert 45mm static | n/a | exempt | ok | no class | ok 8.2 m (instructor) | off @199.0 (WHIP 195: beat 4.00 in) | note eye | backroom_door in, tapes in |

## Summary against pass 2

Pass 3: {"computed": 57, "paper": 33, "1_follow": {"pass": 35, "fail": 14, "n/a": 8}, "2_dark": {"pass": 45, "fail": 0, "exempt": 12}, "3_behind": {"pass": 34, "fail": 23, "small_only": 10, "overheads_above": 3}, "5_crew": {"pass": 57, "fail": 0}, "6_cut": {"anchor": 13, "rotation": 3, "one": 17, "off": 24}, "7_needs": {"ok": 40, "fail": 5, "by_eye": 32}, "landmarks": {"pass": 55, "fail": 2}, "required": {"pass": 3, "fail": []}, "hard_fail": [], "unrepaired": []}

Pass 2: {"computed": 56, "paper": 33, "1_follow": {"pass": 37, "fail": 12, "n/a": 7}, "2_dark": {"pass": 45, "fail": 0, "exempt": 11}, "3_behind": {"pass": 30, "fail": 26, "small_only": 11, "overheads_above": 3}, "5_crew": {"pass": 54, "fail": 2}, "6_cut": {"anchor": 13, "rotation": 3, "one": 17, "off": 23}, "7_needs": {"ok": 40, "fail": 5, "by_eye": 31}, "landmarks": {"pass": 55, "fail": 1}, "required": {"pass": 2, "fail": ["S6.9"]}, "hard_fail": ["S4.7", "S4.7b", "S6.9"], "unrepaired": ["S4.7", "S4.7b", "S6.9"]}

- **Hard constraints:** rule 2 fails in 0 shots and crew space in 0.
  The required motifs fail in: none. Hard fails in all:
  none.
- **Repaired this pass:** {"S2.1": "clear_crowd", "S2.2": "toward_camcorder_0.35_az-10_lens0.8", "S2.3": "clear_crowd", "S2.5": "back1.5+clear_crowd", "S3.2": "otherside_az+10", "S3.2a": "back0.1", "S3.2b": "raised0.75_back0.1", "S4.1": "otherside_az-10", "S4.3": "otherside", "S4.6": "az+20", "S4.7": "search_wider", "S4.7c": "raised3", "S5.8": "az+20", "S6.2a": "back0.1", "S7.2": "search_wider", "S7.6": "search_wider_raised", "S8.3": "otherside_az-10", "S8.3a": "raised2.25", "S8.4": "otherside_az-10", "S9.8": "otherside"}.

## Rule 2 with the cast's skin

These are the shots where the dark-skinned crowd dancers in view at the keys (adults, 20 px or more) changed. The
share is the frames with a dark-skinned dancer in view; the counts are crowd dancers at the keys.

The changes mix two causes: the cast's skin (24 dancers to dark, 28 to light), and this pass's camera changes.
- **Camera changes:** S2.3 is now repaired by clearing crowd dancers from the crew's space instead of a re-search;
  S3.2b is raised; S4.2 is a profile close; S4.7 and S4.7b are static; S6.9 is shorter.
- **Rule 2 holds in every shot either way.** The class's dark-skinned dancers carry it where the crowd's left.

| Shot | Share (pass 2 → 3) | Crowd dark at keys | Gained | Lost | Rule 2 |
| --- | --- | --- | --- | --- | --- |
| S1.4 | 1.0 → 1.0 | 5 → 4 | follow_E12b | follow_E13a, lead_E13a | ok |
| S2.1 | 1.0 → 1.0 | 7 → 3 | — | follow_E09a, follow_E10a, lead_E10a, lead_W09a | ok |
| S2.2 | 1.0 → 1.0 | 3 → 2 | follow_E08a, lead_E09a | follow_E09a, lead_E07a, lead_W09a | ok |
| S2.3 | 1.0 → 0.98 | 10 → 0 | — | follow_W07a, follow_W10a, lead_W05a, lead_W05b, lead_W06a, lead_W07a, lead_W09a, lead_W09b, lead_W10a, lead_W11a | ok |
| S2.5 | 1.0 → 1.0 | 1 → 3 | follow_W11a, lead_W13a | — | ok |
| S2.7 | 1.0 → 1.0 | 3 → 4 | follow_E08a, follow_E10b, lead_E09a | follow_E09a, lead_E10a | ok |
| S2.8 | 1.0 → 1.0 | 2 → 3 | follow_E07a, follow_E08a, lead_E09a | follow_E09a, lead_E07a | ok |
| S3.1 | 1.0 → 1.0 | 2 → 1 | follow_E12a | follow_E13a, lead_E13a | ok |
| S3.2 | 1.0 → 1.0 | 4 → 3 | follow_E10b, follow_E12a | follow_E09a, follow_E10a, lead_E10a | ok |
| S3.2a | 1.0 → 1.0 | 8 → 5 | follow_W11a, follow_W11b | follow_E10a, lead_C0, lead_E07a, lead_W07a, lead_W09a | ok |
| S3.2b | 1.0 → 1.0 | 8 → 7 | follow_E01a, follow_E01b, lead_E04b | follow_E02a, lead_E01b, lead_E02a, lead_E02b | ok |
| S4.1 | 1.0 → 1.0 | 4 → 4 | follow_W04a | lead_W04a | ok |
| S4.2 | 1.0 → 1.0 | 1 → 1 | follow_C3 | follow_W05a | ok |
| S4.3 | 1.0 → 1.0 | 4 → 2 | follow_W02a | lead_C0, lead_C1, lead_W04a | ok |
| S4.5 | 1.0 → 1.0 | 3 → 2 | — | lead_W04a | ok |
| S4.6 | 1.0 → 1.0 | 7 → 7 | follow_W02a, follow_W03b, follow_W04a | follow_W01a, lead_W02a, lead_W04a | ok |
| S4.6a | 1.0 → 1.0 | 5 → 3 | follow_W04a | lead_W04a, lead_W06a, lead_W07a | ok |
| S4.7 | 1.0 → 0.94 | 4 → 3 | follow_E06a, follow_E07a, lead_E10b | follow_E03b, follow_E04b, lead_E03b, lead_W05b | ok |
| S4.7a | 1.0 → 1.0 | 2 → 1 | — | lead_W04a | ok |
| S4.7b | 0.95 → 1.0 | 4 → 2 | follow_W11a | follow_E03b, lead_E03b, lead_W09a | ok |
| S4.7c | 1.0 → 1.0 | 2 → 0 | — | lead_E04a, lead_E05b | ok |
| S5.1 | 1.0 → 1.0 | 5 → 4 | follow_E01b | follow_E02a, lead_C0 | ok |
| S5.8 | 0.97 → 1.0 | 1 → 1 | follow_E07a | lead_E07a | ok |
| S6.3 | 1.0 → 1.0 | 0 → 1 | follow_E07a | — | ok |
| S6.5 | 1.0 → 1.0 | 0 → 1 | follow_E07a | — | ok |
| S6.8 | 1.0 → 1.0 | 1 → 0 | — | lead_W06a | ok |
| S6.9 | 1.0 → 1.0 | 0 → 2 | follow_W05a, lead_W05a | — | ok |

## Question 19 with the cast's skin

Route (b) shots only: the camera-real packed wides and every clone are exempt.

- **Route (b) shots with a flagged dancer:** 26 (pass 2: 24).
- **Dancer-shots:** 174 (pass 2: 189): class 66 (65), crowd 108 (124).
- **Why the counts moved:** the crowd's flagged count falls because 28 crowd dancers went light. S2.5 (a crowd dancer
  behind the DJ-line close) and S4.2 (the profile close's background) are newly flagged by their camera changes.
- **Dancers:** 52 (58).
- **Newly flagged shots:** S2.5, S4.2. No longer flagged: none.
- **Per shot, where the flagged dancers changed:**

| Shot | Flagged dancers (pass 2 → 3) | Gained | Lost |
| --- | --- | --- | --- |
| S2.1 | 16 → 13 | follow_E12a, follow_W11a, follow_W11b | follow_E09a, follow_E10a, lead_E10a, lead_E13a, lead_W11b, lead_W12b |
| S2.2 | 18 → 16 | follow_E12a, follow_E12b, follow_W11a, lead_E09a, lead_W13a | follow_E09a, follow_E10a, follow_E11b, lead_E10a, lead_E13a, lead_W11a, lead_W12b |
| S2.3 | 9 → 1 | lead5 | follow_W10a, lead_W05a, lead_W05b, lead_W09a, lead_W09b, lead_W10a, lead_W11a, lead_W12a, lead_W12b |
| S2.5 | 0 → 1 | lead_W13a | — |
| S2.7 | 15 → 15 | follow_E10b, follow_E12b, follow_W11a, lead_E09a, lead_W13a | follow_E09a, follow_E11b, lead_E10a, lead_E13a, lead_W11a |
| S2.8 | 10 → 12 | follow_E10b, follow_E12b, follow_W11a, lead_E09a | follow_E09a, lead_E10a |
| S3.2 | 7 → 5 | follow_E10b, follow_E12a | follow_E09a, follow_E10a, lead_E10a, lead_E13a |
| S3.2a | 10 → 9 | follow_W11a, follow_W11b | follow_E10a, lead_E07a, lead_W07a |
| S4.2 | 0 → 1 | follow_C3 | — |
| S4.3 | 4 → 4 | follow_W02a | lead_C1 |
| S4.5 | 13 → 12 | follow_E01a, follow_E01b | follow_E02a, follow_E03b, lead_E02a |
| S4.6 | 9 → 9 | follow_W01b, follow_W02a, follow_W03b | follow_W01a, lead_W00a, lead_W02a |
| S5.1 | 3 → 4 | follow_E01b, lead_E03a | follow_E02a |
| S5.8 | 3 → 3 | follow_E07a | lead_E07a |
| S6.1 | 14 → 13 | follow_E07a | lead_E07a, lead_W06a |
| S6.2b | 11 → 10 | follow_E07a | lead_E07a, lead_W06a |
| S6.3 | 2 → 3 | follow_E07a | — |
| S6.5 | 4 → 5 | follow_E07a | — |
| S6.6 | 6 → 5 | follow_E07a | lead_E07a, lead_W06a |
| S6.7 | 14 → 13 | follow_E07a | lead_E07a, lead_W06a |
| S6.8 | 5 → 4 | — | lead_W06a |

## The full checks table (third pass)

| Shot | Cam | 1 Follow | 2 Dark in view | 3 Behind at keys | 4 Q19 (<40 px at 1280) | 5 Crew | 6 Cut | 7 Needs | Landmarks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S1.1 | wide 24mm static | n/a | ok 100% [follow0, lead1] | ok; small (<20 px): 16 | **lead1 8/11**; **follow0 9/14**; crowd 27 of 27 under 40 (camera-real) | ok 9.6 m (lead_E01b) | off @-0.36 (before the dance) | note eye | door in |
| S1.2 | wide 28mm static | ok figure 100% | ok 100% [follow1, follow2, follow4, lead1, lead4, lead5] | ok; small (<20 px): 8 | **lead5 7/11**; **lead4 8/12**; **follow4 8/12**; **follow2 12/18**; **lead1 15/22**; **follow1 15/22**; crowd 42 of 42 under 40 (camera-real) | ok 5.0 m (follow_W00a) | one @8.0 (the phrase's 1) | note eye | clock in |
| S1.4 | medium 32mm static | FAIL figure 0% | ok 100% [follow2, follow4, lead1, lead4, lead5 + 4 crowd] | FAIL lead_E11b@first (113 deg, 21 px); lead_E11b@last (112 deg, 21 px); small (<20 px): 14 | **lead1 7/11**; **follow2 8/12**; **lead4 10/15**; **follow4 10/15**; **lead5 11/17**; crowd 33 of 33 under 40 (camera-real) | ok 4.5 m (follow_E13b) | one @16.0 (starter 16: its 1) | note eye | camcorder in |
| S2.1 | medium 42mm track (repair: clear_crowd) | ok figure 100% | ok 100% [follow4, lead4, lead5 + 3 crowd] hid follow2 | FAIL lead_W09a@first (117 deg, 27 px); small (<20 px): 2 | **lead5 27/40**; **lead4 40/59**; follow4 40/61; crowd 11 of 11 under 40 | ok 2.1 m (lead_E04a) | one @20.0 (UAP 20: its 1) | partner ok; note eye | — |
| S2.2 | medium 31mm track (repair: toward_camcorder_0.35_az-10_lens0.8) | ok face 90% | ok 100% [follow4 + 2 crowd] hid follow2 | FAIL follow_E08a@first (110 deg, 30 px); follow4@last (167 deg, 32 px); follow_E08a@last (112 deg, 29 px); small (<20 px): 5 | **follow4 30/46**; crowd 15 of 15 under 40 | ok 2.1 m (follow_E05a) | one @26.0 (SP 26: its 1) | push ok; note eye | camcorder in |
| S2.3 | close 60mm follow_face (repair: clear_crowd) | FAIL face 76% | ok 98% [lead4, lead5] hid follow1,follow2,lead1 | FAIL lead5@first (111 deg, 35 px) | **lead5 35/52**; lead4 50/75 | ok 2.4 m (lead_W06a) | anchor @31.0 | note eye | — |
| S2.4 | wide 24mm static | ok figure 100% | ok 100% [follow2, follow4, lead4] | ok; small (<20 px): 7; above: 8 dancers | **follow2 15/23**; **follow4 15/23**; **lead4 16/23**; crowd 13 of 13 under 40 (camera-real) | ok 7.2 m (lead3) | off @35.0 (XLSP 32: beat 3.00 in) | travel ok | — |
| S2.5 | close 128mm static (repair: back1.5+clear_crowd) | FAIL figure 76% | ok 100% [follow4, lead4, lead5 + 3 crowd] hid follow1,lead1 | FAIL lead5@first (148 deg, 65 px); lead_W10a@first (111 deg, 55 px); lead_W10a@last (112 deg, 55 px) | lead5 64/96; lead4 86/128; follow4 88/132; crowd 1 of 3 under 40 | ok 2.1 m (lead2) | anchor @39.0 | ear FAIL | dj_booth in, dj_monitor in |
| S2.7 | medium 40mm track | ok figure 100% | ok 100% [follow4, lead5 + 4 crowd] hid follow2 | FAIL follow_E10b@first (113 deg, 21 px); follow_E08a@last (113 deg, 36 px) | **lead5 26/39**; **follow4 38/57**; crowd 13 of 13 under 40 | ok 2.1 m (follow_W05a) | anchor @47.0 | turn ok | — |
| S2.8 | medium 37mm track | ok face 87% | ok 100% [follow4, lead4, lead5 + 3 crowd] hid follow2 | FAIL follow_E08a@first (115 deg, 32 px); small (<20 px): 3 | **lead5 25/38**; **follow4 36/54**; **lead4 37/56**; crowd 9 of 10 under 40 | ok 2.0 m (follow_W05a) | off @51.0 (TUCK 48: beat 3.00 in) | anchor ok | — |
| S3.1 | wide 28mm pan | FAIL figure 35% | ok 100% [follow0, follow1, follow2, follow4, lead1, lead4, lead5 + 1 crowd] | ok; small (<20 px): 16 | **follow0 6/9**; **follow1 6/9**; **lead1 6/10**; **follow2 6/10**; **follow4 8/13**; **lead4 10/14**; **follow5 10/15**; **lead5 12/18**; crowd 56 of 56 under 40 (camera-real) | ok 4.0 m (follow_C3) | rotation @54.0 | rotation ok | instructor in |
| S3.2 | insert 67mm track (repair: otherside_az+10) | ok part 100% | ok 100% [follow4, lead4 + 3 crowd] hid follow2,lead1 | ok | follow5 42/63; lead4 44/66; follow4 62/93; crowd 5 of 5 under 40 | ok 2.1 m (lead_E04a) | rotation @58.25 | partner ok; hands_taken ok | — |
| S3.2a | medium 94mm pan (repair: back0.1) | n/a | ok 100% [follow1, follow4, lead1, lead4, lead5 + 5 crowd] | FAIL follow4@first (159 deg, 32 px); lead5@last (123 deg, 24 px); follow_W11b@last (111 deg, 20 px) | **lead5 24/36**; **lead4 28/42**; **follow4 32/49**; lead1 52/77; follow1 73/109; crowd 6 of 9 under 40 | ok 2.8 m (follow_C1) | anchor @65.0 | note eye | — |
| S3.2b | wide 31mm static (repair: raised0.75_back0.1) | ok part 100% | ok 100% [follow0, follow1, follow2, follow4, lead1, lead4, lead5 + 7 crowd] | FAIL follow1@first (112 deg, 22 px); follow_E01a@first (131 deg, 46 px); lead_E04b@first (174 deg, 21 px); follow_E01a@last (130 deg, 48 px); small (<20 px): 25 | **lead5 8/12**; **follow5 9/14**; **lead4 9/14**; **follow4 11/17**; **follow0 12/17**; **follow2 16/24**; **lead1 17/25**; **follow1 22/34**; crowd 42 of 45 under 40 (camera-real) | ok 2.2 m (follow_E01b) | off @69.0 (LSP 66: beat 3.00 in) | note eye | — |
| S4.1 | wide 32mm track (repair: otherside_az-10) | ok figure 100% | ok 100% [follow1, follow2, lead1 + 4 crowd] hid follow4,lead4 | FAIL follow_W05a@first (118 deg, 30 px); follow_W05a@last (122 deg, 30 px); small (<20 px): 2 | **follow1 16/23**; **lead1 20/30**; **follow2 21/31**; crowd 20 of 20 under 40 (camera-real) | ok 2.1 m (lead_W08a) | one @72.0 (SP 72: its 1) | cards ok; push ok | — |
| S4.2 | insert 99mm track | ok part 100% | ok 100% [follow4, lead4, lead5 + 1 crowd] hid follow2,lead1 | ok | lead4 61/91; follow4 96/145; crowd 1 of 1 under 40 | ok 2.1 m (lead_E04a) | anchor @76.0 | cards ok; hands_joined ok | — |
| S4.3 | insert 58mm track (repair: otherside) | ok part 100% | ok 100% [follow1, follow2, lead1 + 2 crowd] hid follow4 | FAIL lead_C0@last (144 deg, 32 px) | **follow1 37/56**; follow2 55/83; lead1 60/90; crowd 3 of 4 under 40 | ok 2.0 m (follow5) | one @80.0 (the phrase's 1) | cards ok; anchor ok | — |
| S4.4 | wide 24mm static | ok figure 100% | ok 100% [follow2, follow4, lead1] | ok; small (<20 px): 6; above: 10 dancers | **follow4 15/23**; **follow2 15/23**; **lead1 16/24**; crowd 14 of 14 under 40 (camera-real) | ok 7.0 m (lead2) | one @84.0 (TUCK 84: its 1) | note eye | — |
| S4.5 | medium 40mm static | ok figure 100% | ok 100% [follow1, follow2, lead1 + 2 crowd] | FAIL lead1@first (124 deg, 32 px); follow1@first (111 deg, 25 px); lead_E03a@first (125 deg, 23 px); lead1@last (122 deg, 32 px); lead_E03a@last (122 deg, 23 px); lead_E04a@last (133 deg, 28 px); small (<20 px): 2 | **follow1 25/38**; **follow2 28/42**; **lead1 32/48**; crowd 9 of 10 under 40 | ok 2.0 m (follow_W06b) | anchor @88.0 | note eye | door in, exit_sign in |
| S4.6 | medium 51mm track (repair: az+20) | ok face 100% | ok 100% [lead1 + 7 crowd] hid follow4 | FAIL follow_W03b@first (132 deg, 25 px); follow_W05a@first (157 deg, 50 px); lead_W04a@first (125 deg, 38 px); follow_W02b@last (122 deg, 23 px); follow_W05a@last (154 deg, 54 px); lead_W04a@last (123 deg, 39 px); small (<20 px): 2 | lead1 47/71; crowd 9 of 11 under 40 | ok 2.3 m (follow_E08a) | off @92.0 (SP 90: beat 2.00 in) | push ok | — |
| S4.6a | wide 40mm pan | ok figure 100% | ok 100% [follow2, follow4, lead1, lead4 + 3 crowd] | FAIL lead1@first (168 deg, 22 px); follow_W04a@first (125 deg, 31 px); lead_W05a@first (143 deg, 27 px); lead1@last (169 deg, 22 px); follow_W04a@last (126 deg, 30 px); lead_W05a@last (144 deg, 27 px); small (<20 px): 15 | **lead4 16/24**; **follow5 17/25**; **follow4 19/29**; **follow2 20/31**; **lead1 22/33**; crowd 18 of 18 under 40 (camera-real) | ok 4.4 m (lead_W03b) | anchor @96.0 | travel ok | — |
| S4.7 | close 169mm static (repair: search_wider) | FAIL face 74% | ok 94% [3 crowd] | ok | no class; crowd 0 of 3 under 40 | ok 2.2 m (lead1) | off @101.0 (WHIP 99: beat 2.00 in) | ear FAIL; partner ok | camcorder out |
| S4.7a | wide 26mm static | FAIL figure 95% | ok 100% [follow0, follow2, follow4, lead1, lead4, lead5 + 1 crowd] | FAIL lead_W05a@first (149 deg, 22 px); lead_W05a@last (149 deg, 22 px); small (<20 px): 29 | **lead5 11/17**; **follow0 11/17**; **lead4 12/19**; **follow5 13/20**; **follow4 14/21**; **follow2 15/22**; **lead1 17/25**; crowd 31 of 31 under 40 (camera-real) | ok 4.7 m (lead_W05b) | one @104.0 (the phrase's 1) | class_push ok | — |
| S4.7b | close 169mm static | FAIL face 54% | ok 100% [follow0, follow4, lead4 + 2 crowd] hid follow1,follow2,lead1 | ok | follow0 60/89; follow5 94/141; lead4 94/141; follow4 131/196; crowd 0 of 2 under 40 | ok 2.2 m (follow_W03a) | off @110.0 (WHIP 107: beat 3.00 in) | ear FAIL | — |
| S4.7c | wide 24mm static (repair: raised3) | FAIL figure 0% | ok 100% [follow0, follow4, lead4, lead5] | ok; small (<20 px): 18 | **follow0 7/11**; **lead5 9/13**; **follow5 10/15**; **lead4 10/16**; **follow4 12/19**; crowd 35 of 35 under 40 (camera-real) | ok 2.7 m (lead_E02a) | off @116.0 (LSP 115: beat 1.00 in) | note eye | string_lights in |
| S5.1 | medium 62mm static | ok face 100% | ok 100% [follow2 + 4 crowd] hid follow4,lead4 | FAIL follow2@last (138 deg, 49 px) | follow2 47/70; crowd 4 of 6 under 40 | ok 2.3 m (lead_W07a) | anchor @120.0 | note eye; partner ok | — |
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
| S6.8a | medium 66mm track | ok face 100% | ok 100% [follow2, lead1] hid follow4 | FAIL follow2@first (172 deg, 51 px) | follow2 47/70; lead1 72/108 | ok 2.4 m (follow_E07a) | one @192.0 (the phrase's 1) | push ok | — |
| S6.9 | close 135mm follow_face | FAIL face 76% | ok 100% [lead1 + 2 crowd] hid follow2 | FAIL lead1@first (158 deg, 245 px); follow_W05a@first (153 deg, 90 px); lead1@last (161 deg, 244 px) | lead1 244/367; crowd 0 of 2 under 40 | ok 2.5 m (lead1) | off @197.0 (WHIP 195: beat 2.00 in) | ear ok; partner ok | backroom_door out, tapes out |
| S6.9a | insert 45mm static | n/a | exempt | ok | no class | ok 8.2 m (instructor) | off @199.0 (WHIP 195: beat 4.00 in) | note eye | backroom_door in, tapes in |
| S7.1 | wide 22mm static | ok figure 100% | ok 100% [follow0, follow1, follow2, follow4, lead1, lead4] | ok; small (<20 px): 1 | **follow1 6/9**; **follow0 7/10**; **lead4 8/12**; **follow6 8/12**; **follow4 13/20**; **lead1 19/28**; **follow2 33/49** | ok 3.5 m (follow2) | one @200.0 (the phrase's 1) | partner ok; note eye | banner in |
| S7.2 | close 131mm follow_face (repair: search_wider) | ok face 100% | ok 100% [follow0, lead1, lead4] hid follow4 | FAIL lead1@first (115 deg, 114 px) | follow0 41/62; lead4 49/74; lead1 114/171 | ok 2.1 m (lead4) | off @204.0 (WHIP 203: beat 1.00 in) | ear ok | corner_table part |
| S7.3 | medium 32mm pan | n/a | ok 100% [follow2, lead1] | FAIL lead1@first (125 deg, 49 px); follow2@first (175 deg, 32 px); follow2@last (163 deg, 32 px) | **follow2 32/48**; lead1 44/65 | ok 2.1 m (follow4) | off @207.0 (WHIP 203: beat 4.00 in) | note eye | — |
| S7.4 | insert 32mm static | n/a | exempt | ok | no class | ok 4.8 m (follow4) | one @211.0 (SP 211: its 1) | note eye | hall_window in, apartment_window in, hall_window_frame in |
| S7.5 | medium 50mm pan | ok figure 100% | ok 100% [lead1] | ok | **lead1 39/58** | ok 4.8 m (follow3) | anchor @215.0 | push ok | chair_w1|chair_e1 in |
| S7.6 | close 110mm follow_face (repair: search_wider_raised) | ok face 100% | ok 100% [follow2] hid follow4 | ok | follow2 100/150 | ok 2.1 m (clone_follow_W05a) | off @220.0 (SP 217: beat 3.00 in) | note eye | — |
| S8.1 | wide 17mm static | ok figure 100% | exempt | ok | no class | ok 2.9 m (clone_follow_E01a) | one @223.0 (SP 223: its 1) | clones eye; unison eye | — |
| S8.2 | wide 28mm static | ok figure 100% | exempt | ok | no class (camera-real) | ok 4.9 m (clone_follow_W00a) | anchor @228.0 | note eye | clock in |
| S8.3 | medium 42mm track (repair: otherside_az-10) | ok figure 100% | exempt | ok | no class | ok 2.1 m (clone_lead_W06a) | anchor @234.0 | clones eye; note eye | — |
| S8.3a | medium 35mm static (repair: raised2.25) | n/a | exempt | ok | no class | ok 2.4 m (clone_follow_E04b) | off @238.0 (SP 235: beat 3.00 in) | note eye | — |
| S8.4 | medium 23mm track (repair: otherside_az-10) | ok figure 100% | exempt | ok | no class | ok 2.1 m (clone_follow_W05a) | off @242.0 (TUCK 241: beat 1.00 in) | turn ok | — |
| S9.2 | medium 32mm static | FAIL figure 0% | exempt | ok | no class | ok 4.5 m (clone_follow_E13b) | off @252.0 (XSP 248: beat 4.00 in) | push FAIL | camcorder in |
| S9.5 | wide 26mm static | FAIL figure 0% | exempt | ok | no class | ok 2.2 m (clone_lead_W03b) | one @264.0 (SP 264: its 1) | freeze_start eye | — |
| S9.7 | wide 40mm static | FAIL figure 0% | exempt | ok | no class | ok 2.3 m (clone_lead_W03b) | off @270.0 (freeze 266.5: beat 3.50 in) | frozen eye; hands_joined FAIL | — |
| S9.8 | insert 96mm static (repair: otherside) | ok part 100% | exempt | ok | no class | ok 2.3 m (follow3) | off @276.0 (freeze 266.5: beat 9.50 in) | frozen eye | — |
| S9.9 | close 85mm static | ok face 100% | exempt | ok | no class | ok 2.2 m (lead1) | one @279.78 (the phrase's 1) | frozen eye; note eye | — |


## The machine

- **Before:** GPU 4%, 291 MiB, no Eevee job; RAM 35 GB available; disk 83 GB free (92%). The crowd agent's three Cycles CPU renders (`m5_crowd_dress.py`, `-t 3` each) were running, load about 10.
- **After:** GPU 0 %, 291 MiB; RAM 2 GB used, 35 GB available; disk 81G free (92%); `renders/m5/cameras/` 41M (with `_pass1` and `_pass2`).
- **What I ran:** 4 Python workers (one 664 s run, plus one 4-shot test), and one workbench Blender (`-t 4`) for the 57 stills after checking the GPU had no Eevee job.

## Open questions

- **C25.** S4.7 and S4.7b as static closes: the 2 m and rule 2 hold. Her face and "his face out of frame" read as in
  the needs above, and the camcorder is out of S4.7's frame. Take these for the animatic and judge the face there? Or
  try a different static angle per beat of the hold?
- **C26.** Four shots clear crowd dancers from the crew's 2 m (C18): S2.1 (2 dancers), S2.3 (10), S2.5 (6), S4.2 (2).
  They are listed per shot in config `crowd_cleared_for_crew`. Should the crowd's next round keep crew circles at these
  camera positions, so the animatic's floor has no gaps?
- **C27.** S10-S12: rig round 31 is committed (5e2ac75; the crowd's bridge, final and final_freeze spans). The final
  chorus's cameras (the montage, S11.7's packed wide, S11.8's reel to her ear, the final freeze) are the next pass,
  after round 32.
