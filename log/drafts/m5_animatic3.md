# M5 stage 3, the animatic: slices 2 and 4's pieces built and tested provisionally (draft for the logs)

Agent draft, 2026-11-29, after decisions 103, for the lead to fold into the production log and decisions.
- **Nothing is committed and nothing is generated.**
- **No final render:** these are builds and provisional tests, on the cameras as they stand today (the camera pass in
  progress), at 6 samples, a frame or two each.
  - The frames are in `renders/m5/animatic/<shot>/frames/`, and the records are `shot_provisional.json`. Slices 2 and 4's
    final renders wait for the camera pass and round 34.
- **The rig is pinned to bbcfa32** (round 33). The pin now includes `config/whispers_rig.json`.

## In short

- **All four pieces are built in the animatic's pipeline and tested on their shots.** Each solve is checked against the
  rig's own export, frame by frame.
  - **Exact (0.0 m):**
    - the door scene (her and the third dancer);
    - the third dancer on the floor;
    - the class in verse 2 and rotation 2;
    - solve D's Follow, clone follow and instructor;
    - montage variant D_k0, all five of its dancers.
  - **Two differences come from round 34, in progress, not from the builds.** The rig agent rewrote the exports at 15:06,
    and its round 34 is uncommitted:
    - the class in verse 3 is 1.3 cm off `renders/m3/dance/verse3/joints.npz` (round 34: the whispers' joined hand);
    - solve D's lead1 and clone lead are 0.38 m off `renders/m3/clones_solve_D/joints_solved.npz` (round 34: the reel at
      348, "a half step"). The other three of D's dancers are exact.
    - The committed manifest's hash for `clones_solve_D/joints_solved.npz` (de2dcb…) no longer matches the file on disk
      (12783c…).
- **Final renders run on round 34** once it's committed and pinned, and the checks re-run then.

## What I built (`blender/m5_animatic.py`, `scripts/m5/animatic.py`, `config/m5_animatic.json`)

### 1. The door scene's clock and the third dancer (round 32's `blender/dance_scenes.py`)

- **Config:** `scenes` maps S5.1 to "stranger_floor" and S5.2–S5.7 to "door". `setup_scene` solves each exactly as
  dance_scenes does, into the shot's scene after the class:
  - **The third dancer on the floor (S5.1):**
    - the class's plan rebuilt for her track (`dance_scenes.class_her_track`);
    - his shadow keys (`shadow_keys`, beats 118–136, shown 120–124);
    - a `SceneFloor` with him and the never-shown ghost follow, contacts off, as `solve_stranger`.
    - Against `renders/m3/scenes_solve/stranger_floor.npz`: **0.0 m**.
  - **The door scene (S5.2–S5.7), on its own clock (beats 124–143):**
    - her hands on the props' marks by `dance.HAND_TARGETS = dance_scenes.make_targets("door")`, chained to the box's;
    - the Follow and the third dancer on a `SceneFloor`, with `build_door`, contacts on, as `solve_door`;
    - the class's own Follow hidden in these shots: the scene's is hers, and focus follows her.
    - Against `renders/m3/dance/door/joints.npz`: **0.0 m** for both.
- **The third dancer is half-transparent** (the cut list's S5.1): each of his materials is mixed with transparency at
  0.45 opacity (`scene_look`).
- **The props from `renders/m3/dance/door/door.json`** (`door_props`):
  - **The coat rack** is moved to door.json's rack (+0.35, −0.25 m from the hall's).
  - **The coat** is keyed per frame: on its hook, or at her right palm for the 40 frames she holds it (S5.3–S5.4). Its
    pocket's "…NAL NOTICE" envelope comes with it.
  - **The door** is turned about its hinge so its lever is door.json's handle (x 5.62, on her right as she faces it). The
    hall's door had its handle at the other edge, x 6.4. The door's card is mirrored back so "Cover +$3/mo" reads.
  - **Her phone** is a slab face-down on her left palm, keyed to door.json's palms, shown from its reach to its release
    (frames 2626–2794).
- **Focus** in the inserts S5.3–S5.5 is on her right hand (`focus` "follow:RightHand").

### 2. Partner 4's box (`renders/m3/dance/verse3/box.json`, the open hands of round 33)

- `setup_box`, for every verse 3 shot (`spans.verse3.box`):
  - a cardboard box at box_rig.json's size (0.4 × 0.3 × 0.3 m), keyed per frame to box.json's centre and yaw from the reach
    (frame 4091) to the end of verse 3;
  - the table under it, from box.json's near edge, facing, depth, width and top (0.74 m).
- His hands are the class's own solve with the pinned rig's box hand targets. dance.py reads `config/box_rig.json` from
  the pin.

### 3. Solve D and the montage (`CLONE_RIG=config/clone_rig_D.json`)

- **A window `final`** (beats 304–378.01, frames 6108–7608) of kind clones with `clone_rig`: the shot's process sets
  `CLONE_RIG` before dance_clones is imported. The clone floor's path then solves D exactly as `dance_clones.solve`
  (304 to 365.25, contacts on), with:
  - the main couple placed;
  - the clone couple instanced on every slot;
  - the final freeze from 365;
  - the clone builds dressed by M4's transfer;
  - lane 1's lead (lead1) in his own cast look, as round 31's review renders have him.
- **A montage variant** (`--variant k`) follows `render_D`:
  - D's main couple hidden and lane k's slot left out;
  - the variant's floor solved with `dance_clones.VARIANT = k` (304 to 340.25, contacts on);
  - the Follow and lane k's lead moved by montage.json's offset, lane 1's couple moved as D's main couple;
  - the named dancers in their own looks, the rest in the builds.
  - It renders into `<shot>/variant_k<k>/`.
  - Against `renders/m3/clones_solve_D_k0/joints_solved.npz`: **0.0 m** for all five.
- **The edit's cuts** (`scripts/m5/animatic.py montage_source`, `montage_jobs`):
  - Each frame takes the variant montage.json's cuts give it. Each cut runs from its beat to its b_end; a cut back to D
    is a point.
  - The beat is read at the frame's middle, so a cut on a shot's cut beat starts with the shot, not a frame early.
  - `render` queues, beside each montage shot, a job per variant over just the frames it shows:
    - S11.1: k0 6270–6309, k6 6310–6350;
    - S11.2: k5, then k4;
    - S11.3: k3;
    - S11.6a: k2, then k6.
  - `edit` composes each shot frame by frame from those folders.

### 4. The crowd's 2019–2025 windows

- **Poses:** `spans` verse2 (beats 120–150, groups 0–7), rotation2 (150–168, group 0) and chorus2 (168–200, group 0), by
  `m5_crowd_poses` as before. That's 10 jobs, 40–60 s each, all matching the rig's export where it has one.
  - verse3 (200–223) has no crowd ("the class alone from 200").
- **A crowd dancer now shows only between its start and leave beats** (`renders/m5/crowd_solved/people.json`):
  - S5.1 (120–124): **28 crowd couples + the class's 7 = 35 couples.** The year's jump at 120 has taken the 29 who left.
  - From 124: **the 2025 four** (group 0), to 200.
- **The hall's year:** the roll's "2019-2025" is built as 2025 (`year_hall`), as the camera plan's stills are.

## Provisional tests (6 samples, cameras as they stand today)

| Shot | Frames | Piece | Checks | s/frame (first, then) | Wall s |
| --- | --- | --- | --- | --- | --- |
| S5.1 | 2420–2421 | the third dancer at her shoulder, half-transparent; 35 couples | stranger 0.0; class 0.0; crowd 56 dancers (28 couples) | 7.8, 1.4 | 153 |
| S5.3 | 2565 | the coat off the hook; the envelope | follow3 0.0, stranger 0.0 | 13.0 | 129 |
| S5.5 | 2650 | her hand on the handle; the phone in her left hand | follow3 0.0, stranger 0.0; door mirrored, card reads | 17.9 | 134 |
| S5.6 | 2745 | the third dancer at her ear | follow3 0.0, stranger 0.0 | 16.0 | 132 |
| S6.1 | 3050 | the 2025 four | class 0.0; crowd 8 (4 couples) | 14.0 | 107 |
| S7.3 | 4180–4181 | the box carried; the table | class 0.013 against round 34's on-disk export | 3.2, 1.1 | 137 |
| S11.1 | 6290 | solve D | follow3, clone follow, instructor 0.0; lead1, clone lead 0.38 against round 34's on-disk export | 2.3 | 40 |
| S11.1 k0 | 6290 | montage variant D_k0 | all five 0.0 | 4.6 | 71 |
| S12.3 | 7420 | the final freeze | as S11.1 | 1.7 | 39 |

- **What the frames show:**
  - S5.1: the third dancer reads as a translucent figure at her shoulder.
  - S5.3 and S5.5: the door's card reads "Cover +$3/mo", the green coat hangs on the moved rack with its envelope, and the
    ghost walks beside her to the door.
  - S6.1: the 2025 floor, the class and the four couples.
  - S7.3: Partner 4 walking off toward the door, the box in front of him (from behind), the table behind.
  - S11.1: the clone floor with lead1 in his own look beside the Follow.
  - k0: the Follow with lane 0's lead.
  - S12.3: the frozen couple against the windows.
- **Not judged yet:** S5.6's provisional camera sits behind the doorman's podium, so a dark shape fills the foreground.
  That's for the camera pass; door.json's props now stand where the scene puts them, not where the hall built them.
- **Timing:** door shots take about 130 s wall to set up (the hall, the class, the scene's solve of about 4–20 s, the
  crowd). A first frame costs 7–18 s at 6 samples (shader compile), later frames 1–3 s. Clone floor shots set up in about
  40 s, a variant in 71 s.

## Not done yet

- **S1.3 on round 32's s13 scene** (her hanging the coat at the start): the code takes "s13" like "door", but its
  door.json's coat record is in another form. It's left on the slice 1 placeholder.
- **S11.5, S11.6 and S12.4 are paper.**
- **The bridge (S10) is the M3 kit's vector world**, overlays only.
- **The doorman, the DJ and the corner table's man** are staged people (`not_rig`), not built.
- **Final renders** wait for the camera pass and round 34.

## The machine

- **GPU:** the rig agent's six round 34 review renders (dance_clones renderD, dance_scenes render) were on the GPU at
  15:09. My tests waited for them, as the rule says (S7.3's 15 s).
- **Processes:** at most 3 Blender processes of mine at once.
- **Disk:** about 71 GB free.

## Open

- **A20.** The door scene's props stand where door.json puts them: the rack 0.35 m along and 0.25 m back from the hall's,
  the door turned so its handle is on her right. Keep the hall's props moved for the scene in every shot from S1.3 on
  (the coat "stays there all film"), or move the hall's build once in `config/ballroom.json`?
- **A21.** The third dancer is fig 24, Partner 4's body. At 0.45 opacity he reads as a ghost, but his face is Partner 4's.
  A different figure for him?

## After decisions 103's answers (A20, A21)

### A20: the props moved once, in the hall's config

- **`config/ballroom.json` props, three entries edited in place,** each with a `_moved` note:
  - **door:** pos x 6.0 → 6.02, hinge "west" → "east". Its lever handle is now at x 5.62, door.json's handle, on her right
    as she faces the door.
  - **coat_rack:** (4.55, −15.5) → door.json's rack (4.9, −15.75).
  - **coat:** moved with the rack: (4.9, −15.63, 1.72), 0.12 m toward the hall from the pole, its collar at 1.72 m as
    before.
- **`blender/ballroom.py` honours the hinge side** (15 lines changed):
  - with "east", the hinge stands on the east jamb, the door's geometry is mirrored about it, and the card's plane is
    mirrored back so "Cover +$3/mo" reads;
  - `POINTS["door_handle"]` is the west edge's;
  - `set_door` opens it outward (−Y) either way (`OBJ["door_hinge_sign"]`).
  - The west hinge builds exactly as before.
- **The animatic no longer moves or mirrors anything** (`door_props`). It checks the hall's rack and handle against
  door.json and reports the offsets (`rack_off_m`, `handle_off_m`).
  - The coat stays on its hook as built. In her hand (S5.3–S5.4) it follows her palm's motion from the moment she takes
    it.
- **Re-render with A19 (the camera re-check):** every slice 1 or 3 shot that sees the door or the rack, S1.1 at least.
  - S1.1's door now opens from the other jamb.
  - Slice 1's S1.3 placeholder and S4.5 (the exit sign and the door) see them too.
  - Their old records are archived first.

### A21: the third dancer featureless

- **`featureless`:** fig 24 stays his solve body.
  - His hair, brows, lashes, eyes, teeth and tongue meshes are hidden.
  - Every other mesh (body and clothes) is one neutral matte grey (0.42, 0.42, 0.44; roughness 0.9), mixed with
    transparency at 0.45 opacity.
  - He reads as an anonymous half-transparent figure, with no cast look of his own (config `scene_look`).

### Tested (provisional, 6 samples)

- **S5.1 (frame 2420):** the third dancer is a grey, hairless, half-transparent figure at her shoulder (5 meshes grey, the
  hair, brows and eyes hidden).
- **S5.5 (frame 2650):** the same figure at the door, the card reading "Cover +$3/mo", the coat on the rack in its new
  place.
  - The hall's rack is exactly door.json's (0.0 m).
  - Its handle is 3.6 cm from door.json's (2 cm in y, 3 cm in z: the hall's lever height).
  - The coat is in her hand for 40 frames, the phone from 2626 to 2794.
- **S1.1 (frame 150)**, rendered and the final frame restored after the test: with the door hinged on the east jamb, the
  open leaf (0.7, 70°) now swings toward S1.1's lobby camera on its right and blocks most of the view into the hall.
  The camera was planned with the west hinge (A22).

### Open

- **A22.** S1.1's door now opens from the east jamb, and at the plan's 0.7 the leaf stands in the lobby camera's line to
  the hall. Open it further for S1.1 (about 0.95, flat to the lobby wall)? Or should the camera pass move S1.1's camera
  to the door's west side?

## After decisions 104–106: round 34 pinned, the camera plan's fifth pass, slices 1 and 3 re-checked, slice 2 cut

**In short:**
- **Re-pinned to d8c808d,** on ff643d1's cameras. The S4.7 stand-in is dropped.
- **A19:** 17 of slices 1 and 3's 41 shots re-rendered, for a changed camera file, round 34's whispers, the prelude, or
  the moved props. Both slices are re-cut. The camera file and the rig pin are now in every record and in `check`.
- **A22:** S1.1's door opens to 0.95 on the plan's camera.
- **S1.3 is real** (door_s13: she hangs her coat), and **S1.1–S1.3 are on the rig's prelude** (0.0 m).
- **Slice 2 is cut:** `renders/m5/animatic/m5_animatic_slice2.mp4` (2070 frames, 69.0 s) and
  `review/m5_animatic_slice2.jpg`, 28 shots. Every class, scene, crowd and clone check is 0.0 m against the rig.
  - The window across the street is lit wherever it's seen from S7.4, and no banned figure appears.
  - S5.2 and S5.6 are marked provisional, and the staged artifacts are placeholders.
- **Open, A23–A27:**
  - the third dancer blocks S5.3–S5.5's inserts;
  - S7.1's banner after S7.1;
  - S7.6's light source;
  - S5.2's sign in the picture;
  - what to re-render after round 36's grip.

Agent draft, 2026-11-29, after decisions 106 (rig round 34 d8c808d; the camera plan's fifth pass ff643d1; question 20's
whip, decisions 105; A22 answered). Nothing is committed and nothing is generated. Slice 4 waits for round 35.

### The pin

- **`rig_pin.commit` d8c808d** (round 34). Its rig files are the same list as before; between bbcfa32 and d8c808d only
  `dance.py`, `dance_clones.py`, `dance_scenes.py` and three rig configs changed, all already pinned. `scripts/m5/animatic.py
  pin` rewrote `scratch/m5_animatic/pinroot/`. Round 35's working copies of `dance_clones.py`, `dance_scenes.py` and
  `clone_rig_D.json` differ from the pin and aren't read.
- **The cameras are ff643d1's** (`config/m5_cameras.json` and `renders/m5/cameras/`, unchanged on disk since the commit).
- **The S4.7 stand-in is dropped** (`camera_override`, with a `_dropped` note), and slice 1's "last" queue retired: S4.7
  and S4.7b render from the plan's leaned-whisper cameras like any other shot.
- **Every shot record now carries what it was rendered on:** `camera_file` (the plan's camera file and its hash) and
  `rig_pin`. `check` compares the hash with the plan's file now and reports STALE where the plan has moved under a render, so
  the next re-check is a table, not an investigation.

### A19: every rendered shot of slices 1 and 3 against the fifth pass and round 34

The old shot records didn't hold their camera, so the re-check went through what each render was made against.

- **The camera files.** Each `renders/m5/cameras/<shot>/camera.npz` and `hidden.json` was hashed against the committed
  manifests the renders were made on (955e3e9, 37a54e3, 70cd7d5), and each shot's entry in `config/m5_cameras.json` was
  compared between 955e3e9 and ff643d1. numpy writes an npz with fixed zip dates, so an equal hash is the same camera.
  - **Changed:**
    - S1.1 and S1.2: only `rig_frames` (the prelude's clock replaces "the start pose held"). The matrix and lens are
      identical.
    - S1.3 and S2.6: new, computed (both were placeholders).
    - S2.3: a new camera (50 mm, the repair `search_without_toward`, her face at both keys).
    - S4.2: 2 cm, and 99.1 → 99.0 mm.
    - S4.7 and S4.7b: the leaned whispers' 262 mm cameras.
    - S8.2: the tilt to lane 1's slot line. It was already in the file I rendered on at 14:55, but the pass rewrote it at
      15:28, so it's re-rendered rather than trusted.
    - S9.9: only `rig_frames` (the song's clock through the freeze). The matrix, lens and spec are unchanged, and the
      renderer holds the clone floor at the freeze itself, so the picture is the same. Not re-rendered.
  - **Unchanged** for every other shot, including S3.1: its entry's `follow` changed to "inview", but its camera file is
    byte-identical.
- **The rig.** `config/m5_cameras.json`'s input hashes:
  - verse1, rotation1, chorus1, clones and freeze are as at 955e3e9;
  - chorus1_tail changed for Lead 2 alone (the leaned whisper) over frames 1983–2084 and 2161–2266. That touches S4.6a
    (its last 33 frames), S4.7, S4.7a (both ends) and S4.7b. S4.7c is untouched.
  - The prelude is new (round 32): S1.1–S1.3.
- **The props (A20).** The door, the rack and the coat were projected through every shot's camera and then looked for in
  the renders. They're in frame and seen in:
  - S1.1 and S1.3;
  - S1.4 (the rack's top over the crowd, moving 14 px);
  - S3.1 (8 px);
  - S4.1 (the coat on its rack, 30 px);
  - S4.5 (the sign and the door);
  - S8.3 (the coat, 28 px);
  - S9.2 (the rack's top, 13 px).

  S8.4 had the old rack just past its left edge, and the new one is further out, so it isn't re-rendered.

**Re-rendered: slice 1, 14 of 27** (S1.1, S1.2, S1.3, S1.4, S2.3, S2.6, S3.1, S4.1, S4.2, S4.5, S4.6a, S4.7, S4.7a, S4.7b);
**slice 3, 3 of 14** (S8.2, S8.3, S9.2). Each old `shot.json` and mp4 is in
`archive/m5_animatic_superseded/<shot>_before_decisions106/`.

### The prelude (S1.1–S1.3), round 32's span

- **The class** in S1.1–S1.3 is now its own solve over 1.1–5.1 (`spans.prelude.class`). It waits at its start pose for
  the count-in, and its first frame is held before beat 0. Against `renders/m3/dance/prelude/joints.npz` it's **0.0 m**,
  where it was verse 1's first frame held. The class starts moving at about beat 9 (frame 177), its points up to 1.9 m
  from the start pose by 16, so the old hold wasn't the rig's prelude from late in S1.2 through S1.3.
- **The crowd** is the groups' solves over beats 8–20 (`crowd_beats`), which the rig's export is. It's **0.0 m** against
  `renders/m5/crowd_solved/prelude/joints.npz` over 164–321, for all 114 dancers. Its beat-8 frame is held over S1.1
  (`crowd_hold_frame` 164, question 131).
  - The old `intro` window (my own 0–16 solve, with the waiting couples inside their neighbours) is archived in
    `archive/m5_animatic_superseded/poses_intro/`.
  - Couples whose first count falls in the count-in stand at their start pose until it. Only a start beat after 16 counts
    as an arrival (the leave filter's start test).
- **The class check** now starts at its solve's first frame, not verse 1's.

### S1.3 on the scene's own clock (door_s13)

- **`setup_scene` takes "s13"** as `dance_scenes.solve_door(…, "s13")` solves it: her track alone, beats 12–16 (planned
  10–16.6), `build_s13`, her right hand's hook marks, contacts on. Against `renders/m3/dance/door_s13/joints.npz`:
  **0.0 m**. The class's own Follow is hidden, as in the door scene.
- **The coat** is in her right hand, following her palm (door.json's palms), until her hand leaves the hook (the 'hook'
  moment's end, frame 268). After that it's on the hook, where it stays all film (A20).
- **The rack is door.json's** (0.0 m), and the placeholder is retired.

### A22: S1.1's door at 0.95

- `s1_1.door` is [[104, 0.0], [163, 0.95]], eased, on the plan's camera. At frame 150 (0.81) the leaf already stands
  clear of the lobby camera's line, and the hall reads through the doorway: the string lights, the arch and the class at
  its start pose among the crowd held at beat 8.

### Slice 2: S5.1–S7.6 (frames 2397–4466, 28 shots), cut to the draft

`config/m5_animatic.json` `slices.slice2`; out `renders/m5/animatic/m5_animatic_slice2.mp4`, sheet
`review/m5_animatic_slice2.jpg`.

- **The windows:**
  - verse2 (S5.1–S5.8a): the class, and the crowd's eight groups with the leave filter. That's 35 couples at S5.1, then the
    2025 four from 124.
  - rotation2 (S6.1–S6.2b) and chorus2 (S6.3–S6.9a): group 0, the 2025 four.
  - verse3 (S7.1–S7.6): the class alone, and Partner 4's box and table.
  - The roll's "2019-2025" is built as 2025 (`year_hall`), as the camera plan's stills are.
- **The door scene and the third dancer:**
  - S5.1: the third dancer at her shoulder on the floor.
  - S5.2–S5.7: the door scene on its own clock (124–143), with him featureless (A21) and the props where the hall now
    builds them (A20).
  - S5.3–S5.5's focus is on her right hand.
- **The leaned whispers, S6.9 and S7.2,** are the class's own solve on the pin. The plan's static whisper cameras are
  110 mm and 87 mm.
- **S6.9a:** the tapes through the back room's door, ajar at 2025's 0.3.
- **S6.6's slot line:** on lane 1 (y −4.8; the main couple's mean −4.80), both ends and the centre in frame at both
  checks. Config `slot_line.shots` takes S6.6.
- **The picture's own staged props** (config `props`, `stage_props`, keyed on the scene's clock with the hall's setters):
  - **S6.7, the EXIT sign flickering:** its level is keyed every frame, full but for short dips (1–4 frames, down to
    0.05–0.45). The dips come from `config/seeds.json` m5_animatic, sub-stream [3301, 67], and the doc line says so. The
    test dipped 10 of 83 frames, the lowest to 0.16. The plan's camera is a 28 mm wide from the floor, where the sign is
    about 10 px, so the flicker reads as a small blink.
  - **S7.1, the "Sponsored" banner unrolling across the slot:** the hall's roller banner unrolls 0→1 over frames
    4011–4059, eased. The hall's cloth is blank, for the film's crisp overlay label (`config/ballroom.json`), so the
    animatic stands in with the word in plain type: a Blender text object 0.55 m high, 0.3 m above the hem, riding down
    with the weight and shown once the cloth covers it.
  - **S7.6, her face lit blue from below:** a small point light in the apartment's blue (0.23, 0.39, 1.0). It sits
    0.28 m out from her head's base and 0.2 m below it, along her facing turned 20% toward the camera: a phone held low
    before her. It moves with her head every frame, and the final takes 3 W.
    - The first two tests put it on the camera's side alone, which stood it in her hair at her shoulder: 1.2 and 8 W lit
      nothing.
    - The third test at 4 W read clearly blue, her neck near white.
- **The overlays** (`cue_layers`, the kit's Root for slice 2):
  - the year roll 2019→2025 over S5.1–S5.2 (the kit's ticks), 2025 from S5.3, 2026 from S7.1;
  - Stat "50 / 100" (S5.1);
  - the retention Modal "Wait! Keep your old price?" at S5.6's mark (the animatic's kit map takes Modal now);
  - ROTATE (S6.1);
  - the counts S6.3–S6.5;
  - LowerThirds "Partner 3: sponsored" (S7.1) and "Partner 4: efficiency" (S7.3), and Stat "7 in 10" (S7.3).
  - **Not used:** the kit's pinned DoorSign overlay (S5.2). The card is the hall's own, in the picture, reading "Cover
    +$3/mo", as A11 put S9.6's status page on the laptop.
- **The burn-in:**
  - **PROVISIONAL** on S5.2 and S5.6 (config `provisional`): a leaving couple through the door comes in rig round 36.
  - **PLACEHOLDER** on the staged artifacts the rig doesn't make: S5.8's and S5.8a's hands beginning to fuse, S6.1's
    first identity drift, S6.2a's and S6.3's drifting faces, S6.2b's blurring grips, and S6.4's fusing fingers.
  - The undercurrents stay unlabelled: the doorman's clicker, the envelope, the dust, the DJ's fader, the ring, the corner
    table's man and the phone on a chair.

### Tests before the final renders (6 samples, one frame each; `shot_provisional.json`, the frames overwritten since)

| Shot | Frame | What | Result |
| --- | --- | --- | --- |
| S1.1 | 150 | the door at 0.95, the prelude, the crowd held | class 0.0 (prelude); crowd 0.0 (164–321); the hall reads through the door |
| S1.3 | 285 | door_s13, the coat | her 0.0; rack 0.0; coat in hand to 268 |
| S7.1 | 4045 | the banner unrolling, its word | reads "Sponsored" under the roller; class 0.0 (verse3), box in |
| S6.7 | 3720 | the EXIT sign's flicker | 10 of 83 frames dipped, lowest 0.16 |
| S7.6 | 4436 | the blue from below | 1.2 W and 8 W lit nothing (the light was in her hair); 4 W before her face reads |
| S6.6 | 3640 | the slot line overhead | lane 1, couple −4.80, in frame |

### The final renders and cuts

- **Commands:**

  ```
  .venv/bin/python -I scripts/m5/animatic.py pin
  .venv/bin/python -I scripts/m5/animatic.py poses --windows prelude --procs 3
  .venv/bin/python -I scripts/m5/animatic.py render --slice slice1 --shots S4.7,S4.7b,S4.6a,S4.7a,S2.3,S4.2,S4.5,S4.1,S3.1,S1.4,S1.2,S1.1,S1.3,S2.6 --procs 3 --threads 8
  .venv/bin/python -I scripts/m5/animatic.py render --slice slice3 --shots S8.3,S9.2,S8.2 --procs 3 --threads 8 --detach-tail
  .venv/bin/python -I scripts/m5/animatic.py render --slice slice2 --procs 3 --threads 8 --detach-tail
  .venv/bin/python -I scripts/m5/animatic.py overlays --slice slice2
  blender -b --factory-startup -t 4 --python blender/m5_animatic.py -- --what windowcheck --slice slice1   # and slice2, slice3
  .venv/bin/python -I scripts/m5/animatic.py edit --slice slice1    # then sheet, check; the same for slice2 and slice3
  ```

  `--detach-tail` (new) lets a driver return once its queue is empty, so the next driver in a chain fills the slots its last
  jobs free. The pool still counts every animatic Blender, so it never ran more than 3.
- **Outputs:**
  - `renders/m5/animatic/m5_animatic_slice1.mp4` (2397 frames, 79.9 s) and `review/m5_animatic_slice1.jpg`;
  - `m5_animatic_slice2.mp4` (2070 frames, 69.0 s) and `review/m5_animatic_slice2.jpg`;
  - `m5_animatic_slice3.mp4` (1315 frames, 43.8 s) and `review/m5_animatic_slice3.jpg`;
  - `checks_slice{1,2,3}.md/json` and `windowcheck_slice{1,2,3}.json`.
  - Slices 1 and 3 keep their overlay layers (no overlay changed).
- **Slice 2's 28 shots:** 2070 frames rendered at 12 samples, 0.64–1.34 s a frame, 82 min of wall across the three slots,
  from 16:34 to 17:04. Slices 1 and 3's 17 re-renders ran 16:00–16:34.
- **S6.9a** first failed in 5 s: it's an edit insert with no row in `timing/shot_times.json`, and `time_map` looked it
  up unconditionally. Fixed (`SHOT_T.get`) and re-rendered.

### Checks

- **The class against the accepted joints: 0.0 m in every shot rendered this round:**
  - prelude, verse1, rotation1, chorus1, chorus1_tail (round 34's leaned whispers), verse2, rotation2, chorus2 (S6.9's
    lean), verse3 (S7.2's lean, the box's hands);
  - the scenes' Follow and third dancer against door/, door_s13/ and stranger_floor: 0.0;
  - the clone floor's five against its solve (S8.2, S8.3, S9.2): 0.0;
  - the crowd's poses against the rig's export wherever the window has one: 0.0.
- **Camera vs plan:** every shot under 1e-6 m at its three check frames.
  - Every shot rendered this round is on the plan's file as rendered and on d8c808d.
  - The 23 not re-rendered say "rendered before the record". They were matched above by the manifests' hashes.
  - S4.2 is re-indexed by the tape's rig time as before (decisions 97 A15). The plan's file has the quarter-beat lookback
    from 1472.25; the tape's first frame is 1476.2. The shot's picture and camera agree, unchanged from the accepted
    S4.2.
- **Banned figures (8, 23, 43; fig 2 off the floor): none in any shot of the three slices.** Fig 2 is the window's
  silhouette only, in S7.1–S7.6.
- **The window across the street:** it's never seen dark from frame 4225 on.
  - Slice 1: seen in S2.6 only, dark (2015).
  - Slice 2: seen in S7.4 (9/9 points) and S7.5 (6/9), lit; S5.1–S6.9a see none of its 2025 glow.
  - Slice 3: seen in S9.5 and S9.7, lit.
- **A dark-skinned dancer in view:**
  - Slice 2 reads FAIL at S6.4's first frame (0 heads in frame, 1 after). The animatic's test counts heads. The plan
    counts Lead 1 there, and his hands are on hers in the close at 3440 (the frame shows them), so rule 2 is met by the
    picture.
  - S5.2–S5.6 are the door scene's (the plan's hard fail in S5.2 and S5.6, the inserts exempt).
- **Crowd tints:** no clashes in any slice. **The perimeter:** one set per year.
- **The overlays** are on their marks, 0–2 frames (the counts at their shots' cuts as the kit's cues put them).
  **Nothing captioned that is only hinted.**

### Seen in the renders

- **S5.3, S5.4 and S5.5: the third dancer's back fills the insert.** The plan's inserts look past him at her hand on the
  coat, the hook and the handle. He stands 0.40 m behind her and 0.40 m out, so the camera sees his translucent back.
  - Her hands and the coat show only faintly through him: the coat at S5.5's right edge with its envelope, her hand on the
    handle behind his hip.
  - The plan exempts him from rules 2 and 3 and clears the crowd for the crew, so its checks pass.
  - This is for the camera pass (A23).
- **S6.9a** reads as a door ajar onto lit shelves, one beat.
- **S7.1's banner and S7.6's blue** read as the picture asks (the edit's frames at 1650 and the sheet).
- **The provisional and placeholder lines** are on every shot they name.

### The machine

- **GPU:** the rig agent's round 35 review renders (dance_scenes "S4.7_far"/"S4.7b_far") were on the GPU at 16:08. The S6.7
  test waited 195 s for them, as the rule says. Round 36's solves ran on the CPU from about 16:46, which only slowed the
  setups.
- **Processes:** at most 3 animatic Blenders. The tests ran in a third slot while the pool's cap (procs.txt) was 2. The
  window checks and S6.9a's re-run waited for a free slot after the chain had queued its last job.
- **The pid files are in `scratch/m5_animatic/pids/` now** (decisions 109). The old `renders/m5/animatic/logs/pids/` was
  removed once its last two files cleared.
- **Disk:** 66 GB free at the end (70 GB at the start), 4 GB above the 62 GB line.

### Open

- **A23. S5.3–S5.5: the third dancer stands between the insert cameras and her hands** (see above). Should the camera pass
  count him as an occluder for these three (as a dancer at her shoulder he's exempt from rules 2 and 3, not from being in
  front)? Or should the animatic drop him to a fainter opacity in the inserts, or hide him there?
- **A24. S7.1's banner** is only S7.1's in the hall's config (`props.banner.shots`), so from S7.2 on the roller hangs
  bare, and slice 3 was rendered that way. Should the banner stay down from S7.1 to the end (re-rendering the slice 2 and
  3 shots that see it), or roll back up after S7.1? The word on it is the animatic's stand-in for the film's overlay label.
- **A25. S7.6's blue from below** has no source in frame: a light where a phone held low would be. S7.5's undercurrent
  puts her phone on a chair. Keep the unseen source, or put a phone in her hand in S7.6?
- **A26. S5.2's sign** is the hall's own card in the picture. The kit's pinned DoorSign overlay isn't used, as with A11's
  status page. Right for the animatic?
- **A27. The joined hands change with round 36's grip** (decisions 108). Every class shot rendered today carries round 34's
  hands. Should the re-render after round 36 be every shot with a joined hand in frame, or only the plan's inserts on the
  hands (S3.2, S4.2, S5.8a, S6.2, S6.4, S9.8) and the closes where the couple's hands are in frame (S2.3, S2.5, S4.7,
  S4.7b, S6.9, S7.2), with the wides left as they are?
