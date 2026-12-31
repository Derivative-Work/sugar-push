# Licence for the video and its assets

Copyright 2026 Albert Armea.

"Sugar Push" (the video) and its assets are licensed under the
[Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International licence](https://creativecommons.org/licenses/by-nc-sa/4.0/)
(CC BY-NC-SA 4.0). The full legal code is in [LICENSES/CC-BY-NC-SA-4.0.txt](LICENSES/CC-BY-NC-SA-4.0.txt).

The code is under the MIT licence instead: see [LICENSE](LICENSE).

This follows the rest of the series and is a default set at project setup (decisions 2), for the human to confirm
before release.

## What this covers

- The video in all its cuts, with its captions and thumbnail.
- The music: the Suno v6 take (54c628ec), its stems, the Logic edit and mixes with the instructor and phone tracks, and
  the post-filtered audio (`audio/`).
- The rendered frames, the generated stills and clips, the ballroom set and the figure library as built
  (`assets/figures/`).
- The on-screen text and graphics: the year counter, slot line, counts, lower thirds, pop-ups, captions, cards and
  every other label, and the frames the code renders from them.
- The production record, written by the agent: the logs and prompts under `log/`, the timing maps, the lyrics files,
  the documents under `docs/` (with the brief's mirror) and the planning chat in `docs/planning_chat/`.

## What this doesn't cover

- **Code** (`scripts/`, `blender/`, `remotion/`, `config/` and the build files): MIT, see [LICENSE](LICENSE). Where a
  source file holds both code and on-screen text or design, the code is MIT and the frames it renders are
  CC BY-NC-SA.
- **The people kit** (`blender/ep/`): from Ever Present, by the same author, published under MIT in All Systems
  Operational and copied from there (`blender/ep/README.md`). The figure library is built from MakeHuman's CC0 system
  assets (`assets/mpfb/`, not stored in git), with the MPFB add-on under its own licence.
- **The reference photos** (`assets/reference/`): photos of a real ballroom, supplied by the human as rough
  inspiration for the set. Not stored in git, not published and not licensed here.
- **The generative models** (FLUX.2 [dev], Wan 2.2, LTX-2.5, SAM 3.1, Suno v6, GPT-6.3 Astra and any others logged) are
  used under their own licences and terms and aren't offered here. Where those terms limit what can be passed on, or
  where the law gives generated material no copyright, this licence covers only what is ours to license. The music was
  made on a paid Suno plan (`docs/suno/clip.json`).
- **The phone's buzz** in the mix is "Cell Phone Vibrate (High Quality)" by DrewsifStalin, from Freesound via
  [Pixabay](https://pixabay.com/sound-effects/technology-cell-phone-vibrate-high-quality-34034/), under the Pixabay
  Content License, which doesn't allow it to be passed on by itself: its stem isn't published or licensed here.
- **The Suno page records** in `docs/suno/` are Suno's metadata for the take, kept as a record.
- **Company and product names** in the captions and sources belong to their owners.
- **The news reports, polls and company statements** behind the fact card are cited, not reproduced.

## Attribution

Credit "Sugar Push" by Albert Armea, made with Claude Code (Opus 5.5 and 5.6) and Suno v6, licensed CC BY-NC-SA 4.0, with a
link to the repository once it is public.
