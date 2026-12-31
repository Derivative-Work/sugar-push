import re
from pathlib import Path
P=Path('README.md'); t=P.read_text()
def sec(name,new):
    global t
    m=re.search(rf"(?ms)^## {re.escape(name)}.*?(?=^## |\Z)",t); assert m,name
    t=t[:m.start()]+new.strip()+"\n\n"+t[m.end():]
i=t.index("## Where it stands")
t='''# Sugar Push

**AI-generated. The film is finished but for the human's last looks, and not published yet.** A breakup song the singer can't walk out of, set on a West Coast Swing floor that ages from 2015 to 2026 and melts as it goes. The dance's own mechanics carry the argument: the slot (the fixed line the couple dances along) is lock-in, the sugar push is the chorus, "Rotate!" is switching between the same few partners, and the generated-video artifacts (drifting faces, fused hands, cloned crowds) grow with a year counter as public opinion of Big Tech falls. Psychedelic indie pop with alt-R&B soul, 4:41 with the credits.

**Conflict of interest:** Claude, made by Anthropic, wrote the lyrics, checked the facts and produced the video, and Anthropic is one of the AI companies this public mood is about; the video says so on screen (Partner 5, and the last card). Anthropic has promised Microsoft, Google and Amazon more than $270 billion for computing, and all three own shares in it. Its Microsoft 365 connector failed many requests in the November 2026 outage that the breakdown cites. OpenAI and Meta, both in the song, made tools used here (Codex, SAM 3.1). The creator worked on Outlook and Word at Microsoft from 2014 to 2017. ChatGPT, Gemini and Copilot reviewed an earlier cut ([`log/audits/`](log/audits/)); what Claude didn't take from them went to the human.

This repository is the production record. Claude Code produces the video; a human approves each milestone, picks the takes, supplies what the agent can't reach (Suno, Logic Pro, the instructor's voice, the audits in other labs' apps), and judges the dancing, since the human dances West Coast Swing and the agent doesn't. Every human action is in the human's words in [`log/human_interventions.md`](log/human_interventions.md) (167 so far; well over half are about the dance or the hands).

**The logs and decisions are written by the agent and are a record of the work, not a statement of fact about any company or person.**

**To check it yourself:** [`docs/fact_check.md`](docs/fact_check.md) is a tick-off sheet of every number, caption and fact-bearing lyric with its source's exact words. [`docs/sources.md`](docs/sources.md) has the longer notes, with each company's side and where the song goes beyond its source. [`METADATA.md`](METADATA.md) has the title, thumbnail and Shorts options.

'''+t[i:]
m=re.search(r"(?ms)^## Where it stands.*?(?=^## )",t)
t=t[:m.start()]+'''## Where it stands (December 31, 2026)

- **Done:** the whole film at 1080p with its photographed look, the drawn bridge, captions burned in, the final sound, the sources, and three other labs' reviews.
- **Waiting for the human:** a last look at the sections not yet accepted (the opening, 1:40 to the end), their own fact check, the title, the thumbnail and which Shorts to use, and the licence.
- **Before release:** certified results of the November 3 measures, if they are out ([`docs/sources.md`](docs/sources.md), F10).

'''+t[m.end():]
t=t.replace("## How the dance is solved\n",'''## How the dance was made

Nobody was filmed, and no video, motion capture or pose tracking of a dancer went in. The agent wrote a simulation; a human who dances watched it, said in a sentence or two what was wrong, and the agent turned each sentence into something it could measure. It took 23 rounds to get the dance close enough to go on, and the hands took until the last week. This is the order it happened in; the [solver itself](#how-the-dance-is-solved) is below.

**1. The textbook version was wrong because it was the textbook.** The first dancers hit every count and every mark. The human's note: "The dancing reads about as close to dancing as Waymo cars read as driving in 2018: the fundamentals are all there, but it's following the textbook *way* too closely, like a beginner driver treating road lines like rails". So the steps stopped being the input. The connection became a spring and the follow a mass that keeps going until it redirects her, which is how instructors explain it; the stretch on 1, the compression on 4 and her being a little behind him come out of that and aren't drawn.

**2. A lead is a signal somebody has to read in time.** "The signals the leads are giving seem late, causing the follows to appear to have to catch up." The agent had been timing each cue from where it starts. Seen from where she stands, it has to be readable a count before she needs it. The cues moved earlier three times, and the check now looks from the follow's side.

**3. A move is a shape between two people, not a label.** The underarm pass passed the agent's test and still wasn't one: "It's still not under the arm". The test asked whether her head crossed a line from his shoulder to his hand; the real question is whether she crosses his front under a raised arm. Each move got its defining geometry written down in his body's frame, and that is what is checked.

**4. The hands were the hardest part.** The human gave the hold in words, then in two photographs (private, looked at and never used as an input): his hand is held sideways like a cup, her fingers drop into it, the thumbs stay out of the way, and "**Neither partner is grabbing the other partner's hands** -- doing so is a recipe for injury." The early solver brought the nearest bones together and called it touching; now one hold is posed once, measured by the area of skin that meets, and carried through the whole dance. In a turn her hand rotates in his loose fingers. Turns led with raised palms never came right by simulation alone, and after weeks they were parked at the best version instead of being perfected.

**5. The dance is recorded once and replayed.** Every couple's solved bones are saved, checksummed and played back in every shot, so a camera or a lamp can change without the dancers dancing differently. A shot that would need a new solve stops instead of making one up. The class is seven couples and an instructor; the crowd is 57 more couples from the same solver, thinning out over the years, with women leading and men following among them. In 2026 the copies are one couple solved once and set down on every place on the floor.

**6. The photographed look had to be made to follow it.** Asked to make the render look real, the video models kept the clothes and the light and made up a dance of their own. It looked right in stills; the human saw it in motion: the lead's head shook, and the crowd "no longer" danced West Coast Swing. Since then each shot starts from this project's own path-traced render. Its grey picture guides every frame, a few stills made over it (Wan 2.2) set the faces and cloth, LTX-2.5 fills in the movement between them, and the light is the render's own. Every take's heads and bodies are measured against the recorded dance before anybody is shown it.

**7. The better it looked, the more the dance showed.** Once the picture was real enough to judge, the human found two faults no check had: "Leads should always step back on 1 to create the pull the follow feels", and "The hands should just push into each other so either partner can exit if it becomes necessary." Both were edits on the recordings (every lead now takes a real step of 24 to 34 cm, his hips going back about 22), not a new solve, so nothing else moved.

**8. Where it breaks on purpose.** The dance stays right to the end. What fails is the picture: a face that becomes another man's in a failure the model really made, hands that merge only where the video has lost data, and one clean merge, at the end.

**What checking taught the agent:** a measure that is easy to take is often the wrong one. Stills hide motion, small pictures hide hands, and a number the agent invents will agree with the agent. Each of the rules above is a sentence of the human's first and a check second.

## How the dance is solved
''',1)
a="Nobody was filmed. The dancing is an original simulation: no video, motion capture or pose tracking of real dancers. Pattern vocabulary is the generic one a social dancer knows; no routine is recreated. The human's notes shaped it, round by round; the code is plain Python, NumPy and Blender (no learned model in the dance itself)."; assert a in t
t=t.replace(a,"Pattern vocabulary is the generic one a social dancer knows; no routine is recreated. The code is plain Python, NumPy and Blender, with no learned model in the dance itself.")
a="**This is the part that's still wrong** (above): it solves for nearest bones, and the next version poses one hold once, measured by skin contact, and has the whole dance carry it."; assert a in t
t=t.replace(a,"One hold is posed once, measured by skin contact, and the whole dance carries it; thumbs never close on a partner, and on 4 the hands push into each other ([`config/grip_rig.json`](config/grip_rig.json)).")
m=re.search(r"(?m)^\*\*9\. Out of the rig\.\*\*.*$",t); assert m
t=t[:m.start()]+"**9. Out of the rig.** Each span writes every dancer's joints per frame (66 points: body, feet, both hands), their keyed bones, step times and checks. Every shot replays those bones ([`blender/m5_shot.py`](blender/m5_shot.py)); the cameras, the captions' places and the measuring of generated takes all read the same files."+t[m.end():]
m=re.search(r"(?ms)^### Limits.*?(?=^## )",t); assert m
t=t[:m.start()]+'''### Limits

- The connection is a spring and a hand pose, not muscle: no weight goes through the arms.
- Raised-hand turns are the weakest part of the dance, and the cameras know it.
- The people under the look are stylized figures with coarse hands; close hands in the film are a second, sculpted model with photographed skin carried over it.
- A physical simulation of a lead-follow dance is still a guess at one; a West Coast Swing dancer's review decides.

'''+t[m.end():]
sec("How it's being made",'''## How it's being made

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
| Human | Milestone gates, every note on the dance, the take, the audio, the reviews, the last word on every rejected finding | a human |''')
t=t.replace("no children on screen, nothing that reads as a wound or self-harm, uncanny rather than injury, and the undercurrent motifs are never captioned. The window","no children on screen, nothing that reads as a wound or self-harm, uncanny rather than injury. The window")
a=re.search(r"(?m)^- \*\*The facts and their sources,\*\*.*$",t); assert a
t=t[:a.start()]+"- **The facts and their sources,** line by line, with each company's side: [`docs/sources.md`](docs/sources.md); as a tick-off sheet with the exact words: [`docs/fact_check.md`](docs/fact_check.md)."+t[a.end():]
a="- [`docs/brief.md`](docs/brief.md), [`docs/cut_list.md`](docs/cut_list.md):"; assert a in t
t=t.replace(a,"- [`METADATA.md`](METADATA.md): titles, description, tags, chapters, thumbnails, Shorts and the checklist before the upload. [`docs/sources/`](docs/sources/): the text of the pages cited, as saved.\n"+a)
t=t.replace("(subagents' own reports, some still being written)","(subagents' own reports)")
t=re.sub(r"(?m)^- \*\*Lyrics:\*\* Claude\. \*\*Music:\*\*.*$","- **Lyrics:** Claude. **Music:** Suno v6, edited by the human, who is also the instructor's voice. **Video:** Claude Code, with the tools above. **The phone's buzz:** \"Cell Phone Vibrate\" by DrewsifStalin, from Freesound via Pixabay.",t)
t=t.replace("## Credits (so far)","## Credits")
P.write_text(t)
