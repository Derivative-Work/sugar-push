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
