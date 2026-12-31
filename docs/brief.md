<!-- Plain-text mirror of the Claude Doc https://claude.ai/artifact/MctWPu388YjJNuZmGg27Xz (main tab, rev 52), read with the docs tools. The doc is the source of truth. Regenerate: scripts/mirror_brief.py. -->

# Sugar Push

2026-11-18 · Albert Armea

## Concept

**Sugar Push is a breakup song the singer can't walk out of, set on a West Coast Swing floor that ages from 2015 to 2026 and melts as it goes.** The dance's own mechanics carry the argument, so the lyrics never have to lecture.
- **The slot is lock-in.** West Coast Swing is danced along a fixed line, and staying in your slot is etiquette. The follow can travel as far as she likes, as long as it's back and forth on the same line.
- **The sugar push is the chorus.** Pulled in on 1 and 2, "sugar" on 3, "push" on 4, anchor on 5-and-6, right back where she started. "Push" doubles as push notifications.
- **The rotation is switching.** The instructor calls "Rotate!" and the follow moves to a new lead. There are only a few leads, so she keeps landing with the same ones. Each lead carries one grievance, named in a lower third.
- **The artifacts are the decline.** 2015 is nearly clean. By 2026 the leads drift into one another on every turn, hands fuse at the connection and the crowd clones itself. A year counter says why it's getting worse.

**Why 2015.** It was the high-water mark: [Pew](https://www.pewresearch.org/fact-tank/2019/07/29/americans-have-become-much-less-positive-about-tech-companies-impact-on-the-u-s/) found 71% of Americans saw tech companies as a positive force in 2015, and 50% in 2019. It's also when West Coast Swing floors danced to this kind of downtempo indie and R&B, so the floor and the sound share a year.

**Tone.** Sweet on top, dark underneath. The groove stays lazy and sensual while the lyrics describe compulsion and being watched. A low whisper speaks the partner's lines in retention-marketing language ("Cancel anytime"). The singer still enjoys the dance, which is truer to the data than a villain-and-victim story. The darkness comes from compulsion and surveillance, never violence.

**Where it sits.** A season 2 bookend, either the opener or the year-end episode. Keep it a few weeks from All Systems Operational, which shares the mid-2010s indie era.

## Style prompt and generation notes

**The sound is ZABA's own toolkit, described by ingredient and never by name.** Critics describe obscure tropical percussion, hard-hitting hip-hop basslines, xylophone over pizzicato strings, sparse groove-driven arrangements and husky, sensual vocals ([Wikipedia's summary of reviews](https://en.wikipedia.org/wiki/Zaba_%28album%29)). [Paste](https://www.pastemagazine.com/music/glass-animals/glass-animals-zaba-review) called it playful and dark, so the darkness is native to the style and the prompt adds no horror cues.

```
psychedelic indie pop with alt-R&B soul, 92 bpm, sparse groove-driven electronic arrangement, hard-hitting hip-hop bassline up front, in-the-box drum samples with a lazy swing, earthy wooden percussion (woodblock, claves, guiro, shakers), found-sound percussion from kitchen utensils and toy instruments, xylophone and pizzicato strings, dark deep synths, clean electric guitar slipping between the electronics, dripping reverb that melts at the edges, husky soulful falsetto, intimate and sensual, final chorus stacked into a choir of one voice, low whispered doubles, playful, gorgeous and dark
```

Short version, for generators that cap the style prompt at about 200 characters:

```
psychedelic indie pop, alt R&B, 92 bpm, hip-hop bassline, wooden percussion, guiro, xylophone, pizzicato, dark synths, dripping reverb, husky falsetto, layered choir, sparse, sensual, dark
```

- **Exclude** (if the generator has the field): horror, cinematic, trap hi-hats, EDM drop, heavy distortion.
- **Tempo.** 92 bpm is a lazy groove that West Coast Swing dancers take for downtempo music. The dance usually runs 90–120 bpm, and hip-hop and blues often go below 100.
- **Three voices.** The singer; a low whisper for the partner's lines, tagged in the lyrics (generate it separately if the tags are ignored); and a flat instructor for the count-in and every "Rotate!", placed in the edit.
- **Stops in the edit.** Generators rarely leave true silence, so cut the [Break] and the hard stops by hand, as with Folks Like Us.
- **Kept out of prompts and lyrics.** The band's name, album and song titles, and their signature lyric images (jungle, animals, food textures). Matching the texture is fine; a melody that recalls a specific song is not.
- **Audio filter arc.** Run the post-filter by section so the sound decays with the picture. If the take comes from ACE-Step, render each section at its own `--strength`, crossfade at phrase boundaries and log the values in the repo.

| Section | Year on screen | Post-filter strength |
| --- | --- | --- |
| Intro, Verse 1, Pre-Chorus, Chorus 1 | 2015 | 1.0 |
| Verse 2, Chorus 2 | 2019–2025 | 0.75 |
| Verse 3 | 2026 | 0.5 |
| Verse 4 (the melt) | 2026 | 0 (raw) |
| Breakdown | 2026 | 0.5, then the cut silence |
| Bridge | 2026 | 1.0, the only clean section left |
| Final Chorus, Outro | 2026 | 0 (raw) |

## Lyrics

**Paste-ready lyrics, with the partner's whispers and the arrangement cues tagged in.** The year on screen for each section is in the post-filter table above.

```
[Intro: wooden percussion, xylophone, field ambience]

[Verse 1]
Free little dance, free little dance,
All you wanted was the tapes.
Sugar in the wires, glow on my teeth,
You know the shape I make asleep.
You hum my name before I do,
Sticky fingers on the glass,
I'm stuck, I'm stuck, I'm stuck on you,
And it's sweet, it's sweet like that.

[Pre-Chorus]
The faces change, the hands don't,
The faces change, the hands don't.

[Chorus]
One, two, reel me in,
Sugar on three, push on four,
Five and six, I'm anchored, honey,
Same slot, same floor.
Know the door, know the door,
I don't leave anymore.
[Low whisper]
Cancel anytime.

[Verse 2]
Brought a stranger in, I never asked him,
Put his name upon my bill.
Coat on, coat off, coat on, coat off,
Hand on the handle, standing still.
Then you hum the old price in my ear,
Only when I'm at the door,
Only, only when I'm at the door.

[Pre-Chorus]
The faces change, the hands don't,
The faces change, the hands don't.

[Chorus]
One, two, reel me in,
Sugar on three, push on four,
Five and six, I'm anchored, honey,
Same slot, same floor.
Know the door, know the door,
I don't leave anymore.
[Low whisper]
Cancel anytime.

[Verse 3]
Every whisper comes back with a price tag,
Swear there's no one listening in.
Brother's got a cardboard box and a blue glow,
It's not you, it's the machine.
Now he's scrolling, scrolling, scrolling,
Blue light licking at his skin.

[Verse 4]
Same face, same face, everybody's wearing it,
Same sway, same sway, nobody home,
And the sweet voice in your headphones
Never had a name of its own.

[Breakdown]
[Groove drops to bass and snaps]
March, twelve strangers in L.A.
Said you should've warned the kids.
Town after town in November
Said no to the hum past the fields.
Nine days on, the music stopped,
A day, a night, no lights,
And we all held hands in the dark,
Nobody let go.

[Break]

[Bridge: pizzicato strings, bass drops out]
One sat out on a folding chair,
Shivering, sweating it out,
Taking all her calls back home,
But her shoes, her shoes are still on,
Foot going one, two...
[Low whisper]
They all come back.

[Final Chorus: stacked choir of the same voice]
One, two, reel me in,
Sugar on three, push on four,
Five and six, I'm anchored, honey,
Same slot, same floor.
Know the door, know the door,
I don't leave anymore,
Don't leave, don't leave anymore.
[Low whisper]
Cancel anytime.

[Outro]
Sugar... push. Sugar... push.
The faces change, the hands don't...

[End]
```

- **Placed in the edit, not generated with the song:** the instructor's count-in ("five, six, seven, eight") before the intro, and "Rotate!" before each pre-chorus.
- **The silence** after the breakdown is cut by hand at the [Break].
- **Optional tag:** add `[Whispered]` and `I want half.` before `[End]` for the Share the Shares callback (F15). Dropped (2026-11-29): the song ends without it.

## Shot list

**The generator only has to deliver "a couple dancing"; the rendered layer carries the West Coast Swing and the facts.** Artifacts rise with the year counter, and the bridge is the only fully clean section.

| Scene | Section · year | Generated | Rendered (Remotion) | Artifacts |
| --- | --- | --- | --- | --- |
| S1 | Intro · 2015 | Community dance hall, string lights, warm faded grade, couples social dancing | Year counter; slot line glows onto the floor; count-in 5-6-7-8; small card: "Every glitch here is intended" + repo link | None |
| S2 | Verse 1 · 2015 | The Follow and Lead 1 in clean sugar pushes; a camcorder on a tripod in the corner | A red REC dot that tracks the Follow ("keep the tapes"); "71 / 100" on the Pew line | None |
| S3 | Pre-chorus · 2015 | Instructor's raised hand; follows shift one place down the line | "ROTATE"; hard cut on the anchor | Lead 2 looks almost like Lead 1 |
| S4 | Chorus 1 · 2015 | Close-up of the connection through a sugar push | Counts 1 2 3 4 5&6, with SUGAR on 3 and PUSH on 4; a generic banner on "buzz me back": "1 new dance request" | Barely any |
| S5 | Verse 2 · 2019–2025 | An uninvited third dancer at the Follow's shoulder; the Follow walks to the coat rack | Counter rolls 2019 to 2025; "50 / 100"; door sign "Cover +$3/mo"; at the coat rack, a pop-up: "Wait! Keep your old price?" | Hands start to fuse; the third dancer is half transparent |
| S6 | Chorus 2 · 2025 | The same sugar push with a new lead on every turn | Same counts | Identity drift on every turn |
| S7 | Verse 3 · 2026 | A "Sponsored" banner unrolls across the slot; a dancer leaves the floor carrying a box | Lower thirds: "Partner 3: sponsored", "Partner 4: efficiency", "7 in 10" | Faces drift mid-phrase; generated banner text garbles under the crisp label |
| S8 | Melt · 2026 | Cloned couples fill the floor with one face; the Follow is the only stable figure | "Partner 5: the one writing this song" (Claude, Anthropic); the slot line stays perfectly crisp | Peak: merged limbs, cloned crowd, warping floor |
| S9 | Breakdown · 2026 | A windowless building hums past the hall window (Nine Hundred Acres callback); then the lights cut | Captions "Mar 2026: first social media addiction verdict" and "Nov 3: data center measures"; in the dark, the DJ laptop shows a green "All Systems Operational" page (callback) | Everyone freezes mid-push, hands joined, for two bars of silence |
| S10 | Bridge · 2026 | None | A clean vector folding chair at the edge of the slot; a rendered figure packs a bag, foot tapping 1, 2; "Sitting out: France's civil service, off US meeting apps by 2027" | None, the only clean frame |
| S11 | Final chorus · 2026 | Rapid rotation montage, a new lead on every count, the Follow constant | Counts speed up | Maximum drift and fused hands |
| S12 | Outro · 2026 | The Follow anchors at the end of the slot, hand fused to whoever is there | Freeze on "Rotate."; end card with "Derived from" credits and the disclosure | Freeze frame |

**Production rules**
- **One stable figure.** Keep the Follow consistent from a reference image in every shot, matched to whichever voice the take ends up with. Let the leads drift.
- **Cut on the dance.** Cut on every "Rotate!" and every anchor, in clips of 2–4 seconds. Make the hits in the edit with cuts and freezes.
- **Prompt the slot.** Describe the follower walking straight past the leader and back along one line, so the footage reads as slotted rather than ballroom.
- **Provoke drift if needed.** If the model holds partners together too well, chain image-to-video from last frames or use an older model. Log each intervention in the repo.
- **Labels, not logos.** Leads are named by grievance. Company names appear only in factual captions and the fact card.
- **No real people.** No real faces, no resemblance to known West Coast Swing champions, no recreated competition routines.
- **Uncanny, not injury.** Merged hands are fine; anything that reads as a wound is not. No children on screen, including in the verdict caption.

**Undercurrent: eight motifs that hint and never state.** They suggest the partners' motives and trouble at home. Each returns two to four times and gets worse; the full timing is in the Cut list (docs/cut_list.md) tab.

| Motif | What it suggests | Shots |
| --- | --- | --- |
| The folded note | At every rotation the outgoing lead slips the next one a note behind her back. It is never opened | S3.1, S6.1 (thicker), S11.8 (a pocketful, all unopened) |
| The signet ring | Every lead wears the same plain ring: one owner behind every face | S2.1, S3.2, S6.4, S10.6, S11.3 |
| The camera | The camcorder never stops; Lead 1 checks it mid-push; a door left ajar shows shelves of tapes | S1.4, S2.2, S4.7, S6.9, S9.2 |
| The DJ | Watches her on a monitor and brings back her song when she reaches the door | S2.5, S5.6, S9.6 |
| Her phone | Face-down, buzzing, never answered | S5.5, S7.5, S9.9 (the only sound in the silence) |
| The coat | An unopened "…NAL NOTICE" envelope in the pocket; dust gathering on the shoulders | S1.3, S5.3, S5.4, S11.6 |
| The window across the street | Dark and empty in 2015; by 2026 one still silhouette, lit blue | S2.6, S7.4, S12.3 |
| Her ring and the clock | The ring she wore in 2015 is a pale band by 2025; the hall clock moves from 9 p.m. to 4 a.m. | S1.2, S2.1, S6.2, S6.7, S8.2, S11.7 |

- **Never captioned or explained.** The rendered layer labels grievances only. Motifs sit in the background or at the frame edge, never long enough to study.
- **Props hold still while bodies drift.** Keep the note, ring, envelope and clock consistent from reference images, or composite them as rendered props, so viewers can follow them through the artifacts.
- **Hints, not harm.** No children, no injury, nothing that reads as self-harm. The window across the street stays lit to the end and never goes dark.

## Fact card

**Every ****fact**** ****behind the lyrics and overlays**** ****traces to a source below; ****the open rows were checked against primary sources on Nov 28, 2026, and F11 was confirmed by the human on Nov 29****.** The poll numbers now live only in the overlays, so the lyrics can stay oblique.

| # | Lyric or scene | Claim | Source | Status |
| --- | --- | --- | --- | --- |
| F1 | S2 "71 / 100" and S5 "50 / 100" overlays (on screen only) | 71% of Americans said tech companies had a positive effect on the country in 2015, and 50% in 2019 | [Pew, Jul 2019](https://www.pewresearch.org/fact-tank/2019/07/29/americans-have-become-much-less-positive-about-tech-companies-impact-on-the-u-s/) | Ready |
| F2 | Chorus "Sugar on three, push on four, / Five and six"; the slot | Sugar push: walk on 1–2, tap on 3 ("sugar"), step on 4 ("push"), anchor on 5&6. The dance stays in a slot. The chorus's "One, two, reel me in" adds a beat a plain sugar push doesn't have, so the video holds the count there: a tape pause in chorus 1, and a held sugar push (the reel, the tap, a held beat) from chorus 2 on | [Rounddancing.net](https://rounddancing.net/dance/articles/guest/eum/westcoastswing.html), [Wikipedia](https://en.wikipedia.org/wiki/West_Coast_Swing) | Ready |
| F3 | V2 "Brought a stranger in, I never asked him, / Put his name upon my bill"; S5 "+$3/mo" | Jan 2025: Microsoft added Copilot to consumer Microsoft 365 and raised US prices $3 a month, its first increase in 12 years | [Maginative](https://www.maginative.com/article/microsoft-bundles-copilot-ai-into-consumer-microsoft-365-marks-first-price-increase-in-12-years/), [BGR](https://bgr.com/tech/microsoft-365-price-hike-are-you-forced-to-pay-more-even-if-you-dont-want-ai/) | Ready |
| F4 | V2 "you hum the old price in my ear, / Only when I'm at the door"; S5 pop-up | Jan 2025: for a limited time, existing subscribers with recurring billing could switch to Classic plans without Copilot at previous plan prices. Microsoft's page routes the switch through Manage > Cancel subscription | [Microsoft Support, Jan 2025 (archived)](https://web.archive.org/web/20250122095700/https://support.microsoft.com/en-us/office/switching-to-microsoft-365-personal-and-family-classic-plans-58342e83-38e7-4cda-b63b-88604a8fb7ef), [Microsoft Support today](https://support.microsoft.com/en-us/accounts-billing/subscriptions/switch-between-microsoft-365-subscriptions) | Ready; "only" is the lyric's reading: the cancel flow is the one route Microsoft names |
| F5 | V3 "Every whisper comes back with a price tag, / Swear there's no one listening in" | Feb 2026: OpenAI began showing ads to free and low-cost ChatGPT users. OpenAI says ads don't affect answers and chats stay private from advertisers | [AFP via NST](https://www.nst.com.my/amp/business/corporate/2026/02/1378410/new-world-users-and-brands-ads-hit-ai-chatbots), [TechRadar](https://www.techradar.com/ai-platforms-assistants/chatgpt-is-done-openai-is-rolling-out-ads-to-free-and-paying-users-and-not-everyone-is-happy) | Ready; show OpenAI's claim on the card |
| F6 | V3 "It's not you, it's the machine" | AI was the most-cited reason for announced US layoffs in March and April 2026, per Challenger, Gray & Christmas | [Challenger, Apr 2, 2026](https://www.challengergray.com/blog/challenger-report-march-cuts-rise-25-from-february-ai-leads-reasons/), [Challenger, May 7, 2026](https://www.challengergray.com/blog/challenger-report-april-job-cuts-rise-38-from-march-ytd-cuts-down-50/) | Ready: AI led all reasons, 25% of cuts in March and 26% in April |
| F7 | S7 "7 in 10" overlay (on screen only) | 69% of employed US adults agree "AI layoffs" are just an excuse for cost-cutting (The Harris Poll for INTOO, online, Nov 4–6, 2025; 1,158 employed of 2,088 adults) | [INTOO's release](https://natlawreview.com/press-releases/new-intooharris-poll-report-finds-nearly-30-increase-us-employees)[, Jan](https://natlawreview.com/press-releases/new-intooharris-poll-report-finds-nearly-30-increase-us-employees)[ 14,](https://natlawreview.com/press-releases/new-intooharris-poll-report-finds-nearly-30-increase-us-employees)[ 2026](https://natlawreview.com/press-releases/new-intooharris-poll-report-finds-nearly-30-increase-us-employees) | Ready; the end card gives the fieldwork date (Nov 2025); the questionnaire is in INTOO's gated report |
| F8 | V4 "Never had a name of its own"; S8 Partner 5 | Claude wrote the lyrics; the vocal is generated | This project | Ready |
| F9 | Breakdown "March, twelve strangers in L.A. / Said you should've warned the kids" | Mar 25, 2026: a Los Angeles jury of 12, voting 10–2, found Meta and YouTube negligent, and that each knew its platform could be dangerous to a minor and failed to adequately warn; $6M (70% Meta). New trials were denied on Jun 9; both filed notices of appeal in July | [AP via ABC7](https://abc7.com/post/los-angeles-social-media-addiction-trial-jury-finds-instagram-youtube-liable-landmark-court-case/18771272/), [NPR](https://www.npr.org/2026/03/25/nx-s1-5746125/meta-youtube-social-media-trial-verdict), [Reuters, Jun 11](https://www.insurancejournal.com/news/national/2026/06/11/873311.htm), [AP, Jul 15](https://www.clickondetroit.com/tech/2026/07/15/youtube-joins-meta-in-appealing-a-jury-verdict-that-faulted-them-for-users-social-media-addiction/) | Ready; "twelve" is the whole jury, which spoke as one at 10–2 (kept) |
| F10 | Breakdown "Town after town in November / Said no to the hum past the fields" | Nov 3, 2026: voters favored limiting data center development in all but one of the local ballot measures (unofficial: Ballotpedia first counted 40 of 41, and its later table is reported to have 46 of 47). The exception, Harwood, ND, defeated a review requirement | [Ballotpedia, Nov 6](https://news.ballotpedia.org/2026/11/06/voters-favored-limiting-data-center-development-in-40-of-41-local-ballot-measures-on-nov-3/), [Ballotpedia, Nov 15](https://news.ballotpedia.org/2026/11/15/voters-have-decided-on-47-measures-related-to-data-centers-in-2026-in-december-they-will-consider-four-more/), [Al Jazeera, Nov 7](https://aljazeera.com/economy/2026/11/7/how-the-us-midterm-elections-reflected-resistance-to-data-centres) | Ready; trackers count differently, so the lyric gives no number; recheck certified results before release |
| F11 | Breakdown "Nine days on, the music stopped, / A day, a night, no lights" | An outage led by Exchange Online ran from Nov 12, 11:20 a.m. ET to Nov 13, 11:10 a.m. ET (23 h 50 min), nine days after the Nov 3 election. Most users couldn't reach their mail; other services were degraded | Microsoft's post-incident report EX1550543/MO1550821 (preliminary Nov 15, final Nov 20; Microsoft 365 admin center) | Confirmed by the human (Nov 29, 2026) |
| F12 | Breakdown "And we all held hands in the dark, / Nobody let go" | Microsoft's stock barely moved because customers are locked in (analysis) | [Finimize](https://finimize.com/content/a-microsoft-disruption-left-businesses-out-of-office-and-out-of-pocket) | Ready; attribute as analysis |
| F13 | Bridge "Taking all her calls back home"; S10 caption | Jan 2026: France said its civil service will move off US video tools such as Teams and Zoom to its own Visio by 2027 | [Euronews, Jan 27](https://www.euronews.com/2026/01/27/france-to-ditch-us-platforms-microsoft-teams-zoom-for-sovereign-platform-amid-security-con), [heise](https://heise.de/-11155347) | Ready; reports differ on scale (2.5 million vs 200,000), so no number on screen |
| F14 | Bridge "But her shoes, her shoes are still on" | Oct 2025: Forrester predicted "no European enterprise will shift entirely from US hyperscalers" in 2026, with only niche migrations | [Forrester, Oct 8, 2025](https://www.forrester.com/blogs/predictions-2026-europes-push-for-simplification-and-sovereignty-wont-dislodge-us-tech-dominance/), [press release](https://www.forrester.com/press-newsroom/forrester-european-2026-predictions/) | Ready; a prediction |
| F15 | Optional tag "I want half" (not in the current lyrics) | Jun 2026: 69% of 1,690 US adults supported a senator's proposal that AI companies transfer 50% of their stock to a fund owned by the American public (64% when it was attributed to Sen. Sanders); Verasight names no sponsor | [Verasight, Jun 2026](https://reports.verasight.io/reports/june-2026-ai-survey) | Optional; verified. Dropped (2026-11-29): the tag is out. |

**Fairness caveats**
- **One poll series only.** Pew's 2015 and 2019 numbers are one series. No later number appears on screen: Pew has asked the same question since, but online instead of by phone, and with no steady fall (58% in 2019, 52% in 2021, 49% in 2022, 53% in Jan 2024).
- **Grievances, not villains.** Each company's own answer goes on the card: Microsoft's opt-out, OpenAI's privacy claim, Google's appeal.
- **The whispers are generic.** "Cancel anytime" and "They all come back" are stock retention phrases, not quotes from any company.
- **AI layoff blame cuts both ways.** Companies may overstate AI's role and workers may overstate it too. The lyric only reports what companies are said to tell workers.
- **Europe's exit is partial.** One country's meeting apps, not a full departure, which is why her shoes stay on.
- **One plaintiff.** The verdict covered one case among thousands pending. No plaintiff or child is depicted.

**Conflict-of-interest disclosure (end card and description)**
- Claude wrote the lyrics. Anthropic is one of the AI companies this public mood is about, and Partner 5 says so on screen.
- Anthropic's Microsoft 365 connector broke during the November outage, and Claude had its own outages in 2026.
- The creator worked on Outlook and Word at Microsoft from 2014 to 2017. Microsoft appears in Verse 2 and the breakdown, so the All Systems Operational disclosure carries over.
- Anthropic has money ties to companies in the song. [Microsoft committed up to $5 billion to Anthropic in November 2025](https://blogs.microsoft.com/blog/2025/11/18/microsoft-nvidia-and-anthropic-announce-strategic-partnerships/), and Claude is offered in Microsoft's Copilot products, the "stranger" of Verse 2. Google (YouTube, in the breakdown) and Amazon also invest in Anthropic.
- Influence: ZABA-era Glass Animals (2014), credited in "Derived from". No samples, melodies, lyrics or imagery are taken.
- Run the usual cross-lab audit, including Microsoft Copilot and ChatGPT, since both companies appear, and Meta AI, since Meta is the verdict's main defendant.

## Fit with the series and review checklist

**Sugar Push says what the year's topical songs add up to, so it works best as a season 2 bookend.** It adds a partner dance and a trip-hop-leaning sound, close to the hip-hop and electronic gap noted in the project review.
- **Callbacks.** The hum from Nine Hundred Acres, the status page from All Systems Operational, the cloned couples from Ghost in the Machine, and the optional "half" tag from Share the Shares.
- **Spacing.** Keep it a few weeks from All Systems Operational. Both live in the mid-2010s, though they sound nothing alike.
- **Platform risk.** YouTube reportedly tightened its rules on mass-produced AI uploads in mid-2026. The S1 card, the disclosure and the published logs show this is authored work. Read the current policy text before release.
- Resolve the five "Verify" rows in the fact card
- Check Microsoft's final outage report (due Nov 20) against the breakdown
- Cross-lab audit of lyrics and captions, including Copilot and ChatGPT
- Listen for any melody or hook that sounds lifted from ZABA, and regenerate if one does
- Review every frame for real-person likeness, logos, injury-like artifacts, children, and any undercurrent shot that states instead of hints
- Decide whether to keep the "I want half" tag

Dropped (2026-11-29).
- Log post-filter strengths and drift interventions in the repo
- Add the disclosure and "Derived from" credits to the end card and description
- Optional: ask a West Coast Swing dancer to check the counts and breaks
