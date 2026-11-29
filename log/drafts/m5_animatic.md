# M5 stage 3, the Blender animatic: slice 1, verse 1 and chorus 1 (S1.1 to S4.7c), draft for the logs

Agent draft, 2026-11-29, after decisions 68, 76, 84, 86, 88, 89 and 91–94, for the lead to fold into the production
log, AI changes and decisions. Nothing is committed. Nothing is generated: every frame is a Blender render, every overlay
is the M3 Remotion kit's.

## In short

- **Slice 1 is rendered whole and cut to the draft with its overlays.** That's S1.1 to S4.7c, 27 shots, song frames 0–2396
  (79.9 s; the shots run to beat 120, the end of S4, past the brief's "about 96").
  - `renders/m5/animatic/m5_animatic_slice1.mp4`: 960×540, 30 fps, 2397 frames, the draft's audio 0–79.9 s as AAC.
  - `review/m5_animatic_slice1.jpg`: the contact sheet.
- **Three shots are marked stand-ins:**
  - S1.3 and S2.6 are paper shots, on their stand-in cameras;
  - S4.7 uses decisions 93 C29's 262.5 mm camera;
  - S4.7b uses the third pass's 169 mm static.
  S4.7 and S4.7b are both before round 33's lean.
- **Every check passes in every shot**, except where the plan itself leaves a shot open:
  - the camera is the plan's matrix for matrix, its lens exact;
  - hidden and cleared people are absent;
  - the Follow is fig 17, not recast;
  - no fig 2, 8, 23 or 43 in any scene;
  - a dark-skinned dancer's head is in frame at all three check frames of every computed shot;
  - the class's solve matches the accepted joints to 0.0 m;
  - the crowd's poses match the rig's export to 0.0 mm;
  - the tape's rig beats match the plan's tape to 0.000 beats;
  - the overlays sit on their marks to within 1 frame, except "SUGAR on 3" (4 frames late, the kit's rule; A4);
  - no hinted motif is captioned.
- **One finding cost a re-render.** A class solve that ends anywhere but the accepted span's end settles the footwork
  differently: up to 17.7 cm off the accepted joints in S3.2b, 4.3 cm in S2.8, 3.3 cm in S4.6, and a few mm in three
  more shots. The solve now always runs the exact accepted span. The 11 affected or unchecked shots were re-rendered
  (896 frames, 2818 s), and their first records are archived in `archive/m5_animatic_superseded/`.


## What I built

The pipeline is in four new files plus one config. Slices 2–4 run on it unchanged once their shots are added to
`config/m5_animatic.json` `slices`, and their span windows to `spans`.

- **`config/m5_animatic.json`** holds the rest of the settings:
  - the rig pin;
  - size, fps, samples, the look, the focus rule;
  - the span windows, the crowd's groups and the cull margin;
  - the slices;
  - S1.1's door;
  - the placeholders, the camera override and chorus 1's tape;
  - the edit's settings.
- **`blender/m5_animatic.py`** sets up and renders one shot in Blender:
  - **The rig pinned.** `dance.py` and `dance_steps.py` are imported from the accepted commit's copy
    (`scratch/m5_animatic/pinroot`, made by `animatic.py pin` from 955e3e9). Round 32's edits to the working copies
    can't reach the animatic, and the footwork caches are the committed round's. `M5_PIN=scratch` in
    `blender/m5_crowd.py` is the precedent.
  - **`--what poses`** solves the crowd's poses over one span window. It runs `blender/m5_crowd_poses.py`'s `run`,
    the rig's own crowd solve, read-only.
    - The windows are the class's accepted spans: intro 0–16, verse1, rotation1, chorus1 and chorus1_tail.
    - So the poses match `renders/m5/crowd_solved/<span>` to the bit. All four exported spans come out at
      **0.0 mm** over every frame, 8 groups each.
    - The intro window (beats 0–16, frames 7–321) has no export to compare against. Round 32 is exporting the crowd's
      first counts.
  - **`--what shot`** builds one shot:
    - **The hall** for the year, lit, with the scale people swapped as M5 casts them (`m5_cast.json`
      `scale_people`). The look is the camera-real one (`m4_look.json` crowd.probe_c.look):
      - the fill down and the practicals up;
      - the year's exposure + 0.3, and bloom;
      - haze 0.012 in the wides and the year's 0.004 elsewhere;
      - motion blur at shutter 0.5;
      - depth of field at f/2.8, focused per frame on the main couple's follow (on Lead 2 in S3.2a, on the aim point
        where no dancer is the subject).
    - **The class**, solved from its accepted span's start past the shot (`dance.add_dancers`, cached footwork), as
      `m4_shots.py` does:
      - dressed by `m4_stage.stage_cast` (`m5_cast.json`);
      - the plan's hidden class dancers left out;
      - before frame 322 the class holds its start pose.
      - Checked against `renders/m3/dance/<span>/joints.npz` over every frame of the shot: **0.0 m in all 27 shots**.
      - The solve runs the accepted span exactly, start and end (see the summary's finding). The intro shots hold
        verse 1's first frame.
    - **The crowd**, dressed on the solved motion with `m5_crowd_dress.py`'s solve rigs, its "lbs" and "retarget"
      dressing and its per-frame retarget (S1.2's test method):
      - the cast is `m5_crowd_cast.json`;
      - the plan's hidden and cleared crowd dancers are left out;
      - dancers whose keypoints never enter the frame (grown 12% each side) are culled, for speed;
      - the outfits' tint cycle is advanced over every crowd dancer in name order, culled ones included, so each
        dancer wears the same colours in every shot.
    - **The 2015 perimeter** (decisions 91 K11), placed as A2's (`m4_crowd.perimeter`, its own seed stream):
      - figs 2, 8, 23 and 43 are already out of the pool;
      - the floor copies' places are taken from one fixed frame (verse 1's first), so the same people sit on the same
        spots in every shot. That's 33 people in every 2015 shot.
    - **The camera** from `camera.npz`, matrix for matrix, with its lens and sensor. The scene's time per frame comes
      from its `rig_frames`, which carry chorus 1's tape (below).
    - **Paper shots** (S1.3, S2.6) render from their stand-in cameras and are marked PLACEHOLDER in frame.
    - **S4.7** uses decisions 93 C29's 262.5 mm raised camera (`renders/m5/cameras/_whisper/chosen.json`) through a
      config `camera_override`. S4.7b keeps the third pass's 169 mm static, marked as a placeholder camera.
    - **Output:** `renders/m5/animatic/<shot>/frames/<song frame>.png`. A frame repeated in the tape's pause is
      rendered once and copied. `<shot>/shot.json` records the shot's facts and checks:
      - the time map, and the camera against the plan at three frames;
      - who is dressed, hidden, cleared and culled;
      - the figures in the scene, and the dark-skinned dancers whose heads are in frame;
      - the class's solve against the accepted joints, the poses against the export;
      - the timings and any GPU waits.
    - **Before rendering** it waits while any other project's Blender is on the GPU (`nvidia-smi`). My own shot
      processes register their pids so they don't wait on each other.
- **`scripts/m5/animatic.py`** is the driver. Its commands:
  - `pin`;
  - `poses` and `render`: queues of Blender jobs, capped by `--procs`, by any of the pipeline's Blender processes
    already running, and by `logs/procs.txt` while it runs;
  - `tracks`, `overlays`, `edit`, `sheet` and `check`.
- **`remotion/src/animatic/`** (index.ts, Root.tsx) and **`remotion/animatic_render.mjs`** make the slice's overlay
  layer. It's one transparent composition in song time, with every overlay of the cut list's overlay column through
  the M3 kit's components, rendered as a ProRes 4444 at 960×540 (scale 0.5). The kit's own entry and Root are
  unchanged. Two new pieces belong to chorus 1's tape: `TapeArrow` and `PauseGlyph`.

### The overlays, from the real cameras

- **S2.2's REC dot** follows the Follow's head (the mean of nose, eyes and ears in `renders/m3/dance/verse1`), projected
  through S2.2's own camera, every frame (`remotion/public/data/animatic/rec_S2.2.json`). It replaces M3's made-up
  path.
- **S1.2's slot line** is her lane end to end on the floor (`config/world.json` class_line), projected through S1.2's
  own camera (`slot_S1.2.json`). It replaces M3's made-up move.
- **The other overlays** are the kit's, at the kit's cues:
  - the opening card;
  - the year stamp on every shot from S1.2 (decisions 9);
  - REC in S1.4;
  - "71 / 100";
  - ROTATE;
  - the counts;
  - the banner.
- **The overlays are placed by song time** (shot_times' starts). S3.1/S3.2's edit cut at 58.25 moves the picture only.
  ROTATE (from 1089, held 54 frames) is off before the new cut at 1163.

### Chorus 1's tape (decisions 76)

- **The picture of S4.1–S4.3** is rendered at the rig frame `camera.npz` `rig_frames` maps each song frame to, which
  is `sequence_plan.rig_beat`:
  - S4.1 plays to rig 1472.25 (beat 73.8) and freezes from song frame 1473 to the cut (43 frames);
  - S4.2 resumes on that frame at 0.55× (rig 1472.25 → 1515.71);
  - S4.3 runs at speed, four beats behind (rig 1516.41 → 1595.08);
  - S4.4's cut rejoins true time.
  - Fractional rig frames are rendered at Blender subframes.
- **The pause freezes the whole frame, the camera too.** The plan's S4.1 camera keeps tracking 2.9 mm a frame through
  the pause, but a paused tape stops the camera's move as well. The frozen frame is rendered once.
- **The VHS look** is applied in the edit, consumer-tape style, with no brand marks or logos:
  - two bands of tracking noise drifting slowly down the frozen frame;
  - a gentle line wobble, chroma bleed, and the head-switching roll in the bottom lines;
  - fine noise.
  The draws come from the new `m5_animatic` seed stream. S4.2's first 6 frames carry a fading settle.
- **The pause glyph** (two bars, the camcorder's on-screen white with REC's outline, top left) is on from the first
  frozen frame. It's my addition.
- **The arrow** draws on at the sung "reel" (song frame 1477) over 24 frames and holds to the cut.
  - It's a curve from her sternum through the joined hands (both hands joined, wrists 13.5 and 13.6 cm apart) toward
    Lead 2's chest, projected through the frozen camera from the frozen frame's joints.
  - It's in the slot's mint with the kit's dark halo, its head at him.

## Commands

```
.venv/bin/python -I scripts/m5/animatic.py pin
.venv/bin/python -I scripts/m5/animatic.py poses --windows verse1,rotation1,chorus1,chorus1_tail,intro --procs 3
blender -b --factory-startup -t 4 --python blender/m5_animatic.py -- --what shot --shot S2.2 --test          # test frame
blender -b --factory-startup -t 4 --python blender/m5_animatic.py -- --what shot --shot S2.2 --frames 521-532 # timing
.venv/bin/python -I scripts/m5/animatic.py render --procs 2 --threads 6 --shots <the slice's shots, S4.7 and S4.7b last>
.venv/bin/python -I scripts/m5/animatic.py tracks
.venv/bin/python -I scripts/m5/animatic.py overlays
.venv/bin/python -I scripts/m5/animatic.py edit            # (edit --shots a,b: per-shot mp4s only; edit --mux-only: the slice only)
blender -b --factory-startup -t 4 --python blender/m5_animatic.py -- --what classcheck --window rotation1
.venv/bin/python -I scripts/m5/animatic.py sheet
.venv/bin/python -I scripts/m5/animatic.py check
bash scripts/manifest.sh
```

Outputs:
- `renders/m5/animatic/<shot>/frames/`, `frames_edit/` (git-ignored, out of the manifest by the frames rule),
  `<shot>.mp4`, `shot.json`;
- `renders/m5/animatic/poses/`;
- `renders/m5/animatic/overlays/slice1.json` and `slice1_overlay.mov`;
- `renders/m5/animatic/m5_animatic_slice1.mp4`;
- `renders/m5/animatic/checks_slice1.json` and `.md`;
- `review/m5_animatic_slice1.jpg`;
- `remotion/public/data/animatic/*.json`;
- logs in `renders/m5/animatic/logs/`.

## Seconds per frame

- **The test frame** (S2.2, frame 570, alone on the GPU, 12 samples) took 5.98 s. The first frame of a process
  includes Eevee's shader compile. Twelve frames from 521 took **2.55 s a frame steady** (6.18 s for the first), and the
  shot's set-up took about 75 s.
- **12 samples** read cleanly at 540p with motion blur and depth of field, so I kept them. Most of each frame's time
  goes to evaluating about 60–130 dressed, deformed people and the motion blur's time steps, not to sampling.
- **In the queue** (2–3 shot processes at once, sharing the GPU and the CPU with rig round 32), means ran from 1.42 s a
  frame (S4.7b, a close with 13 crowd dancers dressed) to 4.78 s (S1.1, a wide with 112).

| Shot | Framing | Frames rendered | Mean s/frame | Median s/frame | Render s | Setup s | GPU wait s | Crowd dressed / culled |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S1.1 | wide | 60 + 0 copied | 4.78 | 4.74 | 286.9 | 142 | 0 | 112 / 2 |
| S1.2 | wide | 79 + 0 copied | 4.21 | 4.27 | 332.9 | 143 | 0 | 88 / 26 |
| S1.3 | medium | 79 + 0 copied | 1.56 | 1.55 | 123.3 | 105 | 0 | 1 / 113 |
| S1.4 | medium | 79 + 0 copied | 4.08 | 3.93 | 322.3 | 146 | 0 | 107 / 7 |
| S2.1 | medium | 120 + 0 copied | 2.35 | 2.3 | 282.6 | 127 | 0 | 34 / 78 |
| S2.2 | medium | 99 + 0 copied | 2.49 | 2.39 | 246.1 | 144 | 0 | 45 / 69 |
| S2.3 | close | 80 + 0 copied | 2.39 | 2.32 | 191.1 | 131 | 0 | 43 / 61 |
| S2.4 | wide | 80 + 0 copied | 2.64 | 2.57 | 210.8 | 138 | 0 | 48 / 66 |
| S2.5 | close | 99 + 0 copied | 1.57 | 1.55 | 155.2 | 137 | 60 | 12 / 96 |
| S2.6 | insert | 60 + 0 copied | 1.74 | 1.69 | 104.6 | 126 | 0 | 0 / 114 |
| S2.7 | medium | 80 + 0 copied | 2.25 | 2.23 | 179.9 | 133 | 0 | 36 / 78 |
| S2.8 | medium | 59 + 0 copied | 2.7 | 2.63 | 159.4 | 128 | 0 | 33 / 81 |
| S3.1 | wide | 85 + 0 copied | 3.83 | 3.79 | 325.5 | 96 | 45 | 108 / 6 |
| S3.2 | insert | 134 + 0 copied | 2.06 | 2.01 | 276.7 | 88 | 45 | 26 / 88 |
| S3.2a | medium | 80 + 0 copied | 2.74 | 2.7 | 219.3 | 95 | 0 | 47 / 67 |
| S3.2b | wide | 59 + 0 copied | 4.65 | 4.62 | 274.1 | 105 | 0 | 97 / 17 |
| S4.1 | wide | 38 + 42 copied | 2.55 | 2.46 | 96.8 | 74 | 165 | 40 / 73 |
| S4.2 | insert | 80 + 0 copied | 1.86 | 1.84 | 149.2 | 69 | 60 | 15 / 97 |
| S4.3 | insert | 80 + 0 copied | 1.89 | 1.85 | 150.9 | 78 | 30 | 17 / 97 |
| S4.4 | wide | 80 + 0 copied | 2.38 | 2.32 | 190.6 | 111 | 0 | 40 / 74 |
| S4.5 | medium | 80 + 0 copied | 2.67 | 2.65 | 213.4 | 116 | 60 | 25 / 83 |
| S4.6 | medium | 80 + 0 copied | 2.29 | 2.23 | 182.8 | 101 | 0 | 22 / 88 |
| S4.6a | wide | 100 + 0 copied | 3.57 | 3.5 | 356.7 | 109 | 60 | 56 / 58 |
| S4.7 | close | 60 + 0 copied | 1.89 | 1.88 | 113.7 | 95 | 0 | 15 / 99 |
| S4.7a | wide | 121 + 0 copied | 3.76 | 3.83 | 455.5 | 120 | 0 | 74 / 40 |
| S4.7b | close | 120 + 0 copied | 1.42 | 1.4 | 170.9 | 84 | 0 | 13 / 101 |
| S4.7c | wide | 80 + 0 copied | 3.22 | 3.21 | 257.8 | 113 | 0 | 72 / 42 |

- **Totals for the final slice:**
  - 2251 frames rendered and 42 copied (the pause), plus S1.1's 104 black frames made in the edit;
  - **6029 s of rendering, a mean of 2.63 s per output frame**;
  - 3055 s of set-up, summed over shots.
- **Superseded first renders** of the 11 re-rendered shots took 896 frames and 2818 s.
- **The crowd's poses** were 40 jobs, 20–67 s each, 3 at a time, about 11 minutes.
- **The overlay layer** (Remotion, CPU) took 44 s. The edit took about 3 minutes.
- **Wall clock:** the queue ran from 11:51 to 13:20 (89 minutes, re-renders included), and the whole step from 11:27 to
  about 13:35.


## The checks

Per shot (`renders/m5/animatic/checks_slice1.json` and `.md`; `scripts/m5/animatic.py check`):

| Shot | Frames | Camera vs plan | Hidden and cleared absent | Follow | Banned figs | Dark-skinned in view | Tape | s/frame |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S1.1 | 0-163 (60 rendered, 0 copied) | ok (3 frames, max dev 9.536743128535363e-08) | ok (0 class + 0 crowd hidden, 0 cleared) | ok fig 17 | ok (69 figures) | ok {'104': 59, '134': 60, '163': 59} |  | 4.78 |
| S1.2 | 164-242 (79 rendered, 0 copied) | ok (3 frames, max dev 3.8146972691777137e-07) | ok (0 class + 0 crowd hidden, 0 cleared) | ok fig 17 | ok (69 figures) | ok {'164': 46, '203': 46, '242': 46} |  | 4.21 |
| S1.3 | 243-321 (79 rendered, 0 copied) | ok (3 frames, max dev 3.166496753692627e-07) | ok (0 class + 0 crowd hidden, 0 cleared) | ok fig 17 | ok (41 figures) | paper: to check when the rig covers it |  | 1.56 |
| S1.4 | 322-400 (79 rendered, 0 copied) | ok (3 frames, max dev 3.8146972691777137e-07) | ok (0 class + 0 crowd hidden, 0 cleared) | ok fig 17 | ok (69 figures) | ok {'322': 57, '361': 57, '400': 57} |  | 4.08 |
| S2.1 | 401-520 (120 rendered, 0 copied) | ok (3 frames, max dev 7.672191704166664e-08) | ok (2 class + 2 crowd hidden, 2 cleared) | ok fig 17 | ok (60 figures) | ok {'401': 15, '461': 15, '520': 15} |  | 2.35 |
| S2.2 | 521-619 (99 rendered, 0 copied) | ok (3 frames, max dev 1.9421455496604345e-07) | ok (2 class + 0 crowd hidden, 0 cleared) | ok fig 17 | ok (62 figures) | ok {'521': 22, '570': 20, '619': 21} |  | 2.49 |
| S2.3 | 620-699 (80 rendered, 0 copied) | ok (3 frames, max dev 9.326668326536947e-08) | ok (4 class + 10 crowd hidden, 10 cleared) | ok fig 17 | ok (58 figures) | ok {'620': 2, '660': 3, '699': 1} |  | 2.39 |
| S2.4 | 700-779 (80 rendered, 0 copied) | ok (3 frames, max dev 8.436248311038952e-09) | ok (0 class + 0 crowd hidden, 0 cleared) | ok fig 17 | ok (65 figures) | ok {'700': 11, '740': 11, '779': 13} |  | 2.64 |
| S2.5 | 780-878 (99 rendered, 0 copied) | ok (3 frames, max dev 8.481207169896976e-08) | ok (2 class + 6 crowd hidden, 6 cleared) | ok fig 17 | ok (47 figures) | ok {'780': 6, '829': 6, '878': 8} |  | 1.57 |
| S2.6 | 879-938 (60 rendered, 0 copied) | ok (3 frames, max dev 2.086162567138672e-07) | ok (0 class + 0 crowd hidden, 0 cleared) | ok fig 17 | ok (41 figures) | paper: exempt: no dancer in frame: her hand on the glass |  | 1.74 |
| S2.7 | 939-1018 (80 rendered, 0 copied) | ok (3 frames, max dev 1.0499326447144242e-07) | ok (2 class + 0 crowd hidden, 0 cleared) | ok fig 17 | ok (58 figures) | ok {'939': 17, '979': 15, '1018': 15} |  | 2.25 |
| S2.8 | 1019-1077 (59 rendered, 0 copied) | ok (3 frames, max dev 8.380647620320758e-08) | ok (2 class + 0 crowd hidden, 0 cleared) | ok fig 17 | ok (58 figures) | ok {'1019': 17, '1048': 17, '1077': 17} |  | 2.7 |
| S3.1 | 1078-1162 (85 rendered, 0 copied) | ok (3 frames, max dev 1.9073486257070726e-07) | ok (0 class + 0 crowd hidden, 0 cleared) | ok fig 17 | ok (69 figures) | ok {'1078': 54, '1120': 56, '1162': 54} |  | 3.83 |
| S3.2 | 1163-1296 (134 rendered, 0 copied) | ok (3 frames, max dev 1.6958955040280443e-07) | ok (2 class + 0 crowd hidden, 0 cleared) | ok fig 17 | ok (56 figures) | ok {'1163': 13, '1230': 12, '1296': 13} |  | 2.06 |
| S3.2a | 1297-1376 (80 rendered, 0 copied) | ok (3 frames, max dev 1.754760745598105e-07) | ok (0 class + 0 crowd hidden, 0 cleared) | ok fig 17 | ok (65 figures) | ok {'1297': 16, '1337': 20, '1376': 18} |  | 2.74 |
| S3.2b | 1377-1435 (59 rendered, 0 copied) | ok (3 frames, max dev 3.662109371305178e-07) | ok (0 class + 0 crowd hidden, 0 cleared) | ok fig 17 | ok (69 figures) | ok {'1377': 55, '1406': 54, '1435': 53} |  | 4.65 |
| S4.1 | 1436-1515 (38 rendered, 42 copied) | ok (1 frames, max dev 1.7270393692925268e-07) | ok (4 class + 1 crowd hidden, 0 cleared) | ok fig 17 | ok (56 figures) | ok {'1436': 16} | max 0.000 beats off the plan's tape | 2.55 |
| S4.2 | 1516-1595 (80 rendered, 0 copied) | ok (3 frames, max dev 2.3060402654095924e-07) | ok (2 class + 2 crowd hidden, 2 cleared) | ok fig 17 | ok (49 figures) | ok {'1516': 6, '1556': 5, '1595': 6} | max 0.000 beats off the plan's tape | 1.86 |
| S4.3 | 1596-1675 (80 rendered, 0 copied) | ok (3 frames, max dev 1.8307620329449659e-07) | ok (2 class + 0 crowd hidden, 0 cleared) | ok fig 17 | ok (50 figures) | ok {'1596': 1, '1636': 1, '1675': 1} | max 0.000 beats off the plan's tape | 1.89 |
| S4.4 | 1676-1755 (80 rendered, 0 copied) | ok (3 frames, max dev 1.3440939361508697e-08) | ok (0 class + 0 crowd hidden, 0 cleared) | ok fig 17 | ok (62 figures) | ok {'1676': 11, '1716': 10, '1755': 11} |  | 2.38 |
| S4.5 | 1756-1835 (80 rendered, 0 copied) | ok (3 frames, max dev 3.2125225125131246e-07) | ok (0 class + 6 crowd hidden, 0 cleared) | ok fig 17 | ok (59 figures) | ok {'1756': 9, '1796': 9, '1835': 9} |  | 2.67 |
| S4.6 | 1836-1915 (80 rendered, 0 copied) | ok (3 frames, max dev 1.168421447372836e-07) | ok (2 class + 4 crowd hidden, 0 cleared) | ok fig 17 | ok (53 figures) | ok {'1836': 13, '1876': 12, '1915': 11} |  | 2.29 |
| S4.6a | 1916-2015 (100 rendered, 0 copied) | ok (3 frames, max dev 2.514294187294652e-07) | ok (0 class + 0 crowd hidden, 0 cleared) | ok fig 17 | ok (66 figures) | ok {'1916': 16, '1966': 17, '2015': 17} |  | 3.57 |
| S4.7 | 2016-2075 (60 rendered, 0 copied) | ok (3 frames, max dev 5.21540641784668e-08) | ok (2 class + 0 crowd hidden, 0 cleared) | ok fig 17 | ok (48 figures) | ok {'2016': 3, '2046': 1, '2075': 1} |  | 1.89 |
| S4.7a | 2076-2196 (121 rendered, 0 copied) | ok (3 frames, max dev 1.9073486345888568e-07) | ok (0 class + 0 crowd hidden, 0 cleared) | ok fig 17 | ok (67 figures) | ok {'2076': 30, '2136': 30, '2196': 30} |  | 3.76 |
| S4.7b | 2197-2316 (120 rendered, 0 copied) | ok (3 frames, max dev 1.7050276035490697e-07) | ok (4 class + 0 crowd hidden, 0 cleared) | ok fig 17 | ok (45 figures) | ok {'2197': 6, '2257': 7, '2316': 6} |  | 1.42 |
| S4.7c | 2317-2396 (80 rendered, 0 copied) | ok (3 frames, max dev 1.228133826580713e-07) | ok (0 class + 0 crowd hidden, 0 cleared) | ok fig 17 | ok (68 figures) | ok {'2317': 37, '2357': 37, '2396': 37} |  | 3.22 |

- **Camera vs plan** is the rendered camera's matrix against `camera.npz` at the shot's first, middle and last frames
  (paper shots and S4.7: against their stand-in), and the lens against the plan's. The deviation is float rounding.
  - S4.1 was rendered before its paused frames were added to the check, so only its first frame is listed. Its paused
    frames are by construction the camera at 1473, frozen.
- **Hidden and cleared absent:** the plan's hidden class dancers are hidden, and no hidden or cleared crowd dancer is
  dressed. S4.7's hidden list is its override's (follow1, lead1).
- **Banned figures** are scanned across everything in the scene: the class (figure or donor), the dressed crowd by the
  cast, the perimeter, and the hall's people instances. The figure counts include the library people linked for the
  dressing.
- **Dark-skinned in view** is the number of dark-skinned dancers whose heads fall inside the frame, by the cast's skin
  and `m5_cast.json`'s. There's no occlusion test; the plan's rule 2 shares are the occlusion-aware measure.
- **The class's solve against the accepted joints** (`class_vs_accepted_joints`, every frame of each shot): 0.0 m in
  all 27. rotation1 was also checked over its whole window: 358 frames, 0.0 m
  (`renders/m5/animatic/classcheck_rotation1.json`).
- **The crowd's poses against the rig's export,** every group and every frame of verse1, rotation1, chorus1 and
  chorus1_tail: 0.0 mm. The intro window (frames 7–321) has no export yet.
- **The crowd's colours:** 114 dancers, the same tints in every shot, no clashes.
- **The perimeter:** the same 33 people on the same spots in all 27 shots.

The overlays against the beat grid and the sung words. "Off" is the overlay's frame minus the word's or the mark's
(the M2 marks, `timing/shot_times.json`):

| Overlay | Song frame | Beat | On | Off (frames) |
| --- | --- | --- | --- | --- |
| OpeningCard  (S1.1) | 0 | -0.36 | S1.1's cut | 0 |
| YearStamp 2015 (S1.2) | 164 | 8.01 | S1.2's cut | 0 |
| SlotLine  (S1.2) | 164 | 8.01 | S1.2's cut | 0 |
| Rec  (S1.4) | 322 | 16.01 | S1.4's cut | 0 |
| Rec (S2.2) | 544 | 27.17 | mark 'REC dot tracks her' at 18.127 s (f544) | 0 |
| Stat 71 / 100 (S2.4) | 700 | 35.0 | mark ''71 / 100'' at 23.334 s (f700) | 0 |
| Rotate (S3.1) | 1089 | 54.53 | mark 'ROTATE' at 36.317 s (f1090) | -1 |
| 1 (S4.1) | 1436 | 71.98 | 'One,' at 47.838 s (f1435) | 1 |
| 2 (S4.1) | 1456 | 72.99 | 'two,' at 48.524 s (f1456) | 0 |
| SUGAR on 3 (S4.2) | 1516 | 76.0 | 'Sugar' at 50.399 s (f1512) | 4 |
| PUSH on 4 (S4.2) | 1556 | 78.0 | 'push' at 51.870 s (f1556) | 0 |
| 5 (S4.3) | 1596 | 80.02 | 'Five' at 53.180 s (f1595) | 1 |
| 5& (S4.3) | 1609 | 80.67 | 'and' at 53.623 s (f1609) | 0 |
| 5&6 (S4.3) | 1614 | 80.92 | 'six,' at 53.804 s (f1614) | 0 |
| pause glyph (S4.1) | 1473 | 73.84 | the pause's first frozen frame (beat 73.8) | 0.75 |
| arrow (S4.1) | 1477 | 74.04 | 'reel' at 49.230 s (f1477) | 0 |
| Banner (S4.6) | 1836 | 92.02 | mark ''1 new dance request'' at 61.188 s (f1836) | 0 |

The count cards through the tape: the rig's beat on screen when each counted word is sung, and the danced count
(beat 72 is count 1):

| Card | Word | Song frame | Rig beat shown | Danced count |
| --- | --- | --- | --- | --- |
| 1 | One, | 1435 (S3.2b) | 71.93 | 8.93 |
| 2 | two, | 1456 (S4.1) | 72.99 | 1.99 |
| SUGAR on 3 | Sugar | 1512 (S4.1) | 73.8 | 2.8 |
| PUSH on 4 | push | 1556 (S4.2) | 74.9 | 3.9 |
| 5 | Five | 1595 (S4.2) | 75.98 | 4.98 |
| 5& | and | 1609 (S4.3) | 76.67 | 5.67 |
| 5&6 | six, | 1614 (S4.3) | 76.92 | 5.92 |

- **Nothing hinted is captioned.** The overlay texts are:
  - 1, 2, SUGAR on 3, PUSH on 4, 5, 5&, 5&6;
  - 71 / 100, ROTATE, 1 new dance request;
  - REC and the year 2015;
  - "Every glitch here is intended" with the repo link.
  None names a motif (camcorder, clock, coat, ring, note, window, red light and the rest). The burn-in labels are
  working text (A6).
- **REC** appears where the cut list puts it, in S1.4 and S2.2. In S2.2 it tracks her head, every frame on screen
  (99 of 99).


## What doesn't work yet

- **Three shots are stand-ins, marked in frame and on the sheet:**
  - **S1.3** (the Follow hangs her coat) is the paper shot's stand-in camera at the coat rack. The Follow is moved there
    in her held start pose, facing the rack. Round 32's door scene replaces it.
  - **S2.6** (her fingertips on the fogged glass) is the stand-in camera at the street window, with no hand. An acting
    insert replaces it.
  - **S4.7 and S4.7b** have the cameras decisions 93 names for the animatic:
    - S4.7 the 262.5 mm raised static;
    - S4.7b the third pass's 169 mm static.
    Both are before round 33's lean, so neither shows lips at her ear yet.
- **The perimeter people wear the library's own colours.** They're collection instances, so K11's trouser cycle isn't
  applied (A5).
- **The dark-skinned check counts heads inside the frame, with no occlusion test.** The camera plan's rule 2 shares are
  the occlusion-aware measure; the animatic confirms that the dancers it names are in the scene and in frame.
- **The camera check compares the rendered camera with `camera.npz` matrix for matrix** (by construction, 1e-7). The
  real evidence that the frames are the plan's is elsewhere:
  - the class's solve matches the accepted joints to 0.0 m;
  - the crowd's poses match the rig's export to 0.0 mm;
  - the hidden and cleared people are absent;
  - the REC dot and the slot line, projected from the same cameras, land on her head and her lane.
- **Depth of field follows the Follow's head** in the inserts too. S4.2's hands and S4.3's feet are near enough to her
  plane to read, but a per-track focus (hands, feet) would be better.
- **The camera plan's own fails show:**
  - S2.3 sees her from behind;
  - S2.5's whisper is two heads 47 cm apart;
  - in S3.1 she's in view a third of the shot.
  These are for the gate (A7, A9).


## The machine

- **GPU** (RTX 5090): each of my Eevee shots used 4.7–6.3 GB. Before every shot's render, `nvidia-smi` was checked for
  any other Blender.
  - The shots waited 525 s in all (final records) for other Blender renders on the GPU: rig round 32's review renders
    (`dance_scenes.py` door and box, pids 2068700 and 2073318) and a few short ones (stills).
  - None of my renders ran alongside another project's Blender render. Two of mine shared the GPU at a time, three
    from 12:19.
- **CPU:** round 32's solves and plan builds (up to 6 `m3_dance_plan.py` and 2 `dance.py` at once) took the load to 11–22
  on 24 threads. My shots ran at `-t 4`, then `-t 6`; the pose jobs at `-t 2`.
- **RAM** (38 GB): a shot process takes 7–9.5 GB (the wides most).
  - I ran 3 shot processes, then dropped to 2 at 11:52, when three of mine held 24.5 GB and round 32's solves were
    starting. I went back to 3 at 12:19, when RAM allowed.
  - At the lowest, 9 GB was available, and system swap went from 9.3 to about 10.3 GB used.
  - The queue reads a cap from `renders/m5/animatic/logs/procs.txt` and counts every Blender of the pipeline already
    running.
- **Processes:** at most 3 Blender processes of mine, with one lapse.
  - At 11:49:39 I started the render queue while 3 pose jobs were still running: 6 at once for about 1 minute.
  - I killed the 3 shot processes during their set-up and chained the queue after the poses.
- **Disk:** 81 GB free at the start, 76 GB at the end. `renders/m5/animatic` is 2.9 GB (frames, edit frames, mp4s,
  poses); `archive/m5_animatic_superseded` is 4.3 MB.
- **Manifest:** `bash scripts/manifest.sh` gives 71275 files, 221 of them under `renders/m5/animatic`.
  - The frame folders are out by the frames rule.
  - `renders/m5/animatic/overlays/` is out too, by the overlay rule; `animatic.py overlays` regenerates it.
- **The rig's working copies** (`blender/dance.py`, `config/dance.json`, `dance_steps.py`, `config/box_rig.json`,
  `scenes_rig.json`, `whispers_rig.json`) were round 32/33's in progress, and the animatic never imported them: the pin
  is 955e3e9's. HEAD moved to 561c066 meanwhile (camera plan and brief only; the rig files are unchanged since
  96f411b).


## For ai_changes

Nothing was generated: no model was run, no prompt, no seed drawn for a model. Every frame is a Blender render of the
accepted rig, the solved crowd and the hall. Every overlay is the M3 Remotion kit's, plus the two tape pieces drawn in
code.

The only random draws are the tape's VHS noise, from the new seed stream `m5_animatic` (3301) in `config/seeds.json`.
The perimeter keeps `m4_crowd`'s stream.

## Proposals

1. **Take the pipeline as stage 3's.** Slices 2–4 run on it once their shots and span windows are in the config.
   - Slice 2 (verse 2 to chorus 2) needs:
     - the 2019–2025 crowd windows (verse2, rotation2, chorus2), the same pose command;
     - round 32's door scene (S5.2–S5.7) and the third dancer (S5.1), when they land.
   - Slice 3 (verse 3 to the breakdown) needs the clone floor. The clones are one solve placed 63 times
     (`dance_clones.py`), not crowd groups, so `--what poses` needs a clone path before S8.1. That's the one new
     piece I see.
2. **The tape as built:**
   - the whole frame frozen, the camera too;
   - the VHS bands, wobble and roll;
   - the pause glyph;
   - the arrow in mint, from her through the joined hands toward him, drawn on at "reel".
3. **S1.1's door:** black under the card to frame 104, then the door opens to the plan's 0.7 at the cut, with the
   instructor's "five" at 161.
4. **The REC dot and the slot line from the real cameras** (the M3 kit's demo tracks retired for these two shots). The
   same `tracks` command does S8.2's slot line in slice 3.
5. **The placeholders stay marked until their sources land:**
   - S1.3: round 32's door scene;
   - S2.6: an acting insert of her hand on the glass;
   - S4.7: the camera plan's `--whisper` re-run after round 33's lean (decisions 93);
   - S4.7b: the same.
   Each is one command to re-render (`render --shots S4.7`, then `edit` and `check`).
6. **Samples at 12.** The frames read cleanly at 540p with motion blur and depth of field. Most of each frame's time
   goes to evaluating the dressed people, not to sampling.


## Open questions

- **A1.** The pause freezes the camera with the picture. The plan's S4.1 camera keeps tracking about 2.9 mm a frame
  through the pause. Keep it frozen (my reading of "a tape paused")?
- **A2.** The pause glyph (two bars, top left, in the camcorder's own face) is my addition. The human asked for a VHS
  pause effect; the noise does that without the glyph. Keep it, or drop it?
- **A3.** "An arrow from the lead's perspective" is read as the lead's pull: drawn from her toward him, along the joined
  hands, over the frozen frame. Is that it? Or did the human mean a view from his side (a camera behind Lead 2)?
- **A4.** "SUGAR on 3" isn't quite true through the tape. The sung "Sugar" (frame 1512) falls in S4.1's pause, which
  holds rig beat 73.8: the danced count is 2.8. Play resumes at S4.2's cut (1516) on that same frame, so her 3 (beat
  74) shows at about 1523, 11 frames after the word. The card itself comes on at the cut, 4 frames after the word,
  because the kit puts a word sung just before a cut on the shot's first frame. The other six cards land within 0.1
  beats (2 on 1.99, push on 3.9, Five on 4.98, and on 5.67, six on 5.92). Should the plan's tape pause and resume on
  74.0 (`tape.segments` rig 74.0), so 3 is on the word?
- **A5.** The perimeter wears the library's own colours. These are A2's collection instances, which can't be re-tinted
  per person without making them real objects, and they have none of the hue-turned pastel trousers K8 took out.
  Accept them as made for the 2015 wides? Or make them real and give them the crowd's trouser cycle (every 2015 shot
  re-rendered)?
- **A6.** The burn-in (shot, beats, year at the top; PLACEHOLDER lines) is the animatic's working text. Keep it on the
  gate's copy?
- **A7.** S2.5's whisper reads as two heads apart (his nose about 47 cm from her ear in the accepted span). Decisions 93
  asks the human whether it gets round 33's lean. The animatic is where they can judge it.
- **A8.** S2.6's stand-in camera doesn't frame the apartment window across the street (the plan's stand-in check says
  so too: landmarks false). The lit window in frame is another flat's. The acting insert's camera needs the dark, empty
  window in frame. Should that go into the camera plan's S2.6 spec now?
- **A9.** The camera plan's own fails are now visible:
  - S2.3's close sees her from behind at the key;
  - S3.1's Follow is in view 35% of the shot;
  - S4.7 and S4.7b, until round 33.
  Should they go back to the camera plan before slice 2, or wait for the gate?

