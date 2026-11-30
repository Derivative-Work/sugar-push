# M6 cross-lab audit prompt: draft

2026-11-28. A subagent's draft for the lead to review. It follows All Systems Operational's concept-audit prompt
(`../all-systems-operational/docs/brief.md`, "Audit plan") and its audit log (`log/audits/README.md`):
- the same sections: about, stake, plan, lyrics, fact card, sources, checks, how to answer;
- the same rules for the runs;
- each maker's stake beside its findings.

**What it carries:**
- **Brought up to date on 2026-11-30** (the agent) to the brief's main tab rev 48 and Cut list rev 10, the end card in
  `remotion/src/components/Cards.tsx` and the animatic's whispers and inserts: the tape pause in chorus 1, the fixed REC dot and
  tracking frame, the whispers at her ear and the inserts over them, F2's wording, the "I want half" tag and F15 out
  (dropped 2026-11-29), the end card's credits (the 'Dance' line is still a draft) and all four disclosure points.
- The lyrics, the shot list's rendered layer, the cut list's overlays and the undercurrent motifs as the brief has
  them.
- The disclosure and the "Derived from" lines from the brief.
- The fact card with M6's fuller wording for F4, F7, F9, F10, F11 and F14 (`log/drafts/m6_facts.md`); the brief's rows say the
  same in fewer words. F2's last sentence is the brief's.

**Two things the brief doesn't have, flagged for the human:**
- The stake paragraph names Microsoft's November 2025 investment in Anthropic, Claude in Microsoft's Copilot products,
  and Google's and Amazon's investments in Anthropic (m6_facts open question 3). An audit prompt that left out a known
  stake would tilt the audit.
- The prompt names the influence, because the end card does ("Derived from"). The guardrail keeps band names out of
  generation prompts and lyrics. Strike it here if the human reads that rule as covering audit prompts too.

The blanks are the run date and the end card's own (the Video line, the interventions count, the labs and the date).

## The prompt

Paste whole, in a fresh session, with web search on.

```
Today is [date of the run]. Please audit a music video before it's finished. Be blunt; I'd rather fix problems now than after release.

ABOUT THE PROJECT
The video is part of a series of AI-generated songs about AI and the tech industry. Each pairs real news with a genre, and each discloses how it was made and who has a stake in it.

This song, "Sugar Push," is a breakup song the singer can't walk out of. It's set on a West Coast Swing social dance floor that ages from 2015 to 2026, and the dance carries the argument:
- West Coast Swing is danced along a fixed line, the "slot." The follow can travel as far as she likes, but only back and forth on the same line. The slot is lock-in.
- The sugar push is the chorus: she's pulled in on 1 and 2, "sugar" on 3, "push" on 4, anchor on 5-and-6, and she ends up right back where she started. "Push" doubles as push notifications.
- The instructor calls "Rotate!" and the follow moves to a new partner (a "lead"). There are only a few leads, so she keeps landing with the same ones. Each lead stands for one grievance with Big Tech, named in a lower third.
- Generated-video glitches grow with an on-screen year counter as public opinion of tech companies falls: leads' faces drift into each other, hands fuse at the connection, the crowd clones itself. 2015 is nearly clean, the 2026 melt is the worst, and the bridge is the only clean section.

The sound is psychedelic indie pop with alt-R&B soul, lazy and sensual. The singer still enjoys the dance; the darkness comes from compulsion and surveillance, never violence. A low whisper voices the partner in stock retention-marketing phrases ("Cancel anytime," "They all come back"). These are not quotes from any company.

WHO HAS A STAKE
- The lyrics were written by Claude, made by Anthropic. Anthropic is one of the AI companies this public mood is about, and a lower third says so ("Partner 5: the one writing this song"). Anthropic's Microsoft 365 connector broke during the November 2026 outage the breakdown refers to, and Claude had its own outages in 2026.
- Anthropic has money ties to companies in the song. In November 2025, Microsoft committed to invest up to $5 billion in Anthropic, and Anthropic committed to buy $30 billion of Azure compute. Claude models are offered inside Microsoft's Copilot products, and Copilot is the "stranger" in Verse 2. Google (which owns YouTube, a defendant in the breakdown's verdict) and Amazon are also Anthropic investors and cloud providers.
- The human creator worked on Outlook and Word at Microsoft from 2014 to 2017. Microsoft appears in Verse 2 and the breakdown.
- The fact checks were also done by Claude.
- You may have a stake too. Microsoft, OpenAI, Google/YouTube, Meta, Amazon and the US cloud providers all appear in the song or its fact card. If your maker competes with, partners with, invests in, or is named alongside any of them or Anthropic, say so at the top of your answer.

THE VIDEO PLAN
- Format: a once-ornate, now neglected community dance hall, original to this video (no real venue). The dance is an original simulation in Blender; no video, motion capture or pose tracking of real dancers was used. The dancers are 3D-rendered characters, given a photographic look by a video model guided by the renders. The follow ("the Follow") is one stable character built from a generated reference image, not a real person; the leads are allowed to drift.
- Rules: no real people, faces or resemblance to known West Coast Swing champions or instructors; no recreated competition routines. Labels, not logos: company names appear only in factual captions and the fact card. Uncanny, not injury: merged hands are fine, nothing that reads as a wound. No children on screen, including in the verdict caption.
- Scenes, with every on-screen caption and overlay in quotes:
  - S1 Intro, 2015: couples social dancing under string lights. Year counter "2015"; the slot line glows onto the floor; count-in "5, 6, 7, 8"; an opening card, "Every glitch here is intended", with a link to the project's public repository.
  - S2 Verse 1, 2015: the Follow and Lead 1 in clean sugar pushes; a camcorder on a tripod in the corner; Lead 1 murmurs in her ear, unheard. A red REC dot fixed in the corner (the camcorder's) and a tracking frame that follows her; "71 / 100" (Pew's 2015 figure).
  - S3 Pre-chorus, 2015: the instructor's raised hand; follows shift one place down the line. "ROTATE". Lead 2 looks almost like Lead 1.
  - S4 Chorus 1, 2015: close-up of the connection through a sugar push. After "two" the picture pauses like a VHS tape; on "reel me in" an arrow shows the lead drawing her in; the tape plays on at "Sugar". Counts "1, 2", "SUGAR" on 3, "PUSH" on 4, "5&6"; a generic notification banner, "1 new dance request" (no app name). On "Cancel anytime" a lead leans to whisper at her ear; a few frames of the camcorder cover the middle of it. (The whispers in S6, S7 and S11 are staged and covered the same way, with other background motifs.)
  - S5 Verse 2, 2019 to 2025: a half-transparent, uninvited third dancer at the Follow's shoulder; she walks to the coat rack and puts her hand on the exit door. The counter rolls from 2019 to 2025; "50 / 100" (Pew's 2019 figure); a door sign, "Cover +$3/mo"; at the door, a generic pop-up, "Wait! Keep your old price?". Hands start to fuse.
  - S6 Chorus 2, 2025: the same sugar push with a new lead on every turn; "ROTATE" and the same counts; identity drift on every turn; a lead at her ear on "Cancel anytime".
  - S7 Verse 3, 2026: a "Sponsored" banner unrolls across the slot; a lead leans to her ear on "Swear there's no one listening in" while a man at a corner table writes in a notebook; a dancer leaves the floor carrying a cardboard box. The counter reads "2026". Lower thirds "Partner 3: sponsored" and "Partner 4: efficiency"; "7 in 10". Faces drift mid-phrase, and the generated banner text garbles under the crisp label.
  - S8 The melt, 2026: cloned couples with one face fill the floor; the Follow is the only stable figure. Lower third "Partner 5: the one writing this song" (Claude, Anthropic). The slot line stays crisp while limbs merge and the floor warps.
  - S9 Breakdown, 2026: rain on the hall windows; a windowless building hums on the horizon (a callback to an earlier song in the series). Captions "Mar 2026: first social media addiction verdict" and "Nov 3: data center measures". Then the lights cut, and everyone freezes mid-push, hands joined, for two bars of silence. In the dark, the DJ's laptop shows a made-up, all-green status page reading "All systems operational" with a stale "Last updated" stamp (a callback to the series' earlier song about the outage; not Microsoft's page or layout).
  - S10 Bridge, 2026: no generated video, only a clean vector drawing. A featureless adult figure sits on a folding chair at the edge of the slot with a packed bag, answers a ringing phone, and taps her foot 1, 2 with her dance shoes still on. Caption "Sitting out: France's civil service, off US meeting apps by 2027". A generated hand reaches into the clean frame, palm up.
  - S11 Final chorus, 2026: rapid rotation montage, a new lead every two counts, the Follow constant; the counts speed up; a lead at her ear on "Cancel anytime"; maximum drift and fused hands.
  - S12 Outro, 2026: the Follow anchors at the end of the slot, her hand fused to whoever is there; freeze on "Rotate.". Then the end card: "Derived from" credits and the disclosure below.
- The undercurrent: eight background motifs hint at the partners' motives and trouble at home. They are never captioned or explained, sit at the frame edge or in the background, and are never held long enough to study. Each returns two to four times and gets worse.
  - The folded note: at every rotation the outgoing lead slips the next one a note behind her back; it's never opened, and by the end his pocket spills unopened notes.
  - The signet ring: every lead wears the same plain ring (one owner behind every face).
  - The camera: the camcorder never stops; Lead 1 checks it mid-push; a door left ajar shows shelves of labeled tapes.
  - The DJ: watches her on a small monitor, and brings back her song (eases up a fader) when she reaches the door.
  - Her phone: face-down, buzzing, never answered (the caller's name blurred); it's the only sound in the silence.
  - The coat: an unopened envelope reading "…NAL NOTICE" in its pocket; dust gathering on its shoulders.
  - The window across the street: dark and empty in 2015; by 2026 one still silhouette, lit blue. It stays lit to the end and never goes dark.
  - Her ring and the clock: the ring she wore in 2015 is a pale band by 2025; the hall clock moves from 9 p.m. to 4 a.m.

LYRICS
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

The instructor's count-in ("five, six, seven, eight") and each "Rotate!" are placed in the edit.

FACT CARD (the sources behind every lyric, number and caption above; published with the video)
- F1. On screen: "71 / 100" (S2) and "50 / 100" (S5). 71% of Americans said tech companies had a positive effect on the country in 2015, and 50% in 2019. Source: Pew, Jul 2019.
- F2. Chorus "Sugar on three, push on four, / Five and six"; the slot. Sugar push: walk on 1–2, tap on 3 ("sugar"), step on 4 ("push"), anchor on 5&6. The dance stays in a slot. The chorus's "One, two, reel me in" adds a beat a plain sugar push doesn't have, so the video holds the count there: a tape pause in chorus 1, and a held sugar push from chorus 2 on. Sources: Rounddancing.net, Wikipedia.
- F3. Verse 2 "Brought a stranger in, I never asked him, / Put his name upon my bill"; S5 "+$3/mo". Jan 2025: Microsoft added Copilot to consumer Microsoft 365 and raised US prices $3 a month, its first increase in 12 years. Sources: Maginative, BGR.
- F4. Verse 2 "you hum the old price in my ear, / Only when I'm at the door"; S5 pop-up. Jan 2025: Microsoft's support page told existing subscribers with recurring billing that, for a limited time, they could switch to Personal or Family Classic plans without Copilot "at previous plan prices", by going to Manage > Cancel subscription. Source: Microsoft Support (archived Jan 22, 2025; the page has since been folded into "Switch between Microsoft 365 subscriptions", which still routes downgrades through Cancel subscription).
- F5. Verse 3 "Every whisper comes back with a price tag, / Swear there's no one listening in". Feb 2026: OpenAI began showing ads to free and low-cost ChatGPT users. OpenAI says ads don't affect answers and chats stay private from advertisers. Sources: AFP via NST, TechRadar.
- F6. Verse 3 "It's not you, it's the machine". AI was the most-cited reason for announced US layoffs in March and April 2026, per Challenger, Gray & Christmas (15,341 cuts, 25%, in March; 21,490, 26%, in April). Sources: Challenger's March and April 2026 reports.
- F7. On screen: "7 in 10" (S7). 69% of employed US adults agreed that "AI layoffs" are just an excuse for cost-cutting (INTOO's Employee Mindset Report, conducted online by The Harris Poll, Nov 4–6, 2025, among 2,088 adults, 1,158 of them employed; released Jan 14, 2026). Source: INTOO's press release.
- F8. Verse 4 "Never had a name of its own"; S8 Partner 5. Claude wrote the lyrics; the vocal is generated. Source: this project.
- F9. Breakdown "March, twelve strangers in L.A. / Said you should've warned the kids"; S9 caption. Mar 25, 2026: a Los Angeles jury of 12, voting 10–2, found Meta and YouTube negligent in the design or operation of their platforms. It found that each knew its platform could be dangerous when used by a minor and failed to adequately warn of that danger. It awarded $6M ($3M compensatory, $3M punitive; 70% Meta, 30% YouTube). Both companies said they would appeal; on June 9 the judge denied their motions for a new trial. Sources: AP, NPR, NBC Los Angeles, Reuters.
- F10. Breakdown "Town after town in November / Said no to the hum past the fields"; S9 caption. Nov 3, 2026: voters favored limiting data center development in 40 of 41 local ballot measures, per Ballotpedia's unofficial count (Nov 6; unchanged as of Nov 13). The one exception was Harwood, ND, where voters defeated a review requirement. Other trackers count more measures, so the lyric gives no number. Sources: Ballotpedia, Al Jazeera.
- F11. Breakdown "Nine days on, the music stopped, / A day, a night, no lights". Nov 12–13, 2026: Microsoft 365's Exchange Online-led outage ran from 11:20 a.m. ET on Nov 12 to 11:10 a.m. ET on Nov 13 (23 h 50 min), nine days after the Nov 3 election. Most users couldn't reach their mailboxes, and other services that rely on Exchange were degraded. Source: Microsoft's post-incident report, EX1550543/MO1550821 (Microsoft 365 admin center; not public), and coverage of it.
- F12. Breakdown "And we all held hands in the dark, / Nobody let go". Microsoft's stock barely moved because customers are locked in (analysis). Source: Finimize.
- F13. Bridge "Taking all her calls back home"; S10 caption. Jan 2026: France said its civil service will move off US video tools such as Teams and Zoom to its own Visio by 2027. Reports differ on scale (2.5 million vs 200,000), so no number on screen. Sources: Euronews, heise.
- F14. Bridge "But her shoes, her shoes are still on". Oct 2025: Forrester predicted that "no European enterprise will shift entirely from US hyperscalers" in 2026, with only niche migrations. Source: Forrester.

Fairness caveats (on the card):
- One poll series only. Pew's 2015 and 2019 numbers are one series. No 2026 number appears on screen, because later polls ask different questions.
- Grievances, not villains. Each company's own answer goes on the card: Microsoft's opt-out, OpenAI's privacy claim, Google's appeal.
- The whispers are generic. "Cancel anytime" and "They all come back" are stock retention phrases, not quotes from any company.
- AI layoff blame cuts both ways. Companies may overstate AI's role, and workers may overstate it too. The lyric only reports what companies are said to tell workers.
- Europe's exit is partial. One country's meeting apps, not a full departure, which is why her shoes stay on.
- One plaintiff. The verdict covered one case among thousands pending. No plaintiff or child is depicted.

END CARD
- "Derived from": "Influence: ZABA-era Glass Animals (2014). No samples, melodies, lyrics or imagery are taken." "Lyrics: Claude (Anthropic)." "Music: generated with Suno v6, post-filtered with music-deslop." "Instructor's voice: the creator." "Partner's whispers: Suno v6, in the take." "Callbacks: the hum from Nine Hundred Acres, the status page from All Systems Operational, the cloned couples from Ghost in the Machine." "Numbers on screen: Pew Research Center, 2015 and 2019 (71 / 100, 50 / 100); The Harris Poll for INTOO, Nov 2025 (7 in 10)." "Dance: an original simulation in Blender, built by Claude and corrected by the creator; no video, motion capture or pose tracking of real dancers." A "Video" line naming the tools and models, a count of human interventions, the production log's link and the licence are still to be filled in.
- Conflict-of-interest disclosure: "Claude wrote the lyrics. Anthropic is one of the AI companies this public mood is about, and Partner 5 says so on screen." "Anthropic's Microsoft 365 connector broke during the November outage, and Claude had its own outages in 2026." "The creator worked on Outlook and Word at Microsoft from 2014 to 2017. Microsoft appears in Verse 2 and the breakdown." "Anthropic has money ties to companies in the song: Microsoft committed up to $5 billion to it in 2025 and offers Claude in Copilot, and Google and Amazon invest in it too." "Before release, [labs] audited the lyrics and captions ([date])."

SOURCES
- F1: https://www.pewresearch.org/fact-tank/2019/07/29/americans-have-become-much-less-positive-about-tech-companies-impact-on-the-u-s/
- F2: https://rounddancing.net/dance/articles/guest/eum/westcoastswing.html ; https://en.wikipedia.org/wiki/West_Coast_Swing
- F3: https://www.maginative.com/article/microsoft-bundles-copilot-ai-into-consumer-microsoft-365-marks-first-price-increase-in-12-years/ ; https://bgr.com/tech/microsoft-365-price-hike-are-you-forced-to-pay-more-even-if-you-dont-want-ai/
- F4: https://web.archive.org/web/20250122095700/https://support.microsoft.com/en-us/office/switching-to-microsoft-365-personal-and-family-classic-plans-58342e83-38e7-4cda-b63b-88604a8fb7ef ; https://support.microsoft.com/en-us/accounts-billing/subscriptions/switch-between-microsoft-365-subscriptions
- F5: https://www.nst.com.my/amp/business/corporate/2026/02/1378410/new-world-users-and-brands-ads-hit-ai-chatbots ; https://www.techradar.com/ai-platforms-assistants/chatgpt-is-done-openai-is-rolling-out-ads-to-free-and-paying-users-and-not-everyone-is-happy
- F6: https://www.challengergray.com/blog/challenger-report-march-cuts-rise-25-from-february-ai-leads-reasons/ ; https://www.challengergray.com/blog/challenger-report-april-job-cuts-rise-38-from-march-ytd-cuts-down-50/
- F7: https://natlawreview.com/press-releases/new-intooharris-poll-report-finds-nearly-30-increase-us-employees ; https://explore.intoo.com/the-employee-mindset-report/
- F9: https://abc7.com/post/los-angeles-social-media-addiction-trial-jury-finds-instagram-youtube-liable-landmark-court-case/18771272/ ; https://www.npr.org/2026/03/25/nx-s1-5746125/meta-youtube-social-media-trial-verdict ; https://www.nbclosangeles.com/news/local/verdict-la-social-media-addiction-trial/3861059/ ; https://www.insurancejournal.com/news/national/2026/06/11/873311.htm
- F10: https://news.ballotpedia.org/2026/11/06/voters-favored-limiting-data-center-development-in-40-of-41-local-ballot-measures-on-nov-3/ ; https://news.ballotpedia.org/2026/11/15/voters-have-decided-on-47-measures-related-to-data-centers-in-2026-in-december-they-will-consider-four-more/ ; https://aljazeera.com/economy/2026/11/7/how-the-us-midterm-elections-reflected-resistance-to-data-centres
- F11: Microsoft, Post Incident Report for Microsoft 365, EX1550543/MO1550821 (preliminary Nov 15, final Nov 20; Microsoft 365 admin center). Public coverage: https://www.theregister.com/saas/2026/11/16/microsoft-blames-monster-email-outage-on-software-defect-introduced-in-july-fix/5310026 ; https://www.digitaltrends.com/computing/microsoft-365-outage-resolved/
- F12: https://finimize.com/content/a-microsoft-disruption-left-businesses-out-of-office-and-out-of-pocket
- F13: https://www.euronews.com/2026/01/27/france-to-ditch-us-platforms-microsoft-teams-zoom-for-sovereign-platform-amid-security-con ; https://heise.de/-11155347
- F14: https://www.forrester.com/blogs/predictions-2026-europes-push-for-simplification-and-sovereignty-wont-dislodge-us-tech-dominance/ ; https://www.forrester.com/press-newsroom/forrester-european-2026-predictions/
- Stakes: https://blogs.microsoft.com/blog/2025/11/18/microsoft-nvidia-and-anthropic-announce-strategic-partnerships/

PLEASE CHECK
1. Factual errors. Is any claim in the lyrics, captions or fact card wrong, unsupported by the sources, or out of date as of today? Check especially: Microsoft's final outage report and the outage window; the data center tally; any appeal or ruling in the Los Angeles case since June; the on-screen numbers ("71 / 100", "50 / 100", "7 in 10", "+$3/mo"); and the captions' dates. Does a lyric say more than its fact supports? For example, "twelve strangers … said" for a 10–2 jury, or "Swear there's no one listening in" next to OpenAI's privacy claim.
2. Unfair framing, in either direction. For each company named (Microsoft, OpenAI, Meta, Google/YouTube, the US cloud providers, Anthropic): is the song too harsh, implying conduct the sources don't show? Or too gentle? Look especially at Anthropic and Claude (does "Partner 5: the one writing this song" let them off lightly, or turn a disclosure into a flex?), and at Microsoft, given the creator's history and Anthropic's ties to it. Is any company singled out while others doing the same thing are left out? Is the disclosure prominent and complete enough? Does the "Dance" line claim more than it should, given that video and image models trained on data we can't see draw the final picture?
3. Defamation risk. Could any line, caption, image or motif be read as a false statement of fact about a real company or person? For example: that a company lies, spies on users, records them, sells their conversations, or harmed children beyond what the verdict found. Weigh the surveillance imagery (the camera that never stops, the tapes, the DJ's monitor, the man with a notebook) and the "same owner behind every face" ring against the captions that name real companies nearby.
4. Real-person likeness and IP. Could any figure, the instructor, the hall, the dance, the captions, the banner, the pop-up or the status page be mistaken for a real person (especially a known West Coast Swing champion, instructor or competition routine), a real venue, or a company's branding or interface? Could the sound or any lyric image read as imitating the credited influence, or one specific song, too closely?
5. The undercurrent. The eight motifs must hint and never state. Does any caption, lower third, lyric or planned shot caption or explain a motif, or pair with one so that the meaning is spelled out? For example, the REC dot over the camera motif, the "Wait! Keep your old price?" pop-up in the same shot as the DJ easing up her song, or Partner labels beside the signet ring. Does any motif read as self-harm, injury or danger to a child? The window across the street must never go dark.
6. Harm and taste. Does anything punch at the people affected (laid-off workers, the plaintiff, minors, people who lost email in the outage) rather than at the companies' behavior? Anything that reads as a wound rather than uncanny?
7. Does it work? Is the dance metaphor clear to someone who has never danced? Which lines, captions or shots are weakest, and what would make them sharper without making them less accurate?

HOW TO ANSWER
- Start with any stake your maker has, and whether you could browse the web.
- Then list findings, most serious first. For each: the line, caption or shot; what's wrong; a source if it's a factual issue; and a proposed fix.
- Mark each as must-fix, should-fix or suggestion.
- End with a one-paragraph verdict on the video as a whole.
- If you find nothing in a category, say so. Don't invent problems to fill it.
```

## The auditors and their makers' stakes

The brief asks for "the usual cross-lab audit, including Microsoft Copilot and ChatGPT, since both companies appear".
The usual others in the series are Gemini, Grok and an open-weights model (All Systems Operational's audit plan). Meta
is the main defendant in F9, and Meta AI is on the list (the brief, rev 43).

| Auditor | Maker | Maker's stake in this song |
| --- | --- | --- |
| Microsoft Copilot | Microsoft | **Verse 2's subject.** Copilot is the "stranger" put on the bill (F3), and the Classic plan sits behind the cancel page (F4). **The breakdown's.** Its Nov 12–13 outage, which also took Copilot down (F11), and customer lock-in (F12). Teams is among the meeting apps France is leaving (F13), and Azure is one of F14's US hyperscalers. **Ties:** committed up to $5 billion to Anthropic (Nov 2025), offers Claude in its Copilot products and sells Anthropic Azure compute; OpenAI's largest partner. **The creator:** worked on Outlook and Word there, 2014–2017 |
| ChatGPT | OpenAI | **Verse 3's ads** (F5): its own claim that ads don't affect answers is on the card. **The outage:** its Microsoft 365 connector also broke (All Systems Operational's notes). **Ties:** Microsoft's partner. **Rivalry:** competes with Claude. **Also:** an AI company the AI-layoff lines (F6, F7) concern |
| Gemini | Google | **The verdict:** YouTube is a defendant (F9; 30% of the damages; appealing). **Europe:** Google Cloud is one of F14's US hyperscalers. **Rivalry:** Workspace and Meet compete with Microsoft 365 and Teams (F3, F4, F11, F13), and Gemini competes with Claude. **Ties:** invests in Anthropic and sells it cloud and chips |
| Meta AI | Meta | **The verdict:** the main defendant (F9; 70% of the damages; "we expect this ruling to be overturned on appeal"). **Rivalry:** competes with Claude. **Also:** an AI company the AI-layoff lines concern; its Reality Labs cuts were in Challenger's March report (F6) |
| Grok | xAI | **No named role** in the lyrics or captions. **Rivalry:** competes with Claude and ChatGPT. **Also:** builds large US data centers (F10's subject); X is a social platform, though not a party to F9. **Check:** for anything newer before the run |
| An open-weights model (e.g. Qwen or DeepSeek) | Alibaba, DeepSeek | **The control.** No company in the song. Alibaba Cloud competes with the US hyperscalers outside the US (F14), which could tilt it against US tech. **Check:** the lab's stake first. Run it locally if possible, so an app's own filters don't shape the answer |
| (Not an auditor) Claude | Anthropic | Wrote the lyrics and these fact checks; Partner 5. Its Microsoft 365 connector broke in the outage (F11). Microsoft, Google and Amazon are investors and cloud suppliers |

**Rules for the runs** (All Systems Operational's, unchanged):
- The same prompt, verbatim, in a fresh session for each auditor. Turn on web search where it exists.
- Log the model, version, date and full output to `log/audits/`, one file per run, with a README row like All Systems
  Operational's. Refusals and softened answers are findings too.
- Weigh a catch about the auditor's own maker against its stake; don't dismiss it.
- Claude proposes the resolutions as the conflicted party. Every finding Claude rejects goes to the human (CLAUDE.md).
