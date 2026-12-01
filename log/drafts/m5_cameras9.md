# M5 camera plan, ninth pass: the accepted whispers installed and the four inserts (decisions 120; draft for the logs)

Agent draft, 2026-11-29. Nothing committed. The plan is run whole once (the config is only written by a full run): only the nine shots
below changed against 076a3b0. `config/m5_cameras.json` `pass` is 8.

## Installed (the human's takes, decisions 120)

S4.7 = B, S4.7b = B, S6.9 = A, S7.2 = A, S11.8 = A. The specs are constants in `scripts/m5/camera_plan.py` (`WHISPER_PLAN`), so the
plan doesn't read scratch. The matrices, lens and hidden lists in `renders/m5/cameras/<shot>/` equal the scratch folders' for every shared
frame. `crowd_cleared_for_crew` equals the folders' `cleared` (S11.8's four clones, the others empty).

- **S6.9's window is 3943-4002 again** (beats 197-200, 60 frames). It ended at 199 because S6.9a was its tail. S6.9a now lies over its
  middle.
- **C52-C54 are settled** as told: S7.2 A, S4.7 B, S4.7b B.
- **S11.8 A stands on the -Y side of lane 1's line** (y -6.70), as does S11.8a: S12.1, S12.2, S12.2a and S12.3 are on +Y. Pass 7
  had moved S11.8 to +Y. The cut S11.8 to S12.1 crosses the line. The candidates were judged on the whisper alone (C55).

## The inserts

One beat each, laid over its shot (`over: true`; the main shot's window is unchanged). Frames are inclusive.

| Insert | Picture | Over | Beats | Frames | Named frames | Named frames covered | Before |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S4.7d | the camcorder | S4.7 | 101.5-102.5 | 2026-2045 | 2033-2046 | all but [2046] | none |
| S6.9a | the tapes | S6.9 | 197.5-198.5 | 3953-3972 | 3960-3972 | all | 3983-4002 (beats 199-200) |
| S7.2a | the notebook man | S7.2 | 205.5-206.5 | 4114-4133 | 4120-4128 | all | none |
| S11.8a | the notes | S11.8 | 350.5-351.5 | 7048-7067 | 7054-7066 | all | none |

- **The beat boundary:** the windows start on half beats. No one-beat window that starts on a whole beat covers the named frames: at 102-103
  S4.7d would cover 2036-2055 (missing 2033-2035), at 198-199 S6.9a 3963-3982 (missing 3960-3962), at 206-207 S7.2a 4124-4143 (missing
  4120-4123) and at 351-352 S11.8a 7058-7078 (missing 7054-7057). Whole-beat starts are a change of `b` in `EDIT_INSERTS`; only S11.8a's
  camera would need recomputing.
- **S4.7d** misses 2046, the last named frame. S7.2a's named span is the message's beats 205.7-206.2, about 4118-4128.

| Insert | Camera | Crew | Other |
| --- | --- | --- | --- |
| S4.7d | 68 mm at (7.789, 12.57, 1.681), at the tally (8.31, 12.73, 1.43) | 2.37 m (a crowd dancer) | the ballroom's camcorder, the same as S4.7a's; the tally ball is 8 mm in radius, about 23 px in radius at 1280. Rays from this camera to it are clear; the still shows it. No text |
| S6.9a | the old prop_tapes camera, unchanged | 8.24 m | re-timed only |
| S7.2a | 62 mm at (-6.3, -8.4, 2.3), at (-8.95, -8.0, 1.1) | 5.25 m | nobody but the staged man in frame; his staging below |
| S11.8a | 250 mm at (0.504, -9.881, 3.663), at (-0.003, -5.058, 0.863) | 2.24 m (a clone) | his hip and pocket; his head and hers are out of frame at all 20 frames (nobody else's head was tested; the still shows none); hide none |

All four pass the hard rules (inserts are exempt from rule 2). The crew check for S7.2a counts only dancers: the staged man isn't in the rig, and the
camera is 3 m from him.

## Staging for the animatic (the rig isn't changed)

- **S7.2a, seated man: staging is needed.** There is no seated pose in the rig. Fig 0 of `assets/figures/figures_m5_crowd.blend` (in the
  perimeter's pool; a light-skinned man of about 39, 1.755 m; not 2, 8, 23 or 43). Sits on `bal_chair_W0_1` at (-9.08, -7.82), facing the
  table W0 at (-8.55, -8.40) (facing yaw -0.70 rad). The full staging, with the pose, notebook and focus, is `edit_inserts.S7.2a.staging` in the config.
  The focus is at 1.3 m, f/2.8, so he is blurred by about 22 px at 1280; the notebook's pages are plain and nothing is readable.
  - The table's chairs are in the set; this camera sees over them. The review still uses a stand-in man, not fig 0.
- **S11.8a, the notes: staging is needed.** Seven folded notes, 37 x 52 x 4 mm each, off-white, nothing printed or written.
  `renders/m5/cameras/S11.8a/staging.json` has lead1's right trouser pocket per frame (frames 7048-7067). Two or three stand up in the pocket at 7048 and
  one falls at 7050, 7053, 7056, 7059 and 7062. The review still uses stand-in boxes at frame 7056.
  - The notes' fall in the config (`edit_inserts.S11.8a.staging`) is my proposal, not solved. The pocket is the hip joint plus an offset, not cloth.
- **S4.7d:** the animatic does the blink (twice within the beat). The tally is already emissive in the hall.
- **S6.9a:** as before (decisions 110's lit back room).

The staging is mine to propose and is untested in the animatic.

## Not done

- **The animatic's slot for laid-over inserts.** The plan's `EDIT_CUTS` no longer cuts S6.9 at 199. The animatic config's slices and the overlay itself are
  the animatic's.
- **The grip** re-run, and any new rig.
- **The review sheet** `review/m5_inserts9.jpg` is mannequin stills with stand-ins, not renders.

## Questions

- **C55.** S11.8 A is on -Y and its neighbours on +Y, so S11.8 to S12.1 crosses the line. Accept it (the whisper is the picture), move S12.1 to -Y, or is a
  +Y whisper for S11.8 wanted?
- **C56.** Half-beat starts cover the named frames. Are they right, or should the inserts start on whole beats and leave up to four
  frames uncovered?
- **C57.** S7.2a: is fig 0 (light-skinned) the right man? The only other light-skinned man in the pool's crowd cast is fig 10, whose band is old.

## Files

`config/m5_cameras.json`, `scripts/m5/camera_plan.py`, `blender/m5_camera_stills.py` (an `extra` list for stand-ins in a stills job), `review/m5_inserts9.jpg`,
`renders/m5/cameras/` (S4.7, S4.7b, S4.7d, S6.9, S6.9a, S7.2, S7.2a, S11.8, S11.8a and S11.8a's `staging.json`), this draft.

## S12.1 searched again (decisions 124 A36, 2026-11-30)

Agent draft, for the logs. Only `S12.1` changed: its entry in `config/m5_cameras.json`, its files in `renders/m5/cameras/S12.1/`, and its spec and a new
camera kind `arc` in `scripts/m5/camera_plan.py`. No other shot's entry differs from before, and the plan wasn't run (so `checks.md`, `summary.json` and the
other aggregate files still describe the old S12.1).

**Why she was covered.** She turns round him: his bearing to her goes from -57 degrees (frame 7079) to 180 (7159). From the +Y side at eye level he is between
the lens and her for about 7083-7104. Any still camera on +Y at a bearing under about 140 degrees from the couple is covered at some point. At 160 or more it never is.

| Camera | Her figure clear | Her face too | Crew | Notes |
| --- | --- | --- | --- | --- |
| before (eye level, +Y) | 55 of 81 | 55 | 2.0 m | covered at 7079-7104 |
| **installed: arc from bearing 160 to 100, 2.8 m, 3.75 m up, 53 mm** | **81 of 81** | **81** | 2.17 m | +Y; nobody hidden; 41 degrees down |
| still at 160, 3.75 m up | 81 | 34 | 2.15 m | her face is turned away for half the shot |
| still at 150, 3.75 m up | 78 (7079-7081 fail) | 32 | 2.26 m | |
| arc 165 to 105, 4.4 m | 81 | 54 | 2.14 m | 31 degrees down, a longer, faster path |

- **Failing frames: none.** "Clear" is her visible silhouette at 60% or more of the silhouette alone and her head at half or more of its disc, with every drawn
  person in the raster, at each of the 81 frames. "Face too" adds her face within 100 degrees of the lens. The follow check passes at 100% (was 68%).
- **Her head is 65-72 px** at 1280, as before. Both heads stay inside the frame in every frame. Their feet are cut off (a medium).
- **The side:** the camera's y is -3.92 to -2.02, above lane 1's line at -4.8, so +Y, with S12.2 to S12.3. S11.8 A is still on -Y (C55).
- **Crew space needs the height.** Below about 3.5 m, every camera I measured on this side is under 2 m from the clones (0.0-1.3 m). From 3.6 m up the 3D rule holds.
- **It moves.** The arc is 1.0 m/s on average and 1.6 m/s at its fastest, against a shot that says "slow". The old camera tracked the couple.
- **Checked against the set:** 36 rays along the arc (both heads and hips, every tenth frame) hit nothing. By eye, on mannequin stills at 7079, 7086, 7094, 7110, 7130 and 7159
  (`renders/m5/cameras/S12.1/still*.png`): she is beside him, not behind, in every one. At 7079 and 7086 his raised arm crosses her chest.
- **Not checked:** a render. The animatic's frames 7079-7094 should be looked at.

**C58.** S12.1's arc (moving, 41 degrees down) or the still camera at 160 (clear in every frame, her face in 34 of 81)? Is the speed fine for "a slow sugar push"?

**S12.1 put back (2026-11-30).** The arc isn't taken (the lead's render strips: his sleeve across her face, the floor taking the feet, the hall gone). The arc's files and plan entry are in
`archive/m5_cameras_superseded/S12.1_arc/`. `renders/m5/cameras/S12.1/` is pass 8's again: `camera.npz`, `framing.json` and `hidden.json` equal HEAD's manifest hashes
(a1b6cd7d…, 4861257f…, e352c57d…). `still.png` (6c52a6d6…) can't: Blender writes the render's date and time into the PNG, so a re-render never hashes the same. Its pixels
match S12.1's tile in `review/m5_cameras7.jpg` (mean difference 1.4 of 255, against 20.6 for the next-nearest tile). My five extra arc stills (`still_7079.png` and so on) are gone from
`renders/`; the archive has them byte for byte. C58 is closed: the old camera stays.
`scripts/m5/camera_plan.py` has S12.1's spec as in HEAD and still has the `arc` kind, which nothing uses (the plan's other specs don't name it).

## Four fixes on the re-rendered animatic (rig 61ff588, 2026-12-01)

Agent draft, for the logs. Nothing committed. Only S6.8a, S6.9, S4.7, S4.7b and the top-level `edit_cuts` changed in `config/m5_cameras.json`; every other shot's entry is as HEAD's. The plan wasn't run
(31 of the config's rig inputs differ from the installed joints, so a full run would move other cameras). `archive/m5_cameras_superseded/pass9b/` has the replaced files and entries. The tests use the installed
`renders/m3/dance/*/joints.npz`; his mouth is nose + 4.5 cm along the eyes' midpoint to the nose; her outline is a 13 cm disc at her head's middle and depth (lifted 1.5 cm).

1. **S6.8a / S6.9.** S6.8a 3842-3938, S6.9 3939-4002 (`EDIT_CUTS` S6.8a/S6.9 at beat 196.806). Four frames is right: at S6.8a 3938 his mouth is at 1.04 radii of her outline, at 3939 0.84, 3940 0.67, 3941 0.62, 3942 0.64.
   S6.9 at 3939-3942: 1.77, 1.64, 1.44, 1.24 radii, no kiss by the old test, no set in the way (10 rays). At 3943 the old kiss test flags it (his back to the lens, the heads just overlapping, 1.12 radii), as it did before the cut
   moved; the rendered 3943 and 3945 read as a lean, not a kiss. S6.9 keeps its static camera. S6.9a stays 3953-3972 (beats 197.5-198.5).
   S6.8a keeps pass 8's matrices for its 97 frames and pass 8's hidden list (the list the new joints give would drop lead3, who is then 1.04 m from the camera; with it hidden, crew 2.47 m).
2. **S12.1 (A39): not installed; two candidates in `scratch/m5_s12_1_candidates/S12.1_A` and `_B`** (`camera.npz`, `hidden.json`, `info.json` with per-frame values), previews beside them and in
   `review/m5_cameras9b_s12_1.jpg`.
   - Both: his mouth is outside her outline at every frame 7079-7100 (A least 1.49 radii, B least 1.12), no kiss test failure, both heads in frame at every frame, her figure clear (81 of 81), her face from 7110 at 50 of 50 (A) and
     48 of 50 (B) frames, no new cut, eye level 1.35 m, hard rules pass (crew 2.1 m, 2.24 m), nothing of the set in the way. They clear four clones (crew space; B hides nine by the plan's rule).
   - A: 33 mm at (2.437, -6.701, 1.35), 3.2 m off, medium: her head 40-54 px, feet out of frame. B: 55 mm at (2.816, -10.061, 1.35), 6 m off, full figure: her head 39-45 px, feet in.
   - **Both stand on -Y**, where S11.8 is: the cut S11.8 to S12.1 doesn't cross the line. S12.1 to S12.2 (+Y, as S12.2a and S12.3) does, so S12.2's side would have to change too, which is out of this job. On +Y no camera passes: her
     face never reads from 7110 (she turns away).
   - By eye, from mannequin previews: at 7079 his mouth is beside her outline on the far side of her head (A has the larger gap). Her back is to the lens until about 7105, then she turns into profile. Neither has the hall gone.
3. **S4.7** (C47): position kept, 60 mm (was 97.4) and the aim tilted 3 degrees and panned 3. follow4's face is wholly in frame, unhidden and within 100 degrees of the lens in 60 of 60 frames. Her head 53-58 px (was 86-93,
   38% smaller), his 54-57. No frame fails.
4. **S4.7b** (C47): position kept, 60 mm (was 97.4), tilted 1.5 degrees and panned 7.5. lead1's face is wholly in frame and turned toward the lens in 120 of 120 frames. Her head 49-58 px (was 78-93, 37% smaller). No frame fails.
   - The larger options (S4.7 at 69 mm, S4.7b at 63 mm) keep the faces but push the couple low or to the right; the heads are then 29-34% smaller. Both were rendered and are in `scratch` only.
   - The crowd's second choice isn't needed, so nothing is proposed.
   - "Dark face in frame" is a 13 cm disc on the joints and a mannequin's brown head, in a preview lit evenly. The hall is dark in the renders, so a render must show the face reads (C59). Clothes and bare arms weren't checked.

**C58** (closed by decisions, S12.1's arc), **C59.** Do the dark faces in S4.7 and S4.7b read in a render? **C60.** S12.1: A or B, and does S12.2 move to -Y to keep its side? **C61.** S4.7 and S4.7b: heads 38% smaller for a
dark-skinned face in frame: enough, or the larger options?

## Pass 9's answers (C59-C61), 2026-12-01

- **C60: S12.1 is candidate A.** The config entry, `renders/m5/cameras/S12.1/camera.npz` and `hidden.json` equal the candidate folder's. 33.3 mm at (2.437, -6.701, 1.35), static, on -Y. Hard rules pass; crew 2.10 m; hidden and
  cleared: the clones E02a and E03a (four names). The follow check (soft) reads her face in 63% of frames, against 68% for the camera before it. His mouth is outside her outline at every frame 7079-7100 (least 1.49 radii), both heads in frame in
  all 81, her figure clear in all 81, her face from 7110 in 50 of 50. The plan script's `SPECS["S12.1"]` has it. The old files and entry are in `archive/m5_cameras_superseded/pass9b/S12.1/` and `config_entry_S12.1_before.json`.
- **The S12.1/S12.2 join** (S12.2's camera is unchanged, on +Y):
  - S11.8 at 7078: camera -Y, he is screen-right (px 742) and she screen-left (528).
  - S12.1 at 7079: camera -Y, he is screen-right (724), she left (654). No flip at this cut (it was a crossing before).
  - S12.1 at 7159: camera -Y, he is screen-right (763), she left (540).
  - S12.2 at 7160: camera +Y, he is screen-left (449), she right (832). They change sides at this cut.
  - Before A: S12.1 and S12.2 were both +Y and the flip was at S11.8/S12.1.
- **C61:** the 60 mm cameras stand. The larger options are on disk in `scratch/m5_s4_7_options/`: `S4.7_69mm` and `S4.7b_63mm` (camera.npz, hidden.json, info.json), with `S4.7_60mm` and `S4.7b_60mm` beside them, as installed.
- **Stills:** `still.png` refreshed for S4.7, S4.7b, S6.8a, S6.9 and S12.1 (mannequin, at each shot's middle frame); the old ones are in the archive.
- **Not done:** no plan run, no manifest run.

**The plan's 31 rig inputs that differ from the installed joints**, and the shots whose frames each covers (computed shots only; a shot whose frames fall in a span can still be a tape remap, a scene on its own clock or a shot without a dancer):

| Input | Shots it would touch |
| --- | --- |
| `bridge` | none (S10, no computed camera) |
| `chorus1` | S4.1, S4.2, S4.3, S4.4, S4.5, S4.6 |
| `chorus1_tail` | S4.6a, S4.7, S4.7d, S4.7a, S4.7b, S4.7c |
| `chorus2` | S6.3, S6.4, S6.5, S6.6, S6.7, S6.8, S6.8a, S6.9, S6.9a |
| `clones` | S8.1, S8.2, S8.3, S8.3a, S8.4, S9.2, S9.5 |
| `crowd:bridge` | none (S10, no computed camera) |
| `crowd:chorus1` | S4.1, S4.2, S4.3, S4.4, S4.5, S4.6 |
| `crowd:chorus1_tail` | S4.6a, S4.7, S4.7d, S4.7a, S4.7b, S4.7c |
| `crowd:chorus2` | S6.3, S6.4, S6.5, S6.6, S6.7, S6.8, S6.8a, S6.9, S6.9a |
| `crowd:clones` | S8.1, S8.2, S8.3, S8.3a, S8.4, S9.2, S9.5 |
| `crowd:final` | S11.1, S11.2, S11.3, S11.4, S11.6, S11.6a, S11.7, S11.7a, S11.8, S11.8a, S12.1, S12.2, S12.2a |
| `crowd:final_freeze` | S12.3 |
| `crowd:freeze` | S9.5, S9.7, S9.8, S9.9 |
| `crowd:rotation1` | S3.1, S3.2, S3.2a, S3.2b |
| `crowd:rotation2` | S6.1, S6.2, S6.2a, S6.2b |
| `crowd:verse1` | S1.4, S2.1, S2.2, S2.3, S2.4, S2.5, S2.6, S2.7, S2.8 |
| `crowd:verse2` | S5.1, S5.2, S5.3, S5.4, S5.5, S5.6, S5.7, S5.8, S5.8a |
| `final` | S11.1, S11.2, S11.3, S11.4, S11.6, S11.6a, S11.7, S11.7a, S11.8, S11.8a, S12.1, S12.2, S12.2a |
| `final_freeze` | S12.3 |
| `freeze` | S9.5, S9.7, S9.8, S9.9 |
| `montage:k0` | S11.1, S11.2, S11.3, S11.6a |
| `montage:k2` | S11.1, S11.2, S11.3, S11.6a |
| `montage:k3` | S11.1, S11.2, S11.3, S11.6a |
| `montage:k4` | S11.1, S11.2, S11.3, S11.6a |
| `montage:k5` | S11.1, S11.2, S11.3, S11.6a |
| `montage:k6` | S11.1, S11.2, S11.3, S11.6a |
| `rotation1` | S3.1, S3.2, S3.2a, S3.2b |
| `rotation2` | S6.1, S6.2, S6.2a, S6.2b |
| `verse1` | S1.4, S2.1, S2.2, S2.3, S2.4, S2.5, S2.6, S2.7, S2.8 |
| `verse2` | S5.1, S5.2, S5.3, S5.4, S5.5, S5.6, S5.7, S5.8, S5.8a |
| `verse3` | S7.1, S7.2, S7.2a, S7.3, S7.4, S7.5, S7.6 |
