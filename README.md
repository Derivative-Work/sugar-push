# Sugar Push

**AI-generated. Preliminary: the video is in production, paused, and not published.** A breakup song the singer can't walk out of, set on a West Coast Swing floor that ages from 2015 to 2026 and melts as it goes. The dance's own mechanics carry the argument: the slot (the fixed line the couple dances along) is lock-in, the sugar push is the chorus, "Rotate!" is switching between the same few partners, and the generated-video artifacts (drifting faces, fused hands, cloned crowds) grow with a year counter as public opinion of Big Tech falls. Psychedelic indie pop with alt-R&B soul, 4:15.

**Conflict of interest:** Claude, made by Anthropic, wrote the lyrics, and Anthropic is one of the AI companies this public mood is about; the video says so on screen (Partner 5). Anthropic's Microsoft 365 connector broke in the November 2026 outage that the breakdown cites. The creator worked on Outlook and Word at Microsoft from 2014 to 2017. The cross-lab audits haven't been run yet; any audit finding Claude rejects goes to the human.

This repository is the production record. Claude Code produces the video; a human approves each milestone, picks the takes, supplies what the agent can't reach (Suno, Logic Pro, the instructor's voice, the audits in other labs' apps), and judges the dancing, since the human dances West Coast Swing and the agent doesn't. Every human action is in the human's words in [`log/human_interventions.md`](log/human_interventions.md) (53 so far).

**The logs and decisions are written by the agent and are a record of the work, not a statement of fact about any company or person.**

## Where it stands (December 1, 2026)

- **Done:** the audio check and timing map, the ballroom, the dance rig's plan and physics, a look test of three picture routes, and a 540p Blender animatic of the shots, cut in four slices.
- **Open, in order:**
  1. **The joined hands don't connect.** At two close shots, less than 1 cm² of the follow's skin is within 5 mm of the lead's, and her fingertips sit above his cup instead of inside it (decisions 148). Three candidate holds are being posed as stills for the human to choose from; the class is solved again after that.
  2. **The whip's arms and the tuck's hands** (rig round 42, not installed): his arm under hers round to her back, and tucks led with upright hands (decisions 146, 147).
  3. Then the crowd, one re-render, the facts and audits (M6), the final picture with video generation (M7), and the release (M8). [`docs/plan.md`](docs/plan.md) has the milestones.
- **Video generation** so far keeps the hold only where a keyframe holds the rig's hands; no take has been accepted (decisions 145).

## How the dance is solved

Nobody was filmed. The dancing is an original simulation: no video, motion capture or pose tracking of real dancers. Pattern vocabulary is the generic one a social dancer knows; no routine is recreated. The human's notes shaped it, round by round; the code is plain Python, NumPy and Blender (no learned model in the dance itself).

The solver turns a beat grid into posed bodies in a fixed order, each stage fixed before the next:

**1. Beats.** The song's beats are fitted from the recording and smoothed (the tempo drifts from about 92 to 89 bpm), so a count is always looked up on the beat times. "&" sits at a swung fraction of the beat, and each dancer has a small personal offset and jitter from a seeded stream. Song frames run at 30 fps. ([`timing/`](timing/), [`blender/dance_steps.py`](blender/dance_steps.py))

**2. Choreography.** Patterns (sugar push, side passes, underarm pass, tuck turn, whip, free spin, extended pushes, with holds and rotations) are laid out per couple for the whole song in [`config/m5_sequence.json`](config/m5_sequence.json); 8-count patterns start on the music's phrases. Each pattern gives the intended path of both centres of mass and their facing, plus the steps with their counts.

**3. Physics, at 480 Hz.** Only the centres of mass are simulated. The lead is a near critically damped tracker on his plan. The follow has no engine of her own while connected: she is a point mass that keeps going where she was sent until the connection, a damped spring whose rest length changes by phase (long in the anchor, short in the compression), redirects her; she brakes in her anchor with friction. Released for a free spin, she coasts. Arm reach and body size are hard limits. The stretch on 1 and the compression around 4 come out of this; they aren't drawn in.

**4. Feet follow the weight.** Footfalls are placed from the simulated centre of mass, not the reverse, with the stride, swing and toe-off set so the hips don't drop or lunge. Partners' feet, and each dancer's own legs, are kept apart, with knees planned over the whole span before posing so a fix on one frame can't flick on the next.

**5. Bodies.** Library people (MakeHuman-based, built with MPFB) are posed by forward kinematics and two-bone inverse kinematics per frame: hips on the standing leg, contra-body twist, lean from the connection's stretch, heads looking where the dancer is going. Raised elbows are chosen over the whole span as one continuous way round. ([`blender/dance_body.py`](blender/dance_body.py), [`blender/dance.py`](blender/dance.py))

**6. Hands.** The arms are solved to the connection's targets, then the grip: his hand a cup held sideways, her fingers set into it, her wrist and arm brought to it, with speed and reach limits. It looks ahead: passes over a whole span record what each hand needs and smooth it, so a finger that will have to move starts early. Raised hands are palm to palm in a tuck and cupped in an underarm pass; the whip's connection is his right hand on her back. **This is the part that's still wrong** (above): it solves for nearest bones, and the next version poses one hold once, measured by skin contact, and has the whole dance carry it.

**7. Leans last.** A whisper's lean is added to the lead alone, after everything else. With the lean on or off, the follow's joints and the joined hands are identical (her joints to 0.00 cm, in the spans tested). The lead's styling never changes what the follow feels.

**8. Around the class.** Seven couples and an instructor dance the main floor. A social crowd of 57 couples is solved by the same plan, physics and posing with its own seeded streams ([`blender/dance_crowd.py`](blender/dance_crowd.py)); the 2026 clone floor is one clone couple solved once and placed on every other slot of a 64-couple floor, in unison with the main couple by design ([`blender/dance_clones.py`](blender/dance_clones.py)); a door scene and a third dancer have their own blocking ([`blender/dance_scenes.py`](blender/dance_scenes.py)).

**9. Out of the rig.** Each span writes every dancer's joints per frame (66 points: body, feet, both hands), step times and checks. The animatic draws from those joints; the route being considered for the final picture also uses depth and pose guides.

### How a solve is judged

Two kinds of check, and neither has been enough alone.

- **Numbers on every couple:** feet planted, step timing, connection stretch and compression, peak turn rate, hand and wrist speed (about 1 m/s reads as unhurried), limb jumps of one frame, limbs against limbs (own and partner's), shoulder range, the closed position's openness, contact and clearance, and each cue's lead time from the follow's side ([`blender/dance_audit.py`](blender/dance_audit.py)). Later rounds added elbow kinks, finger snaps, arm order in the whip, skin through a partner's clothes ([`scripts/m5/`](scripts/m5/)); the newest, the hand's path into the whip and a connection's skin contact, are still in `scratch/`. Every install of a new solve is compared with the last one, and solved with and without the whispers.
- **Looking.** Dense frame strips from the side, above, behind and the follow's eyes, and each shot's real camera at 4x on hands.
- **What went wrong first, and why it's written down:** the checks asked for what was easy to measure. A cue timed from where it begins rather than where it can be seen; an underarm pass where she was never under his arm; a whip whose arm ran through hers; "touching" from the nearest bones. In each case the human or a picture caught it. The agent's own measure of it came afterwards. [`log/decisions.md`](log/decisions.md) has all of them.

### Limits

- The connection is a spring and a hand pose, not muscle: no weight transfer through the arms, no skin deformation yet.
- The people are stylized rig figures; hands are coarse (finger meshes of about 1 cm quads).
- The prelude (frames 0 to 321) was solved before the present grip.
- A physical simulation of a lead-follow dance is still a guess at one; a West Coast Swing dancer's review decides.

## How it's being made

| Stage | What | Tools |
| --- | --- | --- |
| Lyrics | Drafted with Claude ([planning chat](docs/planning_chat/)) | Claude |
| Song | One Suno take and its stems ([`docs/suno/`](docs/suno/)); the human edits in Logic Pro and will re-record the instructor | Suno v6, Logic Pro, music-deslop |
| Timing | Beats, counts and section map; 75 shots, each cued | WhisperX, librosa ([`timing/`](timing/), [`config/shot_cues.json`](config/shot_cues.json)) |
| Ballroom, people, dance | An original hall; the people kit from All Systems Operational; the dance solver above | Blender 5.2 (Eevee), MPFB with MakeHuman's CC0 assets, NumPy |
| Cameras and animatic | One camera per shot, checked for who is in view, with rules for who is in view, and each whisper's frames looked at so it can't read as a kiss; the 540p cut | [`blender/m5_animatic.py`](blender/m5_animatic.py), [`scripts/m5/`](scripts/m5/), [`config/m5_cameras.json`](config/m5_cameras.json) |
| Overlays and cards | Year counter, REC dot, lower thirds, fact card | Remotion 4 ([`remotion/`](remotion/)) |
| Generated picture (look tests so far) | FLUX.2 [dev] keyframes, LTX-2.3 takes guided by depth | ComfyUI on an NVIDIA GeForce RTX 5090 |
| Human | Milestone gates, the dance notes, the take, the audio, the audits, every rejected finding | a human |

## What's real, and what's made up

- **The dance, the couples and the hall** are made up. No real people, faces or resemblance to known dancers; labels, not logos, except in factual captions and the fact card.
- **Reference photos** of real ballrooms are private inspiration: never a model input, never on screen, not in this repository.
- **Guardrails:** no children on screen, nothing that reads as a wound or self-harm, uncanny rather than injury, and the undercurrent motifs are never captioned. The window across the street stays lit to the end.
- **The facts and their sources,** line by line, with each company's side: [`docs/sources.md`](docs/sources.md). The fact card (F1–F15) is in [`docs/brief.md`](docs/brief.md), with the disclosure; it's checked against primary sources before release.

## Where things are

- [`docs/brief.md`](docs/brief.md), [`docs/cut_list.md`](docs/cut_list.md): plain-text mirrors of the brief and the 75-shot cut list. [`docs/plan.md`](docs/plan.md): the milestones.
- [`log/production_log.md`](log/production_log.md): every generation, analysis and render, with commands and outputs. [`log/decisions.md`](log/decisions.md): every deviation and choice, and why. [`log/human_interventions.md`](log/human_interventions.md), [`log/ai_changes.md`](log/ai_changes.md) (what the generators changed), [`log/prompts/`](log/prompts/) (every prompt and seed, verbatim), [`log/drafts/`](log/drafts/) (subagents' own reports, some still being written), [`log/audits/`](log/audits/).
- [`blender/`](blender/): the dance (`dance*.py`), the hall (`ballroom*.py`), the crowd and the people (`m4_*`, `m5_*`), and the animatic (`m5_animatic.py`). [`blender/ep/`](blender/ep/): the people kit, with where it came from.
- [`scripts/`](scripts/): one script per step, documented at the top; `scripts/m5/` has the rig and animatic checks. [`config/`](config/): all the numbers, with `seeds.json`. [`timing/`](timing/): beats, sections, shot times. [`remotion/`](remotion/): screens and overlays. [`comfy/`](comfy/): graphs. [`review/`](review/): contact sheets and before-and-after pictures from each gate. [`archive/`](archive/): rejected passes, kept.

## Reproducing it

Large files (audio, figures, generated assets, renders) are not in git; [`MANIFEST.sha256`](MANIFEST.sha256) lists them with checksums and [`scripts/manifest.sh`](scripts/manifest.sh) refreshes it. The commands are in the production log.

- **Environment:** `uv sync` (Python, pinned in `uv.lock`), `npm ci` (Remotion and Puppeteer), Blender 5.2, and ComfyUI for the generated steps.
- **The dance:** `blender -b --factory-startup --python blender/dance.py -- --span chorus1` (spans are named in [`config/dance.json`](config/dance.json)). The whole plan is simulated once and cached; any frame comes out the same from any span.
- **Seeds:** every random process reads [`config/seeds.json`](config/seeds.json) (main seed 41). The figure library and the audio aren't in git, so a clean checkout can read the code and the method but can't render yet.
- **Not in the repository:** `scratch/` (work in progress and review scripts some log entries cite), the reference photos, and the post-filter model (private for now).

## Licences

- **Code:** [MIT](LICENSE). **Video and assets:** [CC BY-NC-SA 4.0](LICENSE-media.md), which lists what it covers; to be confirmed by the human before release (decisions 2). [Remotion](https://www.remotion.dev) has its own licence.

## Credits (so far)

- **Lyrics:** Claude. **Music:** Suno v6, edited by the human. **Video:** Claude Code, in Blender and Remotion, with FLUX.2 [dev] and LTX-2.3 in tests.
- **Dance:** an original simulation, as above. **The people kit** comes from All Systems Operational (MIT); the people are built with MPFB from MakeHuman's CC0 assets.

Not affiliated with or endorsed by any company named here.
