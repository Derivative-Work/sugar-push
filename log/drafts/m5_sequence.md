## M5 sequence plan

M5 stage 1 (decisions 68): what the class dances from the count-in to the last freeze, before the rig is extended over
the song. A plan and a validator, not rig code. Built by a subagent; CPU only, no Blender or GPU.

**Plainly:**
- The accepted dance (bars 5.1–24, beats 16–95, 10.7–63.9 s) stays as it is. The plan joins it at beat 96, on S4.6a's cut.
- The Follow dances with Lead 1, then Lead 2 (rotation 1), then Partner 3 (rotation 2) to the end. From S8.1 her lead
  wears the lead clone's face, and that face is "Partner 5". The last "Rotate." comes while the floor is frozen, and
  nobody moves.
- Every whisper at her ear is a whip, placed so its closed turn holds the words. The last one (S11.8) is new: he leans
  to her ear in the held compression of the outro's slow sugar push.
- Chorus 2, the final chorus and the outro use a new **held sugar push**: six counts over ten beats, so "Sugar" falls
  on the tap 3, "push" on the step 4 and "Five and six" on the anchor. Every count card is then true. Chorus 1, as
  accepted, is true only for "1, 2" (open question 13).
- In verse 2 she leaves the floor. On the floor's clock she walks off and back (127–142). The door shots (S5.2–S5.7) are
  staged at the coat rack on their own clock.
- From S8.1 the whole floor dances the same sequence on the same beats, freezes mid-push at "stopped" (S9.5) and holds
  through the silence. Nothing is solved in the bridge. The final chorus is a new solve, with six short variants that
  put the Follow in each other lane for the S11 montage.
- The validator passes: the items tile the song in every lane, each pattern starts on a beat, the accepted span matches
  the rig's plan, and every shot's need is covered or flagged. Eleven shots are partial or flagged. Nine of them are in
  the accepted span or S4.6a.

### What it rests on

- **Grid:** `timing/timing_map.json` (381 beats, count 1 on chorus 1's "One", bar 19.1). Shots from
  `timing/shot_times.json` (89 shots, 14 inserts). The 'Rotate!' calls release at beats 54 and 150, as the rig computes
  them. The third call (251.23 s, beat 374.5) falls in S12.3's freeze.
- **The rig's vocabulary:** sugar push (SP), left side pass (LSP), underarm pass (UAP), tuck turn (TUCK), whip (WHIP),
  extended sugar push (XSP), extended side pass (XLSP), free spin (SPIN). Lengths are 6 or 8 counts. The tuck turn is on
  round 24's timing: her turn runs from count 3.91 to 5.85, half round at about 5.1.
- **The accepted span:** `config/dance.json` `sequence` for the main couple, checked item by item. For the class, round
  23's plan dump (`renders/m3/dance/chorus1/plan.txt`, embedded in the script, since `renders/` is out of git). The
  plan keeps every pattern that starts before beat 96, so a class pattern that runs past 96 is kept whole.
- **The standing rules applied:** a late turn over impossible geometry (human interventions 33); the lead's cue
  readable a count early from her side and hands at walking speed (the dance review standards); no recreated routines;
  only generic social West Coast Swing; mixed roles except the 2026 clones; no children.
- **The class's new draws** use the rig's own weights and rules: 8-count patterns weighted onto a phrase's 1, at most 3
  spare beats, and an even number of passes before a rotation. They read `config/seeds.json` main (41) through streams
  `m5_seq_lane<i>_s1` and `_s2`. The class levels and rotation 2's restart offsets are the rig's own draws, replicated.

### The plan by section

Beats are grid indices (b1 inclusive here); "c" is the dancers' count in the 8-count phrase.

**Count-in to chorus 1, accepted (0–95).** Starter 16, UAP 20, SP 26, XLSP 32, WHIP 40, TUCK 48 with Lead 1. Rotation 1
at 54. With Lead 2: TUCK 60, LSP 66, SP 72, SP 78, TUCK 84, SP 90. The class's draws as round 23 solved them.

**Chorus 1's tail (96–119), Lead 2, 2015.**

| Beats | Song s | Bar | Pattern | Shot and reason |
|---|---|---|---|---|
| 96–98 | 63.86 | 25.1 c1 | hold (3) | S4.6a: "anymore" is held to 100.4, so the anchor holds with it |
| 99–106 | 65.87 | 25.4 c4 | WHIP | S4.7: "Cancel anytime" (100.97–102.9) inside the closed hold (100.75–103.0) |
| 107–114 | 71.22 | 27.4 c4 | WHIP | S4.7b: the whisper again; "Cancel" at 109.94 inside the hold (108.75–111.0) |
| 115–120 | 76.57 | 29.4 c4 | LSP | S4.7c: back to the +X end, the door's side |

- The config's tail after bar 24 (WHIP 96, XSP 104, SPIN 112, then `main_fill`) gives way to this. WHIP 96 would put its
  closed turn at 98–100, before the whisper.
- The class dances a sugar-push run from each lane's join to beat 121 (SP or XSP only). S4.7a's "whole floor in sugar
  pushes" (104–109) then holds for the class, and for the crowd copies inside the run.

**Verse 2 (120–149), Lead 2, 2019 to 2025.**

| Beats | Song s | Bar | Pattern | Shot and reason |
|---|---|---|---|---|
| 121–126 | 80.58 | 31.2 c2 | SP | S5.1: the third dancer cuts in at her right shoulder as she walks in |
| 127–142 | 84.59 | 32.4 c8 | off the floor and back (new) | S5.2–S5.7 are the door scene; Lead 2 marks time, watching her |
| 143 | 95.29 | 36.4 c8 | settle | S5.8: she rejoins; the hands retaken over 142.4–143.4 |
| 144–149 | 95.95 | 37.1 c1 | SP | S5.8a: back into the push, at the +X end for the rotation |

- **The walk off.** The hands open by 126.6. She walks off the +X end of her slot to the floor's edge (127–134, about
  5 m), between the side column's lanes at y −4.2 and −2.5, and back (135–142).
- **The door scene** is staged on its own clock. The door is about 14 m from lane 2, some 20 beats each way, which the
  verse doesn't have, so the cuts make it an ellipsis. S1.3 (her coat before the dance) already works this way. No shot
  from 124 to 142 frames both her lane and the door.
  - S5.2: she passes the doorman.
  - S5.3: she lifts her coat off its hook (2 counts).
  - S5.4: she hangs it back (2 counts).
  - S5.5: her hand on the handle, her phone face-down in her other hand.
  - S5.6: the stranger at her right ear.
  - S5.7: she turns back toward the floor.
- **The third dancer** walks at her right shoulder, about 0.35 m behind and 0.25 m out, on her steps. He never touches
  her or Lead 2's arms. He is on the floor from 120 to 134, then at the door. He has no cast look; the comp makes him
  half transparent.

**Rotation 2 and pre-chorus 2 (150–167), Partner 3.** Rotation 2 releases at 150 (bar 38.3). She walks from lane 2 to
lane 1. Rotation 1's 12 counts come again: TUCK 156 (S6.2, her hand in a new lead's), then LSP 162. The class restarts
as the rig draws it (lanes 0, 3 and 5 at 159; the others at 156). The follow at the −Y end walks round and starts at
about 181.

**Chorus 2 (168–199), Partner 3, 2025.**

| Beats | Song s | Bar | Pattern | Shot and reason |
|---|---|---|---|---|
| 168–177 | 112.00 | 43.1 c1 | SPH, held sugar push (new) | S6.3–S6.5: 1 and 2 on "One, two"; 3 on "Sugar"; 4 on "push"; 5&6 on "Five and six" |
| 178 | 118.69 | 45.3 c3 | hold (1) | "I'm anchored, honey": the anchor held a beat |
| 179–186 | 119.36 | 45.4 c4 | XSP | S6.6 overhead (the 2025 drift is generated) |
| 187–194 | 124.72 | 47.4 c4 | XSP | S6.8, "back into the push"; S6.8a, its walk out from behind the lead |
| 195–202 | 130.09 | 49.4 c4 | WHIP | S6.9: "Cancel anytime" (196.99–199.0) inside the hold (196.75–199.0) |

**The held sugar push.** The counts are 1, 2 (walk in), a two-beat reel ("reel me in": he draws her into the
compression and holds it), tap 3 on "Sugar", a held beat, step back 4 on "push", a beat's travel, and anchor 5&6. It is
the sugar push danced to the lyric, as dancers stretch a push to a held line. It's six counts over ten beats.

**Verse 3 (200–222), Partner 3, 2026: the class alone.**

| Beats | Song s | Bar | Pattern | Shot and reason |
|---|---|---|---|---|
| 203–210 | 135.46 | 51.4 c4 | WHIP | S7.2: the lead leans to her ear on "no one listening in" (hold 204.75–207.0) |
| 211–216 | 140.84 | 53.4 c4 | SP | S7.4 (the window: no floor in frame) |
| 217–222 | 144.87 | 55.2 c2 | SP | S7.5, "a sugar push"; S7.6, her face |

- **S7.3, Partner 4's exit.** Lane 0's lead (Partner 4, fig 24, white) lets go by 199.6. He walks to a box on a table
  at the floor's −Y edge (200–204), lifts it (205–206) and carries it off toward the door (207–214). His follow stands
  alone at her end, watching him go.
- At S8.1's cut his body is back in the slot as a clone, joined to her. That is a track that starts at a cut, on a floor
  that has changed anyway.

**Verse 4 (223–247), the clones.** From S8.1 everyone but the Follow is a clone (two faces, one per role, human
interventions 33). Every lane dances the main couple's sequence on the same beats ("Same sway"): SP 223, SP 229,
SP 235, then TUCK 241 for S8.4 (her turn 243.9–245.9, half round at 245.1, inside the shot). A one-beat hold at 247
sits on the held "own".

**Breakdown (248–288).** XSP 248 (S9.2: the floor keeps dancing), XSP 256, then SP 264 on the phrase's 1. The lights cut
on "stopped" (266.47), and the floor freezes at 266.5, in the tap of 3. That is mid-push, both hands joined, her tapped
toe down: a pose a real dancer can hold. The floor holds through S9.6–S9.9 to the bridge.

**Bridge (288–311).** No floor in frame (S10 is the rendered layer). This is where one solve ends and the next starts.
The final chorus starts from the rig's start pose at 304, with a starter (weight changes in place, connected), off
screen.

**Final chorus (312–351), 2026.**

| Beats | Song s | Bar | Pattern | Shot and reason |
|---|---|---|---|---|
| 312–321 | 208.99 | 79.1 c1 | SPH (new) | S11.1–S11.3: every card on its danced count; the montage |
| 322–323 | 215.73 | 81.3 c3 | hold (2) | "I'm anchored, honey" |
| 324–329 | 217.07 | 82.1 c5 | SP | S11.4 overhead ("Same slot, same floor") |
| 330–335 | 221.11 | 83.3 c3 | SP | S11.5, S11.6 (no floor in frame) |
| 336–341 | 225.15 | 85.1 c1 | SP | S11.6a, the montage again; S11.7, the floor in unison |
| 342–347 | 229.20 | 86.3 c7 | SP | S11.7a: every couple the same couple |

- **The montage.** A new lead every 2 counts. Each slot cuts to a short variant solve with the Follow in that lane, on the
  same counts, so her dance runs on across every cut and only the lead changes.
  - S11.1: lanes 0 and 6. S11.2: lanes 5 and 4 (lane 4's woman leads her). S11.3: Lead 1, mid-drift.
  - S11.6a: Lead 2, then lane 6.
  - Her own lane 1 is the canonical solve. So the montage runs through every lane.

**Outro (348–378).**

| Beats | Song s | Bar | Pattern | Shot and reason |
|---|---|---|---|---|
| 348–357 | 233.25 | 88.1 c5 | SPH with his lean to her ear (new) | S11.8: "Cancel anytime" (349.98–351.9) in the reel; S12.1: 3 on "Sugar" (352), 4 on "push" (354); S12.2: 5&6 at the end of the slot |
| 358–364 | 240.01 | 90.3 c7 | hold (7) | S12.2–S12.2a: anchored, her hand in his |
| 365–378 | 244.76 | 92.2 c6 | freeze (new) | S12.3: frozen in the anchor; "Rotate." at beat 374.5 goes unanswered |

**Phrasing.** The ear beats and the sung counts fix most starts, so few new patterns land on a phrase's 1. Of 27 new
patterns, 7 start on a 1; of 8 eight-count patterns, 2 do. Five anchors end on a 4 or an 8. The hits fall on the dance
well:
- each chorus's "One" is a count 1 (SP 72, SPH 168, SPH 312);
- verse 4's "Same face" is SP 223's 1;
- the breakdown is XSP 248's 1;
- "stopped" is SP 264's tap;
- the outro's "Sugar" is the slow push's 3.

Verse 2 (120) and verse 3 (200) arrive mid-pattern: a side pass's anchor and a whip's way out.

### The count cards

The overlays put each card on the sung word (decisions 6). The check takes the danced count nearest each word, within
0.4 beat.

| Chorus | "1" | "2" | "SUGAR on 3" | "PUSH on 4" | "5" | "&" | "6" |
|---|---|---|---|---|---|---|---|
| Chorus 1 (accepted) | 1 ✓ | 2 ✓ | 5 ✗ | 1 ✗ | 3 ✗ | 4 ✗ | 4 ✗ |
| Chorus 2 (SPH 168) | 1 ✓ | 2 ✓ | 3 ✓ | 4 ✓ | 5 ✓ | & ✓ | 6 ✓ |
| Final chorus (SPH 312) | 1 ✓ | 2 ✓ | 3 ✓ | 4 ✓ | 5 ✓ | & ✓ | 6 ✓ |
| Outro "Sugar... push." (SPH 348) | | | 3 ✓ | 4 ✓ | | | |

The outro's second "Sugar... push" falls on the push's travel and the anchor's 5.

### Partners, rotations and the ear beats

| Beats | Song s | Her partner | Lane | Look |
|---|---|---|---|---|
| 16–53 | 10.7–36.0 | Lead 1 | 3 | white (fig 18) |
| 54–59 | | rotation 1 (call 36.32 s) | 3 → 2 | |
| 60–149 | 39.9–100.0 | Lead 2 (away from her 127–142) | 2 | white (fig 44), alike for S3 |
| 150–155 | | rotation 2 (call 100.25 s) | 2 → 1 | |
| 156–288 | 104.0–192.7 | Partner 3 "sponsored" | 1 | dark-skinned (fig 48); the lead clone's face from 223 |
| 304–378 | 203.6–253.6 | Partner 3's body, the lead clone's face | 1 | white donor; the montage cuts to every other lane |

- **Partner 4** "efficiency" is lane 0's lead (white), who leaves with the box in S7.3. He is next in her rotation's
  order, and he is laid off before she reaches him.
- **Partner 5** "the one writing this song" (S8.3) is the lead clone's face on her lead: a partner with no face of its
  own ("Never had a name of its own"). It needs no lane. `config/m5_cast.json` has lane 6 as Partner 5 (provisional);
  making lane 6 her partner would need a partner change in S8 with no call (open question 16).

| Ear beat | Pattern | Her lead | Look |
|---|---|---|---|
| S2.5 | WHIP 40 (accepted) | Lead 1 | white |
| S4.7 | WHIP 99 | Lead 2 | white |
| S4.7b | WHIP 107 | Lead 2 | white |
| S5.6 | the door scene | the third dancer | half transparent, no cast look |
| S6.9 | WHIP 195 | Partner 3 | dark-skinned |
| S7.2 | WHIP 203 | Partner 3 | dark-skinned |
| S11.8 | SPH 348's reel | the lead clone, on Partner 3's body | white donor |

- The spread holds: white looks take four, dark two, and no lead takes more than two.
- Partner 3's two (S6.9, S7.2) are 8 beats apart, because he is her only partner then. Framing S6.9 lips-only, his face
  out of frame as in S4.7, would put his face at her ear on screen once (open question 18).

### The other lanes

| Beats | Section | The other lanes |
|---|---|---|
| 16–95 | verse 1, rotation 1, chorus 1 | as accepted (round 23's draws) |
| join–121 | chorus 1's tail | sugar-push run (SP, XSP), each lane in its own phase: S4.7a |
| 121–149 | verse 2 | drawn, with an even number of passes before rotation 2 |
| 150–about 159 | rotation 2 | the walk; lane 6's follow walks round and starts about 181 |
| restart–222 | chorus 2, verse 3 | drawn; lane 0's draw ends at 199 for Partner 4's exit |
| 223–288 | verse 4, breakdown | in sync with the main couple (clones), then frozen |
| 288–304 | bridge | off screen |
| 304–378 | final chorus, outro | starter, then in sync (SPH, holds, SP, the freeze); the reel's lean is hers alone |

- **Mixed roles:** lane 4's lead is a woman (fig 11 dressed as fig 49) in every section. In the montage she leads the
  Follow. From S8.1 she wears the lead clone, as every lead does.
- **New draws:** 5 class whips (lanes 0, 1, 3 and 5) and the 4 main ones.

### The floor by year

| Beats | Year | Couples | The floor |
|---|---|---|---|
| 0–119 | 2015 | 64 (57 social) | packed, mixed roles (decisions 44), dancing from the song's start; the class waits for the count-in |
| 120–123 | 2019 | 35 | thinning (S5.1) |
| 124–134 | 2019–2025 | 20 | thinning, off screen (the door scene) |
| 135–149 | 2025 | 12 | thinning (S5.8) |
| 150–199 | 2025 | 10 | the class and three social couples (W06a, E07a, W09a), one with a woman leading a man |
| 200–222 | 2026 | 7 | the class alone; after S7.3, six couples and a lone follow |
| 223–288 | 2026 | 64 clones | the floor full again, in unison, then frozen mid-push |
| 288–303 | 2026 | — | no floor in frame |
| 304–378 | 2026 | 64 clones | in unison; held from 358, frozen at 365 |

**Floorcraft needs** (for the crowd's solve):
- **2015, rotation 1 (54–83):** the walk round at x 3.1 crosses the east column's inner slots (|x| 3.0). Those couples
  hold short or part as she passes.
- **S5 (127–142):** her way off the floor along y about −3.3 stays clear. Empty the east column's lanes at y −4.2 and
  −2.5 first as the floor thins. The thinning itself happens off screen, between S5.1 and S5.8.
- **Rotation 2 (2025):** the walk round passes E07a's slot (3.0, 0.9). Move that couple, or walk round outside it.
- **S7.3:** Partner 4's way to the table and the door is clear on the 2026 floor. A table has to be placed for the box.
- **From S8.1:** in unison the parallel slots keep their spacing. The slots turned 180° move against their neighbours,
  so they get the same checks for bodies through bodies.
- **The freezes:** every crowd couple freezes in the same balanced pose (offsets 0), nobody mid-step. From S8.1 the
  crowd copies take offset 0.
- **Not rig work:** S6.6's drifting couples (the generated drift), S8.2's floor warp (staged, decisions 37), the fused
  hands from S5.8 (decisions 40), the melting faces (S8.3, S12.2a) and the rail of clone faces (S8.3a).

### Shots with no floor in frame

The dance runs on off screen, so a cut back finds it where song time puts it.
- S1.1 (before the first count).
- S2.6 (mid-whip; see open question 20).
- S6.7 (the XSPs).
- S7.4 (SP 211).
- S9.1, S9.3, S9.4 (the XSPs).
- S9.6 (frozen).
- S11.5, S11.6 (SP 330, 336).
- S12.4 (after the music).
- **No solve:** S10.1–S10.6. The bridge is the gap between solves. D's starter begins at 304, off screen.
- **On their own clock:** S1.3 and S5.2–S5.7 (the door scene).
- **Closes on a dancing body,** so no floor in frame but she is dancing: S2.3 (XLSP 32) and S7.6 (SP 217).

### Continuity: the solves and their joins

**Recommended: four solves joined where the dance itself resets, each one continuous inside.**

1. **A+B, beats 16–266.5: one solve,** from the first count to the freeze. Rotations 1 and 2 are inside it, as the rig is
   built ("the whole floor simulated once").
   - The accepted span is its first part. The new part joins at 96, on S4.6a's cut.
   - The footwork cache's key covers the horizon, so extending the horizon rebuilds the footwork. Before anything new is
     reviewed, beats 16–95 must come out unchanged: diff `joints.npz` for verse1, rotation1 and chorus1.
   - **Fallback, if one solve is too slow to iterate:** B starts at rotation 2's release (150, S6.1's cut) from A's
     state. Every dancer is anchored or about to walk there, so a restart from rest is nearly seamless.
2. **C, 266.5–288: the freeze,** a held pose with no solve.
3. **D, 304–378: the final chorus and outro.** A new solve from the rig's start pose. The jump from the freeze falls in
   the bridge, where no shot shows the floor.
4. **D_k: six short variants** of D's start (304–339, sugar pushes only, no whip), one per montage lane.

Alongside: **the door scene** (S5.2–S5.7 and S1.3) as keyed acting at the coat rack.

**Why sections, not one solve over the song:**
- The M3 rounds showed that every change re-solves everything after it, and each whip costs a parallel search. A fix in
  chorus 2 shouldn't reopen verse 1.
- The joins fall where nothing visible is cut mid-motion: a rotation, a freeze, an off-screen bridge.
- The montage needs the Follow in other lanes, which a single solve can't give.

**Why not more sections:** a join mid-section restarts the physics from rest, which shows on camera. A+B keeps both
rotations physical.

### The shot needs

Each shot's need from the cut list, the plan's answer and its status. Generated from `config/m5_sequence.json`.
- **covered:** the plan dances it.
- **no_floor:** no floor in frame; the dance runs on.
- **off_clock:** the door scene.
- **not_rig:** generated, overlaid or staged.
- **partial:** covered in part.
- **flagged:** a known miss, put to the human.

| Shot | Beats | Need (cut list) | The plan's answer | Status |
|---|---|---|---|---|
| S1.1 | -0.36-8 | black; the door opens on the hall | before the dancers' first count: the class waits in position, the crowd social dances | no_floor |
| S1.2 | 8-12 | wide: couples social dancing, 2015 | the crowd (64 couples, 57 social) dances from the song's start; the class stands in its lanes for the count-in, as a class does | covered |
| S1.3 | 12-16 | the Follow hangs her coat on the rack by the door | staged at the coat rack on its own clock (an ellipsis): on the floor's clock she is in lane 3 from the start pose | off_clock |
| S1.4 | 16-20 | the camcorder; the REC dot as the floor starts | the starter, 16-19 | covered |
| S2.1 | 20-26 | Lead 1 offers his hand; she takes his hand | Lead 1; the rig starts them joined by one hand (the start pose, 8.2 s): S2.1 shows his hand raised in the underarm pass, not the offer | covered, flagged |
| S2.2 | 26-31 | a clean sugar push, mid-shot; Lead 1's eyes flick to the camcorder mid-push | SP 26 (5.0 beats); a look key (new, gaze only): his head to the camcorder over 27.5-28.5 in SP 26's compression | covered |
| S2.3 | 31-35 | close: her smile | dancing: the extended side pass at 32 (no floor in frame) | covered |
| S2.4 | 35-39 | overhead: the couple travels the slot | XLSP 32 | covered |
| S2.5 | 39-44 | Lead 1 murmurs in her ear (unheard) | WHIP 40: lips at her ear 41.75-44.00 | covered |
| S2.6 | 44-47 | her fingertips on a fogged hall window | no floor in frame; on the floor's clock the Follow is mid-whip (counts 5-7), so the hand at the window is a time-free insert, not her in song time | flagged |
| S2.7 | 47-51 | back on the floor: a turn | TUCK 48: her turn 50.91-52.85, half round 52.10 outside the shot (47.00-51.00) | flagged |
| S2.8 | 51-54 | the anchor; both laughing | TUCK 48 (2.0 beats) | covered |
| S3.1 | 54-61 | the instructor's raised hand; the follows shift down the line | release 54, lanes 3->2 | covered |
| S3.2 | 61-65 | Lead 2; close: Lead 2 takes her hand | Lead 2; the hands were taken over 58.4-59.4, before the shot (61.0) | covered, flagged |
| S3.2a | 65-69 | along the line of leads as the follows pass | the follows have arrived by 59; only the walk-round follow (follow0) still passes the line's +X end, to 83 | flagged |
| S3.2b | 69-72 | every couple takes hands at once | the hands are taken at each couple's restart (58-62; lane 6 at 83), not at once at 69-71 | flagged |
| S4.1 | 72-76 | wide: the sugar push begins; '1, 2'; the sugar push | 'One,' 71.94: danced 1; 'two,' 72.97: danced 2; SP 72 (4.0 beats) | covered |
| S4.2 | 76-80 | close on the connection; 'SUGAR on 3, PUSH on 4'; the connection | 'Sugar' 75.79: danced 5 (wants 3); 'push' 78.01: danced 1 (wants 4); connected through the shot | covered, flagged |
| S4.3 | 80-84 | '5&6'; feet: the anchor step | 'Five' 79.99: danced 3 (wants 5); 'and' 80.65: danced 4 (wants &); 'six,' 80.92: danced 4 (wants 6); SP 78 (2.0 beats) | covered, flagged |
| S4.4 | 84-88 | overhead: the slot line | the sugar tuck at 84 | covered |
| S4.5 | 88-92 | her glance toward the exit sign | a look key (new, gaze only): her head toward the door over 89.0-90.5, once she is round | covered |
| S4.6 | 92-96 | back into the push | SP 90 (4.0 beats) | covered |
| S4.6a | 96-101 | the couple travels the slot; 'anymore' held | the held 'anymore' is danced as a held anchor (96-98), then the whip's walk-in: S4.7's whip needs its 1 on 99 | flagged |
| S4.7 | 101-104 | Lead 2's lips at her ear, his face out of frame; Lead 2 | WHIP 99: lips at her ear 100.75-103.00, the word at 100.97; Lead 2 | covered |
| S4.7a | 104-110 | wide: the whole floor in sugar pushes | every lane | covered |
| S4.7b | 110-116 | a lead's lips at her ear: the whisper again | WHIP 107: lips at her ear 108.75-111.00, the word at 109.94 | covered |
| S4.7c | 116-120 | the string lights flicker; the grade cools | the side pass at 115 | covered |
| S5.1 | 120-124 | a half-transparent third dancer cuts in at her shoulder; Lead 2 | the stranger's track (new): at her right shoulder from 120, walking in with her (SP 121), never touching; half transparent in the comp; Lead 2 | covered |
| S5.2 | 124-127 | the door sign; the doorman's clicker as she passes | the door scene: she passes the doorman toward the rack | off_clock |
| S5.3 | 127-129 | she lifts her coat off the rack | the door scene (new acting) | off_clock |
| S5.4 | 129-131 | she hangs it back | the door scene (new acting) | off_clock |
| S5.5 | 131-135 | her hand on the exit door's handle, the phone in her other hand | the door scene (new acting) | off_clock |
| S5.6 | 135-140 | the third dancer at her ear | the door scene: the stranger leans to her right ear; the DJ eases a fader | off_clock |
| S5.7 | 140-143 | she turns back toward the floor | the door scene: she turns and walks | off_clock |
| S5.8 | 143-146 | she rejoins; hands begin to fuse; Lead 2 | the hands taken over 142.4-143.4; Lead 2 | covered |
| S5.8a | 146-150 | she settles back into the push; their hands, close | SP 144 (4.0 beats); connected through the shot | covered |
| S6.1 | 150-157 | rotation; the first identity drift | release 150, lanes 2->1 | covered |
| S6.2 | 157-161 | close on her hand in a new lead's; a new lead | connected through the shot; Partner 3 'sponsored' | covered |
| S6.2a | 161-164 | along the line of leads: the faces drift while the follows pass | the walk-round follow (follow1) passes the line's +X end, 150-179; the others have arrived by 155 | partial |
| S6.2b | 164-168 | every couple takes hands at once | the hands are taken at each couple's restart (154-157; lane 6 about 179) | partial |
| S6.3 | 168-172 | sugar push; '1, 2'; the sugar push | 'One,' 167.88: danced 1; 'two,' 168.94: danced 2; SPH 168 (4.0 beats) | covered |
| S6.4 | 172-176 | close on the connection, fingers fusing; 'SUGAR, PUSH'; the connection | 'Sugar' 171.89: danced 3; 'push' 173.99: danced 4; connected through the shot | covered |
| S6.5 | 176-180 | '5&6'; feet: the anchor | 'Five' 175.94: danced 5; 'and' 176.57: danced &; 'six,' 176.94: danced 6; SPH 168, hold 178 (3.0 beats) | covered |
| S6.6 | 180-184 | overhead: couples drifting off the line | the 2025 drift (route (b)); the rig's slot drift could be scaled up for 2025 | not_rig |
| S6.7 | 184-188 | the exit sign, flickering | dancing on: the extended sugar pushes | no_floor |
| S6.8 | 188-192 | back into the push | XSP 187 (4.0 beats) | covered |
| S6.8a | 192-197 | the sugar push from behind the lead | XSP 187 (3.0 beats) | covered |
| S6.9 | 197-200 | a lead's lips at her ear; Partner 3 | WHIP 195: lips at her ear 196.75-199.00, the word at 196.99; Partner 3 'sponsored' | covered |
| S7.1 | 200-204 | 'Partner 3: sponsored'; a 'Sponsored' banner unrolls across the slot | Partner 3 'sponsored'; generated and the overlay | covered, not_rig |
| S7.2 | 204-207 | the lead leans to her ear ('no one listening in', 204.3-206.2) | WHIP 203: lips at her ear 204.75-207.00 | covered |
| S7.3 | 207-211 | a dancer walks off the floor carrying a box; 'Partner 4: efficiency' | lane 0's lead (Partner 4, fig 24, white) carries the box off (new) | covered |
| S7.4 | 211-215 | through the hall window, across the street | dancing on: SP 211 | no_floor |
| S7.5 | 215-220 | back on the floor; a sugar push | SP 211, SP 217 (5.0 beats) | covered |
| S7.6 | 220-223 | close: her face, lit blue from below | dancing: SP 217 (no floor in frame) | covered |
| S8.1 | 223-228 | cloned couples fill the floor, one face; the clones in unison | clones from 223; every lane | covered |
| S8.2 | 228-234 | wide: the floor warps; the slot line stays crisp | a staged warp and the overlay (decisions 37); the dance: SP 229 in unison | not_rig |
| S8.3 | 234-238 | the leads' faces melt into each other; 'Partner 5: the one writing this song' | clones from 223; the lead clone's face on her lead: a partner with no face of its own (open question 16) | covered |
| S8.3a | 238-242 | the mezzanine rail: rows of the same face looking down | the perimeter people on the rail as clones; the floor below in unison | not_rig |
| S8.4 | 242-248 | the Follow, the only stable figure, mid-turn | TUCK 241: her turn 243.91-245.85, half round 245.10 | covered |
| S9.1 | 248-252 | the hall from outside, rain | dancing on: XSP 248 | no_floor |
| S9.2 | 252-256 | inside, the floor keeps dancing | XSP 248 (4.0 beats) | covered |
| S9.3 | 256-260 | a windowless building on the horizon | dancing on: XSP 256 | no_floor |
| S9.4 | 260-264 | the building's lights pulse with the bass | dancing on: XSP 256 | no_floor |
| S9.5 | 264-267 | lights cut; the floor freezes mid-push | freeze from 266.5 (178.19 s) | covered |
| S9.6 | 267-270 | the DJ booth lit by the laptop's status page | the floor frozen | no_floor |
| S9.7 | 270-276 | silhouettes, frozen, hands joined; hands joined | 6.0 of 6.0 beats; connected through the shot | covered |
| S9.8 | 276-279.78 | close: fused hands in the dark | 3.8 of 3.8 beats | covered |
| S9.9 | 279.78-288 | darkness; her phone's glow lights her face; she doesn't move; her phone | 8.2 of 8.2 beats; both her hands are joined in the freeze: the phone glows from her pocket or a chair near her end (a prop) | covered, not_rig |
| S10.1 | 288-294 | the bridge: a clean vector chair; no generated picture | the floor off screen between solves | no_floor |
| S10.2 | 294-297 | the rendered figure's hands tremble | the floor off screen | no_floor |
| S10.3 | 297-301 | the rendered figure answers a phone | the floor off screen | no_floor |
| S10.4 | 301-305 | close on her laced dance shoes (rendered) | the floor off screen | no_floor |
| S10.5 | 305-309 | her foot taps 1, 2 (rendered) | D's starter begins at 304, off screen | no_floor |
| S10.6 | 309-312 | a generated hand reaches into the clean frame, palm up | a hand, not the floor; D's starter | no_floor |
| S11.1 | 312-316 | '1, 2'; a new lead every 2 counts | 'One,' 312.23: danced 1; 'two,' 312.98: danced 2; lanes 0, 6 | covered |
| S11.2 | 316-320 | 'SUGAR, PUSH'; the montage continues | 'Sugar' 315.89: danced 3; 'push' 317.99: danced 4; lanes 5, 4 | covered |
| S11.3 | 320-324 | '5&6'; a lead mid-drift; the anchor | 'Five' 319.94: danced 5; 'and' 320.63: danced &; 'six,' 320.93: danced 6; lanes 3; SPH 312, hold 322 (4.0 beats) | covered |
| S11.4 | 324-328 | overhead: the slot | SP 324 (4.0 beats) | covered |
| S11.5 | 328-332 | the exit door at the end of a corridor that wasn't there | dancing on: SP 330 | no_floor |
| S11.6 | 332-336 | her coat on the rack | dancing on: SP 330, SP 336 | no_floor |
| S11.6a | 336-339 | the montage again, a new lead every two counts | lanes 2, 6 | covered |
| S11.7 | 339-344 | the whole floor in unison as the choir swells | every lane | covered |
| S11.7a | 344-349 | wide: every couple the same couple | every lane; clones from 223 | covered |
| S11.8 | 349-352 | a lead's lips at her ear | SPH 348: lips at her ear 349.75-352.00, the word at 349.98 | covered |
| S12.1 | 352-356 | a slow sugar push: 'Sugar... push.' | 'Sugar...' 352.16: danced 3; 'push.' 353.73: danced 4; SPH 348 (4.0 beats) | covered |
| S12.2 | 356-361 | she anchors at the end of the slot | SPH 348, hold 358 (5.0 beats) | covered |
| S12.2a | 361-365 | her hand in the lead's, close | connected through the shot | covered |
| S12.3 | 365-378.01 | freeze: her hand fused to whoever is there; the last 'Rotate.' | 13.0 of 13.0 beats; at 251.23 s (beat 374.5) the floor is frozen: the call goes unanswered | covered |
| S12.4 | 378.01-395.66 | the end card | after the music | no_floor |

**The counts:**
- 52 shots covered.
- 26 with no floor in frame, off the floor's clock, or not rig work.
- 2 partial: S6.2a and S6.2b, the hands-at-once inserts, as in rotation 1.
- 9 flagged:
  - eight in the accepted span: S2.1, S2.6, S2.7, S3.2, S3.2a, S3.2b, and the cards of S4.2 and S4.3;
  - S4.6a.

### What's new for the rig

**The rig has already:** SP, LSP, UAP, TUCK, WHIP, XSP, XLSP and SPIN. It also has the starter and its "wait" marks, the
rotation and its walk round, the look targets, and the cache and the parallel whip search.
- The main couple's new part uses SP, XSP, LSP, TUCK and WHIP.
- The class's draws use all eight.

**New, ranked by risk, with the M3 failure modes that apply:**

1. **High: the reel to her ear (SPH 348, S11.8).** In the held compression he leans his head past hers to her right
   ear. That is new close geometry at the face.
   - Modes: noses at least 25 cm apart (decisions 17); chest or forearm into her body (decisions 28–34); head and hand
     speed under 1.3 m/s (decisions 16–18); his lean readable a count early (decisions 15).
   - Fallback: a fifth whip at 348. S12.1's "Sugar... push" would then fall on the whip's way out (in the JSON's
     `alternatives`).
2. **High: the door scene's acting (S5.2–S5.7, S1.3).** A coat lifted off a hook and hung back, a hand on a handle, a
   phone held, the stranger at her ear, a turn. These are hand-prop contacts and cloth, outside the dance physics.
   - Modes: hand jumps and speed; limbs through bodies; the contact audit.
   - Fallback: the rig gives her walk and stance, and the closes come from stills through route (b).
3. **Medium-high: the crowd solved with floorcraft, by year** (decisions 43). Today the crowd is the class's motion,
   copied.
   - The paths kept clear: her S5 exit, the walk rounds, Partner 4's exit.
   - Turned slots in unison, and the freezes.
   - Modes: bodies through bodies; near misses of 5–20 cm are wanted.
4. **Medium: SPH, the held sugar push** (168, 312 and 348, and every lane from 304). A held compression, a delayed tap,
   a held beat and a slow push.
   - The spring holds her at the compression without drifting in, and she must read "hold" and "go" from his frame.
   - Modes: the cue a count early from her side (decisions 15); the compression's stop at 0.55–0.56 m (decisions 17);
     hands under 1.3 m/s; her pelvis drop (decisions 18).
5. **Medium: Partner 4's exit (S7.3).** A lift from table height, a two-handed carry while walking, and a step up onto
   the 0.18 m perimeter. His hands open as at a rotation (human interventions 10).
   - Modes: hands into a rigid prop, a foot through the step, hand speed.
6. **Medium: the third dancer (S5.1, S5.6).** A shadow track at her shoulder, walking with her into the compression and
   off the floor.
   - Modes: bodies through bodies, her right arm and Lead 2's left (decisions 20).
7. **Medium: four whips placed for the ear beats** (99, 107, 195, 203), in two back-to-back pairs. Plus 5 class whips.
   - This is the rig's riskiest and costliest pattern. A whip straight into a whip has been danced only by class lane 1
     (32–40).
   - Modes: legs through legs at the J's entry and on her way out (decisions 25–34); his forearm in her back or armpit
     (decisions 28–33); the hold's openness.
8. **Low-medium: the montage variants D_k.** The Follow is solved in each lane with that lane's follow swapped into
   hers. Each pairing's distances (N, A, C) differ, so her path jumps a few cm at each cut. Sugar pushes only.
9. **Low-medium: her walk off the floor and back (S5).** The rig's walk, away from her own lead and back, with the hands
   let go and retaken as at a rotation.
   - Modes: her hand letting go before she walks (human interventions 10); her first step's turn (decisions 26).
10. **Low: sync mode** (every lane on the main couple's sequence from 223). Also a track that starts at a cut already
    joined (Partner 4's body back as a clone).
11. **Low: holds inside a sequence** (96–98, 178, 247, 322–323, 358–364). These are the rig's "wait" marks, placed
    mid-sequence.
12. **Low: the freezes.** Every joint held. The pose is chosen balanced, with nothing mid-swing.
13. **Low: rotation 2 and per-rotation restarts.** `main_restart_beat` (60) is rotation 1's absolute beat. At rotation 2
    every lane would restart at 156 without the class's offsets (`m3_dance_restart_1` puts lanes 0, 3 and 5 at 159).
14. **Low: look keys at points** (S2.2 the camcorder, S4.5 the door, S5 Lead 2 watching her, S7.3 the lone follow
    watching Partner 4).
15. **Low: the rig reads this plan.**
    - The lanes' sequences from each join, instead of its own draws.
    - `main_seg1`'s tail and `main_fill` give way from 96.
    - The horizon goes to the song's end, with the 16–95 joints diff.

**Two side effects of round 24's late tuck turn:**
- S2.7's turn now lands mostly in S2.8 (flagged).
- In chorus 1 her glance (S4.5) waits until she is round, at 88.9.

### Commands

```
.venv/bin/python -I scripts/m5/sequence_plan.py            # build config/m5_sequence.json, check it, print the summary
.venv/bin/python -I scripts/m5/sequence_plan.py --sheet    # the same, and draw review/m5_sequence.jpg
.venv/bin/python -I scripts/m5/sequence_plan.py --check    # check the JSON as it stands (exit 1 on a failure)
```

It takes about 3 s on the CPU. The output ends `CHECK PASSED`, with:
- 89 shots: 52 covered, 16 no_floor, 7 off_clock, 3 not_rig, 2 partial, 9 flagged;
- notes that Lead 2 and Partner 3 each have two ear beats.

### Outputs

- `config/m5_sequence.json`: the plan.
  - Main items and every lane's items, the partners and rotations, the montage and the ear beats.
  - The door scene, the stranger, the looks, the floor by year, the solves.
  - Every shot's needs and status, `rig_new`, and two alternatives (chorus 1's held push; the S11.8 whip).
  - About 250 KB.
- `scripts/m5/sequence_plan.py`: the builder and validator.
- `review/m5_sequence.jpg`: the timeline sheet, 3900 × 2687. Four strips of song time. In each: sections and years, the
  shots and their needs, the Follow's dance, her partner and the montage slots, every lane, and the floor by year.

### Open questions

13. **Chorus 1's count cards.** Only "1, 2" is true (S4.1). On "Sugar" she is anchoring, on "push" walking in, on
    "Five and six" tapping and stepping. Chorus 2, the final chorus and the outro use the held sugar push, so their
    cards are true.
    - Re-plan chorus 1's first push the same way: bars 19–24 re-solved, `alternatives.chorus1_held_push`, joining
      WHIP 99 unchanged.
    - Or keep the accepted chorus 1 and its mismatch?
    - **Recommended:** re-plan after round 24, since S4 is where the counts are taught.
14. **The held sugar push itself:** 1, 2, a two-beat reel, 3 on "Sugar", a held beat, 4 on "push", a beat's travel,
    5&6. Is this the chorus you want?
    - The other way: plain 6-count sugar pushes, with the cards moved onto the danced counts instead of the sung words.
      That goes against decisions 6.
15. **S11.8's whisper.** The plan puts it on the reel of the outro's slow push, his head leaning to her ear (new
    geometry, the riskiest item).
    - The other way: a fifth whip at 348 (proven). Then S12.1's "Sugar... push" falls on the whip's way out.
    - **Recommended:** try the reel, and fall back to the whip.
16. **Partner 5.** The plan makes Partner 5 the clone's face on her lead from S8 (no lane of its own).
    - The other way: lane 6's lead, as `config/m5_cast.json` has it provisionally. She would need a partner change in
      S8 with no call.
    - **Recommended:** the clone's face. Then lane 6's lead is a montage lead only.
17. **The S11 montage.**
    - How: real variants (the Follow solved in each of six lanes, as planned), or one solve re-dressed as a new lead
      every 2 counts (cheaper; the hands then truly don't change)?
    - Whose faces: the class's own drifting into the clone, or clones as decisions 43 has the 2026 floor? With their
      own faces, lanes 4 and 5 (dark-skinned) show and lane 4's woman leads her. With clones, every lead has one face.
    - **Recommended:** real variants, own faces drifting.
18. **The ear beats.** S6.9 and S7.2 both fall on Partner 3, his only partner time, 8 beats apart. Lead 2 has two as
    well (S4.7, S4.7b). Frame S6.9 lips-only, his face out of frame as in S4.7, so Partner 3's face is at her ear on
    screen once?
19. **The S5 door scene on its own clock** (an ellipsis), as S1.3 already is? A walk in song time would take about 20
    beats each way, which the verse doesn't have. And the third dancer: no cast look, half transparent. Agreed?
20. **The accepted span's small misses.** Leave them to the edit, or adjust?
    - S2.1: the hands are joined before the offer.
    - S2.6: the fingertips at the window while she is mid-whip.
    - S2.7: the turn lands in S2.8 with round 24's timing.
    - S3.2: the hands are taken 2 beats before the shot.
    - S3.2a and S3.2b: the follows have already arrived; the hands are taken at each restart.
    - S4.6a: the held anchor instead of travel.
21. **S7.3.** Partner 4's follow is left standing alone until the clone floor at S8.1 (planned). Or she leaves with him?
