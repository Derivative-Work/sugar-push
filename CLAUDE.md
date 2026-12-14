# Sugar Push

A breakup song the singer can't walk out of, set on a West Coast Swing floor that ages from 2015 to 2026 and melts as
it goes: the slot is lock-in, the sugar push is the chorus, "Rotate!" is switching between the same few partners, and
generated-video artifacts (identity drift, fused hands, cloned crowds) grow with a year counter as public opinion of
Big Tech falls. Psychedelic indie pop with alt-R&B soul, after ZABA-era Glass Animals, described by ingredient and
never by name. A season 2 bookend. The agent does the production; the human approves at each milestone gate, picks
takes, and supplies what the agent can't reach (Suno, Logic Pro, the instructor's voice, audits in other labs' apps).

**Start here:** the brief is the Claude Doc https://claude.ai/artifact/MctWPu388YjJNuZmGg27Xz (two tabs: the main tab
with concept, style prompt, lyrics, shot list S1–S12, undercurrent motifs, fact card F1–F15, disclosure and checklist;
and the Cut list tab, 75 shots S1.1–S12.4). Read it with the docs tools, not a web fetch; `docs/brief.md` and
`docs/cut_list.md` are plain-text mirrors (`scripts/mirror_brief.py`). The planning chat is captured in
`docs/planning_chat/`, the Suno take in `docs/suno/`. The milestone plan is `docs/plan.md`. Then read the latest
entries of `log/production_log.md` and `log/human_interventions.md`.

- **Conflict of interest:** Claude wrote the lyrics, and Anthropic is one of the AI companies this public mood is about
  (Partner 5 says so on screen). Anthropic's Microsoft 365 connector broke in the November outage the breakdown cites.
  The creator worked on Outlook and Word at Microsoft from 2014 to 2017. Any audit finding Claude rejects goes to the
  human.
- **Guardrails (brief):** no real people, faces or resemblance to known West Coast Swing champions, no recreated
  routines; labels not logos (company names only in factual captions and the fact card); uncanny, not injury (merged
  hands are fine, nothing that reads as a wound); no children on screen; the undercurrent motifs hint and are never
  captioned; nothing that reads as self-harm, and the window across the street stays lit to the end. No band, album or
  song names, and none of ZABA's signature images, in prompts or lyrics.
- **The ballroom** is original, after the human's reference photos in `assets/reference/` (private, git-ignored):
  ornate once, neglected since. The photos are never a model input and never on screen (decisions 3).
- **Audio:** the draft's timing is frozen (`audio/track/sugar-push-draft.wav`, 255.24 s); the stems in `audio/stems/` are
  on its timeline. The human will re-record the instructor at the same timing; the final master replaces the draft at
  M8.
- **Licence:** like the rest of the series, MIT code (`LICENSE`) and CC BY-NC-SA 4.0 video and assets
  (`LICENSE-media.md`), to be confirmed (decisions 2). The people kit (`blender/ep/`) comes from All Systems
  Operational's MIT copy; bring nothing across from Ever Present, which stays private.
- **Logs:** `log/production_log.md` gets one entry per generation, render or analysis step, with the command and output
  paths. Every human action goes in `log/human_interventions.md`. Anything the generator changed goes in
  `log/ai_changes.md`; deviations from the brief and open choices go in `log/decisions.md`. Every prompt and seed
  verbatim in `log/prompts/`; auditor outputs verbatim in `log/audits/`; drift interventions and post-filter strengths
  logged (brief). Nothing is deleted: rejects go to `archive/`. One git commit per logged step.
- **Seeds:** every random process reads its seed from `config/seeds.json`; main video seed 41.
- **Shot IDs** (S1.1–S12.4) never change: inserts take a letter suffix, removals retire their ID.
- **Large files** (audio, reference photos, figure library, generated assets, renders, the edit) stay out of git; run
  `scripts/manifest.sh` after adding any. Log the command that regenerates them. Check `df -h ~` before big renders.
- **Sibling projects** in `~/Projects` are reference only: read them for method, never modify them.
  `../all-systems-operational` has the latest shared scripts (captures, timing, Remotion, Blender sets, FK/IK posing
  and hand checks in `blender/perf.py`, `contact.py`, `poses.py`); `../ever-present` the depth-guided video route
  (`blender/depth_guide.py`, `scripts/depth_v2v.py`), image-to-video (`scripts/clips.py`) and stills.
- **Power:** every heavy generation or render run logs GPU and UPS power every 1 s, after Ration Your RAM and Twelve
  Months (human interventions 94). This covers ComfyUI batches, Blender renders and the rig's rounds of windows,
  Remotion, WhisperX and the post-filter. Run them through `scripts/power_run.sh <name> '<command>' ...`, which uses
  nvidia-smi, and `scripts/ups_log.py` for the UPS (apcupsd on the VM host, 192.168.122.1). It writes
  `log/render_logs/<name>_*` (tracked): the GPU and UPS CSVs, RAM, swap and VRAM, and the energy and peaks per stage
  in `<name>_power.json`. The production log entry quotes its "Power, whole run" line. Runs that overlap are logged
  as one run, because the UPS measures the whole machine. A short single-process read isn't a heavy run.
- **Tools:** Python steps run on this repo's `.venv` (`uv sync`; torch 2.8 cu128, WhisperX 3.8.6; WhisperX needs
  `NLTK_DATA=$PWD/.venv/nltk_data`, kept `go-w`). Captures use Puppeteer (`npm ci`; Chrome from `~/.cache/puppeteer`).
  Blender 5.2 (`blender`), ComfyUI in `~/ComfyUI` (LTX-2.3 22B with the union-control IC-LoRA and upscaler, FLUX.2
  [dev]) and WhisperX need the RTX 5090: schedule around other projects' renders and music-deslop training runs. The
  post-filter is music-deslop in `~/Code/music-deslop`.
