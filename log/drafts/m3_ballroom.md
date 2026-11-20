# Draft: M3 ballroom (for the lead agent to merge into the logs)

## Production log entry: 2026-11-20 — M3: the ballroom set, grey-box-plus, and its lighting board

- **Files (new):** `blender/ballroom.py` (the set, the light states, the props, the cameras, `build()` and the board
  CLI), `blender/ballroom_kit.py` (primitives, procedural "neglect" shaders, lights in named groups, render settings,
  linked people), `blender/ballroom_sheet.py` (contact sheets, PIL), `config/ballroom.json` (layout, year looks, light
  states, named props with positions, people for scale, camera presets, the board's tile list). Built in the frame of
  `config/world.json` (decisions 8), unchanged.
- **Reused code (MIT):** helpers copied into `ballroom_kit.py` with a docstring naming the source: from
  `blender/ep/gb.py` (vendored from All Systems Operational at 701009f) `rng` (same formula, so the streams equal
  `gb.rng`'s), `lin`, the flat material, box/cylinder/plane, the merged-mesh Builder, `look_rot`, `camera`; from
  `../all-systems-operational/blender/aso_kit.py` at 701009f the point/area lights, world colour, compositor bloom,
  render settings, `person`/`facing` and the linked-library loading; from its `scripts/board_sheet.py` the sheet layout.
  `gb.py` itself can't be imported in this repo: it reads `config/look.json` at import, which doesn't exist here.
- **Reference photos** (`assets/reference/1.jpg`–`6.jpg`, decisions 3): looked at as downscaled copies in the
  session scratchpad only, for vocabulary; not an input to anything, not on any sheet.
- **Command (board, props and both sheets):**
  `blender -b --factory-startup --python blender/ballroom.py -- --board --props`
  (Blender 5.2.4, Eevee, 960×540, 32 samples, AgX "Base Contrast", exposure +0.7, compositor bloom; it ends by running
  `.venv/bin/python -I blender/ballroom_sheet.py renders/m3/ballroom`). Output: `renders/m3/ballroom/board/<view>_<year>_<state>.png`
  (37), `renders/m3/ballroom/props/<camera>_<year>.png` (20), `renders/m3/ballroom/times.json` (every render time,
  build stats, bulb counts, the lane check), `renders/m3/ballroom/render.log`; sheets `review/m3_ballroom.jpg`
  (1464×4092, 0.67 MB: 11 views × 2015/2025/2026, then the dark states) and `review/m3_ballroom_props.jpg`
  (1464×2220, 0.29 MB: 20 close-ups). Renders are git-ignored (33 MB): run `scripts/manifest.sh`.
- **Times:** 30.3 s wall for the whole run (GPU shared with the dance part; 1.4 GB in use before). Build 1.3–1.7 s
  a year (424 / 406 / 405 objects, 149 / 140 / 128 lights for 2015 / 2025 / 2026). 57 renders, 0.3–1.7 s each
  (mean 0.41 s; the first of each year is the slowest, shader compile). Eevee on the GPU is not
  bit-deterministic: a rerun of the same command gives the same pictures with different PNG hashes.
- **Seeds:** main 41 (`config/seeds.json`, unchanged) through named streams (`config/ballroom.json` `rng_streams`):
  `ballroom_arch_bulbs`, `ballroom_sconce_bulbs`, `ballroom_string_bulbs`, `ballroom_chandelier_bulbs`,
  `ballroom_wall_sconces`, `ballroom_carpet_patches`, `ballroom_tape`, `ballroom_tables`, `ballroom_blinds`,
  `ballroom_bottles`, `ballroom_tapes`, `ballroom_facade`, `ballroom_mezz_clutter` (procedural textures take
  fixed offsets in the code; the people are listed by index in the config). Every bulb
  draws once per stream, so a bulb out in 2015 stays out in 2025 and 2026; patches, tape, bare tables and lit facade
  windows are drawn the same way and grow or shrink monotonically with the year.
- **The hall** (20 × 32 × 10 m, world.json): long plank floor (z 0) with scuffs and wear strongest mid-floor; carpeted
  surround (z 0.18) with 12 round tables in burgundy cloths and 48 banquet chairs; plum upper walls, near-black under
  the mezzanine, faded and water-stained; cream ceiling with beams and a cornice, stained; the mezzanine on −X, +X, −Y
  (deck 4.2) with a gilded frieze (rosette rings round 42 bulb sconces, C-scrolls, leaf sprays, dentils, egg-and-dart;
  procedural bump and AO grime), a pipe rail and thin bars; the proscenium (opening ±5 m, top 7 m) in a moulded gilt
  surround swept along the arch, 79 bulbs, a cartouche; stage with screen, black drapes, legs and border, a covered
  piano, steps; 6 + 5 tall windows with red tied-back drapes (+X street side) or drawn drapes (−X alley), radiators,
  candle sconces between; 16 arched upper windows with blinds at odd heights; a straight stair up the −X wall to the
  mezzanine's end at y 9; the bar in the −X/−Y corner (back bar, label-less bottles, cooler, pendants, four stools);
  a two-tier chandelier (24 bulbs); four ceiling fans; speaker stacks; string lights: four strands across the hall and
  swags along every rail (215 bulbs); lamp cans on the −Y rail and a pipe near the stage; a lobby behind the door.
  Outside: the street 5.2 m below (the hall is upstairs), a brick facade across it at x 27 with 48 windows, street
  lamps, the apartment (a real room behind one opening), an alley wall, a night sky.
- **Props** (positions in `config/ballroom.json` `props`; handles in `build()["objects"]`, points in `["points"]`):
  the door (lever handle, kick plate; opens with `set_door`), the EXIT sign (battery: lit when the hall's power cuts),
  the door card (`assets/gen/tex/door_sign.png` if the overlay kit has rendered it, else a placeholder card "COVER /
  +$3/mo"; at this run, the placeholder), the coat rack and her teal coat (dust on the shoulders by year; two other
  coats in 2015, one in 2025, none in 2026), the envelope in the pocket ("NAL NOTICE"), the doorman's podium, the
  camcorder on a tripod in the +X/+Y corner (red tally, never off), the back-room door (ajar 0.3 from 2025) on five
  units of labelled tapes under a cold tube, a caged bulb over it, the DJ booth on the stage (laptop, controller, a
  small monitor turned to the DJ with a placeholder figure, headphones, gooseneck lamp), the wall clock (−X upper wall,
  hands 9:00 / 1:00 / 4:00 or `set_clock`), the folding chair at the floor's −X edge in line with the main lane, the
  fogged street window, the apartment window (dark 2015, faint blue 2025, blue with one seated figure 2026, lit in
  every state), the roller banner (blank, unrolls 0..1 with `set_banner`; rig present from 2026), her phone (dark_phone
  only).
- **Light states** (`apply_state`, keyable with `frame=`): `lit`; `lights_cut` (the hall's mains off; street, EXIT,
  the DJ laptop's green page, the tally and the apartment stay; the street's glow through the +X windows rises to full);
  `dark_phone` (everything off but the phone, the tally and the apartment window). Tested: keyed lit at frame 100 and
  cut at 101 gives 138 then 17 lights on; the clock keyed 1:00 → 4:00 interpolates (2:30 at the midpoint).
- **Findings:**
  - **Neglect by year (bulbs on / cold LED / out):** frieze 31/0/11, 15/9/18, 6/11/25; arch 70/0/9, 34/18/27,
    10/27/42; chandelier 21/0/3, 12/7/5, 4/11/9; strings 208/0/7, 120/62/33, 51/108/56. Light goes 2015 tungsten
    `#ffad62` with sodium street lamps, 2025 neutral with LED street lamps, 2026 cold `#b4c2da` fill.
  - **Lane check:** no set geometry in any dance lane's space (|x| < 3.4, |y − lane| < 1.0, z 0.01–2.6) in any year
    (`lane_check()`, by vertex). The banner hangs at y 1.2, z ≥ 3.1 when unrolled.
  - **Build speed:** the first build took 94 s, 77 s of it in `bmesh.ops.create_uvsphere` (75 ms a call on a growing
    mesh); primitives now come from cached unit shapes: 1.3–1.7 s.
  - **Review fixes before the final run** (five 16-sample passes, scratch, not kept): frieze medallions read as
    eyes → rosette rings and scrolls; the gilt read black (near-pure metal with nothing bright to reflect) → gold paint
    (metallic 0.62 − 0.35 × dulling) with AO grime; the carpet read white at grazing angles (sheen) → sheen 0.04; the
    door/coat corner and the camcorder corner were nearly black → a bare bulb under the mezzanine by the door, sconces
    on the stage wall and in the corner, a caged bulb over the back-room door; the DJ view showed the laptop's back and
    a curtain leg → over-the-shoulder camera, legs moved to the proscenium edges; the banner roller crossed the 2026
    overhead → hung at y 1.2; the street window showed lit rectangles with no facade and fog over the whole pane → a
    fill on the facade, fog in the lower 0.85 m; the street glow made floor patches while the hall was lit → its own
    group at 0.12 when lit; the envelope's text was mirrored; the phone's light self-shadowed (no face lit) → no shadow.
  - **Against the reference's mood:** the 2015 hall has its warmth and vocabulary (bulb-lit arch, gilt frieze over
    plum, string lights, glossy planks, red drapes, tables in red cloths) at night instead of daylight; the layout is
    our own (door at the −Y end's +X side, bar in the −X/−Y corner, stair at the stage end, DJ on the stage, clock on a
    side wall, our own frieze and arch). 2025–26 read colder, dimmer and dirtier; the stains read on the ceiling and
    walls in the wides, the dust on the coat and fan blades in close-ups. Still too clean in places for a final look
    (crisp CG edges, uniform cloths): left to the M4 look test.
- **Guardrails:** no signs, logos or names but the generic EXIT, the envelope's "NAL NOTICE" and the door card
  (overlay or placeholder); shopfronts and laptops are blank; the people are library adults (no children); the motifs
  sit in the set at their positions, unlabelled.
- **People for scale** (linked from `assets/figures/figures.blend`): 31, 38, 26, 44, 35, 41, 29 at tables, the bar
  and the mezzanine (seven in 2015, five in 2025, three in 2026), 17 in the apartment (2026). None is in the dance
  part's cast (`config/dance.json`: 3, 9, 11, 13, 14, 15, 16, 19, 20, 21, 24, 27, 32, 37, 46).
- Nothing written to `assets/gen/ballroom/` (the text is Blender geometry, no textures needed).

## Proposed decisions (for log/decisions.md)

1. **The hall is upstairs.** The street is 5.2 m below the floor, so the apartment across it sits level with the
   hall's windows and S2.6, S7.4 and S12.3 look straight across at it (the reference's windows also look out at
   tree-top height).
2. **+X is the street wall** (tied-back drapes, the facade plate at x 27); the −X windows face an alley with drapes
   drawn, so one side of the hall carries the outside world.
3. **The clock is on the −X upper wall,** above the mezzanine rail between arched windows: it shows in the wide from
   the entrance (S1.2, S8.2, S11.7) and from the stage end with the EXIT sign (S6.7); over the arch or the door it could
   only serve one of them.
4. **The banner** hangs over the slot, parallel to it at y 1.2 (just beyond the main lane), facing the entrance, its
   roller there only from 2026. Across the slot's end facing the slot camera is the alternative (open question 1).
5. **States:** the hall's power fails in `lights_cut`, not the street's (window light for the S9.7 silhouettes; the
   EXIT sign stays on its battery); `dark_phone` is the area-wide dark ("a day, a night, no lights"): street and EXIT
   off; the apartment window and the camcorder's tally stay on (brief: the window never goes dark; the camera never
   stops). Their glow lights nothing in the hall.
6. **2025's apartment window is lit faintly and empty;** the brief only fixes 2015 (dark) and 2026 (blue, one still
   figure).
7. **Neglect is cumulative and light cools by replacement:** dead bulbs stay dead, and the gaps fill with cold LEDs
   (the street lamps go from sodium to LED the same way), so the year's colour shift has a cause in the room.
8. **The DJ works on the stage, house left**, with the laptop and monitor turned to him; S2.5/S5.6 are over his
   shoulder (screen, monitor, the floor beyond), S9.6 from the floor up at his face (`dj_face`).
9. **The board opens up the dark states** (+1.3 stops for `lights_cut`, +1.0 for `dark_phone`) so they can be
   judged; the grade at M4 decides.
10. **`blender/ep/gb.py` is copied from, not imported** (it needs a `config/look.json` this repo doesn't have); the
    lead may prefer to add a `config/look.json` so the dance part and the ballroom can share it.

## Open questions for the human

1. The banner: over the slot facing the entrance (now), or across the slot's end, facing down the slot?
2. Should the tally light show in the break's darkness (S9.9), or does the phone stay the only light on screen?
3. The hall upstairs over a street (decision 1): fine for the S9.1 exterior?

## Unfinished / for the other parts

- The DJ, doorman, the dancers and the crowd are the dance part's; positions are in `config/ballroom.json` (`dj`,
  `doorman`, `instructor`) and in `build()["points"]`.
- The laptop's green page and the monitor's feed are emissive placeholders; the overlay kit's renders can replace
  them (no file names agreed yet; the door card already picks up `assets/gen/tex/door_sign.png`).
- Not built here: rain on the windows and the hall from outside (S9.1), the windowless building (S9.3), the corridor
  that wasn't there (S11.5).
