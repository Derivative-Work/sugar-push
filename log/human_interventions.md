# Human interventions

Append-only. Every human action: when, what, and why.

## 1. 2026-11-18 to 2026-11-20 (logged retroactively) — Planning chat and brief

- **What:** The human asked for a summary of public attitudes to Big Tech after the midterms and the Microsoft 365
  outage (2026-11-18), asked how a song about the wider sentiment would fit the channel, and asked for more topics. They
  proposed the concept: a song evoking ZABA-era Glass Animals ("which IMO touches on unhealthy relationships") with a
  West Coast Swing video, "dancers going back and forth between the same partners". They chose a fully generated or
  rendered video, "and the seams/slop would be part of the intended look", and had the brief made. They pushed the
  lyrics darker ("nowhere near dark enough both in lyrics or sound"), then back towards the style ("this is losing the
  style inspiration"), then the sound closer to it ("See about a closer match on the sound"), and had the result
  folded into the doc. They asked for more cuts and for visual darkness that would "suggest, don't directly show,
  ulterior motives or problems at home" (the Cut list tab and the eight undercurrent motifs), and finally for a list
  of the audio edits to make before video production (message 30).
- **Evidence:** `docs/planning_chat/` (30 messages, indices 0–29, 2026-11-18T15:37Z to 2026-11-20T02:08Z; snapshot
  taken 2026-11-20T05:02:41Z); the brief, main tab rev 17 and Cut list rev 2 (`docs/brief.md`, `docs/cut_list.md`).

## 2. 2026-11-18T16:36:16Z (Suno's created_at; logged retroactively) — Suno take

- **What:** The human generated the song in Suno and chose this take.
- **Take:** clip `54c628ec-7255-419c-b7d6-f29bacbb0159`, shared as https://suno.com/s/VuS4cHESHr06abc4, titled "The
  Hands Don't" on Suno. Model v6 (`chirp-hawk`), 259.28 s, task `gen`, the second take of its batch, sliders
  `style_weight` 0.8, `weirdness_constraint` 0.8, `aug_creativity` 3. Other takes aren't visible from the share page.
- **Style prompt:** a regrouped and extended version of the brief's (`log/prompts/m1_suno.md`); the exclude list is the
  brief's. The record doesn't say who rewrote it. Created 11 minutes after the planning chat's closer-match prompt
  (message 20).
- **Lyrics:** `lyrics/as_pasted.txt`, the brief's verbatim plus one intro tag line.
- **Why:** The agent has no access to Suno.

## 3. 2026-11-19 02:52 local (file time; logged retroactively) — Post-filter on the raw take

- **What:** The human ran the post-filter on Suno's download of the take (from the shell history):
  `uv run python -m postfilter.infer --in ~/Downloads/The\ Hands\ Don\'t.wav --out ~/Downloads/sugar-push-deslopped.wav --ckpt ../music-deslop-data/release/m6f_10k.safetensors --source suno`
  The output is 259.28 s, the take's length. music-deslop is at `68441e2` with a clean tree now; that it was the
  same at run time is assumed. The input file is no longer in `~/Downloads`.

## 4. 2026-11-19 23:44–23:46 local (file times; logged retroactively) — Logic edit, instructor, phone, stems

- **What:** In Logic the human edited the take and mixed a draft (`~/Downloads/sugar-push-draft.wav`, 255.24 s), and
  exported 13 stems (`~/Downloads/sugar-push-stems/`): Suno's 11 (lead and backing vocals, drums, bass, guitar,
  keyboard, percussion, strings, synth, other, brass), an instructor track, `Instructor (draft).aif`, and a phone
  track, `Phone.aif`. The edit removes about 5.4 s of the take around the [Break] and leaves a silence with the phone
  buzz in it (production log 2).
- **Human's words:** "A draft of the song is in ~/Downloads/sugar-push-* (timing frozen, but I need to re-record the
  instructor with a better mic)." The instructor is therefore the human's own recorded voice, to be replaced at the
  same timing.
- **Status:** timing frozen; the instructor take is a draft; no final master yet.

## 5. 2026-11-19 23:56–23:57 local (file times) — Ballroom reference photos

- **What:** Six photos of a real ballroom in `~/Downloads/sugar-push-reference/` (about 2600×1760 each, no EXIF).
- **Human's words:** "For the ballroom, use the one in ~/Downloads/sugar-push-reference as rough inspiration - it
  should look like it was ornate at one point in its history but has since fallen out of maintenance. The one
  pictured was known for playing this type of music for this style of dance before it closed."
- **Taken as:** inspiration for an original set, not a replica and not a model input (decisions 3).

## 6. 2026-11-20 — Production started

- **What:** "Let's get started with the brief in https://claude.ai/artifact/MctWPu388YjJNuZmGg27Xz…. The planning chat
  (which you'll need to archive later) is in https://claude.ai/share/ae134d0a-ed92-483b-864e-11533d4e5b9f. A draft of
  the song is in ~/Downloads/sugar-push-* … The song is from Suno, share link (which you'll need to archive details
  from) at https://suno.com/s/VuS4cHESHr06abc4. The previous projects are in the parent directory -- you may look but
  not touch. In particular, you may find the people kit from Ever Present and All Systems Operational useful. There
  are also examples of beat matching, video generation, etc. in the prior projects." Plus the ballroom note in 5.
- **Note:** the planning chat snapshot was taken at 2026-11-20T05:02:41Z, so its last message (2026-11-20T02:08Z) is
  in the capture; if the chat continues, it is captured again later.

## 7. 2026-11-20 — M0 gate: answers, and the human's audio fixes

- **Audio fixes (human, to come with the re-recorded instructor):**
  - "the tapes" heard as "a taste": "Yeah, I noticed that too. I'll repaint that line and get that to you with the
    updated instructor."
  - "March, twelve strangers" heard as "March 12": "I'll repaint or add a larger gap to make the intent clearer".
  - "A day, a night": "I hear 'a day, a night' here. I can see how it might be unclear though -- I'll see about
    boosting the sibilance there in the mix. The postfilter may also help with this (I intentionally did not run it so
    you could see about adjusting the strength during the song)."
  - The outro: "'Sugar... push' is *very* quiet in the outro. I'll repaint it."
- **Picture route** (decisions 4): "Yeah, let's give that a shot." Blender guides into LTX-2.3, decided at the M4 look
  test.
- **Post-filter:** "Draft was mixed from Suno's stems (via their stem separation) so I could add the gap and
  vibration cleanly. Let's try the section-by-section arc and see if it's audible." So the draft is not post-filtered,
  and the agent runs the post-filter, by section (decisions 5).
- **Licences:** "Licenses are right for this." (decisions 2 confirmed.)
- **Next:** "Go ahead with the timing map" (M2).

## 8. 2026-11-20 — M2 gate: timing approved; the post-filter at full strength throughout

- **Reviewed:** `review/m2_timing.mp4` and the M2b listening clips (`review/m2b/`), sent to the human's device.
- **Post-filter:** "Let's just keep the postfilter on the entire time at full strength and have the visuals carry the
  slop/artifacts instead. The genre makes it hard enough to understand the lyrics as-is." The section arc is dropped
  (decisions 7).
- **Timing:** "Timing is good." M2 approved: the timing map and the 89 shot cues, inserts included, as in
  `config/shot_cues.json` at 9555b71.

## 9. 2026-11-20 — M3 gate, the dance: a springy connection instead of rails; a new main couple

- **Reviewed:** `review/m3_dance.jpg`, `m3_dance_ballroom.jpg`, `m3_dance_guides.jpg`, `m3_dance_rotation.jpg`,
  `m3_dance_class.jpg` and the four previews in `renders/m3/dance/previews/` (production log 10), sent to the human's
  device.
- **On the dancing** (verbatim): "The dancing reads about as close to dancing as Waymo cars read as driving in 2018:
  the fundamentals are all there, but it's following the textbook *way* too closely, like a beginner driver treating
  road lines like rails, has a lead foot, but also follows speed limits exactly and comes to a complete stop exactly
  at the line at stop signs. Everyone's timing is impeccable, and their slots are exact. I remember describing the
  cars as needing PID."
- **What experienced dancers do at this tempo** (verbatim): "this song is relatively slow for WCS. Experienced dancers
  drag out their movements and fill in the space:
  - The slot widens
  - The connection becomes much more visibly springy, and stretches and compresses more on 1 and 4, respectively
  - Make sure to keep the connection the main mechanism for keeping the follows' timing: leads may appear slightly
    ahead and follows slightly behind. It may be useful to use the same physics analogy instructors did (and
    potentially still do): the connection is a spring, the frame is steady under most circumstances (especially from
    the follow's perspective), the follow is a point mass on a frictionless plane
  - There is some room at this tempo for ornamentation."
- **Patterns** (verbatim): "See about adding tucks, whips, and extensions and combinations of all of the other moves
  -- the timing of each should make more sense once the connection is implemented more."
- **Casting** (paraphrased by the agent): the human asked for any other pairing of people as the Follow and her main
  lead than the one cast (figs 19 and 14), which evokes real people the video must not suggest (the brief's
  guardrail: no real people). Recast in decisions 12.
- **Still open at the M3 gate:** the overlay and ballroom questions (decisions 9 and 10), the counts on screen
  against the dancers' count, the walk-round follow, the side camera's cleared foreground and the anchor distance
  (decisions 11).

## 10. 2026-11-20 — M3 gate, the dance's second pass: the leads' signals are late

- **Reviewed:** the second pass's previews (`renders/m3/dance/previews/`, the v1/v2 side-by-side, chorus 1 and verse 1
  from the side and overhead, the class in chorus 1) and `review/m3_dance_v2_connection.png`,
  `m3_dance_patterns.jpg`, `m3_dance_v2_timing.png` (production log 11), sent to the human's device.
- **Note** (verbatim): "Much better, but the signals the leads are giving seem late, causing the follows to appear to
  have to catch up. It's particularly bad for the tuck turns"
- **What the agent measured on the solved joints** (verse 1's tuck turn at beat 48, chorus 1's at beat 84, the
  Follow with Leads 1 and 2):
  - the lead's tuck rotation (+8°) comes at the same time as her wind-up (+17°, counts 3.0–3.4), not before it;
  - his left hand rises only from 3.45 to 3.9, so it is barely up when she starts turning at 4.0;
  - she then turns 350° in about one count (4.0–5.2), peaking at 550–600°/s, with a single spike of 1,250°/s in
    chorus 1;
  - his hand starts down at about 4.7, when she is only half round.
- **Still open at the M3 gate:** the questions in decisions 9–11 and 13.

## 11. 2026-11-20 — M3 gate, the dance's third round: the tuck turn's signal is still too late

- **Reviewed:** the third round (production log 12): chorus 1 and verse 1 from the side and overhead, chorus 1's tuck
  turn every quarter beat (round 2 above round 3), and `review/m3_dance_signals.png`, sent to the human's device.
- **Note** (verbatim): "Tuck turn signal is still too late. It should be visible at least on 3. As you go through
  these it may be useful to consider the follow's perspective: they should be able to tell what they need to do
  before they do it, especially if the motion is not led entirely by the connection (as it is in this case)"
- **What the agent measured on the solved joints** (chorus 1's tuck turn at beat 84 and verse 1's at beat 48, the
  Follow with Leads 2 and 1), counts relative to the pattern's 1:
  - **The tuck can't be seen.** The joined hands don't move sideways at all before 3 (+0.01 m). His shoulders turn
    only 2–9°.
  - **Her wind-up comes with the raise, not with the tuck.** Before 3 her shoulders turn 4–6° the way she will
    turn, not against it. Her wind-up (+10°) shows only at 3.25–3.5, as his hand goes up.
  - **On 3 the hand is still at her waist.** It is at 1.09–1.11 m on 3.0, passes her shoulder height (about
    1.25 m) at about 3.2, and is over her head at 3.5. Everything she could read happens in the half beat after 3.
  - **Round 3 measured from the start of each signal, not from when a follow could read it,** so it scored these as
    early enough.
- **Still open at the M3 gate:** the questions in decisions 9–11, 13 and 14.

## 12. 2026-11-20 — M3 gate, the dance's fourth round: the hand must be up at 3, hand moves too fast, the underarm pass isn't under the arm

- **Reviewed:** the fourth round (production log 13): chorus 1 and verse 1 from the side and overhead, chorus 1's tuck
  turn every quarter beat, the Follow's-eye sheet and `review/m3_dance_signals.png`, sent to the human's device.
- **Note** (verbatim): "It's still too late. The hand should already be up at 3. Also generally all of the vertical
  hand movements are way too fast. Separately, double check the underarm pass; it doesn't appear to be actually going
  under arm"
- **What the agent measured on round 4's solved joints:**
  - **Tuck turns (all 14):** on 3 the hand is part way up, past her shoulder (1.53–1.58 m against its top of about
    1.7 m). The raise starts at 2.80–2.85 and is 85% up only at 3.05–3.12.
  - **Vertical hand moves** (every wrist move of more than 0.25 m, every dancer, all three spans):

    | Who | Move | Typical size | Time | Peak speed |
    | --- | --- | --- | --- | --- |
    | Leads (30 raises, 30 lowers) | raise or lower | 0.64 m | 0.44 beats (about 0.3 s), median | 2.8–3.0 m/s median, 3.4 max |
    | Follows' connected right hands | raise | about 0.55 m | 0.8 beats | 1.8 m/s |
    | Follows' connected right hands | lower | about 0.55 m | 0.5 beats | 2.2 m/s |
    | Follows' free left arms | styling | — | — | 2.85 m/s median, 3.8 max |
    | The instructor's raised arm (the rotation) | raise | — | — | 2.7 m/s |

  - **Underarm passes (all 10): she never goes under his arm.**
    - She passes his right side 0.46–0.61 m off his line.
    - The joined hands stay over her own head, at the end of his arm.
    - Her head never crosses beneath his arm, between his shoulder and the hand. She walks past him holding the hand
      up; his arm makes no arch for her to pass through.
- **Still open at the M3 gate:** the questions in decisions 9–11 and 13–15.

## 13. 2026-11-20 — M3 gate, the dance's seventh round: the underarm pass still isn't under the arm

- **Reviewed:** the seventh round (production log 16): verse 1's underarm pass (beat 20), round 6 above round 7 from
  the side and overhead, and the verse 1 preview, sent to the human's device. Round 6's strips and the Follow's view
  had been sent before it.
- **Note** (verbatim): "Check the underarm pass again. It's still not under the arm"
- **What the agent measured on the solved joints, in his own body frame** (his shoulder line; front and left as he
  faces at that moment):
  - **The defining geometry:** in an underarm pass she must cross his front from his left to his right under his raised
    left arm. In none of the 10 passes, in rounds 4, 5 or 7, does she cross his front. Measured from where he is facing
    at that moment, she stays on his left throughout.
  - **Why:** he turns to his right ahead of her. Her angle around him is measured from where he faced on count 1:

    | Round | His turn on count 3 | Her angle around him on 3 | When she is level with his shoulder line |
    | --- | --- | --- | --- |
    | 4 | 61–71° | 44–57° | on his left, 0.16–0.23 m out (her bearing +25 to +34°) |
    | 5 | 54–66° | 30–43° | on his left, 0.06–0.08 m out: into his face |
    | 7 | 161–166° | 65–74° | on his left, 0.44–0.70 m out, square beside him (bearing +90°) |

    In round 7 he is side-on to her by 2a. His left arm reaches straight out from his near shoulder, and the joined
    hands are directly over her head: she walks along his left side under his hand. That is a left side pass with the
    hand raised.
  - **Why the agent's check missed it:** the `underarm` check (and the agent's `uap_geom.py`) tested whether her head
    crosses the vertical plane from his left shoulder to the joined hand. A hand travelling directly over her head
    passes that test at the hand end (80–95% along the arm), whichever side of him she is on. The human's note on
    round 4, recorded in human interventions 12, already said the hands stayed over her own head at the end of his arm.
- **Still open at the M3 gate:** the questions in decisions 9–11 and 13–18.

## 14. 2026-11-20 — M3 gate, the dance's eighth round: much better, keep going

- **Reviewed:** the eighth round (production log 17): the underarm pass from behind him (verse 1 beat 20 and chorus 1
  beat 86) and from above, round 7 above round 8, and the verse 1 preview, sent to the human's device.
- **Note** (verbatim): "Much better, keep going"
- **How the agent reads it:**
  - The underarm pass as a right side pass under the arm is accepted.
  - The agent goes on to the next round with the faults it had listed:
    - her free arm in his body as she finishes her turn;
    - the frame jumps in the whip;
    - her own forearm into her own head.
  - **Her turn's direction (open question 18) was not answered.** The direction as built, to her left, stays, since
    it is what the human saw and called much better. If the human later says otherwise, it changes.
- **Still open at the M3 gate:** the questions in decisions 9–11 and 13–19.

## 15. 2026-11-23 — M3 gate, during the dance's fourteenth round: a video when this round ends, and a faster process before the next

- **Note** (verbatim): "After this round finishes, send me a video of what you currently have so I can evaluate it. Before you start the next one (if you decide you need one), optimize the process - it seems that this one spent significant time using only one core and no GPU so there's room for parallelism if the problem allows"
- **Seen when the note arrived:** the round had been running about 32 hours. One of the machine's 24 cores was busy
  (load average about 1), on a single trial script, and the GPU was close to idle.
- **How the agent reads it:**
  - When the fourteenth round ends, the human gets a video of the current dance to evaluate.
  - Any further round waits until the process has been made faster, using more cores and the GPU where the problem
    allows.
  - The agent asked the subagent to bring this round to a close rather than keep widening its search, and to report
    whatever isn't met.
- **Still open at the M3 gate:** the questions in decisions 9–11 and 13–24.

## 16. 2026-11-23 — M3 gate: the repository on GitHub, and the working material kept, while the human works on another song

- **Note** (verbatim): "I created https://github.com/Derivative-Work/sugar-push and gave you access. Push what you have, making sure that anything that is currently in the scratchpad is either committed or stored somewhere in a .gitignored directory so it is not lost while I work on a different song"
- **Done by the agent:**
  - Checked before pushing: the repository is private and was empty; the tracked files and history hold no credentials, no
    email addresses in file contents, no reference photos and no file over 10 MB.
  - Copied the session scratchpad (1,564 files, 145 MB) to `scratch/m3_dance/`, git-ignored and outside the manifest, and
    compared it with the original. Its 107 scripts now point at the new folder. Its `ref/` holds the human's private
    reference photos, so the folder is not to be committed or published.
  - Pushed `main` to `origin`.
- **Only on this machine:** `scratch/`, `renders/` (22 GB), `audio/` and the other git-ignored large files. GitHub has the code,
  logs, docs and contact sheets, with `MANIFEST.sha256` listing the large files.
- **Where the work stands:** the dance is at round 14, sent to the human for evaluation (production log 23). The next round
  waits for the human's notes.
- **Still open at the M3 gate:** the questions in decisions 9–11 and 13–25.

## 17. 2026-11-24 — M3 gate: the dance's fifteenth round, on the crossing legs and the other items sent back

- **Note** (verbatim): "Okay now keep going on the crossing legs and any other flagged issues"
- **Read as:** go ahead with round 15 without further notes on the round 14 video. The round takes the items sent back in
  decisions 25: her legs crossing at 5 of the tuck turn and at 3 to 3.25 of the whip, the regressions against round 13
  (her hand at 1.86 m/s first), her right foot between his in the whips at 65–72%, and Lead 1's held hand at 1.49 m/s.
- **Done by the agent:** the round is built by a subagent on the parallel pipeline (production log 24), time-boxed, with
  trials run side by side, and reviewed by the agent against round 14 before a video goes to the human.

## 18. 2026-11-24 — M3 gate: notes on the dance's round 16 video, the whip's closed position and her shoulders

- **Note** (verbatim): "Looking at round 16:

  * Closed position doesn't feel open enough: in the video it appears that the partners are up next to each other. The partners should still be pulling away from each other -- the connection point just happens to be hand-to-back.
  * Check the frame, particularly wrt shoulders. I'm seeing the follow overrotating in a way that would result in a dislocated shoulder."
- **Checked by the agent on round 16** (`scratch/m3_dance/hi18/`):
  - **The closed position:** from the side, in the Follow's whip (verse 1 beat 40, 2.5 to 5), the two stand chest to chest
    like a hug, and from above the bodies overlap. The hold as built (decisions 21 onward) is about 0.33 m pelvis to
    pelvis, with nothing pulling the two apart.
  - **Her shoulders:** a new range-of-motion measure (`shoulder_rom.py`, `behind_by_count.py`) takes each upper arm's angle
    behind the chest's side line. In every whip, her right (held) upper arm is a median 54–57° behind it through the
    whole closed turn, 3 to 5, with the elbow bent about 130° (up to 63°). In the tuck turns at about 4.5, the held arm
    is only shoulder-high as she turns past it, up to 72° behind (73 frames over 40° at 4.5–5; round 14: 32). Round 14
    has the whip's the same, so it dates from the whip's lowered hands (decisions 21–22), not from this round.
- **Done by the agent:** round 17, then under way on the whip's dip at 2, was redirected to an open closed position with
  the partners pulling away from each other through his hand on her back, and to a shoulder range-of-motion standing check
  with her arms kept inside it.
- **Not yet answered:** open question 47 (the tuck turn on time with her legs crossing, or late with them apart). Round 16's
  on-time turn stays meanwhile.
- **For later:** the cut list's S2.5 asks for "his lips near her ear" in the whip, which an open closed position rules out. It
  will need its own staging.

## 19. 2026-11-25 — M3 gate: notes on the round 18 video (the whip led by connection, the "J" entry), and a pause after round 19

- **Note** (verbatim): "From round 18: the whip looks much better now once the partners are in it. That said, it looks like it is being led more by the visual cue than by the connection though: once the frame/overrotation checks from round 19 are in, see about using the \"J\" technique to enter the whip (from the lead's perspective: straight back on 1, indicate a turn on 2 by pulling the connection to the left while exiting the slot).

  Finish what you're doing, but I'd like to pause work on this to free the machine for work on another song before proceeding to round 20."
- **Read as:**
  - the open closed position (decisions 28–29) reads right once the partners are in it;
  - the whip's entry should be led through the connection, not by his visible cue. For round 20, after round 19's frame and
    shoulder fixes: the "J" entry. He steps straight back on 1. On 2 he indicates the turn by drawing the joined hands (his
    left, her right) to his left while he steps out of the slot, so her path runs straight and then curves round him into
    the closed turn. As built, he steps into her path on 2 (decisions 13 onward), so the entry's footwork and paths change;
  - round 19 runs to its end as briefed; then the work pauses and the machine is left free until the human says to go on
    with round 20.
- **Done by the agent:** round 19 left as briefed, told to leave nothing running when it ends; the J entry recorded for
  round 20.

## 20. 2026-11-26 — M3 gate: the dance resumed with round 20

- **Note** (verbatim): "keep going"
- **Read as:** the pause after round 19 (human interventions 19) is over; round 20 goes ahead as planned in decisions 30: the
  whip's entry rebuilt as a "J" led through the connection, then the tuck turn's costs sent back. No answer yet on open
  question 47 (the tuck turn on 4 with a brief leg crossing, or late with clean legs) or on the open hold, so round 19's
  versions stay.
- **Checked by the agent before starting:** the machine idle (load 0.0, the GPU at the desktop's 311 MB), 166 GB free. The
  round 15–19 builder ended with the last session, so round 20 is briefed to a new one.

## 21. 2026-11-27 — M3 gate: the dance close enough; the M4 look test to start after another project's renders

- **Note** (verbatim): "It's probably close enough at this point. Go ahead with the look test once Ration Your RAM's agent
  is done with its renders and research"
- **Reviewed:** the round 21–23 videos (`renders/m3/dance_round21/` to `dance_round23/previews/`), sent to the human's
  device with production log 32–34.
- **Read as:**
  - the dance rig is accepted as it stands after round 23 (decisions 34). The open questions on it stay as built: the tuck
    turn on 4 (open question 47), the J entry, the open hold;
  - the M4 look test goes ahead (docs/plan.md). The Follow's reference image, three routes on three shots, then the
    artifact dial;
  - nothing goes on the GPU, and no heavy runs start, until Ration Your RAM's session has finished its renders and research.
    Preparation that only reads and writes files can go ahead now;
  - the M3 gate's other open items (the overlay and ballroom questions, decisions 9 and 10, and decisions 11) aren't
    answered by this note. They stay open, and the look test uses the hall as built.
- **Done by the agent:** no further dance round briefed; subscribed to Ration Your RAM's session's next idle notice; the
  look test's preparation briefed to a subagent with the GPU held back.

## 22. 2026-11-27 — M4 gate: try the recommendations

- **Note** (verbatim): "Try your recommendations"
- **Reviewed:** the three route side-by-sides (`renders/m4/review/S2.2_routes.mp4`, `S6.3_routes.mp4`, `S8.4_routes.mp4`),
  `review/m4_look.jpg` and the second dial (`renders/m4/review/dial_v2.mp4`), sent to the human's device with production
  log 35–38 and decisions 35–36.
- **Read as:**
  - route (b) (the Blender depth guide into LTX-2.3 with the union-control IC-LoRA, the Follow's FLUX.2 reference and
    keyframes, her attention mask) is the route to carry on with;
  - the late years' artifacts are tried as decisions 36's option 1: the cloned couples, fused hands and warping floor
    staged in Blender, then made photographic by route (b);
  - "try" asks for a test, not a final pick, so the M4 gate stays open until the human has seen the staged takes.
    Decisions 36's options 2 (an older video model) and 3 (a masked FLUX.2 inpaint of the faces) are held back.
- **Done by the agent:** the staging and its route (b) takes on S8.4 and S6.3's 2026 melt step briefed to the look test's
  builder (decisions 37). Checked first: the GPU at the desktop's 291 MiB, 35 GB of RAM available, 141 GB free on disk,
  Ration Your RAM's session idle at its shell.

## 23. 2026-11-27 — M4: the generated tuck turns go the wrong way

- **Note** (verbatim): "check the motion in the generated output: the tucks are going the wrong direction..."
- **Reviewed:** the staged first pass (`renders/m4/review/S8.4_staged.mp4`, `dial_v2_staged.mp4`, production log 39), sent
  to the human's device.
- **Read as:** check the generated takes' motion against the rig; S8.4's tuck turn (the Follow and Lead 2, chorus 1
  beat 84) turns the wrong way in the generated takes.
- **Checked by the agent** (dense frame strips, every 3 frames, frames 1738–1783, against route (a)):
  - **the rig is right:** every tuck turn in the accepted dance turns the follow to her right, clockwise from above
    (hips −371°). In S8.4's Blender render she faces the camera at 1738–1747, faces screen-left at 1750, shows her back
    at 1753–1759 and faces screen-right from 1762;
  - **every route (b) take on S8.4 is wrong** (b_s41, b_s42, staged held, staged melt). The model draws her back to the
    camera where the rig has her facing it, so the turn reads mirrored. In s41 and staged melt she turns from
    screen-right to her back and back again (to her left, then unwinding); in s42 and staged held she barely turns;
  - **why:** the depth guide can't tell her front from her back, and a front/back flip mirrors the turn's direction.
    The S8.4 video prompt also had the lead's hand wrong ("he raises his right hand"; a tuck turn is led with his left,
    her right), the agent's error;
  - S2.2's and S6.3's sugar pushes match the rig at the main couple; the class's turns are too small to judge on these
    strips and are checked with the fix.
- **Done by the agent:** three fixes briefed to the look test's builder for S8.4 (decisions 39); production log entry
  with the results.

## 24. 2026-11-27 — M4: a check that the generated takes use the rig's hands; the pose-guide take's lead uses the wrong hand

- **Notes** (verbatim, two messages):
  - "also add a check for making sure that the used hand is the same..."
  - "(v3 with pose guide has the lead using his right hand instead of the left; not what's asked for here, even if it
    *is* done correctly)"
- **Reviewed:** `renders/m4/review/S8.4_staged_v3.mp4` and `S6.3_staged_v3.mp4` (production log 40), sent to the human's
  device.
- **Read as:**
  - every generated take is checked to use the same hands as the rig: the same joined pair (in S8.4's tuck turn his
    left holding her right), with no swap to the other hand partway through;
  - S8.4's pose-guide take (T2) fails it. The lead leads the tuck turn with his right hand, where the rig has his left.
    A tuck turn can be led from that hand too ("done correctly"), but the take must dance what the rig dances.
- **Checked by the agent:** in the rig, Lead 2 faces 103–132° from the camera (his back three-quarters to it, toward
  screen-left) through 1716–1776, his left wrist joined to her right (10–14 cm) and raised to 1.65–1.70 m. In T2 the model
  turned him to face the camera (his face and tie visible), so the raised arm is his right: the pose guide fixed her
  facing and flipped his. T1 (depth) and T3 (depth with the mid-turn keys) keep his back to the camera and his left hand
  up. Production log 40's review and decisions 40 called T2 "right"; that judged her turn only.
- **Done by the agent:** the hand-and-facing check briefed to the look test's builder, with T2 as a known failure it must
  flag (decisions 41).

## 25. 2026-11-28 — How full the dance floor will be; the real venue was very crowded in its heyday

- **Note** (verbatim): "How populated is the dance floor going to be in the final version? I distinctly remember this
  venue getting *very* crowded in its heyday despite its size"
- **Read as:** a question, with a memory of the venue the ballroom is after: the 2015 floor should be crowded, not a
  class line in an empty hall.
- **Answered by the agent, from the build:** the floor holds the M3 class only, 7 couples in one line of lanes 2.4 m apart
  (`config/world.json` `class_line`) down the middle of a 14 × 25 m floor, the instructor at its head, the same in every
  year; off the floor, 7 seated and standing people at the tables, bar and mezzanine, down to 3 by 2026
  (`config/ballroom.json` `people`). Route (b) draws what the depth guide holds, so the generated floor is as full as
  the Blender one (`review/m3_dance_ballroom.jpg`). The brief asks for "couples social dancing" in S1 and a floor that
  "cloned couples fill" in S8.1, which the build doesn't give.
- **Proposed by the agent, for the human:** a crowd that follows the year: packed in 2015, thinning through 2019–2025,
  the floor full again in 2026 only with clones; a still of a packed 2015 wide offered first. Not started.

## 26. 2026-11-28 — A packed floor in the heyday, thinning with the years

- **Note** (verbatim): "*Packed*. I had to constantly redirect my partners to avoid collisions. The thinning strategy
  makes sense."
- **Read as:** the answer to human interventions 25's two questions:
  - the 2015 floor is packed, slot ends nearly touching, couples close enough that the leads steer their partners
    around the next couple all the time (floorcraft);
  - the crowd follows the year as proposed: packed in 2015, thinning through 2019–2025, the floor full again in 2026
    only with clones.
- **Done by the agent:** decisions 43; a packed-floor look test briefed to the look test's builder.

## 27. 2026-11-28 — The packed crowd isn't all men leading women

- **Note** (verbatim): "oh for the packed crowd: this is far too heteronormative for a typical dance floor. there's
  usually at least one female lead and male follow -- make sure to include this for all except the 2026 one"
- **Read as:** every crowded floor except 2026's clones has women leading and men following, as a real floor does:
  at least one woman leading a man, visible, and the other pairings that follow from mixed roles (women leading women,
  men leading men). The 2026 clone floor stays one couple's look.
- **Checked by the agent:** the class as built has one woman leading (fig 11, lane y 2.4, with a woman following) and
  every follow a woman (`config/dance.json` cast).
- **Done by the agent:** decisions 44; sent to the look test's builder while it builds part A.

## 28. 2026-11-28 — The packed wide still looks like the render

- **Note** (verbatim): "This still looks too much like the render to me. What are the options to make it look more
  realistic"
- **Read as:** the answer to decisions 50/52's question, after the decision aid b_s50p: a crowd that looks like the
  Blender render isn't acceptable in the packed wides, so (a + c) b_s46's settings and (d) Blender graded are out; the
  search for a photographic crowd goes on, and the human asks what the options are.
- **Done by the agent:** decisions 53; the options put to the human.

## 29. 2026-11-28 — Try the recommended stills test

- **Note** (verbatim): "Yes try it"
- **Read as:** go ahead with decisions 53's recommendation: options 1 (the shot filmed as a real camera would) and 2
  (keyframes made in tiles), tested as stills at the turn key beside b_s50p before any video.
- **Done by the agent:** decisions 54; the stills test (part C) briefed to the look test's builder.

## 30. 2026-11-28 — Try the structure-controlled FLUX.2

- **Note** (verbatim): "Yes, try option 2"
- **Read as:** decisions 56's option 2: FLUX.2 [dev] drawing from noise under the Fun ControlNet Union (depth, edges and
  pose from the Blender build). This allows the community node pack and the checkpoint to be installed in the shared
  `~/ComfyUI`, the pack's code read first; stills on part C's tiles, the camera-real Blender wide as the fallback.
- **Done by the agent:** decisions 57; the node pack read and installed; part D briefed to the look test's builder.

## 31. 2026-11-28 — Try the one-tile video test

- **Note** (verbatim): "Yes try it"
- **Read as:** decisions 60's option 1: the deciding test first, LTX-2.3 between chained photographic keys on one
  tile, about a second of video. The tiled build waits on its result.
- **Done by the agent:** decisions 61; part E briefed to the look test's builder.

## 32. 2026-11-28 — Make the stand-in and keep going

- **Note** (verbatim): "Makes sense to me, make the stand-in and keep going"
- **Read as:** decisions 63's option 1. At the M4 gate the packed wides are the camera-real Blender shot, a stand-in
  and not the final look, and the photographic crowd goes on as M5 research on the M5 floor. "Keep going": carry on
  with the work that doesn't wait on the human: the stand-in, the M4 gate put together, and the fact checks (M6) and
  the outage report (M1), which the plan runs alongside.
- **Done by the agent:** decisions 64; the stand-in briefed to the look test's builder; the fact checks briefed.

## 33. 2026-11-28 — The M4 gate passed

- **Note** (verbatim): "Recommendations make sense. Clone donors are fine (and representative of the average of the
  dance scene...). Follow's look is fine. For the tuck turn: I prefer late timing over impossible geometry or dangerous
  movements"
- **Read as:**
  - the M4 gate passed on decisions 67's recommendations: route (b); the artifact arc; the packed wides as camera-real
    Blender stand-ins; two clone faces, one per role; the class recast more mixed, leads included;
  - the clone donors stay white;
  - the Follow's reference stays s42;
  - open question 47 answered: the tuck turn takes round 15's timing (about 0.4 beat late, legs apart), not round
    16's on-4 turn with her legs through each other. As a standing rule for the dance: late timing over impossible
    geometry or dangerous movements;
  - "Recommendations" also taken to cover decisions 65's recommendations (1–4), which the gate's message pointed back
    to: F9's line kept, the disclosure gaining Anthropic's investment ties, F7's date on the end card, Meta AI added
    to the audit. F11's final report and F15's tag stay open.
- **Done by the agent:** decisions 68; M5 begun.

## 34. 2026-11-29 — Chorus 1's count cards by a tape pause; the "I want half" tag out; the held sugar push taken

- **Note** (verbatim): "Let's leave the "I want half" tag out of this. For chorus 1, visibly pause the couple used to
  demonstrate the sugar push (potentially with a VHS pause effect) and, on "reel me in", animate an arrow from the
  lead's perspective showing them pulling the follow in. Resume for "3 and...". Hopefully this doesn't change the rest
  of the planned dance too drastically, which otherwise looks fine."
- **Read as:**
  - **F15 answered:** the optional `[Whispered]` "I want half." tag is dropped. The lyrics end as they are.
  - **Decisions 71's question 13 answered another way.** Chorus 1 isn't re-planned as the held push. The picture
    pauses like a VHS tape after "two", and on "reel me in" an arrow shows Lead 2 drawing the Follow in. Play
    resumes for "3 and". The dance itself is unchanged.
  - "From the lead's perspective" is read as the arrow drawn as the lead's pull, from her toward him along the joined
    hands. An over-his-shoulder framing for the pause is an alternative at the animatic.
  - **Question 14 answered:** "otherwise looks fine" is taken as yes to the plan's held sugar push from chorus 2 on,
    and to the rest of the plan.
- **Done by the agent:**
  - decisions 76;
  - the plan's tape (`config/m5_sequence.json` `tape`, `scripts/m5/sequence_plan.py`);
  - the brief updated: F15 dropped in the optional tag, the fact card and the checklist; S4.1–S4.3's pictures in the
    Cut list.

## 35. 2026-11-29 — The whispers' lean is the lead's alone; the working photos pass; question 19 (a); F11 with a condition

- **Note** (verbatim): "For the leaned whispers: the dance should feel the same connection-wise to the follow. The lead
  does all of the leaning. Working photos are fine. Question 19: your recommendation is fine. F11 is fine as long as it
  takes into account the hold for the instructions in the chorus"
- **Read as:**
  - **The leaned whispers** (decisions 93): only the lead's upper body leans.
    - The follow's motion and the connection she feels stay as they are without the lean: her body, her head and the
      joined hands are unchanged.
    - That also applies to round 31's reel at 348, where she turned her head 50° away to listen (decisions 90,
      question 126). Her turn comes out, and he finds her ear by himself.
  - **The working photos pass the likeness check** (production log 70; `assets/gen/m5/skin/refs/`). They stay working
    references, never on screen.
  - **Question 19: (a).** Where a dark-skinned or mixed-role dancer is too small for the model to hold, route (b)'s keys
    hold them close to the Blender render.
  - **F11** is accepted, on a condition about "the hold for the instructions in the chorus". I read the chorus's
    instructions as the sung counts (F2's lyric) and the hold as the held count for "reel me in": the tape pause in
    chorus 1 and the held sugar push from chorus 2. How that bears on F11's outage row is asked back. The brief's F11
    status waits for the answer.
- **Done by the agent:** decisions 94; round 33's brief changed; the question about F11 sent back.

## 36. 2026-11-29 — F11's condition is F2's held count

- **Note** (verbatim): "Yes, that's what I meant" (to the agent's reading: the chorus's instructions are the sung counts,
  F2's lyric, and the hold is the held count for "reel me in", a tape pause in chorus 1 and the held sugar push from
  chorus 2. F2 gets a note that the video holds the count there, and F11 is marked confirmed).
- **Done by the agent:** the brief's F2 and F11 rows, its fact-card note and the checklist (production log 86).

## 37. 2026-11-29 — The arrow and the pause symbol; S2.5's whisper stays as accepted

- **Note** (verbatim): "Arrow is fine, just make sure that the arrow head covers the line underneath it. Pause symbol
  should be more prominent. Leave S2.5 alone wrt the lean."
- **Read as:**
  - **S4.1's arrow** (the lead's pull, from her along the joined hands toward Lead 2) is taken. Its head is drawn over
    its line, so the shaft doesn't show through or past the head.
  - **The pause symbol** stays and becomes more prominent: larger, brighter, and readable at a glance, as a VCR's
    on-screen pause.
  - **S2.5's whisper** (the whip at 40, in the accepted span) gets no lean. It stays as accepted. Round 33's lead-only
    lean is for S4.7, S4.7b, S6.9, S7.2 and the reel at 348.
- **Done by the agent:** decisions 98; the animatic's overlay changes sent to its builder.

## 38. 2026-11-29 — The REC dot reads as hers

- **Note** (verbatim): "oh also the "REC" as positioned implies that the follow is the one doing the recording"
- **Read as:** in S2.2 the "● REC" label rides beside the Follow's head (the cut list's "REC dot tracks her"), so it
  reads as her own camera. The meaning is the opposite: she is the one being recorded. So:
  - the "● REC" indicator stays fixed in the frame's corner, as the camcorder's own on-screen display (as S1.4 has
    it);
  - what tracks her is a camcorder-style tracking frame (corner brackets) on her, the subject in the viewfinder.
- **Done by the agent:** decisions 100; the fix sent to the animatic's builder; the cut list's S2.2 overlay cell laid as
  a suggestion in the brief ("REC dot fixed in the corner (the camcorder's); a tracking frame follows her") for the
  human to accept.

## 39. 2026-11-29 — The REC wording accepted; the slot line drawn under the dancers

- **Note** (verbatim): "yes, that makes sense. also double check the slot line: it's hard to read since it's drawing on
  top of the dancers"
- **Read as:**
  - **The REC change is accepted.** The agent accepted its suggestion in the brief's Cut list (S2.2's overlay: "REC
    dot fixed in the corner (the camcorder's); a tracking frame follows her"; Cut list tab rev 9), and mirrored it to
    `docs/cut_list.md`.
  - **The slot line** (S1.2 "glows onto the floor", S8.2 "stays crisp", the overheads S4.4 and S11.4) is today a short
    cyan stroke composited over the picture, across the dancers' legs, so it doesn't read as a line on the floor.
    - It becomes a glowing line on the floor itself, behind the dancers: their bodies and feet pass in front of it.
    - It runs the main couple's own slot end to end, bright enough to read in the dim hall.
- **Done by the agent:** decisions 101; the fix sent to the animatic's builder.

## 40. 2026-11-29 — Question 20: the whip at 348

- **Note** (verbatim): "yes go with option 3 -- at a distance, the others are reading as a kiss, and also his arms are
  in an unnatural position"
- **Read as:** question 20 answered (3).
  - The held sugar push at 348 becomes the plan's fallback, a fifth whip. Its closed hold carries S11.8's whisper with
    the lead's lean alone, as the four other whispers have it, and "Sugar... push." falls on her way out of the whip.
  - Round 34's step (from his side it reads as a kiss, his arms twisted) and round 33's lean without a step (toward
    her face) are both dropped.
  - The human's two reasons are standing tests from now on:
    - a whisper must not read as a kiss from any distance or side;
    - his arms must stay natural.
- **Done by the agent:**
  - decisions 105;
  - the plan (`scripts/m5/sequence_plan.py`: WHIP 348 and the hold from 356, S12.1's need, the fallback marked taken;
    `config/m5_sequence.json` rebuilt, `--check` passed);
  - the brief's Cut list S12.1 picture, "A slow sugar push" → "Her slow way out of the whip" (Cut list tab rev 10,
    mirrored);
  - round 35 briefed.

## 41. 2026-11-29 — The dance's grip, from the human

- **Note** (verbatim): "Yeah, the hands are no good. For the dance rig:
  * Leads hands should effectively be LEGO hands: make a cup with the thumb and middle and ring fingers, and leave the
    index and pinky pointing out a bit more , somewhat like 🤘 but not as exaggerated.
  * Follow fingers rest on the leads' middle and ring fingers.
  * For both roles, the thumbs are mostly out of the way. **Neither partner is grabbing the other partner's hands** --
    doing so is a recipe for injury."
- **Read as:** the grip at every joined hand, in the rig and in route (b)'s prompts.
  - **The lead's hand** is a cup, like a toy figure's hand: the middle and ring fingers curled with the thumb to make
    it, and the index and pinky out a little straighter than the cup's fingers (a softened 🤘).
  - **The follow's fingers** rest on the lead's middle and ring fingers, inside the cup, hooked lightly over them, not
    gripping.
  - **Both thumbs** stay mostly out of the way, never closed round the partner's hand.
  - **Nobody grabs:** no closed fist round a partner's fingers, no handshake. Under a turn her hand pivots in his cup.
    It's a safety rule, as the dance rule is (decisions 68).
- **Done by the agent:** decisions 108; the grip goes to rig round 36, after round 35; the dance standards memory updated.

## 42. 2026-11-29 — The lead's hand is sideways, a cup her fingers drop into

- **Note** (verbatim): "no the lead's hands are sideways, like they're holding a cup. the follow puts their fingers in
  the cup"
- **Read as:** a correction to decisions 108's and 111's palm-up reading.
  - **His hand is held sideways,** as if round a cup: palm facing in, thumb on top, the middle and ring fingers curled
    below to make the cup, index and pinky a little out.
  - **Her fingers drop into the cup from above,** resting on his middle and ring fingers, her thumb relaxed.
  - Nobody grabs, as before.
- **Done by the agent:** decisions 112; the correction sent at once to rig round 37, already under way on the palm-up
  reading; the dance standards memory corrected.

## 43. 2026-11-29 — The raised hands: the tuck turn is palm to palm, the underarm pass's cup tips sideways

- **Asked by the agent:** when he raises his hand over her in a turn or underarm pass, what should the two hands look
  like? The agent sent a picture of round 38's raised hands, with options A (the cup tipped over, opening down, her
  fingers hooking up into it), B (the cup sideways, her hand over it) and C (his fingers hanging over the back of her hand).
- **Note** (verbatim): "Tuck turn is in fact palm to palm, so that's correct. The underarm pass has the cup tip sideways
  consistent with raising the arm (like your option A, but opening is only very slightly down). The follow's fingers hook
  up into it from below."
- **Read as:**
  - **Tuck turns** keep the dance's own palm-to-palm raised hold. The agent's decisions 113 put the cup there, which was
    wrong, and the agent's message to the human that palm to palm was the hold "you called no good" was wrong for tucks.
  - **Underarm passes:** the cup turns sideways with his raised arm, its opening only very slightly down. Her fingers
    hook up into it from below.
  - Nobody grabs, and no finger through a finger, as before (the agent's reading of human interventions 41 for both).
- **Done by the agent:** sent at once to rig round 39, decisions 118, and the dance standards memory corrected.

## 44. 2026-11-29 — The whispers all read as whispers; the middle frames covered by the undercurrent inserts anyway

- **Shown:** `review/m5_whisper_key_frames.jpg`, eight frames of each whisper's words on candidate cameras (S4.7 B, S4.7b B,
  S6.9 A, S7.2 A, S11.8 A, brightened). The agent asked, for S4.7, S6.9, S7.2 and S11.8: whisper as is, cover the middle
  frames with an undercurrent insert, or change the lean.
- **Note** (verbatim): "they all read as whispers, but yes cover the middle frames with the undercurrent inserts anyway"
- **Read as:** the cameras are accepted and the whispers stay as the rig has them. All four shots get a one-beat insert of
  their own undercurrent over the middle frames. S4.7b needs none.
- **Done by the agent:** decisions 120.

## 45. 2026-11-30 — The free spin: a window for styling, and the lead's open position to invite her back

- **Asked by the agent:** what hold should the free spin use: underarm style, tuck style, something else, or leave it as it is? (The
  agent's question was about the raised hands before he lets go, and didn't say so.) The second question sent with it, whether his
  palm should be squarer than about 30 degrees up from sideways in the low hold, isn't answered yet.
- **Note** (verbatim): "If we're talking about the same free spin, which is lead by initiating a tuck, whip, or similar then letting go:
  free spin is a window for styling -- have some do it, and some not (trying to represent a variety of dancer skill level). For those
  that are not styling, and when styling ends, the lead assumes the regular open position to invite the follow back.

  Is this the free spin you're talking about?"
- **Read as:**
  - Yes, the same move: the rig's is a sugar push with a tuck's wind-up, let go on 4, her spin free to the 6, her hand taken for 7&8.
  - While she spins there is no hold. Some dancers style and some don't, by skill level.
  - A lead who isn't styling, and any lead once the styling ends, takes the regular open position with the hand offered, so she has
    it to come back to.
  - The hands before he lets go are the tuck's, palm to palm (the agent's reading, from human interventions 43).
- **Done by the agent:** decisions 132; the rig's free spin after round 41 part D.

## 46. 2026-11-30 — The whip's main connection is his right hand on her back; its joined hands are free within a range

- **Asked by the agent:** should his palm be squarer than about 30 degrees up from sideways in the low hold? (The message before also reported that her hand wasn't in the cup in the whips.)
- **Note** (verbatim): "For the whip hold: it doesn't matter as it is not the main connection point during that point (the lead's right hand slightly above the small of the follow's back should be). If it is held (i.e. no free spin after), anywhere from cup sideways pointing inward to cup vertical is fine."
- **Read as:**
  - In the whip's closed hold the main connection is his right hand on her back, slightly above the small of it.
  - The joined hands there don't have to sit in the cup; the cup may be anywhere from opening inward to upright. His palm's tilt in the whip is fine as it is.
  - The open low hold's tilt isn't mentioned; it stays as it is (about 30 degrees, between the two).
- **Done by the agent:** decisions 133; the rig's part D told at once.

## 47. 2026-11-30 — The credits say the dance is an original simulation

- **Note** (verbatim): "tangent: for the credits/derived from page it's probably worth explicitly noting that the dance is an original simulation and that no video of actual dancers was used (I'm planning on titling one of the shorts "I taught Claude to dance" or similar)"
- **Done by the agent:** a 'Dance' line on the end card's "Derived from" page (decisions 134), draft wording for the human to change.

## 48. 2026-12-01 — The tuck is led with the hand vertical, almost a high five

- **Shown before:** the second look test's two side-by-sides (S3.2's tuck in Blender, hands flat palm to palm).
- **Note** (verbatim): "The tuck is typically lead by having the hand be vertical - almost, but not quite, a high five. What's already here for tucks is sometimes seen if the height difference is significant"
- **Read as:**
  - In the lead of a tuck his hand is upright, fingers up, palm toward her, hers upright against it; a little short of a full high five. Still palm to palm (human interventions 43), still nobody grabs.
  - The flat hands we have are kept only for couples with a significant height difference, and not for all of them.
  - The note speaks of leading the tuck. Through the turn itself it says nothing; the agent's default is that the hands tip over as they go above her head and her hand turns in his, since upright palms can't pivot as she goes round. Asked.
- **Done by the agent:** decisions 147; every tuck measured; sent to the rig agent as part of round 42's class solve, with a gate on two tucks first.

## 49. 2026-12-01 — The tuck's hands tip over as they go above her head

- **Asked by the agent:** do the hands stay upright through the turn itself, or tip over as they go above her head?
- **Note** (verbatim): "Correct: they do tip"
- **Read as:** the agent's default in human interventions 48 and decisions 147 stands: upright in the lead, tipping over as they go above her head. The 20 cm height threshold wasn't mentioned and stays the agent's.
- **Done by the agent:** decisions 147 marked answered; the rig agent told.

## 50. 2026-12-01 — The joined hands are too far apart to read as a connection; the render comes first

- **Shown before:** the second look test's side-by-sides (S4.2, S3.2).
- **Note** (verbatim): "My biggest issue with the look test at this point is that the hands are far too apart to be read as a connection. It appears to be coming directly from the rig, which draws them as such. What are the options here? It seems that the first step is getting the render to look more physically like what is needed"
- **Read as:** the joined hands must look like a physical connection in the render before any more video generation; a question about the options.
- **Done by the agent:** measured on the skin meshes (decisions 148): the human is right, and the agent's earlier "touching" checks were wrong. A still of the hold, three candidates, is started for the human to choose from; nothing in the rig changes until then.

## 51. 2026-12-01 — Pause once the running work is done; photos of the hold when it resumes

- **Note** (verbatim): "Once the agents come back and any currently running work is done, let's pause work on this so I can save my weekly usage for other projects. I'll get you the photos when it's time to pick it back up."
- **Read as:** the two running agents (the hold's stills, rig round 42 to its tuck gate) finish and are logged; nothing new is started after that. The human sends photos of their own hands in the hold when work resumes.
- **Done by the agent:** no new agents; the memory notes say where to pick up.

## 52. 2026-12-01 — Push what there is, to review the code and the method off-box

- **Note** (verbatim): "Also push up what you currently have so I can review the code and method off-box"
- **Done by the agent:** `origin/main` (Derivative-Work/sugar-push, private) fast-forwarded from cd79327 to ed0569b, 136 commits, after a scan for private paths, secrets and email addresses (none). The rig agent's draft was pushed as a snapshot, still being written. Not in it: everything git-ignored (`scratch/`, so round 42's code and the review scripts cited in the logs; renders, audio, generated assets).

## 53. 2026-12-01 — A preliminary README with the method for solving the dance

- **Note** (verbatim): "Also put a preliminary README partially in the same vein as the sibling projects that also includes a description of the method for solving the dance"
- **Done by the agent:** `README.md`, written by the agent from the code's own documentation, the plan and the logs, in the shape of All Systems Operational's (read for its form only); pushed with the rest for review off-box. It says the video is unfinished and where the dance is still wrong (decisions 146 to 148).

## 54. 2026-12-02 — Two photos of the hold, and answers on the fingers, the thumb and the index

- **Given:** two photos of the human's own hands in the open hold, their left hand as the lead and their right as the follow: tension, then compression. Kept private in `assets/reference_hands/` (git-ignored, added to `.gitignore`): a pose reference looked at by eye, never a model input, never on screen, never published.
- **Note** (verbatim): "Tension, then compression.
  1. It's typically taught with the follow's fingers on the lead's middle, but also observed the follow's fingers on the lead's index. It doesn't seem to correlate with the skill level of the dancers. When the follow's hand is on the lead's middle finger, the index finger is out of the way -- next to, rather than underneath, the follow's pinky.
  2. I've typically seen thumb relatively straight up so that it's out of the way. The idea is to avoid even accidental grabs.
  3. Fingers mostly flat -- index out mostly to allow the follow to rest on the middle."
- **Read as:**
  - Two ways are danced: her fingers on his middle finger (as taught; his index then beside her pinky, not under her hand) and on his index. Neither marks skill, so both appear across the floor, the taught one for the main couple.
  - His thumb points up, clear of her hand, so there is no grab even by accident.
  - His fingers are mostly flat; the index stands out only so her fingers sit on the middle.
  - In the photos his hand is sideways, palm toward the partner's line, thumb up; her hand comes over with its back up, her fingers hooked down into his hand on the palm side, her thumb relaxed below and away. In compression her hand is further in and the two wrists closer.
- **Done by the agent:** decisions 152; the hold's stills redone to this before any rig work (the photos taken as the signal to resume, for the stills only).

## 55. 2026-12-03 — Where M doesn't fit, his index goes under her hand, never over

- **Shown before:** the hold posed again from the human's photos, M (on his middle finger) and I (on his index), with the question which the main couple should have.
- **Note** (verbatim): "If M doesn't geometrically work (i.e. during rotation) the lead's index finger then goes under the follow's hand (becoming I during that move). It should not go *over* the follow's hand."
- **Read as:**
  - M is the hold: the main couple's and most couples'.
  - Where M can't hold (her hand turning in his, during a rotation or a turn), his index goes under her hand, and the hold becomes I for that move, then back to M.
  - His index never goes over her hand (across the back of her hand or her fingers).
  - Some couples dancing I throughout, for variety (human interventions 54), still stands.
- **Done by the agent:** decisions 154. The rig build waits for the human's go.

## 56. 2026-12-03 — The follow's hand is never sandwiched by the lead's

- **Note** (verbatim): "(i.e. the follow's hand should never be sandwiched by the lead)"
- **Read as:** the reason for human interventions 55, and the general rule: no part of her hand is ever held between two parts of his from opposite sides (his index over and his middle under, his thumb over and his fingers under, or any other pair). She can always lift her hand out.
- **Done by the agent:** decisions 154 widened from "his index never over" to this.

## 57. 2026-12-03 — Close together, the connection angles down, and the hands go under smoothly

- **Note** (verbatim), answering the agent's question on the switch from M to I (decisions 156, 157): "When the partners are that close the connection is angled down somewhat, which positions the hands to go under smoothly"
- **Read as:**
  - When the partners are close (the compression, and S3.2's short hold into the tuck), the joined hands sit lower and angle down: the forearms slope down into the hands, and her hand comes onto his from above.
  - From there his index slides under her hand without passing through her fingers. The switch keeps touch, so it is the agent's option 1 made possible by the angle, not a lift and not his index going round her fingertips.
  - "Somewhat" is taken as about 20 to 30 degrees below level at the closest, eased with the partners' distance. It is the agent's choice, shown to the human by eye.
- **Done by the agent:** decisions 158; the hold's tables and the rig get the angle in compression, and the switch is built from it.

## 58. 2026-12-03 — His index slides under her palm as she presses in

- **Asked by the agent** (production log 140, decisions 162): in M his index is beside her hand at stretch and under her palm at the angled closest point, as in the human's compression photo. On the rigid hand models it can't get there without her hand lifting about 3 cm, or the hands overlapping up to about 1.5 cm for a couple of frames. The agent sent the round 5 chain picture (`renders/m5/grip2/round5/down_chain_lead2_follow3_main_M.jpg`) and offered three ways: slide under (recommended), her hand lifts and resettles, or the index stays beside.
- **Answer** (chosen option, verbatim): "Slide under (Recommended)". The option read: "His index slides under her palm as she presses in, as soft hands do. On our models the edge of her palm overlaps his index for 2–3 frames; I'd keep the overlap where no camera in the shot sees it and check each shot by eye."
- **Done by the agent:** decisions 162. The step where his index goes under her palm may overlap; every other pose keeps the 2 mm limit, and each shot is checked by eye for it.

## 59. 2026-12-03 — In a tuck, her hand comes off his for a moment and meets his palm to palm

- **Asked by the agent** (production log 145, decisions 167). The question: in a tuck the couple goes from the low hold (her fingers on his index) to palm to palm, fingers up, "like the high five you described". On the rigid hand models there is no way to make that change with her hand touching his throughout: her palm has to cross his fingers, and every crossing found so far sandwiches her hand. In the real move, does her hand stay in touch, or can it come off his for a moment? Two options were offered: comes off briefly (recommended), or stays in touch.
- **Answer** (chosen option, verbatim): "Comes off briefly (Recommended)". The option read: "Her fingers leave his index and her hand meets his palm to palm, like a high five, apart for about a quarter second and a couple of centimetres at most. Nothing grips. This passes every rule, and the hold agent can build it next round."
- **Done by the agent:** decisions 168.

## 60. 2026-12-04 — In the tuck his hand faces forward; it turns down only slightly, and only for a much shorter follower

- **Shown before:** the hold-shots animatic from the rig's config QF (production log 163), and S3.2's clips (production log 160).
- **Note** (verbatim): "Don't start yet, but I see the problem: the rig is insisting on rotating the tucks so that the lead's hand is facing down. It should be facing forward -- it only ever rotates downwards if the follow is significantly shorter, and even then, only slightly downwards"
- **Read as:**
  - Through the tuck his hand stays facing forward, palm toward her and fingers up, as in the lead (human interventions 48).
  - It turns downward only when the follower is significantly shorter than her lead, and then only slightly.
  - Human interventions 49's "they do tip" meant this slight turn, not a turn to palm down.
  - The agent read it as his palm facing down through her turn (decisions 147, 170). That reading was wrong, and every swivel since round 9 was built on it.
- **Done by the agent:** decisions 187. No work started, as the human asked.

## 61. 2026-12-04 — As she turns under, her fingers pivot around his

- **Asked by the agent** (decisions 187): with his palm facing forward, how does her hand stay with his while she turns under? Three options were offered: her palm turning on his, her fingers pivoting around his, or her hand coming off briefly as in the hand-off.
- **Answer** (verbatim): "Follow's fingers pivot around lead's. Keep going for just the tuck fix, and send me animatics for them as you have progress"
- **Read as:**
  - From the palms (palm to palm, his fingers up), her hand rises until her fingers lie loosely over his fingertips. As she turns under, they pivot around his fingers, about the line his fingers point along.
  - His hand keeps facing forward. Nobody grabs, and her fingertips never sit between two of his fingers (human interventions 56).
  - The work resumes for the tuck fix only. Animatics go to the human as it progresses.
- **Done by the agent:** decisions 188; the rig and hold agents restarted on the tuck fix alone.

## 62. 2026-12-04 — Her hand turns clockwise to point outward, and his push turns her; work stopped

- **Shown before:** the tuck fix's second progress clips, QG8 (the drape, her fingers hooked over his fingertips, unwinding back round them): the side view of 60 at half speed, S3.2 and S4.5 (production logs 165 and 166).
- **Note** (verbatim): "Still not quite and it's getting worse -- just stop for now and record the following for when we pick this back up: the follow's hand is supposed to rotate clockwise so it's pointing outwards. The lead then effectively pushes the follow, providing a torque that actually effects the rotation."
- **Read as** (to be confirmed with stills before anything is built; human interventions 49 and 60 showed what reading too much into a short answer costs):
  - In the tuck, her hand turns clockwise until her fingers point outward. The drape, with her fingers hooked over his fingertips, isn't it.
  - **Open 1:** clockwise as seen from where? From behind her hand, or from her own view?
  - **Open 2:** outward means away from the couple, toward the side she'll turn to.
  - Then he pushes her hand, palm to palm. The push is the torque that turns her: the lead drives the turn through the hand, rather than her turning while her hand rides on his.
  - So the connection through the turn is his palm pressing hers, not fingers pivoting around fingers. That reads human interventions 61 ("her fingers pivot around his") as the pivot of her outward-pointing hand on his palm while he pushes.
  - The palm forward of human interventions 60 still stands.
- **Done by the agent:** decisions 190; both agents stopped; the tuck fix paused until the human picks it back up.

## 63. 2026-12-05 — Delete the old review renders' frame images to free disk for other projects

- **Asked by the human:** "Is there anything here that's superseded and regenerable that can be deleted to save space for other projects"
- **Offered by the agent** (disk at 97%, 35 GB free), noting CLAUDE.md's "nothing is deleted":
  - the frame images of superseded review renders (about 84 GB);
  - the bulky data of rig rounds 14 to 39 (about 20 GB);
  - the hold agent's meshes from rounds 3 to 16 (about 12 GB).
- **Answer** (chosen option, verbatim): "Old review frames (~84 GB)".
- **Read as:** an exception to "nothing is deleted" for these files only. The frame images inside the old dance rounds' and the hold-review stages' frame folders are deleted. Every video, contact sheet, review plot, log and config stays.
- **Done by the agent:** production log 167. The list of every deleted path is in `log/deleted/2026-12-05_review_frames.txt.gz`.

## 64. 2026-12-08 — Her hand turns clockwise, about 45 degrees, before his push turns her

- **Shown before:** the tuck's hand-turn still sheet (production log 168, `renders/m5/grip2/round19/tuck_hand_turn_still.jpg`). The columns:
  1. palm to palm, fingers up;
  2. her hand turned 45 degrees clockwise as she sees it;
  3. turned 90 degrees, her fingers pointing outward to her right;
  4. 90 degrees plus his push;
  5. the opposite turn.
- **Asked by the agent:** which column has her hand turned the right way, and how far it turns before his push starts the rotation.
- **Answers** (chosen options, verbatim):
  - direction: "Column 3 (clockwise)";
  - amount: "About 45° (column 2)".
- **Read as:**
  - Her hand turns clockwise as she sees it, from behind her own hand looking toward him: her fingers tilt out toward her right, away from the couple. The direction is column 3's.
  - It turns about 45 degrees, not to level: column 2's diagonal.
  - Her palm stays on his, his fingers up (human interventions 60).
  - Then his push on her palm gives the torque that turns her to her right (human interventions 62).
- **Done by the agent:** decisions 191. Nothing built: the tuck fix stays paused until the human resumes it.

## 65. 2026-12-08 — The hands don't part; her hand turns on into an inverted hold; his push is his step forward on 4

- **Answering the three things decisions 191 left open.**
- **Note** (verbatim): "Let's keep going.
  * The hands do not part (unless exiting via a free spin). This typically results in an inverted hold, which can be exited by rotating or temporarily releasing during the next move.
  * The follow's hand turns further as they return to face the lead -- no constraints should be necessary on this other than the ones that are already present as it should follow a natural-feeling path.
  * The lead's push is from the step forward on 4. The work is in their leg, not their arm."
- **Read as:**
  - **Through the tuck the hands stay palm to palm.** They part only where the tuck exits into a free spin. Otherwise the tuck ends in an inverted hold, and that hold is undone during the next move, by turning back or by a brief release.
  - **After the first 45 degrees, her hand keeps turning on his palm** as she comes round to face him, along whatever path feels natural. That means only the rules already in force: her wrist in reach from her shoulder, contact, never sandwiched or over, the fingertip rule, smoothness. No new rule.
  - **His push is his body stepping forward on count 4.** His arm holds its frame and his hand goes with his body. There's no push in his arm.
  - Work resumes on the tuck.
- **Done by the agent:** decisions 192; the rig and hold agents restarted.

## 66. 2026-12-08 — In the turn her elbow goes out too

- **Shown before:** the main couple's tuck end to end (the rig's QH7x: side views of 60 and 84 at half speed, S3.2, S4.5).
- **Note** (verbatim): "the hand movements look correct but the follow's elbow is going the wrong way -- it should also be going out during the turn"
- **Read as:**
  - Her hand's movements stand: the hand-off, the 45 degrees, the palm turning on his into the inverted hold, the exit.
  - During her turn her elbow should go out as her hand does: away from her body, to her right side, the side her hand turns toward. Today it goes inward.
  - Her elbow's place was chosen only to keep her wrist within reach (the elbow paths, the arm solve). From now on it also points out through the turn, within the wrist's limits.
- **Done by the agent:** decisions 194; the turn's elbow paths rebuilt with her elbow out, the main couple first, then shown to the human.

## 67. 2026-12-08 — Her hand turns further on his palm so her elbow can stay out

- **Shown before:** the rig's QH7y. Her elbow-out turn paths at 60 and 84 (decisions 194, option (a)): a view from in front of her at 50 degrees to her right through 60's turn, plus side views of 60 and 84. Her elbow goes out early in the turn but still crosses her body mid-turn (counts 3.9-4.8) and in the inverted hold, because her wrist's palms' limits bind with the hand angles approved in human interventions 64/65.
- **Asked:** how to get her elbow out for the whole turn: (b) turn her hand further on his palm (20-60 degrees in those stretches; the inverted hold at about 175 instead of 135), (c) let her wrist bend past its limits, or (a) keep it as is.
- **Answer:** "Turn her hand further (Recommended)".
- **Done by the agent:** decisions 195; her hand on his palm is re-pathed with her elbow out (main couple first), measured for contact, then shown to the human.

## 68. 2026-12-08 — Maybe her hand turns counterclockwise after all, so her elbow can be out

- **Shown before:** the rig's QH7yB2 and QH7yC2, the tuck at 60 and 84 two ways, each with a view from in front of her at 60 and side views of 60 and 84, half speed (renders/m5/hold_stage3q/animatic_QH7yB2/, animatic_QH7yC2/).
  - B2: her hand turns further clockwise on his palm (human interventions 67).
  - C2: her hand turns back counterclockwise early, then on to the same inverted hold.
  - In both, his hand rises about 15 cm in the hold.
- **Asked:** which reads right (B2, C2, or neither).
- **Answer** (verbatim): "Hm maybe the follow's is supposed to be counterclockwise after all so that the elbow can be out..."
- **Read as:** tentative. Her hand's turn on his palm may belong counterclockwise as she sees it (her fingers tilting to her left), not clockwise as chosen in human interventions 64, so that her elbow can stay out. Human interventions 64's direction is in question, not yet withdrawn.
- **Done by the agent** (decisions 197):
  1. a probe of a counterclockwise hand turn through the whole tuck, the entry included, for her elbow out within her wrist's limits and contact;
  2. a still of the counterclockwise entry, so the human can confirm it's the direction they mean;
  3. if it holds, a playable version beside C2.

## 69. 2026-12-08 — Check viable shoulder and elbow movement for injury; her body's turn must follow his push and her arm

- **Shown before:** the rig's QH7yD5 (D, her hand turned counterclockwise the whole way; renders/m5/hold_stage3q/animatic_QH7yD5/) beside QH7yC3 (C2 at its correct speed; animatic_QH7yC3/), front view of 60 and side views of 60 and 84, half speed.
- **Told:** the C2 clips sent earlier (QH7yC2) played its hold-on turn about 2.5 times too fast.
- **Asked:** which to finish and carry to the class (D, C2, or neither).
- **Answer** (verbatim): "Add checks around viable shoulder and elbow movements so the attempts can measure when things would actually result in injury. In all of these the rotation of the follow's body doesn't seem to be following the lead's push or the arm movements"
- **Then asked:** which mismatches in her body's turn (pick all). The options were:
  - it starts on its own;
  - it's not led by her arm;
  - its speed doesn't match the push;
  - it has the wrong pivot.
- **Answer:** all four: "Starts on its own, Not led by her arm, Speed doesn't match, Wrong pivot".
- **Read as:**
  1. **A per-frame check of her (and his) shoulder, elbow and forearm** against what a body can do, with the wrist's existing limits. Every attempt is measured against it, and a frame that would injure fails.
  2. **Her body's turn in the tuck is re-made as a response to him:**
     - it starts from his push (his step on 4), not before;
     - it's led by her arm: her body follows where her hand and arm are sent;
     - its speed comes from the push: picking up as he pushes, carried by momentum after, settling into the anchor;
     - she pivots on her own axis under the joined hands.
  3. The choice between D and C2 waits until her body's turn is right, since the hand paths depend on it.
- **Done by the agent:** decisions 198.

## 70. 2026-12-08 — Go: re-animate her tuck turn driven by his push, 60 then 84

- **Shown before:** the rig's stage 3u model at 60, two plots (renders/m5/hold_stage3u/model_QH7yD5_60_timeline.png, model_QH7yD5_60_topdown.png).
  - Her turn as the dance has it: keyed by time, peaking after his step, stopping abruptly, drifting 50 cm with a change of pivot foot.
  - Her turn driven by his push: it starts with his step's push, peaks with it, carries on momentum to rest at 5.85, and she pivots on her left ball under the joined hands, then steps back into the anchor.
- **Asked:** go ahead with re-animating the main couple this way (about 5-7 hours of machine time at 60, then 3-4 at 84, then the hands re-fitted with the joint checks)?
- **Answer:** "Go: 60 then 84 (Recommended)".
- **Done by the agent:** decisions 199. The rig re-animates the main couple's tuck turn at 60, then 84; the hold agent re-fits the hands with the joint checks.

## 71. 2026-12-09 — The elbow-in trade-off: make a render for the final call

- **Shown before:** renders/m5/grip2/round24/elbow_conflict_QH8a6.png. Her right arm from in front, in the re-animated tuck at 60 (QH8a6), at counts 4.5, 4.75 and 5.0: the safe path (no injury, elbow 5-12 cm in through 4.35-5.3) beside the elbow forced out (her forearm 111-176 deg, wrist deviation 55-70 deg; injury).
- **Asked:** take the safe path?
- **Answer** (verbatim): "It's hard to visualize from this -- it sounds reasonable on the surface, but make a render for me to make a final call"
- **Done by the agent:** the rig renders the re-animated tuck at 60 with D's hand on the safe path (QH8b: front view, side view, and a wide shot of her turn), and the forced-out arm's front view beside it (QH8bOut), for the human's call.

## 72. 2026-12-09 — Her hand rotates gradually counterclockwise against his through her turn, into the inverted hold

- **Shown before** (renders/m5/hold_stage3v/), the re-animated tuck at 60, half speed:
  - QH8b, the safe arm: her elbow in across her face at 4.35-5.3;
  - QH8bOut, her elbow forced out, with injury frames;
  - a wide shot of the push-driven turn;
  - a side view through the exit.
- **Asked:** which arm, and how the push-driven turn reads.
- **Answer** (verbatim): "Ah I see it now -- it looks like you're not including the ability for the follow's hand to rotate relative to the lead's during the move in the search space, which is how they end up in the inverted hold at the end. It should rotate gradually counterclockwise during the follow's turn"
- **Read as:** her hand's angle on his palm turns gradually and continuously counterclockwise (as she sees it, human interventions 68) through her whole turn, from the entry to the inverted hold. That is how the hold comes about.
  - The search had held her hand near -45 through the turn and then unwound it clockwise to about +150.
  - Its contact table had no seats about his palm past -180, so the counterclockwise way round to the same hold (-210 is +150's orientation) wasn't open to it.
  - Neither arm in these renders is taken. The wide shot's turn wasn't commented on.
- **Done by the agent:** decisions 200.

## 73. 2026-12-09 — Overhead, her hand swivels on his

- **Context** (production log 177, the hold's round 25 so far):
  - With her palm on his and his palm facing forward, her hand's rotation against his (counterclockwise, human interventions 72) is about a horizontal axis, while her body spins about a vertical one under the raised hands.
  - So the spin's twist builds up in her arm. At the end of her turn (about counts 5.6-6.2), her forearm is past its range at every angle the search can reach, with her finger shape as a state, and within 4 frames with his hand turned up to 45 degrees.
- **Asked:** where should that twist go?
  - her hand swivels on his;
  - his hand turns with her (his palm tilting up to about 45 degrees);
  - her arm and shoulder (her body arriving differently).
- **Answer:** "Her hand swivels on his".
- **Read as:**
  - Overhead, through her spin, her hand turns around his upright fingers about the vertical. His fingers are the pin, and hers wrap or cup them.
  - It then settles palm to palm in the inverted hold.
  - His palm stays facing forward with his fingers up (human interventions 60). The rotation against his stays counterclockwise as she sees it where the palms are together (human interventions 72).
- **Done by the agent:** decisions 201.

## 74. 2026-12-09 — The direction is right, but her arm turns ahead of her body: constrain the shoulder and keep the hands connected, and let the hold fall out

- **Shown before** (renders/m5/hold_stage3w/animatic_QH8c3/, the tuck at 60 with D26b, half speed, cut to 1235-1320, counts 2.8-7.0):
  - close-ups from behind the back of her hand and from his side behind his hand;
  - the side view, the wide shot, and the front-right view in QH8b's framing.
  - Joints and contact passed over the cut. Named faults: the hand-off and exit cut out (injury frames), her elbow's 9.01 cm step at 1264-1265, and the front-right framing.
- **Asked:**
  1. Is the turn into the inverted hold right? Her hand turns about 120 degrees, clockwise seen from behind the back of her hand, over counts 5.1-6.4. That's against the counterclockwise of human interventions 72, because every counterclockwise route takes her wrist past the injury line.
  2. Is the small swivel (about 15-30 degrees) enough?
  3. Is her elbow coming in across her front over 4.35-5.3 acceptable?
- **Answers** (verbatim):
  1. "The direction seems correct but the whole arm is rotating way ahead of the follow's body. See about adding constraints on how a shoulder can realistically move, one on the hands being connected in some form, and then the actual hold itself can fall out of the solution"
  2. "see previous comment"
  3. "Not acceptable"
- **Read as:**
  - Her hand's direction into the inverted hold in these clips is right.
  - The fault is her whole arm rotating well ahead of her body's turn.
  - Rather than prescribing the hold's path (the counterclockwise turn, the swivel, the seat table), solve her arm and hand together, under:
    - constraints on how a real shoulder moves;
    - a constraint that the hands stay connected in some form.
  - The hold, the hands' relation through the turn and the swivel's size, are then outputs of the solve.
  - Her elbow coming in across her front isn't acceptable.
- **Done by the agent:** decisions 202.

## 75. 2026-12-09 — Her arm now turns with her body; a correct tuck ends with the lead's hand inverted, the cup facing down, her hand still in it from the other end

- **Shown before** (renders/m5/hold_stage3x/animatic_QH8d/, the tuck at 60 with the hold's round 27 (D27), half speed, cut to 1235-1320, counts 2.9-7.15), plus round 27's chart of her arm against her body (D27 against QH8c3):
  - side075, wide3m, herback ("behind the back of her hand"), hisside ("from his side, behind his hand") and front_right50.
  - Joints and contact passed over the cut: no injury frames, every frame touching, never sandwiched, his index never over, deepest 2.93 mm.
  - Named faults:
    - the hand-off and exit cut out (injury frames there; her elbow arrives 20 cm off, and the ease after 7.15 is violent);
    - her skin through her shirt at her right shoulder;
    - the herback and front_right50 framing;
    - the hold that fell out (her palm across his upright fingertips) isn't the previous clips' palm-to-palm inverted hold.
- **Asked** (production log 184):
  1. Does her arm now turn with her body instead of running ahead of it?
  2. Which hold should the tuck end in: this one (her palm across his fingertips), the previous clips' palm-to-palm inverted hold, or something else?
- **Answers:**
  1. "Yes, fixed" (the option: her arm moves with her body now; keep this shoulder model for the entry, the exit, beat 84 and the class tucks).
  2. Verbatim: "A correctly executed tuck results in the lead's hand inverted: the cup is facing down. This happens entirely due to keeping the hands connected during the move, where the follow's hand rotates relative to the lead's (axis of rotation is slightly above the palm). At the end of the move, the follow's hand is still in the cup (albeit the other end, as if it were a two-sided cup). Exiting this hold can be done by rotating the hand during an underarm pass, temporarily letting go of that hand during a sugar push, a free spin, letting go after the J to initiate a whip (the connection point is the lead's hand on the follow's back from then on)"
- **Then asked:**
  1. Which way does the pivot axis point?
  2. What does his inverted hand look like at the end?
- **Answers:**
  1. "Out of his palm". The option as offered: the axis sticks straight out of his palm, just above its surface; her fingers swivel flat in his cup like a compass needle, about 180 degrees, so they come out the cup's other end.
  2. Verbatim: "lead's palm faces away from the follow. fingers point away from both partners. thumb is facing down. yes, it's awkward and in practice is at the edge of what feels comfortable for the lead (and may be borderline on the current safety checks)"
- **Read as:**
  - The shoulder model of round 27 is confirmed, for her arm and from here on.
  - The tuck's end isn't left to the solve any more; it's prescribed:
    - his hand inverted (palm away from her, fingers pointing away from both partners, thumb down), the cup facing down;
    - her fingers still in his cup, at its other end.
  - It comes about only because the hands stay connected (her fingers in his cup throughout). Her hand pivots against his about his palm's normal, through a point just above his palm, by about 180 degrees. His hand turning over is the result.
  - That end is awkward for him and at the edge of his comfort. It may sit near the joint check's limits, and the human expects that: past the natural tier is fine, while the injury line still holds.
  - The ways out of the inverted hold:
    - rotating the hand during an underarm pass;
    - letting go of that hand briefly during a sugar push;
    - a free spin;
    - letting go after the J to start a whip, after which the connection is his hand on her back.
- **Done by the agent:** decisions 203.

## 76. 2026-12-09 — The hands become palm to palm mid-move, during the rotation

- **Context:** a note added after human interventions 75 and decisions 203. Decisions 203 had the cup as the connection throughout the tuck, with her fingers in his cup from the push to the end.
- **The human** (verbatim, unprompted): "the hands do become palm to palm mid-move during the rotation"
- **Read as:**
  - The connection changes through the tuck:
    - at the push, the cup (her fingers hooked loosely over his fingertips);
    - mid-move, during the pivot, palm to palm (her palm flat on his while it turns about his palm's normal; his fingers may open from the curl);
    - at the end, her fingers back in his cup at its other end, with his hand inverted and the cup facing down.
  - The hands stay connected throughout. The pivot is still about 180 degrees about his palm's normal.
  - When the palms meet and when the cup re-forms are the solve's output.
- **Done by the agent:**
  - decisions 203 amended (decisions 204);
  - passed to the hold agent before its round 28 checkpoint.

## 77. 2026-12-09 — Fingers to fingers mid-move, pivoting about the index and middle fingers' proximal phalanges

- **Context:** a refinement of human interventions 76, unprompted.
- **The human** (verbatim): "or rather, fingers-to-fingers? they're flat and rotating about the index/middle fingers' proximal"
- **Read as:**
  - Mid-move, during the pivot, the contact is fingers to fingers, not palm to palm: her fingers lie flat against his.
  - The pivot axis is normal to that flat contact (out of his hand, as human interventions 75 set). It runs through the proximal phalanges of the index and middle fingers, between the knuckles and the first finger joints, where the two hands' index and middle fingers overlap.
  - That's where human interventions 75's "slightly above the palm" sits: just past the palm, at the fingers' base.
  - "Proximal" is read as the proximal phalanges. If the human meant the joints, that's the knuckles or the first finger joints, a centimetre or two either way.
- **Done by the agent:**
  - decisions 205 (amends decisions 204);
  - passed to the hold agent before its round 28 checkpoint, with the pivot point to be marked on the mid-move still.

## 78. 2026-12-10 — The cup faces inwards at the end, not straight down; her thumb up; the end falls out of the solve

- **Shown before:** round 28's checkpoint stills (renders/m5/grip2/round28/checkpoint28.png). The hold agent built them before the long solve, from human interventions 75-77 (decisions 203-205). Five rows:
  - the start in his cup;
  - the middle, fingers to fingers, pivoting at the index and middle proximal phalanges;
  - the end as prescribed while the couple is close (5.75);
  - the end as prescribed at 7.15, where her arm can't reach it: shoulders 1.08 m apart, her shoulder's internal rotation 103 against the 70 limit;
  - the nearest end reachable at 7.15.
  The agent read her hand at the end as on his palm side, fingers parallel to his, palm toward herself, thumb down. It found every cup seat there sandwiched and 4.8-8.7 mm deep.
- **Asked:**
  1. Is that where her hand is at the end?
  2. If so, how should the tuck at 60 handle 7.15? The options: the couple closer at the end; the inversion done early, then eased; the nearest reachable end.
- **Answers** (verbatim):
  1. "hm maybe it's cup facing inwards rather than directly down then -- less awkward at the end, follows the same motions. the follow's thumb is up."
  2. "see previous, let it fall out of the solution with that change"
- **Read as:**
  - At the end, his cup faces inwards, toward the middle between the partners, rather than straight down. His hand turns over less than the full inversion of human interventions 75, which is less awkward.
  - The motions are the same:
    - the cup at the push;
    - fingers to fingers through the pivot, about the index and middle fingers' proximal phalanges;
    - her fingers back in his cup at its other end.
  - Her thumb is up at the end.
  - The exact end isn't prescribed. It falls out of the solve on the dance's own bodies and distances, with no body change.
- **Done by the agent:** decisions 206; round 28 resumed with it.

## 79. 2026-12-10 — The rest of her turn goes into the hands rising higher and her hand turning further in his

- **Shown before:** round 28's closest version so far, c4c (renders/m5/grip2/round28/keys28_c4c_1.png, counts 2.75-5.00, from her side, his side and above; a key sheet, not a clip). From about 3.5, his palm is up overhead with her hand flat on his, fingers to fingers, pivoting.
  - Her chest turns about 388 degrees clockwise from above.
  - c4c splits it about 184 to her arm, 71 to the pivot (in world yaw, 124 degrees of pivot about his palm's normal) and 134 to his hand (110 against his chest).
  - His forearm reaches the end of its turn at count 4.95 (supination 79 against 80). At 1277 he is past the injury line (supination 104), and at 1278 his elbow flips (23.7 cm in a frame).
  - No version in round 28 passes both arms (production log to come).
- **Asked:** "In a real tuck, where does the rest of her turn go?" (pick all that apply). The options:
  - the joined hands go higher, so his whole arm can turn, up to about 45 cm above the danced path (the agent had capped it at 30);
  - her arm circles more over her head;
  - her hand turns more in his, past where the cup's other end would be, or slides around his fingers more freely;
  - his arm goes to its edge, past the natural range but not into injury.
- **Answer:** "Hands go higher" and "Her hand turns more in his".
- **Read as:**
  - The joined hands rise well above her head through her turn, so his shoulder turns with her, not his forearm alone. Up to about 45 cm higher than danced.
  - Her hand pivots further in his loose cup than about 125 degrees, past the cup's other end if the solve needs it, or swivels more freely around his fingers.
  - Not chosen: her arm taking more of the turn, or his arm at the edge of its range. The solve doesn't buy its pass there.
- **Done by the agent:** decisions 207; round 28 resumed with it.

## 80. 2026-12-10 — The hands should feel natural through the turn, never tense, and only unusual at the end; every stretch of D29 reads wrong; keep trying for the cup

- **Shown before** (renders/m5/hold_stage3z/animatic_QH8e_D29/, production log 189): the rig's QH8e_D29, the tuck at 60 with D29.
  - The first hold with both arms solved and passing at every frame.
  - Half speed, cut to 1235-1320, in five views (side075, herback, hisside, wide3m, front_right50), plus the side view's still sheet.
  - Named faults:
    - the end is her fingertips on his upturned palm, not the cup, and her thumb isn't up;
    - a sandwich at one point pair at 1289;
    - mid-step sandwiches at 1279-1286, and his index over mid-step at 1241;
    - her hand turning 24 and 21 degrees a frame at 1237-1238;
    - his palm partly see-through;
    - QH8d's earlier counterclockwise late turn.
- **Asked:**
  1. Which stretches read wrong? The stretches offered:
     - the push (1235);
     - palm to palm, fingers up, overhead like a high five (1247-1262);
     - both hands tipping over together, her wrist bent (1265-1271);
     - her hand flat on his upturned palm (1280-1288);
     - her fingertips curled onto his upturned palm to the end (1290-1320).
  2. What should the end be?
- **Answers** (verbatim):
  1. "put a bias for more natural feeling hand positions during the turn -- it shouldn't ever feel tense, just unusual at the end". All four stretches were picked: "Overhead high five", "The tip-over", "Flat on his palm" and "The end".
  2. "Keep trying for the cup (Recommended)".
- **Read as:**
  - Through her turn, both partners' hands, wrists and arms stay in comfortable, relaxed positions:
    - well inside their natural ranges, not just short of injury;
    - no joint held near its limit;
    - no fast twists.
  - Only the end may be unusual: the inward-facing cup, which human interventions 75 already called the edge of what feels comfortable for the lead.
  - None of D29's stretches is kept: the overhead high five, the tip-over, the hand flat on his palm, and the fingertips curled at the end. The solve looks for a more relaxed path.
  - The end stays decisions 206's cup: his cup facing inwards, her thumb up, her fingers in his cup.
- **Done by the agent:** decisions 208; the hold's round 30.

## 81. 2026-12-10 — Through her spin, his hand is above hers and her hand turns with her body

- **Shown before:** round 30's most relaxed version, r30h40 (renders/m5/grip2/round28/keys28_r30h40_1.png, counts 2.75-5.00, from her side, his side and above; a key sheet, not a clip). Production log 192.
  - His arm stays inside its natural range at every frame. From 3.75 the hands are upright palm to palm, the overhead high five again.
  - Her arm can't be held: with his palm down or upright, her hand's turn in his (clockwise seen from behind her hand) runs against her spin. Her arm has to wind about 480 degrees, more than her body's 388, and crosses the injury line where her elbow flips over.
  - With his palm up (D29), the same direction carries her spin, but his arm is past its natural range.
- **Asked:** "In the tuck at beat 60, she spins about 388° clockwise (seen from above) under the raised hands, mostly over counts 3.75-5. Round 30 found that if her hand turns in his against that spin, her arm has to wind about 480° and can't stay relaxed. In a real tuck, during that spin, where is his hand and which way does her hand turn in it?" The options:
  - his hand above, hers turning with her: his palm down over her fingers like a halo; her hand clockwise seen from above, with her body (counterclockwise seen from behind her hand, as human interventions 72 first described it); settling clockwise into the inverted hold at the end; untested (the agent's recommendation);
  - his palm up, hers on top (D29's way), his arm past natural unless higher hands relieve it;
  - her hand swivelling round his upright fingers, the connection loosened overhead.
- **Answer:** "His above, hers turns with her (Recommended)".
- **Read as:**
  - Through her fast spin (about counts 3.75-5, 1248-1284 at 60), his hand is above hers, his palm facing down over her fingers.
  - Her hand turns in his the same way as her body, clockwise seen from above. Seen from behind her hand, that is counterclockwise: the library's θ increasing about his palm's normal.
  - The clockwise turn confirmed in human interventions 74 still holds for the settle into the inverted hold at the end, where his palm faced forward.
  - Not chosen: his palm up under her hand (D29's way), and her hand swivelling round his fingers.
  - Everything in decisions 208 stands: both arms relaxed through the turn, unusual only at the end, the cup as the end's target.
- **Done by the agent:** decisions 209; round 31's halo run (D1) becomes the main line.

## 82. 2026-12-10 — Her arm may rise past its natural elevation during the spin; the hands stay at or above the danced path

- **Context** (the hold's round 31, D1, the halo of human interventions 81, run under decisions 208):
  - With his hand above and hers turning with her, every natural line can be held at every frame of her spin but one: her shoulder's elevation, with the hands at or above the danced path (the -5 cm floor, the agent's reading of human interventions 79's "higher").
  - Her least elevation over the natural 144: +22.8 at 1262, +19.0 at 1264, +12.0 at 1266, +3.7 to +6.6 at 1268-1276, +0.5 at 1278. In the ease out of the push (1236-1242) it is +1 to +5.
  - Without the floor her arm stays inside, but the hands have to drop 10 cm below the danced path at 1262-1274 and 20 cm at 1276. That leaves the joined hands 8.8-28 cm over her ears, against the danced 28.8-38.1.
- **Asked:** "With the halo (his hand above, hers turning with her), her spin can be held with both arms relaxed except for one joint: her shoulder has to raise her arm higher than its natural range, i.e. her arm closer to straight up overhead. That's up to about 23° past natural at counts 4.0-4.3 (1262-1266), under 7° from about 4.4 on, and 1-6° during the ease out of the push at 3.0-3.4. Nothing reaches the injury line. The only other way is to drop the joined hands below the danced path through the spin, which goes against your earlier 'hands go higher' and leaves less room over her head. Which should the solve do?" The options:
  - her arm higher (the agent's recommendation): past natural elevation during the spin and the ease, costed so it stays as low as the solve can manage, injury hard, the hands at or above the danced path;
  - hands lower instead: her arm inside natural, the hands dropping below the danced path through the spin.
- **Answer:** "Her arm higher (Recommended)".
- **Read as:**
  - Through her spin and the ease out of the push, her shoulder's elevation may go past the natural 144. It is costed heavily so that it stays as low as the solve can manage, it is reported, and the injury line holds.
  - Every other natural line stays hard through the turn, for both arms.
  - The joined hands stay at or above the danced path, with the -5 cm tolerance.
  - Not chosen: lowering the hands.
- **Done by the agent:** decisions 210.

## 83. 2026-12-11 — Re-time the bodies: her spin earlier and gentler, his upper body turning more with her

- **Shown before:** round 31's halo, h19n (renders/m5/grip2/round28/keys28_h19n_1.png, counts 2.75-5.00; a key sheet, not a clip). Production log 193.
  - Her hand turning in his carries her spin (-186 in the world), and his arm stays inside its natural range at every frame.
  - Her arm crosses the injury line at 3.2-3.35, where her hand starts turning in his before her body turns. It crosses again at 4.95-5.35, where her hand settles back while she is still spinning.
  - Her thumb ends down, and by eye the end is his hand flat over hers.
- **Asked:** "Rounds 28-31 all hit the same wall in the tuck at beat 60. As danced, her body barely turns until count 3.75, then spins 15-17° a frame, and his chest turns only ~24° in total. So the hands' turn can't keep time with her body and keep both arms relaxed. With the halo, her arm crosses the injury line where her hand starts turning in his before she turns (3.2-3.35), and where it settles back while she's still spinning (4.95-5.35). How should I go on?" The options:
  - re-time the bodies (the agent's recommendation): her spin starts a few frames earlier and peaks gentler (about 10-12° a frame), with the same total, end and music timing; his upper body turns a bit more with her; the feet and the distance between them as danced; then the halo re-solved;
  - show the halo as a clip with its faults named;
  - park the tuck and use the best version so far as a placeholder.
- **Answer:** "Re-time the bodies (Recommended)".
- **Read as:**
  - The hold's rules stay. The bodies change:
    - her chest's turn starts earlier and peaks gentler, with the same total turn, the same end and the same music timing;
    - his upper body turns more with her.
  - The feet and the distance between the partners stay as danced.
  - The halo (human interventions 81) and her arm higher (human interventions 82) carry over.
- **Done by the agent:** decisions 211; the rig re-times the bodies, then the hold re-solves the halo.

## 84. 2026-12-11 — His arm takes more through the spin; the end is a cup facing in with her thumb up, past the cup's other end

- **Shown before:**
  - the re-timed bodies (renders/m5/hold_stage4b/retime4b_wide/retime4b_wide_sheet_1245_1285.png; production log 194);
  - round 31's halo (keys28_h19n_1.png; production log 193).
  - Round 32's diagnostic sheets were not sent: they have injury frames. Production log 195.
- **Asked, first question:** "Round 32 (the tuck at beat 60) has no passing hold. Even on the re-timed bodies (T1, her spin earlier and gentler), her arm crosses the injury line at 3 moments: as the hands start turning at the spin's start, as her hand settles back near its end, and briefly as the push's cup eases out. Loosening the speed limits doesn't fix it. His arm stays inside its natural range at every frame, so hers takes all the strain. Round 31 found his natural range forces the hands to turn before her body does. How should her arm get through?" The options:
  - **his arm takes more** (the agent's recommendation): his natural range a cost rather than a wall through the spin, as her shoulder's elevation since human interventions 82; injury a wall for both;
  - **her hand slides in his:** the cup loosens for a few frames at the spin's start and in the settle;
  - **park the main tuck:** keep D29's hold with its faults named and move on.
- **Answer:** "His arm takes more (Recommended)".
- **Asked, second question:** "The tuck's end: you asked for the end at the cup's other end (HI 75), and for his cup facing in with her thumb up (HI 78). On these bodies both can't hold with both arms natural. At the cup's other end her thumb points down. Cups 50-90° further round meet HI 78 at every end frame. That would mean her hand settles a little further in his after her spin stops. Which end?" The options:
  - **cup in, thumb up** (the agent's recommendation): her hand settles 50-90° past the cup's other end, in the settle's clockwise direction (human interventions 81);
  - **the cup's other end:** her thumb stays down, named as a fault.
- **Answer:** "Cup in, thumb up (Recommended)".
- **Read as:**
  - Through her turn, his arm's natural lines are heavy costs, not hard limits. He stays natural wherever the solve can keep him there, and every frame past natural is reported. Injury stays hard for both arms.
  - The end's target is human interventions 78's: his cup facing in and her thumb up, with both arms natural. The cup may sit past its other end, and the settle may run on after her spin stops.
  - Everything else carries over:
    - the halo (human interventions 81);
    - her arm higher (human interventions 82);
    - the re-timed bodies (human interventions 83);
    - the hold's speed limits as D29's.
- **Done by the agent:** decisions 212; the hold's round 33.

## 85. 2026-12-11 — The hands rotate in opposite directions, seen from above: hers clockwise with her spin, his counterclockwise, which turns his hand over into the inverted hold

- **Shown before:**
  - round 33's end still (renders/m5/grip2/round28/end28_h33D0t25f60.png): his cup facing in, her thumb up, both arms natural. Sent as a still from a diagnostic.
  - Production log 196.
- **Asked:** "Six rounds (28-33) on the tuck at beat 60 haven't produced a hold that passes your rules through the spin. Round 33 reached your end (the still I just sent), but her arm still crosses the injury line at the push's ease, at the spin's start, late in the spin and at its end. The spin still reads as an overhead high five and palm on palm. With this end, her arm has to take about 245° of her 388° turn. D29, the only hold without injury, had her arm at 168°. How should I go on?" The options:
  - park the tucks (the agent's recommendation);
  - one more try with a looser hold, then park;
  - his hand turning more with her.
- **Answer** (verbatim, in place of an option): "how are the hands rotating? it's a bit hard for me to tell right now from what you gave me, but in practice they do rotate in opposite directions, which is how they end up in the inverted hold"
- **The agent's reply,** from round 33's notes28 (h33D0t25f60), seen from above, cumulative degrees from the push, clockwise (her spin's direction) positive:
  - at count 5.0: her body 320, her hand 374, his hand 143;
  - at the end (7.15): 388, 145 and -2.
  - So both hands turn clockwise with her, then both unwind counterclockwise over 5.0-6.5.
  - Her hand runs ahead of her body at the start: 125 at 3.75, when her body is at 5.
  - His hand ends where it started (palm toward her, fingers up), not turned over.
  - D29 is the same: both hands clockwise, hers 220 and his 119 at the end.
  - The agent's own slip: the end criteria in decisions 212 checked only that his cup faces in and her thumb is up, not that his hand had turned over (human interventions 75 and 78).
- **Then asked:** "You said in practice they rotate in opposite directions. Seen from where? (Two hands face to face can turn the same way from above and still look opposite when each is watched from behind its own back.)" The options:
  - **opposite from above:** her hand clockwise with her spin, his counterclockwise; they slide past each other by the sum, and his hand turning against hers is what turns it over into the inverted hold;
  - **opposite from each back:** both clockwise from above as now, and the fault lies elsewhere.
- **Answer:** "Opposite from above".
- **Read as:**
  - Seen from above, through her turn:
    - her hand turns clockwise with her body and doesn't turn back;
    - his hand turns counterclockwise and doesn't turn back.
  - The hands slide past each other by the sum of their turns. Her hand turns in his more than the about 180 degrees of human interventions 75.
  - His hand turning against hers is what turns it over. At the end it is turned over into the inverted hold: palm away from her, softened by human interventions 78 so the cup faces inwards, with her thumb up and her fingers in his cup's other end.
  - Every solve so far turned both hands the same way, so this changes the model, not a setting.
- **Done by the agent:** decisions 213; the hold's round 34.

## 86. 2026-12-11 — He reaches in over her spin, so his hand can be over her head

- **Shown before:** round 34's diagnostic sheet (renders/m5/grip2/round28/keys34_d34diag.png; outside the hold's rules, not a candidate). Each still is labelled with the turns seen from above and the hands' distance from her spin axis, with the target end (his hand turned over) at the bottom. Production log 197.
- **Asked:** "Round 34 tried your opposite rotation (hers clockwise with her spin, his counterclockwise), and no route fits even with every speed limit loosened. The main blocker is spacing: from about count 4.5 she spins too far from him for his hand to be over her head. A point above her spin axis is 70-73 cm from his shoulder; his arm and hand reach about 68-70. So the joined hands sit 15-30 cm off her axis toward him, and her arm has to swing round under them instead of turning with her. With the hands over her head, her arm can turn with her. (The push's ease turning her hand the wrong way is my library's fault, and fixable on my side.) How should I go on?" The options:
  - **park the tucks** (the agent's recommendation);
  - **she spins closer to him:** about 10-15 cm closer through counts 4-5.5;
  - **he reaches in:** his upper body leans or steps toward her through counts 4-5.5, with his feet as danced or a small step.
- **Answer:** "He reaches in".
- **Read as:**
  - Her spin, her feet and her path stay as danced.
  - Through counts 4-5.5 (about 1257-1287), his upper body comes toward her so his hand can be over her head (over her spin axis): a lean from the hips and spine, or that plus a small step of his feet.
  - It eases in and out around that window.
  - Everything else carries over:
    - the hands turning opposite ways, seen from above;
    - the turned-over end;
    - his natural lines soft through the turn;
    - her elevation soft;
    - the floor;
    - D29's speed caps.
- **Done by the agent:** decisions 214; the rig's stage 4c (his reach) and the hold's round 35.

## 87. 2026-12-11 — The tucks parked

- **Shown before:** nothing new; round 35's results in words (production logs 199-200).
- **Asked** (verbatim): "Round 35 (his reach-in) has no passing hold. The hands now start turning your way, his counterclockwise first. But at count 3.65, just as her spin starts and before his reach begins, nothing can carry on on any body, even with every speed limit loosened. The one way past lets her forearm snap about 112° in a single step while her hand stays in the cup, and that blocks again at 4.45. The end with his hand turned over does solve when he keeps leaning in through it. Eight rounds in, the solver's model (her hand stepping between fixed seats on his) is what can't start the turn under your rules. How should I go on?"
  - **Park the tucks (Recommended):** "The animatic keeps D29's hold at beat 60 (the one you saw) with its faults named; beat 84 and the class tucks keep the hands as played. I go on with the rest of M5 and come back later with what rounds 33-35 found: your opposite rotation, his reach, and the end solved with his lean held on."
  - **A different hold model:** "Rebuild the hold so her hand turns freely in his loosely closed fingers through the spin, contact kept but no fixed seats, with the cup only at the push and the end. The rest carries over: your directions, his reach, the end with his lean held on. About half a day to build; untested."
- **Answer** (chosen option, verbatim): "Park the tucks (Recommended)".
- **Read as:**
  - The hold rounds stop. Nothing from rounds 28-35 is played except D29 at beat 60, which the human has seen (production log 189), with its faults named wherever it is shown:
    - the four stretches human interventions 80 rejected (the overhead high five, the tip-over, her hand flat on his palm, the end claw);
    - its past-natural frames;
    - the sandwich at 1289.
  - Beat 84 and the class tucks keep the rig's hands as played.
  - The rest of M5 goes on (decisions 68, 148, 154): rig round 42 past the tuck gate, then the class, D, the clones and the crowd solved, installed and re-rendered once.
- **Done by the agent:** decisions 215.

## 88. 2026-12-11 — Her hand turns in his loosely closed fingers, rig-wide

- **Shown before:** nothing new; the rig's install gate in words (production log 201).
- **Asked** (verbatim): "Before installing round 42, the rig ran the full arm-safety check on every couple. The problem isn't just the tuck. In nearly every joined turn and hand-off, and in the dance already in the animatic you've seen, a forearm winds past what a real arm can do (I confirmed samples myself). Her hand stays fixed in his while she turns, which is the same bind as the tuck. Some still poses are off too: every lead's left forearm in the prelude is twisted about 130° palm-up. The rig's fix is the model we skipped for the tuck: wherever she turns under joined hands, her hand turns in his loosely closed fingers. It keeps the cup, nobody grabs, and nothing goes over or sandwiched. Beat 60 keeps D29. How do you want to go on?"
  - **Loose fingers, rig-wide (Recommended):** "Build it once for every couple. First clips in about 1-2 days (beat 84, a class turn, the whip, a hand-off). Then the remaining fixes, one solve, one install and the re-render: about 5-7 working days in all, with clips at each stop. The current animatic stays viewable for judging the cut meanwhile."
  - **Install now, fix later:** "Install round 42 as it stands, with the over-twisted arms named as faults, and re-render the animatic in about 2 days. The arm fixes come before the final picture. This waives the rule that an injury blocks installing."
  - **Judge the cut first:** "You approve the cut (cameras, counts, timing) on the animatic you've already seen. Round 42's fixes, install and re-render then run before the final picture."
- **Answer** (chosen option, verbatim): "Loose fingers, rig-wide (Recommended)".
- **Read as:**
  - Wherever her joined arm would pass the injury line as she turns, her hand turns in his loosely closed fingers, about her palm's normal. It is built once in the rig, for every joined pair.
  - The contact rules hold: the cup, seated, nobody grabs, never over, never sandwiched.
  - Beat 60 keeps D29.
  - The injury line still blocks installing.
  - Then the plan of production log 201: the remaining fixes, the crowd's tables, the freeze, one solve and gate, one install and the re-render, with clips to the human at each stop.
- **Done by the agent:** decisions 216; the rig's stage 6.

## 89. 2026-12-11 — Delete the superseded frame images and the archiving test's copy to free disk

- **Asked by the human:** "Like before, is there anything superseded and regenerable that can be deleted safely"
- **Offered by the agent** (disk at 98%, 29 GB free), as an exception to "nothing is deleted" like human interventions 63. Each option kept its videos, sheets, stills, logs and configs:
  - "Hold-clip frames (15.0 GB)": the frame images behind the tuck and hold clips rendered since 2026-12-05 (14,801 files in renders/m5/hold_stage3p-4c), each beside its video;
  - "Old animatic frames (6.6 GB)": the frames and frames_edit of animatic shots replaced by newer renders, in archive/m5_animatic_superseded (12,260 files), each old shot's video kept;
  - "Archive test copy (2.6 GB)": scratch/m5_archtest/root, the throwaway copy of production log 127's archiving proof; prove.py and its results kept.
- **Not offered** (they are read by the installed configs or the rig's current work, so they wait for round 42's freeze): the old rig rounds' data (config/crowd_rig.json, clone_rig.json and box_rig.json read from them), the hold agent's grip2 folders, and round 42's superseded bakes.
- **Answer** (chosen options, verbatim): "Hold-clip frames (15.0 GB),Old animatic frames (6.6 GB),Archive test copy (2.6 GB)".
- **Done by the agent:** production log 202.

## 90. 2026-12-11 — Her hand turns about its own length in his loose fingers, like a pencil

- **Shown before:** nothing new; the rig's stage 6 diagnostic in words. At beat 84 a turn about her palm's normal clears none of the failing frames. A turn about her hand's own length clears them at +45 to +165 degrees.
- **Asked** (verbatim): "The rig found why the loose-finger fix doesn't work as built. With her palm on his, turning her hand in the plane of the palms only tilts her fingers sideways; it can't untwist her forearm. Only turning her hand about its own length does that, like a pencil turning in a loose fist. Her palm comes off his: palm to palm, then edge, then the back of her hand against his fingers, and round again, with his fingers loosely around hers. That would replace 'palm to palm' and the cup through the turns (beat 60 keeps D29). Is that how her hand moves in his through a tuck and turns?"
  - **Yes, like a pencil (Recommended):** "Where her forearm would over-twist, her hand turns about its own length inside his loosely closed fingers, his hand above hers like the halo you described. Elsewhere it stays palm to palm. Contact, nobody grabs, never over or sandwiched all hold. First clips of beat 84 and a class turn, with slowed close-ups of the hands, before anything else."
  - **No, keep palm to palm:** "The rig keeps palm to palm and tries to hold her arm inside the limit with her elbow's path and her body's turn instead. That's being tried on beat 84 now, but it likely can't undo a forearm wound 130-175° past the limit."
- **Answer** (chosen option, verbatim): "Yes, like a pencil (Recommended)".
- **Read as:**
  - Wherever her joined arm would pass the injury line as she turns, her hand turns about its own length inside his loosely closed fingers, his hand above hers (the halo of human interventions 81). Her palm leaves his and comes round: edge, then the back of her hand against his fingers.
  - Elsewhere the hold stays palm to palm, and the M/I tables stand.
  - Beat 60 keeps D29.
  - Kept:
    - contact;
    - nobody grabs;
    - never over;
    - never sandwiched.
  - "Palm to palm" and the cup through the turns give way to this where needed.
  - The first clips (beat 84, a class turn, slowed close-ups of the hands) go to the human before anything else.
- **Done by the agent:** decisions 217; the rig's stage 6.

## 91. 2026-12-12 — Her hand turns against his open hand; his fingers may rest on the back of her turned hand if they don't hold it

- **Shown before** (production log 203): beat 84 with A21, two close-ups at half speed from her side and his side:
  - `renders/m5/hold_stage6/A21_84_close_1696_1730_named.mp4`;
  - `renders/m5/hold_stage6/A21_84_close_1766_1800_named.mp4`.
  - Named faults: his hand is open like a high five, as on the parked base, and the hands part by up to 34 mm.
  - 171's clips were held, not shown (contact worse than the base's).
- **Asked, first question** (verbatim): "The rig can now turn her hand about its own length so her arm stays safe. At beat 84 that takes 51 over-twisted frames down to 6 shoulder frames the parked version already had, and her hand is never sandwiched or grabbed. But on these hand models his fingers can't close around her hand, or even around her fingers, without pressing into her, sandwiching her or closing on her. The rig tried about 25 ways in two time-boxed runs. In the clips just sent, her hand turns against his open, spread hand. How should her hand turn in his?"
  - **Open hand (Recommended):** "Keep what the clips show: her hand turns against his open hand, and every hold rule holds. The loosely closed fingers are given up where she turns. Next the rig closes the gaps between the hands, fixes the class turn's contact, and builds it for every couple, with clips at each stop."
  - **Keep at the closed hand:** "The rig takes on the five separate fixes it found: his arm reaching her, contact measured on the skin rather than the rigid parts, closing without a grab, the knock-on to other couples, and finger snaps. Several days, with no promise it works on these hand models."
- **Answer** (chosen option, verbatim): "Open hand (Recommended)".
- **Asked, second question** (verbatim): "In the first clip just sent (frames 1705-1713), while her hand is turned, his index rests on the back of her hand. It doesn't press, his fingers aren't closed on her, and nothing touches her palm side, so she could lift her hand out. Your rule from human interventions 55 is that his index never goes over her hand. Is this resting touch allowed?"
  - **Allowed if it doesn't hold (Recommended):** "His fingers may rest on the back of her turned hand only if they don't press, don't close, and nothing touches the other side of her hand. Frames where her palm is on his keep the strict rule."
  - **Not allowed:** "His index stays off the back of her hand everywhere. The rig re-plans those frames (her hand turns less there, or his index lifts away), which may cost some of the arm fix on them."
- **Answer** (chosen option, verbatim): "Allowed if it doesn't hold (Recommended)".
- **Read as:**
  - Where her joined arm would pass the injury line as she turns, her hand turns about its own length against his open hand (A21's design). The loosely closed fingers and the cup are given up there.
  - Elsewhere the hold stays palm to palm, and the M/I tables stand.
  - On turned frames (her palm isn't the side touching him), his fingers may rest on the back of her hand only if:
    - they press no deeper than 3 mm;
    - the mouth of his hand, less her finger's thickness, is at least 5 mm;
    - nothing of his touches her from the opposite side.
  - On palm-to-palm frames, human interventions 55-56 stand as they were.
  - Kept:
    - contact;
    - never sandwiched;
    - nobody grabs;
    - the injury line blocks installing;
    - beat 60's D29.
- **Done by the agent:** decisions 218; the rig's stage 6 goes on.

## 92. 2026-12-12 — Wait out chapter-one's render

- **Context:** the rig had stopped step 6 of stage 6 (part 14 of the draft section, not yet logged) at 19:50, because
  chapter-one began a long render at 19:42. The agent had set a wait of up to 6 hours for the machine to go quiet.
- **What** (verbatim): "yeah it's going to take a lot longer than that, the estimate was at 10 hours when it started.
  just keep waiting"
- **Done by the agent:** the wait was extended to 20 hours. The machine was quiet for 15 minutes at 08:04 on
  2026-12-13, and the rig resumed then.

## 93. 2026-12-13 — Pause once the rig's run ends; the human's other project needs the whole machine

- **What** (verbatim): "Pause work once that run is finished so I can push on a different project which will need the
  whole machine"
- **Done by the agent:**
  - The rig was told to end its step inside the same box, with no optional runs, to stop its runs at once if another
    project's render began, and to check that none of its Blenders or reads were left running.
  - It stopped at 09:31:02, when another project's headless Chrome started. Nothing of this project's was left
    running, and the agent checked this itself.
  - Nothing has run since: no re-check, no logging of the rig's step, no new step. It all waits on the human.

## 94. 2026-12-14 — Log GPU and UPS power on every heavy run, as Ration Your RAM and Twelve Months do

- **What** (verbatim): "Don't start yet, but for future renders and generation runs, log the GPU and UPS power the same
  way Ration and Twelve did"
- **Read as:** every heavy generation or render run logs the GPU (nvidia-smi) and the UPS (apcupsd on the VM host)
  every second, with energy and peaks per stage, as Twelve Months' `scripts/power_run.sh` does (built after Ration
  Your RAM). The rig is not to be resumed yet.
- **Done by the agent:** production log 206. The scripts are `scripts/ups_log.py`, `power_lib.sh`, `power_run.sh` and
  `power_summary.py`, and the rule is in CLAUDE.md. The rig's next brief will run its windows through `power_run.sh`.

## 95. 2026-12-17 — The machine is free; go on

- **What** (verbatim): "Machine is free, keep going"
- **Done by the agent:** checked the machine (no other project's render, GPU idle, 184 GB free) and resumed the rig at 09:25 to finish stage 6 step 6, with every round run through `scripts/power_run.sh` (human interventions 94). Production log 207.

## 96. 2026-12-17 — Pause the rig before step 10 starts; the human needs the machine back

- **What** (verbatim): "Pause it before it gets started so I can have the machine back"
- **Done by the agent:**
  - Stopped the rig at 17:47:55, minutes after sending it stage 6 step 10 (decisions 223). It had launched no run: no
    power log, no window, no bake. Its last message was about writing a trace script, `winT2.py`, which it hadn't
    yet saved.
  - The agent checked the machine itself at 17:48. Nothing of this project's was running: no Blender, no power or
    memory logger, no guard. The GPU was idle (271 MiB, 25.6 W).
  - Step 10 waits until the human gives the machine back. The brief stands as sent (production log 210, decisions
    223), and resuming means sending it again.

## 97. 2026-12-18 — The machine is free; go on

- **What** (verbatim): "Machine is free, keep going"
- **Done by the agent:**
  - Checked the machine at 12:00. No other project was rendering, no Blender was running, the GPU was idle (271
    MiB, 18.9 W), the load average was 0.09, and 173 GB were free.
  - Resumed the rig on stage 6 step 10 with the brief as sent (production log 210, decisions 223). Its time limits
    start from the resume, and every heavy run goes through `scripts/power_run.sh` (human interventions 94).

## 98. 2026-12-19 — Keep the roll, its faults named; wait for Twelve Months' render first

- **Shown before:** nothing new. Stage 6 step 11's results were given in words (production log 212, decisions 225). There were no clips, since nothing was clean.
- **Asked** (verbatim): "Stage 6's last try failed. I tried three new ways for her turned hand to sit in his open hand, and none sits cleanly. The best has her hand roll on its edge. It halves the run of record's hand faults, but it's still far behind the hold as played. On the test holds, her hand's edge sits between two of his fingers on about 1 turned frame in 7 (as played: 1 in 40). It presses 5-12 mm into his hand on about 1 in 8 (as played: 1 in 50). In return, her arms pass the injury line on about a third fewer frames. The other two thirds stay past the line with or without the turn, so the install is blocked either way until her arm paths in and out of the holds are fixed. Stage 6 was planned at 1-2 days and has taken 11 steps since Dec 11. How should I go on?"
  - **Keep the roll, faults named (Recommended):** "Her hand rolls on its edge as built. The finger-gap frames and the deeper presses become named faults, and you judge them by eye in clips before anything is installed. The brief puts injury first and lets merged hands stand. Next: the roll on all 17 windows, a fix for the few arm frames it adds, then clips. About a day."
  - **Turn only where it fits:** "Her hand turns only as far as it sits cleanly in his hand, frame by frame. Her hand contact stays as clean as the hold as played, and more of her arm stays past the line. Untested, about a day. The angles that fail (5-30 degrees) lie on the way to every larger turn, so it may keep little of the arm fix."
  - **Park the turn:** "As with the tucks: the holds stay as played, palm to palm with no turn. Her arm frames past the line wait for the arm-path work (the plan's step 2), and the roll is kept for later. The rest of M5 goes on."
- **Answer** (verbatim): "Keep the roll, faults named (option 1). Wait for Twelve Months to finish its render and go idle before you pick this back up."
- **Read as:**
  - **The roll (E27a) becomes stage 6's run of record,** in place of E25n. Where her hand turns, it rolls on the edge that stays on his fingers.
  - **On turned frames, the roll's contact faults are named, not blocking.** These are her hand's edge between two of his fingers (sandwiched, index over, new fails) and presses past 3 mm.
    - The human judges them by eye in clips before anything is installed.
    - No later change may add to them.
  - **Palm-to-palm frames keep the strict rules** (human interventions 55-56, 91), as does "nobody grabs".
  - **Next: the roll on all 17 windows, a fix for the arm frames it adds, then clips.**
    - The arm frames it adds are w follow0 Right 1068-1071 and a follow3 Right 1820.
    - The injury line still blocks the install, his arms stay the base's (decisions 222's exception aside), and beat 60 keeps D29.
  - **Nothing of this project's starts until Twelve Months' render has finished and the machine has gone idle.**
- **Done by the agent:** decisions 226. At 12:32 on 2026-12-19, Twelve Months' release rough cut was rendering (`rough_cut.py` and its ffmpeg, started at about 12:27), so the agent waits for it before briefing the rig.

## 99. 2026-12-20 — Pause before step 15 starts; the human needs the machine

- **What** (verbatim): "pause before you start step 15 to free the machine"
- **Done by the agent:**
  - The message came in just after the agent had sent the rig stage 6 step 15 (decisions 229) at 00:50. The agent stopped the rig at 00:51, before it had launched anything.
  - Checked at 00:51: nothing of this project's was running (no Blender, no power or memory logger, no guard), and nothing had been written since 00:50:40 under the rig's folder, `log/` or `renders/`. The GPU was idle (585 MiB, 44 W).
  - Step 15 waits until the human gives the machine back. Its brief stands as sent (`scratchpad/s6/brief_step15_sent.md`), and resuming means sending it again.

## 100. 2026-12-21 — The machine is free; drive for a full video the human can check, even if stuck

- **What** (verbatim): "Machine is free, keep going. Try to drive for something that can be rendered so that I can check from a full video, even if you get stuck."
- **Read as:**
  - **The aim is now a render of the whole video** that the human can judge by eye, rather than more close clips of windows.
  - **Getting stuck doesn't stop the render.** Faults found on the way are named and listed, and the render goes ahead on the best version that holds.
  - **It is a candidate for review, not an install.** Nothing is installed before the human has seen it (decisions 226-229 stand).
- **Done by the agent:**
  - Checked the machine at 11:44. No other project was rendering, no Blender was running, the GPU was idle (428 MiB, 20 W), the load average was 0.11, and 125 GB were free.
  - Decisions 230: the route to a candidate re-render of the animatic.

## 101. 2026-12-21 — After the candidate video: a newer model, and new strategies for a more natural look; the rig not started yet

- **Shown before:** the candidate video (production log 216) with its fault list, and the question whether the turn's open hands are the direction.
- **Note** (verbatim): "I switched you to a newer model. See if there's new strategies you'd like to try to resolve these and get this to look more natural (don't start the rig quite yet)"
- **Read as:** diagnose and propose. The rig agent stays stopped, with no Blender run, until the human says so. The question about the turn isn't answered.
- **Done by the agent:** production log 217 (reads of the saved solves only), and a proposal to the human.

## 102. 2026-12-21 — Wait for Ignore All to go idle, then try all of the suggestions

- **Shown before:** the proposal from production log 217. It took back the agent's claim that the turn caused the open hands in the closest shots, and offered five things to try:
  1. Fix the solver's carried-over memory, then check every full solve against its test solves.
  2. Move her elbow before turning her hand; the turn stays only where the elbow isn't enough.
  3. Bring the palms together in the on-camera tuck leads, hands kept upright (the hardest, with no proven fix).
  4. Check the couple in focus in each close shot for real finger and palm contact.
  5. Re-aim the close-ups at the new hand height, and relax stiff poses like her clawed hand in S2.5.
- **Asked:** whether to start the rig on a first round (the bug fix and the elbow, on chorus 1 and verse 1, with clips of S4.2, S2.7 and S2.8, nothing installed).
- **Answer** (verbatim): "Wait for ignore-all to go idle the same way as the others, then try all of your suggestions"
- **Read as:**
  - **Nothing of this project's starts until Ignore All is idle:** 15 minutes in a row with none of its workers and no other project's render, as for Twelve Months (human interventions 98).
  - **Yes to all five, not only the first round.** That includes the elbow before the turn, which takes the turn (human interventions 90, 91, 98) off most frames.
  - Nothing is installed before the human has seen the result.
- **Done by the agent:** at 23:35 Ignore All had a Codex run going, with Blender jobs in it. The wait started at about 23:37 (`scratchpad/s6/waitidle_ia.sh 900 72000`). Its Codex runs count as work, and so does its own `wait_idle.sh`, so it goes first if it is queued for the machine.

## 103. 2026-12-22 — This machine is busy; see whether `kepler` can carry on the work and bring it back here

- **What** (verbatim): "This machine is busy, but `kepler` is available -- check to see if it is capable of continuing the work and bringing it back here as it completes"
- **Before:** the wait for Ignore All (human interventions 102) had been stopped from outside the agent; it never reported the machine idle. Ignore All was still rendering here at 14:31.
- **Read as:**
  - Test `kepler` for step 16's work (decisions 232), and use it for the parts it can do, since human interventions 102 already said yes to those.
  - Results come back here as each part finishes.
  - This machine stays Ignore All's: only light copying here.
- **Limits the agent set for `kepler`:**
  - Everything goes in one new folder, `~/Projects/sugar-push`. Nothing else there is changed or installed, and its other projects aren't touched.
  - The private photo folders (`assets/reference/`, `assets/reference_hands/`, `scratch/m3_dance/ref/`) don't go there, nor does the git history.
- **Done by the agent:** tested, and `kepler` can do all of it (decisions 233). Step 16 starts there on 2026-12-22 at about 15:15.

## 104. 2026-12-22 — S2.7: their arms are intersecting

- **Shown before:** the first two before/after clips of step 16 (S4.2 and S2.7, the first candidate beside the second), sent as progress at about 17:25. The agent had called S2.7 good: palms meeting, no finger through a finger.
- **What** (verbatim): "S2.7: their arms are intersecting"
- **Found by the agent:** they are, and it missed it, having looked at the palms and not the forearms. His left forearm runs through her right one from about frame 1003, on into S2.8 to about 1048. The first candidate has it too; the palm change made it worse; the installed version doesn't have it.
- **Read as:** fix it in both shots, look for it in every other shot, and check arms against arms before any clip is sent.
- **Done by the agent:** S2.8's render held, the song-wide passes held, the whole song scanned (decisions 234).

## 105. 2026-12-23 — The second candidate is much better, potentially good enough before the generated look layer in most shots; look into the jitter in the hands around 2:10

- **Shown before:** the second candidate of the whole video (`renders/m5/candidate2_r42/m5_candidate2_whole_small.mp4`, sent at about 18:00) with the list of what's still wrong, and two questions: S3.2's spin or their hold back, and whether to put this version's dance shots into the current video.
- **What** (verbatim): "It's much better - potentially good enough before the generated look layer in most of them, but look into the jitter in the hands around 2:10"
- **Read as:** find what jitters in S6.8a (2:08-2:11), fix it, and look for the same fault in the other shots. The two questions aren't answered: "potentially good enough" isn't a yes to installing, so nothing is installed.

## 106. 2026-12-24 — The third candidate: keep S3.2's spin, put its dance shots into the current video; near the end, where the hands should merge, they are far too far apart

- **Shown before:** the third candidate of the whole video (`renders/m5/candidate2_r42/m5_candidate3_whole_small.mp4`, sent at about 04:50) with the list of what's still wrong, and three questions: do the hands look right now; S3.2's spin or the earlier hold back; replace the current video's dance shots with this version's?
- **What** (verbatim): "1. the only problems I see with the hands are towards the end, where the generator is supposed to try to merge them together -- they are extremely far apart (they were likely out of scope for the previous hand work) and may not merge the way that's intended
  2. the spin in this video is much better now; keep it
  3. yes the dance shots are much better"
- **Read as:**
  - The hands are accepted in the shots round 42 covered (S1.4 to S7.6). The end's hands need the same work, and a hold that can merge.
  - S3.2 keeps the installed spin. D29 (human interventions 87) is dropped.
  - Yes to installing the third candidate's dance shots and their poses.
- **Done by the agent:** decisions 238. Measured first: the human is right about the scope. Round 42 never touched the last two dance windows.

## 107. 2026-12-24 — The go for the ending: render its shots in full on kepler with the hands, merges and camera shown in stills

- **Shown before:** stills and drafts from production log 222: the new hold at 4:04, the merge in three strengths, S9.8 and S11.3 before and after, three of the final chorus's partners, three moments of the freeze and its camera drafts; the list of what gets rendered again and the time, 4 h 52 min on `kepler`. The question: start the render of the ending shots on `kepler`? The human first asked what was running then (only the script being written).
- **What** (verbatim): "yes you can go ahead"
- **Read as:** yes to rendering the 25 shot runs of production log 222 on `kepler`. Not a yes to installing them: the human sees a new full video first.
- **Done by the agent:** the queue started on `kepler` (`scratch/m3_dance/r42/s18/go18.sh run a`), into a new folder, `renders/m5/candidate4_r42`. The current video is untouched.

## 108. 2026-12-24 — The new ending goes in, with the other camera at 3:56

- **Shown before:** the fourth candidate of the whole video (`renders/m5/candidate4_r42/m5_candidate4_whole_small.mp4`, sent at about 21:17) with its small faults named ("Rotate." across his collar at 4:11, her head cut by the frame at about 4:07), and `s12_1_cameras.mp4`: S12.1 at 3:56 through camera A (the view the human had always seen, the one in the video) and camera B (decisions 143's, never rendered into a video before). The agent recommended B and asked: replace the current ending with this one, and camera A or B?
- **What** (verbatim): "Yes, replace the ending, and use camera B"
- **Read as:**
  - Yes to installing the 20 shots of production log 223, their poses, the merged skin and the freeze's camera.
  - S12.1 goes in through camera B. The clip's B is "candidate A" in decisions 143 and in `scratch/m5_s12_1_candidates/`.
  - "Rotate." is moved off him, as the agent said it would be once the shot was approved.
- **Done by the agent:** decisions 241.

## 109. 2026-12-24 — The generator test of the merged hands: after Ignore All goes idle

- **Shown before:** the current whole video with the new ending in it (production log 224), and the next step: whether the merge survives the generated look, on stills of S9.8 (3:04) and S12.2a (4:02), about eight pictures, about 15 minutes on this machine's graphics card. The question: can the test use this machine's graphics card now?
- **What** (verbatim): "Wait until Ignore All is idle, then do the test"
- **Read as:** yes to the test on this machine, but only once Ignore All is idle; stop if it starts again.
- **Done by the agent:** production log 225, decisions 242.

## 110. 2026-12-25 — Improve the hands in the render, S12.2a first, after the generated still

- **Shown before:** the generator test (production log 225): `merge_kept_or_lost.png` and one full generated frame, `S12.2a_mid65_s134.png` (4:02), with the question whether the cut is approved as the version to build the final look on.
- **What** (verbatim): "See about improving the hands in the render, first for this shot only. Use the generated shot as your reference"
- **Read as:**
  - "This shot" is S12.2a (4:02), the one full frame sent. "The generated shot" is that frame; the generator's freer stills of the same shot (`plain`) are looked at for creases only.
  - Better hands in Blender's own picture: outlines, skin, creases, the join. The pose, the camera and the light stay.
  - The cut isn't approved by this: the question is still open.
  - Nothing is installed before the human has seen it.
- **Done by the agent:** decisions 243, production log 226.

## 111. 2026-12-25 — Then the look test again, for this shot, once Ignore All is idle

- **Shown before:** nothing new; the human wrote while human interventions 110 was being worked on.
- **What** (verbatim): "once you're done, again wait for Ignore All, then do the look test again for this shot"
- **Read as:** when the new hands are rendered, wait until Ignore All is idle (the same wait as human interventions 109), then the same stills test on S12.2a with the new hands as input: the same prompt, seeds and holds, so the hands are the only difference. Stop if Ignore All starts again.
- **Done by the agent:** production log 227.

## 112. 2026-12-25 — Dancers sinking into the floor in the first dance floor shot; coats clipping into each other; flicker on the walls beside the stage

- **Shown before:** the current whole video (production log 224). The human wrote while human interventions 110 was being worked on.
- **What** (verbatim): "while/before the updated hands look test runs:
  * look into the very first shot of the dance floor, where it seems lots of dancers are sinking into the floor
  * look into the non-dancing geometry for collisions that could affect the generation layer: particularly, coats clipping into each other, and flicker (z-fighting?) on the walls next to the stage"
- **Read as:** find the cause of each by measuring, say how far each goes over the whole video, and fix what can be fixed. Fixed shots are shown before anything is installed.
- **Done by the agent:** production log 228, decisions 244 and 245.

## 113. 2026-12-25 — Yes to the new hands, the fixed hall and the coat changes: render the 22 shots, then a full video; meanwhile look for local video models that keep the hands photographic and joined

- **Shown before:** the new hands' clip (production log 226), the look test's stills (227), the clips of the opening floor, the wall and the two coat scenes (228), and the question: "Shall I render those 22 shots on `kepler` and send you a full video with the new hands, the fixed hall and the coat changes?"
- **What** (verbatim): "Much better. Yes, go ahead. While it's going, investigate other (potentially older) options for local video models that can keep more photorealism on the hands without separating them"
- **Read as:**
  - Yes to the 17 shots with the fixed hall and coats, and to the new hands in S12.3, S9.8 and S11.1-S11.3, on `kepler`; then a full candidate video. Nothing is installed before the human has seen it.
  - "Investigate" is research first: which open video models run on this machine's 24 or 32 GB cards, how they can be tied to the render (depth, edges, video-to-video, masks), what their licences allow, and which are worth a test on S12.2a. No big downloads and no use of this machine's GPU without a word first.
- **Done by the agent:** all 22 shots rendered on `kepler` and cut into a full video, which was sent (production log 230; the ending in it is the one of human interventions 119). The research is `docs/research/video_models_hands.md`; the tests are human interventions 114 and production log 229.

## 114. 2026-12-25 — Test the video models on the 4:02 shot once the human's own job here is done

- **Shown before:** the renders on `kepler` under way and the model research (`docs/research/video_models_hands.md`), with the question: "Shall I download 3DREAL-light and the Wan 2.2 file (about 14.5 GB in total, leaving about 42 GB free here) and test all three on the 4:02 shot once your job is finished?" Before that, while human interventions 113 was being worked on, the human wrote (verbatim): "(use kepler; I'm about to start another job here)".
- **What** (verbatim): "yes, queue it up"
- **Read as:** yes to those two downloads and to testing the three routes (3DREAL-light on LTX-2.3; Wan 2.2's low-noise model started from the render; one still carried through by the render's motion) on S12.2a, on this machine, but only after the human's job has run and the machine has then been idle for 15 minutes. Nothing else is downloaded without asking.
- **Done by the agent:** both models downloaded and the three routes run after the human's job had finished (production log 229). Wan 2.2 with the hands held kept the merge on two seeds; the takes were sent (`renders/m5/vidtest/clips/best.mp4`, `all.mp4`). The second seed of LTX at 0.725 is still to run.

## 115. 2026-12-25 — The carried still's joined hands are what the human was after: the fallback for the look, the other takes still to come

- **Shown before:** the first test of the third route (one generated still, `S12.2a_mid80_s135.png`, carried from frame 7300 to 7320 by the render's own surface points; `scratch/m5_review/r46_vid/carry.py`), described with its two limits.
- **What** (verbatim): "Oh that's *horrifying*. I still want to see the other takes, but that's exactly what I was going for and will be a great fallback."
- **Read as:** the look of these hands is right: one skin, natural enough to be believed, and unsettling. If neither 3DREAL-light nor Wan 2.2 does as well, this route is the one. The two video models' takes are still wanted. The guardrail stays: uncanny, never a wound.
- **Done by the agent:** the route is kept as the fallback; the other takes were sent the same day (production log 229). The carried skin on the final camera is still to be made.

## 116. 2026-12-25 — Mock up a slow push in on the joined hands at 4:02 to 4:07

- **Shown before:** how large the hands are in the real framing (about 22 % of the picture's width at 4:02, 5 % at the end), and the question: "Do you want me to mock up that push-in as a rough clip, or keep the framing as it is?" The human had asked (verbatim): "How close is it planned to actually be shown in the video".
- **What** (verbatim): "Yes mock up the push in"
- **Read as:** a rough clip first, beside the planned framing and with the song, made from the frames there are. No new camera, no render and no change to the plan until the human has seen it.
- **Done by the agent:** `renders/m5/pushin/side.mp4` and `wan.mp4`, with the song, sent (production log 229). The answer was human interventions 117.

## 117. 2026-12-25 — The dancers slow down instead of freezing; a cut to the wide shot afterwards

- **Shown before:** the push-in mock-up (`renders/m5/pushin/side.mp4`, `wan.mp4`), in which the push closes on "the hands" at 4:08.0 over the hard freeze of 4:04.8 and then pulls back, with the question: "Shall I render the push-in for real on `kepler` and use it in the full video?"
- **What** (verbatim): "Don't freeze-frame the video at that moment; instead have the dancers gradually reduce their motions. I still want the wide shot afterwards -- cut to it if there is time in the video."
- **Read as:**
  - Yes to the push in. The freeze of the brief (S12.3, "Freeze") goes: the dancers move less and less from 4:02 on and are nearly still at the end, never stopped like a paused video.
  - The wide shot stays, but reached by a cut instead of a pull-back. There is time: "the hands" ends at 4:08.0, the picture runs to 4:13.6, so the wide gets about five and a half seconds, "Rotate." (4:11.2) included.
  - A rough moving preview first, then the real render.
- **Done by the agent:** the new ending of decisions 247; a rough preview sent (`renders/m5/ending47/preview1.mp4`) and the full render started. It was stopped after 35 frames for human interventions 118, which turns the order round.

## 118. 2026-12-25 — The ending in the lyrics' order: the faces first, then the hands

- **Shown before:** the rough moving preview of decisions 247 (`renders/m5/ending47/preview1.mp4`): the push in on the joined hands from 4:02, the cut on "don't..." (4:08.1) to the wide, the dancers slowing all the way; with the request to say so if the slowdown or the cut's timing feels wrong.
- **What** (verbatim): "hm actually flip the order so it matches the lyrics (so you can see the faces on "the faces change", then the hands on "the hands don't")"
- **Read as:** the wide shot comes first, over both "The faces change" (4:02.0 and 4:04.6), and it has to show faces well enough to see them. The cut goes to the joined hands on "the hands" (4:07.3), and the push in runs through "don't..." to the end of the picture (4:13.6). The slowdown stays. A rough preview again before the full render.
- **Done by the agent:** decisions 248; two rough previews with the song sent (`renders/m5/ending48/order.mp4`, his own face; `order_faces.mp4`, another partner on every beat). The answer is human interventions 119.

## 119. 2026-12-25 — The changing faces for the ending, rendered in full; a morph between them in the generated layer

- **Shown before:** the two rough previews of decisions 248 (`renders/m5/ending48/order.mp4`, `order_faces.mp4`), what is not final in them (hands not joined, rough edges, "Rotate." over the hands, the last picture no longer the lit window), and the question: "Shall I render the full-quality ending on `kepler` from the second version, with the changing faces?"
- **What** (verbatim): "Yes go with the second. Once it's time for the generated layer, let's have it morph between them. Will it need to be guided for that to be smooth?"
- **Read as:**
  - The new ending, with another partner on every beat of the wide, is taken; the full render starts on `kepler`.
  - In the generated layer one partner turns into the next instead of a hard change. Not now: when that layer is made. The question asks how; what the render must give it is worth doing now, while it renders.
- **Done by the agent:** answered yes, it needs a guide, and how (decisions 249). The ending rendered in full on `kepler`, every partner 6 frames past both ends of his beat where the shot has them, and sent by itself and in the full video (production log 230). The two morph tests come before the generated layer.

## 120. 2026-12-27 — The hands at the end later; now the look test for the rest of the video, once Ignore All is idle, with the look kept steady through each cut

- **Shown before:** the push in with the corrected filmed look, in place in the ending (`renders/m5/ending48/clips/ending_filmed_v2.mp4`, production log 231), and two questions: which of the three looks for the hands at the end, and "Do you approve the full video I sent last night as the version to build the final look on, replacing the current one?"
- **What** (verbatim): "Let's come back to the hands at the end later. For now, once Ignore All goes idle, start the look test for the rest of the video, which should be much more straightforward. You may want to look into how Ignore All handled motion in its generations to keep the look consistent throughout individual cuts."
- **Read as:**
  - The push's look stays open. Nothing more is made for it now.
  - The look test is moving clips of a few shots that stand for the rest of the video, not every shot, on this machine once Ignore All has been idle for 15 minutes (the wait of human interventions 109 and 111), stopping if it starts again.
  - Ignore All's own records are read first, for method only: how a cut keeps one look from its first frame to its last.
  - The test starts from the fifth candidate's shots. The question whether that video replaces the current one isn't answered by this, so nothing is installed.
- **Done by the agent:** six cuts through two routes (production log 232, decisions 250). Wan 2.2 from our render is recommended. Clips of each cut were sent as they passed, then all six in one reel. In between, the human asked which models would be tried; the answer named Wan 2.2, LTX-2.3 with FLUX.2, and the two combined if Wan alone looked too rendered.

## 121. 2026-12-27 — The wait for Ignore All set up again

- **What:** the human stopped the wait, then wrote (verbatim): "Set up the wait again, I had to do more work in Ignore All that needed more than 15 minutes of my attention"
- **Read as:** the same wait, still 15 quiet minutes. The old one only counted running programs, so 15 minutes of work by hand in Ignore All could have passed for idle and started the look test in the middle of it.
- **Done by the agent:** the wait runs again (`scratch/m5_review/r50/waitidle_ia3.sh 900 86400`). Quiet now also means that no file of Ignore All or Twelve Months has changed and no Claude session of theirs has written anything in that time. Only the files' times are read.

## 122. 2026-12-27 — The look test goes ahead beside light work in Ignore All

- **What** (verbatim): "go ahead; all Ignore All is doing now is coming up with title and thumbnail options -- all light CPU-only work"
- **Read as:** the look test starts now, without the wait of 121, and light CPU work in Ignore All doesn't stop it.
- **Done by the agent:** the wait stopped and the test started at once. It still stops by itself if another project starts heavy work: a Blender, a ComfyUI, a program on the GPU, or a Remotion render longer than two minutes.

## 123. 2026-12-27 — Wan's cuts still look computer-made

- **Shown before:** all six cuts of the look test in one reel (`renders/m5/looktest3/reel/looktest_wan_all.mp4` and beside our render, production log 232), with Wan 2.2 recommended for the whole video, and two questions: whether to use that look, and whether the full video of 2026-12-26 replaces the current one.
- **What** (verbatim): "While Wan seems to be adding some photorealism to these, they still look pretty CG. Suggest options to resolve this"
- **Read as:** the look isn't taken. Production log 232's judgement that Wan alone "didn't look too rendered" was wrong by the human's eye. Options are asked for, not work. The full video's approval is still open.
- **Done by the agent:** the taken frames looked at again at their true brightness: in five of the six cuts, 99 % of the picture is darker than about half of full brightness (99th percentile 96 to 134 of 255; 191 in the wide), so the light is flat and dim, and at sigma 0.80 Wan keeps our light, folds and outlines. A mock-up on four stills of what light and film finishing alone would do (`scratch/m5_review/r50/grade_mock.py`, `renders/m5/looktest3/reel/grade_mock.jpg`), sent with the options and a recommendation.

## 124. 2026-12-27 — Do options 1 to 5; 1 to 3 first on one cut; the clothes, the hair and the floor still give it away; the Follow's heels; Codex beside us for the better clothes and hair; the later years should look like an early AI model, not like CG

- **Shown before:** the film finish mocked up on four stills (`renders/m5/looktest3/reel/grade_mock.jpg`) and seven options: 1 film finish, 2 relight our render, 3 more freedom for Wan, 4 Wan steered by depth and a realistic still per cut (a 17 GB download and some disk space cleared), 5 better clothes, hair and bodies in our render, 6 use the CG look in the story, 7 a paid online model.
- **What** (verbatim): "Your finishes on the right helped a lot. There's still some tells though:

  * The people are carrying some of look from the people kit forward, particularly in the unnatural smoothness of clothing, hair movement (or rather, the lack thereof), etc.
  * The floor does not look like a dance floor. It's too uniform to read like the age of the building, and a true dance floor would have the gaps filled in.

  Other notes:

  * I just noticed this now: the main follow is wearing heels. That's very atypical for this dance.

  Do all of 1-5. Let's try 1-3 first on one cut. Once you get to 5, I want to see what you come up with, but also what Codex comes up with (see Ignore All for how to drive it)

  (6 is out: I want later years to look like "early AI model" in intentional ways, not CG)"
- **Read as:**
  - 1 to 3 together on one cut, shown, then 4 and 5. The download for 4 is approved. Nothing is deleted to make room without asking.
  - The floor is part of 2: old, uneven, and the gaps between the boards filled, as on a real dance floor.
  - Flat dance shoes on the Follow in every shot.
  - For 5, two versions of the same brief, ours and Codex's, both shown. What Codex needs of the project may go to it; the private photos never do.
  - The later years' look is a wish for the generated layer: early-AI faults, made on purpose. No CG look in any year.
- **Done by the agent:** options 1 to 5 on the main couple's cut, each sent as it was ready (production log 233, decisions 251). The flat shoes and the other cuts are still to do.

## 125. 2026-12-27 — kepler goes to another project; the work stays on this machine

- **What** (verbatim): "Do your work here from here on out and let me know when you're done with `kepler` -- I'm going to use it for a different project"
- **Read as:** nothing more runs on kepler. This machine is used now, without the 15-minute wait, but never beside another project's heavy work.
- **Done by the agent:** kepler had nothing of ours running; its logs and pictures were brought here, and the human was told it is free. Our folder there stays as it is.

## 126. 2026-12-27 — kepler's space given back

- **What** (verbatim): "Have you already copied everything you need from it? I need the space back"
- **Read as:** our project folder on kepler can go, once everything in it is safe here.
- **Done by the agent:** not everything had been copied: 11,054 files (12 GB, mostly older test renders and solves) were missing or different here. They are now in `scratch/kepler_copy_20261227/`, laid out as they were. All 85,269 files there (without Blender and the Python environment, which can be installed again) were compared by sha256 with what is here: 74,215 are in place, 11,054 in the copy, none missing. The list of its 28,459 links is kept beside them. Then `~/Projects/sugar-push` was removed on kepler, and nothing else; free space there went from 61 to 115 GB.

## 127. 2026-12-27 — The photorealism is there; the lead's head shakes and the crowd no longer dances West Coast Swing

- **Shown before:** the main couple's cut with Codex's clothes and hair, path traced, Wan at sigma 0.85 to 0.90 and the film finish (`renders/m5/looktest3/reel/couple_codex_wan.mp4`), and four stages of it together (`couple_codex_steps.mp4`).
- **What** (verbatim): "The photorealism is there, but the lead's head is shaking in that video and the background dancers are not doing WCS anymore"
- **Read as:** the look of that version is the target; the movement has to be the recorded dance again, for everybody in the picture.
- **Done by the agent:** measured (`scratch/m5_review/r50/motion51.py`, optical flow per person against the render): his head turns 6 times as unsteadily as in the render, and the crowd keeps 70 % of the dance's movement, with 65 % as much again that isn't in it. The run of our own version at the same strength was stopped. In work: a strength or a steering that keeps this look and the dance.

## 128. 2026-12-27 — LTX on this too, and is LTX-2.5 viable

- **What** (verbatim): "Afterwards, also see what the currently-installed LTX can pull off with this. Let's also see if LTX-2.5 is viable"
- **Read as:** after the five Wan tests of 127, the same piece of the cut through the installed LTX-2.3, judged on the look and the dance alike. For LTX-2.5: whether it can run here at all (size, memory, licence, support in ComfyUI, controls), found out first; nothing is downloaded before the human has seen the answer.
- **Done by the agent:** LTX-2.3 five ways and LTX-2.5 four ways on the same second and a half (production log 233). LTX-2.5 runs here.

## 129. 2026-12-27 — LTX-2.5 may be downloaded

- **Shown before:** LTX-2.5 looks viable here; its Layout to Render add-on takes a 3D animation for the movement and a still for the look; about 41 GB; the files are behind terms on Hugging Face that share contact details with Lightricks.
- **What** (verbatim): "Yes, go ahead. `hf` is authenticated"
- **Read as:** the terms are accepted by the human, with their own account; the LTX-2.5 files named (about 41 GB) may be downloaded and tested.
- **Done by the agent:** the LTX-2.5 model, its encoder, decoders and upscaler downloaded (40 GB). Layout to Render refused: its own page still wants the terms accepted, and the human was told.

## 130. 2026-12-27 — The closed grip in the sugar push is right

- **Shown before:** the same second and a half through the guided Wan, LTX-2.3 and LTX-2.5 (`renders/m5/looktest3/reel/dance_wan_vs_ltx.mp4`), where the agent called it a fault of both LTX versions that the couple's hands close into a grip.
- **What** (verbatim): "that grip during the sugar push is not a fault -- while it differs from the render, it is correct in the dance"
- **Read as:** in the sugar push, hands that close on each other are correct dancing, and a take isn't marked down for it, or held to the render's open hands. Said of the sugar push; the rules for the other moves stand as they are.
- **Done by the agent:** struck from LTX's faults (production log 233's table and decisions 251 called it one). With that, LTX with our outlines and a still leads on the look; what is left is the crowd: it is the still's people, and more of its movement isn't the recorded dance.

## 131. 2026-12-27 — The grip closes on 4 only

- **What** (verbatim): "correction: that's how it should look like during the compression stage (on 4) -- it should not grip otherwise"
- **Read as:** this narrows 130. In the sugar push the hands close on each other at the compression, on count 4, and at no other time; before and after it they are open, as in the rules so far. A take whose hands stay closed through the other counts has a fault.
- **Done by the agent:** decisions 251 and the memory of the dance rules corrected. The takes are to be looked at count by count.

## 132. 2026-12-27 — Layout to Render is open

- **What** (verbatim): "I accepted layout to render for you"
- **Done by the agent:** downloaded (1.31 GB) and put into the same test.

## 133. 2026-12-27 — Longer clips, to judge the dancing

- **What** (verbatim): "I'm going to need longer clips than that to judge whether the couples are actually dancing WCS"
- **Read as:** clips that show whole patterns, several in a row, with the crowd's couples in view from head to foot; a second and a half says nothing about the dance.
- **Done by the agent:** the whole sugar push of this cut (`renders/m5/looktest3/reel/push_layout_hd.mp4`), then 15 seconds in one take, a sugar push, an extended side pass and a whip (`long_take_hd.mp4`, and `long_render_vs_take.mp4` with the counts). Production log 234.

## 134. 2026-12-27 — Finish the clip, then the grip

- **Shown before:** the whole sugar push through LTX-2.5 with Layout to Render (`renders/m5/looktest3/reel/push_layout_hd.mp4`), a 15-second take promised, and an offer to close the hands on 4 in the recorded dance itself, in every sugar push.
- **What** (verbatim): "Finish the clip, then fix the grip"
- **Read as:** the long clip first; then the recorded dance: the hands close on each other at the sugar push's compression, on 4, and are open at every other time, in every sugar push.
- **Done by the agent:** the long clip sent. `blender/m5_grip4.py` closes the hands on 4 in every sugar push of the plan; shown on this cut (`push_grip_hd.mp4`, `grip_close_slow.mp4`), not in the installed rig yet. Decisions 252, production log 234.

## 135. 2026-12-28 — The dance follows now, and shows two faults in the rig: the leads don't step back on 1, and the grip uses the thumbs

- **Shown before:** 15 seconds in one take (`renders/m5/looktest3/reel/long_take_hd.mp4`, `long_render_vs_take.mp4`), the sugar push with the hands closing on 4 (`push_grip_hd.mp4`) and those hands close up (`grip_close_slow.mp4`).
- **What** (verbatim): "These seem to be following the renders' motion much more closely now, and the photorealism is mostly there (one or two characters in the crowded cut are still showing some CG looks in clothing and face, particularly the leftmost follow)

  Enough so that it's revealing problems with the dance rig:

  * Leads should always step back on 1 to create the pull the follow feels. (i.e. the pull should not mostly be coming from their arms.) If the move requires them to step aside to make room for the follow, that happens on 2.
  * The grip should still never use the thumbs, which this seems to be doing now. The hands should just push into each other so either partner can exit if it becomes necessary."
- **Read as:**
  - On 1 every lead takes a real step straight back, and his body's movement is the pull; his arms only pass it on. Where he has to leave the slot, that is on 2. In every pattern, for every couple.
  - The hands on 4 push into each other, palms and fingers; no thumb closes on the partner at any time, and either can lift out. This corrects the agent's reading of 131 and 134.
  - The dance reads well enough now to judge the rig. The look is nearly there; the leftmost follow and one or two others need better clothes and faces.
- **Done by the agent:** both changes made in the recorded dance of the class and the crowd (verse 1 to verse 3), as candidates; the 15 seconds and the sugar push made again on it, with the wide's people generated larger; decisions 253, production log 235. Nothing installed.

## 136. 2026-12-28 — Go on: the new dance goes into the whole song

- **Shown before:** the back step on 1 and the push without thumbs, before and after (`renders/m5/looktest3/reel/step_before_after.mp4`), the 15 seconds and the sugar push on the new dance (`long_take2_hd.mp4`, `push2_hd.mp4`, `push2_hands_slow.mp4`); asked: do the step and the hands look right, and should the new dance go into the installed version for the whole song.
- **What** (verbatim): "Much better, keep going"
- **Read as:** yes to both. The last part of the song gets the same two changes, the leftover thumbs are cleared, the dance shots are rendered again and shown as a video; then it is installed. The look goes on from there.
- **Done by the agent:** both changes in the last part of the song too, the thumbs cleared (46 hand-frames of 31,146 left, none his), every dance shot rendered again; sent as a full video (`renders/m5/candidate6/edit1/sugar_push_full_v6.mp4`) with the question whether to install it; decisions 254, production log 236.

## 137. 2026-12-28 — Candidate 6 may be installed; the photoreal takes have lost the renders' mood

- **Shown before:** the full video on the new dance (`renders/m5/candidate6/edit1/sugar_push_full_v6.mp4`), which also holds candidate 5's hall, coat, hands and ending; asked: install this version, with the new dance and the December 26 changes, as the project's current full video.
- **What** (verbatim): "Yes go ahead. Before proceeding with the photoreal look, I'm noticing that the other takes are losing the moodiness the renders have. It's likely mostly lighting or color grading. The real hall was about as bright as the renders show during actual dances. Give me some versions to judge"
- **Read as:**
  - Yes to the install, the December 26 changes included.
  - The photoreal takes so far (verse 1's wide and the sugar push) are too bright and too even beside our own renders. The renders' brightness is the right one: the real hall is about that dark while people dance. This changes the agent's reading of 123 and 124, which had the finish lift the light.
  - Several versions of the same take, for the human to choose from, before the look goes on to other cuts.
- **Done by the agent:** installed, every step listed and reversible (decisions 255, production log 237). Four versions of the light on both takes, sent as two clips and two sheets of stills, D recommended (decisions 256, production log 238); the look waits for the choice.

## 138. 2026-12-28 — The light: version D

- **Shown before:** four versions of the light on the wide and the push (`renders/m5/look56/reel/light_versions_wide.mp4`, `light_versions_close.mp4`, two sheets of stills); asked which to use for the photoreal look on the remaining cuts.
- **What** (verbatim): "Go ahead with D"
- **Read as:** the generator gets the dim hall from the start and the light is then matched to our render, on every remaining cut. The look goes on now, verse 1 first.
- **Done by the agent:** verse 1 made so, eight cuts, and sent with the music (`renders/m5/look/reel/verse1_look.mp4`); decisions 257, production log 239. The rest of the video follows cut by cut.

## 139. 2026-12-28 — Verse 1 is the model for the rest; the floor flickers at the end

- **Shown before:** verse 1 in the photoreal look (`renders/m5/look/reel/verse1_look.mp4`); asked whether it is right as the model for the rest of the video, or what to change first.
- **What** (verbatim): "These are great, keep going. I'm also noticing some flickering in the floor at the end, potentially due to sparkle from too few samples in the render"
- **Read as:**
  - Yes: the rest of the video in this look, cut by cut.
  - The floor in the last cuts (S2.7, S2.8) flickers. To be found and put right there, and kept out of the cuts to come; the human suspects the guide render's 64 samples.
- **Done by the agent:** the flicker traced to the guide render, the generator and the agent's own grain, and taken out; verse 1 made again and sent (`renders/m5/look/reel/verse1_look3.mp4`); decisions 258, production log 240. The rotation and chorus 1 are being made.

## 140. 2026-12-28 — Two sets of old pictures may be deleted

- **Shown before:** 67 GB free, enough for this section but probably not the next; asked whether the 34 GB of single frames from the old look tests and the 10 GB of verse 1 tries that newer ones have replaced may be permanently deleted.
- **What** (verbatim): "Yes go ahead"
- **Read as:** those two sets and nothing else: `renders/m5/looktest3/out/`, and in `renders/m5/look/old/` the verse 1 tries that were there when the question was first asked. The test clips, the reels and the chorus's own tries stay.
- **Done by the agent:** deleted, with a list of every file kept (`log/deleted/2026-12-28_looktest_frames_and_verse1_tries.txt.gz`); production log 241.
- **Also done** (to 139, "keep going"): the rotation and chorus 1 made and sent with verse 1 in one piece (`renders/m5/look/reel/verse1_to_chorus1.mp4`); decisions 259, production log 242.

## 141. 2026-12-29 — Verse 1 to chorus 1 in the photoreal look: "This is great, keep going"

- **Shown before:** `renders/m5/look/reel/verse1_to_chorus1.mp4` (0:11 to 1:20, 25 cuts) and the new part with more bits; faults named; verse 2 announced as next, with the "early AI model" look beginning gently there.
- **What** (verbatim): "This is great, keep going if you haven't already started"
- **Read as:** the rotation and chorus 1 stand as sent; verse 2 (S5.1 to S5.8a, 1:20 to 1:40) is made the same way and shown before going further.
- **Done by the agent:** verse 2 made and sent, `renders/m5/look/reel/verse2.mp4`; production log 243, decisions 260.

## 142. 2026-12-29 — Verse 2: the hands blur instead of merging, the coat is CG, and the ring has dropped out of the undercurrents

- **Shown before:** `renders/m5/look/reel/verse2.mp4` (1:20 to 1:40); asked whether the two deliberate signs are right, and whether the replaced tries (12 GB) may be deleted.
- **What** (verbatim):
  - "The hands don't look like they're blending together quite right - it's blurry rather than photorealistic. Compare it against what you've shown me for the one at the end. Maybe look into other options - digital video compression artifacts?"
  - "The coat looks *very* CG. The look got carried through from the render. Let's have Codex have a pass on it to make it look more like a coat before the photoreal pass."
  - "Look over the brief again, particularly regarding the undercurrents. I think the bit about the ring fell out of context, and needs to be added throughout..."
- **Not answered:** the deletion; nothing is deleted.
- **Done by the agent:** hands, coat, rings and clock made and sent; production log 244, decisions 261. Asked back: version A or B of the hands; two new inserts (the folded note, the DJ at his monitor); the deletion.

## 143. 2026-12-29 — A new master with cleaner instructor calls

- **What** (verbatim): "When you have a chance: I have a new master for you with cleaner instructor calls. It still needs the postfilter run on top of it. See ~/Downloads/sugar-push.wav."
- **Done by the agent:** checked against the draft, post-filtered, used from now on; production log 245.

## 144. 2026-12-29 — Her hand goes through the door; the hands as version B, blockier

- **Shown before:** `verse1_to_verse2_new_master.mp4` (0:11 to 1:40), `hands_A.mp4`, `hands_B.mp4`; asked: A or B, two new inserts (the folded note, the DJ at his monitor), and whether the replaced tries (25 GB) may be deleted.
- **What** (verbatim):
  - "her hand is still clipping through the door"
  - "let's go with hands_B, but I want blockier compression"
- **Not answered:** the two inserts; the deletion. Neither is done.
- **Done by the agent:** production log 246, decisions 262.

## 145. 2026-12-29 — The blocks still read as a censor's: glitches from dropped data

- **What** (verbatim, sent while the work on 144 went on): "still reads a censor to me -- try adding glitch artifacts from dropped data (such as a missed P frame)"
- **Done by the agent:** a real codec with P frames taken out, on S5.8a; production log 246, decisions 262.

## 146. 2026-12-29 — The door and the glitch seen: her neck, bands instead of the whole frame, the later merges, the two shots, the deletion

- **Shown before:** `verse1_to_verse2_b.mp4`, `door_and_hands.mp4`; asked: whether the later merges glitch too, whether to add the two missing shots, and "May I permanently delete all the replaced tries of verse 1, the first chorus and verse 2 (28 GB)?"
- **What** (verbatim):
  - "around "hum the old price", the follow snaps her neck up too fast"
  - "see about accurate ways that the P-frame dropping could be localized to the hands -- isn't it sometimes seen for horizontal bands of video to have this, rather than the entire frame?"
  - (the later merges) "yes, with the localization caveat from above. the idea is to avoid spoiling the clean merge at the end"
  - (the folded note, the DJ at his monitor) "yes add the missing shots"
  - "you may delete the superseded tries"
- **Done by the agent:** all five; production log 247, decisions 263.

## 147. 2026-12-29 — The agent's renders filled the memory and ended the graphical session

- **What** (verbatim): "you OOM'ed so hard that the graphical session died, keep going"
- **Cause:** nine Blender processes at once (three in the queue, six helpers the agent added without checking the memory; 38 GB in all). About 16:11.
- **Done by the agent:** two Blenders at most from here on, in a memory cage of 24 GB (`scratch/m5_review/r60/capped.sh`); the unfinished renders started again. No finished file lost.

## 148. 2026-12-29 — The bands, the neck, the note and the DJ accepted; on to chorus 2

- **Shown before:** `verse1_to_verse2_c.mp4`, `folded_note.mp4`, `dj_verse1.mp4`, `door_dj_hands.mp4`.
- **What** (verbatim): "Good, keep going"
- **Done by the agent:** chorus 2 in the look, sent; production log 248, decisions 264. Verse 3, sent; production log 249, decisions 265. The melt, sent 2026-12-30; production log 250, decisions 266. The breakdown, sent 2026-12-30; production log 251, decisions 267.

## 149. 2026-12-30 — The replaced tries may be deleted

- **Asked:** may the tries of chorus 2 and verse 3 that newer ones replaced be deleted (`renders/m5/look/old`, 8.4 GB)?
- **What** (verbatim): "Yes you can delete the superseded trires"
- **Done by the agent:** the folder deleted, 10,027 files, 8.68 GiB (list with checksums: `log/deleted/2026-12-30_look_replaced_tries.txt.gz`). About 3 GB of it was retouches of verse 1 and 2 shots, which the question had not said. All 73 finished shots checked complete before.
- **Still open:** whether the changing faces should be subtler or stronger.

## 150. 2026-12-30 — The melt's and the breakdown's replaced tries may be deleted; full-quality copies

- **Shown before:** `breakdown_c.mp4`; asked: whether the faces in S8.3 should melt more plainly, and "May I delete the replaced tries in `renders/m5/look/old`?" (6.1 GB, named as the melt's and the breakdown's).
- **What** (verbatim): "Yes, you may delete the replaced tries. Where do I find the full-quality copies of what needs to be reviewed"
- **Done by the agent:** the folder deleted, 5,617 files and 2,179 links, 6.59 GiB counted file by file (list with checksums: `log/deleted/2026-12-30_look_replaced_tries_2.txt.gz`). Checked before: every frame from 322 to 5781 has its finished picture, and nothing links into the folder. One full-quality file of the four sections that wait for a word, `renders/m5/look/reel/to_review_1m40_to_3m13.mp4`; production log 252.
- **Still open:** the word on chorus 2, verse 3, the melt and the breakdown; S8.3's faces.

## 151. 2026-12-30 — A stronger melt for "Partner 5"

- **Asked:** should the faces melt more plainly in S8.3, in that shot only? Shown with it: `to_review_1m40_to_3m13.mp4`.
- **What** (verbatim): "Yes, let's try a stronger melt there -- it looks great at full resolution and bitrate but it's probably going to be lost at higher compression levels/smaller screens"
- **Done by the agent:** S8.3 again with three men told apart by outline; checked at phone size; production log 253, decisions 268.
- **Still open:** the word on the new S8.3, and on chorus 2, verse 3, the rest of the melt and the breakdown.

## 152. 2026-12-30 — "Partner 5" reads too intentional

- **Shown:** `melt_c.mp4`, `partner5_phone_before_after.mp4` (production log 253); asked whether the melt is strong enough or goes too far.
- **What** (verbatim): "It's reading too intentional rather than an effect of an old model - keep trying but I know the line I'm going for is razor thin"
- **Done by the agent:** the composite dropped; the generator made to lose him by itself; two versions sent; production log 254, decisions 269.
- **Still open:** A or B or neither; and the word on chorus 2, verse 3, the rest of the melt and the breakdown.

## 153. 2026-12-30 — "Partner 5" accepted

- **Shown:** `melt_d.mp4` (A), `melt_d_alt.mp4` (B), `partner5_phone_A_B.mp4` (production log 254); asked whether A lands on the right side of the line, or B, or neither.
- **What** (verbatim): "That's it, keep going"
- **Taken as:** A stays in the cut; go on with the bridge (S10). Chorus 2, verse 3, the rest of the melt and the breakdown weren't named, so they stay open.

## 154. 2026-12-30 — What is there to review

- **What** (verbatim): "What's available for me to review at this point since the last time I checked in"
- **Answered:** three videos wait for their word: chorus 2 to the breakdown (`to_review_1m40_to_3m13_c.mp4`), the bridge (`bridge_b.mp4`) and the final chorus (`final_chorus_b.mp4`); the ending was still being made. It was sent the same evening (`ending_a.mp4`, production log 257).
- **Taken as:** a question, not an approval of any of them.

## 155. 2026-12-30 — The bridge's animation, and a man who looks computer-made

- **Shown:** `bridge_b.mp4`, `final_chorus_b.mp4` and, the same evening, `ending_a.mp4` (production log 255 to 257).
- **What** (verbatim): "* I'm not a huge fan of the animation in the bridge. Let's see what Codex can pull off with it.
* 0:18 in `final_chorus_b` looks CG rather than melted -- it's the lead's skin and helmet hair I think"
- **Done by the agent:** Codex briefed for a version of its own (production log 259); the man in the T-shirt made again in both his cuts (production log 258), sent as `final_chorus_c.mp4`.
- **Still open:** the word on the new version, and on the ending, chorus 2, verse 3, the rest of the melt and the breakdown.

## 156. 2026-12-30 — The bridge: Codex draws, but over filmed movement

- **Shown:** `bridge_c.mp4`, `final_chorus_c.mp4`, `prelude_a.mp4` (production log 258, 259).
- **What** (verbatim): "While the animation quality is better, the drawings are still a little uncanny in ways that don't suit this, mostly around changing finger lengths and hand movements. There's one part where the wrist is bent beyond what should be possible on a person. It's AI melt, yes, but not the right kind and not at the right time.

See about generating frames or video for it to animate against -- it seems to be good at the drawing part, just not the animation"
- **Taken as:** the bridge stays clean (brief), so its hands have to be right. The place meant is probably S10.1, 5868 to 5904 (her far wrist). Film of an actress is generated for S10.1, S10.2, S10.3 and S10.6 and Codex draws over it.
- **Still open:** no word on the opening and the final chorus sent with it, nor on the other sections waiting.

## 157. 2026-12-30 — A rough cut of the whole film, for review and audit

- **What** (verbatim): "Do you have enough to assemble a rough cut of the whole thing other than this for review and audit"
- **"This"** is the bridge, which Codex is drawing over film at the time (156).
- **Done by the agent:** `rough_a.mp4` (production log 260), sent as a 720p copy with the audit text and seven sheets of stills.
- **Still open:** the review; the audits in each lab's app (the M6 gate).

## 158. 2026-12-30 — Context and citations on screen; the fact card gets a home

- **Shown:** `rough_a.mp4` and the audit package (157).
- **What** (verbatim): "hm does the brief call for any more onscreen text with context or citations". The agent answered that all the brief's text is in, but the three numbers and the captions explain nothing and the fact card is published nowhere, and offered six small lines, a sources page and a draft description. **Then:** "yes, these gaps are why I asked"
- **Done by the agent:** production log 261, decisions 276.
- **Still open:** the wording changed since the offer (the verdict's line, the second Pew line, "unofficial" left out); the blanks on the end card; whether the end card names the tools' makers; the brief's row F9, which still says both companies "said they would appeal".

## 159. 2026-12-30 — The credits: name the video models and Codex, with a conflict-of-interest line; US spelling

- **What** (verbatim, four messages while the agent worked): "hm the credits seem to still be missing the video models and Codex's involvement (which likely also warrants a conflict-of-interest line)"; "you can remove the "callbacks" line to make space"; "and use US spellings for all onscreen text"; then, on the new card: "still crowded, get rid of the human interventions line"
- **Done by the agent:** production log 261, decisions 276. "Licence" was the only British spelling on screen.

## 160. 2026-12-30 — The lyrics need their context on screen too

- **Shown:** `rough_b.mp4`, the new end card, the audit package (159).
- **What** (verbatim): "hm I think the lyrics could use the text context onscreen too"
- **Done by the agent:** production log 262, decisions 277; the new bridge (156) is in the same cut, production log 263.
- **Sent:** `rough_c.mp4` as a 720p copy.
- **Still open:** whether this reading is right (context for the lyrics, not the lyrics as subtitles); the bridge; the audits, which should use this cut.

## 161. 2026-12-31 — The hand with the phone

- **Shown:** the bridge (Codex's second pass in the cuts sent so far; its third had just been installed).
- **What** (verbatim, while the agent worked): "the hand holding the phone has its fingers curled really unnaturally"
- **The agent:** the new drawing has the fault too, and the agent had passed it.
- **Done by the agent:** a new guide film in which the phone is already in her hand, then S10.3 drawn again. Production log 265.
- **Sent:** `bridge_f.mp4` and `rough_d.mp4` (720p copy) with a new audit package.
- **Still open:** the human's word on it.

## 162. 2026-12-31 — A longer end card, and the series' card

- **Shown:** `rough_c.mp4` (the end card was 12 s for both pages).
- **What** (verbatim): "for the next render: hold the credits and conflicts screen a little longer, and also add the Derivative Work screen at the end"
- **Done by the agent:** decisions 279; in the next cut, `rough_d.mp4` (production log 264).

## 163. 2026-12-31 — The audits of cut D are in

- **Shown:** nothing new; the human had run `docs/audit_prompt.txt` with `rough_d.mp4` in ChatGPT, Gemini and Copilot.
- **What** (verbatim): "Audits are in -- see ~/Downloads/sugar-push-*-audit.md"
- **Done by the agent:** saved verbatim in `log/audits/`, each finding checked, the accepted ones fixed, cut E made: decisions 280, production log 266.
- **Still open** (the human's to decide; the list went to them with cut E): every finding the agent rejected; the lyric changes, which need a new Suno take or an edit; the mix notes; the brief's rows F1, F9 and F10; whether the changed lines get another audit.

## 164. 2026-12-31 — Word on the audit's findings; a new master; burned captions; the phone's sound; an upscaling test

- **Shown:** `rough_e.mp4`, and the seven groups of findings the agent had rejected or left open (163, decisions 280).
- **What** (verbatim, the list answering the agent's numbered points):
  "1. REC mark is necessary to anchor "All you wanted was the *tapes*" / 2. Leave the fader as-is / 3. Where could it go? / 4. Yes, let's move it / 5. Lyrics are not changing / 6. I added that instructor line intentionally for situational authenticity. The last "cancel anytime" being faint was not intentional (it came that way from the take). I'm inclined not to fix it -- it seems to establish the lead as an unreliable narrator. / 7. The other points are fine as-is."
  "Yes, you can delete the replaced tries."
  "Other notes: * I separately noticed that the instructor was too distant. There's a new master in ~/Downloads/ with that fixed. * ZABA as a whole is notorious for near-unintelligible lyrics, and this song inherits that. This one seems to need burned captions as well. * For the attributions: the phone vibration sound is from Pixabay https://pixabay.com/sound-effects/technology-cell-phone-vibrate-high-quality-34034/ * Separately, try out upscaling on the riskiest parts to upscale and give me a time estimate for doing so on the whole video"
- **(3)** is ChatGPT's wish for one whole sugar push from the side; **(4)** the Forrester line.
- **Done by the agent:** decisions 281, production log 267. Deleted with this approval: everything in `renders/m5/look/old`, `look69/old`, `look70/old` and `look71/old` (14,458 files, 12 GB freed), except one frame that a script of S11.3 still reads, now `renders/m5/look68/keep/S11.3_6463_whole.png`. The approval is used up.
- **Still open:** where the whole sugar push goes (proposed); the brief's rows F1, F9 and F10 (asked with 163, not answered); the last "Rotate." in the new master (unchanged, see production log 267).

## 165. 2026-12-31 — No upscaling

- **Shown:** the first test's frames (S8.3 at 4K beside ours).
- **What** (verbatim, while the agent worked): "Yeah no, let's skip the upscaling here. It's adding digital sharpening artifacts rather than actually sharpening the image."
- **Done by the agent:** the other test shots were never run; the video stays at 1920 x 1080. Decisions 282.

## 166. 2026-12-31 — Yes to the whole sugar push and to the brief's corrections; the repository to be prepared for the human's own fact check, title, thumbnail and Shorts

- **Shown:** `rough_f.mp4`, with two questions: remake the shot at 1:00 as one whole sugar push from the side, and correct the brief's rows F1, F9 and F10.
- **What** (verbatim): "Yes, do both. / While it's rendering and generating, prepare the rest of the repository like the others so I can do my own fact checks and evaluate potential title/thumbnail and shorts options. In the README, put something about the process for how the dance was implemented here"
- **Done by the agent:** the push from the side is S4.5a, in cut G; the brief's F1, F9 and F10 corrected; `docs/fact_check.md`, `METADATA.md`, thumbnails, five Shorts drafts and "How the dance was made" in the README; production log 268, decisions 283.
- **Still open:** the human's fact check; the title, the thumbnail and the Shorts; the licence; the word on the sections not yet accepted (the opening, 1:40 to the end).

## 167. 2026-12-31 — A like on the glass instead of a hand

- **What** (verbatim, while the agent worked on 166): "oh we're also missing the "sticky fingers on the glass" -- deviating from the brief, instead of the hand, let's do a "thumbs up"/like emoji"
- **Done by the agent:** S2.6 (0:29) shows a thumbs-up drawn with a finger in the fog of the window, its drops still running; production log 268, decisions 283. The brief's cut list still says fingertips.

## 168. 2026-12-31 — How the melt was done, in the README

- **What** (verbatim, while the agent worked on 166): "also put how the melt was done in the README"
- **Done by the agent:** a section "How the melt was made" in `README.md`, after the one on the dance, from production log 246, 247, 250, 254 and 257 and decisions 260 to 273.

## 169. 2026-12-31 — Cut G approved, with the facts, the licence, the title, the thumbnail, three Shorts and the README

- **Shown:** `rough_g.mp4` (720p copy), the thumbnail sheet, `METADATA.md`, `docs/fact_check.md`, five Shorts drafts.
- **What** (verbatim): "Cut G looks good, including the new sections and captions. License is good. The facts all check out. Let's go with title 3 and thumbnail C1. Shorts: push counted out, at the door, and nobody let go. README changes are good."
- **Read by the agent as:** approval of the whole cut, the sections still waiting included (the opening, 1:40 to the end), and of the instructor's caption at 0:35. No answer on a second audit by the other labs: not run.
- **Done by the agent:** decisions 284, production log 269.

## 170. 2026-12-31 — Push, and prepare the release

- **Shown:** a question: push the 193 commits to the private repository and prepare an unpublished draft release with the files in `renders/release/`?
- **What** (verbatim): "yes, push and prepare the release"
- **Done by the agent:** production log 270.
- **Still open:** the upload to YouTube, making the repository public and publishing the release: the human's.

## 171. 2026-12-31 — The video's address

- **What** (verbatim, while the release's files were uploading): "it's still uploading, but the URL is https://youtu.be/eK-1lZz8pKM"
- **Done by the agent:** the address in `README.md`, `docs/release_notes.md`, the draft release and the Shorts' descriptions (`METADATA.md`); production log 270.
- **Still open:** making the video and the repository public, publishing the draft release, then the Shorts.

## 172. 2026-12-31 — Publish the release, and the README to match

- **Shown:** a question: publish the draft release "Sugar Push v1.0" now?
- **What** (verbatim): "yes, then make the readme consistent with that"
- **Also done by the human, seen by the agent:** the repository made public and the video published on YouTube, with one sentence of the description moved up and three hashtags added.
- **Done by the agent:** production log 271.
- **Still open:** the Shorts.

## 173. 2026-12-31 — What can be deleted here after the backup; the helper files made public; a replay test first

- **Shown:** what takes the space (about 410 GB), what a later project could use, and the 103 files in `scratch/` that the published code or configs name and git didn't have.
- **What** (verbatim): "Now that the video is uploaded and I've backed up this entire directory off this box, what can be safely deleted? I'd primarily like to preserve what future projects might need to reference from here"; "What are the helper files, and are they regenerable"; "Yes put the settings and scripts in the public repository, then run the replay test"
- **Done by the agent:** production log 272 (the files) and 273 (the test).
- **Still open:** the final list of what goes. Nothing is deleted yet.

## 174. 2026-12-31 — The reference copy and the log first, before anything is deleted

- **Shown:** the final list of what would go (389 GB) and stay (13.9 GB), and the replay test's result.
- **What** (verbatim): "update the meta copy and push the log entry first"
- **Done by the agent:** production log 274.
- **Still open:** the deletion.
