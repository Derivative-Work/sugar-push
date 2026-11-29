# M5 stage 3, the Blender animatic: S4.2 re-cut on the new tape, and slice 3 (S8.1 to S9.9, the clone floor and the freeze), draft for the logs

Agent draft, 2026-11-29, after decisions 96, for the lead to fold into the production log, AI changes and decisions.
Nothing is committed. Nothing is generated: every frame is a Blender render, every overlay is the M3 Remotion kit's.

## In short

- **S4.2 is re-rendered on the new tape** (rig 74.0 at 0.5×), and slice 1 is re-cut
  (`renders/m5/animatic/m5_animatic_slice1.mp4`, still 2397 frames, 79.9 s).
  - "PUSH on 4" lands on the word exactly: count 4.0 at "push", frame 1556.
  - "SUGAR on 3" comes on at S4.2's cut (1516). The cut's first frame still shows the paused 2.8: by the rig's grid,
    beat 76 falls 0.08 frames after frame 1516, so the plan's tape keeps that frame in the pause. Her 3 shows from the
    next frame, 1517 (3.02). That's one frame, 33 ms, under the VHS settle.
  - The superseded S4.2 (0.55×) is archived in `archive/m5_animatic_superseded/S4.2_tape_0.55/`.
- **Slice 3 is rendered and cut to the draft:** S8.1 to S9.9, 14 shots, song frames 4467–5781 (43.83 s).
  - `renders/m5/animatic/m5_animatic_slice3.mp4`: 960×540, 30 fps, 1315 frames, the draft's audio 148.9–192.73 s.
  - `review/m5_animatic_slice3.jpg`: the contact sheet.
  - The clone floor is the rig's: 0.0 m against the rig's own solve for every solved dancer in every shot.
  - The freeze holds every joint from 266.5 (frame 5346), and the lights cut there.
  - The overlays are on their marks.
- **Placeholders, with their words in frame:**
  - staged artifacts that aren't the rig's: S8.2's floor warp, S8.3's melting faces, S9.8's fused hands;
  - paper shots: S9.1 (no rain), S9.6 (the DJ isn't cast), and S9.3 and S9.4 as title cards (the exterior isn't built).

## What I built

- **The pin** now takes the committed 37a54e3 (rounds 30–32), for every rig file the animatic imports:
  - `blender/dance.py`, `dance_steps.py`, `dance_body.py`, `dance_crowd.py`, `dance_clones.py`, `dance_scenes.py`;
  - `config/dance.json`, `crowd_rig.json`, `clone_rig.json`, `clone_rig_D.json`, `box_rig.json`, `scenes_rig.json`.

  Round 33's working copies of dance.py, dance_clones.py, box_rig.json and clone_rig_D.json never reach it. S4.2's class
  on the new pin matches the accepted chorus 1 joints to 0.0 m.
- **The tape is computed, not read from the camera plan.** A taped shot's rig frames now come from
  `config/m5_sequence.json` `tape`, as `scripts/m5/camera_plan.py` `rig_frame` computes them: the rig's Grid, the
  segments, the padding rule.
  - `renders/m5/cameras/S4.2/camera.npz` was made on the old tape (11:17), so its camera is re-indexed by rig time.
    Each frame takes the plan's matrix at the rig time it now shows, interpolated.
  - That moves it at most 1.16 cm from the plan's frame-for-frame matrix. The check reports it as re-indexed.
  - The camera plan's next run will make a native path (B1).
- **The clone floor** (`blender/m5_animatic.py` `setup_clones`; config window `clones`, frames 4467–5781):
  - **The solve:** `dance_clones.CloneFloor` over exactly the exported span, 223 to 266.75, contacts on, as
    `dance_clones.solve`. That's the Follow, her lead (lead1), the clone lead, the clone follow and the instructor,
    23–27 s a shot on the cached footwork.
    - Checked every frame against `renders/m3/clones_solve/joints_solved.npz`: **0.0 m for all five dancers, in all
      10 shots with a floor**.
  - **Placing:** the main couple is moved as placed (`place.json` main_moved_m).
  - **Dressing:** every dancer but the Follow is dressed by M4's transfer (`m4_stage.stage_clones`):
    - the lead build is fig 36 (Partner 5's face) on solve body 24; the follow build is fig 25 on body 27;
    - `follow_face` is "own", one face per role, as decisions 68 has it (M4's staged config had "lead", one face).
  - **Instancing:** the clone lead and the clone follow are each instanced on every slot of `dance_clones.targets`, as
    `dance_clones.render` places them: 63 slots, 126 instances, rotated about z, never mirrored.
    - Lane 4's woman lead is the lead build, as is the instructor. The Follow is fig 17, herself.
    - A slot's lead or follow is left out where the plan hides it (S8.3: lead2, follow4, clone_follow_W05a; S9.5 and
      S9.7: W04b and W05b).
  - **The freeze:** from frame 5346 the scene time is held at 5346, and those frames render without motion blur. The
    solve runs on to 5350, so blur would have smeared the held pose. A held frame under a static camera is rendered once
    and copied.
- **S8.3a's watchers** (decisions 88 C24) are still clone figures at the −X mezzanine rail: fig 36 standing, 13 of them
  in two rows (7 at the rail, 6 behind), facing the floor. They read as "rows of the same face looking down", with their
  heads level.
- **The hall in 2026,** with the light states by shot (`config/ballroom.json` states, `ballroom.apply_state`):
  - S9.5 is lit until the freeze's first frame, then lights_cut;
  - S9.6–S9.8 are lights_cut, at its board exposure +1.3 (S9.8 +3.3, A12);
  - S9.9 is dark_phone. Her phone stays dark until the M2 mark "her phone buzzes" (frame 5700). Then its glow lights her
    face, from her hip toward her face as the freeze holds her.
- **S8.2's clock** drifts from 4:00 to 4:20 over the shot: the undercurrent's "hands drifting", hinted, never captioned.
- **Overlays** (`remotion/src/animatic/Root.tsx` gains the kit's LowerThird, Caption and StatusPage):
  - the year stamp 2026 on S8.1–S9.8, none on S9.9 (decisions 9);
  - S8.2's slot line from its own camera, on the class line (A10);
  - "Partner 5: the one writing this song" (S8.3);
  - "Mar 2026: first social media addiction verdict" (S9.1) and "Nov 3: data center measures" (S9.3);
  - S9.6's status page, full frame as the kit has it (A11).
- **Edit:** card placeholders (S9.3, S9.4: the label on dark grey, no Blender render), `edit --mux-only`, per-shot
  sheet frames (`sheet_frames`: S1.1 on the door, S9.9 on the phone's glow).
- **Paper stand-in moved:** S9.1's stand-in camera stood inside the building across the street (x 34, the facade at
  27): a black frame. It's moved to the facade's front at the apartment's level, looking at the hall's +X windows
  (`placeholders.S9.1.camera`).

## Commands

```
.venv/bin/python -I scripts/m5/animatic.py pin                      # 37a54e3
.venv/bin/python -I scripts/m5/animatic.py render --shots S4.2      # (old S4.2 archived first)
.venv/bin/python -I scripts/m5/animatic.py edit --shots S4.2
.venv/bin/python -I scripts/m5/animatic.py edit --mux-only
blender -b --factory-startup -t 6 --python blender/m5_animatic.py -- --what shot --shot S8.1 --test
.venv/bin/python -I scripts/m5/animatic.py render --slice slice3 --procs 3 --threads 6 --shots S8.2,S8.3a,S9.5,S8.1,S8.3,S8.4,S9.2,S9.7,S9.8,S9.9,S9.1,S9.6
.venv/bin/python -I scripts/m5/animatic.py render --slice slice3 --shots S9.9,S9.5,S9.7,S9.8   # the freeze without blur
.venv/bin/python -I scripts/m5/animatic.py render --slice slice3 --shots S9.8                # opened up
.venv/bin/python -I scripts/m5/animatic.py render --slice slice3 --shots S9.1                # the stand-in moved
.venv/bin/python -I scripts/m5/animatic.py tracks
.venv/bin/python -I scripts/m5/animatic.py overlays --slice slice3
.venv/bin/python -I scripts/m5/animatic.py edit --slice slice3
.venv/bin/python -I scripts/m5/animatic.py sheet --slice slice3
.venv/bin/python -I scripts/m5/animatic.py check --slice slice3     # and --slice slice1
bash scripts/manifest.sh
```

## Seconds per frame

- **The clone floor is fast:** one solve and a clone couple instanced 63 times, against slice 1's 60–130 separately
  dressed people.
  - The test frame (S8.1, frame 4517) took 1.82 s, and the shot's set-up 26 s (the solve 23 s).
  - In the queue (3 processes), moving shots averaged 0.62–0.78 s a frame; S9.1, with no floor, 0.32 s.
  - The frozen shots render one or two frames each (1–2 s) and copy the rest.
- **Slice 3 totals:** 723 frames rendered and 430 copied, plus 162 card frames. That's 472 s of rendering and 760 s of
  wall summed over shots. The queue ran from 13:37:31 to 13:42:07.
- **Superseded:** the blurred freezes, the black S9.1 and S9.8 at +1.3, about 80 s of rendering. Their records are in
  `archive/m5_animatic_superseded/`.
- **S4.2:** 80 frames at 1.56 s a frame, 210 s wall.

## The checks

### Slice 3, per shot (`renders/m5/animatic/checks_slice3.json` and `.md`)

| Shot | Frames | Camera vs plan | Hidden and cleared absent | Follow | Banned figs | Dark-skinned in view | Tape | s/frame |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S8.1 | 4467-4567 (101 rendered, 0 copied) | ok (3 frames, max dev 1.9073486257070726e-07) | ok (0 class + 0 crowd hidden, 0 cleared) | ok fig 17 | ok (6 figures) | exempt: the clone floor (126 instances) |  | 0.7 |
| S8.2 | 4568-4688 (121 rendered, 0 copied) | ok (3 frames, max dev 3.8146972691777137e-07) | ok (0 class + 0 crowd hidden, 0 cleared) | ok fig 17 | ok (6 figures) | exempt: the clone floor (126 instances) |  | 0.78 |
| S8.3 | 4689-4768 (80 rendered, 0 copied) | ok (3 frames, max dev 7.474454433165079e-08) | ok (0 class + 3 crowd hidden, 0 cleared) | ok fig 17 | ok (6 figures) | exempt: the clone floor (123 instances) |  | 0.63 |
| S8.3a | 4769-4849 (81 rendered, 0 copied) | ok (3 frames, max dev 9.536743172944284e-08) | ok (0 class + 0 crowd hidden, 0 cleared) | ok fig 17 | ok (6 figures) | exempt: the clone floor (126 instances) |  | 0.68 |
| S8.4 | 4850-4971 (122 rendered, 0 copied) | ok (3 frames, max dev 1.0565704489096106e-07) | ok (0 class + 2 crowd hidden, 0 cleared) | ok fig 17 | ok (6 figures) | exempt: the clone floor (124 instances) |  | 0.62 |
| S9.1 | 4972-5052 (81 rendered, 0 copied) | ok (3 frames, max dev 2.086162567138672e-07) | ok (0 class + 0 crowd hidden, 0 cleared) | n/a (no floor in the shot) | ok (3 figures) | exempt: the clone floor (no floor in frame) |  | 0.32 |
| S9.2 | 5053-5132 (80 rendered, 0 copied) | ok (3 frames, max dev 3.8146972691777137e-07) | ok (0 class + 0 crowd hidden, 0 cleared) | ok fig 17 | ok (6 figures) | exempt: the clone floor (126 instances) |  | 0.73 |
| S9.3 | 5133-5213 | a card: PLACEHOLDER: a windowless building on the horizon (the exterior isn't built) | | | | | | |
| S9.4 | 5214-5294 | a card: PLACEHOLDER: the building's lights pulse with the bass (the exterior isn't built) | | | | | | |
| S9.5 | 5295-5355 (52 rendered, 9 copied) | ok (3 frames, max dev 1.9073486345888568e-07) | ok (0 class + 4 crowd hidden, 0 cleared) | ok fig 17 | ok (6 figures) | exempt: the clone floor (122 instances) |  | 0.66 |
| S9.6 | 5356-5415 (1 rendered, 59 copied) | ok (3 frames, max dev 5.960464477539063e-08) | ok (0 class + 0 crowd hidden, 0 cleared) | n/a (no floor in the shot) | ok (3 figures) | exempt: the clone floor (no floor in frame) |  | 1.55 |
| S9.7 | 5416-5537 (1 rendered, 121 copied) | ok (3 frames, max dev 1.9073486345888568e-07) | ok (0 class + 4 crowd hidden, 0 cleared) | ok fig 17 | ok (6 figures) | exempt: the clone floor (122 instances) |  | 1.94 |
| S9.8 | 5538-5614 (1 rendered, 76 copied) | ok (3 frames, max dev 1.3309671891698072e-07) | ok (0 class + 2 crowd hidden, 0 cleared) | ok fig 17 | ok (6 figures) | exempt: the clone floor (124 instances) |  | 1.46 |
| S9.9 | 5615-5781 (2 rendered, 165 copied) | ok (3 frames, max dev 1.4359062827651314e-07) | ok (0 class + 2 crowd hidden, 0 cleared) | ok fig 17 | ok (6 figures) | exempt: the clone floor (124 instances) |  | 1.06 |
- **Camera vs plan:** the rendered camera against `camera.npz` at three frames, or against the stand-in for S9.1 and
  S9.6. The lens is exact.
- **Hidden absent:** every hidden name in the plan is a slot's instance left out.
- **Follow:** fig 17 in her own look in every shot with a floor.
- **Banned figures:** the scene has the Follow (17), the builds' donors (36, 25), the hall's own three 2026 people
  (31, 41, 46; A13) and fig 2. Fig 2 is the silhouette in the window across the street, `fig_02_seated_phone`, the
  apartment, which is allowed. There are no figs 8, 23 or 43, and no fig 2 in the hall.
- **Dark-skinned in view:** exempt, the clone floor (decisions 88 C23).
- **The clone solve against the rig's** (`clones.vs_rig_solve_m` in each `shot.json`): 0.0 m for lead1, follow3,
  clone_lead, clone_follow and the instructor, in all 10 shots with a floor.

### The overlays against their marks

| Overlay | Song frame | Beat | On | Off (frames) |
| --- | --- | --- | --- | --- |
| YearStamp 2026 (S8.1) | 4467 | 223.01 | S8.1's cut | 0 |
| SlotLine  (S8.2) | 4568 | 228.02 | S8.2's cut | 0 |
| LowerThird  (S8.3) | 4689 | 234.02 | S8.3's cut | 0 |
| Caption  (S9.1) | 4972 | 248.01 | S9.1's cut | 0 |
| Caption  (S9.3) | 5133 | 255.98 | S9.3's cut | 0 |
| StatusPage  (S9.6) | 5356 | 267.02 | S9.6's cut | 0 |
- All of them are at their cut, which is their M2 mark (`frame_in_shot` 0).
- **Nothing hinted is captioned.** The texts are "2026", "Partner 5: the one writing this song", the two captions, and
  the status page's own.
- **The undercurrents stay unlabelled:** S8.2's clock, S9.2's camcorder tally, S9.6's DJ, and S9.9's phone, which is
  lit with no text.
- The PLACEHOLDER lines name only the picture column.

### Slice 1's tape after the re-cut

| S4.1 | 1436-1515 (38 rendered, 42 copied) | ok (1 frames, max dev 1.7270393692925268e-07) | ok (4 class + 1 crowd hidden, 0 cleared) | ok fig 17 | ok (56 figures) | ok {'1436': 16} | max 0.000 beats off the plan's tape | 2.55 |
| S4.2 | 1516-1595 (80 rendered, 0 copied) | ok (the plan's path re-indexed by the new tape's rig time, rig [1472.25, 1515.71] -> [1472.25, 1515.744]: 0.0116 m off the plan's frame-for-frame matrix) | ok (2 class + 2 crowd hidden, 2 cleared) | ok fig 17 | ok (49 figures) | ok {'1516': 6, '1556': 5, '1595': 6} | max 0.000 beats off the plan's tape | 1.56 |
| S4.3 | 1596-1675 (80 rendered, 0 copied) | ok (3 frames, max dev 1.8307620329449659e-07) | ok (2 class + 0 crowd hidden, 0 cleared) | ok fig 17 | ok (50 figures) | ok {'1596': 1, '1636': 1, '1675': 1} | max 0.000 beats off the plan's tape | 1.89 |

| Card | Word | Song frame | Rig beat shown | Danced count at the word | Card on at | Count then | Next frame |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | One, | 1435 (S3.2b) | 71.93 | 8.93 | 1436 | 8.98 | 1.03 |
| 2 | two, | 1456 (S4.1) | 72.99 | 1.99 | 1456 | 1.99 | 2.04 |
| SUGAR on 3 | Sugar | 1512 (S4.1) | 73.8 | 2.8 | 1516 | 2.8 | 3.02 |
| PUSH on 4 | push | 1556 (S4.2) | 75.0 | 4.0 | 1556 | 4.0 | 4.03 |
| 5 | Five | 1595 (S4.2) | 75.98 | 4.98 | 1596 | 5.02 | 5.07 |
| 5& | and | 1609 (S4.3) | 76.67 | 5.67 | 1609 | 5.67 | 5.72 |
| 5&6 | six, | 1614 (S4.3) | 76.92 | 5.92 | 1614 | 5.92 | 5.97 |

## What doesn't work yet

- **The staged artifacts are placeholders.** S8.2's floor warp, S8.3's melting faces and S9.8's fused hands have their
  words in frame. They're decisions 37's staging (`m4_stage.py`) and the dial, not the rig's (`floor.not_rig`).
  - S9.7's joined hands are the rig's, not fused.
- **The paper shots:**
  - S9.1 has no rain on the windows, and no floor behind them (people off for speed).
  - S9.3 and S9.4 are title cards: the data centre on the horizon isn't built.
  - S9.6 is the booth lit green by the laptop's status page, with no DJ (not cast), under the kit's full-frame status
    page (A11).
- **S9.8 is nearly black** even at +3.3: the hands read only as faint shapes (A12). **S9.9 is black until the phone
  lights** at 5700, then her face shows dimly from below.
- **The watchers' heads are level.** The library's standing figure doesn't look down; a pose with the head tipped would
  read better.
- **S8.2's slot line** is on the class line, not her slot (A10).

## The machine

- **GPU:** `nvidia-smi` was checked before every render. No other project's Blender was on it when my shots checked, so
  every recorded wait is 0 s.
- **CPU and RAM:** at most 3 Blender processes of mine. RAM was 31–35 GB available whenever I checked; the load came from
  round 33's CPU solves.
- **Disk:** 76 GB free at the start, 75 GB at the end. `renders/m5/animatic` is now 3.9 GB.
- **Manifest:** `bash scripts/manifest.sh` gives 71328 files.

## For ai_changes

Nothing was generated: no model was run and no prompt was written. The clone floor is the rig's solve, dressed with
the library's figures by M4's transfer. The VHS noise on S4.2's settle reuses the `m5_animatic` seed stream. Nothing
else is drawn at random.

## Proposals

1. **Take slice 3 as the animatic's,** with the placeholders as marked, and the clone path
   (`setup_clones`, the `clones` window) for the clone sections after it.
   - Slice 4's final chorus (solve D, montage variants, `CLONE_RIG=config/clone_rig_D.json`) needs a second clone
     config entry. The code takes it from `dance_clones.CL`, so that's an environment switch per window.
2. **B1:** the camera plan's next run gives S4.2 a native path on the new tape (its `rig_frame` already reads it). Then
   S4.2 re-renders without the re-index.
3. **The freeze rule:** no motion blur on held frames. The lights cut on the freeze's first frame.

## Open questions

- **A10.** S8.2's slot line: her slot by then (lane 1, y −4.78) falls below the frame of S8.2's balcony camera. I drew
  the line on the class line (y 0), where S1.2's sits and where the kit's demo put it. Keep that, or move the camera so
  her slot is in frame?
- **A11.** S9.6: the kit's status page is a full-frame composition, so as the overlay column has it, the page covers the
  whole shot and hides the booth. Should the page be the laptop's screen in the picture, with the full frame only for
  part of the shot, or the whole shot as now?
- **A12.** S9.8 and S9.9 are camera-real dark: S9.8 nearly black even at +3.3, S9.9 black until the phone. For the
  gate, open them up further, or keep the darkness the cut list asks for ("in the dark", "Darkness")?
- **A13.** The hall's own people in 2026 are not clones: two seated at tables (figs 31, 46) and one standing at the
  mezzanine rail (fig 41). Should they become clones too ("the crowd clones itself"), or stay as the hall's own?
- **A14.** S8.3a's watchers are all fig 36, the lead's face, Partner 5's. With follow_face "own" on the floor, the follows
  have fig 25's face. Should the rail be one face, as now, or the two builds mixed?
- **A15.** "SUGAR on 3": the cut's first frame shows the paused 2.8 for one frame (the plan's grid puts beat 76 0.08 frames
  after it). Leave it, or start S4.2's segment a hair early (b0 75.99)?

## Fixes after review (decisions 97, 98; human interventions 37)

Agent addendum, 2026-11-29. Nothing committed, nothing generated. Superseded records are in
`archive/m5_animatic_superseded/<shot>_before_decisions97/`: S4.2 and the 12 rendered slice 3 shots.

### What changed

1. **A15, each shot plays its own tape segment** (`blender/m5_animatic.py` `tape_rig_frame`).
   - A taped shot's frames take the segment it owns. Where a shot opens on its own segment, a frame up to a quarter beat
     before the segment's b0 plays that segment.
   - That applies only where the shot's b0 is the segment's: S4.2, not S4.1, whose pause still starts mid-shot at 73.8.
   - S4.2's first frame now shows rig beat 74.0 (frame 1476.2) instead of the pause.
   - "SUGAR on 3" shows 3.0 the frame it comes on (1516), and "PUSH on 4" shows 4.0 on "push" (1556).
   - S4.2 was re-rendered: its class matches the accepted joints to 0.0 m, and its camera is still re-indexed by rig time
     (B1).
2. **A11, the status page is on the DJ laptop's screen** (`laptop_page`).
   - The M3 kit's 16:10 texture (`renders/m3/remotion/stills/tex_status_screen_1920x1200.png`) replaces ballroom.py's
     procedural green in the laptop's cut state, at a Hue/Saturation value of 0.22: at full strength it blew white under
     the board's +1.3.
   - The booth is lit green by the laptop's own light.
   - S9.6's stand-in camera now looks over the uncast DJ's shoulder onto the screen, the booth and the dark floor beyond
     (`camera_rel` from the hall's `dj_laptop_screen`). The paper stand-in saw the laptop's back.
   - The full-frame StatusPage overlay is dropped. S9.6 is still a placeholder (no DJ).
3. **A12, the fused hands read faintly** (`sliver`).
   - A narrow spot (8°, 12 W, near-white) falls on the main couple's joined hands at the freeze. It comes from the
     camera's side, 1.2 m off, 0.7 m up and 0.35 m to the side, at the board's +1.3.
   - The joined hands read as a shape in a sliver of light. S9.8 is still the fused hands' placeholder.
   - S9.9 is unchanged: dark until the phone at 5700.
4. **A13, the hall's own people are clones from S8.1** (`hall_clones`, config `clones.hall_people`).
   - Every ballroom.json person is swapped before the build: the lead build (fig 36) for anyone standing, men and women
     alike; seated, the build of their sex (fig 25 for women, 36 for men). Their poses are kept.
   - In 2026 that is: table_w1 31 → 25 (seated), table_s1 46 → 36 (seated), mezz_w 41 → 36 (standing).
   - The scene now holds figs 2 (the window across the street), 17, 25 and 36 only.
5. **A14, the watchers look down** (`watchers`).
   - The 13 watchers are posed local copies of fig 36 (its library pose baked), with the one face kept.
   - Each head and neck is tilted 32° down (40% neck, 60% head). The sign was found by the head's top moving toward the
     floor, and it came out the same for all 13.
6. **The window across the street, checked in every shot.**
   - `blender/m5_animatic.py --what windowcheck --slice <s>`: the hall built per year and light state, the shot's camera
     every 10th frame plus first, middle and last. It counts 9 points on the apartment glass in frame and seen (a ray
     cast through the scene, passing glass and the haze), and records the window's state.
   - Results go to `renders/m5/animatic/windowcheck_<slice>.json`.
   - Every future shot render records the same at its check frames, with the dancers in the scene
     (`shot.json` `window_across`).
   - `scripts/m5/animatic.py check` has a "Window across the street" column. It fails any frame from S7.4 (frame 4225,
     config `window_rule`) where the window is seen and not lit.
7. **Decisions 98, the arrow and the pause** (`remotion/src/animatic/Root.tsx`; before and after in
   `review/m5_animatic_pause_arrow.jpg`).
   - **The arrow is taken as built.** Its head is now drawn over its line:
     - the head's direction comes from the point a head's length back along the curve (it had been from 4 samples back,
       so the head sat crooked);
     - the shaft ends 0.6 of the head's length inside it, where the head is wider than the line's round cap;
     - the shaft's halo ends at the head's base, and the head has its own halo.
     Checked on frames 1501, 1510 and 1515 (fully drawn from 1501): nothing of the line shows through or past the head.
   - **The pause symbol is 2.5× larger:** bars 105 px tall at 1920×1080, bright white with a dark outline, on a dark
     translucent rounded backing, like a VCR's on-screen pause. The VHS noise is unchanged.

### The window across the street

| Slice | Shots checked | Seen in | State where seen | From S7.4 |
| --- | --- | --- | --- | --- |
| 1 (2015) | 27 (every frame sampled every 10th) | none: no slice 1 camera sees it (S2.6's stand-in doesn't frame it: A8 / decisions 96 for the camera plan) | dark (2015, as built) | n/a (before S7.4) |
| 3 (2026) | 12 rendered (S9.3, S9.4 are cards) | S9.5 (7 of 7 frames, up to 6 of 9 points), S9.7 (15 of 15, 6 of 9), through the +X windows, dancers aside; with the dancers, 2 of 9 points | lit | **ok: lit wherever seen** |

- S9.1 looks at the hall from the facade, so the window is behind the camera.
- S9.9's darkness doesn't include it.
- The pipeline now records it for every later slice, and the check fails any unlit sighting from S7.4 on.

### Re-renders and timing

- **Slice 3:** all 12 rendered shots, 0.63–0.86 s a frame on the moving shots. The queue ran 13:57–14:02.
- **S4.2:** 226 s, after the queue.
- **The window checks:** about 25 s each for both slices, no render.
- **The overlays:** slice 1 44 s, slice 3 24 s.
- **Re-cuts:** `m5_animatic_slice1.mp4` is 2397 frames, 79.9 s; `m5_animatic_slice3.mp4` is 1315 frames, 43.83 s.
- **Checks:** `check` for both slices has no FAIL.

### The machine

- No GPU waits.
- **Two lapses of the 3-process cap:**
  - At 13:57:30, two queue drivers started together and put a fourth Blender process (S4.2) on the machine for about 5 s,
    during set-up, before I stopped it and chained it after.
  - A wait-chain also hung on its own command line (its `pgrep` matched itself). I killed it and ran S4.2 directly.
- **Disk:** 75 GB free. `renders/m5/animatic` is 3.9 GB.
- **Manifest:** `bash scripts/manifest.sh` gives 71351 files.

### Open

- **A16.** The watchers' pose is the library's "stand" baked, with the arms hanging. Leaning on the rail with the hands on
  it would read more like watching. Worth it for the animatic?
- **A17.** The window check counts glass points without the dancers in the standalone pass, and with them in a shot's
  own record (S9.5: 6 of 9 against 2 of 9). Which should the guardrail's report use, or both, as now?

## REC, the slot line and the rail (decisions 99–101; human interventions 38, 39)

Agent addendum, 2026-11-29. Nothing committed, nothing generated. Superseded records are in
`archive/m5_animatic_superseded/`: `<shot>_before_decisions101` for S1.2, S4.4, S8.2 and S8.3a, and
`S4.2_reindexed_old_path`.

### REC (decisions 100)

- **"● REC" stays fixed in the frame's top-left corner** in S1.4 and S2.2, the camcorder's own display at S1.4's placement.
  It no longer moves with anyone.
- **What tracks her in S2.2 is a camcorder-style tracking frame**: four thin white corner brackets with a dark outline,
  around her head and torso, on from the mark ("tapes.", frame 544) with a 6-frame fade.
  - The box is the real camera's projection of her head (nose, eyes and ears, with a 13 cm head radius), neck, shoulders
    and hips, padded 8%.
  - It's kept clear of REC's corner and the year stamp before it is low-passed (a Gaussian, σ 3 frames), so the clamps
    leave no corners. The largest second difference along the track is 2.3 px a frame, so it doesn't jitter.
  - It is computed by `scripts/m5/animatic.py tracks` (`track_frame`, config `track`) into
    `remotion/public/data/animatic/track_S2.2.json`, and drawn by `TrackFrame` in `remotion/src/animatic/Root.tsx`.
- S2.2's picture is unchanged, so only its overlay was re-rendered.
- Before and after: `review/m5_animatic_rec.jpg` (frames 560 and 600).

### The slot line in the scene (decisions 101)

- **A glowing strip on the floor of the Blender scene** (`blender/m5_animatic.py` `slot_line`, config `slot_line`):
  - 4 cm wide, 3 mm above the boards, in the slot's mint, emission 7;
  - its glow on the boards is a 12 cm area light 2 cm above it at 10 W, parented to the strip;
  - dancers' bodies and feet pass in front of it.
  - My first build at emission 40 bloomed white and fat in S4.4's overhead test; a 25 W, 25 cm glow read as a second band.
- **It runs the main couple's own slot end to end as the rig places it:**
  - the lane nearest the couple's mean pelvis over the shot, x ±2.2 m (`config/world.json` class_line);
  - moved with the main couple on the clone floor (`place.json` main_moved_m).

| Shot | Named in the cut list | The couple's mean y | Lane | Line | In frame |
| --- | --- | --- | --- | --- | --- |
| S1.2 | overlay "slot line glows onto the floor" | −0.05 | 0.0 (lane 3) | x −2.2…2.2 | yes, both ends and the centre. It draws out from the centre over 20 frames from the cut, the glow rising over 32 (the kit's reveal, now in the scene) |
| S4.4 | picture "Overhead: the slot line" | −2.38 | −2.4 (lane 2) | x −2.2…2.2 | yes |
| S8.2 | overlay "Slot line stays crisp" | −4.78 | −4.8 (lane 1), moved (0.315, 0.0105) | x −1.885…2.515, y −4.789 | yes, at the frame's bottom |

- **S2.4** ("Overhead: the couple travels the slot") names the slot, not the line, so it gets none.
- **S6.6** ("couples drifting off the line") and **S11.4** will get it in their slices; config `slot_line.shots` takes
  them.
- **The Remotion slot-line layers are dropped** for S1.2 and S8.2 (the tracks stay on disk, unused).
- **S8.2's camera changed under me.** The camera plan's in-progress `--whisper` run (started 14:49:57) rewrote every
  `renders/m5/cameras/<shot>/camera.npz`. Against the committed manifest, two changed:
  - **S8.2**, which now takes her slot in at the bottom. That's the tilt your note expected from the next pass, already
    in the file, but `config/m5_cameras.json` is still pass 3's (11:17).
  - **S4.2**, now planned on the new tape.

  My first S8.2 render crashed on the rewrite: a bad CRC reading the npz mid-write. The renderer now reads a camera file
  whole at the start. S8.2 was re-rendered on the new file.
- Before and after for S1.2, S4.4 and S8.2: `review/m5_animatic_slot.jpg`.

### S4.2 on the plan's native path

- The camera plan's run regenerated S4.2's camera on the new tape (0.5× from her tap). I re-rendered S4.2 on it.
- The plan's own rig frames still keep the cut's first frame in the pause, by its old rule. That one frame (1516) is
  re-indexed by rig time under A15's rule. Every other frame is the plan's matrix exactly.

### The watchers lean on the rail (A16)

- **The front row of 7 stands at x −7.3 and leans on the rail** (its top at x −6.88, z 5.25: ballroom.py's W run and the
  frieze's rail_z):
  - the spine bent 18° forward (40/35/25% over Spine, Spine1 and Spine2; the sign found by the head moving toward the
    floor);
  - each wrist taken onto the rail by an IK constraint on the forearm (two bones), with a pole out and back for the
    elbow;
  - heads tilted 32° down.
- **The back row of 6 stands 0.7 m behind** and can't reach the rail, so it stands looking down over their shoulders (A18).
- One face, fig 36, throughout.
- S8.3a was re-rendered: 1.15 s a frame.

### Re-cuts and checks

- `m5_animatic_slice1.mp4`: 2397 frames, 79.9 s; S1.2, S4.4 and S4.2 re-edited, and the overlay layer re-rendered (REC in
  the corner, the tracking frame, no slot line).
- `m5_animatic_slice3.mp4`: 1315 frames, 43.83 s; S8.2 and S8.3a re-edited, the overlay layer without the slot line.
- Both sheets are updated. `check` for both slices has no FAIL.

### The machine

- **GPU:** my S1.2 and S4.4 renders waited about 9 minutes, per the rule, for the look-test agent's three Blender renders
  (`blender/m5_looktest.py` S2.2, S3.2, S4.2).
- **Processes:** I stopped my own S1.2 and S4.4 once, to fix the glow, and re-ran them. At most 3 Blender processes of
  mine at a time.
- **Disk:** 75 GB free.
- **Manifest:** `bash scripts/manifest.sh` run after.

### Open

- **A18.** The back row can't reach the rail from 0.7 m behind. Bring them into one row at the rail (13 across 8.4 m),
  or keep two rows with the back one standing as now?
- **A19.** S8.2's and S4.2's camera files are already the camera plan's next pass, but `config/m5_cameras.json` isn't yet.
  When that pass lands, should the animatic re-check every shot's camera against it?
