# Draft: M4 look test, phase 1 (preparation), for the lead agent to merge

Written by the M4 subagent, 2026-11-27, from human interventions 21 ("Go ahead with the look test once Ration Your RAM's
agent is done with its renders and research") and the lead's brief. Phase 1 only: nothing on the GPU, no ComfyUI, no
render. Nothing committed; the lead reviews and merges into `log/production_log.md`, `log/decisions.md` and
`log/ai_changes.md`. Proposed decisions and open questions are at the end.

## Production log entry: M4 look test, set up (CPU only; RTX 5090 idle throughout, 311 MiB)

- **Checks first:** load 0.7 to 1.3, 34 GB of RAM available, 146 GB free on disk, the GPU at the desktop's 311 MiB, no
  ComfyUI running. It stayed that way: every run below was CPU-only and under 1.2 GB of RAM.
- **New files:**
  - `config/m4_look.json`: the three shots (time ranges, rig span or stand-in, camera), the hidden-dancer rule, the
    Blender passes, the models, the Follow's description and prompts, the year looks, the stills and video prompts,
    and the artifact dial.
  - `scripts/m4_camera.py` (numpy only): each shot's camera path from the accepted rig's joints
    (`renders/m3/dance_round23/<span>/joints.npz`), the hidden dancers, a framing check and the pose guides (blender/dance_post.py's
    OpenPose renderer, imported) → `renders/m4/shots/<shot>/camera.npz`, `hidden.json`, `framing.json`,
    `guides/pose/`; the sheet `renders/m4/review/framing.jpg`.
  - `blender/m4_shots.py`: one shot in the ballroom (`ballroom.build()` for the year, its scale people off) with the
    dancers (`dance.add_dancers()` from the accepted span's start), the camera keyed from `camera.npz`. Passes: `depth`
    (the rig's mist encoding with the hall in it, haze off), `mask` (the Follow's visible silhouette as alpha, everyone
    and everything else a holdout), `final` (route (a): the ballroom's look, Eevee 64 samples, motion blur, depth of
    field on the favoured dancer's head). `--dry` sets up and checks; `--settings-only` runs every pass's settings and
    renders nothing.
  - `scripts/m4_look.py`: this project's ComfyUI client (upload, queue, wait, fetch, `/free`) and graph builders: FLUX.2
    [dev] text to image with reference latents, FLUX.2 restyle (start from a render, split sigmas), LTX-2.3 with the
    union-control IC-LoRA (first frame in place, depth guide, attention mask, last keyframe), LTX-2.3 image to video.
    Jobs `ref`, `face`, `frames`, `stills`, `b`, `c`, `dial`; `graphs`, `validate`, `prep`; `--dry-run` on every job.
    Each take's prompt and seed go verbatim to `log/prompts/m4_look.md` as it is queued, and every take to
    `renders/m4/takes.jsonl`.
  - `scripts/comfy_schema.py`: dumps ComfyUI's node schemas with ComfyUI's Python in CPU mode, the GPU hidden, no
    server and no model (`CUDA_VISIBLE_DEVICES= ~/ComfyUI/.venv/bin/python -I scripts/comfy_schema.py
    cache/comfy_schema.json`: 986 node classes, ComfyUI 0.42.1, 5.7 s, 1.17 GB peak RAM).
  - `comfy/api/m4/*.api.json`: the six graph shapes with placeholder inputs (`flux_t2i`, `flux_t2i_refs`,
    `flux_restyle`, `ltx_ic_guide`, `ltx_ic_guide_mask`, `ltx_i2v`).
  - `scripts/m4_look.sh`: the phase 2 driver, by stage: `check`, `blender`, `ref`, (the pick), `gen`, `review`.
  - `scripts/m4_review.py`: the per-shot routes side by side with the draft audio, the dial in a row, the contact
    sheet `review/m4_look.jpg`.
- **Changed:** `config/seeds.json` gains `m4_ref` (41–46), `m4_face` (41), `m4_frames` (41), `m4_stills` (41–43), `m4_b`
  (41, 42), `m4_c` (41), `m4_dial` (41). This invalidates the dance's footwork cache (finding below).
- **Graphs:** built from the node chains of ComfyUI's own templates (Comfy Org, MIT; `comfyui_workflow_templates`
  0.11.89: `video_ltx2_3_ic_lora`, `video_ltx2_3_i2v`, `image_flux2_fp8`), not from Ever Present or All Systems
  Operational. The IC-LoRA graph is the template's: `ltx-2.3-22b-distilled-fp8`, the IC-LoRA through
  `LoraLoaderModelOnly` and `GetICLoRAParameters` into `LTXVAddGuide`, the first frame through
  `LTXVImgToVideoInplace`, KSampler 8 steps, CFG 1, euler_ancestral, linear_quadratic, single stage at 1280×704,
  `LTXVCropGuides`, tiled decode. Route (c) uses the same checkpoint and sampler without the LoRA and guide, plus the
  i2v template's `LTXVPreprocess` (18), so the two routes differ only in the guide. Installed custom nodes:
  ComfyUI-LTXVideo, ComfyUI-KJNodes, ComfyUI-VideoHelperSuite; the graphs use core nodes only.
- **Commands run (all CPU):**
  - `.venv/bin/python -I scripts/m4_camera.py --pose --sheet` (0.6 s, 93 MB): cameras, framing and 315 pose-guide frames.
  - `blender -b --factory-startup --python blender/m4_shots.py -- --shot <S> --dry` for each shot (25 to 43 s,
    0.98 to 1.08 GB): the solved joints match round 23's `joints.npz` exactly over each window (max deviation 0.0 m
    for the Follow and her lead in all three) and the keyed camera matches `camera.npz` (0.0).
  - `blender ... --shot S6.3 --settings-only` (32 s, 0.98 GB): the depth, mask and final passes set up without error
    (1280×704; 4, 4 and 64 samples; BW, RGBA and RGB; motion blur only in the final). Run against the committed
    `config/seeds.json` so the footwork cache applied, then the M4 seeds put back (finding below).
  - `.venv/bin/python -I scripts/m4_look.py graphs`, `validate`, and every job with `--dry-run`: all graphs valid
    against the schema dump (every class present, every required input given, every link to an output of the right
    type, every model file installed). The filled prompts are in `renders/m4/dry/*.api.json`.
  - `scripts/m4_review.py --dry-run`, and one side by side for real into the scratchpad (three grey panels and the
    draft's audio: 1920×352, 2.67 s); `bash -n scripts/m4_look.sh`.
- **Outputs (git-ignored, 9.7 MB):** `renders/m4/shots/<shot>/` (camera, hidden, framing, pose guides),
  `renders/m4/review/framing.jpg`, `renders/m4/dry/`, `renders/m4/logs/`, `cache/comfy_schema.json`. Nothing left
  running.

### The three shots

| Shot | Year | Shot's time (song) | Rig source | Frames rendered | Camera |
| --- | --- | --- | --- | --- | --- |
| S2.2 "Clean sugar push, mid-shot" | 2015 | 17.357–20.678 s (99 frames) | verse1: the Follow and Lead 1's sugar push at beat 26, designed for this shot | 521–625 (105 = 8×13+1) | mid-shot, 50 mm, 3.2 m, 25° round toward his back so her face reads, chest height, tracking the couple |
| S6.3 "Sugar push; the lead's face drifts on the turn" | 2025 | 112.003–114.674 s (80) | **stand-in:** S4.1, chorus 1's first sugar push (beat 72, 47.88 s), the same line one chorus earlier, the Follow and Lead 2 | 1436–1516 (81) | mid two-shot over her shoulder onto his face, 50 mm, 3.0 m, 30° |
| S8.4 "The Follow, the only stable figure, mid-turn" | 2026 | 161.679–165.724 s (122) | **stand-in:** chorus 1's tuck turn (beat 84, 55.85 s), the Follow and Lead 2, the class dancing behind | 1676–1804 (129) | medium-wide, full figures, 36 mm, 4.0 m, 30° round toward his back, tracking her (reframed after the lead's review, below) |

- The shots' lengths are the timing map's (2.67 to 4.05 s, not 2.6 s each); the windows are padded to LTX's 8k+1
  frames and the edit trims them.
- **Why stand-ins:** the rig's accepted dance is bars 5–24. Chorus 2 would need rotation 2 and a designed
  `main_seg2` (without one the Follow's patterns there are drawn at random) and a new footwork build over 19 unreviewed
  bars; verse 4 has nothing. A look test compares routes, not choreography. The solve starts where the accepted span
  starts (frame-to-frame filters carry state), so the windows' poses are round 23's exactly.
- **Hidden** (a crew clearing the foreground, as the rig's side camera does): anyone with a joint in frame nearer the
  camera than the couple by over 0.6 m, or within 1.2 m of the lens. S2.2: lane 2's couple; S6.3: one follow; S8.4:
  lanes 0 and 1.
- **Framing** (`framing.json`): heads 40–140 px from the top in the two mid-shots, feet out of frame as a mid-shot
  should be, hands in frame throughout; S8.4 full figures, feet 590–620 px of 704. A first pass at 40 mm left a
  third of the frame above their heads, and at 15° the S8.4 class bunched to one side of her; both retuned.
- **Review audio:** each shot's own time in the draft. The stand-ins start on a beat as the shots do, so the steps
  land on the shot's beats (S8.4's dance count 1 falls on the music's 3, as the shot starts on bar 61.3).

### Prompts drafted (all in `config/m4_look.json`; written verbatim to `log/prompts/m4_look.md` when used)

- **The Follow's reference** (FLUX.2 [dev], 1152×1728, six seeds, one picked): a full-length woman of about 45 in front
  of a plain warm-grey backdrop, matched to fig 17 as cast (decisions 12–13; looked at in the round 23 stills): average
  height, medium, slightly full build, fair skin, long straight dark-brown hair, a fitted navy long-sleeved shirt,
  mid-blue straight jeans, navy sneakers with white soles. "An original, fictional person … does not resemble any
  celebrity, actor or known dancer"; no jewellery, text, logos or brand marks. Then a head-and-shoulders of the picked
  woman (her face at a usable size), made with the pick as its reference.
- **Route (b) keyframes:** the Blender final-look frame restyled into a photograph (the render as image 1 and the
  starting latent at denoise 0.8; the Follow's reference and face as images 2 and 3), "keep image 1's camera, framing,
  room layout … every person in exactly the same pose and position".
- **Route (c) stills:** per shot, the scene from words alone with the Follow's references, three seeds.
- **Video prompts (b) and (c), the same text per shot:** each describes the move along one line and carries the
  brief's slot sentence: "West Coast Swing in a slot: she walks straight past him and back along one line on the
  floor; they never circle each other as in ballroom dancing, and every couple keeps to its own parallel line".
  The year's hall look follows (warm tungsten 2015; dead bulbs and cold LEDs 2025; cold blue-grey 2026), then the
  dial's line.
- No band, album or song names, no real people, labels not logos, no children, nothing that reads as a wound; FLUX.2
  takes no negative prompt, so the guardrails are written into every FLUX prompt.

### The artifact dial (route (b), on S6.3, one seed, one set of inputs, so only the dial moves)

| Setting | Shots | Depth guide strength | Guide off the Follow (attention mask) | First frame | Last keyframe | Lead at the end | Prompt adds |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2015 | S1–S4 | 1.0 | 1.0 (no mask) | 1.0 | 1.0 | the same man | everyone keeps the same face and clothes |
| 2019–2025 | S5 | 0.85 | 0.7 | 1.0 | none | — | joined fingers soften and blur together |
| 2025 | S6 | 0.7 | 0.45 | 0.85 | 0.6 | a different man (restyled keyframe) | his face becomes another man's as he turns; hers stays |
| 2026 melt | S8 | 0.55 | 0.2 | 0.7 | 0.5 | a different man | every face the same, hands merge, the floor ripples; she alone stays sharp |

- **The Follow held:** the attention mask is 1 on her silhouette (Blender's mask pass) and the "off her" value
  elsewhere, multiplied by the guide's strength (`LTXVAddGuide`'s optional pixel-space mask), so the guide lets go of
  the leads and the class before it lets go of her.
- **The drift placed:** from 2025 the last keyframe is restyled with the lead as "a different man … with a different
  face and short fair hair", so the face change lands inside the shot, where the shot list puts it, instead of
  wherever the model drifts.
- The route comparison runs (b) and (c) at each shot's own year setting (S2.2 2015, S6.3 2025, S8.4 2026 melt).

### Phase 2: the run order, times and memory

| # | Stage (`scripts/m4_look.sh …`) | What | GPU or CPU | Time (estimate) | Peak RAM / VRAM (estimate) |
| --- | --- | --- | --- | --- | --- |
| 0 | `check` | refuses to start if the GPU has over 1.5 GB in use, RAM under 30 GB, disk under 40 GB, or a ComfyUI is already on 8188 | — | seconds | — |
| 1 | `blender` | the footwork cache rebuilt (CPU, 20 processes), cameras and pose guides (CPU), then three Blender processes at once: depth, mask, final for 315 frames | CPU, then GPU (Eevee) | 5 min footwork (CPU); 8–15 min renders (about 1–3 s a final frame at 1280×704, 64 samples, 140 lights; 0.3 s a depth or mask frame) | about 3–4 GB RAM and 2 GB VRAM a process; 12 GB / 6 GB in all |
| 2 | `ref` | ComfyUI up; six reference seeds (FLUX.2 [dev], 1152×1728); ComfyUI down | GPU | 1 min load + 6 × 50 s ≈ 6 min | ASO's FLUX runs: 35.7 GB RAM, 32 GB VRAM |
| — | the pick | the agent reviews the six, writes `follow.pick`; the human can overrule at the gate | — | — | — |
| 3 | `gen` (FLUX) | her face (1), the keyframes (6: three firsts, S2.2 and S6.3 lasts, two swapped lasts), the stills (9) | GPU | 16 × 30–50 s ≈ 10 min | as above |
| 4 | `gen` (LTX, after `/free`) | route (b): 3 shots × 2 seeds; route (c): 9 stills × 1 seed; the dial: 4 | GPU | 19 takes × 25–45 s + load ≈ 12–15 min | ASO's LTX runs: 37.0 GB RAM (2 GB free), +3 GB swap, 31.9 GB VRAM |
| 5 | `review` | three side by sides with the draft audio, the dial row, the contact sheet | CPU | 1–2 min | small |

GPU total about 40–50 minutes, an hour with model loads; wall time about 1.5 hours including the pick.

- **Keeping within 38 GB of RAM** (All Systems Operational's settings on this machine, its production log 11 and 46):
  ComfyUI started with the same command and no extra flags, one job at a time from one client process (its one
  low-memory kill came from two clients queuing at once), FLUX freed (`/free`) before LTX, ComfyUI stopped after each
  stage, and never alongside Blender. Added here: the `check` gate, a sampler logging RAM, swap and VRAM every 2 s
  (`renders/m4/logs/mem_<stage>.log`), and a guard that interrupts the queue and frees the models if available RAM
  stays under 1 GB for 10 s. If the first LTX run peaks over 36 GB, `M4_COMFY_FLAGS=--disable-pinned-memory` (ComfyUI
  pins up to 35 GB by default) is the next step (question 4).
- **Disk:** about 2 GB in all (315 frames × 3 passes of PNG, about 40 MP4s, 25 PNG stills). 146 GB free.

### Review outputs (phase 2)

- `renders/m4/review/<shot>_routes.mp4`: routes (a), (b) and (c) side by side, 640×352 each, captioned, the shot's
  own length with its time in the draft (`audio/track/sugar-push-draft.wav`).
- `renders/m4/review/dial.mp4`: the four dial settings in a row, 480×264 each, with S6.3's audio.
- `review/m4_look.jpg` (in git, as the M3 sheets): the reference takes; per shot three frames of each route; the dial's
  middle frames. Plus `renders/m4/review/framing.jpg`, the framing check (already made).

### Findings

- **The production log in HEAD has lost entries 1–33.** Commit 0ddfa5f (round 23) replaced `log/production_log.md`
  (6,001 lines in 938ff2f) with entry 34 alone (268 lines). Entries 8–11 were read here from
  `git show 938ff2f:log/production_log.md`. Not touched; for the lead to restore (CLAUDE.md: nothing is deleted).
- **New seed names invalidate the dance's footwork cache.** `dance_steps._feet_cache_path` hashes the whole of
  `config/seeds.json`, so adding the `m4_*` names forces the footwork to be rebuilt: about 30 min on one core if a
  solve meets it first, minutes with `scripts/m3_dance_plan.py`'s 20 processes. A settings check that met it was
  stopped after 3 minutes (no output, nothing written). Phase 2's `blender` stage rebuilds it first, as
  `scripts/m3_dance.sh` does; the window check proves the rebuilt footwork is the same.
- **Doubled people in the hall:** the ballroom's scale people include fig 44 (Lead 2, at a table) and fig 17 (the
  Follow, the 2026 silhouette in the apartment window, from before the recast). `m4_shots.py` builds the hall with
  its people off; the apartment figure is outside every M4 camera (question 6).

## Proposed decisions

1. **Shots:** S2.2 from the rig as designed; S6.3 with S4.1 (chorus 1's matching sugar push) as its stand-in; S8.4
   with chorus 1's tuck turn as its stand-in. Extending the rig to chorus 2 and verse 4 belongs to M5's animatic.
2. **Cameras** as in the table, computed once in numpy from the accepted joints and keyed in Blender matrix for
   matrix, so the pose guide, depth guide, mask and final look share one camera. The ballroom's `slot_mid` preset
   (looking along the slot, 5.4 m away) frames a wide, not a mid-shot, so it isn't used.
3. **Route (b) guide:** depth with the hall in it (the rig's mist encoding), not pose. Pose guides are made anyway
   (cheap) for a later variant.
4. **The Follow's reference conditions (b) through restyled keyframes** (FLUX.2 [dev] with her references on the
   Blender frame) and (c) through its stills; LTX-2.3 has no reference-image input here, and no ID-LoRA is installed.
5. **LTX at 30 fps**, the timeline's rate, so each guide frame is one song frame (ASO and EP ran it at 24).
6. **The distilled checkpoint, single stage at 1280×704** for both LTX routes, as ComfyUI's IC-LoRA template;
   1080p comes later (M7), by a refine pass as Ever Present did.
7. **The dial** as in the table, on S6.3 with one seed, its inputs fixed, the Follow held by the attention mask, and
   the lead's drift placed by a swapped last keyframe from 2025 on.
8. **Route (a)** is the ballroom's existing look plus motion blur and depth of field; no further set dressing for M4.
9. **The review audio** is each shot's own time in the draft.

## Open questions

1. **Stand-ins:** fine for the gate, or should the rig be solved over chorus 2 (needs a `main_seg2` for the Follow and
   a footwork rebuild over bars 25–48) before the human sees S6.3?
2. **The dial's isolation:** the dial runs on S6.3 with the 2025 hall at every setting, so only the artifacts change.
   Or should each setting carry its own year's hall (2015 warm … 2026 cold)? That reads more like the film, but mixes
   the hall's ageing into the artifacts.
3. **Who picks the Follow's reference:** the agent in phase 2 (with the human able to overrule at the gate), or stop
   for the human? The driver stops after `ref` either way.
4. **Memory flags:** run ComfyUI as ASO did (no flags, peaked at 37 GB), or start with `--disable-pinned-memory` from
   the first run to leave headroom, at some cost in speed?
5. **30 fps:** keep, or fall back to LTX's usual 24 fps (the guide resampled) if 30 gives poor motion?
6. **Scale people:** the ballroom's table people include Lead 2's figure (44) and the apartment silhouette is the
   Follow's (17). Swap them in `config/ballroom.json` before M5?
7. **Her ring:** the reference has no jewellery, so the 2015 ring (motif) isn't in any generated frame; composite it
   as a prop (the brief's fallback), or put a thin ring in the reference?
8. **The production log:** restore entries 1–33 from 938ff2f before this entry is merged?

## After the lead's review of phase 1

The lead's answers: the stand-ins are fine for the gate, with the review captions saying so; the dial keeps the 2025
hall at every setting; the agent picks the reference, then stops after `ref` for the lead's check; ComfyUI unpinned
from the first run; 30 fps kept, with one 24 fps take to compare if route (b) looks bad; the scale people (figs 44 and
17) and her ring left for M5. The production log was restored in 6b8647b.

- **S8.4 reframed.** Straight off the slot's side (azimuth 0) the class stood stacked behind her: in the depth guide
  she was a tangle among four or five figures. A scratch search (azimuth −45° to 45°, height 1.45 to 3 m, 4 or 5 m)
  scored her silhouette (limbs drawn about 13 cm thick from the joints, her torso filled, dilated) against everyone
  else's but her lead's, per frame. Her silhouette covered by others:

  | Azimuth | Mean cover | Frames over 2% | Others in frame |
  | --- | --- | --- | --- |
  | 0° (phase 1) | 26% | 100% | 9.0 |
  | 15° | 5.9% | 40% | 9.0 |
  | 25° | 0.5% | 10% | 8.7 |
  | **30° (taken)** | **0** | **0** | **7.1** |
  | 35° | 0 | 0 | 3.0 |

  At 30°, 1.45 m, 4.0 m, 36 mm, aim 0.7 m: full figures (her head 92–108 px from the top, feet at 546–582 of 704),
  her face toward the camera as at S2.2, the class to one side of her and still in frame for the cloned crowd. Hidden:
  lane 1's couple. Framing sheet: `renders/m4/review/framing.jpg`.
- **S2.2 kept at 25°:** her silhouette is clear of the class at frames 547–599 at 25° (0 cover; the class behind
  overlaps the lead, not her); 20° would bring 0.6%, 15° 3.6%.
- **The footwork cache key** (`blender/dance_steps.py` `_feet_cache_path`): the seed entry the plan reads
  (`rng()`: `"main"`) instead of the whole of `config/seeds.json`, so seed names added for M4, M5 and on don't force a
  rebuild. No change to the dance. The key also hashes `dance_steps.py` itself, so this edit forces one rebuild, made
  at the start of phase 2.
- **The driver:** ComfyUI starts with `--disable-pinned-memory` by default (`M4_COMFY_FLAGS` overrides); the
  `blender` stage rebuilds the footwork, then gates on round 23: all three shots set up with `--dry` and the run stops
  unless the window's joints and the camera match exactly; a memory sampler runs through the Blender renders too.
- **Review captions:** S6.3's and S8.4's panels and sheet rows say "[dance: chorus 1's sugar push (S4.1) / tuck
  turn, a stand-in]"; the dial's row says the 2025 hall is at every setting.

### M5 items (from the lead's answers)

- The ballroom's scale people: fig 44 (Lead 2) sits at a table and fig 17 (the Follow) is the 2026 apartment
  silhouette (`config/ballroom.json` `people`, `exterior`): swap both for figures outside the cast.
- Her 2015 ring (the motif): composited as a rendered prop, not generated.
- The rig extended over chorus 2 and verse 4 (S6.3's and S8.4's real choreography).

## Production log entry: M4 look test, phase 2 to the reference pick (Blender 5.2.5, Eevee; ComfyUI 0.42.1; RTX 5090)

- **Checks first** (`scripts/m4_look.sh check`, 14:07): GPU 311 MiB (desktop only), 34 GB RAM available, 145 GB
  free; Ration Your RAM's session idle since 14:05 (the lead's "go").
- **Footwork rebuilt** for the new cache key (`scripts/m4_look.sh blender`, its first step, as `scripts/m3_dance.sh`):
  752 s on 20 processes (whips 566 s, feet apart 20 s, own legs 140 s) →
  `cache/dance_plan/7e7ad35c89d288dc49ee4765.pkl`. Longer than the 5 min estimated.
- **Gate:** all three shots set up with `--dry` from the rebuilt plan: the Follow's and her lead's joints match round
  23's `joints.npz` exactly over every window (max deviation 0.0 m: S2.2 follow3/lead3, S6.3 and S8.4 follow3/lead2),
  and the cameras match `camera.npz` (0.0). Solves 23.6–42.6 s.
- **Renders** (three Blender processes at once, `-t 4`, `blender/m4_shots.py --what depth,mask,final`):

  | Shot | Frames | Depth | Mask | Final (64 samples) | Process peak RSS |
  | --- | --- | --- | --- | --- | --- |
  | S2.2 | 521–625 (105) | 25.1 s | 26.6 s | 171.5 s (1.63 s a frame) | 2.6 GB |
  | S6.3 | 1436–1516 (81) | 18.4 s | 19.1 s | 151.2 s (1.87 s) | 2.6 GB |
  | S8.4 | 1676–1804 (129) | 35.8 s | 32.0 s | 174.6 s (1.35 s) | 3.1 GB |

  The stage took 1,116 s in all (752 footwork, 52 gate, about 300 renders and `prep`). Memory over the renders
  (sampled every 2 s, `renders/m4/logs/mem_blender.log`): lowest available RAM 27.9 GB, VRAM peak 8,992 MiB, swap
  unchanged (8.8 GB, there before). `prep`: `guides/depth.mp4` and three mask videos (weights 0.20, 0.45, 0.70) per
  shot.
  → `renders/m4/shots/<shot>/final/`, `guides/depth/`, `guides/mask/`, `guides/*.mp4`; one final and one depth
  frame per shot side by side: `renders/m4/review/blender_frames.jpg` (S2.2 frame 573, S6.3 1476, S8.4 1740).
- **Looked at:** the depth guides carry the hall (the stair, tables, chairs, the window) and the class at its
  distance; S8.4's Follow stands clear of the class in the guide. S8.4's final look is dark (the 2026 hall's cold, dim
  state at this angle). Lead 2 (fig 44) wears a tie, and the elegant suit gives Lead 1 one too: the `people`
  descriptions said "no tie" and now say "a dark tie" / "a dark patterned tie" (`config/m4_look.json`), before any
  prompt that uses them ran.
- **The Follow's reference** (`scripts/m4_look.sh ref`): ComfyUI started with `--disable-pinned-memory` (log
  `renders/m4/logs/comfy_ref.log`), six seeds of FLUX.2 [dev] at 1152×1728, 28 steps, euler, guidance 4: 66 s for the
  first (loading), 57 s each after; the stage 359 s. Memory (`mem_ref.log`): lowest available RAM 31.9 GB (about
  6 GB in use at the peak; the weights stayed in the file cache instead of pinned memory), VRAM peak 32,025 MiB,
  swap unchanged, the guard never tripped. ComfyUI stopped afterwards (35 GB available).
  → `assets/gen/m4/ref/follow_ref_s41.png` … `_s46.png`; sheet `renders/m4/review/follow_refs.jpg`, crops
  `follow_refs_faces.jpg`, `follow_refs_shoes.jpg`. Prompts and seeds verbatim: `log/prompts/m4_look.md`.
- **Review of the six** (full size, with face and shoe crops):
  - All six: a woman of about 45–55 with long straight dark-brown hair, a navy long-sleeved button top, mid-blue
    jeans and navy canvas sneakers, in front of a plain backdrop. No text, logos or other people in any; hands have
    five fingers.
  - **Earrings:** small studs in s41, s43 and s45 despite "no jewellery"; none visible in s42 (her ears are under her
    hair), s44 and s46.
  - **Build against fig 17** (medium, slightly full): s42 and s43 match; s41, s45 and s46 are slimmer.
  - **Shirt:** henleys (a button placket, no collar) in five; s45's is a collared button shirt, as fig 17's.
  - **Shoes:** every take drew low-top canvas sneakers with a white rubber toe cap and a striped sole, close to one
    well-known canvas sneaker's design. No logo patch or wordmark at full size (s42 checked closely).
  - **Pick: s42** (`config/m4_look.json` `follow.pick`): the build and hair closest to fig 17, no jewellery visible, a
    natural, unretouched face, clean hands. Runner-up s43 (closest build too, but stud earrings).
- **Not run:** `gen` waits for the lead's check of the reference.

### The lead's check of the reference, and the sneakers

- **s42 approved** by the lead (no earrings, clean hands, the build closest to fig 17; the henley close enough to the
  Blender shirt at video scale).
- **Sneakers:** the toe cap and striped sole are too close to a well-known canvas sneaker's trade dress (labels, not
  logos), and route (b)'s restyle copies her clothes from the references. s42 is kept; every prompt that draws her
  now carries `config/m4_look.json` `shoes`: "Her shoes are plain navy low-top sneakers with a plain white sole: no toe
  cap, no stripe, no logo." (her face, the keyframe restyle, the three stills prompts, the three video prompts, so the
  dial too; filled as `{shoes}`; checked in all 26 dry-run graphs before `gen`).

## Production log entry: M4 look test, `gen` and `review` (ComfyUI 0.42.1, `--disable-pinned-memory`; RTX 5090)

- **Checks first** (14:35): GPU 311 MiB, 34 GB RAM available, 145 GB free, no other GPU job (none appeared during the
  run; watched every 5 s).
- **Run in two parts.** `scripts/m4_look.sh gen` started 14:35. After the first keyframe I stopped the driver
  (its client killed after the second keyframe; the driver itself killed with SIGKILL so ComfyUI and the stills
  client ran on) because the restyle didn't work (below); the stills finished on the same ComfyUI; the keyframe fix
  was tested on it; the rest ran from `renders/m4/logs/gen_rest.sh` (the driver's remaining steps: frames, `/free`,
  b, c, dial) and then stopped ComfyUI. 14:35:41–15:10:12, 34.5 min wall.
- **Her face** (`follow_face_s41.png`, 73 s): FLUX.2 drew the picked woman again at three-quarter length rather than
  head-and-shoulders: the same person, the face a little larger than in the full-length reference. Used as the
  second reference as planned.
- **Route (b)'s keyframes, three versions:**
  - v1 (the render as image 1 and the starting latent, denoise 0.8; 92–95 s): FLUX.2 kept the render as it was (CG
    skin and cloth, the Blender figure's face). → `archive/m4/frames_v1/`.
  - v2 at 0.8 (the render only the starting latent; the references images 1 and 2; a prompt asking for a real
    photograph; 71 s): photographic and her likeness, but the layout gone (the couple apart, the class gone).
    → `archive/m4/frames_v2_d080/`.
  - **v2 at 0.6 (taken; 52–56 s each, 7 keyframes):** the layout, the joined hands and the class held; a
    photograph; her likeness. The unswapped S6.3 last frame drew a different-looking man from the first frame anyway;
    the swapped ones (S6.3, S8.4) drew a young fair-haired man as intended.
  → `assets/gen/m4/frames/`, sheet `renders/m4/review/keyframes.jpg`.
- **Route (c)'s stills** (9, 86–89 s each) → `assets/gen/m4/stills/`, sheet `renders/m4/review/stills.jpg`.
- **LTX-2.3:** route (b) 6 takes (23–45 s each), route (c) 9 takes (14–26 s), the dial 4 (27–28 s), all 1280×704 at
  30 fps; 105, 81 and 129 frames.
- **A fetch bug, found and fixed:** ComfyUI's history lists LoadVideo's preview of its input (type "input") beside
  the saved video, and `fetch()` took the first file, so the three route (b) seed-41 takes came back as the depth
  guide or the mask video. Not the model: the right files were in `~/ComfyUI/output/m4/` (counters in queue order,
  checked against `/history`). `fetch()` now takes only type "output"; `renders/m4/logs/recover_takes.py` re-copied
  every LTX take from ComfyUI's output folder by counter (16 matched, 3 replaced; the wrong files in
  `archive/m4/wrong_fetch/`). Stills and keyframes were unaffected (no LoadVideo).
- **Memory** (`renders/m4/logs/mem_gen.log`, 1,025 samples): lowest available RAM 25.2 GB (about 13 GB in use, during
  LTX), VRAM peak 31,999 MiB, swap unchanged (8.8 GB, there before), the guard never tripped. ComfyUI stopped
  afterwards: 34 GB available, GPU back to 311 MiB.
- **Review** (`scripts/m4_look.sh review`, 7 s): `renders/m4/review/S2.2_routes.mp4`, `S6.3_routes.mp4`,
  `S8.4_routes.mp4` (routes a | b seed 41 | c still 41, 640×352 each, the shot's own length and draft audio),
  `renders/m4/review/dial.mp4` (four settings in a row with S6.3's audio), `review/m4_look.jpg` (the contact sheet, in
  git). Extra sheets: `dial_frames.jpg` (each setting at frames 10, 50 and 80), `mid_frames.jpg`, `stills_shoes.jpg`.

### What the routes look like

- **(a) Blender alone:** the poses, counts, slot and cameras exactly; it reads as CG (the library's faces, skin and
  cloth), and S8.4 is dark.
- **(b) depth guide + IC-LoRA + restyled keyframes:** photographic, and it follows the guide closely: the sugar push
  and the tuck turn on the rig's counts, the slot, the camera, the class in its lanes. The Follow matches her reference
  through each shot; the lead holds where the setting says he should and changes where the swapped keyframe puts it.
- **(c) plain image-to-video from stills:** the prettiest frames (the hall's gilded balcony and string lights), but the
  motion is the model's: S2.2 came out wide, not mid, with a generic sway rather than a sugar push; S6.3's camera
  swings to a new viewpoint mid-shot; S8.4 put her in a dress in all three stills, so she isn't the stable figure.
- **The dial (b on S6.3):** the Follow stays the same at every setting. The lead stays the same at 2015 and
  2019–2025 and becomes another man by the end at 2025 and 2026 (the swapped keyframe). But nothing else moves:
  at guide 0.55 and 0.2 off her, with the prompt asking for clones, merged hands and a rippling floor, the model
  still drew a normal class, separate hands and a flat floor. The four settings look nearly alike until the last
  second.

### Recommendation: route (b)

1. It keeps the choreography: West Coast Swing on the counts and in the slot, which no prompt got from (c).
2. It reads as photographic, which (a) doesn't.
3. It keeps the Follow stable through the reference keyframes and the mask, and it can place the drift (the
   swapped keyframe put the lead's change inside the shot).
4. Its costs: the Blender rig and renders per shot (about 5 min a shot here) and a keyframe restyle each.
5. **The dial needs a wider range** before the artifact arc can be judged: at these settings the model only drifts
   where a keyframe tells it to. Next to try: guide strength 0.2–0.4 for 2026, the IC-LoRA's own strength below 1,
   no last keyframe for the class, a cloned-crowd keyframe (the class restyled with one face) as the brief's
   "provoke drift" step, then the brief's fallback (chaining from last frames).

### Guardrail check (every route, frames at full size)

- **Real people:** ordinary, generic faces throughout; none I recognise. I can't rule a resemblance out.
- **Uncanny, not injury:** no blood, wounds or broken bodies anywhere. S8.4 (c) drew the cloned crowd as rows of
  bald, white, mask-like faces: uncanny, not injury, but it leans to horror (the brief keeps horror out of the sound
  and wants the decline sweet on top).
- **Text and logos:** no legible text or logo. A small red sign over a door in S6.3 (b) is illegible (the set's
  EXIT sign).
- **Sneakers:** the "no toe cap" line helped in some frames, not most: S2.2 still s41 drew plain slip-ons, but S2.2
  stills s42 and s43 and S8.4 stills s41 and s42 have the toe cap and striped sole, and so do her shoes in S8.4's (b)
  keyframes and several class dancers' in (b), which come from the Blender figures' own shoes (the library's
  canvas sneakers). Not regenerated, as the lead asked. The Blender shoe mesh is a set fix for M5.
- **No children** anywhere.

### Open questions (for the lead)

9. The toe cap: retexture or swap the Blender figures' sneakers (the source in route (b)), and add a negative-style
   line to the stills, or accept it at video scale?
10. The dial's range: run a second dial with the stronger settings above before the gate, or show the human this one
    as "the model resists drift"?
11. S8.4 (c)'s mask-like clones: too far toward horror for the melt?
12. `renders/m4/logs/gen_rest.sh` and `recover_takes.py` were one-off scripts for this run (git-ignored with
    renders/); move them into `scripts/` for the record?

## Production log entry: M4 dial v2, wider (the lead's request after the first review; ComfyUI 0.42.1, `--disable-pinned-memory`)

- **Checks first** (15:13): GPU 311 MiB, 34 GB RAM available, Ration Your RAM's session at its shell.
- **Set-up** (`config/m4_look.json` `dial_v2`; `scripts/m4_look.py clone` and `dial2`; the IC-LoRA's strength now a
  graph input; `prep --shots S6.3` added masks at 0.40 and 0.05): the same shot (S6.3), seed 41, first frame and
  2025 hall; the Follow's mask 1.0 on her at every setting. Run by `renders/m4/logs/dial2_run.sh` (ComfyUI, the 2 s
  sampler and RAM guard, the clone keyframe, a pause for the agent's look, `/free`, the LTX takes, ComfyUI stopped).

  | Setting | Guide | Off her | IC-LoRA | First frame | Last keyframe | Prompt |
  | --- | --- | --- | --- | --- | --- | --- |
  | 2015 | v1's take (1.0, 1.0, 1.0, 1.0, the same lead) | | | | | v1's |
  | 2019–2025 | 0.7 | 0.4 | 1.0 | 1.0 | none | hands soften together |
  | 2025 | 0.45 | 0.2 | 0.8 | 0.85 | the different lead, 0.6 | his face becomes another's |
  | 2026 melt | 0.25 | 0.05 | 0.6 | 0.7 | the cloned-crowd edit, 0.6 | the merge prompt |
  | 2026 chained (the brief's fallback) | — | — | — | the 2025 take's last frame, 1.0 | — | i2v, no guide; the merge prompt |

- **The cloned-crowd keyframe didn't clone.** Two FLUX.2 [dev] edits of the restyled S6.3 last keyframe (the
  keyframe as image 1, her reference as image 2, full denoise): v1 asked for "one ordinary face" on every other
  dancer, v2 for the fair-haired lead's face on every one (95 s and 89 s). Both came back nearly unchanged: the class
  kept its own faces, the hands stayed apart. No masks or anything frightening. v1 is in `archive/m4/clone_v1/`;
  v2 was used, so the 2026 melt's last keyframe is in effect the different-lead keyframe. Both prompts are in
  `log/prompts/m4_look.md` (two entries under `assets/gen/m4/frames/S6.3_last_clone_s41.png`).
- **Takes** (1280×704, 30 fps, 81 frames): 2019–2025 33 s, 2025 31 s, 2026 melt 31 s, 2026 chained 21 s; the run
  331 s from ComfyUI's start to its stop, the clone pause included. → `renders/m4/dial_v2/` (2015 copied from v1).
- **Memory** (`mem_dial2.log`): lowest available RAM 27.2 GB (about 11 GB in use), VRAM peak 31,935 MiB, swap
  unchanged, the guard never tripped; afterwards 34 GB available, GPU 311 MiB.
- **Review:** `scripts/m4_review.py --dial2` → `renders/m4/review/dial_v2.mp4` (five settings in a row, 384×212 each,
  S6.3's audio) and `renders/m4/review/dial_v2_frames.jpg` (frames 1446, 1476, 1516).

### What changed between settings

- **2015:** one lead throughout, clean.
- **2019–2025:** the lead's face shifts a little by the end; hands and class normal.
- **2025:** the lead becomes the fair-haired man by the last frame; mid-shot her arm stretches long toward his
  hands (uncanny, not a wound).
- **2026 melt:** the drift comes mid-shot: by frame 1476 the lead is already another man and the hall itself shifts
  (brighter, the stage and chairs move in), then the fair-haired man at the end. The Follow holds.
- **2026 chained:** the model's own motion from the 2025 take's last frame: the couple turns out of the slot, the
  lead changes again, she walks off on her own. Drift, but the dance and the slot are gone.
- **The arc reads in part:** the lead's identity drifts sooner and the frame loosens from 2015 to 2026, and the
  Follow is the one stable figure at every setting. The brief's other artifacts still don't appear: no cloned crowd,
  no fused hands, no warping floor. LTX-2.3 with the IC-LoRA keeps the class and hands intact even at a guide of 0.25
  and an IC-LoRA strength of 0.6, and FLUX.2's edit won't re-face the class.
- **Guardrails:** ordinary faces, no masks or bald or featureless heads, nothing that reads as horror or a wound, no
  legible text (the red sign over the door is illegible), no logos, no children. No setting over the line.

### Open questions (dial v2)

13. **The cloned crowd and fused hands from Blender:** the deterministic route. Render the 2026 class as one library
    figure, the same face on every lead and follow except her, in the guide and in the keyframe's starting frame. Fuse
    the joined hands by merging the hand meshes at the connection, which reads as uncanny, not a wound. Let LTX make
    the result photographic. Or try a masked FLUX inpaint of each face with one face as reference
    (`SetLatentNoiseMask` and `DifferentialDiffusion`, as All Systems Operational outpainted)?
14. **The chained fallback** loses the slot and the counts. Keep it only for the breakdown's freeze or the final
    chorus montage, if at all?

## Staged artifacts (decisions 37, from human interventions 22)

The 2026 peak artifacts designed in Blender and made photographic by route (b): S8.4 (the main test) and S6.3's
2026 dial step, each "held" and "melt", plus route (a) of the staged scene. The machine was free throughout (GPU
291 MiB before each GPU step, Ration Your RAM idle at its shell); one GPU job at a time, Blender never alongside
ComfyUI.

### What was built

- **`blender/m4_stage.py`** (new), on `blender/m4_shots.py`'s shot (the hall, the accepted dance, the shot camera).
  The joints never move: the solve and its check are `m4_shots.setup`'s. Every staged render reports the Follow's
  and her lead's joints against round 23's `joints.npz` (0.0 m in every run) and the camera against `camera.npz`
  (0.0).
  - **Clones:** every visible dancer but the Follow (12 in S8.4, 13 in S6.3, her lead included) wears one couple's
    look from the people kit, on its own rig. The donor's meshes (body, clothes, hair, brows, lashes, eyes, shoes)
    are carried from the donor's skeleton to the dancer's by linear blend skinning, with each bone's length matched.
  - **The donors:**
    - lead: fig 36, a man of about 65 in the elegant suit with short dark curly hair;
    - follow: fig 25, a woman of about 45 in the female casual suit with short curly hair, her clothes' hue turned
      to a warm red;
    - both outside the cast, the hall's scale people and the M3 recasts. Both are white, as the main cast is, so the
      repeated face doesn't play on the "they all look alike" trope.
  - **One face for the follows too:** the cloned follows wear the lead's face (his head region blended in by the
    head bone's weight, and his brows, lashes and eyes). In Blender it doesn't read as a mask: a man's face under
    the woman's hair.
  - **Fused hands:** per couple and joined pair (hand centres under 9 cm apart, smoothed), a metaball of five
    elements: each palm, each hand's fingers, and a bridge. Radii 9, 8 and 8 cm, growing in over the first 40% of the
    window, in a plain skin tone (#c99a82). One smooth, continuous shape round both hands, hers included; no gaps,
    edges or red.
  - **Warping floor:** the dance floor's top as a 6 cm grid with the floor's own world-coordinate material, displaced
    only downward (to 6 cm) by concentric rings from a slowly drifting centre, ramped in over the first half. The
    original floor box is hidden from render; no slot line drawn.
- **Fixes on the way, from test frames** (`archive/m4/staged_tests/`):
  - the library's bodies carry shape keys, so the first copies ignored the transplanted vertices: the face floated
    above a headless body, and the hair and eyes sat at the neck. Rest coordinates now mix the keys in, and the copies
    drop them;
  - the fused shapes first used the donor's UV-textured skin, which rendered invisible on a metaball, so they now use
    a plain material;
  - one element per joint (42 balls) read as clawed finger chains, and 5 cm elements stayed inside the hands.
- **`scripts/m4/stage_masks.py`** (new; numpy): from the shot camera and the joints, the clones' head ellipses, the
  joined hands, the keyframe restyle's denoise map and the LTX attention-mask videos.
- **`scripts/m4_look.py`:**
  - `flux_graph` takes an optional soft mask (`SetLatentNoiseMask` and `DifferentialDiffusion`);
  - new jobs: `sframes` (the staged keyframes), `sheads` (a masked head pass, written but not needed) and `staged`
    (the LTX takes).
- **Config and seeds:**
  - `config/m4_look.json` gains `staged`: donors, tint, hands, floor, denoise map, prompts and settings;
  - `config/seeds.json` gains `m4_staged` (41).
- **Run scripts** in `scripts/m4/`: `stage_render.sh` (both shots' depth, mask and final, two Blender processes and a
  sampler), `comfy_up.sh` and `comfy_down.sh` (ComfyUI with `--disable-pinned-memory`, the 2 s sampler and the RAM
  guard).
- **`blender/m4_shots.py`:** the mask pass makes metaballs holdouts too, so the fused shapes stay out of her mask.
- **`scripts/m4_review.py --staged`:** the review outputs below.

### Commands, timings, memory

- `scripts/m4/stage_render.sh`: S8.4 depth 27.5 s, mask 25.5 s, final 130.1 s (1.0 s a frame); S6.3 16.1, 15.9 and
  120.9 s. 249 s for both, run twice (v1, then with the tinted follows and the deeper floor).
- `scripts/m4/stage_masks.py heads|dmap <shot> <frame>`; `attn <shot> 0.40`.
- `scripts/m4/comfy_up.sh`, then:
  - `scripts/m4_look.py sframes`: about 55 s a keyframe;
  - `/free`;
  - `scripts/m4_look.py staged`: 30–66 s a take;
  - then `scripts/m4/comfy_down.sh`.
- **Budget used:** 12 FLUX.2 images (4 keyframes in each of three versions) and 8 LTX-2.3 takes (two rounds of four).
- **Memory:**
  - Blender: lowest available RAM 30.9 GB, VRAM 5.0 GB;
  - ComfyUI: lowest available RAM 26.5 GB (about 12 GB in use), VRAM 32.0 GB;
  - swap unchanged, the guard never tripped, nothing left running.

### The keyframes: the crux

- **v1, the restyle at 0.6 as route (b)'s** (`archive/m4/staged_v1/gen/`):
  - it re-diversified the clones' faces, as feared;
  - the prompt's "bob" line turned Lead 2's clone into a woman in S6.3 and cut the Follow's hair in S8.4;
  - the fused shapes were redrawn as ordinary hands.
- **v2, a per-region restyle (the first fallback):** a soft denoise map (DifferentialDiffusion), 1 over the frame, 0.55
  on the clones' heads and 0.4 on the joined hands, at the restyle's 0.6. The clones keep the Blender render's one
  face and the fused shapes survive. The cost: the clone heads keep some of the render's look, a little waxy, with
  the curly hair like a knitted cap. The masked head pass (`sheads`) wasn't needed.
- **The first staged takes** (`archive/m4/staged_v1/renders/`): fig 39's top and jeans came out as a dark top and
  jeans, close to the Follow's own, so the follow donor was changed to fig 25 with its clothes tinted red, and the
  floor deepened from 3 to 6 cm. Then everything was re-rendered and re-keyed.

### What the takes show (v2)

- **S6.3 (2025 hall, mid two-shot):**
  - the fused shape at her joined hands holds through both takes;
  - the lead clone keeps one face from first frame to last;
  - the class behind are men in the same suit and hair and women in red-brown tops;
  - "held" and "melt" look nearly alike: the staging carries the shot.
- **S8.4 (2026, medium-wide, the main test):** the staging reads only in part.
  - **The faces are small and the hall is dark.**
  - **"held"** keeps the clone's face on the lead.
  - **"melt"** draws him as another, photographic man mid-shot and returns to the clone at the last keyframe.
  - **LTX drew the cloned follows back into blue tops and jeans mid-shot.** The video prompt describes her clothes,
    so the class drifts toward her look.
  - **The fused shape** is too small at this distance to read.
- **The floor:** the ripple doesn't read in either shot. 6 cm under dim, low-contrast 2026 light barely shades, and
  the depth guide (1–24 m) can't carry it.
- **Route (a), staged:** the clones, fused shapes and the Follow alone in her own look read clearly, but as CG.

### Guardrails (every take checked at full size)

- **Real people:** ordinary, generic faces, none I recognise.
- **Masks, bald or featureless heads:** none. The clone lead's face is waxy and doll-like with knitted-cap hair:
  uncanny, not a mask and not horror, but the closest thing to the line in this run.
- **Wounds and horror:** the fused shapes are smooth skin, no red, no edges, no gaps. Nothing reads as a wound.
- **Children, logos, legible text:** none. The red EXIT sign over the door is illegible.
- **Sneakers:** the plain-sneakers line was in every prompt. Her shoes still came out toe-capped in S8.4, as in route
  (b) before, and so did some cloned follows' in S6.3. Both come from the people kit's sneaker meshes, a set fix for
  M5 (open question 9).

### For `ai_changes`

What the generators changed against the staged inputs:
- FLUX.2 redrew the clones' faces apart and changed a lead clone's sex at 0.6 (v1, rejected);
- LTX-2.3 re-dressed the cloned follows toward the Follow's clothes mid-shot (S8.4);
- LTX-2.3 drew S8.4's lead as another man mid-shot in "melt";
- both drew toe-capped sneakers from the library's shoes.

### Outputs

- **Takes:**
  - `renders/m4/staged/S8.4/b_held_s41.mp4`, `b_melt_s41.mp4`;
  - `renders/m4/staged/S6.3/b_held_s41.mp4`, `b_melt_s41.mp4`;
  - route (a) frames in `renders/m4/staged/<shot>/final/`.
- **Keyframes:** `assets/gen/m4/staged/<shot>_{first,last}_s41.png`.
- **Review:**
  - `renders/m4/review/S8.4_staged.mp4`: (a) staged | (b) model only | (b) staged held | (b) staged melt, with the
    draft audio;
  - `renders/m4/review/dial_v2_staged.mp4`: dial v2's five settings and the staged 2026 melt;
  - `renders/m4/review/staged_sheet.jpg` and `review/m4_staged.jpg` (in git): frames and close crops of the clones'
    faces and her joined hands;
  - `renders/m4/review/S8.4_staged_frames.jpg`, `S6.3_staged_frames.jpg`, `staged_keyframes.jpg`.
- **Prompts:** verbatim in `log/prompts/m4_look.md`. The v1 entries name paths since moved to `archive/m4/staged_v1/`.
- `scripts/manifest.sh` rerun.

### Open questions (staged)

15. **S8.4's framing for the melt:** at medium-wide in the dark 2026 hall, the clones and the fused hands don't
    read. Stage the melt's clones in the shots that are about them (S8.1 "Cloned couples fill the floor, one face",
    S8.3 the leads' faces), and keep S8.4 on her?
16. **The clone face:** keep the restyle's light hand on the heads (one face, a little waxy), or a second pass on the
    heads only at higher strength with one restyled clone's face as reference (`sheads`, written but not run), trading
    some sameness for skin?
17. **The cloned follows drifting toward her clothes in LTX:** state the class's clothes in the video prompt (red
    tops), or move her clothes out of the video prompt and leave them to her keyframes?
18. **The floor:** a few cm doesn't read. A larger warp in the wides only (S8.2), with the feet's area kept flat, or a
    2D warp of the floor region in the edit?

## Staged artifacts, second pass (decisions 38; the lead's review of the first pass)

The lead's review found two things the first pass hadn't reported:
- the fused shape read as a ball held between them, and close up its two lobes and seam as a bald doll's head; the
  metaball's 16–18 cm was larger than the hands;
- the clone lead read as a CG figure: waxy skin, hair like a cap.

The human then noted "the tucks are going the wrong direction". Same rules as before: one GPU job at a time, the
2 s sampler and RAM guard, ComfyUI stopped at the end. Floor, S8.4's framing and the donors untouched.

### What changed

1. **Fused hands from the hands' own meshes** (`blender/m4_stage.py` `fuse_group`, `stage_hands_mesh`;
   `config/m4_look.json` `staged.hands.mode` "mesh"; the v2 metaball path kept).
   - **How:** per couple and joined pair, a geometry-nodes object takes both dancers' evaluated bodies. It keeps the
     skin within `select` of the contact point, turns those vertices into 8 mm points plus one 1.6 cm point at the
     contact (the web), and makes one volume (3 mm voxels) and then one mesh, smoothed, in the plain skin tone.
   - **Growth:** the selection grows from 3 cm (the touching fingers) to 12 cm (both hands) over the first 40% of the
     window, so the fingers fuse first and then the hands.
   - **Result:** the fingers stay and interleave, the skin runs on across the contact at the hands' own size. Nothing
     round or head-like; no gaps, no red.
   - **Tests:** 5 mm points barely read as fused (`archive/m4/staged_tests/S6.3_v3test_p5mm`); 8 mm with the web is
     used (`..._p8mm`).
   - **Blender 5.2 note:** a geometry-nodes modifier's inputs are now `md.properties.inputs.<Socket_n>.value` (keyed
     by that path); assigning `md["Socket_n"]` fails.
   - **S6.3 re-rendered as v3** (`--tag v3`, beside v2): 184 s (depth 18, mask 18, final 108); joints 0.0 m from
     round 23, camera 0.0.
2. **The head pass** (`scripts/m4_look.py` `sheads`, `sdonor`; `scripts/m4/stage_masks.py donor`):
   - **v3a, the restyled clone's face as reference at 0.75** (`archive/m4/staged_v3_heads1/`): the main clone stayed
     as waxy as its reference, and the background heads came out photographic but different, women's on the women.
   - **The reference made a photograph:**
     - with the face as both starting image and reference, FLUX copied it (`archive/m4/staged_v3_donor1/`);
     - as the starting image only, at 0.75, it became a photograph of the same man (real skin, real curly hair; an
       ordinary face I don't recognise): `assets/gen/m4/staged/S6.3_first_v3_s41_donorphoto.png`.
   - **v3b, that photograph as reference, the heads at 0.85, "men and women alike":**
     - the main clone is photographic and the same man in both keyframes;
     - the nearer background leads are close to him;
     - the cloned follows mostly keep women's own faces, so "one face" holds for the men and not for the women.
3. **The class's clothes in the video prompt** (`staged.class_clothes`, added for the `_v3` takes): "Every other man on
   the floor wears the same dark suit, white shirt and striped tie; every other woman wears a red-brown top and dark
   red trousers; only the woman with long dark-brown hair wears navy and blue jeans." It helps in part:
   - S6.3's cloned follows stay in red-brown tops;
   - in S8.4, the depth take still has one or two in blue, the mid-keyframe take fewer, and the pose take has them in
     maroon tops throughout (not a reason to prefer the pose guide: it flips her lead).
4. **The tuck turn's direction.** The rig turns her to her right (clockwise from above, hips −371°). Every route (b)
   take on S8.4 had her back to the camera where the rig has her facing it (1738–1747), which mirrors the turn.
   - **The S8.4 prompt fixed** (`config/m4_look.json` `video.S8.4`; v1 kept as `video.S8.4_v1`; the stills prompt
     too): his left hand holds her right; she turns to her right, a full clockwise turn: facing the camera, then
     toward the left of the frame, her back, then toward the right. v1's "he raises his right hand" was wrong.
   - **Three takes at "held",** each measured with `scripts/m4/turn_strip.py` (her facing every 3 frames, 1738–1783,
     against the Blender render) → `renders/m4/review/S8.4_turn_strip_v3.jpg`:

     | Take | 1738–1747 | 1747–1750 | 1750/53–1759 | 1762 on | Verdict |
     | --- | --- | --- | --- | --- | --- |
     | Blender (the rig) | facing the camera | toward the left | her back | toward the right | — |
     | T1: fixed prompt, depth | her body toward the camera, her face hidden (hair and arm) | toward the left, then back | back | toward the right | **her body turns right, her face hidden through the front** (corrected by the hand and facing check below: the strip read the hidden face as her back) |
     | T2: fixed prompt, pose guide | facing the camera | left profile at 1747 | back from 1750 | toward the right | **her turn right, his facing and hand wrong:** the model turned Lead 2 to face the camera (tie and face visible about 1716–1770) where the rig has him facing away (−103° to −132°), so his raised arm is his right where the rig has his left (the human's note, confirmed by the lead) |
     | T3: fixed prompt, depth and mid-turn keys | facing the camera | left profile at 1747 | back from 1750 | toward the right | **right** |

   - **The prompt alone doesn't show her face through the turn's front;** a facing cue does. The pose guide carries her front through its face points
     and left/right colours, but it flipped her lead the other way round. The mid-turn keyframe carries her facing in
     the picture and keeps his: **T3 is the only S8.4 take that agrees with the rig for both dancers.**
   - **The keys:** 1740 is the Blender frame at 0.6, and 1756 (her back) the restyle at 0.8. FLUX's restyle of 1740 had
     flipped her too (back to the camera; `archive/m4/staged_turn/S8.4_mid1740_s41_flipped.png`), so the Blender frame
     itself is the front key.
   - **T3 also keeps the staged depth** (the clones' bodies, the fused hands, the floor), which T2 trades for the pose
     skeletons. T3 is the fix.
   - **Background turns:** follow2, whose tuck turn starts at 1756, is hidden in S8.4 (the cleared foreground lane),
     so no other tuck is in this window. No background whip's direction could be read at this size.

### Commands, timings, memory

- `blender -b ... blender/m4_stage.py -- --shot S6.3 --what depth,mask,final --tag v3`: 184 s.
- `STAGE_TAG=v3 scripts/m4/stage_masks.py heads|dmap S6.3 1436|1516`, `attn S6.3 0.40`; `donor S6.3 1436 ...`.
- `scripts/m4/comfy_up.sh staged3`, then the `scripts/m4_look.py` jobs, each about 45–60 s, except the donor photo
  (11–26 s):
  - `sframes --shots S6.3 --vtag v3`;
  - `sheads --vtag v3` (twice);
  - `sdonor --vtag v3` (twice);
  - `sframes --shots S8.4 --frames-list 1740,1756`.
- Then `/free` and `scripts/m4_look.py staged`: S6.3 `--vtag v3 --keytag _heads --otag _v3` held and melt (33 and 32
  s); S8.4 `--only held --otag _v3` (45 s), `--guide pose` (37 s), `--mids` (48 s). Then `scripts/m4/comfy_down.sh`.
- **Budget:**
  - FLUX.2: 10 images, the second pass's 8 plus 2 for the turn;
  - LTX-2.3: 5 takes, the second pass's 3 plus 2 for the turn;
  - both within the lead's limits.
- **Memory:** lowest available RAM 26.0 GB (about 12 GB in use), VRAM 32.0 GB, swap unchanged, the guard never
  tripped.

### What the takes show

- **S6.3 v3** (`renders/m4/staged/S6.3_v3/b_held_heads_v3_s41.mp4`, `b_melt_heads_v3_s41.mp4`):
  - the lead clone is a photographic man, the same through both takes;
  - her joined hands are merged fingers rather than a ball;
  - the class's men share his look, the women their red-brown tops;
  - "held" and "melt" stay close.
  - At this two-shot's distance the fused hands are subtle; they read as hands clasped too tightly.
- **S8.4 v3** (`renders/m4/staged/S8.4/b_held_v3_s41.mp4`, `_pose_`, `_mids_`): her turn's direction is right with the
  pose guide or the mid-turn keys; only the mid-turn keys keep her lead's facing and hand (the pose guide turns him to
  face the camera and raise his right hand).

### Guardrails (every v3 take at full size)

- **Real people:** ordinary, generic faces; the donor photograph's face isn't one I recognise.
- **Heads:** no masks, bald or featureless heads. The doll-head ball is gone.
- **Wounds and horror:** the fused hands are smooth skin; nothing reads as a wound or as horror.
- **Children, logos, legible text:** none.
- **Sneakers:** toe-capped canvas sneakers persist on her and some of the class, from the people kit's meshes
  (open question 9).

### For `ai_changes`

- FLUX.2 drew S8.4's 1740 restyle with her back to the camera (the rig has her front).
- FLUX.2 copied a reference it was also given as the starting image.
- The head pass gave the women their own faces.
- LTX-2.3 still re-dressed one or two cloned follows in blue with the depth guide.

### Outputs

- **Review:**
  - `renders/m4/review/S8.4_staged_v3.mp4`: model only | staged held v2 | v3 with depth | with the pose guide | with
    depth and the mid-turn keys; draft audio;
  - `renders/m4/review/S6.3_staged_v3.mp4`: held v2 | held v3 | melt v2 | melt v3;
  - `renders/m4/review/dial_v2_staged_v3.mp4`: dial v2's five settings and the staged melt v2 and v3;
  - `renders/m4/review/staged_v3_crops.jpg` and `review/m4_staged_v3.jpg` (in git): her hands and the clones' faces,
    v2 against v3;
  - `renders/m4/review/S8.4_turn_strip_v3.jpg`.
- **Keyframes:** `assets/gen/m4/staged/S6.3_{first,last}_v3_s41.png`, `..._v3_heads_s41.png`, the donor face and
  photograph, `S8.4_mid1756_s41.png`.
- **Code:**
  - new: `scripts/m4/turn_strip.py`;
  - changed: `blender/m4_stage.py`, `scripts/m4_look.py` (`--vtag`, `--otag`, `--guide`, `--mids`, `--frames-list`,
    `sdonor`), `scripts/m4/stage_masks.py` (`STAGE_TAG`, `donor`), `scripts/m4_review.py` (`--staged3`),
    `config/m4_look.json`.
- **Prompts:** all verbatim in `log/prompts/m4_look.md`.

### Open questions (second pass)

19. **The turn fix for the remaining shots:** depth with Blender keys at each turn (T3, the only take that agrees with
    the rig for both dancers, and it keeps the staging). The pose guide (T2) turned her right but flipped her lead.
    Both guides at once stays untested (two IC-LoRA guides in one graph).
20. **The cloned follows' faces:** they keep women's own faces after the head pass. Accept two faces, the brief's
    fallback, or push the follows' heads at full strength?
21. **The fused hands at two-shot distance** read as hands clasped too tightly. Enough, or grow the web further late
    in the shot?

## Hand and facing check (the human's "also add a check for making sure that the used hand is the same")

A standing check of every route (b) take against the rig, for the Follow and her lead, per frame:
- **hands:** the joined hands are the rig's pair, e.g. his left holding her right, or both in a two-hand hold, and the
  take doesn't move the connection to the other hand partway through;
- **facing:** each dancer's body faces the way the rig's does. A front/back flip swaps left and right, so the two
  checks go together;
- **face seen:** where the rig's face is toward the camera, the take shows it. This was added when the body check
  passed takes whose turn still reads wrong by eye (below).

### How

- **`scripts/m4/hand_check.py`** (new).
- **The rig side:** `joints.npz` and the shot camera (`scripts/m4_camera.py`).
  - Joined hands are a lead hand and a follow hand whose centres are under 12 cm apart.
  - Facing is the body's forward (up × the left-to-right shoulder line) in camera space: 0 facing the camera, +90
    toward the right of the frame, −90 the left, 180 the back. The head's angle is taken from the ears' midpoint to
    the nose.
- **The take side:** rtmlib 0.0.16 (Apache-2.0), on the CPU (onnxruntime), about 0.12 s a frame.
  - YOLOX-m (HumanArt) finds the people, and the boxes matching the rig's projected skeletons go to RTMW-x
    whole-body (COCO-WholeBody, 133 points with left and right labels).
  - **Hands:** the detected wrists nearest each of the rig's joined points (projected). In a two-hand hold, the order
    of the take's two wrists along the line between the rig's two points.
  - **Facing:** the shoulders' screen order over the torso's length (the right shoulder left of the left by over 0.35
    torso lengths is front, right of it back, between them a side, its direction from the nose). Agree if it's the
    rig's category (front under 60°, back over 120°), with 15° of give at each edge.
  - **Face seen:** RTMW's nose score of 5 or more, judged only where the rig's head is within 50° of the camera.
- **Disagreements** are reported as runs of 4 frames or more, with RTMW's confidence (its SimCC scores run about
  1–8, not 0–1). Every flagged run is on a sheet, rig beside take, for a check by eye.
- **The models:** `models/rtmlib/` (git-ignored), from OpenMMLab's download server (Apache-2.0), unzipped:
  - `curl -sSL -o models/rtmlib/yolox_m_8xb8-300e_humanart-c2c7a14a.zip https://download.openmmlab.com/mmpose/v1/projects/rtmposev1/onnx_sdk/yolox_m_8xb8-300e_humanart-c2c7a14a.zip`
    (sha256 `a000224f…93adde`);
  - `curl -sSL -o models/rtmlib/rtmw-dw-x-l_simcc-cocktail14_270e-384x288_20231122.zip https://download.openmmlab.com/mmpose/v1/projects/rtmw/onnx_sdk/rtmw-dw-x-l_simcc-cocktail14_270e-384x288_20231122.zip`
    (sha256 `a87e1af4…96ffd`);
  - then `unzip` each into a folder of its own name.
- **The environment:** `uv add rtmlib`.
  - rtmlib asks for opencv-python and opencv-contrib-python 5.1, which shadowed the pinned
    opencv-python-headless 4.10, so `cv2` changed under the rest of the code.
  - `pyproject.toml` `[tool.uv] override-dependencies` now keeps the two out, and
    `uv sync --reinstall-package opencv-python-headless` restored 4.10. rtmlib runs on it. `uv.lock` changed.
- **The review hook:** `scripts/m4_review.py` runs the check before any review output (`--no-check` skips it). Takes
  already checked (their CSV newer than the take) are read back, so it costs seconds.

### Fixes to the check itself, each found by looking at what it flagged

1. **RTMW's scores** are SimCC confidences (about 1–8), not 0–1. RTMW also reports a face, at a score near 4, on
   back views, so face visibility can't decide front from back; the shoulders' screen order does.
2. **A two-hand hold seen side on** (S2.2): the two joined points nearly overlap on screen. The generated couple also
   stands about 80 px off the rig's projection, so nearest-point matching read a swap. Fixed by comparing the order
   of the two hands along the line between the points.
3. **The hand's 21 points:** in a clasped hold they slide onto the partner's hand (S2.2's "her right hand" landed on
   his), so the check uses the wrists, which RTMW labelled right there.
4. **"Face seen" added:** the body check passed S8.4's staged held v2 and T1, whose turns read wrong by eye. At full
   size, their body does turn the rig's way (in staged held v2 her belt buckle faces the camera at 1744, her back
   pockets by 1753). But her head is turned away, hair and arm over her face, through 1738–1747, where the rig shows
   her face. That is what reads as "the wrong direction". RTMW's nose score separates the two cases cleanly there:
   3.2–5.1 with the face hidden, 6.4–7.8 shown (T3).

### Results (`renders/m4/checks/summary.txt`, `review/m4_hand_check.txt`)

| Take | Hands | Facing | Face seen | Verdict |
| --- | --- | --- | --- | --- |
| S2.2 b_s41 | agree | agree | — | agrees |
| S2.2 b_s42 | agree | lead 522–525 (the estimator's error, below) | — | agrees once read by eye |
| S6.3 b_s41, b_s42 | agree | agree | — | agree |
| S6.3 dial v1 (all four) | agree | agree | — | agree |
| S6.3 dial v2 2019–2025, 2026 melt | agree | agree | — | agree |
| S6.3 dial v2 2025 | her 1481–1492 (real: her arm stretches out past him and the hold breaks) | agree | — | disagrees |
| S6.3 staged v2 and v3, held and melt | agree | agree | — | agree |
| S8.4 b_s41 | her 1679–1692 | her 1708–1744, 1761–1774 | her 1740–1744 | disagrees |
| S8.4 b_s42 | both, 1679–1694 and 1774–1780 | her 1717–1748, his 1726–1744 | her 1740–1750 | disagrees |
| S8.4 staged v2 held | agree | agree | her 1745–1750 | disagrees |
| S8.4 staged v2 melt | his 1682–1777 (24%) | both through the turn | — | disagrees |
| S8.4 v3 T1 (fixed prompt, depth) | agree | agree | her 1744–1750 | disagrees |
| S8.4 v3 T2 (pose guide) | his 1680–1755, 1767–1787 (14%) | his 1697–1781 (34%) | — | disagrees: his hand and facing flipped, as the human saw |
| S8.4 v3 T3 (depth and mid-turn keys) | agree | agree | agree | **agrees: the only S8.4 take that does, both dancers, all three checks** |

- **Skipped:** route (c)'s takes (plain image-to-video, no rig behind them) and dial v2's 2026 chained take
  (image-to-video from the 2025 take's last frame, no guide). Dial v2's 2015 is v1's take, checked once.
- **The opening frames of the pre-fix S8.4 takes** (her hands at 1679–1694 in b_s41 and b_s42): the hold is forming
  at the window's start, and the model's hands reach for the other hand. Seen on the sheet, not checked frame by
  frame.

### How reliable the estimator looked

- **Facing by the shoulders' order:** reliable through the turns once read as the body's facing. Every S8.4 flag
  checked by eye was right.
- **The one false facing run:** S2.2 b_s42's lead at 522–525. In the take he's in profile, turned toward her as the
  rig has him, half out of frame in the shot's first frames; the estimator called it "right".
- **Wrist labels:** reliable once only the wrists are used. Hand points in a clasped hold are not.
- **Two-hand holds side on** need the order comparison. With nearest points, every S2.2 and S6.3 take "failed".
- **RTMW reports faces on back views,** so "face seen" is judged only where the rig's face is toward the camera.
  There it separates cleanly.
- **Flagged runs checked by eye:** S2.2 b_s42 lead facing (the estimator's error); S6.3 dial v2 2025 her hands (real);
  S8.4 staged held v2 and T1 at full size (body right, face hidden); T2's lead (real; the human's note).

### Outputs

- `scripts/m4/hand_check.py` (new) and the hook in `scripts/m4_review.py`.
- Per take, `renders/m4/checks/<take>.csv` (per frame: the rig's joins, facing and head angle; the take's sides,
  categories and scores; each check's result) and `<take>.json` (the summary and the runs).
- `renders/m4/checks/flagged.jpg` and `review/m4_hand_check.jpg` (in git): every flagged run's middle frame, rig
  (Blender, the rig's hands ringed: green left, red right) beside take, captioned.
- `renders/m4/checks/summary.txt` and `review/m4_hand_check.txt`.

### Open questions (the check)

22. **The check is S8.4's reason to pick T3** (depth plus Blender keys at the turn). Brief the next takes with Blender
    keys at every turn and whip, and fail any take the check flags before review?
23. **S6.3's dial v2 2025** broke the hold with her stretched arm. Keep it as the arc's 2025 step (drift is wanted
    there), or treat a broken hold as over the line, since the hands are the brief's "the hands don't" motif?

## Packed floor, part A (decisions 43–44; human interventions 25–27)

Stills only, Blender (Eevee), no generation. The 2015 floor packed at one frame of the accepted chorus 1 span, the
same frame through four of the hall's cameras, then the crowd by year from `wide_entrance` (S1.2's camera). Cast by
person, not by sex, on every floor but the 2026 clones (the human's "far too heteronormative" note, mid-task).

### What was built

- **`scripts/m4/crowd_layout.py`** (new, numpy): the slots, motion, roles, casting, checks, visibility and occlusion.
  Writes `renders/m4/crowd/layout.json`.
- **`blender/m4_crowd.py`** (new): the hall for a view, the class as solved, the crowd, the perimeter, the check on
  the bodies as built, the renders and the role close-ups.
- **`scripts/m4/figure_sizes.py`** (new): every library figure's bones at rest. Writes
  `renders/m4/crowd/figure_sizes.json`, which the casting reads.
- **`scripts/m4/crowd_sheets.py`** (new): the three review sheets and `renders/m4/crowd/cast_table.md`.
- **Config:** `config/m4_look.json` `crowd`. **Seeds:** `config/seeds.json` `"m4_crowd": [41]`, and the `_m4` doc
  extended. Every draw (layout per slot, roles, casting, perimeter) reads it by name.

**The frame: 1716** (bar 23 of chorus 1). At the span's start the rotating follow (follow0) is still walking round at
x ≈ 3.1, through where the east column goes. From about 1700 every class couple is in its lane.

**The layout** (2015): 39 couples, 78 dancers, the instructor's patch kept clear.

| area | couples |
|---|---|
| the class line, as built | 7 |
| west column (x −3.0 / −5.6 alternating, y −11 to +11.1, 1.7 m apart) | 14 |
| east column (x +3.0 / +5.6, the same lanes) | 14 |
| the ends of the centre column (C0, C1 at y −9.2, −10.9; C2, C3 at +11.2, +12.3) | 4 |

- **Motion:** each crowd couple is a class couple's own solved motion, never the main couple's. The source frame is
  shifted by whole beats on the music's grid (−12 to +9 beats).
- **Floorcraft:** slots are 3–10° off parallel. 9 of the 32 are turned 180°: rotated, never mirrored. Neighbours
  within 3.2 m never share a source couple and phase.
- **Sources:** lead1+follow2 ×8, lead6+follow0 ×7, lead0+follow1 ×6, lead5+follow6 ×5, lead3+follow4 ×3, and
  lead4+follow5 ×3 (kept for the women leading).
- **The copies are exact:** a copied rig's bones match the solve's at its source frame within 0.001 mm (3 couples
  checked per view, `frame_set` against the F-curve read).

**Roles** (`crowd.roles`). Not a man leading a woman on the 2015 floor: 5 of 32 social couples. With the class's
fig 11 leading a woman, that's 6 of 39 on the floor, one in 6.5.

| floor | slot | pattern | seen in `wide_entrance` | seen in `mezzanine_down` |
|---|---|---|---|---|
| 2015 | W06 | woman leading a man | 93%, 12.5 m | 100%, 6.8 m |
| 2015 | E02 | woman leading a man | 99%, 4.2 m (front right, large) | out of frame |
| 2015 | W02 | woman leading a woman | 54% (72% in frame), 5.9 m | out of frame |
| 2015 | W10 | man leading a man | 44%, 19.1 m | 100%, 9.0 m |
| 2015 | C3 | man leading a man | 63%, 24.8 m (far end) | 13% |
| 2025 | W06 | woman leading a man | 100%, 12.6 m | 100%, 6.6 m |

- **How the slots were chosen:**
  - W06: both cameras see it whole and nearest. The mezzanine's frame reaches only y > about −4.5, so no slot in the
    front rows is in both.
  - E02: the nearest slot `wide_entrance` sees whole, more than 4 m from W06.
  - "Seen" is the share of the couple's silhouette inside the frame and not covered by anyone nearer, from the
    layout's joints.
- **The source:** women lead on lead4+follow5. Lead4 is the class's woman lead (fig 11), and her rig is the women's
  skeleton.
- **The 2025 floor** is cast fresh: different people at the same spots ten years on.
- **2026 clones:** unchanged, one couple's look on every lead and every follow.

### The casting, and why most of the crowd is retargeted

The coordinator asked to dress mixed-role dancers by m4_stage's transfer onto a rig within about 5%. For a man
following, no rig is within 5%: the library has two skeleton templates, by sex, with the same 52 bone names.

| bone | men | women |
|---|---|---|
| Spine2 | 0.20–0.25 m | 0.13–0.18 m |
| Neck | 0.046–0.059 m | 0.057–0.075 m |
| thigh to shin | the shin longer | the thigh longer |

- **On a follow rig** (all women's), a man's chest would be squashed by about 30% and his neck stretched by 40%.
- **The women's sizes:** the pool's women are mostly 1.82–1.97 m. Only fig 1 (1.66 m) is within 5% of the class
  follows (1.61–1.70 m). In the first renders every other woman following was squeezed to the follow rig's size.

**The fix: `Retarget` in `blender/m4_crowd.py`.** The person's own rig and meshes (a local copy, arms corrected as in
the dance) are posed from the copied rig:
- **Rotation:** each bone takes the copy's rotation from rest, in armature space, applied to its own rest.
- **Height:** the hips' height is scaled by the hips' rest height. Then the body is moved so its lowest foot point
  matches the copy's (within 0.9 cm).
- **Wrists:** each wrist is brought to the copy's wrist by a two-bone solve at the shoulder and elbow, the hand
  keeping its angle to the forearm. The joined hands meet where the solve put them.

**Results:**
- **Wrists:** 120 of the 124 retargeted wrists on 2015 are within 0.74 cm of the copy's, and all 12 on 2025.
  Four are further, where the build is far from the rig's:
  - E04's follow (fig 43, 0.90× the rig): her right arm is 4.6 cm short of the hold.
  - E12's lead (fig 6, 2.21 m, 1.29×): 4.1 cm.
  - W11's lead (fig 6, 1.22×): 2.5 cm and 2.0 cm.
- **The transfer** stays where a person fits a same-sex rig within 5% (`roles.lbs_tol`): 2 of 64 dancers on 2015,
  none of the 6 on 2025. The other 62 are retargeted. No mesh is stretched more than 5%.
- **Casting rules:**
  - by sex per role;
  - the least-used person first, then the closest fit (the transfer's bone deviation, else the height);
  - anyone in a mixed role within 5% of the rig's height (`roles.height_tol`);
  - repeats at least 6 m apart and re-tinted;
  - men at most 3 times. The pool has 9 women and 12 men, and the floor needs 31 women, so women go up to 4 times
    (figs 1, 7, 43 and 45).

**The mixed-role dancers** (h is the person's height over the rig's; every one of them retargeted):

| slot | lead | follow |
|---|---|---|
| 2015 W06 WM | fig 45 (F) on lead4 (fig 11 F), h 1.035 | fig 4 (M) on follow5 (fig 27 F), h 1.046 |
| 2015 E02 WM | fig 47 (F) on lead4 (fig 11 F), h 1.012 | fig 0 (M) on follow5 (fig 27 F), h 1.017 |
| 2015 W02 WW | fig 5 (F) on lead4 (fig 11 F), h 1.041 | fig 1 (F) on follow5 (fig 27 F), h 1.007 (transfer) |
| 2015 W10 MM | fig 2 (M) on lead1 (fig 20 M), h 1.044 | fig 10 (M) on follow2 (fig 9 F), h 0.996 |
| 2015 C3 MM | fig 42 (M) on lead3 (fig 18 M), h 0.999 | fig 8 (M) on follow4 (fig 37 F), h 0.988 |
| 2025 W06 WM | fig 47 (F) on lead4 (fig 11 F), h 1.012 | fig 10 (M) on follow5 (fig 27 F), h 1.008 |

The full casting table is `renders/m4/crowd/cast_table.md`, below: every couple's lead and follow, figure, sex, rig,
height ratio, worst bone ratio and dressing.

**By eye at close range** (`review/m4_crowd_roles.jpg`: two three-quarter views each, so each dancer's front is seen
once, rendered one stop brighter than the year's look):
- No stretching of shoulders, hips, chest or clothes on any of the six couples. These are their own skeletons.
- The holds meet.
- W06's woman leads a turn, her arm up and the man under it.
- E02 and the 2025 W06 read as a woman leading at a glance.
- W02's lead (fig 5, her hair pulled back) can read as a man from her front. Her other side shows the ponytail.

### The perimeter (`crowd.perimeter`)

- **2015:** 32 more people.
  - 24 at free table seats (seated_play or seated_phone);
  - 4 waiting at the floor's edge, 2 at the bar and 2 at the mezzanine rail (stand or phone).
  - At least one of each kind of spot. The first render's random draw left the bar empty.
- **2025:** 13 (9, 2, 1, 1). **2026, 2026 clones:** none added.
- **The hall's own 7 scale people stay.** Fig 44 (Lead 2's figure) at table S1 is swapped for fig 47 in this test
  only, the M5 item from human interventions 23.
- **Repeats:** a figure is in the frame at most 4 times, floor and perimeter together (`perimeter.max_total`), and
  never within 6 m of its own floor copies. A spot stays empty rather than go past that.

### The check, on the bodies as built

The check runs on the rigs' bones at frame 1716, in Blender: the class, the instructor and the crowd, with the
retargeted dancers on their own skeletons. It uses the torso, head and limb capsules from `crowd_layout.py`.

- **2015:** 0 pairs across couples under 2 cm. The closest is 35.9 cm (C2's lead to C3's lead, the two north-end
  centre lanes). Every other pair is over 50 cm.
- **2025:** nothing within 50 cm.
- **2026 clones:** closest 36.4 cm.
- **The layout check** (the source joints) agrees: 36.4 cm.

### The crowd and the M4 shot cameras

Occlusion is computed over each shot's window from the layout's joints, with the crowd carried onto the window by
whole beats.

| camera | main couple hidden by the crowd and class (mean / worst / frames over 10%) | crowd dancers in frame (mean / max) | nearest crowd dancer | crew's space (1 m) |
|---|---|---|---|---|
| S2.2 | 0% / 0% / 0 of 105 | 9.8 / 13 | 6.7 m | no crowd dancer |
| S6.3 | 0% / 0% / 0 of 81 | 13.4 / 14 | 7.4 m | none |
| S8.4 | 0% / 0% / 0 of 129 | 15.5 / 17 | 6.1 m | E03's follow (hidden from it) |
| slot_mid | (still) | | | W07, both dancers, hidden in its render |

- The crowd is all behind the main couple from these cameras, so the retargeted dancers' heights don't change the
  0%.
- The crew-space list also names class dancers the shot cameras pass within 1 m of at frame 1716. The S2.2 path
  passes the main lead, and S8.4's passes the lane-1 couple. Those are the shots' own staging, not the crowd's.

### Commands, timings, memory

- `blender -b --factory-startup --python scripts/m4/figure_sizes.py`: 2.9 s, 1.1 GB.
- `.venv/bin/python -I scripts/m4/crowd_layout.py --report`: 1.4 s. Run twice, the layout reproduces exactly.
- The renders, one Blender process per view, run in parallel:
  - `OMP_NUM_THREADS=2 blender -b --factory-startup -t 4 --python blender/m4_crowd.py -- --view 2015 --cams wide_entrance,mezzanine_down,overhead,slot_mid --closeups`
  - `... --view 2025 --cams wide_entrance --closeups`
  - `... --view 2026 --cams wide_entrance`
  - `... --view 2026c --cams wide_entrance`
- `.venv/bin/python -I scripts/m4/crowd_sheets.py`, then `scripts/manifest.sh`.

**Per 2015 process:**
- build 1.5 s;
- the dance solve 46 s (the same solve as the shots);
- the crowd 18 s (copies, transfer and retarget);
- the perimeter 11 s;
- the renders 2–4 s each (1280 × 704, 32 samples);
- the ten close-ups 10 s;
- about 100 s in all.

2025 and 2026 clones take about 67 s each, 2026 52 s.

**Peak resident memory:** 2015 4.5 GB (4.9 GB with the transfer-only dressing), 2025 3.5 GB, 2026 clones 2.9 GB,
2026 2.7 GB. One 2015 process was measured alone first. Three run in parallel left at least 26.6 GB available of
38 GB. The GPU was checked free (`nvidia-smi`) before each run.

### Outputs

- `review/m4_crowd.jpg`: 2015 packed through `wide_entrance`, `mezzanine_down`, `overhead` and `slot_mid`.
- `review/m4_crowd_years.jpg`: 2015, 2025, 2026 and the 2026 clones, from `wide_entrance`.
- `review/m4_crowd_roles.jpg`: the couples that aren't a man leading a woman, ringed on the 2015 and 2025 wides,
  then close.
- `renders/m4/crowd/<view>/`:
  - `<camera>.png` and `close_<slot>_{a,b}.png`;
  - `blender.json` (timings, the perimeter, every dancer's dressing, wrist and foot errors, the check and the copy
    check);
  - `joints.json` (every body's points at 1716).
- `renders/m4/crowd/layout.json`, `figure_sizes.json`, `cast_table.md`, and the `render_*.log` and `mem_*.log` files.
- `archive/m4/crowd_v1` (transfer-only dressing, first casting), `crowd_v2` (the first roles: E05 and E06 as the
  women-led slots), `crowd_v3` (before the perimeter's bar fix).

### For `ai_changes`

None: no generator ran in part A.

### Deviations from the brief (for `decisions`)

1. **Dressing:** most of the crowd is retargeted onto the person's own skeleton (62 of 64 dancers), not dressed by
   m4_stage's transfer. A man can't wear a woman's rig, and the pool's women don't fit the class follows' rigs within
   5%.
2. **Women up to 4 times on the 2015 floor** (the brief's 2–3). The pool has 9 women and the floor needs 31.
3. **The 2025 few are cast afresh,** not 2015's people.

### Open questions (packed floor)

24. **The crowd's dressing.** Keep the retarget as the crowd's way of wearing people? Every body is then its own
    height and build, and the hall gets tall women (to 1.97 m) where the transfer had squeezed them to 1.6 m.
25. **The library's outfits repeat across figures.** Several women share the green-striped top, and the tints only
    vary repeats of the same figure. Tint by outfit as well?
26. **Builds far from the rig:** the retarget keeps everyone's own height, so a 2.21 m man (fig 6) and a 1.53 m
    woman (figs 7, 43) are on rigs made for 1.72–1.81 m and 1.65–1.70 m. Their holds miss by 2–5 cm (above). Cap
    every dancer's height at 15% of the rig's, as the mixed roles are capped at 5%?
27. **Women 4 times each:** accept with tints, or let the recast-out fig 19 into the crowd (she's on the perimeter
    now)?
28. **The 2026 clones are still by transfer** (unchanged, as asked). In the three women-led slots and the class's
    lane 4 that puts clone lead 36 on fig 11's women's skeleton (the chest squash, at a distance). Retarget the
    clones to one body as well, which is more uniform and more uncanny, or keep the varied builds?
29. **S1.2's woman-led couples:** E02 is large at the front right and W06 small in the middle. If the human wants
    one central, C0 (front centre, 3.6 m, 88% seen) is the next slot.
30. **Part B, S8.4:** its camera passes within 1 m of E03's follow. Move E03 or keep it hidden in that shot?
31. **The swapped scale person** (fig 47 at table S1) is also in the crowd, so fig 47 shows 4 times in 2015. Use a
    recast-out man (fig 46) there instead?

### The casting table (`renders/m4/crowd/cast_table.md`)

| floor | couple | roles | lead: fig (sex) on rig (sex), height, worst bone, dressing | follow: fig (sex) on rig (sex), height, worst bone, dressing | source |
|---|---|---|---|---|---|
| 2015 | W00 | MW | 12 (M) on 20 (M), h 1.062, LeftLeg 1.11, retarget | 45 (F) on 9 (F), h 1.117, LeftUpLeg 1.27, retarget | lead1+follow2 @ 1896 |
| 2015 | W01 | MW | 8 (M) on 24 (M), h 0.883, LeftUpLeg 0.85, retarget | 47 (F) on 21 (F), h 1.072, LeftUpLeg 1.13, retarget | lead0+follow1 @ 1497 |
| 2015 | W02 | WW | 5 (F) on 11 (F), h 1.041, Neck 1.07, retarget | 1 (F) on 27 (F), h 1.007, Spine1 0.96, lbs | lead4+follow5 @ 1536 |
| 2015 | W03 | MW | 40 (M) on 20 (M), h 0.953, LeftUpLeg 0.85, retarget | 7 (F) on 9 (F), h 0.915, Neck 0.84, retarget | lead1+follow2 @ 1736 |
| 2015 | W04 | MW | 28 (M) on 18 (M), h 1.008, LeftUpLeg 0.94, retarget | 39 (F) on 37 (F), h 1.198, LeftUpLeg 1.36, retarget | lead3+follow4 @ 1776 |
| 2015 | W05 | MW | 22 (M) on 20 (M), h 0.952, LeftUpLeg 0.85, retarget | 43 (F) on 9 (F), h 0.915, Neck 0.86, retarget | lead1+follow2 @ 1876 |
| 2015 | W06 | WM | 45 (F) on 11 (F), h 1.035, LeftUpLeg 1.09, retarget | 4 (M) on 27 (F), h 1.046, Spine2 1.53, retarget | lead4+follow5 @ 1776 |
| 2015 | W07 | MW | 42 (M) on 32 (M), h 1.021, LeftLeg 1.11, retarget | 33 (F) on 3 (F), h 1.221, LeftUpLeg 1.37, retarget | lead6+follow0 @ 1776 |
| 2015 | W08 | MW | 30 (M) on 16 (M), h 1.038, LeftForeArm 1.11, retarget | 5 (F) on 15 (F), h 1.116, Spine1 1.20, retarget | lead5+follow6 @ 1896 |
| 2015 | W09 | MW | 0 (M) on 16 (M), h 1.002, Neck 1.06, retarget | 23 (F) on 15 (F), h 1.117, LeftUpLeg 1.19, retarget | lead5+follow6 @ 1756 |
| 2015 | W10 | MM | 2 (M) on 20 (M), h 1.044, hips 1.07, retarget | 10 (M) on 9 (F), h 0.996, Spine2 1.42, retarget | lead1+follow2 @ 1836 |
| 2015 | W11 | MW | 6 (M) on 24 (M), h 1.223, LeftUpLeg 1.31, retarget | 1 (F) on 21 (F), h 0.977, Neck 0.90, retarget | lead0+follow1 @ 1616 |
| 2015 | W12 | MW | 22 (M) on 32 (M), h 1.047, LeftLeg 1.12, retarget | 39 (F) on 3 (F), h 1.197, LeftUpLeg 1.36, retarget | lead6+follow0 @ 1716 |
| 2015 | W13 | MW | 12 (M) on 20 (M), h 1.062, LeftLeg 1.11, retarget | 7 (F) on 9 (F), h 0.915, Neck 0.84, retarget | lead1+follow2 @ 1497 |
| 2015 | E00 | MW | 40 (M) on 24 (M), h 0.996, LeftUpLeg 0.93, retarget | 45 (F) on 21 (F), h 1.096, LeftUpLeg 1.23, retarget | lead0+follow1 @ 1536 |
| 2015 | E01 | MW | 2 (M) on 20 (M), h 1.044, hips 1.07, retarget | 1 (F) on 9 (F), h 0.995, Neck 0.91, retarget | lead1+follow2 @ 1776 |
| 2015 | E02 | WM | 47 (F) on 11 (F), h 1.012, Spine 1.06, retarget | 0 (M) on 27 (F), h 1.017, Spine2 1.48, retarget | lead4+follow5 @ 1876 |
| 2015 | E03 | MW | 10 (M) on 16 (M), h 0.993, LeftUpLeg 0.98, lbs | 39 (F) on 15 (F), h 1.151, Spine 1.25, retarget | lead5+follow6 @ 1636 |
| 2015 | E04 | MW | 28 (M) on 24 (M), h 0.979, LeftUpLeg 0.90, retarget | 43 (F) on 21 (F), h 0.899, Spine 0.82, retarget | lead0+follow1 @ 1896 |
| 2015 | E05 | MW | 2 (M) on 20 (M), h 1.044, hips 1.07, retarget | 45 (F) on 9 (F), h 1.117, LeftUpLeg 1.27, retarget | lead1+follow2 @ 1796 |
| 2015 | E06 | MW | 12 (M) on 16 (M), h 1.197, LeftUpLeg 1.32, retarget | 33 (F) on 15 (F), h 1.174, Neck 1.24, retarget | lead5+follow6 @ 1477 |
| 2015 | E07 | MW | 22 (M) on 20 (M), h 0.952, LeftUpLeg 0.85, retarget | 5 (F) on 9 (F), h 1.123, LeftUpLeg 1.22, retarget | lead1+follow2 @ 1716 |
| 2015 | E08 | MW | 42 (M) on 24 (M), h 0.971, LeftUpLeg 0.87, retarget | 23 (F) on 21 (F), h 1.104, LeftUpLeg 1.25, retarget | lead0+follow1 @ 1517 |
| 2015 | E09 | MW | 4 (M) on 32 (M), h 1.006, LeftLeg 1.11, retarget | 7 (F) on 3 (F), h 0.946, Neck 0.92, retarget | lead6+follow0 @ 1856 |
| 2015 | E10 | MW | 40 (M) on 24 (M), h 0.996, LeftUpLeg 0.93, retarget | 47 (F) on 21 (F), h 1.072, LeftUpLeg 1.13, retarget | lead0+follow1 @ 1736 |
| 2015 | E11 | MW | 28 (M) on 32 (M), h 1.030, LeftLeg 1.11, retarget | 1 (F) on 3 (F), h 1.029, LeftUpLeg 1.10, retarget | lead6+follow0 @ 1776 |
| 2015 | E12 | MW | 6 (M) on 32 (M), h 1.286, LeftUpLeg 1.39, retarget | 43 (F) on 3 (F), h 0.946, Spine 0.89, retarget | lead6+follow0 @ 1716 |
| 2015 | E13 | MW | 0 (M) on 18 (M), h 0.956, LeftUpLeg 0.92, retarget | 7 (F) on 37 (F), h 0.946, Spine 0.91, retarget | lead3+follow4 @ 1736 |
| 2015 | C0 | MW | 4 (M) on 32 (M), h 1.006, LeftLeg 1.11, retarget | 33 (F) on 3 (F), h 1.221, LeftUpLeg 1.37, retarget | lead6+follow0 @ 1716 |
| 2015 | C1 | MW | 30 (M) on 32 (M), h 1.013, LeftLeg 1.10, retarget | 43 (F) on 3 (F), h 0.946, Spine 0.89, retarget | lead6+follow0 @ 1876 |
| 2015 | C2 | MW | 30 (M) on 16 (M), h 1.038, LeftForeArm 1.11, retarget | 23 (F) on 15 (F), h 1.117, LeftUpLeg 1.19, retarget | lead5+follow6 @ 1576 |
| 2015 | C3 | MM | 42 (M) on 18 (M), h 0.999, LeftUpLeg 0.91, retarget | 8 (M) on 37 (F), h 0.988, Spine2 1.41, retarget | lead3+follow4 @ 1596 |
| 2025 | W06 | WM | 47 (F) on 11 (F), h 1.012, Spine 1.06, retarget | 10 (M) on 27 (F), h 1.008, Spine2 1.48, retarget | lead4+follow5 @ 1796 |
| 2025 | W08 | MW | 0 (M) on 16 (M), h 1.002, Neck 1.06, retarget | 43 (F) on 15 (F), h 0.910, LeftUpLeg 0.84, retarget | lead5+follow6 @ 1636 |
| 2025 | E06 | MW | 40 (M) on 24 (M), h 0.996, LeftUpLeg 0.93, retarget | 1 (F) on 21 (F), h 0.977, Neck 0.90, retarget | lead0+follow1 @ 1716 |

## Packed floor, part A2 (decisions 45: denser, realistic heights)

Stills only, Blender (Eevee), no generation. The part A renders, `layout.json` and `cast_table.md` are archived in
`archive/m4/crowd_v4`; the part A sheets are in git.

### Density

**2015: 64 couples, 5.47 m² each, nearest neighbour 1.67 m.**

| area | couples |
|---|---|
| the class line, as built | 7 |
| west column | 27 |
| east column | 26 |
| the ends of the centre column (two south of the class, two behind the instructor) | 4 |

**The layout:**
- **Lanes:** 14 side lanes, 1.7 m apart from y −11.0 to +11.1. Each has a slot at both x (inner a at |x| 3.0,
  outer b at 5.6: the slot ends nearly touch), so the columns are no longer alternating.
- **Jitter:** each slot's centre moves up to ±0.25 m in x and ±0.12 m in y, so the floor isn't a grid.
- **Floorcraft:** slots are 3–10° off parallel, 20 of 57 turned 180° (rotated, never mirrored), at offsets of −12
  to +9 beats. Neighbours within 3.2 m never share a source couple and phase.
- **Sources:** lead3+follow4 ×15, lead0+follow1 ×12, lead4+follow5 ×9, and lead1+follow2, lead5+follow6,
  lead6+follow0 ×7 each.
- **Dropped:** 3 of the 60 slots.
  - W07b: slot_mid's camera stands there.
  - E00a and E00b: they sat within 2 m of the entrance camera, `crowd.clear_cams`. At 1.2–1.7 m from it they had
    shown as a head and a hand cut by the bottom of S1.2's frame.
- **Crew spaces are now kept empty in the layout.** No couple has a body within 1 m of where slot_mid or the M4 shot
  cameras stand. Part A left the couples there and hid them per camera.

**Density, measured the coordinator's way.** The floor is 14 × 25 m = 350 m². Couple centres are the slots' centres,
with the class at x 0 on its lanes.

| | part A | part A2 |
|---|---|---|
| couples | 39 | 64 |
| m² per couple | 9.0 | 5.47 |
| nearest neighbour, median | 3.06 m | 1.67 m |
| nearest neighbour, min / max | | 1.02 m / 2.4 m |

**Near misses:** 18 slots (25%, `crowd.near_miss`) try every draw and keep the one whose nearest body comes closest
to 12.5 cm. If it's still outside 5–20 cm, the slot slides along its own axis, up to 0.9 m in 4 cm steps.
- Four slid: E03b 0.52 m, E01b 0.28 m, W05b and E07b 0.08 m.
- The result is five near misses at the frame.

**The closest bodies, as built** (Blender, every dancer on their own scaled skeleton, frame 1716): 0 pairs across
couples under 2 cm.

| clearance | pair |
|---|---|
| 16.6 cm | E07a–E07b follows |
| 16.8 cm | E01a–E01b |
| 17.5 cm | C2–C3 |
| 18.2 cm | W04b–W05b |
| 18.7 cm | E03a–E03b |
| 43 cm, then 49 cm and over | everyone else |

The 2026 clones' floor (the same slots) has the same five, from 16.5 cm.

**Roles** (decisions 44, scaled up). 9 of the 57 social couples aren't a man leading a woman. With the class's
fig 11 leading a woman, that's 10 of 64 on the floor, one in 6.4.

| floor | slot | pattern | seen in `wide_entrance` | seen in `mezzanine_down` |
|---|---|---|---|---|
| 2015 | C0 | woman leading a man | 97%, 4.1 m (front left, large) | out of frame |
| 2015 | E04b | woman leading a man | 69%, 7.5 m | 83% |
| 2015 | W06a | woman leading a man | 64%, 12.5 m | 100% |
| 2015 | C3, W03b, W09a | women leading women | | |
| 2015 | E06a, E08b, E11b | men leading men | | |
| 2025 | W06a | woman leading a man (beside the class) | 100% | 99% |

- **How the slots were chosen:** the women-led slots are picked on a first layout: the two nearest the wide sees
  whole (85% or more), then one both cameras see. The floor is then laid out again, with those slots drawing only
  source couples a woman can lead on.
- **Which rigs a woman can lead on:** with heights scaled, any lead rig she fits within 3% at no more than 1.78 m.
  That's every lead rig but lead1 (fig 20, 1.89 m). Part A used lead4 only.
- **Same-sex couples** go on slots whose rigs fit them, spread more than 4 m from each other.

### Heights

Every retargeted crowd person is scaled uniformly to their rig's height, kept within a plausible adult range for their
sex (`crowd.heights`: women 1.55–1.78 m, men 1.65–1.92 m). The transfer dancers (same-sex, within 5%) take the rig's
own size.

**2015, the 114 crowd dancers:**
- 109 are retargeted, 5 by transfer.
- Scale factors run 0.82 to 1.09.
- Women are 1.615–1.78 m, men 1.65–1.89 m.
- **Height over the rig's: 0.988–1.022.** 108 are within 1%. The 6 that aren't are the clamped mixed roles:
  - women leading at 1.78 m on fig 11's 1.80 m rig (0.988) or fig 24's 1.81 m rig (0.985, in 2025);
  - a man following at 1.65 m on fig 37's 1.615 m rig (1.022).
- None is outside the ranges; no "few just outside" was needed.
- **Wrists:** all 218 retargeted wrists in 2015 are within 0.04 cm of the copy's, as are all 12 in 2025 and all 256
  on the 2026 clones' floor. Part A's 2–5 cm misses are gone.
- **Feet:** the floor correction is at most 0.8 cm.

**The retarget with a scale.** The person's rig object is the copy's transform times a uniform scale. The hips take
the copy's x, y over the scale and its height times the rest-hips ratio. The foot correction and the wrist targets
are divided by the scale (`blender/m4_crowd.py` `Retarget`). Copied rigs still match the solve within 0.001 mm at
their source frames.

### Casting, tints, repeats (decisions 45: questions 25, 27, 31)

- **Pool:** 22 people, fig 19 now in (10 women, 12 men) for 114 dancers.
  - Women up to 7 uses (fig 1), the rest 5–6.
  - Men 4–6.
- **Kept apart in every camera:**
  - **The greedy pass:** each dancer takes the least-used person who is at least 6 m from their other copies on the
    floor. In each of `wide_entrance`, `mezzanine_down`, `overhead` and `slot_mid`, the two copies' chests must
    also be at least 15% of the frame's width apart wherever both are at least 80 px tall (`crowd.repeat_min_px`;
    farther than about 13 m in the wide, faces and clothes can't be told apart). Where nobody fits, the spacing
    steps down (`crowd.repeat_tiers`). 109 dancers fit at the first tier, 5 at the second.
  - **Then 20,000 swap tries** between same-sex dancers, kept where they space repeats further or scale people less.
  - **Result:** no repeat pair under 6 m on the floor (nearest 6.04 m). In the cameras, the nearest recognisable
    repeat pairs are 206 px apart in the wide, 342 in the mezzanine, 731 overhead and 517 in slot_mid. All are over
    the 192 px line.
- **Tints by outfit** (`Outfits` in `blender/m4_crowd.py`, `crowd.outfit_hues`):
  - The key is the clothes asset; the green-striped top is `male_casualsuit03`, worn by figs 2, 5, 19, 22, 28, 39
    and 47.
  - The class's outfits count as worn. Every later wearer gets the next of 12 hue turns.
  - On the 2015 floor: casualsuit03 ×36, female_elegantsuit01 ×25, male_casualsuit05 ×20, and 5–10 each of the
    rest.
- **Fig 46** replaces fig 47 as the hall's scale person at table S1, and counts as a use of fig 46 when the perimeter
  is spaced.
- **The perimeter** keeps its repeats 6 m from the same figure's floor copies and 15% of the width apart in the
  cameras, at most 8 uses in the frame. 2015 adds 32 people (24 at tables, 4 at the floor's edge, 2 at the bar,
  2 at the rail); 2025 adds 13 (9, 2, 1, 1).

### The 2026 clones (decisions 45: question 28)

Every clone is now retargeted onto the donors' own bodies, one build each (`crowd.clone_heights`):
- leads are fig 36 scaled to 1.82 m;
- follows are fig 25 scaled to 1.68 m, wearing fig 36's head (`Wardrobe.dress` onto fig 25's own skeleton) and
  tinted 0.42 as before.

This covers the class (every dancer but the Follow, the instructor included, as `stage_clones` did) and all 57 crowd
couples. The class dancers' own meshes are hidden. No clone wrist is further than 0.04 cm off.

### By eye (`review/m4_crowd_roles.jpg`)

All nine 2015 mixed-role couples and 2025's W06a are seen close from two sides, everyone else hidden (the hall's
people too, after one stood in front of E11b's first view).
- No stretching anywhere. These are their own skeletons.
- Each pair's heights look natural: women leading at 1.68–1.78 m, men following at 1.65–1.70 m.
- The holds meet. W06a's woman leads a turn, her arm over the man.

### The M4 shot cameras

| camera | main couple hidden (mean / worst / frames over 10%) | crowd dancers in frame (mean / max) | nearest crowd dancer |
|---|---|---|---|
| S2.2 | 0% / 0% / 0 of 105 | 20.6 / 25 | 4.9 m |
| S6.3 | 0% / 0% / 0 of 81 | 26.3 / 29 | 5.8 m |
| S8.4 | 0% / 0% / 0 of 129 | 30.8 / 36 | 3.2 m |

No crowd dancer is in any shot camera's 1 m space at 1716. S2.2's and S8.4's paths still pass class dancers (the
shots' own staging).

### Looking ahead to part B (measured, not started)

**`crowd_layout.py` `window_check`** moves the crowd as part B will. Each couple runs on at its own whole-beat
offset over the 120 frames 1656–1775, the class as solved, every pair of dancers across couples checked with
vectorised capsules (3 s for the floor).
- 4 pairs come under 2 cm at some frame, involving 6 couples, 56 pair-frames in all.
- The worst is E03a–E03b, 19 cm through each other at 1673.
- Then C2–C3 at −3 cm and E07a–E07b at +1 cm.
- These are mostly the slots slid for near misses at the still's frame: a near miss at one frame turns into a
  collision a beat later.

### Commands, timings, memory

- `.venv/bin/python -I scripts/m4/crowd_layout.py --report`: 32 s, 0.11 GB. Two layouts, 20,000 swap tries,
  occlusion and the window check. It reproduces from the seeds.
- The renders, one Blender process per view: `OMP_NUM_THREADS=2 blender -b --factory-startup -t 4 --python blender/m4_crowd.py -- --view {2015 --cams wide_entrance,mezzanine_down,overhead,slot_mid --closeups | 2025 --cams wide_entrance --closeups | 2026 --cams wide_entrance | 2026c --cams wide_entrance}`.
- `.venv/bin/python -I scripts/m4/crowd_sheets.py`, then `scripts/manifest.sh`.

**Per 2015 process** (measured alone first): about 104–119 s and 5.1 GB peak.
- build 1.3 s;
- the solve 44 s;
- the crowd 19–22 s (114 dancers);
- the perimeter 11 s;
- renders 2.6–4.8 s each;
- 18 close-ups 11 s.

**All four in parallel:** 2025 75 s / 3.5 GB, 2026 55 s / 2.7 GB, 2026 clones 73 s / 3.7 GB. The lowest free
memory was 25.5 GB of 38 GB. The GPU was checked free first.

2026 was re-rendered too, for fig 46 at table S1.

### Outputs

- `review/m4_crowd.jpg`, `review/m4_crowd_years.jpg` and `review/m4_crowd_roles.jpg`: the same names, redone.
- `renders/m4/crowd/<view>/` (pngs, close-ups, `blender.json`, `joints.json`).
- `renders/m4/crowd/layout.json`: views with couples, patterns, visibility, density and repeats; `window`; occlusion.
- `renders/m4/crowd/cast_table.md`, below.
- `archive/m4/crowd_v4` (part A).

### For `ai_changes`

None: no generator ran.

### Deviations (for `decisions`)

1. **64 couples,** inside 55–65.
2. **Crew spaces kept empty in the layout,** not hidden per camera. `wide_entrance` gets a 2 m clear space, which
   drops two front-right slots.
3. **Women may lead on any lead rig they fit at a plausible height** (all but lead1), not only lead4.
4. **Women up to 7 uses, men up to 6** (decisions 45 accepted repeats with tints).
5. **Repeats are judged in a camera only where both copies are at least 80 px tall.**
6. **Slot positions jittered,** and near-miss slides of up to 0.52 m.

### Open questions (packed floor, A2)

32. **Near misses:** five at the still's frame (16.6–18.7 cm). Four come from sliding a slot toward a neighbour, and
    C2–C3 from the draw alone. Enough
    for "constantly redirecting", or should more couples be closer? Over a 4 s window those slides become the
    collisions above.
33. **S1.2's women leading men:** C0 is large but at the left edge of the frame (97% in it), and E04b and W06a are
    mid-floor. The front right is now clear for the camera's 2 m space. Is that right for S1.2, or move a women-led
    couple to the front centre-right?
34. **The camera repeat check** ignores copies under 80 px tall (beyond about 13 m in the wide). Is that the right
    line? At 0 px every far repeat would count, and the 10 women can't be spread that far.
35. **The clones' one build:** leads 1.82 m and follows 1.68 m. Right heights for S8's uncanny floor?

### Part B: how I'd do it

1. **Clearance on every frame of the 120.**
   - **The window:** S1.2's clip is at the song's start, and its crowd motion comes from chorus 1 by whole beats.
     The window check runs on exactly that mapping.
   - **The layout draws against the whole window,** not one frame. Each draw (source, offset, angle, turn) is
     scored by its minimum clearance over all 120 frames against the placed neighbours (vectorised: about 10 ms a
     draw, about 90 s for the floor).
   - **Near misses** are sought on the window minimum (5–20 cm at the closest frame) instead of at one frame.
   - **Where no draw clears:** first a slide along the slot axis, checked on the window. Then floorcraft, as the
     human describes it: for the beats where two couples would meet, one of them dances an in-place pattern (a
     sugar push or a left side pass from its own source at another offset), cut on whole beats. Last, the slot
     drops.
   - **Then the built bodies:** every frame of the scaled, retargeted skeletons is exported from Blender (`rig_kp`
     per frame), and the same check runs on them. Part B ships only with 0 pairs under 2 cm on every frame.
2. **Feet on the scaled bodies.**
   - **Plant the feet by construction:** the retarget gets a two-bone leg solve, as the arms have, from the hip to
     the copy's ankle every frame, with the toe taking the copy's foot rotation. Each planted foot then sits exactly
     where the solve put the copy's. With heights within −1.2/+2.2% of the rigs, the legs always reach.
   - **Steady the hips:** the hips' height is set once per couple from the rest ratio, not by a per-frame floor
     correction that could jitter.
   - **The check:** stance frames come from the copy's feet (the solve's contacts: foot under 3 cm and under
     0.1 m/s). On the retargeted foot over each stance, measure the horizontal drift (max − min) and the height
     against the floor. Flag drift over 1 cm, or float or sink over 1 cm, per dancer and foot, with a sheet of the
     worst.
   - **Cost:** per-frame posing for about 118 dancers × 120 frames, done in numpy rather than by depsgraph updates,
     a few minutes.

### The casting table (`renders/m4/crowd/cast_table.md`; height m, its ratio to the rig's, the scale, the dressing)

| floor | couple | roles | lead: fig (sex) on rig fig (sex): height m (over the rig's), scale, dressing | follow: the same | source @ frame |
|---|---|---|---|---|---|
| 2015 | W00a | MW | 28 (M) on 11 (F): 1.80 (1.000), ×1.018, retarget | 43 (F) on 27 (F): 1.65 (1.000), ×1.080, retarget | lead4+follow5 @ 1836 |
| 2015 | W00b | MW | 4 (M) on 24 (M): 1.81 (1.000), ×1.046, retarget | 23 (F) on 21 (F): 1.70 (1.000), ×0.906, retarget | lead0+follow1 @ 1696 |
| 2015 | W01a | MW | 2 (M) on 20 (M): 1.89 (1.000), ×0.958, retarget | 1 (F) on 9 (F): 1.67 (1.000), ×1.005, retarget | lead1+follow2 @ 1517 |
| 2015 | W01b | MW | 8 (M) on 16 (M): 1.68 (1.000), ×1.050, retarget | 33 (F) on 15 (F): 1.68 (1.000), ×0.852, retarget | lead5+follow6 @ 1836 |
| 2015 | W02a | MW | 30 (M) on 18 (M): 1.75 (1.000), ×1.009, retarget | 39 (F) on 37 (F): 1.61 (1.000), ×0.835, retarget | lead3+follow4 @ 1736 |
| 2015 | W02b | MW | 6 (M) on 20 (M): 1.89 (1.000), ×0.855, retarget | 45 (F) on 9 (F): 1.67 (1.000), ×0.895, retarget | lead1+follow2 @ 1736 |
| 2015 | W03a | MW | 42 (M) on 18 (M): 1.75 (1.000), ×1.001, retarget | 7 (F) on 37 (F): 1.61 (1.000), ×1.057, retarget | lead3+follow4 @ 1836 |
| 2015 | W03b | WW | 47 (F) on 11 (F): 1.78 (0.988), ×0.976, retarget | 5 (F) on 27 (F): 1.65 (1.000), ×0.880, retarget | lead4+follow5 @ 1636 |
| 2015 | W04a | MW | 10 (M) on 16 (M): 1.68 (1.000), ×1.000, lbs | 19 (F) on 15 (F): 1.68 (1.000), ×0.955, retarget | lead5+follow6 @ 1736 |
| 2015 | W04b | MW | 12 (M) on 20 (M): 1.89 (1.000), ×0.942, retarget | 43 (F) on 9 (F): 1.67 (1.000), ×1.092, retarget | lead1+follow2 @ 1676 |
| 2015 | W05a | MW | 0 (M) on 16 (M): 1.68 (1.000), ×0.998, retarget | 33 (F) on 15 (F): 1.68 (1.000), ×0.852, retarget | lead5+follow6 @ 1636 |
| 2015 | W05b | MW | 4 (M) on 18 (M): 1.75 (1.000), ×1.017, retarget | 1 (F) on 37 (F): 1.61 (1.000), ×0.972, retarget | lead3+follow4 @ 1796 |
| 2015 | W06a | WM | 23 (F) on 11 (F): 1.78 (0.988), ×0.948, retarget | 8 (M) on 27 (F): 1.65 (1.000), ×1.035, retarget | lead4+follow5 @ 1756 |
| 2015 | W06b | MW | 22 (M) on 24 (M): 1.81 (1.000), ×1.005, retarget | 39 (F) on 21 (F): 1.70 (1.000), ×0.879, retarget | lead0+follow1 @ 1736 |
| 2015 | W07a | MW | 28 (M) on 18 (M): 1.75 (1.000), ×0.992, retarget | 7 (F) on 37 (F): 1.61 (1.000), ×1.057, retarget | lead3+follow4 @ 1556 |
| 2015 | W08a | MW | 42 (M) on 32 (M): 1.72 (1.000), ×0.979, retarget | 45 (F) on 3 (F): 1.61 (1.000), ×0.866, retarget | lead6+follow0 @ 1716 |
| 2015 | W08b | MW | 6 (M) on 24 (M): 1.81 (1.000), ×0.818, retarget | 19 (F) on 21 (F): 1.70 (1.000), ×0.967, retarget | lead0+follow1 @ 1736 |
| 2015 | W09a | WW | 47 (F) on 11 (F): 1.78 (0.988), ×0.976, retarget | 1 (F) on 27 (F): 1.65 (1.000), ×1.000, lbs | lead4+follow5 @ 1556 |
| 2015 | W09b | MW | 30 (M) on 18 (M): 1.75 (1.000), ×1.009, retarget | 43 (F) on 37 (F): 1.61 (1.000), ×1.056, retarget | lead3+follow4 @ 1796 |
| 2015 | W10a | MW | 22 (M) on 18 (M): 1.75 (1.000), ×0.976, retarget | 5 (F) on 37 (F): 1.61 (1.000), ×0.861, retarget | lead3+follow4 @ 1796 |
| 2015 | W10b | MW | 2 (M) on 20 (M): 1.89 (1.000), ×0.958, retarget | 23 (F) on 9 (F): 1.67 (1.000), ×0.890, retarget | lead1+follow2 @ 1477 |
| 2015 | W11a | MW | 28 (M) on 11 (F): 1.80 (1.000), ×1.018, retarget | 39 (F) on 27 (F): 1.65 (1.000), ×0.854, retarget | lead4+follow5 @ 1616 |
| 2015 | W11b | MW | 0 (M) on 32 (M): 1.72 (1.000), ×1.023, retarget | 33 (F) on 3 (F): 1.61 (1.000), ×0.819, retarget | lead6+follow0 @ 1816 |
| 2015 | W12a | MW | 4 (M) on 18 (M): 1.75 (1.000), ×1.017, retarget | 7 (F) on 37 (F): 1.61 (1.000), ×1.057, retarget | lead3+follow4 @ 1836 |
| 2015 | W12b | MW | 40 (M) on 24 (M): 1.81 (1.000), ×1.004, retarget | 19 (F) on 21 (F): 1.70 (1.000), ×0.967, retarget | lead0+follow1 @ 1876 |
| 2015 | W13a | MW | 12 (M) on 24 (M): 1.81 (1.000), ×0.901, retarget | 47 (F) on 21 (F): 1.70 (1.000), ×0.932, retarget | lead0+follow1 @ 1816 |
| 2015 | W13b | MW | 10 (M) on 16 (M): 1.68 (1.000), ×1.000, lbs | 45 (F) on 15 (F): 1.68 (1.000), ×0.901, retarget | lead5+follow6 @ 1696 |
| 2015 | E01a | MW | 30 (M) on 18 (M): 1.75 (1.000), ×1.009, retarget | 7 (F) on 37 (F): 1.61 (1.000), ×1.057, retarget | lead3+follow4 @ 1756 |
| 2015 | E01b | MW | 22 (M) on 24 (M): 1.81 (1.000), ×1.005, retarget | 19 (F) on 21 (F): 1.70 (1.000), ×0.967, retarget | lead0+follow1 @ 1716 |
| 2015 | E02a | MW | 8 (M) on 32 (M): 1.72 (1.000), ×1.077, retarget | 1 (F) on 3 (F): 1.61 (1.000), ×0.972, retarget | lead6+follow0 @ 1816 |
| 2015 | E02b | MW | 12 (M) on 24 (M): 1.81 (1.000), ×0.901, retarget | 47 (F) on 21 (F): 1.70 (1.000), ×0.932, retarget | lead0+follow1 @ 1816 |
| 2015 | E03a | MW | 42 (M) on 32 (M): 1.72 (1.000), ×0.979, retarget | 33 (F) on 3 (F): 1.61 (1.000), ×0.819, retarget | lead6+follow0 @ 1896 |
| 2015 | E03b | MW | 2 (M) on 20 (M): 1.89 (1.000), ×0.958, retarget | 39 (F) on 9 (F): 1.67 (1.000), ×0.863, retarget | lead1+follow2 @ 1716 |
| 2015 | E04a | MW | 4 (M) on 32 (M): 1.72 (1.000), ×0.995, retarget | 43 (F) on 3 (F): 1.61 (1.000), ×1.057, retarget | lead6+follow0 @ 1756 |
| 2015 | E04b | WM | 45 (F) on 16 (M): 1.68 (1.000), ×0.898, retarget | 28 (M) on 15 (F): 1.68 (1.000), ×0.950, retarget | lead5+follow6 @ 1536 |
| 2015 | E05a | MW | 22 (M) on 18 (M): 1.75 (1.000), ×0.976, retarget | 7 (F) on 37 (F): 1.61 (1.000), ×1.057, retarget | lead3+follow4 @ 1576 |
| 2015 | E05b | MW | 6 (M) on 24 (M): 1.81 (1.000), ×0.818, retarget | 19 (F) on 21 (F): 1.70 (1.000), ×0.967, retarget | lead0+follow1 @ 1636 |
| 2015 | E06a | MM | 10 (M) on 16 (M): 1.68 (1.000), ×1.000, lbs | 0 (M) on 15 (F): 1.68 (1.000), ×1.001, retarget | lead5+follow6 @ 1836 |
| 2015 | E06b | MW | 30 (M) on 32 (M): 1.72 (1.000), ×0.988, retarget | 23 (F) on 3 (F): 1.61 (1.000), ×0.861, retarget | lead6+follow0 @ 1896 |
| 2015 | E07a | MW | 2 (M) on 20 (M): 1.89 (1.000), ×0.958, retarget | 1 (F) on 9 (F): 1.67 (1.000), ×1.005, retarget | lead1+follow2 @ 1756 |
| 2015 | E07b | MW | 40 (M) on 24 (M): 1.81 (1.000), ×1.004, retarget | 5 (F) on 21 (F): 1.70 (1.000), ×0.907, retarget | lead0+follow1 @ 1696 |
| 2015 | E08a | MW | 12 (M) on 24 (M): 1.81 (1.000), ×0.901, retarget | 47 (F) on 21 (F): 1.70 (1.000), ×0.932, retarget | lead0+follow1 @ 1876 |
| 2015 | E08b | MM | 4 (M) on 18 (M): 1.75 (1.000), ×1.017, retarget | 8 (M) on 37 (F): 1.65 (1.022), ×1.035, retarget | lead3+follow4 @ 1536 |
| 2015 | E09a | MW | 22 (M) on 11 (F): 1.80 (1.000), ×1.002, retarget | 39 (F) on 27 (F): 1.65 (1.000), ×0.854, retarget | lead4+follow5 @ 1796 |
| 2015 | E09b | MW | 42 (M) on 18 (M): 1.75 (1.000), ×1.001, retarget | 43 (F) on 37 (F): 1.61 (1.000), ×1.056, retarget | lead3+follow4 @ 1556 |
| 2015 | E10a | MW | 0 (M) on 16 (M): 1.68 (1.000), ×0.998, retarget | 23 (F) on 15 (F): 1.68 (1.000), ×0.895, retarget | lead5+follow6 @ 1756 |
| 2015 | E10b | MW | 6 (M) on 24 (M): 1.81 (1.000), ×0.818, retarget | 45 (F) on 21 (F): 1.70 (1.000), ×0.912, retarget | lead0+follow1 @ 1696 |
| 2015 | E11a | MW | 28 (M) on 18 (M): 1.75 (1.000), ×0.992, retarget | 33 (F) on 37 (F): 1.61 (1.000), ×0.818, retarget | lead3+follow4 @ 1816 |
| 2015 | E11b | MM | 40 (M) on 11 (F): 1.80 (1.000), ×1.001, retarget | 10 (M) on 27 (F): 1.65 (1.000), ×0.992, retarget | lead4+follow5 @ 1556 |
| 2015 | E12a | MW | 4 (M) on 18 (M): 1.75 (1.000), ×1.017, retarget | 7 (F) on 37 (F): 1.61 (1.000), ×1.057, retarget | lead3+follow4 @ 1796 |
| 2015 | E12b | MW | 8 (M) on 32 (M): 1.72 (1.000), ×1.077, retarget | 1 (F) on 3 (F): 1.61 (1.000), ×0.972, retarget | lead6+follow0 @ 1716 |
| 2015 | E13a | MW | 30 (M) on 18 (M): 1.75 (1.000), ×1.009, retarget | 39 (F) on 37 (F): 1.61 (1.000), ×0.835, retarget | lead3+follow4 @ 1656 |
| 2015 | E13b | MW | 2 (M) on 20 (M): 1.89 (1.000), ×0.958, retarget | 47 (F) on 9 (F): 1.67 (1.000), ×0.915, retarget | lead1+follow2 @ 1896 |
| 2015 | C0 | WM | 23 (F) on 11 (F): 1.78 (0.988), ×0.948, retarget | 0 (M) on 27 (F): 1.65 (1.000), ×0.983, retarget | lead4+follow5 @ 1536 |
| 2015 | C1 | MW | 40 (M) on 24 (M): 1.81 (1.000), ×1.004, retarget | 45 (F) on 21 (F): 1.70 (1.000), ×0.912, retarget | lead0+follow1 @ 1716 |
| 2015 | C2 | MW | 42 (M) on 18 (M): 1.75 (1.000), ×1.001, retarget | 43 (F) on 37 (F): 1.61 (1.000), ×1.056, retarget | lead3+follow4 @ 1517 |
| 2015 | C3 | WW | 5 (F) on 11 (F): 1.78 (0.988), ×0.949, retarget | 1 (F) on 27 (F): 1.65 (1.000), ×1.000, lbs | lead4+follow5 @ 1576 |
| 2025 | W06a | WM | 19 (F) on 24 (M): 1.78 (0.985), ×1.012, retarget | 0 (M) on 21 (F): 1.70 (1.000), ×1.013, retarget | lead0+follow1 @ 1796 |
| 2025 | W09a | MW | 42 (M) on 18 (M): 1.75 (1.000), ×1.001, retarget | 43 (F) on 37 (F): 1.61 (1.000), ×1.056, retarget | lead3+follow4 @ 1896 |
| 2025 | E07a | MW | 2 (M) on 20 (M): 1.89 (1.000), ×0.958, retarget | 1 (F) on 9 (F): 1.67 (1.000), ×1.005, retarget | lead1+follow2 @ 1736 |

## Packed floor, part B (decisions 46: S1.2's packed floor through route (b))

A 4 s S1.2 take of the 2015 packed floor, from `wide_entrance`, the crowd moving. Blender builds and checks the floor;
route (b) makes it photographic.

### The window

- **The clip:** S1.2 starts on beat 8 (bar 3.1, song frame 164). The take is 121 frames (8 × 15 + 1 for LTX), song
  frames 164–284; the edit trims it to the shot's 79.
- **The motion:** chorus 1 from beat 85 (bar 22.2, frame 1696) plays on it, 77 whole beats on: frames 1696–1816 at
  the span's own rate. The two beat grids drift by 1.7 frames over 6 beats.
- **Why that window:** the main couple's tuck turn (1736–1764) falls inside it. The main couple is the Follow and
  Lead 2 in lane 2.
- **The crowd's lag:** each couple's whole-beat lag at the window's start is held as a constant number of frames
  (`d_frames`, −219 to +80). Each copy therefore plays its source's motion frame for frame; `shift_frame` per frame
  would have stepped a frame at beat boundaries.
- **Everything is numbered by chorus frame** (the class's keys). Song frame = frame − 1696 + 164.

### The floor for the take (`scripts/m4/crowd_layout.py --take` → `renders/m4/crowd/take/layout.json`)

The A2 slots and rules, with every draw scored over all 121 frames (`layout_take`):
- **Rules at every frame:** each couple stays on the floor and off the instructor's patch.
- **Crew space:** only `wide_entrance`'s own 2 m clear space applies (decisions 46: crew spaces per shot).
- **Clearance:** at least 2 cm from everyone (the class as solved, the couples placed) at every frame. This is a
  vectorised capsule test, `win_clear`.
- **Near misses:** about a quarter of the slots seek one on the window's minimum.
- **Where nothing clears:** the best draw slides along its axis, else the slot drops. No slide was needed and no
  splice was used.
- **The main couple:** no crowd couple may hide more than 10% of the main couple's silhouette from the camera at
  any 4th frame (the hand check has to see her). The worst single couple hides 0.4%.

**Result:**
- 64 couples: the class 7, west 28, east 26, ends 3. That is 5.47 m² each, nearest neighbour median 1.67 m, minimum
  1.51 m.
- Dropped: E00a and E00b (the camera's clear space), and C2 (nothing cleared every frame).
- 24 of 57 turned. Sources: lead1+follow2, lead3+follow4 and lead5+follow6 ×13 each, lead4+follow5 ×9,
  lead0+follow1 ×7, lead6+follow0 ×2.
- **Roles:** 9 of 57 social couples aren't a man leading a woman; with the class's fig 11, 10 of 64.
  - Women leading men: C0 (98% seen in `wide_entrance`, 4.2 m, front left) and E02b (97/89/79% at first, middle and
    last frames, 4.1 m, front right), plus W05a.
  - Women leading women: C3, W02b, W09a. Men leading men: E06b, E08a, E11b.
- **Repeats:** none closer than 15% of the frame's width in any camera where both copies are big enough to tell.
  Nearest on the floor 5.9 m.

### Blender (`blender/m4_crowd_take.py --render`)

**Every frame, each person is retargeted from the copy:**
- rotations from rest;
- the hips scaled by the rest hips, the foot offset fixed once per dancer at the first frame;
- two-bone solves bring each wrist to the copy's wrist, and each foot's ball to the copy's ball (raised or lowered
  by the two balls' rest heights), the foot at the copy's angle.

The solved poses are keyed. The 5 transfer-dressed dancers ride the copied rig.

**Two fixes found on the way:**
- **Blender's `PoseBone.matrix` setter drifts a scaled bone's scale frame on frame.** The arms' static lengthening
  collapsed to 1e-5 by frame 1740. Each bone's own pose scale is now held through every set.
- **Ankle targets lifted a longer foot's ball by up to 1.5 cm as the heel came up.** The ball is now the anchor.

**Checks on the keyed bodies, every frame** (`renders/m4/crowd/take/checks.json`, `joints.npz`: 129 bodies × 121
frames):
- **Clearance:** 0 pairs across couples under 2 cm on any frame. 7 near misses, 11.1–13.7 cm (class follow6 to
  E09a's follow at 1713; W07a/b at 1771; E02a/b at 1772; W10a/b; W06a/b; W12a/b; W05a/b). Everyone else is 26 cm or
  more apart.
- **Feet:** 910 stances (the copy's ball under 3 cm over its rest height and slower than 0.1 m/s). Nothing flagged.
  The retarget adds 0.00 cm of slide, and the ball is never more than 0.01 cm off the copy's height over rest. The
  copies' own feet creep over 1 cm in 51 stances (up to 3.9 cm, pivots on the ball): the solve's, not the
  retarget's.
- **Targets:** wrists 0.00 cm, ankles at most 0.49 cm (p99 0.00).
- **Limb jumps** (dance_audit's limb_jump), retargeted bodies against the copies they're posed from:

| joint | over 6 cm, retargeted | over 6 cm, copies | max, retargeted | max, copies |
|---|---|---|---|---|
| elbow | 0 | 0 | 4.2 cm | 4.1 cm |
| wrist | 0 | 0 | 2.3 cm | 2.3 cm |
| knee | 64 | 68 | 9.1 cm | 9.0 cm |
| ankle | 249 | 246 | 15.2 cm | 15.2 cm |

  The retarget adds no jumps. The knee and ankle counts are the choreography's own steps (M3's standing numbers:
  ankle in a step 476 over 6 cm on the class).

**Renders:**
- depth 128 s, with far 32 m (the hall is about 30 m long);
- final 635 s (121 frames, 64 samples, motion blur, focus on her head);
- keyframe masks 20 s.
- In all 907 s, peak 7.3 GB, lowest available 28.2 GB, VRAM 4.3 GB.
- The masks put C0, E02b and W02b in the mixed-role group.

### Route (b) (`scripts/m4/crowd_take.py`)

- **The settings:** the 2015 dial setting S2.2 used (guide 1.0, first and last frames 1.0, no attention mask), the
  union-control IC-LoRA on the depth guide.
- **The keyframes:** FLUX.2 [dev] at denoise 0.6 with the Follow's reference and face, the turn's keys as T3.
  - Front: index 48, frame 1744, her facing −16° to the camera. It is the Blender frame in the main couple's region
    over the restyle, at strength 0.6. A whole raw frame would have pulled all 128 dancers back toward the render.
  - Back: index 56, frame 1752, −129°, restyled, at 0.8.
- **The keyframes' denoise map:**
  - 1 on the room;
  - 0.6 on every body (rasterised from the built joints);
  - 0.5 on the mixed-role couples at least 100 px tall (C0, E02b, W02b);
  - 0.35 on the main couple.

**Keys v1, rejected** (`archive/m4/crowd_take_keys_v1`). Only the mixed and main couples were protected (0.55), and
the prompt carried the partner line. FLUX redrew the crowd's layout: smaller people in new places. It also put the
prompt's Follow and her grey-suited Lead 2 on the nearest couple. The v2 map and prompt keep everyone where they
stand: her place is named, and the partner line is dropped.

**Attempt 1 (seed 41):** keys first, front (composite), back, last; LTX 54 s.

**Attempt 2 (seed 42, `m4_crowd` now [41, 42]):**
- a fifth key, "hold", at index 88 (1784, restyled, 0.8), where attempt 1 drew a blob into the nearest couple's hold;
- "Every couple's joined hands are plain bare hands." in the video prompt;
- new keys at seed 42; LTX 54 s.

**ComfyUI:** started after the Ration Your RAM check (no render running, 34 GB available, GPU 291 MiB, no other
ComfyUI). FLUX was freed before LTX each time. Lowest available RAM 26.4 GB, VRAM peak 31.8 GB, swap unchanged, the
guard never tripped. Stopped afterwards: 34 GB available, GPU 291 MiB.

Prompts, seeds, maps and keys are verbatim in `log/prompts/m4_look.md` (S1.2c entries).

### What the takes show (`review/m4_crowd_take.jpg`, `renders/m4/review/S1.2_crowd.mp4`; attempt 1's as `*_s41`)

Both takes are coherent. The camera holds, the crowd moves as the guide does, nobody appears or vanishes in the
sampled frames, and faces near the camera hold.

**Problems in both:**

1. **Objects in joined hands.**
   - The class couple in lane 1 (the bald lead1 and follow2, mid-floor centre-left, about 150 px tall) gets a
     patterned sash or ribbon between their joined hands at 1712–1729, in both takes.
   - The nearest centre couple, at the front: attempt 1 has a lace-patterned blob in the hold at 1768–1780,
     prominent. Attempt 2 has a small lace patch at 1770–1776 and a dark rectangle like a clutch at 1780–1784.
   - The blobs carry the women's lace-sleeve texture, and come where fast arms meet. In the depth guide those hands
     are faint: at 5–15 m the mist encoding puts bodies, hands and floor within a few grey levels.
2. **Her facing before the turn** (attempt 2, 1716–1729). The take shows her face toward the camera where the rig
   has her side-on, turning away (about 116°). The check flags it and the control agrees with the rig, so it's real.
3. **FLUX's room.** Both seeds drop the projection screen and the arch's bulb ring, and redraw the frieze as a
   figurative relief. Seed 42 also brightens the ceiling and turns a sconce into a round medallion. The clock holds
   at 9:00.
4. **The striped suit** reads as many near-black pinstripes. The outfit tints don't survive the restyle at this
   size: monotone rather than a uniform.

### The hand and facing check (`scripts/m4/hand_check.py`; `renders/m4/crowd/take/handcheck_<take>.json` and `.jpg`)

**Size and occlusion:**
- She is about 85 px tall.
- 37% of her is hidden on average, 81% at worst (1764–1788). Almost all of it is the class's lane-1 couple: lead1
  hides up to 69%, follow2 up to 75%. From 1782 she stands right behind lead1.
- The crowd hides at most 2.5%.

**The control:** the same check on the Blender render itself (`final.mp4`, the rig's own picture) agrees on her
facing only 37%, her face 0%, his hands 59%. The estimator can't certify this shot. RTMW's median confidence on her is
hands 2.6–2.8 and facing 4.1–4.2 (its SimCC scores run about 1–8).

| check | attempt 1 (s41) | attempt 2 (s42) | the Blender control |
|---|---|---|---|
| her hands | 60% | 90% | 90% |
| her facing | 34% | 20% | 37% |
| her face | 0% | 12% | 0% |
| his hands | 79% | 100% | 59% |
| his facing | 80% | 68% | 83% |

**Take-only runs** (the take wrong where the control is right), checked by eye on the crops:
- **Attempt 1:** her hands 1783–1784 and 1795–1802; her facing 1784–1811; his facing 1737–1739, 1803–1808 and
  1815–1816. All but his 1737–1739 fall where she is 50–81% hidden behind lead1 and follow2, and the estimator
  reads them as her. Estimator errors. His 1737–1739 is 3 frames, under the check's 4-frame run.
- **Attempt 2:** her facing 1716–1729 is real (problem 2). Her runs after 1784 are estimator errors, as in
  attempt 1. His facing run (1782–1810 in the check's summary) is the same occlusion. His other take-only frames
  (1696–1703, 1733, 1813–1814) are 1–3 frame runs.

### Mixed roles (`review/m4_crowd_take_roles.jpg`, and `_s41`)

Only C0 and E02b, the two women leading men at the front, are big enough to read (at least 110 px). In both takes,
at all six frames, both of their people keep the Blender figures' hair, build and clothes:
- C0: fig 19 leading fig 8, the young man in the black suit and tie;
- E02b: fig 5 leading fig 30.

The leading follows the rig's motion, which the guide keeps. No sex change was seen. The other seven mixed-role
couples are under 110 px or mostly hidden, unreadable either way.

### The verdict

Two attempts, both failed:
- **Hands:** objects in joined hands in the 2015 crowd, in the foreground and mid-floor.
- **Her facing:** attempt 2 flips her toward the camera before the turn (a real take-only run).

Attempt 1 has the worse foreground blob; attempt 2 the worse facing. Neither is sent.

### For `ai_changes`

- **FLUX.2, the take's keyframes:**
  - v1 (only the mixed and main couples protected) redrew the crowd's layout and put the prompt's Follow and Lead 2
    on the nearest couple. v2's per-body map kept everyone.
  - Both seeds removed the projection screen and the arch's bulbs, redrew the frieze as a figurative relief, and
    darkened the outfits' tints toward black.
  - Seed 42 turned a frieze sconce into a round medallion.
- **LTX-2.3:**
  - drew patterned objects (lace, sash, a clutch) into joined hands, in both takes;
  - attempt 2 turned her to face the camera at 1716–1729, before the turn.

### Commands, timings, memory

- `.venv/bin/python -I scripts/m4/crowd_layout.py --take`: 44 s.
- `OMP_NUM_THREADS=2 blender -b --factory-startup -t 4 --python blender/m4_crowd_take.py -- --render`: 907 s,
  7.3 GB.
- `.venv/bin/python -I scripts/m4/crowd_take.py prep`, then:
  - `scripts/m4/comfy_up.sh crowd`;
  - `crowd_take.py keys [--seed 42]` (4–5 keys, 52–62 s each);
  - `crowd_take.py b [--seed 42]` (54 s);
  - `scripts/m4/comfy_down.sh`.
- `crowd_take.py check --seed N` (16 s), `crowd_take.py review --seed N`, then `scripts/manifest.sh`.

### Open questions (part B)

36. **Hands in a wide.** Which fix next?
    - (a) A depth guide fitted to the crowd (near 3 m, far 18 m: the hands and arms out of the grey);
    - (b) the joined hands at 0.4 in the keyframes' map (as staged.dmap) and a key every 24 frames;
    - (c) a pose guide on the hands only.
    I'd try (a) with (b)'s key spacing first.
37. **Her facing before the turn:** a fourth turn key at index 24 (frame 1720), Blender in her region at 0.6, as the
    front key. Agreed?
38. **The hand check can't certify S1.2:** she is about 85 px and stands behind the class's lane-1 couple (37% hidden
    on average, 81% at worst). Its control fails on the rig's own picture. Accept a by-eye check of the main couple
    for this wide (the crops sheet), or move the take's window to one where lane 1 isn't in front of her? The turn
    pins the window to chorus 1 bars 22–23.
39. **FLUX's room changes** (no screen, no arch bulbs): lower the map on the room's landmarks (0.7) so the set
    survives, or let the restyle have the room?
40. **The tints:** they don't survive at this size. Vary the outfits' value (lighter and darker), not only the hue?

## Packed floor, part B2 (decisions 47: hands, her facing, the room, the outfits)

Two more attempts on the same window and floor. The Blender floor and its checks are unchanged: 0 pairs under 2 cm
on any frame, 7 near misses (11–14 cm), feet and limbs as in part B. Both attempts failed on objects in joined hands.
I stopped there.

### What changed

**1. Blender, re-rendered without moving anything** (`blender/m4_crowd_take.py --render`: 946 s, peak 7.3 GB, lowest
available 28.4 GB).
- **Outfits:** lightness turned as well as hue (`crowd.outfit_values`, the Hue/Saturation node's Value, a 7-long cycle
  against the 12 hues; `m4_crowd.tinted_hv`). The crowd now has whites, greys and lighter pinstripes; the
  near-black monotone is gone.
- **Final:** all 121 frames re-rendered (637 s). It is the keyframes' source, so the outfits needed it, and it fits
  inside the window.
- **Masks** for the new keys, and the hall's landmarks as a group (`crowd.take.room_objects`: the arch with its
  bulbs, the screen and frame, the frieze with its sconces, the wall clock, the string lights, the wall sconces, the
  chandelier), with the dancers in front as holdouts.
- **The depth guide:**
  - The asked-for 3–18 m ramp (`archive/m4/crowd_take_depth_v2`) blacked out the floor beyond 18 m (about 20
    couples and the instructor) and the arch and screen. It was never used.
  - Used instead, `depth_setup_knee`: steep from 3 m (1.0) to 16 m (0.25), as steep as the 3–18 m ramp through the
    crowd (0.058 a metre in linear values, 1.7–1.9 times v1's), then shallow to 0.03 at 32 m.
  - Depth-only render: 256 s, 6.9 GB.

**2. The keyframes' denoise map** (`crowd.take.dmap`; the lowest value wins):

| region | value |
|---|---|
| the room outside the landmarks | 1 (attempt 1), 0.8 (attempt 2) |
| the landmarks | 0.6 |
| every body | 0.6 |
| the mixed-role couples at least 100 px tall | 0.5 |
| the main couple | 0.35 |
| every couple's joined hands | 0.4 (attempt 1), 0.3 (attempt 2) |

- **Joined hands:** hand centres (each wrist carried 8 cm on along its forearm) within 12 cm of a partner's, from
  the exported skeletons; about 75 holds a key. Joining on wrists found only 4–10 a key.
- **Rooms after the render:** a key added after the render takes the nearest rendered key's room mask (the camera
  is still).

**3. Keys:**
- Attempt 1: every 24 frames plus 1752: 0, 24 (1720, Blender in her region, 0.6), 48 (1744, the same, 0.6), 56
  (1752, restyled, 0.8), 72, 96 (0.8), 120.
- Attempt 2: every 16 frames plus 1720: 0, 16, 24, 32, 48, 56, 64, 80, 96, 112, 120. The Blender frame is in her
  region in every key; 24 and 48 at 0.6, the rest at 0.8.

**4. Prompts:**
- **LTX negative:** "objects in hands, ribbon in hands, fabric in hands, bag, purse, clutch, lace, scarf, sash,
  fan" appended and logged with each take. It is inert: at the distilled model's CFG 1, ComfyUI skips the
  unconditional pass (`comfy/samplers.py` `sampling_function`, `disable_cfg1_optimization`).
- **Attempt 2's video prompt** drops the line naming her and her turn.

**5. Seeds:** `m4_crowd` [41, 42, 43, 44]; attempt 1 is 43, attempt 2 is 44.

### Attempt 1 (seed 43, `b_s43`)

- **Keys** 52–59 s each; LTX 62 s.
- **Room: holds.** The arch and its bulb ring, the screen, the frieze, the clock at 9:00 and the string lights all
  match the Blender frame at 1696, 1756 and 1816 (`takecheck_s43_room.jpg`).
- **Mixed roles hold.** C0 (fig 19 leading fig 8) and E02b (fig 5 leading fig 30) keep their people at six frames
  (`m4_crowd_take_roles_s43.jpg`).
- **Fails, hands:** E02a's raised two-hand hold at 1708–1724 (the right foreground, 210 px) turns into a red and
  white lace patch, which spreads onto the face of the woman behind at 1716–1724. The keys there are clean; LTX
  draws it between them.
- **Fails, her facing:** at 1706–1728 she is drawn facing the camera, where the rig and all the keys (1696 and the
  1720 key) have her side-on, turning away.

### Attempt 2 (seed 44, `b_s44`)

- **Keys** 11 × 52–60 s; LTX 76 s.
- **Her facing: right by eye.** 1700–1728 side-on and turning away, as the rig; 1744 toward the camera; 1752 away
  (`takecheck_s44_her.jpg`, and the head crops).
- **Room: holds**, as attempt 1. **Mixed roles hold** (`m4_crowd_take_roles_s44.jpg`).
- **Nothing merges, appears or vanishes** on the evenly spaced sheet (`m4_crowd_take_s44.jpg`). The floor is the
  Blender floor, photographic.
- **Fails, hands:**
  - E02a's raised hold at 1700–1720: the same red lace patch.
  - W02a's joined hands at 1699–1711: a pink lace blob in the hold.
  - W02a at 1755–1767: a blob where the hands pass a face.
  - Floral-textured patches behind E04b at 1736–1748.
  - Sheets: `takecheck_s44_hands.jpg`, `_strips.jpg`.
  - The lace comes where hands move fast at 4–7 m, every seed. The keys never carry it.

### The hand and facing check, on the take and on its control

The control is the same check on the Blender render itself, `final.mp4`. The estimator can't read her (about 85 px,
37% hidden on average). By decisions 47, the check by eye above decides; these are its numbers.

| check | s43 | s44 | control |
|---|---|---|---|
| her hands | 97% | 52% | 85% |
| her facing | 9% | 18% | 42% |
| her face | 0% | 0% | 0% |
| his hands | 62% | 96% | 54% |
| his facing | 91% | 94% | 85% |

Median confidence on her: hands 2.7–3.0, facing 4.0–4.5. The take-only runs and the crops are in
`handcheck_S1.2c_b_s4{3,4}.json` and `.jpg`.
- In s43 the facing flags at 1701–1728 are real, as seen by eye.
- In s44 they're estimator errors, as are both takes' flags from 1783 on, where she is behind lead1 (by eye).

### New tools

- **`crowd_take.py takecheck`:** every couple's joined hands where a dancer is at least 100 px tall, all 121
  frames (2,529 hand-frames, 18 couples). Each is scored by the take crop's fine texture and colour over the Blender
  crop's. Outputs:
  - the worst 36, Blender | take;
  - strips of the 8 worst couples through the clip;
  - the landmarks at three frames;
  - her region every 8th frame with the rig's facing.
- **`crowd_take.py check`:** the hand check on the take and its control, frame by frame, with the take-only runs
  cropped.
- **hand_check** has the S1.2c_b_s43 and s44 entries.

### ComfyUI

- Up after the check: GPU 291 MiB, 35 GB available, no other process.
- Lowest available RAM 27.4 GB, VRAM peak 31.9 GB, swap unchanged, the guard never tripped.
- Stopped: 35 GB available, GPU 291 MiB.

### For `ai_changes`

- **LTX-2.3, both seeds:** drew lace-patterned patches into fast-moving joined hands at 4–7 m (E02a, W02a, around
  E04b), once onto a face. With keys every 16 frames and the hands at 0.3 in the keys, they come between keys.
- **LTX-2.3, seed 43:** turned her to face the camera before the turn, against every key. Seed 44, with her line
  dropped from the prompt and her Blender region in every key, didn't.
- **FLUX.2:** with the landmarks at 0.6, the room held: no change to the arch, screen, frieze, clock or lights. The
  people's lighter outfits survived.

### Outputs

- **Takes:** `renders/m4/crowd/take/b_s43.mp4` and `b_s44.mp4`.
- **Checks:** `takecheck_s4{3,4}_{hands,strips,room,her}.jpg`, `handcheck_S1.2c_b_s4{3,4}.json`/`.jpg`.
- **Sheets:** `m4_crowd_take_s4{3,4}.jpg` and `m4_crowd_take_roles_s4{3,4}.jpg`, kept under
  `renders/m4/crowd/take/`, not `review/`, since neither passed.
- **Review videos:** `renders/m4/review/S1.2_crowd_s43.mp4` and `S1.2_crowd_s44.mp4`. `S1.2_crowd.mp4` was
  rebuilt from part B's own frames after being overwritten.
- **Blender outputs:** `final/`, `guides/depth/` (knee), `masks/`. Part B's are kept as `final_v1/`,
  `guides/depth_v1/` and `masks_v1/`.
- **Keys:** `assets/gen/m4/crowd_take/S1.2c_*_s4{3,4}.png`.

### Deviations (for `decisions`)

1. **The depth guide** is two-slope (3–16 m steep, 16–32 m shallow), not 3–18 m. The 3–18 m ramp blacked out the
   far third of the floor and the landmarks.
2. **Attempt 2's keys every 16 frames** (decisions 47: 24). Attempt 1's lace came between keys 24 frames apart.
3. **Her Blender region in every key**, not only the turn keys; her line dropped from the video prompt.
4. **The pose guide on the hands** (decisions 47's fallback) wasn't tried. An arms-only skeleton beside the depth
   guide in one IC-LoRA pass has no precedent here, and S8.4's pose guide flipped a dancer. I used attempt 2 on
   denser keys instead.

### Open questions (part B2)

41. **The lace in moving holds** survived the depth range, the denser keys and the hands at 0.3: it is LTX's,
    between keys. Next:
    - (a) the pose guide on the hands, as decisions 47 has it;
    - (b) a canny edge guide from the Blender frame (the union IC-LoRA takes canny) in place of depth;
    - (c) keys every 8 frames;
    - (d) the two-stage workflow with the spatial upscaler (we run single-stage at 1280×704, so 4–7 m hands are
      about 10 px).
    I'd try (b), then (d).
42. **Take s44 passes everything but the hands.** Fix only the hands (a pass on the hold regions, e.g. the Blender
    hands composited and blended back in, frame by frame), or regenerate the whole take?
43. **The hand check** is unusable at this size (its control fails too). Leave S1.2 to the check by eye, as now?

## Packed floor, part B3 (decisions 48: edges, then a higher resolution, for the hands)

Two attempts, both on b_s44's own keyframes (seed 44: the same eleven keys, her region and spacing, the room
protection, the outfits), so only the guide and the pipeline change. Neither take's hands pass. **The best take is
b_s46** (canny guide, two stages), and its worst holds are on `review/m4_crowd_take_holds.jpg`.

### Attempt 1: the canny guide (seed 45, `b_s45`)

**The guide** (`crowd_take.py canny`; `guides/canny/`, `canny.mp4`; config `crowd.take.canny`). White edges on
black, 7.5–8.0% edge pixels, from two sources:
- the depth guide's edges (Gaussian σ 1.0, Canny 6/18): the figures', arms' and hands' silhouettes against what's
  behind them;
- the final frame's edges, after CLAHE (clip 2.5, 8 tiles) and a σ 2.0 blur (Canny 45/110). Plain Canny at 100/200
  on the dark final frame found almost nothing on the figures; the blur keeps the pinstripes and floorboards out.

Arms, hands and bodies come out in clean outlines. The guide frames were checked before generating; a strip,
Blender beside its guide, is `renders/m4/crowd/take/canny_strip.jpg`.

**Used in place of depth, not beside it.** The union IC-LoRA takes one control video a pass (trained one control at
a time; two guides in one pass is untried here), and this guide carries the depth guide's silhouettes as its own
edges.

**Results:**
- LTX 74 s.
- **Hands:** better in places. W02a's hold at 1703 is clean, and E02a's raised hold loses its pink lace. But E02a
  at 1718–1724 becomes a grey patterned smudge, W02a at 1761 a bright ring-shaped blob at the hands before a face,
  and E04b still carries patterned texture. Fails.
- **Her facing** by eye: right (side-on and away before the turn).
- **Room:** holds.
- The outlines read a little harder, more CG, than the depth takes.

### Attempt 2: two stages, canny (seed 46, `b_s46`)

**The graph** (`crowd_take.py` `ltx_graph_2stage`; config `crowd.take.two_stage`), Lightricks'
LTX-2.3_T2V_I2V_Two_Stage_Distilled example's chain rebuilt:
- **Stage 1** at half size: first frame in place, the canny guide, the eleven keys, our KSampler with 8 steps.
- **Then:** the guides cropped, and the latent doubled by `ltx-2.3-spatial-upscaler-x2-1.1` (`LTXVLatentUpsampler`).
- **Stage 2** at full size: the first frame, the guide and the keys added again, refined from sigma 0.85
  (`SamplerCustomAdvanced`, `CFGGuider` 1, `euler`, ManualSigmas "0.85, 0.7250, 0.4219, 0.0").
- **The canvas is 1280×768,** every input reflected out 32 rows top and bottom, and the output cropped back to
  1280×704. The union IC-LoRA's `reference_downscale_factor` is 2, so the half-size latent must be even, and 352
  rows make 11.

LTX took 42 s (faster than single-stage).

**Hands:** the best of the six takes, still failing:
- **Clean now:** W02a at 1703, E01a at 1803 and E04a at 1727–1735; no lace pattern anywhere.
- **E02a's raised hold at 1712–1722:** a pink, fingerless smear.
- **W02a at 1755–1763:** a pink blob where the hand crosses the face.
- **E03a at 1789–1805:** a pale arm-and-hand smear.
- **E04b at 1740:** a dark smudge.
- In motion (`holds_s46_vs_s44.mp4`) the smears are shorter and softer than b_s44's but visible.

**The rest passes:**
- **Her facing** by eye: side-on and away at 1704–1728, arm up through the turn (`herhead`).
- **Room:** the arch and its bulbs, the screen, the frieze, the clock at 9:00 and the string lights hold
  (`takecheck_s46_room.jpg`).
- **Mixed roles:** C0 and E02b keep their people at six frames (`m4_crowd_take_roles_s46.jpg`).
- **Nobody merges, appears or vanishes** (`m4_crowd_take_s46.jpg`).

### takecheck's worst score per couple

Each take against b_s44 (the score is fine texture and colour over Blender's; pinstriped torsos across a hold also
score high, so the by-eye crops decide).

| couple | s46 | s45 | s44 |
|---|---|---|---|
| E04b | 2.40 | 2.32 | 2.42 |
| C0 | 1.44 | 2.20 | 2.35 |
| E02a | 1.44 | 1.73 | 1.61 |
| W03a | 1.56 | 0.90 | 1.17 |
| E03a | 1.02 | 0.91 | 0.78 |
| class:lead0 | 1.02 | 0.71 | 0.88 |
| E04a | 0.79 | 0.86 | 0.99 |
| E01a | 0.41 | 0.84 | 0.99 |
| E05b | 0.86 | 1.11 | 0.90 |
| W03b | 0.68 | 0.91 | 0.89 |
| W02a | 0.56 | 0.69 | 0.81 |
| W04b | 0.74 | 0.23 | 0.50 |
| W04a | 0.55 | 0.58 | 0.72 |
| E03b | 0.45 | 0.96 | 0.59 |
| E02b | 0.33 | 0.80 | 0.59 |
| E01b | 0.53 | 0.54 | 0.25 |
| class:lead1 | 0.41 | 1.09 | 0.32 |
| E05a | −0.10 | 0.76 | −0.24 |

Full tables: `compare_s4{5,6}_vs_s44.md`.

### hand_check, take against the Blender control

By decisions 47 the by-eye check decides for her in this wide; these are its numbers.

| check | s44 | s45 | s46 | control |
|---|---|---|---|---|
| her hands | 52% | 64% | 51% | 85% |
| her facing | 18% | 32% | 27% | 42% |
| his hands | 96% | 100% | 74% | 54% |
| his facing | 94% | 73% | 88% | 85% |

Her face 0% everywhere. Median confidence on her: hands about 2.5, facing about 4.2.

### ComfyUI

- Up after the check: GPU 291 MiB, 35 GB available, no other process.
- Lowest available RAM 26.0 GB, VRAM peak 31.8 GB, the guard never tripped.
- Stopped: 34 GB available, GPU 291 MiB.

### For `ai_changes`

- **LTX-2.3 with the canny guide:** the lace patterns in fast holds turned into plainer smudges (grey, a ring-shaped
  highlight). The figures read harder-edged.
- **LTX-2.3 in two stages:** no lace patterns. The fast holds become pink fingerless smears (E02a, W02a over a
  face, E03a), fewer and shorter than single-stage.
- Neither changed the room, her facing or the mixed roles.

### Outputs

- **Takes:** `renders/m4/crowd/take/b_s45.mp4` and `b_s46.mp4`.
- **The guide:** `guides/canny/`, `canny.mp4`; the two-stage canvas inputs in `pad/` (36 MB, regenerable).
- **Checks:**
  - `takecheck_s4{5,6}_*.jpg` and `handcheck_S1.2c_b_s4{5,6}.json`/`.jpg`;
  - `compare_s4{5,6}_vs_s44.md`;
  - `holds_s45_vs_s44.mp4` and `holds_s46_vs_s44.mp4` (E02a, W02a, E04b, E03a in motion, take | b_s44 | Blender).
- **Sheets:** `m4_crowd_take_s46.jpg` and `m4_crowd_take_roles_s46.jpg`, kept under `renders/m4/crowd/take/`.
- **Review video:** `renders/m4/review/S1.2_crowd_s46.mp4`.
- **`review/m4_crowd_take_holds.jpg` (new):** the best take's four worst holds at three frames each, s46 | s44 |
  Blender, for the human's question.
- **Scripts:** `scripts/m4/crowd_holds.py` (named holds side by side); `crowd_take.py` jobs `canny`, `holdvideo`,
  `compare`, the two-stage graph, and `--keyseed`; hand_check entries for s45 and s46.
- **Seeds:** `m4_crowd` [41, 42, 43, 44, 45, 46, 47]. LTX's seeds were 45 and 46, and 47 for stage 2's noise (the
  graph uses the take's seed + 1, now listed); the keys are seed 44's.

### Open questions (part B3)

44. **Route (b) at this size.** Six takes in, route (b) draws the packed wide's room, crowd, roles and her facing
    right, but not fast hands about 10 px across. The best take (b_s46) has four visible smears in four seconds. Per
    decisions 48 this goes to the human:
    - (a) accept b_s46 as the 2015 floor's "barely any" artifacts;
    - (b) S1.2 from the Blender stills or route (a) frames for this shot;
    - (c) restage S1.2 so no raised two-hand hold falls in the near third of the frame (the layout can exclude the
      turn patterns from the slots under about 8 m).
45. **Stage 2 at a lower start sigma** (0.725 instead of 0.85) to keep stage 1's hands, or the IC-LoRA dropped from
    stage 2? One more two-stage take would test it, if the human wants route (b) pushed further.
46. **The canny guide's harder outlines:** keep canny for the packed wides, or go back to depth where hands aren't in
    the near frame?

## Packed floor, part B4 (decisions 49: a photographic crowd, the near third restaged; one test)

One take, **b_s48**, on a restaged floor in its own directory (`renders/m4/crowd/take_b4/`; parts B–B3 stay in
`renders/m4/crowd/take/`). **It fails.**
- The restaging works: no raised or fast hold within 8 m, and the near holds read clean.
- The crowd doesn't become photographic. The freer keys are a step towards it, but LTX softens them back into a
  blurrier CG look than b_s46's.
- The freedom brings new artifacts: overlapping mid-floor figures melt together, faces and skin tones change
  (two dark-skinned men come out pale), and one face in the mixed-role couple C0 turns into a pink smear.
- Fast hands beyond 8 m still smear.

### Stage 1: the near third restaged

**The rule** (`crowd_layout.py` `calm_holds`, in `layout_take`; config `crowd.take.near` {m 8.0, fast_mps 1.5}):
- **Which couples:** any couple whose pelvis comes within 8 m of `wide_entrance` at any frame of the clip.
- **Joined hands:** hand centres (each hand's 21 points) within 12 cm.
- **What it rejects:** a joined hand that goes above the lower partner's shoulders (a turn) or moves faster than
  1.5 m/s, on any frame.
- **Slow, low two-hand holds stay allowed.** None of the B3 smears were one, and forbidding every two-hand hold
  leaves 10 of the 89 source draws (3 sources). The rule as built leaves 38 (6 sources).

**The layout** (`.venv/bin/python -I scripts/m4/crowd_layout.py --take`, 36 s → `take_b4/layout.json`):
- **Density as before:** 64 couples, 5.47 m² each, nearest neighbour median 1.67 m (minimum 1.51); 57 social
  couples placed, 3 slots dropped, 0 slid.
- **The near third:** 12 slots within 8 m, all calm now. On part B's floor, five failed the rule: W00a, W01a,
  W02a, E01b, E02a.
- **Eight couples redrawn:** those five, plus E02b, E06b and W03a moved by the knock-on.
- **The casting re-ran:** every couple's people differ from part B's, so b_s46 and b_s48 show different people in
  the same slots. Only the class and her are the same.
- **Roles 2015:** C0 WM (still a woman leading a man large in frame: 4.2 m, 98% seen), C3 WW, E04a MM, E06b WM,
  E08a MM, E11a MM, W02b WW, W05a WM, W09a WW (three of each pattern, as before).

**Blender** (`OMP_NUM_THREADS=2 blender -b --factory-startup -t 4 --python blender/m4_crowd_take.py -- --render`):
- **Time:** 964 s in all (solve 40 s, depth 127 s, final 631 s, masks 82 s); peak 7.3 GB.
- **Every-frame clearance:** 0 pairs under 2 cm; 8 near misses of 11–15 cm (closest W07a/W07b, 11.1 cm at 1771).
- **Feet:** 900 stances, 0 flagged.
- **Targets:** wrists within 0.45 cm, ankles within 0.82 cm.
- **Limb jumps:** as on part B's floor (the source motion's own steps; ankles up to 15 cm a frame in the steps).
- **Masks:** the mixed-role couples in the key masks are C0, W02b and E04a.
- **A first start was stopped by me** before it rendered anything (its log is
  `archive/m4/crowd_take_b4_blender_stopped.log`).

**The guide** (`crowd_take.py prep`, `canny`): as b_s46's settings, 7.5–7.9% edge pixels.

### Stage 2: keys that let the crowd go

**The map** (config `crowd.take.dmap`; B3's is kept as `dmap_b3`):

| region | B4 | B3 |
|---|---|---|
| bodies | 0.85 | 0.6 |
| joined hands | 0.85 | 0.3 |
| mixed-role couples ≥ 100 px | 0.7 | 0.5 |
| room landmarks | 0.6 | 0.6 |
| main couple (with Blender's frame in her region in every mid key, as before) | 0.35 | 0.35 |
| the rest | 0.9 | 0.8 |

- **Why the rest went up:** the map is the minimum over its groups, so at 0.8 it would have capped the bodies.
- **The map scales the keys' denoise** (`frames.denoise` 0.6, DifferentialDiffusion). So 0.85 on the bodies is
  about 0.51 in effect, against B3's 0.36.

**The test key, k64 (1760), at 0.85 and then 0.9:**
- **Measure:** the share of the guide's edge pixels on people with a key edge within 3 px (`crowd_take.py overlay`).
- **At 0.85:** 71%. For comparison: b_s44's keys 80%, the Blender frame 86.5%, the same key shifted 4 px 62%,
  shifted 16 px 49%.
- **At 0.9:** 67%. It swaps a man in a suit for another figure and draws a patterned blouse, and looks no more
  photographic.
- **Set at 0.85.** Both tests are in `archive/m4/crowd_take_b4_test/`. The kept k64 is the 0.85 one. The prompt
  log has two `S1.2c_k64_s48.png` entries; the first is the 0.85 key, the second the archived 0.9.

**All eleven keys** (seed 48, 52–53 s each):
- Against the guide: 70–75% (Blender 85–89%).
- People stay inside their outlines by eye (`overlay_s48.jpg`).
- The keys look a step more natural than B3's: some skin and face detail, less game-like near figures. But they
  still read as a cleaner render, not a photograph.

**The prompts** (B3's kept as `flux_prompt_b3`, `video_prompt_b3`):
- **Both:** a real, unretouched documentary photograph (or film) of a crowded dance hall; natural skin, real hair,
  real fabric; ordinary adults of many ages and builds in everyday clothes; couples dancing close; some women
  leading men and some same-sex couples.
- **Nothing about her turn.**
- **The keys keep her identity line** (images 1 and 2).
- Verbatim in `log/prompts/m4_look.md`.

### The take (seed 48, `b_s48`; two stages, the canny guide)

`crowd_take.py b --seed 48 --two-stage`. LTX took 53 s, with stage 2's noise on seed 49.

**The look: not photographic.** Sheet: `review/m4_crowd_take_look.jpg`, the crop x 320–960, y 352–704 at indices
30, 60 and 90, laid out as Blender | b_s46 | b_s48.
- **Softer, not truer.** The keys' detail is lost in the video: faces soften, and fabric stays smooth. The near
  dancers look like a blurred render rather than a photograph. At native size b_s48 is mushier than b_s46.
- **The mid-floor melts.** Where figures overlap in the middle distance (the centre around E04a and E03a, 1760–1790),
  they melt into pink, white and purple masses. The keys there redraw faces and clothes a little differently from
  Blender, and LTX blends the two.

**Identity and skin tone:**
- **The freer keys redraw faces, and the video follows them.**
- **E02b's lead** is a dark-skinned man in Blender and a pale, bald man for most of the take.
- **C0's follow** is a dark-skinned man in Blender. In the take he is pale at 1766–1776, and at 1796–1806 his face
  is a pink smear with no clear features. That smear is the most uncanny thing in the take; it isn't a wound, but in
  a still it comes close to reading as one.
- **E03b:** the hold crops show a pale bearded man where Blender has a dark-skinned one.
- **FLUX at this strength lightens dark skin.**

**Hands** (`takecheck_s48_hands.jpg`, `_strips.jpg`, `holds_s48_vs_s46.mp4` with E04a, E03a, W04b and class:lead0):
- **The near third is clean.** E01a, E01b, C0 and E02b hold low, slow hands that read as hands through the clip.
- **Beyond 8 m the fast holds still smear:**
  - E04a at 1784–1800: a pink, textured blob;
  - W04a and W04b at 1721–1760: pink, fingerless smears;
  - class:lead0 at 1812 (the class isn't restaged);
  - E05a at 1808.

**The rest:**
- **Room:** holds: the arch and its bulbs, the screen, the clock at 9:00, the friezes and the string lights
  (`takecheck_s48_room.jpg`).
- **Her facing** by eye: right. Side-on and away before the turn, the turn at 1744–1752, side-on after; at
  1784–1808 she matches Blender, dark and side-on.
- **Mixed roles:** at six frames (`m4_crowd_take_roles_s48.jpg`), E04a keeps two men. C0 keeps a woman (ponytail,
  green stripes) leading a man, until his face smears.

### takecheck's worst score per couple, against b_s46

Most couples here are different people from b_s46's, and the restaged ones also move differently, so this is only
a rough guide. The by-eye crops decide.

| couple | s48 (frame) | s46 (frame) |
|---|---|---|
| E04b | 0.86 (1767) | 2.40 (1768) |
| E02a (restaged) | 1.86 (1768) | 1.44 (1784) |
| W03a (restaged) | 0.46 (1814) | 1.56 (1709) |
| C0 | 1.17 (1731) | 1.44 (1798) |
| E04a | 1.36 (1800) | 0.79 (1794) |
| E03b | 1.26 (1812) | 0.45 (1734) |
| E01a | 1.25 (1784) | 0.41 (1804) |
| E03a | 1.20 (1740) | 1.02 (1716) |
| E02b (restaged) | 1.18 (1712) | 0.33 (1804) |
| class:lead0 | 0.74 (1812) | 1.02 (1767) |

E02a's top score is a torso crossing its hold, not a smear. Full table: `compare_s48_vs_s46.md`.

### hand_check, take against this floor's Blender control

| check | s48 | control |
|---|---|---|
| her hands | 100% | 90% |
| her facing | 38% | 53% |
| his hands | 93% | 61% |
| his facing | 65% | 84% |

- Her face is seen in 17% of the take's frames and 12% of the control's.
- Her facing's take-only runs (1782–1802, 1806–1812) are where her soft region gives the detector little to read;
  by eye she matches Blender there.

### ComfyUI

- **Up after the Blender render:** GPU 291 MiB, 35.0 GB available, no other process.
- **During the run:** lowest available RAM 25.9 GB, VRAM peak 32.0 GB, the guard never tripped.
- **Stopped:** 35.1 GB available, GPU 291 MiB.

### For `ai_changes`

- **The near-third rule** (our layout code, decisions 49's option (c)):
  - Eight couples redrawn, so no couple within 8 m of the entrance camera raises a joined hand above the shoulders
    or moves one faster than 1.5 m/s.
  - Slow, low two-hand holds remain.
  - The casting re-ran, so every couple's people changed.
- **FLUX.2 [dev] with the bodies at 0.85** (about 0.51 in effect):
  - redraws faces and skin tones and adds a little skin and fabric detail;
  - **lightens dark-skinned men's skin** (C0's follow, E02b's lead, likely E03b);
  - keeps people inside the guide's outlines (71% of edges);
  - at 0.9 it swaps people.
- **LTX-2.3 in two stages on these keys:**
  - softens the keys' detail into a blurrier CG look;
  - melts overlapping mid-floor figures into pink, white and purple masses;
  - turns C0's follow's face into a pink smear for about ten frames;
  - fast holds beyond 8 m still smear.

### Outputs

- **Take:** `renders/m4/crowd/take_b4/b_s48.mp4`.
- **Its floor:**
  - `take_b4/layout.json`, `checks.json`, `blender.json`, `joints.npz`;
  - `final/`, `final.mp4`, `guides/{depth,canny}/`, `canny.mp4`, `masks/`, `pad/`;
  - about 260 MB, regenerable with the commands above.
- **Keys:** `assets/gen/m4/crowd_take/S1.2c_*_s48.png` (with `_raw`); the k64 tests in
  `archive/m4/crowd_take_b4_test/`.
- **Checks:**
  - `overlay_s48.jpg`/`.json`;
  - `takecheck_s48_*.jpg`/`.json`;
  - `handcheck_S1.2c_b_s48.json`/`.jpg`;
  - `compare_s48_vs_s46.md`;
  - `holds_s48_vs_s46.mp4`.
- **Sheets:** `m4_crowd_take_s48.jpg` and `m4_crowd_take_roles_s48.jpg`, kept beside the take (it didn't pass).
- **Review video:** `renders/m4/review/S1.2_crowd_s48.mp4`.
- **`review/m4_crowd_take_look.jpg` (new):** the look check, Blender | b_s46 | b_s48.
- **Scripts:**
  - **The take's directory comes from config** (`crowd.take.dir`, now `take_b4`) in
    `crowd_layout.py`, `blender/m4_crowd_take.py` and `crowd_take.py`.
  - **`crowd_take.py`:**
    - `keys --only` (a one-key test);
    - `overlay` (the keys against the guide);
    - `look` (the look sheet);
    - `review --suffix` (a take that doesn't pass keeps its own names);
    - `compare` and `holdvideo` read the reference take from parts B–B3's directory and mark restaged couples;
    - the check's control is this floor's own render.
  - **`hand_check.py`:** entries `S1.2c_b_s48` and `S1.2c_b4_blender`.
- **A logging slip, fixed after the take:** the take's prompt-log row names its guide as
  `renders/m4/crowd/take/guides/canny.mp4`, a hard-coded path. The guide actually used was
  `take_b4/pad/canny.mp4`, made from this floor's guide (the take lines up with it, checked by overlay). The row now
  names the take's own directory.
- **Seeds:** `m4_crowd` [41, …, 49]. Seed 48 made the keys and the take, and 49 was stage 2's noise.

### Open questions (part B4)

47. **The photographic crowd through route (b).**
    - **The keys can't carry it alone.** At 0.85 (about 0.51 in effect) FLUX starts redrawing who people are, and
      LTX softens the result back towards a blurred render.
    - **Pushing harder moves people out of the guide** (0.9: 67% of the edges).
    - **Untested:** a lower stage-2 start (question 45), or a separate restyle of the finished take.
    - **For decisions 49:** with (b) not delivering, does the wide go to (a) b_s46, or to (d) Blender graded?
48. **Skin tone under a freer restyle.**
    - FLUX lightened at least two dark-skinned men's skin at 0.85.
    - Whatever route the crowd takes, should a restyle above B3's strength get a standing check: each near
      dancer's skin tone against their Blender casting?
49. **The near-third rule.**
    - It costs no density and the near holds read clean in every look.
    - Keep it for the packed wides whatever the route, including the Blender stills and route (a)?
    - It also re-ran the casting, so the 2015 floor's people differ from part A2's review.
50. **The mid-floor melt** is new at this strength.
    - If (b) continues, keep the bodies at B3's 0.6 past about 8 m, and free only the near third?
    - That would give a photographic foreground over a CG back floor; whether that reads as one photograph is
      untested.

## Packed floor, part B5 (decisions 50: the restaged floor at b_s46's settings, and a standing skin-tone check)

One take, **b_s50**, on part B4's restaged floor (`renders/m4/crowd/take_b4/`).
- **The new skin check flags four people in it,** so per the brief I stopped before the review video, the sheet and
  the holds video.
- **By eye,** two of the four are occlusion and facing changes, not skin tone. The other two are people round the
  floor, whom the keys leave unprotected (question 52): one a shade lighter, one darker.
- **The rest of b_s50 is what decisions 50 expected:** the crowd render-like with no melts, the near holds clean,
  the far holds softly smeared, and the room, her facing and the roles held.

### The skin check (`crowd_take.py skincheck`; config `crowd.take.skincheck`)

**The ID render** (`blender/m4_crowd_take.py --render --what skin`, `render_skin`):
- **What it draws:** every person's visible skin (the MakeHuman body mesh's body and ears materials) as a flat
  colour coding the person; everything else flat black and still in front where it is; no lights, no blur, one
  sample, the Raw view.
- **Output:** every 4th frame, `skin/<frame>.png`, plus `skin/skin.json`. The json holds each code's person and,
  per frame, the box round their bones, the head (its bone's middle, 13 cm round it) and the forearms and hands as
  image segments.
- **169 people:** the 129 dancers, plus 40 people round the room and the floor. Those 40 are instances of the
  linked library figures, so each becomes a local copy in its instance's place, keeping the library's pose.
- **A skin-only run keeps the floor's own outputs.** Its joints go to `skin/joints.npz`, and they match each
  floor's to 0.0 m, so the masks sit on the rendered frames (checked by overlay).
- **Two runs, one per floor** (`M4_TAKE_DIR` picks parts B–B3's floor): 196–199 s each, in parallel, peak 5.9 GB
  each.
- **The first version is archived** (`archive/m4/skin_v1_*`). It keyed people by name, which mislabelled people
  where local copies and library figures share a name, and it measured all skin. Bare legs drawn as tights, and
  hands, swamped it.

**The measure:**
- **Who:** every person at least 80 px tall.
- **Where:** the face, which is skin in the head disc less the person's own forearms and hands, at least 40 px, so
  the face is big enough to judge; and the forearms and hands. Both eroded a pixel.
- **What:**
  - the median L* in the Blender frame and in the take, as a luminance ratio in stops: log2 (Y_take + 0.003) /
    (Y_blender + 0.003). The 0.003 keeps near-black noise down: the hall is dark, and most faces sit under L* 20;
  - the L* difference as well, which says whether the change can be seen at all;
  - both less the frame's own median (a grade isn't a skin change).
- **ITA is kept for reference only:** in this light every dark face reads near −85°.
- **What flags a person:** a face's median shift of at least 0.75 stops (×1.7 luminance) and 5 L* over at least 6
  samples, or both on 5 samples running (17 frames).
- **The arms are reported, not flagged:** fast hands smear, and a smear isn't a skin tone.

**Positive control, b_s48** (28 faces measured; `take_b4/skincheck_s48.jpg`). Nine flagged:
- **Five dark faces lightened** (confirmed by eye):

  | dancer | stops | L* |
  |---|---|---|
  | E02a's follow | +1.37 | +8.9 |
  | E02b's lead | +1.23 | +6.3 |
  | E04a's lead | +0.96 | +6.9 |
  | W03b's lead | +0.86 | +6.3 |
  | W04a's lead | +0.86 | +7.9 |

  E02b's lead is your near-right case. In Blender he wears a mauve short-sleeved T-shirt. The take paints the shirt
  the same pale tone as his lightened skin, which is why he reads bare-shouldered.
- **Four occlusions, not tone:** in the melted mid-floor a figure or an arm is drawn across E04a's follow's face
  (−1.32 stops, −16 L*) and W03a's lead's (−0.97, −12.3). W05a's follow and class follow1 are flagged on short
  runs.
- **The coarse whole-skin measure** showed b_s48 pulling every tone towards the middle: the dark faces lighter, the
  light ones darker.

**Negative control, b_s46** (30 faces measured; `take/skincheck_s46.jpg`): **none flagged.**
- The largest is W03b's lead: +0.78 stops but only +4.1 L*, a very dark face (L* 3.7) a shade lighter side by side
  at 1784–1788. It passes on the L* bar alone.
- So b_s46 nearly holds tone, with a slight drift on the darkest face.

**The thresholds** sit between the two: under every confirmed b_s48 lightening, and over b_s46's largest on L*.

### The take (seed 50, `b_s50`)

**Settings:** b_s46's exactly:
- the canny guide and two stages;
- `dmap_b3` (bodies 0.6, mixed 0.5, main 0.35, room 0.6, joined hands 0.3, the rest 0.8);
- b_s46's eleven keys (0, 16, 24, 32, 48, 56, 64, 80, 96, 112 and 120, which includes 1720 and 1752), with her
  Blender region in the mid keys;
- b_s46's prompts (B4's are kept as `flux_prompt_b4`, `video_prompt_b4`).

**Run:**
- **Keys:** seed 50, 52–59 s each, 79–83% on the guide (`overlay_s50.jpg`).
- **Take:** LTX 53 s, with stage 2's noise on seed 51.
- **Commands:** `crowd_take.py prep`, `keys --seed 50`, `overlay --seed 50`, `b --seed 50 --two-stage`,
  `skincheck --seed 50`, `takecheck`, `compare --vs 46`, `check`.

**The skin check** (`skincheck_s50.jpg`). Four flagged:
- **E03a's follow** (−1.62 stops, −21.5 L*, 6 samples at 1748–1756): her face is drawn turned away under her hair.
  That's a facing change, not tone.
- **E03a's lead** (a 5-sample run, median 0.0): occlusion.
- **room: bal_crowdp_26**, the perimeter man by the wall, 113 px (+0.77 stops, +6.5 L*). Redrawn as a different man
  in a flat cap, a shade lighter. He is a different man in b_s48 too.
- **room: bal_table_w1b**, the seated bald man at the left table, 83 px, seen from behind (−0.97, −12.4). His scalp
  is darker and mauve where Blender's is tan; b_s46 kept it.

**The rest:**
- **Hands** (`takecheck_s50_hands.jpg`):
  - near third clean: E01a and E01b;
  - far holds softly smeared: E04a at 1800 (a cream blob), W04b at 1722–1724, W03a at 1762–1766, class lead0
    and lead1 at 1812–1815, E05b at 1764;
  - per couple against b_s46: `compare_s50_vs_s46.md`.
- **The middle floor** reads like b_s46: render-like, no melts (checked against b_s48 at indices 30, 60, 90).
- **Room:** holds (`takecheck_s50_room.jpg`).
- **Her facing** by eye: right.
- **Roles:** C0 (a woman leading a man) and E04a (two men) held at six frames (`roles_s50.jpg`).
- **hand_check**, take against control:

  | check | b_s50 | control |
  |---|---|---|
  | her hands | 86% | 90% |
  | her facing | 55% | 53% |
  | his hands | 100% | 61% |
  | his facing | 78% | 84% |

  Her face is seen in 12% of frames in both.

**Not made** (stopped on the skin check's flags): `renders/m4/review/S1.2_crowd_s50.mp4`, `m4_crowd_take_s50.jpg`
and the holds video. Each is one command (`review --seed 50 --suffix _s50`; `holdvideo --seed 50 --vs 46`).

### ComfyUI

- **Up after the skin renders:** GPU 291 MiB, 35.0 GB available, no other process.
- **During the run:** lowest available RAM 26.3 GB, VRAM peak 31.9 GB, the guard never tripped.
- **Stopped:** 34 GB available, GPU 291 MiB.

### For `ai_changes`

- **b_s50** (FLUX.2 and LTX-2.3 at b_s46's settings on the restaged floor):
  - the crowd stays render-like and in its outlines;
  - fast holds beyond 8 m smear softly, and the near holds are clean;
  - one dancer's face (E03a's follow) is drawn turned away under her hair at 1748–1756;
  - two unprotected people round the floor are redrawn: the perimeter man bal_crowdp_26 as a different man in a
    cap, a shade lighter, and the seated bald man's scalp darker.
- **b_s48, measured by the new skin check:** five dark-skinned dancers' faces lightened by 0.86–1.37 stops
  (6–9 L*).
- **b_s46:** no face past the bar; the darkest is a shade lighter.

### Outputs

- **Take:** `renders/m4/crowd/take_b4/b_s50.mp4`; keys `assets/gen/m4/crowd_take/S1.2c_*_s50.png`.
- **Skin renders:** `renders/m4/crowd/{take_b4,take}/skin/` (4.4 MB each, regenerable with the command above).
- **Checks:**
  - `skincheck_s{48,50}.json`/`.jpg` (in `take_b4/`) and `take/skincheck_s46.json`/`.jpg`;
  - `overlay_s50.*`, `takecheck_s50_*`, `compare_s50_vs_s46.md`, `handcheck_S1.2c_b_s50.*`, `roles_s50.jpg`.
- **Scripts:**
  - `blender/m4_crowd_take.py`: `--what skin` (`render_skin`), `M4_TAKE_DIR`, and skin-only runs keeping the
    floor's outputs;
  - `crowd_take.py`: `skincheck`, and `M4_TAKE_DIR`;
  - `hand_check.py`: `S1.2c_b_s50`.
- **Config:** `crowd.take.skincheck`; the map back to `dmap_b3` (B4's kept as `dmap_b4`); the prompts back to b_s46's.
- **Seeds:** `m4_crowd` [41, …, 51].
- **Archive:** `archive/m4/skin_v1_take_b4/` and `skin_v1_take/` (the first skin check, including `skin.json` at
  1.2 MB and 0.8 MB).

### Open questions (part B5)

51. **b_s50's two room people:** are they skin-tone changes that fail the take?
    - One perimeter man is a shade lighter (+0.77 stops, +6.5 L*) and also a different man.
    - One seated man, seen only from behind, has a darker scalp.
    - If not, the review video, sheet and holds video are one command each.
52. **The people round the floor aren't protected in the keys.**
    - The people mask comes from the dancers' joints, so the seated and standing figures sit at the map's rest
      value (0.8), and FLUX redraws them: bal_crowdp_26 is a different man in b_s48 and b_s50.
    - Add them to the people mask (from the skin render's boxes, or a Blender mask) for any later take?
53. **The skin check also flags occlusion and facing changes:** four of b_s48's nine flags, two of b_s50's four.
    - Keep it as a screen checked by eye (decisions 50)?
    - Or tighten it, e.g. require the take's face pixels to still read as skin?
54. **b_s46's darkest face** (W03b's lead: +0.78 stops, +4.1 L*) passes only on the L* bar. Is a shade lighter on a
    near-black face acceptable, or should the bar be the ratio alone (which would fail b_s46)?

## Packed floor, part B5b (decisions 51: the people round the floor protected in the keys; take `b_s50p`)

b_s50 remade on the same seeds (50 for the keys and the take, 51 for stage 2's noise) with one change: the people
round the floor join the keys' people mask at the bodies' value (0.6).
- **The take is `b_s50p`:** "p" is a name suffix (`M4_TAKE_VARIANT=p`) on its keys and checks too.
- **The skin check passes.** Its two flags are E03a's follow turning her head and E03a's lead hidden behind
  another head, both cleared by eye.
- **The seated bald man is fixed**: his scalp shift went from −0.97 to 0.0 stops.
- **The man by the wall is under the bar but not fixed** (+0.69 stops, +5.9 L*; question 55): by eye he is still a
  shade lighter than in Blender, though no longer a different man in a cap. The keys hold him; the lightening
  comes in the video.
- **The review video, the sheet and the holds video are made.**

### The mask

- **Their own masks:** `blender/m4_crowd_take.py --render --what people` renders each person whole (body, clothes,
  hair), at the eleven key frames, as a flat code (`render_skin` with `full`). The 40 people round the room are
  local copies of their library figures, as in the skin render.
  - Output: `people_ids/<frame>.png` and `people_ids/ids.json`.
  - Run: 145 s, 19 s of it rendering.
- **Into the map:** `crowd_take.py prep` writes `masks/around_<frame>.png` from those codes: everyone whose code is
  a room person, 19–20 people a key, 9.4–12.6k px. It joins the denoise map at `crowd.take.dmap.around` 0.6.
- **Checked:**
  - the masks sit on the figures at 1760 (overlay);
  - the map changes only inside the grown masks (18–24k px a key, 0.80 → 0.60), against b_s50's maps, which are
    archived in `archive/m4/crowd_take_b5_dmaps/`.

### The take (`b_s50p`)

- **Keys:** 52–59 s each, 79–82% on the guide (`overlay_s50p.jpg`).
- **LTX:** 52 s in two stages.
- **Commands:** `M4_TAKE_VARIANT=p crowd_take.py keys --seed 50`, then `overlay`, `b --seed 50 --two-stage`,
  `skincheck`, `takecheck`, `compare --vs 46`, `check`, `holdvideo --vs 46 --couples E04a,W04b,W03a,class:lead1`,
  `review --suffix _s50p`.

**The skin check** (`skincheck_s50p.jpg`): 28 faces measured, two flagged, both cleared by eye.
- **E03a's follow** (−2.16 stops over 6 samples, 1748–1756): in Blender she faces the camera; in the take her head
  is turned away, a pinkish smudge on her hair at 1752. A head turn and a smear, not tone. As in b_s50.
- **E03a's lead** (a 6-sample run, median −0.16): another head drawn in front of his. Occlusion.
- **Near misses under the bar:**
  - **room: bal_crowdp_26**, the man by the wall: +0.69 stops, +5.9 L* (b_s50: +0.77, +6.5).
    - No cap now, and the keys keep his face close to Blender's.
    - The video makes it a shade lighter and pinker, most at 1748–1788 (+0.8 to +0.9 stops). The keys hold
      him; the change comes in the video.
  - **W03b's lead:** +0.66, +4.0, the same tendency as b_s46's darkest face.
  - **E02b's follow:** −0.71, −5.9; her head turned away in the take.
- **The seated bald man** (room: bal_table_w1b): 0.0 stops, −2.0 L*. Fixed.

**The rest:**
- **Hands** (`takecheck_s50p_hands.jpg`, `holds_s50p_vs_s46.mp4`):
  - near third clean: E01a, E01b;
  - far holds softly smeared, as in b_s50:
    - E04a at 1800: a pale lump at the hold;
    - W04b at 1722–1723: a pink fist;
    - W03a at 1763–1766: a pink smear;
    - class lead1 at 1744 and 1814: a pink blob;
    - W04a at 1732–1740: the partner's lilac sleeve becomes a mauve patterned smear. It reads as fabric, not a
      wound.
- **Room:** holds (`takecheck_s50p_room.jpg`).
- **Her facing** by eye: right, matching Blender through the turn.
- **Roles:** C0 (a woman leading a man) and E04a (two men) held at six frames (`m4_crowd_take_roles_s50p.jpg`).
- **Nobody merges, appears or vanishes** (`m4_crowd_take_s50p.jpg`, six frames).
- **The look:** render-like, as b_s46.

**takecheck's worst per couple against b_s46** (most couples are different people; `compare_s50p_vs_s46.md`):

| couple | s50p | s46 |
|---|---|---|
| E02a (restaged) | 2.40 | 1.44 |
| E04b | 1.12 | 2.40 |
| C0 | 1.20 | 1.44 |
| W03a (restaged) | 1.13 | 1.56 |
| E03b | 1.29 | 0.45 |
| W04b | 1.17 | 0.74 |
| E04a | 1.14 | 0.79 |
| class:lead0 | 0.52 | 1.02 |

E02a's top score is a torso crossing its hold, not a smear.

**hand_check, take against this floor's Blender control:**

| check | b_s50p | control |
|---|---|---|
| her hands | 71% | 90% |
| her facing | 42% | 53% |
| his hands | 91% | 61% |
| his facing | 78% | 84% |

Her face is seen in 12% of frames in both. By eye she is right; she is about 100 px tall and soft in the take.

### ComfyUI

- **Up after the Blender render:** GPU 291 MiB, 35.0 GB available, no other process.
- **During the run:** lowest available RAM 26.5 GB, VRAM peak 31.9 GB, the guard never tripped.
- **Stopped:** 35 GB available, GPU 291 MiB.

### For `ai_changes`

- **With the people round the floor protected in the keys (b_s50p):**
  - FLUX.2 keeps the seated bald man's scalp and the man by the wall close to Blender. That man is no longer
    redrawn as a different man in a cap.
  - LTX-2.3 still makes the man by the wall a shade lighter and pinker (+0.69 stops median, up to +0.9 at
    1748–1788), under the skin check's bar.
  - The rest as b_s50: E03a's follow's head turned away with a smudge at 1748–1756; fast holds beyond 8 m softly
    smeared, W04a's partner's sleeve into a mauve pattern.

### Outputs

- **Take:** `renders/m4/crowd/take_b4/b_s50p.mp4`; keys `assets/gen/m4/crowd_take/S1.2c_*_s50p.png`.
- **For the human (decision 50's aid):**
  - `renders/m4/review/S1.2_crowd_s50p.mp4`: Blender beside the take, with the draft audio;
  - `renders/m4/crowd/take_b4/m4_crowd_take_s50p.jpg`;
  - `m4_crowd_take_roles_s50p.jpg`;
  - `holds_s50p_vs_s46.mp4`: E04a, W04b, W03a and class lead1, take | b_s46 | Blender.
- **Checks:** `skincheck_s50p.*`, `overlay_s50p.*`, `takecheck_s50p_*`, `compare_s50p_vs_s46.md`,
  `handcheck_S1.2c_b_s50p.*`.
- **Masks:** `people_ids/` (11 frames) and `masks/around_*.png`.
- **Scripts:**
  - `blender/m4_crowd_take.py`: `--what people`;
  - `crowd_take.py`: the `around` group in prep, and `M4_TAKE_VARIANT`;
  - `hand_check.py`: `S1.2c_b_s50p`.
- **Config:** `crowd.take.dmap.around` 0.6, kept for later takes.
- **Seeds:** unchanged (50, 51).

### Open questions (part B5b)

55. **The man by the wall in b_s50p** is +0.69 stops and +5.9 L*, under the bar only on the ratio.
    - By eye he is a shade lighter and pinker in the video than in Blender, while the keys hold him.
    - Accept it, as b_s46's darkest face was accepted, or treat it as a tone change and hold the take back from the
      human?
    - If held back: a higher key strength on the people round the floor in the video (more mid keys), or
      protecting them below the bodies' 0.6?
56. **E03a's follow turns her head away** under a smudge at 1748–1756, in b_s50 and b_s50p alike.
    - It is a crowd dancer's facing, not hers.
    - Note it on the aid for the human as a known defect?

## Packed floor, part C (decisions 54: stills at the turn key testing a camera-real shot and tiled keyframes)

S1.2's turn key (1720) on the restaged floor (take_b4's build). Outputs are in `renders/m4/crowd/probe_c/`, the
generated stills in `assets/gen/m4/probe_c/`, and the sheets copied to `review/m4_probe_c_*.jpg`.

**Plainly: no cell reads as a photograph.**
- **The camera-real Blender frames (D)** make the hall read like a photographed room: haze, bulb halos, falloff and
  shallow focus. The people in them are still game figures.
- **Tiled keys (C, F) at the strengths briefed** (bodies 0.75 and 0.85) keep everyone in place and in tone, but copy
  the render, as b_s50p did. At 2× they add light rims round some people and sharpen faces the focus had blurred.
- **One diagnostic tiled cell at a higher strength (F\*)** is where FLUX starts redrawing people: a different woman
  with paler skin, a different older man. The crowd still looks like a render.

### Option 1: the camera-real shot (`blender/m4_crowd_take.py --what probe`; config `crowd.probe_c`)

**The look** (`crowd.probe_c.look`):
- **Fill down:** house areas ×0.2, ceiling bounce ×0.35, under-mezzanine ×0.5, wash ×0.85.
- **Practicals up:** string lights, sconces and wall sconces ×1.6, chandelier ×1.4, arch ×1.2.
- **Haze** 0.012, three times 2015's.
- **Bloom:** threshold 1.0, size 0.6, strength 0.45.
- **Exposure:** +0.3 on the year's warm, faded 2015 grade.
- **Motion blur** at shutter 0.5.
- **Shadow pool** 2048 MB (1024 overflowed at 2× with the practicals up; the first render is in
  `archive/m4/probe_c_v1/`).
- **Grain** after generation only (`probe_c.py grain`; σ 0.012, +40% in the shadows, 20% chroma). The first,
  stronger grain swamped the crops and is in `archive/m4/probe_c_grain_v1/`.

**The framings.** Each is 1280×704 and 2560×1408, focused on the Follow's head, with the clock at 9:00, the arch and
the main couple in frame. Chosen from five previews and two scans of the main couple's occlusion from the
skeletons; the 35 and 32 mm framings from the floor and the balcony left out are archived as `_cameras_v1`,
`_candidates_v2` and `_candidates_v3` in config.

| framing | position, aim | lens | f-stop | focus | main couple occlusion |
|---|---|---|---|---|---|
| `balcony_28` | (−1.75, −13.4, 5.8), az 99.5°, −10.9° | 28 mm | f/1.4 | 12.0 m | 0.0 |
| `floor_28` | (−3.2, −12.6, 3.6), az 95.7°, −2.0° | 28 mm | f/1.6 | 10.9 m | 0.0 |
| `wide_entrance` (the take's camera, for reference) | (4.0, −12.3, 2.25) | 17 mm | f/2.8 | — | 0.445 at 1720 |

- **`balcony_28`:**
  - **Where:** from the south (entrance-end) mezzanine rail at an operator's eye height, between two lamp cans.
  - **Why:** the packed floor from above, rows of couples receding to the arch, the clock top left.
  - **The lens:** 28 mm is the longest that holds the clock, the arch and the couple from there.
  - **Its fault:** the string-light strand nearest the camera crosses the frame, and a blurred bulb sits on the main
    couple and on E04a. C0 is out of frame.
- **`floor_28`:**
  - **Where:** from the floor's south-west corner, on a 3.6 m stand just in front of the mezzanine's edge (high
    enough to see the clock over the −X rail).
  - **Why:** the brief's view from the door end, compressed onto the floor.
  - **Why this spot:** it is the only place along that end from which the couple isn't hidden. Lower or further
    right, the near couples cover them; the scan found none clear with a 2 m crew space.
  - **Its fault:** W00a comes within 1.5 m of the camera over the clip, inside the 2 m crew space the takes keep. A
    take from here would move W00a. Neither C0 nor E04a is in frame.
- **The take's own camera** (`wide_entrance`) hides 44.5% of the main couple at 1720. The take's rule limits each
  couple's share, not their sum.

### Option 2: tiled keyframes (`scripts/m4/probe_c.py tiles`; config `crowd.probe_c.tiles`)

- **Inputs:** the Blender frame rendered at 2× (2560×1408), with its whole-person and skin ID renders at 1× and 2×,
  and a flat-lit colour render (`albedo_2x.png`).
- **Small tiles:** 704 px of the 2× frame, run at 1216 px, so people are 3.5 times their size in the take's key.
  Every person who fits wholly in one (12 px clear of its inner edges; couples together where they fit) goes to
  one: 124–129 of 137 on wide_entrance, 85–101 on the others.
- **Large tiles** (1408 px run at 1216) take the rest and the background.
- **Composite:** each person is taken whole from their own tile (their matte grown 4 px into the background and
  feathered 2 px). The large tiles are feathered together over 160 px. Then downscaled to 1×; the 2× is kept.
- **Per-tile prompts:** each names its people and its couples' roles (a woman leading a man, two men, two women).
  - **Skin, age and sex:** from the figure library's skin texture (the library has only light and dark brown skins).
  - **Hair:** the style from the hair proxy, its colour from the flat-lit render.
  - **Clothes:** colours from the flat-lit render.
  - **Her line and the Follow's references** go only in her tile.
- **The map:** the bodies and joined hands at 0.75 or 0.85; the mixed-role couples 0.6 or 0.7; the people round the
  floor and the hall's landmarks 0.6; the main couple 0.35; the rest 0.9.
- **Strength in effect:** the map scales the keys' denoise of 0.6, so these are 0.45 and 0.51 on the bodies.
- **The diagnostic F\*** raised the denoise to 0.88, putting the bodies at an effective 0.75.
- **Cost:** 90 tiles at about 27 s each (41 s at 0.88), 102 s for the tile with her references.

### The cells (`review/m4_probe_c_cells.jpg`, `m4_probe_c_sheet_<camera>.jpg`, `m4_probe_c_dark_faces_<camera>.jpg`)

- **A, Blender, wide_entrance:** a render. Even fill; smooth skin, knit-like clothes, helmet hair; everything sharp
  from 2 m to the stage.
- **B, b_s50p's key at 1720:** a render. A, softened.
- **C, tiled on wide_entrance (0.75, 0.85):** a render.
  - At 2× the people are A's, slightly smoother. No seams show.
  - The clock's numerals are lightly redrawn; it still reads 9:00.
  - At 0.85 one dark-skinned face is lighter (E02a's follow, below).
- **D, Blender camera-real:** the room reads as a photograph's room; the people don't.
  - **The room:** warm haze in the air, halos on the bulbs, dark corners, faces lit from the side by the fittings,
    the near and far floor out of focus.
  - **The people:** still game figures (smooth skin and clothes, identical hair), now smaller and dimmer.
  - **Grain** helps the whole frame read as a camera image at 1×. In the crops it doesn't change what the people
    are.
- **E, one pass on D at b_s50p's settings:** a render; near-identical to D.
- **F, tiled on D (0.75, 0.85):** a render.
  - The people are D's.
  - **Light rims** round some people at 2× where each is pasted from their own tile over the large tiles' background
    (`floor_28`, e.g. the woman in maroon at the centre).
  - **Lost focus:** FLUX sharpens faces the focus had blurred, losing some of D's depth of field.
- **F\*, diagnostic, `floor_28`, bodies at an effective 0.75:** still a render, and FLUX begins to change who people
  are.
  - W04b's follow becomes a paler, red-haired, smiling woman.
  - W07a's lead becomes an older, lit man.
  - The raised hand at W03a's hold starts to fuse.

### The skin check on the stills (`probe_c.py skin`; decisions 50's bars on one frame; `probe_c/skin.json`)

| cell | faces measured | flagged |
|---|---|---|
| B | 19 | 0 |
| C 0.75 | 19 | 0 |
| C 0.85 | 19 | E02a's follow (+0.81 stops, +6.2 L*) |
| E balcony_28 | 20 | 0 |
| F balcony_28 0.75, 0.85 | 20 | 0 |
| E floor_28 | 27 | 0 |
| F floor_28 0.75, 0.85 | 27 | 0 |
| F\* floor_28 | 27 | W04b's follow (+0.86, +9.5) |

**By eye, every dark-skinned face** (13 on wide_entrance, 11 on balcony_28, 18 on floor_28; the dark-faces sheets):
- **Confirmed lighter:** C 0.85's E02a's follow, a dark-skinned woman a shade lighter.
- **Under the bar but drifting:** C 0.75's E02a's follow (+0.62, +4), the same direction. F\*'s W07a's lead (+0.66,
  +5) is a different, lit man.
- **Unchanged:** the rest.
- **The flagged light-skinned face, F\*'s W04b's follow:** a different, paler woman. A tone change.

**Her facing at the turn key:** as Blender in every cell. She is at 0.35 without Blender's region pasted back, and
the Follow's references go in her tile.

**Roles:**
- **wide_entrance:** C0 (a woman leading a man) and E04a (two men) read in A, B and both C cells.
- **balcony_28:** E04a is half behind a foreground bulb; C0 is out of frame.
- **floor_28:** neither is in frame.

### ComfyUI and the machine

- **Before each GPU run:** GPU 291 MiB, 35 GB available, no other project.
- **ComfyUI** was up 55 min: lowest available RAM 31.7 GB, VRAM peak 32.0 GB, the guard never tripped. Stopped
  after: 35 GB, GPU 291 MiB.
- **Blender:** three previews and three probe renders (each about 3.3 min: the scene, the solve, then the renders).
- **GPU time in all:** about 1 h 15 min.

### For `ai_changes`

- **FLUX.2 [dev] tiled keys, bodies at 0.75 and 0.85** (effective 0.45 and 0.51, people 3.5 times the key's size):
  - **Layout:** held, and every person in place.
  - **Look:** kept the render's.
  - **Skin:** on wide_entrance at 0.85, lightened one dark-skinned woman's face (E02a's follow).
  - **Focus:** sharpened faces the camera-real shot had defocused.
- **FLUX.2 tiled keys at an effective 0.75 on the bodies (F\*):**
  - redrew a light-skinned woman as a different, paler, red-haired woman (W04b's follow);
  - turned a man in shadow into a different, older, lit man (W07a's lead);
  - began to fuse a raised hand.
- **FLUX.2 one pass at b_s50p's settings on the camera-real frames (E):** close to the Blender frame, as on
  wide_entrance.

### Outputs

- **Blender:**
  - `renders/m4/crowd/probe_c/<camera>/`: `final_{1x,2x}.png` (+ `_grain` on the camera-real ones),
    `albedo_2x.png`, `ids_{1x,2x}_*`, `skin_{1x,2x}_*`, `main_1x_*`, `people.json`, the tiles' maps and reports;
  - `blender_probe.json`, `occlusion.json`, `skin.json`;
  - `preview/` (the candidate framings).
  - Regenerate with `M4_TAKE_DIR=take_b4 OMP_NUM_THREADS=2 blender -b --factory-startup -t 4 --python
    blender/m4_crowd_take.py -- --render --what probe --samples 96`.
- **Generated:**
  - `assets/gen/m4/probe_c/<camera>_onepass_s52.png`;
  - `<camera>_tiles_b{75,85}[_d88]_s52_{1x,2x}.png` (+ `_grain`);
  - every tile's input, map and output in `tiles/` (300 MB).
- **Sheets:** `review/m4_probe_c_cells.jpg`, `review/m4_probe_c_sheet_{wide_entrance,balcony_28,floor_28}.jpg`,
  `review/m4_probe_c_dark_faces_{...}.jpg`.
- **Scripts:**
  - `blender/m4_crowd_take.py`:
    - the ID renders generalised (`ids_setup`, `render_skin` with sizes, folders, the hall's landmarks' code, one
      couple alone);
    - each person's skin texture, hair and clothes meshes;
    - `render_probe` (`--what probe`, `--probe-preview`).
  - `scripts/m4/probe_c.py` (occlusion, people, onepass, tiles, grain, skin, sheets) and `scripts/m4/probe_c_util.py`.
- **Config:** `crowd.probe_c` (cameras, look, tiles, grain); seeds `m4_probe_c` [52].
- **Prompts:** every key and tile prompt, seed and map, 92 entries in `log/prompts/m4_look.md`.

### Open questions (part C)

57. **Neither option makes the crowd photographic.**
    - The camera-real shot fixes the room's look, not the people's.
    - Tiles hold everyone but copy the render up to 0.51 effective. Freed further (0.75 effective), FLUX starts
      replacing people and their skin tones, even with each person named in the prompt.
    - What's left from decisions 53:
      - (3) video in tiles, which wouldn't help: the keys are the limit;
      - (4) a different video or crowd model;
      - or accept a camera-real Blender shot with render-like people for the packed wides.
    - Which does the human want?
58. **If the camera-real look is kept for any wide,** which framing?
    - `floor_28` is the brief's view but needs W00a moved for a 2 m crew space.
    - `balcony_28` has bulbs across the main couple.
    - The take's own camera hides 44.5% of the couple at the turn.
59. **The tiled composite's light rims** round pasted people, and FLUX sharpening defocused faces: worth fixing (a
    wider feather; masking the tiles' maps by the depth of field) only if tiles go on.

## Packed floor, part C2 (decisions 55: FLUX.2 [dev] as an editor on part C's tiles)

Frame 1720, the 2× Blender renders of `wide_entrance` and `balcony_28`, five of part C's small tiles per camera (704 px
of the 2× frame run at 1216 px). `scripts/m4/probe_c2.py`; config `crowd.probe_c2`; seeds `m4_probe_c2` [53, 54].

**Plainly: no variant gives a photograph of the same people.** I stopped after the tiles; there is no composited
key. Each variant fails a different way:

| variant | photograph? | people in place? | people the same? | skin |
|---|---|---|---|---|
| V1, from empty noise | Yes: a bright flash photograph of an older crowd | Not on wide_entrance; partly on balcony_28 | No: a new crowd from the per-person list, at its words | Not measurable on wide_entrance (people moved); on balcony_28, faces relit and recoloured |
| V2, render latent at 0.75 | No: the render, slightly brighter | Exactly | Yes | Mostly held |
| V1L, lighter instruction | No: a bright, saturated, clean CG image | Exactly | No: some faces redrawn, and her references pasted in as a new person | Many faces relit, lighter or darker |

**V1** (the instruction from empty noise):
- **On `wide_entrance`** it draws a new picture from the prompt's list of people: a bright, flash-lit, saturated
  photograph of an older crowd in the colours the list names. Nobody stays in place (0–1 of 10–63 people per tile
  found within 4 px). In her tile the camera even moves to floor level.
- **On `balcony_28`'s high, floor-filled tiles** it keeps most positions (36–39 of 38–43 within 4 px). It relights
  and recolours everyone, though: the haze and bulbs are gone, the clothes are the list's colours, and faces and
  hair are redrawn (12–18 skin flags a tile).

**V2** (the same reference and instruction, with the render's own latent at denoise 0.75 and no map):
- **Placement:** every person in place (median shift 0.1 px, edges within 1 px).
- **Look:** the render with slightly brighter faces. In 10 tiles and 2 second seeds, no tile reads as a photograph.
- **Skin flags:** 0–2 a tile, except `balcony_28` t07 with 9: small, dim, hazy faces where the measure is noisy. By
  eye that tile is the render.

**V1L** (the lighter instruction, "make it look like a photograph, change nothing else", from empty noise):
- **Placement:** every person kept in place (median 0.2–0.4 px).
- **Look:** relit flat and bright, with saturated colour and the haze gone. It looks more like a clean CG image than
  a photograph.
- **Faces:** some are redrawn as other people (`room:bal_table_e3`, `bal_crowdp_11`), and many are lighter or
  darker (12–23 flags a tile).
- **In both of her tiles,** the Follow's references (images 2 and 3) are pasted in as a new, large woman facing the
  camera. On `wide_entrance` she replaces a dancer in the foreground; on `balcony_28` she stands among the dancers.
  Her facing, her place and the dance are all lost.

### The runs, and what they measure

Placement: phase correlation of gradients in each person's box (+24 px), Blender tile against output; a person counts
as found with a peak ≥ 0.08 and a shift under 200 px. Skin: the skin check on each face, shifted by that placement
(`renders/m4/crowd/probe_c2/measure.json`).

| tile | why | V1 s53 placed / flags | V2 s53 placed / flags | V2 s54 placed / flags | V1L s53 placed / flags |
|---|---|---|---|---|---|
| wide t14 | nearest faces | 0/10 / 8 | 10/10 / 1 | 10/10 / 2 | 10/10 / 2 |
| wide t06 | middle group | 0/55 / – | 55/55 / 1 | | 55/55 / 12 |
| wide t07 | far group | 1/62 / – | 62/62 / 0 | | |
| wide t11 | main couple | 0/56 / 22 | 56/56 / 0 | 56/56 / 1 | 56/56 / 23 |
| wide t12 | mixed-role couple, dark-skinned people (C0, E02a's follow) | 0/63 / – | 63/63 / 0 | | |
| balcony t12 | nearest faces | 39/43 / 14 | 43/43 / 0 | | |
| balcony t06 | middle group | 0/14 / 6 | 14/14 / 1 | | |
| balcony t07 | far group, dark-skinned people | 36/38 / 18 | 38/38 / 9 | | |
| balcony t13 | main couple | 0/43 / 0 | 43/43 / 0 | | 43/43 / 17 |
| balcony t14 | mixed-role couple (E04a) | 37/43 / 12 | 43/43 / 2 | | 42/43 / 19 |

"–": no face could be measured, the people having moved.

**Not run, against the hour:** the second seed for V1 and V1L, and V2's second seed on all but two tiles. I cut the
queue twice when the pattern was clear:
- V1 replaced or relit everyone on every tile;
- V2 copied the render on every tile;
- V1L relit and redrew, and put her in as a new person.

The 27 runs are V1 ×10, V2 ×12 and V1L ×5. The prompt log has 29 entries: two are runs I interrupted in ComfyUI
during the reshuffle and that left no output (`wide_entrance` t14 V2 s54's first try, made again later, and t07 V1L
s53).

**Her facing and the roles:**
- **V2:** her facing, C0 (a woman leading a man), E02a's follow and E04a (two men) as in Blender.
- **V1:** none of them survives.
- **V1L:** they hold where she isn't pasted in, but her own tile fails (above).

**Hands:**
- **V2:** the render's hands.
- **V1:** new, plausible hands on new people.
- **V1L:** cleaner, CG-like hands. No objects in any.

### ComfyUI

- **Before:** GPU 291 MiB, 35.5 GB available, no other process.
- **During:** up 46 min. Lowest available RAM 32.0 GB, VRAM peak 31.6 GB, the guard never tripped.
- **Each run:** about 85 s; 120–160 s with her references.
- **Stopped:** 35 GB, GPU 291 MiB.

### For `ai_changes`

- **FLUX.2 [dev] edit, the Blender tile as reference from empty noise (V1):**
  - on `wide_entrance` tiles, drew a new crowd: a flash-lit photograph of other, mostly older people, in the colours
    the prompt named, nobody in place;
  - in her tile, moved the camera to floor level;
  - on `balcony_28` tiles, kept positions but relit and recoloured everyone, with faces redrawn.
- **FLUX.2 edit with the render's latent at 0.75 (V2):** returned the render, everyone in place, slightly brighter.
- **FLUX.2 edit with "change nothing else" (V1L):**
  - kept positions, but relit everything flat and bright, saturated colour and dropped the haze;
  - redrew some faces as other people and lightened or darkened many;
  - in both of her tiles, pasted the Follow's reference in as a new, large woman facing the camera, replacing a
    dancer on `wide_entrance`.

### Outputs

- **Tiles:** `assets/gen/m4/probe_c2/<camera>/t<NN>_{V1,V2,V1L}_s{53,54}.png`.
- **The picks and measures:** `renders/m4/crowd/probe_c2/tiles.json`, `measure.json`.
- **Sheets:**
  - `review/m4_probe_c2_<camera>_t<NN>.jpg`: the Blender tile and every output at full run size, with placement and
    skin flags;
  - `review/m4_probe_c2_<camera>_faces.jpg`: 2× crops of every dark-skinned face and every near face, Blender | each
    output, with the skin numbers.
- **Script:** `scripts/m4/probe_c2.py` (pick, gen, measure, sheets).
- **Config:** `crowd.probe_c2`; seeds `m4_probe_c2` [53, 54].
- **Prompts:** each prompt and seed verbatim in `log/prompts/m4_look.md` (29 entries, two of them the interrupted
  runs).

### Open questions (part C2)

60. **FLUX.2 [dev] can't do this edit on our tiles.**
    - From noise it makes a photograph of someone else's dance.
    - From the render it returns the render.
    - Told to change nothing, it relights, redraws faces and pastes the reference person in.
    - That closes FLUX.2 as the crowd's restyler. Question 57 (a different crowd or video model, or a camera-real
      Blender wide with render-like people) goes to the human as decisions 55 planned.
61. **An open sub-question, if a model is tried next:** V1's photographs came from the per-person list. A model that
    follows a layout (depth or pose control from scratch, with a list like that) might give real people in our
    places; the brief's identity and skin rules would still need checking per person.

## Packed floor, part D (decisions 57: FLUX.2 [dev] from empty noise under the Fun ControlNet Union)

Stills at 1720, part C2's ten tiles (wide_entrance and balcony_28 at 2×, 704 px tiles run at 1216 px).
`scripts/m4/probe_d.py`; config `crowd.probe_d`; seeds `m4_probe_d` [55, 56]. The node pack loaded on ComfyUI v0.42.1
and patched only within its own runs, with no refusal. Neither ComfyUI nor the pack was edited.

**Plainly: no variant passes, so there is no composited key and no identity probe at 1736.**
- **Depth, edges, and pose with depth (D2, D3, D4)** give tiles that read as photographs of a social dance in an old
  ballroom. The people stand where the Blender people stand, in open West Coast Swing holds with joined hands.
- **But everyone is recast.** The per-person list doesn't bind to positions, so each place gets someone else, with a
  different sex, age, hair, clothes and skin tone, differently on each seed:
  - About half of the dark-skinned people in the two tiles checked by eye come out light-skinned; light-skinned
    people come out dark too.
  - The skin check flags 62–67% of faces (b_s46: none).
- **Pose alone (D1)** isn't followed: it draws its own crowd, framing and embraces.

### The control images (from the Blender build, never from a generated key)

- **Sources:** `blender/m4_crowd_take.py --render --what pose` (`render_pose`), 140 s:
  - every person's OpenPose points at 1720 and 1736 (`renders/m4/crowd/probe_d/keypoints_<frame>.json`): COCO-18
    from the bones, the face points from the head bone's frame oriented by the shoulders (so facing reads), and
    21-point hands from the finger bones;
  - mist depth at 2× per camera, near 0.5 m to far 45 m, 16-bit (`<camera>/depth_2x_<frame>.png`).
- **pose:** skeletons in OpenPose's colours and stick style, far to near.
  - Each joint is drawn only where the person shows in part C's whole-person ID render, so hidden limbs aren't drawn.
  - Hands are drawn only for people at least 140 px tall.
- **depth:** relative inverse depth (MiDaS's kind: the near spread, the room compressed), normalised in the tile
  (1st–97th percentile, so a near bulb strand can't take the range).
- **edges:** white on black, from renders with no CG texture: the whole-person and skin ID boundaries, the depth's
  edges, and the flat-lit colour render's boundaries blurred first (so stripes and knit don't draw).
- `controls/t<NN>_{pose,depth,edges}.png` per camera; `_pose_nomain` for her tile (b).

### The runs

- **The graph:** FLUX.2 [dev] fp8 from EmptyFlux2LatentImage at the run size, full denoise, 28 steps, guidance 4.
  `Flux2FunControlNetLoader` (the 2602 checkpoint) feeds `Flux2FunControlNetApply`, chained twice for D4.
- **Strength 0.75,** the middle of the pack's README and the model card's 0.65–0.80.
- **Prompt:** "A photograph taken at a crowded social dance night in a faded old ballroom, with a real camera in the
  hall's own light: real skin with pores and sheen, real hair, real fabric with creases and folds, nothing
  computer-generated. In this part of the picture:" part C's per-person list (skin tone, hair, clothes, roles), the
  room's line and the guardrails.
- **Her tile:**
  - (a) her line, and the Follow's references as ReferenceLatent;
  - (b) her couple left out of the pose image and the list, then pasted whole from part C's 0.35 key.
- **Counts:** 86 runs, every one verbatim in `log/prompts/m4_look.md`:
  - D1: 12 at 0.75 on seed 55, and 2 at 1.0 (the step up, since people drifted);
  - D2, D3, D4: 24 each, two seeds.
- **Speed:** 50–65 s a tile, 120 s with her references.
- **Machine:** ComfyUI up 1 h 39 min. Lowest available RAM 21.5 GB, VRAM peak 32.0 GB, the guard never tripped; the
  8 GB control model fit without the low-VRAM mode.
- **Not run (no variant passed):** D1's second seed, the composite, and the 1736 identity probe.

### Placement

`probe_d.py people`:
- **The measure:** rtmlib's YOLOX finds people in each output, as `hand_check`. Each Blender person at least 120 px
  tall is matched by IoU, and RTMW's shoulders, hips, knees and ankles are compared with the rig's projected joints.
  A person is in place at IoU ≥ 0.5 and joints within 15% of their height.
- **Its own ceiling:** on the Blender tiles themselves the detector finds only 40% of people that way (dense,
  overlapping crowds), so 40% is the baseline, not 100%. Part C2's gradient correlation can't match a render to a
  photograph; it is kept in `measure.json` for its edge distances only.

| variant | outputs | in place | Blender tiles' own rate | extra people found |
|---|---|---|---|---|
| D1 pose, 0.75 | 12 | 9% | 40% | 255 |
| D1 pose, 1.0 | 2 | 42% | 45% | 11 |
| D2 depth | 24 | 46% | 40% | 58 |
| D3 edges | 24 | 42% | 40% | 89 |
| D4 pose + depth | 24 | 51% | 40% | 60 |

- **D2–D4 hold the layout** as well as the measure can tell: people where the Blender people are, the dance's open
  holds and joined hands drawn. The table per tile and seed is `renders/m4/crowd/probe_d/people.json`.
- **D1 at 0.75** draws its own crowd in closed embraces, with a new framing (on wide_entrance t11, a balcony and a
  crowd seen from below).
- **D1 at 1.0** follows the skeletons on `balcony_28` t12 (21 of 43 in place) but not on wide_entrance t14.
- **The room** is redrawn in every variant as another, more ornate ballroom: gilded balconies, arched windows, peeling
  plaster, chandeliers. The control holds its masses, not its look.
- **On the far tiles** some far people are drawn as balcony wall (`m4_probe_d_wide_entrance_dark_t12.jpg`, the far
  rows).

### Who they are, and skin

**The skin check (decisions 50's bars, on each face at its Blender place):** flags 62% (D1), 67% (D2), 65% (D3) and
66% (D4) of measured faces.

**By eye**, on every dark-skinned face in wide_entrance t12 and balcony_28 t12, D2 and D4 at both seeds
(`review/m4_probe_d_{wide_entrance,balcony_28}_dark_t12.jpg`):
- **Balcony_28:**
  - W09a's follow, W09a's lead and W10a's follow come out light-skinned in all four.
  - W09b's lead and W10a's lead in three.
  - W05a's follow, W06b's follow and W07a's follow in two (a bald older white man where a dark-skinned woman
    stands, in two of them).
- **Wide_entrance:**
  - E04a's lead and E06a's follow are drawn light in two of four.
  - E02a's follow in two.
  - The far rows are partly architecture.
- **Light-skinned people drawn dark-skinned** occur too: E04a's follow, a light-skinned man in Blender, is a
  dark-skinned man in D2.
- **Sex, age, hair and clothes** follow the list loosely, not by position.
- **The skin rule fails in every D variant.**

**Roles** (`review/m4_probe_d_roles.jpg`):
- **wide_entrance E04a** (two men): two men in five of six D2–D4 outputs, but the follow, light-skinned in Blender, is
  dark-skinned in most.
- **balcony_28 E04a:** behind the bulb in Blender, and a man with a woman in most outputs.
- **C0** isn't in the picked tiles.

**Her** (`review/m4_probe_d_her.jpg`):
- **(a) with her references:**
  - Part C2's failure (the reference pasted in as a large woman) doesn't recur.
  - But the woman at her place isn't her. On wide_entrance she is a woman with a blonde ponytail in pink. On
    balcony_28 she has long dark-brown hair in a maroon top, with a grey-haired partner, not Lead 2.
  - Her facing (away and side-on at 1720) is kept.
- **(b) pasted from part C's key:** the pasted couple stays a render, dull and grey in a bright photograph, and as hazy
  grey ghosts on balcony_28. It reads as two composited figures.

**Hands:** plain hands in every crop checked, no objects. The joined holds read as hands.

### Verdict, per variant

| variant | photograph? | in place? | people the same? | skin |
|---|---|---|---|---|
| D1 pose | yes | no | no | fails |
| D2 depth | yes | yes | no: recast by position, differently per seed | fails |
| D3 edges | yes | yes | no | fails |
| D4 pose + depth | yes | yes (the best, 51%) | no | fails |

Her tile: (a) not her; (b) a render pasted into a photograph.

### For `ai_changes`

- **FLUX.2 [dev] with the Fun ControlNet Union (2602) from empty noise:**
  - **Depth, edges, and pose with depth (strength 0.75)** drew photographs of a dance in an old ballroom with people in
    the Blender people's places and holds. Each person was recast: sex, age, hair, clothes and skin tone taken from
    the prompt's list in no fixed order, lightening about half the dark-skinned dancers checked and darkening some
    light-skinned ones.
  - **The hall** was redrawn as a different, more ornate ballroom, and some far dancers as wall.
  - **Pose alone (0.75)** was ignored: its own crowd in closed embraces and its own framing. At 1.0 it was followed on
    one balcony tile.
  - **With the Follow's references** it drew a different woman at her place (not pasted in large, as in C2).

### Outputs

- **Controls:** `renders/m4/crowd/probe_d/keypoints_{1720,1736}.json`, `<camera>/depth_2x_{1720,1736}.png`,
  `<camera>/controls/`.
- **Tiles:**
  - `assets/gen/m4/probe_d/<camera>/t<NN>_<variant>[a|b]_st<strength>_s<seed>.png`, with `_comp` for her tile (b);
  - `baseline/`: the Blender tiles as the measure's control;
  - 228 MB, regenerable.
- **Measures:** `renders/m4/crowd/probe_d/people.json` (placement), `people_baseline.json`, `measure.json` (skin and
  edges).
- **Sheets:**
  - `review/m4_probe_d_<camera>_t<NN>.jpg`: Blender, the three controls, and each output raw and with the pose
    skeleton over it, at half the run size;
  - `review/m4_probe_d_<camera>_faces.jpg`: every dark-skinned face and the near faces, 2×, with skin numbers;
  - `review/m4_probe_d_{wide_entrance,balcony_28}_dark_t12.jpg`: the by-eye skin pass;
  - `review/m4_probe_d_her.jpg`, `review/m4_probe_d_roles.jpg`.
- **Scripts:**
  - `scripts/m4/probe_d.py` (controls, gen, measure, people, sheets);
  - `blender/m4_crowd_take.py` (`--what pose`: `pose_points`, `render_pose`, `probe_camera`).
- **The local node schema** (`cache/comfy_schema.json`, git-ignored) was regenerated with
  `CUDA_VISIBLE_DEVICES= ~/ComfyUI/.venv/bin/python -I scripts/comfy_schema.py cache/comfy_schema.json`, so the new
  nodes validate.
- **Config:** `crowd.probe_d`; seeds `m4_probe_d` [55, 56].

### Open questions (part D)

62. **Structure control solves placement, not identity.**
    - FLUX.2 under depth and edges draws a photographic packed floor in our layout, but who stands where is the
      model's choice, and skin tone moves freely.
    - Binding each person's description to their place would need regional prompting or per-person masks in the
      control (not in this node pack), or each person drawn in their own small tile (part C's people-whole tiling,
      each a single person under the control). Both are untested, and the identity across 121 frames would remain.
    - Does the human want that tried, or decisions 56's option 1 (a camera-real Blender wide with render-like
      people)?
63. **Her, in any generated wide,** needs her own handling. Under the control with her references the model draws
    another woman, and pasting part C's render-like couple into a photograph doesn't match. A photographic her would
    need the same per-person binding.

## Packed floor, part D2 (decisions 58: part D's controlled FLUX.2 with colour tied to place)

Frame 1720. Three of part D's tiles: `wide_entrance` t12 (the mixed-role and dark-skinned tile, with the screen and
arch), `balcony_28` t12 (the nearest faces) and `wide_entrance` t07 (the far group). `scripts/m4/probe_d2.py`; config
`crowd.probe_d2`; seeds `m4_probe_d2` [57, 58].

**Plainly: no variant passes, so there is no full key and no 1736 probe.** The blurred colour does three things:
- **It ties tone, sex, hair and clothes to place for the near, well-lit people on `wide_entrance`:**
  - the older dark-skinned man in teal with grey hair;
  - the dark-skinned woman with her hair tied back, in a grey top and lilac trousers;
  - the dark-skinned man in a dark top nearest the camera.
  Each stands where Blender has them, in the same tone and clothes, in every E variant and both seeds.
- **It brings back the hall's light,** with no return of the render's CG look:
  - E1 at denoise 0.92 matches the Blender tile's brightness (median L* 17.1 against 15.5 on `wide_entrance` t12;
    part D's D2 was 23.9);
  - warm (b* 18 against 18);
  - it reads as a dim, warm photograph lit by string lights and sconces.
- **It doesn't hold the far crowd, the hazy balcony, or the hall:**
  - **On `wide_entrance`** the far rows' heads become string lights and wall (the blurred arch bulbs and screen read
    as a field of bulbs). Where far people are drawn, light-skinned faces appear where Blender's are dark (W09a's
    lead, W10a, E10a's lead).
  - **On `balcony_28`** the camera-real haze and dark make the colour source a brown wash. About half the
    dark-skinned dancers still come out light-skinned: W05a's lead, W06b's follow and lead, W09a's lead and W10a's
    lead in most outputs.
  - **The screen and the arch** are replaced by windows, curtains and chandeliers in every briefed variant.
  - **One diagnostic beyond the brief (E1H),** with the landmarks held, keeps the screen and the arch's bulb columns.

### The colour source and the variants

**Source:** each tile's input from part C (final_2x cropped and scaled to the 1216 px run size; final_2x for both
cameras, as briefed), with a Gaussian blur of σ 18 and 36 px (1.5% and 3% of the run size). Saved as
`renders/m4/crowd/probe_d2/blur/<camera>_t<NN>_g{18,36}.png`.

**E1** (the blurred tile as the init latent, no map; part D's depth control at 0.75, or pose then depth):
- depth: denoise 0.85 and 0.92 × σ 18 and 36;
- pose with depth: denoise 0.92, σ 18.

**E2** (empty noise; the blurred tile as a second control image, the union model's tile mode, at 0.75, chained with
depth at 0.75): σ 18 and 36.

**E1H** (the diagnostic): E1 depth at 0.92, σ 18, with the hall's landmarks taken sharp from the Blender tile in the
init and held at 0.5 in a denoise map (`crowd.probe_d2.hall_map`), which is 0.46 in effect.

**Prompt:** part D's, the light as the hall's own: "A photograph taken without flash at a crowded social dance night in
a dim old ballroom at night, lit only by strings of warm bulbs, wall sconces and a chandelier: warm, faded colour, deep
soft shadows, faces lit warm from the side by the bulbs, a little haze in the air; real skin…", then part D's
per-person list, the room's line and the guardrails.

**Runs:**
- Round one: all seven variants, seed 57, on the three tiles.
- Round two: seed 58 for E1 (depth, 0.92, σ 18) and E2 (σ 18) on the three tiles, and E1H on `wide_entrance` t12 at
  both seeds.
- 29 runs in all, each verbatim in `log/prompts/m4_look.md`.
- ComfyUI up 29 min: lowest available RAM 18.4 GB, VRAM peak 31.9 GB, the guard never tripped.

### Results

| | `wide_entrance` t12 | `balcony_28` t12 | `wide_entrance` t07 (far) |
|---|---|---|---|
| **In place** (Blender tile's own: 17 / 16 / 17) | E1 0.92: 14–18/53; E2: 19–21; E1 pose: 23; E1H: 14–16; part D D4: 22–30 | E1 0.92: 24–25/43; E2: 26–28; part D: 27–32 | E1 0.92: 15–16/52; E2: 16–21; part D: 19–24 |
| **Skin flags, all faces** | 25–32 of 39 (part D 26–29) | E1 0.85: 7–10 of 30; E1 0.92: 14–19; E2: 20–22 (part D 23–26) | 20–28 of 39 (part D 25–32) |
| **Light: median L*, b*** (Blender 15.5, 17.7 / 21.9, 21.3 / 12.9, 13.8) | E1 0.92: 17.1, 18.3; E1H: 14.0, 17.6; E2: 9.0, 10.8 (part D D2: 23.9, 25.8) | E1 0.92: 21.7, 26.9; E2: 17.9, 23.7 (D2: 26.2, 28.7) | E1 0.92: 13.9, 18.2; E2: 8.0, 10.9 (D2: 21.2, 23.5) |

**Placement:**
- E1 at 0.85 is soft, like a defocused photograph, and the detector misses people in it.
- E1 at 0.92 and E2 are about part D's level.
- On `wide_entrance` t12 the far rows are missing (bulbs).

**The skin check's counts mislead here:**
- **On `wide_entrance` t12** most of the flagged dark faces are far heads replaced by bulbs and wall.
- **On `balcony_28`** the Blender faces are all much the same brown in the haze, so the check is weak there. By eye
  about half the dark-skinned dancers come out light (`review/m4_probe_d2_balcony_28_t12_dark.jpg`).

**By eye on every dark-skinned face** (`review/m4_probe_d2_<camera>_t<NN>_dark.jpg`, Blender | part D D4 | each
output):
- **`wide_entrance` near rows** (E01a, E02a's follow and lead, E03a, E04a): kept dark-skinned in E1 0.92, E1H and E2
  at both seeds.
- **The far rows** (C3, E07a to E13a, W09a to W13b): mostly bulbs or wall. Where faces are drawn, several are light
  (W09a's lead, W10a's follow, E10a's lead).
- **`balcony_28`:**
  - kept: W05a's follow, W07a's follow and lead, W09b's lead (most outputs);
  - lightened: W05a's lead, W06b's follow and lead, W09a's lead, W10a's lead.

**Who they are and the roles:**
- **Near on `wide_entrance`:** sex, hair, clothes and tone as Blender. E04a reads as two men in the near outputs.
- **Elsewhere:** recast as in part D.

**The hall:**
- **Every briefed variant** replaces the screen and the arch on `wide_entrance` t12 with a wall of windows, curtains,
  sconces and a chandelier, and strings of bulbs across the far floor.
- **E1H keeps the screen and the arch's bulb columns where they belong,** with the far crowd under them. The clock
  isn't in these tiles.

**The look:**
- **E1 at 0.92, E2 and E1H** read as dim, warm photographs. The render's CG look doesn't come back.
- **E1 at 0.85** is a soft, smeared photograph.
- **Against part D's same tiles,** the faces are fewer and softer in the dark, and the light is the hall's, not an
  event photographer's.

**Her and hands:**
- Her tile wasn't in this round.
- Plain hands in the crops checked, no objects.

### For `ai_changes`

- **FLUX.2 [dev] under the Fun ControlNet Union with a blurred Blender tile as the init at denoise 0.92 (E1),** or as
  a tile-mode control (E2):
  - kept the near, well-lit dancers' tone, hair and clothes in place on `wide_entrance`;
  - drew the hall's dim, warm light;
  - replaced the far dancers' heads with strings of bulbs, and the screen and arch with another hall's wall;
  - on the hazy `balcony_28` tiles, still lightened about half the dark-skinned dancers.
- **With the landmarks held in the init and a map (E1H):** kept the screen and the arch's bulb columns; the far crowd
  under them was redrawn with light-skinned faces where Blender's are dark.

### Outputs

- **Tiles:** `assets/gen/m4/probe_d2/<camera>/t<NN>_<variant>_st75_s{57,58}.png` (29, 50 MB).
- **Colour sources:** `renders/m4/crowd/probe_d2/blur/`, including E1H's init and map.
- **Measures:** `renders/m4/crowd/probe_d2/measure.json`, `people.json`, `light.json`.
- **Sheets, each under 1 MB:**
  - `review/m4_probe_d2_<camera>_t<NN>.jpg`: Blender, the two colour sources, part D's D2 and D4 at seed 55, and every
    output with its placement, skin flags and L*;
  - `review/m4_probe_d2_<camera>_t<NN>_dark.jpg`: every dark-skinned face, Blender | part D D4 | each output.
- **Scripts:**
  - `scripts/m4/probe_d2.py` (blur, gen, light, sheets);
  - `scripts/m4/probe_d.py`'s measures, now reading and writing another run's folders (`PROBE_D_GEN`).
- **Config:** `crowd.probe_d2`; seeds `m4_probe_d2` [57, 58].

### Open questions (part D2)

64. **Colour tied to place works where the colour is legible:** near, lit dancers on `wide_entrance`. It fails where
    the source is dim, hazy or far, which is most of a packed wide.
    - A clearer colour source than final_2x might carry the tone into the haze and the far rows: the flat-lit render
      (`albedo_2x`) graded to the hall's light, or the skin ID render's tones.
    - Holding the landmarks (E1H) keeps the hall.
    - Both together are untested. Worth one more short round before the human decides between per-person generation
      and decisions 56's option 1?
65. **The far rows turning into strings of bulbs** comes from the blurred arch and screen. With the landmarks held
    (E1H) the far crowd is drawn, but recast. The far third would still need its own colour source.

## Packed floor, part D3 (decisions 59: a clean colour source, the hall held, the far rows closer up)

Frame 1720, seeds 57 and 58 (`m4_probe_d3`, the same as D2's by the brief). Tiles: `wide_entrance` t12,
`balcony_28` t12, and the far tile `wide_entrance` t07 rendered at 4×. `scripts/m4/probe_d3.py`; config
`crowd.probe_d3`.

**Plainly: no tile passes, so there is no full key.** The 1736 identity probe was run afterwards, on the
coordinator's request (below).

- **The clean colour source changes little at denoise 0.92.** Each D3 output on the same seed is close to D2's E1 0.92
  (on `balcony_28` near-identical). The seed's noise, not the low-passed colour, decides most people's tone and look.
  - **Seed 57:** on `wide_entrance` t12 the near dancers are themselves as in D2, and the far rows are again strings of
    bulbs (no landmark hold) or another hall's wall.
  - **Seed 58:** on the same tile, two near-middle dark-skinned dancers (E04a's lead, E06a's follow) come out as
    light-skinned men.
- **The hall holds wherever the landmarks are held (E1H).** In the 4× far quarters it is a photograph of our hall:
  - the arch with its bulbs;
  - the screen under it;
  - the string lights;
  - a chandelier.
  It is the first photographic version of the room. In the dancers' quarters FLUX still adds windows, curtains and
  sconces round the held landmarks.
- **The far rows at 4×:**
  - People there are now big enough to be drawn as photographs: about the size of t12's middle rows.
  - **They are recast:** most far dark-skinned dancers come out light-skinned or as other people (W09a's lead, W10a's
    lead, W11a's lead, W12b's follow and others; `review/m4_probe_d3_wide_entrance_t07q2_dark.jpg`).
  - **One quarter's light misses on seed 57,** much brighter than Blender: L* 17.3 against 9.9.
- **`balcony_28`:** about half the dark-skinned dancers still come out light on seed 57; seed 58 changes which ones
  (W05a's lead light on 57, dark on 58; W09a's follow the reverse). The haze and defocus put back after generation
  match the camera-real frame's look, but don't change who anyone is.

### The colour source (`probe_d3.py source`; every stage in `renders/m4/crowd/probe_d3/source/`)

**1. Clean renders** (`blender/m4_crowd_take.py --render --what clean`, `render_clean`, 176 s):
- the same cameras and lights, no haze, no depth of field, motion blur kept;
- `wide_entrance` at 2× with the take's look, at 1720 and 1736;
- `balcony_28` at 2× with part C's camera-real look.

**2. The far tile at 4×:** a border render of t07's area: clean, skin ID, whole-person ID with the landmarks, depth
and flat-lit colour. It is cut into four 704 px sub-tiles of the 4× frame, run at 1216 px, so people are twice part
D2's size there.

**3. Skin painted flat** with each person's own tone:
- **Source of the tone:** their median colour in the clean render, if at least 30 px of skin with median L* ≥ 15;
  otherwise their flat-lit texture tone times the region's hall grade (the median ratio clean ÷ flat-lit over the
  well-lit skin, about R 0.6, G 0.45, B 0.22).
- **Split:** from the clean render for 31 of 68 people (`wide_entrance` t12), 21 of 40 (`balcony_28`), 20 of 38 and
  14 of 36 (the far quarters with people); the rest from the graded texture tone.
- **Per person:** `_paint.json` per spec gives the source used and the colour.

**4. Blurred** at σ 18 px at the run size.

**5. For E1H:** the landmarks sharp from the clean render in the init, held at 0.5 in a map.

**6. The depth control:** part D's normalisation, from the 2× depth (or the 4× border depth for the far tile).

### The runs

- **E1** (the blurred source as the init at 0.92, depth 0.75) and **E1H**, seeds 57 and 58:
  - on `wide_entrance` t12, `balcony_28` t12, and the far quarters with people (t07 q2, q3);
  - the far quarters without people (q0, q1, the hall): E1H, seed 57.
- **Prompt:** D2's (the hall's dim, warm light); in the far quarters, the per-person list of the people whose 2× box
  falls in the quarter.
- **Two diagnostics beyond the brief, seed 57,** on `balcony_28` t12 and the far quarter q2:
  - **E1d85:** denoise 0.85;
  - **E1N:** the per-person list replaced by "couples of many ages and skin tones…, each person exactly as the colours
    under them show".
- **Counts:** 22 runs, each verbatim in `log/prompts/m4_look.md`.
- **Machine:** ComfyUI up 18 min, then 3 min for the diagnostic. Lowest available RAM 19.9 GB, VRAM peak 31.7 GB,
  the guard never tripped.

**`balcony_28` haze back** (`probe_d3.py haze`): per depth bin, a fit of the camera-real frame against the clean one
(low-passed; `haze_fit.json`), and a depth blur from the lens (28 mm, f/1.4, focus 12.0 m). Applied to each
generated tile (`*_haze.png`).

### Results

**Skin check against the clean render, flags of measured faces (dark-skinned flagged):**

| tile | D2 E1 0.92 s57 | E1 s57 | E1 s58 | E1H s57 | E1H s58 | E1d85 s57 | E1N s57 |
|---|---|---|---|---|---|---|---|
| `wide_entrance` t12 | 27/40 (16/21) | 29/40 (16/21) | 29/40 (16/21) | 26/40 (13/21) | 28/40 (17/21) | – | – |
| `balcony_28` t12 | 16/30 (10/18) | 16/30 (9/18) | 17/30 (9/18) | 16/30 (8/18) | 17/30 (9/18) | 10/30 (3/18) | 14/30 (8/18) |
| `balcony_28` t12 + haze | – | 13/30 (7/18) | 18/30 (10/18) | 13/30 (6/18) | 17/30 (9/18) | 5/30 (0/18) | 17/30 (9/18) |
| far t07 q2 (4×) | – | 19/26 (10/12) | 21/26 (11/12) | 18/26 (10/12) | 20/26 (11/12) | 16/26 (9/12) | 20/26 (11/12) |
| far t07 q3 (4×) | – | 21/28 (11/15) | 15/28 (6/15) | 19/28 (10/15) | 15/28 (6/15) | – | – |

The check counts far heads drawn as bulbs or wall as flags. By eye is the decision.

**By eye, every dark-skinned face** (`review/m4_probe_d3_<spec>_dark.jpg`: Blender clean | D2 E1 0.92 s57 | each D3
output):
- **`wide_entrance` t12:**
  - **Near rows:** E01a, E02a's follow and lead, E03a and E04a are kept on seed 57, as in D2. On seed 58, E04a's
    lead and E06a's follow are light-skinned men.
  - **Far rows:** bulbs (57) or recast (58).
- **`balcony_28` t12:**
  - **Kept dark on both seeds:** W05a's follow, W07a's follow and lead, W09b's lead, W10a's follow.
  - **Light on one seed or both:** W05a's lead (57), W06b's follow and lead (57), W09a's follow (58), W09a's lead
    (57), W10a's lead (both).
  - **E1d85 (0.85)** keeps nearly all of them dark (0 of 18 flagged after the haze), but it is a smeared, soft image:
    people's outlines bleed, and it reads less as a photograph.
- **Far t07 q2/q3 at 4×:** recast. Most far dark-skinned dancers come out as light-skinned older people, or as other
  people, on both seeds.
  - **Light:** W09a's lead, W10a's lead, W11a's lead, W12b's follow, W13b's follow.
  - **Kept:** a few, e.g. W12a's lead on E1H s57 and s58.
- **E1N (without the list)** made no difference: tone still follows the seed.

**Placement:**

| tile | in place (Blender tile's own rate) |
|---|---|
| `wide_entrance` t12 | 14–19/53 (17) |
| `balcony_28` t12 | 23–26/43 (16); E1d85 19–20 |
| far q2 at 4× | 12–17/35 |
| far q3 at 4× | 9–12/33 |

**The light,** median L* (Blender clean):

| tile | outputs | Blender clean |
|---|---|---|
| `wide_entrance` t12 | 14.0–20.0 | 15.5 |
| `balcony_28` t12 | 20.7–21.5 (24 after the haze) | 18.1 (the camera-real frame: 21.9) |
| far q2 | s57 15.4–17.3, s58 9.1–10.3 | 9.9 |
| far q3 | 9.4–13.9 | 13.5 |

All read warm and dim, except far q2 on seed 57, which is brighter.

**The hall:**
- **E1H holds the screen and the arch** on `wide_entrance` t12 and in the 4× far quarters.
- **In q0 and q1 (the room above the far floor)** it is a photograph of our hall's stage end: the arch's bulb ring,
  the screen, string lights, a chandelier (`review/m4_probe_d3_wide_entrance_t07q{0,1}.jpg`).
- **E1 without the hold** puts in another hall's chandeliers, windows and drapes, and on t12 strings of bulbs over
  the far floor.
- The clock isn't in these tiles.

**The look:**
- **Every E1 and E1H output** reads as a dim, warm photograph; no CG look comes back.
- **The 4× far quarters** are as photographic as t12's near rows.
- **Against D2's E1 0.92 on the same tile and seed:**
  - nearly the same picture on `balcony_28`;
  - on `wide_entrance` t12 the near dancers are as D2's, with small differences in the middle rows.
- **E1d85** is softer and smeared.
- **The haze put back on `balcony_28`** matches the camera-real Blender frame's warm haze and focus falloff (L* 24
  against 21.9).

**Roles and her:**
- **E04a** reads as two men on `wide_entrance` seed 57, but on seed 58 the lead is a light-skinned man.
- **C0 and her tile** weren't in this round.
- **Hands:** plain, no objects.

### The 1736 identity probe (wide_entrance t12, on the coordinator's request)

**The source at 1736** (`probe_d3.py probe_source`): t12's colour source built as at 1720 from the clean 1736 render
and its own skin and whole-person ID renders, then σ 18, the landmarks held and the 1736 depth.
- **Where a person's skin is too dark or small to read** at 1736, they get the colour their 1720 source painted them
  (the flat-lit render exists only at 1720).
- **Split:** from the clean 1736 render for 30 people, their 1720 colour for 34, and 6 dark at both.

**Runs** (`probe_d3.py probe_gen`):
- **E1H at 1736,** seeds 57 and 58, with the same prompt as 1720.
- **E1Hr:** seed 57 with the 1720 E1H s57 output tile as a reference image (ReferenceLatent, scaled to about 1 MP,
  as the Follow's references).
- **Counts:** 3 runs, verbatim in the prompt log.
- **Machine:** ComfyUI about 5 min. Lowest available RAM 22.6 GB, VRAM peak 31.1 GB, the guard never tripped.

**The sheet:** `review/m4_probe_d3_identity_t12.jpg`. Each near person is cropped round their head at each frame's
own position, under a marker, in the columns Blender 1720 | 1720 s57 | 1736 s57 | 1736 s57 + ref | 1720 s58 |
1736 s58. E01a's follow is off the tile's edge.

**By eye, 16 frames on:**

| person | 1736 s57 (no reference) | 1736 s57 + the 1720 tile as reference | 1736 s58 |
|---|---|---|---|
| E01a's lead | same: an older dark-skinned man, grey hair, dark top | same | same |
| E02a's lead | same: a dark-skinned man, grey hair, teal top | same | same |
| E02a's follow | same: a dark-skinned woman, hair tied back, grey top | same (looks older) | same, but at 1720 and 1736 a lighter woman than Blender |
| E03a's lead | **different**: an older man becomes a grey-haired white woman | same older man | **different** (a man becomes a woman) |
| E03a's follow | **different**: a dark-skinned man becomes a white woman | same older man | **different** |
| E04a's lead | **lighter**: a dark-skinned bald man becomes a light-skinned one | same dark-skinned man | same, but light-skinned at both frames (Blender: dark) |
| E04a's follow | same (a dark bald head from behind) | same | **different** (a grey-haired woman becomes a brown-haired one) |
| E06a's lead | **different**: a dark-skinned man becomes a light-skinned man with dark hair | same | same light man (Blender: light) |
| E06a's follow | **different**: a dark-skinned man becomes a light-skinned bald man | same, but the face is waxy and lumpy (uncanny) | same light man (Blender: dark) |
| class:follow2 | **different**: a grey-haired woman becomes a dark-skinned woman with a bun | same | **different** |

**What the probe shows:**
- **Without a reference, the people at the front keep their look** (sex, age, hair, clothes and tone; faces similar,
  not identical). The middle rows don't: 6 of 10 change into different people at seed 57, 5 of 10 at seed 58, with
  sex and skin tone changing.
- **With the 1720 tile as a reference, all 10 keep their look 16 frames on,** the middle rows included.
  - **The faces are close,** not pixel-identical.
  - **One face is waxy and lumpy:** E06a's follow, a dark-skinned man, at the reference run's 1736.
  - **The tone is the 1720 tile's own:** its dark-skinned people stay dark, its light-skinned people stay light. So
    the reference fixes identity across keys, but only after the first key gets the tone right.

### For `ai_changes`

- **FLUX.2 [dev] under the depth control, from a clean colour source** (no haze, each person's skin painted with
  their own tone, blurred) at denoise 0.92:
  - drew nearly the same pictures as from D2's hazy source on the same seed;
  - tone held for the near, lit dancers on one seed of two;
  - on the other seed, two near-middle dark-skinned dancers were drawn as light-skinned men;
  - on the hazy balcony and the 4× far rows, about half the dark-skinned dancers were drawn light-skinned, which ones
    depending on the seed.
- **With the landmarks held (E1H):** drew our hall's arch, screen and string lights photographically.
- **At denoise 0.85:** tone held better (no dark-skinned face flagged on the balcony after the haze), but a smeared,
  soft image.
- **At 1736 with the 1720 output as a reference image,** FLUX kept every near person's sex, age, hair, clothes and tone
  16 frames on. One dark-skinned man's face (E06a's follow) came out waxy and lumpy.
- **At 1736 without the reference,** 5–6 of the 10 near people became different people, with sex and skin tone
  changing.

### Outputs

- **Blender:** `renders/m4/crowd/probe_d3/<camera>/`:
  - `clean_2x_<frame>.png`;
  - the far border renders `far_{clean,skin,ids,depth,albedo}_4x_1720`;
  - `skin_2x_1736`, `ids_2x_1736` (for a 1736 probe, unused).
  - Regenerate with `M4_TAKE_DIR=take_b4 OMP_NUM_THREADS=2 blender -b --factory-startup -t 4 --python
    blender/m4_crowd_take.py -- --render --what clean --samples 96`.
- **Colour sources:** `renders/m4/crowd/probe_d3/source/<spec>_{clean,painted,blur,blur_hall,hallmap,depthctrl}.png`
  and `_paint.json`.
- **Tiles:** `assets/gen/m4/probe_d3/<spec>_<variant>_s{57,58}.png`, with `_haze` for `balcony_28` (44 MB).
- **Measures:** `renders/m4/crowd/probe_d3/measure.json`, `haze_fit.json`.
- **The identity probe:**
  - `renders/m4/crowd/probe_d3/source/wide_entrance_t12_f1736_*`;
  - `assets/gen/m4/probe_d3/wide_entrance_t12_f1736_{E1H_s57,E1H_s58,E1Hr_s57}.png`;
  - `review/m4_probe_d3_identity_t12.jpg`;
  - `probe_d3.py probe_source`, `probe_gen`, `probe_sheet`.
- **Sheets, each under 1 MB:**
  - `review/m4_probe_d3_<spec>.jpg`: the source stages, D2's best, every output;
  - `review/m4_probe_d3_<spec>_dark.jpg`: every dark-skinned face.
- **Scripts:**
  - `blender/m4_crowd_take.py` (`--what clean`: `render_clean`);
  - `scripts/m4/probe_d3.py` (source, gen, measure, haze, sheets).
- **Config:** `crowd.probe_d3`; seeds `m4_probe_d3` [57, 58].

### Open questions (part D3)

66. **At denoise 0.92 the colour source barely matters; the seed decides who people are.**
    - Holding tone needs a lower denoise. At 0.85 it holds, but the image smears.
    - Or it needs a per-person hold: each person's skin region at a lower value in the map, e.g. 0.6, which keeps
      tone but may bring back the render's look on faces. Untested.
    - Both trade the photograph against the people. One short round could try the per-person skin hold. Or does the
      human now choose between per-person generation and decisions 56's option 1 (or its third choice: this method
      for the room and the near floor, the far rows soft)?
67. **The hall:** E1H at 4× gives a photographic stage end with our arch, screen and lights. Worth keeping for any
    route that uses generated wides.
68. **Identity across keys:** with the previous key as a reference image, the near people keep their look 16 frames
    on; without it, half become other people.
    - So a key chain (each key referencing the one before) is the route to video identity.
    - The first key's skin tones still have to be right, which question 66 hasn't solved.
    - The waxy face (E06a's follow) is a risk to watch.

## Packed floor, part E (decisions 61: LTX-2.3 between chained photographic keys on one tile)

`wide_entrance` t12 (the near dancers), 1720–1752 (33 frames). `scripts/m4/probe_e.py`; config `crowd.probe_e`; seeds
`m4_probe_e` [59, 60, 61, 62]: takes 59 and 61, their stage-2 noise 60 and 62. Judged against the keys, not Blender.

**Plainly: the route makes footage between two good keys, but the key chain breaks at its third key.**
- **From 1720 to 1736** the clip reads as photographic footage of a dim, warm dance floor:
  - the people move with the rig;
  - nothing melts or flickers;
  - the front and middle rows keep their faces, hair, clothes and skin from key to key;
  - the nearest joined hands stay plain.
- **From 1736 to 1752** the front row still holds, but the middle rows ghost and melt into the last key. The 1752 key
  itself is faulty:
  - **built with the previous key as its reference** (as briefed, or anchored to 1720), people are drawn
    semi-transparent where the reference had them 16 or 32 frames earlier;
  - **built without a reference,** the key is clean but its people are different people from 1720 and 1736.
- So reference-chained keys don't carry identity across a 4 s shot, and the route can't make S1.2 as it stands. A
  full tiled build also has an unsolved problem: the seams between tiles in motion (below).

### The keys (`review/m4_probe_e_keys.jpg`)

**1720 and 1736:** part D3's E1H s57 and its 1736 + 1720-reference key. Their near people match:
- E01a's lead;
- E02a's lead and follow;
- E04a's lead;
- E06a's lead and follow;
- class:follow2.

The 1736 key is a little brighter and grainier. E06a's follow's waxy face from part D3 is there.

**1752:** a new key, E1H at seed 57 with t12's clean colour source at 1752.
- **Its inputs** were rendered first (`blender/m4_crowd_take.py --what probe_e`, `render_probe_e`, 225 s): the clean
  frame, skin and ID renders, and the mist depth at every frame 1720–1752.
- **Colour source:** people too dark or small to read in the clean render take their 1720 colour (38 of 73).
- **Three versions:**
  - **With 1736 as its reference (as briefed):** the near-middle people are ghosted (E02a's lead semi-transparent,
    E03a doubled), with colour noise and grain building up. The front man and E02a's follow are kept. E06a's follow
    keeps the waxy face.
  - **With 1720 as its reference (a diagnostic, "anchor"):** the same ghosting.
  - **With no reference (a diagnostic):** a clean, photographic key, but the people are recast (the front man in
    green, E02a's follow in maroon and pink).

### The video

- **The graph:** two stages as route (b) (`crowd_take.py ltx_graph_2stage`).
- **The canvas:** 1280 × 1280: the 1216 tile reflected out 32 px on every side, because the union IC-LoRA needs an
  even latent at half size and 1216 gives 19. Cropped back to 1216 after.
- **Fit and speed:** 33 frames at 1280² fit easily: VRAM peak 32.0 GB, lowest available RAM 18.8 GB, the guard never
  tripped. Each take took 14–29 s.
- **The guide:** the tile's Blender depth per frame, as relative inverse depth on one range over the clip, through
  the union IC-LoRA at the 2015 setting's 1.0.
- **Keys:** 1720 first, 1736 at frame 16 and 1752 last, all at 1.0.
- **Prompt:** "A still camera on a dim old ballroom at night, a crowded social dance floor lit only by strings of warm
  bulbs and wall sconces: warm, faded colour, deep soft shadows, a little haze. Couples dance West Coast Swing close
  together, each couple in its own straight slot, stepping and turning as partners; every couple's joined hands are
  plain bare hands. Real people with natural skin, real hair and real fabric that moves; photographic footage,
  nothing computer-generated. The camera does not move. Everyone keeps the same face, body and clothes from the first
  frame to the last." No per-person list: LTX has no regional binding, so it would only add noise.
- **Takes:**
  - `e_s59.mp4` and `e_s61.mp4` (the briefed chain);
  - `e_s59_anchor.mp4` (the anchored 1752 key, as a comparison).
- **Not run:** the edges take. The smears come from the faulty last key, not from the guide, and the nearest hold
  stays plain under depth.
- **Runs:** 6 in all (3 keys, 3 takes), verbatim in the prompt log.

### Measures

**Footage?** Yes between 1720 and 1736: photographic, coherent, no flicker or melting, on both seeds. From about 1742
to 1752 the middle-left of the tile ghosts and dissolves toward the faulty last key. See
`renders/m4/crowd/probe_e/sbs_s{59,61}[_anchor].mp4` (Blender tile | generated at 1216) and `_half_speed`.

**Identity** (`review/m4_probe_e_identity_s{59,61}[_anchor].jpg`: each near person's head every 2nd frame, Blender
above, the take below, the keys outlined):

| person | 1720 → 1736 | 1736 → 1752 |
|---|---|---|
| E01a's lead | same person | same person |
| E02a's lead | same | same until about 1746, then fading toward the ghosted key |
| E02a's follow | same | same |
| E04a's lead | same | same |
| E06a's lead | same | same |
| E06a's follow | same (the waxy face from the 1736 key on) | same, waxy |
| E03a's lead | same | morphs through different faces |
| E03a's follow | same | morphs through different faces |
| class:follow2 | same | doubles and ghosts from about 1740 |

E04a's follow is seen from behind throughout.

**Skin** (each near face's median L* every frame, against the line between the take's own values at the keys; the
skin check's bars):

| take | flashes |
|---|---|
| s59 | none; worst E03a's lead +0.55 stops at 1748 |
| s61 | E03a's lead (+1.32 stops, +12.5 L* at 1750), class:follow2 (+0.78, +8.5 at 1742) |
| s59 anchor | class:follow2 (+0.98, +10.1 at 1744) |

Every flash is in the second half, on the people the last key ghosts. Between 1720 and 1736 no face drifts past 0.46
stops on any take. `measure.json`, `measure_anchor.json`.

**Hands** (`review/m4_probe_e_holds_s59.jpg`):
- **E01a's hold,** the nearest and largest: plain joined hands through all 33 frames, no objects, no fusing.
- **The class couple's hold:** plain to 1736, then covered by a ghosted figure.
- **E02a's, E03a's and E04a's holds:** mostly hidden behind bodies, as in Blender.
- hand_check wasn't run: only E01a's hold is large enough.

**Motion** (YOLOX + RTMW on every 2nd frame against the rig's projected joints; in place at IoU ≥ 0.3, joints within
15% of height):
- **Between the keys:** about 11–12 of the 66 people checked are in place on average.
- **At the keys:** 8–13.
- So the motion between keys follows the rig as well as the keys themselves do. The measure's ceiling here is low:
  dense, overlapping, dark figures.
- By eye, nobody swaps place or role.

### What a full tiled build would need

- **Tiles:** part C's grid of 704 px tiles on the 2× frame is 15 a frame (5 × 3), plus overlap.
- **GPU time,** from this test: each key 50–100 s, plus LTX's 14–29 s per 33 frames.
  - About 3–4 GPU min per tile-second with a key every 16 frames.
  - About 3–4 GPU hours for one 4 s packed wide, before any retries. LTX over 121 frames is unmeasured; it scales
    worse than linearly.
- **Seams in motion,** not tested and the harder problem: each tile draws its own people, so anyone crossing a tile's
  edge would be two different people. Part C's people-whole compositing would need per-frame mattes and the same
  person agreed between neighbouring tiles.
- **Before any of that,** a key chain that keeps people without ghosting across the shot's eight keys. This test shows
  the third key already fails.

### For `ai_changes`

- **FLUX.2 [dev] keys chained by reference** (each key given the previous key, or the first, as a reference image):
  - the third key, 32 frames on, drew semi-transparent ghosts where the reference had people, and built up grain and
    colour noise;
  - without a reference, the same key was clean but every person was recast.
- **LTX-2.3 in two stages** between those keys on one 1216 px tile, under the Blender depth:
  - from 1720 to 1736, photographic footage with the people kept and their motion following the rig;
  - from 1736 to 1752, the middle rows ghosted and morphed into the faulty last key, with two skin flashes on one
    seed.

### Outputs

- **Blender:**
  - `renders/m4/crowd/probe_e/depth/` (33 frames, 2×);
  - `renders/m4/crowd/probe_d3/wide_entrance/clean_2x_1752.png` and `skin_2x`/`ids_2x` at 1736 and 1752 (one json);
  - `renders/m4/crowd/probe_d/wide_entrance/depth_2x_1752.png`.
  - Regenerate with `M4_TAKE_DIR=take_b4 OMP_NUM_THREADS=2 blender -b --factory-startup -t 4 --python
    blender/m4_crowd_take.py -- --render --what probe_e --samples 96`.
  - The rerun rewrote `skin_2x_1736.png` with the same content; the 1736 source built from it is byte-identical.
- **Keys:**
  - `assets/gen/m4/probe_d3/wide_entrance_t12_f1752_{E1Hr,E1Ha,E1H}_s57.png` (chained, anchored, no reference);
  - their source in `renders/m4/crowd/probe_d3/source/wide_entrance_t12_f1752_*`.
- **Takes:** `renders/m4/crowd/probe_e/e_s59.mp4`, `e_s61.mp4`, `e_s59_anchor.mp4`.
- **Videos:** `sbs_*.mp4` and `sbs_*_half_speed.mp4` (Blender tile | take at 1216).
- **Guide:** `guide_depth.mp4`, `guide/`; padded keys in `keys_pad/`, `keys_pad_anchor/`.
- **Measures:** `renders/m4/crowd/probe_e/measure.json`, `measure_anchor.json`.
- **Sheets, each under 1 MB:**
  - `review/m4_probe_e_keys.jpg`;
  - `review/m4_probe_e_identity_s{59,61}.jpg`, `_s59_anchor.jpg`;
  - `review/m4_probe_e_holds_s{59,61}.jpg`, `_s59_anchor.jpg`.
- **Scripts:**
  - `scripts/m4/probe_e.py` (key, keys_sheet, guide, ltx, measure, sheets, videos);
  - `blender/m4_crowd_take.py` (`render_probe_e`);
  - `scripts/m4/probe_d3.py` (`probe_source` and `probe_gen` at any frame, with a given reference).
- **Config:** `crowd.probe_e`; seeds `m4_probe_e`.

### Open questions (part E)

69. **The route makes footage between good keys; the keys are the problem.**
    - Every key so far either recasts people (no reference) or ghosts them (a reference from a different frame).
    - Possible fixes, untested:
      - a reference warped to the new frame's positions (the previous key moved by the rig's motion before it's
        given);
      - per-person references (each near person's crop from the first key);
      - or longer LTX spans with fewer keys, letting the video carry identity.
    - Each is a research step, not a production step. With the human: keep searching (M5 time), or decisions 56's
      option 1 for the packed wides now?
70. **If the search goes on,** the seams between tiles in motion need their own test before a full build. A person
    crossing a tile edge is the case to try.

## Packed floor, part E2 (decisions 62: how long LTX carries the people from one key)

`wide_entrance` t12, part E's canvas (the 1216 tile reflected out to 1280²), two stages, the depth guide at 1.0 and
part E's prompt. `scripts/m4/probe_e2.py`; config `crowd.probe_e2`; seeds `m4_probe_e2` [63, 64, 65, 66] (takes 63 and
65, their stage-2 noise 64 and 66).

**Plainly:** from the 1720 key alone, LTX holds the clearly visible near people for the whole 33 frames on both seeds,
and for the whole 65 frames on one seed of two. On the other seed (63) the 65-frame take abandons the key within about
8 frames: the scene brightens and the front dancers become other, lighter-skinned people. People who are partly
hidden or turn away are redrawn as different people within 4–16 frames on every take, with or without a mid key. A
good mid key at 1736 extends the partly hidden ones only to that key.

### The runs

- **Blender** (`render_probe_e` with `M4_PROBE_E_CFG=probe_e2`, 294 s): the depth at every frame 1720–1784, and the
  skin and ID renders at 1736, 1752, 1768 and 1784 for the face masks.
- **The guide:** one range over all 65 frames (`guide_65.mp4`); its first 33 frames are `guide_33.mp4`.
- **The takes:**
  - **E2a:** 1720–1752 (33), the 1720 E1H s57 key as the first frame only;
  - **E2b:** 1720–1784 (65), the same;
  - **E2c:** 1720–1784 (65), with the 1736 key (E1Hr s57) as a mid key at frame 16.
  - Two seeds each. 65 frames at 1280² fit easily: 10–24 s a take, VRAM peak 31.9 GB, lowest available RAM
    24.5 GB, the guard never tripped.
- **Runs:** 6, verbatim in the prompt log.
- **Machine:** ComfyUI up 10 min; GPU 291 MiB after.

### Measures

**Identity** (`review/m4_probe_e2_identity_<run>_s<seed>.jpg`, by eye: each near person's head every 2nd or 4th
frame, Blender above the take, the keys outlined):

| person | E2a s63 / s65 (33 f) | E2b s65 (65 f) | E2b s63 (65 f) | E2c s63 / s65 (65 f, mid key at 1736) |
|---|---|---|---|---|
| E01a's lead | holds | holds to 1784 | another, light-skinned man in blue from about 1728 | holds to 1784 |
| E02a's lead | holds | holds to about 1784 (dim late) | another man from about 1728 | holds to 1784 |
| E02a's follow | holds | holds (crossed by others from 1744) | a light-skinned woman in white from about 1728 | holds to 1784 |
| E04a's lead | holds | holds | changes | holds to 1784 |
| E06a's lead | holds | holds | holds | holds |
| class:follow2 | holds | holds | holds | holds |
| E03a's lead | changes about 1740–1749 | changes from about 1724 | changes | holds to the key (1736), then changes |
| E03a's follow | partly hidden, changes | changes | changes | the key's older man from 1736 to about 1764, then changes |
| E04a's follow | from behind, holds | a different face from about 1752 | changes | changes from about 1752 |
| E06a's follow | changes from about 1732 | changes from about 1730 | changes | holds to about 1744, then morphs |

**Skin** (each near face's median L* every frame against frame 0, with Blender's own change over the same frames taken
off; the skin check's bars; `measure.json`):
- **E2a, both seeds:** one flash, E03a's lead at 1745, where it changes person. No drift on anyone who holds.
- **E2b s63:** flashes on seven of the near people from 1727–1732: the scene brightens and the people are recast.
- **E2b s65:** flashes only on people who change or are crossed by others (E02a's follow at 1762, E04a's follow at
  1761, class:follow2 at 1759, E02a's lead at 1776). The worst on a person who holds is E01a's lead, +0.69 stops at
  1783.
- **E2c:** flashes near the start on the people the 1736 key draws differently from 1720 (it is a little brighter),
  and late flashes on the ones that change.
- The measure also counts occlusions as flashes; the strips decide.

**Footage:** every take reads as photographic footage: no melting or CG. Except:
- **E2b s63:** its jump to a brighter, re-cast scene at about 1728 is a cut-like change.
- **E2a s65:** a faint picture appears on the screen at about 1736–1752.

Side-by-side MP4s (Blender | take) are in `renders/m4/crowd/probe_e2/sbs_<run>_s<seed>[_half_speed].mp4`.

**Hands** (`review/m4_probe_e2_holds_{E2b,E2c}_s{63,65}.jpg`):
- **E01a's hold,** the nearest: plain joined hands through 1784 on E2b s65 and E2c, regripping as the rig does near
  the end.
- **The class couple's hold:** plain.
- **The others:** mostly hidden behind bodies, as in Blender. No objects, no fusing.

**Motion** (part E's pose match every 2nd frame): 13–15 of 66 people in place on average on every take, about as at
the first frame (11–12). It follows the rig through 65 frames. By eye nobody swaps place.

**The hall** (`review/m4_probe_e2_hall.jpg`, the top of the tile every 8th frame):
- The screen and the arch's bulb column hold through 65 frames on every take.
- The left wall stays the same other hall (gilt, drapes, a chandelier) throughout, without drifting.

### What it means for S1.2c (121 frames)

- **One key isn't enough:**
  - one take in four of 65 frames abandoned the key within 8 frames;
  - the partly hidden middle rows change person within 4–16 frames on every take.
- **Keys every 16 frames** (as part E) hold the front rows and, up to each key, the middle rows. But part E showed the
  keys themselves can't yet be made consistent: they ghost with a reference, and recast without one.
- **A practical reading:** LTX carries the clearly visible people for 33–65 frames from one good key, but which seed
  does so isn't predictable. The middle rows need a key at least every 16 frames, and the key chain is unsolved.

### For `ai_changes`

- **LTX-2.3** in two stages on one 1216 px tile, under the Blender depth, from one photographic key:
  - kept the clearly visible near dancers the same people with steady skin for 33 frames (both seeds) and 65 frames
    (one seed of two);
  - on the other seed, abandoned the key within 8 frames for a brighter scene of other, lighter-skinned people;
  - redrew partly hidden dancers as different people within 4–16 frames on every take;
  - kept the held hall (screen, arch) and the invented left wall unchanged over 65 frames.

### Outputs

- **Blender:** `renders/m4/crowd/probe_e/depth/` (to 1784); the skin and ID renders at 1736–1784 in
  `renders/m4/crowd/probe_d3/wide_entrance/` (one json; part E's two-frame json saved as
  `renders/m4/crowd/probe_e/{skin,ids}_2x_ids_1736_1752.json`).
- **Takes:** `renders/m4/crowd/probe_e2/E2{a,b,c}_s{63,65}.mp4`.
- **Videos:** `sbs_*.mp4` and `_half_speed.mp4`.
- **Guides:** `guide_33.mp4`, `guide_65.mp4`, `guide/`.
- **Measures:** `renders/m4/crowd/probe_e2/measure.json`.
- **Sheets, each under 1 MB:**
  - `review/m4_probe_e2_identity_E2{a,b,c}_s{63,65}.jpg`;
  - `review/m4_probe_e2_holds_E2{b,c}_s{63,65}.jpg`;
  - `review/m4_probe_e2_hall.jpg`.
- **Scripts:**
  - `scripts/m4/probe_e2.py` (guide, ltx, measure, sheets, videos, holds);
  - `blender/m4_crowd_take.py` (`render_probe_e` reads its config from `M4_PROBE_E_CFG`);
  - `scripts/m4/probe_d3.py` (`maps_at` without a clean render at later frames).
- **Config:** `crowd.probe_e2`; seeds `m4_probe_e2`.

### Open questions (part E2)

71. **The route's state, for the human:**
    - LTX can carry a good photographic key for 33–65 frames for the clearly visible people, though not on every
      seed.
    - The partly hidden people change within half a second whatever the keys.
    - A 121-frame packed wide would need consistent keys every 16 frames (unsolved), a seed screen per tile, and
      tile seams in motion (untested).
    - Research for M5, or decisions 56's option 1 for the packed wides now?

## Packed floor, part F (decisions 64: S1.2's packed wide as a camera-real Blender take, the stand-in at the M4 gate)

S1.2c's window (1696–1816, 121 frames) from the balcony, on take_b4's restaged floor, in part C's look with part C's
grain. Blender only: no FLUX, no LTX, no prompts. `scripts/m4/take_f.py` (calib, search, redress, checks, grain,
encode, sheets), `scripts/m4/take_f_search2.py` (the camera search) and `blender/m4_crowd_take.py --what take_f`. Config
`crowd.take_f`; seed `m4_take_f` [67] (the grain).

**Plainly:** the take is a 4-second balcony wide of the packed 2015 floor at 1280×704. The main couple is never behind
anyone (at most 1.6% of their silhouette, 0.2% on average) and no string-light bulb crosses them. The clock (9:00), the
arch, the screen and the chandelier are in frame. Two mixed-role couples read mid-frame near the main couple:
- W05a, a woman with long hair leading a man (take_b4's, unchanged);
- W04a, two men (re-dressed here: one dancer changed).

No body passes through another. The camera had to rise 0.5 m (to 2.1 m over the balcony deck) to get the near strand
off the main couple.

### The camera (`balcony_28b`)

- **The bulbs:** each string-light bulb's centre comes from `ballroom.py`'s `string_lights()`:
  - the four cross strands at y −10.2, −5.4, 3.6 and 8.4, and the rail swags;
  - each bulb's glow radius on screen is 6 px + 3.6 px × lens / distance, measured from part C's balcony render
    (`take_f/glow_calib.json`).
  - A couple counts as "behind a bulb" when a nearer bulb's glow disc covers any of its silhouette. Silhouettes are
    capsules round each dancer's skeleton, at quarter resolution, as for the occlusion.
- **balcony_28 as it is** (5.8 m, 28 mm): the near strand (y −10.2) crosses the main couple's legs at every frame
  tested (glow on up to 29% of their silhouette). Their occlusion by other dancers is already low (max 0.024).
  - A first grid at the balcony's own height (`search` job, `take_f/search.json`) found no nudge that clears the
    strand.
- **The search** (`take_f_search2.py`, 628 s on one core):
  - 1,350 nudges: dx ±1 m, dy 0/+0.3 m, z 6.1/6.3/6.5 m, 28/30/32 mm, aim ±3°, pitch 0 to −3°, scored every 8th frame
    on take_b4's skeletons.
  - 345 pass: the clock, the arch top and the screen in frame, and the main couple fully in frame with no glow and
    occlusion ≤ 0.1 at every frame tested.
  - They're ranked by the least occluded glow-free mid-frame couples that could be re-dressed.
  - Raising the camera is what works: from 6.1 m up, the near strand falls below the couple's feet.
- **The first render** (30 mm, z 6.3, aim 3° right; `archive/m4/take_f_30mm/`):
  - the clock's rim was cut by the top edge (its top 12 px above the frame);
  - the main couple's feet came within 22 px of the bottom.
- **balcony_28b** (third of the search's list, scoring as well as the top one):
  - loc (−1.75, −13.1, 6.3), target (−4.452, 6.125, 1.495), 28 mm, f/1.4, aim 98.0° / −13.9°: 0.3 m nearer the rail,
    0.5 m higher, 1.5° right and 3° down from balcony_28;
  - focus keyed every frame to the Follow's head (11.7–11.9 m).
  - The clock's rim is 14 px from the top and the couple's feet are 40 px from the bottom.
  - The near strand stays in the lower left as foreground bokeh.
  - `crowd.take_f.camera` and `crowd.probe_c.cameras.balcony_28b`; balcony_28 is unchanged.
  - **Realism:** 6.3 m is 2.1 m above the mezzanine deck (4.2 m): a camera held overhead or on a short monopod at the
    rail, not at eye height (question 73).

### The roles (decisions 44)

**First try, by fit cost (dropped):**
- The re-dress job picks each new person from the pool by fit cost under the casting's rules: the pattern's sex,
  `roles.max_uses`, the spacing tiers between copies on the floor and on screen, and part A2's heights. It made
  W05b a woman leading a man and E07a two women.
- Rendered at 30 mm and again at 28 mm (`archive/m4/take_f_28mm_v1/`), neither read:
  - W05b dances in the floor's dark west side, under the balcony's shadow (its box averages 32 of 255);
  - both new leads were fig 7, a woman in the dark skirt suit, who reads as a dark shape from up here;
  - at E07a she was behind her follow.
- **A second plan, dropped before rendering:** W04a as a woman leading a man (its two dancers' roles swapped) with
  E07a as two women in skirts (fig 1 leading fig 43).
  - Fig 1 has a copy 2.7 m away (E07b), and fig 43 one 4.5 m away (E09b).
  - The other women who read clearly from the balcony (long hair or a skirt: figs 33, 45, 47) each have a copy
    within 3.4 m of E07a or within a tenth of the frame of it.

**Final:**
- The re-dress job now takes named people (`{pattern, lead, follow}`), still held to the same rules. It records the
  spacing tier each person passes at.
- **W04a: two men.** Its lead, fig 12 (short hair, olive shirt; unchanged, 1.81 m), now leads fig 8 (short hair, dark
  suit; 1.70 m, retargeted ×1.067 on the couple's follow rig) in place of fig 47.
  - Fig 8's nearest other copy is 5.4 m away and half the frame across (the casting's second spacing tier).
  - W04a is the floor's best-lit mid-frame spot, beside the main couple.
  - It is the only couple changed: `take_f/layout.json` differs from take_b4's only in W04a's pattern, its follow and
    the tiers. Rotated with its slot as before, never mirrored.
- **W05a: a woman leading a man**, as take_b4 cast it: fig 33 (long hair, yellow top) leads fig 30 (mint T-shirt).
  W05a is unchanged.
- **W05b and E07a** are back as take_b4 had them.

### The take

- **Render:** two Blender jobs, 1696–1756 and 1757–1816, started 75 s apart:
  - 96 samples, 1280×704, Eevee;
  - part C's look (`crowd.probe_c.look`: the lights rescaled, haze 0.012, bloom 1.0/0.6/0.45);
  - the 2015 floor's own grade (warm tungsten, fade 0.35, AgX Base Contrast at the year's exposure +0.3, as part C);
  - motion blur at shutter 0.5; depth of field at f/1.4.
  - 520 and 523 s wall (394 and 382 s of rendering), 7.1 GB each.
  - The three renders of this part used about 52 Blender-minutes (about 30 minutes wall).
- **Grain:** part C's grain on every frame (`crowd.probe_c.grain`: σ 0.012, shadow boost 0.4, chroma 0.2, clump
  0.7 px), seed 67.
- **Encode:** H.264 CRF 14 at 30 fps, 121 frames, the same timing as b_s50p and the other takes.
  - The brief said 24 fps, but the project's timeline (`config/m4_look.json`, `shot_cues.json`, `world.json`) and every
    take so far are 30 fps (question 72).
  - The half-speed copy is at 15 fps.
  - The side-by-side is against `take_b4/b_s50p.mp4` (wide_entrance), for the record.
- **Commands:**
  ```
  .venv/bin/python -I scripts/m4/take_f.py calib
  .venv/bin/python -I scripts/m4/take_f_search2.py 8
  .venv/bin/python -I scripts/m4/take_f.py redress
  cd renders/m4/crowd/take_f
  M4_TAKE_DIR=take_f OMP_NUM_THREADS=2 blender -b --factory-startup -t 4 --python ../../../../blender/m4_crowd_take.py -- --render --what take_f --samples 96 --range 1696:1756
  M4_TAKE_DIR=take_f OMP_NUM_THREADS=2 blender -b --factory-startup -t 4 --python ../../../../blender/m4_crowd_take.py -- --render --what take_f --samples 96 --range 1757:1816
  cd -
  .venv/bin/python -I scripts/m4/take_f.py checks
  .venv/bin/python -I scripts/m4/take_f.py grain
  .venv/bin/python -I scripts/m4/take_f.py encode
  .venv/bin/python -I scripts/m4/take_f.py sheets
  ```

### Checks (`renders/m4/crowd/take_f/checks_f.json`, from take_f's own skeletons and this camera, every frame)

**The main couple:**
- occlusion max 0.016, mean 0.002;
- no bulb glow at any of the 121 frames;
- fully in frame throughout, 117–140 px tall (128 at 1720).

**The mixed-role couples counted as readable** (`review/m4_take_f_roles_1720.jpg`):

| couple | roles | at 1720: occlusion, height, x, distance | over the take: occlusion max / mean | bulb glow |
|---|---|---|---|---|
| W05a | a woman leads a man (take_b4's) | 0.10, 123 px, x 638, 11.6 m | 0.47 / 0.26 | none at any frame |
| W04a | two men (re-dressed) | 0.16, 163 px, x 684, 9.7 m | 0.19 / 0.07 | none at any frame |

- **W04a** sits low in the frame, and its feet are below the bottom edge throughout. Its knees are in frame part of
  the time, and its heads, shoulders, hands and hips at every frame: 75–79% of its joints.
- **W05a** passes behind its neighbours at times (up to 47% hidden), but is clear at 1720 and through most of the
  take.

**The other mixed-role couples in view, not counted:**
- E04a (two men): half out of the right edge.
- E06b (a woman leading a man): enters at the right edge for 25 frames.
- E08a (two men): 60% hidden at 1720.
- W09a (two women): 53% hidden, and under a bulb's glow.
- E11a (two men): 54% hidden, and under a bulb's glow.
- C3 (two women): 66 px at 25 m, in the far haze.
- C0 and W02b are out of view.

**The clock** reads 9:00 by eye: the hour hand at IX, the minute hand at XII. The clock, the arch top and both sides,
and the screen are in frame (projected).

**No bodies through bodies** (part A2's check, the solve's report over all 129 bodies):
- no pair under 2 cm at any frame;
- 8 near misses at 5–20 cm, the closest 11.1 cm (W07a's and W07b's follows at 1771), as in take_b4;
- W04a's new follow comes within 20 cm of nobody;
- feet: 900 stances, none flagged, at most 0.15 cm added and 0.32 cm off the floor;
- limb jumps identical to take_b4's.

**By eye** (the frames, not the playing video: every 12th frame on the contact sheet, 12 consecutive frames 1740–1751
of the main couple and of W05a and W04a, and W04a every 24th frame):
- motion is continuous;
- nobody pops, and nothing changes at the two jobs' seam (1756/1757);
- the frame-to-frame change is even (mean absolute change 0.49 levels median, 0.57 max);
- the level is steady (mean 40.3–40.5 of 255);
- the grain doesn't crawl in the stills.

The human should watch `take_f.mp4` and the half-speed copy.

**Not applicable:** skin and hands are Blender's own (the figure library's skins, retargeted bodies, no generated
pixels), so the skincheck and hand_check don't apply.

### For `ai_changes`

- No generative model touched this take: it is a Blender render with a seeded grain.
- The camera is a new nudge of balcony_28 (`balcony_28b`); balcony_28 is unchanged.
- One dancer re-dressed on take_b4's floor: W04a's follow, fig 47 (a woman), is now fig 8 (a man), so W04a is two men.

### Outputs

- **The take:** `renders/m4/crowd/take_f/take_f.mp4` (1280×704, 30 fps, 121 frames).
- **Copies:** `take_f_half_speed.mp4` (15 fps); `take_f_vs_b_s50p.mp4` (side by side, 2560×704).
- **Frames:** `final_f/` (the render) and `graded/` (with grain), 1696–1816.
- **Checks:**
  - `checks_f.json` (part F's checks, every frame);
  - `checks.json` and `joints.npz` (the solve on take_f's layout);
  - `blender_take_f_{1696-1756,1757-1816}.json` and `render_{A,B}.log`.
- **Layout:** `layout.json` and `redress.json`.
- **Camera:** `glow_calib.json`, `search.json` and `search2.json`.
- **Sheets** (also in `renders/m4/crowd/take_f/sheets/`):
  - `review/m4_take_f_contact.jpg` (every 12th frame, 0.5 MB);
  - `review/m4_take_f_roles_1720.jpg` (0.3 MB). On this sheet:
    - the counted couples are in green, with each dancer's role and sex;
    - the main couple is in yellow;
    - the other mixed-role couples are in magenta.
- **Archived:**
  - `archive/m4/take_f_30mm/` (the 30 mm render, its re-dress and sheets);
  - `archive/m4/take_f_28mm_v1/` (the 28 mm render with the first re-dress, its solve, checks and sheets).
    `joints.npz` there is 2.6 MB and not git-ignored.
  - The frames and MP4s are in the manifest.
- **Scripts:**
  - `scripts/m4/take_f.py`;
  - `scripts/m4/take_f_search2.py`;
  - `blender/m4_crowd_take.py`:
    - `render_take_f` and `--range`;
    - `M4_TAKE_DIR` picks the take directory;
    - the per-person description in the ID render.
- **Config:**
  - `crowd.take_f`: the camera, the re-dress (with the superseded versions under `_camera_30mm` and `_redress_v1`)
    and the counted couples;
  - `crowd.probe_c.cameras.balcony_28b`;
  - seeds `m4_take_f`.

### Open questions (part F)

72. **Frame rate:** the brief asked for 24 fps "the timing as the other takes". The takes and the project timeline are
    30 fps, so the take is 30 fps, 121 frames (4.03 s). A 24 fps master would be a conform at M8, not a re-render.
73. **The camera's height:** the near strand only clears the main couple with the camera 2.1 m over the balcony deck.
    Is a raised, overhead hold acceptable for S1.2's stand-in, or should the strand move (a set change) so the camera
    can stay at eye height?
74. **The woman-led couple** is take_b4's W05a: clear at 1720 but up to 47% hidden at times. The well-lit mid-frame
    spots near the main couple are few (W04a, W05a). Making both of them the counted couples meant W04a goes
    same-sex. A second woman-led couple would need either a woman who reads clearly without a nearby copy (the pool
    has none near E07a), or more light on the west side of the floor, where W05b is unreadable.
75. **The west floor is dark** in part C's look (under the balcony's shadow), so a third of the visible floor reads as
    silhouettes. Raise the under-balcony light for the stand-in, or keep it as the look?

## Gate check and reel, part G (decisions 66: the skin check on the gate's earlier takes; the gate reel)

These are the takes the M4 gate rests on, all made before decisions 50's skin check. Each take was checked against its
own Blender frames, and the reel was built in year order. No model was run, and nothing was fixed.

**Plainly:** none of the nine takes changes anyone's skin tone.
- **The measure flags 24 faces** across the 9 takes (69 measured), and 14 more sit under the bar but near it.
- **By eye, every one is the measure, not the skin:**
  - the Follow seen from behind, whose hair covers the bit of cheek the Blender frame shows;
  - another dancer, an arm or her hair crossing a face in the take where Blender has the face clear;
  - the dial's drift putting a new person where a Blender person stood;
  - a light-skinned face lit more brightly in the take than in Blender's dim render.
- **The check couldn't test dark skin here.** No dark-skinned person is in view in any of these shots:
  - the 7-couple class has two (follow1, follow2), with the MakeHuman darkskinned textures;
  - follow1 is outside every shot's frame;
  - follow2 is hidden in all three shots (the cleared foreground lanes);
  - in the staged builds both are clones of the white donors (decisions 37).
- **The hand check:** dial v2's 2025 step still fails (her hold breaks at 1481–1492; decisions 42), so its reel
  caption says so. Every other generated take passes.
- **The reel:** `renders/m4/review/m4_gate.mp4`, 30.4 s.

### The skin ID renders (Blender, from each shot's camera)

- **The pass:** `blender/m4_shots.py --what skin` and `blender/m4_stage.py --what skin`. Both are new passes that call
  `blender/m4_crowd_take.py`'s `render_skin` (decisions 50's ID render, as part C) with the floor's dancers named.
  - The render runs every 4th frame of the window, from the shot camera keyed from `camera.npz`.
  - Its report goes to `blender_skin.json`, so each build's `blender_all.json` stays as it was.
- **The builds:**
  - shots S2.2 (2015) and S6.3 (2025): the 7-couple floor as route (a) rendered it;
  - the staged S6.3 build (`--tag v3`, the build S6.3 staged v3's takes were made on);
  - the staged S8.4 build (the one T3 was made on), both with the clones.
- **Each setup's check:** joints 0.0 m from round 23 and camera 0.0 m from `camera.npz`, as the original renders were.
  The ID overlays line up with each `final/` frame (checked by eye at one frame each).
- **Left out:** the staged builds ran `--no-hands --no-floor`. The fused hands and the warping floor carry no face.
  S8.4's final has v2's metaball hands, and the current config builds mesh hands. The arms are only reported, not
  flagged.
- **Time:** 41, 29, 35 and 56 s, 1.5–1.6 GB each, two at a time: about 3 Blender-minutes in all.

### The check

- **Generalised:** `scripts/m4/crowd_take.py` `skincheck(take, final, base, frames, out_stem, name)` (any take against
  any Blender frames and ID render). `job_skincheck` calls it unchanged.
  - Re-run on b_s50p into the scratchpad, it gives the same rows, people and flags as part B5's
    `skincheck_s50p.json`.
  - Its outputs are named `<stem>.json`/`.jpg` (a shot's name has a dot). The first run's outputs were misnamed and
    overwrote one another; they are in `archive/m4/gate_skin_misnamed/`.
- **Settings:** decisions 50's own (`crowd.take.skincheck`):
  - people at least 80 px tall, faces of at least 40 px of skin, every 4th frame;
  - each face's median L* against Blender's, less the frame's own shift;
  - flagged at 0.75 stops and 5 L* over at least 6 samples, or on a run of 5.
- **`scripts/m4/gate_check.py`:**
  - `check`: the nine takes, `renders/m4/checks/skin/<take>.json/.jpg` and `summary.json`;
  - `sheets`: per take, a faces sheet, `review/m4_gate_skin_<take>.jpg`. It covers every dark-skinned face in view (none
    here; the header says where each one is), every flagged face and every face under the bar but near it (0.5 stops and
    4 L* the same way, or the bar on too few samples). Each is shown at up to six samples, Blender | take, with the shift
    on each;
  - `zoom`: the same faces at their four largest shifts in 180 px cells, `renders/m4/checks/skin/zoom_<take>.jpg`, for
    the eye.

| take | against | faces | flagged (median stops, L*) | under the bar | by eye |
|---|---|---|---|---|---|
| S2.2 b_s41 | shots/S2.2/final | 7 | lead5 (+0.30, +3.8; a run of 8 from 581, where another dancer crosses his face in the take) | follow4 | unchanged |
| S6.3 b_s41 | shots/S6.3/final | 7 | follow3 (−1.71, −22.6: the Follow from behind, her hair over the cheek); lead3 (+1.08, +8.1: the Follow's hair over him early, then his face lit by the bulbs); lead2 (0.00, run 6: the Lead's face swings with the frame's offset) | follow0, follow4 | unchanged |
| dial v2 2015 | shots/S6.3/final | 7 | follow4 (−1.82, −20.6: behind the Follow's hair in the take) | follow0, lead3 | unchanged |
| dial v2 2019–2025 | shots/S6.3/final | 7 | follow4 (−1.61, −16.9); follow3 (−1.37, −19.6); lead4 (+0.97, +9.7: the drift puts a new, lit man where lead4's back of the head is); lead2 (+0.92, +10.6: the Lead lit) | follow0 | unchanged |
| dial v2 2025 | shots/S6.3/final | 7 | follow4 (−1.27, −5.9); lead5 (+0.81, +9.4); follow3 (−0.72, −10.6); lead4 (+0.65, +7.2); lead2 (+0.12, +2.5, run 9) | follow0 | unchanged |
| dial v2 2026 melt | shots/S6.3/final | 7 | follow3 (−1.32, −18.4); follow4 (−1.01, −12.2); lead2 (+0.33, run 7); lead3 (+0.28, run 6) | follow0, lead5 | unchanged |
| S6.3 staged v3 held | staged/S6.3_v3/final | 8 | follow4 (−2.49, −26.8: behind the Follow's hair); follow5 (−2.05, −19.3: a clone at the back, another head in front) | follow0, lead4 | unchanged |
| S6.3 staged v3 melt | staged/S6.3_v3/final | 8 | lead4 (+1.54, +14.6, run 12: the clone's restyled face, lit); follow3 (−0.92, −14.2) | lead3 | unchanged |
| S8.4 T3 | staged/S8.4/final | 11 | follow6 (−2.31, −13.6); lead6 (−0.84, −7.0): both at the frame's right edge, with others crossing | follow0, lead5 | unchanged |

- **"Unchanged"** means every light-skinned person in Blender is a light-skinned person in the take. The flagged shifts
  are hair, occluders and light, not tone.
- **Nothing is "under the bar but drifting".**
  - follow0 is under the bar in seven takes:
    - in S6.3 and the dial (−1.3 to −1.9 stops on 4 samples), she is the braided woman with her back to the camera
      behind the Lead's shoulder, and the Lead's head crosses her in the take;
    - in the staged held take and S8.4, she is a clone at the back or at the frame's edge.
  - The others under the bar are the same cases as the flags.
- **Confirmed: none.** No take fails the skin check.
- **Why the measure is noisy here:**
  - these shots are mid two-shots with 5–11 faces a frame, so the frame's own offset (the median face) is weak;
  - route (b) moves people a little off their Blender places, so the Blender face region often lands on hair or a
    passing arm in the take (question 78).

### The reel (`scripts/m4_review.py --gate`; config `gate`)

- **Order:**
  1. a 3 s title card ("Sugar Push, M4 gate: the look test");
  2. S1.2's stand-in (take_f, 121 frames);
  3. S2.2, route (a) | route (b) b_s41 (99 frames);
  4. S6.3 route (b) b_s41 (80);
  5. dial v2's four steps one after another (4 × 80);
  6. S6.3 staged v3 held | melt (80);
  7. S8.4 T3 (122).
  - Total: 912 frames, 30.4 s, 1280×704, 30 fps.
- **Audio:** each segment has its shot's own draft audio, from the shot's song time (S1.2 from its clip's s0, 5.47 s).
  The dial's steps each replay S6.3's. The title card is silent.
  - Each part is cut to exactly its frames and its audio to the same length (sample-exact), so the joins don't drift.
    A first build lost a frame on S1.2 (cut at the audio's end); it is in `archive/m4/gate_reel_v0/`.
- **Captions:**
  - at the top: the shot and its year, then the route and its settings;
  - at the bottom: the hand check, the skin check and "made on the 7-couple floor; redone on the full floor at M5"
    (every segment but S1.2).
  - The hand line reads each take's `renders/m4/checks/<take>.json`:
    - dial v2's 2015 step is v1's take (`S6.3_dial1_2015`);
    - the 2025 step is captioned in red: "hand check: fails, her hold breaks at 1481-1492 (decisions 42: not the arc's
      2025 step)".
  - The skin line reads `summary.json` with config `gate.skin_eye`'s verdict by eye: "skin check: passes by eye (N of M
    faces flagged: <why>; no skin tone changed)". A confirmed failure would read "fails the skin check: <who>".
  - S1.2 reads "no generated pixels: the hands and skin are Blender's own".
- **The dial, "in a row":** I read it as one after another, each step full size with its own caption and the audio
  replayed. The side-by-side row is `renders/m4/review/dial_v2.mp4` (question 79).
- **The contact sheet:** `review/m4_gate.jpg` (0.54 MB): three frames of each segment (first, middle, last), and the
  dial as one frame per step at its middle. The frames are grabbed from the reel by time; select's frame count misread
  the concatenated file.
- **Checked:**
  - each part's frames and audio length;
  - the reel's 912 frames;
  - each segment's audio level (−14 to −20 dB mean; the title silent);
  - the order and captions at full size by eye.
- **The standing hand check** ran first, as `m4_review.py` does. Every take was read back from its CSV; none was
  re-estimated.

### Commands

```
blender -b --factory-startup -t 4 --python blender/m4_shots.py -- --shot S2.2 --what skin    # and S6.3
blender -b --factory-startup -t 4 --python blender/m4_stage.py -- --shot S6.3 --tag v3 --what skin --no-hands --no-floor
blender -b --factory-startup -t 4 --python blender/m4_stage.py -- --shot S8.4 --what skin --no-hands --no-floor
.venv/bin/python -I scripts/m4/gate_check.py check
.venv/bin/python -I scripts/m4/gate_check.py sheets
.venv/bin/python -I scripts/m4/gate_check.py zoom
.venv/bin/python -I scripts/m4_review.py --gate
```

### For `ai_changes`

- Nothing generated: no model ran in this part. The takes are checked as they were.

### Outputs

- **The reel:** `renders/m4/review/m4_gate.mp4` (30.4 s), its parts in `renders/m4/review/gate_parts/`, and the
  sheet `review/m4_gate.jpg`.
- **The skin check:**
  - `renders/m4/checks/skin/` (`<take>.json/.jpg`, `summary.json`, `faces_<take>.jpg`, `zoom_<take>.jpg`);
  - `review/m4_gate_skin_<take>.jpg`, nine sheets of 0.14–0.31 MB.
- **ID renders:** `renders/m4/shots/{S2.2,S6.3}/skin/`, `renders/m4/staged/{S6.3_v3,S8.4}/skin/`, each with
  `blender_skin.json`. Logs are in `renders/m4/logs/gate_skin_*.log`.
- **Scripts:**
  - `scripts/m4/gate_check.py` (new);
  - `scripts/m4/crowd_take.py` (`skincheck`, `skin_ids(base=)`);
  - `scripts/m4_review.py` (`gate`, `gate_segment`, `gate_checks`, `grab_at`, `--gate`);
  - `blender/m4_shots.py` (`do_skin`, the skin pass);
  - `blender/m4_stage.py` (the skin pass).
- **Config:** `gate` (segments, captions, `skin_eye`).
- **Archived:**
  - `archive/m4/gate_skin_misnamed/` (the first run's overwritten outputs);
  - `archive/m4/gate_reel_v0/` (the reel one frame short, and its sheet grabbed by frame count).

### Open questions (part G)

76. **Dial v2's 2025 step fails the hand check** (decisions 42 kept it as the faces' drift reference only). It's in the
    reel because the brief lists the four steps, captioned as failing. Keep it there so the human sees the dial whole,
    or drop it from the reel?
77. **No dark-skinned person is in view in any of the gate's 7-couple takes**, so their skin check passes without
    testing the failure it was made for (part B4's lightened dark skin). The packed floor's casting is diverse; the
    class's framing isn't. Should M5's shots on the full floor be framed so dark-skinned dancers are near the camera
    in each year, both for the cast's own sake and so the check is tested where it matters?
78. **The measure on mid shots:** 24 flags, none real. They come from hair, occluders, the drift's new people and
    lighting, with only 5–11 faces a frame to set the frame's offset. For M5, measure the take's own face (detected in
    the take and matched to the Blender person by place) instead of Blender's face region? Or require the region to be
    skin in the take too? Until then, the eye is the judge on every flag.
79. **The dial in the reel** plays its four steps one after another, full size. If "in a row" meant side by side, the
    row exists as `renders/m4/review/dial_v2.mp4`, or the reel can take a 2×2 grid.
