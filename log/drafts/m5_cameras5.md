# M5 stage 2, fifth pass: the cameras on rig rounds 32-33 (draft for the logs)

Agent draft, 2026-11-29, after decisions 95-102, for the lead to fold into the production log, AI changes and
decisions. Nothing is committed; no generation.

## Inputs

- **The class:** the whole song on one clock, across 14 spans: prelude, verse1 to verse3, clones, freeze, bridge,
  final, final_freeze.
  - The whispers are leaned (round 33). Partner 4 leaves through `out_via` with the box (`verse3/box.json`).
- **The scenes on their own clock:** `door/` (S5.2-S5.7: the Follow and the third dancer) and `door_s13/` (S1.3: the
  Follow at the rack). In those shots they replace her floor copy, and the floor plays behind at the same song time.
- **The montage:** variants `montage_k*/` at their cuts (`montage.json`). The slot's lead is the class's own face
  (decisions 71 Q17), counted as a dancer, not a clone, in that slot.
- **The crowd:** `crowd_solved` over the same spans, including the prelude's first counts, the third dancer
  (`kp_stranger`; no look of his own, exempt from rules 2 and 3 and Q19), and solve D's clones. The cast is from
  `config/m5_crowd_cast.json`.
- **The tape:** `config/m5_sequence.json` as it is now, S4.2 from rig 74.0 at 0.5x. S4.2's camera path is native to
  it (rig_frames in camera.npz).
- **Hashes:** `config/m5_cameras.json` inputs. The crowd's joints are stored per dancer over their own frames, to fit
  229 people in memory.

## 1. The whispers on the leaned joints (`--whisper`; S2.5 left as accepted, decisions 98)

**The search:** static cameras 1.6-2.6 m high, every 5° round the couple at 3.5-11 m, inside the hall, the lens for
her head at about 110 px. Scored on:
- his mouth within one of her head radii of her ear in frame, with her face reading, over the words (`words_share`;
  the words' frames sampled every 2nd frame);
- the same over the shot;
- her face;
- his eyes seen;
- foreground crossings (a nearer head anywhere in frame);
- crew space 2 m and rule 2, both hard.

A whisper shot takes the search's best camera where its words_share is over 0; otherwise the planned camera stays.
The per-frame count is on the camera the plan now has (`renders/m5/cameras/_whisper5/per_frame.json`).

| Shot | Words (beats) | Pass hard | Best camera | Words share | Mouth at ear (shot) | Her face | His eyes seen | Crossings | Crew | Per frame |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S4.7 | [100.97, 102.9] | 157 of 1640 | 262.5 mm at [4.676, -12.499, 2.3] | 0.62 | 0.68 | 0.72 | 0.76 | 0 | 2.99 | whisper search: 24 of 39 words frames with both (mouth 28, face 35, his eyes 39) |
| S4.7b | [109.9, 112.1] | 152 of 1632 | 262.0 mm at [-1.146, -13.49, 1.9] | 0.71 | 0.56 | 0.56 | 0.83 | 0 | 2.73 | whisper search: 29 of 42 words frames with both (mouth 38, face 33, his eyes 42) |
| S6.9 | [196.99, 199.0] | 1033 of 1612 | 110.4 mm at [1.808, -9.137, 2.6] | 0.82 | 1.0 | 0.82 | 0.95 | 0 | 2.32 | whisper search: 33 of 40 words frames with both (mouth 40, face 33, his eyes 40) |
| S7.2 | [204.3, 206.2] | 1246 of 1620 | 87.4 mm at [2.547, -7.289, 2.6] | 0.64 | 0.63 | 0.67 | 0.97 | 0 | 2.99 | whisper search: 24 of 38 words frames with both (mouth 24, face 29, his eyes 38) |

| Shot | Cam | 1 Follow | 2 Dark in view | 3 Behind at keys | 4 Q19 (<40 px at 1280) | 5 Crew | 6 Cut | 7 Needs | Landmarks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S4.7 | close 262mm static | FAIL face 71% | ok 100% [follow4 + 6 crowd] hid follow2,lead1 | FAIL lead_W10a@first (115 deg, 62 px); follow_W11b@last (120 deg, 54 px) | follow5 76/114; follow4 88/132; crowd 0 of 7 under 40 | ok 3.0 m (lead_E01b) | off @101.0 (WHIP 99: beat 2.00 in) | ear FAIL; partner ok | camcorder out |
| S4.7b | close 262mm static | FAIL face 52% | ok 100% [follow4, lead4, lead5 + 3 crowd] hid follow1,follow2,lead1 | ok | lead5 66/99; lead4 76/114; follow5 77/115; follow4 89/134; crowd 0 of 3 under 40 | ok 2.7 m (follow_W00a) | off @110.0 (WHIP 107: beat 3.00 in) | ear FAIL | — |
| S6.9 | close 110mm static | FAIL face 81% | ok 100% [follow4, lead1 + 1 crowd] | FAIL lead1@first (153 deg, 112 px); follow_W09a@first (115 deg, 36 px) | follow4 70/105; lead1 107/161; crowd 2 of 2 under 40 | ok 2.3 m (lead0) | off @197.0 (WHIP 195: beat 2.00 in) | ear FAIL; partner ok | backroom_door out, tapes out |
| S7.2 | close 87mm static | FAIL face 77% | ok 100% [follow4, lead1] | ok | follow4 69/104; lead1 112/167 | ok 3.0 m (follow3) | off @204.0 (WHIP 203: beat 1.00 in) | ear ok | — |

## 2-8. The shots the decisions named

| Shot | Cam | 1 Follow | 2 Dark in view | 3 Behind at keys | 4 Q19 (<40 px at 1280) | 5 Crew | 6 Cut | 7 Needs | Landmarks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S2.3 | close 50mm follow_face (repair: search_without_toward) | ok face 100% | ok 100% [follow4 + 9 crowd] hid follow2 | FAIL follow4@first (140 deg, 54 px); follow_W09b@first (132 deg, 27 px); follow_W11a@first (115 deg, 22 px); lead_W10a@first (113 deg, 27 px); follow_W05b@last (146 deg, 29 px) | follow4 54/81; crowd 12 of 12 under 40 | ok 2.1 m (lead_E05a) | anchor @31.0 | note eye | — |
| S3.1 | wide 28mm pan | ok inview 100% | ok 100% [follow0, follow1, follow2, follow4, lead1, lead4, lead5 + 1 crowd] | ok; small (<20 px): 16 | **follow0 6/9**; **follow1 6/9**; **lead1 6/10**; **follow2 6/10**; **follow4 8/13**; **lead4 10/14**; **follow5 10/15**; **lead5 12/18**; crowd 56 of 56 under 40 (camera-real) | ok 4.0 m (follow_C3) | rotation @54.0 | rotation ok | instructor in |
| S2.6 | insert 45mm static | n/a | exempt | ok | no class | ok 2.2 m (follow_E05b) | off @44.0 (WHIP 40: beat 4.00 in) | note eye | hall_window out, apartment_window in |
| S5.6 | close 60mm static | ok face 100% | FAIL 0% [] | ok | no class | ok 2.5 m (follow3) | off @135.0 (walk_off 127: beat 8.00 in) | note eye | dj_booth out, door in |
| S7.3 | medium 32mm pan | n/a | ok 100% [follow2, lead1] | FAIL follow2@first (175 deg, 32 px); lead1@first (149 deg, 46 px); follow2@last (161 deg, 32 px) | **follow2 32/48**; lead1 44/65 | ok 2.1 m (follow4) | off @207.0 (WHIP 203: beat 4.00 in) | note eye | box in |
| S8.2 | wide 28mm static | ok figure 100% | exempt | ok | no class (camera-real) | ok 4.9 m (clone_follow_W00a) | anchor @228.0 | note eye | clock out, slot_line in |
| S4.2 | insert 99mm track | ok part 100% | ok 100% [follow4, lead4, lead5 + 1 crowd] hid follow2,lead1 | ok | lead4 61/91; follow5 64/96; follow4 96/145; crowd 1 of 1 under 40 | ok 2.1 m (lead_E04a) | anchor @76.0 | cards ok; hands_joined ok | — |

- **S2.3:** her face at the keys [60.1, 71.7] degrees (the key limit is 80, hard).
- **S3.1:** the Follow in view (head or body) 100% of the shot (70% asked, hard).
- **S2.6:** landmarks {"hall_window": "out", "apartment_window": "in"}. The apartment window is required, dark in 2015 (the set's
  state).
- **S7.3:** the box (verse3/box.json, per frame) is in frame.
- **S8.2:** the slot line on lane 1 is in frame; the clock is
  out. Lens 28.0 mm, aim [-4.881, 5.318, -0.511].
- **S4.2:** native on the tape (rig frames [1516, 1595]; its camera.npz `rig_frames` start at rig beat 74.0).

## 9. The prelude and the door scene

| Shot | Cam | 1 Follow | 2 Dark in view | 3 Behind at keys | 4 Q19 (<40 px at 1280) | 5 Crew | 6 Cut | 7 Needs | Landmarks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S1.1 | wide 24mm static | n/a | ok 100% [follow0, follow4, lead1] | ok; small (<20 px): 15 | **follow4 5/8**; **lead1 8/11**; **follow0 9/14**; crowd 29 of 29 under 40 (camera-real) | ok 9.6 m (follow_E01b) | off @-0.36 (before the dance) | note eye | door in |
| S1.2 | wide 28mm static | ok figure 100% | ok 100% [follow1, follow2, follow4, lead1, lead4, lead5] | ok; small (<20 px): 7 | **lead5 7/11**; **follow4 8/12**; **lead4 8/12**; **follow2 12/18**; **lead1 15/22**; **follow1 15/22**; crowd 42 of 42 under 40 (camera-real) | ok 5.0 m (follow_W00a) | one @8.0 (the phrase's 1) | note eye | clock in |
| S1.3 | medium 30mm static (repair: raised2.25) | ok figure 100% | exempt | ok | no class | ok 2.2 m (lead_E01a) | off @12.0 (before 0: beat 12.00 in) | note eye | coat_rack in, coat in |
| S5.1 | medium 62mm static | ok face 100% | ok 100% [follow2 + 4 crowd] hid follow4,lead4 | FAIL follow2@last (138 deg, 49 px) | follow2 47/70; crowd 4 of 6 under 40 | ok 2.3 m (lead_W07a) | anchor @120.0 | note eye; partner ok | — |
| S5.2 | medium 35mm pan | ok figure 100% | FAIL 0% [] | ok | no class | ok 3.7 m (stranger) | off @124.0 (SP 121: beat 3.00 in) | note eye | door_sign in, door in |
| S5.3 | insert 38mm static (repair: back0.1+clear_crowd) | ok part 100% | exempt | ok | no class | ok 2.2 m (follow3) | one @127.0 (walk_off 127: its 1) | note eye | coat_rack in, coat in |
| S5.4 | insert 42mm static (repair: back0.2) | ok part 100% | exempt | ok | no class | ok 2.1 m (stranger) | off @129.0 (walk_off 127: beat 2.00 in) | note eye | coat_rack in, coat in |
| S5.5 | insert 60mm static (repair: back0.2+clear_crowd) | ok part 100% | exempt | ok | no class | ok 2.3 m (follow3) | off @131.0 (walk_off 127: beat 4.00 in) | note eye | door in |
| S5.6 | close 60mm static | ok face 100% | FAIL 0% [] | ok | no class | ok 2.5 m (follow3) | off @135.0 (walk_off 127: beat 8.00 in) | note eye | dj_booth out, door in |
| S5.7 | medium 28mm pan | ok figure 100% | ok 100% [follow0, follow1, follow2, follow4, lead1, lead4, lead5] | ok; small (<20 px): 6 | **follow0 6/9**; **lead5 6/10**; **lead4 7/11**; **follow4 7/11**; **follow5 7/11**; **lead1 10/14**; **follow2 10/15**; **follow1 10/16**; crowd 2 of 2 under 40 | ok 2.3 m (follow3) | off @140.0 (walk_off 127: beat 13.00 in) | note eye | — |

## 10. S10-S12 on solve D

S10.1-S10.6, S11.5, S11.6 and S12.4 have no floor picture and stay on paper.

| Shot | Cam | 1 Follow | 2 Dark in view | 3 Behind at keys | 4 Q19 (<40 px at 1280) | 5 Crew | 6 Cut | 7 Needs | Landmarks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S11.1 | medium 43mm track (repair: clear_crowd) | ok figure 100% | exempt | ok | no class | ok 2.1 m (clone_lead_W08a) | one @312.0 (SPH 312: its 1) | cards ok; montage eye | — |
| S11.2 | medium 42mm track (repair: clear_crowd) | ok figure 100% | exempt | ok | lead5 68/102 | ok 2.1 m (clone_lead_W09a) | off @316.0 (SPH 312: beat 4.00 in) | cards ok; montage eye | — |
| S11.3 | medium 42mm track (repair: clear_crowd) | ok figure 100% | exempt | ok | **lead4 38/57** | ok 2.4 m (follow3) | anchor @320.0 | cards ok; montage eye; anchor FAIL | — |
| S11.4 | wide 24mm static | FAIL figure 98% | exempt | ok | no class | ok 7.0 m (lead1) | one @324.0 (SP 324: its 1) | push ok | slot_line in |
| S11.6a | medium 38mm track (repair: clear_crowd) | ok figure 100% | exempt | ok | no class | ok 2.1 m (clone_follow_W01a) | one @336.0 (SP 336: its 1) | montage eye | — |
| S11.7 | wide 28mm static | ok figure 100% | exempt | ok | no class (camera-real) | ok 4.9 m (clone_follow_W00a) | off @339.0 (SP 336: beat 3.00 in) | unison eye | clock in |
| S11.7a | wide 26mm static | FAIL figure 29% | exempt | ok | no class | ok 4.5 m (clone_lead_W05b) | one @344.0 (the phrase's 1) | unison eye; clones eye | — |
| S11.8 | close 236mm static (repair: search_wider) | FAIL face 81% | exempt | ok | no class | ok 2.1 m (lead4) | off @349.0 (SPH 348: beat 1.00 in) | ear ok | — |
| S12.1 | medium 42mm track (repair: az+10+clear_crowd) | FAIL face 63% | exempt | ok | no class | ok 2.2 m (lead1) | one @352.0 (the phrase's 1) | cards ok; push ok | — |
| S12.2 | medium 24mm static (repair: otherside_az-10) | ok figure 100% | exempt | ok | no class | ok 2.1 m (lead3) | anchor @356.0 | anchor ok | — |
| S12.2a | insert 99mm static (repair: az+10) | ok part 100% | exempt | ok | no class | ok 2.2 m (clone_follow_W05a) | anchor @361.0 | hands_joined ok | — |
| S12.3 | medium 45mm static | ok figure 100% | exempt | ok | no class | ok 2.0 m (clone_lead_W04b) | one @365.0 (freeze 365: its 1) | frozen eye; note eye | hall_window in, apartment_window in |

- **S11.8 is provisional** (rig round 34 changes the reel at 348).
- **The montage shots** cut their camera with the montage: one camera per slot on that slot's couple, the lane lock
  on her lane in that variant.

## 11. Question 19 and the banned figures, over everything

- **Route (b) shots with a flagged dancer:** 29 (camera-real and clones exempt; pass 3: 26).
- **Dancer-shots:** 198 (class 74, crowd
  124), across 57 dancers.
- **Wides among them:** S6.1, S6.2b, S6.6, S6.7, S7.1.
- **Shots:** S2.1, S2.2, S2.3, S2.5, S2.7, S2.8, S3.2, S3.2a, S4.2, S4.3, S4.5, S4.6, S5.1, S5.7, S5.8, S6.1, S6.2, S6.2a, S6.2b, S6.3, S6.5, S6.6, S6.7, S6.8, S6.9, S7.1, S7.3, S7.5, S11.3.
- **Banned figures (8, 23, 43):** 0 shots flag
  one. {}

## Summary

{"computed": 77, "paper": 13, "1_follow": {"pass": 51, "fail": 17, "n/a": 9}, "2_dark": {"pass": 46, "fail": 2, "exempt": 29}, "3_behind": {"pass": 53, "fail": 24, "small_only": 11, "overheads_above": 3}, "5_crew": {"pass": 77, "fail": 0}, "6_cut": {"anchor": 16, "rotation": 3, "one": 24, "off": 34}, "7_needs": {"ok": 48, "fail": 7, "by_eye": 49}, "landmarks": {"pass": 72, "fail": 5}, "required": {"pass": 8, "fail": []}, "hard_fail": ["S5.2", "S5.6"], "unrepaired": ["S5.2", "S5.6"]}

- **Hard fails** (rule 2, crew space, required motifs, the Follow where made hard): S5.2, S5.6.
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
| S5.3 | 5_crew | back0.1+clear_crowd |
| S5.4 | 5_crew | back0.2 |
| S5.5 | 5_crew | back0.2+clear_crowd |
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
| S11.3 | 5_crew | clear_crowd |
| S11.6a | 5_crew | clear_crowd |
| S11.8 | 5_crew | search_wider |
| S12.1 | 5_crew | az+10+clear_crowd |
| S12.2 | 5_crew | otherside_az-10 |
| S12.2a | 5_crew | az+10 |

## What met and what didn't

- **Hard constraints:**
  - Crew space holds in all 77 computed shots.
  - The required motifs hold in all 8 that have them: S2.2's camcorder, S2.6 and S12.3's lit or dark apartment
    window, S6.9a's tapes, S7.3's box, S7.4's window frame, and S8.2 and S11.4's slot line.
  - Rule 2 fails in 2: S5.2 and S5.6.
- **The door scene's rule 2 (S5.2, S5.6) is a geometric conflict, not a camera miss.**
  - S5.2's picture is the door sign, and S5.6's is her face at the door with the third dancer at her right ear. Any
    camera that holds the sign, or her face at the handle, faces the door wall, and the floor is behind it.
  - After beat 124 the hall's crowd is the 2025 floor's four couples, also on the floor.
  - The repair tried 30-odd cameras each (raised, stepped back, turned): a dark-skinned dancer is in view in 0% of the
    frames in all of them.
  - S5.7 (she turns back to the floor) now meets it, from the door's +X side looking up the hall: the class beyond her.
- **The whispers (decisions 102):** with round 33's lean, a static camera holds his mouth at her ear with her face
  reading during the words in 24 of 39 frames (S4.7), 29 of 42 (S4.7b), 33 of 40 (S6.9) and 24 of 38 (S7.2). Before
  the lean (pass 4) it was 0.
  - Each keeps 2 m with nothing cleared, rule 2 at 100%, and no crowd head in front of her.
  - His eyes stay in frame in every frame of the words. The lean puts his face beside hers, so "his face out of
    frame" is still the edit's or route (b)'s crop, not the camera's.
- **S2.3:** her face at both keys, at 60° and 72° (under the 80° asked). That cost the string lights: the search keeps
  her face over the motif now, and the lights are out of frame.
- **S3.1:** the Follow is in view (head or body) in 100% of the shot, from the stage end, but small (7-8 px at the keys).
- **S2.6:** the apartment window across the street is in frame through the glass (dark, the 2015 state). The hall
  window's own frame is not (a 45 mm close on the glass).
- **S5.6:** re-aimed on the rig's marks from her left, so his head is behind hers. Her face reads 100%, and the third
  dancer's head is in view at both keys and the middle.
- **S7.3:** the box (verse3/box.json) is in frame on Partner 4's new path.
- **S8.2:** tilted until lane 1's slot line is in frame. The clock falls out: from the balcony, 28 mm can't hold the
  clock high on the west wall and the slot line on the floor together.
- **S4.2:** on the new tape natively. Its camera.npz carries rig_frames from rig beat 74.0 at 0.5x, so the animatic
  needn't re-index it.
- **The prelude and the door scene:**
  - S1.1 and S1.2 are on the prelude's first counts.
  - S1.3 is on door_s13, raised 2.25 m for the crew.
  - S5.1 has the real third dancer (kp_stranger).
  - S5.2-S5.7 are on the door scene, with the props from door.json.
  - S5.3-S5.5 are inserts, exempt (C11).
- **S10-S12:**
  - The montage shots cut a camera per slot, on that slot's couple, clearing that slot's camera-lane couple and crowd
    clones for the crew.
  - S11.4 is over lane 1 with the slot line, S11.7 is camera-real, and S12.3 holds the frozen couple and the lit
    window across the street.
  - S11.8 is provisional until round 34.
  - S10.1-S10.6, S11.5, S11.6 and S12.4 stay on paper (no floor picture).
- **Question 19:** 29 route (b) shots (26 in pass 3): newly S5.7 (the floor beyond her, small), S6.9 (the whisper
  camera's background) and S11.3 (the montage's background). None dropped out.
- **Banned figures:** none in any shot.

## Proposals

1. **Take the fifth pass** as the animatic's cameras for slices 2 and 4 and the re-renders.
2. **Drop the animatic's S4.7 override** (`config/m5_animatic.json` camera_override, from `_whisper/chosen.json`).
   The plan carries the leaned whisper cameras itself now, and the old file is left as it was.
3. **The door scene's rule 2:** treat S5.2 (the door sign) and S5.6 (the third dancer at her ear) as the door scene's
   own inserts, extending C11. Or bring a dark-skinned adult into the scene: one of the crowd couples that leave the
   floor at 124 walking out through the door during S5.2, or a patron at the rack. Not the doorman alone (C14).
   Recommended: the leaving couple, a rig change that keeps the picture true.
4. **Re-run S11.8** with `--whisper` after round 34, as the other whispers were.

## Open questions

- **C31.** S5.2 and S5.6: exempt as door-scene inserts, or a leaving crowd couple staged through the door?
- **C32.** The whispers: his mouth at her ear with her face in 62-83% of the words' frames, his eyes in all of them.
  Is "his face out of frame" for the edit's or route (b)'s crop, or should the rig's lean bring his head behind hers?
- **C33.** S2.3: her face at the keys and no string lights, or the lights back at her face's cost?
- **C34.** S8.2: the slot line (decisions 101) or the clock at 4:00 (the cut list's undercurrent)? This camera can't
  hold both; a 24 mm from lower on the balcony might.
- **C35.** The montage clears each slot's camera-lane couple for the whole shot, an approximation: they also leave
  the other slots' backgrounds. Is that acceptable for the animatic?
- **C36.** S11.4: the Follow is out of the overhead's frame at its first key (she travels in from the slot's end).
  Widen it, or accept?
- **C38.** S4.7's undercurrent, the camcorder's red light blinking twice, is out of the whisper camera's frame (262 mm
  from the entrance end). Should the search take the camcorder as a required motif at some cost to the words share,
  or should the edit carry the blink elsewhere? S6.9's tapes are S6.9a's now, so S6.9's own landmark check lists them
  out by design.
- **C37.** S3.1: the Follow is in view throughout but at 7-8 px from the stage end. Is "in view" enough, or does she
  need to read?


## The full checks table (fifth pass)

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
| S4.7 | close 262mm static | FAIL face 71% | ok 100% [follow4 + 6 crowd] hid follow2,lead1 | FAIL lead_W10a@first (115 deg, 62 px); follow_W11b@last (120 deg, 54 px) | follow5 76/114; follow4 88/132; crowd 0 of 7 under 40 | ok 3.0 m (lead_E01b) | off @101.0 (WHIP 99: beat 2.00 in) | ear FAIL; partner ok | camcorder out |
| S4.7a | wide 26mm static | FAIL figure 95% | ok 100% [follow0, follow2, follow4, lead1, lead4, lead5 + 1 crowd] | FAIL lead_W05a@first (149 deg, 22 px); lead_W05a@last (149 deg, 22 px); small (<20 px): 29 | **follow0 11/17**; **lead5 11/17**; **lead4 12/19**; **follow5 13/20**; **follow4 14/21**; **follow2 15/22**; **lead1 17/25**; crowd 31 of 31 under 40 (camera-real) | ok 4.7 m (lead_W05b) | one @104.0 (the phrase's 1) | class_push ok | — |
| S4.7b | close 262mm static | FAIL face 52% | ok 100% [follow4, lead4, lead5 + 3 crowd] hid follow1,follow2,lead1 | ok | lead5 66/99; lead4 76/114; follow5 77/115; follow4 89/134; crowd 0 of 3 under 40 | ok 2.7 m (follow_W00a) | off @110.0 (WHIP 107: beat 3.00 in) | ear FAIL | — |
| S4.7c | wide 24mm static (repair: raised3) | FAIL figure 0% | ok 100% [follow0, follow4, lead4, lead5] | ok; small (<20 px): 18 | **follow0 7/11**; **lead5 9/13**; **follow5 10/15**; **lead4 10/16**; **follow4 12/19**; crowd 35 of 35 under 40 (camera-real) | ok 2.7 m (lead_E02a) | off @116.0 (LSP 115: beat 1.00 in) | note eye | string_lights in |
| S5.1 | medium 62mm static | ok face 100% | ok 100% [follow2 + 4 crowd] hid follow4,lead4 | FAIL follow2@last (138 deg, 49 px) | follow2 47/70; crowd 4 of 6 under 40 | ok 2.3 m (lead_W07a) | anchor @120.0 | note eye; partner ok | — |
| S5.2 | medium 35mm pan | ok figure 100% | FAIL 0% [] | ok | no class | ok 3.7 m (stranger) | off @124.0 (SP 121: beat 3.00 in) | note eye | door_sign in, door in |
| S5.3 | insert 38mm static (repair: back0.1+clear_crowd) | ok part 100% | exempt | ok | no class | ok 2.2 m (follow3) | one @127.0 (walk_off 127: its 1) | note eye | coat_rack in, coat in |
| S5.4 | insert 42mm static (repair: back0.2) | ok part 100% | exempt | ok | no class | ok 2.1 m (stranger) | off @129.0 (walk_off 127: beat 2.00 in) | note eye | coat_rack in, coat in |
| S5.5 | insert 60mm static (repair: back0.2+clear_crowd) | ok part 100% | exempt | ok | no class | ok 2.3 m (follow3) | off @131.0 (walk_off 127: beat 4.00 in) | note eye | door in |
| S5.6 | close 60mm static | ok face 100% | FAIL 0% [] | ok | no class | ok 2.5 m (follow3) | off @135.0 (walk_off 127: beat 8.00 in) | note eye | dj_booth out, door in |
| S5.7 | medium 28mm pan | ok figure 100% | ok 100% [follow0, follow1, follow2, follow4, lead1, lead4, lead5] | ok; small (<20 px): 6 | **follow0 6/9**; **lead5 6/10**; **lead4 7/11**; **follow4 7/11**; **follow5 7/11**; **lead1 10/14**; **follow2 10/15**; **follow1 10/16**; crowd 2 of 2 under 40 | ok 2.3 m (follow3) | off @140.0 (walk_off 127: beat 13.00 in) | note eye | — |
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
| S6.9 | close 110mm static | FAIL face 81% | ok 100% [follow4, lead1 + 1 crowd] | FAIL lead1@first (153 deg, 112 px); follow_W09a@first (115 deg, 36 px) | follow4 70/105; lead1 107/161; crowd 2 of 2 under 40 | ok 2.3 m (lead0) | off @197.0 (WHIP 195: beat 2.00 in) | ear FAIL; partner ok | backroom_door out, tapes out |
| S6.9a | insert 45mm static | n/a | exempt | ok | no class | ok 8.2 m (instructor) | off @199.0 (WHIP 195: beat 4.00 in) | note eye | backroom_door in, tapes in |
| S7.1 | wide 22mm static | ok figure 100% | ok 100% [follow0, follow1, follow2, follow4, lead1, lead4] | ok; small (<20 px): 1 | **follow1 6/9**; **follow0 7/10**; **lead4 8/12**; **follow6 8/12**; **follow4 13/20**; **lead1 19/28**; **follow2 33/49** | ok 3.5 m (follow2) | one @200.0 (the phrase's 1) | partner ok; note eye | banner in |
| S7.2 | close 87mm static | FAIL face 77% | ok 100% [follow4, lead1] | ok | follow4 69/104; lead1 112/167 | ok 3.0 m (follow3) | off @204.0 (WHIP 203: beat 1.00 in) | ear ok | — |
| S7.3 | medium 32mm pan | n/a | ok 100% [follow2, lead1] | FAIL follow2@first (175 deg, 32 px); lead1@first (149 deg, 46 px); follow2@last (161 deg, 32 px) | **follow2 32/48**; lead1 44/65 | ok 2.1 m (follow4) | off @207.0 (WHIP 203: beat 4.00 in) | note eye | box in |
| S7.4 | insert 32mm static | n/a | exempt | ok | no class | ok 4.8 m (follow4) | one @211.0 (SP 211: its 1) | note eye | hall_window in, apartment_window in, hall_window_frame in |
| S7.5 | medium 50mm pan | ok figure 100% | ok 100% [lead1] | ok | **lead1 39/58** | ok 4.8 m (follow3) | anchor @215.0 | push ok | chair_w1|chair_e1 in |
| S7.6 | close 200mm follow_face (repair: search_wider_raised) | ok face 100% | ok 100% [follow2] | FAIL follow2@first (127 deg, 127 px) | follow2 127/191 | ok 2.2 m (follow4) | off @220.0 (SP 217: beat 3.00 in) | note eye | — |
| S8.1 | wide 17mm static | ok figure 100% | exempt | ok | no class | ok 2.9 m (clone_follow_E01a) | one @223.0 (SP 223: its 1) | clones eye; unison eye | — |
| S8.2 | wide 28mm static | ok figure 100% | exempt | ok | no class (camera-real) | ok 4.9 m (clone_follow_W00a) | anchor @228.0 | note eye | clock out, slot_line in |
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
| S11.3 | medium 42mm track (repair: clear_crowd) | ok figure 100% | exempt | ok | **lead4 38/57** | ok 2.4 m (follow3) | anchor @320.0 | cards ok; montage eye; anchor FAIL | — |
| S11.4 | wide 24mm static | FAIL figure 98% | exempt | ok | no class | ok 7.0 m (lead1) | one @324.0 (SP 324: its 1) | push ok | slot_line in |
| S11.6a | medium 38mm track (repair: clear_crowd) | ok figure 100% | exempt | ok | no class | ok 2.1 m (clone_follow_W01a) | one @336.0 (SP 336: its 1) | montage eye | — |
| S11.7 | wide 28mm static | ok figure 100% | exempt | ok | no class (camera-real) | ok 4.9 m (clone_follow_W00a) | off @339.0 (SP 336: beat 3.00 in) | unison eye | clock in |
| S11.7a | wide 26mm static | FAIL figure 29% | exempt | ok | no class | ok 4.5 m (clone_lead_W05b) | one @344.0 (the phrase's 1) | unison eye; clones eye | — |
| S11.8 | close 236mm static (repair: search_wider) | FAIL face 81% | exempt | ok | no class | ok 2.1 m (lead4) | off @349.0 (SPH 348: beat 1.00 in) | ear ok | — |
| S12.1 | medium 42mm track (repair: az+10+clear_crowd) | FAIL face 63% | exempt | ok | no class | ok 2.2 m (lead1) | one @352.0 (the phrase's 1) | cards ok; push ok | — |
| S12.2 | medium 24mm static (repair: otherside_az-10) | ok figure 100% | exempt | ok | no class | ok 2.1 m (lead3) | anchor @356.0 | anchor ok | — |
| S12.2a | insert 99mm static (repair: az+10) | ok part 100% | exempt | ok | no class | ok 2.2 m (clone_follow_W05a) | anchor @361.0 | hands_joined ok | — |
| S12.3 | medium 45mm static | ok figure 100% | exempt | ok | no class | ok 2.0 m (clone_lead_W04b) | one @365.0 (freeze 365: its 1) | frozen eye; note eye | hall_window in, apartment_window in |


## The machine

- **Before:** GPU 100% and 12 GB (the look test's ComfyUI and two animatic Blender renders); RAM 13 GB available; disk 81 GB free.
- **During my stills (15:22-15:37):** only ComfyUI was on the GPU (15.7 GB, the look test), with no Eevee render.
- **After:** GPU 0 %, 797 MiB; RAM 32 GB available; disk 70G free (93%); `renders/m5/cameras/` 52M.
- **What I ran:** 3 Python workers (memory: each holds the whole song's rig in about 1 GB, the crowd stored per dancer over its own frames) and one workbench Blender (`-t 4`, 77 stills, about 15 min).
- **people.json** changed at 15:16:05 (rig round 34). The final run (15:21) loaded that version. The whisper search (14:51) ran on the version before it; round 34 touches only the reel at 348, outside the whispers.
