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
