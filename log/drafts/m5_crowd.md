## M5 photographic crowd, research part 1

Decisions 63 (option 1) and 68 (stage 5). The M4 packed floor (part F's layout) with the class in M5's working cast,
through a new one-tile camera. Config `config/m5_crowd.json`; scripts `scripts/m5/crowd_cam.py`,
`scripts/m5/crowd_photo.py`, `blender/m5_crowd.py`; seeds `m5_crowd_screen` [68–75], `m5_crowd_chain` [76],
`m5_crowd_ltx` [77–80], `m5_crowd_grain` [81]. Prompts and seeds verbatim in `log/prompts/m5_crowd.md` (48 entries).

**Plainly:**
- **Thread 1, the key chain: a warped key doesn't ghost.** Blender knows which point of which person every pixel
  shows. Carrying the first key to the next key's frame by that, and letting FLUX.2 redraw only the outlines and the
  surfaces the first key never saw, keeps the middle rows the same people at every key to 64 frames (1 of 13–16
  middle-row people changed at each key, against 10–14 of 16 for part E's way and for per-person crops). LTX between
  those keys holds them better than from one key: at frame 64, 1 of 13 middle-row people changed, against 5 of 13
  from one key. But the take softens and smears from about frame 40, and the clothes drift toward red.
- **Thread 2, the seed screen: no seed gives the right people.** All 8 seeds draw an older, mostly white crowd. By
  eye most dark-skinned dancers come out light-skinned in every seed. Three more levers (each person's skin held,
  a sharper colour source, the crowd's mix in the prompt) change nothing that matters. So the best take fails the
  skin check, and it isn't for the human as a candidate.
- **Thread 3, the framing: 50 mm can't hold the clock and the arch.** 38 mm is the longest lens that does, from
  just in front of the south mezzanine. One tile, no seams, people big enough to draw (150–475 px tall in the
  nearest 30). The floor fills the lower 40% of the frame, under a big hall: it reads busy, not packed.

### The test bed

- **The floor:** part F's packed M4 floor (`renders/m4/crowd/take_f/layout.json`, 64 couples and the class), solved
  again into `renders/m5/crowd/bed/`. The solve's checks match part F's: no pair under 2 cm, 8 near misses, the
  closest 11.1 cm.
- **The class in M5's working cast:** `config/m5_cast.json` through `blender/m4_stage.py` `stage_cast`. lead1 (48),
  lead4 (49), lead5 (50), follow0 (51) and follow4 (53), each in the body's own outfit, worst bone 2.1%.
- **The rig:** round 23 as committed (`M5_PIN=scratch`), its footwork from round 23's cache. Nothing of the rig agent's
  was touched.
- **Renders, all 1280 × 704** (`blender/m5_crowd.py`, through `m4_crowd_take.main`):
  - `final/`: the camera-real Blender take (part F's look: part C's lights, haze, bloom, exposure; motion blur 0.5;
    f/2.0 focused on the Follow's head), all 121 frames of S1.2c's window (1696–1816);
  - `clean/` (the same light, no haze, no depth of field) and `albedo/`, every 4th frame;
  - `depth/`, every frame;
  - `skin/` and `people_ids/` (the ID renders), every 4th frame;
  - `rest/`, new: each person's rest-shape surface position as a 16-bit colour, every 4th frame. With `people_ids`,
    each pixel is a known point on a known person, so any two frames correspond exactly. Carrying Blender's own
    1720 frame to 1736 this way misses the real 1736 by 3 levels of 255 on people and 0.1 on the hall.
- **A defect found in the ID render's description** (not changed here): for a dancer dressed by `stage_cast`,
  `m4_crowd_take.ids_setup` records the skin texture of the dancer's own hidden body, so the five recast class
  dancers are listed as light-skinned. The pixels are right. `crowd_photo.py` reads the class's skin from
  `m5_cast.json` instead.

### Thread 3: a one-tile framing of S1.2

**50 mm doesn't fit:**
- From the entrance end the clock (high on the west wall: x −9.8 m, 7 m up) and the arch's crown are 32–40° apart.
  A 50 mm lens sees 39.6° across, 45 mm 43.6°.
- Further back, under the south mezzanine, there is room for a longer lens. But the mezzanine's frieze (down to
  3.3 m) hides the clock and fills the top of the frame. Two previews show it (`archive/m5/crowd_preview_v1/`,
  `_v2/`; the first was checked against the slab at 3.9 m, not the frieze).
- From the floor, four or five rows of couples stand between the camera and the main couple.

**The search** (`scripts/m5/crowd_cam.py`, every 8th frame of the window, 14,000 cameras):
- **Rules:** the clock, the arch's crown and the screen in frame; the main couple at least 70% in frame, at most 60%
  hidden, the Follow at most 40%; no near bulb's glow on them; the mezzanine's frieze above the frame.
- **Scored by:** heads in frame, the lens, dark-skinned and mixed-role dancers in view, occlusion.
- 72 passed. An aim search then held the clock fully inside the frame (part F's rule).

**The camera, `s12_38`:**
- (0, −12.75, 2.6 m), 38 mm, aim 109°, pitch +3.5°, f/2.0;
- the clock at (192, 50) px, the arch, the screen and the chandelier in frame;
- the Follow at most 8% hidden over the window; the main couple 37% (Lead 2 behind the near rows).
- **Its fault:** the nearest dancer passes about 1.7 m from it, inside the takes' 2 m crew space. It is a research bed
  on the M4 floor, not a production camera.

**Does it read as packed?**
- 70 people at least 80 px tall at 1720. The nearest 10 are 270–475 px tall, the next 20 150–260 px.
- Blender's camera-real frame: a crowd fills the lower 40% under the mezzanine, the arch and the screen. It reads as
  a busy floor at the far end of a big room, less packed than part F's balcony view.
- The generated take reads better than Blender: the people are lit and legible.
- One tile: no seams. It answers part E's third problem by avoiding it.

### Thread 2: the first key (1720)

The key: part D3's E1H for the whole frame. The init is the clean render with each person's skin painted and blurred
(σ 14, part D3's σ 18 scaled to this camera's people), the hall's landmarks held at 0.5, denoise 0.92, the depth
control at 0.75. The per-person list is replaced by one line, as part D3's E1N, since the list binds nobody to a
place. About 31 s a key.

**The standing checks on a still** (`still_checks`, against the bed's clean render):
- the skin check's per-face test (decisions 50's bars, the frame's own shift taken off);
- each person's clothes colour (dE76, the frame's shift taken off; "recoloured" at 15 or more);
- the hall's landmarks (median dE);
- the light.

**The screen** (`review/m5_crowd_screen.jpg`, `review/m5_crowd_screen_faces.jpg`):

| seed | skin flags (dark-skinned) | clothes dE median, recoloured | hall dE | L* (Blender 13.7) |
|---|---|---|---|---|
| 68 | 23/34 (13/20) | 12.8, 15/43 | 6.9 | 12.7 |
| 69 | 24/34 (13/20) | 11.1, 19/43 | 11.6 | 15.3 |
| 70 | 22/34 (10/20) | 10.2, 14/43 | 7.8 | 12.7 |
| 71 | 23/34 (12/20) | 11.5, 17/43 | 10.3 | 15.6 |
| 72 | 20/34 (9/20) | 13.2, 15/43 | 8.2 | 15.1 |
| **73 (kept)** | 20/34 (9/20) | 8.9, 12/43 | 5.4 | 19.1 |
| 74 | 21/34 (9/20) | 8.5, 13/43 | 10.5 | 18.6 |
| 75 | 28/34 (17/20) | 13.9, 19/43 | 8.0 | 10.5 |

**By eye, every seed fails the skin rule:**
- Each draws an older, mostly white crowd.
- In s73, each of the 7 largest dark-skinned faces seen from the front is drawn light-skinned, often grey or
  white-haired: W02a's lead, class:lead1 (Partner 3), W03b's lead, W04a's lead, W05a's follow, W05b's lead and
  W06a's lead. In s70, 5 of the 7; the other two are too dark to read. class:follow1 is seen from behind.
- class:follow4 (dark-skinned in M5's cast) is a blonde woman in every seed.
- The Follow (class:follow3) is not her, as in part D.
- A man with a bare torso appears in s68's crowd.

**The skin check misleads here:**
- **The light:** Blender's dark-skinned faces sit at L* 0.4–6 in this light (lit from behind by the fittings), and its
  lit light-skinned faces at 15–52. The photograph draws every face at about L* 11–30.
- **The frame's own shift:** most faces are lightened, so the frame's median shift is itself a lightening, and taking
  it off hides much of it. Over the 17 first keys, every dark-skinned face passes the check in at least one, but by eye
  they are light-skinned in nearly all.
- **Darker flags:** most of the light-skinned faces flagged darker are places where the key draws the back of a head
  or another person.

**Three more levers, on s73 (and s70):**
- **Each person's skin held** in the denoise map, with their painted tone unblurred in the init (`skinhold`), at 0.45,
  0.55, 0.65 and 0.75: 19–24 of 34 flagged, 8–11 of 20 dark-skinned. At 0.45 the tone stays, but the face is the flat
  painted patch with a cut-out edge, not a photograph. At 0.65 and above, the same white crowd.
- **A sharper colour source** (σ 7 and 4, `sigma`): 20–21 of 34 flagged. Nearly the same picture as σ 14 on the same
  seed. Tone follows the seed, as in part D3.
- **The floor's mix said in the prompt** (about half Black, twenties to sixties, `mix`; s73, s70, s72): 21–22 of 34
  flagged, 9–12 of 20 dark-skinned. No visible change.

### Thread 1: a key chain that doesn't ghost

**The chained key's frame:** from the first key (s73, 1720) to 1736, then 1752, 1768 and 1784 (every 16 frames). The
chained keys' seed is 76.

**Identity, plainly:** a person is the same person when their visible surface, compared point for point with the
same surface points at the first frame, relit by Blender's own change of light and low-passed, differs by a median
dE76 under 12 (`config/m5_crowd.json` `photo.id_dE`).
- Blender's own frames, measured as a take, give 0.6 median and 1.9 at the 95th percentile. That is the floor.
- A recast person (R0's and PR's keys) gives 15–40.
- Rows by distance at 1720, among people at least 80 px tall: front, the nearest 10 (2.8–4.4 m); middle, the next 20
  (4.5–7.4 m); far, the rest.
- The by-eye strips decide (`review/m5_crowd_identity_*.jpg`).

**The first chained key (1736), every variant:**

| variant | what | middle rows changed (dE > 12) | front median dE | by eye |
|---|---|---|---|---|
| R0 | part E's: the previous key as a reference image | 10/16 | 37 | a different, paler crowd with ghosted figures |
| WR | the warped previous key as the reference | 11/16 | 37 | ghostly, washed-out, semi-transparent people |
| PR | each person's crop from the first key on one reference sheet | 14/16 | 25 | a different crowd |
| WI50, WI65 | the warped key as the init (people at 0.46 / 0.6 effective) | 1/16, 3/16 | 6, 8 | the same people, with cut-out black outlines and dark holes |
| WIR50 | WI50 and the warped key as the reference | 0/16 | 2 | a copy of the warp, outlines included |
| WJ70i | the second warp (below), newest key first, per-channel light | 5/16 | 9 | the same people, softer |
| WK60i | the second warp, the first key first, luminance light | 1/16 | 6 | the same people, softer |
| WL45i | WK with the borrowed surfaces held at 0.8 and the people at 0.41 effective | 0/16 | 4 | the same people |

**The second warp** (`correspond2`, `build_warped2`, `warp_map2`), because FLUX's people don't sit exactly in Blender's
silhouettes:
- a person's pixel takes the nearest of their own surface points seen well inside their silhouette in an earlier key
  (eroded 2 px);
- a surface no key saw borrows the nearest point's colour;
- the hall is carried only 6 px clear of anyone, the uncovered hall inpainted from the key's own;
- each person's outline is left free;
- **the measure:** at 1736 only 55% of the people's pixels were seen in the first key within 2 cm. Dancers turn and
  pass each other in half a second. With every earlier key, 60%, 65% and 71% at 1752, 1768 and 1784.

**Along the chain** (`renders/m5/crowd/keys_measure.json`):

| chain | 1736 | 1752 | 1768 | 1784 |
|---|---|---|---|---|
| WJ70i | 5/16 | 11/16 | 12/14 | 12/13 |
| WK60i | 1/16 | 3/16 | 3/14 | 4/13 |
| WL45i | 0/16 | 1/16 | 1/14 | 1/13 |

Middle rows changed against the first key.

- **WJ70i** drifts: each key built on the last, the light carried per channel. By 1768 the clothes are saturated
  reds and other people.
- **WK60i** holds the people, but its later keys go redder where the borrowed share is drawn freely.
- **WL45i** holds the people. Its 1768 and 1784 keys are soft, and the middle rows smeared where colours were
  borrowed. No key ghosts: there are no semi-transparent people in any warped chain.

**LTX-2.3 between the keys:**
- Two stages on route (b)'s canvas (1280 × 768, 32 rows reflected), the bed's depth as the IC-LoRA guide at the 2015
  setting, part E's prompt.
- Keys at 0, 16, 32, 48 and 64 at strength 1. LTX seed 77, its stage-2 noise 78.
- 21–46 s a take. Middle rows changed (dE > 12), per frame (`renders/m5/crowd/checks/`):

| take | frame 16 | 24 | 32 | 40 | 48 | 64 |
|---|---|---|---|---|---|---|
| one key (E2's way), 65 frames | 3/16 | 3/15 | 4/16 | 5/14 | 6/14 | 5/13 |
| WK60i keys, 65 frames | 3/16 | 5/15 | 5/16 | 5/14 | 4/14 | 5/13 |
| **WL45i keys, 65 frames** | 0/16 | 5/15 | 3/16 | 4/14 | 2/14 | 1/13 |
| one key, 33 frames | 5/16 | 1/15 | 5/16 | | | |
| WK60i keys, 33 frames | 2/16 | 2/15 | 4/16 | | | |
| WL45i keys, 33 frames | 1/16 | 2/15 | 1/16 | | | |

- **Front rows:** WL45i 0–1 changed at every frame but 40 (3), median dE 4–5. From one key, 1–3, median 4–8.
- **Against parts E and E2:**
  - Part E's way (the previous key as a reference) recasts the middle rows at the first chained key here too (R0).
  - Part E2's (one key) loses a third of the middle rows by 32–48 frames here.
  - The warped keys keep 12 of 13 at frame 64, with 2–5 changing between keys and coming back at the next.
- **By eye, the WL45i take** (`review/m5_crowd_identity_best_{front,middle}.jpg`, and the WK60i and one-key takes'
  `_sel` strips):
  - The front rows and most middle-row people keep their hair, clothes and build.
  - From about frame 40 the middle rows soften and smear, and the colours drift warmer and redder (the soft 1768 and
    1784 keys).
  - Lead 2 and the Follow are hard to follow: partly hidden. The Follow is not her in the first key.

### The best take: WL45i, 1720–1784 (65 frames), with the camera-real look put back

- **Post** (`post`):
  - the haze, by a fit of Blender's camera-real frame against the clean one per depth bin;
  - the depth of field from the lens (38 mm, f/2.0, focus on the Follow's head);
  - part C's grain, seed 81.
- **The files:**
  - `renders/m5/crowd/takes/WL45i_1720_1784_k73_s77_cr.mp4` (30 fps, 65 frames) and `_cr_half_speed.mp4`;
  - `review/m5_crowd_contact_best.jpg` (every 12th frame, Blender camera-real | the take);
  - `review/m5_crowd_skincheck_best.jpg`;
  - `review/m5_crowd_holds_best.jpg`.

**It does not pass. Every defect:**
1. **Skin (fails):**
   - 25 of 46 faces flagged against Blender's camera-real frames; 13 of the 25 dark-skinned faces drawn lighter (+1.2
     to +3.1 stops: class:follow1, class:follow4, W03b's lead, W05b's lead, W06b's lead and follow, W07a's lead and
     follow, W09b's lead and others).
   - By eye most dark-skinned dancers are light-skinned people, inherited from the first key.
   - The light-skinned faces flagged darker are mostly the back of a head or another person drawn there.
2. **The cast:** an older, whiter crowd than the floor. The Follow isn't her. class:lead1 (Partner 3) and class:follow4
   are recast light.
3. **Identity after about frame 40:** the middle rows soften and smear (the soft last keys), and the clothes drift
   toward red.
4. **Hands:**
   - The joined holds at 7–10 m are smeared, blotchy shapes in the take, not plain hands. Nothing reads as a wound or
     an object.
   - `hand_check.py` was not run: the main couple's hands are about 10 px and often hidden, and the bed's joints carry
     COCO-18 points only, not the 21-point hands it needs.
5. **The look:** the haze is put back on top of FLUX's own, so the blacks lift and the frame is hazier than Blender's
   camera-real frame. The grain shows in the dark hall, as part F's.
6. **The hall holds:** the clock (about 9:00, seen at an angle as in Blender), the arch, the screen, the chandelier
   and the string lights in every frame.
7. **The camera:** 38 mm, not 50, and inside the crew space.

### What works, what doesn't

**Works:**
- Blender's rest-shape correspondence: exact, cheap (a 1-sample pass), and it carries a key without ghosts.
- Warped keys, held low on the people they saw and free on their outlines, keep the middle rows through 64 frames
  at the keys. LTX between them keeps them better than from one key.
- One 38 mm tile: no seams, the hall photographic and held.

**Doesn't:**
- The first key's people. No seed, skin hold, sharper source or prompt gets dark-skinned dancers drawn
  dark-skinned. The skin check's frame-shift correction hides much of it in this light.
- Surfaces a dancer turns into view (about 45% of their pixels 16 frames on) have to be drawn new or borrowed.
  Drawn freely, they drift (WK). Borrowed, they smear (WL).
- 50 mm with the clock.

### Commands

```
.venv/bin/python -I scripts/m5/crowd_cam.py 8 8                     # thread 3's search -> renders/m5/crowd/cam_search.json
M5_PIN=scratch M4_TAKE_DIR=../../m5/crowd/bed M5C_JOBS=preview OMP_NUM_THREADS=2 blender -b --factory-startup -t 4 \
  --python blender/m5_crowd.py -- --render --what take_f --samples 32
M5_PIN=scratch M4_TAKE_DIR=../../m5/crowd/bed M5C_JOBS=final,depth,albedo OMP_NUM_THREADS=2 blender -b --factory-startup \
  -t 4 --python blender/m5_crowd.py -- --render --what take_f --samples 96 --range 1696:1756
M5_PIN=scratch M4_TAKE_DIR=../../m5/crowd/bed M5C_JOBS=clean,ids,rest ... --range 1757:1816
M5_PIN=scratch M4_TAKE_DIR=../../m5/crowd/bed M5C_JOBS=final ... --range 1757:1816
.venv/bin/python -I scripts/m5/crowd_photo.py source --frames 1720,1736,1752,1768,1784
.venv/bin/python -I scripts/m5/crowd_photo.py calib --end 1784
bash scripts/m4/comfy_up.sh m5crowd
.venv/bin/python -I scripts/m5/crowd_photo.py screen ; screen_sheet
.venv/bin/python -I scripts/m5/crowd_photo.py skinhold --holds 0.65,0.75 --seeds 73,70   # and 0.45,0.55 on 73
.venv/bin/python -I scripts/m5/crowd_photo.py sigma --holds 7,4 --seeds 73,70
.venv/bin/python -I scripts/m5/crowd_photo.py mix --seeds 73,70,72
.venv/bin/python -I scripts/m5/crowd_photo.py chain --variant R0,WR,WI50,WI65,WIR50,PR --keys 1
.venv/bin/python -I scripts/m5/crowd_photo.py chain --variant WJ55,WJ70 --keys 1
.venv/bin/python -I scripts/m5/crowd_photo.py chain --variant WJ70i --keys 4     # (WJ55i stopped at its first key)
.venv/bin/python -I scripts/m5/crowd_photo.py chain --variant WK60i --keys 4
.venv/bin/python -I scripts/m5/crowd_photo.py chain --variant WL45i --keys 4
.venv/bin/python -I scripts/m5/crowd_photo.py measure_keys --variant <...>
.venv/bin/python -I scripts/m5/crowd_photo.py ltx --variant none --only-first --end 1784   # and --end 1752
.venv/bin/python -I scripts/m5/crowd_photo.py ltx --variant WK60i --end 1784               # and --end 1752
.venv/bin/python -I scripts/m5/crowd_photo.py ltx --variant WL45i --end 1784               # and --end 1752
bash scripts/m4/comfy_down.sh
.venv/bin/python -I scripts/m5/crowd_photo.py measure --take renders/m5/crowd/takes/<take>.mp4 --end <1752|1784>
.venv/bin/python -I scripts/m5/crowd_photo.py post --take renders/m5/crowd/takes/WL45i_1720_1784_k73_s77.mp4 --end 1784
.venv/bin/python -I scripts/m5/crowd_photo.py measure --take renders/m5/crowd/takes/WL45i_1720_1784_k73_s77_cr.mp4 \
  --end 1784 --ref renders/m5/crowd/bed/final
.venv/bin/python -I scripts/m5/crowd_photo.py contact|holds|strips --take ... --end 1784 --name best [--part front|middle]
bash scripts/manifest.sh
```

### The machine

- **Before:** the GPU was idle (291 MiB), 35 GB available. The rig agent's footwork search ran throughout on the
  CPU (14 processes); no other project used the GPU, and no music-deslop run.
- **Blender:** two previews (about 4 min each), then the bed in three jobs (final 461 + 372 s, clean 278 s, depth
  416 s, ID renders 166 s, rest 93 s, albedo 94 s). Up to three at once, about 7 GB each.
- **ComfyUI:** up 20:53–21:58 (65 min). Lowest available RAM 18.8 GB and VRAM peak 32.0 GB, in the sampler's log
  from 20:53 to 21:27. The sampler stopped logging at 21:27 while ComfyUI ran on; the cause wasn't found. The guard
  never tripped. Stopped: 35 GB available, GPU 291 MiB.
- **GPU time:** about 1 h 40 min in all.
- **Two runs were interrupted** when I stopped the WJ chain, and left no output: WJ55i's 1736 key and `sigma`'s E1Hg4
  s70. Both are in the prompt log. `sigma.json` wasn't written; its three runs are in
  `renders/m5/crowd/logs/sigma.log`.

### For `ai_changes`

- **FLUX.2 [dev] under depth control, from the bed's colour source** (part D3's E1H on the whole frame):
  - kept the hall's landmarks (clock, arch, screen, chandelier, string lights);
  - drew an older, mostly white crowd on every one of 8 seeds, with most dark-skinned dancers drawn light-skinned,
    the recast class dancers included (class:lead1, class:follow4);
  - with each person's skin held, a sharper source or the mix said in the prompt, the same.
  - At a 0.45 skin hold the tone stayed, as a flat painted patch with a cut-out edge.
- **FLUX.2 chained keys:**
  - with the previous key as a reference image, or each person's crop on a sheet, recast the middle rows and drew
    ghosted, semi-transparent figures (R0, WR, PR);
  - from a warped first key, kept the people. Held at 0.46 or lower, it copied the warp's cut-out outlines (WI50,
    WIR50). Chained key on key with per-channel light, it drifted to saturated reds and other people (WJ70i). With the
    borrowed surfaces held, it smeared them (WL45i, 1768–1784).
- **LTX-2.3 between WL45i's keys:** kept the front and most middle rows to frame 64, softening and reddening from
  about frame 40; joined hands smeared and blotchy.

### Outputs

- **Bed:** `renders/m5/crowd/bed/` (final, clean, depth, albedo, skin, people_ids, rest, joints.npz, checks.json,
  blender json), about 400 MB. Regenerate with the Blender commands above.
- **Sources:** `renders/m5/crowd/source/`.
- **Keys:** `assets/gen/m5/crowd/keys/` (40); the chains' keys, warps, coverage and maps in `assets/gen/m5/crowd/chain/<variant>/`.
- **Takes:** `renders/m5/crowd/takes/` (6, plus the best's post frames, `_cr.mp4` and `_cr_half_speed.mp4`); guides in
  `renders/m5/crowd/guide*`.
- **Measures:** `renders/m5/crowd/{cam_search,screen,skinhold,mix,keys_measure,keys_measure_step1}.json`;
  `renders/m5/crowd/checks/` (identity, hold, skin per take).
- **Sheets:** `review/m5_crowd_screen.jpg`, `_screen_faces.jpg`, `_contact_best.jpg`, `_skincheck_best.jpg`,
  `_holds_best.jpg`, `_identity_best_{front,middle}.jpg`, `_identity_first_only_middle.jpg`,
  `_identity_{none_first,WK60i}_1720_1784_k73_s77_sel.jpg`.
- **Archived:** `archive/m5/crowd_preview_v1/`, `_v2/` (the previews under the mezzanine).
- **Config:** `config/m5_crowd.json` (new); `config/seeds.json` (`m5_crowd_*` added).

### Open questions

1. **The first key's people are the blocker.** Should the next part go after them before any more chain work?
   - **Per-person generation:** each person in their own crop, with their own tone and a short description,
     composited and harmonised.
   - **Regional prompting.**
   - **A different model.**
   - Or does the human keep the camera-real Blender wides (decisions 64) and close this research for M5?
2. **The skin check in this light:** in dim, back-lit frames where most faces are lightened, taking off the frame's
   median shift hides it. Should the check also compare each dark-skinned face with the light-skinned faces in the
   same frame (a relative order), or use the faces' ITA against a lit Blender render?
3. **Turned surfaces:** about 45% of a dancer's pixels 16 frames on weren't seen in the key before. Worth one short
   round on a second first key from another angle (the dancers' backs), or on carrying the take's own LTX frames
   forward as the warp's source?
4. **The camera:** 38 mm from 12.75 m is the longest that keeps the clock. Should S1.2's photographic version drop the
   clock for a 50 mm, or keep 38 mm and move the camera's crew space (the nearest dancer passes 1.7 m from it)?
5. **The ID render's description** gives a recast class dancer the hidden body's skin texture. Fix it in
   `m4_crowd_take.ids_setup`?
