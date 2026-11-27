

## 34. 2026-11-27 — M3: the dance rig, twenty-third round: her way out of the whip for every whip, his forearm off her arm (built by a subagent, reviewed by the agent; human interventions 20; Blender 5.2.5, Eevee)
Decisions 33 accepted proposals 112 and 114 to 117, kept 113 for now with its anchor cost sent back, and recorded 118. Round 23's
order: A, her way out of the whip, 5 to the anchor, as a pattern change for every whip, the anchor no deeper; B, his forearm out
of her armpit; C, round 22 kept. The answers to questions 76 to 81: neither trade (76); Lead 5 at 34 and Lead 6 at 85 left as
they are (77); the feet between at 84/91 accepted, kept at 84 or more (78); knee jumps by two targets, none over 10.6 cm and at
most 85 over 6 cm (79); B this round (80); a pattern change for everyone, per-couple pieces kept only where they still help
after it (81).

**Where it landed** (round 22 -> round 23; the table is in the report):
- **A, her way out as a pattern change: met, with one couple's piece.** Her legs through each other in the whips 6 -> 0 frames
  (target 4); her shins under 6 cm there 3 -> 0 (target 3). The anchor (`anchor.py`): the whips' median 5.6 -> 4.3 cm, deepest
  10.9 -> 7.5, every whip within round 21 + 1 cm (round 22: three over) and shallower than round 21. Her path leaves him along the
  slot sooner and takes 2.9 counts, for every whip; chorus 1's whip at 85 (Lead 6, follow0) takes 3.0 (the one per-couple
  piece added); round 22's per-couple steps of 6 are off. Why the anchor dips: the walk back is twice the sugar push's (below).
- **B, his forearm out of her armpit: better, not met.** On the mesh 2.4/2.4/2.3 -> 2.1/2.2/2.1 cm at the median, deepest
  5.4/3.8/5.2 -> 4.1/3.2/4.3 (targets 1.5 and 3). The middle and elbow thirds came down to 0.8 to 2.4; her armpit's third stays
  2.3 to 2.5, where the nearest point is her shoulder joint (question 82). Her left hand sits in the middle third of his upper
  arm through the hold.
- **C, round 22 kept, with small misses from A's plan.** Kept: signals clean, turns, speeds (hand moves over 1.3 m/s 0/1/1),
  shoulder gate 94 -> 93, the tuck turn's legs (22 frames), hand, wrist and elbow jumps 0, partners' feet outside the hold 0, at
  79 her knee and crossed feet gone, every draw 0.1 to 0.35 beat ahead of her curve, the feet between 84/91, knee jumps 81 -> 77
  over 6 cm and none over 10.6 (largest 9.7). Missed by small amounts, all with A's plan (B alone on round 22's plan left each as
  round 22): the dip at 2 within round 15 + 1 cm 11 -> 10 of 11, his legs in the whips 1 -> 2 frames, his pelvis at 2 within
  round 19 + 1 cm 9 -> 6 of 11, partners' feet in the hold 1 -> 4 frames, his forearm in her torso's capsule in chorus 1 2.6 ->
  3.0 cm (question 84).

**A. Her way out of the whip, for every whip.** *Why the whip's anchor dips* (`anchorprobe.py` on the plan, `anchorpose.py` on
the pose, `travel.py` on the plan; traced in verse 1's whip at 40, follow1): from 5 she walks back the slot's whole length, 108 to
118 cm of path in three steps (5, 6, 7), against 50 to 60 cm for the sugar push's walk back on 3 to 5. Her centre of mass peaks at
0.89 to 0.97 m/s at 6.2, the fastest walk in the dance, and is still going 0.6 m/s as she lands 7. Her steps of 6 and 7 are 40
to 52 cm strides; as each lands, the trailing foot is 37 to 44 cm from its hip, so her hips drop: 6.7 cm at 6.24 and 5.2 at
7.24 in that whip. What `anchor.py` reads on 6.5 to 8 is the end of the stride into 7, not the anchor's settle. And her facing
turned to him evenly from 5 to 7.2 while her path left round him before running along the slot, so early on she travelled
sideways in her own frame: her right foot of 6 landed about 28 cm to the left of her left, a crossover. That is where her legs
went through each other at 26, 32 and 72.

*What changed* (`dance_steps.pat_WHIP`, her path from 5; every whip):
- **her way out leaves him along the slot sooner** (`WHIP_EXIT_D0_SLOT` 0.5): her path's first direction is half way from round
  him to along the slot, so she walks out of the turn more forward and less sideways round him, cutting the corner (her path 105
  to 116 cm, 3 cm shorter);
- **and takes a little longer** (`WHIP_EXIT_LEN` 2.75 -> 2.9 counts from 5): her peak 0.86 to 0.93 m/s (round 22: 0.89 to 0.97),
  still settling into her end at 8 (0.27 to 0.38 m/s, against 0.19 to 0.31);
- **chorus 1's whip at 85 (Lead 6, follow0; their only whip) over 3.0 counts** (`WHIP_EXIT_PAIR`, by "lead/follow"): at 2.9 her
  stride into 7 there landed later and its anchor went 3.7 -> 5.3 cm; at 3.0, 3.5. This is the one per-couple piece added.
- **round 22's per-couple steps of 6 off** (`WHIP_FOL_FEET_PAIR` empty; proposal 113): with the pattern change her legs at 26, 32
  and 72 are clear without them, and it was what deepened their anchors (question 76).

Her legs through each other in the whips 6 -> 0 frames; `own_shins`, her shins under 6 cm in the whips 3 -> 0. The anchor
(`anchor.py`, her pelvis below standing on 6.5 to 8, the deepest per whip, cm):

| Whip | Round 21 | Round 22 | Round 23 |
|---|---|---|---|
| verse 1, 32 (Lead 1, follow1) | 6.7 | 9.5 | 6.1 |
| verse 1, 40 (Lead 1, follow1) | 5.2 | 5.2 | 3.2 |
| verse 1, 40 (Lead 3, follow3) | 5.6 | 5.6 | 4.4 |
| verse 1, 26 (Lead 4, follow4) | 5.7 | 7.5 | 4.3 |
| verse 1, 34 (Lead 5, follow5) | 5.9 | 5.9 | 4.9 |
| verse 1, 34 (Lead 6, follow6) | 5.3 | 5.3 | 3.0 |
| rotation 1, 62 (Lead 3, follow4) | 4.8 | 4.8 | 4.3 |
| chorus 1, 72 (Lead 1, follow2) | 9.0 | 10.9 | 7.5 |
| chorus 1, 79 (Lead 4, follow5) | 6.0 | 6.0 | 4.8 |
| chorus 1, 85 (Lead 6, follow0) | 3.7 | 3.7 | 3.5 |
| chorus 1, 88 (Lead 3, follow4) | 5.6 | 5.6 | 4.1 |
| **the whips, median / deepest** | **5.6 / 9.0** | **5.6 / 10.9** | **4.3 / 7.5** |
| the sugar push (16), median / deepest | 0.6 / 1.2 | 0.6 / 1.2 | 0.6 / 1.2 |

Every whip within round 21 + 1 cm (round 22: 32, 26 and 72 over), and every one shallower than round 21. The other patterns'
anchors are as round 22 but two by 0.2 cm at the median (the left side pass 0.8 -> 1.0, the underarm pass 1.0 -> 1.2): the
couples' settle passes moving with the whips. The median is 4.3, not near the others' 0.6 to 1.3: what is left is her walk's
own length (question 83).

Kept: at 79 her knee and her crossed feet gone (no knee over 10 cm in any whip, no whip with her feet crossed into the hold),
partners' feet outside the hold 0. The J's timing moved with the footwork in three whips (verse 1's at 40 with Lead 1 and at 34
with Lead 5, chorus 1's at 88: the draw read at 1.97 to 2.07, 0.45 to 0.5 beat ahead of her curve), so each takes a draw per whip
(`dance.py`, `WHIP_J_DRAW_M_PAIR` and `WHIP_J_DRAW_SHIFT_PAIR` now take "lead/follow@beat"): 0.25 m 0.06 count later at 40,
0.28 m 0.04 later at 34 and 88. Every whip's draw is now 0.1 to 0.35 beat ahead of her curve. Later alone (J1, J3) their held
hands reached 1.34 to 1.58 m/s as he turned into the hold; smaller alone (0.25, J2), the draw at 34 and 88 never read.

*Tried and dropped* (full plans, each with `whip_entry` re-run; all without round 22's steps of 6):
- **her facing turned by 6.25** (E1): the anchor's median 5.6 -> 4.9, but she turned through her own legs at 5.7 to 5.9 in every
  whip (31 frames); **by 6.75** (F1): 4.9 and her legs 4, but chorus 1's at 72's knee bowed and three draws went out;
- **her path over 2.25 counts** (E2): 8.6 (faster, longer strides); **over 3.0 for every whip** (F3, G1, G3): 3.6 to 3.7, but her
  legs through 10 to 11 frames and knees bowed at &3 in two or three whips (the whip's search took other placements);
- **more of her path early, slowing into the anchor** (`WHIP_EXIT_SHAPE`, F2): 4.5, her legs 20 frames;
- **her anchor short of her end** (`WHIP_EXIT_SHORT_M` 0.2, the plan only): her way out 96 to 102 cm, but the next pattern made it
  up (48 cm at 1.26 m/s into the walk in of verse 1's next whip, 32 -> 40);
- **2.8 to 2.95 counts with 0.4 to 0.6 of her first direction along the slot** (H1 to H3, K1 to K3): her legs 2 to 12 frames, a
  knee bowed at &3 in one or two whips, or the anchor 4.3 to 5.2; for chorus 1's at 85 alone, round 22's way out (L1: 3.7) or
  2.9 counts at 0.25 (L3: 5.7, her knee).

**B. His forearm out of her armpit** (question 80). *As round 22 had it,* on the mesh his right forearm was a median 2.4 cm into
her left upper arm (2.4/2.4/2.3 by span, deepest 5.4/3.8/5.2), four-fifths of the frames in her armpit's third, as the hold forms
and through it.

*What changed* (`dance.py`, posing only, tried on round 22's plan and again on this round's): **her elbow turned off his forearm
as one smooth turn** (`Floor._ua_fa_smooth`; `CLOSED_UA_FA_TAU_S` 0.15 s, `CLOSED_UA_FA_MIN_M` 0.08 m, `CLOSED_UA_FA_MAX_DEG`
60): the least angle, either way round her shoulder-to-wrist line, that keeps her upper arm's line 8 cm off his forearm's, found
in 5-degree steps and low-passed in time, as his forearm's own push off her back is (proposal 104). Her hand and shoulder stay
where they were; only her elbow moves, so her hand on his arm keeps its place. Per span (frames over 1 cm; median; deepest):

| Span | All | Her armpit's third | Middle third | Her elbow's third |
|---|---|---|---|---|
| verse 1 | 316, 2.4, 5.4 -> 284, 2.1, 4.1 | 260, 2.5, 5.2 -> 255, 2.5, 4.1 | 36, 2.6, 4.3 -> 18, 1.2, 3.1 | 20, 3.0, 5.4 -> 11, 2.0, 3.6 |
| rotation 1 | 56, 2.4, 3.8 -> 52, 2.2, 3.2 | 48, 2.6, 3.8 -> 49, 2.5, 3.2 | 7, 2.4, 3.3 -> 3, 0.8, 3.1 | 1, 1.2, 1.2 -> none |
| chorus 1 | 215, 2.3, 5.2 -> 201, 2.1, 4.3 | 174, 2.4, 5.2 -> 181, 2.3, 4.3 | 29, 2.5, 4.4 -> 14, 1.2, 3.5 | 12, 3.0, 4.4 -> 6, 2.4, 3.4 |

The deepest is now as the hold forms (2.95 to 2.97, 0.16 to 0.20 of the way down her upper arm); rotation 1's at 5.15, as she
leaves.

*Not met:* the median 1.5 and the deepest 3 cm. The middle and elbow thirds came down (2.4 to 3.0 -> 0.8 to 2.4 at the median);
what is left is her armpit's third, as before (2.3 to 2.5): there the closest point of her upper arm to his forearm is at her
shoulder joint, which turning her elbow can't move. What would move it traded against what rounds 21 and 22 kept:
- **her elbow's pole pushed as a vector** (B3, B4, a smooth push): medians 1.5 to 2.5, deepest 3.1 to 3.8, but her folded arm's
  elbow flipped over 40 cm in a frame (elbow jumps 87 and 88) as the pole crossed her arm's line;
- **his hand further toward her spine** (13 cm across, B11): medians 1.4/1.9/1.2, but deepest 5.7 and his forearm 6.3 cm into her
  torso's capsule (round 22: 2.5), round 21's trade back; 17 cm (B12): worse;
- **his hand lower on her back** (7 and 10 cm, B1, B2): his forearm deeper in her arm (6.5 to 6.9) and in her torso (4.3 to 5.5);
- **his forearm's push off her back lifting it less** (B7, B8; B13 with the turn): his upper arm into hers (2.2 to 3.9 cm); more
  (B14): no change;
- **her hand higher or lower on his arm** (0.30 or 0.55 of the way to his elbow, B10, B15): no better, deepest 4.1 to 6.0, elbow
  jumps 3;
- **a wider turn** (0.09 m, up to 90 degrees, B9): elbow jumps 28; tau 0.1 s (B5, and J5 on this round's plan): two frames of
  follow1's left elbow at 6.1 to 6.3 cm.

Round 22's hold kept but in one place: elbow and wrist jumps 0; the upper arms in the hold 1.8 -> 1.1 cm (6 -> 1 frames); his
hand on her back 1.5/0.7/1.8 cm, as round 22; her fingers on his chest 2.5/2.0/2.0 -> 2.5/1.1/1.8; her held arm inside the
shoulder gate (none in the whip). His forearm in her torso's capsule 2.5/1.6/2.6 -> 2.6/1.5/3.0 cm: chorus 1's 3.0 is at 79
(Lead 4 with follow5, 3.32) and comes with A's plan (B alone on round 22's plan left it at 2.6).

**Her left hand on his upper arm.** The audit now says where along his upper arm her palm is, by thirds ("held: her left hand on
his upper arm, his shoulder's third | its middle third | his elbow's third", with u from his shoulder joint to his elbow): through
the hold it sits at 0.45 (the middle third, 537 couple-frames; 0.2 cm off his sleeve at the median, never in it), and only as she
lets go, at 5.7, does it leave toward his elbow (34 couple-frames, 2.4 to 6.3 cm off his sleeve). None of it is in his shoulder's
third: what looks like her hand by his collar in the close-up at 2.95 to 3.05 is the camera's angle from her left. The her-left
strip now runs 2.75 to 5.66.

**C. Round 22 kept, and what moved.**
- **The dip at 2** (her pelvis at 2 within round 15 + 1 cm): 11 -> 10 of 11; verse 1's whip at 32 (follow1) 2.0 -> 2.4 against
  2.2. The head within it in 11.
- **His legs in the whips 1 -> 2 frames:** the same moment as round 22, verse 1's whip at 26 (Lead 4), now 2.17 to 2.22, 2.5 cm.
- **His pelvis at 2 within round 19 + 1 cm, 9 -> 6 of 11:** verse 1's at 40 with Lead 1 (2.1 -> 2.4 against 2.3) and with Lead 3
  (1.5 -> 1.6 against 1.5), at 34 with Lead 6 (1.3 -> 1.5 against 1.4); still over as in question 77: 34 with Lead 5 (2.4) and
  chorus 1's at 85 (2.5 -> 2.4).
- **Partners' feet in the hold, 1 -> 4 frames** (1.0 -> 1.8 cm): Lead 1's right foot against his follow's right at 3.1 in verse 1's
  whip at 40 and chorus 1's at 72, 2 frames each. Outside the hold 0, as round 22.
- **The feet between, 84/91 as round 22** (kept at 84 or more): verse 1's at 40 with Lead 1 85 -> 75%, chorus 1's at 72 72 -> 78,
  at 85 72 -> 85.
- **Knee jumps over 6 cm 81 -> 77, the largest 9.7 cm** (targets: at most 85, none over 10.6: met).
- **The J** (`whip_entry` after every footwork trial): readable at a median 2.12 -> 2.09, every whip 0.1 to 0.35 beat ahead of her
  curve, his turn 0.0 to 0.45 after the draw, his step back on 1 5.7 to 10.0 cm.

**Against round 22** (the final run):
- `shoulder_rom` by the gate: 94 -> 93 arm-frames over; none in the whip;
- own legs (mesh, through): the whips 1 -> 2 his and 6 -> 0 hers, the tuck turns 22, the free spin 8, the leads' side pass 7 -> 6;
  all 47 -> 41; `own_shins`, her shins under 6 cm in the whips 3 -> 0;
- hand, wrist and elbow jumps 0, as round 22; knee jumps 81 -> 77 over 6 cm (largest 9.7); ankle jumps in a step 232 -> 237;
- the tuck turn's timing: `tuck_prog` medians 4.13, 4.73, 5.27, 5.40, as round 22; under the arm 10/10;
- signals: none at or below 0, no readable fails; the J as C above;
- turns: at most 485 degrees/s; vertical moves: follows 0.98 m/s, leads 1.22, as round 22;
- held hands: at most 1.30 m/s; hand moves over 1.3 m/s 0/1/1, as round 22;
- her forearm to his nose: at least 25.9 cm; her hand on his arm: at most -0.1 cm (never in his sleeve), now by thirds (B);
- `contact_audit`: partners' feet outside the hold 0, in the hold 1 -> 4 frames (1.0 -> 1.8 cm); in the hold his forearm against
  her torso 2.6 -> 3.0 cm, upper arms 1.8 -> 1.1, his hand on her back 1.8, his forearm on her back 3.1, her fingers on his
  chest 2.5 -> 2.45 (Spine1 1.25 -> 1.3); his forearm on her upper arm 5.4 -> 4.3 at most (B);
- the timing: median landings -23.5/36.8, -23.4/19.4 and -21.1/33.5 ms (leads/follows, per span; round 22: 36.4 and 32.3 for the
  follows in verse 1 and chorus 1);
- `whip_hold`: chests 9.2 cm apart at the median, pelvis to pelvis 0.40 m, leans 6.3 and 5.9 degrees, as round 22;
- the dip at 2: within round 15 + 1 cm in 11 -> 10 whips of 11, the head in 11 (C);
- her right foot between his 91%, his between hers 84%, as round 22; her feet crossed into the hold: none;
- rotation 1's anchor (`pelvis_drop`) 4.8 cm, as round 22 (`anchor.py`, counts 6.5 to 8: 4.8 -> 4.3); the whips' anchors as A;
- the knees over the feet (`t_knee13`): his p90 3.9, max 9.6 -> 10.2 (legs over 10 cm 0 -> 1 frame); hers p90 4.2, max 7.5 -> 8.3;
- his pelvis at 2 within round 19 + 1 cm in 9 -> 6 whips of 11 (C).

**Costs and where the time went.** From 05:10: the harness (round 22's, re-baselined on `dance_round22`), B's pose
trials on round 22's plan (B1 to B15, 2 minutes each, beside the plans) and the anchor traced by 05:45 (`anchorprobe.py`,
`anchorpose.py`, `travel.py`); six rounds of full plans, three at a time with 7 jobs, 20 to 24 minutes a plan (E1 to E3, F1 to F3,
G1 to G3, H1 to H3, K1 to K3, L1 to L3: 18 plans); six pose-only trials of the per-whip draws and the elbow turn on G2's plan (J1
to J6). Most of the time went on the way out's two knobs against her legs and knees, which move with every whip's search. The
final ran at 07:48 (`renders/m3/dance/logs/pipeline.log`); its plan is L2's, numerically, and its checks and joints are
identical to the L2 trial's:

| Stage | Seconds |
|---|---|
| footwork, built (whips in parallel 570, feet apart 20, own legs 139, last feet pass 10, whip lifts 0) | 751 |
| the spans, at once | 344 |
| videos | 160 |
| sheets | 12 |
| the ballroom test and the review video (53.13 s) | 28 |
| **All** | **1295** |

The signals chart (`review/m3_dance_signals.png`) now draws round 22 against round 23 (`dance_post.cmd_signals`).

**Strips**, round 22 above round 23 (`renders/m3/dance/strips/`):
- `verse1_26_couple_herlow_r22_r23.jpg`, `verse1_32_couple_herlow_r22_r23.jpg` and `chorus1_72_couple_herlow_r22_r23.jpg`:
  verse 1's whips at 26 (Lead 4, follow4) and 32 (Lead 1, follow1) and chorus 1's at 72 (Lead 1, follow2), her feet and hips low
  at the side, 4.5 to 8 by eighths (A); from about 5.5 to 6.25 he stands between the camera and her;
- `verse1_34_couple_herleft_r22_r23.jpg`: verse 1's whip at 34 (Lead 6, follow6) from her left side at 2.75, 2.95, 3.05, 3.5, 4.5
  and 5.66: his right forearm under her left upper arm, her left hand on his arm (B).

Made with `scratch/m3_dance/r23/run_strips_r23.sh`, `couple_cam23.py` (a view low at the side of her feet and hips added),
`make_sheets23.sh`, from round 22's code (`r23/code_r22`) and the repository.

**Proposals for decisions 34** (listed under "Twenty-third round (for decisions 34)" below):
- 119, her way out along the slot sooner and over 2.9 counts, for every whip;
- 120, one couple's way out by "lead/follow" (chorus 1's whip at 85);
- 121, proposal 113 withdrawn (round 22's steps of 6 off);
- 122, her elbow turned off his forearm in the hold, smoothed;
- 123, the draw per whip ("lead/follow@beat");
- 124, her left hand on his upper arm by thirds in the audit;
- 125, the pieces tried, in the code and off.

**Open questions for the coordinator, from 82.**
- **82. His forearm under her armpit, 2.3 to 2.5 cm at the median in her armpit's third** (B). The nearest point there is her
  shoulder joint, so the next step would be her left shoulder itself, a little lower or further back in the hold (her collar
  bone's pose), or his forearm lower under her arm, which put it into her torso (B1, B2). A round for her shoulder, or leave it
  at the camera's distance (the deepest 3.2 to 4.3 cm, as the hold forms)?
- **83. The whip's anchor at 4.3 cm against the sugar push's 0.6.** It is the landing of 7 at the end of a 105 to 116 cm walk in
  three steps, not the anchor's settle. Bringing it near 1 cm would need a shorter walk back (her end nearer him, which the next
  pattern made up when tried), or her steps of 6 and 7 shorter with the anchor travelling. Accept 4.3 as the walk's, or a round on
  the whip's slot length?
- **84. The small misses that came with A's plan** (C): the dip at 2 at 32 (0.2 cm over), his pelvis at 2 at 40 and 34 (three
  whips, 0.1 cm over each), his legs at 26 (1 -> 2 frames, the same moment), partners' feet in the hold (1 -> 4 frames, 1.8 cm),
  his forearm in her torso at 79 (3.0 cm). Each would be a per-couple piece, and per-couple pieces move their neighbours.
  Accept them, or take them next round?

#### Lead agent's review

- **Video sent to the human:** one continuous 53 s take of verse 1, rotation 1 and chorus 1 in four views, with the draft
  audio and a click on each count 1 (`renders/m3/dance_round23/previews/m3_dance_round23_review.mp4`, a copy of the
  pipeline's `m3_dance_review.mp4`). The round's renders are archived in `renders/m3/dance_round23/`.
- **Looked at** round 22 above round 23:
  - **chorus 1's whip at 72, her feet and hips low at the side, 4.5 to 8:** round 23 walks her back along the slot and
    lands 7 without round 22's deep sink at 7.25;
  - **the close-up from her left side, verse 1's whip at 34:** his right arm under her left arm, her left hand on the
    middle of his upper arm (not his collar, as I'd thought from round 22's strip), the joined hands out to the side. Nothing
    in it reads as one arm inside another at this size.
- **Measured again** (`scratch/m3_dance/r23rev/`, against `renders/m3/dance_round22/`):
  - **own shin lines under 6 cm:** all 35 → 32 frames; hers in the whips 3 → 0; the tuck turn 23 (unchanged);
  - **the anchor** (`r22rev/anchor.py`): the whip's follows' pelvis drop median 5.6 → 4.3 cm, deepest 10.9 → 7.5 (chorus 1's
    at 72); every whip within round 21's + 1 cm; the other patterns' anchors 0.4 to 1.3 cm median, as before;
  - **his forearm on her left upper arm, on the mesh:** median 2.4/2.4/2.3 → 2.1/2.2/2.1 cm, deepest 5.4/3.8/5.2 →
    4.1/3.2/4.3. The armpit's third is still 2.3 to 2.5 at the median. **Her left hand on his upper arm:** in its middle
    third, 0.2 cm off his sleeve, never in it;
  - **limb jumps over 6 cm:** hand, wrist and elbow 0, knee 81 → 77 (largest 9.7 cm). Elbow steps over 3 cm 27 → 45
    (largest 5.0 cm) from her elbow's new turn;
  - **the J:** the draw readable at a median 2.09, every draw 0.1 to 0.35 beat ahead of her curve; feet between 84/91%;
  - **partners' feet in the hold:** 1 → 4 frames, deepest 1.8 cm (verse 1's whip at 40 and chorus 1's at 72, at 3.1);
  - **unchanged:** underarm passes 10/10 under the arm, hand and vertical speeds, tuck timing, the arms against the shoulder
    gate.

  This agrees with the subagent's report.
- **Accepted:** the subagent's proposals 119–124 (decisions 34). 125, the pieces tried and switched off, is recorded.
- **The agent's answers to the subagent's open questions:**
  - **82, his forearm at her armpit:** left as it is. It's a forearm against her shoulder joint where his arm runs under hers
    in a closed hold, 2 cm into the mesh, as the hold forms. That doesn't read at the cameras' distance, and the video model
    at M4 draws the people anew from the depth guide.
  - **83, the whip's anchor at 4.3 cm:** accepted as the landing of a 1.1 m walk back in three steps.
  - **84, the small misses from the new way out:** accepted. Each is 0.1 to 0.2 cm over a line, or a frame or three, and
    fixing them one couple at a time moves their neighbours.
- **No round 24 briefed.** What's left from rounds 20 to 23 is below what the cameras show. The next changes that matter
  wait on the human: whether the J reads as led through the connection, the tuck turn's timing (open question 47, which
  would redo the tuck turn's arms), and whether the hold looks open enough.
- **Process:** the final run took 1,295 s.
- **Charts added to git with `git add -f`:** `review/m3_dance_signals.png`.
- **Manifest refreshed:** `scripts/manifest.sh` reran for the new renders and `renders/m3/dance_round23/`.
- **Full draft:** with proposals 119–125 and open questions 82–84, in `log/drafts/m3_dance_v2.md` ("Twenty-third round").
