# Draft: M5, the crowd recast younger and dressed on the solved motion (for the lead agent to merge)

Written by the crowd-cast subagent, 2026-11-29, from decisions 86 (question 117, proposal 175). Nothing committed. The
lead reviews and merges this into `log/production_log.md` and `log/decisions.md`. Proposals and open questions (K1 on)
are at the end.

## Production log entry: M5, the crowd's recast and dressing (Blender 5.2.5; MPFB; Cycles on the CPU for the sheets, Eevee for S1.2)

**Plainly:**
- **The mix, met.**
  - Before: 5 young, 51 middle-aged, 58 old, and no dark-skinned dancer under middle age.
  - After: 39 young, 39 middle-aged, 36 old. That is 19, 19 and 19 dark-skinned and 20, 20 and 17 light-skinned.
  - 57 of 114 dancers are dark-skinned.
  - In each sex, each band is about half dark (table 3).
  - Every dancer keeps their role, sex, solve body and A2's height.
- **The young are 28 to 35 years old** (MakeHuman age 0.525 to 0.58). Every new person is 28 or over.
  - The eye check failed five new people (two of them twice) and three library figures. The people were rebuilt older
    and the figures left out (section 5).
- **Looks:** 51 African, 30 Caucasian, 15 East Asian and 18 mixed.
  - The 13 mixed-role dancers cover every band and both skins.
  - The 2025 four couples use eight different figures.
- **20 new MPFB people,** figs 54 to 73 (odd numbers women), in `assets/figures/figures_m5_crowd.blend`.
  - Each is built on a solve body with m5_people's fit, its worst bone 0.4 to 2.3% off.
  - They dress 62 of the 114 dancers.
  - 18 library figures dress the other 52. Fig 2 is out (the window across the street), and so are figs 8, 23 and 43
    (the eye check).
- **Fit, inside A2's tolerance:**
  - every dancer is at A2's height;
  - every scale is inside A2's range, 0.816 to 1.088;
  - every limb is within max(10%, A2's own deviation for that dancer). The median is 2.5% against A2's 6.9%, and the
    most 19.8% against A2's 21.6%.
  - 54 dancers wear the person on the solve rig (the transfer, "lbs"). 60 are retargeted.
- **The dressing on the solved motion, met.** The rig's own crowd solve was re-run per window and saved bone by bone.
  - It reproduces the rig's export to 0.0 mm away from a span's first 24 frames.
  - On S1.2 (164 to 244):
    - planted feet slide at most 0.03 cm more than the solve, and sit at most 0.23 cm off it;
    - joined hands are at most 0.71 cm further apart than the solve has them (none over 1 cm);
    - nothing goes through anything across couples, dressed or as solved;
    - no limb goes deeper into a partner than solved;
    - no limb jump over 6 cm.
  - On verse 1's 346 to 399, where my solve equals the export: 0.05 cm, 0.38 cm, 0.88 cm, none, none, and the solve's
    own jumps only.
- **Renders:**
  - S1.2 rendered from its camera, Eevee at 640x352, 81 frames (`review/m5_crowd_dressed_S1.2.jpg`,
    `renders/m5/crowd_cast/S1.2/m5_crowd_dressed_S1.2.mp4`);
  - the lineup (`review/m5_crowd_cast.jpg`);
  - a faces sheet (`review/m5_crowd_cast_faces.jpg`).
- **Not done or not met:**
  - No young East Asian dancer: every MakeHuman young East Asian face tried read too young (K1).
  - `people.json`'s skin and age are still A2's, so the camera plan's dark-in-view check is stale for the crowd (K2).
  - S1.2's crowd motion (beats 8 to 12) isn't in the rig's export (K3).

### 1. Where the poses live, and the solve re-run (`blender/m5_crowd_poses.py`)

- **The rig's crowd export holds only keypoints:**
  - `renders/m5/crowd_solved/<span>/joints.npz`: 66 points per dancer per frame, from beat 16.
  - The bone rotations exist only inside the solve: each dancer's `dance_body.Rec` keys 24 bones and the hips' place,
    and the fingers are posed once.
- **So the rig's own solve is re-run for a window,** read-only, exactly as `dance_crowd.solve` runs it:
  - `CrowdFloor` from each group's cached footwork plan (the plan caches matched: no plan was rebuilt);
  - contacts on, and round 29's hold rules as the rig has them.
  - Saved per dancer: the keyed bones' quaternions and hips' location per frame, every other bone's static basis, the
    arm scales (`scale_arms`) and the 66 keypoints.
- **The window:** beats 8 to 20 (frames 164 to 400). That covers S1.2 (164 to 244, before the rig's export starts at
  322) and an overlap with verse 1.
  - Eight groups in four Blender processes, 19 to 28 s a group.
- **Against the rig's export,** frames 322 to 400:
  - identical (0.0 mm) from about frame 346 to 399;
  - up to 15.4 cm apart over 322 to 345, the first 24 frames of the export's own span. Its solve starts at 322 with a
    12-frame lead-in; mine has been running since 164.
  - The edge transient is the export's, not a dressing error. For S1.2 there is no export to compare with.
- **The re-posed solve rigs** in the dressing scene match the saved keypoints to 0.02 mm (the 12 joints both define as
  bone heads).

### 2. The new people (`blender/m5_crowd_people.py`, `assets/figures/figures_m5_crowd.blend`)

- **The method is `blender/m5_people.py`'s, imported:**
  - each person starts from the solve body's stored spec (gender, height, weight, muscle and proportions macros);
  - the casting gives the race mix, age, MakeHuman skin of that age band, hair, eyebrows and outfit;
  - `m5_people.fit` fits height by a secant, then damped Gauss-Newton over every measure and bone, holding weight and
    muscle near the body's, then a short polish;
  - `m5_people.build_person` builds it.
- **Built in parallel parts** (`renders/m5/crowd_cast/people/part_*.blend`, absolute paths). `--merge` appends the
  newest build of each person into the library, relative paths, one collection `fig_<nn>_stand` each, the spec as
  "person". `figures.blend` and `figures_m5.blend` are untouched.
- **Bodies:** each is fitted to a class body the crowd is solved on (people.json `solve_fig`). Wherever that body
  carries the same-sex dancer, the person dresses them by the transfer at 1 to 2%.
- **Faces:** MakeHuman's generic faces, no face targets, nobody modelled on anyone.
- **Outfits:** the library's own unbranded set:
  - MakeHuman's printed name is cleaned from the five outfits that had it (`assets/mpfb/clean`);
  - the skirt only with the black ankle boots (make_figures' rule);
  - no crop top, overalls or denim mini-skirt;
  - in the hall, re-tinted by outfit with A2's `Outfits` cycle, the class's outfits counted first.

| fig | sex | years | look | skin texture | body (solve fig, m) | height (m) | worst bone (all) | measures | weight, muscle | hair | outfit | dancers |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 54 | M | 28 | african | young_african_male | 20 (1.89) | 1.895 | LeftHandMiddle1 0.981 | 0.007 | 0.75->0.74, 0.36->0.39 | short04 | male_casualsuit02, shoes05 | 4 |
| 55 | F | 30 | african | young_african_female | 9 (1.67) | 1.659 | Spine 0.988 | 0.012 | 0.61->0.52, 0.50->0.50 | ponytail01 | male_casualsuit06, shoes04 | 3 |
| 56 | M | 33 | african | young_african_male | 16 (1.68) | 1.672 | RightHandIndex3 1.023 | 0.007 | 0.54->0.57, 0.35->0.35 | None | male_casualsuit06, shoes01 | 3 |
| 57 | F | 33 | african | young_african_female | 21 (1.70) | 1.688 | Spine1 1.016 | 0.016 | 0.53->0.50, 0.39->0.25 | afro01 | male_casualsuit03, shoes02 | 3 |
| 58 | M | 32 | mixed | young_african_male | 18 (1.76) | 1.753 | LeftHandIndex3 1.014 | 0.007 | 0.38->0.38, 0.37->0.38 | short03 | male_casualsuit04, shoes06 | 3 |
| 59 | F | 32 | mixed | young_african_female | 37 (1.61) | 1.595 | Spine 0.978 | 0.022 | 0.56->0.49, 0.45->0.26 | long01 | female_casualsuit01, shoes05 | 3 |
| 60 | M | 30 | caucasian | young_caucasian_male2 | 24 (1.81) | 1.802 | RightHandThumb1 1.011 | 0.006 | 0.73->0.73, 0.53->0.54 | short01 | male_casualsuit05, shoes02 | 3 |
| 61 | F | 34 | caucasian | young_caucasian_female | 21 (1.70) | 1.698 | Spine1 1.018 | 0.018 | 0.53->0.51, 0.39->0.28 | long01 | male_casualsuit01, shoes04 | 4 |
| 62 | M | 35 | mixed | young_caucasian_male | 16 (1.68) | 1.660 | RightHandIndex3 1.012 | 0.009 | 0.54->0.56, 0.35->0.34 | short04 | male_casualsuit01, shoes04 | 3 |
| 63 | F | 41 | asian | middleage_asian_female | 27 (1.65) | 1.647 | RightUpLeg 0.996 | 0.004 | 0.55->0.53, 0.40->0.41 | long01 | male_casualsuit05, shoes06 | 2 |
| 64 | M | 43 | african | middleage_african_male | 20 (1.89) | 1.887 | LeftHandMiddle1 0.981 | 0.006 | 0.75->0.77, 0.36->0.37 | short01 | male_elegantsuit01, shoes03 | 3 |
| 65 | F | 41 | mixed | middleage_caucasian_female | 27 (1.65) | 1.627 | Spine1 1.016 | 0.016 | 0.55->0.53, 0.40->0.39 | long01 | male_casualsuit02, shoes01 | 2 |
| 66 | M | 47 | caucasian | middleage_caucasian_male | 18 (1.76) | 1.757 | LeftHandThumb1 1.008 | 0.005 | 0.38->0.39, 0.37->0.37 | short04 | male_casualsuit02, shoes06 | 3 |
| 67 | F | 43 | caucasian | middleage_caucasian_female | 9 (1.67) | 1.668 | Spine 0.989 | 0.011 | 0.61->0.61, 0.50->0.52 | bob01 | female_elegantsuit01, shoes03 | 2 |
| 68 | M | 46 | asian | middleage_asian_male | 24 (1.81) | 1.785 | LeftHandIndex3 1.019 | 0.012 | 0.73->0.73, 0.53->0.56 | short01 | male_casualsuit06, shoes05 | 4 |
| 69 | F | 46 | african | middleage_african_female | 21 (1.70) | 1.702 | Spine1 1.010 | 0.010 | 0.53->0.49, 0.39->0.37 | long01 | male_casualsuit05, shoes05 | 3 |
| 70 | M | 61 | caucasian | old_caucasian_male | 32 (1.72) | 1.742 | LeftHandMiddle1 1.018 | 0.015 | 0.51->0.52, 0.47->0.47 | short01 | male_casualsuit03, shoes01 | 4 |
| 71 | F | 35 | caucasian | young_caucasian_female2 | 9 (1.67) | 1.672 | LeftShoulder 0.989 | 0.011 | 0.61->0.56, 0.50->0.49 | long01 | male_casualsuit06, shoes02 | 3 |
| 72 | M | 35 | mixed | young_caucasian_male | 18 (1.76) | 1.738 | LeftHandIndex1 0.991 | 0.009 | 0.38->0.40, 0.37->0.38 | short04 | male_casualsuit03, shoes05 | 4 |
| 73 | F | 35 | mixed | young_caucasian_female | 37 (1.61) | 1.604 | Spine 0.982 | 0.018 | 0.56->0.52, 0.45->0.33 | long01 | male_casualsuit01, shoes04 | 3 |

- **Fit:**
  - 19 of 20 are within the 2% tolerance on every measure and bone.
  - Fig 56 is 2.26% off on one finger bone (RightHandIndex3), like the class's fig 50 at 2.2%.
  - On the eleven measures the crowd's fit uses, 0.4 to 2.2%.
  - **Muscle fell for four women** (57, 59, 61, 73: 0.39-0.45 down to 0.25-0.33) as the fit took back what race and
    age did to the arms and spine. They are slimmer than their bodies; checked by eye as adult builds (section 5).
- **The build history** (every part kept in `renders/m5/crowd_cast/people/`; the merge takes the newest):
  - parts a, b and c: the first 17 (54 to 70);
  - d: 57 and 65 refitted off body 15. Fig 15 is a woman of 68, and the young builds on her came out 4.5% and 4.2% off
    (Spine, hips), 3% short, with weight down to 0.52 and 0.41;
  - e and f: 61, 62, 63, 65 and 68 rebuilt older after the eye check (section 5);
  - g: 72, in place of library fig 8;
  - h and i: 63 and 65 moved to the middle band, and 71 and 73 added as young light-skinned women.
  - Each change's reason is in `config/m5_crowd_cast.json` new_people (`_v1`, `_v2`, `_body_v1`, `_why`).

### 3. The casting (`scripts/m5/crowd_cast.py`, `config/m5_crowd_cast.json`)

- **The pool:**
  - part A2's (`crowd_layout.pool_figs`: figs 0 to 47, less the class's bodies, the hall's scale people, the clone
    donors and the figures recast out of the dance);
  - less `m5_cast.json` exclude_from_crowd (fig 2);
  - less the eye check's 8, 23 and 43;
  - plus figs 54 to 73.
  - Only fig 8 was young in A2's pool.
- **The fit is A2's `crowd_layout.fit`, unchanged:**
  - "lbs" (the transfer onto the solve rig) for a same-sex skeleton with every measure within 5%;
  - otherwise "retarget", the person's own skeleton scaled uniformly to A2's target height. So every dancer keeps A2's
    height exactly (0.000 m change).
  - Kept within A2's tolerance:
    - the scale inside A2's range (0.815 to 1.10);
    - the limbs (thigh, shin, upper arm, forearm, the three spine bones together, shoulders, hips; scaled) within
      max(10%, A2's own limb deviation for that dancer).
  - Reported per dancer:
    - the limbs' worst;
    - the worst bone ratio over crowd_layout's SIZE_KEYS. Over 10% for 22 dancers, all Spine2 (17) or Neck (5) on a
      cross-sex retarget: the men's and women's skeleton templates split the spine differently, as A2's 0.47 did.
- **The targets:**
  - per sex, skin and band, about a third per band and half dark:
    - women 9/10/10/9/9/9 (young dark, young light, middle dark, middle light, old dark, old light);
    - men 10/10/9/10/10/9.
  - Two groups have their own targets, so neither maps to one look:
    - the 13 mixed-role dancers (6 women leading, 7 men following): one in every skin and band, two young light men;
    - the 2025 floor's four couples (seen together from S5.8 to S6.9), with no figure twice among them.
- **The order:**
  - the groups first, then the most constrained dancers, then a seeded order (`config/seeds.json` m5_crowd_cast, 3101:
    a new stream);
  - each dancer takes the figure that best weighs:
    - its cell's shortfall;
    - a repeat within 6 m on the floor;
    - the figure's uses (at most 5);
    - the fit (the transfer preferred);
    - never the partner's figure;
  - then 40,000 swap tries between same-sex dancers. A swap keeps every figure's uses, so the counts stay; the groups'
    cells stay. Swaps are kept where they space repeats further on the floor and in A2's four repeat cameras, or fit
    better.
- **The result:**
  - 38 figures (18 library, 20 new);
  - 100 of 114 dancers on a different figure;
  - the nearest repeat 6.08 m apart on the floor, none under 6 m;
  - limbs median 2.5% (A2: 6.9%), most 19.8% (A2: 21.6%). 15 dancers are above A2's own deviation for them, all within
    10% (the most 7.4%).
- **The 2025 four** (seen together from S5.8 to S6.9), drawn first with their own target (5 women, 3 men; half dark;
  every band):
  - W05a: a middle-aged dark-skinned woman (fig 19, 40) leading a middle-aged dark-skinned man (fig 30, 57). The woman
    leading a man that decisions 44 asks for;
  - W06a: a young light-skinned man (fig 60, 30) leading a middle-aged East Asian woman (fig 63, 41);
  - W09a: a young light-skinned woman (fig 61, 34) leading an old dark-skinned woman (fig 33, 63);
  - E07a: an old light-skinned man (fig 70, 61) leading a young dark-skinned woman of mixed look (fig 59, 32).
  - Four of the eight are dark-skinned: three young, three middle-aged, two old; every figure different (K6).
  - An earlier draw (archived as v3, below) had six of eight dark-skinned and four old, because the mixed-role group
    was drawn first. The 2025 four now go first.

**Table 3, the mix before and after** (band by the skin texture, as people.json's age; light includes East Asian):

| | young dark | young light | middle dark | middle light | old dark | old light | dark in all |
|---|---|---|---|---|---|---|---|
| before, all 114 | 0 | 5 | 22 | 29 | 39 | 19 | 61 |
| before, women (56) | 0 | 0 | 12 | 24 | 10 | 10 | 22 |
| before, men (58) | 0 | 5 | 10 | 5 | 29 | 9 | 39 |
| after, all 114 | 19 | 20 | 19 | 20 | 19 | 17 | 57 |
| after, women (56) | 9 | 10 | 10 | 10 | 8 | 9 | 27 |
| after, men (58) | 10 | 10 | 9 | 10 | 11 | 8 | 30 |
| after, mixed-role (13) | 2 | 3 | 2 | 2 | 2 | 2 | 6 |

- **Ages:** 28 to 70.
  - The young are 28 to 35: 54 (28), 55 (30), 60 (30), 58 (32), 59 (32), 56 (33), 57 (33), 61 (34), and 62, 71, 72
    and 73 (35).
  - Middle is 39 to 57 (library 0, 5, 7, 12, 19, 30, 45 and new 63 to 69).
  - Old is 59 to 70.
- **Looks:** African 51, Caucasian 30, East Asian 15 (library 1, 7, 45; new 63, 68), mixed 18 (58, 59, 62, 65, 72,
  73).
- **The young third:**
  - 19 dark-skinned (African, or African-mixed);
  - 20 light-skinned (Caucasian, or mixed with East Asian or African ancestry);
  - East Asian only in two mixed looks (62 and 72, 30-35% East Asian) (K1).

**The cast table** (every crowd dancer; * a new person; "was" is A2's figure, band and skin; the dressing's method,
scale and height; the limbs' worst deviation; the worst bone ratio over SIZE_KEYS):

| slot | role | sex | band (years) | skin | look | figure | was | dressing | scale | height (m) | limbs: worst (ratio dev) | worst bone ratio |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C0 | lead | F | middle (41) | light | mixed | 65* | 5 (middle, dark) | retarget | 1.0787 | 1.755 | spine 0.125 | 1.366 (Neck) |
| C0 | follow | M | middle (39) | light | caucasian | 0 | 8 (young, light) | retarget | 0.983 | 1.65 | spine 0.185 | 1.447 (Spine2) |
| C1 | lead | M | middle (47) | light | caucasian | 66* | 42 (old, dark) | lbs | 1.0 | 1.755 | ForeArm 0.005 | 1.005 (ForeArm) |
| C1 | follow | F | middle (49) | light | asian | 7 | 39 (old, light) | retarget | 1.057 | 1.615 | spine 0.018 | 0.959 (Spine) |
| C3 | lead | F | old (62) | dark | african | 47 | 5 (middle, dark) | retarget | 0.9184 | 1.675 | spine 0.145 | 1.401 (Neck) |
| C3 | follow | F | old (63) | dark | african | 33 | 45 (middle, light) | retarget | 0.8515 | 1.68 | UpLeg 0.029 | 1.053 (Neck) |
| E01a | lead | M | middle (55) | dark | african | 12 | 12 (middle, dark) | retarget | 0.942 | 1.888 | Leg 0.046 | 0.940 (Neck) |
| E01a | follow | F | young (30) | dark | african | 55* | 23 (middle, light) | lbs | 1.0 | 1.67 | Leg 0.006 | 0.988 (Spine) |
| E01b | lead | M | middle (46) | light | asian | 68* | 42 (old, dark) | lbs | 1.0 | 1.807 | shoulders 0.006 | 0.988 (height) |
| E01b | follow | F | young (33) | dark | african | 57* | 45 (middle, light) | lbs | 1.0 | 1.701 | shoulders 0.005 | 1.016 (Spine1) |
| E02a | lead | M | young (35) | light | mixed | 62* | 22 (old, dark) | retarget | 1.0881 | 1.807 | UpLeg 0.070 | 0.930 (UpLeg) |
| E02a | follow | F | old (63) | light | asian | 1 | 19 (middle, dark) | retarget | 1.0235 | 1.701 | UpLeg 0.056 | 0.919 (Neck) |
| E02b | lead | M | old (61) | light | caucasian | 70* | 30 (middle, dark) | lbs | 1.0 | 1.717 | shoulders 0.007 | 1.015 (height) |
| E02b | follow | F | young (35) | light | mixed | 73* | 7 (middle, light) | lbs | 1.0 | 1.615 | ForeArm 0.010 | 1.018 (Neck) |
| E03a | lead | M | young (33) | dark | african | 56* | 28 (old, dark) | retarget | 1.0498 | 1.755 | UpLeg 0.057 | 0.943 (UpLeg) |
| E03a | follow | F | young (34) | light | caucasian | 61* | 43 (middle, light) | retarget | 0.951 | 1.615 | hips 0.020 | 1.024 (Neck) |
| E03b | lead | M | young (28) | dark | african | 54* | 6 (old, dark) | lbs | 1.0 | 1.888 | shoulders 0.007 | 0.993 (shoulders) |
| E03b | follow | F | young (35) | light | caucasian | 71* | 47 (old, dark) | lbs | 1.0 | 1.67 | shoulders 0.011 | 1.012 (shoulders) |
| E04a | lead | M | old (67) | dark | african | 40 | 40 (old, dark) | retarget | 1.0041 | 1.807 | UpLeg 0.067 | 0.933 (UpLeg) |
| E04a | follow | M | young (35) | light | mixed | 72* | 0 (middle, light) | retarget | 0.9784 | 1.701 | spine 0.153 | 1.396 (Spine2) |
| E04b | lead | M | middle (57) | dark | african | 30 | 4 (old, dark) | retarget | 1.0362 | 1.802 | Leg 0.172 | 1.443 (Spine2) |
| E04b | follow | F | old (62) | dark | african | 47 | 5 (middle, dark) | retarget | 0.905 | 1.651 | hips 0.032 | 1.068 (Neck) |
| E05a | lead | M | old (59) | light | caucasian | 10 | 8 (young, light) | lbs | 1.0 | 1.675 | UpLeg 0.016 | 0.984 (UpLeg) |
| E05a | follow | F | old (70) | light | caucasian | 39 | 45 (middle, light) | retarget | 0.8687 | 1.68 | UpLeg 0.043 | 1.090 (Spine) |
| E05b | lead | M | middle (39) | light | caucasian | 0 | 12 (middle, dark) | retarget | 1.0763 | 1.807 | UpLeg 0.055 | 1.063 (Neck) |
| E05b | follow | F | middle (46) | dark | african | 69* | 23 (middle, light) | lbs | 1.0 | 1.701 | hips 0.002 | 1.009 (Spine1) |
| E06a | lead | M | middle (46) | light | asian | 68* | 2 (old, light) | retarget | 1.0581 | 1.888 | hips 0.062 | 1.062 (hips) |
| E06a | follow | F | middle (47) | dark | african | 5 | 33 (old, dark) | retarget | 0.8906 | 1.67 | UpLeg 0.084 | 1.084 (UpLeg) |
| E06b | lead | F | young (30) | dark | african | 55* | 19 (middle, dark) | retarget | 1.058 | 1.755 | spine 0.121 | 1.490 (Neck) |
| E06b | follow | M | young (30) | light | caucasian | 60* | 10 (old, light) | retarget | 0.9158 | 1.65 | spine 0.163 | 1.391 (Spine2) |
| E07a | lead | M | old (61) | light | caucasian | 70* | 28 (old, dark) | lbs | 1.0 | 1.755 | Leg 0.047 | 0.953 (Leg) |
| E07a | follow | F | young (32) | dark | mixed | 59* | 7 (middle, light) | lbs | 1.0 | 1.615 | UpLeg 0.019 | 0.979 (Spine) |
| E07b | lead | M | old (63) | dark | african | 22 | 22 (old, dark) | retarget | 1.0019 | 1.802 | Leg 0.157 | 1.413 (Spine2) |
| E07b | follow | F | old (63) | light | asian | 1 | 1 (old, light) | lbs | 1.0 | 1.651 | hips 0.019 | 0.963 (Spine1) |
| E08a | lead | M | young (33) | dark | african | 56* | 30 (middle, dark) | lbs | 1.0 | 1.675 | shoulders 0.007 | 0.993 (shoulders) |
| E08a | follow | M | young (28) | dark | african | 54* | 0 (middle, light) | retarget | 0.8867 | 1.68 | spine 0.173 | 1.390 (Spine2) |
| E08b | lead | M | middle (55) | dark | african | 12 | 6 (old, dark) | retarget | 0.942 | 1.888 | Leg 0.046 | 0.940 (Neck) |
| E08b | follow | F | middle (40) | dark | african | 19 | 39 (old, light) | retarget | 0.9493 | 1.67 | UpLeg 0.038 | 1.038 (UpLeg) |
| E09a | lead | M | old (66) | dark | african | 42 | 8 (young, light) | retarget | 0.9552 | 1.675 | ForeArm 0.048 | 1.048 (ForeArm) |
| E09a | follow | F | old (70) | light | caucasian | 39 | 5 (middle, dark) | retarget | 0.8687 | 1.68 | UpLeg 0.043 | 1.090 (Spine) |
| E09b | lead | M | middle (57) | dark | african | 30 | 4 (old, dark) | retarget | 0.9875 | 1.717 | UpLeg 0.091 | 0.908 (UpLeg) |
| E09b | follow | F | young (35) | light | mixed | 73* | 43 (middle, light) | lbs | 1.0 | 1.615 | ForeArm 0.010 | 1.018 (Neck) |
| E10a | lead | M | middle (47) | light | caucasian | 66* | 42 (old, dark) | lbs | 1.0 | 1.755 | ForeArm 0.005 | 1.005 (ForeArm) |
| E10a | follow | F | young (34) | light | caucasian | 61* | 33 (old, dark) | retarget | 0.951 | 1.615 | hips 0.020 | 1.024 (Neck) |
| E10b | lead | M | young (32) | dark | mixed | 58* | 2 (old, light) | retarget | 1.0771 | 1.888 | UpLeg 0.059 | 0.941 (UpLeg) |
| E10b | follow | F | old (62) | dark | african | 47 | 45 (middle, light) | retarget | 0.9155 | 1.67 | UpLeg 0.070 | 1.070 (UpLeg) |
| E11a | lead | M | old (67) | dark | african | 40 | 40 (old, dark) | retarget | 1.0013 | 1.802 | Leg 0.158 | 1.422 (Spine2) |
| E11a | follow | M | old (59) | light | caucasian | 10 | 10 (old, light) | retarget | 0.9922 | 1.651 | spine 0.198 | 1.468 (Spine2) |
| E11b | lead | M | middle (43) | dark | african | 64* | 12 (middle, dark) | lbs | 1.0 | 1.888 | shoulders 0.006 | 1.006 (Spine2) |
| E11b | follow | F | young (35) | light | caucasian | 71* | 47 (old, dark) | lbs | 1.0 | 1.67 | shoulders 0.011 | 1.012 (shoulders) |
| E12a | lead | M | old (61) | light | caucasian | 70* | 0 (middle, light) | lbs | 1.0 | 1.717 | shoulders 0.007 | 1.015 (height) |
| E12a | follow | F | middle (40) | dark | african | 19 | 7 (middle, light) | retarget | 0.9184 | 1.615 | UpLeg 0.041 | 1.041 (UpLeg) |
| E12b | lead | M | young (28) | dark | african | 54* | 6 (old, dark) | lbs | 1.0 | 1.888 | shoulders 0.007 | 0.993 (shoulders) |
| E12b | follow | F | middle (47) | dark | african | 5 | 23 (middle, light) | retarget | 0.8906 | 1.67 | UpLeg 0.084 | 1.084 (UpLeg) |
| E13a | lead | M | young (35) | light | mixed | 62* | 30 (middle, dark) | lbs | 1.0 | 1.675 | shoulders 0.006 | 0.991 (height) |
| E13a | follow | F | old (63) | light | asian | 1 | 19 (middle, dark) | lbs | 1.0 | 1.68 | UpLeg 0.025 | 0.965 (Spine) |
| E13b | lead | M | old (63) | dark | african | 28 | 28 (old, dark) | retarget | 1.0185 | 1.802 | Leg 0.166 | 1.427 (Spine2) |
| E13b | follow | F | middle (41) | light | mixed | 65* | 1 (old, light) | lbs | 1.0 | 1.651 | UpLeg 0.016 | 0.984 (UpLeg) |
| W00a | lead | M | young (35) | light | mixed | 72* | 4 (old, dark) | lbs | 1.0 | 1.717 | Leg 0.048 | 1.048 (Leg) |
| W00a | follow | F | young (35) | light | mixed | 73* | 43 (middle, light) | lbs | 1.0 | 1.615 | ForeArm 0.010 | 1.018 (Neck) |
| W00b | lead | M | old (64) | dark | african | 6 | 28 (old, dark) | retarget | 0.8157 | 1.802 | spine 0.113 | 1.308 (Spine2) |
| W00b | follow | F | old (63) | dark | african | 33 | 47 (old, dark) | retarget | 0.8367 | 1.651 | UpLeg 0.056 | 1.056 (UpLeg) |
| W01a | lead | M | middle (46) | light | asian | 68* | 2 (old, light) | lbs | 1.0 | 1.807 | shoulders 0.006 | 0.988 (height) |
| W01a | follow | F | young (34) | light | caucasian | 61* | 33 (old, dark) | lbs | 1.0 | 1.701 | Leg 0.008 | 1.018 (Spine1) |
| W01b | lead | M | young (32) | dark | mixed | 58* | 30 (middle, dark) | lbs | 1.0 | 1.755 | shoulders 0.007 | 0.993 (shoulders) |
| W01b | follow | F | young (32) | dark | mixed | 59* | 7 (middle, light) | lbs | 1.0 | 1.615 | UpLeg 0.019 | 0.979 (Spine) |
| W02a | lead | M | young (30) | light | caucasian | 60* | 40 (old, dark) | lbs | 1.0 | 1.807 | shoulders 0.006 | 0.994 (shoulders) |
| W02a | follow | F | young (33) | dark | african | 57* | 23 (middle, light) | lbs | 1.0 | 1.701 | shoulders 0.005 | 1.016 (Spine1) |
| W02b | lead | F | old (70) | light | caucasian | 39 | 45 (middle, light) | retarget | 0.9205 | 1.78 | spine 0.147 | 0.702 (Spine2) |
| W02b | follow | F | middle (46) | dark | african | 69* | 19 (middle, dark) | lbs | 1.0 | 1.701 | hips 0.002 | 1.009 (Spine1) |
| W03a | lead | M | old (68) | dark | african | 4 | 0 (middle, light) | retarget | 0.9702 | 1.675 | UpLeg 0.046 | 0.954 (UpLeg) |
| W03a | follow | F | old (63) | light | asian | 1 | 1 (old, light) | lbs | 1.0 | 1.68 | UpLeg 0.025 | 0.965 (Spine) |
| W03b | lead | M | middle (55) | dark | african | 12 | 42 (old, dark) | retarget | 0.8988 | 1.802 | spine 0.134 | 1.353 (Spine2) |
| W03b | follow | F | middle (47) | dark | african | 5 | 39 (old, light) | retarget | 0.8805 | 1.651 | UpLeg 0.023 | 1.058 (Neck) |
| W04a | lead | M | middle (47) | light | caucasian | 66* | 12 (middle, dark) | lbs | 1.0 | 1.807 | UpLeg 0.039 | 0.960 (Neck) |
| W04a | follow | M | old (63) | dark | african | 28 | 8 (young, light) | retarget | 0.9616 | 1.701 | spine 0.158 | 1.405 (Spine2) |
| W04b | lead | M | old (59) | light | caucasian | 10 | 10 (old, light) | lbs | 1.0 | 1.675 | UpLeg 0.016 | 0.984 (UpLeg) |
| W04b | follow | F | middle (40) | light | asian | 45 | 43 (middle, light) | retarget | 0.9009 | 1.68 | Arm 0.054 | 1.061 (Spine1) |
| W05a | lead | F | middle (40) | dark | african | 19 | 33 (old, dark) | retarget | 0.9978 | 1.755 | spine 0.129 | 1.462 (Neck) |
| W05a | follow | M | middle (57) | dark | african | 30 | 30 (middle, dark) | retarget | 0.949 | 1.65 | spine 0.187 | 1.444 (Spine2) |
| W05b | lead | M | old (66) | dark | african | 42 | 4 (old, dark) | retarget | 0.9552 | 1.675 | ForeArm 0.048 | 1.048 (ForeArm) |
| W05b | follow | F | old (63) | dark | african | 33 | 7 (middle, light) | retarget | 0.8515 | 1.68 | UpLeg 0.029 | 1.053 (Neck) |
| W06a | lead | M | young (30) | light | caucasian | 60* | 22 (old, dark) | retarget | 0.9999 | 1.802 | spine 0.146 | 1.391 (Spine2) |
| W06a | follow | F | middle (41) | light | asian | 63* | 45 (middle, light) | lbs | 1.0 | 1.651 | UpLeg 0.004 | 0.996 (UpLeg) |
| W06b | lead | M | young (35) | light | mixed | 72* | 28 (old, dark) | lbs | 1.0 | 1.755 | UpLeg 0.009 | 0.991 (height) |
| W06b | follow | F | young (30) | dark | african | 55* | 5 (middle, dark) | retarget | 0.9732 | 1.615 | hips 0.010 | 1.051 (Spine1) |
| W07a | lead | M | young (35) | light | mixed | 62* | 40 (old, dark) | lbs | 1.0 | 1.675 | shoulders 0.006 | 0.991 (height) |
| W07a | follow | F | old (63) | light | asian | 1 | 19 (middle, dark) | lbs | 1.0 | 1.68 | UpLeg 0.025 | 0.965 (Spine) |
| W07b | lead | M | young (33) | dark | african | 56* | 0 (middle, light) | lbs | 1.0 | 1.675 | shoulders 0.007 | 0.993 (shoulders) |
| W07b | follow | F | old (70) | light | caucasian | 39 | 39 (old, light) | retarget | 0.8687 | 1.68 | UpLeg 0.043 | 1.090 (Spine) |
| W08a | lead | M | old (59) | light | caucasian | 10 | 8 (young, light) | lbs | 1.0 | 1.675 | UpLeg 0.016 | 0.984 (UpLeg) |
| W08a | follow | F | middle (40) | light | asian | 45 | 1 (old, light) | retarget | 0.9009 | 1.68 | Arm 0.054 | 1.061 (Spine1) |
| W08b | lead | M | middle (43) | dark | african | 64* | 2 (old, light) | lbs | 1.0 | 1.888 | shoulders 0.006 | 1.006 (Spine2) |
| W08b | follow | F | middle (43) | light | caucasian | 67* | 23 (middle, light) | lbs | 1.0 | 1.67 | shoulders 0.009 | 0.989 (Spine) |
| W09a | lead | F | young (34) | light | caucasian | 61* | 47 (old, dark) | retarget | 0.9867 | 1.675 | spine 0.143 | 1.442 (Neck) |
| W09a | follow | F | old (63) | dark | african | 33 | 33 (old, dark) | retarget | 0.8515 | 1.68 | UpLeg 0.029 | 1.053 (Neck) |
| W09b | lead | M | young (32) | dark | mixed | 58* | 42 (old, dark) | lbs | 1.0 | 1.755 | shoulders 0.007 | 0.993 (shoulders) |
| W09b | follow | F | old (62) | dark | african | 47 | 7 (middle, light) | retarget | 0.8852 | 1.615 | UpLeg 0.073 | 1.073 (UpLeg) |
| W10a | lead | M | old (64) | dark | african | 6 | 6 (old, dark) | retarget | 0.8157 | 1.802 | spine 0.113 | 1.308 (Spine2) |
| W10a | follow | F | middle (47) | dark | african | 5 | 5 (middle, dark) | retarget | 0.8805 | 1.651 | UpLeg 0.023 | 1.058 (Neck) |
| W10b | lead | M | young (35) | light | mixed | 72* | 10 (old, light) | lbs | 1.0 | 1.755 | UpLeg 0.009 | 0.991 (height) |
| W10b | follow | F | middle (49) | light | asian | 7 | 43 (middle, light) | retarget | 1.057 | 1.615 | spine 0.018 | 0.959 (Spine) |
| W11a | lead | M | middle (39) | light | caucasian | 0 | 4 (old, dark) | retarget | 1.0456 | 1.755 | UpLeg 0.040 | 1.076 (Neck) |
| W11a | follow | F | young (32) | dark | mixed | 59* | 39 (old, light) | lbs | 1.0 | 1.615 | UpLeg 0.019 | 0.979 (Spine) |
| W11b | lead | M | middle (46) | light | asian | 68* | 40 (old, dark) | lbs | 1.0 | 1.807 | shoulders 0.006 | 0.988 (height) |
| W11b | follow | F | middle (46) | dark | african | 69* | 45 (middle, light) | lbs | 1.0 | 1.701 | hips 0.002 | 1.009 (Spine1) |
| W12a | lead | M | old (63) | dark | african | 22 | 28 (old, dark) | retarget | 1.0019 | 1.802 | Leg 0.157 | 1.413 (Spine2) |
| W12a | follow | F | middle (41) | light | asian | 63* | 1 (old, light) | lbs | 1.0 | 1.651 | UpLeg 0.004 | 0.996 (UpLeg) |
| W12b | lead | M | old (61) | light | caucasian | 70* | 22 (old, dark) | retarget | 1.037 | 1.807 | Leg 0.035 | 0.965 (Leg) |
| W12b | follow | F | young (33) | dark | african | 57* | 19 (middle, dark) | lbs | 1.0 | 1.701 | shoulders 0.005 | 1.016 (Spine1) |
| W13a | lead | M | young (28) | dark | african | 54* | 2 (old, light) | lbs | 1.0 | 1.888 | shoulders 0.007 | 0.993 (shoulders) |
| W13a | follow | F | young (35) | light | caucasian | 71* | 7 (middle, light) | lbs | 1.0 | 1.67 | shoulders 0.011 | 1.012 (shoulders) |
| W13b | lead | M | middle (43) | dark | african | 64* | 12 (middle, dark) | lbs | 1.0 | 1.888 | shoulders 0.006 | 1.006 (Spine2) |
| W13b | follow | F | middle (43) | light | caucasian | 67* | 33 (old, dark) | lbs | 1.0 | 1.67 | shoulders 0.009 | 0.989 (Spine) |

### 4. The dressing on the solved motion (`blender/m5_crowd_dress.py --what dress`)

- **The scene, as M5's builds make it:**
  - the 2015 hall (`ballroom.build`, lit), with its scale people swapped per `m5_cast.json`;
  - the class solved by `dance.add_dancers` over 16 (the start pose, held before 322 as the camera plan holds it for
    S1.2) and dressed per `m5_cast.json` (`m4_stage.stage_cast`).
- **Then the crowd, A2's way:**
  - Each dancer's solve figure is re-made as the solve makes it (`local_copy`, `scale_arms`), its meshes removed, keyed
    from the saved poses.
  - **lbs (54 dancers):** the person's meshes on that rig by the transfer (`m4_crowd.Wardrobe`), so the motion is the
    solve's exactly.
  - **retarget (60 dancers):** the person's own rig, scaled, posed every frame by `m4_crowd_take.solve_frame` and
    keyed:
    - each bone's rotation from rest;
    - the hips' height scaled;
    - two-bone solves for each wrist onto the solve's wrist, and each foot's ball onto the solve's ball, the foot at
      the solve's angle.
  - Clothes re-tinted by outfit.
- **Checks on the keyed result,** every frame:
  - feet: A2's rule, stance from the solve's ball;
  - joined hands: every hand pairing of a couple where the solve's hand centres are within 9 cm;
  - the IK targets;
  - bodies through bodies across couples, crowd_layout's capsules, the class included;
  - within a couple: a limb into the partner's torso, deeper dressed than solved;
  - joint offsets from the solve;
  - limb jumps.

| | S1.2, 164 to 244 (81 frames; the rendered window) | verse 1, 346 to 399 (54 frames; my solve equals the export) |
|---|---|---|
| feet: stances; slide added over the solve's, most; off the floor against the solve, most; flagged over 1 cm | 480; 0.03 cm; 0.23 cm; 0 | 419; 0.05 cm; 0.38 cm; 0 |
| (the solve's own creep in a stance, most) | 6.98 cm | 3.54 cm |
| joined hands: pairings; frames; dressed apart, most; added over the solve's, most; pairings added over 1 cm | 86; 6017; 8.98 cm; 0.71 cm (C0 L/R, both retargeted: 5.57 -> 6.21); 0 | 109; 5517; 9.18 cm; 0.88 cm (C0 L/R); 0 |
| IK targets: wrists; ankles (most) | 0.0; 0.24 cm (p99 0.0) | 0.0; 0.89 cm (p99 0.0) |
| bodies through bodies across couples (capsules under 2 cm), dressed; as solved | 0; 0 (closest 65.6 cm, lead_E04a and the class's follow1) | 0; 0 (closest 55.9 cm) |
| a limb deeper into the partner's torso than solved (over 1 cm) | 0 | 0 |
| joint offsets from the solve, median / most: shoulder, elbow, wrist, hip, knee, ankle (cm) | 0.24/4.5, 0.20/6.6, 0.0/0.0, 0.25/5.1, 0.53/11.5, 0.07/3.0 | 0.26/4.7, 0.20/4.3, 0.0/0.0, 0.24/5.4, 0.51/11.5, 0.06/3.0 |
| limb jumps over 6 cm: dressed; solved | none; none | knee 2, ankle 3 (most 8.3 cm); the same in the solve |

- **The knee's offset (up to 11.5 cm)** is the retarget's: a person with a different thigh-to-shin split, feet and hips
  placed as the solve's, bends the knee elsewhere. It is A2's accepted method.
- **The jumps in verse 1's window are the solve's own** (the same frames and sizes); the dressing adds none.
- **By eye:**
  - the S1.2 sheet's frames and 2x crops, and a 10-frame strip of two near couples;
  - the holds meet, the feet stay on the floor, no body passes through another;
  - in the near couple (white top, dark suit) the joined hands hold through the window.
- **The render:** Eevee at 640x352 from S1.2's own camera (`renders/m5/cameras/S1.2/camera.npz`, 28 mm, static), 16
  samples, bloom, no blur or depth of field. 81 frames in 188 s.
  - `review/m5_crowd_dressed_S1.2.jpg`: three frames, the near floor and the east column at 2x.
  - `renders/m5/crowd_cast/S1.2/m5_crowd_dressed_S1.2.mp4` (30 fps, no sound).
  - Many dark-skinned dancers are in view in every frame.

### 5. The eye checks

- **What I looked at:**
  - **Faces:** every figure the recast uses, head front and 35°, 85 mm from 1.25 m, in an even studio light
    (`review/m5_crowd_cast_faces.jpg`, and the 360x420 renders at full size).
  - **Bodies:** the lineup (`review/m5_crowd_cast.jpg`):
    - all 114 at the dressing's height and proportions;
    - the whole sheet at half size, and rows 0 and 3 at full size (including the cross-sex retargets C0, W04a and
      W05a).
  - **Near couples:** two in S1.2's frames at 2x.
- **For anyone who could read as a child (decisions 80: any doubt fails):**
  - **Failed and rebuilt older:**
    - 61 (a fringe hid half her face);
    - 62 (a smooth face under a bowl cut read about 20);
    - 63 (read early twenties at 32, and again at 35);
    - 65 (a round face read young at 31, and again at 35; bob02 rendered silver);
    - 68 (read twenties at 41 with a fringe).
    - 61 and 62 now read 30s at 34 and 35. 63 and 65 are in the middle band at 41 and read as women of about 35-40. 68
      at 46 reads as a man of about 30-40, adult.
  - **Failed and left out (library):**
    - fig 8, a young Asian man in a suit and tie whose smooth face could read as a teenager in a school uniform;
    - fig 23, a woman of 56 whose short curly cap of hair over a smooth round face reads boyish and young;
    - fig 43, a woman of 40 whose round face under long hair could read late teens.
    - All three were in A2's crowd five times each and are in the 2015 perimeter's pool (K4).
  - **Passed:**
    - every other face reads as an adult: the young new people (54 to 62, 71 to 73) late twenties to mid-thirties, the
      rest older;
    - every body has adult proportions (the solve bodies are the class's adults at A2's adult heights, women 1.60-1.78
      m, men 1.65-1.89 m);
    - no outfit reads as a uniform: the one suit and tie in the new people is fig 64 at 43;
    - four new women are slimmer than their bodies (muscle down, section 2) and read as slim adults.
- **For likeness:**
  - every face is MakeHuman's generic face, with no face targets and no reference photo or name anywhere in the build;
  - I recognised no real person in any of the 38 faces, including any West Coast Swing dancer I know of.
- **Also seen:**
  - 71 and 73 look alike (young light-skinned women, long brown hair; 3 dancers each, never within 6 m) (K5);
  - fig 70 (61) has dark rather than grey hair (short01 doesn't grey at hair_val 1.2) and reads about 55;
  - 58's short03 falls over one eye.

### 6. Commands

```
# the poses: the rig's own crowd solve re-run over beats 8-20, saved bone by bone (four processes, two groups each)
blender -b --factory-startup -t 3 --python blender/m5_crowd_poses.py -- 8 20 0,4 s12     # and 1,5  2,6  3,7; 19-28 s a group
# the new people (MPFB: without --factory-startup), in parts, then merged (the newest build of each wins)
blender -b -t 2 --python blender/m5_crowd_people.py -- --only 54,55,56,57,58,59 --part a  # b 60-65, c 66-70, d 57,65,
blender -b --factory-startup --python blender/m5_crowd_people.py -- --merge               # e 61,62,63, f 65,68, g 72, h 63,71, i 65,73
# the casting
.venv/bin/python -I scripts/m5/crowd_cast.py                                               # 0.3 s
# the sheets' renders (Cycles on the CPU) and the dressing (Eevee for the render)
blender -b --factory-startup -t 3 --python blender/m5_crowd_dress.py -- --what faces --engine cycles --samples 24     # about 2 min
blender -b --factory-startup -t 4 --python blender/m5_crowd_dress.py -- --what lineup --engine cycles --samples 16    # 93 s
blender -b --factory-startup -t 4 --python blender/m5_crowd_dress.py -- --what dress --shot S1.2 --poses s12 --size 640x352 --samples 16   # 70 s + 188 s
blender -b --factory-startup -t 3 --python blender/m5_crowd_dress.py -- --what dress --shot S1.2 --poses s12 --frames 346-399 --no-render  # 74 s
.venv/bin/python -I scripts/m5/crowd_cast_sheets.py faces
.venv/bin/python -I scripts/m5/crowd_cast_sheets.py lineup
.venv/bin/python -I scripts/m5/crowd_cast_sheets.py dressed S1.2
scripts/manifest.sh
```

Logs are in `renders/m5/crowd_cast/logs/`.

### 7. The machine

- **At the start (10:10):**
  - the RTX 5090 idle (291 MiB);
  - 35 GB of RAM available;
  - 84 GB of disk free;
  - no Blender running.
- **At the end (about 11:00):** 83 GB free. My outputs:
  - `renders/m5/crowd_cast/` 147 MB;
  - the library 51 MB;
  - `archive/m5/crowd_cast/v2/` 55 MB.
- **Blender processes:**
  - at most 4 of mine at once (the four pose solves, about 1 minute);
  - otherwise 1 to 3;
  - the rig agent's round 30 renders (3) and the camera plan's stills (1) ran alongside for part of the time.
- **The GPU:** only three S1.2 Eevee renders, 188 to 196 s each. The first two were superseded casts (v2 and v3,
  archived).
  - The first and the last started with no other Blender render running. The rig agent's clone solve was running on
    the CPU during the last.
  - For the second I hadn't re-checked: the camera plan's stills job (workbench) had been running two minutes before.
    It may have overlapped by up to a few minutes.
  - The lineup and faces renders ran on Cycles on the CPU to stay off the GPU.
- **Time:** just under an hour of the three and a half allowed (10:10 to about 11:05).

### 8. For `ai_changes`

- Nothing was generated.
- No model touched anything: the new people are MakeHuman figures built in Blender, and the renders are Blender's.

### 9. Files

- **New, in git:**
  - `blender/m5_crowd_poses.py`, `blender/m5_crowd_people.py`, `blender/m5_crowd_dress.py`;
  - `scripts/m5/crowd_cast.py`, `scripts/m5/crowd_cast_sheets.py`;
  - `config/m5_crowd_cast.json`;
  - `review/m5_crowd_cast.jpg`, `review/m5_crowd_cast_faces.jpg`, `review/m5_crowd_dressed_S1.2.jpg`;
  - this draft;
  - `archive/m5/crowd_cast/v2/m5_crowd_cast_v1.jpg`, `m5_crowd_cast_faces_v2.jpg`, `m5_crowd_cast_v2_input.json`;
  - `archive/m5/crowd_cast/v3/m5_crowd_cast_v3.jpg`, `m5_crowd_dressed_S1.2_v3.jpg`, `checks.json`,
    `checks_346-399.json` (its mp4 is git-ignored, in the manifest).
- **Changed, in git:**
  - `config/seeds.json` (the new stream m5_crowd_cast, 3101, with its doc line);
  - `MANIFEST.sha256` (scripts/manifest.sh).
- **Large, git-ignored, in the manifest:**
  - `assets/figures/figures_m5_crowd.blend`;
  - `renders/m5/crowd_cast/`: poses, people parts, fits, lineup, faces, S1.2 and S1.2_346-399, logs;
  - `archive/m5/crowd_cast/v2/`: the superseded S1.2 render, lineup and faces from before the second eye check;
  - `archive/m5/crowd_cast/v3/`: the cast before the 2025 four were balanced (its S1.2 mp4, sheet and both windows'
    checks, and its lineup sheet). Its frames were not kept: frame sequences regenerate from the commands.
- **Not archived:**
  - the very first lineup and faces renders (before the first eye check) were overwritten by the second's. The first
    lineup sheet is archived as `m5_crowd_cast_v1.jpg`;
  - Blender's `.blend1` backup of the library's first save was deleted; the merge now removes it, as it holds the same
    people.
- **Untouched:**
  - `blender/dance*.py`, `config/dance.json`, `config/crowd_rig.json`, `renders/m3/`, `renders/m5/crowd_solved/`
    (read only);
  - `config/m5_sequence.json`, `config/m5_cameras.json`, the skin files;
  - `figures.blend`, `figures_m5.blend`.

## Proposals (for decisions)

- **P1. The recast is the crowd's working cast** for the animatic and the camera-real wides (`config/m5_crowd_cast.json`):
  - 114 dancers on 38 figures, 20 of them new;
  - young/middle/old 39/39/36, 57 dark-skinned, each band about half dark in each sex;
  - the mixed-role dancers and the 2025 four spread over looks;
  - every dancer's role, sex, solve body and height as solved.
- **P2. The dressing as built:**
  - the rig's crowd solve re-run per shot window and saved bone by bone (`m5_crowd_poses.py`), the dressing from those
    (`m5_crowd_dress.py`);
  - lbs where the person fits the solve body within 5%, A2's retarget otherwise;
  - checked per window with the table in section 4;
  - for every camera-real shot that renders the crowd.
- **P3. The figure, skin and age per crowd dancer come from `config/m5_crowd_cast.json`** wherever the crowd is
  checked or described: the camera plan's dark-in-view rule and question 19's rows, the skin check, and route (b)'s
  prompts. Either the rig's merge writes them into `people.json`, or the readers take them from the cast (K2).
- **P4. Figs 8, 23 and 43 leave every crowd and the hall's perimeter** (decisions 80): the 2015 perimeter's pool
  (`config/m4_look.json` crowd.perimeter.figs) has all three (K4).
- **P5. The crowd's joints exported from the plan's start for S1.1 to S1.3:** the camera plan holds frame 322 for S1.2,
  where the plan has the crowd social-dancing (K3).
- **P6. `blender/m5_crowd_people.py` stays the way to add crowd people:** one collection each, fitted to a solve body,
  numbered on from 73 (next woman 75, next man 74), any change to a person by a new part (the merge takes the newest).

## Open questions (crowd cast)

- **K1. No young East Asian dancer.**
  - MakeHuman's young East Asian faces read too young in the eye check every time: library fig 8 at 36, and new 63 at 32
    and at 35. So East Asian dancers are middle-aged or old (library 1, 7, 45; new 63, 68), and the young third has East
    Asian ancestry only in two mixed looks (62, 72).
  - Try one young East Asian person with the middle-aged skin texture at 35 (counted young by years), or accept?
- **K2. `renders/m5/crowd_solved/people.json` still carries A2's figure, skin and age** for every crowd dancer; it's the
  rig's file, so I didn't write it.
  - With the recast, 100 dancers have a different figure, 52 a different skin and 80 a different age band. The camera plan's dark-in-view
    check, its question 19 rows and the stills' colours read people.json, so they describe the old crowd.
  - Who writes the recast in: the rig's merge, or the camera plan reading `m5_crowd_cast.json`?
- **K3. S1.2's crowd motion** (frames 164 to 244, beats 8 to 12) is the rig's own plan solved early (`m5_crowd_poses.py`
  over 8 to 20); the rig's export starts at 16.
  - Its bodies-through-bodies check (none, closest 65.6 cm, the class at its held start pose) is mine, not the rig
    agent's.
  - Should the rig agent export and check the crowd from its first counts?
- **K4. Figs 8, 23 and 43 failed the eye check** but are in part A2's crowd (S1.2's M4 stand-in, take_f, and the M4
  stills) and in the 2015 perimeter's pool. Re-check the M4 references, or only keep them out from now on?
- **K5. Two pairs look alike:**
  - 71 and 73 (young light-skinned women with long brown hair, 3 dancers each);
  - 63 and 65 (middle-aged, long dark hair, 2 each).
  - Rebuild 73 and 65 with other hair, or leave them for the wides?
- **K6. The 2025 four:**
  - four of eight dark-skinned, three young, three middle-aged, two old, every figure different;
  - W05a, the woman leading a man, is a dark-skinned woman of 40 leading a dark-skinned man of 57.
  - The four are what's left of the floor as the years turn, so their look carries weight. Is this mix right, or should
    the woman leading a man be someone else?
- **K7. Builds:**
  - the new people take their solve bodies' builds (weight and muscle held), so the crowd's body shapes are the class's
    14 builds plus the 18 retargeted library builds;
  - four new women came out slimmer.
  - Wider builds would mean new solve bodies (the rig's). Accept?
- **K8. Outfit tints:** A2's `Outfits` cycle gives some later wearers pastel or green jeans (visible in the lineup).
  Keep for the camera-real wides, or narrow the cycle to denim and dark tones?
