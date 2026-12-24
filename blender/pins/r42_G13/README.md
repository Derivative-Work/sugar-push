# Rig pin r42_G13: replay only

These three files are the rig that replays the installed dance poses of round 42 (decisions 238): the third candidate's poses, `spans_G13`, installed in `renders/m3/dance/<window>/` (`joints.npz`, `rec15.pkl`) for the eight class windows verse1 to verse3, frames 322 to 4466.

- `dance.py`: round 42's frozen rig (fz6_e28f) with W14c built into the solve and `_cand_replay`. With `CAND_REPLAY` set, `add_dancers` writes each dancer's recorded keys from `<CAND_REPLAY>/<bar0>_<bar1>/rec15.pkl` instead of solving. It then checks the rig as built against the recording at three frames, and stops if they don't fit.
- `dance_steps.py`: round 42's steps. The footwork plan the replay restores is `cache/dance_plan/0d365455daced2208fe8bc70.pkl`.
- `grip_rig.json`: the grip config of record, cfg/XG6E29.json.

Each file's sha256 is in the `.sha256` file beside it. `scratch/m5_animatic/pinroot_r42` is built from these three files and the unchanged files of pin 61ff588 (dance_body, dance_clones, dance_crowd, dance_scenes and the other configs). Its `PIN.json` carries the same sha256. `blender/m5_animatic.py` takes this pin for a shot in the eight windows (config/m5_animatic.json `class_replay`). It stops if a file's sha256 differs, or if the replay or joints file is missing. It never falls back to a fresh solve.

**For replay only, never for a new solve.** This `dance.py` still has the hold table's feedback fault (decisions 237): `hold_table.angle`'s drop is fed back with a loop gain over 2, so a wrist held in the table shakes at the frame rate by up to 5 mm. The installed poses had the shake taken out afterwards on the saved poses (the wrist pass, G13). A new solve on this code would bring it back. Fix the gain first (a lower gain, a damped step, or the drop solved per frame without feedback).

The poses themselves were solved on scratch/m5_candidate/root_gt and root_gtA (E25n and XG's code), then corrected on the saved poses: elbows, fingers, hands, let-gos and the wrist pass (production logs 216-220). Their records are in `renders/m3/dance/<window>/r42_G13/`.
