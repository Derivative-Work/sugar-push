# Draft: M3 overlay kit (Remotion), for the lead agent to merge

Written by the overlay subagent, 2026-11-20. Nothing committed; the lead reviews and merges into
`log/production_log.md` and `log/decisions.md`. Proposed decisions are at the end.

## Production log entry: M3 overlay kit (CPU, Remotion)

- **Setup**, after All Systems Operational at 701009f (MIT; each copied piece names its source file in a comment):
  `remotion.config.ts` (entry `remotion/src/index.ts`, public dir `remotion/public`, concurrency 2, swangle GL, the
  browser set to Puppeteer's `chrome-headless-shell` 148.0.7778.97 in `~/.cache/puppeteer`, so Remotion downloads
  nothing), `tsconfig.json`, `remotion/src/{index.ts,Root.tsx,config.ts,theme.ts,Fonts.tsx}` and
  `remotion/src/components/`: `Common.tsx` (Frame, fades, JSON loader), `PixelFont.tsx` (the camcorder's 5×7
  dot-matrix face, drawn in code), `Camcorder.tsx` (year stamp, REC), `Floor.tsx` (counts, ROTATE, stats, lower
  thirds, captions), `Prompts.tsx` (banner, modal), `StatusPage.tsx` (adapted from All Systems Operational's
  `remotion/src/components/StatusPage.tsx`, all-green state only), `DoorSign.tsx`, `Cards.tsx` (opening and end
  cards), `SlotLine.tsx`, `Bridge.tsx`. `remotion/render.mjs` bundles once and renders a job list through
  `@remotion/renderer` (the CLI rebundles for every still).
- **Fonts** (`remotion/public/fonts/SOURCES.md`, OFL 1.1 each): Jost 3.710 variable, roman and italic, downloaded from
  github.com/google/fonts (`Jost-VF.ttf` `6343b709…`, `Jost-Italic-VF.ttf` `15a6f7e3…`, `OFL-jost.txt`); Inter copied
  from All Systems Operational for the status page only (`Inter-VF.ttf` `29160a80…`, `OFL-inter.txt`). Nothing else.
- **Cues:** `.venv/bin/python -I scripts/m3_overlay_cues.py` (new) reads `timing/shot_times.json` and
  `timing/timing_map.json` → `remotion/src/data/overlay_cues.json` (counts, year ticks, per-shot stamp years, S11 beat
  pips, the bridge's sit and answer frames) and three made-up demo tracks in `remotion/public/data/`:
  `slot_demo_S1.2.json`, `slot_demo_S8.2.json` (a pinhole camera over `config/world.json`'s middle slot, x ±2.2 m at
  y 0) and `rec_demo_S2.2.json`. Frames are `round(t × 30) − start_frame`, i.e. on the edit's own frame grid. Against
  the M2 marks (which round `(t − shot start) × 30`): every cue on its mark, except "2" in S4.1 one frame later (20 vs
  19). Counts on the sung words (frame in shot):

  | Shot | Tokens |
  | --- | --- |
  | S4.1 / S6.3 / S11.1 | 1@0, 2@20 / 1@0, 2@19 / 1@5, 2@20 |
  | S4.2 / S6.4 / S11.2 | SUGAR on 3@0, PUSH on 4@40 (all three) |
  | S4.3 / S6.5 / S11.3 | 5@0, 5&@13, 5&6@18 / 5@0, 5&@12, 5&6@19 / 5@0, 5&@13, 5&6@19 |
  | S10.5 | 1@44, 2@60 (the sung "one", "two") |

  S11's beat pips at 0, 20, 40, 61 / 0, 20, 40, 60 / 0, 21, 41, 61. Year roll over S5.1–S5.2 (141 f): 2019@0, then
  sixteenths (5.01 f) 2020@66, 2021@71, 2022@76, 2023@81 (the cut), 2024@86, 2025@91 (the sung "name", the S5.2 mark).
  The bridge: she sits on "sat" (S10.1 f19), answers on "calls" (S10.3 f40).
- **Test plate:** `.venv/bin/python -I scripts/m3_overlay_bg.py` (new; seed 41 × 1000 + 3 from `config/seeds.json`
  main) → `renders/m3/remotion/bg/busy_dark.png` (warm dark gradient, blurred noise at three scales, dark
  dancer-sized blobs, warm washes and bokeh, 40 near-white points; mean luma 55.6, p5 23.0, p95 115.6, max 254),
  `renders/m3/remotion/bg/mid_grey.png` (#808080), and a copy at `remotion/public/gen/busy_dark.png` (git-ignored) for
  the previews. No footage, no reference photos.
- **Everything in one command:** `scripts/m3_remotion.sh` (new; about 60 s: cues, plate, `npx tsc`, then
  `.venv/bin/python -I scripts/m3_overlay_sheet.py jobs` → `renders/m3/remotion/jobs.json`, then
  `nice -n 10 node remotion/render.mjs renders/m3/remotion/jobs.json`, ffmpeg muxing the review audio
  (`config/timing.json` review_audio) under the previews, then `… m3_overlay_sheet.py sheet`). Logs:
  `renders/m3/remotion/{cues.log,render.log,m3_remotion.log}`. Outputs:
  - `renders/m3/remotion/stills/*.png`: 47 stills (transparent overlays at 1920×1080; opaque cards; textures at their
    own sizes). 58.6 s for the stills and MP4s, bundle 0.9 s.
  - `renders/m3/remotion/mp4/`: `preview_S5.1-S5.2_year_roll.mp4` (141 f: stamp, "50 / 100", the pinned door sign),
    `preview_S4.1-S4.3_chorus1_counts.mp4` (240 f), `preview_S8.2_slot_line_demo.mp4` (121 f); H.264 CRF 18 over the
    busy plate, AAC 192k from the review audio at the first shot's start (79.90, 47.87, 152.27 s). Roll frames checked
    at f60/66/71/81/91/120: 2019, 2020, 2021, 2023, 2025, 2025.
  - `assets/gen/tex/door_sign.png` (1600×1200 RGB, sha256 `bbacd141…`), copied from
    `renders/m3/remotion/stills/tex_door_sign_1600x1200.png`. **Run `scripts/manifest.sh`** (assets/gen is
    git-ignored). The DJ laptop's 16:10 texture is `renders/m3/remotion/stills/tex_status_screen_1920x1200.png`; copy
    it to `assets/gen/tex/` if the booth wants it.
  - `review/m3_overlays.jpg` (2662×3753, 0.88 MB, sha256 `2112f1b2…`): every overlay over mid-grey and over the busy
    plate, opaque pieces once, labelled with shot IDs. `review/m3_overlays_bridge.jpg` (2448×1570, 0.20 MB,
    `d57bba03…`): the bridge's design stills.
- **Compositions** (`remotion/src/Root.tsx`, 45, listed with their lengths by `getCompositions`): `<Piece>-<shot>` with the dot as a dash (Remotion IDs allow no dots
  or underscores), each its shot's exact length from `timing/shot_times.json`, cue frames from the marks or the cue
  file; text, timing and position as props; `bg` `none` (transparent, default), `grey`, `busy` or `black` for review.
  YearStamp ×4 (2015, the roll, 2025, 2026), Counts ×10, Rotate ×3, Stat ×3, LowerThird ×3, Banner, Modal, Rec ×2,
  Caption ×3, StatusPage + StatusScreen-texture, DoorSign-texture + DoorSign-S5-2, OpeningCard, EndCard (length from
  `calculateMetadata`: the `seconds` prop, else reading time), SlotLine ×2, Bridge ×5, two previews.
- **Review of the sheets** (looked at in full and at 1:1 crops over both plates), fixed before this draft:
  - Lighter halves of the stats and lower thirds were ivory at 72% opacity: 2.60:1 against mid-grey (full ivory
    3.51:1, about 10:1 over the busy plate). Now full ivory in Jost Light (300) beside SemiBold (600).
  - End card page 1 overflowed its top margin (heading at y 68 px) and read "Derived from / Sugar Push" as if the song
    were the source: now the title first, then "Derived from", 31 px rows; inside the 96 px margins.
  - Bridge: the first chair read as a camp stool (its back hidden behind her) and the bag as a bucket: now a metal
    folding chair seen empty first, her perched forward so the backrest shows, a duffel bag. The phone pose read as an
    arm across her face: long sleeves now separate the forearm from the head. The far shoe read as a second heel: it now
    sits a little forward, toe showing. The S10.3 caption and S10.5 counts sat on the glowing line: both moved to the
    bridge's empty top left (the standalone S10.3 caption too).
  - The S11 pips were 14 px and easy to miss: 18 px.
- **Guardrails checked on every still:** no company logo, colour or UI layout (the banner and modal have no app name,
  time, OS chrome or frosted glass; the status page is All Systems Operational's own invented page, unlabeled); company
  names only in the captions and on the end card; no faces (the bridge figure's head has no features); nothing reads as
  injury; no motif captioned (the stamp carries no time, so the clock motif stays uncaptioned); the reference photos
  are not used anywhere.

## Proposed decisions (agent; for the M3 gate)

1. **One look for the rendered layer.** Two voices: what is said on the floor in Jost (a Futura-like geometric sans:
   ballroom-poster lineage and 2015's wide-tracked caps), ivory `#f6f1e7` with a tight dark halo instead of boxes; what
   the camcorder says (year, REC) in a 5×7 dot-matrix face drawn as whole-pixel squares with a 2 px black outline. One
   accent the warm hall never contains, the slot's mint `#8af3e1`: the slot line, the lower-third rule, the banner's
   glyph and the modal's "Yes" (the pull back into the slot). Camcorder red only on REC. Motion: hard cuts on the beat
   for counts and years, 6-frame fades for labels, nothing bounces, scales or drifts; only the REC dot (following her),
   the slot line (following the camera) and the banner (arriving) move. Layout: REC top left, stats top right, the year
   bottom right (where camcorders burn the date), one lower-left column for counts, lower thirds and captions (never at
   the same time), ROTATE alone in the centre. Margins 120 × 96 px.
2. **The year counter is a camcorder date stamp showing the year only.** No day or time: a time would caption the
   clock motif. Proposed on every shot from S1.2 to S12.3 except S9.9 (the break's darkness) and the bridge S10.1–S10.6
   (no camera in the clean world); per-shot years in `overlay_cues.json` `year.per_shot`. The brief names it only at
   S1.2, S5.1–S5.2 and S7.1; showing it throughout is the agent's reading of "a year counter says why".
3. **The roll** holds 2019 for 2.2 s under "50 / 100", then ticks a year per sixteenth note and lands on 2025 on the
   sung "name" (the S5.2 mark), so "Cover +$3/mo" and 2025 arrive together.
4. **Counts follow the sung words, not the dancers' beats** (closing decisions 6's open point): the viewer sees SUGAR
   when they hear "Sugar", although the lyric's "three" falls on the dancers' 5. One token at a time, hard cut on its
   word; "5&6" builds on "Five", "and", "six". The rig keeps the real count.
5. **"Counts speed up" (S11)** as eight beat pips under the sung token, one lit per beat of the 8-count, twice the
   sung rate, as the montage cuts on every count. An invention; easy to drop (the `pips` prop).
6. **ROTATE** in tracked caps at the centre, on the instructor's voice (S3.1 f11, S6.1 f8), held 1.8 s then a 3-frame
   fade. **"Rotate."** on the freeze is quieter: sentence case, Jost Regular, fading in on the last call (f194) and held
   to the end of S12.3 (71 frames).
7. **Lower thirds** keep the brief's text: "Partner N:" light, the grievance semibold, a short mint rule above.
   **Captions** set the part before the colon semibold; lower left, except in the bridge, where the slot line runs
   along the bottom and they go top left.
8. **The banner and modal are the kit's own.** Banner: an ivory card dropping in at top centre, an invented sugar-cube
   glyph on a mint tile, no app name or time stamp. Modal: dimmed frame, centred card, a big mint "Yes" and a small grey
   "No". **"Yes" and "No" are invented wording** (the brief gives only the title).
9. **The status page is All Systems Operational's, unchanged**, all green: its banner "All systems operational" in
   sentence case, its generic services and its stale stamp "Last updated: Thu 11:15 a.m.", so the callback reads.
   Rendered full frame (S9.6) and as a 1920×1200 laptop texture.
10. **The door sign is a felt letter board in an oak frame** (the social's own easel sign, a 2010s staple), "Cover" over
    "+$3/mo". The overlay version is the same drawing pinned to the sign's four corners (a homography as CSS
    `matrix3d`; `quad` or per-frame `quads`), optionally letters only; the demo pin is made up.
11. **Opening card:** the brief's words without a full stop, the link shown without `https://`. The repo link
    `https://github.com/Derivative-Work/sugar-push` is a **placeholder** (`REPO_URL` in `remotion/src/config.ts`).
12. **End card** in two pages over near-black, cross-faded: "Sugar Push" / "Derived from" (a credits grid), then the
    conflict-of-interest disclosure. Default length is reading time (All Systems Operational's rule: credits at
    260 wpm, prose at 160, plus 2 s each): 108 + 73 words → 57.3 s (1,719 frames); `seconds` overrides it at M7, and
    page 1 gets its share by reading time. Wording, as marked in `remotion/src/components/Cards.tsx`:
    - From the brief, verbatim: the Influence line ("ZABA-era Glass Animals (2014). No samples, melodies, lyrics or
      imagery are taken."), the first two disclosure points, the Callbacks (rearranged from "Fit with the series").
    - From the brief, trimmed: the third disclosure point drops "so the All Systems Operational disclosure carries over"
      (a note to us, not viewers). The Influence point sits only in "Derived from", not repeated in the disclosure.
    - From the M3 task: "generated with Suno v6", "Instructor's voice: the creator".
    - **Invented:** "Lyrics: Claude (Anthropic)" as a credit line; ", post-filtered with music-deslop" (decisions 7);
      "Partner's whispers: Suno v6, in the take" (the planning chat asks to credit the whisper voice); "Numbers on
      screen: Pew Research Center, 2015 and 2019 (71 / 100, 50 / 100); The Harris Poll with INTOO, 2026 (7 in 10)"
      (from F1 and F7; F7 is still to verify); "Human interventions: [n], each logged"; "Licence: video and assets
      CC BY-NC-SA 4.0 · code MIT" (decisions 2).
    - **Placeholders:** "Video: Claude Code, with Blender and Remotion" (the route is chosen at M4), the repo link, the
      intervention count, and "Before release, [labs] audited the lyrics and captions ([date])." (M6).
13. **The slot line's interface for Blender:** one JSON per shot in `remotion/public/data/`, one entry per frame:
    `a`, `b` (endpoints in 1920×1080 image pixels, clipped to the near plane), `wa`, `wb` (the line's projected width
    at each end, so it tapers with depth), optional `on: 0`. Proposed physical width 4 cm. Drawn as a tapered quad: a
    hard near-white core (at least 2 px) under two mint glow layers. S1.2's "glows onto the floor" draws out from the
    centre over 20 frames while the glow rises. It is drawn over everything: if the dancers' feet should cross in front
    of it, Blender needs to export a holdout matte too.
14. **REC** is steady (no blink: the camera never stops), top left. The tracking variant reads one `[x, y]` per frame
    (`points`, the Follow's head projected through the shot camera), leaves the corner on S2.2's mark ("tapes", f23)
    over 12 frames and sits 70 px right of and above the point.
15. **The bridge's vector world** (design stills only): two flat plums for wall and floor, the slot line in mint
    running in from the left and ending at her toes, a grey metal folding chair just past its end, a packed duffel bag.
    She is an adult figure in profile with no features (plain head, low bun, long-sleeved dusty-rose top, slate
    trousers), perched forward towards the slot. The chair is seen empty first; she sits on "sat". The phone lights and
    rings (two pulsing arcs) on her lap, and she picks up on "calls". Close-ups are crops of the same drawing, so they
    stay sharp. The toe lifts 16° about the heel over 8 frames before each sung count and lands on it.

## Not done, and notes for the lead

- No Blender exports yet: the slot line, the REC path and the door-sign pin all run on made-up demos in the formats
  above.
- Overlays for the edit (ProRes 4444 with alpha, as All Systems Operational's M5) are not rendered at M3;
  `remotion/render.mjs` takes any codec and composition.
- Not designed: S10.2's trembling hands as motion (the `tremble` prop exists, about 1.5 px), S10.6 (generated), any
  S9.9 overlay (none in the brief).
- `assets/gen/` is new (`assets/gen/tex/door_sign.png`): add it to the manifest.

## Open questions for the human

1. The look: Jost, a camcorder date stamp and the slot's mint as the one accent?
2. Counts on the sung words (as proposed), or on the dancers' beats? Keep S11's beat pips?
3. The year stamp on every shot except the break and the bridge, or only where the brief names it?
4. The modal's "Yes" / "No", and the banner's sugar-cube glyph?
5. The status page as All Systems Operational had it (sentence-case banner, "Last updated: Thu 11:15 a.m.")?
6. The end card's invented lines, especially "Numbers on screen", and the final repo URL?
7. The bridge figure (palette, featureless head, perched forward) and the letter-board door sign?
