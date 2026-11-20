# Human interventions

Append-only. Every human action: when, what, and why.

## 1. 2026-11-18 to 2026-11-20 (logged retroactively) — Planning chat and brief

- **What:** The human asked for a summary of public attitudes to Big Tech after the midterms and the Microsoft 365
  outage (2026-11-18), asked how a song about the wider sentiment would fit the channel, and asked for more topics. They
  proposed the concept: a song evoking ZABA-era Glass Animals ("which IMO touches on unhealthy relationships") with a
  West Coast Swing video, "dancers going back and forth between the same partners". They chose a fully generated or
  rendered video, "and the seams/slop would be part of the intended look", and had the brief made. They pushed the
  lyrics darker ("nowhere near dark enough both in lyrics or sound"), then back towards the style ("this is losing the
  style inspiration"), then the sound closer to it ("See about a closer match on the sound"), and had the result
  folded into the doc. They asked for more cuts and for visual darkness that would "suggest, don't directly show,
  ulterior motives or problems at home" (the Cut list tab and the eight undercurrent motifs), and finally for a list
  of the audio edits to make before video production (message 30).
- **Evidence:** `docs/planning_chat/` (30 messages, indices 0–29, 2026-11-18T15:37Z to 2026-11-20T02:08Z; snapshot
  taken 2026-11-20T05:02:41Z); the brief, main tab rev 17 and Cut list rev 2 (`docs/brief.md`, `docs/cut_list.md`).

## 2. 2026-11-18T16:36:16Z (Suno's created_at; logged retroactively) — Suno take

- **What:** The human generated the song in Suno and chose this take.
- **Take:** clip `54c628ec-7255-419c-b7d6-f29bacbb0159`, shared as https://suno.com/s/VuS4cHESHr06abc4, titled "The
  Hands Don't" on Suno. Model v6 (`chirp-hawk`), 259.28 s, task `gen`, the second take of its batch, sliders
  `style_weight` 0.8, `weirdness_constraint` 0.8, `aug_creativity` 3. Other takes aren't visible from the share page.
- **Style prompt:** a regrouped and extended version of the brief's (`log/prompts/m1_suno.md`); the exclude list is the
  brief's. The record doesn't say who rewrote it. Created 11 minutes after the planning chat's closer-match prompt
  (message 20).
- **Lyrics:** `lyrics/as_pasted.txt`, the brief's verbatim plus one intro tag line.
- **Why:** The agent has no access to Suno.

## 3. 2026-11-19 02:52 local (file time; logged retroactively) — Post-filter on the raw take

- **What:** The human ran the post-filter on Suno's download of the take (from the shell history):
  `uv run python -m postfilter.infer --in ~/Downloads/The\ Hands\ Don\'t.wav --out ~/Downloads/sugar-push-deslopped.wav --ckpt ../music-deslop-data/release/m6f_10k.safetensors --source suno`
  The output is 259.28 s, the take's length. music-deslop is at `68441e2` with a clean tree now; that it was the
  same at run time is assumed. The input file is no longer in `~/Downloads`.

## 4. 2026-11-19 23:44–23:46 local (file times; logged retroactively) — Logic edit, instructor, phone, stems

- **What:** In Logic the human edited the take and mixed a draft (`~/Downloads/sugar-push-draft.wav`, 255.24 s), and
  exported 13 stems (`~/Downloads/sugar-push-stems/`): Suno's 11 (lead and backing vocals, drums, bass, guitar,
  keyboard, percussion, strings, synth, other, brass), an instructor track, `Instructor (draft).aif`, and a phone
  track, `Phone.aif`. The edit removes about 5.4 s of the take around the [Break] and leaves a silence with the phone
  buzz in it (production log 2).
- **Human's words:** "A draft of the song is in ~/Downloads/sugar-push-* (timing frozen, but I need to re-record the
  instructor with a better mic)." The instructor is therefore the human's own recorded voice, to be replaced at the
  same timing.
- **Status:** timing frozen; the instructor take is a draft; no final master yet.

## 5. 2026-11-19 23:56–23:57 local (file times) — Ballroom reference photos

- **What:** Six photos of a real ballroom in `~/Downloads/sugar-push-reference/` (about 2600×1760 each, no EXIF).
- **Human's words:** "For the ballroom, use the one in ~/Downloads/sugar-push-reference as rough inspiration - it
  should look like it was ornate at one point in its history but has since fallen out of maintenance. The one
  pictured was known for playing this type of music for this style of dance before it closed."
- **Taken as:** inspiration for an original set, not a replica and not a model input (decisions 3).

## 6. 2026-11-20 — Production started

- **What:** "Let's get started with the brief in https://claude.ai/artifact/MctWPu388YjJNuZmGg27Xz…. The planning chat
  (which you'll need to archive later) is in https://claude.ai/share/ae134d0a-ed92-483b-864e-11533d4e5b9f. A draft of
  the song is in ~/Downloads/sugar-push-* … The song is from Suno, share link (which you'll need to archive details
  from) at https://suno.com/s/VuS4cHESHr06abc4. The previous projects are in the parent directory -- you may look but
  not touch. In particular, you may find the people kit from Ever Present and All Systems Operational useful. There
  are also examples of beat matching, video generation, etc. in the prior projects." Plus the ballroom note in 5.
- **Note:** the planning chat snapshot was taken at 2026-11-20T05:02:41Z, so its last message (2026-11-20T02:08Z) is
  in the capture; if the chat continues, it is captured again later.
