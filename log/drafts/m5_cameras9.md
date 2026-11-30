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
