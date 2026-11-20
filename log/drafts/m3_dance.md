# Draft: M3 dance rig (Blender), for the lead agent to merge

Written by the dance subagent, 2026-11-20. Nothing committed; the lead reviews and merges into
`log/production_log.md` and `log/decisions.md`. Proposed decisions and open questions are at the end.

## Production log entry: M3 dance rig (Blender 5.2.4, Eevee; GPU shared with the ballroom)

- **New files.** `blender/dance_steps.py` (the choreography on the beat grid; pure Python and numpy, no bpy),
  `blender/dance_body.py` (library people as local rigs, FK and two-bone IK, keying, the guide joints, the contact
  checks), `blender/dance.py` (the API `add_dancers()` and the CLI: plain floor, lane marks, cameras, previews,
  stills, depth guides, checks), `blender/dance_post.py` (the repo's `.venv`: OpenPose-style pose guides, MP4s with
  sound, contact sheets, the REC-dot track), `blender/dance_ballroom_test.py` (the API inside the ballroom),
  `config/dance.json` (cast, patterns, step geometry, cameras, spans, render sizes).
- **Copied in, not imported**, from All Systems Operational at 701009f (MIT), each named in `dance_body.py`'s
  docstring: class `Body` (FK from rest matrices plus a basis per bone, analytic two-bone IK, hand axes, palm normal
  and finger flexion measured on the library meshes, wrist limits 25/25/15/10° and forearm twist) and `Rec` from
  `blender/perf.py`; `key_series` from `blender/coverage.py`; the local copy of a linked person from `own_copy`
  (`perf.py`) and `variant` (`poses.py`); linking the library from `load_people` (`aso_kit.py`); arm spheres against
  body meshes split by bone weight from `blender/contact.py`. Changes: `Body` starts from the rig's rest (A-pose), not
  the library's stand pose; memo invalidation per subtree; `two_bone` returns the wanted reach ratio. The depth
  guide's compositor (mist, `1 − mist^0.6`) follows `../ever-present/blender/depth_guide.py`; nothing else from
  Ever Present.
- **`blender/ep/gb.py` is not imported:** it reads `config/look.json` at import, which this project doesn't have.
  `dance_steps.rng(name)` is the same formula (main seed plus a fixed offset per stream name).
- **Seeds:** `config/seeds.json` main 41 (unchanged), through three named streams: `m3_dance_style` (each dancer's
  step scale, lean scale, knee dip, free-arm height, head tilt, foot turn-out, weight share and stance width, drawn
  in cast order), `m3_dance_class_lane<i>_seg<k>` (the class's patterns per lane and segment between rotations;
  `seg0` and `seg1` used here), `m3_dance_restart_<k>` (each couple's restart offset after rotation k + 1; `_0`
  used). Everything else is deterministic: a rerun gives the same frames.
- **API** (`blender/dance.py` docstring): `add_dancers(span=(bar_a, bar_b), lanes=None, into_current=True,
  checks=True, contacts=True) -> dict` links the people, solves and keys them into a `dancers` collection of the open
  scene (nothing else touched; the frame range widened to cover them) and returns the collection, frames, each
  person's rig and role, the Follow's and her partner's track per frame (for cameras), the check numbers and the
  joints per frame. Spans are bar.beat (`"14.3"`); an integer end bar runs through that bar. Any frame can be solved
  alone (no state carried between frames).
- **People** (`config/dance.json` cast; library v6 `fig_<nn>_stand`, linked, then local copies, the library's sway
  loop dropped; all adults, MakeHuman age 0.57–0.85, about 34–64 y): the Follow is fig 19 (a woman, 1.74 m,
  ponytail); Lead 1 fig 14 (a man, 1.78 m); Lead 2 fig 46 (a man, 1.79 m, the same outfit as Lead 1, so "Lead 2 looks
  almost like Lead 1"); the instructor fig 13 (a woman). Leads by lane (−Y first) 24, 20, 46, 14, 11, 16, 32 (fig 11
  is a woman lead); follows 3, 21, 9, 19, 37, 27, 15. Rigs sit at the world origin unrotated, so armature space is
  `config/world.json`'s frame; only bones move (Hips keyed with location).

### How the dance is built

- **Beat grid.** `timing/timing_map.json` beats, bars and counts; a count is looked up on the smoothed beat times,
  "&" at `swing` 0.66 of the beat (`config/dance.json`). Every foot lands half a frame before its count, so the
  frame nearest the count shows the contact.
- **Patterns** (6 counts; follow starts on her right foot, lead on his left), as tables of body-centre positions in
  the couple's frame (along the slot from the lead's home toward the follow, and across it), facing, foot and count:
  - sugar push: she walks 1, 2 toward him, taps on 3 (compression, "sugar"), steps back on 4 ("push"), anchors
    5&6 at her end; he rocks back on 1, replaces on 2, taps on 3 (receives), steps on 4 (sends), anchors 5&6. Two
    hands.
  - left side pass: he steps out of the slot to his right on 2, she walks past his left side on 3&4, both turning
    half a turn counter-clockwise, he steps back in on 4; anchor 5&6 at the other ends. One hand (his left, her
    right).
  - underarm pass: he steps out to his left on 2–3 and raises his left hand over her head; she passes his right
    side turning half a turn clockwise under it; anchor at the other ends.
  The lead's home moves 0.15 m along the slot per pass (alternating), so couples stay centred on the slot.
- **Distances per pairing** from the two rigs: connection height = mean rest hip height + 0.12 m (about her
  waist); anchor distance A (pelvis to pelvis) where both arms reach 95% of their length at that height with the
  anchor's lean back; compression C = 0.6 A within 0.52–0.62 m. A comes out 0.78–0.83 m (the library's arms,
  shoulder to palm centre, are about 0.54 m).
- **Bodies, per frame** (stateless, so any frame can be solved alone): feet from the floor points (ball pivot for a
  tap, heel pivot for a toe-up), the hips as high as both legs reach (98.5% of the leg) less a 3 cm soft knee and a
  1–2 cm dip after each weight step, the pelvis over the weight foot soon after each step (a Hermite curve through
  keys from the feet), a third of the lean in the pelvis and the rest through the spine, the chest turned toward the
  partner (up to ±22°), legs by two-bone IK with the knee over the foot, feet and toes oriented. Connection points:
  where both partners' arms are equally extended along the line between the joined shoulders, at the connection
  height, two hands inset 3 cm toward the couple's axis; the underarm turn's hand rises to 11 cm over her head, 22%
  of the way from her head to his shoulder. Palms 2 cm either side of the point (lead palm up and toward her, follow
  palm down), arms by two-bone IK (three passes so the palm point lands), the shoulder blade turning up to 13°
  toward a far hand, hands by `hand_to` within the wrist limits. Free hands: relaxed beside the thigh, clear of the
  hips by the person's measured hip width + 7 cm, swinging against the legs when walking; the follow's free hand
  styled forward at the waist in a pass. Heads look at the partner (or the walking direction). Fingers: a light
  static hook (lead 24°/10°, follow 16°/6° per joint).
- **The sequence** (`config/dance.json` `sequence`; `plan.txt` in each span's render folder lists every couple's;
  the main couple's after the rotation: UAP LSP, then SP ×4 for chorus 1):
  the dancers' first count is bar 5.1 (10.73 s); a 2-count starter (in-place weight changes) and six patterns end
  in the anchor on beats 52–53 (bar 14.1–14.2, "Thank you partner" at 35.15 s). The Follow and Lead 1 (lane 3,
  y 0): SP SP LSP SP UAP SP (the cut list's S2.2 clean sugar push, S2.4 travelling, S2.7 turn, S2.8 anchor).
  The class draws its own (stream `m3_dance_class_lane<i>_seg0`), with an even number of passes so every follow is
  at the +X end for the rotation.
- **The first rotation.** "Rotate" is called at 36.32 s; the release beat is the last beat at or before it, 54
  (bar 14.3, count 7, 35.95 s, the S3.1 cut). Every follow lets go over the half beat before it and walks one lane
  toward −Y on 54–59 (six steps: two short, four of about 0.5 m; the first turns only halfway, so no hand is held
  while the body turns away), and the class starts again: the Follow and Lead 2 (lane 2, y −2.4) on beat 60
  (bar 16.1, count 5) with an underarm pass and a left side pass, so chorus 1's "One" (bar 19.1, 47.88 s) is the
  count 1 of four sugar pushes (bars 19–24, the lyric's "one, two… sugar on three, push on four"); the other couples
  0–3 beats later (stream `m3_dance_restart_0`) with their own patterns, so the floor is never in unison. The −Y end
  follow (fig 3) walks round the +X end of the slots (x 3.1 m, 18.6 m in 32 steps of about 0.62 m on the beat,
  54–85) to the +Y end lead (fig 32), who marks time until she joins on bar 22.4 (beat 87). Leads mark time
  (weight changes on the beat) from the release until their follow arrives. The instructor stands at (0, 9.8)
  facing −Y, shifting weight every other beat, the right hand up on a bent elbow from 0.9 s before the call to
  2.1 s after.

### Builds and renders

- Commands (all from the repo root; GPU checked idle before, 309 MiB):
  ```
  renders/m3/dance/logs/run_all.sh        # (git-ignored) runs, in order:
  blender -b --factory-startup --python blender/dance.py -- --span rotation1 --what solve,preview,stills,guides \
      --cams side,overhead,line,wide --stills 1317,1337,1357,1377,1397,1416
  blender -b --factory-startup --python blender/dance.py -- --span chorus1 --what solve,preview,stills,guides \
      --stills 1436,1456,1476,1496,1516,1536
  .venv/bin/python -I blender/dance_post.py pose --span rotation1
  .venv/bin/python -I blender/dance_post.py pose --span chorus1
  .venv/bin/python -I blender/dance_post.py rec --span rotation1
  .venv/bin/python -I blender/dance_post.py rec --span chorus1
  .venv/bin/python -I blender/dance_post.py mp4 --span chorus1 --panels side,overhead
  .venv/bin/python -I blender/dance_post.py mp4 --span chorus1 --panels wide,line
  .venv/bin/python -I blender/dance_post.py mp4 --span rotation1 --panels side,line
  .venv/bin/python -I blender/dance_post.py mp4 --span rotation1 --panels wide,overhead
  .venv/bin/python -I blender/dance_post.py sheet
  blender -b --factory-startup --python blender/dance_ballroom_test.py -- renders/m3/dance/ballroom_test
  ```
- **Timings** (`renders/m3/dance/<span>/timings.json`, `logs/run_all.log`; RTX 5090 idle before, 309 MiB; Eevee
  640×360 at 8 samples for previews, 1280×704 at 4 for depth): rotation1 (358 frames, 15 people) 226 s in all:
  link, copy and solve with every check 8.8 s, previews 39–43 s per camera (side, overhead, line, wide), depth
  44 s; chorus1 (480 frames) 303 s: solve 12.7 s, previews 53–57 s per camera, depth 61 s. Peak RSS 2.5 GB. Post
  (CPU): pose guides 12 s and 19 s, MP4s about 35–45 s each, sheets 10 s. Whole pipeline 11 min 37 s.
- **Outputs** (git-ignored, 1.1 GB; for `scripts/manifest.sh`): `renders/m3/dance/<span>/` with `preview/<camera>/`
  (PNG), `stills/`, `guides/depth/` and `guides/pose/` (1280×704 PNG sequences, frames 1078–1435 and 1436–1915,
  song frames at 30 fps), `joints.npz` (66 points per person per frame), `camera_<name>_{guide,preview}.npz`,
  `cameras_hidden.json`, `labels.json`, `rec_track_side.json` (the Follow's face through the side camera at
  1920×1080, in the overlay kit's `{points: [[x, y], …]}` format), `checks.json`, `plan.txt`, `audio.wav`;
  `renders/m3/dance/previews/m3_dance_{chorus1_side_overhead, chorus1_wide_line, rotation1_side_line,
  rotation1_wide_overhead}.mp4` (1280×394 at 30 fps, H.264 CRF 22, AAC 160k: the review audio for the span plus a
  1760 Hz click on every count 1; a caption bar with bar.beat, the dancers' count and the main couple's pattern and
  count; 0.8–1.0 MB each).
- **Review images** (in git): `review/m3_dance.jpg` (the main couple on counts 1–6 of chorus 1's first sugar push
  and of the left side pass on bar 17.3, side and overhead, 300 KB), `review/m3_dance_rotation.jpg` (the rotation,
  wide, 149 KB), `review/m3_dance_class.jpg` (chorus 1, wide and from above, 167 KB), `review/m3_dance_guides.jpg`
  (depth and pose guide pairs, 92 KB), `review/m3_dance_ballroom.jpg` (the API test below, 116 KB).
- **API test in the ballroom:** `blender -b --factory-startup --python blender/dance_ballroom_test.py --
  renders/m3/dance/ballroom_test` builds the hall with `ballroom.build(year="2015", people=False)` (read-only use of
  the ballroom part's API) and adds the dancers with `dance.add_dancers(span=("19.1", "19.3"))`: 15 people in
  2.1 s, standing on the hall's floor at z = 0, rendered through the ballroom's `wide_entrance`, `slot_mid` and
  `overhead` cameras (6.1 s in all).

### Checks (every solved frame, all 15 people; `checks.json` per span)

| Check | rotation1 (358 frames) | chorus1 (480 frames) |
| --- | --- | --- |
| Feet planted: horizontal and vertical speed of the ankle and the ball while planted (frame pairs) | median 0.02 mm/s, p99 0.09, max 0.17 (6,151 pairs) | median 0.02 mm/s, p99 0.09, max 0.20 (8,236) |
| Steps on the beat: solved landing frame minus count time × 30 | 271 steps, all within ±0.49 frame | 397 steps, all within ±0.47 frame |
| Hands at the connection: palm centre to palm centre on fully connected frames (design 40 mm: each palm 20 mm off the shared point) | 2,014 hand-frames: median 40.1 mm, p95 40.7, max 58.1 (Lead 2's left hand, underarm turn) | 4,715: median 40.0, p95 40.5, max 47.8; the Follow and Lead 2 at most 40.4 |
| Connected arms past their reach (97.5%) | 10 frames (Lead 2, the underarm turn's raised hand) | none |
| Wrists past the limits (25/25/15/10° + 2) | 0 | 0 |
| Hands and forearms vs own torso, head, thighs and the partner's (meshes riding their bones, `contact.py`'s spheres): hand-frames near / over 4 mm / deepest | 3,651 / 152 / 42.8 mm (a follow's fingertips on the lead's shirt at the compression) | 2,151 / 119 / 42.8 mm (the same); next: fingertips on hips 21 mm |
| Limb capsules between partners (torso, head, arms, thighs, shins, feet): pair-frames / over 1 cm / deepest | 213,920 / 87 / 51.5 mm (thighs passing in the underarm turn) | 432,880 / 120 / 47.6 mm (thighs passing) |
| Hips lowered for the legs to reach (lunges) | max 10.4 cm (the walk-round follow, 1.60 m, at 0.62 m strides); everyone else ≤ 6.6 cm | max 10.2 cm (the same); others ≤ 6.1 cm |
| Closest torsos between couples | 0.52 m (a follow leaving her old lead) | 0.63 m |

- Fixes made after looking (stills and close-ups in the scratchpad, not kept): partners first stood 0.6 m apart
  with the hands at hip-joint height, which also drove forearms into hips (connection raised to the waist, A from
  the reach); the underarm pass's raised hand landed on the lead's own head ("scratching his head") and his legs met
  hers between 2 and 3 (he steps out on 2, the hand goes over her head, wider passing lane); from the side camera
  the underarm pass hid her turn behind him (the main couple dances it while his left is away from the lens); free
  hands rested on the hips (hung lower, clear of each person's measured hip width); four 0.6 m rotation strides and
  0.8 m walk-round strides put the shorter follows into lunges (hips 0.31 m down; now six steps and 0.62 m); turning
  away before letting go put forearms 9 cm into torsos (hands released half a beat earlier, first step half-turned).

## Proposed decisions (for the lead agent and the M3 gate)

1. **Chorus 1 is danced by the Follow and Lead 2, in lane y −2.4.** `config/world.json` moves every follow one lane
   toward −Y at the first "Rotate!" (36.3 s), before chorus 1 (47.9 s), and the cut list agrees (S3.2 "Lead 2 takes
   her hand", S4.7 "Lead 2's lips at her ear"). The M3 task said "Follow + Lead 1" for chorus 1; I followed the
   world and the cut list. Lead 1 dances verse 1 with her (S2) and chorus 1 with the follow from lane +2.4. Keeping
   Lead 1 for chorus 1 would mean the Follow stays in her lane at the first rotation (a rule change in
   `dance_steps.Plan._rotate`), which loses S3's switch; recasting Lead 2 (`leads_by_lane`) is one line.
2. **The dancers keep the real count.** Count 1 of the first sugar push is the chorus's "One" (bar 19.1); the lyric's
   "sugar on three" falls on the dancers' 5 (bar 20.1), as decisions 6 and 9 already say for the overlays. Chorus 1 is
   four sugar pushes (24 beats, three 8-count phrases), so the next phrase (bar 25.1) starts a new pattern too.
3. **The rotation's timing.** Follows let go in the half beat before the release beat (54, bar 14.3, count 7, the
   S3.1 cut, 0.37 s before "Rotate") and walk six steps on 54–59 (cruising at 0.5 m); four 0.6 m steps from 55 put
   the shorter follows into a lunge (seen on close-up stills: hips 0.3 m down), and turning toward −Y while still
   holding hands put forearms into torsos (the contact check), so the hands go first and the first step turns only
   halfway. The class starts again on bar 16.1 (count 5):
   the Follow and Lead 2 with an underarm pass and a left side pass (S3.2's hand-taking is at 39.6 s), the others 0–3
   beats later with their own patterns, so the floor is never in unison.
4. **The −Y end follow walks round.** world.json's "the follow at the −Y end goes round to the +Y end" is 18.6 m
   outside the slots' +X ends (x 3.1 m): 32 steps of about 0.62 m on the beat (longer strides put her, 1.6 m tall,
   into a lunge), joining her lead on bar 22.4 (beat 87). Her new lead marks time for eight bars meanwhile, as the
   odd dancer out does in a class. Alternatives: a brisker walk, or drop the wrap and let one follow sit out a round.
5. **The floor-level side camera clears its foreground.** With lanes 2.4 m apart, no camera gets a full-body side view
   of a slot without another couple in front; the side camera stands 3.6 m off the main lane (in the next gap but
   one) and the people who pass between it and the main lane (the next lane's lead and the two follows who walk
   through it) are hidden from it, in the previews and both guides. The ballroom's own floor cameras (`slot_mid`)
   show what the uncleared view looks like.
6. **Partner distance from the library's arms.** The anchor is 0.78–0.83 m pelvis to pelvis (arms at 95% at waist
   height), closer than real dancers (about 1 m): the library's arms (0.54 m shoulder to palm) are about 15% short of
   adult averages. The guides keep the rigs' proportions; the M4 model redraws the bodies anyway.
7. **Patterns for M3:** sugar push, left side pass, underarm pass (6 counts). Spare beats against the 8-count phrases
   are in-place weight changes (a starter, or waiting before a rotation). No 8-count patterns (whip) yet.
8. **Guides** at 1280×704 (Ever Present's LTX size) from the side camera: depth as Ever Present's depth guide (mist
   from 1 to 24 m, `1 − mist^0.6`), and OpenPose joints drawn as controlnet_aux's renderer (COCO-18 limbs and colours)
   plus hands (21 points each) and BODY_25-style feet, all people farthest first, occlusion not resolved.
9. **`blender/ep/gb.py` can't be imported here** (it reads `config/look.json`, which doesn't exist in this project);
   the dance code repeats its `rng` formula. The lead may want a `config/look.json` or a guard in a later kit change.

## Unfinished and open

- Validated only for the M3 spans (bars 14.3–24). Verse 1 (bars 5–14) and the sections after bar 25 are planned
  (every couple's patterns are in `plan.txt`) but not reviewed; rotations 2 and 3, the break's freeze mid-push (S9),
  the montage (S11) and the outro are not done.
- Residual contacts, all small: capsule legs within 5 cm while passing (the capsules are generous), fingertips on
  their own trousers when hanging, the follow's connected fingers touching the lead's shirt at the compression.
- Fingers are a static light hook, not keyed; no styling beyond the follow's free arm; the instructor only shifts
  weight and raises a hand.
- Questions for the human: (1) chorus 1 with Lead 2 (as the cut list has it) or Lead 1? (2) the walk-round follow
  joining at bar 21.4, or another rule for the −Y end? (3) is clearing the side camera's foreground acceptable for the
  guides? (4) does the 0.8 m anchor read as West Coast Swing to a dancer's eye (the brief's checklist suggests asking
  one to check the counts)?
