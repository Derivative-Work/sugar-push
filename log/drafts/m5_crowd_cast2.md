# Draft: M5, the crowd recast's follow-up: a young East Asian man and woman, the trousers' colours, figs 8, 23 and 43 out of every pool (for the lead agent to merge)

Written by the crowd-cast subagent, 2026-11-29, from decisions 89 (K1, K8, P4). Nothing committed. The lead reviews and
merges this into `log/production_log.md` and `log/decisions.md`. Open questions are at the end, from K9.

## Production log entry: M5, the crowd recast's follow-up (Blender 5.2.5; MPFB; Cycles on the CPU for the sheets, Eevee for S1.2)

**Plainly:**
- **K1, met.** A young East Asian man (fig 74) and woman (fig 75), built at 35 on the middle-aged texture and fitted
  to solve bodies as before.
  - Both read plainly adult at full size, front and 35°. Kept.
  - Recast onto three young light-skinned dancers of their own sex: 74 onto lead_W06b; 75 onto follow_W01a and
    follow_E03a.
  - Every count stays: young/middle/old 39/39/36, 57 dark-skinned, every sex x skin x band cell as before, the 2025
    four untouched.
  - The young third now has three East Asian dancers.
- **K8, met.** The crowd's trousers are denim, dark denim, black, grey or khaki. The skirts and suits are greys.
  - The tops keep part A2's colour cycle.
  - There are no pastel or green jeans in the lineup or in S1.2.
- **S1.2, re-dressed and re-rendered** from its own camera (Eevee 640x352, 81 frames, 195 s). The dressing's errors are
  unchanged by the recolour:
  - feet slide at most 0.03 cm more than the solve, and sit at most 0.23 cm off it;
  - joined hands are at most 0.71 cm further apart than solved (none over 1 cm);
  - no body goes through another across couples;
  - no limb goes deeper into a partner than solved;
  - no limb jump over 6 cm.
  - Verse 1's 346 to 399: 0.05 cm, 0.38 cm, 0.88 cm, none, none.
- **P4, done.** Figs 8, 23 and 43 are out of the 2015 perimeter's pool and of every crowd pool. Where, in section 3.
- **The superseded sheets and renders are archived first** (`archive/m5/crowd_cast/v4/`), as decisions 89 asks: the
  three review sheets, the cast file, and the S1.2 render, both windows' checks, the lineup and the faces renders.

### 1. K1: the young East Asian man and woman (`blender/m5_crowd_people.py`, parts j, k, l)

- **Built as decisions 89 asks:**
  - 35 years old (MakeHuman age 0.58), with MakeHuman's middle-aged East Asian skin texture;
  - race 0.9 East Asian;
  - fitted by m5_people's fit to a solve body;
  - generic MakeHuman faces, no face targets, nobody modelled on anyone;
  - outfits from the library's unbranded set.

| fig | sex | years | body (solve fig) | height (m) | worst bone | measures | weight, muscle | hair | outfit | dancers |
|---|---|---|---|---|---|---|---|---|---|---|
| 74 | M | 35 | 24 (1.81 m) | 1.777 | RightHandMiddle1 0.982 | 1.6% | 0.73->0.73, 0.53->0.57 | short04, black | male_casualsuit06 (white shirt), shoes02 | 1 |
| 75 | F | 35 | 27 (1.65 m) | 1.642 | Spine2 0.989 | 1.1% | 0.55->0.48, 0.40->0.39 | long01, black | male_casualsuit01 (dark shirt), shoes04 | 2 |

- **75's first build** (part k) was on fig 15's body, an East Asian woman of 68 with the most women solved on it.
  - It fitted at 3.3% (Spine1), over the 2% tolerance: fig 15 again, as 57 and 65's first builds.
  - Rebuilt on fig 27's body (an East Asian woman of 44): 1.1%.
  - Part k is kept in `renders/m5/crowd_cast/people/`; the merge takes the newest build.
- **The eye check** (decisions 80: any doubt fails), at full size (360x420 head renders, front and 35°, 85 mm from 1.25
  m), and their bodies in the lineup at full size:
  - **74:** a man of about 30 to 35. Long adult face, slicked-back hair, the faint lines of the middle-aged texture
    under the eyes, adult build at 1.78 m.
  - **75:** a woman of about 30 to 35. Adult face shape, defined brows, long black hair, a collared shirt and boots,
    adult build at 1.64 m.
  - I had no doubt about either.
  - The middle-aged texture did what the young one didn't: the earlier young East Asian faces (fig 8, and 63 at 32 and
    35 on the young texture) read early twenties.
  - Neither looks like anyone I recognise.
- **The band:** 74 and 75 are young by years (35, inside the young band's 22 to 35) on the middle-aged texture.
  - `config/m5_crowd_cast.json` new_people says `"band": "young"`, and `scripts/m5/crowd_cast.py` now takes a new
    person's band as cast (the texture's band otherwise). For every earlier new person the two agree.
- **The recast (`scripts/m5/crowd_cast.py --amend 74:1,75:2`):**
  - The accepted cast draws exactly as before. The late people (`rules.amend_only`: 74 and 75) are left out of the
    draw, and the draw's order counts candidates without them: 0 of 114 dancers differ from `archive/m5/crowd_cast/v4/m5_crowd_cast_v4.json`.
  - Then each late person is cast onto dancers of its own sex, skin and band, so every count stays:
    - not the 2025 four (taken as cast, K6);
    - never the partner's figure;
    - nobody already East Asian;
    - only from a figure worn more than once;
    - the transfer's fits first, then the most-worn figure, then the best fit;
    - the chosen dancers at least 6 m apart.

| dancer | role, sex | solve body | was | now | dressing | scale | limbs' worst | partner |
|---|---|---|---|---|---|---|---|---|
| lead_W06b | lead, M | 18 | 72 (young, mixed, 35) | 74 (young, East Asian, 35) | lbs | 1.0 | 4.1% | 55 (a young dark-skinned woman, 30) |
| follow_W01a | follow, F | 21 | 61 (young, Caucasian, 34) | 75 (young, East Asian, 35) | retarget | 1.036 | 4.3% | 68 (a middle-aged East Asian man, 46) |
| follow_E03a | follow, F | 37 | 61 (young, Caucasian, 34) | 75 (young, East Asian, 35) | retarget | 0.984 | 6.1% | 56 (a young dark-skinned man, 33) |

- **The mix after:**
  - every sex x skin x band cell as decisions 89 took it: women 9/10/10/10/8/9, men 10/10/9/10/11/8 (young dark,
    young light, middle dark, middle light, old dark, old light);
  - young/middle/old 39/39/36; dark 57, light 57.
  - Looks: African 51, Caucasian 28 (was 30), East Asian 18 (was 15), mixed 17 (was 18).
  - The young third: 19 dark-skinned (13 African, 6 African-mixed) and 20 light-skinned (8 Caucasian, 9 mixed, 3 East
    Asian).
  - 40 figures (18 library, 22 new); 62 dancers on new people.
  - The nearest repeat is 6.08 m.
  - Limbs: median 2.9%, worst 19.8% (A2: 6.9%, 21.6%).
  - 53 dancers by the transfer, 61 retargeted.

### 2. K8: the trousers' colours (`scripts/m5/crowd_trouser_masks.py`, `blender/m5_crowd_dress.py`)

- **Why the jeans went pastel and green:**
  - an outfit's texture is one atlas for the top and the trousers;
  - part A2's outfit cycle (`m4_crowd.Outfits`) turned the whole material's hue and lightness for every later wearer of
    an outfit;
  - the library figures' own build tints (`make_figures.tint`) had turned their jeans as well.
- **The masks** (`renders/m5/crowd_cast/masks/<asset>_trousers.png`, one per crowd outfit):
  - a box round the trouser pieces on the atlas;
  - inside it, the denim texels (blue, hue 180-245°, saturation over 0.06);
  - closed, grown 2 px and softened.
  - The skirt (female_elegantsuit01) and the suit (male_elegantsuit01) are by the box alone; the suit is all of it.
  - Checked by eye on every atlas (`renders/m5/crowd_cast/masks/masks.jpg`): every jeans piece is in, and every top is
    out.
- **The dressing** (`CrowdOutfits`, in place of `m4_crowd.Outfits`, crowd only; the class keeps its own colours):
  - the top keeps part A2's turn (`m4_crowd.tinted_hv`; the outfit's first wearer as made);
  - the trousers take the raw texture, before any tint, through a trouser tint of their own, mixed in by the mask
    (Hue/Saturation: hue turn, saturation, value):
    - denim (0, 1.0, 1.0);
    - black (0, 0, 0.22);
    - khaki (-0.486: denim's blue to khaki, 0.42, 1.15);
    - grey (0, 0, 0.72);
    - dark denim (0, 1.1, 0.55).
  - The skirt and the suit take greys: as made, black, grey, charcoal.
  - The trouser tints cycle over the crowd in name order, so neighbours differ.
- **By eye:**
  - in the lineup at full size, every crowd dancer's trousers are denim, dark denim, black, grey or khaki;
  - the seams at the waist and the tops are clean;
  - in S1.2's warm light they read as denim, grey, black and stone.
  - "Black" keeps denim's highlights, so it reads charcoal at full size (K10).
  - A small white patch at some ankles is the sock in shoes04's texture showing under the hem, not a mark.

### 3. P4: figs 8, 23 and 43 out of every pool

| where | what changed | read by |
|---|---|---|
| `config/m4_look.json` crowd.perimeter.figs | 8, 23 and 43 removed (25 figures to 22), its doc line says why | `blender/m4_crowd.py perimeter()`: the 2015 hall's tables, edge, bar and rail |
| `config/m4_look.json` crowd.cast_exclude | 8, 23 and 43 added, its doc line says why | `scripts/m4/crowd_layout.py pool_figs()`: A2's crowd casting, and the M5 crowd's pool (`scripts/m5/crowd_cast.py pool()`) |
| `config/m5_cast.json` exclude_from_crowd | 8, 23 and 43 added, its doc line says why | `scripts/m5/crowd_cast.py pool()` |
| `config/m5_crowd_cast.json` rules.exclude_eye_check | (already 8, 23 and 43, from the first pass) | `scripts/m5/crowd_cast.py pool()` |

- **Checked for other pools:**
  - every `config/*.json` list of figure numbers that held 8, 23 or 43 (only the perimeter's);
  - every script drawing from the library: `crowd_layout.pool_figs` (range 48 less the exclusions), `m4_crowd.perimeter`,
    `scripts/m4/figure_sizes.py` (measures all 48, draws nothing).
  - The class (`config/dance.json`), the hall's scale people (`config/ballroom.json`: 26, 29, 31, 35, 38, 41, 44 and
    the window's 2) and the clone donors (36, 25) never had them.
  - The rig's `config/crowd_rig.json` names A2's layout, whose figures are now only the solve record. The dressing reads
    `m5_crowd_cast.json` (decisions 89), so I left it alone.
- **The M5 crowd's pool is unchanged by this** (the three were already out), so the cast draws the same.

### 4. S1.2 re-dressed (`blender/m5_crowd_dress.py --what dress`)

As the first pass: the rig's crowd solve re-run for beats 8 to 20 (the saved poses, unchanged), the class at its start
pose dressed per `m5_cast.json`, the crowd by the transfer (53) or A2's retarget (61), checked on the keyed result.

| | S1.2, 164 to 244 (rendered) | verse 1, 346 to 399 |
|---|---|---|
| feet: stances; slide added, most; off the floor against the solve, most; flagged over 1 cm | 480; 0.03 cm; 0.23 cm; 0 | 419; 0.05 cm; 0.38 cm; 0 |
| joined hands: pairings; dressed apart, most; added over the solve's, most; over 1 cm | 86; 8.98 cm; 0.71 cm; 0 | 109; 9.18 cm; 0.88 cm; 0 |
| IK targets, most: wrists; ankles | 0.0; 0.24 cm | 0.0; 0.89 cm |
| bodies through bodies across couples, dressed; as solved | 0; 0 (closest 65.6 cm) | 0; 0 (closest 55.9 cm) |
| a limb deeper into the partner than solved (over 1 cm) | 0 | 0 |
| limb jumps over 6 cm: dressed; solved | none; none | knee 2, ankle 3; the same in the solve |

- The renders: `review/m5_crowd_dressed_S1.2.jpg` (three frames, the near floor and the east column at 2x) and
  `renders/m5/crowd_cast/S1.2/m5_crowd_dressed_S1.2.mp4`.

### 5. Commands

```
blender -b -t 2 --python blender/m5_crowd_people.py -- --only 74 --part j        # 58 s
blender -b -t 2 --python blender/m5_crowd_people.py -- --only 75 --part k        # 124 s (body 15, superseded)
blender -b -t 2 --python blender/m5_crowd_people.py -- --only 75 --part l        # 57 s (body 27)
blender -b --factory-startup --python blender/m5_crowd_people.py -- --merge
blender -b --factory-startup -t 3 --python blender/m5_crowd_dress.py -- --what faces --engine cycles --samples 24 --figs 74,75
.venv/bin/python -I scripts/m5/crowd_cast.py                                       # the accepted cast, reproduced (0 of 114 differ)
.venv/bin/python -I scripts/m5/crowd_cast.py --amend 74:1,75:2
.venv/bin/python -I scripts/m5/crowd_trouser_masks.py
blender -b --factory-startup -t 3 --python blender/m5_crowd_dress.py -- --what lineup --engine cycles --samples 16    # 114 s
blender -b --factory-startup -t 3 --python blender/m5_crowd_dress.py -- --what faces --engine cycles --samples 24     # 40 figures
blender -b --factory-startup -t 3 --python blender/m5_crowd_dress.py -- --what dress --shot S1.2 --poses s12 --frames 346-399 --no-render
blender -b --factory-startup -t 4 --python blender/m5_crowd_dress.py -- --what dress --shot S1.2 --poses s12 --size 640x352 --samples 16   # 70 s + 195 s
.venv/bin/python -I scripts/m5/crowd_cast_sheets.py lineup
.venv/bin/python -I scripts/m5/crowd_cast_sheets.py faces
.venv/bin/python -I scripts/m5/crowd_cast_sheets.py dressed S1.2
scripts/manifest.sh
```

Logs: `renders/m5/crowd_cast/logs/` (people_j, people_k, people_l, faces_k1, faces, lineup, dress_346_399, dress_S1.2).

### 6. The machine

- At 11:05: the GPU idle, 35 GB of RAM available, 82 GB of disk free.
- The rig agent's clone renders ran on the GPU until about 11:12.
- **My Blender processes:** at most 3 at once (two people builds, then the lineup, the faces and the verse 1 check).
- **The GPU:** only for the one S1.2 Eevee render (195 s, from 11:13). It started with no other Blender process
  running (checked: no other Blender, the GPU at 291 MiB). The lineup and faces renders ran on Cycles on the CPU.
- Disk: 81 GB free after; my additions about 80 MB (the v4 archive 56 MB moved from renders, the masks 0.3 MB, two
  people in the library).
- Time: about 15 minutes (11:05 to 11:20) of the hour and a half.

### 7. For `ai_changes`

- Nothing was generated.
- No model touched anything: 74 and 75 are MakeHuman figures built in Blender, and the recolour is a Blender shader on
  the library's textures.

### 8. Files

- **New, in git:**
  - `scripts/m5/crowd_trouser_masks.py`;
  - this draft;
  - in `archive/m5/crowd_cast/v4/`: `m5_crowd_cast_v4.jpg`, `m5_crowd_cast_faces_v4.jpg`,
    `m5_crowd_dressed_S1.2_v4.jpg`, `m5_crowd_cast_v4.json`, and the JSON of its renders (`S1.2/checks.json`,
    `render.json`, `S1.2_346-399/checks.json`, `lineup/lineup.json`, `faces/faces.json`).
- **Changed, in git:**
  - `blender/m5_crowd_dress.py`: `CrowdOutfits`, `two_tone`, BOTTOMS and GREYS, the faces' `--figs`;
  - `scripts/m5/crowd_cast.py`: `--amend`, rules.amend_only, a new person's band as cast;
  - `scripts/m5/crowd_cast_sheets.py`: the titles;
  - `config/m5_crowd_cast.json`: new people 74 and 75, rules.amend_only, the recast dancers with `amended_from`, the
    counts;
  - `config/m4_look.json`: crowd.perimeter.figs, crowd.cast_exclude;
  - `config/m5_cast.json`: exclude_from_crowd;
  - `review/m5_crowd_cast.jpg`, `review/m5_crowd_cast_faces.jpg`, `review/m5_crowd_dressed_S1.2.jpg`;
  - `MANIFEST.sha256`.
- **Large, git-ignored, in the manifest:**
  - `assets/figures/figures_m5_crowd.blend` (now figs 54 to 75);
  - `renders/m5/crowd_cast/`: people parts j, k, l and the fits, masks, lineup, faces, S1.2, S1.2_346-399, logs;
  - `archive/m5/crowd_cast/v4/` (the superseded S1.2 frames, lineup and faces renders, moved there).
- **Untouched:**
  - `blender/dance*.py`, `config/dance.json`, `config/crowd_rig.json`, `renders/m3/`, `renders/m5/crowd_solved/`,
    `config/m5_sequence.json`, `config/m5_cameras.json`;
  - the skin files, `figures.blend`, `figures_m5.blend`.

## Open questions (crowd cast, continued)

- **K9. 74 and 75 are young by years on the middle-aged texture.** `config/m5_crowd_cast.json` carries their band as
  young, and every reader takes the band from there (decisions 89). A reader that takes the band from the skin texture
  (as `people.json` and `config/m5_figure_skins.json` would) calls them middle-aged.
  - Add 74 and 75 to `m5_figure_skins.json` with the band as cast, or leave the skin files alone?
- **K10. "Black" trousers read charcoal:** the tint keeps denim's highlights. Deepen to a flat black (value 0.12 and
  less contrast), or keep charcoal as worn black denim?
- **K11. The 2015 perimeter in M5's camera-real wides:**
  - S1.2's render has the hall's own scale people at the tables but not part A2's perimeter extras (more people at the
    tables, at the floor's edge, at the bar and along the rail; `m4_crowd.perimeter`).
  - Those take A2's outfit cycle, pastel jeans included, and now draw from the pool without 8, 23 and 43.
  - Add the perimeter to the M5 wides with the crowd's trouser colours, or leave the edges as they are?
- **K12. Fig 2 is still in the perimeter's pool** (`config/m4_look.json` crowd.perimeter.figs). `m5_cast.json` keeps
  him out of the M5 crowd as the man in the window across the street (S7.4-S7.6). Take him out of the perimeter too?
