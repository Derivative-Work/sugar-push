"""METADATA.md (human interventions 166), ready to paste at the upload: titles, description, tags, settings, chapters, thumbnails, Shorts and the checklist. Written from docs/youtube_description.txt, config/thumbnails.json,
config/shorts.json and the files as they are, and it stops if YouTube's limits are passed. Also writes subtitles/sugar-push.en.srt (the sung lines as burned in, the whispers and the instructor's calls).
  .venv/bin/python -I scripts/metadata.py <the film's file>"""
import json
import re
import subprocess
import sys
from pathlib import Path

R = Path(__file__).resolve().parents[1]
FILM = Path(sys.argv[1])
D = (R / "docs/youtube_description.txt").read_text().strip()
TH, SH = json.loads((R / "config/thumbnails.json").read_text()), json.loads((R / "config/shorts.json").read_text())
REPO = "https://github.com/Derivative-Work/sugar-push"

PICK = 3                                                                                    # the human's choice (human interventions 169); the thumbnail and the Shorts: "pick" in their configs
ON_YOUTUBE = "Sugar Push: A West Coast Swing breakup song about Big Tech"                       # title 3 as the human typed it at the upload
TITLES = [
    ("Sugar Push", "The song's title. Quiet, and clear only to people who dance."),
    ("Sugar Push | A Breakup Song You Can Cancel Anytime", "The whisper's promise, which the song spends four minutes doubting."),
    ("Sugar Push: A West Coast Swing Breakup Song About Big Tech", "What it is, for both audiences."),
    ("Sugar Push | AI-Generated Music Video", "What it is, in the series' plainest form."),
    ("The Faces Change, the Hands Don't | Sugar Push", "The line that opens each chorus, and the film's last picture."),
    ("An AI Wrote This Breakup Song. It's Partner 5.", "Louder. Claude wrote the words, and Partner 5 (2:36) is \"the one writing this song\"."),
    ("Nobody Was Filmed for This West Coast Swing Video", "Louder. The dance is a simulation; no dancer's video, motion capture or tracking went in. For dancers; the video models' own training isn't known, and the description says so."),
    ("Cover +$3/mo: A Breakup Song", "Louder. The sign on the door (1:22); the $3 is Microsoft 365's price rise of January 2025 (F3)."),
]
TAGS = "Sugar Push, West Coast Swing, WCS, sugar push, breakup song, Big Tech, lock-in, subscription, cancel anytime, AI music video, AI generated, psychedelic pop, indie pop, Claude, Claude Code, Suno, Blender, LTX-2.5, Wan 2.2, Codex, satire, music video, Derivative Work"
SHORTS = {
    "push": ("The Sugar Push, Counted Out | Sugar Push", "\"Sugar on three, push on four.\" The first chorus counts out a sugar push, the West Coast Swing move that ends where it began, then shows one whole from the side.", "The dance is an original simulation, corrected by a West Coast Swing dancer over many rounds; no dancer was filmed or tracked for it."),
    "door": ("Only When I'm at the Door | Sugar Push", "\"Then you hum the old price in my ear, only when I'm at the door.\" A stranger on the bill, a coat, and a window that would like you to stay.",
             "In January 2025 Microsoft added Copilot to its consumer Microsoft 365 plans and raised their US price by $3 a month. Existing subscribers could keep a plan without it at the old price for a limited time; Microsoft's page led there through \"Cancel subscription\". The window in the video is invented."),
    "partner5": ("Partner 5 Wrote This Song | Sugar Push", "\"And the sweet voice in your headphones never had a name of its own.\" Everybody on the floor has become the same two people, and the next partner is the one writing the song.",
                 "Claude (Anthropic) wrote the words and checked the facts. Anthropic has committed to spend at least $47.2 billion with Microsoft on cloud computing by June 2033, used or not (its prospectus, November 2026)."),
    "nobody": ("Nobody Let Go | Sugar Push", "\"And we all held hands in the dark. Nobody let go.\" A verdict in March, a vote on November 3, and nine days later the music stops.",
               "A Los Angeles jury, 10-2, found Meta and YouTube negligent in one plaintiff's case (March 2026); both have appealed, and Google says YouTube is \"not a social media site\" (AP). Voters favored limiting data centers in all but one local measure on November 3 (Ballotpedia, unofficial results). Microsoft 365's email outage lasted 23 h 50 min by Microsoft's report; no mail was lost."),
    "shoes": ("Her Shoes Are Still On | Sugar Push", "\"One sat out on a folding chair, taking all her calls back home. But her shoes, her shoes are still on.\"",
              "France's government plans to have its departments off Teams and Zoom by 2027 (Euronews, January 2026). Forrester expected no European enterprise to leave US cloud providers entirely in 2026. The bridge was drawn by GPT-6.3 Astra (OpenAI) in Codex."),
}
FOOT = f"""AI-generated. Words by Claude (Anthropic), one of the companies the song is about; music by Suno. Every source, and who has a stake: {REPO}/blob/main/docs/sources.md
The full video: https://youtu.be/eK-1lZz8pKM

#Shorts #WestCoastSwing #AIgenerated"""


def clock(s):
    return f"{int(s) // 60}:{int(s) % 60:02d}"


def probe(p):
    o = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=width,height,codec_type,r_frame_rate", "-of", "json", str(p)], capture_output=True, text=True, check=True).stdout)
    v = next(s for s in o["streams"] if s["codec_type"] == "video")
    return float(o["format"]["duration"]), int(o["format"]["size"]), v["width"], v["height"]


def srt():
    ts = lambda f: f"{f // 108000:02d}:{f // 1800 % 60:02d}:{f // 30 % 60:02d},{round(f % 30 * 1000 / 30):03d}"
    C = [(c["from"], c["to"] + 1, ("(whisper) " if c["whisper"] else "") + c["text"]) for c in json.loads((R / "config/captions.json").read_text())["lines"]]
    # the instructor, who isn't captioned in the picture (timing/whisper_instructor.json; words by ear are the human's to check)
    C += [(152, 310, "[Instructor] Five, six, five, six, seven, eight."), (1050, 1110, "[Instructor] Thank your partner. Rotate!"), (3006, 3033, "[Instructor] Rotate!"), (7536, 7562, "[Instructor] Rotate.")]
    C.sort()
    out = []                                                                                # one cue at a time: where two sound at once, both are in the cue
    for t0, t1 in zip(P := sorted({x for c in C for x in c[:2]}), P[1:]):
        w = [c[2] for c in C if c[0] <= t0 and c[1] >= t1]
        if w and out and out[-1][2] == w and out[-1][1] == t0:
            out[-1][1] = t1
        elif w:
            out.append([t0, t1, w])
    (R / "subtitles/sugar-push.en.srt").write_text("".join(f"{i}\n{ts(a)} --> {ts(b)}\n" + "\n".join(w) + "\n\n" for i, (a, b, w) in enumerate(out, 1)))
    return len(out)


dur, size, w, h = probe(FILM)
ch = [(int(m[1]) * 60 + int(m[2]), m[3]) for m in re.finditer(r"(?m)^(\d+):(\d\d) (\w.*)$", D.split("THE FACTS")[0])]
assert ch[0][0] == 0 and all(b[0] - a[0] >= 10 for a, b in zip(ch, ch[1:])) and dur - ch[-1][0] >= 10, "chapters"
assert len(D) <= 5000 and len(TAGS) <= 500 and "<" not in D and ">" not in D, (len(D), len(TAGS))
assert all(len(t) <= 100 for t, _ in TITLES) and all(len(s[0]) <= 100 for s in SHORTS.values())
n = srt()
o = f"""# Upload metadata

YouTube metadata for the video and its Shorts. The video's title and description are as published on December 31, 2026; the rest is as prepared. Written by `scripts/metadata.py` from the description, the configs and the files; run it again after any change to them. The human picks and uploads.

**The upload's checklist:**
- [x] **The human's fact check,** December 31, 2026 (human interventions 169): [`docs/fact_check.md`](docs/fact_check.md) (tick-off sheet, each claim with its source's exact words; six pages to open by hand), with the longer notes in [`docs/sources.md`](docs/sources.md).
- [x] **Looked at again on the day,** December 31, 2026: no certified results found for all the November 3 measures (F10), and no ruling on the appeals in the Los Angeles case (F9).
- [x] **Title, thumbnail and Shorts** picked by the human (same).
- [x] **Licence** confirmed by the human (decisions 2 and 284): MIT for the code, CC BY-NC-SA 4.0 for our part of the video.
- [x] **The repository is public,** since December 31, 2026: the opening card, the end card and the description link to it. Checked on December 31, 2026 for private photos, keys and addresses, the history included (production log 269).
- [x] **The video's address,** https://youtu.be/eK-1lZz8pKM, is in the Shorts' descriptions, the README and the release's text.
- [x] **[Release v1.0](https://github.com/Derivative-Work/sugar-push/releases/tag/v1.0)** is published, December 31, 2026.
- [ ] **The Shorts:** the video is public, so they can go up.

---

## The video (16:9, {w}×{h}, 30 fps)

**File:** `{FILM.as_posix()}` ({clock(dur)}, {size / 2**20:.0f} MB). Captions: `subtitles/sugar-push.en.srt` ({n} cues).

### Title

```
{ON_YOUTUBE}
```

### Thumbnail

`renders/thumbnails/{TH['pick']}.jpg` (1280×720): {TH['thumbs'][TH['pick']]['why']}. The frame is brightened for a small picture; the film isn't.

<details><summary>The titles and thumbnails to choose from, for the record</summary>

| # | Title | Characters | Why it's true |
| --- | --- | --- | --- |
""" + "\n".join(f"| {i} | `{t.replace('|', chr(92) + '|')}` | {len(t)} | {y} |" for i, (t, y) in enumerate(TITLES, 1)) + f"""

YouTube shows about the first 60 characters in most lists; every title here fits.

`renders/thumbnails/<id>.jpg` (1280×720), all of them in `renders/thumbnails/sheet.png`, each with itself at the size of a phone's list. A is the bare frame, B has the title, C is louder. Every word on them is a line of the song, on screen in the film, or a year it shows. The night shots are brightened for a small picture; the film isn't changed.

| Option | Words | Where it's from |
| --- | --- | --- |
""" + "\n".join(f"| {k} | {' / '.join(' '.join(q['text']) for q in t.get('words', [])) or '(none)'} | {t['why']} |" for k, t in TH["thumbs"].items()) + f"""

</details>

### Description

```
{D}
```

{len(D):,} characters (YouTube's limit is 5,000). {len(ch)} chapters, each 10 s or longer, the first at 0:00.

### Tags

```
{TAGS}
```

{len(TAGS)} characters (YouTube's limit is 500).

### Settings

| Setting | Value |
| --- | --- |
| Category | Music |
| Audience | Not made for kids (no children appear) |
| AI use (in "Attributes"; it was "Altered or synthetic content") | **Yes.** Music made by AI as a video's main focus has to be disclosed ([YouTube Help](https://support.google.com/youtube/answer/14328491), read December 31, 2026). The song and the whispers are AI-generated (Suno v6); the instructor's voice is the creator's own. The hall and the dancers are 3D renders with a photographic look by video models (Wan 2.2, LTX-2.5, FLUX.2 [dev]); the bridge was drawn by GPT-6.3 Astra. Nobody in it is a real person, and no real venue is shown. |
| Language / caption language | English (US) / English (US) |
| Captions | Upload `subtitles/sugar-push.en.srt`. The sung lines are burned into the picture; the file adds the instructor's calls, is what a screen reader or a translation needs, and stays off unless a viewer turns it on. |
| License | Standard YouTube License. YouTube's only Creative Commons option is CC BY, which would drop the NC-SA terms; the description states ours. |
| Chapters | From the description |
| End screen | None suggested: the last 5 s are the series' card. If wanted, one element low on the right during the disclosure (from 4:21), clear of its text. |
| Earning money, if wanted | YouTube's [monetization rules](https://support.google.com/youtube/answer/1311392) (read December 31, 2026) refuse "AI-generated content made with generic or unoriginal templates" and allow "using AI to visualize a unique character and narrative you invented". The published record shows which this is. |
| Paid promotion | No. The conflicts of interest are in the description and on the last card. |
| Comments, visibility | The human's choice |

---

## Shorts (9:16, 1080×1920, 30 fps)

The human picked {len(SH['pick'])} of {len(SH['shorts'])} drafts; the others ({', '.join(chr(34) + s['title'] + chr(34) for s in SH['shorts'] if s['id'] not in SH['pick'])}) stay in `renders/shorts/`. Each is one unbroken stretch of the film with its own sound, laid out as the series' earlier ones: the title, the picture whole, the sung line, the film's facts set again larger, and a foot line that says "{SH['foot']}". A strip of stills of each is `renders/shorts/<id>_strip.png`.
"""
for i, s in enumerate((next(s for s in SH["shorts"] if s["id"] == k) for k in SH["pick"]), 1):
    f = R / f"renders/shorts/sugar-push_short_{s['id']}.mp4"
    t, hook, fact = SHORTS[s["id"]]
    q = probe(f) if f.exists() else None
    a, b = s["frames"]
    o += f"""
### {i}. "{s['title']}" (video {clock(a / 30)} to {clock((b + 1) / 30)})

{s['what']}

**File:** `renders/shorts/sugar-push_short_{s['id']}.mp4` ({f"{q[0]:.1f} s, {q[1] / 2**20:.0f} MB" if q else 'not rendered yet'}). Captions: the `.srt` beside it.

Title: `{t}` ({len(t)} characters)

```
{hook}

{fact}

{FOOT}
```
"""
(R / "METADATA.md").write_text(o)
print("METADATA", len(TITLES), "titles,", len(TH["thumbs"]), "thumbnails,", len(SH["pick"]), "Shorts picked;", "description", len(D), "characters;", n, "caption cues")
