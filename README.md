# Sugar Push

**Watch:** [the video](https://youtu.be/eK-1lZz8pKM) · [the release](https://github.com/Derivative-Work/sugar-push/releases/tag/v1.0) (the files, the audio and the generated takes)

**AI-generated.** A breakup song the singer can't walk out of, set on a West Coast Swing floor that ages from 2015 to 2026 and melts as it goes. The dance's own mechanics carry the argument: the slot (the fixed line the couple dances along) is lock-in, the sugar push is the chorus, "Rotate!" is switching between the same few partners, and the generated-video artifacts (drifting faces, fused hands, cloned crowds) grow with a year counter as public opinion of Big Tech falls. Psychedelic indie pop with alt-R&B soul, 4:41 with the credits.

**Conflict of interest:** Claude, made by Anthropic, wrote the lyrics, checked the facts and produced the video, and Anthropic is one of the AI companies this public mood is about; the video says so on screen (Partner 5, and the last card). Anthropic has promised Microsoft, Google and Amazon more than $270 billion for computing, and all three own shares in it. Its Microsoft 365 connector failed many requests in the November 2026 outage that the breakdown cites. OpenAI and Meta, both in the song, made tools used here (Codex, SAM 3.1). The creator worked on Outlook and Word at Microsoft from 2014 to 2017. ChatGPT, Gemini and Copilot reviewed an earlier cut ([`log/audits/`](log/audits/)); what Claude didn't take from them went to the human.

This repository is the production record. Claude Code produced the video; a human approved each milestone, picked the takes, supplied what the agent can't reach (Suno, Logic Pro, the instructor's voice, the audits in other labs' apps), and judged the dancing, since the human dances West Coast Swing and the agent doesn't. Every human action is in the human's words in [`log/human_interventions.md`](log/human_interventions.md) (173 entries; about half are on the dance or the hands).

**The logs and decisions are written by the agent and are a record of the work, not a statement of fact about any company or person.**

**To check it yourself:** [`docs/fact_check.md`](docs/fact_check.md) is a tick-off sheet of every number, caption and fact-bearing lyric with its source's exact words. [`docs/sources.md`](docs/sources.md) has the longer notes, with each company's side and where the song goes beyond its source. [`METADATA.md`](METADATA.md) has the title, the description and the Shorts.

## Released December 31, 2026

- **[The video](https://youtu.be/eK-1lZz8pKM):** 4:41 at 1080p, with the sung lines burned in and a captions file beside it.
- **[Release v1.0](https://github.com/Derivative-Work/sugar-push/releases/tag/v1.0):** the upload file, the captions, the thumbnail, three Shorts cut from the film, the audio, every generated still and take that was kept, and what Codex made, with checksums.
- **Approved by the human** the same day: the cut, the facts, the licence, the title, the thumbnail and the Shorts.
- **Still open in the facts:** certified results of the November 3 measures ([`docs/sources.md`](docs/sources.md), F10); both appeals in the Los Angeles case (F9). Both last looked up on December 31, 2026.

## How the dance was made

Nobody was filmed, and no video, motion capture or pose tracking of a dancer went in. The agent wrote a simulation; a human who dances watched it, said in a sentence or two what was wrong, and the agent turned each sentence into something it could measure. It took 23 rounds to get the dance close enough to go on, and the hands took until the last week. This is the order it happened in; the [solver itself](#how-the-dance-is-solved) is below.

**1. The textbook version was wrong because it was the textbook.** The first dancers hit every count and every mark. The human's note: "The dancing reads about as close to dancing as Waymo cars read as driving in 2018: the fundamentals are all there, but it's following the textbook *way* too closely, like a beginner driver treating road lines like rails". So the steps stopped being the input. The connection became a spring and the follow a mass that keeps going until it redirects her, which is how instructors explain it; the stretch on 1, the compression on 4 and her being a little behind him come out of that and aren't drawn.

**2. A lead is a signal somebody has to read in time.** "The signals the leads are giving seem late, causing the follows to appear to have to catch up." The agent had been timing each cue from where it starts. Seen from where she stands, it has to be readable a count before she needs it. The cues moved earlier three times, and the check now looks from the follow's side.

**3. A move is a shape between two people, not a label.** The underarm pass passed the agent's test and still wasn't one: "It's still not under the arm". The test asked whether her head crossed a line from his shoulder to his hand; the real question is whether she crosses his front under a raised arm. Each move got its defining geometry written down in his body's frame, and that is what is checked.

**4. The hands were the hardest part.** The human gave the hold in words, then in two photographs (private, looked at and never used as an input): his hand is held sideways like a cup, her fingers drop into it, the thumbs stay out of the way, and "**Neither partner is grabbing the other partner's hands** -- doing so is a recipe for injury." The early solver brought the nearest bones together and called it touching; now one hold is posed once, measured by the area of skin that meets, and carried through the whole dance. In a turn her hand rotates in his loose fingers. Turns led with raised palms never came right by simulation alone, and after ten days of notes they were parked at the best version.

**5. The dance is recorded once and replayed.** Every couple's solved bones are saved, checksummed and played back in every shot, so a camera or a lamp can change without the dancers dancing differently. A replaying shot never falls back to a new solve: a missing or changed file stops the render. The class is seven couples and an instructor; the crowd is 57 more couples from the same solver, thinning out over the years, with women leading and men following among them. In 2026 the copies are one couple solved once and set down on every place on the floor.

**6. The photographed look had to be made to follow it.** Asked to make the render look real, the video models kept the clothes and the light and made up a dance of their own. It looked right in stills; the human saw it in motion: the lead's head was shaking, and "the background dancers are not doing WCS anymore". Since then each shot starts from this project's own path-traced render. Its grey picture guides every frame, a few stills made over it (Wan 2.2) set the faces and cloth, LTX-2.5 fills in the movement between them, and the light is the render's own. Every take's heads and bodies are measured against the recorded dance before anybody is shown it.

**7. The better it looked, the more the dance showed.** Once the picture was real enough to judge, the human found two faults no check had: "Leads should always step back on 1 to create the pull the follow feels", and "The hands should just push into each other so either partner can exit if it becomes necessary." Both were edits on the recordings (every lead now takes a real step of 24 to 34 cm, his hips going back about 22), not a new solve, so nothing else moved. The last new camera, the whole push from the side at 1:00, showed one more: her far elbow still swinging down from the raised hand of the move before. In that shot the far arms are now the mirror image of the near ones.

**8. The dance stays right to the end; the picture doesn't.** What fails on purpose is the image, never the steps: [the next section](#how-the-melt-was-made).

**What checking taught the agent:** a measure that is easy to take is often the wrong one. Stills hide motion, small pictures hide hands, and a number the agent invents will agree with the agent. Each of the rules above is a sentence of the human's first and a check second.

## How the melt was made

The film's faces drift, its crowd turns into copies and its hands grow together as the year counter climbs. The rule the human set is that this has to look like an old video model failing, not like an effect: "I know the line I'm going for is razor thin". So wherever it could be, the failure is a real one, caused on purpose and then kept.

**1. It starts late and in one place at a time.** 2015 is clean. In 2025 a half-transparent stranger appears on the floor and the first joined hands break up (5). In chorus 2 the lead's face and hair change on every turn, while his build, shirt and hands stay, so he reads as one partner behind many faces. In verse 3 a face changes within a shot, and the banner's lettering is what the model wrote when asked for "Sponsored". By 2026 the floor is copies. The Follow's face never changes; where a model changed it, it was put back from our own render.

**2. The copied crowd is a real copy.** One couple's dance is solved once and set down on every place of a 64-couple floor, with one face and one haircut. The look has to keep it so: left freer, the image model turned the copies into different people. The boards bend in slow waves of up to 33 pixels, and the dancers and the lights over them bend along; the lit slot line is ours and stays straight.

**3. A face that slips (Partner 5, 2:36).** The first version was built: three men, told apart by outline so that a phone would show it, laid over each other and pushed into one another. The human's note: "It's reading too intentional rather than an effect of an old model". What is in the film has nothing laid over anything. The video model (LTX-2.5) got start pictures that contradict each other about who the man is (himself, an older man with a silver beard, himself again), our render's movement, which never changes, and a first stage of only 576 × 320 pixels, too small to hold a face together. It had to get from one man to the other by itself, and lost him on the way. Of fourteen takes, one was kept; its detail was filled in by the second stage alone, turned down so that it wouldn't repair him. "That's it, keep going."

**4. The same recipe for the last partners.** In the final chorus and in the wide shot of the ending he becomes another man on the beat: one movement all the way through, and stills that disagree with it. When the guide itself changed men on the beat, the result was plain cuts, not melting. When one partner came out with plastic skin and a cap of hair, the human saw it at once ("looks CG rather than melted"): the face may be another man's, but it has to be a photographed man's.

**5. Hands that merge only where the video is missing.** At 1:37, in chorus 2, in the breakdown and in the final chorus the hands seem to fuse inside bands of broken picture. Squares over the hands came first ("still reads a censor to me"). Then the human asked for "glitch artifacts from dropped data (such as a missed P frame)", and next whether it could stay "localized to the hands [...] horizontal bands of video". It can, because video does break that way: the finished shot is encoded as H.264 in short slices, runs of blocks along a row; the slices that carry the hands are taken out of the stream; and an ordinary decoder makes what it can of the rest, repeating the picture before. Nothing is drawn; only the blocks that come out wrong are shown, and a block that would put a dark or red patch on skin is put back. Under the bands are two ordinary hands. ([`scripts/m5/pdrop.py`](scripts/m5/pdrop.py), and [`cutdrop.py`](scripts/m5/cutdrop.py) for the changes of partner)

**6. One clean merge, at the end.** "The idea is to avoid spoiling the clean merge at the end": only in the last shots do the hands grow together in full view. The joined skin is modeled in the render, one surface from his hand to hers, and the look is laid over it in a single take, under the light that makes the join readable.

**7. The bridge doesn't melt.** The partner who sits out is drawn, and stays whole. The first drawn version changed the length of fingers and bent a wrist too far: "It's AI melt, yes, but not the right kind and not at the right time." It was drawn again over a film made for it to follow.

**How it was checked:** every changing face and every merge at full size, for anything that could be read as a wound (nothing red, no dark gaps, no torn skin), and again at 426 × 240 and 150 kbit/s, since a change that only shows at full quality is lost on a phone. What the models changed that nobody had asked for, kept or not, is in [`log/ai_changes.md`](log/ai_changes.md).

## How the dance is solved

Pattern vocabulary is the generic one a social dancer knows; no routine is recreated. The code is plain Python, NumPy and Blender, with no learned model in the dance itself.

The solver turns a beat grid into posed bodies in a fixed order, each stage fixed before the next:

**1. Beats.** The song's beats are fitted from the recording and smoothed (the tempo drifts from about 92 to 89 bpm), so a count is always looked up on the beat times. "&" sits at a swung fraction of the beat, and each dancer has a small personal offset and jitter from a seeded stream. Song frames run at 30 fps. ([`timing/`](timing/), [`blender/dance_steps.py`](blender/dance_steps.py))

**2. Choreography.** Patterns (sugar push, side passes, underarm pass, tuck turn, whip, free spin, extended pushes, with holds and rotations) are laid out per couple for the whole song in [`config/m5_sequence.json`](config/m5_sequence.json); 8-count patterns start on the music's phrases. Each pattern gives the intended path of both centres of mass and their facing, plus the steps with their counts.

**3. Physics, at 480 Hz.** Only the centres of mass are simulated. The lead is a near critically damped tracker on his plan. The follow has no engine of her own while connected: she is a point mass that keeps going where she was sent until the connection, a damped spring whose rest length changes by phase (long in the anchor, short in the compression), redirects her; she brakes in her anchor with friction. Released for a free spin, she coasts. Arm reach and body size are hard limits. The stretch on 1 and the compression around 4 come out of this; they aren't drawn in.

**4. Feet follow the weight.** Footfalls are placed from the simulated centre of mass, not the reverse, with the stride, swing and toe-off set so the hips don't drop or lunge. Partners' feet, and each dancer's own legs, are kept apart, with knees planned over the whole span before posing so a fix on one frame can't flick on the next.

**5. Bodies.** Library people (MakeHuman-based, built with MPFB) are posed by forward kinematics and two-bone inverse kinematics per frame: hips on the standing leg, contra-body twist, lean from the connection's stretch, heads looking where the dancer is going. Raised elbows are chosen over the whole span as one continuous way round. ([`blender/dance_body.py`](blender/dance_body.py), [`blender/dance.py`](blender/dance.py))

**6. Hands.** The arms are solved to the connection's targets, then the grip: his hand a cup held sideways, her fingers set into it, her wrist and arm brought to it, with speed and reach limits. It looks ahead: passes over a whole span record what each hand needs and smooth it, so a finger that will have to move starts early. Raised hands are palm to palm in a tuck and cupped in an underarm pass; the whip's connection is his right hand on her back. One hold is posed once, measured by skin contact, and the whole dance carries it; thumbs never close on a partner, and on 4 the hands push into each other ([`config/grip_rig.json`](config/grip_rig.json)).

**7. Leans last.** A whisper's lean is added to the lead alone, after everything else. With the lean on or off, the follow's joints and the joined hands are identical (her joints to 0.00 cm, in the spans tested). The lead's styling never changes what the follow feels.

**8. Around the class.** Seven couples and an instructor dance the main floor. A social crowd of 57 couples is solved by the same plan, physics and posing with its own seeded streams ([`blender/dance_crowd.py`](blender/dance_crowd.py)); the 2026 clone floor is one clone couple solved once and placed on every other slot of a 64-couple floor, in unison with the main couple by design ([`blender/dance_clones.py`](blender/dance_clones.py)); a door scene and a third dancer have their own blocking ([`blender/dance_scenes.py`](blender/dance_scenes.py)).

**9. Out of the rig.** Each span writes every dancer's joints per frame (66 points: body, feet, both hands), their keyed bones, step times and checks. The class's shots replay those bones ([`blender/m5_shot.py`](blender/m5_shot.py)); the cameras, the captions' places and the measuring of generated takes all read the same files.

### How a solve is judged

Two kinds of check, and neither has been enough alone.

- **Numbers on every couple:** feet planted, step timing, connection stretch and compression, peak turn rate, hand and wrist speed (about 1 m/s reads as unhurried), limb jumps of one frame, limbs against limbs (own and partner's), shoulder range, the closed position's openness, contact and clearance, and each cue's lead time from the follow's side ([`blender/dance_audit.py`](blender/dance_audit.py)). Later rounds added elbow kinks, finger snaps, arm order in the whip, skin through a partner's clothes ([`scripts/m5/`](scripts/m5/)); the newest, the hand's path into the whip and a connection's skin contact, are still in `scratch/`. Every install of a new solve is compared with the last one, and solved with and without the whispers.
- **Looking.** Dense frame strips from the side, above, behind and the follow's eyes, and each shot's real camera at 4x on hands.
- **What went wrong first, and why it's written down:** the checks asked for what was easy to measure. A cue timed from where it begins rather than where it can be seen; an underarm pass where she was never under his arm; a whip whose arm ran through hers; "touching" from the nearest bones. In each case the human or a picture caught it. The agent's own measure of it came afterwards. [`log/decisions.md`](log/decisions.md) has all of them.

### Limits

- The connection is a spring and a hand pose, not muscle: no weight goes through the arms.
- Raised-hand turns are the weakest part of the dance, and the cameras know it.
- The people under the look are stylized figures with coarse hands; close hands in the film are a second, sculpted model with photographed skin carried over it.
- A physical simulation of a lead-follow dance is still a guess at one; a West Coast Swing dancer's review decides.

## How it was made

| Stage | What | Tools |
| --- | --- | --- |
| Lyrics | Drafted with Claude ([planning chat](docs/planning_chat/)) | Claude |
| Song | One Suno take and its stems ([`docs/suno/`](docs/suno/)); the human edited it in Logic Pro and recorded the instructor | Suno v6, Logic Pro, music-deslop |
| Timing | Beats, counts and section map; every shot cued to a word or a count | WhisperX, librosa ([`timing/`](timing/), [`config/shot_cues.json`](config/shot_cues.json)) |
| Ballroom, people, dance | An original hall; the people kit from All Systems Operational; the dance above | Blender 5.2, MPFB with MakeHuman's CC0 assets, NumPy |
| Clothes, hair, the coat | The couple's and the coat, modeled from the agent's briefs ([`log/prompts/codex/`](log/prompts/codex/)) | GPT-6.3 Astra (OpenAI), in Codex |
| The photographed look | Stills over our render, then takes between them, then our render's light ([`scripts/m5/look.py`](scripts/m5/look.py), [`config/m5_look.json`](config/m5_look.json)) | Wan 2.2 (Alibaba), LTX-2.5 (Lightricks), FLUX.2 [dev] (Black Forest Labs), in ComfyUI on one RTX 5090 |
| The bridge | Drawn over a film made for it to follow | GPT-6.3 Astra in Codex, LTX-2.5, FLUX.2 [dev], SAM 3.1 (Meta) |
| The lost video on the hands | Real H.264 with slices dropped, not an effect ([`log/decisions.md`](log/decisions.md) 262, 263) | FFmpeg |
| Words on screen | Year, counts, facts and their sources, captions, cards | Remotion 4 ([`remotion/`](remotion/)) |
| Reviews | Three labs' apps on an earlier cut ([`log/audits/`](log/audits/)) | ChatGPT, Gemini, Copilot |
| Human | Milestone gates, every note on the dance, the take, the audio, the reviews, the last word on every rejected finding | a human |

## What's real, and what's made up

- **The dance, the couples and the hall** are made up. No real people, faces or resemblance to known dancers; labels, not logos, except in factual captions and the fact card.
- **Reference photos** of real ballrooms are private inspiration: never a model input, never on screen, not in this repository.
- **Guardrails:** no children on screen, nothing that reads as a wound or self-harm, uncanny rather than injury. The window across the street stays lit to the end.
- **The facts and their sources,** line by line, with each company's side: [`docs/sources.md`](docs/sources.md); as a tick-off sheet with the exact words: [`docs/fact_check.md`](docs/fact_check.md).

## Where things are

- [`METADATA.md`](METADATA.md): titles, description, tags, chapters, thumbnails, Shorts and the upload checklist. [`docs/sources/`](docs/sources/): the text of the official pages cited, as saved (news articles are quoted in the sheet, not republished).
- [`docs/brief.md`](docs/brief.md), [`docs/cut_list.md`](docs/cut_list.md): plain-text mirrors of the brief and the 75-shot cut list. [`docs/plan.md`](docs/plan.md): the milestones.
- [`log/production_log.md`](log/production_log.md): every generation, analysis and render, with commands and outputs. [`log/decisions.md`](log/decisions.md): every deviation and choice, and why. [`log/human_interventions.md`](log/human_interventions.md), [`log/ai_changes.md`](log/ai_changes.md) (what the generators changed), [`log/prompts/`](log/prompts/) (every prompt and seed, verbatim), [`log/drafts/`](log/drafts/) (subagents' own reports), [`log/audits/`](log/audits/).
- [`blender/`](blender/): the dance (`dance*.py`), the hall (`ballroom*.py`), the crowd and the people (`m4_*`, `m5_*`), and the animatic (`m5_animatic.py`). [`blender/ep/`](blender/ep/): the people kit, with where it came from.
- [`scripts/`](scripts/): one script per step, documented at the top; `scripts/m5/` has the rig and animatic checks. [`config/`](config/): all the numbers, with `seeds.json`. [`timing/`](timing/): beats, sections, shot times. [`remotion/`](remotion/): screens and overlays. [`comfy/`](comfy/): graphs. [`review/`](review/): contact sheets and before-and-after pictures from each gate. [`archive/`](archive/): rejected passes, kept.

## Reproducing it

Large files (audio, figures, generated assets, renders) are not in git; [`MANIFEST.sha256`](MANIFEST.sha256) lists them with checksums. [The release](https://github.com/Derivative-Work/sugar-push/releases/tag/v1.0) has the ones that can't be made again exactly: `inputs-audio.tar` and the `takes-m4` and `takes-m5` tars unpack at the repository's root, `takes-codex.tar` into a folder of its own. The commands for the rest are in the production log.

- **Environment:** `uv sync` (Python, pinned in `uv.lock`), `npm ci` (Remotion and Puppeteer), Blender 5.2, and ComfyUI for the generated steps.
- **The dance:** `blender -b --factory-startup --python blender/dance.py -- --span chorus1` (spans are named in [`config/dance.json`](config/dance.json)). The whole plan is simulated once and cached; any frame comes out the same from any span.
- **Seeds:** every random process reads [`config/seeds.json`](config/seeds.json) (main seed 41). The audio is in the release, but the figure library isn't published, so a clean checkout can read the code and the method but can't render yet.
- **Not in the repository:** most of `scratch/` (work in progress and review scripts some log entries cite; the 55 small settings and scripts that the code and configs name are here, at the paths they are called by), the solver's tables of the hands (106 MB, needed only to solve the dance again, not to replay it), the reference photos, and the post-filter model (private for now).

## Licences

- **Code:** [MIT](LICENSE). **Video and assets:** [CC BY-NC-SA 4.0](LICENSE-media.md), which lists what it covers. [Remotion](https://www.remotion.dev) has its own licence.

## Credits

- **Lyrics:** Claude. **Music:** Suno v6, edited by the human, who is also the instructor's voice. **Video:** Claude Code, with the tools above. **The phone's buzz:** "Cell Phone Vibrate" by DrewsifStalin, from Freesound via Pixabay.
- **Dance:** an original simulation, as above. **The people kit** comes from All Systems Operational (MIT); the people are built with MPFB from MakeHuman's CC0 assets.

Not affiliated with or endorsed by any company named here.
