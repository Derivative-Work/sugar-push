# Draft: M3 dance rig, second pass (the connection drives it), for the lead agent to merge

Written by the dance subagent, 2026-11-20, from human interventions 9 and decisions 12, then revised after the lead's
review (the section "After the lead's review" below: the leads recast for height, the arms corrected, the couples
in open position, the force spike). Nothing committed; the lead reviews and merges into `log/production_log.md` and
`log/decisions.md` (proposals for decisions 13). Proposed decisions and open questions are at the end.

## Production log entry: M3 dance rig, second pass (Blender 5.2.4, Eevee; RTX 5090 idle before, 309 MiB)

- **What the human sent back** (human interventions 9): the first pass followed the textbook like a beginner driver on
  rails, with a lead foot, stopping exactly at the line; impeccable timing and exact slots; "the cars needed PID". The
  first pass was kinematic: feet on tabled positions exactly on the beat (all within ±0.5 frame), the pelvis
  interpolated between them.
- **Changed files.** `blender/dance_steps.py` rewritten (plan, physics, derived feet), `blender/dance.py` (posing from
  the simulation, closed position, styling, new checks, the `verse1` span, `steps.json` and `connection.npz`),
  `blender/dance_body.py` (`rest_co()`, see the fix below), `blender/dance_post.py` (the connection and timing
  plots, the patterns sheet, the v1/v2 side-by-side, the ballroom sheet), `config/dance.json` (recast, levels,
  sequences, physics, timing, drift, geometry, spans), `scripts/m3_dance.sh` (three spans, all post steps).
  `config/world.json` is unchanged (proposal 5). Nothing from Ever Present beyond what the first pass used; no new
  code copied from All Systems Operational.
- **Recast** at the human's request (human interventions 9), and again by the lead for height (decisions 13): the
  Follow fig 17, Lead 1 fig 18, Lead 2 fig 44 (`config/dance.json` `cast`: lane 3's follow and the lane 3 and 2
  leads, and `names`). Figs 19, 14, 46, 26 and 34 are out of the cast. Measured on the rigs (head bone's tail + 2 cm):
  the Follow 1.64 m, Lead 1 1.76 m, Lead 2 1.72 m.

### How the dance is built now

- **The model** (`dance_steps.py` docstring; `config/dance.json` `physics`): the instructors' physics. Every dancer's
  centre of mass (CoM) is simulated in 2D at 480 Hz over the whole plan (bar 5 to bar 33, whatever span is asked
  for), once per call (about 3 s for the whole floor), so any frame still solves alone and every span sees the same dance.
  - The **lead** tracks his own plan with a second-order, critically damped tracker (1.5 to 2 Hz per dancer) aimed
    30 to 70 ms ahead (by level): smooth acceleration, no lead foot, no snap to a stop. He feels a share (0.22) of
    the spring's force, so his frame gives a little in the compression and is drawn in the stretch.
  - The **connection** is a damped spring (K 28 s⁻², damping ratio 0.32, per unit of her mass) pulling her toward
    the place his frame offers her: his plan for her relative to his plan for himself, carried by his actual body.
    That place is the spring's rest and varies by phase, as the brief allowed: long in the anchor, short in the
    compression and under a raised hand, close and stiffer (90 s⁻²) in the whip's closed position, none in a free
    spin. He steers like a controller: a PI on her error against his plan (Kp 0.3, Ki 0.8 s⁻¹, leaking over 1 s),
    added to what he offers, switched off in her anchor.
  - The **follow** has no self-propulsion while connected: only the spring and, in her anchor, her own braking
    (Coulomb, 0.8 m/s² with a soft knee, coming in over the anchor, holding until a quarter beat after the next 1).
    She answers what his frame offers 50 to 80 ms later (her response; smaller for experienced follows), so her
    timing comes from the connection. She keeps travelling where she was sent until the spring redirects her;
    released in a free spin she coasts on what he gave her (light braking, 0.15 m/s²) and he catches her where she
    is (the offset between her and what his frame offers fades over 0.35 s: no snap); walking alone in the rotation
    she is self-propelled like a lead.
  - **Limits, soft:** the arms' reach (the pairing's Amax) and the bodies (0.50 m open, 0.29 m closed) as softplus
    ramps (2 cm wide, C-infinity), so the force never steps.
  - **Plans** are smooth profiles sampled every quarter beat, not keyframes: the walks are "sent, carried, caught"
    (a trapezoid of speed, cosine-smoothed) so the spring overshoots and settles physically; passes cross the slot
    with a sine across it; the whip's closed position is a constant-rate orbit. The lead's per-count jitter warps
    the plan's time smoothly.
  - **Feet from the CoM**, not the other way round: each step lands at its humanised time, at the place the CoM will
    be when the weight arrives (travelling steps half a stride ahead), within the stance width; feet stay planted
    between steps; turning steps pivot on the ball; taps touch, kicks swing; triples are swung at each dancer's own
    swing (0.63 to 0.69).
  - **Posing** (`dance.py`): the pelvis is the CoM plus the hips' sway toward the standing foot and a hip twist
    (contra-body in the chest), bigger for follows. The counter-lean of the stretch (up to about 10° for her, 4° for
    him) is carried by the legs and hips: the feet ahead of the hips (she sits back into it), the pelvis tipped back,
    the chest about over the hips so the shoulders don't go back; into a compression, a little forward. The hands meet
    where his steady frame (his arm at 0.85 of her extension, rising to equal in the full stretch) and her arm span
    the distance, so her arm shows the stretch and the compression; elbows down, a little out and in front of the
    body (an open frame); a far hand draws the shoulder blade forward (up to 18°); every hand target is kept within
    both arms' reach; in the whip's closed position his right hand is on her back, her left on his arm, and the joined
    hands come up to her shoulder, out to his left; free hands keep clear of the partner's torso.
  - **The arms are corrected** to adult-average proportions on each local copy (the library file untouched): see
    "After the lead's review".
- **Distances per pairing** (`dance_steps.distances`, with the corrected arms): connection height at her waist and a
  little above (her hips + 0.17 m, + 0.45 of the lead's extra hip height); N (the open position: both arms at 85% of
  their length, each shoulder carried 3 cm forward) about 1.0 m; Amax (arms at 98%, shoulders carried 5 cm forward)
  about N + 0.22; her anchor A = N + 0.15 (at most Amax - 0.09, leaving his rock step on 1 the rest of the stretch);
  compression C = N - 0.45, at least 0.60 m. The main pairings: the Follow with Lead 1, N 1.01, A 1.15, Amax 1.24,
  C 0.60 m; with Lead 2, N 1.00, A 1.15, Amax 1.23, C 0.60 m.
- **Timing, humanised** (`config/dance.json` `timing`; streams `m3_dance_style2`, `m3_dance_jitter_<dancer>`): each
  lead a personal offset 10 to 40 ms ahead of the grid, plus a jitter per count (9 to 22 ms, smaller for experienced
  dancers); each follow's steps are his plan plus the lag the connection gives her (her response in the physics,
  measured per step on her simulated CoM, a running median), plus her own offset (0 to 20 ms) and jitter. Nobody
  lands on the grid.
- **Slots aren't exact:** each lane's slot drifts (stream `m3_dance_slot_lane<i>`: up to 6 cm along, 4 cm across,
  2.5°, slow sines of 7 to 28 s); each pattern draws its anchor distance, compression, passing width and the lead's
  travel (stream `m3_dance_var_lane<i>`).
- **Filling the space:** in open position at arm's length. In a sugar push the lead keeps easing back (0.11 m) as she
  walks in, so she travels about 0.7 m into the compression; in a pass she covers 2A − S, about 2.1 m (S, the lead's
  home shift, 0.05 to 0.20 m; the extended pass's lead moves half as far, so she covers more over two more counts),
  about as far as her walk carries her on the beat (faster and her trailing foot drags into a lunge); the leads' home
  at x −0.05 so her two ends sit about symmetrically on the slot. The couples use x −1.22 to +1.22 m of the 4.4 m slot line,
  against about 1.6 m, all toward −X, in the first pass.
- **Ornaments** (stream `m3_dance_orn_<dancer>`, rates by level, the Follow the most polished): syncopated anchors
  (a coaster; a step and kick-ball-change for follows), the follow's free-arm sweep through passes and turns and a
  hand at the hip in some anchors, the lead's free hand at his waist in one-hand patterns, the hips' sway and
  twist.
- **Levels:** the Follow 1.0, Lead 1 0.95, Lead 2 0.92; the class draws 0.45 to 0.95 (intermediate to experienced):
  jitter, anchor stretch, ornament rates, and fewer extended patterns below 0.7. Everyone dances on the connection.
- **Vocabulary** (generic social West Coast Swing; no routines): sugar push (SP), left side pass (LSP), underarm pass
  (UAP), tuck turn ("sugar tuck", TUCK), basic whip (WHIP, 8), extended sugar push (XSP, 8), extended side pass
  (XLSP, 8), sugar push into a free spin (SPIN, 8). "Extensions" read as extended patterns (proposal 6).
  Combinations are sequences that flow (a tuck turn into a side pass; a whip into a tuck turn) and two
  compounds (the sugar tuck, the free spin from a sugar push). The class draws phrase-aware: 8-count patterns weighted
  onto a phrase's 1, an even number of passes before a rotation.
- **The main couple** (`config/dance.json` `sequence`), against the cut list:
  - verse 1 (beats 16-53): a 4-count starter (in-place weight changes, connected), UAP 20 (S2.1 his hand, raised;
    danced while his left side is away from the side camera, so her turn shows), SP 26 (S2.2 the clean sugar push
    mid-shot), XLSP 32 (S2.4 overhead, travelling the slot), WHIP 40 (S2.5 closed position, his lips near her ear),
    TUCK 48 (S2.7 the tuck on 50 and her turn under his hand from 51, in front of him from the side camera; S2.8
    the anchor on 52-53), release on 54. Two end switches, so she is at the +X end for the rotation;
  - after the rotation, with Lead 2: TUCK 60 into LSP 66 (S3.2 he takes her hand before 60);
  - chorus 1 (beats 72-95), sugar-push led: SP 72 and SP 78 (S4.1-S4.3, the counts overlay), TUCK 84 (a sugar tuck,
    S4.4 overhead), SP 90; then WHIP, XSP, SPIN on the phrases from bar 25 (planned, not rendered).
  - The count convention is unchanged: count 1 is the chorus's "One" (bar 19.1).
- **A first-pass bug fixed:** `measure()`, `hip_half_width()` and `body_parts()` read the body mesh's raw vertices,
  which hold MakeHuman's basis shape (each person's shape lives in shape keys). The first pass's contact meshes and
  hip widths were therefore the basis body's for everyone, and the first recast's leads (figs 26 and 34, 1.99 and 2.07 m) broke the face
  measurement outright. `dance_body.rest_co()` applies the shape keys.

### After the lead's review

The lead sent the first version of this pass back (the couples huddled almost chest to chest, like a slow dance; she
barely travelled; Leads 1 and 2 far too tall; a force spike in verse 1's extended side pass). Changes:
- **The leads recast for height** (decisions 13): Lead 1 fig 18 (1.76 m), Lead 2 fig 44 (1.72 m), both in
  `male_elegantsuit01`. Two facts for the lead: fig 18 wears `afro01` hair, not short hair, and the two builds
  differ (MakeHuman weight 0.38 and 0.70, muscle 0.37 and 0.39). The closest match to fig 44 in the library is fig 08
  (`male_elegantsuit01`, `short02` hair, weight 0.57); swapping Lead 1 is one line in `cast`.
- **The arms corrected to adult-average proportions** (`dance_body.scale_arms()`): the upper arm and the forearm are
  lengthened to Drillis and Contini's 0.186 H and 0.146 H (H the person's height) by a static pose scale along each
  bone on the local copies; the armature data becomes a local copy so the forearm and the hand don't inherit the
  scale (`inherit_scale` NONE), and `Body`'s FK reproduces Blender's rule for it. The library file is untouched; the
  hand (0.108 H) was about right already. The library's upper arms were the short ones (about 23% short); the
  forearms 1 to 11%. Measured shoulder joint to palm centre, before and after:

  | Figure | Role | Height | Upper arm | Forearm | Shoulder to palm |
  | --- | --- | --- | --- | --- | --- |
  | 3 | follow, lane 0 | 1.61 m | 0.230 → 0.300 m (×1.30) | 0.213 → 0.236 m (×1.11) | 0.490 → 0.583 m |
  | 9 | follow, lane 2 | 1.67 m | 0.237 → 0.311 m (×1.31) | 0.220 → 0.244 m (×1.11) | 0.506 → 0.603 m |
  | 11 | lead, lane 4 | 1.80 m | 0.266 → 0.335 m (×1.26) | 0.238 → 0.263 m (×1.10) | 0.556 → 0.650 m |
  | 13 | Instructor | 1.81 m | 0.268 → 0.337 m (×1.26) | 0.239 → 0.264 m (×1.11) | 0.559 → 0.653 m |
  | 15 | follow, lane 6 | 1.68 m | 0.242 → 0.312 m (×1.29) | 0.221 → 0.245 m (×1.11) | 0.512 → 0.606 m |
  | 16 | lead, lane 5 | 1.68 m | 0.235 → 0.312 m (×1.33) | 0.232 → 0.245 m (×1.06) | 0.518 → 0.608 m |
  | 17 | Follow | 1.64 m | 0.233 → 0.304 m (×1.30) | 0.217 → 0.239 m (×1.10) | 0.497 → 0.591 m |
  | 18 | Lead 1 | 1.75 m | 0.246 → 0.326 m (×1.33) | 0.247 → 0.256 m (×1.04) | 0.546 → 0.636 m |
  | 20 | lead, lane 1 | 1.89 m | 0.275 → 0.351 m (×1.28) | 0.273 → 0.276 m (×1.01) | 0.607 → 0.685 m |
  | 21 | follow, lane 1 | 1.70 m | 0.241 → 0.316 m (×1.31) | 0.226 → 0.248 m (×1.10) | 0.517 → 0.614 m |
  | 24 | lead, lane 0 | 1.81 m | 0.255 → 0.336 m (×1.32) | 0.252 → 0.264 m (×1.04) | 0.562 → 0.654 m |
  | 27 | follow, lane 5 | 1.65 m | 0.241 → 0.307 m (×1.27) | 0.216 → 0.241 m (×1.11) | 0.505 → 0.595 m |
  | 32 | lead, lane 6 | 1.72 m | 0.243 → 0.319 m (×1.32) | 0.237 → 0.251 m (×1.06) | 0.531 → 0.621 m |
  | 37 | follow, lane 4 | 1.61 m | 0.228 → 0.300 m (×1.32) | 0.215 → 0.236 m (×1.10) | 0.490 → 0.583 m |
  | 44 | Lead 2 | 1.72 m | 0.244 → 0.320 m (×1.31) | 0.246 → 0.251 m (×1.02) | 0.544 → 0.625 m |

- **Open position.** With the arms corrected, the rest distance is about 1.0 m, the stretch's limit about 1.23 m and
  the compression floor 0.60 m; the lead eases back while she walks in; passes about 2.1 m; the counter-lean moved into
  the legs and hips (the chest over the hips, so the shoulders don't go back and shorten the reach); elbows in
  front of the body. The main couple, before (this pass's first version, figs 26 and 34) and after:

  | The main couple, pelvis to pelvis | Before (figs 26 and 34, the library's arms) | After (figs 18 and 44, arms corrected) |
  | --- | --- | --- |
  | Rest (open position) N | 0.65 to 0.66 m | 1.00 to 1.01 m |
  | The stretch on 1 (sugar pushes, tucks, passes, whips) | 0.80 to 0.83 m | 1.17 to 1.20 m |
  | The compression on 4, sugar push (on 3& in a tuck) | 0.44 to 0.48 m (tuck 0.49 to 0.52) | 0.52 to 0.56 m (tuck 0.61 to 0.68) |
  | Her travel, anchor to compression, sugar push | about 0.25 m (from the plan, not measured) | 0.62 to 0.70 m (tuck 0.62 to 0.72) |
  | Her travel in a pass, anchor to anchor | about 1.75 m (2A − S from the plan) | 2.06 m (underarm), 2.07 m (left side), 2.18 m (extended) |
  | Whip, her way in, round and out | about 1.0 m (from the plan) | 1.38 m |
  | The slot the couples use | x −1.13 to +1.04 m | x −1.22 to +1.22 m (the main couple −1.03 to +1.17 in verse 1) |

  The compression sits a little under the 0.55 to 0.6 m asked: her momentum carries her a few centimetres past the
  plan's 0.60 m floor (the overshoot the physics is there for). The stretch is limited by the arms (straight at
  about 1.23 m); the hands stay together (palm gap p95 under 50 mm), and a few class leads reach full extension at
  the stretch's peak (counted in the checks).

- **The force spike** at 21.9 s (verse 1's extended side pass, count 1.9: +3.5 m/s² in one substep) was the arms'
  hard limit engaging: a stiff one-sided spring switches on at a step. All limits are now softplus ramps (2 cm wide),
  so the force has no step. The same check found a worse case in a class follow's free spin (13 m/s², jerk 190 m/s³):
  the "free" window was an on/off switch and the hand was retaken while it was still off; the window now ramps, the
  retaken hand catches her where she is (the offset fades over 0.35 s), and she brakes less in the spin so she
  doesn't stop dead before the catch.
- **A new check, dynamics:** for every dancer, the peak (and 99th percentile) of the spring force on a follow, the CoM
  acceleration and the CoM jerk (120 Hz, 25 ms smoothing), with when and in which pattern (`checks.json`
  `dynamics`). Results in the checks table.
- **Timing:** with longer travel her measured lag had fallen to about 0 (the damper acts on her velocity relative to
  his hand, so at steady speed she has no lag); she now answers the connection 50 to 80 ms late (her response, in the
  physics), and her own offset on her steps is 0 to 20 ms.
- **Lunges:** at 0.66 s a step, travel faster than about 0.9 m/s needs strides longer than a 1.64 m woman's; the
  passes' and the whip's speeds were brought down (passes 2.1 m, flatter speed profiles, the whip's turn centred
  0.18 m ahead of the lead, who steps into her path on 2), and travelling feet land 0.4 of the way to the next step.

### What I tried first and dropped

- My first physics had the lead's body as the actuator: a spring at a fixed rest (the arms) and the lead placed by
  the inverse dynamics of his plan for her (where his frame must be for the spring to give her the plan's
  acceleration), plus a PID. After tuning it gave a good sugar push (stretch on 1, compression on 4 from her
  momentum), but it was fragile: in passes the frame's aim turns half round in a beat and the lateral force flung
  her up to 0.8 m off her plan; when the plan's acceleration had several lobes the lead pumped 0.3 m back and forth
  within a beat; the hard limits snapped. The robust form above keeps the same physics for her (a damped spring,
  no self-propulsion, braking only in the anchor) and moves the phase dependence into the spring's rest, which the
  brief allowed. The lead's steering is the PI through his frame.

### Builds and renders

- Commands (repo root; GPU idle before, 309 MiB; disk 261 GB free): `bash scripts/m3_dance.sh` (versioned; runs, in
  order, `blender -b --factory-startup --python blender/dance.py -- --span <verse1|rotation1|chorus1> --what
  solve,preview,stills,guides ...`, then `.venv/bin/python -I blender/dance_post.py pose|rec|mp4|versus|sheet|
  patterns|conn|timing`, then the ballroom test, `blender -b --factory-startup --python blender/dance_ballroom_test.py
  -- renders/m3/dance/ballroom_test`, and its sheet, `dance_post.py ballroom`).
  Before it, the first pass's previews were copied to `renders/m3/dance_v1_previews/` (4 MP4s).
- **Timings** (`renders/m3/dance/<span>/timings.json`, `renders/m3/dance/logs/`; Eevee 640×360 at 8 samples for
  previews, 1280×704 at 4 for depth; the final run after the lead's review): the whole pipeline 23.5 min. verse1 (756
  frames, 15 people) 503 s: plan and physics for the whole floor about 3 s inside a solve of 24.5 s with every check,
  previews 86 to 92 s per camera (side, overhead, wide, line), stills 18 s, depth 97 s; rotation1 (358 frames) 239 s
  (solve 14.5 s); chorus1 (480 frames) 318 s (solve 18.6 s). Peak RSS 2.7 GB. Post (CPU): pose guides, MP4s (about 40
  s each), the side-by-side, sheets and plots about 7 min; the ballroom test 11 s. Then the three spans re-solved
  (`--what solve`, about 1 min each) for a corrected check counter (the limits' follow-seconds), which rewrote
  `checks.json` and the solve outputs identically otherwise; `timings.json` restored from the run's logs.
- **Outputs** (git-ignored, 2.0 GB; for `scripts/manifest.sh`, which I have not run):
  `renders/m3/dance/<verse1|rotation1|chorus1>/` as before (`preview/<camera>/`, `stills/`, `guides/depth/`,
  `guides/pose/` at 1280×704, `joints.npz`, `camera_*.npz`, `cameras_hidden.json`, `labels.json`,
  `rec_track_side.json`, `checks.json`, `plan.txt`, `audio.wav`, `timings.json`) plus `steps.json` (every step's
  landing against its count) and `connection.npz` (the main couple's distance, rest and force over the whole plan);
  `renders/m3/dance/previews/m3_dance_{verse1_side_overhead, verse1_wide_line, rotation1_side_line,
  rotation1_wide_overhead, chorus1_side_overhead, chorus1_wide_line}.mp4` (1280×394, 30 fps, H.264, AAC, a click on
  every count 1, a caption bar with bar.beat, the count and the main couple's pattern and count), and
  `m3_dance_v1_v2_chorus1_side.mp4` (chorus 1's first two sugar pushes, bars 19.1-21.4, side camera, v1 beside v2,
  8 s, with sound); the first pass's four MP4s in `renders/m3/dance_v1_previews/` (they show the old pairing, figs 19
  and 46); `renders/m3/dance/ballroom_test/` (three views).
- **Review images** (v1's are in a84d028): `review/m3_dance.jpg` (the main couple on counts 1-6 of chorus 1's first
  sugar push and of the side pass at bar 17.3, side and overhead, 304 KB), `review/m3_dance_patterns.jpg` (the tuck
  turn, the whip, the extended side pass and a tuck turn into a side pass on their counts, side over overhead, 316
  KB), `review/m3_dance_rotation.jpg` (148 KB), `review/m3_dance_class.jpg` (164 KB), `review/m3_dance_guides.jpg`
  (88 KB), `review/m3_dance_ballroom.jpg` (the API test, 108 KB); `review/m3_dance_v2_connection.png` (the main
  couple's partner distance against N with the stretch and compression shaded, and the spring force, counts marked:
  verse 1 bars 5.3-10.4 and chorus 1; 164 KB) and `review/m3_dance_v2_timing.png` (every step's landing against its
  count, leads and follows, and each dancer's steps and median; 68 KB). **The two PNGs are git-ignored**
  (`.gitignore` line 46, `review/**/*.png`): the names are the ones the task asked for; `git add -f` them (232 KB in
  all) or I can switch them to JPG.

### Checks (every solved frame, all 15 people; `renders/m3/dance/<span>/checks.json`)

| Check | verse1 (756 frames) | rotation1 (358) | chorus1 (480) |
| --- | --- | --- | --- |
| Feet planted: horizontal and vertical speed while planted (ankle and ball; on a pivot the ball's floor contact) | median 0.02 mm/s, p99 0.08, max 0.14 (12407 pairs) | median 0.01 mm/s, p99 0.07, max 0.14 (5794 pairs) | median 0.02 mm/s, p99 0.07, max 0.20 (7833 pairs) |
| Timing, leads: landing minus the count on the grid (whole counts) | 244 steps: median -24 ms, IQR -36 to -13, p5-p95 -50 to +2, sd 15 | 121 steps: median -23 ms, IQR -37 to -15, p5-p95 -54 to -5, sd 16 | 156 steps: median -21 ms, IQR -34 to -11, p5-p95 -44 to +4, sd 15 |
| Timing, follows: landing minus the count on the grid (whole counts) | 255 steps: median +30 ms, IQR +14 to +46, p5-p95 -6 to +70, sd 28 | 122 steps: median +19 ms, IQR +3 to +39, p5-p95 -17 to +72, sd 27 | 160 steps: median +25 ms, IQR +11 to +39, p5-p95 -11 to +60, sd 23 |
| Main couple's medians (Follow; her lead) | Lead 2 -13 ms, Lead 1 -27 ms, Follow +17 ms | Lead 2 -10 ms, Lead 1 -25 ms, Follow +43 ms | Lead 2 -14 ms, Lead 1 -24 ms, Follow +35 ms |
| Solved landing frame minus designed time x 30 | 649 steps, 0.00 to 1.00 frames | 279 steps, 0.00 to 1.00 frames | 411 steps, 0.00 to 1.00 frames |
| Stretch at 1 / compression at its point (median over the span's patterns, m against N; for a pass, the pass point) | LSP (5): +0.19 / -0.28; SP (12): +0.18 / -0.49; SPIN (1): +0.19 / -0.49; TUCK (8): +0.18 / -0.40; UAP (4): +0.17 / -0.36; WHIP (6): +0.17 / -0.66; XLSP (1): +0.18 / -0.15 | LSP (2): +0.18 / -0.27; SP (2): +0.16 / -0.48; TUCK (3): +0.18 / -0.36; UAP (3): +0.19 / -0.39; WHIP (1): +0.17 / -0.65 | LSP (3): +0.19 / -0.35; SP (7): +0.18 / -0.48; TUCK (4): +0.18 / -0.39; UAP (4): +0.18 / -0.41; WHIP (4): +0.18 / -0.64; XSP (1): +0.19 / -0.46 |
| Main couple per pattern (beat: stretch/compression, m) | SP@26 +0.19/-0.47, TUCK@48 +0.18/-0.32, UAP@20 +0.16/-0.35, WHIP@40 +0.17/-0.65, XLSP@32 +0.18/-0.15 | LSP@66 +0.17/-0.25, TUCK@60 +0.18/-0.36 | SP@72 +0.19/-0.47, SP@78 +0.18/-0.44, SP@90 +0.18/-0.48, TUCK@84 +0.19/-0.39 |
| Hard limits engaged (follow-seconds: arms at full reach / bodies at closest) | 0.00 / 3.36 s | 0.00 / 0.92 s | 0.00 / 2.24 s |
| Hands at the connection: palm to palm on fully connected frames (design 40 mm) | 7172 hand-frames: median 40.0 mm, p95 46.7, max 166.1 | 1856 hand-frames: median 40.0 mm, p95 44.9, max 96.3 | 4369 hand-frames: median 40.1 mm, p95 45.8, max 139.3 |
| Connected arms past their reach (97.5%), frames | 272 (lead0 72, lead4 105, lead1 3, lead3 25, lead5 23, lead6 9, lead2 35) | 44 (lead0 2, lead2 6, lead4 20, lead3 16) | 133 (lead2 26, lead4 51, lead5 5, lead0 27, lead3 13, lead6 11) |
| Wrists past the limits | 0 | 0 | 0 |
| Hands and forearms vs own and partner's body: hand-frames near / over 4 mm / deepest | 3675 / 1622 / 89.6 mm (partner Spine2: follow6 Left forearm -> lead6 frame 631) | 2079 / 233 / 87.8 mm (partner Spine2: follow3 Left forearm -> lead2 frame 1269) | 2789 / 1000 / 89.9 mm (own Head: follow6 Right forearm frame 1766) |
| Limb capsules between partners: pair-frames / over 1 cm / deepest | 736120 / 2476 / 136.7 mm (Thigh/Thigh: lead3 LeftThigh / follow3 RightThigh frame 885) | 213920 / 485 / 120.4 mm (Thigh/Thigh: lead3 LeftThigh / follow4 RightThigh frame 1323) | 438480 / 1728 / 134.8 mm (Thigh/Thigh: lead1 LeftThigh / follow2 RightThigh frame 1522) |
| Hips lowered for the legs to reach (lunges) | max 17.8 cm (follow5 frame 602); others <= 17.2 cm | max 18.2 cm (follow2 frame 1240); others <= 17.6 cm | max 18.6 cm (follow4 frame 1438); others <= 18.2 cm |
| Closest torsos between couples | 1.25 m (lead3/lead4 frame 446) | 0.78 m (lead2/follow2 frame 1080: a couple the frame after they let go at the release) | 0.85 m (lead6/follow0 frame 1661: the walk-round follow arriving at her new lead) |
| Dynamics: spring force on a follow, peak (m/s², per unit of her mass) | worst 6.2 (follow5 (follow5) at 25.50 s, whip beat 34); dancers' p99 2.9 to 4.0 | worst 5.5 (follow4 (follow4) at 44.09 s, whip beat 62); dancers' p99 0.0 to 3.9 | worst 5.7 (follow4 (follow4) at 61.36 s, whip beat 88); dancers' p99 2.7 to 4.0 |
| Dynamics: CoM acceleration, peak (m/s²) | worst 6.5 (follow4 (follow4) at 34.43 s, free spin beat 46); dancers' p99 0.0 to 3.8 | worst 4.9 (follow4 (follow4) at 44.09 s, whip beat 62); dancers' p99 0.0 to 3.7 | worst 5.1 (follow4 (follow4) at 61.36 s, whip beat 88); dancers' p99 0.0 to 3.8 |
| Dynamics: CoM jerk, peak (m/s³) | worst 68.4 (follow4 (follow4) at 34.51 s, free spin beat 46); dancers' p99 0.0 to 42.4 | worst 50.7 (follow4 (follow4) at 44.00 s, whip beat 62); dancers' p99 0.0 to 41.5 | worst 53.0 (follow4 (follow4) at 61.27 s, whip beat 88); dancers' p99 0.0 to 39.9 |

- **Timing replaces "all steps within ±0.5 frame":** every step is designed off the grid; the designed landings are
  solved exactly (the first frame showing each plant is 0 to 1 frame after its designed time).
- **Contacts are not comparable with v1** (v1 measured against the MakeHuman basis body, see the shape-key fix). In
  open position they fell to about a quarter of this pass's first version (verse 1: 1,622 hand-frames over 4 mm
  against 5,976; against the partner 903 against 3,437). What remains is mostly forearms against the dancer's own
  hips with elbows folded, and against the partner in the tuck and underarm turns; the deepest values sit at the
  measure's ceiling (about 90 mm) for single frames. The capsule maxima (12 to 14 cm) are thighs interleaving in the
  whip's closed position; the capsules are generous (thighs 7 cm radius).
- **Reach:** a few class leads reach full arm extension at the stretch's peak (44 to 272 frames per span over seven
  leads, about 1 to 2% of their frames; the main leads 13 to 35); the hands part by up to 17 cm in the worst frame,
  p95 under 47 mm.
- **Lunges:** 10 to 19 cm for the follows (the Follow 11 to 15 cm) on the long walking strides of passes and whip
  walk-ins; leads under 2 cm.
- **Dynamics (new):** peak spring force on any follow 5.5 to 6.2 m/s² (99th percentiles 3 to 4); peak acceleration
  4.9 to 6.5 m/s²; peak jerk 51 to 68 m/s³, all in class follows' whips and the free spin's catch (the free spin's
  catch was 13 m/s² and 190 m/s³ before the fix); the leads' jerk peaks are under 30 m/s³. The verse 1 spike at
  21.9 s is gone (`review/m3_dance_v2_connection.png`).
- **Limits:** the body limit (soft) engages for 1 to 3 follow-seconds per span over all seven couples, the arms' limit
  not at all.

### Fixes made after looking

Plots of the simulation (partner distance, force, plan against the simulated CoM), per-pattern summaries, stills,
dense frame strips (every 4th or 5th frame through a pattern, side and overhead) and close-ups, all in the
scratchpad, not kept:
- **The arms couldn't reach the plan.** Anchor plus rock step asked for 0.92 m against 0.80 m of arm; the lead was
  dragged forward and there was no stretch on 1. Now the anchor leaves room for the rock step (A at most Amax − 0.09)
  and his rock step on 1 takes her from where she actually anchored to straight arms, no further.
- **The lead pumped 0.3 m back and forth within a beat** at the compression: the keyframed plans had several
  acceleration lobes. The plans are now smooth profiles (sent, carried, caught).
- **The anchor compressed instead of stretching:** her brake bit on count 5 while she was still travelling out, and the
  PID then pushed him into her. The brake now comes in over the anchor and the PI is off in it.
- **Passes flung her up to 0.8 m off her plan** with the inverse-dynamics form (the frame's aim turns half round in a
  beat); replaced by the robust form (proposal 1).
- **Force spikes up to 42 m/s² on the first count after every hold** (starter, after the rotation): the hold's last
  plan key sat 20 ms after the pattern's first, 7 cm apart. Hold keys now stop at the last held beat; the peak
  force on any follow is now 5.5 to 7.9 m/s².
- **The whip went inside the closed-position body limit** and its thighs overlapped 14 cm: wider orbit (0.37 m), the
  closed window over counts 2 to 6, and right hip to right hip (both face 28° left of each other). The hand on her
  back engages once she is close (it was reaching 2.5 arm lengths at count 2), and the joined hands come up to her
  shoulder, out to his left (her forearm was along his thigh at waist height).
- **Raised hands out of reach:** in the underarm pass a short lead reached for "over her head" while she was still
  0.7 m away (ratio 2.5, hand gaps to 268 mm). Every hand target is now kept within both arms' reach; arms past reach
  went from 165 frames to none, the worst hand gap from 268 to 100 mm.
- **A free spin's catch snapped** (13 m/s², jerk 190 m/s³): the free window ramps, the catch starts where she is, and
  she brakes less in the spin so she doesn't stop dead (see "After the lead's review").
- **"Skating" pivots were the measuring point:** the toe bone's head sits 3 cm above the floor and circles 4 mm as a
  tilted foot turns on the ball (35 mm/s); the check now measures the ball's floor contact on a pivot (0.17 mm/s).
- **Forearms into bellies:** at 0.40 to 0.42 m compression her forearms went 9 cm into the (then very tall) Lead 2 and
  she was pressed against Lead 1's front; now the compression floor is 0.60 m (the open position), her forward lean
  in the compression is halved, the lead's arm share rises to equal in the full stretch, his waist styling moved out
  of his belly, and a styled free hand keeps 0.24 m clear of the partner's torso (her sweep went through him in a
  turn). Hand-frames over 4 mm fell from 8,747 to about 1,600 in verse 1.
- **The free-arm sweep read as a hand on her head** from the side camera (the hand at shoulder height on her far
  side); lowered below the shoulder and brought forward.
- **Lunges** (hips 25 cm down in the rotation walk at 0.62 m strides; 20 to 28 cm in the open position's first whips
  and passes at 1.3 to 1.5 m/s): travelling steps land 0.4 of the way to the next weight step and the trailing foot
  leaves as the other lands, also for connected steps faster than 0.3 m/s; the passes' and the whip's speeds were
  brought down (see "After the lead's review").
- **The dance sat off-centre and short on the slot** (1.4 m of it, all toward −X): the leads' home is centred on the
  slot, and in open position the couples use about 2.4 m of it.
- **The underarm pass hid her turn behind him** from the side camera (his left side toward the lens in verse 1's
  order): verse 1 reordered so the underarm pass comes while his left is away from the lens and S2.7's turn is a
  tuck turn, which turns in front of him.
- **The face measurement failed on the recast leads** and the contact meshes were the basis body (the shape-key fix).
- **A check bug:** "closest torsos between couples" counted a couple in a free spin (hands released) as two couples
  (0.18 m); partners now come from the plan's schedule.

## Proposed decisions (for decisions 13)

1. **The connection model as built.** The instructors' physics, in the form that stayed stable in every pattern: a
   damped spring between the follow and the place the lead's frame offers her (his plan for her relative to himself,
   carried by his actual body; its rest varies by phase), the lead a smooth tracker a little ahead of his plan who
   feels part of the force and steers by a PI through his frame, the follow with no self-propulsion while connected,
   answering the connection 50 to 80 ms late and braking only in her anchor, soft limits for the arms and bodies,
   and a retaken hand that catches her where she is. Fully physical inverse dynamics (the lead's body as the
   actuator against an arms-length spring) was tried and dropped: it made passes and whips unstable (see "What I
   tried first"). Parameters in `config/dance.json` `physics` (K 28 s⁻², damping ratio 0.32, PI 0.3 and 0.8 s⁻¹).
2. **The arms corrected to adult proportions** (Drillis and Contini: upper arm 0.186 H, forearm 0.146 H) on the local
   copies, for every person in the class; the library is untouched. The guides show the corrected proportions (for
   M4). The ballroom's own people (`ballroom.build(people=...)`) still have the library's arms; if they appear beside
   the dancers, the ballroom part could call `dance_body.scale_arms()` too.
3. **Open position:** rest about 1.0 m, the stretch on 1 about 1.2 m, the compression on 4 about 0.55 m, her travel
   into the compression about 0.7 m, passes about 2.1 m (the before-and-after table above).
4. **Timing.** Leads land a median 21 to 24 ms ahead of the grid, follows 19 to 30 ms behind (the Follow 17 to 43), IQR
   about 20 to 40 ms; nobody on the grid. At 30 fps that is about one frame each way: it reads in a scrub and in the
   step-to-step feel, and the dance stays on the music. Larger offsets are one config line each (`timing`).
5. **Vocabulary and sequences.** Eight patterns (the vocabulary above); the main couple's verse 1 starter, UAP, SP,
   XLSP, WHIP, TUCK against S2.1 to S2.8 (the underarm pass first, while his left side is away from the side camera,
   so her turn shows; the tuck turn at S2.7, turning in front of him); the pre-chorus a tuck turn into a side pass;
   chorus 1 SP, SP, TUCK, SP (sugar-push led; the sugar tuck on S4.4's overhead). The class draws phrase-aware.
6. **No change to `config/world.json`.** The couples use x −1.22 to +1.22 m of the 4.4 m slot line, centred, and pass
   up to about 0.5 m off the lane line (1.2 m to the next lane; the closest torsos between couples are 1.25 m in verse 1, and 0.78 and 0.85 m only at the rotation's release and the walk-round follow's arrival). I
   propose keeping `slot_half_length` 2.2 (the ballroom's lane check and the overlay slot line read it). The leads'
   home is at x −0.05 in `config/dance.json` so the dance is centred on the slot.
7. **"Extensions" read as extended patterns** (8-count versions: the extended sugar push with a triple in the
   compression, the extended side pass with two more walking steps and a longer anchor). An extended whip (10 or 12
   counts) is not built.
8. **Ornaments stay sparse and seeded:** syncopated anchors (coaster; kick-ball-change for follows), the follow's free-
   arm sweep (kept below the shoulder: from the side camera a higher sweep read as a hand on her head), a hand at the
   hip, the lead's hand at his waist, the hips' sway and twist.
9. **The recast as decided (decisions 13)**, with two facts: fig 18 has `afro01` hair (not short) and a lighter build
   than fig 44; fig 08 is the closest match to 44 if the lead wants them nearer alike.
10. **The shape-key fix** changes what the checks measure: v1's contact meshes were the MakeHuman basis body for
    everyone, so v1's and v2's contact numbers are not comparable.
11. **Closed position contacts are by design:** in the whip his right hand is on her back and her left on his arm;
    the contact check skips those two hands against the partner while closed.

## Open questions for the human

1. Does the connection now read as springy, with the stretch on 1 and the compression on 4 visible from across the
   room, in open position at arm's length (`renders/m3/dance/previews/m3_dance_v1_v2_chorus1_side.mp4`,
   `review/m3_dance_v2_connection.png`)?
2. Leads about 20 ms ahead, follows about 30 ms behind: enough, too subtle, or too much?
3. Is the whip right as built: she comes in to his right side as he steps into her path, they turn together in
   closed position on 3&4 (right hip to right hip), and she goes back out to the end she came from on 5, 6,
   anchoring 7&8?
4. Chorus 1 is SP, SP, TUCK (a sugar tuck), SP: is a tucked sugar push still "the sugar push is the chorus"?
5. Long walking strides: in passes and whip walk-ins the follows' knees bend up to about 15 to 18 cm (a walk taken
   long and low). Shorter travel would straighten them; is the travel worth it?
6. Still open from decisions 11: the counts on screen against the dancers' count, the walk-round follow, the side
   camera's cleared foreground.
