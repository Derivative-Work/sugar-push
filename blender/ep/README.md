# Ever Present people kit (vendored)

Copied unchanged on 2026-11-20 from `../all-systems-operational/blender/ep/` at commit 701009f (production log 3),
where it is published under MIT. Those files are themselves unchanged copies of Ever Present's at 726343c, and are still
byte-identical to Ever Present's HEAD (4da715a) today: `figlib.py` (poses), `gait.py` (walk cycle), `make_figures.py`
(builds the library with MakeHuman's MPFB), `stage_props.py` (drum kit, guitar, amps, mic stands, keyboard, piano),
`figure_sheet.py`, `motion_sheet.py`, and `gb.py` (grey-box helpers; Ever Present's `blender/lib/gb.py`).

The built library is `assets/figures/figures.blend` (Ever Present's figure library v6, file time 2026-11-14 21:21
-0500, sha256 `a587ce45…`, the same file All Systems Operational uses). Its textures are relative paths into
`assets/mpfb/assets_pack` and `assets/mpfb/clean`, copied beside it; the MPFB add-on zip is
`assets/mpfb/add-on-mpfb-v2.0.18.zip`. All three are git-ignored and listed in `MANIFEST.sha256`.

Licence: MIT, as published in All Systems Operational (its author relicensed these generic files under MIT on
2026-11-15). Ever Present's own repository stays private and all rights reserved; nothing else comes from it. Some
comments still mention Ever Present's sanctuary and congregation. Changes for this video are new files beside these,
logged; these files stay as copied.

All Systems Operational's later work on the same figures (FK/IK posing in armature space, palm and finger axes
measured on the mesh, wrist limits and a hand/forearm collision check: its `blender/perf.py`, `contact.py`,
`poses.py`) is not vendored yet. It is coupled to that video's kit (`aso_kit.py`), so the parts the partner dance needs
come across at M3 as new files, logged with their source commit.
