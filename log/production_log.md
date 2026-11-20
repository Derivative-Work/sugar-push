# Production log

Append-only. One entry per generation, render or analysis step.

## 1. 2026-11-20 — Project setup and inputs

- Brief read with the docs tools (doc `a6f98c1e-f0f6-4e86-914b-81ecc909eed5`, https://claude.ai/artifact/MctWPu388YjJNuZmGg27Xz):
  main tab (body `1ad47644-784a`) at rev 17 and the Cut list tab (body `868affd2-4043`) at rev 2. Raw reads kept in
  `docs/brief_reads/`; mirrored with `python3 -I scripts/mirror_brief.py docs/brief_reads/main_tab_rev17.json docs/brief.md "main tab"`
  and `… docs/brief_reads/cut_list_rev2.json docs/cut_list.md "Cut list tab"` (All Systems Operational's converter,
  with a tab label and the tab chip resolved).
- Planning chat: `node scripts/fetch_share.mjs https://claude.ai/share/ae134d0a-ed92-483b-864e-11533d4e5b9f docs/planning_chat/planning_chat`
  → `planning_chat.json` (snapshot "Planned song: Sugar Push (public opinion of Big Tech)", taken
  2026-11-20T05:02:41Z, 30 messages, indices 0–29, 2026-11-18T15:37Z to 2026-11-20T02:08Z, no gaps);
  `python3 -I scripts/chat_snapshot_to_md.py … > planning_chat.md` (892 lines). The page title read "Claude snapshot:
  226348"; the snapshot JSON is complete.
- Suno take: `node scripts/fetch_suno.mjs https://suno.com/s/VuS4cHESHr06abc4 docs/suno` (resolves to
  `suno.com/song/54c628ec-…?sh=VuS4cHESHr06abc4`, 33 JSON responses); `python3 -I scripts/suno_clip.py docs/suno 54c628ec-7255-419c-b7d6-f29bacbb0159`
  → `docs/suno/clip.json`, `docs/suno/lyrics.txt` (copied to `lyrics/as_pasted.txt`). Settings and prompt in
  `log/prompts/m1_suno.md`.
- Lyrics as pasted = the brief's lyrics verbatim (diffed) plus one intro tag line, `[Mallets, finger snaps, lazy groove]`.
- Audio, copied from `~/Downloads` (git-ignored; in the manifest):
  - `audio/track/sugar-push-draft.wav`: the human's Logic draft with the instructor and phone, 48 kHz stereo f32,
    255.24 s, sample peak −1.04 dBFS, −13.5 LUFS integrated, LRA 7.5 LU, sha256 `7517090f…`. Timing frozen
    (human interventions 4).
  - `audio/postfilter/sugar-push-deslopped.wav`: the post-filtered raw take (human interventions 3), 48 kHz stereo
    s24, 259.28 s (the take's length), sample peak −1.99 dBFS, −15.8 LUFS, LRA 8.0 LU, sha256 `50d15b9d…`.
  - `audio/stems/`: 13 Logic exports, AIFF 48 kHz stereo s16: Suno's 11 stems (253.95 s each), `Instructor (draft).aif`
    (254.50 s, `2f81a2ec…`) and `Phone.aif` (195.93 s, `d8fcc463…`).
- Reference photos: `assets/reference/1.jpg`…`6.jpg` (about 2600×1760, no EXIF), copied from
  `~/Downloads/sugar-push-reference/` (human interventions 5). Git-ignored; inspiration only (decisions 3).
- Environment: `PUPPETEER_SKIP_DOWNLOAD=1 npm ci` from All Systems Operational's `package.json` and lock (renamed;
  puppeteer 24.43.1, remotion 4.0.534; Chrome 148.0.7778.97 already in `~/.cache/puppeteer`); `uv sync` from its
  `pyproject.toml` and `uv.lock` (renamed; torch 2.8 cu128, WhisperX 3.8.6). GPU idle (RTX 5090, 309 MiB in use),
  262 GB free on `~`.

## 2. 2026-11-20 — Audio checks (CPU)

- `.venv/bin/python -I scripts/m0_audio_checks.py` → `timing/m0_audio_checks.json`.
- **The edit.** Onset envelopes of the draft against the post-filtered take, in 4 s windows: the draft follows the take
  at 0 offset (−44 samples, −0.9 ms) from 0 to about 186 s, then runs 5.443 s ahead of it (offset +261,260 samples)
  from about 193 s to the end. So about 5.4 s of the take was removed at the [Break] and replaced by the silence and
  phone. 255.24 = 259.28 − 5.44 + 1.4 s of silence at the end (253.6–255.2 s).
- **The stems are on the draft's timeline.** At 1 ms resolution the lead stem lines up with the draft at −1 ms at 15,
  60, 120, 170, 200 and 240 s (before and after the edit), the drums stem at −1 to −4 ms. Waveform correlation of the
  draft with either the stem sum or the post-filtered take is only about 0.5, as expected after mixing and mastering
  (EQ and compression change phase); which of the two the draft was mixed from is for the human to say.
- **Added tracks.** Instructor (draft) sounds at 4.73–7.27 and 7.99–10.55 s (the count-in, over the intro rather than
  over black), 34.49–37.81 s and 99.90–101.57 s (before each pre-chorus) and 251.18–252.48 s (the final "Rotate."). The
  phone sounds at 190.00–193.26 s.
- **Silences.** In the music stems (instructor and phone left out), below −60 dBFS: 187.81–192.68 s (4.87 s). In the
  draft: 189.11–190.00 s and the 1.6 s tail. Two bars at 89.15 bpm would be 5.38 s; the measured gap depends on the
  threshold and reverb tails, so M2 measures it on the beat grid.
- **Tempo.** `librosa.beat.beat_track` on the drums stem (22.05 kHz, start 92): 89.15 bpm in every 30 s block from 30 s
  on (92.2 in the first 30 s), 368 beats from 3.51 to 249.55 s. Beat intervals sit at 0.650 and 0.673 s (one tracker
  hop apart), so the true period is between 89 and 92 bpm; M2 fits the grid properly.
- **Where the music sounds** (RMS spans, merged over short gaps): lead vocal 13.2–69.1, 73.1–187.0, 192.7–235.8 and
  242.3–252.5 s; bass drops out at 37.9–47.0 and 102.1–111.3 s (the two pre-choruses, after each "Rotate!"), 134.1–149.5 s and
  186.7–203.5 s (the break and bridge). The lyrics fill nearly the whole 4:15, so the cut list's 3:15 estimate is short
  by about a minute (AI changes 2).

## 3. 2026-11-20 — Kit, licences, plan

- People kit: `blender/ep/` (figlib, gait, make_figures, stage_props, figure_sheet, motion_sheet, gb) from
  `../all-systems-operational/blender/ep/` at 701009f, byte-identical to Ever Present's HEAD (4da715a);
  `assets/figures/figures.blend` (library v6, sha256 `a587ce45…`, identical to Ever Present's) with `assets/mpfb/`
  (427 files: `assets_pack`, `clean`, the MPFB 2.0.18 add-on zip). `blender/ep/README.md`; decisions 1.
- Licences: `LICENSE` (MIT) and `LICENSE-media.md` with `LICENSES/CC-BY-NC-SA-4.0.txt` (decisions 2).
- `config/seeds.json` (main 41); `scripts/manifest.sh` (this project's folders); `.gitignore`.
- Plan: `docs/plan.md` (milestones M0–M8).

## 4. 2026-11-20 — M1: transcripts and spot checks (GPU, WhisperX)

- `cp -r ../all-systems-operational/.venv/nltk_data .venv/ && chmod -R go-w .venv/nltk_data`; then
  `NLTK_DATA=$PWD/.venv/nltk_data .venv/bin/python scripts/transcribe_vocals.py "audio/stems/<stem>.aif" timing/whisper_<name>.json`
  on the lead, backing and instructor stems → `timing/whisper_{lead,backing,instructor}.json` with logs beside them
  (WhisperX 3.8.6, large-v3; the script is All Systems Operational's, default path changed).
- `NLTK_DATA=… .venv/bin/python scripts/m1_spot_checks.py` (new) → `timing/m1_spot_checks.json`: eight short windows of
  the lead and backing stems summed, transcribed alone (VAD onset 0.2), and the same windows cut from the draft as
  listening clips, `audio/check/<window>.wav` (24-bit).
- **Instructor (draft):** "five, six, five, six, seven, eight" at 5.13–10.27 s, over the intro; "Thank you(r) partner,
  rotate" at 35.15–36.88 s; "Rotate" at 100.25 s and 251.23 s.
- **Whispered partner lines:** all four are there. "Cancel anytime" at 67.19 s after chorus 1 and again at 73.18 s
  (doubled in the backing stem); at 124.03 s after chorus 2; in the final chorus at about 227.5 s (backing, under
  "Don't leave, don't leave anymore") and 234.58 s (lead). "They all come back" at 202.13 s.
- **Words to check by ear** (Whisper mishears sung words; AI changes 3):
  - 17.1–18.0 s: "All you wanted was the tapes" is heard as "…was a taste" in both passes.
  - 165.7–167.9 s: "March, twelve strangers" is heard as "March 12" in both passes. The verdict (F9) was on March 25.
  - 179.0–180.1 s: "A day, a night, no lights" is heard as "Late at night, no lights".
  - 234–254 s: no "Sugar… push" in either stem; the outro is "The faces change / The faces change / The hands
    don't" (241.9–248.2 s).
- The rest reads as the brief's lyrics with ordinary mishearings ("code on, code off", "the hump past the fields").
  `lyrics/as_sung.txt` waits for the human's listen and the forced alignment at M2.
- GPU back to idle afterwards (309 MiB).

## 5. 2026-11-20 — M2: timing map, shot cues, SRTs, review video

- **Whisper positions, second pass.** The M1 spot checks had clamped the chorus 2 and bridge whispers to their windows'
  starts, where the lead is singing other words. The stems' levels show gaps at 131.0–133.0 s and 207.1–209.0 s; four
  windows added to `scripts/m1_spot_checks.py` and rerun (`ch2_whisper_gap`, `bridge_whisper_gap`,
  `final_backing_whisper`, `outro_sugar_push`). Heard: "Cancel anytime" at 131.42 s, "They all come back" at
  207.30 s, "Sugar…" at 236.25 s; the backing at 227.5 s is "Don't leave" doubled, not a whisper (AI changes 4).
- **`lyrics/as_sung.txt`**: the brief's lyrics with the take's changes (a second "Cancel anytime" after chorus 1,
  "scrolling" four times, the outro's extra "The faces change"); whispers marked "~ ". Words still to be repainted
  ("the tapes", "March, twelve", "Sugar… push") are written as intended.
- **`scripts/timing_map.py`** (All Systems Operational's, adapted; `config/timing.json`):
  - Alignment: WhisperX wav2vec2 per line, lead lines on the lead stem, whispers and three backing-heavy lines on the
    lead and backing stems summed (`timing/check/vox.wav`). Window overrides for 15 lines the lead transcript can't
    anchor, each explained in the config; two of them fix first words the aligner stretched back over a held note
    ("Never" from 158.84 to 161.64 s, "Nobody" from 182.59 to 184.56 s). 395 words; the 14 below score 0.3 are short
    function words.
  - **Tempo drifts.** The tracked beats sit up to 0.4 s off a straight line, smoothly: about 92 bpm at the start
    (the prompt's tempo), 89.6 from about 40 s to 125 s, 88.6–89 by the breakdown, 89 after the break. A local fit
    (±8 beats, two passes, outliers over 45 ms dropped) leaves 9.7 ms of jitter before the break and 12.2 ms after.
    Outliers: one beat at 83.99 s and three under the outro's quiet "Sugar… push" (238.5–239.9 s), where the tracker
    slips.
  - Bars and counts: bar 1 and count 1 where the chorus's "One" lands (47.88 s; 208.99 s after the break). Every
    chorus "One" is count 1; the breakdown, the bridge and the final chorus start on count 1; each chorus line is one
    bar. The instructor's "five, six, seven, eight" (8.05–10.09 s) falls on counts 5–8, so the dancers' first 1 is at
    10.73 s (bar 5) and Verse 1 comes in on count 5. The [Break] is exactly two bars (bars 71–72); the grid is
    interpolated through it (14.04 steps of the edge tempo, so the edit kept the phase to within 0.04 beat).
  - Events: break_drop 187.16 s, phone 190.00–193.73 s, music_back 192.69 s, music_end 253.60 s, drums in 0.89 s,
    rotate 36.32, 100.25 and 251.23 s.
  - Sections carry the year on screen (`section_years`, from the brief's table).
- **`config/shot_cues.json`** and **`scripts/shot_times.py`**: the Cut list tab's 75 shots conformed to the draft,
  plus 14 lettered inserts (decisions 6) → `timing/shot_times.json`. 89 shots, mean 2.88 s; video 265.6 s with a
  12 s placeholder end card. Outside 1.5–4.5 s, all on purpose: S5.3 and S5.4 (1.34 s, the cut list's 2-count coat
  cuts), S1.1 (5.46 s, the opening card), S3.1 and S6.1 (4.6–4.7 s, the rotations), S9.9 (5.57 s, the break) and
  S12.3 (8.84 s, the final freeze).
- `scripts/export_srt.py` → `lyrics/as_sung_lines.srt` (69 cues), `lyrics/as_sung_words.srt` (395 cues).
- `scripts/m2_review.py` → `review/m2_timing.mp4` (960×540, 265.6 s, 7.1 MB): each shot's cut-list text, inserts in
  orange, marks, the dancers' count large on every beat, the as-sung line word by word (whispers in violet), the
  instructor and break events; the draft with a click (highest on count 1, higher on count 5). Frames checked at
  10.8, 51.0, 74.0 and 190.5 s.
- `scripts/m2.sh` runs all of M2 (about 20 s); rerun it when the repaints and the new instructor arrive.

## 6. 2026-11-20 — M2b: the post-filter arc on the draft, for the human's listen (decisions 5)

- **Post-filter, full strength:** in `~/Code/music-deslop` at 68441e2 (clean tree before and after; the checkpoint the
  human used on the raw take): `/usr/bin/time -v uv run --frozen python -m postfilter.infer --in <repo>/audio/track/sugar-push-draft.wav --out <repo>/audio/postfilter/.new-draft-deslopped.wav --ckpt ../music-deslop-data/release/m6f_10k.safetensors --source suno`
  (22.4 s, 7.0 GB peak RSS; `log/render_logs/m2b_postfilter.log`). The filter's own fallback eased its change in
  three passages: 0.3–2.7 s (to 90%), 101.8–106.1 s (69%) and 233.3–238.7 s (82%). Renamed to
  `audio/postfilter/sugar-push-draft-deslopped.wav`.
- **The arc:** `.venv/bin/python -I scripts/postfilter_arc.py` (new; `config/postfilter_arc.json`) →
  `audio/postfilter/sugar-push-draft-arc.wav` (s24, peak −0.44 dBFS) and `timing/postfilter_arc.json`. music-deslop's
  strength is linear (its `infer.py`, step 6), so the arc is the draft plus a strength curve times the full run's
  change, which equals per-section renders crossfaded. Strengths are the brief's; each change ramps over the beat
  before the downbeat nearest the section's start (into Verse 2 at 79.9 s, Verse 3 133.4, Verse 4 149.6, Breakdown
  165.7, Bridge 192.7, Final Chorus 209.0).
- **How big the change is:** at full strength, 28.6–35.0 dB below the music by section (the Break 40.4). By band it
  lives in the top end: 37.8 dB below the music under 1 kHz, 31.7 at 1–4 kHz, 24.3 at 4–8 kHz, 20.7–22.1 above
  8 kHz. So the arc changes the air of the mix (shakers, guiro, hats, sibilance, reverb tails), not its body.
- **Listening material** (`review/m2b/`, MP3 320k): `sugar-push-draft-arc.mp3` (the whole draft with the arc);
  A/B pairs, the same four bars at full strength, a second of silence, then raw: `ab_chorus1_full_then_raw.mp3`
  (bars 19–22), `ab_verse3_full_then_raw.mp3` (51–54), `ab_breakdown_full_then_raw.mp3` (63–66); and the arc's
  steps as heard: `arc_verse3_into_verse4.mp3` (bars 54–58, 0.5 → 0) and `arc_breakdown_break_bridge_final.mp3`
  (bars 69–80: 0.5, the break, the bridge at 1.0, the final chorus at 0).

## 7. 2026-11-20 — Post-filter at full strength for review; the arc archived

- `audio/postfilter/sugar-push-draft-deslopped.wav` (production log 6) checked against the draft: same length
  (12,251,519 samples), 0-sample lag at 60–70 s, sample peak −0.18 dBFS, −13.5 LUFS, sha256 `ff69abc4…`.
  `config/timing.json` `review_audio` now points at it (decisions 7); it takes effect from the next review build, and
  `review/m2_timing.mp4` stays as approved.
- `mv audio/postfilter/sugar-push-draft-arc.wav archive/audio/m2b/` (decisions 7).

## 8. 2026-11-20 — M3: the overlay kit (Remotion; built by a subagent, reviewed by the agent)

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
- **Lead agent's review:** both sheets read in full; the end card (page 1) and a lower third checked at full size: legible over both plates, facts as in the brief, invented lines and placeholders marked as the draft lists. Full draft with the subagent's proposals and open questions: `log/drafts/m3_overlays.md`.

## 9. 2026-11-20 — M3: the ballroom set, grey-box-plus, and its lighting board (built by a subagent, reviewed by the agent)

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
- **Lead agent's review** of both sheets: the hall reads as the brief's faded ballroom (bulb-lit arch, frieze with string lights, plum walls, the cooling from 2015 to 2026 with dead bulbs and LED replacements); clock, window across the street, envelope, camcorder, tapes and the dark states all as the shot list needs. One fix: the "Cover +$3/mo" card was on the door in 2015, but the price rise is Verse 2's (F3, S5.2). `set_door_sign(on, frame=None)` added to `blender/ballroom.py` (a `door_sign` argument to `build()`; default: up from 2019, keyable for S5.2). Board rebuilt: `blender -b --factory-startup --python blender/ballroom.py -- --board --props` (29.9 s; `renders/m3/ballroom/board_rerun.log`), which also picks up the overlay kit's `assets/gen/tex/door_sign.png`. Checked: no card in 2015; the letter board from 2025.
- `blender/ep/gb.py` reads `config/look.json` at import (Sandbox Rhapsody's probe look, which this project doesn't have), so both Blender parts copy its `rng` formula instead of importing it; the vendored file stays as copied.
- Full draft with the subagent's proposals and open questions: `log/drafts/m3_ballroom.md`.

## 10. 2026-11-20 — M3: the dance rig (built by a subagent, reviewed by the agent)

- **New files.** `blender/dance_steps.py` (the choreography on the beat grid; pure Python and numpy, no bpy),
  `blender/dance_body.py` (library people as local rigs, FK and two-bone IK, keying, the guide joints, the contact
  checks), `blender/dance.py` (the API `add_dancers()` and the CLI: plain floor, lane marks, cameras, previews,
  stills, depth guides, checks), `blender/dance_post.py` (the repo's `.venv`: OpenPose-style pose guides, MP4s with
  sound, contact sheets, the REC-dot track), `blender/dance_ballroom_test.py` (the API inside the ballroom),
  `config/dance.json` (cast, patterns, step geometry, cameras, spans, render sizes).
- **Copied in, not imported**, from All Systems Operational at 701009f (MIT), each named in `dance_body.py`'s
  docstring: class `Body` (FK from rest matrices plus a basis per bone, analytic two-bone IK, hand axes, palm normal
  and finger flexion measured on the library meshes, wrist limits 25/25/15/10° and forearm twist) and `Rec` from
  `blender/perf.py`; `key_series` from `blender/coverage.py`; the local copy of a linked person from `own_copy`
  (`perf.py`) and `variant` (`poses.py`); linking the library from `load_people` (`aso_kit.py`); arm spheres against
  body meshes split by bone weight from `blender/contact.py`. Changes: `Body` starts from the rig's rest (A-pose), not
  the library's stand pose; memo invalidation per subtree; `two_bone` returns the wanted reach ratio. The depth
  guide's compositor (mist, `1 − mist^0.6`) follows `../ever-present/blender/depth_guide.py`; nothing else from
  Ever Present.
- **`blender/ep/gb.py` is not imported:** it reads `config/look.json` at import, which this project doesn't have.
  `dance_steps.rng(name)` is the same formula (main seed plus a fixed offset per stream name).
- **Seeds:** `config/seeds.json` main 41 (unchanged), through three named streams: `m3_dance_style` (each dancer's
  step scale, lean scale, knee dip, free-arm height, head tilt, foot turn-out, weight share and stance width, drawn
  in cast order), `m3_dance_class_lane<i>_seg<k>` (the class's patterns per lane and segment between rotations;
  `seg0` and `seg1` used here), `m3_dance_restart_<k>` (each couple's restart offset after rotation k + 1; `_0`
  used). Everything else is deterministic: a rerun gives the same frames.
- **API** (`blender/dance.py` docstring): `add_dancers(span=(bar_a, bar_b), lanes=None, into_current=True,
  checks=True, contacts=True) -> dict` links the people, solves and keys them into a `dancers` collection of the open
  scene (nothing else touched; the frame range widened to cover them) and returns the collection, frames, each
  person's rig and role, the Follow's and her partner's track per frame (for cameras), the check numbers and the
  joints per frame. Spans are bar.beat (`"14.3"`); an integer end bar runs through that bar. Any frame can be solved
  alone (no state carried between frames).
- **People** (`config/dance.json` cast; library v6 `fig_<nn>_stand`, linked, then local copies, the library's sway
  loop dropped; all adults, MakeHuman age 0.57–0.85, about 34–64 y): the Follow is fig 19 (a woman, 1.74 m,
  ponytail); Lead 1 fig 14 (a man, 1.78 m); Lead 2 fig 46 (a man, 1.79 m, the same outfit as Lead 1, so "Lead 2 looks
  almost like Lead 1"); the instructor fig 13 (a woman). Leads by lane (−Y first) 24, 20, 46, 14, 11, 16, 32 (fig 11
  is a woman lead); follows 3, 21, 9, 19, 37, 27, 15. Rigs sit at the world origin unrotated, so armature space is
  `config/world.json`'s frame; only bones move (Hips keyed with location).

#### How the dance is built

- **Beat grid.** `timing/timing_map.json` beats, bars and counts; a count is looked up on the smoothed beat times,
  "&" at `swing` 0.66 of the beat (`config/dance.json`). Every foot lands half a frame before its count, so the
  frame nearest the count shows the contact.
- **Patterns** (6 counts; follow starts on her right foot, lead on his left), as tables of body-centre positions in
  the couple's frame (along the slot from the lead's home toward the follow, and across it), facing, foot and count:
  - sugar push: she walks 1, 2 toward him, taps on 3 (compression, "sugar"), steps back on 4 ("push"), anchors
    5&6 at her end; he rocks back on 1, replaces on 2, taps on 3 (receives), steps on 4 (sends), anchors 5&6. Two
    hands.
  - left side pass: he steps out of the slot to his right on 2, she walks past his left side on 3&4, both turning
    half a turn counter-clockwise, he steps back in on 4; anchor 5&6 at the other ends. One hand (his left, her
    right).
  - underarm pass: he steps out to his left on 2–3 and raises his left hand over her head; she passes his right
    side turning half a turn clockwise under it; anchor at the other ends.
  The lead's home moves 0.15 m along the slot per pass (alternating), so couples stay centred on the slot.
- **Distances per pairing** from the two rigs: connection height = mean rest hip height + 0.12 m (about her
  waist); anchor distance A (pelvis to pelvis) where both arms reach 95% of their length at that height with the
  anchor's lean back; compression C = 0.6 A within 0.52–0.62 m. A comes out 0.78–0.83 m (the library's arms,
  shoulder to palm centre, are about 0.54 m).
- **Bodies, per frame** (stateless, so any frame can be solved alone): feet from the floor points (ball pivot for a
  tap, heel pivot for a toe-up), the hips as high as both legs reach (98.5% of the leg) less a 3 cm soft knee and a
  1–2 cm dip after each weight step, the pelvis over the weight foot soon after each step (a Hermite curve through
  keys from the feet), a third of the lean in the pelvis and the rest through the spine, the chest turned toward the
  partner (up to ±22°), legs by two-bone IK with the knee over the foot, feet and toes oriented. Connection points:
  where both partners' arms are equally extended along the line between the joined shoulders, at the connection
  height, two hands inset 3 cm toward the couple's axis; the underarm turn's hand rises to 11 cm over her head, 22%
  of the way from her head to his shoulder. Palms 2 cm either side of the point (lead palm up and toward her, follow
  palm down), arms by two-bone IK (three passes so the palm point lands), the shoulder blade turning up to 13°
  toward a far hand, hands by `hand_to` within the wrist limits. Free hands: relaxed beside the thigh, clear of the
  hips by the person's measured hip width + 7 cm, swinging against the legs when walking; the follow's free hand
  styled forward at the waist in a pass. Heads look at the partner (or the walking direction). Fingers: a light
  static hook (lead 24°/10°, follow 16°/6° per joint).
- **The sequence** (`config/dance.json` `sequence`; `plan.txt` in each span's render folder lists every couple's;
  the main couple's after the rotation: UAP LSP, then SP ×4 for chorus 1):
  the dancers' first count is bar 5.1 (10.73 s); a 2-count starter (in-place weight changes) and six patterns end
  in the anchor on beats 52–53 (bar 14.1–14.2, "Thank you partner" at 35.15 s). The Follow and Lead 1 (lane 3,
  y 0): SP SP LSP SP UAP SP (the cut list's S2.2 clean sugar push, S2.4 travelling, S2.7 turn, S2.8 anchor).
  The class draws its own (stream `m3_dance_class_lane<i>_seg0`), with an even number of passes so every follow is
  at the +X end for the rotation.
- **The first rotation.** "Rotate" is called at 36.32 s; the release beat is the last beat at or before it, 54
  (bar 14.3, count 7, 35.95 s, the S3.1 cut). Every follow lets go over the half beat before it and walks one lane
  toward −Y on 54–59 (six steps: two short, four of about 0.5 m; the first turns only halfway, so no hand is held
  while the body turns away), and the class starts again: the Follow and Lead 2 (lane 2, y −2.4) on beat 60
  (bar 16.1, count 5) with an underarm pass and a left side pass, so chorus 1's "One" (bar 19.1, 47.88 s) is the
  count 1 of four sugar pushes (bars 19–24, the lyric's "one, two… sugar on three, push on four"); the other couples
  0–3 beats later (stream `m3_dance_restart_0`) with their own patterns, so the floor is never in unison. The −Y end
  follow (fig 3) walks round the +X end of the slots (x 3.1 m, 18.6 m in 32 steps of about 0.62 m on the beat,
  54–85) to the +Y end lead (fig 32), who marks time until she joins on bar 22.4 (beat 87). Leads mark time
  (weight changes on the beat) from the release until their follow arrives. The instructor stands at (0, 9.8)
  facing −Y, shifting weight every other beat, the right hand up on a bent elbow from 0.9 s before the call to
  2.1 s after.

#### Builds and renders

- Commands (all from the repo root; GPU checked idle before, 309 MiB):
  ```
  renders/m3/dance/logs/run_all.sh        # (git-ignored) runs, in order:
  blender -b --factory-startup --python blender/dance.py -- --span rotation1 --what solve,preview,stills,guides \
      --cams side,overhead,line,wide --stills 1317,1337,1357,1377,1397,1416
  blender -b --factory-startup --python blender/dance.py -- --span chorus1 --what solve,preview,stills,guides \
      --stills 1436,1456,1476,1496,1516,1536
  .venv/bin/python -I blender/dance_post.py pose --span rotation1
  .venv/bin/python -I blender/dance_post.py pose --span chorus1
  .venv/bin/python -I blender/dance_post.py rec --span rotation1
  .venv/bin/python -I blender/dance_post.py rec --span chorus1
  .venv/bin/python -I blender/dance_post.py mp4 --span chorus1 --panels side,overhead
  .venv/bin/python -I blender/dance_post.py mp4 --span chorus1 --panels wide,line
  .venv/bin/python -I blender/dance_post.py mp4 --span rotation1 --panels side,line
  .venv/bin/python -I blender/dance_post.py mp4 --span rotation1 --panels wide,overhead
  .venv/bin/python -I blender/dance_post.py sheet
  blender -b --factory-startup --python blender/dance_ballroom_test.py -- renders/m3/dance/ballroom_test
  ```
- **Timings** (`renders/m3/dance/<span>/timings.json`, `logs/run_all.log`; RTX 5090 idle before, 309 MiB; Eevee
  640×360 at 8 samples for previews, 1280×704 at 4 for depth): rotation1 (358 frames, 15 people) 226 s in all:
  link, copy and solve with every check 8.8 s, previews 39–43 s per camera (side, overhead, line, wide), depth
  44 s; chorus1 (480 frames) 303 s: solve 12.7 s, previews 53–57 s per camera, depth 61 s. Peak RSS 2.5 GB. Post
  (CPU): pose guides 12 s and 19 s, MP4s about 35–45 s each, sheets 10 s. Whole pipeline 11 min 37 s.
- **Outputs** (git-ignored, 1.1 GB; for `scripts/manifest.sh`): `renders/m3/dance/<span>/` with `preview/<camera>/`
  (PNG), `stills/`, `guides/depth/` and `guides/pose/` (1280×704 PNG sequences, frames 1078–1435 and 1436–1915,
  song frames at 30 fps), `joints.npz` (66 points per person per frame), `camera_<name>_{guide,preview}.npz`,
  `cameras_hidden.json`, `labels.json`, `rec_track_side.json` (the Follow's face through the side camera at
  1920×1080, in the overlay kit's `{points: [[x, y], …]}` format), `checks.json`, `plan.txt`, `audio.wav`;
  `renders/m3/dance/previews/m3_dance_{chorus1_side_overhead, chorus1_wide_line, rotation1_side_line,
  rotation1_wide_overhead}.mp4` (1280×394 at 30 fps, H.264 CRF 22, AAC 160k: the review audio for the span plus a
  1760 Hz click on every count 1; a caption bar with bar.beat, the dancers' count and the main couple's pattern and
  count; 0.8–1.0 MB each).
- **Review images** (in git): `review/m3_dance.jpg` (the main couple on counts 1–6 of chorus 1's first sugar push
  and of the left side pass on bar 17.3, side and overhead, 300 KB), `review/m3_dance_rotation.jpg` (the rotation,
  wide, 149 KB), `review/m3_dance_class.jpg` (chorus 1, wide and from above, 167 KB), `review/m3_dance_guides.jpg`
  (depth and pose guide pairs, 92 KB), `review/m3_dance_ballroom.jpg` (the API test below, 116 KB).
- **API test in the ballroom:** `blender -b --factory-startup --python blender/dance_ballroom_test.py --
  renders/m3/dance/ballroom_test` builds the hall with `ballroom.build(year="2015", people=False)` (read-only use of
  the ballroom part's API) and adds the dancers with `dance.add_dancers(span=("19.1", "19.3"))`: 15 people in
  2.1 s, standing on the hall's floor at z = 0, rendered through the ballroom's `wide_entrance`, `slot_mid` and
  `overhead` cameras (6.1 s in all).

#### Checks (every solved frame, all 15 people; `checks.json` per span)

| Check | rotation1 (358 frames) | chorus1 (480 frames) |
| --- | --- | --- |
| Feet planted: horizontal and vertical speed of the ankle and the ball while planted (frame pairs) | median 0.02 mm/s, p99 0.09, max 0.17 (6,151 pairs) | median 0.02 mm/s, p99 0.09, max 0.20 (8,236) |
| Steps on the beat: solved landing frame minus count time × 30 | 271 steps, all within ±0.49 frame | 397 steps, all within ±0.47 frame |
| Hands at the connection: palm centre to palm centre on fully connected frames (design 40 mm: each palm 20 mm off the shared point) | 2,014 hand-frames: median 40.1 mm, p95 40.7, max 58.1 (Lead 2's left hand, underarm turn) | 4,715: median 40.0, p95 40.5, max 47.8; the Follow and Lead 2 at most 40.4 |
| Connected arms past their reach (97.5%) | 10 frames (Lead 2, the underarm turn's raised hand) | none |
| Wrists past the limits (25/25/15/10° + 2) | 0 | 0 |
| Hands and forearms vs own torso, head, thighs and the partner's (meshes riding their bones, `contact.py`'s spheres): hand-frames near / over 4 mm / deepest | 3,651 / 152 / 42.8 mm (a follow's fingertips on the lead's shirt at the compression) | 2,151 / 119 / 42.8 mm (the same); next: fingertips on hips 21 mm |
| Limb capsules between partners (torso, head, arms, thighs, shins, feet): pair-frames / over 1 cm / deepest | 213,920 / 87 / 51.5 mm (thighs passing in the underarm turn) | 432,880 / 120 / 47.6 mm (thighs passing) |
| Hips lowered for the legs to reach (lunges) | max 10.4 cm (the walk-round follow, 1.60 m, at 0.62 m strides); everyone else ≤ 6.6 cm | max 10.2 cm (the same); others ≤ 6.1 cm |
| Closest torsos between couples | 0.52 m (a follow leaving her old lead) | 0.63 m |

- Fixes made after looking (stills and close-ups in the scratchpad, not kept): partners first stood 0.6 m apart
  with the hands at hip-joint height, which also drove forearms into hips (connection raised to the waist, A from
  the reach); the underarm pass's raised hand landed on the lead's own head ("scratching his head") and his legs met
  hers between 2 and 3 (he steps out on 2, the hand goes over her head, wider passing lane); from the side camera
  the underarm pass hid her turn behind him (the main couple dances it while his left is away from the lens); free
  hands rested on the hips (hung lower, clear of each person's measured hip width); four 0.6 m rotation strides and
  0.8 m walk-round strides put the shorter follows into lunges (hips 0.31 m down; now six steps and 0.62 m); turning
  away before letting go put forearms 9 cm into torsos (hands released half a beat earlier, first step half-turned).

#### Lead agent's review

- Sheets read: `review/m3_dance.jpg` (the couple on counts 1–6 of a sugar push and a left side pass, side and overhead), `review/m3_dance_ballroom.jpg` (`add_dancers` inside `ballroom.build(year=2015)`: the class line in the hall through its wide, floor and overhead cameras), `review/m3_dance_guides.jpg` (depth and pose guides), `review/m3_dance_rotation.jpg`, `review/m3_dance_class.jpg`. Facing, connection, travel along the slot and the combined hall read right.
- Chorus 1 with Lead 2 is correct: the lead agent's brief to the subagent said Lead 1, against the cut list (S3.2) and `config/world.json`; the subagent followed the cut list.
- The rebuild script the subagent left in `renders/m3/dance/logs/run_all.sh` (git-ignored) is now `scripts/m3_dance.sh`, with the repo root found by git; otherwise unchanged.
- `scripts/manifest.sh` now skips `guides/` folders, as it skips other frame sequences: the guide PNGs regenerate from `scripts/m3_dance.sh`.
- Full draft with the subagent's proposals and open questions: `log/drafts/m3_dance.md`.
