# M6 fact checks (and F11 for M1): draft

2026-11-28. A subagent's draft for the lead to review. Nothing here is merged into the brief, the Claude Doc or the logs.
It checks the rows the lead named (F4, F6, F7, F9, F10, F11, F14, F15) against the brief's main tab rev 17
(`docs/brief.md`). All pages were accessed on 2026-11-28 unless a row says otherwise.

**Conflict of interest.** Claude wrote this check. Anthropic is one of the companies the song is about, and it is
named in two of the rows checked here. F15's proposal would reach companies like Anthropic, and F6 and F7 are about AI
layoffs. Microsoft (F4, F11) committed in November 2025 to invest up to $5 billion in Anthropic, and Google (F9's
YouTube) also invests in Anthropic (see open question 3). The creator worked at Microsoft from 2014 to 2017. Findings are
reported as found, including the ones that cut against the song's lines. Anything that would change a lyric or a
caption is marked for the human.

**How it was checked.** I preferred each publisher's own page. Pages were fetched with `curl` and reduced to text, or
read with the web-fetch tool where `curl` was blocked. Microsoft's January 2025 page came from the Wayback Machine,
because the live URL now redirects to a different page. Copies sit in the session scratchpad
(`web/f4` … `web/f15`), which is not durable. Paywalled, gated and bot-blocked pages are named as such in their rows.

## Summary

| Row | Verdict | Proposed status | Needs the human? |
| --- | --- | --- | --- |
| F4 | Holds with a wording change (Microsoft's page names the cancel flow as the route but never says "only") | Ready; Microsoft's support page (Jan 2025, archived), now folded into "Switch between Microsoft 365 subscriptions" | No |
| F6 | Holds as written (AI led all reasons in March and in April 2026) | Ready; Challenger's own reports (Apr 2 and May 7, 2026) | No |
| F7 | Holds with a wording change (base, dates and sample added; INTOO words it two ways) | Ready; INTOO's release (Jan 14, 2026): Harris Poll, Nov 4–6, 2025, 1,158 employed of 2,088 adults. Questionnaire gated | Yes: the end card's "2026" date for the poll (fielded 2025); "7 in 10" for 69% is optional |
| F9 | Holds with a wording change (12 jurors, but the vote was 10–2; both companies said they'd appeal, and the judge denied a new trial on June 9) | Ready; AP, NPR, NBC LA, Reuters (court records not reached) | Yes: the lyric's "twelve strangers … said" (10 of 12 agreed); "March, twelve" is already heard as "March 12" |
| F10 | Holds with a wording change (Ballotpedia's count, unofficial; Harwood defeated a review requirement) | Ready; Ballotpedia (Nov 6; unchanged as of Nov 13). Trackers differ, so the lyric gives no number | No |
| F11 (M1) | Couldn't reach the final report (admin center only). The preliminary report holds: 11:20 a.m. to 11:10 a.m. ET, 23 h 50 min, 9 days after Nov 3 | Ready on the preliminary report (Nov 15); the human reads the final (Nov 20) in the admin center | Yes: read the final report; confirm the sung "A day, a night" (M1 heard "Late at night") |
| F14 | Holds with a wording change (Forrester says "shift entirely", not "fully abandon") | Ready; Forrester's own blog and press release (Oct 8, 2025) | No |
| F15 (optional) | Holds with a wording change (Verasight ran it, with no sponsor named; a split sample, 69% unnamed vs 64% "Sanders") | Optional; verified on Verasight's report. The human decides on the tag | Yes: keep the "I want half" tag? (the brief's checklist) |

**Findings that would change a lyric or a caption** (for the human):
1. **F9, the breakdown's "March, twelve strangers in L.A. / Said you should've warned the kids".** The jury had 12
   members, but the vote was 10–2: "Two jurors consistently disagreed with the other 10 on whether the companies should
   be held liable" (AP). A jury speaks as one body, so the line can stand. It is still the line an auditor is most
   likely to call inaccurate. The M1 transcript already hears "March, twelve" as "March 12" (production log 4), and the
   verdict was on March 25. M2 lists those words for repainting. If the repaint goes ahead, the human could take the
   chance to choose the wording (open question 2).
2. **F11, the breakdown's "A day, a night, no lights".** The facts fit: a 23 h 50 min window starting at 11:20 a.m.
   ET. But M1's WhisperX pass heard the take as "Late at night, no lights" (production log 4), and the outage started in
   the late morning. If the take really says "Late at night", the line no longer matches the fact. This needs the
   human's listen, which M1 has pending ("confirm the breakdown line").
3. **F7, the end card's "Numbers on screen" line** (`remotion/src/components/Cards.tsx`, invented at M3): "The Harris
   Poll with INTOO, 2026 (7 in 10)". The survey was fielded in November 2025 and released in January 2026. A proposed
   fix: "The Harris Poll for INTOO, Nov 2025 (7 in 10)". Optional: "7 in 10" rounds 69% up, and "nearly 7 in 10" is
   stricter.
4. **The end card's disclosure** (not one of the rows, but found while checking them). Microsoft (Verse 2 and the
   breakdown) committed up to $5 billion to Anthropic in November 2025, and Claude models are offered in Microsoft's
   Copilot products. Copilot is the "stranger" Verse 2 brings in. Google (YouTube, F9) and Amazon (AWS, one of F14's
   hyperscalers) are also Anthropic investors. The brief's disclosure and the end card mention none of this (open
   question 3).

No other caption needs to change. S5's "Wait! Keep your old price?" (F4), S7's "7 in 10" (F7), S9's "Mar 2026: first
social media addiction verdict" (F9) and S9's "Nov 3: data center measures" (F10) all hold.

## F4: the old price behind the cancel page

- **Lyric or scene:** V2 "Then you hum the old price in my ear, / Only when I'm at the door"; the S5.6 pop-up "Wait!
  Keep your old price?"
- **Brief's claim:** Existing subscribers could keep the old price on Classic plans, unlocked only by starting to
  cancel, per Microsoft's support page. Source: Stuff, Jan 2025.
- **Primary source:** Microsoft Support, "Switching to Microsoft 365 Personal and Family Classic Plans" (no date on the
  page; it describes changes "Starting January 16, 2025"). Microsoft. The live URL
  `https://support.microsoft.com/en-us/topic/switching-to-microsoft-365-personal-and-family-classic-plans-58342e83-38e7-4cda-b63b-88604a8fb7ef`
  now redirects to a different page (below), so I read the Wayback Machine's capture of January 22, 2025:
  https://web.archive.org/web/20250122095700/https://support.microsoft.com/en-us/office/switching-to-microsoft-365-personal-and-family-classic-plans-58342e83-38e7-4cda-b63b-88604a8fb7ef
  (accessed 2026-11-28).
- **Quoted:**
  - "Existing subscribers with recurring billing enabled can switch to other plans without Copilot or AI credits like
    Microsoft 365 Basic, or, for a limited time, to our new Microsoft 365 Personal Classic or Microsoft 365 Family
    Classic plans."
  - "Microsoft 365 Personal Classic and Microsoft 365 Family Classic plans include the following benefits at previous
    plan prices (varies by region)"
  - Under "Downgrade to Microsoft 365 Personal or Microsoft 365 Family Classic": "Find your current subscription and
    select Manage > Cancel subscription", then "To downgrade to another plan with fewer features, select Microsoft 365
    Personal Classic or Microsoft 365 Family Classic, or another plan that works for you."
  - "Microsoft 365 Personal Classic and Microsoft 365 Family Classic plans are limited offers and may not always be
    offered as a plan option."
  - The same page backs F3's "I never asked him": "As an existing Microsoft 365 Personal and Family subscriber, you will
    automatically get access to Copilot in apps like Word, Excel, PowerPoint, Outlook, and OneNote when you update to the
    latest version."
- **The page today:** "Switch between Microsoft 365 subscriptions", Microsoft Support (no date shown; it mentions
  changes from October 8, 2026),
  https://support.microsoft.com/en-us/accounts-billing/subscriptions/switch-between-microsoft-365-subscriptions
  (accessed 2026-11-28). The Classic plans now appear only as rows in its upgrade table. The route down is unchanged:
  "To switch to a Microsoft 365 subscription with fewer features, you must cancel your existing subscription and then
  buy another subscription." Then: "select Manage, and then select Cancel subscription." No price is given.
- **Verdict:** holds with a wording change. Microsoft's page documents one route to the Classic plans, through Manage >
  Cancel subscription, which supports "Only when I'm at the door". The word "only" is our reading, not Microsoft's, and
  the offer was "for a limited time" and open only to subscribers with recurring billing.
- **New claim text:** "Jan 2025: Microsoft's support page told existing subscribers with recurring billing that, for a
  limited time, they could switch to Personal or Family Classic plans without Copilot "at previous plan prices", by
  going to Manage > Cancel subscription."
- **Proposed status:** "Ready; Microsoft's support page (Jan 2025, archived copy), since folded into "Switch between
  Microsoft 365 subscriptions", which still routes downgrades through Cancel subscription."
- **Notes:** The S5.6 pop-up is a generic retention prompt drawn for the video, not Microsoft's UI or wording. The real
  offer sat on a Cancel page, so the card should not present the pop-up as a quote.

## F6: AI as the leading reason for job cuts, March and April 2026

- **Lyric:** V3 "It's not you, it's the machine"
- **Brief's claim:** AI was the most-cited reason for announced US layoffs in March and April 2026, per Challenger,
  Gray & Christmas. Source: VMblog.
- **Primary sources** (Challenger, Gray & Christmas, Inc., accessed 2026-11-28):
  - "Challenger Report: March Cuts Rise 25% From February, AI Leads Reasons", published Apr 2, 2026,
    https://www.challengergray.com/blog/challenger-report-march-cuts-rise-25-from-february-ai-leads-reasons/ (full
    report PDF: https://www.challengergray.com/wp-content/uploads/2026/04/Challenger-Report-March-2026-1.pdf, not
    opened).
  - "Challenger Report: April Job Cuts Rise 38% from March; YTD Cuts Down 50%", published May 7, 2026,
    https://www.challengergray.com/blog/challenger-report-april-job-cuts-rise-38-from-march-ytd-cuts-down-50/ (PDF:
    https://www.challengergray.com/wp-content/uploads/2026/05/Challenger-Report-Apr2026001249.pdf, not opened).
- **Quoted:**
  - March: "In March, Artificial Intelligence (AI) led all reasons for job cuts, with 15,341 announced during the
    month, 25% of total cuts." Year to date: "AI ranks fifth year-to-date with 27,645 cuts, or roughly 13% of all job
    cut plans." Total: "U.S.-based employers announced 60,620 job cuts in March".
  - April: "In April, Artificial Intelligence (AI) led all reasons for job cuts for the second month in a row, with
    21,490 announced during the month, 26% of total cuts." And: "it is the third-leading cause of layoff plans" (year to
    date). Total: "U.S.-based employers announced 83,387 job cuts in April".
  - Andy Challenger (April): "Regardless of whether individual jobs are being replaced by AI, the money for those roles
    is."
- **Verdict:** holds as written. Challenger's own phrasing is "led all reasons", and it calls AI "the fourth-most cited
  reason" in August, so "most-cited" matches its usage.
- **Proposed status:** "Ready; Challenger's own reports (Apr 2 and May 7, 2026)." Optional card detail: "15,341 cuts
  (25%) in March, 21,490 (26%) in April".
- **Context for the fairness caveat** (Challenger's later posts, accessed 2026-11-28): AI led for five months, March to
  July ("It is the fifth consecutive month AI has been the leading reason", Aug 6). In August, "Artificial Intelligence
  fell to the fourth-most cited reason … It ends a five-month run" (Sep 2). In October, "The reasons employers give
  have shifted from technology to the economy" (Nov 5). The lyric reports what companies tell workers, which matches
  the brief's caveat that "AI layoff blame cuts both ways".

## F7: "7 in 10"

- **Scene:** the S7.3 overlay "7 in 10" (on screen only), and the end card's "Numbers on screen" line.
- **Brief's claim:** 69% of employees agree "AI layoffs" are an excuse for cost-cutting (Harris Poll with INTOO).
  Source: Stagwell, Jan 2026.
- **Primary sources:**
  - INTOO, "New INTOO/Harris Poll Report Finds Nearly 30% Increase in U.S. Employees Experiencing Layoff Anxiety
    Compared to 2019", a press release dated January 14, 2026, distributed by EIN Presswire. Read on National Law
    Review's press-release page:
    https://natlawreview.com/press-releases/new-intooharris-poll-report-finds-nearly-30-increase-us-employees (accessed
    2026-11-28). This is INTOO's own text on a distributor's page; INTOO's site doesn't host it.
  - INTOO, "19 Fascinating Stats on Layoff Anxiety: Then and Now" (blog, undated),
    https://www.intoo.com/us/blog/19-fascinating-stats-on-layoff-anxiety-infographic/ (accessed 2026-11-28).
  - The report itself: "The Employee Mindset Report", https://explore.intoo.com/the-employee-mindset-report/. It is
    gated behind a contact form. I did not submit one, because that would mean sending personal details to an outside
    service. The questionnaire wording is in the report.
- **Quoted:**
  - Release: "69% of employees agree that "AI layoffs" are just an excuse for cost-cutting."
  - INTOO's blog: "69% of employees agree that "AI layoffs" are often an excuse for cost-cutting."
  - Method (release): "The 2025 survey was conducted online within the United States by The Harris Poll on behalf of
    INTOO from November 4-6, 2025, among 2,088 adults ages 18 and older, among whom 1,158 are employed full-time or
    part-time." "… accurate to within +/- 2.5 percentage points using a 95% confidence level." "Employees" is defined
    as "full/part-time employees for this survey".
- **Verdict:** holds with a wording change. The 69% figure and the attribution hold. The base is employed adults (1,158),
  the survey was fielded in November 2025, and INTOO words the item two ways ("just" and "often"). The exact question
  is not public.
- **New claim text:** "69% of employed US adults agreed that "AI layoffs" are just an excuse for cost-cutting (INTOO's
  Employee Mindset Report, conducted online by The Harris Poll, Nov 4–6, 2025, among 2,088 adults, 1,158 of them
  employed; released Jan 14, 2026)."
- **Proposed status:** "Ready; INTOO's release (Jan 14, 2026). INTOO's blog says "often an excuse", and the
  questionnaire is in the gated report."
- **For the human:** the end card's "The Harris Poll with INTOO, 2026 (7 in 10)" should give the fieldwork date (finding
  3 above). "7 in 10" is a normal rounding of 69%, and "nearly 7 in 10" would be stricter. The ±2.5-point precision is
  for the full sample; the employed base is smaller, so its margin is wider.

## F9: the LA verdict

- **Lyric and caption:** Breakdown "March, twelve strangers in L.A. / Said you should've warned the kids"; S9.1 "Mar
  2026: first social media addiction verdict".
- **Brief's claim:** Mar 25, 2026: an LA jury found Meta and YouTube negligent and said they should have warned of
  risks to minors, with $6M in damages. Google plans to appeal; Meta is weighing its options. Sources: Bloomberg, Law360.
- **Primary source:** the verdict forms and docket (Los Angeles Superior Court, Judge Carolyn B. Kuhl; the K.G.M.
  bellwether). I did not reach them; the court portal was not tried. The best reachable sources are wire and
  broadcast reports that describe the forms. Bloomberg Law is paywalled: its page loads only the first paragraphs, then
  "Log In to keep reading". Law360 was not tried.
- **Sources used** (accessed 2026-11-28):
  - AP, Kaitlyn Huamani and Barbara Ortutay, "Jury awards $6 million in damages in landmark social media addiction
    trial in Los Angeles", Mar 26, 2026 (carried by ABC7, "Copyright © 2026 by The Associated Press"),
    https://abc7.com/post/los-angeles-social-media-addiction-trial-jury-finds-instagram-youtube-liable-landmark-court-case/18771272/
  - NPR, Bobby Allyn, "Jury finds Meta and Google negligent in social media harms trial", Mar 25, 2026,
    https://www.npr.org/2026/03/25/nx-s1-5746125/meta-youtube-social-media-trial-verdict
  - NBC Los Angeles, "Meta and YouTube negligent in LA social media safety trial", Mar 25, 2026,
    https://www.nbclosangeles.com/news/local/verdict-la-social-media-addiction-trial/3861059/
  - Reuters via KSL, "Meta, Google lose case over social media harm to kids in $6M verdict", Mar 25, 2026,
    https://www.ksl.com/article/51472964/jury-finds-meta-and-google-liable-in-social-media-addiction-trial
  - Reuters via Insurance Journal, "Google and Meta Denied New Trial in Youth Social Media Addiction Case", Jun 11,
    2026, https://www.insurancejournal.com/news/national/2026/06/11/873311.htm
- **Quoted:**
  - Twelve jurors: "the jury of five men and seven women" (NPR). "Only nine of the 12 jurors had to agree on each claim
    against each defendant. Two jurors consistently disagreed with the other 10 on whether the companies should be held
    liable, but a majority of the jury agreed on all seven claims against each company." (AP)
  - The warning finding: "They also determined each company knew their platforms could be dangerous when used by a
    minor, and agreed that they failed to adequately warn of that danger, further contributing to the plaintiff's harm."
    (AP) NBC LA has the same finding: "they failed to adequately warn of the dangers".
  - Negligence: "Meta and YouTube were negligent in the design or operation of their respective platforms, and that the
    negligence was a substantial factor in causing harm to the plaintiff." (AP)
  - Damages: "$3 million in compensatory damages and an additional $3 million in punitive damages, with Meta on the
    hook for 70% of that amount" (NPR). "Meta liable for $4.2 million in damages and Google for $1.8 million" (Reuters).
  - Responses on the day: Google: "We disagree with the verdict and plan to appeal." Meta: "We respectfully disagree
    with the verdict and will appeal." (NBC LA)
  - After trial: "Los Angeles Superior Court Judge Carolyn Kuhl ruled on the motions on June 9" and denied a new trial.
    Meta: "we expect this ruling to be overturned on appeal". Google "plans to appeal". (Reuters, Jun 11)
  - "First": "a first-of-its-kind lawsuit" (AP). A New Mexico jury found against Meta the day before (Mar 24), but in a
    state consumer-protection case about child safety, not an addiction claim (NPR).
- **Verdict:** holds with a wording change.
  - Twelve jurors: confirmed, but the vote was 10–2, not unanimous.
  - The warning finding: confirmed, as a failure to warn of the danger when the platforms were used by a minor.
  - $6M: confirmed.
  - The responses are out of date. Both companies said on the day that they would appeal, and the judge denied their
    new-trial motions on June 9.
- **New claim text:** "Mar 25, 2026: a Los Angeles jury of 12, voting 10–2, found Meta and YouTube negligent in the
  design or operation of their platforms. It found that each knew its platform could be dangerous when used by a minor
  and failed to adequately warn of that danger. It awarded $6M ($3M compensatory, $3M punitive; 70% Meta, 30% YouTube).
  Both companies said they would appeal; on June 9 the judge denied their motions for a new trial."
- **Proposed status:** "Ready; AP, NPR, NBC LA and Reuters (the verdict forms not seen). The lyric's "twelve" is the
  whole jury, and the vote was 10–2."
- **For the human:** finding 1 above, and open question 2. The S9.1 caption holds. "One plaintiff" stays in the fairness
  caveats: she is now 20 and was a minor when her use began.

## F10: the November data-center votes

- **Lyric and caption:** Breakdown "Town after town in November / Said no to the hum past the fields"; S9.3 "Nov 3:
  data center measures".
- **Brief's claim:** Nov 3, 2026: as of Nov 7, voters were on track to reject data center development in 40 of 41
  ballot measures; the exception was Harwood, ND. Source: Al Jazeera, Nov 7.
- **Primary source** (the tracker itself): Ballotpedia. Its topic page,
  https://ballotpedia.org/Data_center-related_ballot_measures,_2026, blocks fetching (HTTP 202, empty body), so I used
  its news posts (Ballotpedia News, accessed 2026-11-28):
  - "Voters favored limiting data center development in 40 of 41 local ballot measures on Nov. 3." (The Daily Brew,
    Lara Bonatesta, Nov 6, 2026),
    https://news.ballotpedia.org/2026/11/06/voters-favored-limiting-data-center-development-in-40-of-41-local-ballot-measures-on-nov-3/
  - "Voters have decided on 47 measures related to data centers in 2026 — in December, they will consider four more"
    (Brandon McCauley, Nov 15, 2026),
    https://news.ballotpedia.org/2026/11/15/voters-have-decided-on-47-measures-related-to-data-centers-in-2026-in-december-they-will-consider-four-more/
- **Quoted:**
  - "Voters favored limiting data center development in 40 of the 41 local ballot measure contests on Nov. 3. The one
    exception occurred in Harwood, North Dakota, where voters defeated a proposed review requirement for certain
    developments, including data centers."
  - "Voters approved 27 measures that limited data center development or expressed opposition to it." "Voters defeated
    13 measures that would have favored data centers or expressed support for development."
  - "As of Nov. 13, 2026, voters have decided on 47 ballot measures related to data centers throughout the year, with 46
    (98%) limiting their development and one (2%) favoring it." Six were decided before Nov 3, so the Nov 3 count is
    unchanged at 40 of 41.
  - Results are unofficial: Ballotpedia notes that "Local and state governments finalize official election results
    during the canvassing and certification" process.
- **Other trackers:** Al Jazeera's Nov 7 piece (Andy Hirschfeld) credits "Data Centers on the Ballot, an
  election-monitoring project run by Redbud Consulting". It gives "41 ballot measures", on track for rejection "in all
  but one", with "Two of the races continue to be counted". Search snippets (not opened) put Redbud's later snapshots
  at 45 to 47 measures. Clarksville, AR (Dec 1), Hollis, ME (Dec 8) and Mandan, ND (Dec 15) vote in December.
- **Verdict:** holds with a wording change. 40 of 41 is Ballotpedia's count and still stood on Nov 13. Measures went
  both ways, though: in 27 voters approved limits, and in 13 they defeated support. And Harwood's vote rejected a review
  requirement; it was not a vote for a data center. The card's "reject data center development" is close enough for
  the lyric, and "favored limiting" is the tracker's own wording.
- **New claim text:** "Nov 3, 2026: voters favored limiting data center development in 40 of 41 local ballot measures,
  per Ballotpedia's unofficial count (Nov 6; unchanged as of Nov 13). The one exception was Harwood, ND, where voters
  defeated a review requirement. Other trackers count more measures, so the lyric gives no number."
- **Proposed status:** "Ready; Ballotpedia (unofficial results). Trackers differ, so no number on screen."

## F11 (M1): the outage window

- **Lyric:** Breakdown "Nine days on, the music stopped, / A day, a night, no lights"
- **Brief's claim:** Microsoft 365 was down from Nov 12, 11:20 a.m. ET to Nov 13, 11:10 a.m. ET, nine days after the
  election. Source: Microsoft's preliminary report (All Systems Operational notes). Check the final report, due Nov 20.
- **Primary sources:**
  - **The final report: not reached.** Microsoft posts these reports only to tenant admins in the Microsoft 365 admin
    center, under EX1550543/MO1550821. The human read the preliminary report there for All Systems Operational (its
    human interventions 37). Searches found no public copy of the final report. Three secondary sources say it
    exists and is dated Nov 20:
    - Skimwire, Nov 25 update, https://www.skimwire.com/microsoft-outlook-down-365-outage/. An "AI-assisted" desk; it
      cites "Microsoft final Post Incident Report … (report date Nov. 20, 2026)".
    - WindowsForum's megathread, Nov 22 update citing 365Fanatic's summary,
      https://windowsforum.com/news/microsoft-365-outage-root-cause-exchange-gateway-failure-and-resilience-lessons-for-admins-megathread.453216/
    - Korben, Nov 24, citing Neowin,
      https://korben.info/en/outlook-lost-emails-microsoft-365-outage.html. Neowin's own page blocks fetching (403).

    They agree that the root cause is unchanged. According to them, the final report attributes the nearly 14% of
    capacity offline to "a routine service-version deployment", where the preliminary called it an unrelated issue. It
    also says some delayed mail to consumer mailboxes inactive for 30 days bounced. None of them reports a change to
    the incident window.
  - **The preliminary report** (Microsoft, "Preliminary Post Incident Report For Microsoft 365", report date November
    15, 2026, EX1550543/MO1550821). I read a third-party copy reposted by next.ink,
    https://next.ink/wp-content/uploads/2026/11/PostIncidentReport.pdf (sha256 `c300a6a7…`, accessed 2026-11-28). The
    document carries Microsoft's copyright and no-reproduction notice, so the card should quote times and a few words
    at most, as All Systems Operational did.
- **Quoted (preliminary):**
  - "Incident Start Date and Time: Thursday, November 12, 2026, at 4:20 PM UTC"
  - "Incident End Date and Time: Friday, November 13, 2026, at 4:10 PM UTC"
  - The worst impact "affected Exchange Online, with most users being unable to access their mailbox". Other services
    that use Exchange Online were affected, "though most of these services largely remained online and accessible".
  - "A final PIR will be provided within five (5) business days from full event resolution", with repair items due
    "11/20/2026".
- **Check:**
  - In November 2026, US Eastern time is EST (UTC−5; DST ended Nov 1). 4:20 PM UTC is 11:20 a.m. ET, and 4:10 PM UTC
    is 11:10 a.m. ET. The window is 23 h 50 min, matching "a day, a night".
  - Election Day was Tuesday, Nov 3, 2026, and Nov 12 is nine days later: "Nine days on" holds.
  - Microsoft's last customer update came at 4:15 AM UTC on Nov 14, and mail backlogs ran into Nov 14. The impact
    window is the right one for the lyric.
- **Verdict:** couldn't reach the final report. On the preliminary report, the times and "nine days" hold. The card's
  "Microsoft 365 was down" overstates the outage a little: it was mostly email, with other services degraded.
- **New claim text:** "Nov 12–13, 2026: Microsoft 365's Exchange Online-led outage ran from 11:20 a.m. ET on Nov 12 to
  11:10 a.m. ET on Nov 13 (23 h 50 min), nine days after the Nov 3 election. Most users couldn't reach their mailboxes,
  and other services that rely on Exchange were degraded. Source: Microsoft's post-incident report, EX1550543/MO1550821,
  in the Microsoft 365 admin center."
- **Proposed status:** "Ready on the preliminary report (Nov 15). The final report (Nov 20, admin center only) is
  reported to keep the cause; the human to confirm the window." Once the human confirms: "Ready".
- **For the human:** open question 1, and finding 2 above (the sung words).

## F14: Europe's shoes still on

- **Lyric:** Bridge "But her shoes, her shoes are still on"
- **Brief's claim:** Forrester predicted no European enterprise would fully abandon US hyperscalers in 2026. Source:
  Slashdot via Pipedot, Dec 2025.
- **Primary sources** (Forrester Research, accessed 2026-11-28):
  - Blog: "Predictions 2026: Europe's Push For Simplification And Sovereignty Won't Dislodge US Tech Dominance", Thomas
    Husson, Martha Bennett, Paul McKay and Martin Gill, Oct 8, 2025,
    https://www.forrester.com/blogs/predictions-2026-europes-push-for-simplification-and-sovereignty-wont-dislodge-us-tech-dominance/
  - Press release: "Forrester's 2026 European Predictions: Despite Europe's Push For Regulatory Simplification And
    Digital Sovereignty, U.S. Tech Dominance Will Prevail", Oct 8, 2025,
    https://www.forrester.com/press-newsroom/forrester-european-2026-predictions/
  - The full report ("Predictions 2026: Europe", RES184994) is for clients only and was not read.
- **Quoted:**
  - Blog: "No European enterprise will shift entirely from US hyperscalers." Then: "a complete shift away from giants —
    such as AWS, Google Cloud, and Microsoft Azure — to local suppliers is impractical in the short to medium term.
    Specific industries will begin migrating for niche use cases, but the impact on the overall European cloud market
    will be negligible."
  - Press release: "no European enterprise will shift entirely from U.S. hyperscalers in 2026."
- **Verdict:** holds with a wording change. "Fully abandon" is Slashdot's paraphrase, and Forrester's own words are
  "shift entirely". It is a prediction, not a finding, and 2026 is not over.
- **New claim text:** "Oct 2025: Forrester predicted that "no European enterprise will shift entirely from US
  hyperscalers" in 2026, with only niche migrations."
- **Proposed status:** "Ready; Forrester's own blog and press release (Oct 8, 2025). A prediction."
- **Notes:** the "niche use cases" line supports the fairness caveat "Europe's exit is partial". Two of the three
  hyperscalers Forrester names belong to auditors' makers (Microsoft, Google). Amazon and Google invest in Anthropic,
  and Anthropic buys compute from all three.

## F15 (optional): "I want half"

- **Lyric:** the optional tag "I want half" (not in the current lyrics)
- **Brief's claim:** A Verasight poll found 69% support making leading AI companies put half their equity in a public
  fund. Source: LatestLY. That page now shows only "LatestLY is Currently on a Planned Hiatus".
- **Primary source:** Verasight, "June 2026 AI Survey — Survey Report" ("Prepared by Verasight"), fielded June 18–19,
  2026, https://reports.verasight.io/reports/june-2026-ai-survey (redirects to `/r/june-2026-ai-survey`; accessed
  2026-11-28). Reported by CNBC on Jul 12, 2026,
  https://www.cnbc.com/2026/07/12/majority-of-us-workers-support-ai-fund-amid-tech-layoffs-survey.html (not opened).
- **Quoted:**
  - Q16, "Stock-Transfer Proposal (Unnamed)", N = 849: "Recently, a Senator proposed legislation that would require
    artificial intelligence companies to transfer 50% of their stock to a fund owned by the American public. Do you
    support or oppose this proposal?" Strongly support 21%, somewhat support 48%: 69%.
  - Q15, the same question with "Senator Bernie Sanders" named, N = 841: 24% + 40% = 64%. "Randomized split-sample
    experiment".
  - Headline: "69% support requiring AI firms to transfer 50% of their stock to a public fund — support dips to 64% when
    it's tied to Sen. Sanders".
  - Method: "1,690 United States adults", "June 18-19, 2026", weighted to the May 2026 CPS and Pew NPORS benchmarks;
    "The margin of sampling error … is +/- 2.8%"; respondents from the "Verasight Community".
  - Sponsor: none named. The report says only "Prepared by Verasight", and no client or funder appears.
- **Verdict:** holds with a wording change. The question asks about "artificial intelligence companies", not "leading"
  ones; "stock", not "equity"; "a fund owned by the American public". The 69% is the half-sample that didn't hear
  Sanders' name.
- **New claim text:** "June 2026: in a Verasight survey of 1,690 US adults, 69% supported a senator's proposal requiring
  AI companies to transfer 50% of their stock to a fund owned by the American public (64% when it was attributed to Sen.
  Bernie Sanders). Verasight ran it; no sponsor is named."
- **Proposed status:** "Optional; verified on Verasight's report. Keep the tag?"
- **Stake:** the proposal would reach AI companies like Anthropic. The same survey also asked respondents to compare
  the US government with Anthropic as judges of AI safety (Key Takeaways: "30% trust the U.S. government more than AI
  maker Anthropic to judge whether a model is safe").

## Open questions

1. **F11, the final report.** Will the human read Microsoft's final post-incident report (dated Nov 20; Microsoft 365
   admin center, EX1550543/MO1550821) and confirm three things?
   - the incident window is still Nov 12, 4:20 PM UTC to Nov 13, 4:10 PM UTC;
   - nothing in it bears on "the music stopped … no lights";
   - the card may cite it by its IDs, as All Systems Operational's did.

   Secondary sources say the cause is unchanged and report no change to the window.
2. **F9, "twelve strangers".** The jury was 12, and the vote was 10–2. The options:
   - (a) keep the line, since a jury speaks as one body (the card would say "10–2");
   - (b) "March, ten strangers in L.A." (same syllables; literal, but it can also be heard as a date, "March 10");
   - (c) "March, a jury in L.A."

   M2 already lists "March, twelve" for repainting, because the take sounds like "March 12". Whatever the human picks
   could go into that repaint.
3. **The disclosure.** The end card and description say Anthropic is one of the AI companies this public mood is about,
   that its connector broke, and that the creator worked at Microsoft. Should they also say the following?
   - Microsoft committed to invest up to $5 billion in Anthropic in Nov 2025 (Microsoft's announcement:
     https://blogs.microsoft.com/blog/2025/11/18/microsoft-nvidia-and-anthropic-announce-strategic-partnerships/).
   - Claude is offered in Microsoft's Copilot products.
   - Google and Amazon are also Anthropic investors.

   Microsoft and Google (YouTube) both appear in the song. The audit prompt draft states these ties, so the auditors
   can weigh them.
4. **F7, the end card.** Change "The Harris Poll with INTOO, 2026 (7 in 10)" to give the fieldwork date (Nov 2025)?
   And keep "7 in 10", or use "nearly 7 in 10"?
5. **F15.** The row is now verified. Keep the "I want half" tag (the brief's checklist)?
6. **F10.** Ballotpedia's count is unofficial. Recheck before release whether certification moved any Nov 3 result? The
   lyric and caption carry no number, so nothing on screen depends on it.
7. **F4 and F9 sources.** Swap the brief's secondary sources for the ones above? Stuff for Microsoft's archived page;
   Bloomberg Tax and Law360, both paywalled, for AP, NPR and Reuters; VMblog for Challenger; Stagwell for INTOO's
   release; Pipedot for Forrester; LatestLY for Verasight.
8. **F11, the preliminary report's copy.** next.ink reposted Microsoft's preliminary report, which carries a
   no-reproduction notice. The card should cite the report by its IDs, not link to the repost. Agreed?
